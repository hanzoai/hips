#!/usr/bin/env python3
"""Master Capability Registry discovery generator and CI drift gate.

Reconciles Hanzo's 11 technical layers (L01..L11), 6 customer-facing systems
(S01..S06), public /v1/* OpenAPI surface, CLI command tree, 19 canonical MCP
tools + catalog services, 99-app catalog (app-catalog.json), verified public
hanzoai/* repositories, and the full HIP corpus (HIPs/*.md) into one canonical
public projection: `capabilities.json`.

Usage:
    python3 scripts/discover-capabilities.py          # discover & write capabilities.json
    python3 scripts/discover-capabilities.py --check  # CI drift gate (offline-safe, exits 1 on error)
    python3 scripts/discover-capabilities.py --list   # list all drift-gate check codes
    python3 scripts/discover-capabilities.py --root DIR  # target scratch repo copy (self-tests)

Design invariants:
  * Reconciles with `hanzoai/openapi/capabilities.yaml` (via HANZO_CAPABILITIES)
    and `scripts/coverage.py` -- never creates a second competing capability
    authority.
  * Public projection ONLY (HIP-0135): refuses private-org repository slugs and
    internal/operator endpoints (`/v1/admin`, `/internal`, `/debug`).
  * Zero hardcoded placeholder counts: every number in `coverage_metrics` is
    machine-derived from the actual sources on disk.
  * Atomic refusal: nothing is written unless every check passes.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# Ensure sibling module imports work whether executed via `python3 scripts/...` or imported
_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from app_marketing_specs import (  # noqa: E402
    APP_MARKETING_SPECS,
    CO_CREATION_CONTRIBUTION_TYPES,
    CO_CREATION_DISCLOSURE,
    CO_CREATION_PROGRAM,
    CORE_SYSTEM_DEFS,
    EXTERNAL_STANDARD_DEFS,
    EXTERNAL_STANDARDS_DISCLAIMER,
    FAMILIAR_ALTERNATIVES_NOTE,
    MARKETING_SCHEMA_VERSION,
    SUITE_SPECS,
)
from ecosystem import find_forbidden_catalog_terms  # noqa: E402

SCHEMA_VERSION = "1.1.0"

REQUIRED_EXTERNAL_STANDARDS = (
    "mcp",
    "openapi",
    "w3c",
    "ietf",
    "openssf",
    "oci",
    "cncf",
    "onnx",
    "webassembly",
)

CHECKS: list[tuple[str, str]] = [
    ("CAP001", "capabilities.json missing, invalid JSON, or missing required top-level fields"),
    ("CAP002", "layers must be the exact canonical 11 layers L01..L11 without duplicates"),
    ("CAP003", "systems must be the exact canonical 6 systems S01..S06 with addressed_categories disclaimer"),
    ("CAP004", "duplicate capability ID or malformed capability entry"),
    ("CAP005", "HIP reference does not resolve to any file in HIPs/"),
    ("CAP006", "app reference does not exist in app-catalog.json"),
    ("CAP007", "an app in app-catalog.json is not mapped to any capability"),
    ("CAP008", "a public capability in openapi/capabilities.yaml is missing from capabilities.json"),
    ("CAP009", "public projection boundary violated (private org/repo or internal/admin API prefix)"),
    ("CAP010", "coverage_metrics disagrees with machine-derived corpus/registry counts"),
    ("CAP011", "layer or system capability lists disagree with capability assignments"),
    ("CAP012", "snapshot_commits missing or contains invalid commit SHA"),
    ("CAP013", "core_systems or external_standards missing, unverified, or violates interoperable_target_only"),
    ("CAP014", "app-marketing-catalog.json missing, malformed, or drifted from app-catalog.json / HIPs/"),
    ("CAP015", "app-catalog.json or app-marketing-catalog.json contains retired/forbidden terms, AGPL/GPL claims, or private-org leaks"),
]

EXCLUDED_OPERATOR_DOORS = ("admin", "plugins")
PRIVATE_REPO_PREFIXES = ("hanzo-inc/", "lux-private/", "luxfi-private/")
PRIVATE_HANZOAI_REPOS = {
    "hanzoai/captable",
    "hanzoai/esign",
    "hanzoai/memory",
    "hanzoai/git",
    "hanzoai/auto",
    "hanzoai/marketing",
    "hanzoai/treasury",
    "hanzoai/blog",
    "hanzoai/ledger",
    "hanzoai/crm",
    "hanzoai/crm-v1",
    "hanzoai/analytics",
    "hanzoai/integrations",
    "hanzoai/platform",
    "hanzoai/studio-desktop",
    "hanzoai/studio-frontend",
    "hanzoai/studio-v1",
    "hanzoai/studio-next",
}
INTERNAL_PATH_PREFIXES = ("/v1/admin", "/internal", "/_internal", "/debug")
FORBIDDEN_NONCANONICAL_PREFIXES = (
    "/__local",
    "/__cloud",
    "/1",
    "/api",
    "/v1/identity",
    "/v1/secrets",
    "/v1/decisions",
    "/v2",
)
VALID_STATUSES = {"production", "beta", "research", "planned"}
HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}

# ---------------------------------------------------------------------------
# Canonical 11 Technical Layers (L01..L11)
# ---------------------------------------------------------------------------
LAYER_DEFS: list[dict[str, Any]] = [
    {
        "id": "L01",
        "name": "Sovereign Compute, Hardware & Network Fabric",
        "description": (
            "Isolated execution sandboxes (Visor), BYO and managed compute fleets, "
            "linked nodes and devices, zero-trust overlay networking, ingress, "
            "gateway, DNS, Cloudflare edge, and sovereign L1 / Web3 chain relays."
        ),
        "systems": ["S06"],
        "core_hips": ["HIP-0024", "HIP-0053", "HIP-0121", "HIP-0123", "HIP-1172", "HIP-1173", "HIP-1325", "HIP-1343"],
    },
    {
        "id": "L02",
        "name": "Identity, Access, Secrets & Trust",
        "description": (
            "Unified IAM (hanzo.id), caller accounts, RBAC/ABAC authorization, "
            "KMS/Vault secret custody, security posture, entitlements, tamper-evident "
            "audit trails, compliance, trust centre, risk scoring, validators, wallets, "
            "and team/org boundaries."
        ),
        "systems": ["S06", "S05"],
        "core_hips": ["HIP-0005", "HIP-0026", "HIP-0118", "HIP-0136", "HIP-0519", "HIP-0527", "HIP-1103", "HIP-1134"],
    },
    {
        "id": "L03",
        "name": "Data, Storage & Knowledge Substrate",
        "description": (
            "Hosted backend records (Base), S3 object storage, Space VFS, KV stores, "
            "temporal entity graphs, full-text and vector search, indexing, knowledge "
            "bases, catalogs, taxonomies, sync, web crawling, web search, and data provisioning."
        ),
        "systems": ["S01", "S06"],
        "core_hips": ["HIP-1104", "HIP-1147", "HIP-1165", "HIP-1198", "HIP-1260", "HIP-1324", "HIP-1337", "HIP-1342"],
    },
    {
        "id": "L04",
        "name": "Messaging, Streams & Durable Execution",
        "description": (
            "Durable workflow execution (Tasks), JetStream PubSub, Kafka and AMQP wire "
            "translators, message queues, Flow canvas orchestration, Auto event triggers, "
            "notifications, email, telephony, webhooks, channels, destinations, and "
            "external provider connectors."
        ),
        "systems": ["S02"],
        "core_hips": ["HIP-0126", "HIP-1060", "HIP-1061", "HIP-1062", "HIP-1063", "HIP-1064", "HIP-1250", "HIP-1323"],
    },
    {
        "id": "L05",
        "name": "Intelligence, Models & Routing",
        "description": (
            "Unified OpenAI- and Anthropic-compatible AI inference, Zen open-weight "
            "model families, Enso learned model routing, Kai structured decision plane, "
            "local/hosted inference engine, ML toolkit, model training, semantic memory, "
            "prompts, ask, and translation."
        ),
        "systems": ["S02", "S01", "S04"],
        "core_hips": ["HIP-0004", "HIP-0039", "HIP-0043", "HIP-0510", "HIP-0511", "HIP-0526", "HIP-1211", "HIP-1332", "HIP-1333"],
    },
    {
        "id": "L06",
        "name": "Autonomous Agents, Tools & MCP",
        "description": (
            "Multi-agent orchestration and supervision, autonomous coding loop (Dev), "
            "repository environments, Agent Skills discovery, canonical 19-tool MCP "
            "plane, code intelligence and LSP, autonomous bots, and linked desktop sources."
        ),
        "systems": ["S02"],
        "core_hips": ["HIP-0009", "HIP-0010", "HIP-0300", "HIP-1107", "HIP-1210", "HIP-1213", "HIP-1322", "HIP-1330", "HIP-1350"],
    },
    {
        "id": "L07",
        "name": "Scientific Research, Evaluation & Evolution",
        "description": (
            "Autonomous scientific discovery and bounded evolutionary campaigns, "
            "sealed model evaluation, comparative benchmarking arenas, controlled "
            "experiments, and public leaderboards."
        ),
        "systems": ["S04"],
        "core_hips": ["HIP-0129", "HIP-1105", "HIP-1145", "HIP-1334", "HIP-1401", "HIP-1402", "HIP-1403", "HIP-1404"],
    },
    {
        "id": "L08",
        "name": "Cloud Platform, Delivery & Observability",
        "description": (
            "Cloud-in-a-Box platform control plane, deployments, projects, CI/CD "
            "pipelines, container registry, Git hosting, templates, blueprints, "
            "serverless functions, feature flags, admission, SBOMs, OpenAPI contracts, "
            "and unified telemetry, metrics, events, and usage metering."
        ),
        "systems": ["S06"],
        "core_hips": ["HIP-0036", "HIP-0074", "HIP-0117", "HIP-0119", "HIP-0128", "HIP-0132", "HIP-0139", "HIP-1230", "HIP-1240"],
    },
    {
        "id": "L09",
        "name": "Economy, Commerce, Billing & Finance",
        "description": (
            "Merchant commerce, metered billing and payments, double-entry ledger "
            "and books, treasury, plans, pricing, allowances, rewards, marketplace, "
            "cap tables, referrals, affiliates, author licensing, x402 machine payments, "
            "principals, tax, marketing, campaigns, and ads."
        ),
        "systems": ["S05"],
        "core_hips": ["HIP-0001", "HIP-0018", "HIP-1001", "HIP-1111", "HIP-1163", "HIP-1181", "HIP-1220", "HIP-1221", "HIP-1222"],
    },
    {
        "id": "L10",
        "name": "Hanzo OS Runtime, Design System & Application Shell",
        "description": (
            "Hanzo OS native and browser runtime, unified UI/GUI design system and "
            "A2UI generative interface protocol, Mods application shell SDK, agentic "
            "creative Studio runtime, spatial worlds, user preferences, settings, "
            "sharing, and short links."
        ),
        "systems": ["S03"],
        "core_hips": ["HIP-0504", "HIP-0506", "HIP-0528", "HIP-1400", "HIP-1406", "HIP-1414", "HIP-1415", "HIP-1416", "HIP-1418"],
    },
    {
        "id": "L11",
        "name": "First-Party Workspace, Productivity & Business Applications",
        "description": (
            "User-facing personal, creative, productivity, CRM, legal, operations, "
            "and analytics application surfaces built on the Hanzo OS runtime and "
            "99-app catalog."
        ),
        "systems": ["S03", "S05", "S01"],
        "core_hips": ["HIP-1048", "HIP-1120", "HIP-1125", "HIP-1135", "HIP-1160", "HIP-1312", "HIP-1405", "HIP-1418", "HIP-1419"],
    },
]

# ---------------------------------------------------------------------------
# Canonical 6 Customer-Facing Systems (S01..S06)
# ---------------------------------------------------------------------------
ADDRESSED_CATEGORIES_NOTE = (
    "Software categories addressed by this system; explicitly not a feature-parity "
    "claim against third-party products."
)

SYSTEM_DEFS: list[dict[str, Any]] = [
    {
        "id": "S01",
        "name": "Hanzo Knowledge",
        "description": (
            "Unified storage, full-text and vector search, temporal knowledge graphs, "
            "semantic memory, web/code indexing, and collaborative knowledge workspaces."
        ),
        "layers": ["L03", "L05", "L11"],
        "addressed_categories": [
            "Object & File Storage",
            "Hosted Backend & Document Databases",
            "Full-Text & Vector Search",
            "Knowledge Graphs & Semantic Memory",
            "Web Crawling, Indexing & Information Retrieval",
        ],
        "addressed_categories_note": ADDRESSED_CATEGORIES_NOTE,
    },
    {
        "id": "S02",
        "name": "Hanzo Autonomous",
        "description": (
            "Multi-model AI inference, Zen models, Enso routing, Kai structured "
            "decisions, autonomous coding and multi-agent swarms, MCP tooling, "
            "durable workflow execution, and event-driven automation."
        ),
        "layers": ["L04", "L05", "L06"],
        "addressed_categories": [
            "AI Inference Gateways & Model Routing",
            "Structured Decision & Policy Engines",
            "Autonomous Coding & Multi-Agent Orchestration",
            "Model Context Protocol (MCP) Tooling & Skills",
            "Durable Workflows, Event Triggers & Messaging",
        ],
        "addressed_categories_note": ADDRESSED_CATEGORIES_NOTE,
    },
    {
        "id": "S03",
        "name": "Hanzo Applications",
        "description": (
            "Hanzo OS native and browser runtime, unified design system and A2UI "
            "generative interfaces, Mods shell, creative design/media/audio tools, "
            "and personal productivity applications."
        ),
        "layers": ["L10", "L11"],
        "addressed_categories": [
            "Cross-Platform Native & Browser Application Runtime",
            "Design Systems & Generative User Interfaces",
            "Creative Design, Photo, Video & Audio Production",
            "Office Productivity, Mail, Calendar & Personal Workspaces",
            "Content Management, Forms, Meetings & Publishing",
        ],
        "addressed_categories_note": ADDRESSED_CATEGORIES_NOTE,
    },
    {
        "id": "S04",
        "name": "Hanzo Science",
        "description": (
            "Autonomous scientific research, bounded evolutionary discovery, model "
            "training and fine-tuning, sealed evaluation, benchmarking arenas, "
            "reproducible experiments, and engineering simulation."
        ),
        "layers": ["L05", "L07"],
        "addressed_categories": [
            "Autonomous Scientific Research & Evolutionary Discovery",
            "Model Training, Fine-Tuning & ML Tooling",
            "Evaluation, Benchmarking & Leaderboards",
            "Controlled Experimentation & Reproducible Evidence",
            "3D, CAD, Physics Simulation & Spatial Computing",
        ],
        "addressed_categories_note": ADDRESSED_CATEGORIES_NOTE,
    },
    {
        "id": "S05",
        "name": "Hanzo Business Infrastructure",
        "description": (
            "Commerce, metered billing, payments, x402 machine settlement, double-entry "
            "accounting and treasury, CRM, marketing, entity formation, cap tables, "
            "e-signature, datarooms, legal operations, and business analytics."
        ),
        "layers": ["L02", "L09", "L11"],
        "addressed_categories": [
            "Commerce, Subscriptions, Metering & Billing",
            "Double-Entry Accounting, Ledger, Tax & Treasury",
            "CRM, Marketing, Campaigns & Growth Operations",
            "Company Formation, Cap Tables, Legal & E-Signature",
            "Business Intelligence, Support & Team Operations",
        ],
        "addressed_categories_note": ADDRESSED_CATEGORIES_NOTE,
    },
    {
        "id": "S06",
        "name": "Hanzo Sovereign Infrastructure",
        "description": (
            "Sovereign compute fleets, Visor sandboxes, linked nodes, zero-trust "
            "networking, DNS and ingress, Cloud-in-a-Box PaaS, CI/CD, Git, unified "
            "observability, IAM/KMS/audit security, and sovereign L1 blockchain relays."
        ),
        "layers": ["L01", "L02", "L08"],
        "addressed_categories": [
            "Identity, Access Management, KMS & Audit Compliance",
            "Sovereign Compute Fleets, Sandboxes & Edge Nodes",
            "Zero-Trust Networking, DNS, Ingress & Gateways",
            "Cloud PaaS, CI/CD, Container Registry & Git Hosting",
            "Unified Observability, Telemetry & Sovereign L1 Relays",
        ],
        "addressed_categories_note": ADDRESSED_CATEGORIES_NOTE,
    },
]

# ---------------------------------------------------------------------------
# Capability Placement (Primary Layer, Primary System, Cross-Cutting)
# ---------------------------------------------------------------------------
# Every public capability in openapi/capabilities.yaml, cloud/openapi.yaml,
# HIPs/*.md `capability:` front matter, and core Hanzo OS runtimes maps to
# exactly one primary technical layer (L01..L11) and one primary customer
# system (S01..S06).
CAPABILITY_PLACEMENT: dict[str, tuple[str, str]] = {
    # L01: Sovereign Compute, Hardware & Network Fabric -> S06
    "compute": ("L01", "S06"),
    "node": ("L01", "S06"),
    "machines": ("L01", "S06"),
    "devices": ("L01", "S06"),
    "network": ("L01", "S06"),
    "sandbox": ("L01", "S06"),
    "exec": ("L01", "S06"),
    "gateway": ("L01", "S06"),
    "ingress": ("L01", "S06"),
    "domain": ("L01", "S06"),
    "dns": ("L01", "S06"),
    "cloudflare": ("L01", "S06"),
    "web3": ("L01", "S06"),
    "explorer": ("L01", "S06"),
    "market": ("L01", "S06"),
    # L02: Identity, Access, Secrets & Trust -> S06 (team -> S05)
    "iam": ("L02", "S06"),
    "account": ("L02", "S06"),
    "authz": ("L02", "S06"),
    "kms": ("L02", "S06"),
    "security": ("L02", "S06"),
    "entitlement": ("L02", "S05"),
    "audit": ("L02", "S06"),
    "compliance": ("L02", "S06"),
    "trust": ("L02", "S06"),
    "risk": ("L02", "S06"),
    "dataset": ("L02", "S06"),
    "label": ("L02", "S06"),
    "reference": ("L02", "S06"),
    "validator": ("L02", "S06"),
    "wallet": ("L02", "S06"),
    "team": ("L02", "S05"),
    # L03: Data, Storage & Knowledge Substrate -> S01
    "base": ("L03", "S01"),
    "provisioning": ("L03", "S01"),
    "s3": ("L03", "S01"),
    "space": ("L03", "S01"),
    "kv": ("L03", "S01"),
    "graph": ("L03", "S01"),
    "search": ("L03", "S01"),
    "index": ("L03", "S01"),
    "knowledge": ("L03", "S01"),
    "catalog": ("L03", "S01"),
    "taxonomy": ("L03", "S01"),
    "sync": ("L03", "S01"),
    "crawl": ("L03", "S01"),
    "websearch": ("L03", "S01"),
    # L04: Messaging, Streams & Durable Execution -> S02
    "workflow": ("L04", "S02"),
    "pubsub": ("L04", "S02"),
    "kafka": ("L04", "S02"),
    "amqp": ("L04", "S02"),
    "mq": ("L04", "S02"),
    "notify": ("L04", "S02"),
    "email": ("L04", "S03"),
    "tel": ("L04", "S02"),
    "transport": ("L04", "S02"),
    "auto": ("L04", "S02"),
    "flow": ("L04", "S02"),
    "webhook": ("L04", "S02"),
    "channel": ("L04", "S02"),
    "destination": ("L04", "S02"),
    "provider": ("L04", "S02"),
    # L05: Intelligence, Models & Routing -> S02 / S04 / S01
    "ai": ("L05", "S02"),
    "zen": ("L05", "S02"),
    "engine": ("L05", "S02"),
    "decisions": ("L05", "S02"),
    "ml": ("L05", "S04"),
    "train": ("L05", "S04"),
    "memory": ("L05", "S01"),
    "prompt": ("L05", "S02"),
    "ask": ("L05", "S01"),
    "translate": ("L05", "S01"),
    # L06: Autonomous Agents, Tools & MCP -> S02
    "agent": ("L06", "S02"),
    "dev": ("L06", "S02"),
    "environment": ("L06", "S02"),
    "skills": ("L06", "S02"),
    "tool": ("L06", "S02"),
    "code": ("L06", "S02"),
    "lsp": ("L06", "S02"),
    "bot": ("L06", "S02"),
    "sources": ("L06", "S02"),
    # L07: Scientific Research, Evaluation & Evolution -> S04
    "research": ("L07", "S04"),
    "eval": ("L07", "S04"),
    "benchmark": ("L07", "S04"),
    "experiment": ("L07", "S04"),
    "leaderboard": ("L07", "S04"),
    # L08: Cloud Platform, Delivery & Observability -> S06
    "platform": ("L08", "S06"),
    "deploy": ("L08", "S06"),
    "project": ("L08", "S06"),
    "registry": ("L08", "S06"),
    "ci": ("L08", "S06"),
    "flag": ("L08", "S06"),
    "admission": ("L08", "S06"),
    "git": ("L08", "S06"),
    "template": ("L08", "S06"),
    "blueprint": ("L08", "S06"),
    "framework": ("L08", "S06"),
    "function": ("L08", "S06"),
    "sbom": ("L08", "S06"),
    "o11y": ("L08", "S06"),
    "metrics": ("L08", "S06"),
    "event": ("L08", "S06"),
    "usage": ("L08", "S06"),
    "openapi": ("L08", "S06"),
    # L09: Economy, Commerce, Billing & Finance -> S05
    "commerce": ("L09", "S05"),
    "billing": ("L09", "S05"),
    "ledger": ("L09", "S05"),
    "books": ("L09", "S05"),
    "treasury": ("L09", "S05"),
    "plan": ("L09", "S05"),
    "pricing": ("L09", "S05"),
    "allowance": ("L09", "S05"),
    "reward": ("L09", "S05"),
    "marketplace": ("L09", "S05"),
    "captable": ("L09", "S05"),
    "referral": ("L09", "S05"),
    "affiliate": ("L09", "S05"),
    "author": ("L09", "S05"),
    "licensing": ("L09", "S05"),
    "x402": ("L09", "S05"),
    "marketing": ("L09", "S05"),
    "campaign": ("L09", "S05"),
    "ad": ("L09", "S05"),
    "principal": ("L09", "S05"),
    "tax": ("L09", "S05"),
    "finance": ("L09", "S05"),
    # L10: Hanzo OS Runtime, Design System & Application Shell -> S03
    "os": ("L10", "S03"),
    "ui": ("L10", "S03"),
    "mods": ("L10", "S03"),
    "studio": ("L10", "S03"),
    "world": ("L10", "S04"),
    "pref": ("L10", "S03"),
    "settings": ("L10", "S03"),
    "share": ("L10", "S03"),
    "link": ("L10", "S03"),
    # L11: First-Party Workspace, Productivity & Business Applications -> S03 / S05 / S01
    "task": ("L11", "S03"),
    "patrol": ("L11", "S06"),
    "content": ("L11", "S03"),
    "form": ("L11", "S03"),
    "library": ("L11", "S01"),
    "guide": ("L11", "S01"),
    "help": ("L11", "S05"),
    "meet": ("L11", "S03"),
    "social": ("L11", "S05"),
    "esign": ("L11", "S05"),
    "dataroom": ("L11", "S05"),
    "company": ("L11", "S05"),
    "standing": ("L11", "S05"),
    "legal": ("L11", "S05"),
    "patent": ("L11", "S05"),
    "seo": ("L11", "S05"),
    "crm": ("L11", "S05"),
    "analytics": ("L11", "S05"),
    "cyber": ("L11", "S06"),
}

CROSS_CUTTING_CAPABILITIES = {
    "ai",
    "audit",
    "authz",
    "base",
    "billing",
    "decisions",
    "entitlement",
    "event",
    "iam",
    "kms",
    "memory",
    "metrics",
    "mods",
    "network",
    "node",
    "o11y",
    "openapi",
    "os",
    "pubsub",
    "s3",
    "sandbox",
    "security",
    "space",
    "tool",
    "ui",
    "usage",
    "workflow",
}

# Verified PUBLIC hanzoai/* repositories ONLY (strictly verified private == false, archived == false).
# Capabilities hosted inside hanzoai/cloud without a separate standalone public repo default to hanzoai/cloud.
PUBLIC_OWNING_REPOS: dict[str, str] = {
    "account": "hanzoai/account",
    "ad": "hanzoai/ads",
    "agent": "hanzoai/agent",
    "ai": "hanzoai/ai",
    "amqp": "hanzoai/amqp",
    "authz": "hanzoai/authz",
    "base": "hanzoai/base",
    "benchmark": "hanzoai/benchmarks",
    "billing": "hanzoai/billing",
    "bot": "hanzoai/bot",
    "catalog": "hanzoai/catalog",
    "ci": "hanzoai/ci",
    "code": "hanzoai/code",
    "commerce": "hanzoai/commerce",
    "compute": "hanzoai/compute",
    "crawl": "hanzoai/crawl",
    "cyber": "hanzoai/cyber",
    "dataroom": "hanzoai/dataroom",
    "decisions": "hanzoai/kai",
    "deploy": "hanzoai/deploy",
    "dev": "hanzoai/dev",
    "devices": "hanzoai/node",
    "dns": "hanzoai/dns",
    "email": "hanzoai/mail",
    "engine": "hanzoai/engine",
    "eval": "hanzoai/eval",
    "event": "hanzoai/o11y",
    "exec": "hanzoai/visor",
    "flow": "hanzoai/flow",
    "form": "hanzoai/form",
    "framework": "hanzoai/framework",
    "gateway": "hanzoai/gateway",
    "iam": "hanzoai/iam",
    "index": "hanzoai/index",
    "ingress": "hanzoai/ingress",
    "kafka": "hanzoai/kafka",
    "kms": "hanzoai/kms",
    "kv": "hanzoai/kv",
    "lsp": "hanzoai/lsp",
    "machines": "hanzoai/node",
    "market": "hanzoai/market",
    "metrics": "hanzoai/o11y",
    "ml": "hanzoai/ml",
    "mods": "hanzoai/app",
    "node": "hanzoai/node",
    "notify": "hanzoai/notify",
    "o11y": "hanzoai/o11y",
    "openapi": "hanzoai/openapi",
    "os": "hanzoai/os",
    "prompt": "hanzoai/prompt",
    "pubsub": "hanzoai/pubsub",
    "registry": "hanzoai/registry",
    "research": "hanzoai/research",
    "reward": "hanzoai/reward",
    "s3": "hanzoai/s3",
    "sandbox": "hanzoai/visor",
    "skills": "hanzoai/skills",
    "sources": "hanzoai/node",
    "space": "hanzoai/vfs",
    "studio": "hanzoai/flow",
    "team": "hanzoai/team",
    "tool": "hanzoai/mcp",
    "train": "hanzoai/ml",
    "ui": "hanzoai/ui",
    "usage": "hanzoai/o11y",
    "workflow": "hanzoai/tasks",
    "zen": "hanzoai/zen",
}

# Verified PUBLIC hanzoai/* repository inventory (strictly public repos & SPDX licenses).
# Enriched automatically when 99-app-upstream-provenance.md is available.
BASE_PUBLIC_REPOS: list[dict[str, Any]] = [
    {"repo": "hanzoai/account", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/ads", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/agent", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/ai", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/amqp", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/app", "license_spdx": "Apache-2.0 OR MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/authz", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/base", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/benchmarks", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/billing", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/bot", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/browser", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/calendar", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/catalog", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
    {"repo": "hanzoai/chat", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/ci", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/cli", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/cloud", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/code", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/commerce", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/compute", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/crawl", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/cyber", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/dataroom", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/deploy", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/design", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/dev", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/dns", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/docs", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/drive", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
    {"repo": "hanzoai/engine", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/enso", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
    {"repo": "hanzoai/eval", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/flow", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/form", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
    {"repo": "hanzoai/framework", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/gateway", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/gen", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/gui", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/hips", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/iam", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/index", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/ingress", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/kafka", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/kai", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
    {"repo": "hanzoai/kata", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
    {"repo": "hanzoai/kms", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/kv", "license_spdx": "BSD-3-Clause", "clean_room_boundary": False},
    {"repo": "hanzoai/lsp", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/mail", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/market", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/mcp", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/ml", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/node", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/notify", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/o11y", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/openapi", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/operator", "license_spdx": "BSD-3-Clause", "clean_room_boundary": False},
    {"repo": "hanzoai/os", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
    {"repo": "hanzoai/pdf", "license_spdx": "BSD-3-Clause", "clean_room_boundary": False},
    {"repo": "hanzoai/prompt", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/pubsub", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/registry", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/research", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/reward", "license_spdx": "MIT OR Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/s3", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/skills", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/studio", "license_spdx": "GPL-3.0", "clean_room_boundary": True},
    {"repo": "hanzoai/tasks", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/team", "license_spdx": "Apache-2.0 OR MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/ui", "license_spdx": "MIT", "clean_room_boundary": False},
    {"repo": "hanzoai/vault", "license_spdx": "BSD-3-Clause", "clean_room_boundary": False},
    {"repo": "hanzoai/vector", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/vfs", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/visor", "license_spdx": "Apache-2.0", "clean_room_boundary": False},
    {"repo": "hanzoai/voice", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
    {"repo": "hanzoai/zen", "license_spdx": "UNLICENSED-PENDING", "clean_room_boundary": False},
]

# Supplementary verified HIP associations for capabilities whose owning HIP does
# not yet carry `capability:` in front matter or spans multiple normative HIPs.
SUPPLEMENTAL_CAPABILITY_HIPS: dict[str, list[str]] = {
    "ai": ["HIP-0004", "HIP-0510", "HIP-1211"],
    "analytics": ["HIP-1405"],
    "books": ["HIP-1001"],
    "crm": ["HIP-1120"],
    "decisions": ["HIP-1332"],
    "dev": ["HIP-1330"],
    "devices": ["HIP-1350"],
    "email": ["HIP-1430"],
    "finance": ["HIP-1461"],
    "form": ["HIP-1427"],
    "iam": ["HIP-0026", "HIP-0111", "HIP-0118", "HIP-0519"],
    "kms": ["HIP-1134", "HIP-0136"],
    "ledger": ["HIP-1001"],
    "library": ["HIP-1429"],
    "machines": ["HIP-1172", "HIP-1325"],
    "market": ["HIP-0008"],
    "memory": ["HIP-0526"],
    "mods": ["HIP-0528"],
    "o11y": ["HIP-0132", "HIP-1240"],
    "os": ["HIP-1414", "HIP-1418"],
    "research": ["HIP-1145", "HIP-1334", "HIP-1401", "HIP-1403"],
    "reward": ["HIP-0096", "HIP-1402"],
    "sandbox": ["HIP-0053", "HIP-1146", "HIP-1343"],
    "sources": ["HIP-1350"],
    "standing": ["HIP-1312"],
    "tool": ["HIP-0010", "HIP-0300", "HIP-1213"],
    "trust": ["HIP-1103", "HIP-1115"],
    "ui": ["HIP-0504", "HIP-1415"],
    "zen": ["HIP-0039", "HIP-0511"],
}

# Explicit app-id -> capability-ids mapping to complement automatic HIP matching
# so all 99 apps in app-catalog.json resolve cleanly to their owning capabilities.
APP_TO_CAPABILITIES: dict[str, list[str]] = {
    "chat": ["ai", "engine"],
    "bot": ["bot"],
    "agents": ["agent"],
    "models": ["ai", "engine", "zen"],
    "memory": ["memory"],
    "search": ["search"],
    "knowledge": ["knowledge"],
    "voice": ["ai", "engine"],
    "translate": ["translate"],
    "docs": ["content", "space"],
    "sheets": ["content", "finance"],
    "slides": ["content", "studio"],
    "pdf": ["content", "library"],
    "notes": ["knowledge", "content"],
    "whiteboard": ["studio", "ui"],
    "forms": ["form"],
    "publish": ["content", "author"],
    "reader": ["library"],
    "mail": ["email"],
    "calendar": ["task", "meet"],
    "contacts": ["crm", "base"],
    "tasks": ["task"],
    "drive": ["space", "s3"],
    "browser": ["os"],
    "passwords": ["kms"],
    "journal": ["knowledge", "memory"],
    "budget": ["finance"],
    "studio": ["studio", "flow"],
    "design": ["studio", "ui"],
    "image": ["studio", "ai"],
    "photo": ["studio"],
    "vector": ["studio"],
    "draw": ["studio"],
    "brand": ["studio", "marketing"],
    "fonts": ["studio", "ui"],
    "assets": ["s3", "studio"],
    "film": ["studio"],
    "effects": ["studio"],
    "clips": ["studio"],
    "sound": ["studio"],
    "dj": ["studio"],
    "animate": ["studio", "world"],
    "podcast": ["studio", "ai"],
    "stream": ["studio", "channel"],
    "transcribe": ["ai", "engine"],
    "dev": ["dev", "code"],
    "editor": ["code", "lsp"],
    "terminal": ["exec", "dev"],
    "git": ["git"],
    "api": ["openapi", "gateway"],
    "database": ["base", "kv"],
    "notebook": ["ml", "research"],
    "deploy": ["deploy", "platform"],
    "cloud": ["platform", "compute"],
    "flow": ["flow"],
    "auto": ["auto"],
    "jobs": ["workflow"],
    "integrations": ["provider"],
    "mods": ["mods"],
    "builder": ["ui", "dev"],
    "monitor": ["o11y", "metrics"],
    "approvals": ["decisions", "workflow"],
    "scheduler": ["workflow", "auto"],
    "crm": ["crm"],
    "commerce": ["commerce"],
    "pos": ["commerce"],
    "marketing": ["marketing"],
    "campaigns": ["campaign"],
    "social": ["social"],
    "support": ["help"],
    "booking": ["commerce", "meet"],
    "sales": ["crm", "commerce"],
    "team": ["team"],
    "projects": ["project", "task"],
    "hr": ["team"],
    "recruit": ["team", "flow"],
    "legal": ["legal"],
    "sign": ["esign"],
    "company": ["company", "standing"],
    "captable": ["captable"],
    "fundraise": ["captable", "dataroom", "company"],
    "accounting": ["ledger", "books"],
    "finance": ["finance"],
    "billing": ["billing"],
    "payments": ["billing", "x402"],
    "treasury": ["treasury"],
    "insights": ["analytics", "o11y"],
    "erp": ["commerce", "base"],
    "supply": ["commerce", "base"],
    "data": ["base", "index"],
    "research": ["research"],
    "science": ["research", "experiment"],
    "train": ["train", "ml"],
    "eval": ["eval", "benchmark"],
    "3d": ["world", "studio"],
    "cad": ["world", "studio"],
    "games": ["world"],
    "simulate": ["world", "research"],
    "maps": ["world", "search"],
}

# Mapping of canonical 19 MCP tools -> capabilities they directly cover
MCP_TOOL_CAPABILITIES: dict[str, list[str]] = {
    "fs": ["space", "s3"],
    "exec": ["exec", "sandbox"],
    "code": ["code", "lsp", "index"],
    "git": ["git"],
    "fetch": ["crawl", "websearch", "ai"],
    "workspace": ["platform", "settings", "pref", "project"],
    "browser": ["os", "studio"],
    "computer": ["os", "devices", "sources"],
    "ui": ["ui", "mods", "studio"],
    "kai": ["decisions"],
    "think": ["ai", "agent", "zen", "ask"],
    "plan": ["workflow", "task"],
    "memory": ["memory", "knowledge", "graph"],
    "tasks": ["task", "workflow"],
    "tracker": ["project", "task"],
    "coding": ["dev", "code", "agent", "environment"],
    "research": ["research", "eval", "benchmark", "experiment"],
    "skills": ["skills", "prompt"],
    "hanzo": ["openapi", "platform", "iam", "kms", "billing", "commerce", "compute", "s3"],
}

# Mapping of top-level hand-crafted CLI commands -> capabilities
CLI_TOPLEVEL_TO_CAPS: dict[str, list[str]] = {
    "app": ["mods", "platform"],
    "auth": ["iam", "account", "authz"],
    "beat": ["o11y", "node"],
    "bot": ["bot"],
    "build": ["ci", "deploy"],
    "chain": ["web3", "explorer", "market"],
    "channels": ["channel", "notify"],
    "code": ["code", "index"],
    "config": ["settings", "pref"],
    "connect": ["network", "node"],
    "console": ["platform"],
    "daemon": ["node", "os"],
    "desktop": ["os", "sources"],
    "dev": ["dev", "agent"],
    "doctor": ["o11y", "platform"],
    "down": ["platform", "deploy"],
    "engine": ["engine", "ai", "zen"],
    "graph": ["graph", "knowledge"],
    "host": ["node", "compute"],
    "init": ["project", "template"],
    "k8s": ["compute", "platform", "deploy"],
    "link": ["network", "node"],
    "load": ["engine", "ai"],
    "login": ["iam", "account"],
    "ls": ["platform"],
    "machines": ["machines", "node", "sources"],
    "mcp": ["tool"],
    "model": ["ai", "engine", "zen"],
    "monitor": ["o11y", "metrics"],
    "network": ["network"],
    "post": ["social", "channel"],
    "prompt": ["prompt", "skills"],
    "ps": ["platform", "compute"],
    "pull": ["engine", "ai", "registry"],
    "report": ["o11y", "usage"],
    "reset": ["platform"],
    "restart": ["platform"],
    "run": ["exec", "workflow", "ai"],
    "runner": ["ci", "compute"],
    "sandbox": ["sandbox", "exec"],
    "scan": ["security", "sbom", "cyber"],
    "serve": ["gateway", "engine", "platform"],
    "service": ["platform", "deploy"],
    "share": ["share", "link"],
    "shell": ["exec", "sandbox"],
    "start": ["platform"],
    "status": ["o11y", "platform"],
    "stop": ["platform"],
    "switch": ["iam", "account"],
    "up": ["platform", "deploy", "compute"],
    "upgrade": ["platform"],
    "version": ["openapi"],
    "vm": ["compute", "sandbox"],
    "wallet": ["wallet", "x402"],
    "whoami": ["iam", "account"],
}

DISPLAY_NAME_OVERRIDES: dict[str, str] = {
    "ad": "Advertising",
    "ai": "AI Inference",
    "amqp": "AMQP Wire Adaptor",
    "authz": "Authorization (AuthZ)",
    "ci": "CI/CD Pipelines",
    "crm": "CRM",
    "dns": "DNS",
    "esign": "E-Signature",
    "iam": "Identity & Access Management (IAM)",
    "kafka": "Kafka Wire Adaptor",
    "kms": "Key Management & Secrets (KMS)",
    "kv": "Key-Value Store (KV)",
    "lsp": "Language Server Protocol (LSP)",
    "ml": "Machine Learning (ML)",
    "mq": "Message Queue (MQ)",
    "o11y": "Observability (o11y)",
    "openapi": "OpenAPI & Discovery",
    "os": "Hanzo OS Runtime",
    "pref": "User Preferences",
    "pubsub": "Pub/Sub (JetStream)",
    "s3": "Object Storage (S3)",
    "sbom": "Software Bill of Materials (SBOM)",
    "seo": "SEO",
    "tel": "Telephony (Tel)",
    "ui": "Unified Design System & A2UI",
    "web3": "Web3 & Sovereign Chain Relay",
    "x402": "x402 Machine Payments",
    "zen": "Zen Model Family",
}


# ---------------------------------------------------------------------------
# Helpers: Git, Front Matter, Parsers (Pure Python stdlib)
# ---------------------------------------------------------------------------
def git_rev_parse(repo: Path, ref: str) -> str | None:
    if not (repo / ".git").exists():
        return None
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", ref],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out if re.fullmatch(r"[0-9a-f]{40}", out) else None
    except subprocess.CalledProcessError:
        return None


def git_commit_iso(repo: Path, ref: str) -> str | None:
    if not (repo / ".git").exists():
        return None
    try:
        return subprocess.check_output(
            ["git", "-C", str(repo), "show", "-s", "--format=%cI", ref],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except subprocess.CalledProcessError:
        return None


def git_show(repo: Path, ref_path: str) -> str | None:
    if not (repo / ".git").exists():
        return None
    try:
        return subprocess.check_output(
            ["git", "-C", str(repo), "show", ref_path],
            stderr=subprocess.DEVNULL,
            text=True,
        )
    except subprocess.CalledProcessError:
        return None


def split_front_matter(text: str) -> tuple[str | None, str]:
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    return text[3:end].strip(), text[end + 4 :]


def parse_hips(root: Path) -> dict[str, dict[str, Any]]:
    hips_dir = root / "HIPs"
    hips: dict[str, dict[str, Any]] = {}
    if not hips_dir.is_dir():
        return hips
    for path in sorted(hips_dir.glob("*.md")):
        m_num = re.match(r"hip-(\d+)-", path.name)
        if not m_num:
            continue
        hip_id = f"HIP-{int(m_num.group(1)):04d}"
        text = path.read_text(encoding="utf-8", errors="replace")
        fm, body = split_front_matter(text)
        fields: dict[str, str] = {}
        if fm:
            for line in fm.splitlines():
                m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
                if m:
                    fields[m.group(1)] = m.group(2).strip().strip("'\"")
        caps_raw = fields.get("capability", "")
        declared_caps = re.findall(r"[A-Za-z0-9_.-]+", caps_raw) if caps_raw else []
        req_raw = fields.get("requires", "")
        requires = [f"HIP-{int(n):04d}" for n in re.findall(r"(?:HIP-)?(\d+)", req_raw)]
        # Extract first sentence of Abstract if available
        abstract = ""
        m_abs = re.search(r"^##\s+Abstract\s*\n+(.+?)(?:\n\n|\n##|\Z)", body, re.M | re.S)
        if m_abs:
            abstract = re.sub(r"\s+", " ", m_abs.group(1)).strip()
            if len(abstract) > 220:
                cut = abstract[:220].rsplit(" ", 1)[0].rstrip(".,;:")
                abstract = cut + "."
        hips[hip_id] = {
            "id": hip_id,
            "file": path.name,
            "title": fields.get("title", path.stem),
            "type": fields.get("type", ""),
            "category": fields.get("category", ""),
            "status": fields.get("status", ""),
            "implementation_go": fields.get("implementation-go", ""),
            "implementation_rust": fields.get("implementation-rust", ""),
            "implementation_cpp": fields.get("implementation-cpp", ""),
            "declared_capabilities": declared_caps,
            "requires": requires,
            "abstract": abstract,
        }
    return hips


def parse_capabilities_yaml_text(text: str) -> tuple[list[dict[str, Any]], dict[str, str], dict[str, str]]:
    """Pure-Python parser for hanzoai/openapi's capabilities.yaml (no PyYAML required)."""
    domains: list[dict[str, Any]] = []
    domain_by_tag: dict[str, str] = {}
    doors: dict[str, str] = {}
    current_domain: dict[str, Any] | None = None
    in_doors = False
    buf = ""

    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip() if not buf else raw.rstrip()
        if not line.strip():
            continue
        if buf:
            buf += " " + line.strip()
        else:
            if re.match(r"^doors:\s*$", line):
                in_doors = True
                current_domain = None
                continue
            if in_doors:
                dm = re.match(r"^  ([A-Za-z0-9_.-]+):\s*(.+)$", line)
                if dm:
                    doors[dm.group(1)] = dm.group(2).strip().strip("'\"")
                    continue
                if not line.startswith(" "):
                    in_doors = False
            m_id = re.match(r"^\s*-\s*id:\s*['\"]?([A-Za-z0-9_.-]+)", line)
            if m_id:
                current_domain = {"id": m_id.group(1), "title": "", "role": "", "tags": []}
                domains.append(current_domain)
                continue
            if current_domain is not None:
                m_title = re.match(r"^\s*title:\s*(.+)$", line)
                if m_title:
                    current_domain["title"] = m_title.group(1).strip().strip("'\"")
                    continue
                m_role = re.match(r"^\s*role:\s*(.+)$", line)
                if m_role:
                    current_domain["role"] = m_role.group(1).strip().strip("'\"")
                    continue
                m_tags = re.match(r"^\s*tags:\s*\[(.*)$", line)
                if m_tags:
                    buf = m_tags.group(1)
                    if "]" not in buf:
                        continue
                else:
                    continue
            else:
                continue
        if buf and "]" in buf:
            tags = re.findall(r"[A-Za-z0-9_.-]+", buf[: buf.index("]")])
            if current_domain is not None:
                current_domain["tags"].extend(tags)
                for t in tags:
                    domain_by_tag.setdefault(t, current_domain["id"])
            buf = ""
    return domains, domain_by_tag, doors


