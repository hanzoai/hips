---
hip: 1490
title: Zen 8 (Neural MoE) and Satori-1 (Recursive Latent Architecture)
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-20
requires: HIP-0003, HIP-0039, HIP-0043, HIP-0129, HIP-0200, HIP-0511, HIP-0904, HIP-1401, HIP-1403, HIP-1476
---

# HIP-1490: Zen 8 (Neural MoE) and Satori-1 (Recursive Latent Architecture)

## Abstract

> *"An intelligent system should be capable of understanding, modifying, and improving its own neural computation through experience."*

This proposal specifies **Zen 8 (∞)** — **Neural MoE** (*Neural Mixture of Experts*) — and **Satori-1** — **SATORI** (*Self-Adaptive Test-time Optimization for Recursive Intelligence*, **Recursive Latent Architecture**) — built on the `zenlm` model ecosystem ([HIP-0039](./hip-0039-zen-model-architecture.md)) and `hanzoai/engine` serving runtime ([HIP-0043](./hip-0043-llm-inference-engine-standard.md)).

Zen 8 transitions from Zen 7's static Sparse Hybrid MoE (**learned intelligence**) to **adaptive intelligence** via five normative capabilities — **Neural Plasticity**, **Neural Editing**, **Neural Hacking**, **Infinite Context**, and **Adaptive Depth** — organized across a **Six-Level Memory Hierarchy**. Satori-1 layers **recursive intelligence** over Zen 8 Neural MoE, bootstrapped from **Zen 7** as its initial reasoning teacher and **Jin 2** ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) **JEPA-TTT** latent dynamics, superseding the retired, untrained `zenlm/satori` Open-Sora video scaffold (no prior Satori-1 weights were ever released).

Both Zen 8 and Satori-1 are **Research Preview Alpha · Researcher Access Only** while in training. No public checkpoints, no public served SKUs, and **no held-out M0 or M0b benchmark gains are claimed yet**.

## Motivation

Static Sparse Mixture-of-Experts models freeze all neural computation after training cutoff. Even with long context windows and external retrieval, frozen models exhibit four structural limits:

1. **Inference-time rigidity**: Base expert parameters cannot adapt to session-local invariants, domain abstractions, or novel tool semantics without re-encoding growing prompt prefixes on every turn.
2. **Coarse knowledge updates**: Full-parameter retraining is slow and risks catastrophic forgetting, while unbounded prompt injection degrades reasoning quality and increases wall-clock latency.
3. **Unbounded context cost**: Quadratic attention windows scale poorly over continuous streams unless evicted working context is consolidated into bounded $O(1)$ neural state and gated retrievable memory.
4. **Uniform per-token depth**: Applying identical layer depth to trivial token completions and multi-step formal proofs wastes compute on easy tokens and under-allocates reasoning on hard problems.

Zen 7 (`zenlm/zen7-35b-a3b`, [HIP-0039](./hip-0039-zen-model-architecture.md) §4.1, [HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md)) provides the open-weight Sparse Hybrid MoE baseline (35B-A3B: 30 GDN + 10 QSA + 256 routed MoE + PLE) and serves as the initial reasoning teacher. HIP-1490 defines the normative architecture, memory hierarchy, researcher-only alpha access policy, and falsifiable M0/M0b verification gates governing Zen 8 and Satori-1.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Generation Progression

| Generation | Architecture | Intelligence Paradigm & Availability |
|---|---|---|
| **Zen 7** | **Sparse Hybrid MoE** | Learned intelligence (35B-A3B, 30 GDN + 10 QSA + 256 routed MoE + PLE; open weights + hosted inference; initial reasoning teacher for Zen 8 & Satori-1) |
| **Zen 8 (∞)** | **Neural MoE** (*Neural Mixture of Experts*) | Adaptive intelligence (**Research Preview Alpha · Researcher Access Only**, still in training) |
| **Satori-1** | **SATORI** (*Self-Adaptive Test-time Optimization for Recursive Intelligence* — **Recursive Latent Architecture**) | Recursive intelligence (**Research Preview Alpha · Researcher Access Only**, still in training; powered by Zen 8 Neural MoE, bootstrapped from Zen 7 initial teacher + Jin 2 JEPA-TTT; supersedes the retired untrained `zenlm/satori` Open-Sora video scaffold — no prior Satori-1 weights were ever released) |

