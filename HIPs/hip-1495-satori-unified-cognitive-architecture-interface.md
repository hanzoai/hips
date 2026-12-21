---
hip: 1495
title: "Satori — Unified Cognitive Architecture Interface and Ten-Pillar Stack Orchestration"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-21
requires: HIP-0003, HIP-0007, HIP-0039, HIP-0043, HIP-0129, HIP-0369, HIP-0510, HIP-0511, HIP-1332, HIP-1478, HIP-1486, HIP-1488, HIP-1489, HIP-1491, HIP-1492, HIP-1493, HIP-1494
---

# HIP-1495: Satori — Unified Cognitive Architecture Interface and Ten-Pillar Stack Orchestration

## Abstract

This proposal specifies the **Satori Unified Cognitive Architecture Interface**: the canonical architectural contract composing all ten pillars of the Hanzo cognitive stack — **Zen 7/8**, **Jin**, **Enso**, **Kai**, **Sekai**, **Nio**, **HMEM/`.mem`**, **Mugen**, **Zoo**, and **Satori** — over the native runtime substrate (`Hanzo ML` in `hanzoai/ml`, `Hanzo Engine` in `hanzoai/engine`, `hanzoai/gen`, `hanzoai/mugen`, `hanzoai/zoo`, and `hanzod` + **Quasar** consensus).

Where [HIP-0511](./hip-0511-model-families.md) establishes the five model families by job and [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md) specifies the Satori-1 recursive latent model architecture, HIP-1495 defines the end-to-end **cognitive control loop**, cross-pillar data contracts, authority boundaries, and the falsifiable **M0–M5 qualification ladder**. Crucially, HIP-1495 normatively separates **shipped & verified production primitives** from **active research & qualification hypotheses**: no surface implementing or citing this standard MAY claim AGI, claim that Jin M0 passed, or represent unverified M0–M5 research milestones as production benchmarks.

## Motivation

Individually specifying a generative model, a router, a decision model, a world model, a policy guard, a memory provenance chain, and an evolution loop leaves an integration gap: how does a single agentic turn travel cleanly across all ten pillars without circular authority, silent state corruption, or conflated claims?

Without a unified interface contract:
1. Callers cannot tell where prediction (`Jin`) ends, where routing (`Enso`) and discrete decisions (`Kai`) take over, where deterministic enforcement (`Nio`) overrides learned outputs, and where verified consolidation (`HMEM`/`.mem` and `Mugen`) writes durable state.
2. External reviewers and developers cannot easily distinguish shipped engineering primitives (such as `Hanzo Engine` Unlimited QSA, Pure-PQ `ML-DSA-65` `.mem` provenance, Kai `/v1/decisions`, Enso routing, Nio guards, and Zen 7 open weights) from active research programs (such as Zen 8 40L 35B Stage-3 TTT-E2E qualification, Jin 2 M0f code-native hidden states, and Satori M0–M5 milestones).

HIP-1495 provides one authoritative map of the ten-pillar cognitive stack, its wire and authority invariants, and its falsifiable verification ladder.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 The Ten-Pillar Cognitive Stack

Every conforming Satori orchestration runtime composes ten distinct pillars, each bound to a single responsibility and canonical HIP:

| # | Pillar | Role in the Cognitive Stack | Canonical HIP(s) | Authority Boundary |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Zen 7 / Zen 8** | Open-weight generative backbone (`Zen 7` Sparse Hybrid MoE 35B-A3B shipped; `Zen 8` Neural MoE adaptive architecture in Research Preview Alpha) | [HIP-0039](./hip-0039-zen-model-architecture.md), [HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md), [HIP-1491](./hip-1491-zen8-neural-moe.md) | Generates tokens & latent proposals; never self-authorizes execution |
| **2** | **Jin** | Predictive latent state and action-conditioned one-step dynamics (`Jin 2`) | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) | Supplies uncalibrated evidence (`execution_verified: false`); never issues verdicts |
| **3** | **Enso** | Learned per-request routing (`model=auto`, `enso-*`) and training-free fan-out synthesis | [HIP-0510](./hip-0510-enso-learned-router.md) | Selects execution route under Nio tenant/budget rules |
| **4** | **Kai** | Native discrete decision intelligence (`POST /v1/decisions`: `choice`, `score`, `noul`, `defer`) with zero prose generation | [HIP-1332](./hip-1332-kai-the-decision-model.md) | Emits calibrated probabilities; may tighten, never weaken Nio |
| **5** | **Sekai** | Local-factor active inference, persistent beliefs, counterfactual rollouts, and EFE policy inference (`hanzo.sekai.plan.v1`) | [HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md) | Simulation-only plans; zero execution privilege |
| **6** | **Nio** | Deterministic fail-closed policy guard (`ALLOW < ASK < DENY`) and Immutable Safety Boundary | [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) | Constitutional authority; absorbing `DENY` over all models and loops |
| **7** | **HMEM / `.mem`** | Four-tier/six-tier hierarchical memory, Pure-PQ `ML-DSA-65` audit chains, signed recall receipts, anti-poisoning `.mem` DAG, verbatim quote gate, `.hmem` banks, and MIF 1.0 interop | [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) | Consent-gated persistence; verbatim-span firewall rejects ungrounded compilation |
| **8** | **Mugen** | Bounded multi-timescale evolution, external stage-gate verification (`gen gate`), and deterministic rollback | [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md) | Unprivileged proposer; external `gen gate` + Nio control promotion |
| **9** | **Zoo** | Open research network (Zoo Labs Foundation 501(c)(3), `hanzoai/zoo`, ZIPs governance, fair-mined open training, MIF 1.0 `zoo.network` memory banks) | [HIP-1478](./hip-1478-federated-leaderless-model-evolution.md), [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) | Open community governance & portable research artifacts |
| **10** | **Satori** | Unified cognitive loop and recursive latent architecture (`Satori-1`) composing Pillars 1–9 over `Hanzo Engine` + `hanzod` + Quasar | [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), **HIP-1495** | Orchestrates bounded cognitive cycles under Nio and M0–M5 gates |

