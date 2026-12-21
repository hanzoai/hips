---
hip: 1491
title: "Zen 8: Neural Mixture of Experts (Neural MoE) Architecture"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-20
requires: HIP-0039, HIP-0043, HIP-0118, HIP-0129, HIP-0200, HIP-0210, HIP-0904, HIP-1332, HIP-1401, HIP-1403, HIP-1476, HIP-1480, HIP-1488
---

# HIP-1491: Zen 8: Neural Mixture of Experts (Neural MoE) Architecture

## Abstract

*Zen 8 — Neural Mixture of Experts. Infinite context. Continuous learning. Recursive intelligence.*

This proposal specifies **Zen 8**, the **Neural Mixture of Experts (Neural MoE)** architecture for the Zen generative model family ([HIP-0039](./hip-0039-zen-model-architecture.md)) and its serving substrate in `hanzoai/engine` ([HIP-0043](./hip-0043-llm-inference-engine-standard.md)). Its overarching thesis is:

> *"An intelligent system should be capable of understanding, modifying, and improving its own neural computation through experience."*

Where **Zen 7** establishes a sparse hybrid Mixture of Experts with learned static weights, configurable recurrent depth (`zen7_loop_weights.safetensors`), and foundational sparse memory overlays (`hanzoai/engine@main` `74bf64e5b`), **Zen 8** transitions the architecture from static learned intelligence to **adaptive intelligence** — uniting five normative capabilities over a **Six-Tier Memory Hierarchy**: (1) **Neural Plasticity** via session-scoped, null-space-projected rank-$r$ fast weights isolated under MVCC `RequestMemoryScope`; (2) **Neural Editing** via AlphaEdit null-space projection, incremental Woodbury/RLS updates, and coupled gate-aware EngramEdit ($\Delta E_j + u v^\top$); (3) **Neural Hacking** via fail-closed, statistically qualified self-modification of routing, depth, and memory controllers; (4) **Infinite Context** defined strictly as unbounded stream processing with bounded active compute and memory, with retention and exact recall measured separately; and (5) **Adaptive Depth** combining recurrent depth layers with calibrated halting and learned memory-access gating. This HIP also defines the architectural and governance boundary between **Zen 8** — which is **not open-sourced yet**, entering **Research Preview** exclusively through **Hanzo's Satori product** (`hanzo.ai`) with **Kai + Nio safeguards** enabled under staged open industry and researcher invites until further plasticity, self-modification, and safety analysis completes, with eventual open release planned under **Zen LM / Zoo Labs Foundation** (HIP-1489 / HIP-1490) — and **Satori-1** (Recursive Latent Architecture), which remains proprietary to Hanzo AI and served exclusively through **Hanzo's Satori product** (`hanzo.ai`) with **Kai + Nio safeguards** to enterprise customers and trusted research partners, while strictly separating verified Zen 7 empirical receipts from unshipped Zen 8 and Satori-1 targets.

## Motivation

Static Mixture-of-Experts models freeze all neural computation at pre-training and post-training cutoff. Even with large context windows and external retrieval, static architectures exhibit four structural limits:

1. **Inference-time rigidity**: Base expert weights cannot absorb session-local abstractions, novel repository invariants, or domain conventions without stuffing growing prompt prefixes into quadratic attention buffers.
2. **Brittle knowledge updates**: Full-weight fine-tuning is slow, monolithic, and prone to catastrophic forgetting, whereas naive prompt stuffing or always-on memory injection degrades structured reasoning and inflates wall-clock latency.
3. **Unselective memory activation**: Measured Zen 7 internal terminal evaluations demonstrate that always-on episodic **Hierarchical Memory (`HMEM`)** improves sparse-knowledge tasks (`Frontier 9→10/10`) while regressing dense structured-reasoning tasks (`Grid 6→4/6`) and increasing wall time by `52%` (`898s → 1,365s`). Memory retrieval and write paths MUST be gated by a learned controller rather than forced unconditionally.
4. **Uniform compute allocation**: Applying fixed layer depth to trivial syntax completion and multi-step formal reasoning wastes energy on easy tokens while under-allocating latent computation on hard problems.

Zen 7 (`zenlm/zen7-35b-a3b`, [HIP-0039](./hip-0039-zen-model-architecture.md) §4.1, [HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md)) and `hanzoai/engine@main` (`74bf64e5b`) already prove the mathematical and systems primitives for null-space-projected editing, incremental Woodbury/RLS updates, coupled dual edits, compact Int4 sparse memory overlays, and recurrent loop weights. HIP-1491 specifies how Zen 8 composes these primitives into a unified, fail-closed **Neural MoE** architecture and defines the falsifiable qualification gates required before any Zen 8 checkpoint may ship.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Generation Progression and Scope Boundary

