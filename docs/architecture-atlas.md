# Hanzo — Open Intelligence: architecture atlas

Non-normative reading guide and audit snapshot, 2026-12-06. Source: [369-HIP consolidation candidate](https://factory.hanzo.ai/hanzoai/hips/pull/95), commit `9987dc3fe3ed7f932c59309484a97e1e55ad3131`, and its generated `hip-reconciliation.json` and `app-catalog.json`. Main at review time indexed 374; this candidate indexes 369 unique IDs. The source branch is unmerged. The atlas introduces no HIP, runtime, repository or public API. Counts reflect the source declarations, not independently reproduced production evidence.

## First principles

Hanzo creates commercial value; Zoo advances nonprofit open intelligence; Lux provides cryptographic, consensus and authorized financial settlement infrastructure. One normative owner per protocol. Compose by reference. Separate corporate revenues, nonprofit assets, token economics and legal authority. Lux's financial infrastructure role is not a claim of licensed banking status.

A person or organization owns a workspace. Hanzo OS presents apps and agents over the same identity, data and capability boundaries. Factory builds, tests and ships that system. Science verifies improvements; Cyber tests only authorized targets; Commerce meters and accounts for commercial value. The open network admits voluntary compute and contributions without exposing private work. Author royalties reward eligible, attributable usage under explicit funded programs, not every dependency automatically. Proof, attribution, authority and settlement remain separate.

### Composition (target architecture, not deployment evidence)

```text
People / organizations
  Hanzo OS: PersonalOS | BusinessOS
    App / Bot / Team / 97 historical catalog entries
      Factory / Dev / Science / Cyber / Commerce / Capital
        Enso (routes) | Kai (decides) | Zen (generates)
        Gen (agent loop) | Tools / Skills / MCP (interop)
        Flow (graph) | Tasks (durable run) | Auto (trigger)
          hanzod (native supervisor)
            Cloud (native Go, embedded Base) | Engine (inference)
            microVM isolation (untrusted effects)
          Records / files / graph / memory / events / evidence
          ZAP / Mesh / optional authorized network participation
            Zoo research policies | Lux proof and settlement primitives
```

Identity, authorization, tenant separation, KMS, placement and audit apply across layers; no inferred remote fallback. First-party native release profiles must not require Node.js/Next.js/Python backend servers or standalone Base. Optional research tooling, frontend assets and confined user workloads are allowed. Native backend target is elaborated in [HIPs #96](https://factory.hanzo.ai/hanzoai/hips/pull/96), not yet integrated into this pinned snapshot. Use canonical registered `/v1/<svc>` operations and stable ZAP identities; Git/OAuth/MCP and other explicit protocol boundaries retain compatible adapters.

### Factory flywheel

Goal or hypothesis → authorized work unit → confined execution → artifact → independent test/replication → immutable evidence → approval and versioned release → attributed usage/accrual → authorized settlement (when funded and eligible). Errors and negative results feed the next candidate. No autonomous bypass of review or treasury authority. HIP-1472 is the consolidated Factory owner; HIP-1328 and the competing HIP-1478 draft should not survive as independent normative Factory definitions. Preserve old Git remotes until tested migration. `factory.hanzo.ai` is the intended surface, not verified live here.

### Release truth

| Runtime | Shipped | Partial | None | Unassessed |
|---|---:|---:|---:|---:|
| go | 148 | 52 | 4 | 165 |
| cpp | 1 | 2 | 0 | 366 |
| rust | 10 | 31 | 1 | 327 |

236 Final, 116 Draft, 17 Living. Runtime fields are declarations; deployment, artifact, actual conformance and legal evidence are separate. Never infer production readiness from a Final HIP, source file or passing smoke test. A blank runtime is unassessed, not absent. Every HIP still has applicability-aware review outstanding in the generated reconciliation manifest.

## Complete inventory — every HIP exactly once

Primary layer uses the first generated architecture assignment. Some HIPs have multiple assignments, so these counts intentionally differ from the manifest's multi-label totals. 272 assignments in the source use category inference rather than explicit domain mapping or master anchors: grouping is a reading aid, not normative ownership. Titles are full manifest titles. Runtime shorthand: S shipped, P partial, N none, — unassessed. Dependencies are declared edges, not verified build dependencies.

### Ecosystem foundations (60)

The common language, governance and economic architecture. HIP-0000 is the map, not a replacement for owning specifications.

| HIP | Full title | Status | Go / C++ / Rust | Declared dependencies |
|---|---|---|---|---|
| [HIP-0000](../HIPs/hip-0000-hanzo-ai-architecture-framework.md) | Hanzo AI Architecture & Framework | Living | — / — / — | — |
| [HIP-0002](../HIPs/hip-0002-hamiltonian-large-language-models-hllms-specification.md) | Hamiltonian Large Language Models (HLLMs) Specification | Final | — / — / — | HIP-0001 |
| [HIP-0003](../HIPs/hip-0003-jin-multimodal-ai-architecture.md) | Jin — Predictive Latent State and Bounded One-Step Dynamics | Draft | — / — / — | HIP-0039 |
| [HIP-0006](../HIPs/hip-0006-per-user-fine-tuning-architecture-for-personalized-ai.md) | Per-User Fine-Tuning Architecture for Personalized AI | Final | — / — / — | HIP-0001 |
| [HIP-0007](../HIPs/hip-0007-active-inference-integration-for-hamiltonian-llms.md) | Active Inference — Local Beliefs, World Models and Planning | Final | — / — / P | HIP-0019, HIP-0043, HIP-0111, HIP-0135, HIP-0510, HIP-0522, HIP-0526, HIP-1332, HIP-1333, HIP-1334 |
| [HIP-0008](../HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md) | HMM (Hanzo Market Maker) - Native DEX for AI Compute Resources | Final | — / — / — | HIP-0000, HIP-0001 |
| [HIP-0019](../HIPs/hip-0019-tensor-operations-standard.md) | Tensor Operations Standard | Final | — / P / P | HIP-0003 |
| [HIP-0020](../HIPs/hip-0020-blockchain-node-standard.md) | Blockchain Node Standard | Final | — / — / P | HIP-0000, HIP-0001, HIP-0008, HIP-0019 |
| [HIP-0025](../HIPs/hip-0025-bot-agent-wallet-rpc-billing-protocol.md) | Bot Agent Wallet & RPC Billing Protocol | Final | — / — / — | HIP-0001, HIP-0018, HIP-0024, HIP-0101 |
| [HIP-0095](../HIPs/hip-0095-qos-challenge-system.md) | QoS Challenge System | Draft | — / — / — | HIP-0020 |
| [HIP-0113](../HIPs/hip-0113-cognitive-sidecar-and-hanzo-engine-provider-runtime.md) | Cognitive Sidecar & Hanzo Engine Provider Runtime for Thinking Chains | Final | — / — / P | HIP-0020, HIP-0024, HIP-0043, HIP-0114 |
| [HIP-0114](../HIPs/hip-0114-zap-inter-vm-cognitive-transport.md) | ZAP — Inter-VM Cognitive Transport for Thinking Chains | Draft | P / — / P | HIP-0113 |
| [HIP-0120](../HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md) | ZAP-Native Transport & gRPC Elimination | Final | S / P / S | HIP-0106, HIP-0114 |
| [HIP-0127](../HIPs/hip-0127-v8-architecture-distribution-language-seam.md) | V8 · Open Edition — Architecture, Distribution & the Language Seam | Final | — / — / — | HIP-0040, HIP-0041, HIP-0106, HIP-0114, HIP-0120 |
| [HIP-0128](../HIPs/hip-0128-resource-surface-standard.md) | Resource Surface Standard — Generated REST over ZAP | Final | S / — / — | HIP-0106, HIP-0127 |
| [HIP-0130](../HIPs/hip-0130-open-core-split.md) | Open-Core Split — the Tenancy Line, the Composition Root, and Lazy Subsystems | Final | P / — / — | HIP-0106, HIP-0127 |
| [HIP-0133](../HIPs/hip-0133-entity-groups.md) | Entity Groups — Placement, Durability, Splitting and Promotion | Final | P / — / — | HIP-0120 |
| [HIP-0134](../HIPs/hip-0134-one-process-one-socket-one-identity.md) | One Process, One Socket, One Identity | Final | S / — / — | HIP-0106, HIP-0114, HIP-0120, HIP-0122 |
| [HIP-0135](../HIPs/hip-0135-what-is-public.md) | What Is Public | Living | — / — / — | — |
| [HIP-0137](../HIPs/hip-0137-one-license.md) | One License | Living | — / — / — | HIP-0135 |
| [HIP-0140](../HIPs/hip-0140-proposing-a-capability.md) | Proposing a Capability | Living | — / — / — | HIP-0139 |
| [HIP-0141](../HIPs/hip-0141-substitution.md) | Substitution | Final | — / — / — | HIP-0026, HIP-0106, HIP-0137, HIP-0139 |
| [HIP-0200](../HIPs/hip-0200-responsible-ai-principles.md) | Responsible AI Principles and Commitments | Living | — / — / — | — |
| [HIP-0201](../HIPs/hip-0201-model-risk-management.md) | Model Risk Management | Living | — / — / — | HIP-0200 |
| [HIP-0220](../HIPs/hip-0220-bias-detection-mitigation.md) | Bias Detection & Mitigation | Living | — / — / — | HIP-0200, HIP-0201 |
| [HIP-0230](../HIPs/hip-0230-ai-transparency-explainability.md) | AI Transparency & Explainability | Living | — / — / — | HIP-0200, HIP-0201 |
| [HIP-0240](../HIPs/hip-0240-ai-incident-response.md) | AI Incident Response | Living | — / — / — | HIP-0200, HIP-0201 |
| [HIP-0250](../HIPs/hip-0250-sustainability-standards-alignment.md) | Sustainability Standards Alignment Matrix | Living | — / — / — | HIP-0200 |
| [HIP-0251](../HIPs/hip-0251-ai-compute-carbon-footprint.md) | AI Compute Carbon Footprint | Living | — / — / — | HIP-0200, HIP-0250 |
| [HIP-0260](../HIPs/hip-0260-efficient-model-practices.md) | Efficient Model Practices | Living | — / — / — | HIP-0200, HIP-0250, HIP-0251 |
| [HIP-0270](../HIPs/hip-0270-ai-supply-chain-responsibility.md) | AI Supply Chain Responsibility | Living | — / — / — | HIP-0200, HIP-0250 |
| [HIP-0301](../HIPs/hip-0301-python-sdk-agent-runtime-protocols.md) | Agent Runtime Protocols & Cross-Platform Parity | Final | — / — / — | HIP-0009, HIP-0010 |
| [HIP-0303](../HIPs/hip-0303-brand-sovereignty-and-federation-discovery.md) | Hanzo adopts LP-0010: Brand Sovereignty and Federation Discovery | Living | — / — / — | HIP-0014, HIP-0018 |
| [HIP-0511](../HIPs/hip-0511-model-families.md) | Model Families — Zen Generates, Enso Routes, Kai Decides | Living | — / — / — | HIP-0007, HIP-0039, HIP-0510, HIP-1211, HIP-1332 |
| [HIP-0516](../HIPs/hip-0516-translate.md) | Translate — One Endpoint, Two Tiers, Permissive Weights | Final | S / — / — | HIP-0026, HIP-0139 |
| [HIP-0517](../HIPs/hip-0517-branch-naming.md) | Branch Naming — main is the Trunk, Everywhere | Living | — / — / — | — |
| [HIP-0523](../HIPs/hip-0523-channels-one-store-two-views-many-bridges.md) | Channels — One Store, Two Views, Many Bridges | Final | P / — / — | HIP-0139, HIP-1048, HIP-1066, HIP-1107, HIP-1210 |
| [HIP-0524](../HIPs/hip-0524-the-personal-agent.md) | The Personal Agent — What It May Send Without You | Final | P / — / — | HIP-0026, HIP-0523, HIP-1041, HIP-1210 |
| [HIP-0525](../HIPs/hip-0525-rendezvous.md) | Rendezvous — When Every Participant Is a Machine | Draft | — / — / — | HIP-0523, HIP-0524, HIP-1252 |
| [HIP-0902](../HIPs/hip-0902-proof-of-code.md) | Proof of Code — Consensus over Git Refs | Final | — / — / — | HIP-0005, HIP-1472 |
| [HIP-0903](../HIPs/hip-0903-agentic-company.md) | The Agentic Company — Autonomous Firms on Hanzo | Final | — / — / — | HIP-0902, HIP-1312 |
| [HIP-0904](../HIPs/hip-0904-zen6.md) | Zen6 — Dense, Coder and Ternary Checkpoints | Final | — / — / — | HIP-0039 |
| [HIP-1126](../HIPs/hip-1126-framework-doctype-engine.md) | Framework — The DocType Engine | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1161](../HIPs/hip-1161-wallet-key-custody.md) | Wallet — Custody of Key Material | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1163](../HIPs/hip-1163-x402-pay-per-request.md) | x402 — Pay Per Request | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1164](../HIPs/hip-1164-provisioning-stores-on-demand.md) | Provisioning — Stores on Demand | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-0401, HIP-1134 |
| [HIP-1167](../HIPs/hip-1167-dataset-the-versioned-snapshot.md) | Dataset — An Immutable Snapshot | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-1046 |
| [HIP-1180](../HIPs/hip-1180-link-account-registry.md) | Link — A Record of Provider Accounts | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1181](../HIPs/hip-1181-plan-tier-catalog.md) | Plan — The Tier Catalog | Final | P / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1189](../HIPs/hip-1189-web3-chain-access.md) | Web3 — Chain Access | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1327](../HIPs/hip-1327-public-channels-across-orgs.md) | Public Channels — Finding a Channel in Another Org | Draft | — / — / — | HIP-0139, HIP-0523, HIP-1048 |
| [HIP-1346](../HIPs/hip-1346-evidence-grounded-retrieval-and-decision-evaluation.md) | Evidence-Grounded Retrieval and Decision Evaluation | Draft | P / — / P | HIP-0119, HIP-1332, HIP-1334 |
| [HIP-1401](../HIPs/hip-1401-evolutionary-candidate-and-population-protocol.md) | Evolutionary Candidate & Population Protocol | Draft | — / — / — | HIP-0000, HIP-1103, HIP-1145, HIP-1334, HIP-1400 |
| [HIP-1402](../HIPs/hip-1402-hanzo-xp-verified-contribution-protocol.md) | Hanzo XP — Verified Contribution Protocol | Draft | — / — / — | HIP-0000, HIP-0097, HIP-1103, HIP-1334, HIP-1400, HIP-1401 |
| [HIP-1406](../HIPs/hip-1406-hanzo-creative-standard-library.md) | Hanzo Creative — Shared Standard Library | Draft | — / — / — | HIP-0119 |
| [HIP-1413](../HIPs/hip-1413-hanzo-audio.md) | Hanzo Audio — Real-Time DSP and Synchronization | Draft | — / — / — | HIP-1406 |
| [HIP-1418](../HIPs/hip-1418-hanzo-ai-application-catalog.md) | Hanzo AI — Application Catalog and Launch Contract | Draft | — / — / — | HIP-0139, HIP-0106, HIP-0026 |
| [HIP-1472](../HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md) | Hanzo Software Factory, Decentralized Intelligence Factory & PoUI | Draft | — / — / — | HIP-0000, HIP-0036, HIP-0096, HIP-0097, HIP-1000, HIP-1103, HIP-1122, HIP-1232, HIP-1400, HIP-1401, HIP-1402, HIP-1403, HIP-1414, HIP-1418 |
| [HIP-1473](../HIPs/hip-1473-hanzo-mesh-collective-intelligence-civilization.md) | Hanzo Mesh — Collective Intelligence Civilization, Universal Decentralized Deployment & DAO Operating Architecture | Draft | — / — / — | HIP-0014, HIP-0142, HIP-0903, HIP-1173, HIP-1312, HIP-1325, HIP-1401, HIP-1403, HIP-1418, HIP-1471, HIP-1472 |
| [HIP-1474](../HIPs/hip-1474-canonical-ecosystem-architecture-product-status-map.md) | Canonical Ecosystem Architecture and Product-Status Map | Draft | — / — / — | HIP-0000, HIP-0139, HIP-1418, HIP-1400 |