### §2 Canonical Cognitive Execution Loop

One Satori cognitive turn executes strictly in the following data-and-authority order:

```text
1. Observe & Recall
   Environment / User Input
     +-> HMEM / .mem recall -> Signed Recall Receipt (ML-DSA-65) -> O11y span verification
     +-> Jin 2 one-step latent prediction (uncalibrated evidence, execution_verified: false)
     +-> Sekai local belief update & simulation-only rollout (hanzo.sekai.plan.v1)
2. Route & Decide
   Enso routes bounded decisions -> Kai (POST /v1/decisions) -> calibrated typed probabilities
   Nio joins deterministic rules with Kai advisory: v_eff = v_det ⊔ v_kai (ALLOW < ASK < DENY)
   If v_eff == DENY -> fail closed + emit PolicyReceipt (zero tool/generation execution)
3. Generate & Act
   Enso dispatches generative work -> Zen 7 / Zen 8 on Hanzo Engine (Unlimited QSA + MVCC scope)
   Executable tools run via hanzoai/gen inside isolated microVMs under Nio clearance
4. Verify & Consolidate
   Verifier outputs (tests, compilers, Science Ledger) -> Verbatim-Span Quote Gate
   If consent enabled & verbatim verified -> signed .mem commit / compiled skill
   Offline multi-timescale candidates -> Mugen -> isolated sandbox -> external `gen gate` -> Nio sign-off
```

Every transition across stages MUST propagate tenant scope from the validated IAM principal ([HIP-0519](./hip-0519-one-identity-boundary.md)) and MUST NOT cross tenant boundaries in KV caches, decode graphs, fast weights, or memory indices.

### §3 Native Infrastructure Substrate

Satori executes natively on Hanzo's unified infrastructure stack:

- **Tensor & Active-Inference Core**: **Hanzo ML** (`hanzoai/ml`) across CUDA, Metal, ROCm, Vulkan, and CPU.
- **Inference & Memory Engine**: **Hanzo Engine** (`hanzoai/engine`) providing Unlimited QSA (`--qsa-unlimited-window`, `--qsa-prefill-chunk`), `--zen8-overlay`, MVCC `LatentState` and `FastWeightState`, and `hanzo-worlds`.
- **Agent & Gate Harness**: **`hanzoai/gen`** (public, standalone Rust agent/eval/memory harness: `gen solve`, `gen gate`, `gen memory` — zero proprietary RSI internals embedded).
- **Evolution & RSI Composition (`mugen = gen + rsi`)**: **`hanzoai/mugen`** provides the public educational overview and conceptual stage-gate contracts; Hanzo AI's private Mugen runtime composes open `hanzoai/gen` with the private RSI engine (evolutionary genetics, multi-island QD, joint genome co-evolution, sealed-holdout evaluation), releasing qualified weights and artifacts cleanly as they pass external gates.
- **Cluster Coordination, Edge, Telemetry & Supervision**: **`hanzod`** with native **Quasar** consensus (zero Raft, zero ZooKeeper), supervising `hanzo-engine` as a hot-swappable bare-metal child process ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)), embedded unprivileged Rust `hanzo-o11y` over Pure-PQ ZAP ([HIP-1499](./hip-1499-unprivileged-native-rust-hanzo-o11y-over-pure-pq-zap.md)), unconditional Pure-PQ `hanzoai/dmz` (`zt://`, [HIP-1496](./hip-1496-pure-pq-dmz-and-composable-tunnel-algebra.md)) + cloud-agnostic `hanzoai/edge` ([HIP-1497](./hip-1497-composable-sovereign-edge-integrator.md)), and native Pure-PQ `SCRAM-SHA-256-PLUS` channel binding ([HIP-1500](./hip-1500-native-pure-pq-scram-sha-256-plus-channel-binding.md)).