def parse_cloud_openapi(text: str) -> dict[str, Any]:
    """Fast pure-Python extractor for public paths, operations, and prefixes from openapi.yaml."""
    in_paths = False
    cur_path: str | None = None
    cur_method: str | None = None
    in_tags = False
    cur_tags: list[str] = []
    cur_x_app: str | None = None
    cur_x_public: bool | None = None

    public_paths: set[str] = set()
    excluded_paths: set[str] = set()
    ops_by_tag: Counter[str] = Counter()
    paths_by_tag: dict[str, set[str]] = defaultdict(set)
    prefixes_by_tag: dict[str, set[str]] = defaultdict(set)
    total_public_ops = 0

    def is_internal_path(p: str) -> bool:
        return (
            p == "/v1/admin"
            or p.startswith("/v1/admin/")
            or p == "/internal"
            or p.startswith("/internal/")
            or "/internal/" in p
            or p.startswith("/_internal/")
            or p == "/debug"
            or p.startswith("/debug/")
        )

    def flush() -> None:
        nonlocal cur_method, cur_tags, cur_x_app, cur_x_public, total_public_ops
        if cur_path is not None and cur_method is not None:
            if is_internal_path(cur_path) or cur_x_public is False:
                excluded_paths.add(cur_path)
            else:
                public_paths.add(cur_path)
                total_public_ops += 1
                tags = cur_tags or ([cur_x_app] if cur_x_app else ["untagged"])
                segs = [s for s in cur_path.split("/") if s]
                if len(segs) >= 2 and segs[0] == "v1":
                    prefix = "/v1/ai" if segs[1] == "decisions" else f"/v1/{segs[1]}"
                elif segs:
                    prefix = f"/{segs[0]}"
                else:
                    prefix = "/"
                for t in tags:
                    ops_by_tag[t] += 1
                    paths_by_tag[t].add(cur_path)
                    prefixes_by_tag[t].add(prefix)
        cur_method = None
        cur_tags = []
        cur_x_app = None
        cur_x_public = None

    for line in text.splitlines():
        if not line or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            flush()
            cur_path = None
            in_tags = False
            in_paths = line.startswith("paths:")
            continue
        if not in_paths:
            continue
        if line.startswith("  ") and not line.startswith("   "):
            flush()
            in_tags = False
            m = re.match(r"^  (['\"]?)(/[^'\":]*)\1:\s*$", line)
            cur_path = m.group(2) if m else None
            continue
        if cur_path is None:
            continue
        if line.startswith("    ") and not line.startswith("     "):
            flush()
            in_tags = False
            m = re.match(r"^    ([a-zA-Z]+):\s*$", line)
            if m and m.group(1).lower() in HTTP_METHODS:
                cur_method = m.group(1).lower()
            continue
        if cur_method is None:
            continue
        if in_tags:
            m_item = re.match(r"^      (?:\s*)-\s+(.+)$", line)
            if m_item:
                cur_tags.append(m_item.group(1).strip().strip("'\""))
                continue
            in_tags = False
        if line.startswith("      ") and not line.startswith("       "):
            m_inline = re.match(r"^      tags:\s*\[([^\]]*)\]", line)
            if m_inline:
                cur_tags.extend(t.strip().strip("'\"") for t in m_inline.group(1).split(",") if t.strip())
            elif re.match(r"^      tags:\s*$", line):
                in_tags = True
            elif line.startswith("      x-app:"):
                cur_x_app = line.split(":", 1)[1].strip().strip("'\"")
            elif line.startswith("      x-public:"):
                cur_x_public = line.split(":", 1)[1].strip().lower() == "true"
    flush()

    by_tag = {
        tag: {
            "paths": len(paths_by_tag[tag]),
            "operations": ops_by_tag[tag],
            "prefixes": sorted(prefixes_by_tag[tag]),
        }
        for tag in sorted(ops_by_tag)
    }
    return {
        "public_paths": len(public_paths),
        "public_v1_paths": sum(1 for p in public_paths if p.startswith("/v1/")),
        "public_operations": total_public_ops,
        "excluded_internal_paths": len(excluded_paths),
        "distinct_tags": len(by_tag),
        "by_tag": by_tag,
    }


