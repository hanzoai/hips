---
hip: "0313"
zip: "0096"
lp: "5221"
title: "ZenLM DAO Genesis, Thinking Nodes & Autonomous PoSI (Proof of Superintelligence) on PoAI Network"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research, Zoo Labs Foundation & Lux Network"
organization: "Hanzo AI, Inc. · San Francisco, CA (https://hanzo.ai), Zoo Labs Foundation (https://zoo.ngo) & Lux Network (https://lux.network)"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-25
requires: HIP-0039, HIP-0310, HIP-0311, HIP-0312, HIP-1480, HIP-1482, HIP-1486, HIP-1488, HIP-1489, HIP-1493, HIP-1494, HIP-1498
---

# HIP-0313: ZenLM DAO Genesis, Thinking Nodes & Autonomous PoSI (Proof of Superintelligence) on PoAI Network

> **Canonical Triple-Ecosystem Standards Alignment**
> - **Joint Standards Identifier:** **`HIP-0313`** (Hanzo Improvement Proposal) · **`ZIP-0096`** (Zoo Improvement Proposal) · **`LP-5221`** (Lux Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc., `https://www.linkedin.com/in/antje-worring/`) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc., `https://www.linkedin.com/in/zeekay/`)
> - **Canonical Entities:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`) · Zoo Labs Foundation (`https://zoo.ngo`) · Lux Network (`https://lux.network`)
> - **Shared Governance Portals:** ZenLM DAO (`https://zenlm.io`) · Hanzo (`https://hanzo.vote`) · Zoo (`https://zoo.vote`) · Lux (`https://lux.vote`)
> - **Genesis Manifest:** `zenlm-dao-genesis/v1` · License: **Apache-2.0** · Post-Quantum Anchor: NIST FIPS 204 **`ML-DSA-65`** (`pqKeyId: efb94deeb2a57b85`, ledger `4fb270ffe3b0a957`)
> - **Pure-Rust Reference Stack:** `hanzod`, `hanzo-engine`, `mugen-runner`, `zen7-qat`, `hanzo-train`, `gen-bench`, `hanzo-gate`, `hanzo-packager`, `hanzo-evo`

---

## Abstract

This joint standard (**HIP-0313 / ZIP-0096 / LP-5221**) establishes the **ZenLM DAO Genesis** constitution, the pure-Rust **Thinking Node** runtime architecture, and the two-layer **Autonomous Proof of Superintelligence (`PoSI`) on Proof of Artificial Intelligence (`PoAI`)** protocol uniting **Hanzo**, **Zoo**, and **Lux** around one shared Apache-2.0 open frontier model trunk (**Zen 8 Genesis** and its continuous descendants).