### §4 Shipped & Verified Capabilities vs. Active Research Roadmap

Implementations, whitepapers, and public communications MUST preserve the following conformance boundary verbatim:

#### §4.1 Shipped and Verified Capabilities

| Capability | Canonical Repo / PR | Verified Receipt |
| :--- | :--- | :--- |
| **Unlimited QSA & `--zen8-overlay`** | `hanzoai/engine`, `hanzoai/gen#82` | `24.97 GiB` flat active memory from `8K -> 131K` tokens; MVCC `LatentState` & `FastWeightState` (`hanzoai/engine#389`) |
| **4-Tier `.mem` DAG + Verbatim Firewall + MIF 1.0 (Rust)** | `hanzoai/gen#82` | `827 ops/s`; 719 unit + 37 integration tests PASS; 24/24 MNEMOS 8.0.3 schema-valid MIF 1.0 round-trip |
| **Pure-PQ `ML-DSA-65` Memory Provenance + Quote Gate (Cloud)** | `hanzoai/cloud#459` | `1,664.1 verify/s` (`ML-DSA-65` recall receipts), `2.02M ops/s` verbatim quote gate (`100%` adversarial rejection across `2,107,267` trials), `2,036.5 ops/s` MIF 1.0 round-trip |
| **Zen 7 Open Weights (35B-A3B)** | `huggingface.co/zenlm` (14 Apache-2.0 repos) | `89.5%` on 1,214-Q parity suite, `0/803` Propaganda_Eval bleed, multi-arch CUDA/ROCm/Metal serving |
| **Enso Learned Routing & Synthesis** | `hanzoai/cloud`, `hanzoai/engine` | Live `model=auto` & `enso-*` SKUs on `api.hanzo.ai` |
| **Kai Typed Decision Plane** | `hanzoai/cloud` (`POST /v1/decisions`) | Live `kai` / `kai-2` calibrated discrete decisions with zero prose tokens |
| **Jin 2 Candidate Ranker (CPU Rust)** | `hanzoai/jin` | 38,496-param native Rust ranker (`70.0%` Top-1 / `90.0%` Top-2 on 20 unseen transitions; lifts Zen 7 `85% -> 95%`) |
| **Sekai Categorical Core & Host Boundary** | `hanzoai/ml`, `hanzoai/engine` | `hanzo-active-inference` (`categorical-core-v1`) and `hanzo-worlds` (`native-host-v1`) + `hanzo.sekai.plan.v1` schema |
| **Nio Deterministic Policy Guard** | `hanzoai/cloud`, `hanzoai/gen` | `nio/harm@1`, Immutable Safety Boundary `403` middleware, policy-mutation firewall |
| **Mugen External Gate (`gen gate`) & Public Contracts** | `hanzoai/gen`, `hanzoai/mugen` | Shipped Rust verification gate and multi-language rollback contracts |

#### §4.2 Active Research & Qualification Hypotheses (M0 -> M5 Roadmap)

The following items are **active research hypotheses** and MUST NOT be presented as shipped or verified gains:

| Milestone | Scope | Status |
| :--- | :--- | :--- |
| **M0** | Matched-compute baseline parity & non-regression (Zen 8 40L 35B Stage-3 TTT-E2E qualification; Jin 2 M0f code-native hidden states) | **In Progress — NOT PASSED YET** |
| **M0b** | Verified adaptive & post-eviction retention gain ($T \gg W_{\text{qsa}}$) with retention and exact recall reported separately | **In Progress — NOT PASSED YET** |
| **M1** | Cross-session verified skill transfer after cold restart via quote-gated `.mem` + `.hmem` | **Active Research** |
| **M2** | Closed-loop Jin 2 + Sekai latent planning under Nio bounds on real multi-step engineering tasks | **Active Research** |
| **M3** | Selective learned HMEM write/retrieve/forget controller eliminating always-on Grid regression | **Active Research** |
| **M4** | Multi-generation bounded Mugen evolution verified via external `gen gate` + paired McNemar (`p < 0.01`) | **Active Research** |
| **M5** | Federated community-participatory evolution and portable `.hmem` marketplace settlement on Zoo / Hanzo L1 | **Planned Research** |

