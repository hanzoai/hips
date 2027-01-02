---
hip: 1658
title: "Koan (公案) — Block-Diffusion Parallel Drafting and Autoregressive Verification"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2027-01-02
requires: HIP-0039, HIP-0043, HIP-0311, HIP-0511, HIP-1491, HIP-1520, HIP-1521, HIP-1657
---

# HIP-1658: Koan (公案) — Block-Diffusion Parallel Drafting and Autoregressive Verification

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1658` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Factory Research Lane & Repository:** `zen8-koan` · `hanzoai/koan` (`git@git.hanzo.zt:hanzoai/koan.git`, dual `Apache-2.0 OR MIT`)
> - **Engine Runtime Substrate:** `hanzoai/engine` (`SpeculativeProposer::propose_with_hidden_batch`, `HiddenPrefixCapture`, and **Koku** [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) `KvCache::Shared`)
> - **Unified Zen 8 Stack:** **Sho** perceives (under **Jin**, [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md)) · **Enso** routes ([HIP-0510](./hip-0510-enso-learned-router.md)) · **HMEM** remembers ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) · **Jin** reasons ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) · **Hannya** specializes in scientific & mathematical intelligence ([HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md)) · **Kai** decides ([HIP-1332](./hip-1332-kai-the-decision-model.md)) · **Koan** accelerates generation (`HIP-1658`) · **Satori** learns ([HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)) · **Koku** provides shared global KV & memory infrastructure ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) · **Sekai** models the world ([HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md)) · **Zen** unifies them ([HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md))

## Abstract

This specification defines **Koan** (公案, *transformative inquiry*), the **block-diffusion parallel drafting and exact autoregressive verification** decoding architecture for **Zen 8** ([HIP-1491](./hip-1491-zen8-neural-moe.md)) inside `hanzoai/engine` ([HIP-0043](./hip-0043-llm-inference-engine-standard.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md)).

Autoregressive decoding is memory-bandwidth bound: generating one token per forward pass loads the entire active expert parameter footprint for a single output symbol. Koan breaks this serial bottleneck **without changing the exact target output distribution** by coupling:

1. **Shared-Backbone Block-Diffusion Drafting (§1):** A lightweight masked-diffusion drafting module conditioned on captured backbone hidden states (`HiddenPrefixCapture`) that denoises a $B$-token candidate block ($B \in \{8, 16, 32\}$) in $K \ll B$ parallel denoising steps with bidirectional intra-block attention and causal prefix conditioning over **Koku** shared donor KV ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)).
2. **Exact Single-Pass Autoregressive Verification (§2):** One batched target forward pass over the $B$-token draft block computes exact target conditional distributions $p_{\text{target}}(x_{t+i} \mid x_{<t+i})$ and executes lossless rejection sampling (exact greedy equivalence at temperature $T = 0$ and exact distribution preservation at $T > 0$).
3. **Engine Integration Contracts (§3):** Reusing `SpeculativeProposer::propose_with_hidden_batch`, `HiddenPrefixCapture`, and **Koku** `KvCache::Shared` transactional rollback so rejected draft tokens leave zero residue in global donor KV pages or GDN linear-recurrence states.

### Epistemic Discipline and Operational Status (HIP-0311 / HIP-0511)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-0511](./hip-0511-model-families.md), Koan distinguishes exact mathematical distribution preservation from unmeasured wall-clock speedup claims:

| Layer / Obligation | Anchor | Status | Exact Scope and Caveats |
| :--- | :--- | :--- | :--- |
| **Lossless Verification Theorem** | This HIP (§2.2) | **Analytical invariant** | Exact rejection-sampling identity guaranteeing zero distributional drift relative to the autoregressive target model for any valid draft distribution $q$. |
| **Engine Speculative Proposer Substrate** | `hanzoai/engine` (`SpeculativeProposer::propose_with_hidden_batch`, `HiddenPrefixCapture`) | **Partial / Staged** | Pure-Rust hidden-state capture and batched speculative proposal traits exist in `hanzoai/engine`; block-diffusion denoising kernel integration is staged. |
| **End-to-End Speedup & Acceptance Length** | `hanzoai/koan` + [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) | **OPEN (falsifiable)** | Sustained tokens/sec speedup, mean accepted length $\bar{\tau}$, and energy-per-token gains across coding, math ([HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md)), and long-context workloads remain open falsifiable obligations pending signed Science Ledger receipts. |

## Motivation

Modern sparse hybrid MoE models execute far below peak accelerator compute during token-by-token generation:

1. **Decode Bandwidth Wall:** Reading `3B` active parameters per token at `1` token per pass achieves `< 5%` arithmetic intensity on modern GPUs and Apple Silicon unified memory, whereas evaluating a `16`-token verification batch has nearly the same latency as evaluating `1` token.
2. **Limits of Serial Autoregressive Draft Models:** Conventional speculative decoding pairs the target model with a separate smaller autoregressive drafter, which still drafts serially token-by-token, incurs separate KV cache memory, and suffers vocabulary/representation mismatch when context exceeds 64K tokens.
3. **Why Block-Diffusion Inside One Shared Backbone:** Discrete masked block diffusion drafts all $B$ positions simultaneously in $K$ parallel steps (typically $K \in \{2, 3, 4\}$) directly conditioned on the target model's own `HiddenPrefixCapture` representations and **Koku** shared donor KV ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)), eliminating duplicate KV memory and aligning draft semantics with the target backbone.
4. **Zero-Drift Guarantee:** Unlike standalone pure-diffusion language models that trade off token coherence or require heavy remasking heuristics, Koan's autoregressive verification pass guarantees **100% lossless target distribution equivalence** — if a draft block has low confidence, the verifier cleanly accepts the longest valid prefix and appends the exact target bonus token.

```text
Verified Prefix x_{1..t}   ---> [Koku Shared Donor KV (HIP-1657)]
                           ---> [HiddenPrefixCapture: h_t]
                                          |
                                          v
              +-------------------------------------------------------+
              | Koan Block-Diffusion Drafter (B tokens, K steps)      |
              |  Start: [MASK, MASK, ..., MASK] (length B)            |
              |  Causal attention to Koku Donor KV + Bidirectional    |
              |  intra-block denoising -> Draft Block d_{1..B}, q_i   |
              +-------------------------------------------------------+
                                          |
                                          v (`propose_with_hidden_batch`)
              +-------------------------------------------------------+
              | Target Zen 8 Single-Pass Verification (1 forward)     |
              |  Compute exact p_target(x_{t+i} | x_{<t+i}) for i=1..B|
              |  Lossless rejection sampling -> accept tau in [0..B]  |
              |  + exact bonus token x_{t+tau+1}                      |
              +-------------------------------------------------------+
                                          |
                                          v
              Commit tau+1 tokens to Koku Donor KV & GDN State Snapshot
              (Roll back rejected positions t+tau+2..t+B cleanly)
