---
hip: 1661
title: "Sekai (世界) — Predictive and Generative World Models with Historical Latent Memory"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2027-01-02
requires: HIP-0003, HIP-0311, HIP-0511, HIP-1332, HIP-1488, HIP-1489, HIP-1491, HIP-1492, HIP-1493, HIP-1520, HIP-1521, HIP-1657
---

# HIP-1661: Sekai (世界) — Predictive and Generative World Models with Historical Latent Memory

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1661` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Factory Research Lane & Repository:** `sekai-koku` · `hanzoai/sekai` (`git@git.hanzo.zt:hanzoai/sekai.git`, dual `Apache-2.0 OR MIT`)
> - **Runtime & Memory Dependencies:** `hanzo-sekai-world` ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §5) · **Koku** shared global KV ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) · **HMEM** signed NVMe-`mmap` banks ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) · **Jin** dynamics ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md))
> - **Unified Zen 8 Stack:** **Sho** perceives (under **Jin**, [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md)) · **Enso** routes ([HIP-0510](./hip-0510-enso-learned-router.md)) · **HMEM** remembers ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) · **Jin** reasons ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) · **Hannya** specializes in scientific & mathematical intelligence ([HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md)) · **Kai** decides ([HIP-1332](./hip-1332-kai-the-decision-model.md)) · **Koan** accelerates generation ([HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md)) · **Satori** learns ([HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)) · **Koku** provides shared global KV & memory infrastructure ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) · **Sekai** models the world (`HIP-1661`) · **Zen** unifies them ([HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md))

## Abstract

This specification defines **Sekai** (世界, *world*), Hanzo's **predictive and generative world-model family with persistent historical latent memory** ([HIP-0511](./hip-0511-model-families.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §5), operating over **Koku** shared global KV ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) and cryptographically signed **HMEM** NVMe-`mmap` memory banks ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)).

Sekai enables counterfactual multi-step environment rollout, spatial-temporal persistence, and simulation-only planning (`hanzo.sekai.plan.v1`) across physical, software/UI, and multi-agent environments without exhausting accelerator HBM:

1. **Dual Predictive + Generative World Architecture (§1):** Unifying latent action-conditioned dynamics grounded by **Jin** ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) with conformal geometric world representations ($Cl(4,1)$ CSG/SDF primitives, `ZIP-0904`) and optional generative observation rendering for visual/interactive rollouts.
2. **Historical Latent Memory Over Koku + HMEM (§2):** Keeping active rollout horizons in **Koku** 10x-reduced shared global KV pages (`KvCache::Shared`) while paging long-horizon world history, object permanence records, and exact off-shell state rollback witnesses (`ZIP-0905`) into zero-VRAM `ML-DSA-65`-signed **HMEM** / `PLEWIT01` NVMe banks.
3. **Counterfactual Branching, Rollback & Multi-Agent Epistemic Societies (§3):** Supporting copy-on-write branching of world timelines (`hanzo.sekai.branch.v1`) for lookahead planning and multi-agent simulation (`ZIP-0908`) with deterministic conflict detection (`HmemPushoutGuard`, `OBS-05`).
4. **Simulation-Only Authority Boundary (§4):** Strictly isolating Sekai as a simulator and planner whose rollouts emit typed counterfactual evidence to **Kai** ([HIP-1332](./hip-1332-kai-the-decision-model.md)) and **Enso** ([HIP-0510](./hip-0510-enso-learned-router.md)) and NEVER actuate real-world side effects directly.

### Epistemic Discipline and Operational Status (HIP-0311 / HIP-0511)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-0511](./hip-0511-model-families.md), Sekai separates shipped schema/runtime foundations from open empirical world-model obligations:

| Component / Obligation | Anchor | Status | Exact Scope and Caveats |
| :--- | :--- | :--- | :--- |
| **Planner Schema & Engine Contract** | `hanzo.sekai.plan.v1` ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) · `hanzo-sekai-world` ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §5) | **Draft / Staged** | Pure-Rust conformal geometry, witness rollback, and planner wire contracts specified across `HIP-0003`, `HIP-1520`, and this HIP. |
| **Koku + HMEM Historical Memory Substrate** | [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) · `hanzoai/engine@f83803427a` (`PLEWIT01`, `HmemPushoutGuard`) | **Partial / Staged** | `PLEWIT01` NVMe-`mmap` bank verification and `HmemPushoutGuard` landed in M1; Sekai rollout-horizon paging over `KvCache::Shared` is staged. |
| **Trained Predictive & Generative World Checkpoints** | `hanzoai/sekai` + [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) | **OPEN (not claimed)** | Long-horizon physical/UI rollout fidelity, object permanence beyond 10K steps, and counterfactual planning gains remain open falsifiable obligations pending signed Science Ledger receipts. |

## Motivation

Planning in complex interactive worlds (software repositories, browser/OS environments, physical spaces, and multi-agent markets) fails when models cannot remember past state transitions or test candidate actions before executing them:

1. **Short-Horizon World Drift:** Pure pixel-space or short-window video generators forget occluded objects and violate physical or UI invariants within seconds because historical world state is evicted from fixed context windows.
2. **HBM Explosion Under Tree Search:** Evaluating $M$ counterfactual action branches across long environment histories multiplies KV cache memory by $M$ unless all branches share one immutable historical donor KV prefix via **Koku** ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)).
3. **Unwitnessed State Hallucination:** Purely latent rollouts accumulate numerical drift without knowing when a simulated state has become physically or logically inconsistent. Coupling $Cl(4,1)$ geometric invariants (`ZIP-0904`) with off-shell state witnesses (`ZIP-0905`) enables deterministic rollback and explicit inconsistency detection.
4. **Separation of Simulation from Execution:** Allowing a world model to directly trigger external actions conflates imagination with reality. Enforcing a hard simulation-only boundary ensures **Kai** ([HIP-1332](./hip-1332-kai-the-decision-model.md)) and **Nio** ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)) arbitrate every real-world commitment.

```text
Live Observations (Sho -> Jin latent z_t) + Candidate Action Sequence a_{t..t+H}
                                    |
                                    v
  +------------------------------------------------------------------------+
  | Sekai (世界) — Predictive & Generative World Model (`hanzoai/sekai`)   |
  |                                                                        |
  |  [Predictive Latent Core]     <--->  [Conformal Cl(4,1) World State]   |
  |   z_{t+1} = F(z_t, a_t, M_t)          Exact geometry + state witnesses |
  |             |                                        |                 |
  |             v                                        v                 |
  |  [Generative Observation Head]        [Copy-on-Write Branch Manager]   |
  |   Optional frame / UI rendering        M counterfactual timelines      |
  +----------------------------+-------------------------------------------+
                               |
          +--------------------+--------------------+
          v                                         v
  [Koku Shared Global KV (HIP-1657)]     [HMEM / PLEWIT01 Signed NVMe Bank]
  Active rollout prefix (10x HBM cut)    Long-horizon object permanence &
  Shared read-only across M branches     witnessed state snapshots (0 VRAM)
                               |
                               v (simulation-only `hanzo.sekai.plan.v1`)
                  [Kai Decision Gate] + [Nio Policy Guard]
