---
hip: 1657
title: "Koku (虚空) — Shared Global KV Cache, Dual-Subspace Adapters, and Long-Context Memory Infrastructure"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2027-01-02
requires: HIP-0039, HIP-0043, HIP-0311, HIP-0511, HIP-1488, HIP-1489, HIP-1491, HIP-1493, HIP-1520, HIP-1521
---

# HIP-1657: Koku (虚空) — Shared Global KV Cache, Dual-Subspace Adapters, and Long-Context Memory Infrastructure

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1657` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Factory Research Lane & Repository:** `zen8-koku` · `hanzoai/koku` (`git@git.hanzo.zt:hanzoai/koku.git`, dual `Apache-2.0 OR MIT`)
> - **Engine Runtime Substrate:** `hanzoai/engine` (`KvCache::Shared`, `PagedAttention::forward_donor_cache`, `zen7_share` online-softmax merge, `HybridResidencyPolicy`)
> - **Unified Zen 8 Stack:** **Sho** perceives (under **Jin**, [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md)) · **Enso** routes ([HIP-0510](./hip-0510-enso-learned-router.md)) · **HMEM** remembers ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) · **Jin** reasons ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) · **Hannya** specializes in scientific & mathematical intelligence ([HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md)) · **Kai** decides ([HIP-1332](./hip-1332-kai-the-decision-model.md)) · **Koan** accelerates generation ([HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md)) · **Satori** learns ([HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)) · **Koku** provides shared global KV & memory infrastructure (`HIP-1657`) · **Sekai** models the world ([HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md)) · **Zen** unifies them ([HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md))

## Abstract

This specification defines **Koku** (虚空, *boundless space*), the shared global Key-Value (KV) cache, dual-subspace projection, zero-initialized residual adapter, and long-context memory residency standard for **Zen 8 Neural MoE** ([HIP-1491](./hip-1491-zen8-neural-moe.md)) and its pure-Rust inference substrate in `hanzoai/engine` ([HIP-0043](./hip-0043-llm-inference-engine-standard.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md)).

On hybrid attention + linear-recurrence backbones such as the 40-layer Zen 35B-A3B class (10 global full-attention layers interleaved with 30 gated delta-network linear layers), global KV cache allocation dominates serving memory at 128K–1M+ token horizons. Koku replaces per-layer redundant global KV materialization with a **single canonical donor KV bank** shared across the remaining consumer global-attention layers via:

1. **Cross-Layer Donor-Consumer KV Sharing (§1):** Designating 1 canonical donor layer and 9 consumer global-attention layers, yielding an exact **10x reduction in global KV footprint** (`20.0 GiB -> 2.0 GiB` in BF16, `1.0 GiB` in FP8, `0.5625 GiB` in Q4 at `1,048,576` tokens per sequence).
2. **Dual-Subspace Consumer Projections and Rank-128 Zero-Gate Residual Adapters (§2):** Preserving layer-specific representational geometry without mutating the shared donor buffer by pairing low-rank dual-subspace key/value rotations with zero-initialized gated rank-128 residual adapters.
3. **Bounded Local Scratchpad with Online-Softmax Merge (§3):** Combining the global donor KV bank with a fixed-horizon sliding local scratchpad per consumer layer via numerically exact single-pass online-softmax log-sum-exp merging (`zen7_share`).
4. **Engine Runtime and Residency Contracts (§4):** Binding `KvCache::Shared`, `PagedAttention::forward_donor_cache`, and `HybridResidencyPolicy` to NVMe-mapped `HMEM` / `PLEWIT01` tiers ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md)) with strict zero-copy isolation across concurrent requests.

### Epistemic Discipline and Operational Status (HIP-0311 / HIP-0511)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-0511](./hip-0511-model-families.md), Koku strictly separates deterministic memory-accounting invariants and engine runtime hooks from empirical long-context accuracy claims:

| Layer / Obligation | Anchor | Status | Exact Scope and Caveats |
| :--- | :--- | :--- | :--- |
| **Exact Global KV Footprint Math** | This HIP (§1.2) | **Analytical invariant** | Deterministic byte accounting for 40-layer hybrid 35B-A3B geometry (`10` global + `30` GDN layers) across BF16, FP8, and Q4 storage formats. |
| **Engine Shared-Cache Runtime Hooks** | `hanzoai/engine` (`KvCache::Shared`, `PagedAttention::forward_donor_cache`, `zen7_share`, `HybridResidencyPolicy`) | **Partial / Staged** | Pure-Rust paged cache residency and online-softmax merge interfaces specified here and integrated incrementally in `hanzoai/engine`. |
| **Long-Context Recall Parity (128K–1M)** | `hanzoai/koku` + [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) | **OPEN (falsifiable)** | Zero-degradation recall parity of 1-donor/9-consumer + rank-128 dual-subspace adapters against uncompressed 10-layer global KV at 1M context remains an open falsifiable obligation pending signed Science Ledger receipts. |

## Motivation

Hybrid architectures combining linear-time gated delta-network (GDN) layers with periodic full-attention layers already reduce KV pressure compared to dense full-attention transformers, yet global KV memory remains the binding constraint for agentic, repository-scale, and world-model workloads:

1. **Quadratic-Memory Bottleneck at 1M Context:** Even with only 10 global-attention layers out of 40, storing full BF16 KV tensors for a single 1M-token sequence requires `20.0 GiB` of accelerator HBM, restricting multi-tenant concurrency and starving room for speculative drafting ([HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md)) and world-state latent history ([HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md)).
2. **Naive Cross-Layer KV Sharing Degrades Precision:** Directly aliasing raw donor keys and values across deeper layers without subspace adaptation causes head-specialization collapse on multi-hop needle retrieval and code-dependency tracing.
3. **Recency-Critical Local Tokens Need Exact Uncompressed Attention:** Recent tokens within a bounded local window carry high syntactic and state-transition specificity; fusing a bounded local scratchpad with the shared global donor bank via exact online-softmax merge recovers local fidelity at constant `O(W_local)` memory.
4. **Unified Infrastructure Across Zen 8 Lanes:** Both **Koan** parallel block-diffusion drafting ([HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md)) and **Sekai** historical latent world memory ([HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md)) depend on a single, deterministic, tenant-isolated global KV and residency plane rather than bespoke memory managers.

```text
Input Stream x_t (up to 1M+ tokens, bounded active HBM)
   |
   +--> [30 GDN Linear-Recurrence Layers]  (O(1) recurrent state per layer)
   |
   +--> [Global Layer L_donor (1 of 10)]   ---> Writes Canonical Shared KV Bank
   |                                            (2.0 GiB BF16 / 1.0 GiB FP8 / 0.5625 GiB Q4 @ 1M)
   |
   +--> [Global Consumer Layers L_c (9 of 10)]
          |
          +--> Dual-Subspace Q/K/V Projection + Rank-128 Zero-Gate Residual Adapter
          +--> Read-Only Donor Paged KV (`PagedAttention::forward_donor_cache`)
          +--> Bounded Local Scratchpad (window W_local, O(1) HBM)
          |
          v
        Exact Single-Pass Online-Softmax Merge (`zen7_share`)
          |
          v
        HybridResidencyPolicy (HBM Hot -> Host RAM Warm -> HMEM / PLEWIT01 NVMe Cold)