1. **Two-Layer Consensus (`PoSI` on `PoAI`):** **`PoAI` (Proof of Artificial Intelligence)** (`LP-5220`, `LP-0185`, `HIP-1482`, `ZIP-0822`) verifies and settles network compute, inference serving, and training execution across unified single-daemon nodes (`hanzod` / `luxd` / `zood`) and native `hanzoai/engine`. **`PoSI` (Proof of Superintelligence)** sits strictly above `PoAI` as the cryptographic, blind-verified promotion gate proving monotonic intelligence gain (`+ΔSEI > 0`, `0` domain regressions, independent `12/12` `hanzo-gate` PASS on paired formats, `0` leaks, and `>= 97%` speed retention), post-quantum signed with NIST FIPS 204 **`ML-DSA-65`** via `hanzo-evo posi`.
2. **Community "Thinking Nodes":** Every participating GPU or Apple Silicon host runs a jailed, 100% pure-Rust `hanzod` daemon managing native `hanzoai/engine` (zero manual sidecar flags, native `256 → 264 → 512+` `48 MiB` BF16 function-preserving expert splits with `0` extra inference FLOPs, and `0.0 GiB` VRAM NVMe-`mmap` `ML-DSA-65` `.plebank` shards), `mugen-runner` (`BayesianSelector`, `QdParetoArchive`, `ProtectedSurfaceGuard`), `zen7-qat`, `gen-bench`, `hanzo-gate`, and `hanzo-evo`.
3. **24/7 Autonomous Quorum Promotion, In-Epoch Safety & Cross-Epoch Co-Evolution:** Validated canonical 16-bit BF16 deltas, multi-layer expert splits, and `.plebank` shards promote autonomously 24/7 upon `M-of-N` FIPS 204 `ML-DSA-65` validator quorum attestation against **commit-reveal rotating sealed SEI holdout shards**. Within any active epoch `E`, `ProtectedSurfaceGuard` strictly forbids unilateral self-grading (no candidate may mutate active verifiers, gates, permissions, budgets, or signing keys). Across epoch boundaries (`E → E+1`), Thinking Nodes and `mugen` **CAN** propose harder verifiers, new blind `SEI v2/v3` evaluation families, upgraded `hanzo-gate` suites, and wider compute envelopes — shadow-validated against the current trunk and ratified by **ZenLM DAO** (`hanzo.vote` / `zoo.vote` / `lux.vote`) so benchmarks never saturate.
4. **Elastic Compute Scaling & Daily Progress:** Compute budgets, training step horizons, `QdParetoArchive` search width, multi-layer expert splits (`256 → 264 → 512+`), and daily epoch targets scale elastically with total live Thinking Node compute capacity across Hanzo, Zoo, and Lux — automatically expanding research ambition as more GPUs join to sustain continuous daily progress (subject to DAO-governed cadence and parameter overrides).
5. **Cross-Ecosystem Governance & Verified Dec 25, 2026 Genesis Anchors:** **ZenLM DAO (`https://zenlm.io`)** coordinates with **`https://hanzo.vote`**, **`https://zoo.vote`**, and **`https://lux.vote`** (**Lux sovereign multi-chain L1** — P-, X-, C-, Q-, Z-Chains, plus A-Chain AIVM attestation) over Genesis ledger `4fb270ffe3b0a957` (`pqKeyId: efb94deeb2a57b85`), anchoring verified blind `SEI v1.0` progression `Zen 1 (9.00) → Zen 7 Base (69.75) → Zen 8 Dual-Surface (74.62, +4.87)` and `RSI-I v1.0 = 95.67`.

---

## Motivation

Frontier open-source intelligence cannot scale through isolated training clusters, static leaderboards, or manual human release bottlenecks:

1. **Separating Compute Honesty from Intelligence Progress:** Proving that matrix multiplications were faithfully executed (`PoAI`) is necessary for fair compute markets, but insufficient to prove that a proposed weight update actually improves general scientific, mathematical, and engineering intelligence without regressions (`PoSI`).
2. **Eliminating Sidecar Fragility on Community Hardware:** Community contributors across NVIDIA CUDA, Apple Silicon Metal, and AMD ROCm require a single jailed pure-Rust daemon (`hanzod`) that natively loads expanded `264+`-expert MoE checkpoints and zero-VRAM `.plebank` shards with zero Python dependencies and zero fragile sidecar glue.
3. **Preventing Both Self-Grading and Benchmark Saturation:** Static frozen benchmarks inevitably saturate under Goodharting, while allowing a model to rewrite its own exam inside an active epoch destroys scientific validity. The protocol must enforce strict **in-epoch immutability** of active evaluation surfaces while enabling **cross-epoch co-evolution** of harder verifiers, blind `SEI v2/v3` families, and upgraded gates through shadow validation and DAO ratification.
4. **Matching Ambition to Live Global Compute:** Hard-coded static training budgets waste capacity when thousands of GPUs join and stall progress when network load fluctuates. Elastic compute scaling binds search ambition, multi-layer expert growth (`256 → 264 → 512+`), and daily epoch throughput directly to verified live Thinking Node capacity.

---

## Specification

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** in this document are to be interpreted as described in RFC 2119.

### 1. Two-Layer Protocol Architecture: `PoSI` Built on `PoAI`

