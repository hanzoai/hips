export type PaperStatus = 'published' | 'preprint';

export interface ResearchPaper {
  id: string;
  title: string;
  subtitle: string;
  date: string;
  status: PaperStatus;
  series?: string;
  group: string;
  url: string;
  sourceUrl?: string;
  hips: number[];
}

export interface PaperGroup {
  id: string;
  title: string;
  description: string;
}

export const PAPER_GROUPS: PaperGroup[] = [
  {
    id: 'cloud-zap',
    title: 'Cloud & ZAP Research Program',
    description:
      'Post-quantum ZAP binary transport, process-isolated credential custody, vertical composition, LLM stream serving, and integrated cloud data services.',
  },
  {
    id: 'model-families',
    title: 'Model Families — Jin, Kai, Enso & Zen',
    description:
      'Predictive latent world models, calibrated typed decision intelligence, learned per-request routing, and open-weight Zen generative architectures.',
  },
  {
    id: 'engine-kernels',
    title: 'Hanzo Engine, Kernels & Native Training',
    description:
      'Bandwidth-optimal native Rust inference, speculative decoding, cross-backend GPU kernels, schedule search, and private on-device QLoRA training.',
  },
  {
    id: 'sovereign-cloud',
    title: 'Sovereign Cloud, Multi-Tenancy & Agent Economics',
    description:
      'Per-tenant encrypted SQLite scaling, sovereign OSS cloud economics, and separated state/execution/isolation cost models for million-agent fleets.',
  },
  {
    id: 'memory-retrieval',
    title: 'Agent Memory & Retrieval',
    description:
      'Long-horizon conversational memory, structural linkage over similarity search, multi-hop diagnostics, and subject-scoped retrieval controls.',
  },
  {
    id: 'network-chain',
    title: 'Hanzo Network & Proof-of-AI Chain',
    description:
      'Useful-work Proof-of-AI consensus, AIVM settlement, Hamiltonian Market Maker compute pricing, and sovereign L1 network architecture.',
  },
];

