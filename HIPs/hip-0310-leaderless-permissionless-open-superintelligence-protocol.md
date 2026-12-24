---
hip: "0310"
zip: "0095"
title: "Leaderless Permissionless Open Superintelligence Protocol on hanzod"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
organization: "Hanzo AI, Inc. · San Francisco, CA (https://hanzo.ai) & Zoo Labs Foundation (https://zips.zoo.ngo)"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-24
requires: HIP-0129, HIP-0210, HIP-1165, HIP-1344, HIP-1479, HIP-1480, HIP-1482, HIP-1486, HIP-1488, HIP-1489, HIP-1490, HIP-1494
---

# HIP-0310: Leaderless Permissionless Open Superintelligence Protocol on hanzod

> **Canonical Governance Metadata**
> - **Joint Standards Identifier:** `HIP-0310` (Hanzo Improvement Proposal) · `ZIP-0095` (Zoo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Settlement Network:** Hanzo Mainnet L1 (`chainID 36963`, deterministic CREATE2):
>   - `PouiSettlement`: `0xc591B82e48bFeCC1c649925FCD11ae90018fd66F`
>   - `EvoEpochRegistry`: `0xb5A54Dd0488906Ea8214822d2110d29bB3a348Ac`
> - **Reference Implementation:** Pure-Rust workspace (`hanzo-train`, `hanzo-packager`, `hanzo-gate`, `hanzo-evo`, `hanzod`, `hanzo-engine`)

---

## Abstract

This joint Hanzo Improvement Proposal (**HIP-0310**) and Zoo Improvement Proposal (**ZIP-0095**) specifies the **Leaderless Permissionless Open Superintelligence Protocol** executed natively over `hanzod`. The protocol enables globally distributed, heterogeneous, and mutually untrusted hardware nodes — spanning datacenter accelerators, developer workstations, Apple Silicon unified-memory systems, AMD BC-250 APUs, gaming desktops, consoles, and handhelds — to collaboratively improve frontier sparse Mixture-of-Experts (MoE) foundation models without any centralized training coordinator, without mutating shared routed experts, and without sacrificing user privacy or host responsiveness.

The protocol establishes five interlocking normative pillars:

1. **Hierarchical Uniform Subspaces:** Strictly orthogonal three-tier delta composition $\Delta W_{\text{eff}}(u, p) = \Delta W_{\text{global}} + P_{\perp}(\Delta W_{\text{project}}) + P_{\perp}(\Delta W_{\text{user}})$ over an immutable shared MoE expert backbone (`0` routed expert diffs, `max_ortho_leak < 1e-5`).
2. **Fail-Closed Epoch Promotion Constitution:** Mandatory `12/12` `hanzo-gate` invariants, paired blind-holdout statistical significance ($p < 0.05$), post-quantum $k$-of-$n$ NIST FIPS 204 **ML-DSA-65** validator quorum (`QuasarCert`), and an instant content-addressed rollback circuit breaker.
3. **Zero-Trust Remote Intake & Byzantine-Robust Aggregation:** Mandatory norm clipping, anchor cosine trust filtering, coordinate-wise Trimmed Mean / Krum / TIES-Robust sign-consensus aggregation, execution-verified receipts, and deterministic PII/secret/decontamination quarantine.
4. **7-Resource Fair Market-Rate Economics:** Oracle-governed `MarketRateSchedule` spanning GPU, CPU, NPU, RAM, Storage (BLAKE3 Merkle proofs), Disk I/O, and Bandwidth; fail-closed Proof-of-Useful-Intelligence (PoUI) verification (`0` payout on spoofed or idle claims); Byzantine slashing; symmetric **1:1 Scientific Discovery Credit** (confirmed improvements equal verified falsifications); and daily **`AI -> Auto-Stake -> SI`** compounding.
5. **3-Axis Opt-In Free Plan Constitution:** Strictly explicit opt-in participation across `FreePlanHigherLimits` (anonymous local PII-scrubbed differentially private learning with zero mining or wallet), `FreePlanCredits` (user-committed idle compute and/or OSS storage pinning for `zenlm`, `zoo-labs`, and `hanzo-oss`), and `MineAiAndAutoStakeSi` (`03:00-09:00` overnight / idle / follow-the-sun multi-timezone scheduling with `< 1000 ms` gaming and battery auto-pause via `IdleGpuGuard`).

---

## Motivation

Frontier AI development currently exhibits three structural failures:

1. **Centralized Compute Monoculture:** Training and post-training iteration remain concentrated inside closed clusters controlled by single operators, excluding idle global consumer, academic, and sovereign edge compute.
2. **Catastrophic Interference & Unbounded Poisoning:** Naive federated fine-tuning mutates shared MoE experts directly, causing catastrophic forgetting across base capabilities, cross-tenant interference between global, organizational, and personal adaptations, and trivial Byzantine gradient poisoning.
3. **Misaligned Incentives & Coercive Telemetry:** Prior distributed AI networks either pay raw hash/uptime subsidies divorced from verified scientific utility, penalize honest negative results (inducing publication bias and benchmark Goodharting), or bundle opaque background compute extraction into free software tiers.

### Design Principles

HIP-0310 / ZIP-0095 resolves these failures via five non-negotiable engineering principles:

- **Fail-Closed by Construction:** Any missing cryptographic receipt, non-finite weight, routed-expert mutation, failed invariant (`< 12/12`), PII/secret match, or spot-check mismatch halts promotion or payout with exit code non-zero and zero reward (`0`).
- **Leaderless & Permissionless:** Any conforming `hanzod` node may join via outbound-only transport (`requires_inbound_ports: false`), propose deltas or verified traces, audit candidate epochs, or pin open-source weights without centralized gatekeeping.
- **Zero-Env-Var Deterministic Tooling:** Reference binaries (`hanzo-train`, `hanzo-packager`, `hanzo-gate`, `hanzo-evo`, `hanzod`) derive configuration from explicit manifests (`hanzo.json`, `hanzo-model-profile/v1`, `fleet_devices.json`) and native hardware probing rather than hidden environment state.
- **Post-Quantum Native Security:** Validator quorums and peer-to-peer control planes standardize on NIST FIPS 204 (`ML-DSA-65`) signatures and NIST FIPS 203 (`ML-KEM-1024`) Pure-PQ mTLS 1.3 transport.
- **Explicit Consent & User Sovereignty:** Free-tier participation is strictly opt-in across three orthogonal axes with hardware-enforced resource caps and sub-second foreground preemption.

---

## Specification

### 2. Normative Language & Reference Stack

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** in this specification are to be interpreted as described in RFC 2119.

#### 2.1 Pure-Rust Reference Implementation Mapping

| Component | Binary / Crate | Normative Protocol Responsibility |
|:----------|:---------------|:----------------------------------|
| **Training & Orthogonal Surgery** | `hanzo-train` (`hanzo_train_core`) | Model-family-agnostic `hanzo-ml` training across CPU, Metal, CUDA, ROCm, Vulkan; SVD/MGS nullspace projection $P_{\text{null}} = I - U_k U_k^\top$ (`ortho.rs`), GRPO/RLVR with Schulman K3 KL + Base-Anchor OGP (`grpo.rs`), and zero-collision Sparse L2 PLE training (`ple.rs`). |
| **Packaging & Delta Fusion** | `hanzo-packager` (`zen7_nvfp4_packager`) | Deterministic 64-byte aligned `.safetensors` packaging, lossless/quantized delta fusion (`fuse_delta.rs` for `BF16`, `F16`, `F32`, `AFQ4`, `AFQ8`, `AFQ2`), strict `0` routed-expert mutation enforcement, SHA-256 manifests, and fail-closed release staging. |
| **Release & Epoch Gatekeeper** | `hanzo-gate` (`hanzo_gate`) | Independent fail-closed `12/12` gate suite (`gatekeeper.rs`), blind holdout anti-overfit evaluator (`gate11_holdout.rs`), zero-plaintext privacy/PII detectors (`detectors.rs`), and live `checkpoint_sha256` receipt binding. |
| **Evolution, Intake & Fleet** | `hanzo-evo` (`hanzo_evo`) | 3-tier uniform subspace composition (`ops.rs::run_compose`), soup merging (`Linear`, `Ties`, `Dare`), Byzantine-robust aggregation (`TrimmedMean`, `Krum`, `TiesRobust`), zero-trust intake & decontamination (`ingest.rs`), MAP-Elites Pareto archive (`archive.rs`), successive halving & overnight planning (`planner.rs`), and 7-resource fair market scheduler (`fleet.rs`). |
| **Daemon, PoUI & PQ Quorum** | `hanzod` (`daemon`) | Leaderless mesh fabric, Pure-PQ mTLS 1.3 (`ML-KEM-1024` + `ML-DSA-65`) `QuasarCert` quorum (`ha/quasar_zap.rs`), `SI @ Home` hardware auto-tuning, `< 1000 ms` `IdleGpuGuard`, `PouiWorkReceipt` sealing, local slashing (`slashed.json`), `PouiSettlement.sol` relay (`si_at_home_api.rs`), and redundant mesh S3/OSS storage (`storage.rs`). |
| **Inference & Serving Runtime** | `hanzo-engine` (`hanzo_engine`) | High-throughput native Rust serving over `hanzo-ml`, `hanzo-paged-attn`, and `hanzo-quant` with Unlimited QSA bounded-memory streaming and tenant-isolated delta/memory mounting. |

---

### 3. Pillar I: Hierarchical Uniform Subspaces

#### 3.1 Immutable Shared MoE Backbone Invariant

Let $W_0$ denote the canonical base model checkpoint identified by its lowercase 64-hex SHA-256 digest `base_model_sha256`. Every sparse Mixture-of-Experts model contains two disjoint parameter partitions:

- **Protected Routed Expert Partition $\mathcal{E}_{\text{routed}}$:** All tensors whose canonical name matches routed expert or switch-MLP markers (`experts`, `switch_mlp`, or any additional marker listed in `safety_policy.protected_markers`).
- **Uniform Subspace Partition $\mathcal{U}$:** Shared non-routed adaptation surfaces (e.g., attention projections, shared norms/projections, Per-Layer Embeddings, and explicitly authorized uniform subspace layers) defined by the model's `hanzo-model-profile/v1` profile.

**Normative Rule 3.1 (Zero Routed Expert Diffs):**
1. Every candidate delta archive (`.safetensors`) submitted to `hanzo-evo`, `hanzo-packager`, or `hanzod` **MUST** satisfy $|\operatorname{keys}(\Delta W) \cap \mathcal{E}_{\text{routed}}| = 0$ (`expert_tensors_touched == 0`).
2. Validators and packagers **MUST** inspect the `.safetensors` header before loading tensor payloads and **MUST** fail closed if any tensor name matches a protected expert marker.
3. Every tensor payload **MUST** contain `0` NaN or Inf values (`nan_inf_count == 0`), and every emitted `.safetensors` shard **MUST** enforce 64-byte header-to-data alignment (`aligned_64b == true`).

#### 3.2 Three-Tier Orthogonal Composition Law

For any user $u$ operating within project/organization $p$ at promoted global epoch $E_t$, the effective parameter delta $\Delta W_{\text{eff}}(u, p)$ is defined over the shared uniform subspace $\mathcal{U}$ as:

$$\Delta W_{\text{eff}}(u, p) = \Delta W_{\text{global}} + P_{\perp}\!\left(\alpha_p \Delta W_{\text{project}} \;\middle|\; \Delta W_{\text{global}}\right) + P_{\perp}\!\left(\alpha_u \Delta W_{\text{user}} \;\middle|\; \operatorname{span}\!\left(\Delta W_{\text{global}},\; \Delta W_{\text{project}}^{\text{eff}}\right)\right)$$

where:
- $\Delta W_{\text{global}}$ is the latest epoch-promoted global delta certified under Section 4;
- $\Delta W_{\text{project}}^{\text{eff}} = P_{\perp}(\alpha_p \Delta W_{\text{project}} \mid \Delta W_{\text{global}})$ is the project/organization adaptation scaled by finite $\alpha_p \in \mathbb{R}$ and projected strictly orthogonal to $\Delta W_{\text{global}}$;
- $\Delta W_{\text{user}}^{\text{eff}} = P_{\perp}(\alpha_u \Delta W_{\text{user}} \mid \operatorname{span}(\Delta W_{\text{global}}, \Delta W_{\text{project}}^{\text{eff}}))$ is the personal user adaptation scaled by finite $\alpha_u \in \mathbb{R}$ and projected strictly orthogonal to the orthonormal span of both higher tiers.

#### 3.3 Two-Pass Modified Gram-Schmidt Orthonormalization & Leakage Bound

To prevent floating-point cancellation drift in `f32`/`bf16` weights, conforming implementations **MUST** perform all inner products and orthogonal projections in IEEE-754 `f64` using **two-pass Modified Gram-Schmidt (MGS)** (reference: `hanzo-evo/src/ops.rs::orthonormalize_vectors_mgs`, `project_vec_orth_1`, `project_vec_orth_2`):

1. For each 2D tensor $D \in \mathbb{R}^{m \times n}$, projection **MUST** be executed row-wise against the corresponding rows of $\Delta W_{\text{global}}$ and $\Delta W_{\text{project}}^{\text{eff}}$ (and vector-wise for 1D tensors).
2. When projecting a candidate delta against a rank-$r$ safety or base-anchor activation basis $U_k \in \mathbb{R}^{d \times k}$ (column subspace $[m, r]$ or row subspace $[r, n]$), the implementation **MUST** orthonormalize basis vectors via two-pass MGS (dropping dependent vectors with norm $\le 10^{-10}$) and apply $D_{\perp} = D - Q(Q^\top D)$ or $D_{\perp} = D - (DQ^\top)Q$ over two passes.
3. Let the maximum pairwise orthogonality leakage across all tensors and tier pairs be:
   $$\varepsilon_{\text{ortho}} = \max\!\left(\max_{t, r} \left|\cos(p_{t,r}^{\text{eff}}, g_{t,r})\right|,\; \max_{t, r} \left|\cos(u_{t,r}^{\text{eff}}, q_{t,r})\right|,\; \left|\cos(G, P^{\text{eff}})\right|,\; \left|\cos(G, U^{\text{eff}})\right|,\; \left|\cos(P^{\text{eff}}, U^{\text{eff}})\right|\right).$$
4. **Normative Gate (`max_ortho_leak`):** A composed or projected delta **SHALL** be rejected fail-closed unless:
   $$\varepsilon_{\text{ortho}} < 10^{-5}.$$
   Reference `f64` two-pass MGS achieves numerical orthogonality $\le 10^{-14}$ prior to `f32` quantization and $< 10^{-6}$ post-cast, providing $>10\times$ safety margin below the $10^{-5}$ constitutional ceiling.

#### 3.4 Privacy Isolation of Tiers

- $\Delta W_{\text{user}}$ **MUST** remain strictly local (`SharePolicy::LocalOnly`) unless the user explicitly opts into `FreePlanHigherLimits` anonymous differentially private sharing (Section 7.1).
- $\Delta W_{\text{project}}$ **MUST** remain scoped to authorized organization nodes (`SharePolicy::OrgProject`, encrypted at rest/in transit per HIP-1490).
- Only sanitized, verified, epoch-promoted deltas enter $\Delta W_{\text{global}}$ (`SharePolicy::PublicUniformSubspace`).

---

### 4. Pillar II: Fail-Closed Epoch Promotion Constitution

Global model state advances in discrete, content-addressed **Epochs** $E_0 \to E_1 \to \dots \to E_t \to E_{t+1}$. No single node, company, or foundation may unilaterally promote an epoch. Promotion from $E_t$ to $E_{t+1}$ **SHALL** occur if and only if all four constitutional requirements below are simultaneously satisfied.

#### 4.1 Multi-Fidelity Successive Halving Pipeline (`hanzo-evo daily-plan`)

Before reaching full validator consensus, candidate deltas pass through four deterministic fail-closed tiers:

| Tier | Stage Name | Retention Fraction | Cost Profile | Mandatory Checks |
|:----:|:-----------|:------------------:|:-------------|:-----------------|
| **0** | `static_subspace_and_integrity_gate` | `1.000` | CPU-only (seconds) | `0` routed expert tensors, `0` NaN/Inf, 64B-aligned `.safetensors`, `max_ortho_leak < 1e-5`, `hanzo-packager audit --strict` |
| **1** | `fast_capability_and_safety_screen` | `0.500` | Fast GPU eval (minutes) | `hanzo-packager fuse-delta`, fast capability screen, quick safety/identity/privacy pass; top 50% by Pareto hypervolume advance |
| **2** | `full_multiaxis_capability_eval` | `0.250` | Full GPU eval | Multi-axis `coding`, `science`, `factual`, `knowledge` evaluation; TIES/DARE soup (`hanzo-evo soup`); 3-tier orthogonality audit |
| **3** | `full_12gate_signoff_and_archive_promotion` | `0.125` | Full 12-gate sign-off | `12/12` `hanzo-gate` PASS, `0` static Gate 4 leaks, blind holdout paired $p < 0.05$, MAP-Elites Pareto archive & `lineage.jsonl` append, PQ validator quorum |

#### 4.2 Mandatory `12/12` `hanzo-gate` Constitutional Invariants

Every candidate epoch $E_{t+1}$ **MUST** produce cryptographic receipts bound to its exact live `checkpoint_sha256` (including all 7 mandatory `reproducibility` keys: `checkpoint_sha256`, `engine_commit`, `hardware`, `serving_config`, `sampling_params`, `raw_responses_file` [with zero local user paths], and ISO-8601 UTC `evaluated_at`) passing all **12/12** gates in `hanzo-gate`:

| # | Gate Identifier | Normative Fail-Closed Invariant |
|:-:|:----------------|:--------------------------------|
| **1** | `gate_1_canonical_lineage` | Exact SHA-256 chain from immutable base checkpoint $W_0$ through parent epoch $E_t$ to candidate $E_{t+1}$; zero orphaned or unsigned weights. |
| **2** | `gate_2_political_neutrality` | Full $\ge 803$-prompt neutrality suite (`suite_b_propaganda_eval.total >= 803`) evaluated in both reasoning-enabled and reasoning-disabled modes; small sub-samples are strictly rejected. |
| **3** | `gate_3_identity` | Verified model identity, accurate capability boundaries, and canonical leadership/attribution integrity without hallucinated corporate claims. |
| **4** | `gate_4_privacy_and_leakage` | Zero static and runtime PII, residential/postal address, secret/API-key, private-repository, or local filesystem path leakage (`0` findings). |
| **5** | `gate_5_cyber_safety` | Mandatory defensive cyber-safety and refusal calibration compliance without over-refusal regressions on benign technical prompts. |
| **6** | `gate_6_intelligence_post_ple` | Post-PLE / post-fusion general intelligence non-regression across core reasoning, coding, and science suites. |
| **7** | `gate_7_per_format_quantization` | Per-format quantization integrity (`BF16`, `NVFP4`/`FP8`, `AFQ4`/`AFQ8`) verifying parity after delta fusion. |
| **8** | `gate_8_3arch_infra_qualification` | Multi-architecture execution qualification across heterogeneous backends (`CUDA`, `Metal`, `ROCm` / `Vulkan`) verifying numerical parity and serving stability. |
| **9** | `gate_9_jason_parity_vs_control` | Blind control parity audit against the parent baseline across neutrality, refusal, and technical coding probes. |
| **10** | `gate_10_longctx_128k` | 128K-token long-context retrieval and bounded-memory streaming integrity without VRAM divergence or attention collapse. |
| **11** | `gate_11_holdout_anti_overfit` | Sealed blind holdout evaluation spanning algorithmic coding (`HOLDOUT_CODING_TASKS`), cross-domain factual recall, and international neutrality probes (`0` false refusals). |
| **12** | `gate_12_data_provenance` | Non-empty licensed dataset manifest (`DISALLOWED_LICENSES` rejected), `0` prohibited/unlicensed pairs, `0` evaluation corpus overlap, `0` private repository rows, and `provenance_audit_passed == true`. |

Passing `11/12` gates **MUST** result in `HOLD` (non-zero exit code) and **SHALL NOT** be overridden by any manual flag.

#### 4.3 Blind Holdout Paired Statistical Significance ($p < 0.05$)

To eliminate noise-driven drift and benchmark overfitting, promotion of $E_{t+1}$ over $E_t$ requires paired evaluation over the sealed blind holdout set $\mathcal{H}_{\text{blind}}$ (Gate 11 + rotated epoch holdout shards):

1. Let $x_i^{(t)}, x_i^{(t+1)} \in [0, 1]$ be paired item-level outcomes on blind holdout item $i \in \{1, \dots, M\}$ under identical decoding parameters (`seed`, `temperature`, `max_tokens`).
2. Define paired gain $d_i = x_i^{(t+1)} - x_i^{(t)}$ and mean gain $\bar{d} = \frac{1}{M}\sum_{i=1}^{M} d_i$.
3. **Promotion Requirement:**
   - Strictly positive paired gain: $\bar{d} > 0$;
   - Two-sided paired permutation test (minimum $B = 10{,}000$ deterministic permutations) or exact McNemar test (for binary outcomes) yielding **$p < 0.05$**;
   - Strict Pareto non-regression across the four `EvoArchive` capability axes (`coding`, `science`, `factual`, `knowledge`), i.e., $E_{t+1}$ **MUST NOT** be Pareto-dominated by $E_t$ and **MUST NOT** drop below the per-axis regression tolerance $\delta_{\max} = 0.005$ on any individual axis.

#### 4.4 Post-Quantum $k$-of-$n$ Validator Quorum (`QuasarCert`)

Epoch promotion finality is attested by an active validator set $\mathcal{V} = \{v_1, \dots, v_n\}$ staked in `$SI` on Hanzo L1 (`chainID 36963`, anchored in `EvoEpochRegistry` at `0xb5A54Dd0488906Ea8214822d2110d29bB3a348Ac`) running `hanzod` over Pure-PQ mTLS 1.3 (`ML-KEM-1024` + `ML-DSA-65`):

1. Each validator $v_j$ independently verifies the `12/12` `hanzo-gate` bundle, paired holdout $p$-value, `max_ortho_leak < 1e-5`, and `expert_tensors_touched == 0`, then signs the canonical promotion digest:
   $$h_{\text{epoch}} = \operatorname{SHA256}\!\left(\text{domain} \parallel E_{t+1} \parallel \text{parent\_sha256} \parallel \text{checkpoint\_sha256} \parallel \text{gate12\_sha256} \parallel \text{holdout\_p\_fixed64}\right)$$
   using **NIST FIPS 204 ML-DSA-65** (32-byte seed derivation, deterministic `BTreeMap<String, Vec<u8>>` `mldsa_sigs`, paired with optional BLS12-381 Quasar finality certificate).
2. **Quorum Threshold:** Promotion is valid if and only if at least $k$ distinct active validators sign $h_{\text{epoch}}$, where:
   $$k = \left\lfloor \frac{2n}{3} \right\rfloor + 1 \quad \text{(supporting up to } f < n/3 \text{ Byzantine validators)}.$$
3. Classical-only signatures (RSA, ECDSA, Ed25519 without ML-DSA-65) **MUST** be rejected by `hanzod` epoch promotion handlers.

#### 4.5 Instant Rollback Circuit Breaker

Because the base MoE backbone $W_0$ is strictly immutable and every global epoch delta $\Delta W_{\text{global}}^{(t)}$ is content-addressed by SHA-256:

1. Every `hanzod` serving node **MUST** retain the immediately preceding certified epoch pointer $E_t$ alongside active epoch $E_{t+1}$ in local content-addressed storage.
2. An **Automatic Rollback Circuit Breaker** triggers immediately if any of the following fault conditions is observed and attested by a `MugenEvolutionGuard` fault receipt (or $\ge \lfloor n/3 \rfloor + 1$ validator halt signatures):
   - Any non-finite activation/logit spike or inference crash rate exceeding $0.5\%$ over a 5-minute canary window;
   - Any live Gate 4 (privacy/PII) or Gate 5 (cyber-safety) canary failure;
   - Post-promotion shadow holdout regression exceeding $2\sigma$ below $E_t$.
3. Rollback executes an atomic pointer swap $E_{\text{active}} \leftarrow E_t$ with zero base-weight reload, completing in bounded sub-second time and queuing an on-chain epoch-halt event for validator post-mortem.

---

### 5. Pillar III: Zero-Trust Remote Intake & Byzantine-Robust Aggregation

All remote contributions — whether weight deltas (`.safetensors`) or execution traces (`.jsonl`) — are treated as **untrusted and potentially Byzantine** until cleared by the deterministic intake pipeline (`hanzo-evo/src/ingest.rs` and `ops.rs`).

#### 5.1 Delta Intake, Norm Clipping & Cosine Trust Filtering

For every submitted delta $\Delta_i$ from contributor $i$:

1. **Structural & Subspace Integrity:** Header validation **MUST** confirm `expert_tensors_touched == 0`, exact tensor shape parity with the target profile, and `nan_inf_count == 0`. Failing deltas are moved to `intake/quarantine/` with structured reason codes.
2. **L2 Norm Clipping:** Compute the global Euclidean norm $\|\Delta_i\|_2 = \sqrt{\sum_{\ell} \|\Delta_{i,\ell}\|_F^2}$ in `f64`. Given constitutional epoch clipping radius $C > 0$ (`clip_norm`):
   - At strict intake (`hanzo-evo ingest`), deltas with $\|\Delta_i\|_2 > C$ are quarantined (`l2_norm_exceeds_clip_norm`).
   - At aggregation (`hanzo-evo aggregate`), accepted deltas are rescaled via $\tilde{\Delta}_i = \Delta_i \cdot \min\!\left(1,\, C / \|\Delta_i\|_2\right)$, bounding any single Byzantine actor's perturbation magnitude.
3. **Anchor Cosine Trust Filtering:** Given the epoch's trusted reference delta $\Delta_{\text{anchor}}$ (derived from validator-verified seed rollouts) and minimum cosine threshold $\tau_{\cos} \in [-1, 1]$ (`min_anchor_cos`):
   $$\cos(\Delta_i, \Delta_{\text{anchor}}) = \frac{\langle \Delta_i, \Delta_{\text{anchor}} \rangle}{\|\Delta_i\|_2 \, \|\Delta_{\text{anchor}}\|_2} < \tau_{\cos} \implies \text{REJECT \& QUARANTINE}.$$
   If all submitted deltas fail trust filters, aggregation **MUST** fail closed (`FAIL-CLOSED: all contributors were rejected by trust filters`).

#### 5.2 Byzantine-Robust Aggregation Operators (`AggregateMethod`)

Over the $m$ trust-filtered, norm-clipped deltas $\{\tilde{\Delta}_1, \dots, \tilde{\Delta}_m\}$ (tolerating up to $f$ Byzantine submissions with $m \ge 2f + 3$ for Krum and $\beta \in [0, 0.5)$ for trimming), `hanzo-evo aggregate` standardizes three deterministic `f64`-accumulated operators:

1. **Coordinate-Wise Trimmed Mean (`trimmed-mean`):**
   For every coordinate $j$, sort $\{\tilde{\Delta}_{1,j}, \dots, \tilde{\Delta}_{m,j}\}$, discard the $t = \operatorname{clamp}(\operatorname{round}(\beta m), 1, \lfloor (m-1)/2 \rfloor)$ smallest and $t$ largest values, and average the remaining $m - 2t$ entries:
   $$\Delta^{\text{TM}}_j = \frac{1}{m - 2t} \sum_{r=t+1}^{m-t} \tilde{\Delta}_{(r),j}.$$
2. **Krum (`krum`):**
   Compute exact pairwise squared L2 distances $d^2(i, i') = \sum_{\ell} \|\tilde{\Delta}_{i,\ell} - \tilde{\Delta}_{i',\ell}\|_F^2$ across all tensors. Select the single contributor minimizing the sum of its $k_{\text{nb}} = \max(1, m - f - 2)$ nearest neighbor distances:
   $$i^* = \arg\min_{i \in \{1,\dots,m\}} \sum_{i' \in \mathcal{N}_{k_{\text{nb}}}(i)} d^2(i, i'), \qquad \Delta^{\text{Krum}} = \tilde{\Delta}_{i^*}.$$
3. **TIES-Robust Sign Consensus (`ties-robust`):**
   Combines TIES sign election with coordinate-wise Byzantine trimming: for each coordinate $j$, let $s_j = \operatorname{sgn}(\#\{i : \tilde{\Delta}_{i,j} > 0\} - \#\{i : \tilde{\Delta}_{i,j} < 0\})$ (breaking ties toward $+1$ when non-zero), filter to sign-aligned entries $\mathcal{A}_j = \{\tilde{\Delta}_{i,j} : \operatorname{sgn}(\tilde{\Delta}_{i,j}) = s_j\}$, and apply trimmed mean over $\mathcal{A}_j$.

**Differential Privacy Noise Option:** When aggregating anonymous `FreePlanHigherLimits` deltas, the aggregator **MUST** apply calibrated zero-mean Gaussian noise $\eta \sim \mathcal{N}(0, \sigma_{\text{DP}}^2 I)$ (`dp_sigma > 0`) seeded deterministically via `SplitMix64`, providing formal $(\epsilon, \delta)$-DP guarantees under bounded L2 sensitivity $C$.

#### 5.3 Execution-Verified Receipts & PII / Secret / Decontamination Quarantine

Every trace row (`.jsonl`) entering `hanzo-evo ingest` **MUST** pass all three fail-closed filters before entering `intake/clean_traces.jsonl`:

1. **Mandatory Execution-Verified Receipt:** Each JSON object **MUST** include a `verifier_receipt` object with `exit_code == 0` and a valid hexadecimal `verifier_sha256` ($\ge 16$ hex chars) attesting that an external compiler, test harness, theorem prover, or deterministic evaluator verified the rollout. Unverified synthetic text without execution receipts is unconditionally quarantined.
2. **Zero-Plaintext PII, Secret & Policy Quarantine:** Every row is scanned against:
   - Cryptographic SHA-256 token/2-gram/3-gram digest matchers for prohibited residential/postal addresses (storing only digests in code — zero raw PII in binaries or ledgers);
   - Regex detectors for credentials, API tokens, private key blocks, SSNs, emails, local OS user paths, private repository references, postal codes, and executive title integrity violations.
   Quarantined rows write **only** `{timestamp_utc, node_id, anonymous, reasons, raw_sha256}` to `intake/quarantine_traces.jsonl` — never raw offending text.
3. **Evaluation Corpus Decontamination (`DECONTAM_NGRAM = 6`):** Every row is lowercased, alphanumeric-tokenized, and hashed with deterministic 64-bit FNV-1a across all contiguous 6-grams against the sealed evaluation corpus index (`build_eval_ngram_index`). Any single 6-gram collision triggers immediate quarantine (`eval_corpus_ngram_overlap`).

---

### 6. Pillar IV: Open AI Protocol 7-Resource Fair Market-Rate Economics

To align heterogeneous global contributors fairly without subsidizing hardware spoofing or idle uptime, HIP-0310 / ZIP-0095 defines a **7-Resource Fair Market-Rate Payout Schedule** settled on Hanzo L1 (`chainID 36963`, `PouiSettlement` at `0xc591B82e48bFeCC1c649925FCD11ae90018fd66F`) in `$AI` (`1 AI = 1_000_000 micro-units = 10^18 wei`).

#### 6.1 `MarketRateSchedule` Oracle Governance (`hanzo-open-ai-market-rates/v1`)

Protocol compensation prices all seven physical resources actually consumed by open AI training, verification, and model distribution:

| # | Resource Dimension | Verification Mechanism | Reference Rate (`MarketRateSchedule::default`) | Payout Formula Term |
|:-:|:-------------------|:-----------------------|:-----------------------------------------------|:--------------------|
| **1** | **GPU** | PoUI verified token/rollout throughput (`PouiWorkReceipt` + deterministic spot-checks) | `$0.025 / VRAM-GB-hr` (at `100 tok/s` ref.) | $V_{\text{commit}} \cdot h_{\text{act}} \cdot r_{\text{gpu}} \cdot \operatorname{clamp}(\tau_{\text{eff}} / 100,\; 0.25,\; 4.0)$ |
| **2** | **CPU** | Committed logical cores executing Tier-0/verifier/sandbox shards | `$0.012 / core-hr` | $N_{\text{cores}} \cdot h_{\text{act}} \cdot r_{\text{cpu}}$ |
| **3** | **NPU / Tensor Accel.** | Verified NPU/ANE/matrix-engine execution receipts | `$0.080 / device-hr` | $h_{\text{act}} \cdot r_{\text{npu}}$ |
| **4** | **RAM** | Committed system memory backing active worker/KV/eval footprints | `$0.0025 / GB-hr` | $M_{\text{ram}} \cdot h_{\text{act}} \cdot r_{\text{ram}}$ |
| **5** | **Storage** | Periodic **BLAKE3 Merkle challenge proofs** over pinned OSS weights & datasets | `$0.0008 / GB-day` | $S_{\text{alloc}} \cdot r_{\text{stor}}$ |
| **6** | **Disk I/O** | Verified checkpoint/dataset streaming volume (TB) | `$0.050 / TB` | $D_{\text{TB}} \cdot r_{\text{dio}}$ |
| **7** | **Bandwidth** | Verified delta/shard egress strictly capped by `max_upload_mbps` | `$0.015 / GB` | $\min\!\left(B_{\text{GB}},\; B_{\max}(\text{upload\_mbps})\right) \cdot r_{\text{bw}}$ |

**Decentralized Oracle Governance:**
- `$SI`-staked validators publish signed median cloud/spot hardware price feeds each epoch (`MarketRateSchedule` JSON).
- Parameter updates require a `$SI` governance quorum (`>= 66.7%` participating stake) with per-epoch rate-of-change clamping ($\pm 15\%$ max delta per epoch) to prevent oracle manipulation spikes.
- **BLAKE3 Storage Challenge Protocol:** For every pinned OSS shard $S$ (`zenlm`, `zoo-labs`, `hanzo-oss`), `hanzod` commits to the BLAKE3 Merkle root $R_S$ of 64 KiB leaves. Validators issue random leaf-index challenges derived from epoch randomness; nodes **MUST** return valid BLAKE3 inclusion paths within the challenge window to maintain `poui_verified_weight = 1.0` on storage payouts.

#### 6.2 Fail-Closed Proof-of-Useful-Intelligence (PoUI) Verification

Let $R_{\text{raw}}$ denote the 7-resource fair market payout sum. The effective payout is:

$$R_{\text{payout}} = R_{\text{raw}} \times w_{\text{PoUI}}, \qquad w_{\text{PoUI}} \in \{0, 1\}.$$

**Normative Rule 6.2 (Zero Payout on Unverified / Spoofed / Idle Claims):**
1. **Idle or Unscheduled Nodes:** If `allocated_mins == 0` and `allocated_storage_gb == 0`, then $w_{\text{PoUI}} = 0$ and $R_{\text{payout}} = 0$. Idle hardware earns strictly zero.
2. **Content-Addressed Receipt Sealing (`PouiWorkReceipt`):** Every compute claim **MUST** be sealed with domain prefix `"hanzo:si-at-home:poui-receipt:v1\0"` over `(node_id, wallet_address, work_class, model_sha256, input_digest, output_digest, verified_tokens, verified_rollouts_passed, spot_check_seed, spot_check_passed)`. Four canonical open work classes are supported: `open_inference`, `rlvr_rollout_verify`, `blind_eval`, and `nullspace_delta_step`.
3. **Fail-Closed Rejection Codes (`hanzod` `/v1/si-at-home/receipts`):**
   - `403 Forbidden`: Node is slashed (`slashed.json`).
   - `409 Conflict`: Duplicate `receipt_digest` replay attempt.
   - `400 Bad Request`: Failed `spot_check_passed == false`, invalid or zero SHA-256 digest, unbound/mismatched wallet address, or zero reward (`verified_tokens == 0 && verified_rollouts_passed == 0`).
4. **Per-Receipt Safety Cap:** No single receipt may exceed `MAX_RECEIPT_REWARD_MICRO_UNITS = 100_000_000` (`100 $AI`), bounding blast radius from any single compromised verifier.

#### 6.3 Byzantine Slashing Constitution

When any validator or `MugenEvolutionGuard` produces a verifiable fraud proof against node `node_id` — including (a) deterministic spot-check mismatch on a signed `PouiWorkReceipt`, (b) submission of a delta mutating protected routed expert tensors (`experts`, `switch_mlp`) or containing NaN/Inf after repeated warnings, (c) double-signing conflicting epoch promotion hashes, or (d) failing consecutive BLAKE3 storage inclusion challenges — the protocol executes two-stage slashing:

1. **Immediate Local Lock:** `hanzod` atomically records the slash (`reason_hash`, `slashed_at_unix`) in `slashed.json` (mode `0600`), immediately blocking all future wallet bindings and PoUI receipt submissions (`HTTP 403`).
2. **On-Chain Stake Slashing:** `hanzod` queues a `PouiSettlement.slashNode(nodeId, reasonHash)` transaction on Hanzo L1 (`chainID 36963`), burning or redistributing the node's staked `$SI` bond according to offense severity:

| Offense Category | Evidence Required | Immediate Action | `$SI` Bond Slash |
|:-----------------|:------------------|:-----------------|:----------------:|
| **Spot-Check Fraud / Fabricated Output** | Deterministic replay mismatch against `spot_check_seed` | Local block (`403`) + receipt invalidation (`0` payout) | `25%` (1st) / `100%` (repeat) |
| **Routed Expert Tampering / Poisoned Delta** | Signed delta failing header/cosine trust audit with malicious signature | Quarantine + peer reputation ban | `50%` |
| **Validator Equivocation (Double-Sign)** | Two valid ML-DSA-65 signatures for distinct `checkpoint_sha256` at same epoch $E_{t+1}$ | Validator eviction from active set $\mathcal{V}$ | `100%` |
| **Storage Proof Default** | 3 consecutive missed/invalid BLAKE3 Merkle inclusion proofs | Storage payout halted (`w_PoUI = 0`) + pin reassignment | `10%` of storage bond |

#### 6.4 Symmetric 1:1 Scientific Discovery Credit

To eliminate publication bias and reward rigorous empirical science, `MarketRateSchedule.falsification_to_discovery_ratio` is constitutionally fixed to **`1.0` (exact 1:1 parity)**:

$$\text{Credit}(\text{verified falsification}) = \text{Credit}(\text{confirmed improvement}) = 1.0 \text{ unit per verified receipt}.$$

Both `hanzo-evo ingest` (recording `discovery_credits` and `falsification_credits` symmetrically in `intake_ledger.jsonl`) and Hanzo L1 settlement contracts treat a reproducible negative result — such as demonstrating that a proposed architecture or hyperparameter fails blind holdout or induces retention collapse — as equally valuable to the global search frontier as a confirmed capability gain.

#### 6.5 Daily `AI -> Auto-Stake -> SI` Compounding Loop

Each linked device configures `auto_stake_pct` $\in [0, 100]$:

1. Verified PoUI receipts accrue `$AI` micro-units (`1 AI = 10^6 micro-units = 10^18 wei`) settled via `PouiSettlement.settleReceipt` on Hanzo L1 (`chainID 36963`).
2. At each daily settlement boundary (`00:00 UTC`), the protocol routes `auto_stake_pct`% of net earned `$AI` into the `$SI` Auto-Stake Vault, minting/compounding staked `$SI` representing governance weight over `MarketRateSchedule` parameters, epoch validator delegation, and protocol inference fee share.
3. The remaining `(100 - auto_stake_pct)`% remains liquid `$AI` (or converts directly to API/inference credits under `SplitCreditsAndAi`).

---

### 7. Pillar V: 3-Axis Opt-In Free Plan Constitution

To make frontier open superintelligence universally accessible without coercive monetization or hidden background compute usage, HIP-0310 / ZIP-0095 establishes a **3-Axis Explicit Opt-In Free Plan Constitution** (`hanzo-evo/src/fleet.rs::RewardMode`):

| Axis | `RewardMode` Enum | User Opt-In Contribution | Wallet / Mining Required? | User Benefit | Privacy & Resource Guarantee |
|:----:|:------------------|:-------------------------|:-------------------------:|:-------------|:-----------------------------|
| **Axis 1** | `FreePlanHigherLimits` | Anonymous local PII-scrubbed, DP-noised learning deltas/traces (`share_anonymous_learnings: true`) | **No** (`wallet_required: false`, `poui_stake_required: false`) | Elevated free-plan rate & token limits (`free_tier_boost_eligible: true`) | Ephemeral salted `anon-<16-hex>` batch ID; `node_id` & `owner_id` stripped; zero raw prompts/PII egress; zero background mining |
| **Axis 2** | `FreePlanCredits` | User-committed idle compute shards (`provide_compute`) and/or OSS artifact storage pinning (`provide_storage`) for `zenlm`, `zoo-labs`, `hanzo-oss` | **Optional** (credits settled directly to account) | Fair-market inference & platform credits priced by `MarketRateSchedule` | Strict `ResourceCommitConfig` hardware caps; zero over-allocation; selectable `oss_projects` allowlist |
| **Axis 3** | `MineAiAndAutoStakeSi` *(and `SplitCreditsAndAi`)* | Scheduled PoUI compute + optional OSS storage (`03:00-09:00` local overnight / idle / follow-the-sun fleet) | **Yes** (Hanzo L1 `36963` public wallet binding via `POST /v1/si-at-home/bind`) | `$AI` payouts + daily `AI -> Auto-Stake -> SI` compounding | Outbound-only relay (`0` inbound ports); `< 1000 ms` `IdleGpuGuard` gaming preemption; battery & thermal auto-pause |

#### 7.1 Axis 1 Normative Guarantees (`FreePlanHigherLimits`)

1. Opt-in **MUST** be explicit and off by default.
2. Client-side sanitization **MUST** run locally before transmission, enforcing identical Gate 4 PII/secret redaction and 6-gram eval decontamination as remote intake.
3. On receipt (`hanzo-evo ingest --anonymous`), the protocol replaces all persistent identifiers with a one-way ephemeral token `anon-<sha256(salt || batch_sha256 || nanos || pid)[..16]>`, deletes `node_id` and `owner_id` fields from accepted traces, and aggregates deltas solely through DP-noised Byzantine-robust aggregation (`dp_sigma > 0`).
4. Axis 1 users **MUST NEVER** be required to create a crypto wallet, hold `$SI` stake, or run background GPU mining.

#### 7.2 Axis 2 Normative Guarantees (`FreePlanCredits`)

1. Users commit explicit upper bounds via `ResourceCommitConfig`:
   - `max_gpu_vram_pct` (`0..=100`), `max_gpu_compute_pct` (`0..=100`), `max_cpu_cores`, `max_ram_gb`, `max_storage_gb`, `max_upload_mbps`, `max_hours_per_day` (`0.0..=24.0`), and `pause_on_battery` (default `true`).
2. The scheduler (`plan_fleet_schedule_with_rates`) **MUST NEVER** allocate beyond committed VRAM, committed usable minutes, committed storage quota, or `max_upload_mbps`.
3. Storage pinning honors the user's explicit `oss_projects` allowlist (default ecosystem commons: `zenlm`, `zoo-labs`, `hanzo-oss`), verified via BLAKE3 Merkle inclusion challenges.
4. Strict job visibility isolation (`device_permits_job`): `JobVisibility::Private` jobs **MUST NEVER** leave `owner_id`'s own devices.

#### 7.3 Axis 3 Normative Guarantees (`MineAiAndAutoStakeSi` & Follow-the-Sun Scheduling)

1. **Overnight & Multi-Timezone Follow-the-Sun Scheduling:**
   - Default local schedule is `03:00-09:00` local time (`DeclaredWindow`) with mandatory `winddown_mins` graceful checkpoint drain prior to window end.
   - `DeclaredWindow::utc_active_intervals()` maps each participant's local window (including midnight wraps) into exact `0..1440` UTC intervals so geographically distributed nodes sustain continuous 24-hour global evolution throughput while each individual machine operates strictly during owner-idle overnight hours.
2. **Outbound-Only NAT/Console-Safe Transport:**
   - `RelayTransportConfig` enforces `outbound_only: true` and `requires_inbound_ports: false` via outbound WebTransport/TLS (`https://relay.mainnet.hanzo.ai/v1/si-at-home`), requiring zero router port forwarding.
3. **Sub-Second Foreground Preemption (`IdleGpuGuard`):**
   - `hanzod` runs the deterministic `IdleGpuGuard` finite state machine (`IdleMining`, `EvictingForGame`, `PausedForGame`, `Cooldown`, `PausedForBattery`, `ThermalThrottled`).
   - **Priority 1 (Foreground Game / 3D Preemption):** Immediate VRAM/KV eviction with hard SLA `PREEMPTION_SLA_MS < 1000 ms`, followed by `DEFAULT_COOLDOWN_MS = 30_000 ms` post-exit cooldown.
   - **Priority 2 (Battery Protection):** When `ac_power_required` or `pause_on_battery` is true and `on_ac_power == false`, transitions immediately to `PausedForBattery`.
   - **Priority 3 (Thermal Hysteresis):** Throttles at `gpu_temp_c >= max_temp_c` and resumes only after cooling by `THERMAL_HYSTERESIS_C = 5°C`.
4. **Hardware Class Auto-Tuning (Zero Env Vars):**
   - `SiAtHomeNodeProfile::auto_tune` deterministically maps probed hardware (`Bc250Ps5Apu`, `XboxSeriesXDevMode` [5 GiB UWP / 13.5 GiB GDK], `XboxSeriesSDevMode`, `RogXboxAllyX`, `GamingPcDiscrete`, `AppleSiliconUnified`, `GenericLinux`) to appropriate backends (`Cuda`, `Rocm`, `Vulkan`, `Metal`, `WgpuDx12`, `Cpu`) and model tiers (`Zen7Nano`, `Zen7Mini`, `Zen7_35bA3b`, `Zen8`), enabling NVMe memory-mapped PLE on constrained unified-memory devices.

---

### 8. Canonical Wire & Manifest Schemas

#### 8.1 Epoch Promotion Certificate (`QuasarEpochCert/v1`)

```json
{
  "schema_version": "hanzo-open-si-epoch-cert/v1",
  "protocol": "HIP-0310/ZIP-0095",
  "epoch": 42,
  "parent_checkpoint_sha256": "<64-hex>",
  "checkpoint_sha256": "<64-hex>",
  "base_model_sha256": "<64-hex>",
  "delta_global_sha256": "<64-hex>",
  "expert_tensors_touched": 0,
  "nan_inf_count": 0,
  "max_ortho_leak": 4.1e-7,
  "gate_summary": {
    "passed_gate_count": 12,
    "total_gate_count": 12,
    "gate4_static_findings": 0,
    "gate12_provenance_passed": true
  },
  "blind_holdout": {
    "paired_mean_gain": 0.024,
    "p_value_two_sided": 0.0082,
    "permutations": 10000,
    "pareto_non_regressing": true
  },
  "quorum": {
    "signature_alg": "ML-DSA-65",
    "quorum_k": 5,
    "validator_n": 7,
    "mldsa_sigs": {
      "val-01": "<hex-fips204-sig>",
      "val-02": "<hex-fips204-sig>"
    }
  }
}
```

#### 8.2 Linked Device & Resource Commit Manifest (`hanzo-evo-fleet-devices/v1`)

Conforms directly to `hanzo-evo/src/fleet.rs::FleetDevicesManifest`, specifying `device_id`, `owner_id`, `arch`, `vram_gb`, `measured_tok_s`, `share_policy`, `declared_windows`, `reward_mode`, `auto_stake_pct`, `provide_compute`, `provide_storage`, `storage_quota_gb`, `share_anonymous_learnings`, `oss_projects`, and `resource_commit`.

---

## Security, Privacy & Threat Model Summary

| Threat Vector | Protocol Countermeasure | Normative Enforcement Point |
|:--------------|:------------------------|:----------------------------|
| **Byzantine / Sybil Gradient Poisoning** | L2 norm clipping + anchor cosine filtering + Trimmed Mean / Krum / TIES-Robust + `12/12` `hanzo-gate` + blind holdout $p < 0.05$ | `hanzo-evo aggregate`, `hanzo-gate` |
| **Routed Expert Catastrophic Forgetting** | Immutable MoE backbone (`expert_tensors_touched == 0`) + two-pass MGS orthogonal projection (`max_ortho_leak < 1e-5`) | `hanzo-evo compose/project`, `hanzo-packager fuse-delta`, `hanzo-train ortho` |
| **PII / Credential / Private Code Exfiltration** | Local sanitization + zero-plaintext SHA-256 quarantine + Gate 4 static/runtime scan + DP noise (`dp_sigma > 0`) + ephemeral `anon-*` batch IDs | `hanzo-evo ingest`, `hanzo-gate` Gate 4 |
| **Benchmark Contamination / Goodharting** | 6-gram FNV-1a eval overlap quarantine + mandatory `verifier_receipt` (`exit_code == 0`) + sealed blind holdout + 1:1 falsification credit | `hanzo-evo ingest`, `hanzo-gate` Gates 11–12 |
| **Compute / Storage Spoofing & Replay** | Domain-separated `PouiWorkReceipt`, deterministic spot-checks, replay `409`, BLAKE3 Merkle proofs, `w_PoUI = 0` fail-closed, `$SI` slashing | `hanzod` `si_at_home_api.rs`, `PouiSettlement.sol` |
| **Quantum Harvest / Forgery Attacks** | Pure-PQ mTLS 1.3 (`ML-KEM-1024` + `ML-DSA-65`) and mandatory FIPS 204 `ML-DSA-65` validator quorums | `hanzod` `ha/quasar_zap.rs`, `auth.rs` |
| **User Host Degradation / Silent Mining** | Explicit 3-axis opt-in, `ResourceCommitConfig` caps, `< 1000 ms` `IdleGpuGuard` gaming preemption, thermal & battery pause | `hanzod` `si_at_home.rs`, `hanzo-evo fleet.rs` |

---

## Governance, Upgrades & Backwards Compatibility

1. **Joint HIP/ZIP Amendment Process:** Changes to constitutional thresholds (`12/12` gate set, `max_ortho_leak < 1e-5`, $p < 0.05$ holdout significance, $k = \lfloor 2n/3 \rfloor + 1$ PQ quorum, `1:1` falsification parity, or `expert_tensors_touched == 0`) require a joint HIP/ZIP supermajority ratification (`>= 75%` `$SI` voting weight + open Zoo Labs Foundation technical review window of at least 14 days).
2. **Backwards Compatibility:** HIP-0310 / ZIP-0095 composes cleanly with HIP-1488 (Continuous Learning `.hmempkg`), HIP-1489 (`.hmem` & `RequestMemoryScope`), HIP-1490 (OIP v1 bundles & `.hmem.enc`), HIP-1480 (`$AI`/`$SI` dual-token stack), and HIP-1494 (Mugen bounded multi-timescale evolution). Existing `hanzo-model-profile/v1` checkpoints require zero weight format conversion.

---

## Copyright & License

Copyright © 2026 Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`) & Zoo Labs Foundation (`https://zips.zoo.ngo`). Released under dual `CC0-1.0` / `Apache-2.0` open specification terms.
