---
hip: "0369"
title: "Satori-1: Recursive Latent Architecture (SATORI)"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-20
updated: 2026-12-21
requires: HIP-0003, HIP-0039, HIP-0043, HIP-0118, HIP-0129, HIP-0200, HIP-0511, HIP-0904, HIP-1332, HIP-1401, HIP-1403, HIP-1476, HIP-1488, HIP-1491
---

# HIP-0369: Satori-1: Recursive Latent Architecture (SATORI)

## Abstract

> *"An intelligent system should be capable of understanding, modifying, and improving its own neural computation through experience."*

This proposal specifies **Satori-1** — **SATORI** (*Self-Adaptive Test-time Optimization for Recursive Intelligence*), a **Recursive Latent Architecture** that layers **recursive intelligence** on top of **Zen 8 Neural MoE** ([HIP-1491](./hip-1491-zen8-neural-moe.md)) and the `hanzoai/engine` serving substrate ([HIP-0043](./hip-0043-llm-inference-engine-standard.md)).

Where **Zen 7** ([HIP-0039](./hip-0039-zen-model-architecture.md) §4.1) establishes open-weight **Sparse Hybrid MoE** (**learned intelligence**, 35B-A3B: 30 GDN + 10 QSA + 256 routed MoE + PLE) and **Zen 8 (∞)** ([HIP-1491](./hip-1491-zen8-neural-moe.md)) introduces **Neural MoE** (**adaptive intelligence** across five normative capabilities and a Six-Tier Memory Hierarchy), **Satori-1** adds bounded **test-time latent-space optimization** bootstrapped from **Zen 7** as its initial reasoning teacher and **Jin 2** ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) **JEPA-TTT** predictive latent dynamics.

**Satori-1** is proprietary to Hanzo AI, **Research Preview Alpha · Researcher Access Only (in training)**, served exclusively through **Hanzo's Satori product** (`hanzo.ai`) with **Kai + Nio safeguards** enabled to enterprise customers and trusted research partners. Satori-1 supersedes the retired, untrained `zenlm/satori` Open-Sora video-generation scaffold — no prior Satori-1 weights were ever released. No public checkpoints, no public served SKUs, and **no held-out M0 or M0b benchmark gains are claimed yet**.

## Motivation

Adaptive Mixture-of-Experts computation ([HIP-1491](./hip-1491-zen8-neural-moe.md)) solves static inference rigidity, surgical editing, bounded-compute stream processing, and dynamic per-token depth, yet single-pass autoregressive generation still leaves a structural gap on hard formal, scientific, and multi-step planning problems:

1. **Token-space search bottleneck**: Expressing every intermediate hypothesis as surface tokens forces high-latency serial decoding even when latent state refinement could prune invalid trajectories before token emission.
2. **Unstructured test-time adaptation**: Without a predictive latent world-model objective (Jin 2 JEPA-TTT) coupled to bounded fast-weight plasticity, test-time adaptation lacks a self-supervised consistency signal across multi-step reasoning trajectories.
3. **Unbounded recursive compute risk**: Iterative latent refinement requires explicit compute budgets, calibrated halting, and deterministic Policy authority ([HIP-1332](./hip-1332-kai-the-decision-model.md) §10) so recursive optimization can never silently escalate permissions, mutate safety boundaries, or overrun latency ceilings.
4. **Premature benchmark claims**: Active research systems in training require a pre-registered, fail-closed qualification ladder (Gate M0 and Gate M0b) separating architectural specifications from verified empirical gains.

HIP-0369 defines Satori-1's recursive latent architecture over Zen 8 Neural MoE, its bootstrap lineage from Zen 7 and Jin 2, its researcher-only alpha governance policy, and the falsifiable M0/M0b verification gates required prior to claiming empirical superiority over static baselines.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Generation Progression and Governance Boundary