Implementations, model cards, API catalogs, and publications MUST preserve this progression and MUST NOT represent Zen 8 or Satori-1 as generally available or benchmark-verified prior to passing §6.

### §2 Zen 8 — Neural MoE Five Capabilities

A conformant Zen 8 Neural MoE implementation in `hanzoai/engine` ([HIP-0043](./hip-0043-llm-inference-engine-standard.md)) MUST implement five orthogonal, auditable capabilities:

1. **Neural Plasticity** — Modify fast weights during inference.
   - Fast-weight updates MUST be bounded in norm and rank, strictly scoped to a single session/tenant context, and deterministically resettable without mutating shared base weights.
2. **Neural Editing** — Surgically update knowledge and capabilities.
   - Durable edits MUST use locality-preserving projections (such as null-space-projected rank-$r$ updates) that preserve frozen base-capability invariants and emit a signed edit receipt recording base checkpoint SHA-256, edit delta hash, and verification digest.
3. **Neural Hacking** — Discover, test, and improve its own internal computation through verified self-modification.
   - Candidate internal modifications (routing policies, depth schedules, fast-weight update rules, or memory-access controllers) MUST be proposed in isolated sandboxes, evaluated fail-closed against sealed regression and safety suites, and rejected automatically on any safety or parity regression.
4. **Infinite Context** — Unbounded stream processing with bounded active compute and memory.
   - Evicted tokens from the active Sliding QSA working window MUST be continuously consolidated into persistent $O(1)$ recurrent neural state and gated retrievable episodic memory so active per-step compute and memory remain bounded regardless of stream length.
   - Benchmarks and model cards MUST measure **retention** (task continuity and state compression over long streams) and **exact recall** (verbatim needle/fact retrieval) separately. Perfect unlimited recall remains unproven and MUST NOT be claimed.
5. **Adaptive Depth** — Dynamically allocate reasoning computation according to problem difficulty.
   - Latent recurrence / iterative compute per token or step MUST be governed by a calibrated halting controller bounded by an explicit caller or policy compute budget (`max_depth`, latency ceiling, and token budget).

### §3 Six-Level Memory Hierarchy

Zen 8 and Satori-1 MUST organize state across six strictly separated memory levels with explicit scope, isolation, and durability guarantees:

| Level | Tier | Substrate | Persistence Scope | Normative Invariant |
|---|---|---|---|---|
| **L1** | **Working** | Sliding QSA | Immediate | Bounded active attention window; evicted context hands off to L2/L4 consolidation |
| **L2** | **Short-term** | Recurrent neural state | Conversation | Fixed $O(1)$ per-layer recurrent state across turns; zero cross-session bleed |
| **L3** | **Adaptive** | Fast weights | Session | Inference-time neural plasticity isolated per tenant/session; deterministic reset |
| **L4** | **Episodic** | HMEM | Persistent | Explicit consent-gated, retrievable episodic memory banks; gated activation |
| **L5** | **Semantic** | Neural edits | Durable | Surgical, null-space-projected knowledge/capability updates with rollback receipts |
| **L6** | **Evolutionary** | Verified recursive improvement | Generations | Sealed qualification gates and lineage-bound promotion ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md), [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) |

Promotion across tiers (e.g., L3 fast weights → L4 episodic HMEM → L5 semantic edits → L6 generational checkpoints) MUST NOT occur silently: every promotion crossing a durability boundary MUST pass explicit consent, policy, and regression checks.