[Zen LM on Hanzo Factory](https://factory.hanzo.ai/zenlm) hosts the public [papers](https://factory.hanzo.ai/zenlm/papers) and documentation. [Hugging Face](https://huggingface.co/zenlm) hosts released weights.

The [Zen lineage](./hip-0039-zen-model-architecture.md) runs from Zen 1
through Zen 8. The final row describes a separate proprietary system.
A research preview and a public release have different access conditions.

| Generation | Architecture | Intelligence Paradigm | Release & Governance | Specification / Artifact Status |
|:-----------|:-------------|:----------------------|:---------------------|:--------------------------------|
| **Zen 7** | Sparse Hybrid MoE | Learned intelligence | Open weights (**Zen LM** / **Zoo Labs Foundation**, [HIP-0039](./hip-0039-zen-model-architecture.md)) | Open-weight foundation (`zenlm/zen7-35b-a3b`, [HIP-0039](./hip-0039-zen-model-architecture.md) §4.1); `hanzoai/engine@main` `74bf64e5b` receipts measured (§7.1) |
| **Zen 8** | **Neural MoE** | Adaptive intelligence | **Not open-sourced yet** — **Research Preview** via **Hanzo's Satori product** (`hanzo.ai`, **Kai + Nio safeguards**, staged industry/researcher invites); eventual open release planned under **Zen LM / Zoo Labs Foundation** (HIP-1489 / HIP-1490) | Architectural specification (this HIP, `Draft`); no shipped Zen 8 checkpoint claimed |
| **Satori-1** | Recursive Latent Architecture | Recursive intelligence | Proprietary to Hanzo AI; served exclusively via **Hanzo's Satori product** (`hanzo.ai`, **Kai + Nio safeguards**) to enterprise customers and trusted research partners | Forward architecture boundary ([HIP-0039](./hip-0039-zen-model-architecture.md) §4.1); no trained checkpoint claimed |

#### 1.1 Governance and Release Boundary

1. **Zen 8 (Staged Research Preview -> Planned Open Release under Zoo Labs Foundation)**: **Zen 8 (Neural MoE)** is **not open-sourced yet**. While its eventual open release is planned as part of **Zen LM** under the **Zoo Labs Foundation** (open training and community-participatory evolution via HIP-1489 and HIP-1490), Zen 8 enters **Research Preview** exclusively through **Hanzo's Satori product** (`hanzo.ai`) with **Kai + Nio safeguards** enabled. Access is gated through staged open industry and researcher invites until further neural plasticity, self-modification, and safety analysis completes. Prior to any eventual open-weight publication or transition from `Draft` to `Final`, Zen 8 checkpoints MUST satisfy every release-contract requirement of [HIP-0039](./hip-0039-zen-model-architecture.md) §3 (explicit `base_model`, `LICENSE`/`NOTICE`, config-over-card truth, and receipt-backed evaluation metrics) and every safety boundary of [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md).
2. **Satori-1 (Proprietary Hanzo AI Distribution)**: **Satori-1 (Recursive Latent Architecture)** is not part of the open Zen LM release track. Satori-1 remains proprietary to Hanzo AI and is served exclusively through **Hanzo's Satori product** (`hanzo.ai`) with **Kai + Nio safeguards** enabled to enterprise customers and trusted research partners. Satori-1 weights and internal latent-recursion implementations are outside the open release obligations of this HIP.

### 2. Neural MoE Architectural Overview

In a conventional sparse MoE layer, routing selects top-$k$ static feed-forward experts $E_i(x; W_0^{(i)})$ whose parameters $W_0$ remain invariant during inference. In **Zen 8 Neural MoE**, each routed expert computation is augmented with layered, reversible, isolated adaptation channels over immutable base parameters $W_0$:

```text
Input Stream x_t
   |
   +--> [Tier 1: Sliding QSA] (bounded active attention window)
   |        | (evicted states consolidated continuously)
   +--> [Tier 2: Recurrent Neural State] (conversation-horizon state h_t)
   |
   +--> [Adaptive Depth Loop] (recurrent layers, calibrated halting + memory gate g_mem)
            |
            v
        Neural MoE Expert Layer (immutable base W_0)
          y = BaseExpert(x; W_0)
            + FastWeightDelta(x; ΔW_fast)              [Tier 3: Session Plasticity]
            + g_mem(x) * HMEM(x; ΔE_j, u v^T)          [Tier 4: Episodic HMEM]
            + NeuralEditDelta(x; ΔW_edit)              [Tier 5: Durable Semantic Edits]
            |
            v (offline, fail-closed qualification gates)
        [Tier 6: Verified Recursive Improvement]       [Neural Hacking -> Generations]
```

Base parameters $W_0$ MUST remain immutable and shared read-only in device memory across all tenants and sessions. All runtime adaptation occurs strictly through bounded additive deltas, gated memory overlays, recurrent state tensors, and verified controller updates.

### 3. Five Fundamental Capabilities

#### 3.1 Neural Plasticity (Inference-Time Fast Weights)

Neural Plasticity enables a Zen 8 model to modify session-scoped fast weights during inference without mutating shared base weights or leaking state across tenants:

1. **Factorized Fast-Weight Parameterization**: For each plastic expert projection $W_0 \in \mathbb{R}^{d_{\text{out}} \times d_{\text{in}}}$, the session maintains a bounded rank-$r$ delta $\Delta W_{\text{fast}} = A B^\top$ (with $A \in \mathbb{R}^{d_{\text{out}} \times r}$, $B \in \mathbb{R}^{d_{\text{in}} \times r}$, and hard per-tier rank cap $r \le r_{\max}$).
2. **Woodbury / Delta-Rule Online Update**: When the plasticity controller admits an online key-value association $(k_t, v_t)$ from the active stream, the update rule MUST compute the incremental rank-1 Delta / Woodbury correction with explicit regularization $\lambda > 0$:
   $$\Delta W_{\text{fast}}^{(t)} = \Delta W_{\text{fast}}^{(t-1)} + \eta_t \, \bigl(v_t - (W_0 + \Delta W_{\text{fast}}^{(t-1)}) k_t\bigr) \, k_t^\top P_0$$
   or its exact Recursive Least Squares (Woodbury) inverse-covariance equivalent.
3. **Null-Space Preservation ($P_0$)**: Every fast-weight update MUST be projected onto the approximate null-space of the frozen base knowledge keys $K_0$:
   $$P_0 = I - K_0 \bigl(K_0^\top K_0 + \lambda I\bigr)^{-1} K_0^\top$$
   so that $(W_0 + \Delta W_{\text{fast}}) K_0 \approx W_0 K_0$, bounding catastrophic forgetting of pretrained capabilities during long sessions.
4. **MVCC Session Isolation (`RequestMemoryScope`)**: Fast-weight state MUST be bound to an isolated, session-scoped `RequestMemoryScope` governed by monotone MVCC revision keys (`overlay_rev`). Prefix KV caches, device decode graphs (CUDA/Metal/ROCm), and fast-weight buffers MUST include `(tenant_id, session_id, overlay_rev)` in their cache keys. Cross-session or cross-tenant reuse of fast weights is unconditionally forbidden ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)).
5. **Bounded Lifetime & Zeroization**: Fast weights are ephemeral to the session. Upon session termination, device and host fast-weight buffers MUST be zeroized unless specific verified facts are explicitly promoted to Tier 4 (HMEM) or Tier 5 (Neural Edits) under user consent ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) §2.3).