### Operating environment (10)

One shell and identity, distinct personal and business workspaces, native and web profiles. HIP-1414 owns the native composition; HIP-1400 owns conformance.

| HIP | Full title | Status | Go / C++ / Rust | Declared dependencies |
|---|---|---|---|---|
| [HIP-0504](../HIPs/hip-0504-unified-design-system.md) | Unified Cross-Platform Design System | Final | — / — / — | HIP-0036 |
| [HIP-0528](../HIPs/hip-0528-mods-the-app-sdk.md) | Mods — The App SDK | Draft | N / — / — | HIP-0026, HIP-0105, HIP-0118, HIP-0126, HIP-0139, HIP-0300, HIP-0524, HIP-1041, HIP-1103, HIP-1137, HIP-1146, HIP-1324 |
| [HIP-0529](../HIPs/hip-0529-unified-settings.md) | Unified Settings — One Control Plane for Hanzo | Draft | — / — / — | — |
| [HIP-1040](../HIPs/hip-1040-appearance.md) | Appearance | Final | S / — / — | HIP-0026 |
| [HIP-1042](../HIPs/hip-1042-avatar.md) | Avatar | Final | S / — / — | HIP-0026 |
| [HIP-1141](../HIPs/hip-1141-pref-personal-settings.md) | Pref — One Document Per Person | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1400](../HIPs/hip-1400-os-conformance-and-specification-manifest.md) | Hanzo OS Conformance & Specification Manifest | Draft | — / — / — | HIP-0000, HIP-0119, HIP-0135, HIP-0139 |
| [HIP-1414](../HIPs/hip-1414-hanzo-os-runtime.md) | Hanzo OS — Reproducible Native and Web Runtime | Draft | — / — / — | HIP-0119 |
| [HIP-1415](../HIPs/hip-1415-generative-ui-a2ui-protocol.md) | Generative UI Protocol (A2UI 1.0) | Draft | — / — / — | HIP-0504, HIP-0528, HIP-0010 |
| [HIP-1471](../HIPs/hip-1471-workspace-blueprint.md) | Workspace Blueprint — The Versioned Sovereign Workspace Contract | Draft | — / — / — | HIP-0026, HIP-0129, HIP-0136, HIP-0143, HIP-0511, HIP-0524, HIP-0527, HIP-1062, HIP-1063, HIP-1104, HIP-1134, HIP-1335, HIP-1400 |

### Applications (88)

Products compose existing service contracts. Bot is the product; agents are runtime principals. Preserve old catalog IDs until compatibility migration.

