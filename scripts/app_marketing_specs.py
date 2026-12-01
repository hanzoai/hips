#!/usr/bin/env python3
"""Canonical 99-app marketing, iconography, external standards, and co-creation specifications.

Imported by `scripts/discover-capabilities.py` to generate and validate
`app-marketing-catalog.json` alongside `capabilities.json` and `app-catalog.json`.

Design invariants:
  * Exact 11 suites x 9 applications = 99 applications matching `app-catalog.json`.
  * Exact user-approved taglines, familiar alternatives, and unique icon concepts.
  * Honest positioning: familiar alternatives are category positioning targets only,
    never claims of verified feature parity or third-party endorsement.
  * Honest migration capabilities: only verified migration workflows are listed;
    unverified migration workflows remain empty (`[]`).
  * Honest external standards: every external standard carries
    `affiliation: "interoperable_target_only"` (never membership or endorsement).
  * Honest co-creation: optional participation, no arbitrary write access, no
    guaranteed compensation without an approved funded program and accepted deliverable.
"""
from __future__ import annotations

from typing import Any

MARKETING_SCHEMA_VERSION = "1.0.0"

FAMILIAR_ALTERNATIVES_NOTE = (
    "Category positioning targets only; not a claim of verified feature parity, "
    "drop-in replacement, or third-party endorsement."
)

EXTERNAL_STANDARDS_DISCLAIMER = (
    "Interoperability target only (affiliation: interoperable_target_only). "
    "Hanzo AI claims no official membership, endorsement, certification, "
    "or standards-body authority."
)

CO_CREATION_DISCLOSURE = (
    "Participation is optional, does not grant arbitrary repository write access, "
    "and carries no guaranteed compensation without an approved funded program "
    "and an accepted deliverable."
)

CO_CREATION_CONTRIBUTION_TYPES: list[str] = [
    "product idea",
    "bug report",
    "HIP improvement",
    "code contribution",
    "model improvement",
    "research discovery",
    "compute contribution",
    "security improvement",
    "translation",
    "documentation",
    "application improvement",
]

CO_CREATION_PROGRAM: dict[str, Any] = {
    "tagline": "Made for you. Built with you.",
    "role": "Co-scientist",
    "contribution_types": list(CO_CREATION_CONTRIBUTION_TYPES),
    "participation_optional": True,
    "arbitrary_write_access": False,
    "guaranteed_compensation": False,
    "disclosure": CO_CREATION_DISCLOSURE,
}

# ---------------------------------------------------------------------------
# Canonical 6 Core Architectural Systems (C01..C06)
# ---------------------------------------------------------------------------
CORE_SYSTEM_DEFS: list[dict[str, Any]] = [
    {
        "id": "C01",
        "slug": "intelligence",
        "name": "Intelligence",
        "description": (
            "Unified multi-model AI inference, Zen open-weight model families, "
            "Enso learned routing, Kai structured decision plane, local/hosted "
            "inference engines, model training, evaluation, and scientific discovery."
        ),
        "layers": ["L05", "L07"],
        "customer_systems": ["S02", "S04"],
        "core_hips": [
            "HIP-0004", "HIP-0039", "HIP-0043", "HIP-0129", "HIP-0510",
            "HIP-0511", "HIP-1211", "HIP-1332", "HIP-1333", "HIP-1334",
            "HIP-1403",
        ],
    },
    {
        "id": "C02",
        "slug": "knowledge",
        "name": "Knowledge / Semantic Graph & Memory",
        "description": (
            "Hosted structured storage (Base), S3 object storage, Space VFS, "
            "KV stores, temporal semantic graphs, full-text and vector search, "
            "persistent semantic memory, knowledge bases, and web/code indexing."
        ),
        "layers": ["L03", "L05"],
        "customer_systems": ["S01"],
        "core_hips": [
            "HIP-0526", "HIP-1104", "HIP-1147", "HIP-1165", "HIP-1198",
            "HIP-1260", "HIP-1324", "HIP-1337", "HIP-1342",
        ],
    },
    {
        "id": "C03",
        "slug": "execution",
        "name": "Execution / Visor / Agents",
        "description": (
            "Visor isolated execution and supervision, autonomous coding and "
            "multi-agent orchestration, durable workflows, event-driven triggers, "
            "messaging buses, 19 canonical MCP tools, Skills, and Hanzo OS runtime."
        ),
        "layers": ["L04", "L06", "L10", "L11"],
        "customer_systems": ["S02", "S03"],
        "core_hips": [
            "HIP-0009", "HIP-0010", "HIP-0053", "HIP-0123", "HIP-0300",
            "HIP-1062", "HIP-1063", "HIP-1064", "HIP-1107", "HIP-1210",
            "HIP-1213", "HIP-1322", "HIP-1330", "HIP-1400", "HIP-1414",
        ],
    },
    {
        "id": "C04",
        "slug": "commerce",
        "name": "Commerce / Payments / Billing",
        "description": (
            "Merchant commerce, metered usage billing, payments, x402 machine "
            "settlement, double-entry accounting ledger, treasury, CRM, marketing, "
            "entity formation, cap tables, e-signature, and business operations."
        ),
        "layers": ["L09", "L11"],
        "customer_systems": ["S05"],
        "core_hips": [
            "HIP-0001", "HIP-0018", "HIP-1001", "HIP-1111", "HIP-1120",
            "HIP-1125", "HIP-1135", "HIP-1220", "HIP-1221", "HIP-1312",
            "HIP-1462",
        ],
    },
    {
        "id": "C05",
        "slug": "identity",
        "name": "Identity / IAM / KMS",
        "description": (
            "Unified IAM (hanzo.id), caller accounts, RBAC/ABAC authorization, "
            "post-quantum PKI and did:hanzo identity, KMS/Vault secret custody, "
            "tamper-evident audit trails, compliance, and trust boundaries."
        ),
        "layers": ["L02"],
        "customer_systems": ["S06", "S05"],
        "core_hips": [
            "HIP-0005", "HIP-0026", "HIP-0027", "HIP-0054", "HIP-0097",
            "HIP-0111", "HIP-0118", "HIP-0136", "HIP-0519", "HIP-1103",
            "HIP-1115", "HIP-1134", "HIP-1340", "HIP-1341",
        ],
    },
    {
        "id": "C06",
        "slug": "infrastructure",
        "name": "Infrastructure / Cloud / Edge / Node",
        "description": (
            "Sovereign compute fleets, linked nodes and edge runtimes, zero-trust "
            "networking, ingress, gateways, DNS, Cloud-in-a-Box PaaS, CI/CD, Git "
            "hosting, container registries, unified observability, and L1 chain relays."
        ),
        "layers": ["L01", "L08"],
        "customer_systems": ["S06"],
        "core_hips": [
            "HIP-0024", "HIP-0033", "HIP-0036", "HIP-0049", "HIP-0050",
            "HIP-0068", "HIP-0117", "HIP-0119", "HIP-0132", "HIP-1122",
            "HIP-1172", "HIP-1230", "HIP-1232", "HIP-1240",
        ],
    },
]

# ---------------------------------------------------------------------------
# External Open Standards Mapping (strictly interoperable_target_only)
# ---------------------------------------------------------------------------
EXTERNAL_STANDARD_DEFS: list[dict[str, Any]] = [
    {
        "id": "mcp",
        "name": "Model Context Protocol (MCP)",
        "standards_body": "Model Context Protocol Open Specification",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "MCP JSON-RPC 2.0 Tool, Resource & Prompt Protocol",
            "MCP stdio and Streamable HTTP Transports",
        ],
        "hips": [
            "HIP-0010", "HIP-0300", "HIP-0301", "HIP-1213", "HIP-1322", "HIP-1330",
        ],
        "capabilities": [
            "tool", "skills", "agent", "dev", "code", "lsp", "bot", "sources",
        ],
    },
    {
        "id": "openapi",
        "name": "OpenAPI Specification (OAS 3.1)",
        "standards_body": "OpenAPI Initiative",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "OpenAPI 3.1.0",
            "JSON Schema Draft 2020-12",
        ],
        "hips": [
            "HIP-0119", "HIP-0128", "HIP-0139", "HIP-0140", "HIP-1030", "HIP-1448",
        ],
        "capabilities": [
            "openapi", "gateway", "ai", "decisions", "commerce", "billing", "platform",
        ],
    },
    {
        "id": "w3c",
        "name": "W3C Web, Identity & Graphics Standards",
        "standards_body": "World Wide Web Consortium (W3C)",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "W3C Decentralized Identifiers (DIDs) v1.0",
            "W3C Verifiable Credentials Data Model",
            "W3C WebAuthn Level 2/3",
            "W3C HTML5, CSS, SVG, ARIA, WebRTC, WebGPU",
        ],
        "hips": [
            "HIP-0097", "HIP-0504", "HIP-0519", "HIP-1340", "HIP-1414",
            "HIP-1415", "HIP-1416", "HIP-1417", "HIP-1437", "HIP-1466",
        ],
        "capabilities": [
            "iam", "ui", "os", "studio", "authz", "wallet", "account",
        ],
    },
    {
        "id": "ietf",
        "name": "IETF Internet, Auth & Messaging Standards",
        "standards_body": "Internet Engineering Task Force (IETF)",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "OAuth 2.0 / 2.1 (RFC 6749, RFC 7636) & JWT/JOSE (RFC 7519)",
            "TLS 1.3 (RFC 8446), HTTP/2 & HTTP/3 QUIC (RFC 9114)",
            "WebSocket (RFC 6455), DNS (RFC 1035), ACME (RFC 8555)",
            "SMTP/IMAP/JMAP, iCalendar (RFC 5545), vCard (RFC 6350)",
        ],
        "hips": [
            "HIP-0026", "HIP-0049", "HIP-0054", "HIP-0068", "HIP-0111",
            "HIP-1060", "HIP-1127", "HIP-1133", "HIP-1341", "HIP-1430",
            "HIP-1431", "HIP-1432",
        ],
        "capabilities": [
            "iam", "dns", "domain", "gateway", "ingress", "network",
            "email", "notify", "webhook", "transport",
        ],
    },
    {
        "id": "openssf",
        "name": "OpenSSF Supply-Chain & Security Standards",
        "standards_body": "Open Source Security Foundation (OpenSSF)",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "SLSA Supply-Chain Levels for Software Artifacts",
            "SPDX / CycloneDX SBOM Formats",
            "Sigstore Artifact Signing & Transparency Logs",
        ],
        "hips": [
            "HIP-0005", "HIP-0027", "HIP-0074", "HIP-0136", "HIP-0270",
            "HIP-1047", "HIP-1103", "HIP-1115", "HIP-1134",
        ],
        "capabilities": [
            "sbom", "security", "audit", "compliance", "trust", "kms", "risk",
        ],
    },
    {
        "id": "oci",
        "name": "OCI Container & Artifact Specifications",
        "standards_body": "Open Container Initiative (OCI)",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "OCI Image Format Specification",
            "OCI Distribution Specification",
            "OCI Runtime Specification",
        ],
        "hips": [
            "HIP-0014", "HIP-0033", "HIP-0036", "HIP-0053", "HIP-0117",
            "HIP-0123", "HIP-1122", "HIP-1144", "HIP-1172", "HIP-1230",
        ],
        "capabilities": [
            "registry", "deploy", "platform", "compute", "sandbox", "ci", "blueprint",
        ],
    },
    {
        "id": "cncf",
        "name": "CNCF Cloud-Native Interoperability Targets",
        "standards_body": "Cloud Native Computing Foundation (CNCF)",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "Kubernetes Custom Resource Definitions (CRDs)",
            "OpenTelemetry (OTLP Traces, Metrics & Logs)",
            "Prometheus Exposition Format & CloudEvents",
            "NATS JetStream Messaging Semantics",
        ],
        "hips": [
            "HIP-0119", "HIP-0132", "HIP-0400", "HIP-1060", "HIP-1061",
            "HIP-1133", "HIP-1230", "HIP-1240",
        ],
        "capabilities": [
            "o11y", "metrics", "event", "platform", "pubsub", "mq",
            "ingress", "gateway", "workflow",
        ],
    },
    {
        "id": "onnx",
        "name": "ONNX Open Neural Network Exchange",
        "standards_body": "LF AI & Data / ONNX Community",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "ONNX Model Serialization & Operator Set Specifications",
            "Safetensors & Portable Weight Interchange Targets",
        ],
        "hips": [
            "HIP-0019", "HIP-0039", "HIP-0043", "HIP-0109", "HIP-0129",
            "HIP-0510", "HIP-0511", "HIP-1211", "HIP-1333",
        ],
        "capabilities": [
            "ai", "zen", "engine", "ml", "train", "eval", "benchmark",
        ],
    },
    {
        "id": "webassembly",
        "name": "WebAssembly (Wasm / WASI)",
        "standards_body": "W3C WebAssembly Community / Bytecode Alliance",
        "affiliation": "interoperable_target_only",
        "disclaimer": EXTERNAL_STANDARDS_DISCLAIMER,
        "specifications": [
            "WebAssembly Core 2.0",
            "WASI Preview 2 & Component Model Sandboxing Targets",
        ],
        "hips": [
            "HIP-0050", "HIP-0060", "HIP-0105", "HIP-0106", "HIP-0126",
            "HIP-0528", "HIP-1400", "HIP-1414", "HIP-1417",
        ],
        "capabilities": [
            "sandbox", "function", "mods", "os", "exec", "node",
        ],
    },
]

# ---------------------------------------------------------------------------
# Canonical 11 Application Suites (exact approved suite taglines)
# ---------------------------------------------------------------------------
SUITE_SPECS: list[dict[str, Any]] = [
    {
        "number": 1,
        "id": "intelligence",
        "name": "Intelligence",
        "catalog_suite": "Intelligence",
        "tagline": "Think further. Know more. Do anything.",
    },
    {
        "number": 2,
        "id": "office",
        "name": "Office",
        "catalog_suite": "Office",
        "tagline": "Great ideas deserve great tools.",
    },
    {
        "number": 3,
        "id": "personal",
        "name": "Personal",
        "catalog_suite": "Personal",
        "tagline": "More life. Less busywork.",
    },
    {
        "number": 4,
        "id": "design-and-photography",
        "name": "Design and Photography",
        "catalog_suite": "Design & Photography",
        "tagline": "Imagination has no limits.",
    },
    {
        "number": 5,
        "id": "film-and-music",
        "name": "Film and Music",
        "catalog_suite": "Film & Music",
        "tagline": "Make something worth experiencing.",
    },
    {
        "number": 6,
        "id": "development",
        "name": "Development",
        "catalog_suite": "Development",
        "tagline": "Build anything. Deploy anywhere.",
    },
    {
        "number": 7,
        "id": "automation",
        "name": "Automation",
        "catalog_suite": "Automation",
        "tagline": "Make intelligence work for you.",
    },
    {
        "number": 8,
        "id": "sales-and-commerce",
        "name": "Sales and Commerce",
        "catalog_suite": "Sales & Commerce",
        "tagline": "Build better relationships. Grow better businesses.",
    },
    {
        "number": 9,
        "id": "business-operations",
        "name": "Business Operations",
        "catalog_suite": "Business Operations",
        "tagline": "Great minds. Working together.",
    },
    {
        "number": 10,
        "id": "finance-and-analytics",
        "name": "Finance and Analytics",
        "catalog_suite": "Finance & Analytics",
        "tagline": "Clarity changes everything.",
    },
    {
        "number": 11,
        "id": "science-and-engineering",
        "name": "Science and Engineering",
        "catalog_suite": "Science & Engineering",
        "tagline": "Discover what comes next.",
    },
]