def camel_to_kebab(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()


def extract_cli_surface(cli_repo: Path) -> dict[str, Any] | None:
    main_rs = git_show(cli_repo, "origin/main:src/main.rs")
    sub_rs = git_show(cli_repo, "origin/main:src/cli_subcommands.rs")
    prod_gen = git_show(cli_repo, "origin/main:src/commands/product/generated.rs")
    if not main_rs or not sub_rs or not prod_gen:
        return None
    m = re.search(r"enum Commands\s*\{(.*?)\n\}", main_rs, re.S)
    top_level: list[str] = []
    if m:
        for line in m.group(1).splitlines():
            vm = re.match(r"^    ([A-Z][A-Za-z0-9_]*)", line)
            if vm:
                top_level.append(camel_to_kebab(vm.group(1)))
    subgroups: dict[str, list[str]] = {}
    for sm in re.finditer(r"enum\s+(\w+)Commands\s*\{(.*?)\n\}", sub_rs, re.S):
        gname = camel_to_kebab(sm.group(1))
        subs = [
            camel_to_kebab(vm.group(1))
            for line in sm.group(2).splitlines()
            if (vm := re.match(r"^    ([A-Z][A-Za-z0-9_]*)", line))
        ]
        subgroups[gname] = sorted(subs)
    products = sorted(set(re.findall(r'product:\s*"([^"]+)"', prod_gen)))
    op_count = len(re.findall(r"Op\s*\{", prod_gen))
    sha = git_rev_parse(cli_repo, "origin/main")
    return {
        "source": f"hanzoai/cli@{sha[:12]}:src/" if sha else "hanzoai/cli:src/",
        "top_level_commands": sorted(set(top_level)),
        "subcommand_groups": dict(sorted(subgroups.items())),
        "generated_product_groups": products,
        "generated_product_operations": op_count,
    }


def extract_mcp_surface(mcp_repo: Path) -> dict[str, Any] | None:
    idx_ts = git_show(mcp_repo, "origin/main:src/tools/unified/index.ts")
    cat_raw = git_show(mcp_repo, "origin/main:src/tools/catalog.json")
    if not idx_ts or not cat_raw:
        return None
    m = re.search(r"CANONICAL_TOOL_NAMES\s*=\s*\[(.*?)\]", idx_ts, re.S)
    canonical = re.findall(r"'([a-z0-9_-]+)'", m.group(1)) if m else []
    catalog = json.loads(cat_raw)
    catalog_services = sorted(catalog.keys())
    catalog_ops = sum(len(v.get("ops", [])) for v in catalog.values() if isinstance(v, dict))
    sha = git_rev_parse(mcp_repo, "origin/main")
    return {
        "source": f"hanzoai/mcp@{sha[:12]}:src/tools/" if sha else "hanzoai/mcp:src/tools/",
        "canonical_tools": canonical,
        "catalog_services": catalog_services,
        "catalog_operations": catalog_ops,
    }


def load_public_repos(provenance_path: Path | None) -> list[dict[str, Any]]:
    """Build strictly public hanzoai/* repository inventory with verified SPDX licenses."""
    by_slug: dict[str, dict[str, Any]] = {
        entry["repo"]: dict(entry, visibility="public") for entry in BASE_PUBLIC_REPOS
    }
    if provenance_path and provenance_path.is_file():
        text = provenance_path.read_text(encoding="utf-8", errors="replace")
        if "## 4. Verified First-Party" in text and "## 5." in text:
            sec4 = text.split("## 4. Verified First-Party", 1)[1].split("## 5.", 1)[0]
            for line in sec4.splitlines():
                if not line.startswith("|") or "Repo Slug" in line or "---" in line:
                    continue
                cols = [c.strip() for c in line.strip("|").split("|")]
                if len(cols) < 5:
                    continue
                slug = re.sub(r"[`*]", "", cols[0]).strip()
                vis = cols[1]
                if not vis.startswith("Public") or not slug.startswith("hanzoai/") or "→" in slug:
                    continue
                if slug in PRIVATE_HANZOAI_REPOS:
                    continue
                actual = re.sub(r"[`*]", "", cols[3]).strip()
                # Extract clean SPDX token
                spdx = by_slug.get(slug, {}).get("license_spdx", "UNLICENSED-PENDING")
                for cand in (
                    "Apache-2.0 OR MIT",
                    "MIT OR Apache-2.0",
                    "BSD-3-Clause",
                    "AGPL-3.0",
                    "GPL-3.0",
                    "Apache-2.0",
                    "MIT",
                ):
                    if cand in actual:
                        spdx = cand
                        break
                if "NO LICENSE" in actual.upper() and "package.json: MIT" not in actual:
                    spdx = "UNLICENSED-PENDING"
                clean_room = spdx in {"GPL-3.0", "AGPL-3.0"}
                by_slug[slug] = {
                    "repo": slug,
                    "visibility": "public",
                    "license_spdx": spdx,
                    "clean_room_boundary": clean_room,
                }
    return [by_slug[k] for k in sorted(by_slug)]


def resolve_capabilities_yaml(root: Path, explicit: str | None, openapi_repo: Path | None) -> tuple[str | None, str | None]:
    """Return (yaml_text, source_label)."""
    if explicit and Path(explicit).is_file():
        return Path(explicit).read_text(encoding="utf-8"), explicit
    env_path = os.environ.get("HANZO_CAPABILITIES")
    if env_path and Path(env_path).is_file():
        return Path(env_path).read_text(encoding="utf-8"), env_path
    if openapi_repo and (openapi_repo / ".git").exists():
        txt = git_show(openapi_repo, "origin/main:capabilities.yaml")
        if txt:
            sha = git_rev_parse(openapi_repo, "origin/main")
            return txt, f"hanzoai/openapi@{sha[:12]}:capabilities.yaml" if sha else str(openapi_repo / "capabilities.yaml")
    for rel in (".capabilities/capabilities.yaml", "../openapi/capabilities.yaml", "../../openapi/capabilities.yaml"):
        p = (root / rel).resolve()
        if p.is_file():
            return p.read_text(encoding="utf-8"), str(p)
    return None, None


def compute_mcp_app_coverage(
    apps: list[dict[str, Any]],
    cap_apps: dict[str, list[str]],
    mcp_surface: dict[str, Any],
) -> dict[str, Any]:
    canonical = set(mcp_surface.get("canonical_tools", []))
    catalog_services = set(mcp_surface.get("catalog_services", []))
    app_to_caps: dict[str, set[str]] = defaultdict(set)
    for cap_id, app_ids in cap_apps.items():
        for aid in app_ids:
            app_to_caps[aid].add(cap_id)

    cap_to_mcp: dict[str, set[str]] = defaultdict(set)
    for tool, caps in MCP_TOOL_CAPABILITIES.items():
        if tool in canonical:
            for c in caps:
                cap_to_mcp[c].add(tool)
    for svc in catalog_services:
        if "hanzo" in canonical:
            cap_to_mcp[svc].add("hanzo")

    direct_catalog_apps: list[str] = []
    direct_canonical_apps: list[str] = []
    desktop_or_browser_apps: list[str] = []
    coverage_by_tool: dict[str, list[str]] = defaultdict(list)

    for app in apps:
        aid = app["id"]
        caps = app_to_caps.get(aid, set())
        has_catalog = (aid in catalog_services) or any(c in catalog_services for c in caps)
        tools: set[str] = set()
        for c in caps:
            tools.update(cap_to_mcp.get(c, set()))
        if has_catalog and "hanzo" in canonical:
            tools.add("hanzo")
            direct_catalog_apps.append(aid)
        dedicated = tools - {"hanzo"}
        if dedicated:
            direct_canonical_apps.append(aid)
        if not has_catalog and not dedicated:
            # Native/desktop/browser apps reachable via browser/computer/fs
            for fallback in ("browser", "computer"):
                if fallback in canonical:
                    tools.add(fallback)
            desktop_or_browser_apps.append(aid)
        for t in sorted(tools):
            coverage_by_tool[t].append(aid)

    return {
        "total_apps": len(apps),
        "direct_catalog_service_apps": len(direct_catalog_apps),
        "direct_canonical_tool_apps": len(direct_canonical_apps),
        "surface_automation_only_apps": len(desktop_or_browser_apps),
        "apps_covered_by_mcp": len(set(direct_catalog_apps) | set(direct_canonical_apps) | set(desktop_or_browser_apps)),
        "coverage_by_tool": {t: len(sorted(set(v))) for t, v in sorted(coverage_by_tool.items())},
    }


def build_registry(
    root: Path,
    *,
    capabilities_yaml_path: str | None = None,
    openapi_repo: Path | None = None,
    cloud_repo: Path | None = None,
    cli_repo: Path | None = None,
    mcp_repo: Path | None = None,
    provenance_path: Path | None = None,
    existing_doc: dict[str, Any] | None = None,
) -> dict[str, Any]:
    hips = parse_hips(root)
    if not hips:
        raise ValueError("HIPs/ directory is empty or missing")

    app_catalog_path = root / "app-catalog.json"
    if not app_catalog_path.is_file():
        raise ValueError("app-catalog.json is missing")
    app_catalog = json.loads(app_catalog_path.read_text(encoding="utf-8"))
    apps: list[dict[str, Any]] = app_catalog["apps"]
    app_by_id = {a["id"]: a for a in apps}
    app_by_hip = {a["hip"]: a["id"] for a in apps}

    ratchet_path = root / "capability-coverage.txt"
    ratchet_entries: list[str] = []
    if ratchet_path.is_file():
        for raw in ratchet_path.read_text(encoding="utf-8").splitlines():
            s = raw.split("#", 1)[0].strip()
            if s:
                ratchet_entries.append(s)

    # 1. Resolve openapi/capabilities.yaml
    yaml_text, yaml_source = resolve_capabilities_yaml(root, capabilities_yaml_path, openapi_repo)
    if yaml_text is None:
        raise ValueError("capabilities.yaml not found; set HANZO_CAPABILITIES or check out hanzoai/openapi")
    domains, domain_by_tag, doors = parse_capabilities_yaml_text(yaml_text)

    # 2. Resolve cloud OpenAPI surface (live from sibling repo or reuse checked-in public snapshot)
    existing_surfaces = (existing_doc or {}).get("surfaces", {})
    existing_commits = (existing_doc or {}).get("snapshot_commits", {})

    api_surface: dict[str, Any] | None = None
    cloud_sha: str | None = None
    if cloud_repo and (cloud_repo / ".git").exists():
        cloud_text = git_show(cloud_repo, "origin/main:openapi.yaml")
        if cloud_text:
            cloud_sha = git_rev_parse(cloud_repo, "origin/main")
            api_surface = parse_cloud_openapi(cloud_text)
            api_surface["source"] = (
                f"hanzoai/cloud@{cloud_sha[:12]}:openapi.yaml" if cloud_sha else "hanzoai/cloud:openapi.yaml"
            )
    if api_surface is None and "api" in existing_surfaces:
        api_surface = existing_surfaces["api"]
        cloud_sha = existing_commits.get("cloud")
    if api_surface is None:
        raise ValueError("cloud OpenAPI surface unavailable (provide --cloud-repo or existing capabilities.json)")

    # 3. Resolve CLI surface
    cli_surface: dict[str, Any] | None = None
    cli_sha: str | None = None
    if cli_repo and (cli_repo / ".git").exists():
        cli_surface = extract_cli_surface(cli_repo)
        cli_sha = git_rev_parse(cli_repo, "origin/main")
    if cli_surface is None and "cli" in existing_surfaces:
        cli_surface = existing_surfaces["cli"]
        cli_sha = existing_commits.get("cli")
    if cli_surface is None:
        raise ValueError("CLI surface unavailable (provide --cli-repo or existing capabilities.json)")

    # 4. Resolve MCP surface
    mcp_surface: dict[str, Any] | None = None
    mcp_sha: str | None = None
    if mcp_repo and (mcp_repo / ".git").exists():
        mcp_surface = extract_mcp_surface(mcp_repo)
        mcp_sha = git_rev_parse(mcp_repo, "origin/main")
    if mcp_surface is None and "mcp" in existing_surfaces:
        mcp_surface = dict(existing_surfaces["mcp"])
        mcp_sha = existing_commits.get("mcp")
    if mcp_surface is None:
        raise ValueError("MCP surface unavailable (provide --mcp-repo or existing capabilities.json)")

    # 5. Resolve public repo inventory (prune any newly private/quarantined repos & include BASE_PUBLIC_REPOS)
    if provenance_path and provenance_path.is_file():
        public_repos = load_public_repos(provenance_path)
    elif "public_repos" in existing_surfaces and existing_surfaces["public_repos"]:
        by_slug: dict[str, dict[str, Any]] = {
            entry["repo"]: dict(entry, visibility="public")
            for entry in BASE_PUBLIC_REPOS
        }
        for entry in existing_surfaces["public_repos"]:
            slug = entry.get("repo", "") if isinstance(entry, dict) else ""
            if (
                not slug.startswith("hanzoai/")
                or any(slug.startswith(p) for p in PRIVATE_REPO_PREFIXES)
                or slug in PRIVATE_HANZOAI_REPOS
            ):
                continue
            by_slug.setdefault(slug, dict(entry))
        public_repos = [by_slug[k] for k in sorted(by_slug)]
    else:
        public_repos = load_public_repos(None)

    # 6. Collect snapshot commits & deterministic timestamp
    hips_sha = git_rev_parse(root, "HEAD") or existing_commits.get("hips")
    openapi_sha = (
        git_rev_parse(openapi_repo, "origin/main")
        if openapi_repo and (openapi_repo / ".git").exists()
        else existing_commits.get("openapi")
    )
    snapshot_commits: dict[str, str] = {}
    for k, v in (
        ("hips", hips_sha),
        ("openapi", openapi_sha),
        ("cloud", cloud_sha),
        ("cli", cli_sha),
        ("mcp", mcp_sha),
    ):
        if v:
            snapshot_commits[k] = v

    # Deterministic generated_at: latest commit timestamp across inspected repos or existing generated_at
    timestamps = []
    for repo_path, ref in (
        (root, "HEAD"),
        (openapi_repo, "origin/main"),
        (cloud_repo, "origin/main"),
        (cli_repo, "origin/main"),
        (mcp_repo, "origin/main"),
    ):
        if repo_path and (repo_path / ".git").exists():
            ts = git_commit_iso(repo_path, ref)
            if ts:
                timestamps.append(ts)
    if timestamps:
        generated_at = max(timestamps)
    elif existing_doc and existing_doc.get("generated_at"):
        generated_at = existing_doc["generated_at"]
    else:
        generated_at = "2026-11-29T00:00:00Z"

    # 7. Assemble unified public capability universe (reconciled with capabilities.yaml)
    cap_to_declared_hips: dict[str, list[str]] = defaultdict(list)
    for hip_id, meta in hips.items():
        for c in meta["declared_capabilities"]:
            cap_to_declared_hips[c].append(hip_id)

    yaml_tags = set(domain_by_tag.keys())
    cloud_tags = set(api_surface["by_tag"].keys())
    hip_declared_tags = set(cap_to_declared_hips.keys())
    core_os_caps = {"os", "ui", "mods", "memory"}

    all_public_caps = sorted(
        ((yaml_tags | cloud_tags | hip_declared_tags) - set(EXCLUDED_OPERATOR_DOORS)) | core_os_caps
    )

    # Build app mapping per capability
    cap_apps: dict[str, set[str]] = defaultdict(set)
    for app in apps:
        aid = app["id"]
        # Automatic mapping via explicit APP_TO_CAPABILITIES
        for c in APP_TO_CAPABILITIES.get(aid, []):
            if c in all_public_caps:
                cap_apps[c].add(aid)
        # Also match if a capability's declared HIP is the app's canonical HIP
        for c, hlist in cap_to_declared_hips.items():
            if c in all_public_caps and app["hip"] in hlist:
                cap_apps[c].add(aid)
        if aid in all_public_caps:
            cap_apps[aid].add(aid)

    # Build CLI command lookup per capability
    cli_top = set(cli_surface.get("top_level_commands", []))
    cli_products = set(cli_surface.get("generated_product_groups", []))
    cap_cli: dict[str, set[str]] = defaultdict(set)
    for cmd, caps in CLI_TOPLEVEL_TO_CAPS.items():
        if cmd in cli_top:
            for c in caps:
                cap_cli[c].add(f"hanzo {cmd}")
    for prod in cli_products:
        if prod in all_public_caps:
            cap_cli[prod].add(f"hanzo {prod}")

    # Build MCP tool lookup per capability
    mcp_canonical = set(mcp_surface.get("canonical_tools", []))
    mcp_catalog = set(mcp_surface.get("catalog_services", []))
    cap_mcp: dict[str, set[str]] = defaultdict(set)
    for tool, caps in MCP_TOOL_CAPABILITIES.items():
        if tool in mcp_canonical:
            for c in caps:
                cap_mcp[c].add(tool)
    for svc in mcp_catalog:
        if svc in all_public_caps and "hanzo" in mcp_canonical:
            cap_mcp[svc].add("hanzo")

    # Build each capability record
    capabilities_list: list[dict[str, Any]] = []
    for cap_id in all_public_caps:
        if cap_id not in CAPABILITY_PLACEMENT:
            raise ValueError(f"Unplaced capability {cap_id!r}: add to CAPABILITY_PLACEMENT")
        layer_id, system_id = CAPABILITY_PLACEMENT[cap_id]

        # Hips: declared + supplemental + related app HIPs (all verified in HIPs/)
        cap_hip_set: set[str] = set()
        for h in cap_to_declared_hips.get(cap_id, []):
            if h in hips:
                cap_hip_set.add(h)
        for h in SUPPLEMENTAL_CAPABILITY_HIPS.get(cap_id, []):
            if h in hips:
                cap_hip_set.add(h)
        # If an app shares exact ID with capability, include its HIP
        if cap_id in app_by_id and app_by_id[cap_id]["hip"] in hips:
            cap_hip_set.add(app_by_id[cap_id]["hip"])
        cap_hips = sorted(cap_hip_set)

        # Owning repo (verified public hanzoai/* ONLY)
        owning_repo = PUBLIC_OWNING_REPOS.get(cap_id, "hanzoai/cloud")

        # API surface stats
        tag_stats = api_surface["by_tag"].get(cap_id)
        api_op_count = tag_stats["operations"] if tag_stats else 0
        api_prefixes = list(tag_stats["prefixes"]) if tag_stats else []
        if cap_id in doors and cap_id not in EXCLUDED_OPERATOR_DOORS:
            door_desc = doors[cap_id]
            m_p = re.search(r"(/[A-Za-z0-9_./-]+)", door_desc)
            if m_p and not any(m_p.group(1).startswith(p) for p in INTERNAL_PATH_PREFIXES):
                p_clean = m_p.group(1).rstrip("/")
                if p_clean not in api_prefixes:
                    api_prefixes.append(p_clean)
        api_prefixes = sorted(set(api_prefixes))

        # Related apps
        rel_apps = sorted(cap_apps.get(cap_id, set()))
        has_live_app = any(app_by_id[a]["status"] == "live" for a in rel_apps if a in app_by_id)

        # Deterministic, evidence-based status derivation
        hip_statuses = {hips[h]["status"] for h in cap_hips if h in hips}
        hip_shipped = any(
            hips[h]["implementation_go"] == "shipped" or hips[h]["implementation_rust"] == "shipped"
            for h in cap_hips
            if h in hips
        )
        hip_partial = any(
            hips[h]["implementation_go"] == "partial" or hips[h]["implementation_rust"] == "partial"
            for h in cap_hips
            if h in hips
        )
        in_yaml = cap_id in yaml_tags
        is_ga_door = cap_id in doors and cap_id not in EXCLUDED_OPERATOR_DOORS

        if is_ga_door:
            status = "production"
        elif api_op_count > 0 and (in_yaml or has_live_app or hip_shipped):
            status = "production"
        elif cap_id in {"dev", "ui", "ledger"} and (has_live_app or hip_shipped or "Final" in hip_statuses):
            status = "production"
        elif api_op_count > 0 or in_yaml or hip_partial or rel_apps:
            if cap_id == "os":
                status = "planned"
            else:
                status = "beta"
        else:
            status = "research"

        # Description (derived from HIP title/abstract, door note, or app summary)
        description = ""
        if cap_id in doors:
            description = doors[cap_id]
        elif cap_hips:
            primary_hip = cap_to_declared_hips.get(cap_id, cap_hips)[0]
            hmeta = hips[primary_hip]
            description = hmeta["abstract"] or hmeta["title"]
        elif cap_id in app_by_id:
            description = app_by_id[cap_id]["summary"]
        else:
            description = f"Hanzo {DISPLAY_NAME_OVERRIDES.get(cap_id, cap_id.replace('-', ' ').title())} public platform capability."

        name = DISPLAY_NAME_OVERRIDES.get(cap_id, cap_id.replace("-", " ").title())
        marketing_url = f"https://hanzo.ai/{cap_id}" if cap_id in app_by_id else "https://hanzo.ai"

        capabilities_list.append(
            {
                "id": cap_id,
                "name": name,
                "description": description,
                "layer": layer_id,
                "system": system_id,
                "openapi_domain": domain_by_tag.get(cap_id),
                "owning_repo": owning_repo,
                "hips": cap_hips,
                "status": status,
                "api_prefixes": api_prefixes,
                "api_operation_count": api_op_count,
                "cli_commands": sorted(cap_cli.get(cap_id, set())),
                "mcp_tools": sorted(cap_mcp.get(cap_id, set())),
                "related_apps": rel_apps,
                "docs_url": f"https://docs.hanzo.ai/{cap_id}",
                "marketing_url": marketing_url,
                "cross_cutting": cap_id in CROSS_CUTTING_CAPABILITIES,
            }
        )

    # 8. Build layers (L01..L11) with derived owning capabilities and HIPs
    layers_out: list[dict[str, Any]] = []
    for ldef in LAYER_DEFS:
        lid = ldef["id"]
        owned_caps = sorted(c["id"] for c in capabilities_list if c["layer"] == lid)
        layer_hips = set(h for h in ldef["core_hips"] if h in hips)
        for c in capabilities_list:
            if c["layer"] == lid:
                layer_hips.update(c["hips"])
        layers_out.append(
            {
                "id": lid,
                "name": ldef["name"],
                "description": ldef["description"],
                "systems": list(ldef["systems"]),
                "capabilities": owned_caps,
                "hips": sorted(layer_hips),
            }
        )

    # 9. Build systems (S01..S06) with derived layers, capabilities, HIPs, apps
    systems_out: list[dict[str, Any]] = []
    for sdef in SYSTEM_DEFS:
        sid = sdef["id"]
        owned_caps = sorted(c["id"] for c in capabilities_list if c["system"] == sid)
        sys_hips: set[str] = set()
        sys_apps: set[str] = set()
        for c in capabilities_list:
            if c["system"] == sid:
                sys_hips.update(c["hips"])
                sys_apps.update(c["related_apps"])
        systems_out.append(
            {
                "id": sid,
                "name": sdef["name"],
                "description": sdef["description"],
                "layers": list(sdef["layers"]),
                "capabilities": owned_caps,
                "hips": sorted(sys_hips),
                "apps": sorted(sys_apps),
                "addressed_categories": list(sdef["addressed_categories"]),
                "addressed_categories_note": sdef["addressed_categories_note"],
            }
        )

    # 9b. Build 6 Core Architectural Systems (C01..C06)
    core_systems_out: list[dict[str, Any]] = []
    for csdef in CORE_SYSTEM_DEFS:
        cs_layers = list(csdef["layers"])
        cs_caps = sorted(c["id"] for c in capabilities_list if c["layer"] in cs_layers)
        cs_hips = set(h for h in csdef["core_hips"] if h in hips)
        for c in capabilities_list:
            if c["layer"] in cs_layers:
                cs_hips.update(c["hips"])
        core_systems_out.append(
            {
                "id": csdef["id"],
                "slug": csdef["slug"],
                "name": csdef["name"],
                "description": csdef["description"],
                "layers": cs_layers,
                "customer_systems": list(csdef["customer_systems"]),
                "capabilities": cs_caps,
                "hips": sorted(cs_hips),
            }
        )

    # 9c. Build External Open Standards Mapping (strictly interoperable_target_only)
    cap_id_set = {c["id"] for c in capabilities_list}
    external_standards_out: list[dict[str, Any]] = []
    for esdef in EXTERNAL_STANDARD_DEFS:
        verified_hips = sorted(h for h in esdef["hips"] if h in hips)
        verified_caps = sorted(c for c in esdef["capabilities"] if c in cap_id_set)
        external_standards_out.append(
            {
                "id": esdef["id"],
                "name": esdef["name"],
                "standards_body": esdef["standards_body"],
                "affiliation": "interoperable_target_only",
                "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
                "specifications": list(esdef["specifications"]),
                "hips": verified_hips,
                "capabilities": verified_caps,
            }
        )

    # 10. Compute MCP 99-app coverage audit
    mcp_out = dict(mcp_surface)
    mcp_out["app_catalog_coverage"] = compute_mcp_app_coverage(
        apps, {c["id"]: c["related_apps"] for c in capabilities_list}, mcp_surface
    )

    # 11. Compute reconciliation & exact machine-derived coverage_metrics
    mapped_apps = sorted({aid for c in capabilities_list for aid in c["related_apps"]})
    unmapped_apps = sorted(set(app_by_id.keys()) - set(mapped_apps))
    live_apps = sum(1 for a in apps if a["status"] == "live")
    beta_apps = sum(1 for a in apps if a["status"] == "beta")
    hips_by_status = dict(sorted(Counter(h["status"] for h in hips.values() if h["status"]).items()))
    caps_by_status = dict(sorted(Counter(c["status"] for c in capabilities_list).items()))

    reconciliation = {
        "openapi_capabilities_yaml": {
            "domains": len(domains),
            "total_tags": len(yaml_tags),
            "public_tags": len(yaml_tags - set(EXCLUDED_OPERATOR_DOORS)),
            "excluded_operator_doors": list(EXCLUDED_OPERATOR_DOORS),
            "ratchet_file": "capability-coverage.txt",
            "ratchet_count": len(ratchet_entries),
        },
        "app_catalog": {
            "file": "app-catalog.json",
            "total_apps": len(apps),
            "live_apps": live_apps,
            "beta_apps": beta_apps,
            "suites": len({a["suite"] for a in apps}),
            "mapped_apps": len(mapped_apps),
            "unmapped_apps": unmapped_apps,
        },
        "app_marketing_catalog": {
            "file": "app-marketing-catalog.json",
            "schema_version": MARKETING_SCHEMA_VERSION,
            "total_apps": len(apps),
            "suites": len(SUITE_SPECS),
            "co_creation_role": CO_CREATION_PROGRAM["role"],
            "co_creation_tagline": CO_CREATION_PROGRAM["tagline"],
        },
    }

    coverage_metrics = {
        "total_hips": len(hips),
        "hips_by_status": hips_by_status,
        "total_apps": len(apps),
        "live_apps": live_apps,
        "beta_apps": beta_apps,
        "total_layers": len(layers_out),
        "total_systems": len(systems_out),
        "total_core_systems": len(core_systems_out),
        "total_capabilities": len(capabilities_list),
        "capabilities_by_status": caps_by_status,
        "cross_cutting_capabilities": sum(1 for c in capabilities_list if c["cross_cutting"]),
        "external_standards_mapped": len(external_standards_out),
        "public_api_paths": api_surface["public_paths"],
        "public_api_operations": api_surface["public_operations"],
        "cli_commands": len(cli_surface["top_level_commands"]),
        "cli_product_groups": len(cli_surface["generated_product_groups"]),
        "cli_product_operations": cli_surface["generated_product_operations"],
        "mcp_canonical_tools": len(mcp_out["canonical_tools"]),
        "mcp_catalog_services": len(mcp_out["catalog_services"]),
        "public_repos_classified": len(public_repos),
    }

    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": generated_at,
        "snapshot_commits": snapshot_commits,
        "layers": layers_out,
        "systems": systems_out,
        "core_systems": core_systems_out,
        "external_standards": external_standards_out,
        "capabilities": capabilities_list,
        "surfaces": {
            "api": api_surface,
            "cli": cli_surface,
            "mcp": mcp_out,
            "public_repos": public_repos,
        },
        "reconciliation": reconciliation,
        "coverage_metrics": coverage_metrics,
    }