| HIP | Full title | Status | Go / C++ / Rust | Declared dependencies |
|---|---|---|---|---|
| [HIP-0038](../HIPs/hip-0038-admin-console-standard.md) | Admin Console Standard | Draft | — / — / — | HIP-0026, HIP-0027 |
| [HIP-0040](../HIPs/hip-0040-multi-language-sdk-standard.md) | Multi-Language SDK Standard | Final | S / — / P | HIP-0004 |
| [HIP-0041](../HIPs/hip-0041-cli-standard.md) | The Hanzo CLI — a Projection of the Served API | Final | — / — / S | HIP-0040, HIP-0111, HIP-0119, HIP-0128, HIP-0135 |
| [HIP-0045](../HIPs/hip-0045-documentation-framework-standard.md) | Documentation Framework Standard | Final | — / — / — | HIP-0010 |
| [HIP-0449](../HIPs/hip-0449-hanzo-login.md) | hanzo-login | Final | — / — / — | — |
| [HIP-0506](../HIPs/hip-0506-hanzo-studio-agentic-creative-runtime.md) | Hanzo Studio — Agentic Multi-Modal Creative Runtime | Final | — / — / — | HIP-0106, HIP-0504 |
| [HIP-1000](../HIPs/hip-1000-author-royalty.md) | Author — A Royalty Bound to a Repository | Final | S / — / — | HIP-0139 |
| [HIP-1001](../HIPs/hip-1001-ledger-double-entry-ledger.md) | Finance — Unified Accounting, Double-Entry Ledger & AI Bookkeeping Standard | Final | S / — / — | HIP-0139 |
| [HIP-1046](../HIPs/hip-1046-risk.md) | Risk | Final | S / — / — | HIP-0106, HIP-0139, HIP-0519 |
| [HIP-1048](../HIPs/hip-1048-team.md) | Team | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1107](../HIPs/hip-1107-bot-runs-on-a-surface.md) | Bot — A Run on a Surface | Final | S / — / — | HIP-0026, HIP-0106, HIP-0135, HIP-0139 |
| [HIP-1130](../HIPs/hip-1130-guide-launch-journey.md) | Guide — The Launch Journey | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1160](../HIPs/hip-1160-todo-work-item-board.md) | Task — The Work Item Board | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1162](../HIPs/hip-1162-world-the-news-feed.md) | World — The News Feed | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1200](../HIPs/hip-1200-account.md) | Account — The Caller's Own Surface | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1203](../HIPs/hip-1203-affiliate.md) | Affiliate — Commission on Referred Spend | Final | S / — / — | HIP-0106, HIP-0118, HIP-0139 |
| [HIP-1210](../HIPs/hip-1210-agents-define-run-keep.md) | Agents — Define, Run, Keep the Run | Final | S / — / — | HIP-0139, HIP-0026, HIP-0106 |
| [HIP-1214](../HIPs/hip-1214-lsp-live-code-intelligence.md) | LSP — Live Code Intelligence | Final | S / — / — | HIP-0139, HIP-0026 |
| [HIP-1221](../HIPs/hip-1221-treasury-the-reserve-fund.md) | Treasury — The Reserve Fund | Final | S / — / — | HIP-0026, HIP-0027, HIP-0139 |
| [HIP-1223](../HIPs/hip-1223-agentic-commerce-protocols.md) | Agentic Commerce — Pay-per-Request, Checkout, Mandates and Machine Payments | Draft | P / — / — | HIP-0018, HIP-0106, HIP-0139, HIP-1163, HIP-1220 |
| [HIP-1231](../HIPs/hip-1231-projects-the-site-store.md) | Projects — The Site Store | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1242](../HIPs/hip-1242-leaderboard-who-leads.md) | Leaderboard — Who Uses AI Most | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1261](../HIPs/hip-1261-label.md) | Label — Ground Truth | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1262](../HIPs/hip-1262-reference.md) | Reference — Lookup Sets | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1312](../HIPs/hip-1312-company-the-formation-machine.md) | Company — The Formation Machine | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1331](../HIPs/hip-1331-patrol-standing-watch-over-an-estate.md) | Patrol — Standing Watch Over an Estate | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-1126 |
| [HIP-1336](../HIPs/hip-1336-patent-inventorship-conception-provenance.md) | Patent — Inventorship Conception Provenance & Tamper-Evident Conception Ledger | Final | S / — / — | HIP-0106, HIP-0118, HIP-0136, HIP-0512 |
| [HIP-1338](../HIPs/hip-1338-tax-informational-returns-and-w9-compliance.md) | Tax — Informational Returns, Tax Profiles & Form 1099 Compliance | Final | S / — / — | HIP-0106, HIP-0118, HIP-0136, HIP-1001, HIP-1220 |
| [HIP-1407](../HIPs/hip-1407-hanzo-image.md) | Hanzo Image — Layered Image Editing | Draft | — / — / — | HIP-1406, HIP-0504, HIP-1415 |
| [HIP-1408](../HIPs/hip-1408-hanzo-film.md) | Hanzo Film — Nonlinear Editing | Draft | — / — / — | HIP-1406, HIP-0504, HIP-1415 |
| [HIP-1409](../HIPs/hip-1409-hanzo-effects.md) | Hanzo Effects — Motion and Compositing | Draft | — / — / — | HIP-1406, HIP-0504, HIP-1415 |
| [HIP-1410](../HIPs/hip-1410-hanzo-clips.md) | Hanzo Clips — Conversational Video Editing | Draft | — / — / — | HIP-1406, HIP-0504, HIP-1415 |
| [HIP-1411](../HIPs/hip-1411-hanzo-sound.md) | Hanzo Sound — Music and Audio Workstation | Draft | — / — / — | HIP-1406, HIP-1413, HIP-0504, HIP-1415 |
| [HIP-1412](../HIPs/hip-1412-hanzo-dj.md) | Hanzo DJ — Live Mixing and Performance | Draft | — / — / — | HIP-1406, HIP-1413, HIP-0504, HIP-1415 |
| [HIP-1416](../HIPs/hip-1416-hanzo-design.md) | Hanzo Design — Vector and Interface Design | Draft | — / — / — | HIP-1414 |
| [HIP-1417](../HIPs/hip-1417-hanzo-browser.md) | Hanzo Browser — Agentic Web Workspace | Draft | — / — / — | HIP-1414 |
| [HIP-1419](../HIPs/hip-1419-hanzo-chat.md) | Hanzo Chat — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1420](../HIPs/hip-1420-hanzo-voice.md) | Hanzo Voice — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1421](../HIPs/hip-1421-hanzo-docs.md) | Hanzo Docs — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1422](../HIPs/hip-1422-hanzo-sheets.md) | Hanzo Sheets — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1423](../HIPs/hip-1423-hanzo-slides.md) | Hanzo Slides — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1424](../HIPs/hip-1424-hanzo-pdf.md) | Hanzo PDF — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1425](../HIPs/hip-1425-hanzo-notes.md) | Hanzo Notes — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1426](../HIPs/hip-1426-hanzo-whiteboard.md) | Hanzo Whiteboard — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1427](../HIPs/hip-1427-hanzo-forms.md) | Hanzo Forms — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1428](../HIPs/hip-1428-hanzo-publish.md) | Hanzo Publish — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1429](../HIPs/hip-1429-hanzo-reader.md) | Hanzo Reader — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1430](../HIPs/hip-1430-hanzo-mail.md) | Hanzo Mail — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1431](../HIPs/hip-1431-hanzo-calendar.md) | Hanzo Calendar — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1432](../HIPs/hip-1432-hanzo-contacts.md) | Hanzo Contacts — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1433](../HIPs/hip-1433-hanzo-passwords.md) | Hanzo Passwords — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1434](../HIPs/hip-1434-hanzo-journal.md) | Hanzo Journal — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1435](../HIPs/hip-1435-hanzo-budget.md) | Hanzo Budget — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1436](../HIPs/hip-1436-hanzo-photo.md) | Hanzo Photo — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1437](../HIPs/hip-1437-hanzo-vector.md) | Hanzo Vector — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1438](../HIPs/hip-1438-hanzo-draw.md) | Hanzo Draw — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1439](../HIPs/hip-1439-hanzo-brand.md) | Hanzo Brand — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1440](../HIPs/hip-1440-hanzo-fonts.md) | Hanzo Fonts — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1441](../HIPs/hip-1441-hanzo-assets.md) | Hanzo Assets — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1442](../HIPs/hip-1442-hanzo-animate.md) | Hanzo Animate — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1443](../HIPs/hip-1443-hanzo-podcast.md) | Hanzo Podcast — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1444](../HIPs/hip-1444-hanzo-stream.md) | Hanzo Stream — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1445](../HIPs/hip-1445-hanzo-transcribe.md) | Hanzo Transcribe — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1446](../HIPs/hip-1446-hanzo-editor.md) | Hanzo Editor — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1447](../HIPs/hip-1447-hanzo-terminal.md) | Hanzo Terminal — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1448](../HIPs/hip-1448-hanzo-api.md) | Hanzo API — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1449](../HIPs/hip-1449-hanzo-database.md) | Hanzo Database — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1450](../HIPs/hip-1450-hanzo-notebook.md) | Hanzo Notebook — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1451](../HIPs/hip-1451-hanzo-builder.md) | Hanzo Builder — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1452](../HIPs/hip-1452-hanzo-approvals.md) | Hanzo Approvals — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1453](../HIPs/hip-1453-hanzo-scheduler.md) | Hanzo Scheduler — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1454](../HIPs/hip-1454-hanzo-pos.md) | Hanzo POS — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1455](../HIPs/hip-1455-hanzo-booking.md) | Hanzo Booking — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1456](../HIPs/hip-1456-hanzo-sales.md) | Hanzo Sales — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1457](../HIPs/hip-1457-hanzo-projects.md) | Hanzo Projects — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1458](../HIPs/hip-1458-hanzo-hr.md) | Hanzo HR — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1459](../HIPs/hip-1459-hanzo-recruit.md) | Hanzo Recruit — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1460](../HIPs/hip-1460-hanzo-fundraise.md) | Hanzo Fundraise — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1461](../HIPs/hip-1461-hanzo-finance.md) | Hanzo Finance — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1462](../HIPs/hip-1462-hanzo-billing.md) | Hanzo Billing — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1463](../HIPs/hip-1463-hanzo-erp.md) | Hanzo ERP — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1464](../HIPs/hip-1464-hanzo-supply.md) | Hanzo Supply — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1465](../HIPs/hip-1465-hanzo-data.md) | Hanzo Data — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1466](../HIPs/hip-1466-hanzo-3d.md) | Hanzo 3D — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1467](../HIPs/hip-1467-hanzo-cad.md) | Hanzo CAD — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1468](../HIPs/hip-1468-hanzo-games.md) | Hanzo Games — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1469](../HIPs/hip-1469-hanzo-simulate.md) | Hanzo Simulate — Application Standard | Draft | — / — / — | HIP-1418 |
| [HIP-1470](../HIPs/hip-1470-hanzo-maps.md) | Hanzo Maps — Application Standard | Draft | — / — / — | HIP-1418 |

### Economic production (39)

Factory coordinates engineering and science; Commerce records customer transactions; Cyber composes authorized security services; Capital composes formation, finance, fundraising and treasury workflows.