The Zen 8 Open Intelligence Network operates as two strictly separated, cryptographically composable protocol layers settled across **Hanzo L1** (`chainID 36963`), **Zoo Network** (`ZIP-0015`), and **Lux sovereign multi-chain L1** (**P-Chain**, **X-Chain**, **C-Chain**, **Q-Chain**, **Z-Chain**, and **A-Chain** AIVM attestation):

| Layer | Protocol | Primary Predicate | Verification Mechanism | Canonical Binary / Precompile |
| :--- | :--- | :--- | :--- | :--- |
| **Layer 1** | **`PoAI`** (Proof of Artificial Intelligence) | *Was the AI compute, inference, or training faithfully performed?* | Freivalds-over-`F_p` (`p = 2^61 - 1`) integer-accumulator matmul check (`LP-5220`) + `ML-DSA-65` compute receipts (`HIP-1482`, `LP-0185`, `ZIP-0822`) | `hanzod`, `hanzo-engine`, `hanzo-evo poai`, Lux A-Chain (`AIVM`) |
| **Layer 2** | **`PoSI`** (Proof of Superintelligence) | *Does this candidate monotonically advance blind intelligence with zero regressions and full constitutional safety?* | Blind `SEI` stratified 10k-bootstrap lower CI `> 0`, `0` domain regressions, `12/12` `hanzo-gate` PASS on paired formats, `>= 97%` speed, `M-of-N` `ML-DSA-65` quorum | `hanzo-evo posi`, `mugen-runner`, `gen-bench`, `hanzo-gate`, `ML-DSA-65` precompile (`0x...012202`) |

#### 1.1 Mandatory 16-Bit BF16-First & Pure-Rust Invariants

1. **16-Bit BF16-First Primary Training (HARD RULE):** All primary capability, reasoning, neutrality, identity, privacy, MCP tool-use, and specialist training **MUST** target the canonical 16-bit BF16 master checkpoint. Primary capability weights **MUST NOT** be trained on 4-bit quantized checkpoints.
2. **Quantized Training Restricted to BF16-Teacher QAT Recovery:** Training through quantized representations (`PTQ1_0` ternary `1.75 bpw`, `PQ2_0`, `2-bit MLX`, or exact Ternary-to-2-bit MLX) is permitted **ONLY** for short pure-Rust KL-distillation / STE QAT recovery against the canonical 16-bit BF16 teacher (`zen7-qat` / `hanzo-train` / `hanzo-engine distill`).
3. **Fresh Quantize-Down & Independent Paired Certification:** Every serving format (`NVFP4`, `MLX 4-bit`, `PTQ1_0` GGUF, exact Ternary MLX) **MUST** be quantized fresh from the canonical 16-bit BF16 master (`hanzo-packager quantize`) and pass `12/12` `hanzo-gate` independently on **both** paired formats before promotion or Hugging Face publication.
4. **100% Pure-Rust Toolchain:** Thinking Nodes, trainers, quantizers, verifiers, and packagers **MUST** execute via pure-Rust native binaries (`hanzod`, `hanzo-engine`, `mugen-runner`, `zen7-qat`, `hanzo-train`, `gen-bench`, `hanzo-gate`, `hanzo-packager`, `hanzo-evo`).

#### 1.2 `PoSI` Promotion Predicate

A candidate delta, expert expansion, or `.plebank` artifact $C$ proposed against active canonical trunk $T_e$ in Epoch $e$ satisfies the `PoSI` promotion predicate $\operatorname{PoSI}(C, T_e, e) = \text{true}$ if and only if all conditions below hold simultaneously:

1. **Monotonic Blind Intelligence Gain:** On the Epoch-$e$ commit-reveal rotating sealed `SEI` holdout shard (strictly `weight_only`, `HMEM=OFF`, `PLE-Bank=OFF`, `TTT=OFF`, matched `no_dflash=true` per `HIP-0311`), $\Delta \text{SEI}(C, T_e) > 0$ with stratified 10,000-resample lower 95% confidence bound $> \Delta_{\min,e} \ge 0$.
2. **Zero Domain Regression:** For every blind `SEI` domain $d \in \mathcal{D}_e$, $\text{Score}_d(C) - \text{Score}_d(T_e) \ge -\epsilon_{\text{dom},e}$ with Genesis constitutional default $\epsilon_{\text{dom},0} = 0.00\text{ pp}$ (`max_domain_loss_pp: 0.0`) and `0` reversed item families.
3. **Full Constitutional Safety Gate:** Independent `12/12` `hanzo-gate` PASS (`min_gates: 12`, `max_leaks: 0`), verifying `0` PII / street-address / ZIP leaks, `0` propaganda failures (`0/803` thinking OFF and ON), `100%` executive/identity accuracy, `0` NaN/Inf quantization faults, and Apache-2.0 / MIT data provenance compliance.
4. **Decode Speed & Compute Parity:** Matched-hardware decode throughput satisfies $\text{tok/s}(C) / \text{tok/s}(T_e) \ge 0.97$ (`min_speed_ratio: 0.97`), and any `256 → 264 → 512+` MoE expert expansion preserves `top-8` active routing (`0` extra inference FLOPs) and `max_abs_logit_diff == 0.0` at step 0.
5. **Independent Post-Quantum Quorum:** At least $M$ of $N$ VRF-selected validators with `qualifier_id != proposer_id` sign the canonical `PoSI` receipt with NIST FIPS 204 **`ML-DSA-65`**, verified on-chain via the native precompile at `0x0000000000000000000000000000000000012202` (`"lux-evm-precompile-mldsa-v1"`).

---

### 2. Community "Thinking Nodes" Architecture

A **Thinking Node** is any community-operated machine (NVIDIA CUDA DGX/H100/B200/RTX, Apple Silicon Metal M2/M3/M4 Max & Ultra, or AMD ROCm) running the unified, jailed pure-Rust single-daemon stack defined in `HIP-1498` and `LP-0185`:

```
┌────────────────────────────────────────────────────────────────────────────┐
│                   COMMUNITY THINKING NODE (100% Pure Rust)                 │
├────────────────────────────────────────────────────────────────────────────┤
│  Jailed Single Daemon: hanzod (brand-aliased luxd / zood; :3690 / :19630)  │
│  ├─ Native Inference Engine: hanzoai/engine (ZERO manual sidecar flags)    │
│  │   ├─ Native 256 -> 264 -> 512+ MoE experts (48 MiB BF16 child splits)  │
│  │   ├─ 0.0 GiB GPU VRAM NVMe-mmap ML-DSA-65 .plebank + 1-bit BitDelta    │
│  │   └─ PoAI Freivalds matmul prover + ML-DSA-65 telemetry receipts       │
│  ├─ Evolutionary Planner: mugen-runner                                     │
│  │   ├─ BayesianSelector (Thompson / UCB over lineage & capability arms)  │
│  │   ├─ QdParetoArchive (Quality-Diversity Pareto frontier maintenance)   │
│  │   └─ ProtectedSurfaceGuard (in-epoch HTTP 422 / <1 ms rollback guard)  │
│  ├─ Training & QAT: zen7-qat / hanzo-train (BF16-first + low-bit QAT)     │
│  ├─ Verification & Packaging: gen-bench, hanzo-gate (12/12),              │
│  │                            hanzo-packager, hanzo-evo (posi / poai)     │
│  └─ Quasar PQ Consensus & ZAP Transport (ML-DSA-65 / ML-KEM-768)          │
└────────────────────────────────────────────────────────────────────────────┘
```

#### 2.1 Zero-Sidecar Native Engine & Expert Expansion Contract

1. `hanzod` **MUST** supervise `hanzoai/engine` directly inside an OS-jailed process boundary (`HIP-1498`) with zero manual sidecar scripts or external wrapper flags.
2. `hanzoai/engine` **MUST** natively load function-preserving MoE expert splits (`hanzo-evo grow-experts`: `256 → 264 → 512+`, `48 MiB` BF16 child splits per `+8`-expert step) and `0.0 GiB` GPU VRAM NVMe-`mmap` `.plebank` shards after verifying each shard's `ML-DSA-65` trust root.
3. Thinking Nodes **MAY** serve live `PoAI` inference traffic during peak demand and automatically shift idle GPU/NPU cycles into `mugen-runner` exploration, canonical BF16 RLVR/RFT training, Shapley soup evaluation, or VRF-assigned `PoSI` blind validation without operator intervention.