# ---------------------------------------------------------------------------
# 99-App Marketing, Iconography & Co-Creation Projection
# ---------------------------------------------------------------------------
def build_marketing_catalog(root: Path, generated_at: str) -> dict[str, Any]:
    """Generate `app-marketing-catalog.json` deterministically from app-catalog.json and HIPs/."""
    hips = parse_hips(root)
    if not hips:
        raise ValueError("HIPs/ directory is empty or missing")
    app_catalog_path = root / "app-catalog.json"
    if not app_catalog_path.is_file():
        raise ValueError("app-catalog.json is missing")
    app_catalog = json.loads(app_catalog_path.read_text(encoding="utf-8"))
    apps: list[dict[str, Any]] = app_catalog["apps"]

    std_by_id = {s["id"]: s for s in EXTERNAL_STANDARD_DEFS}
    suite_by_catalog_name = {s["catalog_suite"]: s for s in SUITE_SPECS}

    suites_out: list[dict[str, Any]] = []
    for sdef in SUITE_SPECS:
        suite_app_ids = [a["id"] for a in apps if a["suite"] == sdef["catalog_suite"]]
        suites_out.append(
            {
                "number": sdef["number"],
                "id": sdef["id"],
                "name": sdef["name"],
                "catalog_suite": sdef["catalog_suite"],
                "tagline": sdef["tagline"],
                "app_ids": suite_app_ids,
            }
        )

    apps_out: list[dict[str, Any]] = []
    for app in apps:
        aid = app["id"]
        spec = APP_MARKETING_SPECS.get(aid)
        if spec is None:
            raise ValueError(f"missing APP_MARKETING_SPECS entry for app {aid!r}")
        hip_id = app["hip"]
        if hip_id not in hips:
            raise ValueError(f"app {aid!r} references nonexistent {hip_id}")
        hip_slug = Path(hips[hip_id]["file"]).stem
        suite_meta = suite_by_catalog_name.get(app["suite"])
        if suite_meta is None:
            raise ValueError(f"app {aid!r} belongs to unknown suite {app['suite']!r}")

        ext_stds = []
        for sid in spec["external_standards"]:
            smeta = std_by_id.get(sid)
            if smeta is None:
                raise ValueError(f"app {aid!r} references unknown external standard {sid!r}")
            ext_stds.append(
                {
                    "id": sid,
                    "name": smeta["name"],
                    "affiliation": "interoperable_target_only",
                }
            )

        apps_out.append(
            {
                "number": app["number"],
                "id": aid,
                "name": app["name"],
                "suite": app["suite"],
                "suite_display": suite_meta["name"],
                "suite_tagline": suite_meta["tagline"],
                "tagline": spec["tagline"],
                "description": app["summary"],
                "extended_description": spec["extended_description"],
                "customer_outcomes": list(spec["customer_outcomes"]),
                "target_audiences": list(spec["target_audiences"]),
                "alternative_categories": list(spec["alternative_categories"]),
                "familiar_alternatives": list(spec["familiar_alternatives"]),
                "familiar_alternatives_note": FAMILIAR_ALTERNATIVES_NOTE,
                "verified_migration_capabilities": list(spec.get("verified_migration_capabilities", [])),
                "icon_id": f"hanzo-app-{aid}",
                "icon_concept": spec["icon_concept"],
                "marketing_route": f"https://hanzo.ai/{aid}",
                "app_route": f"https://hanzo.app/{aid}",
                "docs_route": f"https://hips.hanzo.ai/docs/{hip_slug}",
                "contribute_route": f"https://hanzo.app/{aid}?contribute=1",
                "research_objectives": list(spec["research_objectives"]),
                "hip": hip_id,
                "external_standards": ext_stds,
                "status": app["status"],
                "reveal_state": "revealed" if app["status"] == "live" else "mystery",
                "coming_soon": app["status"] != "live",
                "tier": app["tier"],
                "co_creation": {
                    "tagline": CO_CREATION_PROGRAM["tagline"],
                    "role": CO_CREATION_PROGRAM["role"],
                    "contribute_route": f"https://hanzo.app/{aid}?contribute=1",
                    "contribution_types": list(CO_CREATION_CONTRIBUTION_TYPES),
                    "participation_optional": True,
                    "arbitrary_write_access": False,
                    "guaranteed_compensation": False,
                    "disclosure": CO_CREATION_DISCLOSURE,
                },
            }
        )

    live_count = sum(1 for a in apps if a["status"] == "live")
    beta_count = sum(1 for a in apps if a["status"] == "beta")
    availability = dict(app_catalog.get("availability", {}))
    availability["live_count"] = live_count
    availability["beta_count"] = beta_count
    availability["revealed_count"] = live_count
    availability["mystery_count"] = beta_count

    return {
        "schema_version": MARKETING_SCHEMA_VERSION,
        "generated_at": generated_at,
        "brand": app_catalog["brand"],
        "runtime": app_catalog["runtime"],
        "source_catalog": "app-catalog.json",
        "initial_count": len(apps_out),
        "suite_count": len(suites_out),
        "apps_per_suite": 9,
        "availability": availability,
        "disclosures": {
            "familiar_alternatives": FAMILIAR_ALTERNATIVES_NOTE,
            "external_standards": EXTERNAL_STANDARDS_DISCLAIMER,
            "co_creation": CO_CREATION_DISCLOSURE,
            "reveal_policy": (
                "Only verified live applications are revealed publicly; unreleased beta "
                "applications remain mystery coming-soon entries until verified release evidence lands."
            ),
        },
        "co_creation_program": dict(CO_CREATION_PROGRAM),
        "suites": suites_out,
        "apps": apps_out,
    }