| HIP | Full title | Status | Go / C++ / Rust | Declared dependencies |
|---|---|---|---|---|
| [HIP-0005](../HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md) | Post-Quantum Security for AI Infrastructure | Final | P / — / P | — |
| [HIP-0018](../HIPs/hip-0018-payment-processing-standard.md) | Payment Processing Standard | Draft | — / — / — | HIP-0001, HIP-0004, HIP-0026, HIP-0027, HIP-1060 |
| [HIP-0054](../HIPs/hip-0054-zero-trust-architecture-standard.md) | Zero Trust Architecture Standard | Draft | — / — / — | HIP-0026, HIP-0027 |
| [HIP-0118](../HIPs/hip-0118-superadmin-and-tenant-isolation-model.md) | SuperAdmin & Tenant Isolation Model | Final | S / — / — | HIP-0026, HIP-0068, HIP-0111 |
| [HIP-0143](../HIPs/hip-0143-egress-outbound-trust-boundary.md) | Egress — The Outbound Trust Boundary | Final | S / — / — | HIP-0111, HIP-0119, HIP-0136 |
| [HIP-0210](../HIPs/hip-0210-safety-evaluation-framework.md) | Safety Evaluation Framework | Living | — / — / — | HIP-0200, HIP-0201 |
| [HIP-0518](../HIPs/hip-0518-aml-the-obligation-plane.md) | AML — The Obligation Plane | Final | S / — / — | HIP-0106, HIP-0111, HIP-0302 |
| [HIP-0521](../HIPs/hip-0521-org-hierarchy.md) | Org Hierarchy | Final | — / — / — | HIP-0026, HIP-0118, HIP-0519 |
| [HIP-1004](../HIPs/hip-1004-licensing.md) | Licensing — Signed Tokens for Paid Binaries | Final | S / — / — | HIP-0139 |
| [HIP-1041](../HIPs/hip-1041-authz.md) | Authz | Final | S / — / — | HIP-0026, HIP-0139, HIP-0519 |
| [HIP-1043](../HIPs/hip-1043-csrf.md) | CSRF | Final | S / — / — | HIP-0519 |
| [HIP-1044](../HIPs/hip-1044-org-settings.md) | Org Settings | Final | S / — / — | HIP-0118, HIP-0519 |
| [HIP-1045](../HIPs/hip-1045-orgs.md) | Orgs | Final | S / — / — | HIP-0118, HIP-0519, HIP-0521 |
| [HIP-1047](../HIPs/hip-1047-security-scanning.md) | Security Scanning | Final | S / — / — | HIP-0106, HIP-0139 |
| [HIP-1065](../HIPs/hip-1065-connectors-a-users-own-credentials.md) | Connectors — A User's Own Credentials | Final | S / — / — | HIP-0026, HIP-0027, HIP-0126 |
| [HIP-1106](../HIPs/hip-1106-blueprint-priced-stack.md) | Blueprint — The Priced Stack | Final | S / — / — | HIP-0106, HIP-0139 |
| [HIP-1110](../HIPs/hip-1110-campaign.md) | Campaign — One Push Across Channels | Final | S / — / — | HIP-0026, HIP-0126, HIP-0139 |
| [HIP-1111](../HIPs/hip-1111-captable.md) | Captable — Who Owns What | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1115](../HIPs/hip-1115-compliance.md) | Compliance — Verification of Record | Final | S / — / — | HIP-0026, HIP-0139 |
| [HIP-1116](../HIPs/hip-1116-content.md) | Content — The Marketing Loop | Final | S / — / — | HIP-0026, HIP-0139 |
| [HIP-1120](../HIPs/hip-1120-crm-sales-pipeline.md) | CRM — The Sales Pipeline | Final | P / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-1126 |
| [HIP-1121](../HIPs/hip-1121-dataroom-shared-documents.md) | Dataroom — Documents Shared by Link | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1125](../HIPs/hip-1125-esign-signatures.md) | Esign — Documents Out for Signature | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1131](../HIPs/hip-1131-help-support-desk.md) | Help — The Support Desk | Final | S / — / — | HIP-0106, HIP-0139 |
| [HIP-1135](../HIPs/hip-1135-legal-documents.md) | Legal — Documents Drafted, Signed and Filed | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1136](../HIPs/hip-1136-marketing-lifecycle-email.md) | Marketing — Lifecycle Email | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1137](../HIPs/hip-1137-marketplace-listings.md) | Marketplace — Listings and Installs | Final | P / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1143](../HIPs/hip-1143-referral-attribution.md) | Referral — An Edge From Referrer to Referee | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1150](../HIPs/hip-1150-seo-search-visibility.md) | SEO — Search Visibility as Data | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1153](../HIPs/hip-1153-social-transport-publishing.md) | Social — Publishing to Connected Transports | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1220](../HIPs/hip-1220-commerce-the-merchant-half.md) | Commerce — The Merchant Half | Final | P / — / — | HIP-0018, HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1311](../HIPs/hip-1311-experiment-the-ab-plane.md) | Experiment — Arms, Assignment, a Verdict | Final | S / — / — | HIP-1190, HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1330](../HIPs/hip-1330-dev-the-agent-loop.md) | Dev — The Agent Loop | Draft | P / — / — | HIP-0026, HIP-0106, HIP-0114, HIP-0139, HIP-1146 |
| [HIP-1340](../HIPs/hip-1340-principal-identity-statements-and-clearance.md) | Principal — Cryptographic Identity Statements & Authorization Clearance Plane | Final | S / — / — | HIP-0054, HIP-0097, HIP-0111, HIP-1115, HIP-1161 |
| [HIP-1341](../HIPs/hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) | Hanzo CA — Post-Quantum PKI and Zero-Trust Workload Identity | Draft | — / — / — | HIP-0005, HIP-0119, HIP-0122, HIP-0134 |
| [HIP-1348](../HIPs/hip-1348-reliable-economical-and-verifiable-ai-infrastructure.md) | Reliable, Economical and Verifiable AI Infrastructure | Draft | P / — / — | HIP-0119, HIP-1201, HIP-1232, HIP-1334, HIP-1342, HIP-1472 |
| [HIP-1403](../HIPs/hip-1403-autonomous-scientific-research-protocol.md) | Autonomous Scientific Research Protocol | Draft | — / — / — | HIP-0000, HIP-1103, HIP-1145, HIP-1172, HIP-1334, HIP-1400, HIP-1401, HIP-1402 |
| [HIP-1404](../HIPs/hip-1404-errors-become-fixes.md) | Errors Become Fixes | Draft | — / — / — | HIP-0139, HIP-1347 |

### Intelligence (16)

Enso routes, Kai decides, Zen generates; none grants authority. Gen is the shared execution harness, MCP interoperability, Engine inference.

| HIP | Full title | Status | Go / C++ / Rust | Declared dependencies |
|---|---|---|---|---|
| [HIP-0004](../HIPs/hip-0004-llm-gateway-unified-ai-provider-interface.md) | LLM Gateway - Unified AI Provider Interface | Final | S / — / — | HIP-0001 |
| [HIP-0009](../HIPs/hip-0009-agent-sdk-multi-agent-orchestration-framework.md) | Agent SDK - Multi-Agent Orchestration Framework | Final | P / — / — | HIP-0001, HIP-0002, HIP-0004 |
| [HIP-0010](../HIPs/hip-0010-model-context-protocol-mcp-integration-standards.md) | Model Context Protocol (MCP) Integration Standards | Final | — / — / S | HIP-0002, HIP-0009 |
| [HIP-0015](../HIPs/hip-0015-computer-control-standard.md) | Computer Control Standard | Final | — / — / P | HIP-0009, HIP-0010 |
| [HIP-0039](../HIPs/hip-0039-zen-model-architecture.md) | Zen — The Open-Weight Generative Family | Final | — / — / — | HIP-1211 |
| [HIP-0044](../HIPs/hip-0044-answer-and-the-six-accessors.md) | Answer — Budget, Policy, Audit, Search, KB and Graph in Three SDKs | Draft | N / — / — | HIP-0040, HIP-0111, HIP-0139, HIP-0526, HIP-1030, HIP-1041, HIP-1101, HIP-1103, HIP-1126, HIP-1147, HIP-1198, HIP-1202, HIP-1220, HIP-1260 |
| [HIP-0132](../HIPs/hip-0132-one-telemetry-plane.md) | One Telemetry Plane — One Endpoint, One Schema, Many Lenses | Final | P / — / P | HIP-0119, HIP-0512 |
| [HIP-0300](../HIPs/hip-0300-unified-mcp.md) | Unified MCP — one endpoint, and local servers that forward to it | Final | S / — / P | HIP-0010, HIP-0106, HIP-0111, HIP-0128 |
| [HIP-0510](../HIPs/hip-0510-enso-learned-router.md) | Enso — The Router Family, Learned Per-Request Routing and the Router–Model Flywheel | Final | S / — / S | HIP-0001, HIP-1211 |
| [HIP-1102](../HIPs/hip-1102-ask-grounded-answer.md) | Ask — The Grounded Answer | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1142](../HIPs/hip-1142-prompt-versioned-library.md) | Prompt — A Named, Versioned Value | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1190](../HIPs/hip-1190-event-product-analytics.md) | Event — The Product Analytics Plane | Final | S / — / — | HIP-0026, HIP-0106, HIP-0135, HIP-0139 |
| [HIP-1213](../HIPs/hip-1213-tools-the-tool-plane.md) | Tools — The Tool Plane | Final | S / — / — | HIP-0139, HIP-0106, HIP-0300 |
| [HIP-1322](../HIPs/hip-1322-skills-the-discovery-catalogue.md) | Skills — The Discovery Catalogue | Final | S / — / — | HIP-0106, HIP-0139 |
| [HIP-1332](../HIPs/hip-1332-kai-the-decision-model.md) | Kai — The Decision Model and the Decision Plane | Draft | — / — / P | HIP-0004, HIP-0010, HIP-0043, HIP-0106, HIP-0113, HIP-0124, HIP-1190, HIP-1220, HIP-1322, HIP-1330 |
| [HIP-1347](../HIPs/hip-1347-event-driven-agent-reliability.md) | Event-Driven Agent Reliability | Draft | P / — / — | HIP-0119, HIP-1210, HIP-1213, HIP-1330 |

### Knowledge and scope (9)

Permission-filtered retrieval, graph assertions, semantic memory and canonical application records. Distinguish ontology/schema from storage and from model memory.

| HIP | Full title | Status | Go / C++ / Rust | Declared dependencies |
|---|---|---|---|---|
| [HIP-0026](../HIPs/hip-0026-identity-access-management-standard.md) | Identity & Access Management Standard | Draft | — / — / — | HIP-0027, HIP-0111, HIP-0144 |
| [HIP-0522](../HIPs/hip-0522-the-context-graph.md) | The Context Graph — Edges, Decisions and Derivation as One Noun | Final | P / — / — | HIP-0106 |
| [HIP-0526](../HIPs/hip-0526-semantic-memory.md) | Semantic Memory — The Substrate Under the Graph | Draft | P / — / — | HIP-0111, HIP-0522, HIP-1198 |
| [HIP-0527](../HIPs/hip-0527-tenancy.md) | Tenancy | Draft | P / — / — | HIP-0026, HIP-0118, HIP-0519 |
| [HIP-1112](../HIPs/hip-1112-catalog.md) | Catalog — Cross-Org Discovery | Final | S / — / — | HIP-0026, HIP-0139 |
| [HIP-1147](../HIPs/hip-1147-search-hybrid-retrieval.md) | Search — Hybrid Retrieval | Final | P / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1155](../HIPs/hip-1155-taxonomy-catalogue-shape.md) | Taxonomy — The Catalogue's Shape | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1198](../HIPs/hip-1198-graph-assertion-plane.md) | Graph — The Assertion Plane | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-0140 |
| [HIP-1260](../HIPs/hip-1260-knowledge.md) | Knowledge — Wiki and Agent Memory | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |

### Execution and infrastructure (130)

Native Go Cloud including Base, Rust hanzod supervision, independent isolation, durable workflow, ZAP, one registered REST service contract and explicit placement.