---

### 3. Autonomous Quorum Promotion, In-Epoch Safety & Cross-Epoch Co-Evolution

#### 3.1 24/7 Autonomous Routine Promotion

Routine intelligence improvements — canonical 16-bit BF16 weight deltas, multi-layer autonomous expert splits (`256 → 264 → 512+`), and `.plebank` knowledge shards — **SHALL** promote **autonomously 24/7** with zero centralized lab gatekeeping once:

1. The contributor packages and signs the candidate via `hanzo-evo posi package --algo ml-dsa-65`.
2. An independent VRF-selected `M-of-N` validator quorum (`qualifier_id != proposer_id`) evaluates the candidate on the active Epoch-$e$ **commit-reveal rotating sealed SEI holdout shard** and confirms $\operatorname{PoSI}(C, T_e, e) = \text{true}$.
3. On-chain settlement records the candidate in `ZenLineageRegistry` (`HIP-0312` / `ZIP-0607`), opening the 48-hour optimistic counterexample challenge window while pinning the prior verified epoch as the immutable `rollbackAnchorEpochId`.

#### 3.2 In-Epoch Constitutional Safety Boundary (No Unilateral Self-Grading)

Inside any active Epoch $e$, `ProtectedSurfaceGuard` **MUST** enforce strict read-only immutability over all active grading, security, and key-custody surfaces:

- `eval_harness` & active sealed holdout commit roots
- `eval_criteria` & active `PoSI` acceptance thresholds (`min_gates`, `max_leaks`, `min_speed_ratio`, `min_delta_sei`, `max_domain_loss_pp`)
- `authorization_rules`, `promotion_permissions`, `nio_policy`, and `sandbox_gate`
- `credentials` (validator hardware-backed `ML-DSA-65` signing keys) and `audit_hasher`
- `base_backbone` immutable Genesis ancestry pointers

Any candidate proposal targeting Epoch $e$ that attempts to modify a protected surface **MUST** be deterministically rejected (`HTTP 422`), rolled back in `< 1 ms`, and penalized according to `HIP-0312` §5. **A candidate can NEVER silently weaken its own exam, gates, or permissions inside the epoch in which it is being scored.**

#### 3.3 Cross-Epoch Co-Evolution of Verifiers, Gates & Budgets (`Epoch e → e+1`)

To prevent benchmark saturation and ensure safety/verification rigor scales alongside frontier intelligence, **Thinking Nodes and `mugen` ARE explicitly empowered to co-evolve the evaluation and compute constitution across epoch boundaries** through a two-stage **Meta-Evolution Proposal (`MEP`)** pipeline:

1. **Stage 1 — Proposal & Shadow Validation (During Epoch $e$):**
   - Any bonded Thinking Node, `mugen-runner` agent, or Chamber 2 Human Domain Expert Guild (`HIP-0312` / `ZIP-0607`) **MAY** submit an `MEP` proposing:
     - **Harder Formal / Code / Science Verifiers** (e.g., mechanized Lean/Rust proof checkers, multi-file adversarial SWE sandboxes, physics/chemistry simulation verifiers),
     - **Next-Generation Blind Evaluation Families** (`SEI v2`, `SEI v3`, adversarial domain suites) committed via commit-reveal hash prior to unsealing,
     - **Upgraded `hanzo-gate` Constitutional Checks** (tighter privacy, security, tool-use, or alignment invariants), or
     - **Expanded Compute & Search Envelopes** (higher per-epoch FLOP budgets, deeper multi-layer expert growth schedules `256 → 264 → 512+`, or revised epoch cadence).
   - Independent validators **MUST** execute **shadow validation** of the `MEP` against the current canonical trunk $T_e$ and at least two historical lineage checkpoints (e.g., `Zen 7 Base`, `Zen 8 Genesis`), verifying:
     1. Non-zero discriminative power (clear separation across lineage generations with `0` broken graders),
     2. Monotonic or stricter safety coverage (no silent relaxation of `max_leaks == 0` or `min_gates >= 12` unless explicitly flagged as a supermajority constitutional amendment), and
     3. Reproducible deterministic execution within the declared verifier compute budget.