| System | Architecture | Intelligence Paradigm | Release & Governance |
|---|---|---|---|
| **Zen 7** | **Sparse Hybrid MoE** | Learned intelligence (35B-A3B: 30 GDN + 10 QSA + 256 routed MoE + PLE; initial reasoning teacher for Zen 8 & Satori-1) | Open weights (**Zen LM** / **Zoo Labs Foundation**, [HIP-0039](./hip-0039-zen-model-architecture.md) §4.1) + waitlisted hosted inference |
| **Zen 8 (∞)** | **Neural MoE** (*Neural Mixture of Experts*) | Adaptive intelligence (five capabilities + Six-Tier Memory Hierarchy per [HIP-1491](./hip-1491-zen8-neural-moe.md)) | **Research Preview Alpha · Researcher Access Only (in training)** via **Hanzo's Satori product** (`hanzo.ai`, **Kai + Nio safeguards**); eventual open release planned under **Zen LM / Zoo Labs Foundation** |
| **Satori-1** | **SATORI** (*Self-Adaptive Test-time Optimization for Recursive Intelligence* — **Recursive Latent Architecture**) | Recursive intelligence (powered by Zen 8 Neural MoE; bootstrapped from Zen 7 initial reasoning teacher + Jin 2 JEPA-TTT) | Proprietary to Hanzo AI; **Research Preview Alpha · Researcher Access Only (in training)**; served exclusively via **Hanzo's Satori product** (`hanzo.ai`, **Kai + Nio safeguards**) to enterprise customers and trusted research partners |

Implementations, model cards, API catalogs, and publications MUST preserve this progression and governance boundary, and MUST NOT represent Zen 8 or Satori-1 as generally available or benchmark-verified prior to passing §4.

### §2 Satori-1 Recursive Latent Architecture

Satori-1 builds directly on the **Zen 8 Neural MoE** substrate specified in [HIP-1491](./hip-1491-zen8-neural-moe.md) §2–§5 (Neural Plasticity, Neural Editing, Neural Hacking, Infinite Context, Adaptive Depth, the Six-Tier Memory Hierarchy, and fail-closed MVCC `RequestMemoryScope` isolation in `hanzoai/engine`) without duplicating or weakening any HIP-1491 invariant:

1. **Zen 8 Neural MoE Backbone**: Every Satori-1 runtime MUST execute over an immutable base checkpoint $W_0$ with session-isolated fast weights (Tier 3), gated episodic Hierarchical Memory (HMEM, Tier 4), surgical reversible neural edits (Tier 5), and bounded-compute Sliding QSA + recurrent state consolidation (Tiers 1–2) conforming to [HIP-1491](./hip-1491-zen8-neural-moe.md) §3–§5.
2. **Bootstrap Lineage**: Satori-1 training and distillation bootstrap from two pinned lineages:
   - **Zen 7 Initial Reasoning Teacher**: Open-weight `zenlm/zen7-35b-a3b` ([HIP-0039](./hip-0039-zen-model-architecture.md) §4.1, [HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md)) supplies the initial reasoning teacher trajectory distribution and matched-compute static control baseline.
   - **Jin 2 JEPA-TTT Latent Dynamics**: [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) predictive latent world-model objectives guide test-time latent consistency and one-step state prediction inside Satori-1's recursive loop.
3. **Bounded Test-Time Latent Optimization**: Before emitting final output tokens or tool proposals, Satori-1 executes iterative latent-space refinement and test-time adaptation over the active `RequestMemoryScope`:
   - Every recursive step MUST be bounded by explicit caller and policy limits (`max_depth`, `max_ttt_steps`, wall-clock latency ceiling, and token/FLOP budget).
   - Halting MUST be calibrated against downstream correctness and fail closed to a deterministic stop when any budget or safety threshold is reached.
   - Recursive latent optimization MUST remain strictly subordinate to deterministic Policy authority ([HIP-1332](./hip-1332-kai-the-decision-model.md) §10) and **Kai + Nio safeguards**; latent refinement MUST NOT grant autonomous execution privileges or bypass refusal/consent controls.
4. **Tier Promotion Discipline**: Satori-1 MUST respect the Six-Tier Memory Hierarchy durability boundaries ([HIP-1491](./hip-1491-zen8-neural-moe.md) §4, [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)). Ephemeral test-time latent adaptations (Tier 3 fast weights) MUST zeroize on session exit and MUST NOT promote silently into persistent HMEM (Tier 4), semantic neural edits (Tier 5), or generational checkpoints (Tier 6) without explicit consent, provenance binding, and offline qualification gates.
5. **Lineage Hygiene**: Satori-1 supersedes the retired, untrained `zenlm/satori` Open-Sora video-generation scaffold. No prior Satori-1 weights were ever released; registries and documentation MUST explicitly distinguish the retired untrained video scaffold from the Satori-1 Recursive Latent Architecture.

### §3 Researcher-Only Alpha Access Policy

While Satori-1 remains in training, access MUST enforce a fail-closed **Research Preview Alpha · Researcher Access Only** policy:

1. **Availability Disclosure**: Satori-1 has no public weights and no public unauthenticated `/v1/models` SKU ([HIP-0039](./hip-0039-zen-model-architecture.md) §2.2, [HIP-0511](./hip-0511-model-families.md)). Every public surface referencing Satori-1 MUST label it **Research Preview Alpha · Researcher Access Only (in training)** and disclose that it is proprietary to Hanzo AI and served exclusively through Hanzo's Satori product (`hanzo.ai`) with Kai + Nio safeguards.
2. **Admission & Identity**: Enterprise and vetted researcher access MUST authenticate through Hanzo IAM with explicit research-alpha entitlement, tenant isolation ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)), and complete audit logging.
3. **Checkpoint Binding**: Every research inference or evaluation request MUST verify and record the serving engine's exact checkpoint SHA-256 digest (`/v1/learning/identity` `base_model_sha256`), engine build revision, active test-time budget, and host-contention status before execution; requests routed through unverified or fallback aliases MUST fail closed.
4. **Publication Discipline**: Exploratory pre-gate runs MUST NOT be published as production benchmarks, general-availability scores, or verified M0/M0b wins.

### §4 Falsifiable M0 and M0b Verification Gates

Before any Satori-1 checkpoint may claim empirical parity or gain over Zen 7 or static Zen 8, or graduate out of Research Preview Alpha, it MUST pass two sequential, pre-registered, fail-closed verification gates governed by [HIP-0129](./hip-0129-eval-the-judgment-plane.md) and [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) in addition to the Zen 8 backbone gates in [HIP-1491](./hip-1491-zen8-neural-moe.md) §6:

#### §4.1 Gate M0 — Matched-Compute Baseline Parity and Non-Regression

- **Control Arm**: Pinned open-weight Zen 7 (`zenlm/zen7-35b-a3b`, verified checkpoint SHA-256) served on the same `hanzoai/engine` revision under a quiet-host admission window.
- **Protocol**: Pre-registered hypothesis evaluated on sealed, decontaminated held-out test items (verified via 13-gram and embedding decontamination against all training shards and exclusion manifests).
- **Statistics**: Paired evaluation on identical items reporting sample size $n$, Wilson 95% confidence intervals, and exact McNemar $p$-value.
- **Pass Criteria**: Zero statistically significant regression relative to Zen 7 across core reasoning, code, and safety invariance suites, plus measured verification of bounded active compute and memory per step across extended streams.

#### §4.2 Gate M0b — Verified Adaptive and Recursive Gain

- **Control Arms**: Matched static Zen 7 baseline AND matched static Zen 8 (without test-time recursive latent optimization) evaluated on identical sealed held-out items under matched wall-clock or FLOP budgets.
- **Required Disaggregation**:
  - Infinite Context evaluations MUST report **information retention** and **exact verbatim recall** separately (perfect unlimited verbatim recall remains unproven and MUST NOT be claimed).
  - Adaptive-depth and test-time latent optimization evaluations MUST report accuracy alongside mean and p99 active compute and wall-clock latency per problem.
- **Pass Criteria**: Statistically significant positive net gain under paired exact McNemar testing ($p < 0.01$ with a strictly positive lower Wilson 95% CI bound on paired net win delta), zero safety regressions ([HIP-0200](./hip-0200-responsible-ai-principles.md)), cryptographic binding of checkpoint SHA-256 and request receipts on every sample, and independent replication.

#### §4.3 Current Qualification Status

**Neither Zen 8 nor Satori-1 has completed training or passed Gate M0 or Gate M0b.** No held-out M0 or M0b gain is claimed by this specification. All Zen 8 and Satori-1 artifacts remain **Research Preview Alpha · Researcher Access Only (in training)** until signed, independently replicated M0 and M0b receipts are recorded and audited.

## Rationale

- **Dedicated HIP layered cleanly over HIP-1491**: Keeping Zen 8 Neural MoE in [HIP-1491](./hip-1491-zen8-neural-moe.md) and Satori-1 Recursive Latent Architecture in HIP-0369 reflects their distinct governance tracks (Zen 8 planned eventual open release under Zen LM / Zoo Labs Foundation vs. Satori-1 proprietary to Hanzo AI) while sharing one exact memory hierarchy and runtime isolation contract.
- **Separating retention from exact recall**: Conflating unbounded stream processing with lossless verbatim retrieval hides compression failure modes; reporting both metrics separately keeps Infinite Context claims falsifiable.
- **Fail-closed M0/M0b gating**: Pre-registering hypotheses, pinning checkpoint SHA-256 digests, and requiring exact paired McNemar statistics against matched-compute static baselines prevent premature benchmark claims while training is underway.