#### 3.2 Neural Editing (Surgical Knowledge and Capability Updates)

Neural Editing provides deterministic, reversible, and verifiable updates to durable parametric knowledge and specialized capabilities:

1. **Null-Space AlphaEdit Projection**: Durable expert edits MUST project parameter updates onto the preserved-knowledge null-space $P_0$ to prevent off-target drift across unrelated capabilities.
2. **Incremental Woodbury / RLS Compilation**: Multi-fact edits MUST support sequential online incorporation via Woodbury / Recursive Least Squares updates whose numerical solution matches batch Ridge regression within tight floating-point tolerance (`<= 1e-10` Frobenius error at FP64 compilation precision).
3. **Coupled Gate-Aware EngramEdit ($\Delta E_j + u v^\top$)**: Durable knowledge banks MUST compose sparse N-gram row deltas $\Delta E_j(k)$ (quantized to `F32`, `Int8`, or `Int4`) with reversible low-rank value-projection deltas $u v^\top$ coupled through contextual routing gates (`MoDEGate::Contextual`), enabling high-capacity fact storage without retraining base weights.
4. **Reversibility & Provenance**: Every neural edit MUST be packaged with cryptographic content digests (`contentSha256`), target base-model binding (`baseModelSha256`), decontamination receipts, and deterministic rollback handles compatible with `.hmem` (HIP-1489) and `.hmempkg` ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) §3).

#### 3.3 Neural Hacking (Verified Self-Modification of Internal Computation)

Neural Hacking is the disciplined mechanism by which Zen 8 discovers, tests, and improves its own internal computation — specifically routing policies, adaptive-depth halting schedules, fast-weight update rules, and HMEM write/retrieve/forget controllers — strictly through externally verified trials:

1. **Candidate Proposal Scope**: Neural Hacking MAY propose candidate modifications to:
   - Expert routing logits, load-balancing temperatures, and sparse expert selection policies;
   - Adaptive-depth halting thresholds and loop-layer weighting schedules;
   - HMEM controller policies (write triggers, retrieval thresholds, forgetting/decay schedules);
   - Fast-weight plasticity step sizes ($\eta_t$), rank budgets, and consolidation filters.
   Candidates MUST follow the evolutionary candidate protocol ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md)) and autonomous scientific research protocol ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)).
2. **Pre-Registration and Paired Statistical Qualification**: Every candidate MUST be pre-registered with a falsifiable hypothesis before measurement and evaluated in paired arms against the frozen incumbent on identical sealed items using exact McNemar testing and Wilson confidence intervals, reporting sample count $n$, confidence interval, $p$-value, checkpoint SHA-256, engine build digest, and host contention telemetry.
3. **Fail-Closed Canary Non-Regression Gates**: Promotion MUST fail closed if a candidate regresses any safety, truthfulness, calibration, latency-budget, or canary task suite ([HIP-0129](./hip-0129-eval-the-judgment-plane.md), [HIP-0210](./hip-0210-safety-evaluation-framework.md)). Only verified net improvements with zero safety regressions MAY be retained; failed candidates are discarded and logged in the Science Ledger.
4. **Immutable Safety Boundary**: Per [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), Neural Hacking actors execute strictly as unprivileged `experimental-model` principals and MUST NOT read sealed benchmark test sets, modify safety classifiers, weaken consent or tenant isolation, alter compute budgets, or mutate promotion gates.

#### 3.4 Infinite Context (Unbounded Stream Processing with Bounded Compute and Memory)

Zen 8 defines **Infinite Context** operationally and falsifiably:

1. **Normative Definition**: Infinite Context means **unbounded stream processing with $O(1)$ per-token active compute and $O(1)$ bounded active working-memory footprint** as stream length $T \to \infty$.
2. **Continuous Consolidation Pipeline**: Tokens entering the stream are processed in a bounded **Sliding Query-Selective Attention (Sliding QSA)** window (Tier 1). As tokens and KV blocks are evicted from the active sliding window, the consolidation path compresses and routes salience-weighted representations into three slower substrates:
   - **Recurrent neural state** (Tier 2) for continuous conversation-horizon tracking;
   - **Session fast weights** $\Delta W_{\text{fast}}$ (Tier 3) for structured abstractions, schemas, and definitions introduced earlier in the session;
   - **Episodic HMEM** (Tier 4) via the learned write controller for discrete facts, decisions, and code symbols requiring persistent indexed retrieval.
3. **Explicit Separation of Retention vs. Exact Recall**: Evaluations of Infinite Context MUST measure and report two distinct metrics separately:
   - **Information Retention**: downstream task accuracy, state tracking, and multi-turn coherence over streams exceeding the Sliding QSA window;
   - **Exact Recall**: verbatim needle retrieval and exact identifier/span recovery at arbitrary past offsets.
4. **Epistemic Constraint**: Bounded-state consolidation is lossy in the information-theoretic limit. **Perfect unlimited verbatim recall remains unproven** and MUST NOT be claimed for Zen 8. Workloads requiring exact verbatim historical recovery MUST pair Zen 8 with indexed external or HMEM exact-span retrieval and report recall degradation curves transparently by stream offset.

A conforming runtime MUST accept successive pages without imposing a
cumulative token ceiling. It MUST account for pinned tokens, retained tensor
storage, event logs, routing, retrieval and work per page. A request limit or
lease expiry MUST produce an explicit pause, checkpoint or failure. Replaying
the entire history each turn violates the resource requirement.

An eviction probe MUST keep the evidence out of the pinned prefix, later
pages and query. Record the eviction position before scoring. Test a changed
rule, unrelated skills and a fresh session. Report peak active bytes, external
storage, latency per page, retention and exact recall at each stream length.
A stable memory curve alone cannot demonstrate learning.

#### 3.5 Adaptive Depth (Dynamic Compute Allocation)

Adaptive Depth allocates recurrent reasoning computation dynamically per token and per problem according to measured difficulty:

1. **Recurrent Depth Extension**: Zen 8 extends Zen 7's recurrent depth parameterization (`zen7_loop_weights.safetensors`) across configurable recurrent blocks so the model can execute $L \in [L_{\min}, L_{\max}]$ latent refinement iterations per decoding step without duplicating static layer weights.
2. **Calibrated Halting**: Each recurrent iteration emits a halting probability $p_{\text{halt}}^{(l)}$ calibrated against downstream correctness (via RLVR and Brier/ECE calibration objectives). Decoding halts early when cumulative confidence crosses the caller's or policy's threshold, subject to an explicit hard ceiling $L_{\max}$ and per-request latency/compute budget.
3. **Learned Memory-Access Gating**: Adaptive Depth couples directly to the HMEM retrieval gate $g_{\text{mem}}(x, h^{(l)}) \in [0, 1]$. Routine low-entropy tokens execute minimal depth with $g_{\text{mem}} \approx 0$ (zero episodic lookup latency), whereas high-entropy, knowledge-intensive, or verification-critical steps expand depth and activate targeted HMEM retrieval selectively.

### 4. Six-Tier Memory Hierarchy

Zen 8 organizes all state across six strictly scoped memory tiers, ordered from fastest/most ephemeral to slowest/most durable:

| Tier | Name | Mechanism | Horizon | Isolation & Authority |
|:-----|:-----|:----------|:--------|:----------------------|
| **Tier 1** | **Working** | Sliding QSA (Query-Selective Attention) | Immediate | Request/turn KV buffer; zeroized on completion |
| **Tier 2** | **Short-term** | Recurrent neural state | Conversation | Session-bound state tensor; never shared across sessions |
| **Tier 3** | **Adaptive** | Fast weights ($\Delta W_{\text{fast}}$, null-space projected) | Session | MVCC `RequestMemoryScope` (`overlay_rev`); zeroized on exit |
| **Tier 4** | **Episodic** | HMEM (`SparseMemoryOverlay` + `MoDEGate::Contextual` + learned write/retrieve/forget controller) | Persistent | Tenant-isolated encrypted store ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md), [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)); `.hmem` format (HIP-1489) |
| **Tier 5** | **Semantic** | Neural edits (AlphaEdit / Woodbury RLS / coupled EngramEdit $\Delta E_j + u v^\top$) | Durable | Content-addressed, signed, reversible overlays over immutable $W_0$ |
| **Tier 6** | **Evolutionary** | Verified recursive improvement (Neural Hacking) | Generations | Fail-closed offline qualification gates ([HIP-0129](./hip-0129-eval-the-judgment-plane.md), [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md), [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) |

#### 4.1 Mapping to HIP-1488 Continuous Learning Levels

The Six-Tier Memory Hierarchy refines [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) §1 inside the Zen 8 neural runtime without weakening any tenant-isolation, consent, or safety invariant:

- Tiers 1–3 refine HIP-1488 Level 1 (Working Memory) into explicit immediate attention, conversation recurrent state, and session fast weights.
- Tier 4 realizes HIP-1488 Level 2 (Persistent Memory / Hierarchical Memory, `HMEM`) and serves Kai-governed Level 3 Semantic Skills ([HIP-1332](./hip-1332-kai-the-decision-model.md)) via a learned write/retrieve/forget controller.
- Tier 5 realizes HIP-1488 Level 4 (Durable Sparse Weight Consolidation) via provably bounded neural edits.
- Tier 6 realizes HIP-1488 Level 5 (Bounded Recursive Improvement) under the Immutable Safety Boundary.

#### 4.2 Learned HMEM Write / Retrieve / Forget Controller

Motivated directly by the Zen 7 always-on HMEM counterexample (§7.1.2), Tier 4 MUST NOT operate in unconditional always-on mode during default inference. The Tier 4 controller comprises three learned gates trained with RLVR and verified latency-penalized objectives:

1. **Retrieve Gate ($g_{\text{ret}} \in [0, 1]$)**: Invokes `SparseMemoryOverlay` lookup and `MoDEGate::Contextual` blending only when token/step uncertainty or domain signature predicts net utility exceeding latency cost; when $g_{\text{ret}} < \tau_{\text{ret}}$, the engine skips overlay memory reads completely.
2. **Write Gate ($g_{\text{write}} \in [0, 1]$)**: Admits candidate episodic entries only when consent is enabled ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) §2.3), provenance is non-empty, and salience exceeds $\tau_{\text{write}}$.
3. **Forget / Supersession Gate ($g_{\text{forget}}$)**: Decays stale entries and tombstones contradicted records deterministically when Kai or newer verified evidence invalidates prior knowledge.

### 5. Runtime Serving and Isolation Contract (`hanzoai/engine`)

Any runtime claiming Zen 8 Neural MoE conformance MUST enforce the following invariants in `hanzoai/engine` ([HIP-0043](./hip-0043-llm-inference-engine-standard.md)):