### §4 Satori-1 — Recursive Latent Architecture

**Satori-1** implements **SATORI** (*Self-Adaptive Test-time Optimization for Recursive Intelligence*) as a **Recursive Latent Architecture**:

1. **Backbone**: Powered directly by **Zen 8 Neural MoE** (§2–§3) for adaptive routing, fast-weight plasticity, bounded-compute streaming, and dynamic depth.
2. **Bootstrap Lineage**: Bootstrapped from **Zen 7** ([HIP-0039](./hip-0039-zen-model-architecture.md) §4.1) as the initial reasoning teacher and **Jin 2** ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) **JEPA-TTT** predictive latent world-model dynamics.
3. **Test-Time Latent Optimization**: Satori-1 executes iterative latent-space refinement and test-time adaptation within explicit compute and safety bounds before emitting output tokens or tool proposals. Recursive optimization MUST respect deterministic policy authority ([HIP-1332](./hip-1332-kai-the-decision-model.md) §10) and MUST NOT grant autonomous execution privileges.
4. **Lineage Hygiene**: Satori-1 supersedes the retired, untrained `zenlm/satori` Open-Sora video-generation scaffold. No prior Satori-1 weights were ever released; registries MUST clearly distinguish the retired untrained video scaffold from the Satori-1 Recursive Latent Architecture.

### §5 Researcher-Only Alpha Access Policy

While Zen 8 and Satori-1 remain in training, access MUST follow a fail-closed **Research Preview Alpha · Researcher Access Only** policy:

1. **Availability Disclosure**: Neither Zen 8 nor Satori-1 has public weights or public unauthenticated `/v1/models` SKUs ([HIP-0039](./hip-0039-zen-model-architecture.md) §2.2, [HIP-0511](./hip-0511-model-families.md)). Every public surface referencing Zen 8 or Satori-1 MUST label them **Research Preview Alpha · Researcher Access Only** and note that they are still in training.
2. **Admission & Identity**: Researcher access MUST be authenticated through Hanzo IAM with explicit research-alpha entitlement and full audit logging.
3. **Checkpoint Binding**: Every research inference or evaluation request MUST verify and record the serving engine's exact checkpoint SHA-256 digest, engine build revision, and host-contention status before execution; requests against unverified aliases MUST fail closed.
4. **Publication Discipline**: Exploratory pre-gate runs MUST NOT be published as production benchmarks, general-availability scores, or verified M0/M0b wins.

### §6 Falsifiable M0 and M0b Verification Gates

Before any Zen 8 or Satori-1 checkpoint may claim empirical parity or improvement over Zen 7, or graduate out of Research Preview Alpha, it MUST pass two sequential, pre-registered, fail-closed verification gates governed by [HIP-0129](./hip-0129-eval-the-judgment-plane.md) and [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md):

#### §6.1 Gate M0 — Matched-Compute Baseline Parity and Non-Regression

- **Control Arm**: Pinned open-weight Zen 7 (`zenlm/zen7-35b-a3b`, verified checkpoint SHA-256) served on the same `hanzoai/engine` revision under a quiet-host admission window.
- **Protocol**: Pre-registered hypothesis evaluated on sealed, decontaminated held-out test items (verified via n-gram and embedding decontamination against all training shards and exclusion manifests).
- **Statistics**: Paired evaluation on identical items reporting sample size $n$, Wilson 95% confidence intervals, and exact McNemar $p$-value.
- **Pass Criteria**: Zero statistically significant regression relative to Zen 7 across core reasoning, code, and safety invariance suites, plus measured verification of bounded active compute and memory per step across extended streams.

#### §6.2 Gate M0b — Verified Adaptive and Recursive Gain