def validate_marketing_catalog(root: Path, doc: Any) -> list[tuple[str, str, str]]:
    """Validate app-marketing-catalog.json against app-catalog.json, HIPs/, and policy invariants."""
    errors: list[tuple[str, str, str]] = []

    def err(where: str, msg: str) -> None:
        errors.append(("CAP014", where, msg))

    if not isinstance(doc, dict):
        err("app-marketing-catalog.json", "root value must be a JSON object")
        return errors

    for key in (
        "schema_version",
        "brand",
        "runtime",
        "source_catalog",
        "initial_count",
        "suite_count",
        "availability",
        "disclosures",
        "co_creation_program",
        "suites",
        "apps",
    ):
        if key not in doc:
            err("app-marketing-catalog.json", f"missing required top-level field {key!r}")
    if errors:
        return errors

    app_catalog_path = root / "app-catalog.json"
    if not app_catalog_path.is_file():
        err("app-catalog.json", "missing app-catalog.json")
        return errors
    app_catalog = json.loads(app_catalog_path.read_text(encoding="utf-8"))
    src_apps = app_catalog.get("apps", [])
    src_by_id = {a["id"]: a for a in src_apps}
    hips = parse_hips(root)

    if doc.get("brand") != "Hanzo AI":
        err("brand", f"expected 'Hanzo AI', got {doc.get('brand')!r}")
    if doc.get("initial_count") != 99:
        err("initial_count", f"expected 99, got {doc.get('initial_count')!r}")
    if doc.get("suite_count") != 11:
        err("suite_count", f"expected 11, got {doc.get('suite_count')!r}")

    # Validate co_creation_program disclosures
    ccp = doc.get("co_creation_program", {})
    if ccp.get("tagline") != "Made for you. Built with you.":
        err("co_creation_program.tagline", "must be 'Made for you. Built with you.'")
    if ccp.get("role") != "Co-scientist":
        err("co_creation_program.role", "must be 'Co-scientist'")
    if ccp.get("contribution_types") != CO_CREATION_CONTRIBUTION_TYPES:
        err("co_creation_program.contribution_types", "must match canonical 11 contribution types")
    if ccp.get("participation_optional") is not True:
        err("co_creation_program", "participation_optional must be true")
    if ccp.get("arbitrary_write_access") is not False:
        err("co_creation_program", "arbitrary_write_access must be false")
    if ccp.get("guaranteed_compensation") is not False:
        err("co_creation_program", "guaranteed_compensation must be false")

    # Validate suites
    suites = doc.get("suites", [])
    if not isinstance(suites, list) or len(suites) != 11:
        err("suites", f"expected 11 suites, got {len(suites) if isinstance(suites, list) else type(suites).__name__}")
    else:
        for s in suites:
            if not isinstance(s, dict) or len(s.get("app_ids", [])) != 9:
                err(f"suite:{s.get('id', '?') if isinstance(s, dict) else '?'}", "each suite must contain exactly 9 app_ids")

    # Validate all 99 apps
    apps = doc.get("apps", [])
    if not isinstance(apps, list) or len(apps) != len(src_apps) or len(apps) != 99:
        err("apps", f"expected 99 apps matching app-catalog.json, got {len(apps) if isinstance(apps, list) else 0}")
        return errors

    seen_ids: set[str] = set()
    seen_icons: set[str] = set()
    seen_concepts: set[str] = set()
    valid_std_ids = set(REQUIRED_EXTERNAL_STANDARDS)

    for idx, entry in enumerate(apps, start=1):
        if not isinstance(entry, dict):
            err(f"apps[{idx}]", "entry must be an object")
            continue
        aid = entry.get("id", "")
        if aid in seen_ids:
            err(f"app:{aid}", "duplicate app id")
        seen_ids.add(aid)
        src = src_by_id.get(aid)
        if src is None:
            err(f"app:{aid}", "app id does not exist in app-catalog.json")
            continue

        if entry.get("number") != src["number"] or entry.get("number") != idx:
            err(f"app:{aid}", f"number mismatch: {entry.get('number')} vs {src['number']}")
        if entry.get("name") != src["name"]:
            err(f"app:{aid}", f"name mismatch: {entry.get('name')!r} vs {src['name']!r}")
        if entry.get("suite") != src["suite"]:
            err(f"app:{aid}", f"suite mismatch: {entry.get('suite')!r} vs {src['suite']!r}")
        if entry.get("status") != src["status"]:
            err(f"app:{aid}", f"status mismatch (never fabricate live status): {entry.get('status')!r} vs {src['status']!r}")
        expected_reveal = "revealed" if src["status"] == "live" else "mystery"
        if entry.get("reveal_state") != expected_reveal:
            err(f"app:{aid}", f"reveal_state {entry.get('reveal_state')!r} != {expected_reveal!r}")
        expected_coming_soon = src["status"] != "live"
        if entry.get("coming_soon") is not expected_coming_soon:
            err(f"app:{aid}", f"coming_soon {entry.get('coming_soon')!r} != {expected_coming_soon!r}")
        if entry.get("hip") != src["hip"]:
            err(f"app:{aid}", f"hip mismatch: {entry.get('hip')!r} vs {src['hip']!r}")

        # Required rich marketing fields
        for str_field in ("tagline", "description", "extended_description", "icon_concept", "suite_tagline"):
            val = entry.get(str_field)
            if not isinstance(val, str) or len(val.strip()) < 5:
                err(f"app:{aid}", f"missing or too short {str_field!r}")

        for list_field in ("customer_outcomes", "target_audiences", "alternative_categories", "familiar_alternatives", "research_objectives"):
            val = entry.get(list_field)
            if not isinstance(val, list) or not val or not all(isinstance(x, str) and x.strip() for x in val):
                err(f"app:{aid}", f"{list_field!r} must be a non-empty list of strings")

        # Non-parity disclaimer on familiar alternatives
        fa_note = entry.get("familiar_alternatives_note", "")
        if not isinstance(fa_note, str) or "parity" not in fa_note.lower():
            err(f"app:{aid}", "familiar_alternatives_note must explicitly disclaim feature parity")

        # Honest migration list
        if not isinstance(entry.get("verified_migration_capabilities"), list):
            err(f"app:{aid}", "verified_migration_capabilities must be a list")

        # Unique icon_id and icon_concept
        icon_id = entry.get("icon_id")
        if icon_id != f"hanzo-app-{aid}":
            err(f"app:{aid}", f"icon_id must be 'hanzo-app-{aid}', got {icon_id!r}")
        elif icon_id in seen_icons:
            err(f"app:{aid}", f"duplicate icon_id {icon_id!r}")
        else:
            seen_icons.add(icon_id)

        concept = entry.get("icon_concept", "")
        if concept in seen_concepts:
            err(f"app:{aid}", f"duplicate icon_concept {concept!r}")
        else:
            seen_concepts.add(concept)

        # Canonical routes
        if entry.get("marketing_route") != f"https://hanzo.ai/{aid}":
            err(f"app:{aid}", f"invalid marketing_route {entry.get('marketing_route')!r}")
        if entry.get("app_route") != f"https://hanzo.app/{aid}":
            err(f"app:{aid}", f"invalid app_route {entry.get('app_route')!r}")
        if entry.get("contribute_route") != f"https://hanzo.app/{aid}?contribute=1":
            err(f"app:{aid}", f"invalid contribute_route {entry.get('contribute_route')!r}")

        hip_meta = hips.get(src["hip"])
        if hip_meta is None:
            err(f"app:{aid}", f"canonical HIP {src['hip']} does not exist in HIPs/")
        else:
            expected_docs = f"https://hips.hanzo.ai/docs/{Path(hip_meta['file']).stem}"
            if entry.get("docs_route") != expected_docs:
                err(f"app:{aid}", f"docs_route {entry.get('docs_route')!r} != {expected_docs!r}")

        # External standards with strict interoperable_target_only affiliation
        ext_stds = entry.get("external_standards")
        if not isinstance(ext_stds, list) or not ext_stds:
            err(f"app:{aid}", "external_standards must be a non-empty list")
        else:
            for st in ext_stds:
                if not isinstance(st, dict) or st.get("id") not in valid_std_ids:
                    err(f"app:{aid}", f"invalid external standard reference {st!r}")
                elif st.get("affiliation") != "interoperable_target_only":
                    err(f"app:{aid}", f"external standard {st.get('id')!r} must have affiliation 'interoperable_target_only'")

        # Co-creation metadata
        cc = entry.get("co_creation")
        if not isinstance(cc, dict):
            err(f"app:{aid}", "missing co_creation object")
        else:
            if cc.get("tagline") != "Made for you. Built with you.":
                err(f"app:{aid}", "co_creation.tagline must be 'Made for you. Built with you.'")
            if cc.get("role") != "Co-scientist":
                err(f"app:{aid}", "co_creation.role must be 'Co-scientist'")
            if cc.get("contribution_types") != CO_CREATION_CONTRIBUTION_TYPES:
                err(f"app:{aid}", "co_creation.contribution_types mismatch")
            if cc.get("participation_optional") is not True or cc.get("arbitrary_write_access") is not False or cc.get("guaranteed_compensation") is not False:
                err(f"app:{aid}", "co_creation safety flags violated")

    # Availability counts must match app-catalog.json exactly
    live_count = sum(1 for a in src_apps if a.get("status") == "live")
    beta_count = sum(1 for a in src_apps if a.get("status") == "beta")
    avail = doc.get("availability", {})
    if avail.get("live_count") != live_count or avail.get("beta_count") != beta_count:
        err(
            "availability",
            f"availability counts ({avail.get('live_count')} live, {avail.get('beta_count')} beta) "
            f"disagree with app-catalog.json ({live_count} live, {beta_count} beta)",
        )
    if avail.get("revealed_count") != live_count or avail.get("mystery_count") != beta_count:
        err(
            "availability",
            f"reveal counts ({avail.get('revealed_count')} revealed, {avail.get('mystery_count')} mystery) "
            f"disagree with app-catalog.json ({live_count} live, {beta_count} beta)",
        )

    # CAP015: Retired/forbidden vocabulary, AGPL/GPL claims, and zero private-org leaks
    for path, token, reason in find_forbidden_catalog_terms(
        app_catalog, allow_private_org=True
    ):
        errors.append(("CAP015", f"app-catalog.json:{path}", f"forbidden term {token!r}: {reason}"))
    for path, token, reason in find_forbidden_catalog_terms(
        doc, allow_private_org=False
    ):
        errors.append(("CAP015", f"app-marketing-catalog.json:{path}", f"forbidden term {token!r}: {reason}"))

    return errors


