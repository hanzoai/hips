#!/usr/bin/env python3
"""Audit and generate oss-ecosystem-targets.json using live GitHub GraphQL metadata.

Qualifies all 99 strategic permissive open-source targets (11 categories x 9)
at repository-license scope against Hanzo's HIP-1418 application ownership,
license policy (MIT/BSD/Apache-2.0), open-core boundaries, and existing public
hanzoai/* forks without creating 99 competing forks. Transitive dependencies,
assets, and model weights remain separately unverified. Use --offline to rebuild
mappings and derived counts from committed metadata without GitHub calls.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Dict, List, Optional

from ecosystem import LICENSE_FILE_EVIDENCE, canonical_app_ids, canonical_apps, ownership

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "oss-ecosystem-targets.json"
APP_CATALOG_PATH = ROOT / "app-catalog.json"

THESIS = (
    "Hanzo does not need to invent every category of software. "
    "It needs to become the unified intelligence, execution, distribution and "
    "commercial layer through which existing open-source software becomes "
    "dramatically more useful."
)

EVALUATION_WEIGHTS: Dict[str, float] = {
    "commercial_ai": 0.30,
    "community": 0.25,
    "technical_fit": 0.20,
    "cross_product_leverage": 0.15,
    "integration_feasibility": 0.10,
}

CATEGORIES: List[Dict[str, Any]] = [
    {"id": 1, "name": "AI intelligence & agents"},
    {"id": 2, "name": "Agentic apps & knowledge automation"},
    {"id": 3, "name": "Developer experience & native apps"},
    {"id": 4, "name": "Office, docs & personal knowledge"},
    {"id": 5, "name": "Commerce, business & financial infra"},
    {"id": 6, "name": "Personal computing & communication"},
    {"id": 7, "name": "Productivity, app building & CMS"},
    {"id": 8, "name": "Data, analytics & information retrieval"},
    {"id": 9, "name": "Creative software & graphics engines"},
    {"id": 10, "name": "Cloud, infrastructure & security"},
    {"id": 11, "name": "Scientific computing & engineering"},
]

# 99 targets (11 categories x 9)
TARGETS_SPEC: List[Dict[str, Any]] = [
    # Category 1: AI intelligence & agents
    {
        "category": 1,
        "name": "OpenClaw",
        "repo": "openclaw/openclaw",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; permissive agent harness.",
        "strategy": "integration",
        "hanzo_apps": ["bot", "agents", "chat"],
        "hanzo_primitives": ["hanzo/gateway", "hanzo/bot", "hanzo/mcp", "hanzo/iam"],
        "priority_tier": "P0-community",
    },
    {
        "category": 1,
        "name": "OpenCode",
        "repo": "anomalyco/opencode",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; terminal AI coding agent.",
        "strategy": "integration",
        "hanzo_apps": ["dev", "terminal", "agents"],
        "hanzo_primitives": ["hanzo/gateway", "hanzo/dev", "hanzo/mcp", "hanzo/kms"],
        "priority_tier": "P0-community",
    },
    {
        "category": 1,
        "name": "Ollama",
        "repo": "ollama/ollama",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; local model runtime and registry.",
        "strategy": "integration",
        "hanzo_apps": ["models", "chat", "dev"],
        "hanzo_primitives": ["hanzo/engine", "hanzo/gateway", "hanzo/cloud"],
        "priority_tier": "P0-community",
    },
    {
        "category": 1,
        "name": "Transformers",
        "repo": "huggingface/transformers",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; model architecture standard.",
        "strategy": "integration",
        "hanzo_apps": ["models", "train", "eval", "research"],
        "hanzo_primitives": ["hanzo/ml", "hanzo/engine", "hanzo/s3"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 1,
        "name": "LangChain",
        "repo": "langchain-ai/langchain",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; agent/LLM orchestration ecosystem (LangSmith cloud is separate proprietary SaaS).",
        "strategy": "integration",
        "hanzo_apps": ["agents", "flow", "chat"],
        "hanzo_primitives": ["hanzo/gateway", "hanzo/o11y", "hanzo/mcp", "hanzo/flow"],
        "priority_tier": "P0-community",
    },
    {
        "category": 1,
        "name": "llama.cpp",
        "repo": "ggml-org/llama.cpp",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; C/C++ local inference engine.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["models", "chat", "voice", "translate"],
        "hanzo_primitives": ["hanzo/engine", "hanzo/gateway", "hanzo/ml"],
        "priority_tier": "P0-community",
    },
    {
        "category": 1,
        "name": "vLLM",
        "repo": "vllm-project/vllm",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; high-throughput GPU inference server.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["models", "cloud", "eval"],
        "hanzo_primitives": ["hanzo/engine", "hanzo/gateway", "hanzo/cloud", "hanzo/o11y"],
        "priority_tier": "P0-community",
    },
    {
        "category": 1,
        "name": "OpenHands",
        "repo": "OpenHands/OpenHands",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; autonomous software engineering agent runtime.",
        "strategy": "integration",
        "hanzo_apps": ["dev", "agents", "jobs"],
        "hanzo_primitives": ["hanzo/visor", "hanzo/gateway", "hanzo/tasks", "hanzo/mcp"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 1,
        "name": "Mem0",
        "repo": "mem0ai/mem0",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; agent memory layer (hosted Mem0 Platform is separate commercial SaaS).",
        "strategy": "integration",
        "hanzo_apps": ["memory", "knowledge", "agents"],
        "hanzo_primitives": ["hanzo/base", "hanzo/search", "hanzo/gateway"],
        "priority_tier": "P2-interop",
    },
    # Category 2: Agentic apps & knowledge automation
    {
        "category": 2,
        "name": "MarkItDown",
        "repo": "microsoft/markitdown",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; multi-format document-to-Markdown converter.",
        "strategy": "integration",
        "hanzo_apps": ["knowledge", "docs", "pdf", "search"],
        "hanzo_primitives": ["hanzo/vfs", "hanzo/search", "hanzo/mcp"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 2,
        "name": "Langflow",
        "repo": "langflow-ai/langflow",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; visual agent workflow builder; Hanzo Flow (hanzoai/flow) is authoritative.",
        "strategy": "integration",
        "hanzo_apps": ["flow", "agents", "auto"],
        "hanzo_primitives": ["hanzo/flow", "hanzo/gateway", "hanzo/cloud", "hanzo/iam"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 2,
        "name": "Browser Use",
        "repo": "browser-use/browser-use",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; browser automation agent SDK.",
        "strategy": "integration",
        "hanzo_apps": ["browser", "agents", "auto"],
        "hanzo_primitives": ["hanzo/gateway", "hanzo/visor", "hanzo/mcp"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 2,
        "name": "Playwright",
        "repo": "microsoft/playwright",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; browser automation protocol; Hanzo standardizes on native CDP (@hanzo/browser) with Playwright compatibility.",
        "strategy": "compatibility",
        "hanzo_apps": ["browser", "auto", "dev"],
        "hanzo_primitives": ["hanzo/visor", "hanzo/mcp", "hanzo/o11y"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 2,
        "name": "RAGFlow",
        "repo": "infiniflow/ragflow",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; contains build_ee.sh enterprise build script — restrict consumption strictly to Apache-2.0 core.",
        "strategy": "integration",
        "hanzo_apps": ["knowledge", "search", "chat"],
        "hanzo_primitives": ["hanzo/search", "hanzo/s3", "hanzo/gateway", "hanzo/base"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 2,
        "name": "Crawl4AI",
        "repo": "unclecode/crawl4ai",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; LLM-ready web crawler and extraction pipeline.",
        "strategy": "integration",
        "hanzo_apps": ["research", "search", "knowledge", "browser"],
        "hanzo_primitives": ["hanzo/search", "hanzo/visor", "hanzo/mcp"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 2,
        "name": "Docling",
        "repo": "docling-project/docling",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; structured document parsing (PDF/DOCX/PPTX/OCR) for AI pipelines.",
        "strategy": "integration",
        "hanzo_apps": ["pdf", "docs", "knowledge", "research"],
        "hanzo_primitives": ["hanzo/vfs", "hanzo/s3", "hanzo/search"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 2,
        "name": "LibreChat",
        "repo": "LibreChat-AI/LibreChat",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; multi-provider AI chat UI; Hanzo Chat (hanzoai/chat) is authoritative while LibreChat is supported via managed hosting and gateway integration.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["chat", "cloud"],
        "hanzo_primitives": ["hanzo/gateway", "hanzo/iam", "hanzo/cloud", "hanzo/billing"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 2,
        "name": "Unstructured",
        "repo": "Unstructured-IO/unstructured",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; open-source document ETL library (Unstructured Platform cloud is separate commercial SaaS).",
        "strategy": "integration",
        "hanzo_apps": ["knowledge", "data", "pdf"],
        "hanzo_primitives": ["hanzo/s3", "hanzo/search", "hanzo/tasks"],
        "priority_tier": "P2-interop",
    },
    # Category 3: Developer experience & native apps
    {
        "category": 3,
        "name": "Tauri",
        "repo": "tauri-apps/tauri",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); Rust native desktop/mobile shell.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["browser", "builder", "editor"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/ui", "hanzo/iam"],
        "priority_tier": "P0-community",
    },
    {
        "category": 3,
        "name": "Deno",
        "repo": "denoland/deno",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; Rust TypeScript/JS secure sandbox runtime.",
        "strategy": "integration",
        "hanzo_apps": ["dev", "cloud", "mods"],
        "hanzo_primitives": ["hanzo/visor", "hanzo/cloud", "hanzo/mcp"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 3,
        "name": "uv",
        "repo": "astral-sh/uv",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); canonical Rust Python package manager across Hanzo.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["dev", "science", "notebook", "train"],
        "hanzo_primitives": ["hanzo/dev", "hanzo/ml", "hanzo/cloud"],
        "priority_tier": "P0-community",
    },
    {
        "category": 3,
        "name": "Alacritty",
        "repo": "alacritty/alacritty",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; GPU-accelerated Rust terminal engine backing HIP-1447 Hanzo Terminal.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["terminal", "dev"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/dev"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 3,
        "name": "Ruff",
        "repo": "astral-sh/ruff",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; Rust Python linter and formatter.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["dev", "editor"],
        "hanzo_primitives": ["hanzo/dev", "hanzo/mcp"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 3,
        "name": "Nushell",
        "repo": "nushell/nushell",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; structured-data Rust shell backing HIP-1447 Hanzo Terminal.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["terminal", "dev", "data"],
        "hanzo_primitives": ["hanzo/dev", "hanzo/mcp"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 3,
        "name": "Lapce",
        "repo": "lapce/lapce",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; Rust native editor backing HIP-1446 Hanzo Editor via public fork hanzoai/lapce.",
        "strategy": "fork",
        "hanzo_apps": ["editor", "dev"],
        "hanzo_primitives": ["hanzo/dev", "hanzo/gui", "hanzo/gateway"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 3,
        "name": "Podman",
        "repo": "podman-container-tools/podman",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; daemonless OCI container engine for Dockerless developer workflows.",
        "strategy": "integration",
        "hanzo_apps": ["cloud", "deploy", "dev"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/visor"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 3,
        "name": "gitoxide",
        "repo": "GitoxideLabs/gitoxide",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); pure-Rust Git implementation backing HIP-1232 Hanzo Git.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["git", "dev", "editor"],
        "hanzo_primitives": ["hanzo/dev", "hanzo/vfs"],
        "priority_tier": "P1-core-engine",
    },
    # Category 4: Office, docs & personal knowledge
    {
        "category": 4,
        "name": "Excalidraw",
        "repo": "excalidraw/excalidraw",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; canvas whiteboard library (Excalidraw+ is separate commercial SaaS).",
        "strategy": "integration",
        "hanzo_apps": ["whiteboard", "draw", "notes"],
        "hanzo_primitives": ["hanzo/ui", "hanzo/base", "hanzo/s3"],
        "priority_tier": "P0-community",
    },
    {
        "category": 4,
        "name": "Memos",
        "repo": "usememos/memos",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; lightweight self-hosted notes app; Hanzo Notes/Journal uses Loro CRDT.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["notes", "journal", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/iam", "hanzo/base"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 4,
        "name": "Typst",
        "repo": "typst/typst",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; Rust typesetting engine backing HIP-1428 Hanzo Publish and HIP-1135 Hanzo Legal.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["publish", "docs", "legal", "pdf"],
        "hanzo_primitives": ["hanzo/vfs", "hanzo/s3", "hanzo/gateway"],
        "priority_tier": "P0-community",
    },
    {
        "category": 4,
        "name": "PDF.js",
        "repo": "mozilla/pdf.js",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; web PDF renderer complementing Rust pdfcraft/hayro in Hanzo PDF & Reader.",
        "strategy": "integration",
        "hanzo_apps": ["pdf", "reader", "sign"],
        "hanzo_primitives": ["hanzo/ui", "hanzo/vfs"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 4,
        "name": "Tiptap",
        "repo": "ueberdosis/tiptap",
        "license_spdx": "MIT",
        "license_notes": "OPEN-CORE AUDIT: Core editor packages are MIT; Tiptap Pro, Tiptap Cloud, Collaboration, and AI commercial extensions are closed-source paid add-ons. Audit per-package licenses (including packages/ai-toolkit) before bundling.",
        "strategy": "integration",
        "hanzo_apps": ["docs", "notes", "mail"],
        "hanzo_primitives": ["hanzo/ui", "hanzo/gateway"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 4,
        "name": "Univer",
        "repo": "dream-num/univer",
        "license_spdx": "Apache-2.0",
        "license_notes": "OPEN-CORE AUDIT: Core spreadsheet/doc/slide packages in repo are Apache-2.0; Univer Pro (collaboration, print, import/export server plugins) is proprietary commercial software. Keep strict Apache-2.0 boundary.",
        "strategy": "integration",
        "hanzo_apps": ["sheets", "docs", "slides"],
        "hanzo_primitives": ["hanzo/ui", "hanzo/base", "hanzo/gateway"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 4,
        "name": "draw.io",
        "repo": "jgraph/drawio",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; diagramming standard (.drawio/mxGraph format compatibility).",
        "strategy": "compatibility",
        "hanzo_apps": ["whiteboard", "draw", "docs"],
        "hanzo_primitives": ["hanzo/vfs", "hanzo/s3"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 4,
        "name": "Loro",
        "repo": "loro-dev/loro",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; Rust CRDT engine backing Hanzo Memory, Knowledge, Notes, and Journal.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["notes", "journal", "memory", "knowledge"],
        "hanzo_primitives": ["hanzo/base", "hanzo/vfs"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 4,
        "name": "IronCalc",
        "repo": "ironcalc/IronCalc",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); Rust spreadsheet engine backing Hanzo Sheets, Budget, and Finance.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["sheets", "budget", "finance"],
        "hanzo_primitives": ["hanzo/base", "hanzo/ledger"],
        "priority_tier": "P1-core-engine",
    },
    # Category 5: Commerce, business & financial infra
    {
        "category": 5,
        "name": "Hyperswitch",
        "repo": "juspay/hyperswitch",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; Rust multi-PSP payment router complementing Hanzo Payments/Commerce.",
        "strategy": "integration",
        "hanzo_apps": ["payments", "commerce", "billing"],
        "hanzo_primitives": ["hanzo/commerce", "hanzo/billing", "hanzo/kms", "hanzo/ledger"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 5,
        "name": "Chatwoot",
        "repo": "chatwoot/chatwoot",
        "license_spdx": "MIT",
        "license_notes": "OPEN-CORE TRAP (GitHub SPDX=NOASSERTION): Root LICENSE splits enterprise/ directory under proprietary Chatwoot Enterprise License; non-enterprise core is MIT. Exclude enterprise/ completely; Hanzo Support (hanzoai/bot + hanzoai/team) is authoritative.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["support", "crm", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/iam", "hanzo/bot", "hanzo/gateway"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 5,
        "name": "Medusa",
        "repo": "medusajs/medusa",
        "license_spdx": "MIT",
        "license_notes": "OPEN-CORE TRAP (GitHub SPDX=NOASSERTION): Root LICENSE is MIT except Enterprise Edition materials governed by ENTERPRISE-LICENSE.md. Exclude EE modules; Hanzo Commerce (hanzoai/commerce) is authoritative.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["commerce", "pos", "cloud"],
        "hanzo_primitives": ["hanzo/commerce", "hanzo/cloud", "hanzo/iam", "hanzo/billing"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 5,
        "name": "Actual Budget",
        "repo": "actualbudget/actual",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; local-first personal budgeting app; managed hosting + format interop with Hanzo Budget.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["budget", "finance", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/iam", "hanzo/base"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 5,
        "name": "Saleor",
        "repo": "saleor/saleor",
        "license_spdx": "BSD-3-Clause",
        "license_notes": "BSD-3-Clause verified via GitHub SPDX; GraphQL headless commerce engine offered via managed hosting alongside Hanzo Commerce.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["commerce", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/iam", "hanzo/commerce"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 5,
        "name": "TigerBeetle",
        "repo": "tigerbeetle/tigerbeetle",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; high-throughput Zig financial accounting database complementing Hanzo Ledger.",
        "strategy": "integration",
        "hanzo_apps": ["accounting", "treasury", "payments", "billing"],
        "hanzo_primitives": ["hanzo/ledger", "hanzo/billing", "hanzo/cloud"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 5,
        "name": "Formily",
        "repo": "alibaba/formily",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; JSON-schema dynamic form engine for Hanzo Forms and CRM workflows.",
        "strategy": "integration",
        "hanzo_apps": ["forms", "crm", "approvals"],
        "hanzo_primitives": ["hanzo/ui", "hanzo/base"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 5,
        "name": "Frappe Framework",
        "repo": "frappe/frappe",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX (strictly distinct from GPL-3.0 ERPNext which is excluded). Public mirror maintained at hanzoai/frappe.",
        "strategy": "fork",
        "hanzo_apps": ["erp", "crm", "builder"],
        "hanzo_primitives": ["hanzo/base", "hanzo/iam", "hanzo/cloud"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 5,
        "name": "Kill Bill",
        "repo": "killbill/killbill",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; enterprise subscription billing engine; Hanzo Commerce is authoritative.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["billing", "payments", "cloud"],
        "hanzo_primitives": ["hanzo/billing", "hanzo/cloud", "hanzo/ledger"],
        "priority_tier": "P2-interop",
    },
    # Category 6: Personal computing & communication
    {
        "category": 6,
        "name": "LocalSend",
        "repo": "localsend/localsend",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; cross-platform LAN file transfer protocol compatible with Hanzo Drive.",
        "strategy": "compatibility",
        "hanzo_apps": ["drive", "assets"],
        "hanzo_primitives": ["hanzo/vfs", "hanzo/s3"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 6,
        "name": "Home Assistant",
        "repo": "home-assistant/core",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; IoT/home automation hub integrated via Hanzo MCP, Bot, and Flow.",
        "strategy": "integration",
        "hanzo_apps": ["auto", "bot", "integrations"],
        "hanzo_primitives": ["hanzo/mcp", "hanzo/bot", "hanzo/integrations", "hanzo/gateway"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 6,
        "name": "File Browser",
        "repo": "filebrowser/filebrowser",
        "license_spdx": "Apache-2.0",
        "license_notes": "ARCHIVED UPSTREAM (Apache-2.0, isArchived=true): Do not fork or depend on archived runtime; Hanzo Drive (hanzoai/vfs + hanzoai/s3) is our clean-room authoritative implementation.",
        "strategy": "independent-clean-room",
        "hanzo_apps": ["drive", "assets"],
        "hanzo_primitives": ["hanzo/vfs", "hanzo/s3", "hanzo/iam"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 6,
        "name": "Jitsi Meet",
        "repo": "jitsi/jitsi-meet",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; WebRTC video conferencing offered via managed hosting and Team integration.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["team", "stream", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/iam", "hanzo/team"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 6,
        "name": "Zulip",
        "repo": "zulip/zulip",
        "license_spdx": "Apache-2.0",
        "license_notes": "OPEN-CORE AUDIT: Core server and corporate/ code in repo are Apache-2.0; Zulip Cloud and self-hosted mobile push notification tiers have commercial service terms. Hanzo Team (hanzoai/team) is authoritative.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["team", "bot", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/iam", "hanzo/bot", "hanzo/team"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 6,
        "name": "LiveKit",
        "repo": "livekit/livekit",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; real-time WebRTC audio/video/agent media server maintained via hanzoai/livekit.",
        "strategy": "fork",
        "hanzo_apps": ["voice", "stream", "team", "podcast"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/engine", "hanzo/gateway"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 6,
        "name": "Postal",
        "repo": "postalserver/postal",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; Ruby mail delivery server; Hanzo Mail uses Go-native hanzoai/mail (mox) as clean-room authoritative service.",
        "strategy": "independent-clean-room",
        "hanzo_apps": ["mail", "marketing", "campaigns"],
        "hanzo_primitives": ["hanzo/mail", "hanzo/iam", "hanzo/tasks"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 6,
        "name": "Gotify",
        "repo": "gotify/server",
        "license_spdx": "MIT",
        "license_notes": "MIT verified directly in HEAD:LICENSE (GitHub API reports NOASSERTION due to bundled attribution header); lightweight self-hosted notification server.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["monitor", "auto", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/o11y", "hanzo/tasks"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 6,
        "name": "Mailpit",
        "repo": "axllent/mailpit",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; Go SMTP/email testing sandbox for developer workspaces.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["mail", "dev", "cloud"],
        "hanzo_primitives": ["hanzo/mail", "hanzo/dev", "hanzo/cloud"],
        "priority_tier": "P2-interop",
    },
    # Category 7: Productivity, app building & CMS
    {
        "category": 7,
        "name": "Hoppscotch",
        "repo": "hoppscotch/hoppscotch",
        "license_spdx": "MIT",
        "license_notes": "OPEN-CORE AUDIT: Community repo is MIT; Hoppscotch Self-Host Enterprise (SAML/OIDC/audit) is separate commercial offering. Hanzo API + IAM covers enterprise auth.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["api", "dev", "cloud"],
        "hanzo_primitives": ["hanzo/gateway", "hanzo/iam", "hanzo/cloud"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 7,
        "name": "Strapi",
        "repo": "strapi/strapi",
        "license_spdx": "MIT",
        "license_notes": "OPEN-CORE TRAP (GitHub SPDX=NOASSERTION): Root LICENSE is MIT except ee/ directories governed by Strapi Enterprise Edition license. Strictly exclude ee/ directories in any hosted image.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["builder", "publish", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/base", "hanzo/iam", "hanzo/s3"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 7,
        "name": "Bruno",
        "repo": "usebruno/bruno",
        "license_spdx": "MIT",
        "license_notes": "OPEN-CORE AUDIT: Core CLI/app is MIT (verified in HEAD:license.md); Bruno Golden Edition / Pro / Ultimate features are closed-source paid add-ons. Support .bru format compatibility in Hanzo API.",
        "strategy": "compatibility",
        "hanzo_apps": ["api", "dev", "git"],
        "hanzo_primitives": ["hanzo/dev", "hanzo/gateway"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 7,
        "name": "Payload CMS",
        "repo": "payloadcms/payload",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX (Payload Cloud is separate managed hosting). Strong TypeScript CMS for managed hosting on Hanzo Cloud.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["builder", "publish", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/base", "hanzo/s3", "hanzo/iam"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 7,
        "name": "Appsmith",
        "repo": "appsmithorg/appsmith",
        "license_spdx": "Apache-2.0",
        "license_notes": "OPEN-CORE TRAP: Core repo is Apache-2.0, but contains app/client/src/ee enterprise directory. Restrict any managed deployment strictly to Apache-2.0 Community Edition.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["builder", "flow", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/base", "hanzo/iam", "hanzo/integrations"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 7,
        "name": "Super Productivity",
        "repo": "super-productivity/super-productivity",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; personal task/time-tracking client with export compatibility into Hanzo Tasks & Projects.",
        "strategy": "compatibility",
        "hanzo_apps": ["tasks", "projects", "scheduler"],
        "hanzo_primitives": ["hanzo/tasks", "hanzo/calendar"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 7,
        "name": "BookStack",
        "repo": "BookStackApp/BookStack",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; PHP wiki/documentation platform offered via managed hosting; Hanzo Knowledge is authoritative.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["knowledge", "docs", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/iam", "hanzo/search"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 7,
        "name": "Kanboard",
        "repo": "kanboard/kanboard",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; PHP Kanban board offered via managed hosting; Hanzo Projects & Tasks are authoritative.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["projects", "tasks", "cloud"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/tasks", "hanzo/iam"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 7,
        "name": "Rowy",
        "repo": "buildship-ai/rowy",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified directly in HEAD:LICENSE (GitHub API reports NOASSERTION due to copyright header formatting).",
        "strategy": "managed-hosting",
        "hanzo_apps": ["database", "builder", "cloud"],
        "hanzo_primitives": ["hanzo/base", "hanzo/cloud", "hanzo/flow"],
        "priority_tier": "P2-interop",
    },
    # Category 8: Data, analytics & information retrieval
    {
        "category": 8,
        "name": "Apache Superset",
        "repo": "apache/superset",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (ASF); BI visualization layer integrated with Hanzo Insights and Data.",
        "strategy": "integration",
        "hanzo_apps": ["insights", "data", "database"],
        "hanzo_primitives": ["hanzo/o11y", "hanzo/base", "hanzo/iam", "hanzo/cloud"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 8,
        "name": "Milvus",
        "repo": "milvus-io/milvus",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (LF AI & Data); distributed vector database for large-scale semantic retrieval.",
        "strategy": "integration",
        "hanzo_apps": ["search", "memory", "data"],
        "hanzo_primitives": ["hanzo/search", "hanzo/cloud", "hanzo/s3"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 8,
        "name": "DuckDB",
        "repo": "duckdb/duckdb",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; embedded analytical SQL engine for local-first analytics and Parquet/Arrow workloads.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["data", "database", "insights", "notebook"],
        "hanzo_primitives": ["hanzo/base", "hanzo/s3", "hanzo/o11y"],
        "priority_tier": "P0-community",
    },
    {
        "category": 8,
        "name": "Polars",
        "repo": "pola-rs/polars",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; Rust DataFrame engine backing Hanzo Data, Notebook, Accounting, Finance, Budget, and Supply.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["data", "notebook", "accounting", "finance", "budget", "supply"],
        "hanzo_primitives": ["hanzo/base", "hanzo/ml", "hanzo/s3"],
        "priority_tier": "P0-community",
    },
    {
        "category": 8,
        "name": "Qdrant",
        "repo": "qdrant/qdrant",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; Rust vector search engine (Qdrant Cloud is separate managed SaaS).",
        "strategy": "integration",
        "hanzo_apps": ["search", "memory", "knowledge"],
        "hanzo_primitives": ["hanzo/search", "hanzo/cloud", "hanzo/s3"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 8,
        "name": "Apache Arrow",
        "repo": "apache/arrow",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (ASF); zero-copy columnar memory format across Hanzo Data, Notebook, and DataFusion.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["data", "notebook", "database"],
        "hanzo_primitives": ["hanzo/base", "hanzo/s3", "hanzo/ml"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 8,
        "name": "Tantivy",
        "repo": "quickwit-oss/tantivy",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; Rust full-text search engine backing HIP-1147 Hanzo Search and HIP-1441 Hanzo Library (legacy Assets).",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["search", "assets", "knowledge"],
        "hanzo_primitives": ["hanzo/search", "hanzo/s3"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 8,
        "name": "LanceDB",
        "repo": "lancedb/lancedb",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; Rust multimodal vector lakehouse on object storage (S3).",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["search", "memory", "data", "assets"],
        "hanzo_primitives": ["hanzo/s3", "hanzo/search", "hanzo/ml"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 8,
        "name": "Apache DataFusion",
        "repo": "apache/datafusion",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (ASF); Rust SQL query engine backing Hanzo Database, Insights, and Data.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["database", "insights", "data"],
        "hanzo_primitives": ["hanzo/base", "hanzo/o11y", "hanzo/s3"],
        "priority_tier": "P1-core-engine",
    },
    # Category 9: Creative software & graphics engines
    {
        "category": 9,
        "name": "Godot",
        "repo": "godotengine/godot",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; open-source 2D/3D game engine integrated with Hanzo Bot, Dev, and Cloud.",
        "strategy": "integration",
        "hanzo_apps": ["games", "3d", "animate"],
        "hanzo_primitives": ["hanzo/gateway", "hanzo/mcp", "hanzo/s3"],
        "priority_tier": "P0-community",
    },
    {
        "category": 9,
        "name": "Bevy",
        "repo": "bevyengine/bevy",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); Rust ECS engine backing Hanzo 3D, Games, Simulate, and Animate.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["3d", "games", "simulate", "animate"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/s3"],
        "priority_tier": "P0-community",
    },
    {
        "category": 9,
        "name": "Graphite",
        "repo": "GraphiteEditor/Graphite",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; Rust procedural vector/raster engine backing Hanzo Design, Vector, and Whiteboard via public fork hanzoai/graphite.",
        "strategy": "fork",
        "hanzo_apps": ["design", "vector", "whiteboard", "studio"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/s3", "hanzo/gateway"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 9,
        "name": "wgpu",
        "repo": "gfx-rs/wgpu",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); portable Rust WebGPU engine backing Hanzo 3D, Stream, and GUI rendering.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["3d", "stream", "draw", "design"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/engine"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 9,
        "name": "image-rs",
        "repo": "image-rs/image",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); foundational Rust image codec/processing crate.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["image", "photo", "draw", "assets"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/s3"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 9,
        "name": "Vello",
        "repo": "linebender/vello",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); GPU-accelerated 2D Rust renderer backing Hanzo Draw and Whiteboard.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["draw", "whiteboard", "vector", "design"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/ui"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 9,
        "name": "cpal",
        "repo": "RustAudio/cpal",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; cross-platform Rust audio I/O library backing Hanzo Voice, Sound, and DJ.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["voice", "sound", "dj", "podcast"],
        "hanzo_primitives": ["hanzo/engine", "hanzo/gui"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 9,
        "name": "tscircuit",
        "repo": "tscircuit/tscircuit",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; code-first TypeScript PCB/electronics CAD toolchain for AI hardware design.",
        "strategy": "integration",
        "hanzo_apps": ["cad", "dev", "simulate"],
        "hanzo_primitives": ["hanzo/dev", "hanzo/mcp", "hanzo/gateway"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 9,
        "name": "Fontations",
        "repo": "googlefonts/fontations",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); memory-safe Rust font parsing/rendering stack for Hanzo Fonts and Publish.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["fonts", "publish", "brand", "design"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/ui"],
        "priority_tier": "P1-core-engine",
    },
    # Category 10: Cloud, infrastructure & security
    {
        "category": 10,
        "name": "Kubernetes",
        "repo": "kubernetes/kubernetes",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (CNCF); primary container orchestration plane backing Hanzo Cloud and Deploy.",
        "strategy": "integration",
        "hanzo_apps": ["cloud", "deploy", "monitor"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/o11y", "hanzo/kms"],
        "priority_tier": "P0-community",
    },
    {
        "category": 10,
        "name": "Prometheus",
        "repo": "prometheus/prometheus",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (CNCF); metrics scraping and alerting standard integrated with Hanzo Monitor (hanzoai/o11y).",
        "strategy": "integration",
        "hanzo_apps": ["monitor", "insights", "cloud"],
        "hanzo_primitives": ["hanzo/o11y", "hanzo/cloud"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 10,
        "name": "Trivy",
        "repo": "aquasecurity/trivy",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; vulnerability, SBOM, and misconfiguration scanner for Hanzo CI/Deploy pipelines.",
        "strategy": "integration",
        "hanzo_apps": ["deploy", "cloud", "monitor"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/kms", "hanzo/o11y"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 10,
        "name": "Keycloak",
        "repo": "keycloak/keycloak",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (CNCF); OIDC/SAML identity provider for enterprise federation; Hanzo IAM (hanzo.id) remains authoritative.",
        "strategy": "managed-hosting",
        "hanzo_apps": ["cloud", "passwords"],
        "hanzo_primitives": ["hanzo/iam", "hanzo/cloud"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 10,
        "name": "K3s",
        "repo": "k3s-io/k3s",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (CNCF); lightweight Kubernetes distribution for local UDE (hanzo up) and edge nodes.",
        "strategy": "integration",
        "hanzo_apps": ["cloud", "deploy", "dev"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/visor"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 10,
        "name": "Temporal",
        "repo": "temporalio/temporal",
        "license_spdx": "MIT",
        "license_notes": "MIT verified via GitHub SPDX; durable workflow execution engine backing Hanzo Tasks and Flow.",
        "strategy": "integration",
        "hanzo_apps": ["jobs", "auto", "tasks", "approvals"],
        "hanzo_primitives": ["hanzo/tasks", "hanzo/cloud", "hanzo/o11y"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 10,
        "name": "containerd",
        "repo": "containerd/containerd",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (CNCF); OCI container runtime beneath Hanzo Cloud and Visor sandboxes.",
        "strategy": "integration",
        "hanzo_apps": ["cloud", "deploy"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/visor"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 10,
        "name": "gVisor",
        "repo": "google/gvisor",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX (canonical GitHub path redirected to gvisor/gvisor); application kernel powering Hanzo Visor via public fork hanzoai/visor.",
        "strategy": "fork",
        "hanzo_apps": ["deploy", "monitor", "science", "cloud"],
        "hanzo_primitives": ["hanzo/visor", "hanzo/vfs", "hanzo/cloud"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 10,
        "name": "Wasmtime",
        "repo": "bytecodealliance/wasmtime",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 with LLVM-exception (GitHub SPDX reports Apache-2.0); Rust WebAssembly sandbox backing HIP-0528 Hanzo Mods and HIP-1417 Hanzo Browser.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["mods", "browser", "cloud"],
        "hanzo_primitives": ["hanzo/visor", "hanzo/mcp"],
        "priority_tier": "P1-core-engine",
    },
    # Category 11: Scientific computing & engineering
    {
        "category": 11,
        "name": "PyTorch",
        "repo": "pytorch/pytorch",
        "license_spdx": "BSD-3-Clause",
        "license_notes": "BSD-3-Clause verified directly in HEAD:LICENSE (GitHub API reports NOASSERTION due to multi-contributor bundled notices); primary deep learning framework.",
        "strategy": "integration",
        "hanzo_apps": ["train", "research", "science", "eval"],
        "hanzo_primitives": ["hanzo/ml", "hanzo/cloud", "hanzo/s3"],
        "priority_tier": "P0-community",
    },
    {
        "category": 11,
        "name": "scikit-learn",
        "repo": "scikit-learn/scikit-learn",
        "license_spdx": "BSD-3-Clause",
        "license_notes": "BSD-3-Clause verified via GitHub SPDX; classical machine learning library for Hanzo Science and Notebook.",
        "strategy": "integration",
        "hanzo_apps": ["science", "data", "notebook", "eval"],
        "hanzo_primitives": ["hanzo/ml", "hanzo/base"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 11,
        "name": "Candle",
        "repo": "huggingface/candle",
        "license_spdx": "Apache-2.0",
        "license_notes": "Dual Apache-2.0 OR MIT (GitHub SPDX reports Apache-2.0); minimalist Rust ML framework backing Hanzo Models, Train, and Transcribe.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["models", "train", "transcribe", "science"],
        "hanzo_primitives": ["hanzo/engine", "hanzo/ml"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 11,
        "name": "JupyterLab",
        "repo": "jupyterlab/jupyterlab",
        "license_spdx": "BSD-3-Clause",
        "license_notes": "BSD-3-Clause verified via GitHub SPDX; interactive notebook ecosystem integrated with Hanzo Notebook (.ipynb compatibility) and Cloud.",
        "strategy": "integration",
        "hanzo_apps": ["notebook", "science", "research", "data"],
        "hanzo_primitives": ["hanzo/cloud", "hanzo/ml", "hanzo/gateway"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 11,
        "name": "SciPy",
        "repo": "scipy/scipy",
        "license_spdx": "BSD-3-Clause",
        "license_notes": "BSD-3-Clause verified via GitHub SPDX; foundational scientific computing library for Hanzo Science and Simulate.",
        "strategy": "integration",
        "hanzo_apps": ["science", "simulate", "notebook", "research"],
        "hanzo_primitives": ["hanzo/ml", "hanzo/cloud"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 11,
        "name": "SymPy",
        "repo": "sympy/sympy",
        "license_spdx": "BSD-3-Clause",
        "license_notes": "BSD-3-Clause verified directly in HEAD:LICENSE (GitHub API reports NOASSERTION due to LICENSES_BUNDLED.txt); symbolic mathematics engine for formal reasoning and science.",
        "strategy": "integration",
        "hanzo_apps": ["science", "research", "notebook"],
        "hanzo_primitives": ["hanzo/ml", "hanzo/mcp"],
        "priority_tier": "P2-interop",
    },
    {
        "category": 11,
        "name": "MapLibre GL JS",
        "repo": "maplibre/maplibre-gl-js",
        "license_spdx": "BSD-3-Clause",
        "license_notes": "BSD-3-Clause verified directly in HEAD:LICENSE.txt (GitHub API reports NOASSERTION); web vector maps engine. Hanzo also maintains Rust WebGPU sibling fork hanzoai/maplibre-rs for HIP-1470 Hanzo Maps.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["maps", "data"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/ui", "hanzo/s3"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 11,
        "name": "Rapier",
        "repo": "dimforge/rapier",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; Rust 2D/3D physics engine backing HIP-1468 Hanzo Games and HIP-1469 Hanzo Simulate.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["simulate", "games", "3d"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/engine"],
        "priority_tier": "P1-core-engine",
    },
    {
        "category": 11,
        "name": "Truck",
        "repo": "ricosjp/truck",
        "license_spdx": "Apache-2.0",
        "license_notes": "Apache-2.0 verified via GitHub SPDX; pure-Rust B-rep CAD kernel backing HIP-1467 Hanzo CAD.",
        "strategy": "upstream-contribution",
        "hanzo_apps": ["cad", "3d", "simulate"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/vfs"],
        "priority_tier": "P1-core-engine",
    },
]

HIGHEST_PRIORITY_COMMUNITIES: Dict[str, Any] = {
    "disclaimer": (
        "NON-FORECAST DISCLAIMER: Priority community rankings and live GitHub star/fork "
        "counts are point-in-time ecosystem activity signals for integration prioritization "
        "only. They are not revenue, user acquisition, conversion, or market-share forecasts."
    ),
    "communities": [
        {
            "rank": 1,
            "name": "OpenClaw",
            "repo": "openclaw/openclaw",
            "rationale": "Fastest-growing permissive personal/autonomous AI agent community; direct gateway, MCP, and Bot alignment.",
        },
        {
            "rank": 2,
            "name": "OpenCode",
            "repo": "anomalyco/opencode",
            "rationale": "Leading permissive terminal coding-agent community; direct fit with api.hanzo.ai and Hanzo Dev.",
        },
        {
            "rank": 3,
            "name": "Ollama",
            "repo": "ollama/ollama",
            "rationale": "Ubiquitous local model distribution ecosystem for Zen open-weight models and hybrid local/cloud routing.",
        },
        {
            "rank": 4,
            "name": "LangChain",
            "repo": "langchain-ai/langchain",
            "rationale": "Broad enterprise AI developer graph for Hanzo Gateway, O11y tracing, and MCP tool integration.",
        },
        {
            "rank": 5,
            "name": "llama.cpp",
            "repo": "ggml-org/llama.cpp",
            "rationale": "Foundational local CPU/Metal/CUDA inference engine for desktop and edge Zen model execution.",
        },
        {
            "rank": 6,
            "name": "vLLM",
            "repo": "vllm-project/vllm",
            "rationale": "Standard high-throughput GPU serving engine for api.hanzo.ai production inference clusters.",
        },
        {
            "rank": 7,
            "name": "Excalidraw",
            "repo": "excalidraw/excalidraw",
            "rationale": "Massive developer and product diagramming community with strong AI diagram-generation leverage.",
        },
        {
            "rank": 8,
            "name": "Typst",
            "repo": "typst/typst",
            "rationale": "Modern Rust publishing and technical typesetting ecosystem powering Hanzo Publish and Legal.",
        },
        {
            "rank": 9,
            "name": "Tauri",
            "repo": "tauri-apps/tauri",
            "rationale": "Primary Rust native desktop/mobile shell community for lightweight cross-platform AI apps.",
        },
        {
            "rank": 10,
            "name": "Godot & Bevy",
            "repo": "godotengine/godot",
            "rationale": "Largest permissive game and 3D simulation communities (paired with Bevy Rust ECS in Hanzo 3D/Games).",
        },
        {
            "rank": 11,
            "name": "DuckDB & Polars",
            "repo": "duckdb/duckdb",
            "rationale": "Modern local-first analytical SQL and Rust DataFrame communities powering Hanzo Data, Finance, and Notebook.",
        },
        {
            "rank": 12,
            "name": "Kubernetes & PyTorch",
            "repo": "kubernetes/kubernetes",
            "rationale": "Core cloud infrastructure and AI training ecosystems grounding Hanzo Cloud, Deploy, and Train.",
        },
    ],
}

COMMERCIAL_GAPS: List[Dict[str, Any]] = [
    {
        "name": "AI bookkeeping",
        "rationale": "No permissive modern double-entry AI-native bookkeeping suite with automated bank feeds, reconciliation, tax categorization, and audit trails exists (ERPNext is GPL-3.0).",
        "hanzo_apps": ["accounting", "finance"],
        "hanzo_primitives": ["hanzo/ledger", "hanzo/base", "hanzo/gateway"],
    },
    {
        "name": "CRM",
        "rationale": "Permissive AI-native CRM with unified pipeline, email/call enrichment, revenue intelligence, and multi-tenant IAM does not exist without AGPL/EE lock-in.",
        "hanzo_apps": ["crm", "sales", "contacts"],
        "hanzo_primitives": ["hanzo/base", "hanzo/tasks", "hanzo/bot", "hanzo/mail"],
    },
    {
        "name": "ERP",
        "rationale": "Dominant open-source ERP (ERPNext) is GPL-3.0; enterprise-grade permissive ERP unifying inventory, procurement, accounting, and compliance requires original Hanzo engineering.",
        "hanzo_apps": ["erp", "supply", "company"],
        "hanzo_primitives": ["hanzo/base", "hanzo/commerce", "hanzo/ledger", "hanzo/tasks"],
    },
    {
        "name": "Payroll",
        "rationale": "Multi-jurisdiction tax filing, benefits deductions, compliance ledgers, and automated disbursement have no viable permissive OSS foundation.",
        "hanzo_apps": ["hr", "payments", "accounting"],
        "hanzo_primitives": ["hanzo/ledger", "hanzo/commerce", "hanzo/kms", "hanzo/iam"],
    },
    {
        "name": "eSign",
        "rationale": "Cryptographically verifiable, audit-trailed electronic signature and contract execution workflows (DocuSign-class) lack a permissive full-stack open-source standard.",
        "hanzo_apps": ["sign", "legal", "pdf"],
        "hanzo_primitives": ["hanzo/kms", "hanzo/iam", "hanzo/s3"],
    },
    {
        "name": "Project management",
        "rationale": "Modern Linear/Jira-class project management with native agent task execution is dominated by AGPL/EE products (Plane); Kanboard is legacy PHP.",
        "hanzo_apps": ["projects", "tasks", "approvals"],
        "hanzo_primitives": ["hanzo/tasks", "hanzo/base", "hanzo/iam"],
    },
    {
        "name": "DAW",
        "rationale": "No permissive full-featured digital audio workstation exists (Audacity is GPL-3.0, Ardour is GPL); requires original Rust audio graph engineering over cpal/soundcraft.",
        "hanzo_apps": ["sound", "podcast"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/engine", "hanzo/s3"],
    },
    {
        "name": "Film",
        "rationale": "No permissive non-linear video editor and compositing suite exists (Blender/Kdenlive/Shotcut are GPL); requires original GPU-native timeline engineering (filmcraft/effectcraft).",
        "hanzo_apps": ["film", "effects", "clips"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/engine", "hanzo/s3"],
    },
    {
        "name": "DJ",
        "rationale": "No permissive real-time stem-separation, beat-sync, and live performance DJ software exists (Mixxx is GPL-2.0); requires original low-latency Rust audio engineering.",
        "hanzo_apps": ["dj", "sound"],
        "hanzo_primitives": ["hanzo/gui", "hanzo/engine"],
    },
    {
        "name": "Health",
        "rationale": "Personal and clinical health-record intelligence (HIPAA/local-first biometric aggregation, wearable synthesis, longitudinal care records) lacks a permissive consumer-grade OSS suite; reserved as a dedicated post-initial vertical.",
        "hanzo_apps": ["journal", "data"],
        "hanzo_primitives": ["hanzo/base", "hanzo/kms", "hanzo/iam", "hanzo/gateway"],
    },
]

EXCLUDED_PROJECTS_SPEC: List[Dict[str, Any]] = [
    {
        "name": "n8n",
        "repo": "n8n-io/n8n",
        "license_spdx": "Sustainable-Use-License-1.0",
        "license_class": "source-available-sul",
        "exclusion_reason": "Sustainable Use License (SUL) + proprietary n8n Enterprise License; non-OSI source-available license prohibiting hosted commercial SaaS/resale.",
        "hanzo_alternative_apps": ["flow", "auto", "integrations"],
    },
    {
        "name": "Blender",
        "repo": "blender/blender",
        "license_spdx": "GPL-3.0-or-later",
        "license_class": "copyleft",
        "exclusion_reason": "Strong copyleft (GPL-2.0/GPL-3.0-or-later); incompatible with Hanzo's permissive MIT/BSD/Apache-2.0 core requirement.",
        "hanzo_alternative_apps": ["3d", "animate", "film"],
    },
    {
        "name": "ComfyUI",
        "repo": "Comfy-Org/ComfyUI",
        "license_spdx": "GPL-3.0",
        "license_class": "copyleft",
        "exclusion_reason": "Strong copyleft (GPL-3.0); excluded from permissive distribution; Hanzo Studio & Flow provide permissive graph workflows.",
        "hanzo_alternative_apps": ["studio", "flow", "image"],
    },
    {
        "name": "Audacity",
        "repo": "audacity/audacity",
        "license_spdx": "GPL-3.0",
        "license_class": "copyleft",
        "exclusion_reason": "Strong copyleft (GPL-3.0); excluded in favor of permissive Rust audio stack (cpal + soundcraft).",
        "hanzo_alternative_apps": ["sound", "podcast"],
    },
    {
        "name": "Krita",
        "repo": "KDE/krita",
        "license_spdx": "GPL-3.0",
        "license_class": "copyleft",
        "exclusion_reason": "Strong copyleft (GPL-3.0); excluded in favor of permissive Rust graphics engines (Graphite, Vello, photocraft).",
        "hanzo_alternative_apps": ["draw", "image", "design"],
    },
    {
        "name": "Penpot",
        "repo": "penpot/penpot",
        "license_spdx": "MPL-2.0",
        "license_class": "weak-copyleft",
        "exclusion_reason": "File-level copyleft (MPL-2.0); outside Hanzo's strict MIT/BSD/Apache-2.0 permissive gate; Hanzo Design uses Apache-2.0 foundations.",
        "hanzo_alternative_apps": ["design", "vector", "brand"],
    },
    {
        "name": "ERPNext",
        "repo": "frappe/erpnext",
        "license_spdx": "GPL-3.0",
        "license_class": "copyleft",
        "exclusion_reason": "Strong copyleft (GPL-3.0), unlike the MIT-licensed Frappe framework; excluded from permissive commercial core.",
        "hanzo_alternative_apps": ["erp", "accounting", "supply"],
    },
    {
        "name": "AppFlowy",
        "repo": "AppFlowy-IO/AppFlowy",
        "license_spdx": "AGPL-3.0",
        "license_class": "copyleft",
        "exclusion_reason": "Network copyleft (AGPL-3.0); excluded in favor of MIT Loro CRDT + Hanzo Notes/Knowledge.",
        "hanzo_alternative_apps": ["notes", "knowledge", "docs"],
    },
    {
        "name": "Cal.com",
        "repo": "calcom/cal.com",
        "license_spdx": "MIT core / proprietary EE",
        "license_class": "open-core",
        "exclusion_reason": "The canonical calcom/cal.diy repository has an MIT core with a proprietary ee/commercial boundary; excluded pending package-level license review while Hanzo Calendar maintains an independent implementation.",
        "hanzo_alternative_apps": ["calendar", "booking", "scheduler"],
    },
    {
        "name": "Immich",
        "repo": "immich-app/immich",
        "license_spdx": "AGPL-3.0",
        "license_class": "copyleft",
        "exclusion_reason": "Network copyleft (AGPL-3.0); excluded in favor of Apache-2.0 Hanzo Photo/Library/Drive.",
        "hanzo_alternative_apps": ["photo", "assets", "drive"],
    },
    {
        "name": "Plane",
        "repo": "makeplane/plane",
        "license_spdx": "AGPL-3.0",
        "license_class": "copyleft",
        "exclusion_reason": "Network copyleft (AGPL-3.0) + proprietary ee/ commercial edition; excluded in favor of MIT Hanzo Projects & Tasks.",
        "hanzo_alternative_apps": ["projects", "tasks"],
    },
    {
        "name": "Zed",
        "repo": "zed-industries/zed",
        "license_spdx": "GPL-3.0 / AGPL-3.0",
        "license_class": "copyleft",
        "exclusion_reason": "Editor is GPL-3.0 and collaboration server is AGPL-3.0 (only GPUI is Apache-2.0); Hanzo Editor uses Apache-2.0 Lapce fork.",
        "hanzo_alternative_apps": ["editor", "dev"],
    },
    {
        "name": "Open WebUI",
        "repo": "open-webui/open-webui",
        "license_spdx": "Open-WebUI-License",
        "license_class": "restricted-commercial",
        "exclusion_reason": "Non-OSI Open WebUI License adds proprietary branding/attribution restrictions for >50 users; Hanzo Chat (MIT) is authoritative.",
        "hanzo_alternative_apps": ["chat", "models"],
    },
]

# Sibling public mirrors/forks in hanzoai that are non-fork GitHub repos or Rust siblings
PUBLIC_HANZO_MIRRORS: Dict[str, str] = {
    "frappe/frappe": "hanzoai/frappe",
    "livekit/livekit": "hanzoai/livekit",
    "maplibre/maplibre-gl-js": "hanzoai/maplibre-rs",
}
KNOWN_OPEN_CORE_PATHS: Dict[str, List[str]] = {
    "infiniflow/ragflow": ["build_ee.sh"],
    "chatwoot/chatwoot": ["enterprise/"],
    "medusajs/medusa": ["ENTERPRISE-LICENSE.md"],
    "appsmithorg/appsmith": ["app/client/src/ee/"],
}
OPEN_CORE_REVIEW: Dict[str, Dict[str, List[str]]] = {
    "infiniflow/ragflow": {"packages": ["enterprise build output"], "services": []},
    "ueberdosis/tiptap": {
        "packages": ["Tiptap Pro", "Tiptap Cloud", "Collaboration", "AI commercial extensions", "packages/ai-toolkit"],
        "services": ["Tiptap Cloud"],
    },
    "dream-num/univer": {"packages": ["Univer Pro"], "services": []},
    "chatwoot/chatwoot": {"packages": ["enterprise/**"], "services": []},
    "medusajs/medusa": {"packages": ["Enterprise Edition modules"], "services": []},
    "zulip/zulip": {"packages": [], "services": ["Zulip Cloud", "self-hosted mobile push notification tiers"]},
    "hoppscotch/hoppscotch": {"packages": [], "services": ["Hoppscotch Self-Host Enterprise"]},
    "strapi/strapi": {"packages": ["**/ee/**"], "services": []},
    "usebruno/bruno": {"packages": ["Bruno Golden Edition", "Bruno Pro", "Bruno Ultimate"], "services": []},
    "appsmithorg/appsmith": {"packages": ["app/client/src/ee/**"], "services": []},
}


def run_graphql(query: str) -> Dict[str, Any]:
    proc = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={query}"],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    if payload.get("errors"):
        raise RuntimeError(f"GitHub GraphQL errors: {payload['errors']}")
    return payload["data"]


def fetch_public_hanzo_forks() -> Dict[str, str]:
    """Return mapping of lowercase upstream nameWithOwner -> public hanzoai/<repo> fork."""
    forks: Dict[str, str] = {}
    cursor: Optional[str] = None
    while True:
        after = f', after: "{cursor}"' if cursor else ""
        q = f"""query {{
          organization(login: "hanzoai") {{
            repositories(first: 100, privacy: PUBLIC{after}) {{
              pageInfo {{ hasNextPage endCursor }}
              nodes {{
                nameWithOwner
                isFork
                parent {{ nameWithOwner }}
              }}
            }}
          }}
        }}"""
        data = run_graphql(q)
        conn = data["organization"]["repositories"]
        for node in conn["nodes"]:
            if node.get("isFork") and node.get("parent"):
                parent_slug = node["parent"]["nameWithOwner"].lower()
                forks[parent_slug] = node["nameWithOwner"]
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]
    return forks


def fetch_repos_batch(slugs: List[str], batch_size: int = 33) -> Dict[str, Dict[str, Any]]:
    """Fetch live metadata for a list of owner/repo slugs in minimal batched GraphQL calls."""
    results: Dict[str, Dict[str, Any]] = {}
    for start in range(0, len(slugs), batch_size):
        batch = slugs[start : start + batch_size]
        fields = []
        for idx, slug in enumerate(batch):
            owner, name = slug.split("/", 1)
            fields.append(
                f'''r{idx}: repository(owner: "{owner}", name: "{name}") {{
                  nameWithOwner
                  stargazerCount
                  forkCount
                  isArchived
                  pushedAt
                  primaryLanguage {{ name }}
                  licenseInfo {{ spdxId name }}
                  defaultBranchRef {{
                    name
                    target {{ oid }}
                  }}
                  eeDir: object(expression: "HEAD:ee") {{ __typename }}
                  entDir: object(expression: "HEAD:enterprise") {{ __typename }}
                  appClientEe: object(expression: "HEAD:app/client/src/ee") {{ __typename }}
                  entLicense: object(expression: "HEAD:ENTERPRISE-LICENSE.md") {{ __typename }}
                  buildEe: object(expression: "HEAD:build_ee.sh") {{ __typename }}
                }}'''
            )
        data = run_graphql("query {\n" + "\n".join(fields) + "\n}")
        for idx, slug in enumerate(batch):
            node = data.get(f"r{idx}")
            if node is None:
                raise RuntimeError(f"Repository not found via GitHub API: {slug}")
            results[slug] = node
    return results


def offline_target_metadata(target: Dict[str, Any]) -> Dict[str, Any]:
    signals = target.get("open_core_signals") or KNOWN_OPEN_CORE_PATHS.get(target["repo"], [])
    return {
        **target,
        "nameWithOwner": target["canonical_repo"],
        "isArchived": target["is_archived"],
        "stargazerCount": target["stars_live"],
        "forkCount": target["forks_live"],
        "pushedAt": target["pushed_at"],
        "primaryLanguage": {"name": target["primary_language"]},
        "eeDir": "ee/" in signals,
        "entDir": "enterprise/" in signals,
        "appClientEe": "app/client/src/ee/" in signals,
        "entLicense": "ENTERPRISE-LICENSE.md" in signals,
        "buildEe": "build_ee.sh" in signals,
        "licenseInfo": {"spdxId": target["github_license_spdx"]},
        "defaultBranchRef": {
            "name": target["default_branch"],
            "target": {"oid": target["head_sha"]},
        },
    }


def build_registry(previous: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    app_catalog = json.loads(APP_CATALOG_PATH.read_text(encoding="utf-8"))
    valid_app_ids = canonical_app_ids(app_catalog)

    target_slugs = [t["repo"] for t in TARGETS_SPEC]
    excluded_slugs = [e["repo"] for e in EXCLUDED_PROJECTS_SPEC]

    if previous is None:
        print(f"Fetching live GitHub metadata for {len(target_slugs)} targets...", file=sys.stderr)
        live_targets = fetch_repos_batch(target_slugs, batch_size=33)
        print(f"Fetching live GitHub metadata for {len(excluded_slugs)} excluded projects...", file=sys.stderr)
        live_excluded = fetch_repos_batch(excluded_slugs, batch_size=20)
        print("Discovering existing public hanzoai/* forks...", file=sys.stderr)
        public_forks = fetch_public_hanzo_forks()
    else:
        live_targets = {
            target["repo"]: offline_target_metadata(target)
            for target in previous["targets"]
        }
        live_excluded = {}
        for excluded in previous["excluded_projects"]:
            live_excluded[excluded["repo"]] = {
                **excluded,
                "nameWithOwner": excluded["canonical_repo"],
                "stargazerCount": excluded["stars_live"],
                "licenseInfo": {"spdxId": excluded["github_license_spdx"]},
            }
        public_forks = {
            t["canonical_repo"].lower(): t["existing_hanzo_fork"]
            for t in previous["targets"]
            if t.get("existing_hanzo_fork")
            and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", t["existing_hanzo_fork"])
        }
        print("Rebuilding from the committed registry metadata (--offline).", file=sys.stderr)

    cat_names = {c["id"]: c["name"] for c in CATEGORIES}
    targets_out: List[Dict[str, Any]] = []

    for number, spec in enumerate(TARGETS_SPEC, start=1):
        slug = spec["repo"]
        live = live_targets[slug]
        canonical_repo = live["nameWithOwner"]
        branch_ref = live.get("defaultBranchRef") or {}
        head_sha = (branch_ref.get("target") or {}).get("oid") or ""
        default_branch = branch_ref.get("name") or "main"
        github_spdx = (live.get("licenseInfo") or {}).get("spdxId") or "NONE"
        primary_lang = (live.get("primaryLanguage") or {}).get("name") or "Unknown"

        ee_signals = []
        if live.get("eeDir"):
            ee_signals.append("ee/")
        if live.get("entDir"):
            ee_signals.append("enterprise/")
        if live.get("appClientEe"):
            ee_signals.append("app/client/src/ee/")
        if live.get("entLicense"):
            ee_signals.append("ENTERPRISE-LICENSE.md")
        if live.get("buildEe"):
            ee_signals.append("build_ee.sh")

        existing_fork = (
            public_forks.get(canonical_repo.lower())
            or public_forks.get(slug.lower())
            or PUBLIC_HANZO_MIRRORS.get(slug)
        )

        mapped_apps = canonical_apps(spec["hanzo_apps"], app_catalog)
        bad_apps = [a for a in mapped_apps if a not in valid_app_ids]
        if bad_apps:
            raise ValueError(f"Target {slug} references unknown app-catalog IDs: {bad_apps}")

        review = OPEN_CORE_REVIEW.get(slug, {"packages": [], "services": []})
        open_core = bool(ee_signals) or "OPEN-CORE" in spec["license_notes"].upper() or slug in OPEN_CORE_REVIEW
        manual_review = github_spdx == "NOASSERTION" or open_core
        archived = bool(live["isArchived"])
        entry: Dict[str, Any] = {
            "number": number,
            "category": spec["category"],
            "category_name": cat_names[spec["category"]],
            "name": spec["name"],
            "repo": slug,
            "canonical_repo": canonical_repo,
            "license_spdx": spec["license_spdx"],
            "github_license_spdx": github_spdx,
            "license_notes": spec["license_notes"],
            "open_core_signals": ee_signals,
            "license_boundary": {
                "classification": "open-core" if open_core else "permissive-repository",
                "repository_evidence": "github-spdx" if github_spdx != "NOASSERTION" else "head-license-file",
                "license_file": (
                    {
                        **LICENSE_FILE_EVIDENCE[slug],
                        "url": f"https://github.com/{slug}/blob/{head_sha}/{LICENSE_FILE_EVIDENCE[slug]['path']}",
                        "verified_at": "2026-11-29",
                    }
                    if github_spdx == "NOASSERTION" and slug in LICENSE_FILE_EVIDENCE else None
                ),
                "excluded_paths": ee_signals,
                "package_review": review["packages"],
                "service_review": review["services"],
                "manual_review_required": manual_review,
                "transitive_dependencies": "unverified",
                "assets": "unverified",
                "model_weights": "unverified"
            },
            "qualification_status": "historical-reference" if archived else "repository-only",
            "dependency_status": (
                "historical-only" if archived
                else "do-not-depend" if spec["strategy"] == "independent-clean-room"
                else "candidate"
            ),
            "hosting_qualification": (
                {
                    "status": "unqualified",
                    "iam": "unverified",
                    "tenant_isolation": "unverified",
                    "storage_persistence": "unverified",
                    "backup_restore": "unverified",
                    "license_boundary": "unverified",
                    "metering": "unverified",
                    "operational_acceptance": "unverified",
                    "acceptance_receipt": None,
                }
                if spec["strategy"] == "managed-hosting" else None
            ),
            "shipping_qualified": False,
            "stars_live": int(live["stargazerCount"]),
            "forks_live": int(live["forkCount"]),
            "default_branch": default_branch,
            "head_sha": head_sha,
            "pushed_at": live["pushedAt"],
            "is_archived": bool(live["isArchived"]),
            "primary_language": primary_lang,
            "existing_hanzo_fork": existing_fork,
            "strategy": spec["strategy"],
            "hanzo_apps": mapped_apps,
            "hanzo_primitives": spec["hanzo_primitives"],
            "priority_tier": spec["priority_tier"],
            "evaluation_weights": dict(EVALUATION_WEIGHTS),
        }
        targets_out.append(entry)

    excluded_out: List[Dict[str, Any]] = []
    for spec in EXCLUDED_PROJECTS_SPEC:
        live = live_excluded[spec["repo"]]
        excluded_out.append(
            {
                "name": spec["name"],
                "repo": spec["repo"],
                "canonical_repo": live["nameWithOwner"],
                "license_spdx": spec["license_spdx"],
                "github_license_spdx": (live.get("licenseInfo") or {}).get("spdxId") or "NONE",
                "license_class": spec["license_class"],
                "stars_live": int(live["stargazerCount"]),
                "exclusion_reason": spec["exclusion_reason"],
                "hanzo_alternative_apps": canonical_apps(spec["hanzo_alternative_apps"], app_catalog),
            }
        )

    categories_out = [
        {"id": c["id"], "name": c["name"], "target_count": 9} for c in CATEGORIES
    ]
    gaps_out = []
    for gap in COMMERCIAL_GAPS:
        item = dict(gap)
        rationale = item["rationale"]
        item["rationale"] = rationale if rationale.startswith("Research hypothesis:") else f"Research hypothesis: {rationale}"
        item["evidence_status"] = "research-required"
        item["hanzo_apps"] = canonical_apps(gap["hanzo_apps"], app_catalog)
        gaps_out.append(item)

    boundaries = [t for t in targets_out if t["license_boundary"]["classification"] == "open-core"]
    manual_reviews = [t for t in targets_out if t["license_boundary"]["manual_review_required"]]
    summary = {
        "scope": "Point-in-time upstream activity signals; not Hanzo users, unique people, adoption, or revenue.",
        "stars_total": sum(t["stars_live"] for t in targets_out),
        "forks_total": sum(t["forks_live"] for t in targets_out),
        "license_distribution": dict(sorted(Counter(t["license_spdx"] for t in targets_out).items())),
        "strategy_distribution": dict(sorted(Counter(t["strategy"] for t in targets_out).items())),
        "priority_distribution": dict(sorted(Counter(t["priority_tier"] for t in targets_out).items())),
        "language_distribution": dict(sorted(Counter(t["primary_language"] for t in targets_out).items())),
        "rust_projects": sum(t["primary_language"] == "Rust" for t in targets_out),
        "open_core_boundary_count": len(boundaries),
        "manual_license_review_count": len(manual_reviews),
        "manual_license_review_repos": sorted(t["repo"] for t in manual_reviews),
        "archived_count": sum(t["is_archived"] for t in targets_out),
        "superseded_upstream_count": sum(t["dependency_status"] == "do-not-depend" for t in targets_out),
        "managed_hosting_candidates": sum(t["strategy"] == "managed-hosting" for t in targets_out),
        "managed_hosting_qualified_count": sum(
            t["hosting_qualification"] is not None and t["hosting_qualification"]["status"] == "qualified"
            for t in targets_out
        ),
        "shipping_qualified_count": sum(t["shipping_qualified"] for t in targets_out)
    }

    return {
        "schema_version": "1.1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_hip": "HIP-1418",
        "total_targets": len(targets_out),
        "categories_count": len(categories_out),
        "targets_per_category": 9,
        "thesis": THESIS,
        "policy": {
            "no_competing_forks_directive": (
                "Do not create 99 competing implementations simply to match the number "
                "of upstream projects. Preserve existing Hanzo architecture and "
                "authoritative services."
            ),
            "eligible_licenses": ["MIT", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0"],
            "qualification_scope": "Repository license evidence only; transitive dependencies, assets, and model weights require separate qualification before shipping or hosting.",
            "application_ownership": ownership(app_catalog),
            "preferred_systems_language": "Rust",
            "allowed_strategies": [
                "upstream-contribution",
                "integration",
                "managed-hosting",
                "compatibility",
                "fork",
                "independent-clean-room",
            ],
        },
        "evaluation_criteria": {
            "weights": dict(EVALUATION_WEIGHTS),
            "dimensions": {
                "commercial_ai": "Leverage for api.hanzo.ai inference, agents, MCP, billing, and enterprise monetization.",
                "community": "Developer/user community scale, velocity, and ecosystem pull.",
                "technical_fit": "Architecture quality, Rust/systems performance fit, and permissive license cleanliness.",
                "cross_product_leverage": "Shared utility across multiple HIP-1418 Hanzo apps and primitives.",
                "integration_feasibility": "Clean API/protocol/embedding boundary without maintaining a divergent fork.",
            },
        },
        "highest_priority_communities": HIGHEST_PRIORITY_COMMUNITIES,
        "categories": categories_out,
        "targets": targets_out,
        "summary": summary,
        "commercial_gaps": gaps_out,
        "excluded_projects": excluded_out,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_PATH,
        help="Path to write oss-ecosystem-targets.json (default: repo root)",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Rebuild mappings and derived counts from committed metadata without GitHub calls",
    )
    args = parser.parse_args()

    previous = json.loads(OUTPUT_PATH.read_text(encoding="utf-8")) if args.offline else None
    registry = build_registry(previous)
    args.output.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"Wrote {args.output} ({registry['total_targets']} targets across "
        f"{registry['categories_count']} categories, "
        f"{len(registry['commercial_gaps'])} commercial gaps, "
        f"{len(registry['excluded_projects'])} excluded projects)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