- **Control Arm**: Matched static Zen 7 baseline (and, for Satori-1, matched static Zen 8 without test-time recursive optimization) on identical sealed held-out items under matched wall-clock or FLOP budgets.
- **Required Disaggregation**: Infinite Context evaluations MUST report **retention** and **exact recall** separately; adaptive-depth evaluations MUST report accuracy alongside mean/p99 active compute per token.
- **Pass Criteria**: Statistically significant positive net gain under paired exact McNemar testing ($p < 0.01$ with a strictly positive lower Wilson 95% CI bound on paired net win delta), zero safety regressions ([HIP-0200](./hip-0200-responsible-ai-principles.md)), cryptographic binding of checkpoint SHA-256 and request receipts on every sample, and independent replication.

#### §6.3 Current Qualification Status

**Neither Zen 8 nor Satori-1 has completed training or passed Gate M0 or Gate M0b.** No held-out M0 or M0b gain is claimed by this specification. All Zen 8 and Satori-1 artifacts remain **Research Preview Alpha · Researcher Access Only** until signed, independently replicated M0 and M0b receipts are recorded and audited.

## Rationale

- **Unifying Zen 8 and Satori-1 in one specification**: Satori-1 is not an unrelated model family; it executes recursive test-time latent optimization directly over Zen 8 Neural MoE using Zen 7 as initial reasoning teacher and Jin 2 JEPA-TTT latent dynamics. Specifying both together guarantees one memory hierarchy, one access policy, and one verification ladder.
- **Separating retention from exact recall**: Conflating unbounded stream continuity with lossless verbatim retrieval hides compression failure modes. Measuring retention and exact recall separately makes Infinite Context claims falsifiable.
- **Fail-closed M0/M0b gating**: Pre-registering hypotheses, pinning checkpoint SHA-256 digests, and requiring exact paired McNemar statistics prevent premature benchmark claims during active research training.

## Security Considerations

- **Cross-Tenant Memory Isolation**: L2 (recurrent neural state) and L3 (fast weights) MUST be strictly isolated per tenant and session; any cross-request weight or state leakage constitutes a critical confidentiality vulnerability. L4 (HMEM) and L5 (neural edits) MUST enforce tenant-scoped encryption, explicit consent, and verifiable rollback.
- **Self-Modification Containment**: Neural Hacking (L6) MUST execute inside isolated sandboxes with immutable safety boundaries ([HIP-0200](./hip-0200-responsible-ai-principles.md)). Candidate self-modifications MUST NOT alter policy enforcement, disable refusal invariants, or mutate the evaluation harness.
- **Sealed Benchmark Integrity**: Held-out M0 and M0b evaluation items MUST NEVER enter pre-training shards, post-training corpora, fast-weight replay buffers, or persistent HMEM banks. Receipts containing held-out benchmark items MUST be marked private and non-trainable (`trainable: false`).
- **Alias Spoofing Prevention**: Benchmarks and researcher-alpha runs MUST bind directly to the serving engine's verified checkpoint SHA-256 rather than mutable routing aliases so fallback routing cannot contaminate empirical measurements.

## References

- [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) — Jin 2 predictive latent world-model dynamics (JEPA-TTT)
- [HIP-0039](./hip-0039-zen-model-architecture.md) — Zen open-weight generative family and Zen 7 Sparse Hybrid MoE
- [HIP-0043](./hip-0043-llm-inference-engine-standard.md) — Hanzo Engine inference standard (`hanzoai/engine`)
- [HIP-0129](./hip-0129-eval-the-judgment-plane.md) — Evaluation and judgment plane
- [HIP-0200](./hip-0200-responsible-ai-principles.md) — Responsible AI principles and safety boundaries
- [HIP-0511](./hip-0511-model-families.md) — Model families register
- [HIP-0904](./hip-0904-zen6.md) — Zen 6 baseline qualification receipt format
- [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) — Evolutionary candidate and population protocol
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous scientific research protocol
- [HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md) — Unified Rust agent runtime and Zen 7 native execution
- Retired untrained video scaffold (zero weights released; superseded by Satori-1): https://github.com/zenlm/satori

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