1. **Immutable Base Weights**: Base checkpoint tensors (`W_0`, `E_0`) MUST be mapped read-only and verified by SHA-256 checkpoint identity (`/v1/learning/identity` `base_model_sha256`) prior to loading any overlay or fast-weight scope.
2. **Fail-Closed `RequestMemoryScope`**: Every request MUST carry an explicit `RequestMemoryScope` binding `(org, user, project, session_id, overlay_rev, allowed_banks[], plasticity_enabled, max_depth)`. Missing or mismatched scope metadata MUST fail closed rather than falling back to shared memory.
3. **Decode Graph & Prefix Cache Fencing**: Device decode graphs (CUDA/Metal/ROCm) and prefix KV caches MUST key on `(base_model_sha256, overlay_rev, active_fast_weight_rev, depth_mode)` so mutations to fast weights or HMEM overlays invalidate stale graphs deterministically.
4. **Deterministic Replay & Receipt Binding**: Serving receipts for qualified runs MUST record `base_model_sha256`, `engine_build`, `overlay_rev`, `depth_stats` (mean/p95 recurrent iterations), and `hmem_gate_activation_rate`.

### 6. Qualification Gates for Zen 8 and Satori Promotion

No Zen 8 checkpoint or Neural Hacking candidate MAY be promoted from `Candidate` to release without passing all five fail-closed gates:

1. **Subspace Preservation Gate**: Null-space fast-weight and neural-edit updates MUST verify bounded base-subspace drift on held-out general capability probes before and after adaptation.
2. **Selective HMEM Non-Regression Gate**: With the learned HMEM controller enabled, performance MUST match or exceed the HMEM-off baseline across both sparse-knowledge suites AND dense structured-reasoning suites (closing the Zen 7 Grid regression in §7.1.2) while keeping wall-time overhead within the declared latency budget.
3. **Adaptive Depth Efficiency Gate**: Dynamic halting MUST demonstrate Pareto dominance over fixed-depth execution (strictly lower average FLOPs/latency at equal accuracy, or strictly higher accuracy at equal compute budget) on paired frozen tasks.
4. **Long-Stream Retention vs. Recall Gate**: Infinite Context claims MUST publish paired curves reporting (a) information retention and (b) exact verbatim recall across stream lengths exceeding `4x`, `16x`, and `64x` the Sliding QSA window, with constant measured active memory footprint.
5. **Decontamination & Sealed-Test Gate**: Every training and adaptation shard MUST pass 13-gram and embedding decontamination against all sealed evaluation splits; receipts containing sealed test items remain private (`trainable: false`).

### 7. Grounded Empirical Baseline

This section strictly separates **verified Zen 7 measurements** from **unshipped Zen 8 and Satori targets**. All unreceipted external benchmark claims are excluded by rule ([HIP-0039](./hip-0039-zen-model-architecture.md) §3.6).

#### 7.1 Zen 7 Measured Foundation (Verified Receipts)

##### 7.1.1 Neural Editing and HMEM Primitives (`hanzoai/engine@main` `74bf64e5b`)

All figures below are verified engineering measurements from `hanzoai/engine@main` commit `74bf64e5b`:

| Primitive / Verification | Measured Receipt (`hanzoai/engine@main` `74bf64e5b`) | Role in Zen 8 Neural MoE |
|:-------------------------|:-----------------------------------------------------|:-------------------------|
| AlphaEdit null-space projection | `0.000000` preserved-subspace drift | Tier 3 & Tier 5 catastrophic-forgetting bound ($P_0$) |
| Woodbury / RLS incremental update | `0.186 ms/fact`; matches batch Ridge to `3.56e-13` | Tier 3 online plasticity & Tier 5 incremental compilation |
| Coupled dual edit ($\Delta E_j + u v^\top$) | `8.11e-15` target residual; `6.64e-17` base drift | Tier 5 gate-aware EngramEdit |
| Int4 HMEM compiled bank scale | `82.75 MB` Int4 for `100,000` compiled facts in `4.36s`; `0.000000%` hash collisions | Tier 4 compact episodic memory substrate |
| Rust overlay verification suite | `19/19` Rust overlay tests passing | MVCC `SparseMemoryOverlay` & `MoDEGate::Contextual` correctness |

##### 7.1.2 Honest Zen 7 Counterexample: Always-On HMEM Internal Terminal Evaluation

An internal Zen 7 terminal evaluation compared HMEM disabled against unconditional always-on HMEM injection:

| Metric (Zen 7 Internal Terminal Suite) | HMEM Off (Baseline) | Always-On HMEM | Delta |
|:---------------------------------------|:--------------------|:---------------|:------|
| Frontier subset | `9 / 10` | `10 / 10` | `+1` task solved |
| Grid subset | `6 / 6` | `4 / 6` | `-2` tasks regressed |
| Total wall time | `898s` | `1,365s` | `+467s` (`+52.0%` latency) |

**Architectural takeaway**: Always-on HMEM helps knowledge-sparse Frontier tasks (`9→10/10`) but interferes with dense structured-reasoning Grid tasks (`6→4/6`) and imposes a `52%` wall-time tax (`898s → 1,365s`). This counterexample is the direct empirical motivation for Zen 8's **learned HMEM write/retrieve/forget controller** (§4.2) and **Adaptive Depth memory-access gating** (§3.5): episodic memory MUST be consulted selectively only when predicted net gain exceeds interference and latency risk.

#### 7.2 Zen 8 and Satori-1 Architectural Targets (Unshipped)

The following components are specified in this HIP as **architectural specifications** and carry **no shipped Zen 8 or Satori-1 checkpoint receipts** as of `2026-12-20`:

- End-to-end trained **Zen 8 Neural MoE** weights (not open-sourced yet; staged Research Preview via Hanzo's Satori product on `hanzo.ai` with Kai + Nio safeguards, planned eventual open release under Zen LM / Zoo Labs Foundation) with native inference-time fast-weight plasticity ($\Delta W_{\text{fast}}$) and learned Tier 4 write/retrieve/forget controllers;
- Calibrated **Adaptive Depth** halting over recurrent depth layers paired with learned memory-access gating ($g_{\text{mem}}$);
- Autonomous **Neural Hacking** loops qualifying routing, depth, and controller mutations over multi-generation evolutionary cycles;
- **Satori-1** Recursive Latent Architecture checkpoints (proprietary to Hanzo AI, served exclusively through Hanzo's Satori product on `hanzo.ai` with Kai + Nio safeguards to enterprise customers and trusted research partners).

No documentation, catalog, or model card MAY cite this HIP as proof that Zen 8 or Satori-1 checkpoints are trained, benchmarked, or live on `/v1/models` ([HIP-0039](./hip-0039-zen-model-architecture.md) §2.2).

## Ecosystem Integration & Cross-References

Zen 8 Neural MoE composes directly with three companion Hanzo protocol standards:

1. **HIP-1489 (Programmable Memory Banks `.hmem` & Universal `Market.sol` Economy)**: Defines the canonical `.hmem` v1 binary container, `contentSha256` / `baseModelSha256` cryptographic binding, `RequestMemoryScope` MVCC serving contract, and Hanzo L1 (`chainID 36963`) settlement on the single unified `Market.sol` contract (`assetKind = keccak256("hmem")`). Zen 8 Tier 4 (Episodic HMEM) and Tier 5 (Neural Edits) load, meter, and compose `.hmem` banks natively without per-asset custom contracts.
2. **HIP-1490 (Open Intelligence Standard — OIP)**: Defines the open interoperability, verifiable receipt, and conformance framework for open-weight models, portable memory artifacts, and independent evaluation replication. Every Zen 8 release artifact, `.hmem` bank, and Neural Hacking qualification receipt MUST conform to OIP verification schemas.
3. **[HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) (`$SI` Governance Token Stack)**: Establishes the dual-token separation across Hanzo L1 (`36963`) where `$AI` settles compute and `.hmem` metering while `$SI` (`veSI` -> `Governor` -> `Timelock`) governs protocol parameters, verified curation badges for public `.hmem` banks, emergency freezing of poisoned memory artifacts, and DAO treasury allocation.

## Security Considerations

- **Poisoned Memory & Plasticity Injection**: Untrusted prompt input could attempt to write adversarial associations into session fast weights (Tier 3) or persistent HMEM (Tier 4). Session fast weights MUST remain strictly isolated per `RequestMemoryScope` and zeroized on session exit; persistent Tier 4 writes MUST require explicit consent, provenance tagging, secret/PII scrubbing, and Kai conflict/invalidation enforcement ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)).
- **Catastrophic Forgetting & Silent Drift**: Unprojected online weight edits degrade base reasoning and safety alignment. Null-space projection ($P_0$) and reversible delta composition over immutable $W_0$ guarantee instantaneous rollback to clean base behavior.
- **Reward Hacking in Neural Hacking**: Autonomous self-modification (Tier 6) MUST NOT access sealed evaluation splits or modify safety classifiers, consent controls, or promotion gates. Qualification runs on independent evaluators with commit-bound receipts and fail-closed non-regression gates ([HIP-0129](./hip-0129-eval-the-judgment-plane.md), [HIP-0210](./hip-0210-safety-evaluation-framework.md)).
- **Side-Channel Leakage via Shared Graphs or Caches**: Sharing CUDA/Metal/ROCm decode graphs or prefix KV caches across differing `overlay_rev` or tenant scopes leaks private memory state. Graph and cache keys MUST include full scope and revision digests (§5).
- **Post-Quantum Artifact Integrity**: Signed `.hmem` banks, `.hmempkg` checkpoints, and governance actions affecting shared memory curation MUST use post-quantum `ML-DSA-65` signatures per [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) and [HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md).