export const RESEARCH_PAPERS: ResearchPaper[] = [
  // 1. Cloud & ZAP Research Program (6 papers)
  {
    id: 'hanzo-vertical-agentic-cloud',
    title: 'Hanzo Vertical Agentic Cloud',
    subtitle: 'Post-Quantum ZAP Transport, Credential Isolation, and Conditional Scaling Economics (v3.1)',
    date: '2026-12-19',
    status: 'published',
    series: 'Engineering Report',
    group: 'cloud-zap',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-vertical-agentic-cloud.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-vertical-agentic-cloud/hanzo-vertical-agentic-cloud.tex',
    hips: [0, 117, 120, 143, 520, 1486],
  },
  {
    id: 'vertical-composition',
    title: 'Vertical Composition for Agentic Cloud Systems',
    subtitle: 'An Empirical Study of Service Boundaries, Resource Consumption, and Execution Overhead',
    date: '2026-12-20',
    status: 'published',
    series: 'Paper I',
    group: 'cloud-zap',
    url: 'https://papers.hanzo.ai/pdfs/vertical-composition.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/vertical-composition/vertical-composition.tex',
    hips: [117, 119, 128, 130, 520],
  },
  {
    id: 'zap-binary-transport',
    title: 'ZAP: A Binary Transport for Secure, Low-Overhead RPC',
    subtitle: 'Zero-Allocation Framing over Post-Quantum mTLS 1.3 (ML-KEM-1024 + ML-DSA-65)',
    date: '2026-12-19',
    status: 'published',
    series: 'Paper II',
    group: 'cloud-zap',
    url: 'https://papers.hanzo.ai/pdfs/zap-binary-transport.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/zap-binary-transport/zap-binary-transport.tex',
    hips: [69, 114, 120, 122, 128, 1486],
  },
  {
    id: 'credential-isolation',
    title: 'Credential Isolation in Multi-Tenant AI Systems',
    subtitle: 'OS-Locked Outbound Egress Custody and Zero-Plaintext-Key Application Runtimes',
    date: '2026-12-19',
    status: 'published',
    series: 'Paper III',
    group: 'cloud-zap',
    url: 'https://papers.hanzo.ai/pdfs/credential-isolation.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/credential-isolation/credential-isolation.tex',
    hips: [27, 54, 118, 136, 143, 1134, 1339, 1341],
  },
  {
    id: 'llm-stream-serving',
    title: 'The Cost of Serving Language Model Streams',
    subtitle: 'An Empirical Study of Framing, Connection Pooling, and Multi-Hop Gateway Overhead',
    date: '2026-12-19',
    status: 'published',
    series: 'Paper IV',
    group: 'cloud-zap',
    url: 'https://papers.hanzo.ai/pdfs/llm-stream-serving.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/llm-stream-serving/llm-stream-serving.tex',
    hips: [4, 43, 1140, 1211, 1345],
  },
  {
    id: 'cloud-data-services',
    title: 'Resource Efficiency in Integrated Cloud Data Services',
    subtitle: 'Durability, Framing, and Storage Media Trade-Offs in Object Storage and Durable Event Streaming',
    date: '2026-12-20',
    status: 'published',
    series: 'Paper V',
    group: 'cloud-zap',
    url: 'https://papers.hanzo.ai/pdfs/cloud-data-services.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/cloud-data-services/cloud-data-services.tex',
    hips: [401, 405, 1060, 1061, 1165, 1486],
  },

  // 2. Model Families — Jin, Kai, Enso & Zen (10 papers)
  {
    id: 'hanzo-jin',
    title: 'Jin 2: Predictive Latent World-Model State and Bounded One-Step Dynamics',
    subtitle: 'Architecture, Regularization Ablations, and Measured Integration Across Enso, Kai, Zen, and Sekai',
    date: '2026-12-15',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-jin.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/jin/jin.tex',
    hips: [3, 7, 511],
  },
  {
    id: 'kai2',
    title: 'Kai 2: Second-Generation Typed Decision Intelligence',
    subtitle: 'Abstention Semantics, Embedded Native Runtime, IAM-Only Auth, and Jin 2 Latent Evidence Integration',
    date: '2026-12-15',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/kai2.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/kai2/kai2.tex',
    hips: [511, 1332],
  },
  {
    id: 'kai',
    title: 'Kai: Typed Decisions under Deterministic Policy',
    subtitle: 'Results of a Decision Model and the Policy That Authorizes Its Actions',
    date: '2026-10-22',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/kai.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/kai/kai.tex',
    hips: [511, 1332],
  },
  {
    id: 'kai-decision-model',
    title: 'Kai: Calibrated Discrete Decision Intelligence for Autonomous Agent Loops',
    subtitle: 'Factorized Discrete Choice, Calibrated Distributions, and Deterministic Policy Governance',
    date: '2026-10-28',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/kai-decision-model.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/kai-decision-model/kai-decision-model.tex',
    hips: [1332, 1346],
  },
  {
    id: 'enso',
    title: "Enso 2: Learned Per-Request Routing to Frontier Intelligence, and Enso Ultra's Training-Free Fan-Out Synthesis",
    subtitle: 'One /v1 Policy Over Frontier and Local Arms With Per-Request Cost Metering',
    date: '2026-12-15',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/enso.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/enso/main.tex',
    hips: [4, 510, 511],
  },
  {
    id: 'hanzo-router',
    title: 'Hanzo Router',
    subtitle: 'Memory-Aware, Local-First LLM Routing with a Learned SLO-Constrained Policy',
    date: '2026-07-07',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-router.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-router/main.tex',
    hips: [4, 510, 1350],
  },
  {
    id: 'zen7',
    title: 'Zen 7: Open-Weight 35B-A3B Mixture-of-Experts with Configurable Recurrent Depth, Ternary/NVFP4 Quantization, and Dense-Only Alignment',
    subtitle: 'MoDE Neural Memory, Qualified 1–3× Recurrent Passes, and Verified Local Serving Receipts',
    date: '2026-12-15',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/zen7.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/zen/zen7_whitepaper.tex',
    hips: [39, 511, 1476],
  },
  {
    id: 'zen6',
    title: 'Zen 6: Hybrid Attention-State-Space Architecture, Nano Edge Inference, and Cyber Specialization',
    subtitle: 'Hadamard-Rotated 1.58-Bit Ternary Checkpoints (2B/4B/9B/27B) and Deterministic Oracle-RL Cyber Defense',
    date: '2026-11-20',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/zen6.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/zen/zen6_whitepaper.tex',
    hips: [39, 511, 904],
  },
  {
    id: 'zen6-ternary-qat',
    title: 'Zen 6 Nano and Zen 6: Hadamard-Rotated 1.58-Bit Ternary Post-Training and Multi-Runtime Open Weights',
    subtitle: 'Hybrid 3:1 Gated-DeltaNet and GQA Architecture Across 2B, 4B, 9B, and 27B Open-Weight Releases',
    date: '2026-11-15',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/zen6-ternary-qat.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/zen6-ternary-qat/zen6-ternary-qat.tex',
    hips: [39, 904],
  },
  {
    id: 'zen5',
    title: 'Zen 5: Reasoning-Native Frontier MoE and Coding Specialists (zen5.8, zen5.8-coder)',
    subtitle: 'Generational Architecture Record Bridging Zen 4 to Zen 6',
    date: '2026-06-30',
    status: 'published',
    group: 'model-families',
    url: 'https://papers.hanzo.ai/pdfs/zen5.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/zen/zen5_whitepaper.tex',
    hips: [39, 300, 511],
  },

  // 3. Hanzo Engine, Kernels & Native Training (9 papers)
  {
    id: 'hanzo-adaptive-hotpath',
    title: 'Adaptive Speculative Decoding, Sub-Millisecond Tokenization, and Hot-Path Inference Systems in Hanzo Engine',
    subtitle: 'O(1) Suffix Automata, SA_SPEC Draft Bypass, GuardedDraft Cooldown, Pure-Rust BPE, SIMD Vision, and HKV1 KV Fabric',
    date: '2026-11-15',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-adaptive-hotpath.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-adaptive-hotpath/hanzo-adaptive-hotpath.tex',
    hips: [43, 1124, 1345],
  },
  {
    id: 'hanzo-native-stack-thesis',
    title: 'One Native Stack for Private, Continuously-Learning AI',
    subtitle: 'Inference at the Bandwidth Wall, On-Device QLoRA, One Engine',
    date: '2026-06-15',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-native-stack-thesis.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-native-stack-thesis.tex',
    hips: [19, 43, 1140, 1333],
  },
  {
    id: 'hanzo-rocm-inference',
    title: 'Native ROCm Inference on a Consumer RDNA3.5 APU',
    subtitle: 'Reaching Decode Parity via a Unified 1-bit-to-Full Quant Core',
    date: '2026-06-15',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-rocm-inference.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-rocm-inference.tex',
    hips: [19, 43, 1124],
  },
  {
    id: 'hanzo-cross-backend-inference',
    title: 'Edge LLM Inference Across Commodity Accelerators',
    subtitle: 'Measured AMD, NVIDIA, and Apple Performance',
    date: '2026-06-15',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-cross-backend-inference.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-cross-backend-inference.tex',
    hips: [19, 43, 1124],
  },
  {
    id: 'hanzo-native-training',
    title: 'Native Training in the Hanzo Engine',
    subtitle: 'One Engine, One Quant Format, One Backend',
    date: '2026-06-15',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-native-training.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-native-training.tex',
    hips: [43, 109, 1333],
  },
  {
    id: 'hanzo-continuous-learning-privacy',
    title: 'Continuously-Learning Private AI',
    subtitle: 'Self-Improvement and Privacy in the Hanzo Native Stack',
    date: '2026-06-15',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-continuous-learning-privacy.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-continuous-learning-privacy.tex',
    hips: [524, 1333, 1478],
  },
  {
    id: 'hanzo-platform-infra-desktop',
    title: 'Economical Serving and the hanzo.ai Platform',
    subtitle: 'A Bandwidth-Optimal Unified Train-and-Serve Runtime',
    date: '2026-06-15',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-platform-infra-desktop.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-platform-infra-desktop.tex',
    hips: [43, 117, 1350],
  },
  {
    id: 'refutation-driven-perf',
    title: 'Refutation-Driven Performance Engineering',
    subtitle: 'An Empirical Study of a Multi-Week GPU Kernel Campaign',
    date: '2026-07-18',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/refutation-driven-perf.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/refutation-driven-perf.tex',
    hips: [19, 43, 1145],
  },
  {
    id: 'evolutionary-schedule-search',
    title: 'Evolutionary Schedule Search in a One-Source Kernel DSL',
    subtitle: 'And the Continual-Improvement Loop It Anchors',
    date: '2026-07-18',
    status: 'published',
    group: 'engine-kernels',
    url: 'https://papers.hanzo.ai/pdfs/evolutionary-schedule-search.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/evolutionary-schedule-search.tex',
    hips: [19, 43, 129],
  },

  // 4. Sovereign Cloud, Multi-Tenancy & Agent Economics (3 papers)
  {
    id: 'hanzo-unified-tenant-cloud',
    title: 'The Unified Sovereign-Tenant Cloud',
    subtitle: 'Linear Shared-Nothing Scaling via Per-Tenant SQLite and In-Process Composition',
    date: '2026-07-08',
    status: 'published',
    group: 'sovereign-cloud',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-unified-tenant-cloud.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-unified-tenant-cloud.tex',
    hips: [107, 117, 118, 302, 1104],
  },
  {
    id: 'hanzo-cloud-economics',
    title: 'Cloud Economics of a Sovereign OSS Stack',
    subtitle: 'A Regulated Capital-Markets Migration Case Study',
    date: '2026-06-15',
    status: 'published',
    group: 'sovereign-cloud',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-cloud-economics.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/defense/hanzo-cloud-economics.tex',
    hips: [0, 117, 121, 520],
  },
  {
    id: 'hanzo-dormant-agents',
    title: 'What a Dormant Agent Costs',
    subtitle: 'State, Execution and Isolation Measured Separately at a Fleet of One Million',
    date: '2026-09-07',
    status: 'published',
    group: 'sovereign-cloud',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-dormant-agents.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-dormant-agents/hanzo-dormant-agents.tex',
    hips: [9, 108, 1146, 1210, 1344],
  },

  // 5. Agent Memory & Retrieval (3 papers)
  {
    id: 'hanzo-context-memory',
    title: 'Linkage, Not Similarity',
    subtitle: 'What long-term agent memory has to retrieve, and how it is measured',
    date: '2026-09-15',
    status: 'published',
    group: 'memory-retrieval',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-context-memory.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-context-memory.tex',
    hips: [522, 526, 1147, 1198, 1260, 1346],
  },
  {
    id: 'hanzo-multi-hop-retrieval',
    title: 'Hops Do Not Fix Multi-Hop Retrieval',
    subtitle: 'A Negative Result on Long-Horizon Conversational Memory, and What the Failure Actually Is',
    date: '2026-09-07',
    status: 'published',
    group: 'memory-retrieval',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-multi-hop-retrieval.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-multi-hop-retrieval/hanzo-multi-hop-retrieval.tex',
    hips: [522, 526, 1147, 1346],
  },
  {
    id: 'locomo-subject-scope',
    title: 'Retrieval Scoped by Subject',
    subtitle: 'A factorial measurement of conversational memory on LoCoMo, and the negative controls that locate the effect',
    date: '2026-09-09',
    status: 'published',
    group: 'memory-retrieval',
    url: 'https://papers.hanzo.ai/pdfs/locomo-subject-scope.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/locomo-subject-scope/main.tex',
    hips: [522, 526, 1198, 1346],
  },

  // 6. Hanzo Network & Proof-of-AI Chain (2 papers)
  {
    id: 'hanzo-ai-chain',
    title: 'Hanzo AI Chain (AIVM)',
    subtitle: 'Useful-Work Mining, the Native AI Coin, and Post-Quantum Omnichain Settlement',
    date: '2026-08-18',
    status: 'published',
    group: 'network-chain',
    url: 'https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-ai-chain/hanzo-ai-chain.tex',
    hips: [1, 24, 96, 1479, 1482],
  },
  {
    id: 'network-whitepaper',
    title: 'Hanzo Network Whitepaper',
    subtitle: 'L1 Blockchain for Decentralized AI Compute',
    date: '2024-10-20',
    status: 'published',
    group: 'network-chain',
    url: 'https://papers.hanzo.ai/network-whitepaper',
    sourceUrl: 'https://github.com/hanzoai/papers/blob/main/hanzo-network-whitepaper.tex',
    hips: [1, 8, 20, 24],
  },
];

export function getPapersForHip(hipNumber: number): ResearchPaper[] {
  return RESEARCH_PAPERS.filter((paper) => paper.hips.includes(hipNumber));
}

export function getPaperStats() {
  const published = RESEARCH_PAPERS.filter((p) => p.status === 'published').length;
  const preprints = RESEARCH_PAPERS.filter((p) => p.status === 'preprint').length;
  const hipSet = new Set<number>();
  for (const p of RESEARCH_PAPERS) {
    for (const h of p.hips) hipSet.add(h);
  }
  return {
    total: RESEARCH_PAPERS.length,
    published,
    preprints,
    linkedHips: hipSet.size,
  };
}