```

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

### 1. Shared-Backbone Block-Diffusion Drafting Architecture

#### 1.1 Block Masking and Attention Pattern

For a verified prefix of length $t$ and block size $B \in \{8, 16, 32\}$:

- The drafter initializes a masked token block $y^{(0)} = [\texttt{MASK}]^B$ positioned at sequence indices $[t+1, t+B]$.
- Attention inside the drafter MUST enforce a **semi-causal block mask**:
  - Every token in the draft block attends causally to all verified prefix positions $[1, t]$ by reading **Koku** `KvCache::Shared` donor pages ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) without duplicating prefix KV state.
  - Positions within the active draft block $[t+1, t+B]$ attend bidirectionally to each other across denoising steps $k = 1 \dots K$.
  - Prefix positions $[1, t]$ MUST NEVER attend forward into the unverified draft block.

#### 1.2 Hidden-State Conditioning and Iterative Denoising Schedule

The drafter MUST consume the last verified hidden state $h_t$ exported via `HiddenPrefixCapture`:

1. **Step Budget:** At each denoising iteration $k \in \{1, \dots, K\}$ (default $K \le 4$), the drafter predicts categorical logits over remaining masked positions, computes per-position confidence scores, and unmasks the top-$m_k$ highest-confidence positions (or all positions exceeding adaptive confidence threshold $\gamma_k$) while recording exact proposal probabilities $q_i(d_i)$ for every drafted position $i \in \{1, \dots, B\}$.
2. **Adaptive Early Exit:** If every position in the block exceeds confidence threshold $\gamma_{\text{exit}}$ prior to step $K$, the drafter MAY terminate denoising early and hand the block immediately to target verification.
3. **Training Objective (Draft Head Alignment):** The block-diffusion drafter MUST be trained on masked block corruption over target-model teacher rollouts (KL + masked cross-entropy loss conditioned on frozen target `HiddenPrefixCapture` states) so base target weights remain 100% invariant.

### 2. Exact Single-Pass Autoregressive Verification

#### 2.1 Batched Target Pass

Given a drafted candidate sequence $d_1, \dots, d_B$, the target Zen 8 backbone executes **one batched causal forward pass** over $[d_1, \dots, d_B]$ conditioned on the verified prefix state at position $t$, producing exact target distributions $p_1, \dots, p_{B+1}$ where $p_i = p_{\text{target}}(\cdot \mid x_{1..t}, d_{1..i-1})$.

#### 2.2 Lossless Rejection-Sampling Contract

Conforming verifiers MUST implement exact sequential verification over $i = 1 \dots B$:

- **Greedy Decoding ($T = 0$):** Accept $d_i$ if and only if $d_i = \arg\max_v p_i(v)$. At the first mismatch $i^*$, emit $\arg\max_v p_{i^*}(v)$ and stop. If all $B$ tokens match, emit bonus token $\arg\max_v p_{B+1}(v)$.
- **Stochastic Decoding ($T > 0$):** Given proposal probability $q_i(d_i)$ and target probability $p_i(d_i)$:
  1. Draw $u_i \sim \mathrm{Uniform}(0, 1)$ from a deterministic per-request PRNG stream.
  2. Accept $d_i$ if $u_i \le \min\!\bigl(1,\; p_i(d_i) / q_i(d_i)\bigr)$.
  3. On the first rejection at index $i^*$, sample the replacement token from the exact normalized residual distribution:
     $$p'_{i^*}(v) = \frac{\max\!\bigl(0,\; p_{i^*}(v) - q_{i^*}(v)\bigr)}{\sum_{w} \max\!\bigl(0,\; p_{i^*}(w) - q_{i^*}(w)\bigr)}$$
     and discard $d_{i^*+1..B}$.
  4. If all $B$ tokens are accepted, sample the bonus token directly from $p_{B+1}$.

Every verification step MUST therefore commit at least `1` token and at most `B + 1` tokens while preserving the exact mathematical distribution of standard autoregressive decoding.

### 3. Pure-Rust Engine Integration and Transactional State Rollback

Conforming `hanzoai/engine` implementations MUST integrate Koan through three existing/extended runtime contracts:

1. **`HiddenPrefixCapture`:** Zero-copy capture of the verified target backbone's final-layer hidden state $h_t$ at commit boundaries without extra device-to-host synchronization.
2. **`SpeculativeProposer::propose_with_hidden_batch`:** Pure-Rust trait implementation driving batched block-diffusion denoising across concurrent requests in a continuous-batching scheduler, returning `(draft_tokens[B], draft_probs[B])`.
3. **Transactional Rollback on Hybrid Koku + GDN State:** Because Zen 8 combines Koku global donor KV ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) with 30 GDN linear-recurrence layers, verifying $B$ tokens MUST snapshot the GDN recurrent state checkpoint at verified position $t$ (or commit incrementally only up to accepted index $t + \tau + 1$) and truncate rejected Koku donor KV slots $[t + \tau + 2, t + B]$ atomically. No rejected draft token MAY ever remain visible in subsequent attention or recurrent states.

### 4. Qualification and Verification Gates

Promotion of a Koan drafter requires signed Science Ledger receipts ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) verifying:

1. **Bit-Exact Greedy Equivalence ($T = 0$):** Across `n >= 100` diverse prompts (code, math, long-context retrieval), Koan greedy outputs MUST match standard autoregressive decoding **token-for-token with 0 divergences**.
2. **Stochastic Distribution Parity ($T > 0$):** Two-sample statistical goodness-of-fit tests on token log-likelihoods and task accuracy MUST show zero statistically significant drift from standard autoregressive sampling.
3. **Rollback Integrity Test:** Deliberate adversarial draft corruption (0% acceptance) MUST produce identical KV/GDN states and identical output tokens to unassisted autoregressive decoding.
4. **Net Wall-Clock Speedup Gate:** Measured end-to-end throughput (`tok/s`) and `p50`/`p95` inter-token latency MUST demonstrate a statistically verified net speedup (`n >= 12` confirmatory tasks) after accounting for drafter compute and rollback overhead.

## Rationale

- **Why block diffusion + autoregressive verification instead of unconstrained diffusion decoding:** Unconstrained discrete diffusion struggles with exact syntax, compiler invariants, and formal proofs ([HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md)). Coupling parallel block-diffusion drafting with exact autoregressive verification captures parallel hardware utilization while guaranteeing 100% lossless target quality.
- **Why reuse `HiddenPrefixCapture` and Koku `KvCache::Shared`:** Sharing the target backbone's prefix representations and donor KV pages eliminates separate drafter KV budgets and keeps multi-tenant memory strictly bounded.

## Security Considerations

1. **Zero Output-Integrity Compromise:** Lossless rejection sampling ensures that a compromised or degraded drafter can only reduce throughput (lower acceptance rate $\bar{\tau}$) and can NEVER cause the target model to emit out-of-distribution or policy-bypassing tokens.
2. **Deterministic Fallback Under Latency Budget:** If observed rolling acceptance length falls below the break-even threshold ($\bar{\tau} < \tau_{\min}$), the runtime scheduler MUST automatically bypass Koan drafting for that request and fall back cleanly to standard autoregressive decoding, preventing adversarial slowdown attacks.
3. **Strict Request-Scoped PRNG Isolation:** Rejection-sampling random streams MUST be scoped strictly per request and MUST NOT share mutable global RNG state across tenants.

## References

- [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) — Jin: Predictive Latent State and Bounded One-Step Dynamics
- [HIP-0039](./hip-0039-zen-model-architecture.md) — Zen Model Architecture
- [HIP-0043](./hip-0043-llm-inference-engine-standard.md) — LLM Inference Engine Standard
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index and RSI Benchmark Standard
- [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md) — Satori-1 Recursive Latent Architecture
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso Learned Router
- [HIP-0511](./hip-0511-model-families.md) — Model Families
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai: The Decision Model
- [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) — Programmable Memory Banks (`.hmem`) and Marketplace
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8: Neural Mixture of Experts (Neural MoE) Architecture
- [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) — HMEM Pure-PQ Provenance, Verbatim Quote Gate, and MIF 1.0
- [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md) — Satori: Unified Cognitive Architecture Interface
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence
- [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) — Witnessed ML Engine and Five-Family Model Runtime Architecture
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites and Science Ledger Receipts
- [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) — Koku: Shared Global KV Cache, Dual-Subspace Adapters, and Long-Context Memory Infrastructure
- [HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md) — Hannya: Scientific and Mathematical Intelligence
- [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md) — Sho: Full-Duplex Multimodal Perception for Jin
- [HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md) — Sekai: Predictive and Generative World Models

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