| HIP | Full title | Status | Go / C++ / Rust | Declared dependencies |
|---|---|---|---|---|
| [HIP-0014](../HIPs/hip-0014-application-deployment-standard.md) | Application Deployment Standard | Final | — / — / — | HIP-0026, HIP-0027, HIP-1104 |
| [HIP-0027](../HIPs/hip-0027-secrets-management-standard.md) | Secrets Management Standard | Draft | P / — / — | — |
| [HIP-0033](../HIPs/hip-0033-container-registry-standard.md) | Container Registry Standard | Final | P / — / — | — |
| [HIP-0036](../HIPs/hip-0036-ci-cd-build-system-standard.md) | CI/CD Build System Standard | Final | P / — / — | HIP-0027, HIP-0033, HIP-0142 |
| [HIP-0043](../HIPs/hip-0043-llm-inference-engine-standard.md) | Hanzo Engine — LLM Inference Engine Standard | Final | — / S / S | HIP-0004, HIP-0019, HIP-0039 |
| [HIP-0049](../HIPs/hip-0049-dns-service-standard.md) | DNS Service Standard | Final | S / — / — | HIP-0014, HIP-0026, HIP-0027 |
| [HIP-0050](../HIPs/hip-0050-edge-computing-standard.md) | Hanzo Edge — Edge AI Runtime Standard | Final | — / — / P | HIP-0019, HIP-0043 |
| [HIP-0053](../HIPs/hip-0053-visor-monitoring-standard.md) | Visor Monitoring & Supervision Standard | Draft | — / — / — | — |
| [HIP-0060](../HIPs/hip-0060-serverless-functions-standard.md) | Serverless Functions (FaaS) Standard | Final | S / — / — | HIP-1061, HIP-0050, HIP-0139 |
| [HIP-0061](../HIPs/hip-0061-notification-service-standard.md) | Notification & Messaging Service Standard | Draft | — / — / — | HIP-0026, HIP-0144, HIP-0143, HIP-1061, HIP-1190 |
| [HIP-0063](../HIPs/hip-0063-feature-flags-standard.md) | Feature Flags Standard | Final | S / — / — | HIP-1190, HIP-0139, HIP-1311 |
| [HIP-0065](../HIPs/hip-0065-backup-disaster-recovery-standard.md) | Backup & Disaster Recovery Standard | Final | — / — / — | HIP-0027, HIP-1164, HIP-1104, HIP-1241 |
| [HIP-0068](../HIPs/hip-0068-ingress-standard.md) | Ingress Standard | Final | S / — / — | HIP-0026 |
| [HIP-0069](../HIPs/hip-0069-service-discovery-and-auto-bridge.md) | ZAP Mesh — One Bus for Every Node | Draft | — / — / P | HIP-0026, HIP-0120, HIP-0134, HIP-1134 |
| [HIP-0074](../HIPs/hip-0074-software-bill-of-materials-standard.md) | Software Bill of Materials & Git Stamp Standard | Final | S / — / — | HIP-0027, HIP-0033, HIP-0036, HIP-0139 |
| [HIP-0103](../HIPs/hip-0103-bridge-pq-only-profile.md) | Bridge PQ-Only Profile | Final | — / — / — | HIP-0005, HIP-0084, HIP-0085, HIP-0086, HIP-0098, HIP-0101, HIP-0102 |
| [HIP-0104](../HIPs/hip-0104-contract-auth-via-zchain-proof.md) | Contract Auth via Z-Chain Proof | Final | P / — / — | HIP-0005, HIP-0084, HIP-0085, HIP-0086, HIP-0087 |
| [HIP-0105](../HIPs/hip-0105-in-process-extension-runtime-standard.md) | In-Process Extension Runtime Standard | Final | S / — / P | HIP-0026 |
| [HIP-0106](../HIPs/hip-0106-hanzo-plugin-contract.md) | The Hanzo Plugin Contract | Final | S / — / — | HIP-0026, HIP-0027, HIP-0036, HIP-0105, HIP-0111, HIP-0119, HIP-0132, HIP-0134, HIP-0139, HIP-0302, HIP-0400 |
| [HIP-0107](../HIPs/hip-0107-streaming-replication-over-vfs.md) | Streaming Replication over VFS | Final | P / — / — | HIP-0026, HIP-0027, HIP-0302 |
| [HIP-0108](../HIPs/hip-0108-on-demand-supervisor.md) | On-Demand Subsystem Supervisor + Warm Pool | Final | S / — / — | HIP-0105, HIP-0106, HIP-0107, HIP-0302 |
| [HIP-0109](../HIPs/hip-0109-hanzo-ml-cloud-toolkit.md) | Hanzo ML Cloud Toolkit | Final | — / — / — | HIP-0026, HIP-0027, HIP-0106, HIP-0108 |
| [HIP-0111](../HIPs/hip-0111-iam-authentication-standard.md) | Hanzo IAM Authentication Standard | Final | — / — / P | HIP-0026, HIP-0068 |
| [HIP-0115](../HIPs/hip-0115-hanzo-frontend-delivery.md) | Hanzo Frontend Delivery | Draft | — / — / — | HIP-0036, HIP-0068, HIP-0119, HIP-0504 |
| [HIP-0117](../HIPs/hip-0117-cloud-in-a-box.md) | Cloud-in-a-Box — One Binary, Three Modes | Final | P / — / — | HIP-0036, HIP-0106, HIP-0400 |
| [HIP-0119](../HIPs/hip-0119-hanzo-service-conventions.md) | Hanzo Service Conventions | Final | S / — / — | HIP-0027, HIP-0068, HIP-0111, HIP-0400 |
| [HIP-0121](../HIPs/hip-0121-byo-compute-fleet-and-metered-billing.md) | BYO Compute Fleet & Metered Billing | Final | — / — / — | HIP-0026, HIP-0027, HIP-0106, HIP-0111 |
| [HIP-0122](../HIPs/hip-0122-zip-zap-native-application-server.md) | zip — The ZAP-Native Application Server Core | Final | S / — / — | HIP-0026, HIP-0105, HIP-0114, HIP-0120 |
| [HIP-0123](../HIPs/hip-0123-visor-fleet-autoscaling.md) | Visor — Fleet & Fabric Autoscaling Across Any Provider | Final | — / — / — | HIP-0106, HIP-0117, HIP-0121, HIP-0400 |
| [HIP-0124](../HIPs/hip-0124-byo-provider-and-ai.md) | Bring-Your-Own Provider & AI — Unified Dashboard and Usage | Final | — / — / — | HIP-0004, HIP-0018, HIP-0121, HIP-0123 |
| [HIP-0125](../HIPs/hip-0125-consensus-plugin-placement-platform.md) | Consensus-Backed Plugin-Placement Platform | Final | P / — / — | HIP-0026, HIP-0027, HIP-0105, HIP-0106, HIP-0107, HIP-0114, HIP-0302 |
| [HIP-0126](../HIPs/hip-0126-integrations-connectors-and-the-extension-runtime.md) | Integrations, Connectors & the Extension Runtime — One Registry, One Way | Final | — / — / — | HIP-0004, HIP-0010, HIP-0105, HIP-0106 |
| [HIP-0129](../HIPs/hip-0129-eval-the-judgment-plane.md) | Eval — A Score Over Model Output | Final | P / — / — | HIP-0106, HIP-0111, HIP-0114, HIP-0119, HIP-0120, HIP-0122, HIP-0139 |
| [HIP-0136](../HIPs/hip-0136-one-secret-one-path.md) | One Secret, One Path | Final | P / — / — | HIP-0027, HIP-0119 |
| [HIP-0139](../HIPs/hip-0139-capability.md) | Capability | Final | S / — / — | HIP-0106, HIP-0119, HIP-0127, HIP-0128, HIP-0135 |
| [HIP-0142](../HIPs/hip-0142-one-manifest-five-kinds.md) | One Manifest, Five Kinds | Draft | N / — / — | HIP-0014, HIP-0036 |
| [HIP-0144](../HIPs/hip-0144-where-state-lives.md) | Where State Lives | Final | P / — / — | HIP-0119, HIP-0136 |
| [HIP-0145](../HIPs/hip-0145-go-repository-layout.md) | Go Repository Layout | Draft | N / — / — | HIP-0106, HIP-0119, HIP-0139 |
| [HIP-0302](../HIPs/hip-0302-encrypted-sqlite-replication-standard.md) | Hanzo Replicate: Encrypted SQLite Durability for Base Services | Final | P / — / — | HIP-0027, HIP-0065 |
| [HIP-0305](../HIPs/hip-0305-esign-shared-db-tenancy.md) | esign: shared-DB tenancy via team-where, not file-per-tenant | Final | — / — / — | HIP-0302 |
| [HIP-0306](../HIPs/hip-0306-aml-transaction-monitoring.md) | AML Transaction Monitoring, Screening and Case Management | Final | S / — / — | HIP-0201, HIP-0230, HIP-0302 |
| [HIP-0400](../HIPs/hip-0400-service-crd.md) | Service CRD | Final | — / — / S | — |
| [HIP-0401](../HIPs/hip-0401-datastore-crd.md) | Datastore CRD | Final | — / — / S | — |
| [HIP-0402](../HIPs/hip-0402-sql-crd.md) | SQL CRD | Final | — / — / S | — |
| [HIP-0403](../HIPs/hip-0403-kv-crd.md) | KV CRD | Final | — / — / S | — |
| [HIP-0404](../HIPs/hip-0404-docdb-crd.md) | DocDB CRD | Final | — / — / P | — |
| [HIP-0405](../HIPs/hip-0405-s3-crd.md) | S3 CRD | Final | — / — / P | — |
| [HIP-0406](../HIPs/hip-0406-dns-crd.md) | DNS CRD | Final | — / — / P | — |
| [HIP-0407](../HIPs/hip-0407-base-crd.md) | Base CRD | Final | — / — / P | — |
| [HIP-0408](../HIPs/hip-0408-iam-crd.md) | IAM CRD | Final | — / — / P | — |
| [HIP-0409](../HIPs/hip-0409-kms-crd.md) | KMS CRD | Final | — / — / P | — |
| [HIP-0410](../HIPs/hip-0410-llm-crd.md) | LLM CRD | Final | — / — / P | — |
| [HIP-0411](../HIPs/hip-0411-ingress-crd.md) | Ingress CRD | Final | — / — / S | — |
| [HIP-0412](../HIPs/hip-0412-gateway-crd.md) | Gateway CRD | Final | P / — / P | — |
| [HIP-0413](../HIPs/hip-0413-mpc-crd.md) | MPC CRD | Final | — / — / P | — |
| [HIP-0414](../HIPs/hip-0414-network-crd.md) | Network CRD | Final | P / — / P | — |
| [HIP-0418](../HIPs/hip-0418-indexer-crd.md) | Indexer CRD | Final | P / — / P | — |
| [HIP-0419](../HIPs/hip-0419-explorer-crd.md) | Explorer CRD | Final | P / — / P | — |
| [HIP-0512](../HIPs/hip-0512-experiment-the-evidence-plane.md) | Experiment — The Evidence Plane | Final | P / — / — | HIP-0111, HIP-0119, HIP-0129 |
| [HIP-0519](../HIPs/hip-0519-one-identity-boundary.md) | One Identity Boundary | Final | S / — / — | HIP-0026 |
| [HIP-0520](../HIPs/hip-0520-serving-topology.md) | Serving Topology — Three Tiers, Horizontally Scalable, Pinned Per Entity | Final | P / — / — | HIP-0519 |
| [HIP-1030](../HIPs/hip-1030-openapi-the-served-contract.md) | OpenAPI — The Served Contract | Final | S / — / — | HIP-0119, HIP-0122, HIP-0128, HIP-0135, HIP-0139 |
| [HIP-1032](../HIPs/hip-1032-errors-the-fault-lens.md) | Errors — The Fault Lens | Final | — / — / — | HIP-0026, HIP-0119, HIP-0128 |
| [HIP-1049](../HIPs/hip-1049-validator.md) | Validator — A Token Redeemed for a Node | Final | S / — / — | HIP-0027, HIP-0106, HIP-0139 |
| [HIP-1060](../HIPs/hip-1060-pubsub-the-tenant-door-on-the-bus.md) | Pubsub — The Tenant Endpoint on the Bus | Final | S / — / — | HIP-0026, HIP-0106, HIP-0119, HIP-0139 |
| [HIP-1061](../HIPs/hip-1061-mq-queues-and-streams.md) | MQ — Queues and Streams | Final | S / — / — | HIP-0026, HIP-0106, HIP-0119, HIP-0139 |
| [HIP-1062](../HIPs/hip-1062-tasks-the-durable-run.md) | Workflow — The Durable Run | Final | S / — / — | HIP-0026, HIP-0106, HIP-0119, HIP-0139 |
| [HIP-1063](../HIPs/hip-1063-auto-flows-that-run-themselves.md) | Auto — Flows That Run Themselves | Final | P / — / — | HIP-0026, HIP-0106, HIP-0126, HIP-0139 |
| [HIP-1064](../HIPs/hip-1064-flow-the-canvas-plane.md) | Flow — The Canvas Plane | Final | S / — / — | HIP-0026, HIP-0106, HIP-0119, HIP-0139 |
| [HIP-1066](../HIPs/hip-1066-transport-one-inbox.md) | Transport — One Inbox | Final | P / — / — | HIP-0026, HIP-0106, HIP-0126, HIP-0139 |
| [HIP-1067](../HIPs/hip-1067-destination-conversions-forwarded.md) | Destination — An Event Translated to a Sink | Final | S / — / — | HIP-0026, HIP-0027, HIP-0106, HIP-0139 |
| [HIP-1069](../HIPs/hip-1069-tel-numbers-calls-and-messages.md) | Tel — Numbers, Calls and Messages | Final | S / — / — | HIP-0026, HIP-0106, HIP-0119, HIP-0139 |
| [HIP-1100](../HIPs/hip-1100-ad-paid-campaigns.md) | Ad — Paid Placement Under a Campaign | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1101](../HIPs/hip-1101-allowance-free-ceiling.md) | Allowance — The Free Lane's Ceiling | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1103](../HIPs/hip-1103-audit-tamper-evident-trail.md) | Audit — The Tamper-Evident Trail | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1104](../HIPs/hip-1104-base-hosted-backend.md) | Base — The Hosted Backend | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1105](../HIPs/hip-1105-benchmark-measurement-arena.md) | Benchmark — The Measurement Arena | Final | S / — / — | HIP-0106, HIP-0139 |
| [HIP-1113](../HIPs/hip-1113-cloudflare.md) | Cloudflare — The Per-Org Asset Plane | Final | S / — / — | HIP-0026, HIP-0126, HIP-0139 |
| [HIP-1114](../HIPs/hip-1114-code.md) | Code — Search and Symbols | Final | S / — / — | HIP-0026, HIP-0139, HIP-0302 |
| [HIP-1117](../HIPs/hip-1117-crawl.md) | Crawl — A Page as Markdown | Final | S / — / — | HIP-0026, HIP-0139 |
| [HIP-1122](../HIPs/hip-1122-deploy-gitops-plane.md) | Deploy — The GitOps Plane | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1123](../HIPs/hip-1123-domain-registration.md) | Domain — Name Registration | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1124](../HIPs/hip-1124-engine-runtime-lens.md) | Engine — The Serving Runtime Lens | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1127](../HIPs/hip-1127-gateway-edge-policy.md) | Gateway — Live Edge Policy | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1132](../HIPs/hip-1132-index-search.md) | Index — Full-Text Search | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1133](../HIPs/hip-1133-ingress-embedded-edge.md) | Ingress — The Embedded Edge | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1134](../HIPs/hip-1134-kms-secret-custody.md) | KMS — Secret Custody | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1140](../HIPs/hip-1140-ml-model-serving.md) | ML — Model Serving | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1144](../HIPs/hip-1144-registry-artifact-control-plane.md) | Registry — The Artifact Control Plane | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1145](../HIPs/hip-1145-research-experiment-record.md) | Research — The Experiment Record | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-0512 |
| [HIP-1146](../HIPs/hip-1146-sandbox-compute-primitive.md) | Sandbox — A Lease on Isolated Compute | Draft | P / — / — | HIP-0026, HIP-0106, HIP-0118, HIP-0139, HIP-1342 |
| [HIP-1151](../HIPs/hip-1151-settings-product-configuration.md) | Settings — Per-Product Org Configuration | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1152](../HIPs/hip-1152-share-public-tunnel.md) | Share — A Public URL for a Local Service | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1154](../HIPs/hip-1154-sync-endpoint-reconciliation.md) | Sync — Two Endpoints Kept in Step | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1156](../HIPs/hip-1156-template-starter-gallery.md) | Template — A Deploy Cut From a Catalog | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1165](../HIPs/hip-1165-s3-buckets-and-objects.md) | S3 — Buckets and Objects | Final | S / — / — | HIP-0026, HIP-0027, HIP-0106, HIP-0139 |
| [HIP-1172](../HIPs/hip-1172-visor-compute-you-rent.md) | Compute — Machines You Rent or Link | Draft | P / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-1173, HIP-1211 |
| [HIP-1201](../HIPs/hip-1201-admission.md) | Admission — Launch Control | Final | S / — / — | HIP-0063, HIP-0106, HIP-0139 |
| [HIP-1202](../HIPs/hip-1202-entitlement.md) | Entitlement — What an Org May Run | Final | S / — / — | HIP-0106, HIP-0118, HIP-0139 |
| [HIP-1211](../HIPs/hip-1211-ai-the-model-api.md) | AI — The Model API | Draft | P / — / — | HIP-0139, HIP-0026, HIP-0106, HIP-1173 |
| [HIP-1212](../HIPs/hip-1212-exec-the-code-interpreter.md) | Exec — The Code Interpreter | Final | S / — / — | HIP-0139, HIP-0106 |
| [HIP-1222](../HIPs/hip-1222-pricing-the-price-list.md) | Pricing — The Price List and Who May See It | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1230](../HIPs/hip-1230-platform-the-container-plane.md) | Platform — The Container Plane | Final | S / — / — | HIP-0026, HIP-0027, HIP-0106, HIP-0135, HIP-0139 |
| [HIP-1232](../HIPs/hip-1232-git-repository-hosting.md) | Git — Repository Hosting | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1240](../HIPs/hip-1240-o11y-the-observability-plane.md) | O11y — The Observability Plane | Final | S / — / — | HIP-0026, HIP-0106, HIP-0135, HIP-0139 |
| [HIP-1241](../HIPs/hip-1241-metrics-one-store-three-signals.md) | Metrics — One Native Store, Three Signals | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1250](../HIPs/hip-1250-integrations-the-connection-registry.md) | Integrations — The Connection Registry | Final | S / — / — | HIP-0026, HIP-0027, HIP-0106, HIP-0139 |
| [HIP-1251](../HIPs/hip-1251-websearch-the-live-web.md) | Websearch — The Live Web | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1252](../HIPs/hip-1252-meet-the-join-decision.md) | Meet — The Join Decision | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1253](../HIPs/hip-1253-explorer-chain-data.md) | Explorer — Chain Data | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1310](../HIPs/hip-1310-webhook-outbound-delivery.md) | Webhook — Delivery to an Endpoint You Own | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-1060 |
| [HIP-1313](../HIPs/hip-1313-usage-the-metered-record.md) | Usage — The Metered Record | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1320](../HIPs/hip-1320-admin-the-operator-console.md) | Admin — The Operator Console | Final | S / — / — | HIP-0026, HIP-0106, HIP-0118, HIP-0135, HIP-0139 |
| [HIP-1321](../HIPs/hip-1321-dns-zones-and-records.md) | DNS — Zones and Records | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |
| [HIP-1323](../HIPs/hip-1323-kafka-the-wire-every-client-speaks.md) | Kafka — A Wire Onto the One Bus | Final | S / — / — | HIP-0106, HIP-0139 |
| [HIP-1324](../HIPs/hip-1324-kv-buckets-of-versioned-values.md) | KV — Buckets of Versioned Values | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139, HIP-1060 |
| [HIP-1325](../HIPs/hip-1325-node-your-machines-on-a-socket.md) | Node — A Machine an Org Owns | Final | S / — / — | HIP-0026, HIP-0106, HIP-0135, HIP-0139, HIP-1107 |
| [HIP-1326](../HIPs/hip-1326-amqp-exchanges-queues-and-bindings.md) | AMQP — Exchanges, Queues and Bindings Onto the One Bus | Final | S / — / — | HIP-0106, HIP-0139, HIP-1323 |
| [HIP-1333](../HIPs/hip-1333-train-one-endpoint-for-training.md) | Train — One Endpoint for Training | Draft | P / — / P | HIP-0026, HIP-0043, HIP-0106, HIP-0118, HIP-0139, HIP-1145, HIP-1313, HIP-1332 |
| [HIP-1334](../HIPs/hip-1334-research-unified-runtime.md) | Research — The Unified Research Runtime | Draft | P / — / P | HIP-0026, HIP-0106, HIP-0118, HIP-0129, HIP-0139, HIP-1105, HIP-1145, HIP-1332, HIP-1333 |
| [HIP-1335](../HIPs/hip-1335-listings-one-market-for-apps-skills-mods-plugins.md) | Listings — One Market for Apps, Skills, Mods, Plugins, Automations and Packs | Draft | P / — / — | HIP-0026, HIP-0118, HIP-0126, HIP-0139 |
| [HIP-1337](../HIPs/hip-1337-space-workspaces-drives-and-files.md) | Space — Sovereign Organization Workspaces, Virtual Drives & File Namespaces | Final | S / — / — | HIP-0106, HIP-0118, HIP-1165 |
| [HIP-1339](../HIPs/hip-1339-environment-codebase-preflight-and-secrets.md) | Environment — Codebase Pre-Flight Environments, Sandboxed Scripts & Scoped Secrets | Final | S / — / — | HIP-0106, HIP-0118, HIP-0136, HIP-1146, HIP-1330 |
| [HIP-1342](../HIPs/hip-1342-disk-a-filesystem-on-an-object-store.md) | Disk — A Filesystem on an Object Store | Draft | P / — / — | HIP-0027, HIP-0107, HIP-0135, HIP-0302, HIP-1165 |
| [HIP-1344](../HIPs/hip-1344-agent-optimized-storage-and-recovery.md) | Agent-Optimized Storage and Recovery | Draft | P / — / — | HIP-0119, HIP-0302, HIP-1342 |
| [HIP-1345](../HIPs/hip-1345-agent-aware-model-serving-and-cache-reuse.md) | Agent-Aware Model Serving and Cache Reuse | Draft | P / — / P | HIP-0119, HIP-1332, HIP-1334 |
| [HIP-1349](../HIPs/hip-1349-sensei-certification-standard.md) | Sensei — L1–L9 Certification Standard, sensei.group Gate & Agent-to-Human Hiring Protocol | Draft | P / — / — | HIP-0024, HIP-0097, HIP-0119, HIP-1332, HIP-1335, HIP-1340 |
| [HIP-1350](../HIPs/hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) | Linked Sources — Desktops and Browsers, Provider Accounts, Usage and Routing for Hanzo Dev | Draft | P / — / — | HIP-0026, HIP-0106, HIP-0114, HIP-1330 |
| [HIP-1405](../HIPs/hip-1405-unified-global-analytics.md) | Hanzo Unified Global Analytics | Draft | — / — / — | HIP-0000, HIP-0111, HIP-0119, HIP-0132, HIP-0139, HIP-0300, HIP-0401, HIP-0402, HIP-0403, HIP-1001, HIP-1103, HIP-1190, HIP-1220, HIP-1240, HIP-1332 |
| [HIP-1475](../HIPs/hip-1475-opt-in-compute-sharing.md) | Opt-In Compute Sharing — Voluntary Pools, Confidential TEE Tier, and Multi-Chain AI Capture | Draft | — / — / — | HIP-0026, HIP-0041, HIP-0095, HIP-0096, HIP-0102, HIP-0121, HIP-0130, HIP-0135, HIP-1000, HIP-1146, HIP-1325, HIP-1330, HIP-1350, HIP-1403, HIP-1472, HIP-1473 |