## Security Considerations

- **Cross-Tenant Latent & Fast-Weight Isolation**: Tier 2 recurrent state and Tier 3 test-time fast weights MUST remain strictly isolated per tenant and `RequestMemoryScope`; cross-session state or KV/decode-graph leakage is a critical confidentiality defect ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md), [HIP-1491](./hip-1491-zen8-neural-moe.md) §5).
- **Recursive Optimization Containment**: Test-time latent optimization and Neural Hacking (Tier 6) MUST execute inside isolated sandboxes governed by **Kai + Nio safeguards** and immutable safety boundaries ([HIP-0200](./hip-0200-responsible-ai-principles.md), [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)). Recursive steps MUST NOT modify policy enforcement, refusal invariants, or evaluation harnesses.
- **Sealed Benchmark Integrity**: Held-out M0 and M0b test items MUST NEVER enter pre-training shards, distillation curricula, test-time replay buffers, or persistent HMEM banks; receipts containing sealed items MUST remain private and non-trainable (`trainable: false`).
- **Alias Spoofing Prevention**: All researcher-alpha and qualification runs MUST bind directly to the serving engine's verified `base_model_sha256` rather than mutable routing aliases so fallback routing cannot contaminate empirical measurements.

## Backwards Compatibility

- Satori-1 adds no public `/v1/models` identifier and does not modify the serving contract for Zen 6 ([HIP-0904](./hip-0904-zen6.md)), Zen 7 ([HIP-0039](./hip-0039-zen-model-architecture.md) §4.1), or Zen 8 Neural MoE ([HIP-1491](./hip-1491-zen8-neural-moe.md)).
- Existing `hanzoai/engine` runtimes serving static checkpoints continue operating unchanged with `plasticity_enabled = false` and `max_ttt_steps = 0`.

## References

- [HIP-0003: Jin — Predictive Latent World-Model State and Bounded One-Step Dynamics](./hip-0003-jin-multimodal-ai-architecture.md)
- [HIP-0039: Zen — The Open-Weight Generative Family](./hip-0039-zen-model-architecture.md)
- [HIP-0043: LLM Inference Engine Standard](./hip-0043-llm-inference-engine-standard.md)
- [HIP-0118: SuperAdmin and Tenant Isolation Model](./hip-0118-superadmin-and-tenant-isolation-model.md)
- [HIP-0129: Eval — The Judgment Plane](./hip-0129-eval-the-judgment-plane.md)
- [HIP-0200: Responsible AI Principles](./hip-0200-responsible-ai-principles.md)
- [HIP-0511: Model Families — Jin Predicts, Enso Routes, Kai Decides, Zen Generates, Sekai Models the World](./hip-0511-model-families.md)
- [HIP-0904: Zen6 — Dense, Flash and Nano Checkpoints](./hip-0904-zen6.md)
- [HIP-1332: Kai — The Decision Model](./hip-1332-kai-the-decision-model.md)
- [HIP-1401: Evolutionary Candidate and Population Protocol](./hip-1401-evolutionary-candidate-and-population-protocol.md)
- [HIP-1403: Autonomous Scientific Research Protocol](./hip-1403-autonomous-scientific-research-protocol.md)
- [HIP-1476: Unified Rust Agent Runtime, Shell-First Execution, and Zen 7 Native Weights](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md)
- [HIP-1488: Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)
- [HIP-1491: Zen 8: Neural Mixture of Experts (Neural MoE) Architecture](./hip-1491-zen8-neural-moe.md)
- [HIP-1492: Nio — Deterministic Fail-Closed Policy Guard](./hip-1492-nio-deterministic-policy-guard.md)
- [HIP-1493: HMEM and .mem — Pure-PQ ML-DSA-65 Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)
- [HIP-1494: Mugen — Bounded Multi-Timescale Evolution](./hip-1494-mugen-bounded-multi-timescale-evolution.md)
- [HIP-1495: Satori — Unified Cognitive Architecture Interface](./hip-1495-satori-unified-cognitive-architecture-interface.md)
- [Zen LM on Hanzo Factory](https://factory.hanzo.ai/zenlm) (note: retired untrained `zenlm/satori` Open-Sora video scaffold had zero weights released and is superseded by Satori-1)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