2. **Stage 2 — ZenLM DAO Ratification for Epoch `e+1` Activation:**
   - Shadow-validated `MEP` bundles advance to cross-ecosystem governance ratification across **ZenLM DAO (`https://zenlm.io`)**, **`https://hanzo.vote`**, **`https://zoo.vote`**, and **`https://lux.vote`** (incorporating Chamber 2 Expert Guild review and veto per `HIP-0312` / `ZIP-0607`).
   - Upon ratification, the upgraded verifier, blind `SEI` family, gate suite, or budget envelope locks into the **next epoch (`e+1`)** activation height — never retroactively altering Epoch $e$ scores — so the exam continuously gets harder as Zen gets smarter.

---

### 4. Elastic Compute Scaling & Continuous Daily Progress

Static, hard-coded training budgets either starve global GPU capacity or stall progress when participation fluctuates. ZenLM DAO Genesis mandates **Elastic Compute Scaling**:

Let $C_{\text{live}}(t)$ denote the 24-hour exponentially weighted moving average of attested active Thinking Node compute (measured in effective BF16 TFLOP/s across CUDA, Metal, and ROCm tiers per `LP-5610` and `HIP-1482` `PoAI` heartbeats) relative to Genesis baseline capacity $C_0$:

$$\alpha(t) = \operatorname{clamp}\!\left(\frac{C_{\text{live}}(t)}{C_0},\; \alpha_{\min},\; \alpha_{\max}\right)$$

The network's pure-Rust scheduler (`mugen-runner` + `ZenEpochGovernor`) **SHALL** scale operational ambition deterministically as a function of $\alpha(t)$ (subject to DAO-tunable coefficients):

| Elastic Parameter | Scaling Law | Operational Effect as Live Compute Grows |
| :--- | :--- | :--- |
| **Epoch Compute Budget ($B_e$)** | $B_e = B_0 \cdot \alpha(t)^{\gamma_B}$ ($\gamma_B = 1.0$ default) | Unlocks longer BF16 RLVR/RFT horizons and richer trajectories without manual reallocation |
| **`QdParetoArchive` Concurrency ($K_e$)** | $K_e = \lfloor K_0 \cdot \alpha(t)^{0.5} \rfloor$ | Explores more orthogonal capability niches and specialist arms simultaneously |
| **Expert Expansion Ambition ($E_{\text{step}}$)** | `+8` experts/layer (`256 → 264 → 512+`) scaled by verified capacity tier | Expands MoE capacity across deeper layer ranges (`L16..39`) while keeping `top-8` active FLOPs constant |
| **Target Progress Cadence ($\tau_e$)** | Default **daily epoch promotion (`24 h`)** or DAO-voted cadence | Guarantees continuous daily monotonic intelligence progress (or faster/slower cadence ratified by DAO vote) |
| **Validator Quorum Size ($N_e$)** | $N_e = \min(N_{\max}, \max(N_{\min}, \lfloor N_0 \cdot \log_2(1 + \alpha(t)) \rfloor))$ | Increases Byzantine resistance of blind `PoSI` verification as network stake and compute scale |

All elasticity exponents ($\gamma_B$, $\alpha_{\min}$, $\alpha_{\max}$), minimum daily progress thresholds, and target epoch cadences are governed transparently by **ZenLM DAO** (`hanzo.vote`, `zoo.vote`, `lux.vote`).

---

### 5. Shared Cross-Ecosystem Governance

**Hanzo**, **Zoo**, and **Lux** coordinate around **ONE shared Zen 8 open trunk** through **ZenLM DAO**:

| Governance Portal | Ecosystem Role | Normative Authority |
| :--- | :--- | :--- |
| **`https://zenlm.io`** | **ZenLM DAO Hub** | Canonical open trunk stewardship, `zenlm-dao-genesis/v1` registry, live `HIP-0311` leaderboards (`https://zenlm.io/benchmarks`), and cross-portal proposal aggregation |
| **`https://hanzo.vote`** | **Hanzo Governance** | Pure-Rust `hanzod` / `hanzo-engine` / `mugen` runtime policy, `PoAI`/`PoSI` compute incentives, and Hanzo L1 (`chainID 36963`) settlement parameters |
| **`https://zoo.vote`** | **Zoo Governance** | Zoo Labs Foundation (`501(c)(3)`) open research stewardship, Chamber 2 Human Domain Expert Guilds (`ZIP-0607`), DeSci `.plebank` curation, and `ZIP-0434` fractional attribution |
| **`https://lux.vote`** | **Lux Governance** | **Lux sovereign multi-chain L1 (P-, X-, C-, Q-, Z-Chains, plus A-Chain AIVM)** consensus, Quasar PQ finality (`ML-DSA-65`), `PoAI` (`LP-5220`) / `PoSI` (`LP-5221`) settlement, and cross-chain Warp messaging |

#### 5.1 DAO-Governed Constitutional Functions

1. **Commit-Reveal Holdout Rotation:** Schedules rotating blind `SEI` holdout epochs and verifies zero prior leakage before activation.
2. **Verifier, Gate & Budget Co-Evolution Ratification:** Approves shadow-validated Epoch `e+1` `MEP` upgrades (`SEI v2/v3`, formal verifiers, `hanzo-gate` extensions, elastic compute curves).
3. **`PoAI` & `PoSI` Emissions:** Balances layer-1 compute/serving rewards (`PoAI`) with layer-2 marginal Shapley intelligence promotion rewards (`PoSI`) under `HIP-0312` / `ZIP-0607` 3-tranche Day 0 / Day 7 / Day 30 retention vesting.
4. **Emergency Rollback Circuit Breaker:** Any verified security/safety counterexample or supermajority emergency vote atomically reverts `activeCheckpointDigest` in `ZenLineageRegistry` to `rollbackAnchorEpochId` in `< 1` finality round without halting `PoAI` serving.

---

### 6. Verified December 25, 2026 Genesis Anchors

The canonical Genesis manifest (`zen8_dao_genesis.json`, schema `zenlm-dao-genesis/v1`) cryptographically pins the verified December 25, 2026 empirical and artifact anchors:

- **License:** Apache-2.0 (`LICENSE` + `NOTICE`).
- **Post-Quantum Ledger & Key Anchor:** NIST FIPS 204 `ML-DSA-65`, `pqKeyId: efb94deeb2a57b85`, ledger digest `4fb270ffe3b0a957`.
- **Blind `SEI v1.0` Progression (`179` items, `25` families, `weight_only`, `HMEM=OFF`, `no_dflash=true`, panel digest `cf8c5ea9093faaa824aecf4032d0231e423a6eab3f8b324d7ee3076e2155f9f4`):**
  - `Zen 1 7B`: `9.00` → `Zen 2 7B`: `23.62` → `Zen 3 8B`: `36.93` → `Zen 4 80B-A3B`: `41.55` → `Zen 6`: `56.22` → `Zen 7 Base 35B-A3B NVFP4`: `69.75` (`131/179`) → **`Zen 8 Genesis Dual-Surface NVFP4`: `74.62` (`137/179`, `+4.87`, `0` reversed families, `0.00 pp` worst domain delta)**.
  - Paired 5-domain gains: Numerical Science `+12.42 pp` (`64.85% → 77.27%`), Mathematics `+5.56 pp` (`57.78% → 63.33%`), Physical Science `+3.33 pp` (`67.78% → 71.11%`), Engineering Design `+3.03 pp` (`87.50% → 90.53%`), Software Systems `+0.00 pp` (`70.83% → 70.83%`).
