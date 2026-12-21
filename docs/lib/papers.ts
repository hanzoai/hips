export type PaperStatus = 'published';

export type ResearchPillar =
  | "cloud-systems"
  | "transport-security"
  | "foundation-models"
  | "cognitive-memory"
  | "inference-runtime"
  | "consensus-protocols"
  | "economics-markets"
  | "hardware-tee"
;

export interface ResearchPaper {
  id: string;
  title: string;
  subtitle: string;
  date: string;
  status: PaperStatus;
  series?: string;
  pages?: number;
  group: ResearchPillar;
  pageUrl: string;
  pdfUrl: string;
  url: string;
  sourceUrl?: string;
  hips: number[];
}

export interface PaperGroup {
  id: ResearchPillar;
  title: string;
  description: string;
}

export const PAPER_GROUPS: PaperGroup[] = [
  {
    "id": "cloud-systems",
    "title": "Cloud & Systems",
    "description": "Vertical composition, sovereign multi-tenant architecture, and plugin-placement runtimes."
  },
  {
    "id": "transport-security",
    "title": "Transport & Security",
    "description": "Pure post-quantum ZAP RPC, capability-based credential isolation, and hardware-rooted node identity."
  },
  {
    "id": "foundation-models",
    "title": "Foundation Models",
    "description": "Zen open-weight language models, ternary quantization-aware training, and private continual learning."
  },
  {
    "id": "cognitive-memory",
    "title": "Cognitive & Memory",
    "description": "Jin world models, Kai typed decisions, Enso routing, bitemporal assertion graphs, and retrieval."
  },
  {
    "id": "inference-runtime",
    "title": "Inference & Runtime",
    "description": "Streaming gateways, Hanzo Engine hot paths, GPU kernel DSLs, object storage, and columnar analytics."
  },
  {
    "id": "consensus-protocols",
    "title": "Consensus & Protocols",
    "description": "Quasar pure post-quantum HA consensus, Proof of AI execution verification, and sovereign L1 protocols."
  },
  {
    "id": "economics-markets",
    "title": "Economics & Markets",
    "description": "Compute settlement ledgers, sovereign cloud economics, and verifiable compute market mechanisms."
  },
  {
    "id": "hardware-tee",
    "title": "Hardware & TEE",
    "description": "Confidential compute tiers, AMD SEV-SNP / Intel TDX attestation, and deterministic microVM measured boot."
  }
];

export const FEATURED_PAPER_IDS: string[] = [
  "hanzo-vm-microvm-isolation",
  "hanzo-mcp-code-mode",
  "hanzo-distributed-ai-billing",
  "vertical-composition",
  "zap-binary-transport",
  "credential-isolation",
];