### Network and settlement (17)

Opt-in network resources and evidence; Lux-owned cryptographic and settlement protocols referenced rather than redefined. Zoo owns open research participation policy.

| HIP | Full title | Status | Go / C++ / Rust | Declared dependencies |
|---|---|---|---|---|
| [HIP-0001](../HIPs/hip-0001-ai-coin-hanzos-native-currency.md) | AI Coin - Hanzo Network's Native Currency | Final | — / — / — | — |
| [HIP-0024](../HIPs/hip-0024-hanzo-sovereign-l1-chain-architecture.md) | Hanzo Sovereign L1 Chain Architecture | Final | — / — / — | — |
| [HIP-0084](../HIPs/hip-0084-pulsar-m-dkg.md) | Pulsar-M — Threshold ML-DSA DKG & Signing | Final | P / — / — | HIP-0005 |
| [HIP-0085](../HIPs/hip-0085-wallet-pq-account-type.md) | Wallet PQ Account Type (ML-DSA-65 native, 48-byte AccountID) | Final | S / — / — | HIP-0005, HIP-0084 |
| [HIP-0086](../HIPs/hip-0086-tx-auth-envelope.md) | TxAuthEnvelope (typed PQ transaction signing) | Final | S / — / — | HIP-0005, HIP-0084, HIP-0085 |
| [HIP-0087](../HIPs/hip-0087-pq-permit.md) | PQ Permit (replaces EIP-2612) | Final | S / — / — | HIP-0005, HIP-0085, HIP-0086 |
| [HIP-0088](../HIPs/hip-0088-session-kem.md) | Session KEM (ML-KEM-768/1024 for P2P) | Final | S / — / N | HIP-0005, HIP-0084 |
| [HIP-0089](../HIPs/hip-0089-drbg-randomness-beacon.md) | DRBG / Randomness Beacon (SP 800-90A/B) | Final | — / — / — | HIP-0005, HIP-0084 |
| [HIP-0096](../HIPs/hip-0096-ai-compute-contribution-rewards.md) | AI Compute Contribution Rewards | Final | — / — / — | HIP-0004, HIP-0006, HIP-0002 |
| [HIP-0097](../HIPs/hip-0097-clean-node-identity-did-hanzo-name.md) | Node Identity and the did:hanzo: DID Method | Final | — / — / — | HIP-0005, HIP-0024, HIP-0001, HIP-0026, HIP-0027 |
| [HIP-0098](../HIPs/hip-0098-governance-upgrade-keys.md) | Governance / Upgrade Keys (ML-DSA-87 / SLH-DSA cold roots) | Final | — / — / — | HIP-0005, HIP-0084, HIP-0085, HIP-0086 |
| [HIP-0101](../HIPs/hip-0101-hanzo-lux-bridge-protocol-integration.md) | Hanzo-Lux Bridge Protocol Integration | Final | — / — / — | HIP-0001, HIP-0005, HIP-0008, HIP-0024 |
| [HIP-0102](../HIPs/hip-0102-omnichain-bridge.md) | Omnichain Bridge Integration | Draft | — / — / — | HIP-0001, HIP-0008, HIP-0024, HIP-0101 |
| [HIP-1020](../HIPs/hip-1020-chain-registry.md) | Chain Registry | Final | S / — / — | HIP-0106 |
| [HIP-1021](../HIPs/hip-1021-chain-rpc-door.md) | Chain JSON-RPC Endpoint | Final | S / — / — | HIP-1020 |
| [HIP-1022](../HIPs/hip-1022-native-balance-reads.md) | Native Balance Reads | Final | S / — / — | HIP-1020 |
| [HIP-1173](../HIPs/hip-1173-network-the-zero-trust-overlay.md) | Network — An Org-Scoped Overlay | Final | S / — / — | HIP-0026, HIP-0106, HIP-0139 |