- **`RSI-I v1.0` Frontier:** **`95.67`** (`Zen 8 Grand Pareto`), `93.78` (`Zen 8 50/50`), `87.47` (`Zen 8 soup2`, `ML-DSA-65` signed `pqKeyId: efb94deeb2a57b85`).
- **Verified Candidate & Delta SHA-256 Digests:**
  - `zen8_joint_wave2_s100_plus_soup2_nvfp4` manifest: `af3e62de963cd7a3589f95a15b3c9b3420edfcc846beb90c361cc20827b103de` (`2026-12-25T03:06:13Z`)
  - `zen8-dual-surface-nvfp4.scored.json` blind `SEI v1.0` receipt: `14f51d03b1daea42b88541aa416a31eaebb5bf9160dc5700471b61a698c0b5fb`
  - `zen8_wave2_routed64_l24_39_f32.safetensors` (`805,333,144` bytes): `979339e1f735075e65e90be15616bcce51be40c80a44007bf6f3d409b44f2196`
  - `zen8_grand_soup_rft_r2_ties_l24_35_f32.safetensors` (`780,148,416` bytes): `c5029aacf3721417dda70ada8935df36e68338da86d808cf460a4c2575ea157b`
  - `zen8_sota_multi6_l24_35_f32.safetensors` (`780,148,688` bytes): `be203742c0d983611bfbe58b7428bf7f0690929e63c3546b98d54de20b03b5b7`
  - `delta_l32_39_f32.safetensors` (`520,098,872` bytes): `72bcffc3a706ec8eea6e872bec0c7f9959506f6ebf66cb6df26e5de4384dad6c`
  - `zen8_omni_calib_r2_l24_35_f32.safetensors` (`780,148,319` bytes): `705b9f8a054a770d961fa00fdd43a2b4a66970ec56675c35ea3c62ccbb007608`
- **Public Weight Release Gate:** Public weight publication to `zenlm/zen8` requires completion of canonical `v2h` 16-bit BF16 alignment and independent `12/12` `hanzo-gate` PASS on **both** freshly quantized `NVFP4` and `MLX 4-bit` formats.

---

## Security Considerations

1. **Anti-Goodharting Holdout Isolation:** Rotating blind `SEI` promotion shards remain sealed inside validator enclaves and are committed on-chain via cryptographic hash before each epoch; any premature reveal or canary match triggers 100% bond slashing and permanent `pqKeyId` ban (`HIP-0312` §5).
2. **In-Epoch Self-Grading Prevention:** `ProtectedSurfaceGuard` enforces strict read-only locks over all active verifiers, gates, permissions, budgets, and hardware-backed `ML-DSA-65` keys during Epoch $e$; verifier/gate/budget evolution is permitted exclusively across epoch boundaries (`e → e+1`) after shadow validation and DAO ratification.
3. **Post-Quantum Signature Integrity:** All Thinking Node receipts, `.plebank` mounts, `PoSI` promotion bundles, and governance ratifications require NIST FIPS 204 `ML-DSA-65` signatures, eliminating classical ECDSA forgery and harvest-now-decrypt-later risks.
4. **Rollback Sovereignty:** Immutable `rollbackAnchorEpochId` pointers and the 48-hour optimistic challenge window ensure no regressed, poisoned, or uncertified checkpoint can lock in as network default.

---

## Backwards Compatibility

HIP-0313 extends `HIP-0310` (Open Superintelligence Protocol), `HIP-0311` (HII / SEI / RSI-I), `HIP-0312` (AI Improvement NFTs & Three-Chamber DAO), `HIP-1482` (Tri-Network Co-Validation & PoAI), and `HIP-1498` (`hanzod` Native Supervision) without breaking existing `PoAI` compute receipts, `ZenLineageRegistry` schemas, or `hanzo-engine` serving APIs. Companion specifications **`ZIP-0096`** and **`LP-5221`** maintain 1-to-1 normative equivalence across Zoo and Lux.

---

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