export const RESEARCH_PAPERS: ResearchPaper[] = [
  {
    "id": "hanzo-vm-microvm-isolation",
    "title": "Hardware-Isolated Agent Execution with Native ZAP MicroVMs and Sub-50ms Memory Snapshots",
    "subtitle": "KVM Isolation, Native ZAP Runtime Protocol, Post-Quantum Guest Proxy, and Multi-Architecture Evaluation",
    "date": "2026-12-20",
    "status": "published",
    "series": "Flagship HIP",
    "pages": 13,
    "group": "hardware-tee",
    "pageUrl": "https://papers.hanzo.ai/hanzo-vm-microvm-isolation/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-vm-microvm-isolation.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-vm-microvm-isolation.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-vm-microvm-isolation/hanzo-vm-microvm-isolation.tex",
    "hips": [
      1146,
      1486
    ]
  },
  {
    "id": "hanzo-mcp-code-mode",
    "title": "Compact Capability Discovery for Agentic Tool Surfaces: Unified 19-Tool and 4-Tool Code Mode MCP",
    "subtitle": "Formalizing Schema Overhead, On-Demand Tool Loading, and Fail-Closed Execution Guards in the Model Context Protocol",
    "date": "2026-12-20",
    "status": "published",
    "series": "Flagship HIP",
    "pages": 10,
    "group": "cloud-systems",
    "pageUrl": "https://papers.hanzo.ai/hanzo-mcp-code-mode/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-mcp-code-mode.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-mcp-code-mode.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-mcp-code-mode/hanzo-mcp-code-mode.tex",
    "hips": [
      10,
      300,
      1477
    ]
  },
  {
    "id": "hanzo-distributed-ai-billing",
    "title": "Atomic Multi-Replica Credit Reservation and Metering for Streaming Language Model Gateways",
    "subtitle": "Linearizable Pre-Authorization, Sub-Cent Nano-USD Settlement, and Fail-Closed Replica Safety",
    "date": "2026-12-20",
    "status": "published",
    "series": "Flagship HIP",
    "pages": 10,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/hanzo-distributed-ai-billing/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-distributed-ai-billing.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-distributed-ai-billing.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-distributed-ai-billing/hanzo-distributed-ai-billing.tex",
    "hips": [
      18,
      25,
      121
    ]
  },
  {
    "id": "vertical-composition",
    "title": "Vertical Composition for Agentic Cloud Systems",
    "subtitle": "An Empirical Study of Service Boundaries, Resource Consumption, and Execution Overhead",
    "date": "2026-12-20",
    "status": "published",
    "series": "Vertical Composition",
    "pages": 22,
    "group": "cloud-systems",
    "pageUrl": "https://papers.hanzo.ai/vertical-composition/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/vertical-composition.pdf",
    "url": "https://papers.hanzo.ai/pdfs/vertical-composition.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/vertical-composition/vertical-composition.tex",
    "hips": [
      106,
      117,
      119,
      120,
      128,
      130,
      520,
      1146
    ]
  },
  {
    "id": "hanzo-vertical-agentic-cloud",
    "title": "Hanzo Vertical Agentic Cloud",
    "subtitle": "Post-Quantum ZAP Transport, Credential Isolation, and Conditional Scaling Economics",
    "date": "2026-12-19",
    "status": "published",
    "series": "Vertical Composition",
    "pages": 29,
    "group": "cloud-systems",
    "pageUrl": "https://papers.hanzo.ai/hanzo-vertical-agentic-cloud/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-vertical-agentic-cloud.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-vertical-agentic-cloud.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-vertical-agentic-cloud/hanzo-vertical-agentic-cloud.tex",
    "hips": [
      0,
      106,
      117,
      120,
      143,
      520,
      1486
    ]
  },
  {
    "id": "zap-binary-transport",
    "title": "ZAP: A Binary Transport for Secure, Low-Overhead RPC",
    "subtitle": "Zero-Copy Binary Framing, Coalesced Multiplexing, and Pure Post-Quantum mTLS 1.3",
    "date": "2026-12-20",
    "status": "published",
    "series": "Vertical Composition",
    "pages": 18,
    "group": "transport-security",
    "pageUrl": "https://papers.hanzo.ai/zap-binary-transport/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/zap-binary-transport.pdf",
    "url": "https://papers.hanzo.ai/pdfs/zap-binary-transport.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/zap-binary-transport/zap-binary-transport.tex",
    "hips": [
      5,
      69,
      114,
      120,
      122,
      128,
      1341,
      1486
    ]
  },
  {
    "id": "credential-isolation",
    "title": "Credential Isolation in Multi-Tenant AI Systems",
    "subtitle": "Separating Authorized Capability Execution from Credential Custody",
    "date": "2026-12-20",
    "status": "published",
    "series": "Vertical Composition",
    "pages": 19,
    "group": "transport-security",
    "pageUrl": "https://papers.hanzo.ai/credential-isolation/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/credential-isolation.pdf",
    "url": "https://papers.hanzo.ai/pdfs/credential-isolation.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/credential-isolation/credential-isolation.tex",
    "hips": [
      5,
      26,
      27,
      54,
      118,
      136,
      143,
      1134,
      1339,
      1341,
      1486
    ]
  },
  {
    "id": "llm-stream-serving",
    "title": "The Cost of Serving Language Model Streams",
    "subtitle": "An Empirical Study of Framing, Connection Pooling, and Multi-Hop Gateway Overhead",
    "date": "2026-12-20",
    "status": "published",
    "series": "Vertical Composition",
    "pages": 18,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/llm-stream-serving/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/llm-stream-serving.pdf",
    "url": "https://papers.hanzo.ai/pdfs/llm-stream-serving.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/llm-stream-serving/llm-stream-serving.tex",
    "hips": [
      4,
      43,
      120,
      1140,
      1211,
      1345
    ]
  },
  {
    "id": "cloud-data-services",
    "title": "Resource Efficiency in Integrated Cloud Data Services",
    "subtitle": "Durability, Framing, and Storage Media Trade-Offs in Object Storage and Durable Event Streaming",
    "date": "2026-12-20",
    "status": "published",
    "series": "Vertical Composition",
    "pages": 14,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/cloud-data-services/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/cloud-data-services.pdf",
    "url": "https://papers.hanzo.ai/pdfs/cloud-data-services.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/cloud-data-services/cloud-data-services.tex",
    "hips": [
      120,
      401,
      405,
      1060,
      1061,
      1165,
      1482,
      1486
    ]
  },
  {
    "id": "quasar-unified-ha",
    "title": "Unified Native Quasar HA Consensus vs. Raft and ZooKeeper Adaptors",
    "subtitle": "Post-Quantum Finality, Pipelined ZAP, and Empirical Convergence",
    "date": "2026-12-18",
    "status": "published",
    "series": "Quasar Consensus",
    "pages": 11,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/quasar-unified-ha/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/quasar-unified-ha.pdf",
    "url": "https://papers.hanzo.ai/pdfs/quasar-unified-ha.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/quasar-unified-ha/quasar-unified-ha.tex",
    "hips": [
      120,
      1482
    ]
  },
  {
    "id": "hanzo-sovereign-quasar-cloud",
    "title": "Sovereign Quasar Cloud",
    "subtitle": "One Post-Quantum Consensus Substrate, Native MicroVMs, and Tri-Network Co-Validation",
    "date": "2026-12-17",
    "status": "published",
    "series": "Quasar Consensus",
    "pages": 15,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/hanzo-sovereign-quasar-cloud/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-sovereign-quasar-cloud.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-sovereign-quasar-cloud.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-sovereign-quasar-cloud.tex",
    "hips": [
      120,
      405,
      1146,
      1350,
      1482
    ]
  },
  {
    "id": "hanzo-consensus-plugin-platform",
    "title": "Consensus Orders Decisions, Not Bytes",
    "subtitle": "A Plugin-Placement Runtime for a Planet-Scale Multi-Tenant Cloud (HIP-0125)",
    "date": "2026-09-24",
    "status": "published",
    "series": "Quasar Consensus",
    "pages": 8,
    "group": "cloud-systems",
    "pageUrl": "https://papers.hanzo.ai/hanzo-consensus-plugin-platform/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-consensus-plugin-platform.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-consensus-plugin-platform.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-consensus-plugin-platform/main.tex",
    "hips": [
      106,
      107,
      125
    ]
  },
  {
    "id": "hip-compute-settlement",
    "title": "Compute Settlement",
    "subtitle": "Credits In, Attested Work Out, on a Hanzo Sovereign L1 (HIP-0096)",
    "date": "2026-10-30",
    "status": "published",
    "series": "Proof of AI & Settlement",
    "pages": 18,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/hip-compute-settlement/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hip-compute-settlement.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hip-compute-settlement.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hip-compute-settlement/hip-compute-settlement.tex",
    "hips": [
      24,
      95,
      96,
      1313,
      1325
    ]
  },
  {
    "id": "hip-node-identity-wallet",
    "title": "Node Identity: The Wallet as the Node",
    "subtitle": "Hardware-Rooted Node Identity, Custody Ladder, and Sovereign L1 Settlement (HIP-0097)",
    "date": "2026-09-05",
    "status": "published",
    "series": "Attested Compute & Identity",
    "pages": 29,
    "group": "transport-security",
    "pageUrl": "https://papers.hanzo.ai/hip-node-identity-wallet/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hip-node-identity-wallet.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hip-node-identity-wallet.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hip-node-identity-wallet/hip-node-identity-wallet.tex",
    "hips": [
      24,
      26,
      27,
      97,
      134,
      1325
    ]
  },
  {
    "id": "hip-confidential-tier",
    "title": "The Confidential Tier",
    "subtitle": "Evidence, Verification, and Settlement for Inference on Hardware Hanzo Does Not Own (HIP-1475)",
    "date": "2026-09-05",
    "status": "published",
    "series": "Attested Compute & Identity",
    "pages": 18,
    "group": "hardware-tee",
    "pageUrl": "https://papers.hanzo.ai/hip-confidential-tier/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hip-confidential-tier.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hip-confidential-tier.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hip-confidential-tier/hip-confidential-tier.tex",
    "hips": [
      27,
      95,
      96,
      1325,
      1475
    ]
  },
  {
    "id": "hip-measured-boot",
    "title": "Measured Boot: What a Machine Is, Stated as a Number",
    "subtitle": "Extend-Only SHA-384 Measurement Registers and Hardware Attestation Binding for MicroVMs",
    "date": "2026-09-06",
    "status": "published",
    "series": "Attested Compute & Identity",
    "pages": 10,
    "group": "hardware-tee",
    "pageUrl": "https://papers.hanzo.ai/hip-measured-boot/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hip-measured-boot.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hip-measured-boot.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hip-measured-boot/hip-measured-boot.tex",
    "hips": [
      5,
      27
    ]
  },
  {
    "id": "attestation",
    "title": "Attested Inference on Operator Hardware",
    "subtitle": "What Confidential Computing Establishes for a Third-Party AI Operator, What the Settlement Commitment Adds, and What Remains Unsolved",
    "date": "2026-09-05",
    "status": "published",
    "series": "Attested Compute & Identity",
    "pages": 19,
    "group": "hardware-tee",
    "pageUrl": "https://papers.hanzo.ai/attestation/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/attestation.pdf",
    "url": "https://papers.hanzo.ai/pdfs/attestation.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/attestation/attestation.tex",
    "hips": [
      95,
      96,
      1325,
      1475
    ]
  },
  {
    "id": "hanzo-temporal-assertion-graph",
    "title": "A Temporal Assertion Graph",
    "subtitle": "Valid-Time and Transaction-Time Reads, Schema as Assertions, and Erasure in an Append-Only Store",
    "date": "2026-09-22",
    "status": "published",
    "series": "Agent Memory",
    "pages": 23,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-temporal-assertion-graph/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-temporal-assertion-graph.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-temporal-assertion-graph.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-temporal-assertion-graph/hanzo-temporal-assertion-graph.tex",
    "hips": [
      1198,
      1261
    ]
  },
  {
    "id": "hanzo-sparse-basis-routing",
    "title": "Sparse-Basis Inverted Indexes and Part-Level Routing for Retrieval over Column Stores",
    "subtitle": "A Design, Its Prior Art, and a Protocol for Measuring How Retrieval Cost Grows with Corpus Size",
    "date": "2026-09-22",
    "status": "published",
    "series": "Agent Memory",
    "pages": 19,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-sparse-basis-routing/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-sparse-basis-routing.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-sparse-basis-routing.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-sparse-basis-routing/hanzo-sparse-basis-routing.tex",
    "hips": [
      526
    ]
  },
  {
    "id": "hanzo-datastore",
    "title": "Datastore: Profile-Guided, Post-Link, and Transport Optimization of a Columnar Analytics Engine",
    "subtitle": "ThinLTO, AArch64 BOLT Lowering, and ZAP Promise Pipelining for Multi-Tenant Analytical Storage",
    "date": "2026-06-20",
    "status": "published",
    "series": "Data Plane",
    "pages": 15,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-datastore/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-datastore.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-datastore.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-datastore/hanzo-datastore.tex",
    "hips": [
      120,
      1405
    ]
  },
  {
    "id": "hanzo-proof-of-ai",
    "title": "Proof of AI",
    "subtitle": "Native Execution Proofs and the Hamiltonian Market Maker for Verified Compute",
    "date": "2026-06-24",
    "status": "published",
    "series": "Proof of AI & Settlement",
    "pages": 22,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/hanzo-proof-of-ai/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-proof-of-ai.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-proof-of-ai.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-proof-of-ai/hanzo-proof-of-ai.tex",
    "hips": [
      8,
      96
    ]
  },
  {
    "id": "hanzo-jin",
    "title": "Jin 2: Predictive Latent World-Model State and Bounded One-Step Dynamics",
    "subtitle": "Architecture, Regularization Ablations, and Measured Integration Across Enso, Kai, Zen, and Sekai",
    "date": "2026-12-15",
    "status": "published",
    "series": "Cognitive Stack",
    "pages": 12,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-jin/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-jin.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-jin.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/jin/jin.tex",
    "hips": [
      3,
      7,
      511,
      1334
    ]
  },
  {
    "id": "kai2",
    "title": "Kai 2: Second-Generation Typed Decision Intelligence",
    "subtitle": "Abstention Semantics, Embedded Native Runtime, IAM-Only Auth, and Jin 2 Latent Evidence Integration",
    "date": "2026-12-15",
    "status": "published",
    "series": "Kai Decision Intelligence",
    "pages": 6,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/kai2/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/kai2.pdf",
    "url": "https://papers.hanzo.ai/pdfs/kai2.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/kai2/kai2.tex",
    "hips": [
      511,
      1332
    ]
  },
  {
    "id": "kai",
    "title": "Kai: Typed Decisions under Deterministic Policy",
    "subtitle": "Results of a Decision Model and the Policy That Authorizes Its Actions",
    "date": "2026-10-22",
    "status": "published",
    "series": "Kai Decision Intelligence",
    "pages": 10,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/kai/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/kai.pdf",
    "url": "https://papers.hanzo.ai/pdfs/kai.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/kai/kai.tex",
    "hips": [
      511,
      1332
    ]
  },
  {
    "id": "enso",
    "title": "Enso 2: Learned Per-Request Routing to Frontier Intelligence, and Enso Ultra's Training-Free Fan-Out Synthesis",
    "subtitle": "One /v1 Policy Over Frontier and Local Arms With Per-Request Cost Metering (Enso 1 → Enso 2 → Enso 3 Research Target)",
    "date": "2026-12-15",
    "status": "published",
    "series": "Cognitive Stack",
    "pages": 13,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/enso/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/enso.pdf",
    "url": "https://papers.hanzo.ai/pdfs/enso.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/enso/main.tex",
    "hips": [
      4,
      510,
      511
    ]
  },
  {
    "id": "zen7",
    "title": "Zen 7 (35B-A3B) and learning during use",
    "subtitle": "Fast weights, sparse attention and runtime recurrence",
    "date": "2026-12-20",
    "status": "published",
    "series": "Zen Family",
    "pages": 10,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/zen7/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/zen7.pdf",
    "url": "https://papers.hanzo.ai/pdfs/zen7.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/zen/zen7_whitepaper.tex",
    "hips": [
      39,
      300,
      511,
      1476
    ]
  },
  {
    "id": "zen6",
    "title": "Zen 6: Hybrid Attention-State-Space Architecture, Nano Edge Inference, and Cyber Specialization",
    "subtitle": "Hadamard-Rotated 1.58-Bit Ternary Checkpoints (2B/4B/9B/27B) and Deterministic Oracle-RL Cyber Defense",
    "date": "2026-11-20",
    "status": "published",
    "series": "Zen Family",
    "pages": 5,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/zen6/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/zen6.pdf",
    "url": "https://papers.hanzo.ai/pdfs/zen6.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/zen/zen6_whitepaper.tex",
    "hips": [
      39,
      511,
      904
    ]
  },
  {
    "id": "zen5",
    "title": "Zen 5: Reasoning-Native Frontier MoE and Coding Specialists (zen5.8, zen5.8-coder)",
    "subtitle": "Generational Architecture Record Bridging Zen 4 to Zen 6",
    "date": "2026-06-30",
    "status": "published",
    "series": "Zen Family",
    "pages": 4,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/zen5/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/zen5.pdf",
    "url": "https://papers.hanzo.ai/pdfs/zen5.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/zen/zen5_whitepaper.tex",
    "hips": [
      39,
      300,
      511
    ]
  },
  {
    "id": "hanzo-adaptive-hotpath",
    "title": "Adaptive Speculative Decoding, Sub-Millisecond Tokenization, and Hot-Path Inference Systems in Hanzo Engine",
    "subtitle": "O(1) Suffix Automata, SA_SPEC Draft Bypass, GuardedDraft Cooldown, Pure-Rust BPE, SIMD Vision, and HKV1 KV Fabric",
    "date": "2026-11-15",
    "status": "published",
    "series": "Hanzo Engine",
    "pages": 9,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-adaptive-hotpath/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-adaptive-hotpath.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-adaptive-hotpath.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-adaptive-hotpath/hanzo-adaptive-hotpath.tex",
    "hips": [
      43,
      1124,
      1345
    ]
  },
  {
    "id": "zen6-ternary-qat",
    "title": "Zen 6 Nano and Zen 6: Hadamard-Rotated 1.58-Bit Ternary Post-Training and Multi-Runtime Open Weights",
    "subtitle": "Hybrid 3:1 Gated-DeltaNet and GQA Architecture Across 2B, 4B, 9B, and 27B Open-Weight Releases",
    "date": "2026-11-15",
    "status": "published",
    "series": "Zen Family",
    "pages": 5,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/zen6-ternary-qat/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/zen6-ternary-qat.pdf",
    "url": "https://papers.hanzo.ai/pdfs/zen6-ternary-qat.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/zen6-ternary-qat/zen6-ternary-qat.tex",
    "hips": [
      39,
      904
    ]
  },
  {
    "id": "kai-decision-model",
    "title": "Kai: Calibrated Discrete Decision Intelligence for Autonomous Agent Loops",
    "subtitle": "Factorized Discrete Choice, Calibrated Distributions, and Deterministic Policy Governance",
    "date": "2026-10-28",
    "status": "published",
    "series": "Kai Decision Intelligence",
    "pages": 5,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/kai-decision-model/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/kai-decision-model.pdf",
    "url": "https://papers.hanzo.ai/pdfs/kai-decision-model.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/kai-decision-model/kai-decision-model.tex",
    "hips": [
      1332,
      1346
    ]
  },
  {
    "id": "hanzo-context-memory",
    "title": "Linkage, Not Similarity",
    "subtitle": "What long-term agent memory has to retrieve, and how it is measured",
    "date": "2026-09-15",
    "status": "published",
    "series": "Agent Memory",
    "pages": 14,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-context-memory/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-context-memory.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-context-memory.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-context-memory.tex",
    "hips": [
      522,
      526,
      1147,
      1198,
      1260,
      1346,
      1488
    ]
  },
  {
    "id": "hanzo-ai-chain",
    "title": "Hanzo AI Chain (AIVM)",
    "subtitle": "Useful-Work Mining, the Native AI Coin, and Post-Quantum Omnichain Settlement",
    "date": "2026-08-18",
    "status": "published",
    "series": "Proof of AI & Settlement",
    "pages": 19,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/hanzo-ai-chain/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-ai-chain/hanzo-ai-chain.tex",
    "hips": [
      1,
      24,
      96,
      1479,
      1482
    ]
  },
  {
    "id": "hanzo-cloud-economics",
    "title": "Cloud Economics of a Sovereign OSS Stack",
    "subtitle": "A Regulated Capital-Markets Migration Case Study",
    "date": "2026-06-15",
    "status": "published",
    "pages": 5,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/hanzo-cloud-economics/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-cloud-economics.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-cloud-economics.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/defense/hanzo-cloud-economics.tex",
    "hips": [
      0,
      1,
      117,
      121,
      520
    ]
  },
  {
    "id": "hanzo-native-stack-thesis",
    "title": "One Native Stack for Private, Continuously-Learning AI",
    "subtitle": "Inference at the Bandwidth Wall, On-Device QLoRA, One Engine",
    "date": "2026-06-15",
    "status": "published",
    "series": "Native Stack",
    "pages": 9,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-native-stack-thesis/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-native-stack-thesis.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-native-stack-thesis.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-native-stack-thesis.tex",
    "hips": [
      19,
      43,
      1140,
      1333
    ]
  },
  {
    "id": "hanzo-rocm-inference",
    "title": "Native ROCm Inference on a Consumer RDNA3.5 APU",
    "subtitle": "Reaching llama.cpp Decode Parity via a Unified 1-bit-to-Full Quant Core",
    "date": "2026-06-15",
    "status": "published",
    "series": "Hanzo Engine",
    "pages": 10,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-rocm-inference/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-rocm-inference.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-rocm-inference.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-rocm-inference.tex",
    "hips": [
      19,
      43,
      1124
    ]
  },
  {
    "id": "hanzo-cross-backend-inference",
    "title": "Edge LLM Inference Across Commodity Accelerators",
    "subtitle": "Measured AMD, NVIDIA, and Apple Performance",
    "date": "2026-06-15",
    "status": "published",
    "series": "Hanzo Engine",
    "pages": 6,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-cross-backend-inference/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-cross-backend-inference.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-cross-backend-inference.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-cross-backend-inference.tex",
    "hips": [
      19,
      43,
      1124
    ]
  },
  {
    "id": "hanzo-native-training",
    "title": "Native Training in the Hanzo Engine",
    "subtitle": "One Engine, One Quant Format, One Backend",
    "date": "2026-06-15",
    "status": "published",
    "series": "Native Stack",
    "pages": 10,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/hanzo-native-training/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-native-training.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-native-training.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-native-training.tex",
    "hips": [
      19,
      43,
      109,
      1333
    ]
  },
  {
    "id": "hanzo-continuous-learning-privacy",
    "title": "Continuously-Learning Private AI",
    "subtitle": "Self-Improvement and Privacy in the Hanzo Native Stack",
    "date": "2026-06-15",
    "status": "published",
    "series": "Native Stack",
    "pages": 10,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/hanzo-continuous-learning-privacy/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-continuous-learning-privacy.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-continuous-learning-privacy.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-continuous-learning-privacy.tex",
    "hips": [
      6,
      524,
      1333,
      1478
    ]
  },
  {
    "id": "hanzo-platform-infra-desktop",
    "title": "Economical Serving and the hanzo.ai Platform",
    "subtitle": "A Bandwidth-Optimal Unified Train-and-Serve Runtime",
    "date": "2026-06-15",
    "status": "published",
    "pages": 9,
    "group": "cloud-systems",
    "pageUrl": "https://papers.hanzo.ai/hanzo-platform-infra-desktop/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-platform-infra-desktop.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-platform-infra-desktop.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-platform-infra-desktop.tex",
    "hips": [
      14,
      43,
      117,
      1350
    ]
  },
  {
    "id": "hanzo-unified-tenant-cloud",
    "title": "The Unified Sovereign-Tenant Cloud",
    "subtitle": "Linear Shared-Nothing Scaling via Per-Tenant SQLite and In-Process Composition",
    "date": "2026-07-08",
    "status": "published",
    "pages": 12,
    "group": "cloud-systems",
    "pageUrl": "https://papers.hanzo.ai/hanzo-unified-tenant-cloud/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-unified-tenant-cloud.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-unified-tenant-cloud.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-unified-tenant-cloud.tex",
    "hips": [
      1,
      5,
      106,
      107,
      117,
      118,
      302,
      1104
    ]
  },
  {
    "id": "refutation-driven-perf",
    "title": "Refutation-Driven Performance Engineering",
    "subtitle": "An Empirical Study of a Multi-Week GPU Kernel Campaign",
    "date": "2026-07-18",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 10,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/refutation-driven-perf/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/refutation-driven-perf.pdf",
    "url": "https://papers.hanzo.ai/pdfs/refutation-driven-perf.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/refutation-driven-perf.tex",
    "hips": [
      19,
      43,
      1145
    ]
  },
  {
    "id": "evolutionary-schedule-search",
    "title": "Evolutionary Schedule Search in a One-Source Kernel DSL",
    "subtitle": "And the Continual-Improvement Loop It Anchors",
    "date": "2026-07-18",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 10,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/evolutionary-schedule-search/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/evolutionary-schedule-search.pdf",
    "url": "https://papers.hanzo.ai/pdfs/evolutionary-schedule-search.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/evolutionary-schedule-search.tex",
    "hips": [
      19,
      43,
      129
    ]
  },
  {
    "id": "hanzo-router",
    "title": "Hanzo Router",
    "subtitle": "Memory-Aware, Local-First LLM Routing with a Learned SLO-Constrained Policy",
    "date": "2026-07-07",
    "status": "published",
    "series": "Cognitive Stack",
    "pages": 7,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-router/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-router.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-router.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-router/main.tex",
    "hips": [
      4,
      510,
      1350
    ]
  },
  {
    "id": "hanzo-dormant-agents",
    "title": "What a Dormant Agent Costs",
    "subtitle": "State, Execution and Isolation Measured Separately at a Fleet of One Million",
    "date": "2026-09-07",
    "status": "published",
    "pages": 10,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-dormant-agents/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-dormant-agents.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-dormant-agents.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-dormant-agents/hanzo-dormant-agents.tex",
    "hips": [
      9,
      108,
      1146,
      1210,
      1344
    ]
  },
  {
    "id": "hanzo-multi-hop-retrieval",
    "title": "Hops Do Not Fix Multi-Hop Retrieval",
    "subtitle": "A Negative Result on Long-Horizon Conversational Memory, and What the Failure Actually Is",
    "date": "2026-09-07",
    "status": "published",
    "series": "Agent Memory",
    "pages": 8,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-multi-hop-retrieval/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-multi-hop-retrieval.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-multi-hop-retrieval.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-multi-hop-retrieval/hanzo-multi-hop-retrieval.tex",
    "hips": [
      522,
      526,
      1147,
      1346
    ]
  },
  {
    "id": "locomo-subject-scope",
    "title": "Retrieval Scoped by Subject",
    "subtitle": "A factorial measurement of conversational memory on LoCoMo, and the negative controls that locate the effect",
    "date": "2026-09-09",
    "status": "published",
    "series": "Agent Memory",
    "pages": 16,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/locomo-subject-scope/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/locomo-subject-scope.pdf",
    "url": "https://papers.hanzo.ai/pdfs/locomo-subject-scope.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/locomo-subject-scope/main.tex",
    "hips": [
      522,
      526,
      1198,
      1346
    ]
  },
  {
    "id": "network-whitepaper",
    "title": "Hanzo Network Whitepaper",
    "subtitle": "L1 Blockchain for Decentralized AI Compute",
    "date": "2024-10-20",
    "status": "published",
    "series": "Proof of AI & Settlement",
    "pages": 13,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/network-whitepaper/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-network-whitepaper.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-network-whitepaper.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-network-whitepaper.tex",
    "hips": [
      1,
      8,
      20,
      24,
      96,
      1472,
      1479
    ]
  },
  {
    "id": "hanzo-hmm",
    "title": "Hamiltonian Market Maker (HMM)",
    "subtitle": "Physics-Inspired Automated Market Making for AI Compute",
    "date": "2025-09-15",
    "status": "published",
    "series": "Compute Markets",
    "pages": 15,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/hanzo-hmm/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-hmm.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-hmm.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-hmm/hanzo-hmm.tex",
    "hips": [
      1,
      8
    ]
  },
  {
    "id": "mechanism",
    "title": "The Hamiltonian Market Maker",
    "subtitle": "Regime-Aware Pricing for Perishable Heterogeneous Compute",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 5,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/mechanism/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/mechanism.pdf",
    "url": "https://papers.hanzo.ai/pdfs/mechanism.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/mechanism/mechanism.tex",
    "hips": [
      8,
      1480
    ]
  },
  {
    "id": "clearing",
    "title": "Clearing Heterogeneous Compute",
    "subtitle": "Multi-Attribute Matching and Allocation for Non-Fungible Accelerator Capacity",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 6,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/clearing/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/clearing.pdf",
    "url": "https://papers.hanzo.ai/pdfs/clearing.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/clearing/clearing.tex",
    "hips": [
      8,
      121
    ]
  },
  {
    "id": "residency",
    "title": "Compute With Memory",
    "subtitle": "Adapter Residency as a Price Term in Multi-Tenant Inference Markets",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 7,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/residency/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/residency.pdf",
    "url": "https://papers.hanzo.ai/pdfs/residency.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/residency/residency.tex",
    "hips": [
      8,
      121
    ]
  },
  {
    "id": "surplus",
    "title": "Where the Surplus Comes From",
    "subtitle": "Decomposing Allocative and Utilization Gains in Heterogeneous Compute Markets",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 6,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/surplus/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/surplus.pdf",
    "url": "https://papers.hanzo.ai/pdfs/surplus.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/surplus/surplus.tex",
    "hips": [
      8,
      96
    ]
  },
  {
    "id": "soundness",
    "title": "The Price of Certainty",
    "subtitle": "Verification Tiers and Their Cost in Decentralized Compute Markets",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 6,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/soundness/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/soundness.pdf",
    "url": "https://papers.hanzo.ai/pdfs/soundness.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/soundness/soundness.tex",
    "hips": [
      96,
      1472,
      1475
    ]
  },
  {
    "id": "equality",
    "title": "Byte Equality",
    "subtitle": "Deterministic Work as a Market Primitive",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 5,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/equality/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/equality.pdf",
    "url": "https://papers.hanzo.ai/pdfs/equality.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/equality/equality.tex",
    "hips": [
      96,
      1472
    ]
  },
  {
    "id": "search",
    "title": "Las Vegas Workloads",
    "subtitle": "Verifiable Search in a Compute Market",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 5,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/search/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/search.pdf",
    "url": "https://papers.hanzo.ai/pdfs/search.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/search/search.tex",
    "hips": [
      96,
      1472
    ]
  },
  {
    "id": "retrofit",
    "title": "Hybrid Post-Quantum Retrofit",
    "subtitle": "Upgrading a Live Protocol Without a Fork",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 5,
    "group": "transport-security",
    "pageUrl": "https://papers.hanzo.ai/retrofit/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/retrofit.pdf",
    "url": "https://papers.hanzo.ai/pdfs/retrofit.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/retrofit/retrofit.tex",
    "hips": [
      5,
      84,
      97
    ]
  },
  {
    "id": "coinage",
    "title": "Coinage",
    "subtitle": "Minting for Verified Compute, and What Adopting the Protocol Gives You",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 5,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/coinage/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/coinage.pdf",
    "url": "https://papers.hanzo.ai/pdfs/coinage.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/coinage/coinage.tex",
    "hips": [
      1,
      96,
      1479
    ]
  },
  {
    "id": "custody",
    "title": "Threshold Settlement",
    "subtitle": "Escrow and Payout Without a Single Key",
    "date": "2026-07-01",
    "status": "published",
    "series": "Compute Markets",
    "pages": 4,
    "group": "transport-security",
    "pageUrl": "https://papers.hanzo.ai/custody/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/custody.pdf",
    "url": "https://papers.hanzo.ai/pdfs/custody.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/custody/custody.tex",
    "hips": [
      84,
      96
    ]
  },
  {
    "id": "settlement",
    "title": "Settlement",
    "subtitle": "The Compute Ledger of the Hanzo Sovereign L1 on Lux",
    "date": "2026-07-01",
    "status": "published",
    "series": "Proof of AI & Settlement",
    "pages": 16,
    "group": "economics-markets",
    "pageUrl": "https://papers.hanzo.ai/settlement/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/settlement.pdf",
    "url": "https://papers.hanzo.ai/pdfs/settlement.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/settlement/settlement.tex",
    "hips": [
      1,
      24,
      96,
      121
    ]
  },
  {
    "id": "hanzo-kernel-dsl",
    "title": "One Source, Every Backend",
    "subtitle": "The hanzo-kernel DSL Thesis and Guided Tour",
    "date": "2026-07-15",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 5,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-kernel-dsl/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-kernel-dsl.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-kernel-dsl.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-kernel-dsl.tex",
    "hips": [
      19,
      43
    ]
  },
  {
    "id": "hanzo-kernel-optimization",
    "title": "When Does a Kernel Win Surface?",
    "subtitle": "A Cross-Backend Catalog of Proven Levers, Measured Dead-Ends, and a Bottleneck Taxonomy",
    "date": "2026-06-25",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 12,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-kernel-optimization/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-kernel-optimization.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-kernel-optimization.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-kernel-optimization.tex",
    "hips": [
      19,
      43
    ]
  },
  {
    "id": "hanzo-fusion-is-composition",
    "title": "Fusion Is Composition",
    "subtitle": "Kernel Fusion as the Functor Law",
    "date": "2026-07-15",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 6,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-fusion-is-composition/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-fusion-is-composition.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-fusion-is-composition.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-fusion-is-composition.tex",
    "hips": [
      19
    ]
  },
  {
    "id": "hanzo-comptime-autotune",
    "title": "The Schedule Is a Value",
    "subtitle": "Comptime-Specialized Autotuning Without Forks",
    "date": "2026-07-15",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 5,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-comptime-autotune/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-comptime-autotune.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-comptime-autotune.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-comptime-autotune.tex",
    "hips": [
      19
    ]
  },
  {
    "id": "hanzo-bitexact-oracle",
    "title": "One Oracle, Every Backend",
    "subtitle": "The CPU Bit-Exactness Law and How It Is Enforced",
    "date": "2026-07-15",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 5,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-bitexact-oracle/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-bitexact-oracle.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-bitexact-oracle.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-bitexact-oracle.tex",
    "hips": [
      19
    ]
  },
  {
    "id": "hanzo-intrinsic-islands",
    "title": "Intrinsic Islands",
    "subtitle": "An Oracle-Anchored Escape Hatch for a Portable Kernel",
    "date": "2026-07-15",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 5,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-intrinsic-islands/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-intrinsic-islands.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-intrinsic-islands.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-intrinsic-islands.tex",
    "hips": [
      19
    ]
  },
  {
    "id": "hanzo-collapse-methodology",
    "title": "Verify, Then Delete",
    "subtitle": "A Method for Collapsing a Kernel Cartesian Product",
    "date": "2026-07-15",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 5,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-collapse-methodology/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-collapse-methodology.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-collapse-methodology.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-collapse-methodology.tex",
    "hips": [
      19
    ]
  },
  {
    "id": "hanzo-int8-mmq-negative-result",
    "title": "When the Product Won't Collapse",
    "subtitle": "A Negative Result on int8 Tensor-Core MMQ",
    "date": "2026-07-15",
    "status": "published",
    "series": "One Source, Every Backend",
    "pages": 4,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-int8-mmq-negative-result/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-int8-mmq-negative-result.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-int8-mmq-negative-result.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-int8-mmq-negative-result.tex",
    "hips": [
      19
    ]
  },
  {
    "id": "hanzo-inference-stack",
    "title": "Hanzo ML and Hanzo Engine",
    "subtitle": "A Unified Multi-Backend, Multi-Modal Inference Stack",
    "date": "2026-07-10",
    "status": "published",
    "series": "Hanzo Engine",
    "pages": 13,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-inference-stack/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-inference-stack.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-inference-stack.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-inference-stack.tex",
    "hips": [
      19,
      43
    ]
  },
  {
    "id": "hanzo-engine",
    "title": "hanzo-engine: A Portable Single-Binary LLM Inference Engine",
    "subtitle": "Measured Against llama.cpp Across Four GPU Backends",
    "date": "2026-07-12",
    "status": "published",
    "series": "Hanzo Engine",
    "pages": 9,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-engine/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-engine.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-engine.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-engine/main.tex",
    "hips": [
      19,
      43
    ]
  },
  {
    "id": "hanzo-heterogeneous-distributed-inference",
    "title": "One Cluster, Every Vendor",
    "subtitle": "Cross-Vendor Tensor-Parallel LLM Inference over Commodity Ethernet",
    "date": "2026-07-16",
    "status": "published",
    "series": "Hanzo Engine",
    "pages": 10,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-heterogeneous-distributed-inference/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-heterogeneous-distributed-inference.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-heterogeneous-distributed-inference.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-heterogeneous-distributed-inference.tex",
    "hips": [
      19,
      43
    ]
  },
  {
    "id": "hanzo-distributed-decode-latency",
    "title": "The Latency Physics of Geo-Distributed Autoregressive Decode",
    "subtitle": "Analytical Bounds, Regimes, and Speculative Amortization",
    "date": "2026-07-16",
    "status": "published",
    "series": "Hanzo Engine",
    "pages": 10,
    "group": "inference-runtime",
    "pageUrl": "https://papers.hanzo.ai/hanzo-distributed-decode-latency/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-distributed-decode-latency.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-distributed-decode-latency.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-distributed-decode-latency.tex",
    "hips": [
      43
    ]
  },
  {
    "id": "hanzo-longform-media",
    "title": "The Film Is Not a Context Window",
    "subtitle": "Feature-Length Generation as Hierarchical Assembly on a Native Inference Stack",
    "date": "2026-07-16",
    "status": "published",
    "series": "Native Stack",
    "pages": 15,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/hanzo-longform-media/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-longform-media.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-longform-media.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-longform-media.tex",
    "hips": [
      1408
    ]
  },
  {
    "id": "hanzo-generative-games",
    "title": "The Frame Is the Token",
    "subtitle": "Generative Videogames on a Native Inference Stack",
    "date": "2026-07-16",
    "status": "published",
    "series": "Native Stack",
    "pages": 13,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/hanzo-generative-games/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-generative-games.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-generative-games.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-generative-games.tex",
    "hips": [
      1468
    ]
  },
  {
    "id": "zen8-neural-moe",
    "title": "Zen 8: Neural Mixture of Experts",
    "subtitle": "Infinite Context, Continuous Learning, and Recursive Intelligence",
    "date": "2026-12-20",
    "status": "published",
    "series": "Zen Family",
    "pages": 12,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/zen8-neural-moe/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/zen8-neural-moe.pdf",
    "url": "https://papers.hanzo.ai/pdfs/zen8-neural-moe.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/zen8-neural-moe/zen8-neural-moe_whitepaper.tex",
    "hips": [
      39,
      511,
      1491
    ]
  },
  {
    "id": "hanzo-self-improving-agents",
    "title": "Telemetry-Driven Self-Improvement",
    "subtitle": "Structured Learning Loops for Autonomous Coding Agents",
    "date": "2026-02-15",
    "status": "published",
    "series": "Autonomous Agents",
    "pages": 25,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-self-improving-agents/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-self-improving-agents.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-self-improving-agents.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-self-improving-agents/hanzo-self-improving-agents.tex",
    "hips": []
  },
  {
    "id": "hanzo-federated-agents",
    "title": "Federated Agent Intelligence",
    "subtitle": "Decentralized Experience Sharing via BitDelta-Compressed Semantic Optimization",
    "date": "2026-02-15",
    "status": "published",
    "series": "Autonomous Agents",
    "pages": 24,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-federated-agents/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-federated-agents.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-federated-agents.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-federated-agents/hanzo-federated-agents.tex",
    "hips": [
      1478
    ]
  },
  {
    "id": "hanzo-harness-hacking",
    "title": "Agents That Hack Their Own Harness",
    "subtitle": "Safe Self-Modification in Autonomous AI Systems",
    "date": "2026-02-15",
    "status": "published",
    "series": "Autonomous Agents",
    "pages": 22,
    "group": "cloud-systems",
    "pageUrl": "https://papers.hanzo.ai/hanzo-harness-hacking/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-harness-hacking.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-harness-hacking.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-harness-hacking/hanzo-harness-hacking.tex",
    "hips": []
  },
  {
    "id": "hanzo-agent-grpo",
    "title": "Training-Free Continuous Learning for Tool-Using Agents",
    "subtitle": "Group-Relative Policy Optimization over Semantic Experience Memory",
    "date": "2026-02-15",
    "status": "published",
    "series": "Autonomous Agents",
    "pages": 23,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-agent-grpo/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-agent-grpo.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-agent-grpo.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-agent-grpo/hanzo-agent-grpo.tex",
    "hips": []
  },
  {
    "id": "hanzo-unified-harness",
    "title": "The Unified Agent Harness",
    "subtitle": "A Vertically Integrated Architecture for Autonomous AI Agents",
    "date": "2026-02-15",
    "status": "published",
    "series": "Autonomous Agents",
    "pages": 23,
    "group": "cloud-systems",
    "pageUrl": "https://papers.hanzo.ai/hanzo-unified-harness/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-unified-harness.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-unified-harness.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-unified-harness/hanzo-unified-harness.tex",
    "hips": []
  },
  {
    "id": "hanzo-aso",
    "title": "Active Semantic Optimization",
    "subtitle": "Training-Free Adaptation via Bayesian Product-of-Experts Decoding",
    "date": "2025-09-15",
    "status": "published",
    "series": "Semantic Optimization",
    "pages": 19,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-aso/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-aso.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-aso.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-aso/hanzo-aso.tex",
    "hips": []
  },
  {
    "id": "hanzo-dso",
    "title": "Decentralized Semantic Optimization",
    "subtitle": "Byzantine-Robust Prior Aggregation for Collective Model Adaptation",
    "date": "2023-12-15",
    "status": "published",
    "series": "Semantic Optimization",
    "pages": 20,
    "group": "consensus-protocols",
    "pageUrl": "https://papers.hanzo.ai/hanzo-dso/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-dso.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-dso.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-dso/hanzo-dso.tex",
    "hips": []
  },
  {
    "id": "code-trajectory",
    "title": "The Trajectory of Code",
    "subtitle": "Survival-Weighted Learning from Version-Control History for Agentic Software Models",
    "date": "2026-10-15",
    "status": "published",
    "series": "Autonomous Agents",
    "pages": 6,
    "group": "foundation-models",
    "pageUrl": "https://papers.hanzo.ai/code-trajectory/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/code-trajectory.pdf",
    "url": "https://papers.hanzo.ai/pdfs/code-trajectory.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/code-trajectory/code-trajectory.tex",
    "hips": []
  },
  {
    "id": "hanzo-mean-field-alignment",
    "title": "Critical Alignment of Agentic Fleets",
    "subtitle": "Mean-Field Games and Ferromagnetic Order",
    "date": "2026-11-10",
    "status": "published",
    "series": "Continually Improving Fleets",
    "pages": 9,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-mean-field-alignment/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-mean-field-alignment.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-mean-field-alignment.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-mean-field-alignment.tex",
    "hips": []
  },
  {
    "id": "hanzo-evolutionary-orchestration",
    "title": "Evolutionary Orchestration of Agentic Fleets",
    "subtitle": "Population Search, Recombination, and the Explore-Exploit Anneal",
    "date": "2026-11-12",
    "status": "published",
    "series": "Continually Improving Fleets",
    "pages": 8,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-evolutionary-orchestration/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-evolutionary-orchestration.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-evolutionary-orchestration.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-evolutionary-orchestration.tex",
    "hips": []
  },
  {
    "id": "hanzo-adversarial-mean-field-feedback",
    "title": "The Reward Is a Flock",
    "subtitle": "A Two-Population Mean-Field Adversarial Game for Fleet Training",
    "date": "2026-11-14",
    "status": "published",
    "series": "Continually Improving Fleets",
    "pages": 8,
    "group": "cognitive-memory",
    "pageUrl": "https://papers.hanzo.ai/hanzo-adversarial-mean-field-feedback/",
    "pdfUrl": "https://papers.hanzo.ai/pdfs/hanzo-adversarial-mean-field-feedback.pdf",
    "url": "https://papers.hanzo.ai/pdfs/hanzo-adversarial-mean-field-feedback.pdf",
    "sourceUrl": "https://github.com/hanzoai/papers/blob/main/hanzo-adversarial-mean-field-feedback.tex",
    "hips": []
  }
];

export function getPapersForHip(hipNumber: number): ResearchPaper[] {
  return RESEARCH_PAPERS.filter((paper) => paper.hips.includes(hipNumber));
}

export function getFeaturedPapers(): ResearchPaper[] {
  const byId = new Map(RESEARCH_PAPERS.map((p) => [p.id, p]));
  return FEATURED_PAPER_IDS.map((id) => byId.get(id)).filter((p): p is ResearchPaper => Boolean(p));
}

export function getPaperStats() {
  const published = RESEARCH_PAPERS.filter((p) => p.status === 'published').length;
  const hipSet = new Set<number>();
  for (const p of RESEARCH_PAPERS) {
    for (const h of p.hips) hipSet.add(h);
  }
  return {
    total: RESEARCH_PAPERS.length,
    published,
    pillars: PAPER_GROUPS.length,
    linkedHips: hipSet.size,
  };
}