## Rationale

- **Why separate Fast Weights (Tier 3), HMEM (Tier 4), and Neural Edits (Tier 5)?** Each timescale carries different isolation, capacity, and verification properties. Session fast weights need sub-millisecond reversible updates and zero cross-session persistence; episodic HMEM needs high-capacity compact Int4 indexing (`100,000` facts in `82.75 MB`) with learned selective gating; durable neural edits need offline qualification and cryptographic provenance before serving across sessions.
- **Why define Infinite Context operationally instead of claiming lossless recall?** Conflating bounded-compute stream processing with perfect verbatim memory produces unfalsifiable marketing claims. Separating stream-horizon retention from exact verbatim recall makes the architecture scientifically testable and guides callers to attach exact-span HMEM indices when verbatim recovery is required.
- **Why include the Zen 7 always-on HMEM counterexample in a normative spec?** Recording the `Grid 6→4/6` regression and `898s → 1,365s` wall-time penalty directly in the specification anchors why learned memory-access gating and non-regression qualification gates are mandatory RFC 2119 requirements rather than optional optimizations.

## Backwards Compatibility

- **Zen 6 & Zen 7 Checkpoints**: Existing Zen 6 ([HIP-0904](./hip-0904-zen6.md)) and Zen 7 ([HIP-0039](./hip-0039-zen-model-architecture.md) §4.1) weights continue to execute unchanged on `hanzoai/engine` with `plasticity_enabled = false` and optional HMEM overlays.
- **Loop Weights & Overlays**: Zen 8's Adaptive Depth extends `zen7_loop_weights.safetensors` and Zen 8's Tier 4/5 memory overlays remain wire-compatible with `.hmem` v1 (HIP-1489) and `.hmempkg` v2 ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)).
- **API Surface**: `/v1/` OpenAI-compatible inference endpoints and `/v1/learning` control-plane endpoints remain backwards compatible; adaptive depth and plasticity budgets are exposed as optional scoped parameters with default-off consent for persistent writes.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0039: Zen — The Open-Weight Generative Family](./hip-0039-zen-model-architecture.md)
- [HIP-0043: LLM Inference Engine Standard](./hip-0043-llm-inference-engine-standard.md)
- [HIP-0118: SuperAdmin and Tenant Isolation Model](./hip-0118-superadmin-and-tenant-isolation-model.md)
- [HIP-0129: Eval — The Judgment Plane](./hip-0129-eval-the-judgment-plane.md)
- [HIP-0200: Responsible AI Principles](./hip-0200-responsible-ai-principles.md)
- [HIP-0210: Safety Evaluation Framework](./hip-0210-safety-evaluation-framework.md)
- [HIP-0904: Zen6 — Dense, Flash and Nano Checkpoints](./hip-0904-zen6.md)
- [HIP-1332: Kai — The Decision Model](./hip-1332-kai-the-decision-model.md)
- [HIP-1401: Evolutionary Candidate and Population Protocol](./hip-1401-evolutionary-candidate-and-population-protocol.md)
- [HIP-1403: Autonomous Scientific Research Protocol](./hip-1403-autonomous-scientific-research-protocol.md)
- [HIP-1476: Unified Rust Agent Runtime, Shell-First Execution, and Zen 7 Native Weights](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md)
- [HIP-1480: Hanzo Governance Token Stack - AI, sAI, SI, xSI, veSI and K](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md)
- [HIP-1488: Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)
- HIP-1489: Programmable Memory Banks (`.hmem`) and Decentralized Marketplace (`Market.sol`, `assetKind = keccak256("hmem")`)
- HIP-1490: Open Intelligence Standard (OIP)
- `hanzoai/engine@main` commit `74bf64e5b` (AlphaEdit, Woodbury/RLS, coupled EngramEdit, Int4 HMEM bank, and Rust overlay verification receipts)
- [Zen 7: Open-Weight 35B-A3B Mixture-of-Experts with Configurable Recurrent Depth, Ternary/NVFP4 Quantization, and Dense-Only Alignment](https://papers.hanzo.ai/pdfs/zen7.pdf)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