# ---------------------------------------------------------------------------
# All 99 Application Marketing, Iconography & Research Specifications
# ---------------------------------------------------------------------------
APP_MARKETING_SPECS: dict[str, dict[str, Any]] = {
    # =========================================================================
    # Suite 01: Intelligence ("Think further. Know more. Do anything.")
    # =========================================================================
    "chat": {
        "tagline": "A conversation can change everything.",
        "extended_description": (
            "Hanzo Chat is a multi-model AI workspace built on Hanzo's unified /v1/ inference gateway, "
            "Zen open-weight models, Enso model routing, and MCP tool execution. Threads, artifacts, "
            "and workspace permissions stay unified under Hanzo IAM so individuals and teams can "
            "reason across local and hosted models without vendor lock-in."
        ),
        "customer_outcomes": [
            "Switch seamlessly across Zen and third-party models inside one persistent thread history",
            "Generate, inspect, and iterate on structured artifacts with audited MCP tool calls",
            "Enforce organization-level identity, data boundaries, and usage metering from a single workspace",
        ],
        "target_audiences": [
            "Knowledge workers and researchers",
            "Software and product teams",
            "Organizations standardizing multi-model AI access",
        ],
        "alternative_categories": ["AI Chat Workspaces", "Multi-Model Assistants"],
        "familiar_alternatives": ["ChatGPT", "Claude", "Gemini"],
        "icon_concept": "Two overlapping speech bubbles",
        "research_objectives": [
            "Latency-aware per-turn model routing via Enso without losing conversational coherence",
            "Deterministic artifact diffing and verifiable tool-call provenance across long sessions",
            "Hybrid local-and-hosted context window compaction with bounded recall loss",
        ],
        "external_standards": ["mcp", "openapi", "ietf", "w3c"],
    },
    "bot": {
        "tagline": "Always there. Always ready.",
        "extended_description": (
            "Hanzo Bot deploys autonomous AI teammates with dedicated identities, messaging channel "
            "bindings, scoped KMS credentials, and metered wallet budgets. Each bot operates inside "
            "explicit IAM policies so teams can delegate routine operations safely across chat and API surfaces."
        ),
        "customer_outcomes": [
            "Run always-on AI teammates across messaging channels with explicit permission boundaries",
            "Control per-bot spend and tool access with scoped wallets and audit trails",
            "Escalate high-impact actions to human approvals before execution",
        ],
        "target_audiences": [
            "Operations and support leads",
            "Community managers and creators",
            "Engineering teams automating routine triage",
        ],
        "alternative_categories": ["Autonomous AI Bots", "Messaging Assistants"],
        "familiar_alternatives": ["Poe bots", "Telegram bots", "Discord bots"],
        "icon_concept": "Robot face with two eyes",
        "research_objectives": [
            "Capability-scoped delegation and prompt-injection containment for multi-channel bots",
            "Cryptographic spending limits and x402 micro-settlement for autonomous bot wallets",
            "Graceful human-in-the-loop handoff protocols under partial context visibility",
        ],
        "external_standards": ["mcp", "openapi", "ietf", "openssf"],
    },
    "agents": {
        "tagline": "Put intelligence to work.",
        "extended_description": (
            "Hanzo Agents provides a typed orchestration and supervision plane for multi-agent swarms. "
            "Built on durable execution, MCP tools, and Kai structured decisions, it turns multi-step "
            "agent plans into observable, replayable workflows with bounded budgets and verifiable outcomes."
        ),
        "customer_outcomes": [
            "Compose multi-agent teams with explicit role boundaries and typed tool contracts",
            "Inspect, pause, replay, and audit every step of an autonomous execution trace",
            "Bound inference cost and side effects using policy checks and isolated sandboxes",
        ],
        "target_audiences": [
            "AI engineers building autonomous workflows",
            "Platform teams operating agent fleets",
            "Technical leads automating cross-system tasks",
        ],
        "alternative_categories": ["Multi-Agent Orchestration", "Agent Frameworks"],
        "familiar_alternatives": ["CrewAI", "AutoGen", "LangGraph"],
        "icon_concept": "Three connected agent nodes",
        "research_objectives": [
            "Formal state-machine verification and loop termination guarantees for multi-agent graphs",
            "Low-overhead inter-agent message passing and shared memory consistency protocols",
            "Automated credit assignment and failure recovery across heterogeneous model roles",
        ],
        "external_standards": ["mcp", "openapi", "cncf", "oci"],
    },
    "models": {
        "tagline": "A world of intelligence.",
        "extended_description": (
            "Hanzo Models is a unified catalog and runtime hub for discovering, downloading, serving, "
            "and comparing open-weight Zen models and external foundation models. It bridges local "
            "hardware acceleration and hosted endpoints through one consistent /v1/ API contract."
        ),
        "customer_outcomes": [
            "Discover and compare open-weight and hosted models with transparent capability metadata",
            "Run local checkpoints or switch to hosted inference without changing application code",
            "Track model provenance, quantization profiles, and license boundaries in one registry",
        ],
        "target_audiences": [
            "ML engineers and applied AI developers",
            "Privacy-conscious local AI practitioners",
            "Enterprise AI platform architects",
        ],
        "alternative_categories": ["Model Hubs", "Local & Hosted Model Runners"],
        "familiar_alternatives": ["LM Studio", "Hugging Face", "Replicate"],
        "icon_concept": "Layered model blocks",
        "research_objectives": [
            "Hardware-adaptive quantization and speculative decoding across Apple Silicon, CUDA, and Vulkan",
            "Verifiable model weight provenance and cryptographic artifact signing for open weights",
            "Zero-downtime hot-swapping and LoRA adapter multiplexing in multi-tenant inference",
        ],
        "external_standards": ["onnx", "oci", "openapi", "openssf"],
    },
    "memory": {
        "tagline": "Never lose the thread.",
        "extended_description": (
            "Hanzo Memory provides durable, permission-scoped semantic and episodic memory across "
            "conversations, agents, and applications. Backed by temporal entity graphs and vector indexing, "
            "it lets users inspect, edit, and revoke what their AI systems remember."
        ),
        "customer_outcomes": [
            "Retain verified user preferences and project context across sessions and applications",
            "Inspect, correct, or forget stored memories with clear provenance and tenant isolation",
            "Reduce repetitive prompting by grounding agents in structured long-term recall",
        ],
        "target_audiences": [
            "Daily AI power users",
            "Agent and assistant developers",
            "Teams sharing organizational context across tools",
        ],
        "alternative_categories": ["AI Memory Layers", "Personal Context Stores"],
        "familiar_alternatives": ["Mem0", "Zep", "Mem"],
        "icon_concept": "Stylized brain with memory trace",
        "research_objectives": [
            "Temporal decay, contradiction resolution, and source-grounded belief revision in episodic memory",
            "Sub-50ms hybrid graph-and-vector retrieval with strict per-user ACL enforcement",
            "Privacy-preserving selective forgetting and cryptographic audit of memory mutations",
        ],
        "external_standards": ["mcp", "openapi", "w3c"],
    },
    "search": {
        "tagline": "Find what matters.",
        "extended_description": (
            "Hanzo Search combines hybrid lexical, vector, and graph retrieval across private workspace "
            "documents, codebases, and live web sources. Access controls from Hanzo IAM are evaluated at "
            "query time so every answer respects source permissions and links directly to citations."
        ),
        "customer_outcomes": [
            "Search across files, code, messages, and web sources from a single query bar",
            "Receive grounded answers with verifiable source citations and permission enforcement",
            "Index new repositories and documents incrementally with low latency",
        ],
        "target_audiences": [
            "Engineering and product organizations",
            "Researchers and analysts",
            "Application developers embedding search",
        ],
        "alternative_categories": ["Enterprise Search", "AI Answer Engines", "Search APIs"],
        "familiar_alternatives": ["Glean", "Algolia", "Perplexity"],
        "icon_concept": "Magnifying glass",
        "research_objectives": [
            "Permission-aware hybrid BM25, dense vector, and trigram retrieval without index duplication",
            "Citation faithfulness scoring and hallucination detection for synthesized answers",
            "Incremental multi-modal indexing across code, PDFs, tables, and structured records",
        ],
        "external_standards": ["openapi", "mcp", "ietf"],
    },
    "knowledge": {
        "tagline": "Everything you know. Connected.",
        "extended_description": (
            "Hanzo Knowledge unifies structured wikis, living documentation, and temporal entity graphs "
            "into a connected organizational brain. Pages, schemas, and linked evidence stay synchronized "
            "with codebases, HIPs, and AI agents through shared read/write APIs."
        ),
        "customer_outcomes": [
            "Organize company handbooks, runbooks, and domain concepts in one connected graph",
            "Detect stale documentation automatically as linked repositories and specs evolve",
            "Expose curated, permissioned knowledge directly to teams and MCP-connected agents",
        ],
        "target_audiences": [
            "Operations and enablement teams",
            "Engineering and architecture groups",
            "Research organizations managing domain corpora",
        ],
        "alternative_categories": ["Team Wikis", "Knowledge Management Platforms"],
        "familiar_alternatives": ["Notion Wiki", "Confluence", "Guru"],
        "icon_concept": "Open book with connected nodes",
        "research_objectives": [
            "Automated contradiction and staleness detection between prose docs and code artifacts",
            "Bi-temporal knowledge graph versioning for auditable institutional memory",
            "Structured claim extraction and provenance linking across heterogeneous sources",
        ],
        "external_standards": ["w3c", "openapi", "mcp"],
    },
    "voice": {
        "tagline": "Just say it.",
        "extended_description": (
            "Hanzo Voice delivers low-latency speech recognition, dictation, and conversational voice "
            "interfaces across desktop, mobile, and browser runtimes. Designed for both local on-device "
            "inference and hosted streaming, it turns spoken intent into clean text and structured actions."
        ),
        "customer_outcomes": [
            "Dictate notes, messages, and prompts accurately in any active application",
            "Interact with Hanzo apps and agents hands-free using natural conversational turns",
            "Choose local on-device speech processing when privacy or offline use matters",
        ],
        "target_audiences": [
            "Executives, writers, and mobile professionals",
            "Accessibility-first users",
            "Developers building voice-enabled workflows",
        ],
        "alternative_categories": ["AI Dictation", "Voice Assistants", "Speech Interfaces"],
        "familiar_alternatives": ["Wispr Flow", "Superwhisper", "voice assistants"],
        "icon_concept": "Vertical sound waveform",
        "research_objectives": [
            "Sub-200ms end-to-end streaming ASR, endpointing, and full-duplex barge-in handling",
            "Domain-adaptive vocabulary biasing for technical identifiers and multilingual code-switching",
            "Compact on-device acoustic models with low power consumption on edge hardware",
        ],
        "external_standards": ["w3c", "ietf", "onnx", "webassembly"],
    },
    "translate": {
        "tagline": "Beyond words. Beyond borders.",
        "extended_description": (
            "Hanzo Translate provides context-aware translation for documents, user interfaces, "
            "and real-time conversations with custom glossaries and tone controls. Built on HIP-0516, "
            "it preserves formatting, domain terminology, and localization keys across global teams."
        ),
        "customer_outcomes": [
            "Translate documents and product interfaces while preserving layout and markup",
            "Enforce brand glossaries and domain-specific technical terms consistently",
            "Accelerate multilingual publishing and cross-border collaboration",
        ],
        "target_audiences": [
            "Global product and localization teams",
            "Multilingual enterprises and legal/research staff",
            "Independent creators reaching international audiences",
        ],
        "alternative_categories": ["Neural Machine Translation", "Localization Platforms"],
        "familiar_alternatives": ["DeepL", "Google Translate"],
        "icon_concept": "Two overlapping language glyphs",
        "research_objectives": [
            "Glossary-constrained decoding and terminology consistency across multi-document corpora",
            "Structure-preserving translation for Markdown, LaTeX, HTML, and ICU message formats",
            "Automated quality estimation and back-translation verification for low-resource languages",
        ],
        "external_standards": ["openapi", "w3c", "onnx"],
    },

    # =========================================================================
    # Suite 02: Office ("Great ideas deserve great tools.")
    # =========================================================================
    "docs": {
        "tagline": "Make every word count.",
        "extended_description": (
            "Hanzo Docs is a collaborative document processor built on open structured formats, "
            "real-time synchronization, and optional inline AI drafting and review. Documents live "
            "in Hanzo Space with version history, clean print typography, and zero proprietary lock-in."
        ),
        "customer_outcomes": [
            "Draft, review, and co-edit structured documents with clear revision history",
            "Export cleanly to standard formats without layout corruption or lock-in",
            "Collaborate with inline comments, citations, and optional AI editorial assistance",
        ],
        "target_audiences": [
            "Writers, analysts, and product managers",
            "Legal, policy, and operations teams",
            "Students and academic authors",
        ],
        "alternative_categories": ["Word Processors", "Collaborative Document Editors"],
        "familiar_alternatives": ["Microsoft Word", "Google Docs", "Pages"],
        "icon_concept": "Document with horizontal text lines",
        "research_objectives": [
            "Deterministic rich-text CRDT merging that preserves complex tables, footnotes, and tracked changes",
            "High-fidelity pagination and typographic layout parity between web and native runtimes",
            "Citation-grounded editorial assistance with verifiable claim attribution",
        ],
        "external_standards": ["w3c", "openapi", "webassembly"],
    },
    "sheets": {
        "tagline": "See the story in your numbers.",
        "extended_description": (
            "Hanzo Sheets combines a fast reactive spreadsheet grid with structured tables, "
            "live data connectors, and reproducible formula auditing. Designed for financial models, "
            "operational trackers, and exploratory analysis, it bridges cell formulas with SQL and Python."
        ),
        "customer_outcomes": [
            "Build clear operational and financial models with audited formula dependency graphs",
            "Connect live Hanzo Base and analytics queries directly into reactive sheets",
            "Visualize trends and anomalies without exporting brittle CSV snapshots",
        ],
        "target_audiences": [
            "Finance and business operations analysts",
            "Founders and project managers",
            "Data-literate teams tracking KPIs",
        ],
        "alternative_categories": ["Spreadsheets", "Analytical Workbooks"],
        "familiar_alternatives": ["Microsoft Excel", "Google Sheets", "Numbers"],
        "icon_concept": "Spreadsheet grid",
        "research_objectives": [
            "Incremental reactive recalculation over million-cell dependency DAGs in WebAssembly and native runtimes",
            "Type-safe formula verification and unit-dimensional consistency checking",
            "Seamless hybrid execution combining spreadsheet formulas with vectorized SQL queries",
        ],
        "external_standards": ["w3c", "webassembly", "openapi"],
    },
    "slides": {
        "tagline": "Make every idea unforgettable.",
        "extended_description": (
            "Hanzo Slides pairs disciplined layout grids, design-system typography, and live data embeds "
            "to turn outlines into crisp presentations. Decks stay versioned, collaborative, and "
            "adaptable across widescreen displays, print handouts, and interactive web sharing."
        ),
        "customer_outcomes": [
            "Assemble cohesive, on-brand decks quickly using constraint-based layout grids",
            "Embed live charts, diagrams, and code snippets that stay accurate over time",
            "Present smoothly across desktop and browser with speaker notes and clean exports",
        ],
        "target_audiences": [
            "Founders, executives, and sales teams",
            "Educators and conference speakers",
            "Design and product strategy teams",
        ],
        "alternative_categories": ["Presentation Software", "AI Deck Builders"],
        "familiar_alternatives": ["PowerPoint", "Keynote", "Gamma"],
        "icon_concept": "Presentation screen on a stand",
        "research_objectives": [
            "Constraint-based automatic slide layout and typographic hierarchy preservation",
            "Deterministic vector animation timelines across GPU-accelerated web and native views",
            "Structured outline-to-slide synthesis that respects brand design tokens",
        ],
        "external_standards": ["w3c", "webassembly"],
    },
    "pdf": {
        "tagline": "Every document. In your hands.",
        "extended_description": (
            "Hanzo PDF is a fast reader, annotator, form filler, and document workbench for portable "
            "documents. It combines local-first rendering, OCR and layout extraction, redaction, and "
            "cryptographic signature verification in one cohesive workspace."
        ),
        "customer_outcomes": [
            "Inspect, annotate, merge, split, and redact PDFs locally without uploading sensitive files",
            "Extract structured tables and text accurately from scanned and multi-column documents",
            "Verify digital signatures and prepare clean archival documents",
        ],
        "target_audiences": [
            "Legal, compliance, and finance professionals",
            "Researchers reading technical papers",
            "Everyday users handling forms and contracts",
        ],
        "alternative_categories": ["PDF Editors", "Document Readers & Annotators"],
        "familiar_alternatives": ["Adobe Acrobat", "PDF Expert", "Foxit"],
        "icon_concept": "Folded-corner PDF document",
        "research_objectives": [
            "Layout-faithful table, equation, and multi-column reading-order extraction from complex PDFs",
            "Memory-safe sandboxed PDF parsing and rendering compiled to WebAssembly and native targets",
            "Cryptographically verifiable redaction and post-quantum PDF signature profiles",
        ],
        "external_standards": ["w3c", "webassembly", "openssf"],
    },
    "notes": {
        "tagline": "Catch every thought.",
        "extended_description": (
            "Hanzo Notes is a fast, local-first Markdown notebook with bidirectional links, instant "
            "full-text search, and end-to-end encrypted sync via Hanzo Drive. Capture fleeting ideas, "
            "meeting logs, and evergreen notes that connect naturally into Hanzo Memory and Knowledge."
        ),
        "customer_outcomes": [
            "Capture text, sketches, and checklists instantaneously offline or online",
            "Connect related thoughts with backlinks, tags, and instant local search",
            "Keep personal notes encrypted and portable in plain-text Markdown files",
        ],
        "target_audiences": [
            "Individuals capturing daily thoughts and study notes",
            "Researchers building personal knowledge graphs",
            "Engineers keeping technical scratchpads",
        ],
        "alternative_categories": ["Note-Taking Apps", "Personal Knowledge Bases"],
        "familiar_alternatives": ["Apple Notes", "Obsidian", "Evernote"],
        "icon_concept": "Notepad with a pencil stroke",
        "research_objectives": [
            "Zero-conflict offline-first Markdown CRDT sync with encrypted blob storage",
            "On-device incremental semantic clustering and link recommendation without cloud leakage",
            "Sub-10ms keystroke-to-disk latency across large multi-thousand-note vaults",
        ],
        "external_standards": ["w3c", "ietf", "mcp"],
    },
    "whiteboard": {
        "tagline": "Think outside the page.",
        "extended_description": (
            "Hanzo Whiteboard offers an infinite multiplayer canvas for sticky notes, system diagrams, "
            "workshops, and visual brainstorming. Built on GPU-accelerated vector rendering, it turns "
            "freeform sessions directly into structured tasks, specs, and design frames."
        ),
        "customer_outcomes": [
            "Run real-time workshops, architecture diagrams, and retros on an infinite canvas",
            "Cluster ideas and convert canvas sticky notes directly into actionable project items",
            "Navigate complex visual maps smoothly even with thousands of objects",
        ],
        "target_audiences": [
            "Product, design, and agile teams",
            "Systems architects and educators",
            "Remote teams facilitating workshops",
        ],
        "alternative_categories": ["Digital Whiteboards", "Visual Collaboration Tools"],
        "familiar_alternatives": ["Miro", "FigJam", "Freeform"],
        "icon_concept": "Four arranged sticky notes",
        "research_objectives": [
            "Spatial-indexed CRDT synchronization for high-concurrency multiplayer canvases",
            "Hardware-accelerated 2D vector and freehand ink rendering at 120fps across platforms",
            "Visual-to-structured graph extraction from hand-drawn diagrams and sticky clusters",
        ],
        "external_standards": ["w3c", "webassembly", "ietf"],
    },
    "forms": {
        "tagline": "Ask better questions.",
        "extended_description": (
            "Hanzo Forms creates conversational and structured forms, surveys, and intake workflows "
            "backed directly by Hanzo Base schemas and Flow automations. Collect validated responses "
            "with branching logic, file uploads, and privacy-respecting analytics."
        ),
        "customer_outcomes": [
            "Build conditional intake forms and surveys with strong schema validation",
            "Route submissions automatically into CRM, Support, Tasks, or Flow workflows",
            "Analyze completion funnels and response quality without third-party trackers",
        ],
        "target_audiences": [
            "Product researchers and marketers",
            "Operations, HR, and customer onboarding teams",
            "Event organizers and community leads",
        ],
        "alternative_categories": ["Form Builders", "Survey & Intake Platforms"],
        "familiar_alternatives": ["Typeform", "Google Forms", "Jotform"],
        "icon_concept": "Form with radio fields",
        "research_objectives": [
            "Declarative JSON Schema form generation with accessible WCAG-compliant controls",
            "Adaptive branching and abuse-resistant submission verification without invasive CAPTCHAs",
            "Privacy-preserving survey aggregation and differential response analytics",
        ],
        "external_standards": ["w3c", "openapi", "ietf"],
    },
    "publish": {
        "tagline": "Ready for the world.",
        "extended_description": (
            "Hanzo Publish is a precision page-layout and typesetting environment for books, technical "
            "reports, papers, and magazines. Uniting visual spread editing with LaTeX-grade math, "
            "bibliography management, and print-ready PDF/EPUB export, it brings rigor to publishing."
        ),
        "customer_outcomes": [
            "Typeset multi-chapter books, journals, and whitepapers with reproducible styling",
            "Produce print-ready CMYK PDFs and accessible digital editions from one source",
            "Manage cross-references, citations, figures, and indices automatically",
        ],
        "target_audiences": [
            "Technical authors and scientific publishers",
            "Editorial designers and independent presses",
            "Research labs publishing papers and reports",
        ],
        "alternative_categories": ["Desktop Publishing", "Typesetting Systems"],
        "familiar_alternatives": ["Adobe InDesign", "LaTeX", "Affinity Publisher"],
        "icon_concept": "Two-page publication spread",
        "research_objectives": [
            "Incremental global-optimization paragraph and page-breaking algorithms with live preview",
            "Unified semantic source model compiling cleanly to PDF/X, EPUB3, and responsive HTML",
            "Color-managed CMYK/ICC print proofing in cross-platform GPU renderers",
        ],
        "external_standards": ["w3c", "webassembly"],
    },
    "reader": {
        "tagline": "Get more from every page.",
        "extended_description": (
            "Hanzo Reader is a calm, distraction-free reading and research library for books, "
            "articles, feeds, and academic PDFs. Highlights, marginalia, and bibliographic citations "
            "sync automatically into Hanzo Notes and Knowledge for effortless recall."
        ),
        "customer_outcomes": [
            "Collect articles, books, RSS feeds, and papers into one serene reading queue",
            "Annotate passages and export structured citations directly into writing workflows",
            "Read offline across devices with consistent typography and highlight sync",
        ],
        "target_audiences": [
            "Researchers, graduate students, and lifelong learners",
            "Journalists and policy analysts",
            "Avid readers curating personal libraries",
        ],
        "alternative_categories": ["Read-It-Later Apps", "Reference Managers", "E-Book Readers"],
        "familiar_alternatives": ["Kindle", "Readwise Reader", "Zotero"],
        "icon_concept": "Open book with bookmark",
        "research_objectives": [
            "Clean boilerplate extraction and reflowable layout synthesis for arbitrary web articles and PDFs",
            "Spaced-repetition highlight surfacing integrated with semantic knowledge graphs",
            "Automated CSL bibliographic metadata resolution and DOI/arXiv linking",
        ],
        "external_standards": ["w3c", "ietf", "openapi"],
    },

    # =========================================================================
    # Suite 03: Personal ("More life. Less busywork.")
    # =========================================================================
    "mail": {
        "tagline": "A better way to stay connected.",
        "extended_description": (
            "Hanzo Mail is a keyboard-first, privacy-respecting email client built on open internet "
            "messaging standards. With intelligent triage, instant local search, encrypted archives, "
            "and tight Calendar and Tasks integration, it turns the inbox into a calm workspace."
        ),
        "customer_outcomes": [
            "Triage high-volume inboxes rapidly with keyboard shortcuts and smart prioritization",
            "Interoperate with standard mail servers while keeping archives searchable offline",
            "Convert important threads into calendar events or tracked tasks in one keystroke",
        ],
        "target_audiences": [
            "Executives, founders, and high-volume communicators",
            "Privacy-focused individuals and teams",
            "Professionals seeking fast cross-platform email",
        ],
        "alternative_categories": ["Email Clients", "Hosted Mail Workspaces"],
        "familiar_alternatives": ["Gmail", "Outlook", "Superhuman", "Apple Mail"],
        "icon_concept": "Envelope",
        "research_objectives": [
            "High-throughput JMAP/IMAP incremental synchronization with local encrypted SQLite indexing",
            "Phishing, tracker-pixel, and prompt-injection neutralization for untrusted HTML mail",
            "Post-quantum S/MIME and OpenPGP key discovery and transparent message verification",
        ],
        "external_standards": ["ietf", "openssf", "w3c"],
    },
    "calendar": {
        "tagline": "Make time for what matters.",
        "extended_description": (
            "Hanzo Calendar unifies personal schedules, team availability, focus blocks, and "
            "time-zone-aware scheduling on top of open CalDAV standards. Designed for clarity, "
            "it protects deep work while keeping meetings and deadlines effortlessly coordinated."
        ),
        "customer_outcomes": [
            "Coordinate multi-timezone schedules without back-and-forth email threads",
            "Protect deep-work blocks automatically alongside tasks and deadlines",
            "Sync cleanly across standard calendar providers with offline reliability",
        ],
        "target_audiences": [
            "Distributed teams and managers",
            "Busy individuals balancing personal and work commitments",
            "Consultants and client-facing professionals",
        ],
        "alternative_categories": ["Calendar Applications", "Time Management Tools"],
        "familiar_alternatives": ["Google Calendar", "Fantastical", "Apple Calendar"],
        "icon_concept": "Calendar page with date",
        "research_objectives": [
            "RFC 5545 recurrence-rule normalization and DST edge-case verification across global timezones",
            "Constraint-satisfaction scheduling that maximizes uninterrupted focus intervals",
            "Privacy-preserving free/busy availability exchange across federated organizations",
        ],
        "external_standards": ["ietf", "openapi", "w3c"],
    },
    "contacts": {
        "tagline": "Every connection counts.",
        "extended_description": (
            "Hanzo Contacts is a private relationship directory built on open CardDAV/vCard formats "
            "that keeps people, organizations, interaction history, and follow-up reminders organized. "
            "Users own their relationship graph without surrendering address books to ad networks."
        ),
        "customer_outcomes": [
            "Maintain one deduplicated, portable directory across devices and accounts",
            "Recall context from past conversations, meetings, and shared notes before reconnecting",
            "Keep personal and professional relationship data strictly under user custody",
        ],
        "target_audiences": [
            "Founders, investors, and community builders",
            "Freelancers and relationship-driven professionals",
            "Individuals organizing family and personal networks",
        ],
        "alternative_categories": ["Address Books", "Personal Relationship Managers"],
        "familiar_alternatives": ["Google Contacts", "Apple Contacts", "Clay"],
        "icon_concept": "Contact card with portrait",
        "research_objectives": [
            "Deterministic entity resolution and fuzzy deduplication across multi-source vCard imports",
            "Local-first encrypted relationship graphs with selective sharing permissions",
            "Context-aware follow-up cadence modeling without invasive third-party scraping",
        ],
        "external_standards": ["ietf", "w3c", "openapi"],
    },
    "tasks": {
        "tagline": "Make more of every day.",
        "extended_description": (
            "Hanzo Tasks is a crisp personal and team task manager combining fast capture, recurring "
            "routines, deadlines, and priority views with durable cloud sync. Action items extracted "
            "from Mail, Notes, and Team flow seamlessly into one focused daily plan."
        ),
        "customer_outcomes": [
            "Capture, organize, and prioritize personal and work commitments without clutter",
            "Turn recurring routines and multi-step checklists into dependable daily habits",
            "Sync tasks reliably across desktop, mobile, and CLI/MCP surfaces",
        ],
        "target_audiences": [
            "Individuals managing daily productivity",
            "Knowledge workers coordinating cross-app action items",
            "Small teams tracking lightweight deliverables",
        ],
        "alternative_categories": ["Task Managers", "Personal To-Do Apps"],
        "familiar_alternatives": ["Todoist", "Things", "Microsoft To Do"],
        "icon_concept": "Checked circle with task lines",
        "research_objectives": [
            "Natural-language date, recurrence, and dependency parsing with deterministic undo",
            "Offline-first conflict-free task list ordering using fractional indexing CRDTs",
            "Adaptive workload estimation and daily plan balancing under realistic time budgets",
        ],
        "external_standards": ["ietf", "openapi", "mcp"],
    },
    "drive": {
        "tagline": "Everything in its place.",
        "extended_description": (
            "Hanzo Drive provides encrypted cloud and local-first file storage backed by Hanzo S3 and "
            "Space VFS (HIP-1337). Organize documents, media, and project folders with granular "
            "sharing links, immutable version snapshots, and seamless native filesystem mounting."
        ),
        "customer_outcomes": [
            "Store, sync, and share files across devices with transparent version history",
            "Mount cloud folders natively without duplicating massive media libraries locally",
            "Retain cryptographic control over sensitive personal and organizational archives",
        ],
        "target_audiences": [
            "Individuals backing up personal files and media",
            "Creative and engineering teams sharing large assets",
            "Organizations requiring auditable sovereign storage",
        ],
        "alternative_categories": ["Cloud File Storage", "File Sync & Share"],
        "familiar_alternatives": ["Dropbox", "Google Drive", "OneDrive"],
        "icon_concept": "Storage drawer",
        "research_objectives": [
            "Content-defined chunking, delta sync, and convergent encryption for bandwidth-efficient storage",
            "Low-latency POSIX/FUSE virtual filesystem caching with offline pinning guarantees",
            "Post-quantum envelope encryption and verifiable deletion proofs for cloud objects",
        ],
        "external_standards": ["ietf", "openapi", "openssf"],
    },
    "browser": {
        "tagline": "Discover a more intelligent web.",
        "extended_description": (
            "Hanzo Browser is an agentic web workspace (HIP-1417) uniting distraction-free browsing, "
            "workspace tab organization, privacy protections, and permissioned CDP/MCP automation. "
            "Read, research, and run supervised web workflows without surrendering telemetry to trackers."
        ),
        "customer_outcomes": [
            "Organize research and work into clean spaces with built-in tracker blocking",
            "Summarize, compare, and extract structured data from web pages with user consent",
            "Run supervised browser automations using explicit domain-scoped permissions",
        ],
        "target_audiences": [
            "Researchers, analysts, and power web users",
            "Developers testing and automating web apps",
            "Privacy-conscious everyday users",
        ],
        "alternative_categories": ["Web Browsers", "Agentic Browsers"],
        "familiar_alternatives": ["Chrome", "Safari", "Arc", "Brave"],
        "icon_concept": "Compass",
        "research_objectives": [
            "Capability-based DOM action sandboxing to prevent cross-site prompt injection during agent browsing",
            "Deterministic page-state snapshotting and accessibility-tree grounding for reliable automation",
            "Memory-isolated workspace profiles with zero cross-profile fingerprinting leakage",
        ],
        "external_standards": ["w3c", "ietf", "mcp", "webassembly"],
    },
    "passwords": {
        "tagline": "Your digital life. Protected.",
        "extended_description": (
            "Hanzo Passwords is a zero-knowledge credential vault for passwords, passkeys, TOTP codes, "
            "recovery keys, and secure notes. Grounded in Hanzo KMS and post-quantum cryptography "
            "standards, it protects personal and team secrets across browsers, desktops, and terminals."
        ),
        "customer_outcomes": [
            "Generate, store, and autofill strong unique passwords and WebAuthn passkeys effortlessly",
            "Share team credentials safely with fine-grained revocation and audit trails",
            "Monitor compromised credentials and rotate secrets without exposing plaintext to servers",
        ],
        "target_audiences": [
            "Individuals securing personal accounts and passkeys",
            "Families sharing essential digital credentials",
            "Security-conscious teams managing shared logins and SSH keys",
        ],
        "alternative_categories": ["Password Managers", "Passkey & Secret Vaults"],
        "familiar_alternatives": ["1Password", "Bitwarden", "Apple Passwords"],
        "icon_concept": "Key inside a shield",
        "research_objectives": [
            "Hybrid post-quantum key derivation and zero-knowledge vault sync protocols",
            "Cross-platform WebAuthn/FIDO2 passkey portability and hardware-backed enclave attestation",
            "Phishing-resistant origin binding for autofill and CLI secret injection",
        ],
        "external_standards": ["w3c", "ietf", "openssf"],
    },
    "journal": {
        "tagline": "A little space for yourself.",
        "extended_description": (
            "Hanzo Journal is a serene, private personal diary designed for daily reflection, "
            "long-term life logging, and mindful clarity. Entries are encrypted locally first, "
            "supporting photos, voice memos, and optional private prompts with zero ad monetization."
        ),
        "customer_outcomes": [
            "Build a calm daily reflection habit with rich text, photos, and voice entries",
            "Keep intimate thoughts strictly private with local-first end-to-end encryption",
            "Revisit past milestones and personal themes over months and years",
        ],
        "target_audiences": [
            "Individuals practicing daily reflection and mindfulness",
            "Writers and travelers chronicling life experiences",
            "Privacy-first users seeking an encrypted diary",
        ],
        "alternative_categories": ["Personal Journaling Apps", "Private Digital Diaries"],
        "familiar_alternatives": ["Day One", "Apple Journal", "Journey"],
        "icon_concept": "Closed diary with ribbon",
        "research_objectives": [
            "Strictly on-device encrypted full-text search and theme recall without cloud plaintext exposure",
            "Long-horizon archival formats ensuring journals remain readable decades later",
            "Non-intrusive, user-controlled reflection prompts respecting emotional privacy",
        ],
        "external_standards": ["w3c", "ietf"],
    },
    "budget": {
        "tagline": "Make every dollar count.",
        "extended_description": (
            "Hanzo Budget is a personal finance and cash-flow clarity application built on clean "
            "double-entry principles. Track spending categories, recurring bills, savings goals, and "
            "net worth privately without selling personal financial behavior to third parties."
        ),
        "customer_outcomes": [
            "See exact cash flow, upcoming bills, and savings progress in one clear dashboard",
            "Plan envelope or goal-based budgets and spot recurring subscription drift early",
            "Maintain full portability and privacy over personal financial records",
        ],
        "target_audiences": [
            "Individuals and households managing personal cash flow",
            "Freelancers separating personal budgets from business income",
            "Privacy-conscious users avoiding ad-funded finance apps",
        ],
        "alternative_categories": ["Personal Budgeting", "Household Finance Trackers"],
        "familiar_alternatives": ["YNAB", "Monarch Money", "Rocket Money"],
        "icon_concept": "Wallet with a segmented coin",
        "research_objectives": [
            "Deterministic double-entry personal ledger reconciliation with multi-currency support",
            "Privacy-preserving local transaction categorization and recurring-charge detection",
            "Monte Carlo cash-flow and savings-goal forecasting under uncertain income streams",
        ],
        "external_standards": ["ietf", "openapi"],
    },

    # =========================================================================
    # Suite 04: Design and Photography ("Imagination has no limits.")
    # =========================================================================
    "studio": {
        "tagline": "Your imagination. In every medium.",
        "extended_description": (
            "Hanzo Studio is the unified creative hub (HIP-0506) connecting image, vector, video, "
            "audio, 3D, and generative workflows inside one cohesive workspace. Move assets seamlessly "
            "across disciplines with shared color pipelines, project history, and AI creative assistance."
        ),
        "customer_outcomes": [
            "Orchestrate cross-medium creative campaigns without juggling disconnected file formats",
            "Combine deterministic creative tools with controllable generative media models",
            "Maintain consistent color profiles, assets, and review threads across creative teams",
        ],
        "target_audiences": [
            "Multidisciplinary creators and creative directors",
            "Design agencies and brand studios",
            "Content teams producing multi-format campaigns",
        ],
        "alternative_categories": ["Integrated Creative Suites", "Generative Creative Workspaces"],
        "familiar_alternatives": ["Adobe Creative Cloud", "Canva", "Runway"],
        "icon_concept": "Four interlocking creative petals",
        "research_objectives": [
            "Unified non-destructive scene and asset graph shared across raster, vector, and temporal editors",
            "Controllable multimodal generative conditioning with reproducible seed and provenance metadata",
            "Real-time GPU-accelerated compositing across desktop and WebGPU browser runtimes",
        ],
        "external_standards": ["w3c", "webassembly", "onnx", "mcp"],
    },
    "design": {
        "tagline": "Make the remarkable.",
        "extended_description": (
            "Hanzo Design is a collaborative UI/UX and design-system authoring environment (HIP-1416) "
            "natively aligned with `@hanzo/ui`, `@hanzo/gui`, and A2UI tokens. Design responsive "
            "interfaces, interactive prototypes, and component libraries that translate cleanly into code."
        ),
        "customer_outcomes": [
            "Author responsive interfaces and reusable design tokens in real-time multiplayer sessions",
            "Keep component libraries synchronized with production `@hanzo/ui` code contracts",
            "Prototype interactive states and accessibility contrast checks before engineering handoff",
        ],
        "target_audiences": [
            "Product and UI/UX designers",
            "Design-system engineers",
            "Product teams collaborating on interactive prototypes",
        ],
        "alternative_categories": ["UI/UX Design Tools", "Interface Prototyping"],
        "familiar_alternatives": ["Figma", "Sketch", "Penpot"],
        "icon_concept": "Selection frame with layout blocks",
        "research_objectives": [
            "Bi-directional lossless synchronization between visual component frames and declarative UI code",
            "Constraint-based auto-layout solver matching CSS Flexbox and Grid semantics exactly",
            "Automated WCAG contrast, focus-order, and responsive breakpoint verification during authoring",
        ],
        "external_standards": ["w3c", "webassembly", "openapi"],
    },
    "image": {
        "tagline": "Every pixel. Your imagination.",
        "extended_description": (
            "Hanzo Image is a layer-based raster editor and compositing workstation (HIP-1407) "
            "combining non-destructive adjustments, masking, retouching, and precision AI-assisted "
            "inpainting. Built for high-bit-depth color fidelity, it runs natively and in WebGPU browsers."
        ),
        "customer_outcomes": [
            "Composite, retouch, and color-grade multi-layer raster artwork non-destructively",
            "Blend manual brushwork and masks with localized generative edits and upscaling",
            "Work in 16-bit and 32-bit linear color spaces with consistent ICC export",
        ],
        "target_audiences": [
            "Digital artists and retouchers",
            "Graphic designers and art directors",
            "Marketing and e-commerce creative teams",
        ],
        "alternative_categories": ["Raster Image Editors", "Photo Manipulation Software"],
        "familiar_alternatives": ["Photoshop", "Photopea", "GIMP"],
        "icon_concept": "Layered picture frames",
        "research_objectives": [
            "Tiled GPU-backed non-destructive layer graph evaluation for gigapixel compositions",
            "Edge-accurate semantic matting and region-constrained generative inpainting",
            "Wide-gamut Display P3 and ACES color pipeline consistency across platforms",
        ],
        "external_standards": ["w3c", "webassembly", "onnx"],
    },
    "photo": {
        "tagline": "See things differently.",
        "extended_description": (
            "Hanzo Photo is a non-destructive RAW photography workflow and catalog manager. Import, "
            "cull, color-grade, and organize massive photo libraries locally with lens profiles, "
            "film-inspired tone curves, and encrypted Hanzo Drive backup."
        ),
        "customer_outcomes": [
            "Develop camera RAW files with non-destructive exposure, color, and local mask adjustments",
            "Organize, rate, and search large photography archives quickly offline",
            "Export calibrated web and print deliverables with complete EXIF/IPTC control",
        ],
        "target_audiences": [
            "Professional and editorial photographers",
            "Photojournalists and studio teams",
            "Enthusiast photographers managing RAW libraries",
        ],
        "alternative_categories": ["RAW Photo Processors", "Photo Library Management"],
        "familiar_alternatives": ["Lightroom", "Capture One", "Apple Photos"],
        "icon_concept": "Camera aperture",
        "research_objectives": [
            "High-speed GPU demosaicing, noise reduction, and optical aberration correction for modern RAW sensors",
            "Perceptually uniform color grading spaces (OKLab/JzAzBz) for artifact-free tone mapping",
            "On-device semantic culling, burst sharpness scoring, and private visual similarity indexing",
        ],
        "external_standards": ["w3c", "onnx", "webassembly"],
    },
    "vector": {
        "tagline": "Precision meets imagination.",
        "extended_description": (
            "Hanzo Vector is a mathematical precision vector illustration and icon-authoring tool "
            "built natively on SVG and clean Bézier geometry. Craft scalable identities, technical "
            "diagrams, and pixel-aligned UI icons with boolean operations and variable stroke profiles."
        ),
        "customer_outcomes": [
            "Draw razor-sharp illustrations, logos, and icons with clean editable Bézier paths",
            "Export minimal, standards-compliant SVG and PDF vectors without bloated markup",
            "Snap geometry accurately to pixel grids, isometric guides, and modular icon templates",
        ],
        "target_audiences": [
            "Iconographers and brand designers",
            "Illustrators and technical diagrammers",
            "Front-end engineers shipping crisp SVG assets",
        ],
        "alternative_categories": ["Vector Graphics Editors", "SVG Illustration Tools"],
        "familiar_alternatives": ["Illustrator", "Affinity Designer", "Inkscape"],
        "icon_concept": "Bézier curve with control points",
        "research_objectives": [
            "Numerically robust planar boolean operations and offset-path generation on cubic Béziers",
            "GPU analytic anti-aliased path rasterization with subpixel stroke alignment",
            "Constraint-driven parametric vector symbols for multi-size optical icon scaling",
        ],
        "external_standards": ["w3c", "webassembly"],
    },
    "draw": {
        "tagline": "Let your ideas take shape.",
        "extended_description": (
            "Hanzo Draw is a natural-media digital painting and sketching studio engineered for "
            "ultra-low-latency stylus input, expressive brush physics, and fluid canvas rotation. "
            "Sketch concepts, storyboards, and finished illustrations with tactile responsiveness."
        ),
        "customer_outcomes": [
            "Paint and sketch with expressive, pressure- and tilt-sensitive brush engines",
            "Record clean time-lapse process reels and organize sketchbooks effortlessly",
            "Move sketches directly into Hanzo Vector, Image, or Animate without quality loss",
        ],
        "target_audiences": [
            "Illustrators and concept artists",
            "Storyboard artists and comic creators",
            "Designers sketching rapid visual explorations",
        ],
        "alternative_categories": ["Digital Painting Apps", "Stylus Sketching Studios"],
        "familiar_alternatives": ["Procreate", "Krita", "Fresco"],
        "icon_concept": "Angled paintbrush",
        "research_objectives": [
            "Sub-8ms predictive stylus stroke latency and high-frequency tilt/azimuth dynamics",
            "Physically inspired pigment mixing (Kubelka-Munk) and fluid wet-media simulation on GPU",
            "Infinite zoomable sketchbook storage with compact stroke-vector replay logs",
        ],
        "external_standards": ["w3c", "webassembly"],
    },
    "brand": {
        "tagline": "Make your identity unmistakable.",
        "extended_description": (
            "Hanzo Brand centralizes brand guidelines, logos, color tokens, typography rules, "
            "voice standards, and approved templates in one living portal. Keep internal teams, "
            "partners, and AI content generators aligned with canonical brand identity."
        ),
        "customer_outcomes": [
            "Publish living brand guidelines and downloadable press/logo kits from one source of truth",
            "Distribute synced design tokens across websites, decks, and marketing collateral",
            "Prevent off-brand assets with clear usage rules and automated style checks",
        ],
        "target_audiences": [
            "Brand managers and creative directors",
            "Marketing teams and external agencies",
            "Growing startups formalizing visual identity",
        ],
        "alternative_categories": ["Brand Management Portals", "Brand Guidelines & Kits"],
        "familiar_alternatives": ["Frontify", "Brandfolder", "Canva Brand Kit"],
        "icon_concept": "Four geometric identity marks",
        "research_objectives": [
            "Machine-readable brand token schemas (W3C Design Tokens format) enforceable across tools",
            "Automated visual and tonal compliance verification for generated marketing collateral",
            "Versioned multi-brand inheritance hierarchies for multi-product organizations",
        ],
        "external_standards": ["w3c", "openapi"],
    },
    "fonts": {
        "tagline": "Give every word character.",
        "extended_description": (
            "Hanzo Fonts is a typeface design, variable-font mastering, and library management "
            "application. Draw glyphs, interpolate optical axes, kern pairs, test OpenType features, "
            "and organize licensed font collections across design and publishing workflows."
        ),
        "customer_outcomes": [
            "Design, space, kern, and master OpenType and variable WOFF2/TTF typefaces",
            "Inspect glyph coverage, optical axes, and OpenType layout tables visually",
            "Organize and activate team font libraries with clear license tracking",
        ],
        "target_audiences": [
            "Typeface designers and foundries",
            "Brand teams commissioning custom typography",
            "Designers managing large studio font libraries",
        ],
        "alternative_categories": ["Font Editors", "Typeface Management Tools"],
        "familiar_alternatives": ["Glyphs", "FontLab", "FontBase"],
        "icon_concept": "Stylized uppercase and lowercase A",
        "research_objectives": [
            "Variable-font designspace interpolation validation and automatic contour compatibility repair",
            "Automated optical kerning suggestions using perceptual visual-mass balancing",
            "Real-time HarfBuzz/OpenType shaping preview across complex scripts and math tables",
        ],
        "external_standards": ["w3c", "webassembly"],
    },
    "assets": {
        "tagline": "Creativity, beautifully organized.",
        "extended_description": (
            "Hanzo Assets is a visual digital-asset manager for creative files, references, mood "
            "boards, 3D models, audio stems, and footage. Tag by color, metadata, or semantic search "
            "so studios find the exact approved asset in seconds."
        ),
        "customer_outcomes": [
            "Browse and preview hundreds of creative file formats instantly from one visual library",
            "Find reference art, approved logos, and media clips via tags, color, or semantic search",
            "Track asset versions, usage rights, and expiration dates across campaigns",
        ],
        "target_audiences": [
            "Designers and art directors building inspiration libraries",
            "Creative operations and brand teams",
            "Media production studios managing multi-format files",
        ],
        "alternative_categories": ["Digital Asset Management (DAM)", "Creative Reference Libraries"],
        "familiar_alternatives": ["Eagle", "Adobe Bridge", "Bynder"],
        "icon_concept": "Stacked asset thumbnails",
        "research_objectives": [
            "Multi-modal perceptual indexing across images, SVGs, audio waveforms, video keyframes, and 3D meshes",
            "Content-addressed asset deduplication and provenance metadata (C2PA-compatible targets)",
            "Fast local thumbnail pyramids synchronized with tiered S3 object archives",
        ],
        "external_standards": ["w3c", "openapi", "onnx"],
    },

    # =========================================================================
    # Suite 05: Film and Music ("Make something worth experiencing.")
    # =========================================================================
    "film": {
        "tagline": "Your story. Every frame.",
        "extended_description": (
            "Hanzo Film is a non-linear video editing, color grading, and finishing suite (HIP-1408) "
            "built for frame-accurate timelines, proxy workflows, and collaborative review. Cut "
            "narratives, documentaries, and product films with hardware-accelerated playback."
        ),
        "customer_outcomes": [
            "Edit multi-track video and audio timelines with frame-accurate trimming and transitions",
            "Grade footage using calibrated scopes, LUTs, and non-destructive color nodes",
            "Collaborate on cuts with timecoded review comments and clean mastering exports",
        ],
        "target_audiences": [
            "Filmmakers and video editors",
            "Production studios and post-production houses",
            "Brand and documentary storytelling teams",
        ],
        "alternative_categories": ["Non-Linear Video Editors (NLE)", "Color Grading Suites"],
        "familiar_alternatives": ["Premiere Pro", "Final Cut Pro", "DaVinci Resolve"],
        "icon_concept": "Filmstrip",
        "research_objectives": [
            "Zero-copy GPU decode-composite-encode pipelines with deterministic frame accuracy",
            "OpenTimelineIO-compatible project interchange for interoperable editorial workflows",
            "Semantic transcript-linked editing and automated multi-camera synchronization",
        ],
        "external_standards": ["w3c", "webassembly", "onnx"],
    },
    "effects": {
        "tagline": "Make the impossible visible.",
        "extended_description": (
            "Hanzo Effects is a node- and layer-based motion graphics and visual effects compositor "
            "(HIP-1409). Combine procedural particle systems, 3D camera tracking, rotoscoping, shaders, "
            "and controllable generative VFX layers in a reproducible render graph."
        ),
        "customer_outcomes": [
            "Build procedural motion graphics, title sequences, and photoreal compositing shots",
            "Track, key, rotoscope, and match-move footage inside a transparent node graph",
            "Scale heavy shot renders cleanly across local GPUs or Hanzo Compute fleets",
        ],
        "target_audiences": [
            "Motion designers and VFX compositors",
            "Post-production studios and technical directors",
            "Title and broadcast graphics creators",
        ],
        "alternative_categories": ["Visual Effects Compositors", "Motion Graphics Software"],
        "familiar_alternatives": ["After Effects", "Nuke", "Fusion"],
        "icon_concept": "Orbiting particles around a star",
        "research_objectives": [
            "Deterministic GPU shader and particle graph execution for reproducible distributed rendering",
            "Temporally coherent neural rotoscoping, depth estimation, and object removal",
            "Deep-image (EXR) compositing and ACEScg linear color pipeline accuracy",
        ],
        "external_standards": ["w3c", "webassembly", "onnx", "oci"],
    },
    "clips": {
        "tagline": "Make every moment count.",
        "extended_description": (
            "Hanzo Clips is a fast short-form video editor (HIP-1410) tailored for highlights, "
            "social reels, tutorials, and captioned clips. Turn long recordings into punchy, "
            "aspect-adapted stories with clean kinetic captions and tempo-matched edits."
        ),
        "customer_outcomes": [
            "Extract standout moments from long talks, demos, and streams in minutes",
            "Generate styled, accurate captions and reframe shots cleanly across aspect ratios",
            "Ship consistent short-form video series without heavyweight NLE setup",
        ],
        "target_audiences": [
            "Creators, educators, and developer advocates",
            "Social media and growth marketing teams",
            "Podcasters and streamers repurposing highlights",
        ],
        "alternative_categories": ["Short-Form Video Editors", "AI Clip Generators"],
        "familiar_alternatives": ["CapCut", "OpusClip", "VEED"],
        "icon_concept": "Scissors over a video frame",
        "research_objectives": [
            "Multimodal salience detection combining prosody, transcript structure, and visual motion",
            "Active-speaker tracking and smooth virtual-camera reframing for vertical formats",
            "Word-level forced alignment for sub-frame-accurate kinetic captioning",
        ],
        "external_standards": ["w3c", "webassembly", "onnx"],
    },
    "sound": {
        "tagline": "Make something worth hearing.",
        "extended_description": (
            "Hanzo Sound is a digital audio workstation (HIP-1411) for recording, MIDI sequencing, "
            "synthesis, mixing, and mastering. Built on a deterministic real-time audio graph, it "
            "supports low-latency multitrack recording, modular DSP effects, and stem collaboration."
        ),
        "customer_outcomes": [
            "Compose, record, arrange, and mix multitrack music and sound design with low latency",
            "Shape audio with built-in synthesizers, samplers, EQ, dynamics, and spatial reverb",
            "Bounce loudness-normalized stems and masters cleanly for release or video post",
        ],
        "target_audiences": [
            "Music producers, composers, and audio engineers",
            "Sound designers for film and games",
            "Independent artists recording at home or in studios",
        ],
        "alternative_categories": ["Digital Audio Workstations (DAW)", "Audio Mixing & Mastering"],
        "familiar_alternatives": ["Ableton Live", "Logic Pro", "FL Studio", "Pro Tools"],
        "icon_concept": "Three vertical mixer faders",
        "research_objectives": [
            "Lock-free real-time DSP audio graph scheduling with deterministic sub-5ms buffer stability",
            "Sandboxed WebAssembly/CLAP-interoperable audio plugin hosting with crash isolation",
            "Phase-coherent neural stem separation and loudness/true-peak mastering verification",
        ],
        "external_standards": ["w3c", "webassembly", "onnx"],
    },
    "dj": {
        "tagline": "Feel the next beat.",
        "extended_description": (
            "Hanzo DJ is a live performance deck and music library workstation (HIP-1412) with "
            "precision beatgrids, harmonic key matching, real-time stem isolation, and MIDI "
            "controller mapping. Prepare sets, cue loops, and perform reliably offline."
        ),
        "customer_outcomes": [
            "Analyze BPM, beatgrids, and musical keys accurately across large music collections",
            "Perform seamless transitions with cue points, loops, effects, and live stem isolation",
            "Connect standard USB/MIDI controllers with rock-solid offline audio stability",
        ],
        "target_audiences": [
            "Club, festival, and mobile DJs",
            "Live electronic performers and radio hosts",
            "Music curators preparing harmonic sets",
        ],
        "alternative_categories": ["DJ Performance Software", "Live Mixing Decks"],
        "familiar_alternatives": ["rekordbox", "Serato DJ", "Traktor"],
        "icon_concept": "Dual turntable platters",
        "research_objectives": [
            "Sub-millisecond drift-free beatgrid tracking across live-drummer and tempo-varying tracks",
            "Ultra-low-latency real-time 4-stem vocal/drum/bass/harmonic separation on edge GPUs",
            "High-quality pitch-preserving time-stretching without transient smearing",
        ],
        "external_standards": ["w3c", "webassembly", "onnx"],
    },
    "animate": {
        "tagline": "Bring imagination to life.",
        "extended_description": (
            "Hanzo Animate is a 2D vector, skeletal rigging, and interactive state-machine animation "
            "studio. Create expressive character animation, micro-interactions, and lightweight "
            "runtime-ready motion assets that play smoothly across web, mobile, and native apps."
        ),
        "customer_outcomes": [
            "Animate vector artwork with keyframe curves, inverse kinematics, and bone rigs",
            "Author interactive state-machine animations that respond to live user input",
            "Export tiny, crisp runtime bundles for web, native apps, and video",
        ],
        "target_audiences": [
            "2D animators and character riggers",
            "Interactive product and UI motion designers",
            "Game artists creating 2D rigs and effects",
        ],
        "alternative_categories": ["2D Animation Software", "Interactive Motion Runtimes"],
        "familiar_alternatives": ["Adobe Animate", "Toon Boom", "Rive"],
        "icon_concept": "Motion arc with keyframe diamonds",
        "research_objectives": [
            "Compact binary state-machine runtime executing deterministic vector rigs at 120fps",
            "Real-time 2D mesh deformation and inverse-kinematics constraint solving",
            "Assistive in-betweening that preserves animator keyframe intent and line weight",
        ],
        "external_standards": ["w3c", "webassembly"],
    },
    "podcast": {
        "tagline": "Give your ideas a voice.",
        "extended_description": (
            "Hanzo Podcast is an end-to-end studio for recording lossless local multi-participant "
            "audio and video, editing episodes by text or waveform, cleaning room acoustics, and "
            "publishing RSS feeds with chapter markers and show notes."
        ),
        "customer_outcomes": [
            "Record crisp, locally captured tracks from remote guests regardless of network jitter",
            "Edit episodes rapidly via synchronized transcripts and automated loudness leveling",
            "Publish clean audio/video episodes with chapters, transcripts, and RSS distribution",
        ],
        "target_audiences": [
            "Independent podcasters and interview hosts",
            "Media networks and branded audio teams",
            "Educators and founders hosting recurring shows",
        ],
        "alternative_categories": ["Podcast Recording Studios", "Transcript-Based Audio Editors"],
        "familiar_alternatives": ["Riverside", "Descript", "Adobe Podcast"],
        "icon_concept": "Studio microphone",
        "research_objectives": [
            "Progressive local-track recording with resilient WebRTC backup and automatic drift alignment",
            "Artifact-free dereverberation, de-essing, and multi-speaker bleed suppression",
            "Seamless crossfade synthesis during transcript-driven filler-word and pause edits",
        ],
        "external_standards": ["w3c", "ietf", "onnx", "webassembly"],
    },
    "stream": {
        "tagline": "Share the moment. Live.",
        "extended_description": (
            "Hanzo Stream is a live broadcasting and scene-compositing studio supporting multi-camera "
            "inputs, overlays, audio mixing, and low-latency multi-destination streaming. Run "
            "keynotes, live coding sessions, and interactive broadcasts with rock-solid encoding."
        ),
        "customer_outcomes": [
            "Compose multi-source live scenes with cameras, screens, overlays, and live chat",
            "Broadcast simultaneously to standard RTMP/WHIP/WebRTC destinations with adaptive bitrate",
            "Record clean ISO backup tracks locally while streaming live",
        ],
        "target_audiences": [
            "Live streamers, gamers, and educators",
            "Event producers and developer-relations teams",
            "Organizations hosting town halls and product launches",
        ],
        "alternative_categories": ["Live Streaming Software", "Broadcast Compositors"],
        "familiar_alternatives": ["OBS Studio", "Streamlabs", "vMix"],
        "icon_concept": "Broadcast antenna with radiating arcs",
        "research_objectives": [
            "Sub-second WebRTC/WHIP and SRT adaptive congestion control under unstable uplinks",
            "Hardware-accelerated AV1/HEVC multi-encode pipelines with low GPU overhead",
            "Live real-time captioning and multilingual audio dubbing synchronized to video frames",
        ],
        "external_standards": ["w3c", "ietf", "webassembly"],
    },
    "transcribe": {
        "tagline": "Every word, captured.",
        "extended_description": (
            "Hanzo Transcribe converts recordings, interviews, meetings, and media archives into "
            "speaker-diarized, timecoded transcripts and structured summaries. Run locally on open "
            "speech models or at scale through Hanzo's inference plane with export to SRT, VTT, and Markdown."
        ),
        "customer_outcomes": [
            "Generate accurate, speaker-labeled transcripts with word-level timestamps across languages",
            "Search spoken archives instantly and jump directly to the matching audio or video moment",
            "Export clean subtitles, meeting notes, and structured quotes in standard formats",
        ],
        "target_audiences": [
            "Journalists, qualitative researchers, and legal teams",
            "Video editors and podcast producers",
            "Teams documenting interviews and customer discovery calls",
        ],
        "alternative_categories": ["Speech-to-Text Transcription", "Meeting & Media Transcripts"],
        "familiar_alternatives": ["Otter.ai", "Trint", "Whisper transcription tools"],
        "icon_concept": "Waveform transitioning into text lines",
        "research_objectives": [
            "Robust multi-speaker diarization under overlapping speech and noisy acoustic conditions",
            "Low-hallucination long-form ASR with domain-customizable lexicon adaptation",
            "Calibrated word-level confidence scoring to flag uncertain segments for human review",
        ],
        "external_standards": ["onnx", "openapi", "w3c"],
    },

    # =========================================================================
    # Suite 06: Development ("Build anything. Deploy anywhere.")
    # =========================================================================
    "dev": {
        "tagline": "Build anything.",
        "extended_description": (
            "Hanzo Dev is the autonomous software engineering loop (HIP-1330) combining multi-model "
            "reasoning, 19 canonical MCP tools, isolated Visor sandboxes, and git-native verification. "
            "Plan, edit, test, review, and ship real code across terminals, editors, and cloud agents."
        ),
        "customer_outcomes": [
            "Accelerate complex feature implementation, debugging, and refactoring with verified tests",
            "Run coding agents locally or in isolated cloud sandboxes under explicit command guards",
            "Use Zen and frontier models interchangeably without rewriting workflows or prompts",
        ],
        "target_audiences": [
            "Software engineers and systems architects",
            "Engineering teams scaling autonomous PR workflows",
            "Indie builders shipping full-stack products",
        ],
        "alternative_categories": ["AI Coding Agents", "Autonomous Engineering Assistants"],
        "familiar_alternatives": ["Claude Code", "Codex", "Cursor", "Windsurf"],
        "icon_concept": "Code brackets with intelligence spark",
        "research_objectives": [
            "Closed-loop test-driven verification and minimal-diff patch synthesis on large monorepos",
            "Deterministic command guards and sandbox isolation for untrusted repository execution",
            "Multi-agent blue/red review protocols that catch subtle regressions before merge",
        ],
        "external_standards": ["mcp", "openapi", "oci", "openssf"],
    },
    "editor": {
        "tagline": "Where great code begins.",
        "extended_description": (
            "Hanzo Editor is a high-performance, native-speed code editor featuring tree-sitter "
            "syntax intelligence, LSP integration, collaborative buffers, and native Hanzo Dev and "
            "MCP hooks. Built for zero-lag editing across giant repositories and remote workspaces."
        ),
        "customer_outcomes": [
            "Navigate, edit, and refactor multi-million-line codebases with crisp responsiveness",
            "Use standard LSP servers, debuggers, and git diffs alongside integrated AI assistance",
            "Connect seamlessly to local folders or remote Visor cloud development workspaces",
        ],
        "target_audiences": [
            "Professional software developers",
            "Systems programmers working in Rust, Go, C++, and TypeScript",
            "Distributed engineering teams pairing in real time",
        ],
        "alternative_categories": ["Code Editors", "Integrated Development Environments (IDEs)"],
        "familiar_alternatives": ["VS Code", "Zed", "Sublime Text"],
        "icon_concept": "Text cursor between code lines",
        "research_objectives": [
            "Sub-frame GPU text layout and incremental rope-buffer editing with CRDT multiplayer sync",
            "Zero-copy LSP/AST indexing shared directly with MCP code-intelligence tools",
            "Sandboxed WebAssembly extension host preventing plugin stalls or memory leaks",
        ],
        "external_standards": ["mcp", "webassembly", "openssf"],
    },
    "terminal": {
        "tagline": "Power at your fingertips.",
        "extended_description": (
            "Hanzo Terminal is a GPU-accelerated, modern terminal emulator and command workspace "
            "built for fast local shells, remote SSH/Visor sessions, structured command blocks, and "
            "inline CLI assistance. Clean defaults meet deep configurability for daily engineering."
        ),
        "customer_outcomes": [
            "Run local, remote, and container shells with silky GPU rendering and full VT compatibility",
            "Search, bookmark, and inspect structured command outputs and exit receipts effortlessly",
            "Invoke Hanzo CLI and MCP workflows natively without leaving the keyboard",
        ],
        "target_audiences": [
            "Software engineers and SREs",
            "DevOps and infrastructure operators",
            "CLI-first power users",
        ],
        "alternative_categories": ["Terminal Emulators", "Command-Line Workspaces"],
        "familiar_alternatives": ["iTerm2", "Ghostty", "Warp"],
        "icon_concept": "Command prompt chevron and underscore",
        "research_objectives": [
            "Low-latency GPU glyph atlas rendering with complete Unicode/grapheme and Kitty/Sixel fidelity",
            "Structured shell integration markers for non-invasive output capture and replay",
            "Zero-trust multiplexed remote terminal sessions over QUIC with instant reconnect",
        ],
        "external_standards": ["ietf", "mcp", "openssf"],
    },
    "git": {
        "tagline": "Every change. Every possibility.",
        "extended_description": (
            "Hanzo Git is a sovereign source-code hosting, code-review, and repository management "
            "platform (HIP-1232). Host repositories, review pull requests, enforce branch protections, "
            "sign commits, and trigger Hanzo CI pipelines with full IAM and KMS integration."
        ),
        "customer_outcomes": [
            "Host private and public Git repositories with fine-grained IAM permissions and audit logs",
            "Review pull requests with inline diffs, automated CI checks, and signed commit provenance",
            "Mirror or federate repositories cleanly without surrendering source custody",
        ],
        "target_audiences": [
            "Software engineering teams and enterprises",
            "Open-source maintainers",
            "Regulated organizations requiring sovereign code hosting",
        ],
        "alternative_categories": ["Git Hosting Platforms", "Code Review & Source Forges"],
        "familiar_alternatives": ["GitHub", "GitLab", "Gitea"],
        "icon_concept": "Branching Git graph",
        "research_objectives": [
            "Post-quantum commit and tag signing with verifiable Proof-of-Code provenance trails",
            "Semantic AST-aware diffing and conflict resolution across stacked change series",
            "High-availability horizontally scalable Git object storage over S3-backed packfiles",
        ],
        "external_standards": ["ietf", "openssf", "oci", "openapi"],
    },
    "api": {
        "tagline": "Everything connects.",
        "extended_description": (
            "Hanzo API is an OpenAPI-native API design, inspection, testing, and contract-mocking "
            "workbench (HIP-1448). Explore REST, GraphQL, gRPC, WebSocket, and ZAP endpoints, store "
            "collections in Git, and validate live responses against canonical OpenAPI 3.1 schemas."
        ),
        "customer_outcomes": [
            "Inspect, test, and benchmark HTTP, GraphQL, gRPC, and WebSocket endpoints rapidly",
            "Keep API collections versioned in plain Git files with KMS-backed secret environments",
            "Catch schema drift automatically by asserting live traffic against OpenAPI contracts",
        ],
        "target_audiences": [
            "Backend and full-stack engineers",
            "API platform architects and QA engineers",
            "Integrators debugging third-party and internal APIs",
        ],
        "alternative_categories": ["API Clients", "OpenAPI Testing & Contract Tools"],
        "familiar_alternatives": ["Postman", "Insomnia", "Bruno"],
        "icon_concept": "Two opposing API arrows",
        "research_objectives": [
            "Automated property-based contract fuzzing derived directly from OpenAPI 3.1 schemas",
            "Zero-secret-leak Git-native collection serialization backed by KMS variable references",
            "Protocol-unified trace replay across HTTP/3, gRPC, WebSocket, and ZAP transports",
        ],
        "external_standards": ["openapi", "ietf", "mcp"],
    },
    "database": {
        "tagline": "Give your data a foundation.",
        "extended_description": (
            "Hanzo Database is a unified visual query, schema explorer, and migration client for "
            "Hanzo Base, PostgreSQL, SQLite, ClickHouse, KV, and document stores. Inspect tables, "
            "profile execution plans, and run audited read/write queries safely across environments."
        ),
        "customer_outcomes": [
            "Explore schemas, indexes, and live records across SQL, SQLite, and KV engines in one UI",
            "Profile slow queries visually and validate migrations safely before production rollout",
            "Authenticate via short-lived IAM/KMS credentials instead of static shared passwords",
        ],
        "target_audiences": [
            "Backend engineers and database administrators",
            "Data analysts inspecting operational schemas",
            "Application developers working with Hanzo Base",
        ],
        "alternative_categories": ["Database Clients", "SQL & Schema IDEs"],
        "familiar_alternatives": ["DBeaver", "TablePlus", "DataGrip"],
        "icon_concept": "Stacked database cylinder",
        "research_objectives": [
            "Cross-engine query plan visualization and automated index-recommendation verification",
            "Safe dry-run migration sandboxing via copy-on-write database branching",
            "Role-scoped row-level data masking and query audit logging at the client proxy",
        ],
        "external_standards": ["openapi", "openssf", "cncf"],
    },
    "notebook": {
        "tagline": "Explore ideas. Discover answers.",
        "extended_description": (
            "Hanzo Notebook is a reactive computational notebook for Python, SQL, and TypeScript "
            "combining reproducible environments, interactive charts, and seamless GPU/Visor compute "
            "attachment. Share clean narratives backed by deterministic, version-controlled execution."
        ),
        "customer_outcomes": [
            "Explore datasets, prototype models, and visualize findings in reactive, out-of-order-safe cells",
            "Attach reproducible `uv` environments and GPU sandboxes without manual setup drift",
            "Publish clean, interactive technical reports directly from version-controlled notebooks",
        ],
        "target_audiences": [
            "Data scientists and ML researchers",
            "Quantitative analysts and engineers",
            "Educators creating interactive technical lessons",
        ],
        "alternative_categories": ["Computational Notebooks", "Interactive Data Workspaces"],
        "familiar_alternatives": ["Jupyter", "Google Colab", "Hex"],
        "icon_concept": "Notebook with executable code cell",
        "research_objectives": [
            "Reactive cell DAG execution eliminating hidden-state reproducibility bugs",
            "Plain-text Git-friendly notebook serialization with deterministic environment lockfiles",
            "Zero-copy Arrow dataframe interchange between SQL, Python, and browser visualizations",
        ],
        "external_standards": ["oci", "onnx", "w3c", "webassembly"],
    },
    "deploy": {
        "tagline": "Ready for the world.",
        "extended_description": (
            "Hanzo Deploy is the GitOps deployment and preview-environment plane (HIP-1122). Build "
            "from Git commits via BuildKit, run verification gates, ship zero-downtime rollouts to "
            "edge and Kubernetes clusters, and roll back instantaneously by immutable digest."
        ),
        "customer_outcomes": [
            "Ship web apps, APIs, and services from Git pushes with isolated per-PR preview URLs",
            "Deploy immutable digest-pinned artifacts with automated health verification and instant rollback",
            "Manage custom domains, TLS certificates, and environment secrets from one workflow",
        ],
        "target_audiences": [
            "Front-end and full-stack developers",
            "Startups shipping continuously without custom DevOps glue",
            "Platform teams enforcing GitOps release hygiene",
        ],
        "alternative_categories": ["Deployment Platforms", "GitOps PaaS"],
        "familiar_alternatives": ["Vercel", "Netlify", "Railway", "Render"],
        "icon_concept": "Ascending deployment rocket",
        "research_objectives": [
            "Reproducible hermetic OCI builds with SLSA provenance and SBOM attestation on every release",
            "Automated canary metric verification and sub-second traffic rollback on SLO regression",
            "Zero-cold-start edge routing for static assets, SSR runtimes, and WebAssembly workers",
        ],
        "external_standards": ["oci", "cncf", "openssf", "ietf"],
    },
    "cloud": {
        "tagline": "Intelligence. At any scale.",
        "extended_description": (
            "Hanzo Cloud is the sovereign cloud infrastructure control plane (HIP-1230) unifying "
            "compute fleets, Kubernetes clusters, GPUs, Base databases, S3 storage, networking, IAM, "
            "and KMS under one API and operator model — deployable hosted, hybrid, or on-premise."
        ),
        "customer_outcomes": [
            "Provision compute, GPUs, storage, networking, and managed services from one unified console",
            "Run identical declarative infrastructure across Hanzo Cloud, BYO hardware, or on-prem clusters",
            "Maintain clear cost transparency, tenant isolation, and cryptographic audit trails",
        ],
        "target_audiences": [
            "Cloud architects and infrastructure engineers",
            "AI startups scaling GPU and inference workloads",
            "Enterprises requiring sovereign or hybrid cloud deployment",
        ],
        "alternative_categories": ["Cloud Infrastructure Platforms (IaaS/PaaS)", "Sovereign AI Clouds"],
        "familiar_alternatives": ["AWS", "Google Cloud", "Azure", "DigitalOcean"],
        "icon_concept": "Cloud with internal infrastructure lines",
        "research_objectives": [
            "Declarative Kubernetes operator reconciliation across heterogeneous bare-metal and cloud fleets",
            "Hardware-attested confidential GPU scheduling and verifiable workload placement",
            "Single-binary Cloud-in-a-Box parity between local developer UDEs and production clusters",
        ],
        "external_standards": ["cncf", "oci", "openapi", "openssf", "ietf"],
    },

    # =========================================================================
    # Suite 07: Automation ("Make intelligence work for you.")
    # =========================================================================
    "flow": {
        "tagline": "Make everything flow.",
        "extended_description": (
            "Hanzo Flow is a visual workflow and agent-pipeline builder (HIP-1064) connecting APIs, "
            "models, MCP tools, and data transformations on an executable node canvas. Prototype "
            "visually, version workflows as declarative specs, and run them durably at scale."
        ),
        "customer_outcomes": [
            "Design multi-step data and AI workflows visually with live step-by-step payload inspection",
            "Combine deterministic API calls, branching logic, and bounded AI nodes in one canvas",
            "Export, version-control, and replay production executions with full observability",
        ],
        "target_audiences": [
            "Automation engineers and operations specialists",
            "AI builders prototyping multi-step tool pipelines",
            "Technical teams connecting internal and SaaS systems",
        ],
        "alternative_categories": ["Visual Workflow Automation", "AI Pipeline Builders"],
        "familiar_alternatives": ["n8n", "Zapier", "Make"],
        "icon_concept": "Connected workflow diamonds",
        "research_objectives": [
            "Static type checking and schema propagation across visual workflow node graphs",
            "Deterministic replay and step-level memoization for debugging AI-in-the-loop flows",
            "Seamless round-tripping between visual canvas representations and versioned YAML/JSON specs",
        ],
        "external_standards": ["openapi", "mcp", "cncf"],
    },
    "auto": {
        "tagline": "Let intelligence handle the routine.",
        "extended_description": (
            "Hanzo Auto is an event-driven trigger and rule engine (HIP-1063) that reacts to "
            "webhooks, schedules, inbox events, and platform signals automatically. Turn repetitive "
            "cross-app handoffs into reliable, audited background rules with clear guardrails."
        ),
        "customer_outcomes": [
            "Automate routine cross-app rules in minutes without writing boilerplate glue services",
            "Trigger actions safely on verified events with rate limits, retries, and dry-run previews",
            "Inspect every automated action in a searchable audit log with instant kill-switches",
        ],
        "target_audiences": [
            "Operations and business systems teams",
            "Small business owners eliminating manual busywork",
            "Individuals automating personal workspace routines",
        ],
        "alternative_categories": ["Event-Driven Automation", "Trigger-Action Rule Engines"],
        "familiar_alternatives": ["IFTTT", "Power Automate", "Zapier"],
        "icon_concept": "Lightning bolt within a circular arrow",
        "research_objectives": [
            "Idempotent event deduplication and loop-prevention analysis across cyclic trigger rules",
            "Natural-language rule synthesis compiled into verifiable, bounded policy predicates",
            "Sub-second CloudEvents routing with tenant-isolated backpressure and dead-letter recovery",
        ],
        "external_standards": ["cncf", "openapi", "ietf"],
    },
    "jobs": {
        "tagline": "Get the work done.",
        "extended_description": (
            "Hanzo Jobs is a durable background execution and long-running workflow engine (HIP-1062). "
            "Run crash-resilient multi-step jobs, retries, timers, and distributed fan-out queues "
            "backed by JetStream and deterministic state checkpoints."
        ),
        "customer_outcomes": [
            "Execute long-running workflows that survive process restarts and transient failures cleanly",
            "Monitor queues, retries, concurrency limits, and dead-letter items from one console",
            "Scale background workers elastically across CPU and GPU pools without custom queue plumbing",
        ],
        "target_audiences": [
            "Backend and distributed-systems engineers",
            "AI infrastructure teams running batch pipelines",
            "SaaS teams operating reliable billing and sync jobs",
        ],
        "alternative_categories": ["Durable Execution Engines", "Background Job Queues"],
        "familiar_alternatives": ["Temporal", "Inngest", "Trigger.dev"],
        "icon_concept": "Stacked execution queue",
        "research_objectives": [
            "Deterministic workflow replay with versioned history migration for zero-downtime code deploys",
            "Fair multi-tenant work-stealing queues with per-org concurrency and token-budget shaping",
            "Exactly-once side-effect fencing via idempotency keys across external API calls",
        ],
        "external_standards": ["cncf", "openapi", "oci"],
    },
    "integrations": {
        "tagline": "Better together.",
        "extended_description": (
            "Hanzo Integrations is the unified connector, OAuth lifecycle, and webhook registry "
            "(HIP-1250). Authenticate third-party SaaS tools once through KMS-backed token custody, "
            "normalize schemas, and expose connections cleanly across Apps, Flow, and MCP."
        ),
        "customer_outcomes": [
            "Connect external SaaS accounts with managed OAuth refresh, token encryption, and scopes",
            "Normalize webhooks, pagination, and rate limits across dozens of external APIs",
            "Audit and revoke third-party integration permissions centrally via Hanzo IAM",
        ],
        "target_audiences": [
            "Integration and platform engineers",
            "SaaS teams offering customer-facing connectors",
            "Operations teams unifying fragmented business tools",
        ],
        "alternative_categories": ["Unified API & Connector Platforms", "iPaaS"],
        "familiar_alternatives": ["Nango", "Pipedream", "Workato"],
        "icon_concept": "Interlocking electrical plugs",
        "research_objectives": [
            "Declarative connector specifications generating typed SDKs, webhooks, and MCP tools from one schema",
            "Least-privilege OAuth scope attenuation and automated secret rotation via KMS",
            "Resilient incremental sync state machines handling upstream schema changes and rate limits",
        ],
        "external_standards": ["openapi", "ietf", "mcp", "openssf"],
    },
    "mods": {
        "tagline": "Make it yours.",
        "extended_description": (
            "Hanzo Mods is the capability-scoped extension and mini-app SDK (HIP-0528) for tailoring "
            "Hanzo OS and first-party applications. Build, install, and share sandboxed commands, "
            "widgets, themes, and tool integrations without compromising host security."
        ),
        "customer_outcomes": [
            "Extend Hanzo apps with custom commands, panels, and shortcuts tailored to your workflow",
            "Install community mods safely inside explicit permission and WebAssembly sandboxes",
            "Publish signed extensions once and run them across desktop and browser surfaces",
        ],
        "target_audiences": [
            "Power users customizing their workspace",
            "Plugin and extension developers",
            "Enterprises distributing internal workflow add-ons",
        ],
        "alternative_categories": ["Extension Ecosystems", "Workspace Plugin SDKs"],
        "familiar_alternatives": ["Browser extensions", "VS Code extensions", "Raycast extensions"],
        "icon_concept": "Puzzle piece",
        "research_objectives": [
            "WASI Component Model capability sandboxing with zero ambient filesystem or network access",
            "Signed extension provenance and reproducible build verification before marketplace listing",
            "Declarative A2UI widget composition letting mods integrate natively into any Hanzo app",
        ],
        "external_standards": ["webassembly", "w3c", "mcp", "openssf"],
    },
    "builder": {
        "tagline": "If you can imagine it, build it.",
        "extended_description": (
            "Hanzo Builder creates internal tools, admin dashboards, and full-stack web apps using "
            "`@hanzo/ui` components, Hanzo Base data bindings, and conversational AI generation. "
            "Every generated app outputs clean, inspectable source code you own and can deploy anywhere."
        ),
        "customer_outcomes": [
            "Assemble internal dashboards and customer portals rapidly on live Base and API data",
            "Iterate visually or with natural language while keeping clean, editable Git source code",
            "Inherit IAM authentication, permissions, and design tokens automatically out of the box",
        ],
        "target_audiences": [
            "Operations and internal-tools teams",
            "Founders and product managers prototyping new apps",
            "Developers accelerating CRUD and dashboard delivery",
        ],
        "alternative_categories": ["Internal Tool Builders", "AI App Builders", "Low-Code Platforms"],
        "familiar_alternatives": ["Retool", "Bubble", "Lovable"],
        "icon_concept": "Building blocks assembling into a window",
        "research_objectives": [
            "Bi-directional AST code generation preserving manual developer edits alongside visual tweaks",
            "Schema-driven A2UI layout synthesis with built-in RBAC enforcement and input validation",
            "Automated end-to-end smoke verification of generated UI flows before one-click deploy",
        ],
        "external_standards": ["w3c", "openapi", "oci"],
    },
    "monitor": {
        "tagline": "See everything that matters.",
        "extended_description": (
            "Hanzo Monitor is the unified observability plane (HIP-1240, HIP-0132) bringing logs, "
            "metrics, distributed traces, LLM telemetry, and uptime alerts into one OpenTelemetry-native "
            "console. Diagnose latency spikes, errors, and token burn without tool sprawl."
        ),
        "customer_outcomes": [
            "Correlate infrastructure metrics, traces, logs, and AI inference latency in one view",
            "Alert on real SLO burn rates with low noise and actionable root-cause context",
            "Ingest standard OTLP and Prometheus telemetry with predictable retention costs",
        ],
        "target_audiences": [
            "Site reliability and DevOps engineers",
            "Backend and AI platform teams",
            "Engineering leaders tracking SLOs and cost efficiency",
        ],
        "alternative_categories": ["Observability Platforms", "APM & Telemetry Monitoring"],
        "familiar_alternatives": ["Datadog", "Grafana", "New Relic"],
        "icon_concept": "Heartbeat trace inside a screen",
        "research_objectives": [
            "Unified columnar telemetry storage correlating OTLP traces, logs, metrics, and LLM spans",
            "Automated anomaly clustering and causal root-cause localization across microservice graphs",
            "Adaptive tail-based sampling preserving rare errors and high-latency outliers within budget",
        ],
        "external_standards": ["cncf", "openapi", "ietf"],
    },
    "approvals": {
        "tagline": "You're always in control.",
        "extended_description": (
            "Hanzo Approvals is a human-in-the-loop governance and sign-off inbox for sensitive "
            "agent actions, deployments, spend requests, access grants, and policy exceptions. "
            "Every decision is cryptographically attributed, time-bounded, and recorded in Hanzo Audit."
        ),
        "customer_outcomes": [
            "Gate high-risk agent actions, deploys, and financial transfers behind explicit human approval",
            "Review concise structured diffs, policy context, and risk scores before clicking approve",
            "Maintain tamper-evident approval chains for security, finance, and compliance audits",
        ],
        "target_audiences": [
            "Security, finance, and engineering approvers",
            "Teams supervising autonomous agents in production",
            "Compliance officers enforcing separation of duties",
        ],
        "alternative_categories": ["Approval Workflow Tools", "Human-in-the-Loop Governance"],
        "familiar_alternatives": ["Approveit", "Power Automate Approvals", "approval workflows"],
        "icon_concept": "Shield with checkmark",
        "research_objectives": [
            "Cryptographically signed non-repudiable approval receipts bound to exact action digests",
            "Risk-calibrated escalation policies combining Kai structured scoring with quorum rules",
            "Approval-fatigue reduction via structured diff summarization and scoped temporary grants",
        ],
        "external_standards": ["openapi", "openssf", "ietf", "mcp"],
    },
    "scheduler": {
        "tagline": "Right on time. Every time.",
        "extended_description": (
            "Hanzo Scheduler orchestrates recurring cron jobs, calendar-aware pipelines, and DAG "
            "schedules with timezone accuracy, backfill controls, and jittered fleet execution. "
            "Replace fragile ad-hoc crontabs with observable, retryable scheduled runs."
        ),
        "customer_outcomes": [
            "Run recurring data pipelines, reports, and maintenance jobs on exact or jittered schedules",
            "Handle timezones, daylight-saving transitions, missed-run catchup, and backfills cleanly",
            "Inspect run history, durations, and failure alerts from one operational calendar",
        ],
        "target_audiences": [
            "Data and platform engineers",
            "SREs managing recurring maintenance tasks",
            "Operations teams running periodic batch workflows",
        ],
        "alternative_categories": ["Job Schedulers", "Workflow Orchestrators"],
        "familiar_alternatives": ["Cron", "Airflow", "Quartz Scheduler"],
        "icon_concept": "Clock with orbiting schedule markers",
        "research_objectives": [
            "Distributed consensus-backed schedule firing with exact-once trigger leases",
            "Adaptive jitter scheduling to eliminate thundering-herd spikes across multi-tenant fleets",
            "Dependency-aware backfill planning with automatic SLA breach prediction",
        ],
        "external_standards": ["cncf", "openapi", "ietf"],
    },

    # =========================================================================
    # Suite 08: Sales and Commerce ("Build better relationships. Grow better businesses.")
    # =========================================================================
    "crm": {
        "tagline": "Every relationship matters.",
        "extended_description": (
            "Hanzo CRM is a flexible customer relationship and pipeline workspace (HIP-1120) built "
            "on Hanzo Base. Track accounts, contacts, deals, and communication history with custom "
            "objects, clean reporting, and native links to Mail, Support, Billing, and Commerce."
        ),
        "customer_outcomes": [
            "Track every lead, account, and deal stage in one clean, customizable workspace",
            "Eliminate manual CRM data entry by syncing context from Mail, Calendar, and Calls",
            "Forecast pipeline health accurately using shared definitions across sales and finance",
        ],
        "target_audiences": [
            "B2B sales and revenue operations teams",
            "Founders managing early customer pipelines",
            "Account managers growing long-term relationships",
        ],
        "alternative_categories": ["CRM Platforms", "Pipeline & Account Management"],
        "familiar_alternatives": ["Salesforce", "HubSpot", "Twenty"],
        "icon_concept": "Two people linked by a relationship line",
        "research_objectives": [
            "Composable schema-extensible CRM data models with zero-downtime custom object migrations",
            "Permission-aware interaction timeline stitching across email, meetings, tickets, and billing",
            "Calibrated pipeline-stage conversion forecasting grounded in verifiable activity signals",
        ],
        "external_standards": ["openapi", "ietf", "mcp"],
    },
    "commerce": {
        "tagline": "Make business beautiful.",
        "extended_description": (
            "Hanzo Commerce is a composable, headless-first storefront and order management platform "
            "(HIP-1220). Manage product catalogs, inventory, multi-currency checkout, subscriptions, "
            "and fulfillment with native Hanzo Payments, Billing, and Accounting integration."
        ),
        "customer_outcomes": [
            "Launch fast, custom storefronts backed by unified catalog, cart, and inventory APIs",
            "Handle physical, digital, and subscription orders across currencies and tax regions",
            "Reconcile orders, refunds, and payouts automatically with Hanzo Payments and Accounting",
        ],
        "target_audiences": [
            "Direct-to-consumer brands and merchants",
            "Digital product and SaaS businesses",
            "Developers building headless commerce experiences",
        ],
        "alternative_categories": ["E-Commerce Platforms", "Headless Commerce Engines"],
        "familiar_alternatives": ["Shopify", "WooCommerce", "BigCommerce"],
        "icon_concept": "Shopping bag",
        "research_objectives": [
            "Strongly consistent inventory reservation and multi-warehouse fulfillment routing under flash load",
            "Deterministic tax, discount, and multi-currency pricing engine with auditable receipt snapshots",
            "Agent-interoperable structured catalog and checkout protocols with explicit buyer consent",
        ],
        "external_standards": ["openapi", "w3c", "ietf", "mcp"],
    },
    "pos": {
        "tagline": "Every sale starts here.",
        "extended_description": (
            "Hanzo POS brings fast in-person point-of-sale checkout, inventory sync, receipts, and "
            "shift reconciliation to retail and hospitality counters. Designed for offline resilience, "
            "every sale reconciles cleanly with Hanzo Commerce, Payments, and Accounting."
        ),
        "customer_outcomes": [
            "Complete in-person checkout smoothly with barcode scanning, tips, splits, and digital receipts",
            "Keep physical store and online inventory synchronized in real time",
            "Continue ringing sales gracefully during brief network outages with safe queue reconciliation",
        ],
        "target_audiences": [
            "Independent retail shops and boutiques",
            "Cafes, restaurants, and pop-up merchants",
            "Omnichannel brands operating physical locations",
        ],
        "alternative_categories": ["Point-of-Sale (POS) Systems", "In-Person Retail Checkout"],
        "familiar_alternatives": ["Square POS", "Toast", "Clover"],
        "icon_concept": "Point-of-sale register",
        "research_objectives": [
            "Offline-tolerant transaction journaling with conflict-free shift and inventory reconciliation",
            "Low-latency hardware peripheral abstraction across receipt printers, scanners, and NFC readers",
            "Cryptographically verifiable register audit trails preventing split-ticket or refund discrepancies",
        ],
        "external_standards": ["openapi", "ietf", "w3c"],
    },
    "marketing": {
        "tagline": "Make your message matter.",
        "extended_description": (
            "Hanzo Marketing orchestrates audience segmentation, lifecycle email, in-app messaging, "
            "and consent management (HIP-1136). Built directly on Hanzo Base and CRM events, it sends "
            "timely, respectful communication without duplicating customer data across brittle silos."
        ),
        "customer_outcomes": [
            "Build event-driven onboarding, newsletter, and lifecycle messaging from live customer data",
            "Manage opt-ins, preferences, and deliverability hygiene (SPF/DKIM/DMARC) cleanly",
            "Measure real retention and conversion impact without dark patterns or invasive tracking",
        ],
        "target_audiences": [
            "Lifecycle and growth marketers",
            "Founders communicating with product users",
            "E-commerce and SaaS marketing teams",
        ],
        "alternative_categories": ["Email & Lifecycle Marketing", "Marketing Automation"],
        "familiar_alternatives": ["Mailchimp", "Klaviyo", "Customer.io"],
        "icon_concept": "Megaphone",
        "research_objectives": [
            "Real-time streaming audience segmentation over unified CRM and product event logs",
            "Automated email deliverability diagnostics, domain reputation monitoring, and template rendering checks",
            "Privacy-respecting holdout testing and causal lift estimation for lifecycle campaigns",
        ],
        "external_standards": ["ietf", "openapi", "w3c"],
    },
    "campaigns": {
        "tagline": "Turn attention into action.",
        "extended_description": (
            "Hanzo Campaigns plans, launches, and measures paid acquisition and multi-channel "
            "campaigns (HIP-1110) with unified budget pacing, creative testing, and honest attribution. "
            "Coordinate budgets across channels while tying spend directly to real revenue outcomes."
        ),
        "customer_outcomes": [
            "Plan budgets, audiences, and creative variants across acquisition channels in one workspace",
            "Detect spend pacing anomalies and underperforming ad sets early",
            "Attribute campaign ROI honestly against actual Hanzo Commerce and Billing revenue",
        ],
        "target_audiences": [
            "Performance and acquisition marketers",
            "Media buyers and growth agencies",
            "Startup leaders managing paid acquisition budgets",
        ],
        "alternative_categories": ["Ad Campaign Management", "Performance Marketing Platforms"],
        "familiar_alternatives": ["Google Ads Manager", "Meta Ads Manager", "Skai"],
        "icon_concept": "Target with directional arrow",
        "research_objectives": [
            "Privacy-preserving media-mix modeling and incrementality testing without third-party cookies",
            "Budget-constrained multi-channel pacing optimization with strict spend caps",
            "Unified creative-asset performance tagging linked directly to Hanzo Brand and Assets",
        ],
        "external_standards": ["openapi", "w3c"],
    },
    "social": {
        "tagline": "Be part of the conversation.",
        "extended_description": (
            "Hanzo Social is a publishing calendar, community inbox, and engagement workspace "
            "(HIP-1153) for managing brand and creator channels. Draft posts with assets from Hanzo "
            "Studio, coordinate team approvals, and respond to community replies in one place."
        ),
        "customer_outcomes": [
            "Plan, preview, approve, and schedule posts cleanly across multiple social channels",
            "Respond to community mentions and messages from a unified, team-assigned inbox",
            "Track organic reach and audience resonance alongside product launches",
        ],
        "target_audiences": [
            "Social media managers and community teams",
            "Creators and developer advocates",
            "Brands coordinating multi-channel launches",
        ],
        "alternative_categories": ["Social Media Management", "Social Publishing & Engagement"],
        "familiar_alternatives": ["Buffer", "Hootsuite", "Sprout Social"],
        "icon_concept": "Three branching social-share dots",
        "research_objectives": [
            "Multi-network content adaptation preserving media ratios, alt-text accessibility, and threading",
            "Federated open-social protocol interoperability (ActivityPub/ATProto target compatibility)",
            "Spam and impersonation triage in high-volume community mention streams",
        ],
        "external_standards": ["w3c", "ietf", "openapi"],
    },
    "support": {
        "tagline": "Be there when it matters.",
        "extended_description": (
            "Hanzo Support is a unified customer support desk, live chat, and help-center workspace "
            "(HIP-1131). Combine fast human ticket resolution with Knowledge-grounded draft replies, "
            "SLA tracking, and full customer context from CRM and Billing."
        ),
        "customer_outcomes": [
            "Resolve customer tickets faster with unified email, chat, and account context",
            "Publish searchable help-center articles that stay synchronized with Hanzo Knowledge",
            "Assist agents with grounded suggested replies while keeping humans accountable for answers",
        ],
        "target_audiences": [
            "Customer support and success teams",
            "Technical support engineers",
            "Founders supporting early customers directly",
        ],
        "alternative_categories": ["Customer Support Desks", "Help Desk & Live Chat"],
        "familiar_alternatives": ["Zendesk", "Intercom", "Freshdesk"],
        "icon_concept": "Customer support headset",
        "research_objectives": [
            "Citation-verified support reply drafting with automatic escalation on low confidence",
            "Automated ticket-to-bug-report clustering linked directly into Hanzo Projects",
            "SLA-aware priority routing balancing issue severity, customer tier, and agent specialization",
        ],
        "external_standards": ["ietf", "openapi", "mcp"],
    },
    "booking": {
        "tagline": "Make connecting effortless.",
        "extended_description": (
            "Hanzo Booking powers self-serve appointment scheduling, round-robin routing, and "
            "service bookings synced directly with Hanzo Calendar and Payments. Share clean booking "
            "pages with custom buffers, intake questions, reminders, and optional deposits."
        ),
        "customer_outcomes": [
            "Let clients and candidates book time effortlessly with live timezone-aware availability",
            "Route bookings across team members using round-robin, load-balanced, or collective rules",
            "Reduce no-shows with automated reminders, reschedule links, and integrated deposits",
        ],
        "target_audiences": [
            "Consultants, coaches, and service businesses",
            "Sales, recruiting, and customer-success teams",
            "Clinics, studios, and local appointment providers",
        ],
        "alternative_categories": ["Appointment Scheduling", "Booking & Availability Pages"],
        "familiar_alternatives": ["Calendly", "Acuity Scheduling", "Booksy"],
        "icon_concept": "Appointment ticket with clock",
        "research_objectives": [
            "Conflict-free distributed slot locking across multiple CalDAV backends under concurrent booking",
            "Multi-party availability intersection with travel-time, buffer, and focus-time constraints",
            "Accessible, instant-load booking pages with integrated payment hold and refund policies",
        ],
        "external_standards": ["ietf", "openapi", "w3c"],
    },
    "sales": {
        "tagline": "Turn possibilities into progress.",
        "extended_description": (
            "Hanzo Sales is a focused revenue execution workspace for prospecting, thoughtful "
            "outreach sequences, call preparation, and deal-room collaboration. Connected directly to "
            "Hanzo CRM and Mail, it helps teams prioritize real buyer intent over high-volume spam."
        ),
        "customer_outcomes": [
            "Prepare for prospect conversations with verified company, product, and account briefs",
            "Run disciplined, personalized outreach cadences with clear opt-out and deliverability guards",
            "Coordinate mutual action plans and deal stages smoothly through close",
        ],
        "target_audiences": [
            "Account executives and sales development reps",
            "Founder-led B2B sales teams",
            "Revenue operations and enablement leads",
        ],
        "alternative_categories": ["Sales Engagement Platforms", "Revenue Execution Tools"],
        "familiar_alternatives": ["Outreach", "Salesloft", "Apollo"],
        "icon_concept": "Ascending arrow through deal stages",
        "research_objectives": [
            "Verifiable account research briefs with source citations and anti-hallucination checks",
            "Deliverability-preserving outreach pacing and automated reply-intent classification",
            "Structured deal-health diagnostics derived from mutual action plan milestones",
        ],
        "external_standards": ["ietf", "openapi", "mcp"],
    },

    # =========================================================================
    # Suite 09: Business Operations ("Great minds. Working together.")
    # =========================================================================
    "team": {
        "tagline": "Great minds. Working together.",
        "extended_description": (
            "Hanzo Team is a real-time team messaging, channels, threads, and voice/video huddles "
            "workspace (HIP-1048). Bring people and permissioned AI teammates together in structured "
            "channels connected natively to Projects, Git, Monitor, and Knowledge."
        ),
        "customer_outcomes": [
            "Communicate cleanly across topic channels, threads, direct messages, and quick huddles",
            "Keep workspace history searchable, exportable, and governed by organization IAM policies",
            "Collaborate alongside scoped Hanzo Bots without losing signal to channel noise",
        ],
        "target_audiences": [
            "Remote and hybrid companies",
            "Engineering, design, and operations teams",
            "Open-source and research communities",
        ],
        "alternative_categories": ["Team Chat & Messaging", "Workplace Collaboration Hubs"],
        "familiar_alternatives": ["Slack", "Discord", "Microsoft Teams"],
        "icon_concept": "Two overlapping people",
        "research_objectives": [
            "Low-latency federated/multi-tenant messaging with end-to-end encrypted channel options",
            "WebRTC SFU media routing for crisp voice/video huddles with live local transcription",
            "Thread summarization and decision extraction that links directly into Knowledge and Tasks",
        ],
        "external_standards": ["w3c", "ietf", "openapi", "mcp"],
    },
    "projects": {
        "tagline": "Bring ambitious ideas to life.",
        "extended_description": (
            "Hanzo Projects is a fast, structured issue tracker, roadmap planner, and sprint board "
            "designed for high-velocity teams. Connect milestones, issues, dependencies, and pull "
            "requests directly with Hanzo Git, Dev, and Cloud Tracker."
        ),
        "customer_outcomes": [
            "Plan roadmaps, cycles, and Kanban boards with keyboard-first speed and clarity",
            "Link issues automatically to Git branches, pull requests, and deployment receipts",
            "Track project velocity and blockers honestly without heavy administrative overhead",
        ],
        "target_audiences": [
            "Software engineering and product teams",
            "Program and delivery managers",
            "Cross-functional launch teams",
        ],
        "alternative_categories": ["Project Management", "Issue & Roadmap Trackers"],
        "familiar_alternatives": ["Linear", "Jira", "Asana", "Monday.com"],
        "icon_concept": "Kanban board with three columns",
        "research_objectives": [
            "Local-first sync engine enabling instant offline filtering across tens of thousands of issues",
            "Dependency-graph critical-path analysis and cycle-scope creep detection",
            "Bidirectional sync between human issue boards and autonomous Hanzo Dev execution receipts",
        ],
        "external_standards": ["openapi", "mcp", "w3c"],
    },
    "hr": {
        "tagline": "Put people first.",
        "extended_description": (
            "Hanzo HR is a modern people-operations platform covering employee directories, org "
            "charts, onboarding checklists, time off, and IAM-linked provisioning. Keep employee "
            "records secure, structured, and synchronized with equipment, access, and payroll workflows."
        ),
        "customer_outcomes": [
            "Maintain accurate org charts, employee profiles, documents, and time-off balances",
            "Automate onboarding and offboarding access provisioning cleanly through Hanzo IAM",
            "Protect sensitive employee PII with role-based permissions and full audit logs",
        ],
        "target_audiences": [
            "People operations and HR teams",
            "Founders and COOs scaling distributed teams",
            "Managers coordinating onboarding and leave",
        ],
        "alternative_categories": ["HRIS Platforms", "People Operations Software"],
        "familiar_alternatives": ["BambooHR", "Rippling", "HiBob"],
        "icon_concept": "Person inside an organizational tree",
        "research_objectives": [
            "Attribute-based lifecycle provisioning linking HR state transitions directly to IAM/KMS",
            "Field-level encrypted PII storage with jurisdiction-aware data residency controls",
            "Configurable multi-country leave, policy, and document-retention rule engines",
        ],
        "external_standards": ["ietf", "openapi", "openssf"],
    },
    "recruit": {
        "tagline": "Find your next great teammate.",
        "extended_description": (
            "Hanzo Recruit is a structured applicant tracking and hiring collaboration workspace. "
            "Manage job requisitions, interview scorecards, candidate pipelines, and calendar "
            "scheduling while keeping evaluation criteria fair, transparent, and candidate-respectful."
        ),
        "customer_outcomes": [
            "Run structured, rubric-driven hiring pipelines from job post through offer acceptance",
            "Coordinate interviewer schedules and collect independent scorecards before debriefs",
            "Deliver timely, respectful candidate communication with clear audit trails",
        ],
        "target_audiences": [
            "Recruiters and talent acquisition teams",
            "Hiring managers and engineering leads",
            "Startups building structured hiring practices",
        ],
        "alternative_categories": ["Applicant Tracking Systems (ATS)", "Hiring & Recruiting Platforms"],
        "familiar_alternatives": ["Greenhouse", "Lever", "Ashby"],
        "icon_concept": "Person inside a search lens",
        "research_objectives": [
            "Structured rubric evaluation design minimizing inter-interviewer bias and anchoring effects",
            "Privacy-compliant candidate data retention, anonymization, and right-to-erasure workflows",
            "Multi-interviewer panel scheduling optimization integrated with Hanzo Calendar",
        ],
        "external_standards": ["openapi", "ietf", "w3c"],
    },
    "legal": {
        "tagline": "Clarity in every agreement.",
        "extended_description": (
            "Hanzo Legal is a contract lifecycle, matter management, and clause-playbook workspace "
            "(HIP-1135). Draft from approved templates, compare redlines accurately, track renewal "
            "obligations, and route agreements cleanly to Hanzo Sign with full privilege isolation."
        ),
        "customer_outcomes": [
            "Centralize contracts, templates, clause playbooks, and renewal deadlines in one vault",
            "Review redlines faster with structured deviation highlights grounded in your playbook",
            "Maintain strict privilege boundaries, version trails, and approval records for every deal",
        ],
        "target_audiences": [
            "In-house legal counsel and legal operations teams",
            "Founders and procurement teams reviewing commercial agreements",
            "Law firms collaborating with clients on structured matters",
        ],
        "alternative_categories": ["Contract Lifecycle Management (CLM)", "Legal AI Workspaces"],
        "familiar_alternatives": ["Ironclad", "Harvey", "Spellbook"],
        "icon_concept": "Balanced scales",
        "research_objectives": [
            "Clause-level semantic diffing and obligation extraction with mandatory verbatim citation links",
            "Tenant-isolated zero-training-retention vaults suitable for attorney-client privileged work",
            "Structured redline round-tripping preserving DOCX tracked changes and numbering hierarchies",
        ],
        "external_standards": ["openapi", "openssf", "w3c"],
    },
    "sign": {
        "tagline": "Make it official.",
        "extended_description": (
            "Hanzo Sign provides legally auditable electronic signatures, template envelopes, and "
            "cryptographic completion certificates (HIP-1125). Send agreements, verify signer "
            "identities, and archive tamper-evident signed PDFs with zero per-seat friction."
        ),
        "customer_outcomes": [
            "Prepare, send, and counter-sign documents with guided fields and signing order",
            "Produce tamper-evident audit certificates recording signer timestamps and hashes",
            "Embed signing flows into onboarding, HR, Legal, and Fundraise workflows via API",
        ],
        "target_audiences": [
            "Sales, legal, HR, and finance teams",
            "Founders closing customer and investor agreements",
            "Developers embedding e-signature workflows",
        ],
        "alternative_categories": ["Electronic Signature Platforms", "Document Execution"],
        "familiar_alternatives": ["DocuSign", "Adobe Sign", "Dropbox Sign"],
        "icon_concept": "Handwritten signature stroke",
        "research_objectives": [
            "Post-quantum hybrid PDF/PAdES cryptographic sealing and verifiable timestamp authorities",
            "Zero-knowledge signer identity verification with optional passkey/WebAuthn attestation",
            "Isolated tenant-safe document storage and deterministic completion-certificate rendering",
        ],
        "external_standards": ["w3c", "ietf", "openssf", "openapi"],
    },
    "company": {
        "tagline": "Build something that lasts.",
        "extended_description": (
            "Hanzo Company guides founders through entity formation, corporate governance records, "
            "registered-agent workflows, compliance filings, and board resolutions (HIP-1312). Keep "
            "corporate books organized from day one alongside CapTable, Sign, and Accounting."
        ),
        "customer_outcomes": [
            "Organize formation filings, bylaws, EINs, and board consents in one authoritative corporate book",
            "Track annual state filings, franchise taxes, and governance deadlines proactively",
            "Connect corporate records cleanly to CapTable, Banking/Treasury, and Legal workflows",
        ],
        "target_audiences": [
            "Startup founders incorporating new ventures",
            "Operations leads managing multi-entity structures",
            "Corporate secretaries maintaining governance records",
        ],
        "alternative_categories": ["Company Formation Platforms", "Corporate Governance Software"],
        "familiar_alternatives": ["Stripe Atlas", "Clerky", "Doola"],
        "icon_concept": "Building with a foundation line",
        "research_objectives": [
            "Declarative jurisdiction-aware corporate governance and filing-deadline state machines",
            "Tamper-evident corporate minute-book and resolution provenance ledger",
            "Structured data interchange across formation, cap table, and tax-filing schemas",
        ],
        "external_standards": ["openapi", "openssf"],
    },
    "captable": {
        "tagline": "Know what you own.",
        "extended_description": (
            "Hanzo CapTable is an equity ledger and ownership modeling platform (HIP-1111) for "
            "shares, SAFEs, convertible notes, option pools, vesting schedules, and 409A records. "
            "Give founders, employees, and investors clear, auditable equity visibility."
        ),
        "customer_outcomes": [
            "Maintain a single reconciled ledger of shares, SAFEs, options, and vesting milestones",
            "Model dilution, priced rounds, and waterfall scenarios transparently before signing terms",
            "Provide employees and stakeholders clean, self-serve equity statements",
        ],
        "target_audiences": [
            "Startup founders and CFOs",
            "Corporate legal teams managing equity grants",
            "Investors and employees tracking ownership",
        ],
        "alternative_categories": ["Cap Table Management", "Equity Ledger Software"],
        "familiar_alternatives": ["Carta", "Pulley", "Ledgy"],
        "icon_concept": "Segmented ownership ring",
        "research_objectives": [
            "Open Cap Table Format (OCF)-aligned deterministic dilution and liquidation waterfall engine",
            "Double-entry cryptographic share-certificate ledger preventing rounding and issuance drift",
            "Automated vesting-schedule and exercise-window audit verification",
        ],
        "external_standards": ["openapi", "openssf"],
    },
    "fundraise": {
        "tagline": "Turn ambition into opportunity.",
        "extended_description": (
            "Hanzo Fundraise unifies secure investor datarooms, pitch deck analytics, investor CRM "
            "pipelines, and recurring stakeholder updates. Present your company clearly with granular "
            "document permissions, watermarking, and seamless CapTable and Sign handoffs."
        ),
        "customer_outcomes": [
            "Share permissioned, watermarked datarooms and decks with clear engagement visibility",
            "Track investor conversations, diligence requests, and commitments in one structured pipeline",
            "Publish crisp monthly or quarterly investor updates grounded in live financial metrics",
        ],
        "target_audiences": [
            "Startup founders raising seed through growth rounds",
            "Investor relations and corporate development teams",
            "Venture studios supporting portfolio raises",
        ],
        "alternative_categories": ["Fundraising & Investor Relations", "Secure Datarooms"],
        "familiar_alternatives": ["Visible", "Foundersuite", "DocSend"],
        "icon_concept": "Seedling growing through a capital ring",
        "research_objectives": [
            "Per-viewer dynamic PDF watermarking and revocable capability links for sensitive datarooms",
            "Verifiable live KPI snapshots binding investor updates directly to audited ledger periods",
            "Structured diligence Q&A indexing linking dataroom artifacts to canonical answers",
        ],
        "external_standards": ["w3c", "openapi", "openssf"],
    },

    # =========================================================================
    # Suite 10: Finance and Analytics ("Clarity changes everything.")
    # =========================================================================
    "accounting": {
        "tagline": "Everything adds up.",
        "extended_description": (
            "Hanzo Accounting is a double-entry bookkeeping and general-ledger workspace (HIP-1001) "
            "engineered for auditable financial truth. Reconcile bank feeds, invoices, expenses, and "
            "multi-currency journals with immutable audit trails and clean financial statements."
        ),
        "customer_outcomes": [
            "Close books faster with automated bank reconciliation and strict double-entry invariants",
            "Generate accurate balance sheets, P&Ls, and cash-flow statements on demand",
            "Preserve immutable, auditable journal histories ready for CPAs and external audits",
        ],
        "target_audiences": [
            "Founders, controllers, and finance teams",
            "Bookkeepers and CPA firms",
            "Multi-entity businesses needing clean ledgers",
        ],
        "alternative_categories": ["Accounting Software", "Double-Entry General Ledgers"],
        "familiar_alternatives": ["QuickBooks", "Xero", "FreshBooks"],
        "icon_concept": "Ledger book with debit and credit columns",
        "research_objectives": [
            "Exact fixed-point decimal double-entry ledger engine with cryptographically chained period closes",
            "Deterministic multi-currency FX revaluation and realized/unrealized gain-loss accounting",
            "Auditable rule-and-model assisted transaction coding with mandatory human review thresholds",
        ],
        "external_standards": ["openapi", "openssf"],
    },
    "finance": {
        "tagline": "See the bigger picture.",
        "extended_description": (
            "Hanzo Finance is a strategic FP&A, scenario modeling, and cash-runway planning workspace. "
            "Connect actuals directly from Hanzo Accounting, Billing, and HR to model headcount, "
            "burn, revenue drivers, and board-ready forecasts without fragile spreadsheet links."
        ),
        "customer_outcomes": [
            "Build live driver-based financial plans synced directly to actual ledger performance",
            "Compare hiring, pricing, and growth scenarios side by side with clear runway impact",
            "Share board-ready variance analyses and KPI dashboards with leadership",
        ],
        "target_audiences": [
            "CFOs, FP&A leads, and finance directors",
            "Founders managing runway and capital allocation",
            "Department heads owning operating budgets",
        ],
        "alternative_categories": ["FP&A Software", "Strategic Financial Planning"],
        "familiar_alternatives": ["Runway", "Pigment", "Anaplan"],
        "icon_concept": "Line chart with projected dotted path",
        "research_objectives": [
            "Multi-dimensional time-series financial modeling engine with automatic actuals-vs-plan reconciliation",
            "Probabilistic sensitivity and Monte Carlo runway forecasting over correlated revenue drivers",
            "Versioned scenario branching allowing collaborative budget reviews with exact formula diffs",
        ],
        "external_standards": ["openapi", "w3c"],
    },
    "billing": {
        "tagline": "Get paid. Simply.",
        "extended_description": (
            "Hanzo Billing powers subscriptions, metered usage rating, tiered pricing, invoices, "
            "credits, and dunning (HIP-1462). Built to meter API calls, tokens, seats, and hybrid "
            "plans accurately in real time with clean handoffs to Payments and Accounting."
        ),
        "customer_outcomes": [
            "Launch flat-rate, seat-based, credit-grant, and real-time usage-metered plans cleanly",
            "Generate accurate invoices, prorations, and credit notes without custom billing glue",
            "Recover failed renewals gracefully while keeping revenue recognition reconciled",
        ],
        "target_audiences": [
            "SaaS and AI companies with hybrid or usage-based pricing",
            "Finance and billing operations teams",
            "Developers integrating metered entitlements",
        ],
        "alternative_categories": ["Subscription & Usage Billing", "Revenue Metering"],
        "familiar_alternatives": ["Stripe Billing", "Chargebee", "Recurly"],
        "icon_concept": "Invoice receipt with recurring arrow",
        "research_objectives": [
            "High-throughput idempotent usage-event ingestion and deterministic real-time rating",
            "Exact proration, mid-cycle plan changes, and credit-burn ordering without penny drift",
            "Automated ASC 606 / IFRS 15 deferred-revenue schedule generation directly into the ledger",
        ],
        "external_standards": ["openapi", "cncf", "openssf"],
    },
    "payments": {
        "tagline": "Value moves with you.",
        "extended_description": (
            "Hanzo Payments is a unified payment processing, payouts, and x402 machine-settlement "
            "plane (HIP-0018). Accept cards, bank transfers, local payment rails, and programmable "
            "micro-payments with transparent routing, fraud checks, and double-entry reconciliation."
        ),
        "customer_outcomes": [
            "Accept global customer payments and issue vendor or creator payouts from one unified API",
            "Support both human checkouts and HTTP x402 programmatic agent micro-settlements",
            "Reconcile settlements, fees, disputes, and refunds automatically in Hanzo Accounting",
        ],
        "target_audiences": [
            "Merchants, marketplaces, and SaaS platforms",
            "Developers building AI agent payment flows",
            "Finance teams unifying multi-rail settlement",
        ],
        "alternative_categories": ["Payment Processing", "Global Checkout & Payouts"],
        "familiar_alternatives": ["Stripe Payments", "Adyen", "PayPal"],
        "icon_concept": "Payment card with transfer arrow",
        "research_objectives": [
            "Multi-processor smart routing and idempotent state machines for fault-tolerant settlement",
            "HTTP 402 (x402) cryptographic machine-to-machine payment verification with low latency",
            "Real-time anomaly and fraud risk scoring with explainable decline codes",
        ],
        "external_standards": ["openapi", "ietf", "openssf"],
    },
    "treasury": {
        "tagline": "Stay in command of your capital.",
        "extended_description": (
            "Hanzo Treasury provides real-time cash visibility, liquidity management, multi-account "
            "sweeps, and approval-gated payment operations (HIP-1221). Monitor balances across banks "
            "and sovereign settlement rails with role-based dual controls and audit certainty."
        ),
        "customer_outcomes": [
            "View consolidated real-time cash positions across banks, currencies, and entities",
            "Enforce multi-party approval thresholds and payment policies before funds move",
            "Automate cash-flow tagging and reconciliation back into Hanzo Accounting",
        ],
        "target_audiences": [
            "CFOs, treasurers, and finance controllers",
            "Multi-entity enterprises and marketplaces",
            "Startups managing multi-bank liquidity and runway",
        ],
        "alternative_categories": ["Treasury Management Systems", "Payment Operations"],
        "familiar_alternatives": ["Modern Treasury", "Kyriba", "Trovata"],
        "icon_concept": "Circular vault door",
        "research_objectives": [
            "ISO 20022 and multi-rail bank-statement normalization into real-time liquidity ledgers",
            "Threshold cryptographic dual-control authorization for high-value treasury transfers",
            "Short-term liquidity forecasting and counterparty concentration risk monitoring",
        ],
        "external_standards": ["openapi", "openssf", "ietf"],
    },
    "insights": {
        "tagline": "See what others miss.",
        "extended_description": (
            "Hanzo Insights is a privacy-first product analytics, funnels, cohorts, and controlled "
            "experimentation workspace (HIP-1405). Understand user journeys, feature adoption, and "
            "retention from first-party telemetry without selling data to ad ecosystems."
        ),
        "customer_outcomes": [
            "Measure funnels, retention cohorts, and feature impact with fast first-party queries",
            "Run statistically rigorous A/B tests and feature-flag rollouts with guardrail metrics",
            "Combine product behavior with billing outcomes while honoring user privacy preferences",
        ],
        "target_audiences": [
            "Product managers and growth teams",
            "Engineers instrumenting and validating product releases",
            "Data analysts supporting product strategy",
        ],
        "alternative_categories": ["Product Analytics", "Experimentation & Funnel Intelligence"],
        "familiar_alternatives": ["PostHog", "Mixpanel", "Amplitude", "Google Analytics"],
        "icon_concept": "Bar chart with highlighted insight point",
        "research_objectives": [
            "Sequential hypothesis testing (mSPRT/always-valid p-values) preventing peeking bias in experiments",
            "Privacy-preserving first-party event aggregation with cookieless session modeling",
            "Sub-second interactive funnel and retention queries over columnar ClickHouse and Apache Arrow engines",
        ],
        "external_standards": ["openapi", "cncf", "w3c"],
    },
    "erp": {
        "tagline": "Your entire business. In harmony.",
        "extended_description": (
            "Hanzo ERP coordinates purchasing, inventory, order-to-cash, procure-to-pay, and "
            "multi-entity operational planning on one shared data model. Connect Commerce, Supply, "
            "HR, and Accounting so operational changes reflect cleanly in financial reality."
        ),
        "customer_outcomes": [
            "Unify purchasing, inventory valuation, fulfillment, and financial close on one platform",
            "Eliminate error-prone CSV reconciliations across disconnected operational departments",
            "Customize operational workflows and approvals without multi-year legacy ERP lock-in",
        ],
        "target_audiences": [
            "COOs, controllers, and operations directors",
            "Growing product, distribution, and manufacturing companies",
            "Multi-entity businesses outgrowing disconnected spreadsheets",
        ],
        "alternative_categories": ["Enterprise Resource Planning (ERP)", "Business Operations Suites"],
        "familiar_alternatives": ["NetSuite", "SAP Business One", "Odoo"],
        "icon_concept": "Four interlocking operational modules",
        "research_objectives": [
            "Composable event-sourced ERP modules with strong ledger-to-inventory invariants",
            "FIFO/LIFO/weighted-average cost accounting reconciliation across multi-warehouse stock",
            "Declarative policy-as-code workflows for procure-to-pay and order-to-cash controls",
        ],
        "external_standards": ["openapi", "cncf", "openssf"],
    },
    "supply": {
        "tagline": "Keep everything moving.",
        "extended_description": (
            "Hanzo Supply manages vendor catalogs, purchase orders, bills of materials, shipment "
            "visibility, and replenishment planning. Give procurement and logistics teams real-time "
            "clarity from supplier quote to warehouse receipt."
        ),
        "customer_outcomes": [
            "Track purchase orders, vendor lead times, and inbound shipments in one operational view",
            "Catch inventory stockout risks and supplier delays early with clear reorder signals",
            "Automate three-way matching between purchase orders, receipts, and vendor invoices",
        ],
        "target_audiences": [
            "Supply chain and procurement managers",
            "Hardware, retail, and e-commerce operations teams",
            "Logistics coordinators managing global vendors",
        ],
        "alternative_categories": ["Supply Chain Management", "Procurement & Logistics Visibility"],
        "familiar_alternatives": ["SAP Ariba", "Coupa", "project44"],
        "icon_concept": "Package with directional route",
        "research_objectives": [
            "Probabilistic lead-time and safety-stock optimization under correlated supplier disruptions",
            "Automated multi-tier bill-of-materials risk tracing and provenance verification",
            "Standardized EDI/API carrier event normalization for end-to-end shipment ETA prediction",
        ],
        "external_standards": ["openapi", "ietf", "openssf"],
    },
    "data": {
        "tagline": "Make the complex clear.",
        "extended_description": (
            "Hanzo Data is a fast data preparation, transformation, and analytical pipeline workbench "
            "powered by columnar SQL, Apache DataFusion, Polars, and Apache Arrow. Ingest, clean, join, test, and "
            "publish trusted datasets without spinning up heavy legacy ETL clusters."
        ),
        "customer_outcomes": [
            "Clean, transform, and join multi-source datasets interactively with instant preview",
            "Enforce schema tests, data quality assertions, and lineage graphs on every pipeline run",
            "Query local Parquet/CSV files and cloud S3 data lakes seamlessly with one SQL engine",
        ],
        "target_audiences": [
            "Analytics engineers and data analysts",
            "Data scientists preparing clean modeling tables",
            "Operations teams automating reporting pipelines",
        ],
        "alternative_categories": ["Data Preparation & ETL", "Modern Analytical Workbenches"],
        "familiar_alternatives": ["Tableau Prep", "Alteryx", "dbt"],
        "icon_concept": "Three-column data transformation funnel",
        "research_objectives": [
            "Column-level lineage tracking and automated contract-drift detection across SQL/Arrow DAGs",
            "Out-of-core vectorized query execution over S3 Parquet/Iceberg lakes via DataFusion, Polars, and Apache Arrow",
            "Reproducible deterministic data snapshots with content-addressed dataset versioning",
        ],
        "external_standards": ["openapi", "oci", "cncf", "webassembly"],
    },

    # =========================================================================
    # Suite 11: Science and Engineering ("Discover what comes next.")
    # =========================================================================
    "research": {
        "tagline": "Follow your curiosity.",
        "extended_description": (
            "Hanzo Research is a citation-grounded literature synthesis and deep-research workspace "
            "(HIP-1334). Survey papers, map citation graphs, extract structured experimental claims, "
            "and organize reproducible research dossiers with verifiable source provenance."
        ),
        "customer_outcomes": [
            "Synthesize large bodies of scientific and technical literature with inline verbatim citations",
            "Track hypotheses, supporting evidence, contradictions, and open questions systematically",
            "Export clean bibliographies, evidence tables, and LaTeX-ready summaries",
        ],
        "target_audiences": [
            "Academic and industrial researchers",
            "R&D engineers conducting technical due diligence",
            "Policy, biotech, and market-intelligence analysts",
        ],
        "alternative_categories": ["AI Literature Research", "Evidence Synthesis Platforms"],
        "familiar_alternatives": ["Elicit", "ResearchRabbit", "Open Science Framework"],
        "icon_concept": "Microscope",
        "research_objectives": [
            "Claim-level verification and contradiction detection across multi-paper citation graphs",
            "Reproducible structured extraction of quantitative metrics, baselines, and sample sizes",
            "Open provenance manifests linking every synthesized conclusion to immutable source artifacts",
        ],
        "external_standards": ["openapi", "mcp", "w3c"],
    },
    "science": {
        "tagline": "Discover what comes next.",
        "extended_description": (
            "Hanzo Science is the autonomous scientific discovery and bounded evolutionary "
            "experimentation platform (HIP-1403). Formulate testable hypotheses, orchestrate "
            "sealed computational experiments, verify findings rigorously, and collaborate as Co-scientists."
        ),
        "customer_outcomes": [
            "Design, execute, and track bounded scientific discovery campaigns with reproducible logs",
            "Evaluate candidate hypotheses against sealed verification harnesses and objective metrics",
            "Collaborate openly with domain experts and Co-scientists on auditable research artifacts",
        ],
        "target_audiences": [
            "Scientific labs and computational R&D teams",
            "AI researchers running evolutionary discovery loops",
            "Co-scientists contributing domain hypotheses and verifiers",
        ],
        "alternative_categories": ["AI Co-Scientist Platforms", "Computational Experiment Orchestrators"],
        "familiar_alternatives": [
            "AI co-scientist platforms",
            "laboratory research software",
            "experiment orchestrators",
        ],
        "icon_concept": "Atomic orbital",
        "research_objectives": [
            "Bounded evolutionary candidate-population search with sealed out-of-distribution verifiers",
            "Automated experimental falsification, ablation planning, and statistical power calibration",
            "Cryptographically reproducible experiment capsules recording code, seeds, data, and hardware",
        ],
        "external_standards": ["oci", "onnx", "mcp", "openssf"],
    },
    "train": {
        "tagline": "Build better intelligence.",
        "extended_description": (
            "Hanzo Train is a unified model training, fine-tuning, and post-training control plane "
            "(HIP-1333). Curate datasets, launch LoRA, full-parameter, or RLVR runs across local or "
            "distributed GPU clusters, and promote verified checkpoints directly into Hanzo Models."
        ),
        "customer_outcomes": [
            "Launch reproducible SFT, LoRA, DPO, and RL training runs from declarative configs",
            "Monitor loss curves, gradient norms, throughput, and checkpoint evaluations in real time",
            "Maintain complete dataset lineage and model-card provenance for every trained weight",
        ],
        "target_audiences": [
            "Machine learning and post-training engineers",
            "AI labs developing domain-specific open models",
            "Organizations fine-tuning private models on proprietary data",
        ],
        "alternative_categories": ["LLM Fine-Tuning Platforms", "Distributed Model Training"],
        "familiar_alternatives": ["Axolotl", "NVIDIA NeMo", "Hugging Face training tools"],
        "icon_concept": "Neural network with ascending connection",
        "research_objectives": [
            "Fault-tolerant elastic distributed training with deterministic checkpoint resumption",
            "Verifiable reward (RLVR) and synthetic-data filtering loops preventing model collapse",
            "Low-bit (FP8/MXFP4/ternary) quantization-aware training recipes for Zen model families",
        ],
        "external_standards": ["onnx", "oci", "cncf", "openssf"],
    },
    "eval": {
        "tagline": "Know how good it really is.",
        "extended_description": (
            "Hanzo Eval is a sealed evaluation, regression testing, and benchmarking workbench "
            "(HIP-0129). Measure models, prompts, and agents against deterministic verifiers, "
            "rubrics, and held-out suites so shipping decisions rely on evidence rather than vibes."
        ),
        "customer_outcomes": [
            "Run repeatable benchmark and regression suites across models, prompts, and agent loops",
            "Compare accuracy, latency, cost, and safety trade-offs side by side with confidence intervals",
            "Gate deployments automatically when evaluation metrics regress below policy thresholds",
        ],
        "target_audiences": [
            "AI engineers and evaluation researchers",
            "Product teams shipping reliable LLM and agent features",
            "Safety and red-team auditors",
        ],
        "alternative_categories": ["LLM Evaluation Platforms", "AI Benchmarking & Regression Suites"],
        "familiar_alternatives": ["LangSmith", "Braintrust", "DeepEval", "Weights & Biases evaluations"],
        "icon_concept": "Graded checklist",
        "research_objectives": [
            "Contamination-resistant sealed evaluation harnesses with cryptographic benchmark integrity",
            "Calibrated uncertainty intervals and paired statistical significance testing for small-N evals",
            "Multi-turn agentic trajectory grading combining deterministic unit tests and calibrated rubrics",
        ],
        "external_standards": ["openapi", "onnx", "cncf", "mcp"],
    },
    "3d": {
        "tagline": "Give imagination another dimension.",
        "extended_description": (
            "Hanzo 3D is a cross-platform 3D modeling, sculpting, shading, animation, and physically "
            "based rendering studio (HIP-1466). Built around OpenUSD and glTF interchange targets, "
            "it brings real-time viewport iteration and scalable GPU path tracing to creators."
        ),
        "customer_outcomes": [
            "Model, sculpt, shade, rig, and render 3D scenes with responsive GPU viewports",
            "Interchange assets cleanly via standard glTF and OpenUSD scene descriptions",
            "Offload heavy path-traced animation renders to Hanzo Compute GPU pools on demand",
        ],
        "target_audiences": [
            "3D artists, look-dev specialists, and animators",
            "Product visualization and industrial design studios",
            "Spatial web and game asset creators",
        ],
        "alternative_categories": ["3D Modeling & Rendering Software", "Digital Content Creation (DCC)"],
        "familiar_alternatives": ["Blender", "Cinema 4D", "Maya"],
        "icon_concept": "Shaded isometric cube",
        "research_objectives": [
            "Unified WebGPU and native Vulkan/Metal real-time path tracing with neural denoising",
            "Non-destructive procedural geometry-node graphs compiling to deterministic mesh pipelines",
            "OpenUSD and glTF 2.0 material-graph interoperability across 3D, CAD, and Games",
        ],
        "external_standards": ["w3c", "webassembly", "oci"],
    },
    "cad": {
        "tagline": "Engineer what's next.",
        "extended_description": (
            "Hanzo CAD is a parametric solid-modeling, assembly, and engineering drafting environment "
            "(HIP-1467). Define dimension-driven mechanical parts, inspect tolerances and clearances, "
            "and export clean STEP, IGES, DXF, and manufacturing-ready fabrication files."
        ),
        "customer_outcomes": [
            "Author parametric sketches, solid assemblies, and dimensioned engineering drawings",
            "Version mechanical designs cleanly in Git with visual geometry diffs and BOM tables",
            "Export standards-compliant STEP, STL, and DXF files ready for CNC and 3D printing",
        ],
        "target_audiences": [
            "Mechanical, robotics, and hardware engineers",
            "Industrial designers and rapid prototypers",
            "Hardware startups managing versioned assemblies",
        ],
        "alternative_categories": ["Parametric CAD Software", "Mechanical Engineering Design"],
        "familiar_alternatives": ["AutoCAD", "Fusion", "SolidWorks", "FreeCAD"],
        "icon_concept": "Drafting compass and geometric angle",
        "research_objectives": [
            "Exact boundary-representation (B-Rep) geometric kernel with robust topological naming",
            "Deterministic 2D/3D constraint solver running interactively in WebAssembly and native builds",
            "Automated manufacturability (DFM), tolerance-stackup, and interference verification",
        ],
        "external_standards": ["webassembly", "w3c", "openapi"],
    },
    "games": {
        "tagline": "Create worlds worth exploring.",
        "extended_description": (
            "Hanzo Games is a real-time interactive engine and world-building studio (HIP-1468) "
            "combining scene authoring, physics, shaders, audio, scripting, and multi-target export. "
            "Build 2D, 3D, and multiplayer worlds that ship cleanly across desktop, web, and mobile."
        ),
        "customer_outcomes": [
            "Build interactive 2D and 3D worlds with hot-reloading scripts, physics, and shaders",
            "Profile frame timings, memory, and networking deterministically across target devices",
            "Export clean builds for native desktops, mobile devices, and WebGPU/WebAssembly browsers",
        ],
        "target_audiences": [
            "Independent and studio game developers",
            "Interactive simulation and spatial-experience creators",
            "Technical artists and gameplay programmers",
        ],
        "alternative_categories": ["Game Engines", "Interactive World-Building Studios"],
        "familiar_alternatives": ["Unity", "Godot", "Unreal Engine"],
        "icon_concept": "Game controller",
        "research_objectives": [
            "Data-oriented ECS runtime with deterministic rollback networking for multiplayer games",
            "Unified WebGPU/Vulkan/Metal render graph supporting single-source shader authoring",
            "Bounded runtime AI NPC behavior graphs with predictable frame-budget execution",
        ],
        "external_standards": ["w3c", "webassembly", "oci"],
    },
    "simulate": {
        "tagline": "Explore the possible.",
        "extended_description": (
            "Hanzo Simulate is a multi-domain numerical, physical, and discrete-event simulation "
            "environment (HIP-1469). Model dynamical systems, thermal/structural mechanics, queues, "
            "and digital twins with reproducible solvers, parameter sweeps, and uncertainty bounds."
        ),
        "customer_outcomes": [
            "Model dynamical, physical, and agent-based systems visually or in declarative equations",
            "Run large-scale Monte Carlo and parameter sweeps seamlessly on Hanzo Compute fleets",
            "Validate digital twins against live telemetry with transparent error and convergence metrics",
        ],
        "target_audiences": [
            "Systems, controls, and aerospace/robotics engineers",
            "Operations researchers and industrial analysts",
            "Computational scientists modeling physical systems",
        ],
        "alternative_categories": ["Engineering Simulation Software", "Digital Twin & Modeling Suites"],
        "familiar_alternatives": ["MATLAB Simulink", "AnyLogic", "Ansys"],
        "icon_concept": "Pendulum with trajectory curve",
        "research_objectives": [
            "Differentiable hybrid ODE/PDE and rigid-body solvers enabling gradient-assisted design optimization",
            "Verifiable numerical error bounds, adaptive step-size control, and FMI co-simulation targets",
            "Hardware-accelerated surrogate modeling calibrated against high-fidelity reference solvers",
        ],
        "external_standards": ["onnx", "oci", "webassembly"],
    },
    "maps": {
        "tagline": "Discover a world of possibilities.",
        "extended_description": (
            "Hanzo Maps is a geospatial visualization, vector-tile, and spatial-analysis workbench "
            "(HIP-1470). Layer open geographic datasets, satellite imagery, trajectories, and custom "
            "GeoJSON/GeoParquet analytics on fast GPU-rendered 2D maps and 3D globes."
        ),
        "customer_outcomes": [
            "Explore and style multi-layer vector tiles, rasters, and spatial datasets smoothly at scale",
            "Run spatial joins, routing, isochrones, and terrain analyses with reproducible queries",
            "Embed interactive, privacy-respecting maps into applications without opaque API lock-in",
        ],
        "target_audiences": [
            "GIS analysts and urban/environmental planners",
            "Logistics, mobility, and infrastructure teams",
            "Developers embedding custom interactive maps",
        ],
        "alternative_categories": ["GIS & Geospatial Platforms", "Mapping & Spatial Analytics"],
        "familiar_alternatives": ["ArcGIS", "QGIS", "Mapbox", "Google Earth"],
        "icon_concept": "Folded map with location marker",
        "research_objectives": [
            "GPU-accelerated streaming vector tiles and Cloud-Optimized GeoTIFF/GeoParquet rendering",
            "High-precision geodesic spatial indexing (H3/S2 targets) and multimodal routing graphs",
            "Privacy-preserving location aggregation and open-data cartographic styling specifications",
        ],
        "external_standards": ["w3c", "openapi", "webassembly"],
    },
}