```

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

### 1. Cross-Layer Donor-Consumer Topology and Memory Accounting

#### 1.1 Hybrid 40-Layer Topology (35B-A3B Reference Class)

For the reference 40-layer hybrid Zen architecture consisting of 30 GDN linear-recurrence layers and 10 global-attention layers $\mathcal{G} = \{g_0, g_1, \dots, g_9\}$:

- Exactly **one** designated layer $g_{\text{donor}} \in \mathcal{G}$ MUST materialize and maintain the canonical long-horizon global KV bank $(K_{\text{donor}}, V_{\text{donor}})$ in paged device memory (`KvCache::Shared`).
- The remaining **nine** global-attention layers $g_c \in \mathcal{G} \setminus \{g_{\text{donor}}\}$ operate as **consumer layers** that read $(K_{\text{donor}}, V_{\text{donor}})$ without allocating duplicate long-horizon KV pages.
- Every global layer configuration MUST declare `donor_layer_id`, `consumer_layer_ids[]`, `local_scratchpad_window`, and `kv_quant_format` explicitly in model config metadata; silent fallback to unshared per-layer allocation MUST NOT occur when `KvCache::Shared` is requested.

#### 1.2 Exact 10x Global KV Reduction Accounting (1M Context Reference)

With $n_{\text{kv}} = 2$ KV heads, $d_h = 256$ head dimension, and sequence length $L = 1{,}048{,}576$ ($2^{20}$ tokens), one global-attention layer's uncompressed KV state per token holds $2 \times n_{\text{kv}} \times d_h = 1{,}024$ scalar elements:

| Storage Regime | Bits / Element (incl. scale overhead) | 10 Unshared Global Layers @ 1M | Koku 1-Donor + 9-Consumer @ 1M | Exact Reduction |
| :--- | :--- | :--- | :--- | :--- |
| **BF16** | `16 bits` (`2.0 B`) | `20.0 GiB` | **`2.0 GiB`** | **`10.0x`** |
| **FP8 (E4M3)** | `8 bits` (`1.0 B`) | `10.0 GiB` | **`1.0 GiB`** | **`10.0x`** |
| **Q4 (group-64 + FP16 scale)** | `4.5 bits` (`0.5625 B`) | `5.625 GiB` | **`0.5625 GiB`** | **`10.0x`** |

Consumer local scratchpads add only a constant, sequence-length-independent overhead of $9 \times W_{\text{local}} \times 1{,}024 \times b_{\text{elem}}$ bytes (for example, `18.0 MiB` total across all 9 consumers at $W_{\text{local}} = 1{,}024$ in BF16, `< 1%` of the 2.0 GiB donor bank at 1M context).

### 2. Dual-Subspace Projections and Rank-128 Zero-Gate Residual Adapters

To preserve per-layer head specialization while reading a single shared donor KV bank, each consumer layer $c \in \mathcal{G} \setminus \{g_{\text{donor}}\}$ MUST apply a factorized dual-subspace adaptation path without mutating $(K_{\text{donor}}, V_{\text{donor}})$ in place:

1. **Dual-Subspace Query/Value Alignment:** Consumer queries $Q_c$ are projected into the donor key subspace via an orthogonalized low-rank alignment map $R_c^{(K)} \in \mathbb{R}^{d_h \times d_h}$ (absorbed into query projection at inference so donor keys require zero re-materialization), and attended donor values are mapped back to the consumer output subspace via $R_c^{(V)}$:
   $$\tilde{Q}_c = Q_c R_c^{(K)}, \qquad O_c^{\text{donor}} = \mathrm{Attn}\!\left(\tilde{Q}_c, K_{\text{donor}}, V_{\text{donor}}\right) R_c^{(V)}$$
2. **Rank-128 Zero-Gate Residual Adapter:** Each consumer layer augments the aligned donor representation with a low-rank residual adapter of canonical rank $r = 128$ governed by a scalar learnable gate $\alpha_c$ initialized strictly to zero ($\alpha_c^{(0)} = 0$):
   $$\Delta O_c(h) = \tanh(\alpha_c) \cdot \bigl((h \, U_c) \, V_c\bigr), \qquad U_c \in \mathbb{R}^{d_{\text{model}} \times 128},\; V_c \in \mathbb{R}^{128 \times d_{\text{model}}}$$
   Zero-gate initialization guarantees that at training step $0$ (before Koku fine-tuning), the adapter introduces zero perturbation to base weights and allows smooth staged distillation from a 10-layer uncompressed teacher.
3. **Immutable Donor Invariant:** Consumer forward passes MUST treat $(K_{\text{donor}}, V_{\text{donor}})$ as strictly read-only. Any write to donor KV pages outside $g_{\text{donor}}$ MUST be rejected at compile time by Rust borrow/slice typing.

### 3. Bounded Local Scratchpad and Exact Online-Softmax Merge (`zen7_share`)

Each consumer layer $c$ maintains a bounded ring buffer $(K_c^{\text{loc}}, V_c^{\text{loc}})$ storing the most recent $W_{\text{local}}$ tokens (default $W_{\text{local}} \in \{512, 1024, 2048\}$) in native consumer KV space.

During attention evaluation for query $q_c$, the engine MUST combine the global donor partition ($[0, t - W_{\text{local}})$) and the local scratchpad partition ($[t - W_{\text{local}}, t]$) using numerically exact single-pass online-softmax log-sum-exp merging (`zen7_share`):

```text
Given (m_global, l_global, O_global) from PagedAttention::forward_donor_cache
and   (m_local,  l_local,  O_local)  from bounded local scratchpad attention:

  m_new = max(m_global, m_local)
  w_g   = exp(m_global - m_new) * l_global
  w_l   = exp(m_local  - m_new) * l_local
  O_out = (w_g * O_global + w_l * O_local) / (w_g + w_l)