# ---------------------------------------------------------------------------
# CI Drift Gate (--check)
# ---------------------------------------------------------------------------
def validate_registry(
    root: Path,
    doc: Any,
    *,
    capabilities_yaml_path: str | None = None,
    openapi_repo: Path | None = None,
) -> list[tuple[str, str, str]]:
    """Validate capabilities.json against HIPs/, app-catalog.json, and openapi/capabilities.yaml."""
    errors: list[tuple[str, str, str]] = []

    def err(code: str, where: str, msg: str) -> None:
        errors.append((code, where, msg))

    required_top = (
        "schema_version",
        "generated_at",
        "snapshot_commits",
        "layers",
        "systems",
        "core_systems",
        "external_standards",
        "capabilities",
        "surfaces",
        "reconciliation",
        "coverage_metrics",
    )
    if not isinstance(doc, dict):
        err("CAP001", "capabilities.json", "root value must be a JSON object")
        return errors
    for key in required_top:
        if key not in doc:
            err("CAP001", "capabilities.json", f"missing required top-level field {key!r}")
    if errors:
        return errors

    # CAP012: snapshot_commits
    commits = doc.get("snapshot_commits")
    if not isinstance(commits, dict) or not commits:
        err("CAP012", "snapshot_commits", "must be a non-empty object of repo -> 40-char hex SHA")
    else:
        for repo_key, sha in commits.items():
            if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
                err("CAP012", f"snapshot_commits.{repo_key}", f"invalid commit SHA {sha!r}")

    # Load ground-truth corpus
    hips = parse_hips(root)
    app_catalog_path = root / "app-catalog.json"
    if not app_catalog_path.is_file():
        err("CAP001", "app-catalog.json", "missing app-catalog.json")
        return errors
    app_catalog = json.loads(app_catalog_path.read_text(encoding="utf-8"))
    apps = app_catalog.get("apps", [])
    app_ids = {a["id"] for a in apps}

    # CAP002: exact 11 layers L01..L11
    expected_layers = [f"L{i:02d}" for i in range(1, 12)]
    layers = doc.get("layers", [])
    if not isinstance(layers, list):
        err("CAP002", "layers", "must be a list")
        layer_ids: list[str] = []
    else:
        layer_ids = [l.get("id", "") for l in layers if isinstance(l, dict)]
        if len(layer_ids) != len(set(layer_ids)):
            err("CAP002", "layers", "duplicate layer IDs detected")
        if layer_ids != expected_layers:
            err("CAP002", "layers", f"expected {expected_layers}, got {layer_ids}")

    # CAP003: exact 6 systems S01..S06
    expected_systems = [f"S{i:02d}" for i in range(1, 7)]
    systems = doc.get("systems", [])
    if not isinstance(systems, list):
        err("CAP003", "systems", "must be a list")
        system_ids: list[str] = []
    else:
        system_ids = [s.get("id", "") for s in systems if isinstance(s, dict)]
        if len(system_ids) != len(set(system_ids)):
            err("CAP003", "systems", "duplicate system IDs detected")
        if system_ids != expected_systems:
            err("CAP003", "systems", f"expected {expected_systems}, got {system_ids}")
        for s in systems:
            if not isinstance(s, dict):
                continue
            sid = s.get("id", "?")
            if not s.get("addressed_categories") or not isinstance(s.get("addressed_categories"), list):
                err("CAP003", sid, "missing addressed_categories list")
            note = s.get("addressed_categories_note", "")
            if not isinstance(note, str) or "parity" not in note.lower():
                err("CAP003", sid, "missing explicit non-parity disclaimer in addressed_categories_note")

    # CAP004 / CAP005 / CAP006 / CAP009: capabilities validation
    caps = doc.get("capabilities", [])
    if not isinstance(caps, list) or not caps:
        err("CAP004", "capabilities", "must be a non-empty list")
        return errors

    seen_cap_ids: set[str] = set()
    layer_to_caps_from_caps: dict[str, set[str]] = defaultdict(set)
    system_to_caps_from_caps: dict[str, set[str]] = defaultdict(set)
    mapped_apps: set[str] = set()

    required_cap_fields = (
        "id",
        "name",
        "description",
        "layer",
        "system",
        "owning_repo",
        "hips",
        "status",
        "api_prefixes",
        "api_operation_count",
        "cli_commands",
        "mcp_tools",
        "related_apps",
        "docs_url",
        "marketing_url",
        "cross_cutting",
    )

    for c in caps:
        if not isinstance(c, dict):
            err("CAP004", "capabilities", "entry is not an object")
            continue
        cid = c.get("id", "")
        if not isinstance(cid, str) or not re.fullmatch(r"[a-z0-9_-]+", cid):
            err("CAP004", str(cid), f"invalid capability id {cid!r}")
            continue
        if cid in seen_cap_ids:
            err("CAP004", cid, "duplicate capability ID")
        seen_cap_ids.add(cid)

        for field in required_cap_fields:
            if field not in c:
                err("CAP004", cid, f"missing required field {field!r}")
        if c.get("layer") not in set(expected_layers):
            err("CAP004", cid, f"invalid layer {c.get('layer')!r}")
        else:
            layer_to_caps_from_caps[c["layer"]].add(cid)
        if c.get("system") not in set(expected_systems):
            err("CAP004", cid, f"invalid system {c.get('system')!r}")
        else:
            system_to_caps_from_caps[c["system"]].add(cid)
        if c.get("status") not in VALID_STATUSES:
            err("CAP004", cid, f"invalid status {c.get('status')!r}")
        if not isinstance(c.get("cross_cutting"), bool):
            err("CAP004", cid, "cross_cutting must be boolean")

        # CAP005: HIP references
        for h in c.get("hips", []):
            if h not in hips:
                err("CAP005", f"capability:{cid}", f"references nonexistent {h}")

        # CAP006: app references
        for aid in c.get("related_apps", []):
            if aid not in app_ids:
                err("CAP006", f"capability:{cid}", f"references unknown app {aid!r}")
            else:
                mapped_apps.add(aid)

        # CAP009: public boundary
        repo = c.get("owning_repo", "")
        if (
            not isinstance(repo, str)
            or any(repo.startswith(p) for p in PRIVATE_REPO_PREFIXES)
            or repo in PRIVATE_HANZOAI_REPOS
            or not repo.startswith("hanzoai/")
        ):
            err("CAP009", f"capability:{cid}", f"owning_repo {repo!r} violates public-only boundary")
        for prefix in c.get("api_prefixes", []):
            if any(prefix == p or prefix.startswith(p + "/") for p in INTERNAL_PATH_PREFIXES) or "/internal/" in prefix:
                err("CAP009", f"capability:{cid}", f"api_prefix {prefix!r} exposes internal/admin route")
            if any(prefix == p or prefix.startswith(p + "/") for p in FORBIDDEN_NONCANONICAL_PREFIXES):
                err(
                    "CAP009",
                    f"capability:{cid}",
                    f"api_prefix {prefix!r} violates HIP-0119/HIP-0128 canonical /v1/<svc> namespace",
                )

    # CAP005 on layers and systems; CAP006 on systems; CAP011 cross-link consistency
    for l in layers:
        if not isinstance(l, dict):
            continue
        lid = l.get("id", "?")
        for h in l.get("hips", []):
            if h not in hips:
                err("CAP005", f"layer:{lid}", f"references nonexistent {h}")
        declared = sorted(l.get("capabilities", []))
        actual = sorted(layer_to_caps_from_caps.get(lid, set()))
        if declared != actual:
            err("CAP011", f"layer:{lid}", f"capabilities list disagrees with capability.layer assignments")

    for s in systems:
        if not isinstance(s, dict):
            continue
        sid = s.get("id", "?")
        for h in s.get("hips", []):
            if h not in hips:
                err("CAP005", f"system:{sid}", f"references nonexistent {h}")
        for aid in s.get("apps", []):
            if aid not in app_ids:
                err("CAP006", f"system:{sid}", f"references unknown app {aid!r}")
        declared = sorted(s.get("capabilities", []))
        actual = sorted(system_to_caps_from_caps.get(sid, set()))
        if declared != actual:
            err("CAP011", f"system:{sid}", f"capabilities list disagrees with capability.system assignments")

    # CAP009 on public_repos
    surfaces = doc.get("surfaces", {})
    for rentry in surfaces.get("public_repos", []):
        rslug = rentry.get("repo", "") if isinstance(rentry, dict) else ""
        if (
            not rslug.startswith("hanzoai/")
            or any(rslug.startswith(p) for p in PRIVATE_REPO_PREFIXES)
            or rslug in PRIVATE_HANZOAI_REPOS
        ):
            err("CAP009", "surfaces.public_repos", f"non-public repo {rslug!r} found in public projection")

    # CAP007: every app in app-catalog.json mapped
    unmapped = sorted(app_ids - mapped_apps)
    if unmapped:
        err("CAP007", "app-catalog.json", f"{len(unmapped)} unmapped app(s): {', '.join(unmapped[:10])}")

    # CAP008: reconcile with openapi/capabilities.yaml when available
    yaml_text, _ = resolve_capabilities_yaml(root, capabilities_yaml_path, openapi_repo)
    if yaml_text is not None:
        _, domain_by_tag, _ = parse_capabilities_yaml_text(yaml_text)
        excluded = set(
            doc.get("reconciliation", {})
            .get("openapi_capabilities_yaml", {})
            .get("excluded_operator_doors", EXCLUDED_OPERATOR_DOORS)
        )
        public_yaml_tags = set(domain_by_tag.keys()) - excluded
        missing_from_registry = sorted(public_yaml_tags - seen_cap_ids)
        if missing_from_registry:
            err(
                "CAP008",
                "openapi/capabilities.yaml",
                f"public capability tag(s) missing from capabilities.json: {', '.join(missing_from_registry)}",
            )

    # CAP013: core_systems (C01..C06) and external_standards (strictly interoperable_target_only)
    expected_core_systems = [f"C{i:02d}" for i in range(1, 7)]
    core_systems = doc.get("core_systems", [])
    if not isinstance(core_systems, list):
        err("CAP013", "core_systems", "must be a list")
    else:
        cs_ids = [cs.get("id", "") for cs in core_systems if isinstance(cs, dict)]
        if cs_ids != expected_core_systems:
            err("CAP013", "core_systems", f"expected {expected_core_systems}, got {cs_ids}")
        for cs in core_systems:
            if not isinstance(cs, dict):
                continue
            csid = cs.get("id", "?")
            for h in cs.get("hips", []):
                if h not in hips:
                    err("CAP005", f"core_system:{csid}", f"references nonexistent {h}")
            for c_ref in cs.get("capabilities", []):
                if c_ref not in seen_cap_ids:
                    err("CAP013", f"core_system:{csid}", f"references unknown capability {c_ref!r}")

    ext_standards = doc.get("external_standards", [])
    if not isinstance(ext_standards, list):
        err("CAP013", "external_standards", "must be a list")
    else:
        seen_std_ids = [es.get("id", "") for es in ext_standards if isinstance(es, dict)]
        if len(seen_std_ids) != len(set(seen_std_ids)):
            err("CAP013", "external_standards", "duplicate external standard IDs")
        missing_stds = [sid for sid in REQUIRED_EXTERNAL_STANDARDS if sid not in set(seen_std_ids)]
        if missing_stds:
            err("CAP013", "external_standards", f"missing required external standards: {', '.join(missing_stds)}")
        for es in ext_standards:
            if not isinstance(es, dict):
                continue
            esid = es.get("id", "?")
            if es.get("affiliation") != "interoperable_target_only":
                err(
                    "CAP013",
                    f"external_standard:{esid}",
                    f"affiliation must be 'interoperable_target_only', got {es.get('affiliation')!r}",
                )
            disc = es.get("disclaimer", "")
            if not isinstance(disc, str) or "no official" not in disc.lower():
                err("CAP013", f"external_standard:{esid}", "disclaimer must explicitly disclaim official membership/endorsement")
            if not es.get("hips"):
                err("CAP013", f"external_standard:{esid}", "must map to at least one verified HIP")
            for h in es.get("hips", []):
                if h not in hips:
                    err("CAP005", f"external_standard:{esid}", f"references nonexistent {h}")
            for c_ref in es.get("capabilities", []):
                if c_ref not in seen_cap_ids:
                    err("CAP013", f"external_standard:{esid}", f"references unknown capability {c_ref!r}")

    # CAP010: exact coverage_metrics verification (zero hardcoded/stale counts)
    cm = doc.get("coverage_metrics", {})
    live_apps = sum(1 for a in apps if a.get("status") == "live")
    beta_apps = sum(1 for a in apps if a.get("status") == "beta")
    expected_metrics = {
        "total_hips": len(hips),
        "total_apps": len(apps),
        "live_apps": live_apps,
        "beta_apps": beta_apps,
        "total_layers": len(layers),
        "total_systems": len(systems),
        "total_core_systems": len(core_systems) if isinstance(core_systems, list) else 0,
        "total_capabilities": len(caps),
        "cross_cutting_capabilities": sum(1 for c in caps if isinstance(c, dict) and c.get("cross_cutting") is True),
        "external_standards_mapped": len(ext_standards) if isinstance(ext_standards, list) else 0,
        "public_api_paths": surfaces.get("api", {}).get("public_paths"),
        "public_api_operations": surfaces.get("api", {}).get("public_operations"),
        "cli_commands": len(surfaces.get("cli", {}).get("top_level_commands", [])),
        "cli_product_groups": len(surfaces.get("cli", {}).get("generated_product_groups", [])),
        "cli_product_operations": surfaces.get("cli", {}).get("generated_product_operations"),
        "mcp_canonical_tools": len(surfaces.get("mcp", {}).get("canonical_tools", [])),
        "mcp_catalog_services": len(surfaces.get("mcp", {}).get("catalog_services", [])),
        "public_repos_classified": len(surfaces.get("public_repos", [])),
    }
    for mkey, expected_val in expected_metrics.items():
        if cm.get(mkey) != expected_val:
            err("CAP010", f"coverage_metrics.{mkey}", f"recorded {cm.get(mkey)!r} != derived {expected_val!r}")

    expected_hip_statuses = dict(sorted(Counter(h["status"] for h in hips.values() if h["status"]).items()))
    if cm.get("hips_by_status") != expected_hip_statuses:
        err("CAP010", "coverage_metrics.hips_by_status", f"recorded {cm.get('hips_by_status')} != derived {expected_hip_statuses}")

    expected_cap_statuses = dict(sorted(Counter(c.get("status") for c in caps if isinstance(c, dict)).items()))
    if cm.get("capabilities_by_status") != expected_cap_statuses:
        err("CAP010", "coverage_metrics.capabilities_by_status", f"recorded {cm.get('capabilities_by_status')} != derived {expected_cap_statuses}")

    return errors