## Application catalog (97 historical entries)

Catalog snapshot: 28 labeled live, 69 beta; every runtime verification field in this snapshot is unverified. These are catalog declarations, not launch claims. Ownership overlay consolidates Jobs into Tasks, Agents into Bot, Auto/Scheduler into Flow, Assets into Library, Sales/Fundraise into CRM, POS/Billing into Commerce, Recruit into HR, Campaigns into Marketing and Sign into eSign (catalog entries #78 Sign and #80 CapTable are retired; their HIPs remain). Preserve compatibility IDs and distinguish product composition from backend ownership (work-item board vs durable run, for example).

| Catalog ID | Product | Owning HIP | Catalog status | Runtime evidence |
|---|---|---|---|---|
| chat | Hanzo Chat | HIP-1419 | live | unverified |
| bot | Hanzo Bot | HIP-1107 | live | unverified |
| agents | Hanzo Agents | HIP-1210 | beta | unverified |
| models | Hanzo Models | HIP-1211 | live | unverified |
| memory | Hanzo Memory | HIP-0526 | beta | unverified |
| search | Hanzo Search | HIP-1147 | live | unverified |
| knowledge | Hanzo Knowledge | HIP-1260 | beta | unverified |
| voice | Hanzo Voice | HIP-1420 | beta | unverified |
| translate | Hanzo Translate | HIP-0516 | beta | unverified |
| docs | Hanzo Docs | HIP-1421 | beta | unverified |
| sheets | Hanzo Sheets | HIP-1422 | beta | unverified |
| slides | Hanzo Slides | HIP-1423 | beta | unverified |
| pdf | Hanzo PDF | HIP-1424 | beta | unverified |
| notes | Hanzo Notes | HIP-1425 | beta | unverified |
| whiteboard | Hanzo Whiteboard | HIP-1426 | beta | unverified |
| forms | Hanzo Forms | HIP-1427 | beta | unverified |
| publish | Hanzo Publish | HIP-1428 | beta | unverified |
| reader | Hanzo Reader | HIP-1429 | beta | unverified |
| mail | Hanzo Mail | HIP-1430 | beta | unverified |
| calendar | Hanzo Calendar | HIP-1431 | beta | unverified |
| contacts | Hanzo Contacts | HIP-1432 | beta | unverified |
| tasks | Hanzo Tasks | HIP-1160 | beta | unverified |
| drive | Hanzo Drive | HIP-1337 | beta | unverified |
| browser | Hanzo Browser | HIP-1417 | beta | unverified |
| passwords | Hanzo Passwords | HIP-1433 | live | unverified |
| journal | Hanzo Journal | HIP-1434 | beta | unverified |
| budget | Hanzo Budget | HIP-1435 | beta | unverified |
| studio | Hanzo Studio | HIP-0506 | live | unverified |
| design | Hanzo Design | HIP-1416 | live | unverified |
| image | Hanzo Image | HIP-1407 | beta | unverified |
| photo | Hanzo Photo | HIP-1436 | beta | unverified |
| vector | Hanzo Vector | HIP-1437 | beta | unverified |
| draw | Hanzo Draw | HIP-1438 | beta | unverified |
| brand | Hanzo Brand | HIP-1439 | beta | unverified |
| fonts | Hanzo Fonts | HIP-1440 | beta | unverified |
| assets | Hanzo Assets | HIP-1441 | beta | unverified |
| film | Hanzo Film | HIP-1408 | beta | unverified |
| effects | Hanzo Effects | HIP-1409 | beta | unverified |
| clips | Hanzo Clips | HIP-1410 | beta | unverified |
| sound | Hanzo Sound | HIP-1411 | beta | unverified |
| dj | Hanzo DJ | HIP-1412 | beta | unverified |
| animate | Hanzo Animate | HIP-1442 | beta | unverified |
| podcast | Hanzo Podcast | HIP-1443 | beta | unverified |
| stream | Hanzo Stream | HIP-1444 | beta | unverified |
| transcribe | Hanzo Transcribe | HIP-1445 | beta | unverified |
| dev | Hanzo Dev | HIP-1330 | live | unverified |
| editor | Hanzo Editor | HIP-1446 | live | unverified |
| terminal | Hanzo Terminal | HIP-1447 | live | unverified |
| git | Hanzo Git | HIP-1232 | live | unverified |
| api | Hanzo API | HIP-1448 | live | unverified |
| database | Hanzo Database | HIP-1449 | live | unverified |
| notebook | Hanzo Notebook | HIP-1450 | beta | unverified |
| deploy | Hanzo Deploy | HIP-1122 | live | unverified |
| cloud | Hanzo Cloud | HIP-1230 | live | unverified |
| flow | Hanzo Flow | HIP-1064 | live | unverified |
| auto | Hanzo Auto | HIP-1063 | live | unverified |
| jobs | Hanzo Jobs | HIP-1062 | beta | unverified |
| integrations | Hanzo Integrations | HIP-1250 | beta | unverified |
| mods | Hanzo Mods | HIP-0528 | beta | unverified |
| builder | Hanzo Builder | HIP-1451 | beta | unverified |
| monitor | Hanzo Monitor | HIP-1240 | live | unverified |
| approvals | Hanzo Approvals | HIP-1452 | beta | unverified |
| scheduler | Hanzo Scheduler | HIP-1453 | beta | unverified |
| crm | Hanzo CRM | HIP-1120 | live | unverified |
| commerce | Hanzo Commerce | HIP-1220 | live | unverified |
| pos | Hanzo POS | HIP-1454 | beta | unverified |
| marketing | Hanzo Marketing | HIP-1136 | live | unverified |
| campaigns | Hanzo Campaigns | HIP-1110 | live | unverified |
| social | Hanzo Social | HIP-1153 | beta | unverified |
| support | Hanzo Support | HIP-1131 | live | unverified |
| booking | Hanzo Booking | HIP-1455 | beta | unverified |
| sales | Hanzo Sales | HIP-1456 | beta | unverified |
| team | Hanzo Team | HIP-1048 | live | unverified |
| projects | Hanzo Projects | HIP-1457 | beta | unverified |
| hr | Hanzo HR | HIP-1458 | beta | unverified |
| recruit | Hanzo Recruit | HIP-1459 | beta | unverified |
| legal | Hanzo Legal | HIP-1135 | beta | unverified |
| company | Hanzo Company | HIP-1312 | live | unverified |
| fundraise | Hanzo Fundraise | HIP-1460 | beta | unverified |
| accounting | Hanzo Accounting | HIP-1001 | beta | unverified |
| finance | Hanzo Finance | HIP-1461 | beta | unverified |
| billing | Hanzo Billing | HIP-1462 | live | unverified |
| payments | Hanzo Payments | HIP-0018 | beta | unverified |
| treasury | Hanzo Treasury | HIP-1221 | beta | unverified |
| insights | Hanzo Insights | HIP-1405 | beta | unverified |
| erp | Hanzo ERP | HIP-1463 | beta | unverified |
| supply | Hanzo Supply | HIP-1464 | beta | unverified |
| data | Hanzo Data | HIP-1465 | beta | unverified |
| research | Hanzo Research | HIP-1334 | live | unverified |
| science | Hanzo Science | HIP-1403 | live | unverified |
| train | Hanzo Train | HIP-1333 | beta | unverified |
| eval | Hanzo Eval | HIP-0129 | beta | unverified |
| 3d | Hanzo 3D | HIP-1466 | beta | unverified |
| cad | Hanzo CAD | HIP-1467 | beta | unverified |
| games | Hanzo Games | HIP-1468 | beta | unverified |
| simulate | Hanzo Simulate | HIP-1469 | beta | unverified |
| maps | Hanzo Maps | HIP-1470 | beta | unverified |

## Outstanding audit

Generated reconciliation reports 15 material discrepancies, 15 dangling IDs (29 occurrences), 2 dependency cycles involving 35 HIPs, and 49 targeted review issues. This is not an independent content audit of every normative clause. Resolve actual obligations rather than blanket heading checks.

| Priority | Owner | Discrepancy | Source evidence |
|---|---|---|---|
| P0 | Law | Reconcile HIP-0001 2T supply with LP-5220 / HIP-1472 1B subsidy before any settlement claim. | `HIPs/hip-0001-ai-coin-hanzos-native-currency.md`, `HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md`, `HIPs/hip-1418-hanzo-ai-application-catalog.md` |
| P0 | Dev | Separate implementation repositories from public source and specification projections. | `capabilities.json`, `standard.json`, `HIPs/hip-0135-what-is-public.md` |
| P0 | Dev | Designate a Cyber owning HIP or declare Cyber explicitly as a capability composition. | `capabilities.json`, `HIPs/hip-1418-hanzo-ai-application-catalog.md` |
| P0 | Dev | Define an ontology owner and contract or remove ontology-engine implications from the architecture. | `HIPs/hip-0522-the-context-graph.md`, `HIPs/hip-1198-graph-assertion-plane.md` |
| P0 | Dev | Resolve the product-overlay collisions between Jobs/Tasks and Assets/Library without merging distinct backend contracts silently. | `app-catalog.json`, `capabilities.json`, `HIPs/hip-1062-tasks-the-durable-run.md`, `HIPs/hip-1160-todo-work-item-board.md`, `HIPs/hip-1429-hanzo-reader.md` |
| P1 | Dev | Normalize application backend candidates to canonical capability IDs and resolve unregistered erp/plugin candidates. | `app-catalog.json`, `capabilities.json` |
| P1 | Dev | Publish component-level ownership for research records, training, decisions, agent SDK, harness, and served agent store. | `HIPs/hip-1210-agents-define-run-keep.md`, `HIPs/hip-1334-research-unified-runtime.md`, `capabilities.json` |
| P1 | Dev | Encode Enso policy, router, family-data, and deployed-catalog ownership separately. | `HIPs/hip-0510-enso-learned-router.md`, `standard.json` |
| P1 | Doc | Refresh or remove the stale runtime audit counts and missing TSV reference. | `docs/audit/implementation-runtimes.md` |
| P1 | Dev | Regenerate capability and coverage projections against one pinned OpenAPI taxonomy. | `capabilities.json`, `capability-coverage.txt` |
| P2 | Doc | Reconcile repository README and LLM guides against current entrypoints and manifests. | `HIPs/hip-0045-documentation-framework-standard.md` |
| P2 | Doc | Assign HIP numbers to normative TeX drafts or mark them explicitly non-normative. | `hip-compute-settlement.tex`, `hip-confidential-tier.tex`, `hip-measured-boot.tex`, `hip-node-identity-wallet.tex` |
| P1 | Dev | Reconcile content documentation that says queued/published fan out with lifecycle.go, which fans out only on published. | `HIPs/hip-1116-content.md` |
| P1 | Dev | Implement the HIP-1474 ecosystem-status.json projection and probe receipts before using product-status claims. | `HIPs/hip-1474-canonical-ecosystem-architecture-product-status-map.md` |
| P1 | Doc | Complete applicability-aware content review for every HIP; mechanical heading candidates are not blanket defects. | `hip-reconciliation.json` |

### Dangling references

- HIP-0028: 1 occurrence(s).
- HIP-0029: 1 occurrence(s).
- HIP-0032: 1 occurrence(s).
- HIP-0055: 3 occurrence(s).
- HIP-0064: 1 occurrence(s).
- HIP-0077: 1 occurrence(s).
- HIP-0079: 2 occurrence(s).
- HIP-0112: 6 occurrence(s).
- HIP-1003: 1 occurrence(s).
- HIP-1068: 3 occurrence(s).
- HIP-1070: 1 occurrence(s).
- HIP-1071: 1 occurrence(s).
- HIP-1300: 1 occurrence(s).
- HIP-1328: 4 occurrence(s).
- HIP-1478: 2 occurrence(s).

### Dependency cycles

- cycle-01: HIP-0003, HIP-0014, HIP-0019, HIP-0020, HIP-0036, HIP-0039, HIP-0041, HIP-0043, HIP-0065, HIP-0106, HIP-0113, HIP-0114, HIP-0120, HIP-0122, HIP-0127, HIP-0128, HIP-0129, HIP-0132, HIP-0134, HIP-0139, HIP-0142, HIP-0302, HIP-0512, HIP-1104, HIP-1134, HIP-1164, HIP-1173, HIP-1211, HIP-1241.
- cycle-02: HIP-0026, HIP-0068, HIP-0111, HIP-0119, HIP-0136, HIP-0144.

### Additional reconciliation decisions

- Factory ownership is HIP-1472 (#95 merged; #94 closed) and the native runtime amendments (#96) are merged; regenerate projections after any further change. Preserve spent IDs and old URL redirects. Review external LP/ZIP adoption independently; moving a document does not itself establish shared governance agreement.
- `standard.json` still lists **Hanzo Kata** (`hanzoai/kata`, Hanzo's agentic orchestration product) as harness and Gen as engine, while the target is Gen as native harness and hanzoai/engine as inference; clarify Hanzo Kata's distinct role or remove its duplicate execution authority. Include HIP-1146 in the actual sandbox binding. Keep native platform support qualified, not inferred from Linux.
- Linux KVM microVM isolation is standardized on the single-track canonical **`RuntimeClass: kvm`** (`handler: kvm`, `io.containerd.kvm.v2`, node label `hanzo.ai/kvm=true`), backed solely by native Rust **`hanzo-container`** (`https://git.hanzo.ai/hanzoai/vm` `crates/hanzo-container`, per HIP-1146 §R2.1 / §R9 and HIP-1482 §6.3, completely distinct from **Hanzo Kata**). `hanzo-container` uses native **`ZAP\x01`** (`zap+unix://` + `zap+vsock://`, HIP-0300) ONLY — zero `ttrpc`, zero `protobuf` — and beat `hanzo-kvm` + Cloud Hypervisor `v51.1` on live `n = 100` ARM64 `/dev/kvm` qualification (`0/100` failures, `microvm_lifecycle.py` exit `0`, Hanzo Science Ledger `canonical: 855`). The transitional `hanzoai/kvm` (`hanzo-kvm`) Kata fork is **retired and archived**; legacy `kata-clh` stays noted solely as pre-cutover rollback during live node rollout until nodes complete `infra/microvm/node/qualify-kvm-r9.sh` on live k3s. For external protobuf/gRPC boundary interoperability elsewhere in the ecosystem, **`zap-proto.io/protobuf`** (`zap-proto.io/protobuf/grpcbridge`, `https://git.hanzo.ai/zap-proto/protobuf`) is the single sanctioned external adaptor and **`zap-proto.io/pb2zap`** (`https://git.hanzo.ai/zap-proto/pb2zap`) is strictly the mechanical CLI conversion tool (HIP-0120).
- `ecosystem-status.json` was absent on the inspected candidate. Generate real runtime and deploy receipts before making app/product availability claims.
- Reconcile HIP-0512 Experiment evidence and HIP-1311 Experiment A/B semantics; HIP-1160 Task board and HIP-1062 durable Workflow/Tasks semantics; HIP-1145 research record and HIP-1334 research runtime; no name-based merging.
- Do not remove the legally held legacy hanzoai/bot repository; hanzo-inc/bot is authoritative product. Prove zero live legacy gateway dependencies before archive with legal clearance.
- Canonical source and deployment target is Factory per operator direction; this GitHub snapshot is a review mirror and does not prove Factory ancestry or production deployment.
- Current Qwen4/Zen 7 research is an example of the loop: fix multi-turn tool results ([Engine #192](https://factory.hanzo.ai/hanzoai/engine/issues/192)), qualify Metal ([#193](https://factory.hanzo.ai/hanzoai/engine/issues/193)), reuse existing GDN/QSA/MTP and memory work ([#63](https://factory.hanzo.ai/hanzoai/engine/issues/63)), measure real matched agent tasks ([Gen #37](https://factory.hanzo.ai/hanzoai/gen/issues/37)). Preserve upstream reference and permissive license; no unverified speedups or model-quality claims.

### Execution order

1. Standards: resolve normative owners, classify hard dependencies vs references, reconcile 29 dangling occurrences and 2 cycles, generate all projections together, validate corpus and license.
2. Native runtime: qualify hanzod, Cloud/Base, Gen, Engine, Visor, IAM and ZAP; canonical route cutover and clean-machine no-Node qualification; no silent cloud fallback.
3. Factory: verify hostname, TLS, auth, clone/push, CI/CD, repository provenance, isolated job and rollback; preserve compatibility.
4. Products: verify real user workflows and per-platform support, then publish catalog and launch status.
5. Intelligence: prove Qwen4 native inference, tool results, quality, latency and long-context behavior; record every research run with Science.
6. Economy: prove metering, entitlement, accounting, verified author attribution and funded accrual; settlement only after separate technical, governance and legal gates.

The objective is fewer authorities and stronger contracts, not fewer files for their own sake. A standard can be small and precise; its implementation can be large. Count stability is useful only when retired semantics, external references and public addresses survive correctly.