```

Normative numerical requirements:
1. Log-sum-exp statistics $(m, l)$ MUST be accumulated in `f32` regardless of whether KV storage uses BF16, FP8, or Q4.
2. When `t <= W_local`, the global donor partition is empty and `zen7_share` MUST short-circuit cleanly to local scratchpad output with zero `NaN` propagation.
3. Disjoint token index ranges between donor and local partitions MUST be enforced strictly so no token position is double-counted in the softmax denominator.

### 4. Pure-Rust Engine Runtime Interfaces and Residency Policy

Conforming `hanzoai/engine` runtimes MUST expose four typed Rust interfaces across `CUDA`, `Metal`, `ROCm`, `Vulkan`, and `CPU`:

1. **`KvCache::Shared`:** Paged block-table abstraction storing a single donor block pool referenced by immutable donor handles across all consumer layers, supporting prefix sharing across batched requests and **Koan** speculative verification trees ([HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md)).
2. **`PagedAttention::forward_donor_cache`:** Fused attention kernel consuming read-only donor block tables with consumer query subspace rotation and returning `(O_global, m_global, l_global)` in `f32` accumulators without allocating intermediate `[B, H, L]` score matrices.
3. **`zen7_share` Online-Softmax Merge:** Deterministic merge kernel combining donor and local scratchpad partitions while applying the consumer rank-128 zero-gate residual adapter.
4. **`HybridResidencyPolicy`:** Three-tier deterministic residency manager coordinating:
   - **Tier A (Hot HBM):** Active donor KV pages + consumer local scratchpads + active GDN recurrent states.
   - **Tier B (Warm Host RAM):** Pinned paged donor KV blocks evicted under LRU/prefix-utility budgets for instant DMA restore.
   - **Tier C (Cold NVMe `HMEM` / `PLEWIT01`):** Cryptographically signed (`ML-DSA-65`) zero-VRAM memory-mapped banks ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md)) for session-persistent recall beyond active context residency.

### 5. Qualification and Verification Gates

Before any Koku-enabled Zen 8 checkpoint advances from `Draft` to serving qualification, it MUST emit signed Science Ledger receipts ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) satisfying:

1. **Exact Memory Ceiling Verification:** Measured peak donor + scratchpad HBM at `128K`, `512K`, and `1M` context MUST stay within `<= 1.05x` of the analytical table in §1.2.
2. **Long-Context Recall Parity:** Paired needle-in-a-haystack, multi-hop code reference, and long-document synthesis evaluations (`n >= 12` confirmatory tasks per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)) MUST demonstrate parity within pre-registered tolerance against an uncompressed 10-layer global KV baseline.
3. **Numerical Equivalence of `zen7_share`:** On synthetic identical-KV fixtures, `zen7_share` merged attention MUST match full monolithic `f32` attention within `<= 1e-4` max absolute error.
4. **Prefix-Isolation Fuzzing:** Concurrent multi-tenant requests sharing hardware under `KvCache::Shared` MUST pass zero-cross-tenant-leakage memory-isolation tests.

## Rationale

- **Why 1 donor + 9 consumers rather than dropping global attention entirely:** Pure linear-recurrence layers compress history into fixed-size state matrices and lose verbatim long-range recall. Retaining one exact donor KV bank preserves verbatim token accessibility across 1M+ tokens while cutting global KV HBM by an exact factor of 10.
- **Why rank-128 zero-gate adapters + dual-subspace projections:** Query-side subspace alignment avoids materializing 9 copies of rotated keys, while zero-initialized rank-128 adapters allow seamless uptraining from existing BF16 checkpoints without destabilizing early optimization.
- **Why pair global donor KV with a bounded local scratchpad:** Combining global donor attention with exact local-window attention via single-pass online-softmax merging captures high-frequency local syntax and reasoning transitions at `O(1)` incremental memory.

## Security Considerations

1. **Strict Tenant Isolation of Shared Paged Blocks:** `KvCache::Shared` prefix deduplication MUST key block hashes by `(tenant_id, model_digest, kv_quant_format, prefix_token_hash)`. Cross-tenant KV block sharing MUST be disabled by default and MUST NEVER leak prompt contents via timing or cache-hit side channels.
2. **Signed Cold-Tier Integrity:** Any donor KV snapshot persisted to cold NVMe storage under `HybridResidencyPolicy` MUST carry FIPS 204 `ML-DSA-65` integrity signatures and tenant encryption keys per [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) and [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md); corrupted or tampered pages MUST fail closed.
3. **Zero Memory-Corruption Surfaces:** All block-table index arithmetic, `mmap` offsets, and DMA page transfers MUST execute in memory-safe Rust with explicit bounds checking on every page handle.

## References

- [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) — Jin: Predictive Latent State and Bounded One-Step Dynamics
- [HIP-0039](./hip-0039-zen-model-architecture.md) — Zen Model Architecture
- [HIP-0043](./hip-0043-llm-inference-engine-standard.md) — LLM Inference Engine Standard
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index and RSI Benchmark Standard
- [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md) — Satori-1 Recursive Latent Architecture
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso Learned Router
- [HIP-0511](./hip-0511-model-families.md) — Model Families
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai: The Decision Model
- [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) — Hanzo Continuous Learning Architecture
- [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) — Programmable Memory Banks (`.hmem`) and Marketplace
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8: Neural Mixture of Experts (Neural MoE) Architecture
- [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) — HMEM Pure-PQ Provenance, Verbatim Quote Gate, and MIF 1.0
- [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md) — Satori: Unified Cognitive Architecture Interface
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence
- [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) — Witnessed ML Engine and Five-Family Model Runtime Architecture
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites and Science Ledger Receipts
- [HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md) — Koan: Block-Diffusion Parallel Drafting and Autoregressive Verification
- [HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md) — Hannya: Scientific and Mathematical Intelligence
- [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md) — Sho: Full-Duplex Multimodal Perception for Jin
- [HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md) — Sekai: Predictive and Generative World Models

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