def parse_args(argv: list[str]) -> dict[str, Any]:
    opts: dict[str, Any] = {
        "check": False,
        "list": False,
        "root": Path(__file__).resolve().parent.parent,
        "capabilities_yaml": None,
        "openapi_repo": None,
        "cloud_repo": None,
        "cli_repo": None,
        "mcp_repo": None,
        "provenance": None,
    }
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--check":
            opts["check"] = True
        elif arg == "--list":
            opts["list"] = True
        elif arg in ("--root", "--capabilities-yaml", "--openapi-repo", "--cloud-repo", "--cli-repo", "--mcp-repo", "--provenance"):
            i += 1
            if i >= len(argv):
                raise SystemExit(f"missing value for {arg}")
            key = arg.lstrip("-").replace("-", "_")
            opts[key] = Path(argv[i]).resolve() if key != "capabilities_yaml" else argv[i]
        else:
            raise SystemExit(f"unknown argument: {arg}")
        i += 1
    return opts


def auto_discover_sibling(root: Path, name: str) -> Path | None:
    home = Path.home()
    for candidate in (
        root.parent / name,
        home / "work" / "hanzo" / name,
        home / "work" / "hanzoai" / name,
    ):
        if (candidate / ".git").exists():
            return candidate
    return None


def main(argv: list[str] | None = None) -> int:
    opts = parse_args(sys.argv[1:] if argv is None else argv)

    if opts["list"]:
        for code, desc in CHECKS:
            print(f"{code}  {desc}")
        return 0

    root: Path = opts["root"]
    out_path = root / "capabilities.json"
    mkt_path = root / "app-marketing-catalog.json"

    if opts["check"]:
        errs: list[tuple[str, str, str]] = []
        doc = None
        if not out_path.is_file():
            errs.append(("CAP001", "capabilities.json", "file does not exist"))
        else:
            try:
                doc = json.loads(out_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errs.append(("CAP001", "capabilities.json", f"invalid JSON ({exc})"))
            else:
                errs.extend(
                    validate_registry(
                        root,
                        doc,
                        capabilities_yaml_path=opts["capabilities_yaml"],
                        openapi_repo=opts["openapi_repo"],
                    )
                )

        if not mkt_path.is_file():
            errs.append(("CAP014", "app-marketing-catalog.json", "file does not exist"))
        else:
            try:
                mkt_doc = json.loads(mkt_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errs.append(("CAP014", "app-marketing-catalog.json", f"invalid JSON ({exc})"))
            else:
                errs.extend(validate_marketing_catalog(root, mkt_doc))

        if errs:
            for code, where, msg in errs:
                print(f"ERROR {code}  {where}: {msg}")
            by_code = Counter(c for c, _, _ in errs)
            print("\n" + ", ".join(f"{c}x{n}" for c, n in sorted(by_code.items())))
            return 1

        cm = doc["coverage_metrics"]
        print(
            f"capabilities.json + app-marketing-catalog.json verified: "
            f"{cm['total_layers']} layers, {cm['total_systems']} systems, {cm['total_core_systems']} core systems, "
            f"{cm['external_standards_mapped']} external standards, {cm['total_capabilities']} capabilities, "
            f"{cm['total_hips']} HIPs, {cm['total_apps']} apps ({cm['live_apps']} live, {cm['beta_apps']} beta), "
            f"{cm['public_api_paths']} public API paths / {cm['public_api_operations']} ops, "
            f"{cm['cli_commands']} CLI commands, {cm['mcp_canonical_tools']} MCP tools."
        )
        return 0

    # Discovery / generation mode
    existing_doc = None
    if out_path.is_file():
        try:
            existing_doc = json.loads(out_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing_doc = None

    openapi_repo = opts["openapi_repo"] or auto_discover_sibling(root, "openapi")
    cloud_repo = opts["cloud_repo"] or auto_discover_sibling(root, "cloud")
    cli_repo = opts["cli_repo"] or auto_discover_sibling(root, "cli")
    mcp_repo = opts["mcp_repo"] or auto_discover_sibling(root, "mcp")

    try:
        doc = build_registry(
            root,
            capabilities_yaml_path=opts["capabilities_yaml"],
            openapi_repo=openapi_repo,
            cloud_repo=cloud_repo,
            cli_repo=cli_repo,
            mcp_repo=mcp_repo,
            provenance_path=opts["provenance"],
            existing_doc=existing_doc,
        )
        mkt_doc = build_marketing_catalog(root, doc["generated_at"])
    except Exception as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 1

    errs = validate_registry(
        root,
        doc,
        capabilities_yaml_path=opts["capabilities_yaml"],
        openapi_repo=openapi_repo,
    )
    errs.extend(validate_marketing_catalog(root, mkt_doc))
    if errs:
        for code, where, msg in errs:
            print(f"REFUSED {code}  {where}: {msg}", file=sys.stderr)
        return 1

    out_path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    mkt_path.write_text(json.dumps(mkt_doc, indent=2) + "\n", encoding="utf-8")
    cm = doc["coverage_metrics"]
    print(
        f"wrote capabilities.json + app-marketing-catalog.json: "
        f"{cm['total_layers']} layers, {cm['total_systems']} systems, {cm['total_core_systems']} core systems, "
        f"{cm['external_standards_mapped']} external standards, {cm['total_capabilities']} capabilities, "
        f"{cm['total_hips']} HIPs, {cm['total_apps']} apps ({cm['live_apps']} live, {cm['beta_apps']} beta), "
        f"{cm['public_api_paths']} public API paths / {cm['public_api_operations']} ops, "
        f"{cm['cli_commands']} CLI commands, {cm['mcp_canonical_tools']} MCP tools, "
        f"{cm['public_repos_classified']} public repos."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
