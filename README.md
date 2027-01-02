# Hanzo Improvement Proposals (HIPs)

[![Open in Hanzo](https://hanzo.app/badges/open-in-hanzo.svg)](https://hanzo.app/dev/open?repo=git.zt/hanzoai/hips&ref=main&action=open) [![Edit with Hanzo](https://hanzo.app/badges/edit-with-hanzo.svg)](https://hanzo.app/dev/open?repo=git.zt/hanzoai/hips&ref=main&action=edit)

Hanzo Improvement Proposals (HIPs) are the primary mechanism for proposing new features, gathering community input, and documenting design decisions for the [Hanzo AI](https://hanzo.ai) ecosystem. This process ensures that changes to the Hanzo platform are transparently reviewed and achieve community consensus before implementation.

## Infrastructure coordination

[HIP-0125](HIPs/hip-0125-consensus-plugin-placement-platform.md) defines **Hanzo HA** (`hanzoai/ha`, backed by **Lux Consensus** Quasar algorithms from `git.zt/luxdao/consensus/protocol/quasar`) as the single coordination authority securing the cloud, network/ingress, data planes, and blockchain chains, with **Kine** (`hanzoai/kine`) retained as the Kubernetes compatibility adapter. [HIP-0520](HIPs/hip-0520-serving-topology.md) defines the separate **Ingress** (canonical L4/L7 networking and consensus-backed failover plane; legacy `hanzo-ha-proxy` and embedded Rust HA proxy retired), **Gateway**, and **Cloud** serving planes.

| Canonical Term | Repository / Module | Authoritative Role |
|---|---|---|
| **Lux Consensus** | `git.zt/luxdao/consensus` | Quasar consensus algorithms |
| **Hanzo HA** | `hanzoai/ha` | Infrastructure coordination (membership, placement, writer leases, fencing epochs) |
| **Kine** | `hanzoai/kine` | Kubernetes etcd-compatible adapter |
| **Universe** | `hanzoai/universe` | Desired state declarations |
| **Operator** | `hanzoai/operator` | Workload lifecycle reconciliation, promotion, and repair |
| **Ingress** | `hanzoai/ingress` | L4/L7 networking, TLS termination, and consensus-backed routing |
| **Gateway** | `hanzoai/gateway` | Stateless API trust boundary (identity, policy, rate limits) |
| **Cloud** | `hanzoai/cloud` | Application runtime and plugin API routing |

## What is a HIP?

A Hanzo Improvement Proposal (HIP) is a design document that provides information to the Hanzo community about a proposed change to the system. HIPs serve as the formal pathway to introduce improvements and build agreement on their adoption. They are used for:
- Proposing new AI architectures, models, and infrastructure
- Defining standards for agent frameworks, protocols, and interfaces
- Collecting community input on platform design
- Documenting design decisions with pedagogical context (why we built what we built)

## Quick Start

- New to HIPs? Begin with [HIP-0000](./HIPs/hip-0000-hanzo-ai-architecture-framework.md), the architecture map, then follow the [guided learning paths](#guided-learning-paths).
- Create a new HIP: copy [`docs/templates/hip-template.md`](./docs/templates/hip-template.md)
  to `HIPs/hip-<NNNN>-<slug>.md`, then run `python3 scripts/lint-hips.py`
- View all HIPs: See the complete index below

## HIP Index

`status:` is one word for a whole proposal, so it cannot say that Go has a thing and Rust does not. A HIP may also carry `implementation-go`, `implementation-cpp`, `implementation-rust`. An empty cell is not `none` — it means nobody has read that runtime yet, and the two are counted apart here.

| | shipped | partial | none | not assessed |
|:--|--:|--:|--:|--:|
| Go | 173 | 67 | 3 | 248 |
| C++ | 1 | 5 | 0 | 485 |
| Rust | 22 | 65 | 3 | 401 |

| Number | Title | Type | Category | Status | Go | C++ | Rust |
|:-------|:------|:-----|:---------|:-------|:--|:--|:--|
| [HIP-0000](./HIPs/hip-0000-hanzo-ai-architecture-framework.md) | Hanzo AI Architecture & Framework | Meta | Meta | Living | - | - | - |
| [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md) | AI Coin - Hanzo Network's Native Currency | Standards Track | Core | Final | - | - | - |
| [HIP-0002](./HIPs/hip-0002-hamiltonian-large-language-models-hllms-specification.md) | Hamiltonian Large Language Models (HLLMs) Specification | Standards Track | Core | Draft | - | - | - |
| [HIP-0003](./HIPs/hip-0003-jin-multimodal-ai-architecture.md) | Jin — Predictive Latent State and Bounded One-Step D... | Standards Track | Core | Draft | - | - | - |
| [HIP-0004](./HIPs/hip-0004-llm-gateway-unified-ai-provider-interface.md) | LLM Gateway - Unified AI Provider Interface | Standards Track | Interface | Final | shipped | - | - |
| [HIP-0005](./HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md) | Post-Quantum Security for AI Infrastructure | Standards Track | Security | Final | partial | - | partial |
| [HIP-0006](./HIPs/hip-0006-per-user-fine-tuning-architecture-for-personalized-ai.md) | Per-User Fine-Tuning Architecture for Personalized AI | Standards Track | Core | Final | - | - | - |
| [HIP-0007](./HIPs/hip-0007-active-inference-integration-for-hamiltonian-llms.md) | Active Inference — Local Beliefs, World Models and P... | Standards Track | Core | Final | - | - | partial |
| [HIP-0008](./HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md) | HMM (Hamiltonian Market Maker) - Constant-Product Ex... | Standards Track | Core | Final | - | - | - |
| [HIP-0009](./HIPs/hip-0009-agent-sdk-multi-agent-orchestration-framework.md) | Agent SDK - Multi-Agent Orchestration Framework | Standards Track | Core | Final | partial | - | - |
| [HIP-0010](./HIPs/hip-0010-model-context-protocol-mcp-integration-standards.md) | Model Context Protocol (MCP) Integration Standards | Standards Track | Interface | Final | - | - | shipped |
| [HIP-0014](./HIPs/hip-0014-application-deployment-standard.md) | Application Deployment Standard | Standards Track | Infrastructure | Final | - | - | - |
| [HIP-0015](./HIPs/hip-0015-computer-control-standard.md) | Computer Control Standard | Standards Track | Interface | Final | - | - | partial |
| [HIP-0018](./HIPs/hip-0018-payment-processing-standard.md) | Payment Processing Standard | Standards Track | Interface | Draft | - | - | - |
| [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md) | Tensor Operations Standard | Standards Track | Core | Final | - | partial | partial |
| [HIP-0020](./HIPs/hip-0020-blockchain-node-standard.md) | Blockchain Node Standard | Standards Track | Core | Final | - | - | partial |
| [HIP-0024](./HIPs/hip-0024-hanzo-sovereign-l1-chain-architecture.md) | Hanzo Sovereign L1 Chain Architecture | Standards Track | Core | Final | - | - | - |
| [HIP-0025](./HIPs/hip-0025-bot-agent-wallet-rpc-billing-protocol.md) | Bot Agent Wallet & RPC Billing Protocol | Standards Track | Core | Final | - | - | - |
| [HIP-0026](./HIPs/hip-0026-identity-access-management-standard.md) | Identity & Access Management Standard | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0027](./HIPs/hip-0027-secrets-management-standard.md) | Secrets Management Standard | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0033](./HIPs/hip-0033-container-registry-standard.md) | Container Registry Standard | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0036](./HIPs/hip-0036-ci-cd-build-system-standard.md) | CI/CD Build System Standard | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0038](./HIPs/hip-0038-admin-console-standard.md) | Admin Console Standard | Standards Track | Interface | Draft | - | - | - |
| [HIP-0039](./HIPs/hip-0039-zen-model-architecture.md) | Zen — The Open-Weight Generative Family | Standards Track | Core | Final | - | - | - |
| [HIP-0040](./HIPs/hip-0040-multi-language-sdk-standard.md) | Multi-Language SDK Standard | Standards Track | Interface | Final | shipped | - | partial |
| [HIP-0041](./HIPs/hip-0041-cli-standard.md) | The Hanzo CLI — a Projection of the Served API | Standards Track | Interface | Final | - | - | shipped |
| [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) | Hanzo Engine — LLM Inference Engine Standard | Standards Track | Core | Final | - | shipped | shipped |
| [HIP-0044](./HIPs/hip-0044-answer-and-the-six-accessors.md) | Answer — Budget, Policy, Audit, Search, KB and Graph... | Standards Track | Interface | Draft | none | - | - |
| [HIP-0045](./HIPs/hip-0045-documentation-framework-standard.md) | Documentation Framework Standard | Standards Track | Interface | Final | - | - | - |
| [HIP-0049](./HIPs/hip-0049-dns-service-standard.md) | DNS Service Standard | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0050](./HIPs/hip-0050-edge-computing-standard.md) | Hanzo Edge — Edge AI Runtime Standard | Standards Track | Infrastructure | Final | - | - | partial |
| [HIP-0053](./HIPs/hip-0053-visor-monitoring-standard.md) | Visor Monitoring & Supervision Standard | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-0054](./HIPs/hip-0054-zero-trust-architecture-standard.md) | Zero Trust Architecture Standard | Standards Track | Security | Final | shipped | - | shipped |
| [HIP-0060](./HIPs/hip-0060-serverless-functions-standard.md) | Serverless Functions (FaaS) Standard | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0061](./HIPs/hip-0061-notification-service-standard.md) | Notification & Messaging Service Standard | Standards Track | Interface | Draft | - | - | - |
| [HIP-0063](./HIPs/hip-0063-feature-flags-standard.md) | Feature Flags Standard | Standards Track | Interface | Final | shipped | - | - |
| [HIP-0065](./HIPs/hip-0065-backup-disaster-recovery-standard.md) | Backup & Disaster Recovery Standard | Standards Track | Infrastructure | Final | - | - | - |
| [HIP-0068](./HIPs/hip-0068-ingress-standard.md) | Ingress Standard | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0069](./HIPs/hip-0069-service-discovery-and-auto-bridge.md) | ZAP Mesh — One Bus for Every Node | Standards Track | Infrastructure | Draft | - | - | partial |
| [HIP-0074](./HIPs/hip-0074-software-bill-of-materials-standard.md) | Software Bill of Materials & Git Stamp Standard | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0084](./HIPs/hip-0084-pulsar-m-dkg.md) | Pulsar-M — Threshold ML-DSA DKG & Signing | Standards Track | Cryptography | Final | partial | - | - |
| [HIP-0085](./HIPs/hip-0085-wallet-pq-account-type.md) | Wallet PQ Account Type (ML-DSA-65 native, 48-byte Ac... | Standards Track | Cryptography | Final | shipped | - | - |
| [HIP-0086](./HIPs/hip-0086-tx-auth-envelope.md) | TxAuthEnvelope (typed PQ transaction signing) | Standards Track | Cryptography | Final | shipped | - | - |
| [HIP-0087](./HIPs/hip-0087-pq-permit.md) | PQ Permit (replaces EIP-2612) | Standards Track | Cryptography | Final | shipped | - | - |
| [HIP-0088](./HIPs/hip-0088-session-kem.md) | Session KEM (ML-KEM-768/1024 for P2P) | Standards Track | Cryptography | Final | shipped | - | none |
| [HIP-0089](./HIPs/hip-0089-drbg-randomness-beacon.md) | DRBG / Randomness Beacon (SP 800-90A/B) | Standards Track | Cryptography | Final | - | - | - |
| [HIP-0095](./HIPs/hip-0095-qos-challenge-system.md) | QoS Challenge System | Standards Track | Core | Draft | - | - | - |
| [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md) | AI Compute Contribution Rewards | Standards Track | Core | Final | - | - | - |
| [HIP-0097](./HIPs/hip-0097-clean-node-identity-did-hanzo-name.md) | Node Identity and the did:hanzo: DID Method | Standards Track | Core | Final | - | - | - |
| [HIP-0098](./HIPs/hip-0098-governance-upgrade-keys.md) | Governance / Upgrade Keys (ML-DSA-87 / SLH-DSA cold ... | Standards Track | Cryptography | Final | - | - | - |
| [HIP-0101](./HIPs/hip-0101-hanzo-lux-bridge-protocol-integration.md) | Hanzo-Lux Bridge Protocol Integration | Standards Track | Bridge | Final | - | - | - |
| [HIP-0102](./HIPs/hip-0102-omnichain-bridge.md) | Omnichain Bridge Integration | Standards Track | Bridge | Draft | - | - | - |
| [HIP-0103](./HIPs/hip-0103-bridge-pq-only-profile.md) | Bridge PQ-Only Profile | Standards Track | Infrastructure | Final | - | - | - |
| [HIP-0104](./HIPs/hip-0104-contract-auth-via-zchain-proof.md) | Contract Auth via Z-Chain Proof | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0105](./HIPs/hip-0105-in-process-extension-runtime-standard.md) | In-Process Extension Runtime Standard | Standards Track | Infrastructure | Final | shipped | - | partial |
| [HIP-0106](./HIPs/hip-0106-hanzo-plugin-contract.md) | The Hanzo Plugin Contract | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0107](./HIPs/hip-0107-streaming-replication-over-vfs.md) | Streaming Replication over VFS | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0108](./HIPs/hip-0108-on-demand-supervisor.md) | On-Demand Subsystem Supervisor + Warm Pool | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0109](./HIPs/hip-0109-hanzo-ml-cloud-toolkit.md) | Hanzo ML Cloud Toolkit | Standards Track | Infrastructure | Final | - | - | - |
| [HIP-0111](./HIPs/hip-0111-iam-authentication-standard.md) | Hanzo IAM Authentication Standard | Standards Track | Infrastructure | Final | - | - | partial |
| [HIP-0113](./HIPs/hip-0113-cognitive-sidecar-and-hanzo-engine-provider-runtime.md) | Cognitive Sidecar & Hanzo Engine Provider Runtime fo... | Standards Track | Core | Final | - | - | partial |
| [HIP-0114](./HIPs/hip-0114-zap-inter-vm-cognitive-transport.md) | ZAP — Inter-VM Cognitive Transport for Thinking Chains | Standards Track | Core | Draft | partial | - | partial |
| [HIP-0115](./HIPs/hip-0115-hanzo-frontend-delivery.md) | Hanzo Frontend Delivery | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0117](./HIPs/hip-0117-cloud-in-a-box.md) | Cloud-in-a-Box — One Binary, Three Modes | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0118](./HIPs/hip-0118-superadmin-and-tenant-isolation-model.md) | SuperAdmin & Tenant Isolation Model | Standards Track | Security | Final | shipped | - | - |
| [HIP-0119](./HIPs/hip-0119-hanzo-service-conventions.md) | Hanzo Service Conventions | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md) | ZAP-Native Transport & gRPC Elimination | Standards Track | Core | Final | shipped | partial | shipped |
| [HIP-0121](./HIPs/hip-0121-byo-compute-fleet-and-metered-billing.md) | BYO Compute Fleet & Metered Billing | Standards Track | Core | Final | - | - | - |
| [HIP-0122](./HIPs/hip-0122-zip-zap-native-application-server.md) | zip — The ZAP-Native Application Server Core | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0123](./HIPs/hip-0123-visor-fleet-autoscaling.md) | Visor — Fleet & Fabric Autoscaling Across Any Provider | Standards Track | Infrastructure | Final | - | - | - |
| [HIP-0124](./HIPs/hip-0124-byo-provider-and-ai.md) | Bring-Your-Own Provider & AI — Unified Dashboard and... | Standards Track | Platform | Final | - | - | - |
| [HIP-0125](./HIPs/hip-0125-consensus-plugin-placement-platform.md) | Consensus-Backed Plugin-Placement Platform | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0126](./HIPs/hip-0126-integrations-connectors-and-the-extension-runtime.md) | Integrations, Connectors & the Extension Runtime — O... | Standards Track | Interface | Final | - | - | - |
| [HIP-0127](./HIPs/hip-0127-v8-architecture-distribution-language-seam.md) | V8 · Open Edition — Architecture, Distribution & the... | Standards Track | Meta | Final | - | - | - |
| [HIP-0128](./HIPs/hip-0128-resource-surface-standard.md) | Resource Surface Standard — Generated REST over ZAP | Standards Track | Core | Final | shipped | - | - |
| [HIP-0129](./HIPs/hip-0129-eval-the-judgment-plane.md) | Eval — A Score Over Model Output | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0130](./HIPs/hip-0130-open-core-split.md) | Open-Core Split — the Tenancy Line, the Composition ... | Standards Track | Core | Final | partial | - | - |
| [HIP-0132](./HIPs/hip-0132-one-telemetry-plane.md) | One Telemetry Plane — One Endpoint, One Schema, Many... | Standards Track | Infrastructure | Final | partial | - | partial |
| [HIP-0133](./HIPs/hip-0133-entity-groups.md) | Entity Groups — Placement, Durability, Splitting and... | Standards Track | Core | Final | partial | - | - |
| [HIP-0134](./HIPs/hip-0134-one-process-one-socket-one-identity.md) | One Process, One Socket, One Identity | Standards Track | Core | Final | shipped | - | - |
| [HIP-0135](./HIPs/hip-0135-what-is-public.md) | What Is Public | Process | Governance | Living | - | - | - |
| [HIP-0136](./HIPs/hip-0136-one-secret-one-path.md) | One Secret, One Path | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0137](./HIPs/hip-0137-one-license.md) | One License | Process | Governance | Living | - | - | - |
| [HIP-0139](./HIPs/hip-0139-capability.md) | Capability | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0140](./HIPs/hip-0140-proposing-a-capability.md) | Proposing a Capability | Meta | Core | Living | - | - | - |
| [HIP-0141](./HIPs/hip-0141-substitution.md) | Substitution | Standards Track | Core | Final | - | - | - |
| [HIP-0142](./HIPs/hip-0142-one-manifest-five-kinds.md) | One Manifest, Five Kinds | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0143](./HIPs/hip-0143-egress-outbound-trust-boundary.md) | Egress — The Outbound Trust Boundary | Standards Track | Security | Final | shipped | - | - |
| [HIP-0144](./HIPs/hip-0144-where-state-lives.md) | Where State Lives | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0145](./HIPs/hip-0145-go-repository-layout.md) | Go Repository Layout | Standards Track | Infrastructure | Draft | none | - | - |
| [HIP-0200](./HIPs/hip-0200-responsible-ai-principles.md) | Responsible AI Principles and Commitments | Meta | Governance | Living | - | - | - |
| [HIP-0201](./HIPs/hip-0201-model-risk-management.md) | Model Risk Management | Meta | Governance | Living | - | - | - |
| [HIP-0210](./HIPs/hip-0210-safety-evaluation-framework.md) | Safety Evaluation Framework | Meta | Governance | Living | - | - | - |
| [HIP-0220](./HIPs/hip-0220-bias-detection-mitigation.md) | Bias Detection & Mitigation | Meta | Governance | Living | - | - | - |
| [HIP-0230](./HIPs/hip-0230-ai-transparency-explainability.md) | AI Transparency & Explainability | Meta | Governance | Living | - | - | - |
| [HIP-0240](./HIPs/hip-0240-ai-incident-response.md) | AI Incident Response | Meta | Governance | Living | - | - | - |
| [HIP-0250](./HIPs/hip-0250-sustainability-standards-alignment.md) | Sustainability Standards Alignment Matrix | Meta | Governance | Living | - | - | - |
| [HIP-0251](./HIPs/hip-0251-ai-compute-carbon-footprint.md) | AI Compute Carbon Footprint | Meta | Governance | Living | - | - | - |
| [HIP-0260](./HIPs/hip-0260-efficient-model-practices.md) | Efficient Model Practices | Meta | Governance | Living | - | - | - |
| [HIP-0270](./HIPs/hip-0270-ai-supply-chain-responsibility.md) | AI Supply Chain Responsibility | Meta | Governance | Living | - | - | - |
| [HIP-0300](./HIPs/hip-0300-unified-mcp.md) | Unified MCP — one endpoint, and local servers that f... | Standards Track | Interface | Final | shipped | - | partial |
| [HIP-0301](./HIPs/hip-0301-python-sdk-agent-runtime-protocols.md) | Agent Runtime Protocols & Cross-Platform Parity | Standards Track | Core | Final | - | - | - |
| [HIP-0302](./HIPs/hip-0302-encrypted-sqlite-replication-standard.md) | Hanzo Replicate: Encrypted SQLite Durability for Bas... | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0303](./HIPs/hip-0303-brand-sovereignty-and-federation-discovery.md) | Hanzo adopts LP-0010: Brand Sovereignty and Federati... | Meta | Governance | Living | - | - | - |
| [HIP-0305](./HIPs/hip-0305-esign-shared-db-tenancy.md) | esign: shared-DB tenancy via team-where, not file-pe... | Standards Track | Infrastructure | Final | - | - | - |
| [HIP-0306](./HIPs/hip-0306-aml-transaction-monitoring.md) | AML Transaction Monitoring, Screening and Case Manag... | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0310](./HIPs/hip-0310-leaderless-permissionless-open-superintelligence-protocol.md) | Leaderless Permissionless Open Superintelligence Pro... | Standards Track | Core | Draft | - | - | partial |
| [HIP-0311](./HIPs/hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) | Hanzo Intelligence Index (HII v1.0), Science & Engin... | Standards Track | Core | Draft | - | - | partial |
| [HIP-0312](./HIPs/hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md) | Decentralized AI Improvement NFTs, Human Expert Cura... | Standards Track | Governance | Draft | - | - | partial |
| [HIP-0313](./HIPs/hip-0313-zenlm-dao-genesis-thinking-nodes-and-autonomous-posi-network.md) | ZenLM DAO Genesis, Thinking Nodes & Autonomous PoSI ... | Standards Track | Core | Draft | - | - | partial |
| [HIP-0369](./HIPs/hip-0369-satori1-recursive-latent-architecture.md) | Satori-1: Recursive Latent Architecture (SATORI) | Standards Track | Core | Draft | - | - | - |
| [HIP-0400](./HIPs/hip-0400-service-crd.md) | Service CRD | Standards Track | Operator | Final | - | - | shipped |
| [HIP-0401](./HIPs/hip-0401-datastore-crd.md) | Datastore CRD | Standards Track | Operator | Final | - | - | shipped |
| [HIP-0402](./HIPs/hip-0402-sql-crd.md) | SQL CRD | Standards Track | Operator | Final | - | - | shipped |
| [HIP-0403](./HIPs/hip-0403-kv-crd.md) | KV CRD | Standards Track | Operator | Final | shipped | - | shipped |
| [HIP-0404](./HIPs/hip-0404-docdb-crd.md) | DocDB CRD | Standards Track | Operator | Final | - | - | partial |
| [HIP-0405](./HIPs/hip-0405-s3-crd.md) | S3 CRD | Standards Track | Operator | Draft | - | - | partial |
| [HIP-0406](./HIPs/hip-0406-dns-crd.md) | DNS CRD | Standards Track | Operator | Final | - | - | partial |
| [HIP-0407](./HIPs/hip-0407-base-crd.md) | Base CRD | Standards Track | Operator | Final | - | - | partial |
| [HIP-0408](./HIPs/hip-0408-iam-crd.md) | IAM CRD | Standards Track | Operator | Final | - | - | partial |
| [HIP-0409](./HIPs/hip-0409-kms-crd.md) | KMS CRD | Standards Track | Operator | Final | shipped | - | partial |
| [HIP-0410](./HIPs/hip-0410-llm-crd.md) | LLM CRD | Standards Track | Operator | Final | - | - | partial |
| [HIP-0411](./HIPs/hip-0411-ingress-crd.md) | Ingress CRD | Standards Track | Operator | Final | - | - | shipped |
| [HIP-0412](./HIPs/hip-0412-gateway-crd.md) | Gateway CRD | Standards Track | Operator | Final | partial | - | partial |
| [HIP-0413](./HIPs/hip-0413-mpc-crd.md) | MPC CRD | Standards Track | Operator | Final | shipped | - | partial |
| [HIP-0414](./HIPs/hip-0414-network-crd.md) | Network CRD | Standards Track | Operator | Final | partial | - | partial |
| [HIP-0418](./HIPs/hip-0418-indexer-crd.md) | Indexer CRD | Standards Track | Operator | Final | partial | - | partial |
| [HIP-0419](./HIPs/hip-0419-explorer-crd.md) | Explorer CRD | Standards Track | Operator | Final | partial | - | partial |
| [HIP-0449](./HIPs/hip-0449-hanzo-login.md) | hanzo-login | Informational | Application | Final | - | - | - |
| [HIP-0504](./HIPs/hip-0504-unified-design-system.md) | Unified Cross-Platform Design System | Standards Track | Interface | Final | - | - | - |
| [HIP-0506](./HIPs/hip-0506-hanzo-studio-agentic-creative-runtime.md) | Hanzo Studio — Agentic Multi-Modal Creative Runtime | Standards Track | Application | Final | - | - | - |
| [HIP-0510](./HIPs/hip-0510-enso-learned-router.md) | Enso — The Router Family, Learned Per-Request Routin... | Standards Track | Core | Final | shipped | - | shipped |
| [HIP-0511](./HIPs/hip-0511-model-families.md) | Model Families and Seven Research Programs — Satori,... | Informational | Core | Living | - | - | - |
| [HIP-0512](./HIPs/hip-0512-experiment-the-evidence-plane.md) | Experiment — The Evidence Plane | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0516](./HIPs/hip-0516-translate.md) | Translate — One Endpoint, Two Tiers, Permissive Weights | Standards Track | Core | Final | shipped | - | - |
| [HIP-0517](./HIPs/hip-0517-branch-naming.md) | Branch Naming — main is the Trunk, Everywhere | Process | Meta | Living | - | - | - |
| [HIP-0518](./HIPs/hip-0518-aml-the-obligation-plane.md) | AML — The Obligation Plane | Standards Track | Interface | Final | shipped | - | - |
| [HIP-0519](./HIPs/hip-0519-one-identity-boundary.md) | One Identity Boundary | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-0520](./HIPs/hip-0520-serving-topology.md) | Serving Topology — Three Tiers, Horizontally Scalabl... | Standards Track | Infrastructure | Final | partial | - | - |
| [HIP-0521](./HIPs/hip-0521-org-hierarchy.md) | Org Hierarchy | Standards Track | Security | Final | - | - | - |
| [HIP-0522](./HIPs/hip-0522-the-context-graph.md) | The Context Graph — Edges, Decisions and Derivation ... | Standards Track | Core | Final | partial | - | - |
| [HIP-0523](./HIPs/hip-0523-channels-one-store-two-views-many-bridges.md) | Channels — One Store, Two Views, Many Bridges | Standards Track | Core | Final | partial | - | - |
| [HIP-0524](./HIPs/hip-0524-the-personal-agent.md) | The Personal Agent — What It May Send Without You | Standards Track | Core | Final | partial | - | - |
| [HIP-0525](./HIPs/hip-0525-rendezvous.md) | Rendezvous — When Every Participant Is a Machine | Standards Track | Core | Draft | - | - | - |
| [HIP-0526](./HIPs/hip-0526-semantic-memory.md) | Semantic Memory — The Substrate Under the Graph | Standards Track | Core | Draft | partial | - | - |
| [HIP-0527](./HIPs/hip-0527-tenancy.md) | Tenancy | Standards Track | Security | Draft | partial | - | - |
| [HIP-0528](./HIPs/hip-0528-mods-the-app-sdk.md) | Mods — The App SDK | Standards Track | Interface | Draft | none | - | - |
| [HIP-0529](./HIPs/hip-0529-unified-settings.md) | Unified Settings — One Control Plane for Hanzo | Informational | Interface | Draft | - | - | - |
| [HIP-0902](./HIPs/hip-0902-proof-of-code.md) | Proof of Code — Consensus over Git Refs | Standards Track | Core | Final | - | - | - |
| [HIP-0903](./HIPs/hip-0903-agentic-company.md) | The Agentic Company — Autonomous Firms on Hanzo | Informational | Meta | Final | - | - | - |
| [HIP-0904](./HIPs/hip-0904-zen6.md) | Zen6 — Dense, Flash and Nano Checkpoints | Standards Track | Core | Final | - | - | - |
| [HIP-1000](./HIPs/hip-1000-author-royalty.md) | Author — A Royalty Bound to a Repository | Standards Track | Application | Final | shipped | - | - |
| [HIP-1001](./HIPs/hip-1001-ledger-double-entry-ledger.md) | Finance — Unified Accounting, Double-Entry Ledger & ... | Standards Track | Application | Final | shipped | - | - |
| [HIP-1004](./HIPs/hip-1004-licensing.md) | Licensing — Signed Tokens for Paid Binaries | Standards Track | Security | Final | shipped | - | - |
| [HIP-1020](./HIPs/hip-1020-chain-registry.md) | Chain Registry | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1021](./HIPs/hip-1021-chain-rpc-door.md) | Chain JSON-RPC Endpoint | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1022](./HIPs/hip-1022-native-balance-reads.md) | Native Balance Reads | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1030](./HIPs/hip-1030-openapi-the-served-contract.md) | OpenAPI — The Served Contract | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1032](./HIPs/hip-1032-errors-the-fault-lens.md) | Errors — The Fault Lens | Standards Track | Interface | Final | - | - | - |
| [HIP-1040](./HIPs/hip-1040-appearance.md) | Appearance | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1041](./HIPs/hip-1041-authz.md) | Authz | Standards Track | Security | Final | shipped | - | - |
| [HIP-1042](./HIPs/hip-1042-avatar.md) | Avatar | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1043](./HIPs/hip-1043-csrf.md) | CSRF | Standards Track | Security | Final | shipped | - | - |
| [HIP-1044](./HIPs/hip-1044-org-settings.md) | Org Settings | Standards Track | Security | Final | shipped | - | - |
| [HIP-1045](./HIPs/hip-1045-orgs.md) | Orgs | Standards Track | Security | Final | shipped | - | - |
| [HIP-1046](./HIPs/hip-1046-risk.md) | Risk | Standards Track | Application | Final | shipped | - | - |
| [HIP-1047](./HIPs/hip-1047-security-scanning.md) | Security Scanning | Standards Track | Security | Final | shipped | - | - |
| [HIP-1048](./HIPs/hip-1048-team.md) | Team | Standards Track | Application | Final | shipped | - | - |
| [HIP-1049](./HIPs/hip-1049-validator.md) | Validator — A Token Redeemed for a Node | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1060](./HIPs/hip-1060-pubsub-the-tenant-door-on-the-bus.md) | Pubsub — The Tenant Endpoint on the Bus | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1061](./HIPs/hip-1061-mq-queues-and-streams.md) | MQ — Queues and Streams | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1062](./HIPs/hip-1062-tasks-the-durable-run.md) | Workflow — The Durable Run | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1063](./HIPs/hip-1063-auto-flows-that-run-themselves.md) | Auto — Flows That Run Themselves | Standards Track | Interface | Final | partial | - | - |
| [HIP-1064](./HIPs/hip-1064-flow-the-canvas-plane.md) | Flow — The Canvas Plane | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1065](./HIPs/hip-1065-connectors-a-users-own-credentials.md) | Connectors — A User's Own Credentials | Standards Track | Security | Final | shipped | - | - |
| [HIP-1066](./HIPs/hip-1066-transport-one-inbox.md) | Transport — One Inbox | Standards Track | Interface | Final | partial | - | - |
| [HIP-1067](./HIPs/hip-1067-destination-conversions-forwarded.md) | Destination — An Event Translated to a Sink | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1069](./HIPs/hip-1069-tel-numbers-calls-and-messages.md) | Tel — Numbers, Calls and Messages | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1100](./HIPs/hip-1100-ad-paid-campaigns.md) | Ad — Paid Placement Under a Campaign | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1101](./HIPs/hip-1101-allowance-free-ceiling.md) | Allowance — The Free Lane's Ceiling | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1102](./HIPs/hip-1102-ask-grounded-answer.md) | Ask — The Grounded Answer | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1103](./HIPs/hip-1103-audit-tamper-evident-trail.md) | Audit — The Tamper-Evident Trail | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1104](./HIPs/hip-1104-base-hosted-backend.md) | Base — The Hosted Backend | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1105](./HIPs/hip-1105-benchmark-measurement-arena.md) | Benchmark — The Measurement Arena | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1106](./HIPs/hip-1106-blueprint-priced-stack.md) | Blueprint — The Priced Stack | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1107](./HIPs/hip-1107-bot-runs-on-a-surface.md) | Bot — A Run on a Surface | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1110](./HIPs/hip-1110-campaign.md) | Campaign — One Push Across Channels | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1111](./HIPs/hip-1111-captable.md) | Captable — Who Owns What | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1112](./HIPs/hip-1112-catalog.md) | Catalog — Cross-Org Discovery | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1113](./HIPs/hip-1113-cloudflare.md) | Cloudflare — The Per-Org Asset Plane | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1114](./HIPs/hip-1114-code.md) | Code — Search and Symbols | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1115](./HIPs/hip-1115-compliance.md) | Compliance — Verification of Record | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1116](./HIPs/hip-1116-content.md) | Content — The Marketing Loop | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1117](./HIPs/hip-1117-crawl.md) | Crawl — A Page as Markdown | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1120](./HIPs/hip-1120-crm-sales-pipeline.md) | CRM — The Sales Pipeline | Standards Track | Interface | Final | partial | - | - |
| [HIP-1121](./HIPs/hip-1121-dataroom-shared-documents.md) | Dataroom — Documents Shared by Link | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1122](./HIPs/hip-1122-deploy-gitops-plane.md) | Deploy — Unified Composable CD Plane (Hanzo, Lux, Zo... | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1123](./HIPs/hip-1123-domain-registration.md) | Domain — Name Registration | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1124](./HIPs/hip-1124-engine-runtime-lens.md) | Engine — The Serving Runtime Lens | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1125](./HIPs/hip-1125-esign-signatures.md) | Esign — Documents Out for Signature | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1126](./HIPs/hip-1126-framework-doctype-engine.md) | Framework — The DocType Engine | Standards Track | Core | Final | shipped | - | - |
| [HIP-1127](./HIPs/hip-1127-gateway-edge-policy.md) | Gateway — Live Edge Policy | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1130](./HIPs/hip-1130-guide-launch-journey.md) | Guide — The Launch Journey | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1131](./HIPs/hip-1131-help-support-desk.md) | Help — The Support Desk | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1132](./HIPs/hip-1132-index-search.md) | Index — Full-Text Search | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1133](./HIPs/hip-1133-ingress-embedded-edge.md) | Ingress — The Embedded Edge | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1134](./HIPs/hip-1134-kms-secret-custody.md) | KMS — Secret Custody | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1135](./HIPs/hip-1135-legal-documents.md) | Legal — Documents Drafted, Signed and Filed | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1136](./HIPs/hip-1136-marketing-lifecycle-email.md) | Marketing — Lifecycle Email | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1137](./HIPs/hip-1137-marketplace-listings.md) | Marketplace — Listings and Installs | Standards Track | Interface | Final | partial | - | - |
| [HIP-1140](./HIPs/hip-1140-ml-model-serving.md) | ML — Model Serving | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1141](./HIPs/hip-1141-pref-personal-settings.md) | Pref — One Document Per Person | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1142](./HIPs/hip-1142-prompt-versioned-library.md) | Prompt — A Named, Versioned Value | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1143](./HIPs/hip-1143-referral-attribution.md) | Referral — An Edge From Referrer to Referee | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1144](./HIPs/hip-1144-registry-artifact-control-plane.md) | Registry — The Artifact Control Plane | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1145](./HIPs/hip-1145-research-experiment-record.md) | Research — The Experiment Record | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1146](./HIPs/hip-1146-sandbox-compute-primitive.md) | Sandbox — A Lease on Isolated Compute | Standards Track | Infrastructure | Final | shipped | - | shipped |
| [HIP-1147](./HIPs/hip-1147-search-hybrid-retrieval.md) | Search — Hybrid Retrieval | Standards Track | Interface | Final | partial | - | - |
| [HIP-1150](./HIPs/hip-1150-seo-search-visibility.md) | SEO — Search Visibility as Data | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1151](./HIPs/hip-1151-settings-product-configuration.md) | Settings — Per-Product Org Configuration | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1152](./HIPs/hip-1152-share-public-tunnel.md) | Share — A Public URL for a Local Service | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1153](./HIPs/hip-1153-social-transport-publishing.md) | Social — Publishing to Connected Transports | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1154](./HIPs/hip-1154-sync-endpoint-reconciliation.md) | Sync — Two Endpoints Kept in Step | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1155](./HIPs/hip-1155-taxonomy-catalogue-shape.md) | Taxonomy — The Catalogue's Shape | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1156](./HIPs/hip-1156-template-starter-gallery.md) | Template — A Deploy Cut From a Catalog | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1160](./HIPs/hip-1160-todo-work-item-board.md) | Task — The Work Item Board | Standards Track | Application | Final | shipped | - | - |
| [HIP-1161](./HIPs/hip-1161-wallet-key-custody.md) | Wallet — Custody of Key Material | Standards Track | Core | Final | shipped | - | - |
| [HIP-1162](./HIPs/hip-1162-world-the-news-feed.md) | World — The News Feed | Standards Track | Application | Final | shipped | - | - |
| [HIP-1163](./HIPs/hip-1163-x402-pay-per-request.md) | x402 — Pay Per Request | Standards Track | Core | Final | shipped | - | - |
| [HIP-1164](./HIPs/hip-1164-provisioning-stores-on-demand.md) | Provisioning — Stores on Demand | Standards Track | Core | Final | shipped | - | - |
| [HIP-1165](./HIPs/hip-1165-s3-buckets-and-objects.md) | S3 — Buckets and Objects | Standards Track | Core | Final | shipped | - | - |
| [HIP-1167](./HIPs/hip-1167-dataset-the-versioned-snapshot.md) | Dataset — An Immutable Snapshot | Standards Track | Core | Final | shipped | - | - |
| [HIP-1172](./HIPs/hip-1172-visor-compute-you-rent.md) | Compute — Machines You Rent or Link | Standards Track | Infrastructure | Draft | partial | - | - |
| [HIP-1173](./HIPs/hip-1173-network-the-zero-trust-overlay.md) | Network — An Org-Scoped Overlay | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1180](./HIPs/hip-1180-link-account-registry.md) | Link — A Record of Provider Accounts | Standards Track | Core | Final | shipped | - | - |
| [HIP-1181](./HIPs/hip-1181-plan-tier-catalog.md) | Plan — The Tier Catalog | Standards Track | Core | Final | partial | - | - |
| [HIP-1189](./HIPs/hip-1189-web3-chain-access.md) | Web3 — Chain Access | Standards Track | Core | Final | shipped | - | - |
| [HIP-1190](./HIPs/hip-1190-event-product-analytics.md) | Event — The Product Analytics Plane | Standards Track | Core | Final | shipped | - | - |
| [HIP-1198](./HIPs/hip-1198-graph-assertion-plane.md) | Graph — The Assertion Plane | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1200](./HIPs/hip-1200-account.md) | Account — The Caller's Own Surface | Standards Track | Application | Final | shipped | - | - |
| [HIP-1201](./HIPs/hip-1201-admission.md) | Admission — Launch Control | Standards Track | Platform | Final | shipped | - | - |
| [HIP-1202](./HIPs/hip-1202-entitlement.md) | Entitlement — What an Org May Run | Standards Track | Platform | Final | shipped | - | - |
| [HIP-1203](./HIPs/hip-1203-affiliate.md) | Affiliate — Commission on Referred Spend | Standards Track | Application | Final | shipped | - | - |
| [HIP-1210](./HIPs/hip-1210-agents-define-run-keep.md) | Agents — Define, Run, Keep the Run | Standards Track | Application | Final | shipped | - | - |
| [HIP-1211](./HIPs/hip-1211-ai-the-model-api.md) | AI — The Model API | Standards Track | Infrastructure | Draft | partial | - | - |
| [HIP-1212](./HIPs/hip-1212-exec-the-code-interpreter.md) | Exec — The Code Interpreter | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1213](./HIPs/hip-1213-tools-the-tool-plane.md) | Tools — The Tool Plane | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1214](./HIPs/hip-1214-lsp-live-code-intelligence.md) | LSP — Live Code Intelligence | Standards Track | Application | Final | shipped | - | - |
| [HIP-1220](./HIPs/hip-1220-commerce-the-merchant-half.md) | Commerce — The Merchant Half | Standards Track | Application | Final | partial | - | - |
| [HIP-1221](./HIPs/hip-1221-treasury-the-reserve-fund.md) | Treasury — The Reserve Fund | Standards Track | Application | Final | shipped | - | - |
| [HIP-1222](./HIPs/hip-1222-pricing-the-price-list.md) | Pricing — The Price List and Who May See It | Standards Track | Platform | Final | shipped | - | - |
| [HIP-1223](./HIPs/hip-1223-agentic-commerce-protocols.md) | Agentic Commerce — Pay-per-Request, Checkout, Mandat... | Standards Track | Application | Draft | partial | - | - |
| [HIP-1230](./HIPs/hip-1230-platform-the-container-plane.md) | Platform — The Container Plane | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1231](./HIPs/hip-1231-projects-the-site-store.md) | Projects — The Site Store | Standards Track | Application | Final | shipped | - | - |
| [HIP-1232](./HIPs/hip-1232-git-repository-hosting.md) | Git — Repository Hosting | Standards Track | Infrastructure | Final | shipped | - | shipped |
| [HIP-1240](./HIPs/hip-1240-o11y-the-observability-plane.md) | O11y — The Observability Plane | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1241](./HIPs/hip-1241-metrics-one-store-three-signals.md) | Metrics — One Native Store, Three Signals | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1242](./HIPs/hip-1242-leaderboard-who-leads.md) | Leaderboard — Who Uses AI Most | Standards Track | Application | Final | shipped | - | - |
| [HIP-1250](./HIPs/hip-1250-integrations-the-connection-registry.md) | Integrations — The Connection Registry | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1251](./HIPs/hip-1251-websearch-the-live-web.md) | Websearch — The Live Web | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1252](./HIPs/hip-1252-meet-the-join-decision.md) | Meet — The Join Decision | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1253](./HIPs/hip-1253-explorer-chain-data.md) | Explorer — Chain Data | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1260](./HIPs/hip-1260-knowledge.md) | Knowledge — Wiki and Agent Memory | Standards Track | Application | Final | shipped | - | - |
| [HIP-1261](./HIPs/hip-1261-label.md) | Label — Ground Truth | Standards Track | Application | Final | shipped | - | - |
| [HIP-1262](./HIPs/hip-1262-reference.md) | Reference — Lookup Sets | Standards Track | Application | Final | shipped | - | - |
| [HIP-1310](./HIPs/hip-1310-webhook-outbound-delivery.md) | Webhook — Delivery to an Endpoint You Own | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1311](./HIPs/hip-1311-experiment-the-ab-plane.md) | Experiment — Arms, Assignment, a Verdict | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1312](./HIPs/hip-1312-company-the-formation-machine.md) | Company — The Formation Machine | Standards Track | Application | Final | shipped | - | - |
| [HIP-1313](./HIPs/hip-1313-usage-the-metered-record.md) | Usage — The Metered Record | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1320](./HIPs/hip-1320-admin-the-operator-console.md) | Admin — The Operator Console | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1321](./HIPs/hip-1321-dns-zones-and-records.md) | DNS — Zones and Records | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1322](./HIPs/hip-1322-skills-the-discovery-catalogue.md) | Skills — The Discovery Catalogue | Standards Track | Interface | Final | shipped | - | - |
| [HIP-1323](./HIPs/hip-1323-kafka-the-wire-every-client-speaks.md) | Kafka — A Wire Onto the One Bus | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1324](./HIPs/hip-1324-kv-buckets-of-versioned-values.md) | KV — Buckets of Versioned Values | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1325](./HIPs/hip-1325-node-your-machines-on-a-socket.md) | Node — A Machine an Org Owns | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1326](./HIPs/hip-1326-amqp-exchanges-queues-and-bindings.md) | AMQP — Exchanges, Queues and Bindings Onto the One Bus | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1327](./HIPs/hip-1327-public-channels-across-orgs.md) | Public Channels — Finding a Channel in Another Org | Standards Track | Core | Draft | - | - | - |
| [HIP-1330](./HIPs/hip-1330-dev-the-agent-loop.md) | Dev — The Agent Loop | Standards Track | Infrastructure | Draft | partial | - | - |
| [HIP-1331](./HIPs/hip-1331-patrol-standing-watch-over-an-estate.md) | Patrol — Standing Watch Over an Estate | Standards Track | Application | Final | shipped | - | - |
| [HIP-1332](./HIPs/hip-1332-kai-the-decision-model.md) | Kai — The Decision Model and the Decision Plane | Standards Track | Core | Draft | - | - | partial |
| [HIP-1333](./HIPs/hip-1333-train-one-endpoint-for-training.md) | Train — One Endpoint for Training | Standards Track | Infrastructure | Draft | partial | - | partial |
| [HIP-1334](./HIPs/hip-1334-research-unified-runtime.md) | Research — The Unified Research Runtime | Standards Track | Infrastructure | Draft | partial | - | partial |
| [HIP-1335](./HIPs/hip-1335-listings-one-market-for-apps-skills-mods-plugins.md) | Listings — One Market for Apps, Skills, Mods, Plugin... | Standards Track | Infrastructure | Draft | partial | - | - |
| [HIP-1336](./HIPs/hip-1336-patent-inventorship-conception-provenance.md) | Patent — Inventorship Conception Provenance & Tamper... | Standards Track | Application | Final | shipped | - | - |
| [HIP-1337](./HIPs/hip-1337-space-workspaces-drives-and-files.md) | Space — Sovereign Organization Workspaces, Virtual D... | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1338](./HIPs/hip-1338-tax-informational-returns-and-w9-compliance.md) | Tax — Informational Returns, Tax Profiles & Form 109... | Standards Track | Application | Final | shipped | - | - |
| [HIP-1339](./HIPs/hip-1339-environment-codebase-preflight-and-secrets.md) | Environment — Codebase Pre-Flight Environments, Sand... | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1340](./HIPs/hip-1340-principal-identity-statements-and-clearance.md) | Principal — Cryptographic Identity Statements & Auth... | Standards Track | Security | Final | shipped | - | - |
| [HIP-1341](./HIPs/hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) | Hanzo CA — Post-Quantum PKI and Zero-Trust Workload ... | Standards Track | Security | Final | shipped | - | - |
| [HIP-1342](./HIPs/hip-1342-disk-a-filesystem-on-an-object-store.md) | Disk — A Filesystem on an Object Store | Standards Track | Infrastructure | Draft | partial | - | - |
| [HIP-1344](./HIPs/hip-1344-agent-optimized-storage-and-recovery.md) | Agent-Optimized Storage and Recovery | Standards Track | Infrastructure | Draft | partial | - | - |
| [HIP-1345](./HIPs/hip-1345-agent-aware-model-serving-and-cache-reuse.md) | Agent-Aware Model Serving and Cache Reuse | Standards Track | Infrastructure | Draft | partial | - | partial |
| [HIP-1346](./HIPs/hip-1346-evidence-grounded-retrieval-and-decision-evaluation.md) | Evidence-Grounded Retrieval and Decision Evaluation | Standards Track | Core | Draft | partial | - | partial |
| [HIP-1347](./HIPs/hip-1347-event-driven-agent-reliability.md) | Event-Driven Agent Reliability | Standards Track | Application | Draft | partial | - | - |
| [HIP-1348](./HIPs/hip-1348-reliable-economical-and-verifiable-ai-infrastructure.md) | Reliable, Economical and Verifiable AI Infrastructure | Standards Track | Security | Draft | partial | - | - |
| [HIP-1349](./HIPs/hip-1349-sensei-certification-standard.md) | Sensei — L1–L9 Certification Standard, sensei.group ... | Standards Track | Platform | Draft | partial | - | - |
| [HIP-1350](./HIPs/hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) | Linked Sources — Desktops and Browsers, Provider Acc... | Standards Track | Infrastructure | Draft | partial | - | - |
| [HIP-1400](./HIPs/hip-1400-os-conformance-and-specification-manifest.md) | Hanzo OS Conformance & Specification Manifest | Standards Track | Core | Draft | - | - | - |
| [HIP-1401](./HIPs/hip-1401-evolutionary-candidate-and-population-protocol.md) | Evolutionary Candidate & Population Protocol | Standards Track | Core | Draft | - | - | - |
| [HIP-1402](./HIPs/hip-1402-hanzo-xp-verified-contribution-protocol.md) | Hanzo XP — Verified Contribution Protocol | Standards Track | Governance | Draft | - | - | - |
| [HIP-1403](./HIPs/hip-1403-autonomous-scientific-research-protocol.md) | Autonomous Scientific Research Protocol | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1404](./HIPs/hip-1404-errors-become-fixes.md) | Errors Become Fixes | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1405](./HIPs/hip-1405-unified-global-analytics.md) | Hanzo Unified Global Analytics | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1406](./HIPs/hip-1406-hanzo-creative-standard-library.md) | Hanzo Creative — Shared Standard Library | Standards Track | Core | Draft | - | - | - |
| [HIP-1407](./HIPs/hip-1407-hanzo-image.md) | Hanzo Image — Layered Image Editing | Standards Track | Application | Draft | - | - | - |
| [HIP-1408](./HIPs/hip-1408-hanzo-film.md) | Hanzo Film — Nonlinear Editing | Standards Track | Application | Draft | - | - | - |
| [HIP-1409](./HIPs/hip-1409-hanzo-effects.md) | Hanzo Effects — Motion and Compositing | Standards Track | Application | Draft | - | - | - |
| [HIP-1410](./HIPs/hip-1410-hanzo-clips.md) | Hanzo Clips — Conversational Video Editing | Standards Track | Application | Draft | - | - | - |
| [HIP-1411](./HIPs/hip-1411-hanzo-sound.md) | Hanzo Sound — Music and Audio Workstation | Standards Track | Application | Draft | - | - | - |
| [HIP-1412](./HIPs/hip-1412-hanzo-dj.md) | Hanzo DJ — Live Mixing and Performance | Standards Track | Application | Draft | - | - | - |
| [HIP-1413](./HIPs/hip-1413-hanzo-audio.md) | Hanzo Audio — Real-Time DSP and Synchronization | Standards Track | Core | Draft | - | - | - |
| [HIP-1414](./HIPs/hip-1414-hanzo-os-runtime.md) | Hanzo OS — Reproducible Native and Web Runtime | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1415](./HIPs/hip-1415-generative-ui-a2ui-protocol.md) | Generative UI Protocol (A2UI 1.0) | Standards Track | Interface | Draft | - | - | - |
| [HIP-1416](./HIPs/hip-1416-hanzo-design.md) | Hanzo Design — Vector and Interface Design | Standards Track | Application | Draft | - | - | - |
| [HIP-1417](./HIPs/hip-1417-hanzo-browser.md) | Hanzo Browser — Agentic Web Workspace | Standards Track | Application | Draft | - | - | - |
| [HIP-1418](./HIPs/hip-1418-hanzo-ai-application-catalog.md) | Hanzo AI — Application Catalog and Launch Contract | Standards Track | Application | Draft | - | - | - |
| [HIP-1419](./HIPs/hip-1419-hanzo-chat.md) | Hanzo Chat — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1420](./HIPs/hip-1420-hanzo-voice.md) | Hanzo Voice — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1421](./HIPs/hip-1421-hanzo-docs.md) | Hanzo Docs — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1422](./HIPs/hip-1422-hanzo-sheets.md) | Hanzo Sheets — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1423](./HIPs/hip-1423-hanzo-slides.md) | Hanzo Slides — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1424](./HIPs/hip-1424-hanzo-pdf.md) | Hanzo PDF — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1425](./HIPs/hip-1425-hanzo-notes.md) | Hanzo Notes — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1426](./HIPs/hip-1426-hanzo-whiteboard.md) | Hanzo Whiteboard — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1427](./HIPs/hip-1427-hanzo-forms.md) | Hanzo Forms — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1428](./HIPs/hip-1428-hanzo-publish.md) | Hanzo Publish — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1429](./HIPs/hip-1429-hanzo-reader.md) | Hanzo Reader — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1430](./HIPs/hip-1430-hanzo-mail.md) | Hanzo Mail — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1431](./HIPs/hip-1431-hanzo-calendar.md) | Hanzo Calendar — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1432](./HIPs/hip-1432-hanzo-contacts.md) | Hanzo Contacts — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1433](./HIPs/hip-1433-hanzo-passwords.md) | Hanzo Passwords — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1434](./HIPs/hip-1434-hanzo-journal.md) | Hanzo Journal — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1435](./HIPs/hip-1435-hanzo-budget.md) | Hanzo Budget — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1436](./HIPs/hip-1436-hanzo-photo.md) | Hanzo Photo — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1437](./HIPs/hip-1437-hanzo-vector.md) | Hanzo Vector — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1438](./HIPs/hip-1438-hanzo-draw.md) | Hanzo Draw — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1439](./HIPs/hip-1439-hanzo-brand.md) | Hanzo Brand — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1440](./HIPs/hip-1440-hanzo-fonts.md) | Hanzo Fonts — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1441](./HIPs/hip-1441-hanzo-assets.md) | Hanzo Assets — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1442](./HIPs/hip-1442-hanzo-animate.md) | Hanzo Animate — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1443](./HIPs/hip-1443-hanzo-podcast.md) | Hanzo Podcast — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1444](./HIPs/hip-1444-hanzo-stream.md) | Hanzo Stream — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1445](./HIPs/hip-1445-hanzo-transcribe.md) | Hanzo Transcribe — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1446](./HIPs/hip-1446-hanzo-editor.md) | Hanzo Editor — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1447](./HIPs/hip-1447-hanzo-terminal.md) | Hanzo Terminal — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1448](./HIPs/hip-1448-hanzo-api.md) | Hanzo API — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1449](./HIPs/hip-1449-hanzo-database.md) | Hanzo Database — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1450](./HIPs/hip-1450-hanzo-notebook.md) | Hanzo Notebook — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1451](./HIPs/hip-1451-hanzo-builder.md) | Hanzo Builder — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1452](./HIPs/hip-1452-hanzo-approvals.md) | Hanzo Approvals — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1453](./HIPs/hip-1453-hanzo-scheduler.md) | Hanzo Scheduler — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1454](./HIPs/hip-1454-hanzo-pos.md) | Hanzo POS — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1455](./HIPs/hip-1455-hanzo-booking.md) | Hanzo Booking — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1456](./HIPs/hip-1456-hanzo-sales.md) | Hanzo Sales — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1457](./HIPs/hip-1457-hanzo-projects.md) | Hanzo Projects — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1458](./HIPs/hip-1458-hanzo-hr.md) | Hanzo HR — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1459](./HIPs/hip-1459-hanzo-recruit.md) | Hanzo Recruit — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1460](./HIPs/hip-1460-hanzo-fundraise.md) | Hanzo Fundraise — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1461](./HIPs/hip-1461-hanzo-finance.md) | Hanzo Finance — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1462](./HIPs/hip-1462-hanzo-billing.md) | Hanzo Billing — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1463](./HIPs/hip-1463-hanzo-erp.md) | Hanzo ERP — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1464](./HIPs/hip-1464-hanzo-supply.md) | Hanzo Supply — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1465](./HIPs/hip-1465-hanzo-data.md) | Hanzo Data — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1466](./HIPs/hip-1466-hanzo-3d.md) | Hanzo 3D — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1467](./HIPs/hip-1467-hanzo-cad.md) | Hanzo CAD — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1468](./HIPs/hip-1468-hanzo-games.md) | Hanzo Games — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1469](./HIPs/hip-1469-hanzo-simulate.md) | Hanzo Simulate — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1470](./HIPs/hip-1470-hanzo-maps.md) | Hanzo Maps — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1471](./HIPs/hip-1471-workspace-blueprint.md) | Workspace Blueprint — The Versioned Sovereign Worksp... | Standards Track | Interface | Draft | - | - | - |
| [HIP-1472](./HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md) | Hanzo Software Factory, Decentralized Intelligence F... | Standards Track | Core | Draft | - | - | - |
| [HIP-1473](./HIPs/hip-1473-hanzo-mesh-collective-intelligence-civilization.md) | Hanzo Mesh — Collective Intelligence Civilization, U... | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1474](./HIPs/hip-1474-canonical-ecosystem-architecture-product-status-map.md) | Canonical Ecosystem Architecture and Product-Status Map | Standards Track | Core | Draft | - | - | - |
| [HIP-1475](./HIPs/hip-1475-opt-in-compute-sharing.md) | Opt-In Compute Sharing — Voluntary Pools, Confidenti... | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1476](./HIPs/hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md) | Unified Rust Agent Runtime, Shell-First Execution, a... | Standards Track | Core | Draft | - | - | - |
| [HIP-1477](./HIPs/hip-1477-mcp-mesh-device-agent-onboarding-and-earning.md) | MCP Mesh Onboarding — Unified Device & Agent Linking... | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1478](./HIPs/hip-1478-federated-leaderless-model-evolution.md) | Federated, Leaderless Model Evolution | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1479](./HIPs/hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) | Cross-Chain Proof-of-AI Emission and A-Chain Attesta... | Standards Track | Core | Draft | - | - | - |
| [HIP-1480](./HIPs/hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) | Hanzo Governance Token Stack - AI, sAI, SI, xSI, veS... | Standards Track | Core | Draft | - | - | - |
| [HIP-1481](./HIPs/hip-1481-factory-coordination-plane.md) | Factory Coordination Plane — One Queue, Supersession... | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1482](./HIPs/hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) | Quasar Infrastructure HA, Fencing, Dataservice Contr... | Standards Track | Infrastructure | Draft | partial | - | partial |
| [HIP-1483](./HIPs/hip-1483-joint-multi-client-conformance.md) | Joint Multi-Client Conformance | Standards Track | Core | Draft | partial | partial | partial |
| [HIP-1484](./HIPs/hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) | Joint Multi-Client Protocol Interoperability, VM ABI... | Standards Track | Core | Draft | partial | partial | partial |
| [HIP-1485](./HIPs/hip-1485-unified-login-and-mfa-ux.md) | Unified Login and Multi-Factor Authentication Standard | Standards Track | Interface | Draft | - | - | - |
| [HIP-1486](./HIPs/hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) | Post-Quantum Transport, Quasar HA, ZapDB Storage, an... | Standards Track | Security | Final | shipped | - | - |
| [HIP-1487](./HIPs/hip-1487-post-quantum-native-bitcoin-bip360-custody.md) | Post-Quantum Native Bitcoin Custody and BIP-360 P2QR... | Standards Track | Core | Draft | - | - | - |
| [HIP-1488](./HIPs/hip-1488-hanzo-continuous-learning-architecture.md) | Hanzo Continuous Learning Architecture: Hierarchical... | Standards Track | Core | Draft | - | - | - |
| [HIP-1489](./HIPs/hip-1489-programmable-memory-banks-hmem-and-marketplace.md) | Programmable Memory Banks (.hmem) and Decentralized ... | Standards Track | Core | Draft | - | - | partial |
| [HIP-1490](./HIPs/hip-1490-open-intelligence-standard-oip.md) | Open Intelligence Standard (OIP) — Private Training,... | Standards Track | Core | Draft | - | - | - |
| [HIP-1491](./HIPs/hip-1491-zen8-neural-moe.md) | Zen 8: Neural Mixture of Experts (Neural MoE) Archit... | Standards Track | Core | Draft | - | - | partial |
| [HIP-1492](./HIPs/hip-1492-nio-deterministic-policy-guard.md) | Nio — Deterministic Fail-Closed Policy Guard and Con... | Standards Track | Core | Draft | partial | - | partial |
| [HIP-1493](./HIPs/hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) | HMEM and .mem — Pure-PQ ML-DSA-65 Memory Provenance,... | Standards Track | Core | Final | shipped | - | shipped |
| [HIP-1494](./HIPs/hip-1494-mugen-bounded-multi-timescale-evolution.md) | Mugen — Bounded Multi-Timescale Evolution, External ... | Standards Track | Core | Draft | - | - | partial |
| [HIP-1495](./HIPs/hip-1495-satori-unified-cognitive-architecture-interface.md) | Satori — Unified Cognitive Architecture Interface an... | Standards Track | Core | Draft | - | - | - |
| [HIP-1496](./HIPs/hip-1496-pure-pq-dmz-and-composable-tunnel-algebra.md) | Unconditional Pure-PQ DMZ and Composable Tunnel Alge... | Standards Track | Security | Final | shipped | - | - |
| [HIP-1497](./HIPs/hip-1497-composable-sovereign-edge-integrator.md) | Composable Sovereign Edge Integrator (hanzoai/edge) | Standards Track | Infrastructure | Final | shipped | - | - |
| [HIP-1498](./HIPs/hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md) | Zero-Raft Native hanzod Quasar HA and Hot-Swappable ... | Standards Track | Infrastructure | Final | shipped | - | shipped |
| [HIP-1499](./HIPs/hip-1499-unprivileged-native-rust-hanzo-o11y-over-pure-pq-zap.md) | Unprivileged Native Rust hanzo-o11y Telemetry over P... | Standards Track | Infrastructure | Final | - | - | shipped |
| [HIP-1500](./HIPs/hip-1500-native-pure-pq-scram-sha-256-plus-channel-binding.md) | Native Pure-PQ SCRAM-SHA-256-PLUS Channel Binding fo... | Standards Track | Cryptography | Final | shipped | - | - |
| [HIP-1501](./HIPs/hip-1501-unified-binary-zap-transport-and-event-bus.md) | Unified Binary ZAP Engine with /v1/zap, /v1/ws, /v1/... | Standards Track | Interface | Final | shipped | - | shipped |
| [HIP-1502](./HIPs/hip-1502-decentralized-zap-native-quasar-cloud.md) | Decentralized ZAP-Native Quasar Cloud — On-Chain Typ... | Standards Track | Infrastructure | Draft | partial | - | partial |
| [HIP-1503](./HIPs/hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) | RSI Banks, Infinite Community DAOs, and Zoo Labs Fou... | Standards Track | Governance | Draft | - | - | - |
| [HIP-1504](./HIPs/hip-1504-autonomous-compute-network-architecture-and-qualification.md) | Autonomous Compute Network Architecture — Quasar Aut... | Standards Track | Infrastructure | Draft | partial | - | partial |
| [HIP-1505](./HIPs/hip-1505-unified-plugin-sync-flow-and-business-os-architecture.md) | Unified Plugin, Zero-Polling Sync, Flow, and Agentic... | Standards Track | Platform | Draft | partial | - | partial |
| [HIP-1506](./HIPs/hip-1506-hanzo-factory-recursive-software-factory.md) | Hanzo Factory — Recursive Software Factory | Standards Track | Core | Draft | partial | - | partial |
| [HIP-1507](./HIPs/hip-1507-rootless-zero-duplication-cloud-infrastructure-standard.md) | Rootless, Zero-Duplication Cloud Infrastructure Stan... | Standards Track | Infrastructure | Final | shipped | - | shipped |
| [HIP-1508](./HIPs/hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) | Editorial Publication Gate, Autonomous Science Fleet... | Standards Track | Platform | Draft | partial | - | partial |
| [HIP-1509](./HIPs/hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) | Sovereign Multi-Cloud & Hardware Post-Quantum HSM St... | Standards Track | Security | Final | shipped | - | partial |
| [HIP-1510](./HIPs/hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md) | Three-Tier Pure-PQ Internal Network PKI & Zero-Wildc... | Standards Track | Security | Final | shipped | - | partial |
| [HIP-1511](./HIPs/hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md) | Safe Public RLVR Mining and PoAI Merkle Settlement P... | Standards Track | Infrastructure | Draft | partial | - | partial |
| [HIP-1512](./HIPs/hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) | Pure Native Binary PQ ZAP and Binary WebSocket Trans... | Standards Track | Core | Final | shipped | - | shipped |
| [HIP-1513](./HIPs/hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md) | RNS Cryptographic Discovery and Federated Zero-Trust... | Standards Track | Infrastructure | Final | shipped | - | shipped |
| [HIP-1514](./HIPs/hip-1514-worker-bee-isolation-two-plane-trust-split.md) | Worker-Bee Isolation and Two-Plane Trust Split (Plan... | Standards Track | Infrastructure | Final | shipped | - | shipped |
| [HIP-1515](./HIPs/hip-1515-hanzo-cloud-production-architecture.md) | Hanzo Cloud Production Architecture — 100% Stateless... | Standards Track | Infrastructure | Final | shipped | - | shipped |
| [HIP-1516](./HIPs/hip-1516-unified-cross-architecture-zapdb-storage-engine.md) | Unified Cross-Architecture ZapDB Storage Engine — Ze... | Standards Track | Infrastructure | Draft | partial | partial | partial |
| [HIP-1517](./HIPs/hip-1517-organization-groups.md) | Organization Groups: Hierarchical Multi-Org Billing,... | Standards Track | Governance | Draft | - | - | - |
| [HIP-1518](./HIPs/hip-1518-satori-collective-recursive-intelligence.md) | Satori Collective Recursive Intelligence — Hanzo RSI... | Standards Track | Core | Draft | - | - | partial |
| [HIP-1519](./HIPs/hip-1519-proofs-workspace-and-federated-witness-assembly.md) | proofs.hanzo.ai Multi-Prover Verification Pipeline, ... | Standards Track | Infrastructure | Draft | - | - | partial |
| [HIP-1520](./HIPs/hip-1520-witnessed-ml-engine-and-model-runtime.md) | Witnessed ML Engine and Five-Family Model Runtime Ar... | Standards Track | Core | Draft | - | - | partial |
| [HIP-1521](./HIPs/hip-1521-hanzo-bench-verification-suites.md) | Hanzo Bench Verification Suites, Adversarial Residua... | Standards Track | Infrastructure | Draft | - | - | partial |
| [HIP-1522](./HIPs/hip-1522-pure-pq-zero-alloc-zap-v2-protocol.md) | Pure-PQ Zero-Alloc ZAP v2 Handshake, Connection Pool... | Standards Track | Core | Draft | partial | - | partial |
| [HIP-1523](./HIPs/hip-1523-clean-room-hanzo-dataroom-standard.md) | Clean-Room Hanzo DataRoom Standard (MIT/Apache-2.0 N... | Standards Track | Application | Draft | partial | - | - |
| [HIP-1524](./HIPs/hip-1524-clean-room-hanzo-esign-standard.md) | Clean-Room Hanzo eSign Standard (MIT Native & PQ PDF... | Standards Track | Application | Draft | partial | - | - |
| [HIP-1525](./HIPs/hip-1525-science-ledger-api-schema-and-provenance.md) | Science Ledger API, Schema, and Cross-Org Provenance... | Standards Track | Platform | Draft | partial | - | partial |
| [HIP-1526](./HIPs/hip-1526-clean-room-ci-dashboard-and-factory-telemetry.md) | Clean-Room Hanzo CI Dashboard and On-Demand Factory ... | Standards Track | Platform | Draft | partial | - | - |
| [HIP-1527](./HIPs/hip-1527-managed-lab-gpu-queue-and-qualification-budget.md) | Managed Lab GPU Queue, Idle-Only Lease, and Qualific... | Standards Track | Infrastructure | Draft | partial | - | partial |
| [HIP-1528](./HIPs/hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) | Canonical Naming, One-DB-Per-Service RLS, and Unifie... | Standards Track | Core | Draft | partial | - | partial |
| [HIP-1600](./HIPs/hip-1600-hanzo-professional-application-catalog.md) | Hanzo Professional Application Catalog & Native Rust... | Standards Track | Application | Draft | - | - | - |
| [HIP-1601](./HIPs/hip-1601-hanzo-tables.md) | Hanzo Tables — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1602](./HIPs/hip-1602-hanzo-diagrams.md) | Hanzo Diagrams — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1603](./HIPs/hip-1603-hanzo-roadmaps.md) | Hanzo Roadmaps — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1604](./HIPs/hip-1604-hanzo-issues.md) | Hanzo Issues — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1605](./HIPs/hip-1605-hanzo-feedback.md) | Hanzo Feedback — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1606](./HIPs/hip-1606-hanzo-client-portals.md) | Hanzo Client Portals — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1607](./HIPs/hip-1607-hanzo-pixel-art.md) | Hanzo Pixel Art — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1608](./HIPs/hip-1608-hanzo-layout.md) | Hanzo Layout — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1609](./HIPs/hip-1609-hanzo-proofing.md) | Hanzo Proofing — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1610](./HIPs/hip-1610-hanzo-screen-recorder.md) | Hanzo Screen Recorder — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1611](./HIPs/hip-1611-hanzo-screenplay.md) | Hanzo Screenplay — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1612](./HIPs/hip-1612-hanzo-storyboards.md) | Hanzo Storyboards — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1613](./HIPs/hip-1613-hanzo-music-notation.md) | Hanzo Music Notation — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1614](./HIPs/hip-1614-hanzo-show-control.md) | Hanzo Show Control — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1615](./HIPs/hip-1615-hanzo-git-client.md) | Hanzo Git Client — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1616](./HIPs/hip-1616-hanzo-sql-client.md) | Hanzo SQL Client — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1617](./HIPs/hip-1617-hanzo-data-prep.md) | Hanzo Data Prep — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1618](./HIPs/hip-1618-hanzo-load-test.md) | Hanzo Load Test — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1619](./HIPs/hip-1619-hanzo-links.md) | Hanzo Links — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1620](./HIPs/hip-1620-hanzo-community.md) | Hanzo Community — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1621](./HIPs/hip-1621-hanzo-events.md) | Hanzo Events — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1622](./HIPs/hip-1622-hanzo-webinars.md) | Hanzo Webinars — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1623](./HIPs/hip-1623-hanzo-localization.md) | Hanzo Localization — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1624](./HIPs/hip-1624-hanzo-proposals.md) | Hanzo Proposals — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1625](./HIPs/hip-1625-hanzo-contracts.md) | Hanzo Contracts — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1626](./HIPs/hip-1626-hanzo-sales-coaching.md) | Hanzo Sales Coaching — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1627](./HIPs/hip-1627-hanzo-inventory.md) | Hanzo Inventory — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1628](./HIPs/hip-1628-hanzo-shipping.md) | Hanzo Shipping — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1629](./HIPs/hip-1629-hanzo-rentals.md) | Hanzo Rentals — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1630](./HIPs/hip-1630-hanzo-dispatch.md) | Hanzo Dispatch — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1631](./HIPs/hip-1631-hanzo-fleet.md) | Hanzo Fleet — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1632](./HIPs/hip-1632-hanzo-field-service.md) | Hanzo Field Service — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1633](./HIPs/hip-1633-hanzo-reservations.md) | Hanzo Reservations — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1634](./HIPs/hip-1634-hanzo-asset-tracking.md) | Hanzo Asset Tracking — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1635](./HIPs/hip-1635-hanzo-expenses.md) | Hanzo Expenses — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1636](./HIPs/hip-1636-hanzo-payroll.md) | Hanzo Payroll — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1637](./HIPs/hip-1637-hanzo-forecasting.md) | Hanzo Forecasting — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1638](./HIPs/hip-1638-hanzo-revenue-recognition.md) | Hanzo Revenue Recognition — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1639](./HIPs/hip-1639-hanzo-onboarding.md) | Hanzo Onboarding — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1640](./HIPs/hip-1640-hanzo-shifts.md) | Hanzo Shifts — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1641](./HIPs/hip-1641-hanzo-timesheets.md) | Hanzo Timesheets — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1642](./HIPs/hip-1642-hanzo-training.md) | Hanzo Training — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1643](./HIPs/hip-1643-hanzo-performance-reviews.md) | Hanzo Performance Reviews — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1644](./HIPs/hip-1644-hanzo-travel-desk.md) | Hanzo Travel Desk — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1645](./HIPs/hip-1645-hanzo-desk-booking.md) | Hanzo Desk Booking — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1646](./HIPs/hip-1646-hanzo-it-helpdesk.md) | Hanzo IT Helpdesk — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1647](./HIPs/hip-1647-hanzo-remote-desktop.md) | Hanzo Remote Desktop — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1648](./HIPs/hip-1648-hanzo-file-tools.md) | Hanzo File Tools — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1649](./HIPs/hip-1649-hanzo-usability-tests.md) | Hanzo Usability Tests — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1650](./HIPs/hip-1650-hanzo-accessibility.md) | Hanzo Accessibility — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1651](./HIPs/hip-1651-hanzo-test-plans.md) | Hanzo Test Plans — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1652](./HIPs/hip-1652-hanzo-incident-response.md) | Hanzo Incident Response — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1653](./HIPs/hip-1653-hanzo-floor-plans.md) | Hanzo Floor Plans — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1654](./HIPs/hip-1654-hanzo-product-catalog.md) | Hanzo Product Catalog — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1655](./HIPs/hip-1655-hanzo-estimating.md) | Hanzo Estimating — Application Standard | Standards Track | Application | Draft | - | - | - |
| [HIP-1656](./HIPs/hip-1656-project-seijaku-os2-browser2-benchmark.md) | Operating Systems Index (OSI v1.0) — Project Seijaku... | Standards Track | Infrastructure | Draft | - | - | - |
| [HIP-1657](./HIPs/hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) | Koku (虚空) — Shared Global KV Cache, Dual-Subspace Ad... | Standards Track | Core | Draft | - | - | partial |
| [HIP-1658](./HIPs/hip-1658-koan-block-diffusion-drafting-and-verification.md) | Koan (公案) — Block-Diffusion Parallel Drafting and Au... | Standards Track | Core | Draft | - | - | partial |
| [HIP-1659](./HIPs/hip-1659-hannya-scientific-and-mathematical-intelligence.md) | Hannya (般若) — Scientific and Mathematical Intelligen... | Standards Track | Core | Draft | - | - | none |
| [HIP-1660](./HIPs/hip-1660-sho-full-duplex-multimodal-perception-for-jin.md) | Sho (照) — Full-Duplex Sensory and Multimodal Percept... | Standards Track | Core | Draft | - | - | none |
| [HIP-1661](./HIPs/hip-1661-sekai-predictive-and-generative-world-models.md) | Sekai (世界) — Predictive and Generative World Models ... | Standards Track | Core | Draft | - | - | partial |
| [HIP-1662](./HIPs/hip-1662-hanzo-benchmark-standard.md) | Hanzo Benchmark Standard and Assembly Tax Protocol | Standards Track | Core | Draft | - | - | partial |
| [HIP-1663](./HIPs/hip-1663-words-of-the-software-factory.md) | Words of the Software Factory | Standards Track | Interface | Draft | - | - | partial |
| [HIP-1664](./HIPs/hip-1664-zero-knowledge-confidential-multi-tenancy.md) | Zero-Knowledge Confidential Multi-Tenancy (Per-Org E... | Standards Track | Security | Draft | partial | - | partial |

## HIP Process

1. **Have an idea** — check first whether the thing already has a HIP.
2. **Draft it** — copy `docs/templates/hip-template.md`. It lands as `Draft`.
3. **Open a pull request** — to hanzoai/hips.
4. **Get reviewed** — editors read it for completeness; the lint reads it for
   structure. Both must pass.
5. **Build it.** This is the step that moves the status, and the only one.
6. **Mark it `Final`** — once the thing it specifies exists in the code.

A status is a claim about the world, not a stage in a queue. `Review` and
`Last Call` used to sit between 3 and 6 and told a reader nothing they could act
on: a proposal under review is still one you cannot build against. They are gone.

## Types of HIPs

`scripts/lint-hips.py` holds the machine copy of these three vocabularies and
fails the build on any value outside them. This section and that file must agree.

- **Standards Track**: describes one thing we build and maintain. Exactly one
  public repository, and exactly one HIP for it. Requires a category.
- **Process**: how we work — numbering, branch names, what is public. Not 1:1
  with a repository, and not expected to be.
- **Meta**: governance, principles, and commitments.
- **Informational**: guidance that normatively requires nothing.

### Categories

Standards Track HIPs carry exactly one:

`Core` · `Interface` · `Infrastructure` · `Security` · `Cryptography` ·
`Operator` · `Bridge` · `Governance` · `Meta` · `Application` · `Platform`

### Status

Three words. Each answers one question — *can I rely on this?* — and nothing else.

| Status | Meaning |
|:-------|:--------|
| `Draft` | Proposed. Nothing implements it yet, or the document itself describes work still ahead. Argue with it; do not build against it. |
| `Final` | The thing it specifies exists in the code. The spec is settled — changing it takes a new HIP. |
| `Living` | A document that never finishes: governance and process, amended in place rather than replaced. Every `Meta` and `Process` HIP is one. |

`vocabulary.json` is the machine copy. `scripts/lint-hips.py`, `scripts/index.py`
and the doc site all read that file, so a status added there is a status they all
know; a status written into a HIP that is not there fails the build.

Eight spellings came before these three, and every one of them is folded in
`vocabulary.json` under `folded`. Three are worth stating here:

- **`Active`** meant two different things at once. On the four `Meta` and
  `Process` HIPs it meant *living*, which is a real category. On the other 48 it
  meant *shipped*, which is `Final`. One word doing two jobs is why the corpus
  disagreed with itself about 58 proposals.
- **`Review`** and **`Last Call`** described a queue, not a document.
- **`Superseded`** and **`Withdrawn`** kept dead documents alive in the index.
  A superseded HIP is now DELETED and its successor carries the text; `LK001`
  refuses the deletion until every document that pointed at it points at the
  successor instead.

## Research Papers

Technical papers and engineering reports published on [papers.hanzo.ai](https://papers.hanzo.ai) (86 published papers across 8 research pillars, cross-linked across 95 governing HIPs). Browse the interactive index at [hips.hanzo.ai/papers](https://hips.hanzo.ai/papers/).

### Cloud & Systems (8)

| Paper | PDF | Date | Governing HIPs |
|:------|:----|:-----|:---------------|
| **Flagship HIP**: [Compact Capability Discovery for Agentic Tool Surfaces: Unified 19-Tool and 4-Tool Code Mode MCP](https://papers.hanzo.ai/hanzo-mcp-code-mode/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-mcp-code-mode.pdf) | 2026-12-20 | [HIP-0010](./HIPs/hip-0010-model-context-protocol-mcp-integration-standards.md), [HIP-0300](./HIPs/hip-0300-unified-mcp.md), [HIP-1477](./HIPs/hip-1477-mcp-mesh-device-agent-onboarding-and-earning.md) |
| **Vertical Composition**: [Vertical Composition for Agentic Cloud Systems](https://papers.hanzo.ai/vertical-composition/) | [PDF](https://papers.hanzo.ai/pdfs/vertical-composition.pdf) | 2026-12-20 | [HIP-0106](./HIPs/hip-0106-hanzo-plugin-contract.md), [HIP-0117](./HIPs/hip-0117-cloud-in-a-box.md), [HIP-0119](./HIPs/hip-0119-hanzo-service-conventions.md), [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-0128](./HIPs/hip-0128-resource-surface-standard.md), [HIP-0130](./HIPs/hip-0130-open-core-split.md), [HIP-0520](./HIPs/hip-0520-serving-topology.md), [HIP-1146](./HIPs/hip-1146-sandbox-compute-primitive.md) |
| **Vertical Composition**: [Hanzo Vertical Agentic Cloud](https://papers.hanzo.ai/hanzo-vertical-agentic-cloud/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-vertical-agentic-cloud.pdf) | 2026-12-19 | [HIP-0000](./HIPs/hip-0000-hanzo-ai-architecture-framework.md), [HIP-0106](./HIPs/hip-0106-hanzo-plugin-contract.md), [HIP-0117](./HIPs/hip-0117-cloud-in-a-box.md), [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-0143](./HIPs/hip-0143-egress-outbound-trust-boundary.md), [HIP-0520](./HIPs/hip-0520-serving-topology.md), [HIP-1486](./HIPs/hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) |
| **Quasar Consensus**: [Consensus Orders Decisions, Not Bytes](https://papers.hanzo.ai/hanzo-consensus-plugin-platform/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-consensus-plugin-platform.pdf) | 2026-09-24 | [HIP-0106](./HIPs/hip-0106-hanzo-plugin-contract.md), [HIP-0107](./HIPs/hip-0107-streaming-replication-over-vfs.md), [HIP-0125](./HIPs/hip-0125-consensus-plugin-placement-platform.md) |
| [Economical Serving and the hanzo.ai Platform](https://papers.hanzo.ai/hanzo-platform-infra-desktop/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-platform-infra-desktop.pdf) | 2026-06-15 | [HIP-0014](./HIPs/hip-0014-application-deployment-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-0117](./HIPs/hip-0117-cloud-in-a-box.md), [HIP-1350](./HIPs/hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) |
| [The Unified Sovereign-Tenant Cloud](https://papers.hanzo.ai/hanzo-unified-tenant-cloud/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-unified-tenant-cloud.pdf) | 2026-07-08 | [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0005](./HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md), [HIP-0106](./HIPs/hip-0106-hanzo-plugin-contract.md), [HIP-0107](./HIPs/hip-0107-streaming-replication-over-vfs.md), [HIP-0117](./HIPs/hip-0117-cloud-in-a-box.md), [HIP-0118](./HIPs/hip-0118-superadmin-and-tenant-isolation-model.md), [HIP-0302](./HIPs/hip-0302-encrypted-sqlite-replication-standard.md), [HIP-1104](./HIPs/hip-1104-base-hosted-backend.md) |
| **Autonomous Agents**: [Agents That Hack Their Own Harness](https://papers.hanzo.ai/hanzo-harness-hacking/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-harness-hacking.pdf) | 2026-02-15 | — |
| **Autonomous Agents**: [The Unified Agent Harness](https://papers.hanzo.ai/hanzo-unified-harness/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-unified-harness.pdf) | 2026-02-15 | — |

### Transport & Security (5)

| Paper | PDF | Date | Governing HIPs |
|:------|:----|:-----|:---------------|
| **Vertical Composition**: [ZAP: A Binary Transport for Secure, Low-Overhead RPC](https://papers.hanzo.ai/zap-binary-transport/) | [PDF](https://papers.hanzo.ai/pdfs/zap-binary-transport.pdf) | 2026-12-20 | [HIP-0005](./HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md), [HIP-0069](./HIPs/hip-0069-service-discovery-and-auto-bridge.md), [HIP-0114](./HIPs/hip-0114-zap-inter-vm-cognitive-transport.md), [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-0122](./HIPs/hip-0122-zip-zap-native-application-server.md), [HIP-0128](./HIPs/hip-0128-resource-surface-standard.md), [HIP-1341](./HIPs/hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md), [HIP-1486](./HIPs/hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) |
| **Vertical Composition**: [Credential Isolation in Multi-Tenant AI Systems](https://papers.hanzo.ai/credential-isolation/) | [PDF](https://papers.hanzo.ai/pdfs/credential-isolation.pdf) | 2026-12-20 | [HIP-0005](./HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md), [HIP-0026](./HIPs/hip-0026-identity-access-management-standard.md), [HIP-0027](./HIPs/hip-0027-secrets-management-standard.md), [HIP-0054](./HIPs/hip-0054-zero-trust-architecture-standard.md), [HIP-0118](./HIPs/hip-0118-superadmin-and-tenant-isolation-model.md), [HIP-0136](./HIPs/hip-0136-one-secret-one-path.md), [HIP-0143](./HIPs/hip-0143-egress-outbound-trust-boundary.md), [HIP-1134](./HIPs/hip-1134-kms-secret-custody.md), [HIP-1339](./HIPs/hip-1339-environment-codebase-preflight-and-secrets.md), [HIP-1341](./HIPs/hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md), [HIP-1486](./HIPs/hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) |
| **Attested Compute & Identity**: [Node Identity: The Wallet as the Node](https://papers.hanzo.ai/hip-node-identity-wallet/) | [PDF](https://papers.hanzo.ai/pdfs/hip-node-identity-wallet.pdf) | 2026-09-05 | [HIP-0024](./HIPs/hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0026](./HIPs/hip-0026-identity-access-management-standard.md), [HIP-0027](./HIPs/hip-0027-secrets-management-standard.md), [HIP-0097](./HIPs/hip-0097-clean-node-identity-did-hanzo-name.md), [HIP-0134](./HIPs/hip-0134-one-process-one-socket-one-identity.md), [HIP-1325](./HIPs/hip-1325-node-your-machines-on-a-socket.md) |
| **Compute Markets**: [Hybrid Post-Quantum Retrofit](https://papers.hanzo.ai/retrofit/) | [PDF](https://papers.hanzo.ai/pdfs/retrofit.pdf) | 2026-07-01 | [HIP-0005](./HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md), [HIP-0084](./HIPs/hip-0084-pulsar-m-dkg.md), [HIP-0097](./HIPs/hip-0097-clean-node-identity-did-hanzo-name.md) |
| **Compute Markets**: [Threshold Settlement](https://papers.hanzo.ai/custody/) | [PDF](https://papers.hanzo.ai/pdfs/custody.pdf) | 2026-07-01 | [HIP-0084](./HIPs/hip-0084-pulsar-m-dkg.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md) |

### Foundation Models (10)

| Paper | PDF | Date | Governing HIPs |
|:------|:----|:-----|:---------------|
| **Zen Family**: [Zen 7 (35B-A3B) and learning during use](https://papers.hanzo.ai/zen7/) | [PDF](https://papers.hanzo.ai/pdfs/zen7.pdf) | 2026-12-20 | [HIP-0039](./HIPs/hip-0039-zen-model-architecture.md), [HIP-0300](./HIPs/hip-0300-unified-mcp.md), [HIP-0511](./HIPs/hip-0511-model-families.md), [HIP-1476](./HIPs/hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md) |
| **Zen Family**: [Zen 6: Hybrid Attention-State-Space Architecture, Nano Edge Inference, and Cyber Specialization](https://papers.hanzo.ai/zen6/) | [PDF](https://papers.hanzo.ai/pdfs/zen6.pdf) | 2026-11-20 | [HIP-0039](./HIPs/hip-0039-zen-model-architecture.md), [HIP-0511](./HIPs/hip-0511-model-families.md), [HIP-0904](./HIPs/hip-0904-zen6.md) |
| **Zen Family**: [Zen 5: Reasoning-Native Frontier MoE and Coding Specialists (zen5.8, zen5.8-coder)](https://papers.hanzo.ai/zen5/) | [PDF](https://papers.hanzo.ai/pdfs/zen5.pdf) | 2026-06-30 | [HIP-0039](./HIPs/hip-0039-zen-model-architecture.md), [HIP-0300](./HIPs/hip-0300-unified-mcp.md), [HIP-0511](./HIPs/hip-0511-model-families.md) |
| **Zen Family**: [Zen 6 Nano and Zen 6: Hadamard-Rotated 1.58-Bit Ternary Post-Training and Multi-Runtime Open Weights](https://papers.hanzo.ai/zen6-ternary-qat/) | [PDF](https://papers.hanzo.ai/pdfs/zen6-ternary-qat.pdf) | 2026-11-15 | [HIP-0039](./HIPs/hip-0039-zen-model-architecture.md), [HIP-0904](./HIPs/hip-0904-zen6.md) |
| **Native Stack**: [Native Training in the Hanzo Engine](https://papers.hanzo.ai/hanzo-native-training/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-native-training.pdf) | 2026-06-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-0109](./HIPs/hip-0109-hanzo-ml-cloud-toolkit.md), [HIP-1333](./HIPs/hip-1333-train-one-endpoint-for-training.md) |
| **Native Stack**: [Continuously-Learning Private AI](https://papers.hanzo.ai/hanzo-continuous-learning-privacy/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-continuous-learning-privacy.pdf) | 2026-06-15 | [HIP-0006](./HIPs/hip-0006-per-user-fine-tuning-architecture-for-personalized-ai.md), [HIP-0524](./HIPs/hip-0524-the-personal-agent.md), [HIP-1333](./HIPs/hip-1333-train-one-endpoint-for-training.md), [HIP-1478](./HIPs/hip-1478-federated-leaderless-model-evolution.md) |
| **Native Stack**: [The Film Is Not a Context Window](https://papers.hanzo.ai/hanzo-longform-media/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-longform-media.pdf) | 2026-07-16 | [HIP-1408](./HIPs/hip-1408-hanzo-film.md) |
| **Native Stack**: [The Frame Is the Token](https://papers.hanzo.ai/hanzo-generative-games/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-generative-games.pdf) | 2026-07-16 | [HIP-1468](./HIPs/hip-1468-hanzo-games.md) |
| **Zen Family**: [Zen 8: Neural Mixture of Experts](https://papers.hanzo.ai/zen8-neural-moe/) | [PDF](https://papers.hanzo.ai/pdfs/zen8-neural-moe.pdf) | 2026-12-20 | [HIP-0039](./HIPs/hip-0039-zen-model-architecture.md), [HIP-0511](./HIPs/hip-0511-model-families.md), [HIP-1491](./HIPs/hip-1491-zen8-neural-moe.md) |
| **Autonomous Agents**: [The Trajectory of Code](https://papers.hanzo.ai/code-trajectory/) | [PDF](https://papers.hanzo.ai/pdfs/code-trajectory.pdf) | 2026-10-15 | — |

### Cognitive & Memory (19)

| Paper | PDF | Date | Governing HIPs |
|:------|:----|:-----|:---------------|
| **Agent Memory**: [A Temporal Assertion Graph](https://papers.hanzo.ai/hanzo-temporal-assertion-graph/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-temporal-assertion-graph.pdf) | 2026-09-22 | [HIP-1198](./HIPs/hip-1198-graph-assertion-plane.md), [HIP-1261](./HIPs/hip-1261-label.md) |
| **Agent Memory**: [Sparse-Basis Inverted Indexes and Part-Level Routing for Retrieval over Column Stores](https://papers.hanzo.ai/hanzo-sparse-basis-routing/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-sparse-basis-routing.pdf) | 2026-09-22 | [HIP-0526](./HIPs/hip-0526-semantic-memory.md) |
| **Cognitive Stack**: [Jin 2: Predictive Latent World-Model State and Bounded One-Step Dynamics](https://papers.hanzo.ai/hanzo-jin/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-jin.pdf) | 2026-12-15 | [HIP-0003](./HIPs/hip-0003-jin-multimodal-ai-architecture.md), [HIP-0007](./HIPs/hip-0007-active-inference-integration-for-hamiltonian-llms.md), [HIP-0511](./HIPs/hip-0511-model-families.md), [HIP-1334](./HIPs/hip-1334-research-unified-runtime.md) |
| **Kai Decision Intelligence**: [Kai 2: Second-Generation Typed Decision Intelligence](https://papers.hanzo.ai/kai2/) | [PDF](https://papers.hanzo.ai/pdfs/kai2.pdf) | 2026-12-15 | [HIP-0511](./HIPs/hip-0511-model-families.md), [HIP-1332](./HIPs/hip-1332-kai-the-decision-model.md) |
| **Kai Decision Intelligence**: [Kai: Typed Decisions under Deterministic Policy](https://papers.hanzo.ai/kai/) | [PDF](https://papers.hanzo.ai/pdfs/kai.pdf) | 2026-10-22 | [HIP-0511](./HIPs/hip-0511-model-families.md), [HIP-1332](./HIPs/hip-1332-kai-the-decision-model.md) |
| **Cognitive Stack**: [Enso 2: Learned Per-Request Routing to Frontier Intelligence, and Enso Ultra's Training-Free Fan-Out Synthesis](https://papers.hanzo.ai/enso/) | [PDF](https://papers.hanzo.ai/pdfs/enso.pdf) | 2026-12-15 | [HIP-0004](./HIPs/hip-0004-llm-gateway-unified-ai-provider-interface.md), [HIP-0510](./HIPs/hip-0510-enso-learned-router.md), [HIP-0511](./HIPs/hip-0511-model-families.md) |
| **Kai Decision Intelligence**: [Kai: Calibrated Discrete Decision Intelligence for Autonomous Agent Loops](https://papers.hanzo.ai/kai-decision-model/) | [PDF](https://papers.hanzo.ai/pdfs/kai-decision-model.pdf) | 2026-10-28 | [HIP-1332](./HIPs/hip-1332-kai-the-decision-model.md), [HIP-1346](./HIPs/hip-1346-evidence-grounded-retrieval-and-decision-evaluation.md) |
| **Agent Memory**: [Linkage, Not Similarity](https://papers.hanzo.ai/hanzo-context-memory/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-context-memory.pdf) | 2026-09-15 | [HIP-0522](./HIPs/hip-0522-the-context-graph.md), [HIP-0526](./HIPs/hip-0526-semantic-memory.md), [HIP-1147](./HIPs/hip-1147-search-hybrid-retrieval.md), [HIP-1198](./HIPs/hip-1198-graph-assertion-plane.md), [HIP-1260](./HIPs/hip-1260-knowledge.md), [HIP-1346](./HIPs/hip-1346-evidence-grounded-retrieval-and-decision-evaluation.md), [HIP-1488](./HIPs/hip-1488-hanzo-continuous-learning-architecture.md) |
| **Cognitive Stack**: [Hanzo Router](https://papers.hanzo.ai/hanzo-router/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-router.pdf) | 2026-07-07 | [HIP-0004](./HIPs/hip-0004-llm-gateway-unified-ai-provider-interface.md), [HIP-0510](./HIPs/hip-0510-enso-learned-router.md), [HIP-1350](./HIPs/hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) |
| [What a Dormant Agent Costs](https://papers.hanzo.ai/hanzo-dormant-agents/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-dormant-agents.pdf) | 2026-09-07 | [HIP-0009](./HIPs/hip-0009-agent-sdk-multi-agent-orchestration-framework.md), [HIP-0108](./HIPs/hip-0108-on-demand-supervisor.md), [HIP-1146](./HIPs/hip-1146-sandbox-compute-primitive.md), [HIP-1210](./HIPs/hip-1210-agents-define-run-keep.md), [HIP-1344](./HIPs/hip-1344-agent-optimized-storage-and-recovery.md) |
| **Agent Memory**: [Hops Do Not Fix Multi-Hop Retrieval](https://papers.hanzo.ai/hanzo-multi-hop-retrieval/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-multi-hop-retrieval.pdf) | 2026-09-07 | [HIP-0522](./HIPs/hip-0522-the-context-graph.md), [HIP-0526](./HIPs/hip-0526-semantic-memory.md), [HIP-1147](./HIPs/hip-1147-search-hybrid-retrieval.md), [HIP-1346](./HIPs/hip-1346-evidence-grounded-retrieval-and-decision-evaluation.md) |
| **Agent Memory**: [Retrieval Scoped by Subject](https://papers.hanzo.ai/locomo-subject-scope/) | [PDF](https://papers.hanzo.ai/pdfs/locomo-subject-scope.pdf) | 2026-09-09 | [HIP-0522](./HIPs/hip-0522-the-context-graph.md), [HIP-0526](./HIPs/hip-0526-semantic-memory.md), [HIP-1198](./HIPs/hip-1198-graph-assertion-plane.md), [HIP-1346](./HIPs/hip-1346-evidence-grounded-retrieval-and-decision-evaluation.md) |
| **Autonomous Agents**: [Telemetry-Driven Self-Improvement](https://papers.hanzo.ai/hanzo-self-improving-agents/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-self-improving-agents.pdf) | 2026-02-15 | — |
| **Autonomous Agents**: [Federated Agent Intelligence](https://papers.hanzo.ai/hanzo-federated-agents/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-federated-agents.pdf) | 2026-02-15 | [HIP-1478](./HIPs/hip-1478-federated-leaderless-model-evolution.md) |
| **Autonomous Agents**: [Training-Free Continuous Learning for Tool-Using Agents](https://papers.hanzo.ai/hanzo-agent-grpo/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-agent-grpo.pdf) | 2026-02-15 | — |
| **Semantic Optimization**: [Active Semantic Optimization](https://papers.hanzo.ai/hanzo-aso/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-aso.pdf) | 2025-09-15 | — |
| **Continually Improving Fleets**: [Critical Alignment of Agentic Fleets](https://papers.hanzo.ai/hanzo-mean-field-alignment/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-mean-field-alignment.pdf) | 2026-11-10 | — |
| **Continually Improving Fleets**: [Evolutionary Orchestration of Agentic Fleets](https://papers.hanzo.ai/hanzo-evolutionary-orchestration/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-evolutionary-orchestration.pdf) | 2026-11-12 | — |
| **Continually Improving Fleets**: [The Reward Is a Flock](https://papers.hanzo.ai/hanzo-adversarial-mean-field-feedback/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-adversarial-mean-field-feedback.pdf) | 2026-11-14 | — |

### Inference & Runtime (21)

| Paper | PDF | Date | Governing HIPs |
|:------|:----|:-----|:---------------|
| **Vertical Composition**: [The Cost of Serving Language Model Streams](https://papers.hanzo.ai/llm-stream-serving/) | [PDF](https://papers.hanzo.ai/pdfs/llm-stream-serving.pdf) | 2026-12-20 | [HIP-0004](./HIPs/hip-0004-llm-gateway-unified-ai-provider-interface.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1140](./HIPs/hip-1140-ml-model-serving.md), [HIP-1211](./HIPs/hip-1211-ai-the-model-api.md), [HIP-1345](./HIPs/hip-1345-agent-aware-model-serving-and-cache-reuse.md) |
| **Vertical Composition**: [Resource Efficiency in Integrated Cloud Data Services](https://papers.hanzo.ai/cloud-data-services/) | [PDF](https://papers.hanzo.ai/pdfs/cloud-data-services.pdf) | 2026-12-20 | [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-0401](./HIPs/hip-0401-datastore-crd.md), [HIP-0405](./HIPs/hip-0405-s3-crd.md), [HIP-1060](./HIPs/hip-1060-pubsub-the-tenant-door-on-the-bus.md), [HIP-1061](./HIPs/hip-1061-mq-queues-and-streams.md), [HIP-1165](./HIPs/hip-1165-s3-buckets-and-objects.md), [HIP-1482](./HIPs/hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), [HIP-1486](./HIPs/hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) |
| **Data Plane**: [Datastore: Profile-Guided, Post-Link, and Transport Optimization of a Columnar Analytics Engine](https://papers.hanzo.ai/hanzo-datastore/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-datastore.pdf) | 2026-06-20 | [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1405](./HIPs/hip-1405-unified-global-analytics.md) |
| **Hanzo Engine**: [Adaptive Speculative Decoding, Sub-Millisecond Tokenization, and Hot-Path Inference Systems in Hanzo Engine](https://papers.hanzo.ai/hanzo-adaptive-hotpath/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-adaptive-hotpath.pdf) | 2026-11-15 | [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-1124](./HIPs/hip-1124-engine-runtime-lens.md), [HIP-1345](./HIPs/hip-1345-agent-aware-model-serving-and-cache-reuse.md) |
| **Native Stack**: [One Native Stack for Private, Continuously-Learning AI](https://papers.hanzo.ai/hanzo-native-stack-thesis/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-native-stack-thesis.pdf) | 2026-06-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-1140](./HIPs/hip-1140-ml-model-serving.md), [HIP-1333](./HIPs/hip-1333-train-one-endpoint-for-training.md) |
| **Hanzo Engine**: [Native ROCm Inference on a Consumer RDNA3.5 APU](https://papers.hanzo.ai/hanzo-rocm-inference/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-rocm-inference.pdf) | 2026-06-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-1124](./HIPs/hip-1124-engine-runtime-lens.md) |
| **Hanzo Engine**: [Edge LLM Inference Across Commodity Accelerators](https://papers.hanzo.ai/hanzo-cross-backend-inference/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-cross-backend-inference.pdf) | 2026-06-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-1124](./HIPs/hip-1124-engine-runtime-lens.md) |
| **One Source, Every Backend**: [Refutation-Driven Performance Engineering](https://papers.hanzo.ai/refutation-driven-perf/) | [PDF](https://papers.hanzo.ai/pdfs/refutation-driven-perf.pdf) | 2026-07-18 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-1145](./HIPs/hip-1145-research-experiment-record.md) |
| **One Source, Every Backend**: [Evolutionary Schedule Search in a One-Source Kernel DSL](https://papers.hanzo.ai/evolutionary-schedule-search/) | [PDF](https://papers.hanzo.ai/pdfs/evolutionary-schedule-search.pdf) | 2026-07-18 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md), [HIP-0129](./HIPs/hip-0129-eval-the-judgment-plane.md) |
| **One Source, Every Backend**: [One Source, Every Backend](https://papers.hanzo.ai/hanzo-kernel-dsl/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-kernel-dsl.pdf) | 2026-07-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) |
| **One Source, Every Backend**: [When Does a Kernel Win Surface?](https://papers.hanzo.ai/hanzo-kernel-optimization/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-kernel-optimization.pdf) | 2026-06-25 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) |
| **One Source, Every Backend**: [Fusion Is Composition](https://papers.hanzo.ai/hanzo-fusion-is-composition/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-fusion-is-composition.pdf) | 2026-07-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md) |
| **One Source, Every Backend**: [The Schedule Is a Value](https://papers.hanzo.ai/hanzo-comptime-autotune/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-comptime-autotune.pdf) | 2026-07-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md) |
| **One Source, Every Backend**: [One Oracle, Every Backend](https://papers.hanzo.ai/hanzo-bitexact-oracle/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-bitexact-oracle.pdf) | 2026-07-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md) |
| **One Source, Every Backend**: [Intrinsic Islands](https://papers.hanzo.ai/hanzo-intrinsic-islands/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-intrinsic-islands.pdf) | 2026-07-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md) |
| **One Source, Every Backend**: [Verify, Then Delete](https://papers.hanzo.ai/hanzo-collapse-methodology/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-collapse-methodology.pdf) | 2026-07-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md) |
| **One Source, Every Backend**: [When the Product Won't Collapse](https://papers.hanzo.ai/hanzo-int8-mmq-negative-result/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-int8-mmq-negative-result.pdf) | 2026-07-15 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md) |
| **Hanzo Engine**: [Hanzo ML and Hanzo Engine](https://papers.hanzo.ai/hanzo-inference-stack/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-inference-stack.pdf) | 2026-07-10 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) |
| **Hanzo Engine**: [hanzo-engine: A Portable Single-Binary LLM Inference Engine](https://papers.hanzo.ai/hanzo-engine/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-engine.pdf) | 2026-07-12 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) |
| **Hanzo Engine**: [One Cluster, Every Vendor](https://papers.hanzo.ai/hanzo-heterogeneous-distributed-inference/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-heterogeneous-distributed-inference.pdf) | 2026-07-16 | [HIP-0019](./HIPs/hip-0019-tensor-operations-standard.md), [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) |
| **Hanzo Engine**: [The Latency Physics of Geo-Distributed Autoregressive Decode](https://papers.hanzo.ai/hanzo-distributed-decode-latency/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-distributed-decode-latency.pdf) | 2026-07-16 | [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) |

### Consensus & Protocols (9)

| Paper | PDF | Date | Governing HIPs |
|:------|:----|:-----|:---------------|
| **Quasar Consensus**: [Unified Native Quasar HA Consensus vs. Raft and ZooKeeper Adaptors](https://papers.hanzo.ai/quasar-unified-ha/) | [PDF](https://papers.hanzo.ai/pdfs/quasar-unified-ha.pdf) | 2026-12-18 | [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1482](./HIPs/hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) |
| **Quasar Consensus**: [Sovereign Quasar Cloud](https://papers.hanzo.ai/hanzo-sovereign-quasar-cloud/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-sovereign-quasar-cloud.pdf) | 2026-12-17 | [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-0405](./HIPs/hip-0405-s3-crd.md), [HIP-1146](./HIPs/hip-1146-sandbox-compute-primitive.md), [HIP-1350](./HIPs/hip-1350-linked-desktops-provider-accounts-usage-and-routing.md), [HIP-1482](./HIPs/hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) |
| **Proof of AI & Settlement**: [Proof of AI](https://papers.hanzo.ai/hanzo-proof-of-ai/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-proof-of-ai.pdf) | 2026-06-24 | [HIP-0008](./HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md) |
| **Proof of AI & Settlement**: [Hanzo AI Chain (AIVM)](https://papers.hanzo.ai/hanzo-ai-chain/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf) | 2026-08-18 | [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0024](./HIPs/hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1479](./HIPs/hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md), [HIP-1482](./HIPs/hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) |
| **Proof of AI & Settlement**: [Hanzo Network Whitepaper](https://papers.hanzo.ai/network-whitepaper/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-network-whitepaper.pdf) | 2024-10-20 | [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0008](./HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md), [HIP-0020](./HIPs/hip-0020-blockchain-node-standard.md), [HIP-0024](./HIPs/hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1472](./HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md), [HIP-1479](./HIPs/hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) |
| **Compute Markets**: [The Price of Certainty](https://papers.hanzo.ai/soundness/) | [PDF](https://papers.hanzo.ai/pdfs/soundness.pdf) | 2026-07-01 | [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1472](./HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md), [HIP-1475](./HIPs/hip-1475-opt-in-compute-sharing.md) |
| **Compute Markets**: [Byte Equality](https://papers.hanzo.ai/equality/) | [PDF](https://papers.hanzo.ai/pdfs/equality.pdf) | 2026-07-01 | [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1472](./HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md) |
| **Compute Markets**: [Las Vegas Workloads](https://papers.hanzo.ai/search/) | [PDF](https://papers.hanzo.ai/pdfs/search.pdf) | 2026-07-01 | [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1472](./HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md) |
| **Semantic Optimization**: [Decentralized Semantic Optimization](https://papers.hanzo.ai/hanzo-dso/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-dso.pdf) | 2023-12-15 | — |

### Economics & Markets (10)

| Paper | PDF | Date | Governing HIPs |
|:------|:----|:-----|:---------------|
| **Flagship HIP**: [Atomic Multi-Replica Credit Reservation and Metering for Streaming Language Model Gateways](https://papers.hanzo.ai/hanzo-distributed-ai-billing/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-distributed-ai-billing.pdf) | 2026-12-20 | [HIP-0018](./HIPs/hip-0018-payment-processing-standard.md), [HIP-0025](./HIPs/hip-0025-bot-agent-wallet-rpc-billing-protocol.md), [HIP-0121](./HIPs/hip-0121-byo-compute-fleet-and-metered-billing.md) |
| **Proof of AI & Settlement**: [Compute Settlement](https://papers.hanzo.ai/hip-compute-settlement/) | [PDF](https://papers.hanzo.ai/pdfs/hip-compute-settlement.pdf) | 2026-10-30 | [HIP-0024](./HIPs/hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0095](./HIPs/hip-0095-qos-challenge-system.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1313](./HIPs/hip-1313-usage-the-metered-record.md), [HIP-1325](./HIPs/hip-1325-node-your-machines-on-a-socket.md) |
| [Cloud Economics of a Sovereign OSS Stack](https://papers.hanzo.ai/hanzo-cloud-economics/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-cloud-economics.pdf) | 2026-06-15 | [HIP-0000](./HIPs/hip-0000-hanzo-ai-architecture-framework.md), [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0117](./HIPs/hip-0117-cloud-in-a-box.md), [HIP-0121](./HIPs/hip-0121-byo-compute-fleet-and-metered-billing.md), [HIP-0520](./HIPs/hip-0520-serving-topology.md) |
| **Compute Markets**: [Hamiltonian Market Maker (HMM)](https://papers.hanzo.ai/hanzo-hmm/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-hmm.pdf) | 2025-09-15 | [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0008](./HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md) |
| **Compute Markets**: [The Hamiltonian Market Maker](https://papers.hanzo.ai/mechanism/) | [PDF](https://papers.hanzo.ai/pdfs/mechanism.pdf) | 2026-07-01 | [HIP-0008](./HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md), [HIP-1480](./HIPs/hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) |
| **Compute Markets**: [Clearing Heterogeneous Compute](https://papers.hanzo.ai/clearing/) | [PDF](https://papers.hanzo.ai/pdfs/clearing.pdf) | 2026-07-01 | [HIP-0008](./HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md), [HIP-0121](./HIPs/hip-0121-byo-compute-fleet-and-metered-billing.md) |
| **Compute Markets**: [Compute With Memory](https://papers.hanzo.ai/residency/) | [PDF](https://papers.hanzo.ai/pdfs/residency.pdf) | 2026-07-01 | [HIP-0008](./HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md), [HIP-0121](./HIPs/hip-0121-byo-compute-fleet-and-metered-billing.md) |
| **Compute Markets**: [Where the Surplus Comes From](https://papers.hanzo.ai/surplus/) | [PDF](https://papers.hanzo.ai/pdfs/surplus.pdf) | 2026-07-01 | [HIP-0008](./HIPs/hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md) |
| **Compute Markets**: [Coinage](https://papers.hanzo.ai/coinage/) | [PDF](https://papers.hanzo.ai/pdfs/coinage.pdf) | 2026-07-01 | [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1479](./HIPs/hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) |
| **Proof of AI & Settlement**: [Settlement](https://papers.hanzo.ai/settlement/) | [PDF](https://papers.hanzo.ai/pdfs/settlement.pdf) | 2026-07-01 | [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0024](./HIPs/hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-0121](./HIPs/hip-0121-byo-compute-fleet-and-metered-billing.md) |

### Hardware & TEE (4)

| Paper | PDF | Date | Governing HIPs |
|:------|:----|:-----|:---------------|
| **Flagship HIP**: [Hardware-Isolated Agent Execution with Native ZAP MicroVMs and Sub-50ms Memory Snapshots](https://papers.hanzo.ai/hanzo-vm-microvm-isolation/) | [PDF](https://papers.hanzo.ai/pdfs/hanzo-vm-microvm-isolation.pdf) | 2026-12-20 | [HIP-1146](./HIPs/hip-1146-sandbox-compute-primitive.md), [HIP-1486](./HIPs/hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) |
| **Attested Compute & Identity**: [The Confidential Tier](https://papers.hanzo.ai/hip-confidential-tier/) | [PDF](https://papers.hanzo.ai/pdfs/hip-confidential-tier.pdf) | 2026-09-05 | [HIP-0027](./HIPs/hip-0027-secrets-management-standard.md), [HIP-0095](./HIPs/hip-0095-qos-challenge-system.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1325](./HIPs/hip-1325-node-your-machines-on-a-socket.md), [HIP-1475](./HIPs/hip-1475-opt-in-compute-sharing.md) |
| **Attested Compute & Identity**: [Measured Boot: What a Machine Is, Stated as a Number](https://papers.hanzo.ai/hip-measured-boot/) | [PDF](https://papers.hanzo.ai/pdfs/hip-measured-boot.pdf) | 2026-09-06 | [HIP-0005](./HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md), [HIP-0027](./HIPs/hip-0027-secrets-management-standard.md) |
| **Attested Compute & Identity**: [Attested Inference on Operator Hardware](https://papers.hanzo.ai/attestation/) | [PDF](https://papers.hanzo.ai/pdfs/attestation.pdf) | 2026-09-05 | [HIP-0095](./HIPs/hip-0095-qos-challenge-system.md), [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md), [HIP-1325](./HIPs/hip-1325-node-your-machines-on-a-socket.md), [HIP-1475](./HIPs/hip-1475-opt-in-compute-sharing.md) |
## Resources

- Documentation: [docs.hanzo.ai](https://docs.hanzo.ai)
- Research Papers: [papers.hanzo.ai](https://papers.hanzo.ai)
- Discord: [discord.gg/XthHQQj](https://discord.gg/XthHQQj)
- GitHub: [git.zt/hanzoai](https://git.zt/hanzoai)
- Twitter: [@hanzoai](https://twitter.com/hanzoai)

## License

All HIPs are released under CC0 1.0 Universal Public Domain Dedication.

---

<div align="center">
  <strong>Building the future of AI infrastructure, one proposal at a time.</strong>
</div>

## Reading order

Start with the guided learning paths; they are conceptual reading sequences, not a claim that every dependency has already been implemented. The dependency reference and capability groups below are generated from the corpus. HIP identifiers remain permanent.

### Guided learning paths

- **1. Understand the system** — Start with the map, then learn the invariants of identity, capabilities and composition.
  [HIP-0000](./HIPs/hip-0000-hanzo-ai-architecture-framework.md) · [HIP-1400](./HIPs/hip-1400-os-conformance-and-specification-manifest.md) · [HIP-0139](./HIPs/hip-0139-capability.md) · [HIP-0106](./HIPs/hip-0106-hanzo-plugin-contract.md) · [HIP-0026](./HIPs/hip-0026-identity-access-management-standard.md) · [HIP-0519](./HIPs/hip-0519-one-identity-boundary.md) · [HIP-0527](./HIPs/hip-0527-tenancy.md) · [HIP-0119](./HIPs/hip-0119-hanzo-service-conventions.md) · [HIP-0128](./HIPs/hip-0128-resource-surface-standard.md) · [HIP-0130](./HIPs/hip-0130-open-core-split.md)
- **2. Understand intelligence** — Learn the model families, routing, decisions, local inference and memory.
  [HIP-0511](./HIPs/hip-0511-model-families.md) · [HIP-0039](./HIPs/hip-0039-zen-model-architecture.md) · [HIP-0904](./HIPs/hip-0904-zen6.md) · [HIP-0510](./HIPs/hip-0510-enso-learned-router.md) · [HIP-1332](./HIPs/hip-1332-kai-the-decision-model.md) · [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) · [HIP-1211](./HIPs/hip-1211-ai-the-model-api.md) · [HIP-0522](./HIPs/hip-0522-the-context-graph.md) · [HIP-0526](./HIPs/hip-0526-semantic-memory.md) · [HIP-0524](./HIPs/hip-0524-the-personal-agent.md)
- **3. Put intelligence to work** — Compose agents, tools, graphs, triggers and recovery without duplicating the runtime.
  [HIP-0009](./HIPs/hip-0009-agent-sdk-multi-agent-orchestration-framework.md) · [HIP-1210](./HIPs/hip-1210-agents-define-run-keep.md) · [HIP-0010](./HIPs/hip-0010-model-context-protocol-mcp-integration-standards.md) · [HIP-0300](./HIPs/hip-0300-unified-mcp.md) · [HIP-1213](./HIPs/hip-1213-tools-the-tool-plane.md) · [HIP-1061](./HIPs/hip-1061-mq-queues-and-streams.md) · [HIP-1062](./HIPs/hip-1062-tasks-the-durable-run.md) · [HIP-1064](./HIPs/hip-1064-flow-the-canvas-plane.md) · [HIP-1063](./HIPs/hip-1063-auto-flows-that-run-themselves.md) · [HIP-1347](./HIPs/hip-1347-event-driven-agent-reliability.md) · [HIP-1330](./HIPs/hip-1330-dev-the-agent-loop.md)
- **4. Build on Hanzo OS** — Understand placement, native and web execution, application shells and generated interfaces.
  [HIP-1414](./HIPs/hip-1414-hanzo-os-runtime.md) · [HIP-0504](./HIPs/hip-0504-unified-design-system.md) · [HIP-0528](./HIPs/hip-0528-mods-the-app-sdk.md) · [HIP-1415](./HIPs/hip-1415-generative-ui-a2ui-protocol.md) · [HIP-1417](./HIPs/hip-1417-hanzo-browser.md) · [HIP-1350](./HIPs/hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) · [HIP-1337](./HIPs/hip-1337-space-workspaces-drives-and-files.md)
- **5. Create without boundaries** — Learn the shared project model, studio, design, image, video and real-time audio editors.
  [HIP-1406](./HIPs/hip-1406-hanzo-creative-standard-library.md) · [HIP-0506](./HIPs/hip-0506-hanzo-studio-agentic-creative-runtime.md) · [HIP-1416](./HIPs/hip-1416-hanzo-design.md) · [HIP-1407](./HIPs/hip-1407-hanzo-image.md) · [HIP-1408](./HIPs/hip-1408-hanzo-film.md) · [HIP-1409](./HIPs/hip-1409-hanzo-effects.md) · [HIP-1410](./HIPs/hip-1410-hanzo-clips.md) · [HIP-1413](./HIPs/hip-1413-hanzo-audio.md) · [HIP-1411](./HIPs/hip-1411-hanzo-sound.md) · [HIP-1412](./HIPs/hip-1412-hanzo-dj.md)
- **6. Work better together** — Workspaces, collaboration, CRM, commerce, company operations and entitlements.
  [HIP-0521](./HIPs/hip-0521-org-hierarchy.md) · [HIP-1048](./HIPs/hip-1048-team.md) · [HIP-1107](./HIPs/hip-1107-bot-runs-on-a-surface.md) · [HIP-1120](./HIPs/hip-1120-crm-sales-pipeline.md) · [HIP-1220](./HIPs/hip-1220-commerce-the-merchant-half.md) · [HIP-1223](./HIPs/hip-1223-agentic-commerce-protocols.md) · [HIP-0903](./HIPs/hip-0903-agentic-company.md) · [HIP-1312](./HIPs/hip-1312-company-the-formation-machine.md) · [HIP-1181](./HIPs/hip-1181-plan-tier-catalog.md) · [HIP-1202](./HIPs/hip-1202-entitlement.md)
- **7. Run intelligence anywhere** — Build the cloud, durable data, isolated hosts, network, verified capacity and metering.
  [HIP-0117](./HIPs/hip-0117-cloud-in-a-box.md) · [HIP-1104](./HIPs/hip-1104-base-hosted-backend.md) · [HIP-1342](./HIPs/hip-1342-disk-a-filesystem-on-an-object-store.md) · [HIP-1146](./HIPs/hip-1146-sandbox-compute-primitive.md) · [HIP-0123](./HIPs/hip-0123-visor-fleet-autoscaling.md) · [HIP-0121](./HIPs/hip-0121-byo-compute-fleet-and-metered-billing.md) · [HIP-1325](./HIPs/hip-1325-node-your-machines-on-a-socket.md) · [HIP-1172](./HIPs/hip-1172-visor-compute-you-rent.md) · [HIP-1173](./HIPs/hip-1173-network-the-zero-trust-overlay.md) · [HIP-0313](./HIPs/hip-0313-zenlm-dao-genesis-thinking-nodes-and-autonomous-posi-network.md) · [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md) · [HIP-1313](./HIPs/hip-1313-usage-the-metered-record.md)
- **8. Discover and evolve** — Train models, qualify evidence, reproduce discoveries and evolve the system safely.
  [HIP-1333](./HIPs/hip-1333-train-one-endpoint-for-training.md) · [HIP-0129](./HIPs/hip-0129-eval-the-judgment-plane.md) · [HIP-1105](./HIPs/hip-1105-benchmark-measurement-arena.md) · [HIP-1103](./HIPs/hip-1103-audit-tamper-evident-trail.md) · [HIP-1334](./HIPs/hip-1334-research-unified-runtime.md) · [HIP-1401](./HIPs/hip-1401-evolutionary-candidate-and-population-protocol.md) · [HIP-1402](./HIPs/hip-1402-hanzo-xp-verified-contribution-protocol.md) · [HIP-1403](./HIPs/hip-1403-autonomous-scientific-research-protocol.md) · [HIP-1404](./HIPs/hip-1404-errors-become-fixes.md) · [HIP-1348](./HIPs/hip-1348-reliable-economical-and-verifiable-ai-infrastructure.md)
- **9. Build an open future** — Learn open-source ownership, release practices, security, and sustainability.
  [HIP-0135](./HIPs/hip-0135-what-is-public.md) · [HIP-0137](./HIPs/hip-0137-one-license.md) · [HIP-0036](./HIPs/hip-0036-ci-cd-build-system-standard.md) · [HIP-0074](./HIPs/hip-0074-software-bill-of-materials-standard.md) · [HIP-0005](./HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md) · [HIP-0143](./HIPs/hip-0143-egress-outbound-trust-boundary.md) · [HIP-0200](./HIPs/hip-0200-responsible-ai-principles.md) · [HIP-0201](./HIPs/hip-0201-model-risk-management.md) · [HIP-0251](./HIPs/hip-0251-ai-compute-carbon-footprint.md) · [HIP-1405](./HIPs/hip-1405-unified-global-analytics.md)
- **10. Everything works together** — Explore the complete application ecosystem, connected by shared intelligence, knowledge, agents and infrastructure.
  [HIP-1418](./HIPs/hip-1418-hanzo-ai-application-catalog.md)

### Dependency reference

### Start here

| | Required by | |
|:--|--:|:--|
| [HIP-0000](./HIPs/hip-0000-hanzo-ai-architecture-framework.md) | — | Hanzo AI Architecture & Framework — the map |
| [HIP-0026](./HIPs/hip-0026-identity-access-management-standard.md) | 150 | Identity & Access Management Standard |
| [HIP-0139](./HIPs/hip-0139-capability.md) | 141 | Capability |
| [HIP-0106](./HIPs/hip-0106-hanzo-plugin-contract.md) | 141 | The Hanzo Plugin Contract |
| [HIP-1418](./HIPs/hip-1418-hanzo-ai-application-catalog.md) | 111 | Hanzo AI — Application Catalog and Launch Contract |
| [HIP-1600](./HIPs/hip-1600-hanzo-professional-application-catalog.md) | 55 | Hanzo Professional Application Catalog & Native Rust/Go Foundation Standard |
| [HIP-0119](./HIPs/hip-0119-hanzo-service-conventions.md) | 45 | Hanzo Service Conventions |

### Then the invariants

| | Required by | |
|:--|--:|:--|
| [HIP-0005](./HIPs/hip-0005-post-quantum-security-for-ai-infrastructure.md) | 39 | Post-Quantum Security for AI Infrastructure |
| [HIP-0027](./HIPs/hip-0027-secrets-management-standard.md) | 30 | Secrets Management Standard |
| [HIP-0118](./HIPs/hip-0118-superadmin-and-tenant-isolation-model.md) | 28 | SuperAdmin & Tenant Isolation Model |
| [HIP-0120](./HIPs/hip-0120-zap-native-transport-and-grpc-elimination.md) | 23 | ZAP-Native Transport & gRPC Elimination |
| [HIP-0001](./HIPs/hip-0001-ai-coin-hanzos-native-currency.md) | 21 | AI Coin - Hanzo Network's Native Currency |
| [HIP-1146](./HIPs/hip-1146-sandbox-compute-primitive.md) | 21 | Sandbox — A Lease on Isolated Compute |
| [HIP-0111](./HIPs/hip-0111-iam-authentication-standard.md) | 19 | Hanzo IAM Authentication Standard |
| [HIP-0135](./HIPs/hip-0135-what-is-public.md) | 19 | What Is Public |
| [HIP-1482](./HIPs/hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) | 19 | Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts |
| [HIP-1488](./HIPs/hip-1488-hanzo-continuous-learning-architecture.md) | 18 | Hanzo Continuous Learning Architecture: Hierarchical Memory (HMEM), Kai Governance, Portable Encrypted Checkpoints & Immutable Safety Boundaries |
| [HIP-0311](./HIPs/hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) | 18 | Hanzo Intelligence Index (HII v1.0), Science & Engineering Index (SEI v1.0), and Recursive Self-Improvement Index (RSI-I v1.0) Standard |
| [HIP-1332](./HIPs/hip-1332-kai-the-decision-model.md) | 17 | Kai — The Decision Model and the Decision Plane |
| [HIP-0129](./HIPs/hip-0129-eval-the-judgment-plane.md) | 17 | Eval — A Score Over Model Output |
| [HIP-0039](./HIPs/hip-0039-zen-model-architecture.md) | 16 | Zen — The Open-Weight Generative Family |
| [HIP-0043](./HIPs/hip-0043-llm-inference-engine-standard.md) | 16 | Hanzo Engine — LLM Inference Engine Standard |
| [HIP-0200](./HIPs/hip-0200-responsible-ai-principles.md) | 16 | Responsible AI Principles and Commitments |
| [HIP-1486](./HIPs/hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) | 16 | Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard |
| [HIP-1403](./HIPs/hip-1403-autonomous-scientific-research-protocol.md) | 14 | Autonomous Scientific Research Protocol |
| [HIP-1479](./HIPs/hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) | 13 | Cross-Chain Proof-of-AI Emission and A-Chain Attestation |
| [HIP-0511](./HIPs/hip-0511-model-families.md) | 12 | Model Families and Seven Research Programs — Satori, Zen 8, HMEM, Jin, Sekai, Enso, and Kai |
| [HIP-0519](./HIPs/hip-0519-one-identity-boundary.md) | 12 | One Identity Boundary |
| [HIP-1103](./HIPs/hip-1103-audit-tamper-evident-trail.md) | 11 | Audit — The Tamper-Evident Trail |
| [HIP-0036](./HIPs/hip-0036-ci-cd-build-system-standard.md) | 11 | CI/CD Build System Standard |
| [HIP-0114](./HIPs/hip-0114-zap-inter-vm-cognitive-transport.md) | 11 | ZAP — Inter-VM Cognitive Transport for Thinking Chains |
| [HIP-1489](./HIPs/hip-1489-programmable-memory-banks-hmem-and-marketplace.md) | 11 | Programmable Memory Banks (.hmem) and Decentralized Marketplace |
| [HIP-0000](./HIPs/hip-0000-hanzo-ai-architecture-framework.md) | 10 | Hanzo AI Architecture & Framework |
| [HIP-0302](./HIPs/hip-0302-encrypted-sqlite-replication-standard.md) | 10 | Hanzo Replicate: Encrypted SQLite Durability for Base Services |
| [HIP-1493](./HIPs/hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) | 10 | HMEM and .mem — Pure-PQ ML-DSA-65 Memory Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0 Interoperability |
| [HIP-1491](./HIPs/hip-1491-zen8-neural-moe.md) | 10 | Zen 8: Neural Mixture of Experts (Neural MoE) Architecture |
| [HIP-1341](./HIPs/hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) | 10 | Hanzo CA — Post-Quantum PKI and Zero-Trust Workload Identity |
| [HIP-1334](./HIPs/hip-1334-research-unified-runtime.md) | 9 | Research — The Unified Research Runtime |
| [HIP-0024](./HIPs/hip-0024-hanzo-sovereign-l1-chain-architecture.md) | 9 | Hanzo Sovereign L1 Chain Architecture |
| [HIP-0504](./HIPs/hip-0504-unified-design-system.md) | 9 | Unified Cross-Platform Design System |
| [HIP-0122](./HIPs/hip-0122-zip-zap-native-application-server.md) | 9 | zip — The ZAP-Native Application Server Core |
| [HIP-1494](./HIPs/hip-1494-mugen-bounded-multi-timescale-evolution.md) | 9 | Mugen — Bounded Multi-Timescale Evolution, External Stage-Gate Verification, and Deterministic Rollback |
| [HIP-1401](./HIPs/hip-1401-evolutionary-candidate-and-population-protocol.md) | 9 | Evolutionary Candidate & Population Protocol |
| [HIP-1472](./HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md) | 9 | Hanzo Software Factory, Decentralized Intelligence Factory & PoSI/PoAI |
| [HIP-1501](./HIPs/hip-1501-unified-binary-zap-transport-and-event-bus.md) | 9 | Unified Binary ZAP Engine with /v1/zap, /v1/ws, /v1/sse, /v1/graphql, and /v1/mcp Adapters |
| [HIP-0004](./HIPs/hip-0004-llm-gateway-unified-ai-provider-interface.md) | 8 | LLM Gateway - Unified AI Provider Interface |
| [HIP-0128](./HIPs/hip-0128-resource-surface-standard.md) | 8 | Resource Surface Standard — Generated REST over ZAP |
| [HIP-0210](./HIPs/hip-0210-safety-evaluation-framework.md) | 8 | Safety Evaluation Framework |
| [HIP-0126](./HIPs/hip-0126-integrations-connectors-and-the-extension-runtime.md) | 8 | Integrations, Connectors & the Extension Runtime — One Registry, One Way |
| [HIP-1492](./HIPs/hip-1492-nio-deterministic-policy-guard.md) | 8 | Nio — Deterministic Fail-Closed Policy Guard and Constitutional Authority Plane |
| [HIP-1521](./HIPs/hip-1521-hanzo-bench-verification-suites.md) | 8 | Hanzo Bench Verification Suites, Adversarial Residual Probes, and Satori Science Ledger Receipts |
| [HIP-0010](./HIPs/hip-0010-model-context-protocol-mcp-integration-standards.md) | 7 | Model Context Protocol (MCP) Integration Standards |
| [HIP-0084](./HIPs/hip-0084-pulsar-m-dkg.md) | 7 | Pulsar-M — Threshold ML-DSA DKG & Signing |
| [HIP-0085](./HIPs/hip-0085-wallet-pq-account-type.md) | 7 | Wallet PQ Account Type (ML-DSA-65 native, 48-byte AccountID) |
| [HIP-0068](./HIPs/hip-0068-ingress-standard.md) | 7 | Ingress Standard |
| [HIP-1480](./HIPs/hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) | 7 | Hanzo Governance Token Stack - AI, sAI, SI, xSI, veSI and K |
| [HIP-1498](./HIPs/hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md) | 7 | Zero-Raft Native hanzod Quasar HA and Hot-Swappable Bare-Metal hanzo-engine Supervision |
| [HIP-0300](./HIPs/hip-0300-unified-mcp.md) | 7 | Unified MCP — one endpoint, and local servers that forward to it |
| [HIP-1232](./HIPs/hip-1232-git-repository-hosting.md) | 7 | Git — Repository Hosting |
| [HIP-1406](./HIPs/hip-1406-hanzo-creative-standard-library.md) | 7 | Hanzo Creative — Shared Standard Library |
| [HIP-1414](./HIPs/hip-1414-hanzo-os-runtime.md) | 7 | Hanzo OS — Reproducible Native and Web Runtime |
| [HIP-1504](./HIPs/hip-1504-autonomous-compute-network-architecture-and-qualification.md) | 7 | Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified ReceiptEnvelopeV1, Universal hanzod Roles, and Qualification Matrix |
| [HIP-1512](./HIPs/hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) | 7 | Pure Native Binary PQ ZAP and Binary WebSocket Transport |
| [HIP-1515](./HIPs/hip-1515-hanzo-cloud-production-architecture.md) | 7 | Hanzo Cloud Production Architecture — 100% Stateless Deployment/cloud, Zero-Raft 5-Workload Quasar ZapDB, and Four-Profile Ephemeral hanzo-vm Isolation |
| [HIP-0003](./HIPs/hip-0003-jin-multimodal-ai-architecture.md) | 6 | Jin — Predictive Latent State and Bounded One-Step Dynamics |
| [HIP-0020](./HIPs/hip-0020-blockchain-node-standard.md) | 6 | Blockchain Node Standard |
| [HIP-0105](./HIPs/hip-0105-in-process-extension-runtime-standard.md) | 6 | In-Process Extension Runtime Standard |
| [HIP-0136](./HIPs/hip-0136-one-secret-one-path.md) | 6 | One Secret, One Path |
| [HIP-1400](./HIPs/hip-1400-os-conformance-and-specification-manifest.md) | 6 | Hanzo OS Conformance & Specification Manifest |
| [HIP-1415](./HIPs/hip-1415-generative-ui-a2ui-protocol.md) | 6 | Generative UI Protocol (A2UI 1.0) |
| [HIP-1520](./HIPs/hip-1520-witnessed-ml-engine-and-model-runtime.md) | 6 | Witnessed ML Engine and Five-Family Model Runtime Architecture (Zen 8, Kai, Jin, Sekai, Enso) |
| [HIP-1104](./HIPs/hip-1104-base-hosted-backend.md) | 5 | Base — The Hosted Backend |
| [HIP-0018](./HIPs/hip-0018-payment-processing-standard.md) | 5 | Payment Processing Standard |
| [HIP-0101](./HIPs/hip-0101-hanzo-lux-bridge-protocol-integration.md) | 5 | Hanzo-Lux Bridge Protocol Integration |
| [HIP-0144](./HIPs/hip-0144-where-state-lives.md) | 5 | Where State Lives |
| [HIP-1220](./HIPs/hip-1220-commerce-the-merchant-half.md) | 5 | Commerce — The Merchant Half |
| [HIP-1190](./HIPs/hip-1190-event-product-analytics.md) | 5 | Event — The Product Analytics Plane |
| [HIP-1134](./HIPs/hip-1134-kms-secret-custody.md) | 5 | KMS — Secret Custody |
| [HIP-0102](./HIPs/hip-0102-omnichain-bridge.md) | 5 | Omnichain Bridge Integration |
| [HIP-0107](./HIPs/hip-0107-streaming-replication-over-vfs.md) | 5 | Streaming Replication over VFS |
| [HIP-0201](./HIPs/hip-0201-model-risk-management.md) | 5 | Model Risk Management |
| [HIP-1173](./HIPs/hip-1173-network-the-zero-trust-overlay.md) | 5 | Network — An Org-Scoped Overlay |
| [HIP-1330](./HIPs/hip-1330-dev-the-agent-loop.md) | 5 | Dev — The Agent Loop |
| [HIP-0097](./HIPs/hip-0097-clean-node-identity-did-hanzo-name.md) | 5 | Node Identity and the did:hanzo: DID Method |
| [HIP-0096](./HIPs/hip-0096-ai-compute-contribution-rewards.md) | 5 | AI Compute Contribution Rewards |
| [HIP-1518](./HIPs/hip-1518-satori-collective-recursive-intelligence.md) | 5 | Satori Collective Recursive Intelligence — Hanzo RSI Harness, Pure-Rust Research Operators, and Cloud Research Plane |

### The capabilities

One capability, one HIP (HIP-0139). 134 of them, grouped as `capabilities.yaml` groups them.

**Identity & trust** — who you are · what you may touch · where secrets live

[HIP-0026](./HIPs/hip-0026-identity-access-management-standard.md) `iam` · [HIP-1041](./HIPs/hip-1041-authz.md) `authz` · [HIP-1046](./HIPs/hip-1046-risk.md) `risk` · [HIP-1047](./HIPs/hip-1047-security-scanning.md) `security` · [HIP-1048](./HIPs/hip-1048-team.md) `team` · [HIP-1049](./HIPs/hip-1049-validator.md) `validator` · [HIP-1103](./HIPs/hip-1103-audit-tamper-evident-trail.md) `audit` · [HIP-1115](./HIPs/hip-1115-compliance.md) `compliance` · [HIP-1134](./HIPs/hip-1134-kms-secret-custody.md) `kms` · [HIP-1161](./HIPs/hip-1161-wallet-key-custody.md) `wallet` · [HIP-1167](./HIPs/hip-1167-dataset-the-versioned-snapshot.md) `dataset` · [HIP-1200](./HIPs/hip-1200-account.md) `account` · [HIP-1202](./HIPs/hip-1202-entitlement.md) `entitlement` · [HIP-1261](./HIPs/hip-1261-label.md) `label` · [HIP-1262](./HIPs/hip-1262-reference.md) `reference`

**Intelligence** — models · agents · evaluation — the mind of the cloud

[HIP-0129](./HIPs/hip-0129-eval-the-judgment-plane.md) `eval` · [HIP-0506](./HIPs/hip-0506-hanzo-studio-agentic-creative-runtime.md) `studio` · [HIP-0516](./HIPs/hip-0516-translate.md) `translate` · [HIP-1102](./HIPs/hip-1102-ask-grounded-answer.md) `ask` · [HIP-1105](./HIPs/hip-1105-benchmark-measurement-arena.md) `benchmark` · [HIP-1114](./HIPs/hip-1114-code.md) `code` · [HIP-1124](./HIPs/hip-1124-engine-runtime-lens.md) `engine` · [HIP-1140](./HIPs/hip-1140-ml-model-serving.md) `ml` · [HIP-1142](./HIPs/hip-1142-prompt-versioned-library.md) `prompt` · [HIP-1145](./HIPs/hip-1145-research-experiment-record.md) `research` · [HIP-1146](./HIPs/hip-1146-sandbox-compute-primitive.md) `sandbox` · [HIP-1210](./HIPs/hip-1210-agents-define-run-keep.md) `agent` · [HIP-1211](./HIPs/hip-1211-ai-the-model-api.md) `ai` · [HIP-1212](./HIPs/hip-1212-exec-the-code-interpreter.md) `exec` · [HIP-1213](./HIPs/hip-1213-tools-the-tool-plane.md) `tool` · [HIP-1214](./HIPs/hip-1214-lsp-live-code-intelligence.md) `lsp` · [HIP-1322](./HIPs/hip-1322-skills-the-discovery-catalogue.md) `skills` · [HIP-1333](./HIPs/hip-1333-train-one-endpoint-for-training.md) `train` · [HIP-1339](./HIPs/hip-1339-environment-codebase-preflight-and-secrets.md) `environment`

**Data** — the stores every capability writes to and reads from

[HIP-1104](./HIPs/hip-1104-base-hosted-backend.md) `base` · [HIP-1112](./HIPs/hip-1112-catalog.md) `catalog` · [HIP-1117](./HIPs/hip-1117-crawl.md) `crawl` · [HIP-1132](./HIPs/hip-1132-index-search.md) `index` · [HIP-1147](./HIPs/hip-1147-search-hybrid-retrieval.md) `search` · [HIP-1154](./HIPs/hip-1154-sync-endpoint-reconciliation.md) `sync` · [HIP-1155](./HIPs/hip-1155-taxonomy-catalogue-shape.md) `taxonomy` · [HIP-1164](./HIPs/hip-1164-provisioning-stores-on-demand.md) `provisioning` · [HIP-1165](./HIPs/hip-1165-s3-buckets-and-objects.md) `s3` · [HIP-1198](./HIPs/hip-1198-graph-assertion-plane.md) `graph` · [HIP-1251](./HIPs/hip-1251-websearch-the-live-web.md) `websearch` · [HIP-1260](./HIPs/hip-1260-knowledge.md) `knowledge` · [HIP-1324](./HIPs/hip-1324-kv-buckets-of-versioned-values.md) `kv` · [HIP-1337](./HIPs/hip-1337-space-workspaces-drives-and-files.md) `space`

**Streams** — messaging · durable tasks · async orchestration

[HIP-0061](./HIPs/hip-0061-notification-service-standard.md) `notify` · [HIP-0523](./HIPs/hip-0523-channels-one-store-two-views-many-bridges.md) `channel` · [HIP-1060](./HIPs/hip-1060-pubsub-the-tenant-door-on-the-bus.md) `pubsub` · [HIP-1061](./HIPs/hip-1061-mq-queues-and-streams.md) `mq` · [HIP-1062](./HIPs/hip-1062-tasks-the-durable-run.md) `workflow` · [HIP-1063](./HIPs/hip-1063-auto-flows-that-run-themselves.md) `auto` · [HIP-1064](./HIPs/hip-1064-flow-the-canvas-plane.md) `flow` · [HIP-1066](./HIPs/hip-1066-transport-one-inbox.md) `transport` · [HIP-1067](./HIPs/hip-1067-destination-conversions-forwarded.md) `destination` · [HIP-1069](./HIPs/hip-1069-tel-numbers-calls-and-messages.md) `tel` · [HIP-1250](./HIPs/hip-1250-integrations-the-connection-registry.md) `provider` · [HIP-1310](./HIPs/hip-1310-webhook-outbound-delivery.md) `webhook` · [HIP-1323](./HIPs/hip-1323-kafka-the-wire-every-client-speaks.md) `kafka` · [HIP-1326](./HIPs/hip-1326-amqp-exchanges-queues-and-bindings.md) `amqp`

**Observability** — see everything — telemetry · analytics · usage

[HIP-1030](./HIPs/hip-1030-openapi-the-served-contract.md) `openapi` · [HIP-1190](./HIPs/hip-1190-event-product-analytics.md) `event` · [HIP-1240](./HIPs/hip-1240-o11y-the-observability-plane.md) `o11y` · [HIP-1241](./HIPs/hip-1241-metrics-one-store-three-signals.md) `metrics` · [HIP-1242](./HIPs/hip-1242-leaderboard-who-leads.md) `leaderboard` · [HIP-1313](./HIPs/hip-1313-usage-the-metered-record.md) `usage`

**Economy** — the economy — meter · price · bill · reward

[HIP-0018](./HIPs/hip-0018-payment-processing-standard.md) `billing` · [HIP-1000](./HIPs/hip-1000-author-royalty.md) `author` · [HIP-1004](./HIPs/hip-1004-licensing.md) `licensing` · [HIP-1100](./HIPs/hip-1100-ad-paid-campaigns.md) `ad` · [HIP-1101](./HIPs/hip-1101-allowance-free-ceiling.md) `allowance` · [HIP-1110](./HIPs/hip-1110-campaign.md) `campaign` · [HIP-1111](./HIPs/hip-1111-captable.md) `captable` · [HIP-1136](./HIPs/hip-1136-marketing-lifecycle-email.md) `marketing` · [HIP-1137](./HIPs/hip-1137-marketplace-listings.md) `marketplace` · [HIP-1143](./HIPs/hip-1143-referral-attribution.md) `referral` · [HIP-1163](./HIPs/hip-1163-x402-pay-per-request.md) `x402` · [HIP-1181](./HIPs/hip-1181-plan-tier-catalog.md) `plan` · [HIP-1203](./HIPs/hip-1203-affiliate.md) `affiliate` · [HIP-1220](./HIPs/hip-1220-commerce-the-merchant-half.md) `commerce` · [HIP-1221](./HIPs/hip-1221-treasury-the-reserve-fund.md) `treasury` · [HIP-1222](./HIPs/hip-1222-pricing-the-price-list.md) `pricing` · [HIP-1311](./HIPs/hip-1311-experiment-the-ab-plane.md) `experiment` · [HIP-1338](./HIPs/hip-1338-tax-informational-returns-and-w9-compliance.md) `tax` · [HIP-1340](./HIPs/hip-1340-principal-identity-statements-and-clearance.md) `principal`

**Fabric** — the cloud fabric — deploy · provision · route · host

[HIP-0036](./HIPs/hip-0036-ci-cd-build-system-standard.md) `ci` · [HIP-0063](./HIPs/hip-0063-feature-flags-standard.md) `flag` · [HIP-1113](./HIPs/hip-1113-cloudflare.md) `cloudflare` · [HIP-1122](./HIPs/hip-1122-deploy-gitops-plane.md) `deploy` · [HIP-1123](./HIPs/hip-1123-domain-registration.md) `domain` · [HIP-1127](./HIPs/hip-1127-gateway-edge-policy.md) `gateway` · [HIP-1133](./HIPs/hip-1133-ingress-embedded-edge.md) `ingress` · [HIP-1144](./HIPs/hip-1144-registry-artifact-control-plane.md) `registry` · [HIP-1172](./HIPs/hip-1172-visor-compute-you-rent.md) `compute` · [HIP-1173](./HIPs/hip-1173-network-the-zero-trust-overlay.md) `network` · [HIP-1201](./HIPs/hip-1201-admission.md) `admission` · [HIP-1230](./HIPs/hip-1230-platform-the-container-plane.md) `platform` · [HIP-1231](./HIPs/hip-1231-projects-the-site-store.md) `project` · [HIP-1320](./HIPs/hip-1320-admin-the-operator-console.md) `admin` · [HIP-1321](./HIPs/hip-1321-dns-zones-and-records.md) `dns` · [HIP-1325](./HIPs/hip-1325-node-your-machines-on-a-socket.md) `node`

**Applications** — the user-facing surfaces built on all of the above

[HIP-0060](./HIPs/hip-0060-serverless-functions-standard.md) `function` · [HIP-0074](./HIPs/hip-0074-software-bill-of-materials-standard.md) `sbom` · [HIP-1106](./HIPs/hip-1106-blueprint-priced-stack.md) `blueprint` · [HIP-1107](./HIPs/hip-1107-bot-runs-on-a-surface.md) `bot` · [HIP-1116](./HIPs/hip-1116-content.md) `content` · [HIP-1121](./HIPs/hip-1121-dataroom-shared-documents.md) `dataroom` · [HIP-1125](./HIPs/hip-1125-esign-signatures.md) `esign` · [HIP-1126](./HIPs/hip-1126-framework-doctype-engine.md) `framework` · [HIP-1130](./HIPs/hip-1130-guide-launch-journey.md) `guide` · [HIP-1131](./HIPs/hip-1131-help-support-desk.md) `help` · [HIP-1135](./HIPs/hip-1135-legal-documents.md) `legal` · [HIP-1141](./HIPs/hip-1141-pref-personal-settings.md) `pref` · [HIP-1150](./HIPs/hip-1150-seo-search-visibility.md) `seo` · [HIP-1151](./HIPs/hip-1151-settings-product-configuration.md) `settings` · [HIP-1152](./HIPs/hip-1152-share-public-tunnel.md) `share` · [HIP-1153](./HIPs/hip-1153-social-transport-publishing.md) `social` · [HIP-1156](./HIPs/hip-1156-template-starter-gallery.md) `template` · [HIP-1160](./HIPs/hip-1160-todo-work-item-board.md) `task` · [HIP-1162](./HIPs/hip-1162-world-the-news-feed.md) `world` · [HIP-1180](./HIPs/hip-1180-link-account-registry.md) `link` · [HIP-1232](./HIPs/hip-1232-git-repository-hosting.md) `git` · [HIP-1252](./HIPs/hip-1252-meet-the-join-decision.md) `meet` · [HIP-1312](./HIPs/hip-1312-company-the-formation-machine.md) `company` · [HIP-1331](./HIPs/hip-1331-patrol-standing-watch-over-an-estate.md) `patrol` · [HIP-1336](./HIPs/hip-1336-patent-inventorship-conception-provenance.md) `patent`

**Chain** — the networks the cloud speaks to — enumerate · call · read balances

[HIP-1189](./HIPs/hip-1189-web3-chain-access.md) `web3` · [HIP-1253](./HIPs/hip-1253-explorer-chain-data.md) `explorer`

**Not yet grouped**

[HIP-1001](./HIPs/hip-1001-ledger-double-entry-ledger.md) `finance` · [HIP-1330](./HIPs/hip-1330-dev-the-agent-loop.md) `dev` · [HIP-1332](./HIPs/hip-1332-kai-the-decision-model.md) `decisions` · [HIP-1350](./HIPs/hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) `sources`