```

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

### 1. Dual Predictive and Generative World Model Architecture

Conforming `hanzo-sekai-world` implementations MUST separate latent world-state evolution from optional observation rendering:

1. **Predictive Latent Core:** Advances structured world state $s_t = (z_t, g_t, w_t)$ given candidate action $a_t$ and retrieved historical context $M_t$, where $z_t$ is the **Jin**-compatible coordinate-bound latent state ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)), $g_t$ is optional exact conformal $Cl(4,1)$ geometric state (`ZIP-0904`, e.g., rigid-body transforms, bounding volumes, or UI layout rectangles), and $w_t$ is the off-shell state witness (`ZIP-0905`).
2. **Optional Generative Observation Head:** Decodes $(z_t, g_t, w_t)$ into visual frames, rendered UI previews, or structured state diffs strictly on demand for human inspection or visual verification — planning loops MUST be able to execute entirely in latent + geometric space without paying pixel-rendering cost at every step.
3. **Explicit Epistemic Tagging:** Every simulated state and rendered observation emitted by Sekai MUST carry `epistemic_class: "simulated_rollout"` and `grounding_horizon_steps`, strictly distinct from empirical observations ingested via **Sho**/**Jin** ([HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md)).

### 2. Historical Latent Memory Over Koku and HMEM

Sekai MUST manage world history across two coordinated tiers with zero unbounded HBM growth:

1. **Active Horizon on Koku (`KvCache::Shared`):** Recent world-state token sequences and counterfactual branch prefixes reside in **Koku** shared donor KV pages ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)). Evaluating $M$ candidate action rollouts from checkpoint $t$ MUST share a single read-only Koku donor prefix for $[0, t]$ and allocate only branch-divergent tail pages for $[t+1, t+H]$.
2. **Long-Horizon Historical Latent Memory on Signed HMEM (`PLEWIT01`):** Evicted scene regions, entity permanence records, causal event graphs, and checkpointed state witnesses are consolidated into FIPS 204 `ML-DSA-65`-signed NVMe-`mmap` banks ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §2.1) consuming **`0.0 GiB` GPU VRAM**.
3. **Deterministic Re-Entry Recall:** When an agent revisits a previously observed location, repository file, or UI screen after exceeding the active Koku window, Sekai retrieves the corresponding signed historical latent + witness entries via `HmemHornRetriever` ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §2.4), enforcing spatial-temporal consistency rather than hallucinating new geometry.

### 3. Counterfactual Branching, Witnessed Rollback, and Multi-Agent Societies

1. **Copy-on-Write Timeline Branching:** `SekaiWorld::fork(checkpoint_id)` MUST create an isolated counterfactual timeline in $O(1)$ HBM overhead by referencing the parent's immutable Koku donor block table and HMEM snapshot root.
2. **Witnessed Rollback & Inconsistency Guards:** At every transition, `DegeneracyGate` ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §2.3) and conservation/invariant monitors verify geometric and state validity; any violation (`OBS-03` degeneracy or `OBS-05` constraint contradiction) MUST halt the branch fail-closed and return an explicit obstruction certificate.
3. **Multi-Agent Epistemic Societies (`ZIP-0908`):** Multiple agents simulated within one Sekai world MAY hold distinct `EpistemicLens` views over a shared underlying ground-truth state, with concurrent state updates reconciled via `HmemPushoutGuard` (`ZIP-0909`).

### 4. Simulation-Only Authority Boundary

1. **No Real-World Side Effects:** Sekai rollouts MUST execute with zero external network, filesystem, financial, or actuator write privileges.
2. **Typed Planner Output (`hanzo.sekai.plan.v1`):** Sekai delivers ranked counterfactual trajectories, uncertainty bounds, and detected failure/obstruction modes to **Kai** ([HIP-1332](./hip-1332-kai-the-decision-model.md)) and **Enso** ([HIP-0510](./hip-0510-enso-learned-router.md)); real-world execution occurs ONLY after independent **Kai** decision acceptance and **Nio** policy clearance ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)).

### 5. Qualification and Verification Gates

Promotion of a Sekai world model requires signed Science Ledger receipts ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) verifying:

1. **Long-Horizon Consistency & Re-Entry Recall:** Object/UI permanence and spatial-temporal consistency verified after revisiting states evicted past the active Koku window (`n >= 12` confirmatory environments).
2. **Counterfactual Branching Memory Scaling:** Measuring `M = 1, 8, 32` concurrent branches verifying shared Koku prefix HBM overhead stays bounded within `<= 1.15x` of the single-branch donor prefix plus divergent tails.
3. **Zero-Drift Calibration:** Predicted trajectory uncertainty correlates positively with empirical divergence from real-environment execution outcomes.
4. **Simulation Containment Proof:** Automated security audit verifying zero side-effect escapes during rollout evaluation.

## Rationale

- **Why pair Sekai directly with Koku (`sekai-koku` lane) and HMEM:** Long-horizon world modeling and multi-branch lookahead planning are fundamentally memory-bound problems. Building Sekai directly on **Koku** shared global KV and zero-VRAM signed **HMEM** banks makes multi-branch, multi-thousand-step historical recall tractable on single-node hardware.
- **Why keep latent dynamics separable from visual rendering:** Planning thousands of candidate futures in pixel space wastes orders of magnitude more compute than rolling out coordinate-bound latent + conformal geometric states and rendering only the top candidate branches.

## Security Considerations

1. **Strict Sandbox & Side-Effect Isolation:** Sekai simulation engines MUST run with zero host/network execution capabilities; simulated state transitions MUST NEVER be confused with committed real-world state in downstream memory banks (`epistemic_class: "simulated_rollout"` enforced structurally).
2. **Signed Memory Integrity:** Historical world-state banks loaded via NVMe-`mmap` MUST verify FIPS 204 `ML-DSA-65` signatures before mount to prevent poisoned world histories from inducing unsafe plans.
3. **Adversarial Reality-Injection Guard:** Simulated trajectories MUST NOT be written back into empirical **HMEM** memory as observed facts without passing independent real-world execution verification.

## References

- [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) — Jin: Predictive Latent State and Bounded One-Step Dynamics
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index and RSI Benchmark Standard
- [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md) — Satori-1 Recursive Latent Architecture
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso Learned Router
- [HIP-0511](./hip-0511-model-families.md) — Model Families — Jin Predicts, Enso Routes, Kai Decides, Zen Generates, Sekai Models the World
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai: The Decision Model
- [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) — Hanzo Continuous Learning Architecture
- [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) — Programmable Memory Banks (`.hmem`) and Marketplace
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8: Neural Mixture of Experts (Neural MoE) Architecture
- [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) — Nio Deterministic Policy Guard
- [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) — HMEM Pure-PQ Provenance, Verbatim Quote Gate, and MIF 1.0
- [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md) — Satori: Unified Cognitive Architecture Interface
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence
- [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) — Witnessed ML Engine and Five-Family Model Runtime Architecture
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites and Science Ledger Receipts
- [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) — Koku: Shared Global KV Cache, Dual-Subspace Adapters, and Long-Context Memory Infrastructure
- [HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md) — Koan: Block-Diffusion Parallel Drafting and Autoregressive Verification
- [HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md) — Hannya: Scientific and Mathematical Intelligence
- [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md) — Sho: Full-Duplex Multimodal Perception for Jin
- `ZIP-0904` — Conformal Geometric Algebra $Cl(4,1)$ and Hypergeometric CSG Semantic Lexicons (`https://zips.zoo.ngo`)
- `ZIP-0905` — Cayley–Dickson Degeneracy Diagnostics and Off-Shell Witness Pullback Recovery (`https://zips.zoo.ngo`)
- `ZIP-0908` — Epistemic Lenses, Back-Translation Soundness & Emergent Artificial Research Societies (`https://zips.zoo.ngo`)
- `ZIP-0909` — Natural-Transformation Substrate Co-Evolution & Categorical Knowledge Pushouts (`https://zips.zoo.ngo`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