**Explicit Epistemic Constraints**:
- Implementations and publications conforming to HIP-1495 **MUST NOT claim AGI**.
- Implementations and publications **MUST NOT claim Jin M0 passed** until signed, independently replicated M0 receipts are recorded and audited in the Science Ledger.
- Sealed holdout datasets and private proprietary research weights/implementations MUST remain strictly confidential and excluded from public specifications and training shards.

## Rationale

Unifying all ten pillars under one explicit interface specification eliminates fragmentation between model families, memory provenance, deterministic policy, and evolutionary governance. Encoding the exact Shipped vs. Active Research matrix directly in a Standards Track HIP ensures that product catalogs, SDKs, whitepapers, and benchmarks share one falsifiable source of truth.

## Security Considerations

- **Defense-in-depth authority isolation**: No single pillar holds end-to-end authority. Jin predicts without deciding; Kai decides without overriding Nio; Sekai simulates without executing; Zen generates without mutating policy; HMEM persists only under consent and verbatim quote verification; Mugen proposes without self-promoting.
- **Post-quantum end-to-end provenance**: Memory commits, recall receipts, policy receipts, and cluster workload attestations standardize on FIPS 204 `ML-DSA-65` over `hanzod` + Quasar.
- **Privacy & contamination hygiene**: No private network topology, internal hostnames, credentials, or sealed holdout items may cross the research-to-public boundary.

## Backwards Compatibility

- HIP-1495 introduces no breaking wire changes to existing `/v1/chat/completions`, `/v1/responses`, `/v1/decisions`, `/v1/learning/*`, or `/v1/memory/*` endpoints. Each pillar remains independently deployable and testable.

## References

- [HIP-0003: Jin — Predictive Latent State and Bounded One-Step Dynamics](./hip-0003-jin-multimodal-ai-architecture.md)
- [HIP-0007: Active Inference — Local Beliefs, World Models and Planning](./hip-0007-active-inference-integration-for-hamiltonian-llms.md)
- [HIP-0039: Zen — The Open-Weight Generative Family](./hip-0039-zen-model-architecture.md)
- [HIP-0043: LLM Inference Engine Standard](./hip-0043-llm-inference-engine-standard.md)
- [HIP-0129: Eval — The Judgment Plane](./hip-0129-eval-the-judgment-plane.md)
- [HIP-0369: Satori-1: Recursive Latent Architecture (SATORI)](./hip-0369-satori1-recursive-latent-architecture.md)
- [HIP-0510: Enso — The Router Family](./hip-0510-enso-learned-router.md)
- [HIP-0511: Model Families](./hip-0511-model-families.md)
- [HIP-1332: Kai — The Decision Model](./hip-1332-kai-the-decision-model.md)
- [HIP-1478: Federated Leaderless Model Evolution](./hip-1478-federated-leaderless-model-evolution.md)
- [HIP-1486: Post-Quantum Infrastructure, Quasar HA, ZapDB, and Workload Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- [HIP-1488: Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)
- [HIP-1489: Programmable Memory Banks (.hmem) and Decentralized Marketplace](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md)
- [HIP-1491: Zen 8: Neural Mixture of Experts (Neural MoE) Architecture](./hip-1491-zen8-neural-moe.md)
- [HIP-1492: Nio — Deterministic Fail-Closed Policy Guard](./hip-1492-nio-deterministic-policy-guard.md)
- [HIP-1493: HMEM and .mem — Pure-PQ ML-DSA-65 Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)
- [HIP-1494: Mugen — Bounded Multi-Timescale Evolution](./hip-1494-mugen-bounded-multi-timescale-evolution.md)
- [HIP-1496: Unconditional Pure-PQ DMZ and Composable Tunnel Algebra (hanzoai/dmz)](./hip-1496-pure-pq-dmz-and-composable-tunnel-algebra.md)
- [HIP-1497: Composable Sovereign Edge Integrator (hanzoai/edge)](./hip-1497-composable-sovereign-edge-integrator.md)
- [HIP-1498: Zero-Raft Native hanzod Quasar HA and Hot-Swappable Bare-Metal hanzo-engine Supervision](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)
- [HIP-1499: Unprivileged Native Rust hanzo-o11y Telemetry over Pure-PQ ZAP](./hip-1499-unprivileged-native-rust-hanzo-o11y-over-pure-pq-zap.md)
- [HIP-1500: Native Pure-PQ SCRAM-SHA-256-PLUS Channel Binding for ML-DSA Certificates](./hip-1500-native-pure-pq-scram-sha-256-plus-channel-binding.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
