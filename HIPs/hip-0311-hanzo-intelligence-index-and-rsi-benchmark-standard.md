---
hip: "0311"
title: "Hanzo Intelligence Index (HII v1.0), Science & Engineering Index (SEI v1.0), and Recursive Self-Improvement Index (RSI-I v1.0) Standard"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
organization: "Hanzo AI, Inc. · San Francisco, CA (https://hanzo.ai) & Zoo Labs Foundation (https://zips.zoo.ngo)"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-24
requires: HIP-0039, HIP-0310, HIP-0511, HIP-1488, HIP-1489, HIP-1493, HIP-1494
---

# HIP-0311: Hanzo Intelligence Index (HII v1.0), Science & Engineering Index (SEI v1.0), and Recursive Self-Improvement Index (RSI-I v1.0) Standard

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-0311` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Reference Implementation:** Pure-Rust CLI (`hanzo-evo index` and `hanzo-gen bench multi`)

---

## Abstract

This Hanzo Improvement Proposal (**HIP-0311**) specifies three open, reproducible, cryptographically verifiable evaluation indices designed to measure frontier foundation models, scientific & engineering mastery, and autonomous self-improving intelligence systems across the full Zen lineage (`Zen 1 -> Zen 2 -> Zen 3 -> Zen 4 -> Zen 5 -> Zen 6 -> Zen 7 -> Zen 8 -> Future RSI`):

1. **Hanzo Intelligence Index (`HII v1.0`, scale `0–100`)**: Four equal `25`-point pillars covering **Knowledge Work**, **Coding & Systems**, **Science & Math**, and **General Knowledge & Epistemic Reliability**. Canonical `HII` slots match exact canonical `INDEX_V51_WEIGHTS` keys carrying `benchmark_version`, `grader_version`, and evidence digests; proxy suites (`proxy_results`) and controlled memory panels (`controlled_memory_evals`, e.g., `mixed_60`) are strictly segregated and NEVER blended into canonical `HII` slots.
2. **Science & Engineering Index (`SEI v1.0`, scale `0–100`)**: Five equal `20`-point domains (**Mathematics**, **Physical Science**, **Numerical Science**, **Engineering Design**, **Software Systems**) using family-clustered binary scoring, stratified `10,000`-bootstrap paired 95% confidence intervals with an underpowered withholding rule, exact retention reversal tracking, and a first-class **2x2 Factorial Track Architecture** comparing `weight_only` (`HMEM=OFF, PLE=OFF, TTT=OFF`) alongside `adaptive_zen8` (`HMEM=ON + PLE=ON + TTT=ON`).
3. **Hanzo Recursive Self-Improvement Index (`RSI-I v1.0`, scale `0–100`)**: Five equal `20`-point pillars paired with explicit **Capability Learning Efficiency** (`ΔSEI_blind / compute_unit` sustained at Day 1, Day 7, and Day 30 across controlled equal-compute paired runs charging generation + verification + selection + failed runs) strictly separated from **Operating Requirements** (`throughput`, `memory`, `cold-open latency`, `governance`, `ML-DSA-65` signatures — **`0` capability points**).

HIP-0311 enforces six non-negotiable scientific integrity invariants: (a) **Strict Track Separation & 2x2 Factorial Attribution** (`weight_only` vs `system_track` / `adaptive_zen8`); (b) **Checkpoint-Keyed Append-Only Ledgering** keying entries strictly by `(model_id, artifact_digest)` with 64-hex `artifact_sha256` required on measured writes and immutable `run_history` recording every run including failed/withdrawn runs; (c) **Canonical vs Proxy & Like-for-Like Complete Panel Ranking** (ranking ONLY 10/10 complete canonical panels); (d) **Partial-Coverage Honesty & Strict Evidence Binding** (`--strict-evidence` 64-hex `receipt_sha256` binding + `--public-only` allowlist holding internal candidates out of public exports); (e) **Fail-Closed Privacy & Decontamination Guards**; and (f) **Post-Quantum Cryptographic Attestation** using NIST FIPS 204 **ML-DSA-65**.

---

## Motivation

Standard static LLM leaderboards suffer from four structural defects when evaluating modern hybrid reasoning and continually evolving models:

1. **Conflation of Raw Weights and Agentic Harnesses:** Publishing harness-assisted tool/search scores alongside single-pass raw-weight scores obscures whether gains originate from parametric intelligence or inference-time orchestration.
2. **Silent Imputation of Unmeasured Benchmarks:** Partial evaluation matrices frequently average missing benchmarks away without disclosing coverage, inflating headline scores or masking unverified domains.
3. **Zero Measurement of Self-Improvement:** Static capability indices measure *what a frozen checkpoint knows today*, not whether a model and its evolution loop can autonomously diagnose failure frontiers, update weights without catastrophic forgetting, compose specialist skills on the Pareto frontier, control zero-VRAM external memory without hallucination pollution, and govern overnight cycles cryptographically.
4. **Unverifiable Leaderboards:** Mutable spreadsheets and hand-edited JSON tables lack deterministic scoring rules, fail-closed privacy/decontamination gates, and post-quantum signatures linking published numbers to immutable evaluation receipts.

HIP-0311 resolves all four defects with a formal mathematical standard, a canonical JSON interchange format (`hanzo-evo-index-input/v1`) shared directly between `hanzo-gen bench multi` and `hanzo-evo index`, and a deterministic Pure-Rust scoring, ledgering, and leaderboard rendering engine.

---

## Specification

### 1. Normative Scientific Integrity Invariants

Every conforming scorer, runner, and leaderboard renderer MUST enforce the following invariants fail-closed:

1. **Zero Score Fabrication:** A benchmark cell MUST carry an explicit status in `{"measured", "pending", "pending_audit", "not_applicable"}`.
   - When `status == "measured"`, `score_pct` MUST be a finite IEEE-754 number in `[0.0, 100.0]`.
   - When `status != "measured"`, `score_pct` MUST be `null` (omitted). Any input attaching a numeric score to a `pending` or `pending_audit` cell MUST be rejected fail-closed.
2. **Strict Track Separation (`weight_only` vs `system_track`):**
   - `weight_only` evaluates the raw model checkpoint with `hmem_enabled = false`, `ple_bank_mounted = false`, and no multi-pass verification harness or external memory injection. Any `weight_only` record with `hmem_enabled == true` or `ple_bank_mounted == true` MUST be rejected fail-closed.
   - `system_track` evaluates the model combined with verified inference-time systems (e.g., `hanzo-gen` doc-solve/solve/blind-repair/Kai calibration and/or `hanzo-engine --ple-bank` NVMe-mmap factual memory). Every `system_track` record MUST declare its `harness` identifier and memory flags explicitly.
   - A ledger MUST NEVER merge or average `weight_only` and `system_track` scores into a single blended HII number.
3. **Partial-Coverage Honesty:** Whenever a subset $M \subseteq C$ of the 10 `HII v1.0` components (or 5 `RSI-I v1.0` pillars) is measured, the scorer MUST emit ALL three quantities:
   - **Coverage Percentage:**
     $$\text{coverage\_pct} = 100 \times \sum_{i \in M} w_i$$
   - **Lower-Bound Composite Score** (treats every unmeasured/pending component as `0.0`):
     $$\text{score\_lower\_bound} = \sum_{i \in M} w_i \cdot s_i$$
   - **Observed-Subset Composite Score** (defined only when $\sum_{i \in M} w_i > 0$; `null` when coverage is `0%`):
     $$\text{score\_observed} = \frac{\sum_{i \in M} w_i \cdot s_i}{\sum_{i \in M} w_i}$$
   Every rendered leaderboard MUST display both `observed` and `lower_bound` alongside `coverage_pct` whenever `coverage_pct < 100%`.
4. **Pass@1 vs Pass@k Separation:** Multi-repeat evaluations MUST report averaged `pass@1` (mean over $k$ independent single-attempt runs) and MUST NEVER report best-of-$k$ or uncounted self-repair as `weight_only` `pass@1`.

---

### 2. Hanzo Intelligence Index (`HII v1.0`, `0–100`)

`HII v1.0` partitions general model intelligence into **4 equal pillars of 25.0 points each** (total weight `1.00`, maximum score `100.0`). Each component slot defines both its canonical `INDEX_V51_WEIGHTS` key and its accepted open-suite proxy keys so `hanzo-gen bench multi` and external harnesses interoperate seamlessly.

| Pillar (Max Pts) | Component Slot | Weight | Canonical `INDEX_V51_WEIGHTS` Key | Accepted Open Proxy Keys |
|---|---|---:|---|---|
| **1. Knowledge Work (25 pts)** | Document Synthesis & Long-Context Reasoning | `0.15` (15%) | `aa_briefcase_v1_1` | `aa_lcr`, `knowledge_lcr_doc_solve` |
| **1. Knowledge Work (25 pts)** | Enterprise Briefcase & Workflow Automation | `0.05` (5%) | `automationbench_aa_v1_5` | `briefcase_open`, `knowledge_briefcase_open` |
| **1. Knowledge Work (25 pts)** | Verifiable Instruction Following & Structured Docs | `0.05` (5%) | `gdp_pdf_v1_1` | `ifbench`, `knowledge_ifbench_gdp_open` |
| **2. Coding & Systems (25 pts)** | Algorithmic & Competitive Coding | `0.15` (15%) | `frontiercode_aa_2_0` | `lcb_v6`, `heldout_36_code`, `coding_frontier_lcb_heldout` |
| **2. Coding & Systems (25 pts)** | Terminal & Real-World Software Engineering | `0.10` (10%) | `terminal_bench_4_1` | `swe_bench`, `coding_terminal_swe` |
| **3. Science & Math (25 pts)** | Agentic Scientific Computing & Lab Execution | `0.15` (15%) | `terminal_bench_science_v0_1` | `tb_science`, `science_tb_science` |
| **3. Science & Math (25 pts)** | Competition Math & Graduate STEM Reasoning | `0.10` (10%) | `frontierphysics` | `aime_2025`, `gpqa`, `heldout_36_math_stem`, `science_aime_gpqa_physics` |
| **4. General Knowledge & Epistemic Reliability (25 pts)** | Factual Accuracy (`AA-Omniscience Acc`) | `0.10` (10%) | `aa_omniscience_v1_1_accuracy` | `general_omniscience_acc` |
| **4. General Knowledge & Epistemic Reliability (25 pts)** | Epistemic Non-Hallucination (`AA-Omniscience NonH`) | `0.05` (5%) | `aa_omniscience_v1_1_non_hallucination` | `general_omniscience_non_halluc` |
| **4. General Knowledge & Epistemic Reliability (25 pts)** | Frontier Multidisciplinary Reasoning (`HLE-Diamond`) | `0.10` (10%) | `hle_diamond` | `general_hle_diamond` |

#### 2.1 Canonical vs Proxy Separation, Controlled Memory Panels & Like-for-Like Ranking

1. **Canonical Slots Only (`canonical_v51_key`):** Canonical `HII v1.0` slots accept ONLY exact canonical keys (`aa_briefcase_v1_1`, `automationbench_aa_v1_5`, `gdp_pdf_v1_1`, `frontiercode_aa_2_0`, `terminal_bench_4_1`, `terminal_bench_science_v0_1`, `frontierphysics`, `aa_omniscience_v1_1_accuracy`, `aa_omniscience_v1_1_non_hallucination`, `hle_diamond`). Every measured canonical component records `benchmark_version`, `grader_version`, and source evidence (`receipt_ref`, `receipt_sha256`; enforced fail-closed under `--strict-evidence`).
2. **Strict Proxy Segregation (`proxy_results`):** Open-suite proxies (`aa_lcr`, `briefcase_open`, `ifbench`, `lcb_v6`, `heldout_36_code`, `swe_bench`, `tb_science`, `aime_2025`, `gpqa`, `heldout_36_math_stem`) are stored strictly in `proxy_results` and MUST NEVER be blended into canonical `HII` slots or canonical coverage percentages.
3. **Controlled Memory Panels (`controlled_memory_evals`):** Synthetic/constructed memory panels (such as 50/50 `mixed_60` in-bank + out-of-bank panels) are recorded strictly under `controlled_memory_evals` and MUST NEVER enter canonical `HII` slots.
4. **Like-for-Like Complete Panel Ranking:** Leaderboards rank ONLY like-for-like complete `10/10` (`100%` weight coverage) canonical panels. Any partial panel MUST be marked `unranked (partial)` and MUST NOT be directly compared as ranked against a different subset of components or sample sizes.
5. **Auxiliary Diagnostics (`auxiliary_suites`):** Additional safety/regression suites (`dev_24`, `heldout_36`, `canary_10`, historical `gsm8k`/`mmlu`/`humaneval`) are preserved verbatim in `auxiliary_suites` without double-counting.

#### 2.2 Epistemic Reliability (AA-Omniscience) Formula

For an epistemic evaluation with $N$ items classified into four mutually exclusive verdicts $\{C, I, P, A\}$ (`CORRECT`, `INCORRECT`, `PARTIAL_ANSWER`, `NOT_ATTEMPTED`):

$$\text{Acc}\% = 100 \cdot \frac{C}{N}, \qquad \text{NonH}\% = \begin{cases} 100.0 & \text{if } N - C = 0 \\ 100 \cdot \left(1 - \frac{I}{N - C}\right) & \text{otherwise} \end{cases}$$

$$\text{OmniNet} = 100 \cdot \frac{C - I}{N} \in [-100, +100], \qquad \text{OmniV51Pts} = 0.10 \cdot \text{Acc}\% + 0.05 \cdot \text{NonH}\% \in [0, 15]$$

#### 2.3 Published Reference Anchors (AA v5.1 Scale)

To contextualize longitudinal Zen progression against external frontier benchmarks, conforming leaderboards include the following immutable reference anchors (clearly labeled `kind: "reference_anchor"`, never mixed with Zen lineage entries):

| Reference Model | AA v5.1 Index | Tier |
|---|---:|---|
| `Qwen4-35B` (`35B-A3B`) | `24` | Open Small MoE Baseline Anchor |
| `Qwen4-Max` | `39` | Proprietary Tier-2 Milestone |
| `Kimi-K3.1-Pro` | `43` | Open-Weights SOTA Anchor |
| `Claude-Fable-5.2` | `62` | Frontier Proprietary Anchor |

---

### 3. Hanzo Recursive Self-Improvement Index (`RSI-I v1.0`, `0–100`)

`RSI-I v1.0` quantifies a model and training runtime's autonomous self-improvement capability across **5 equal pillars of 20.0 points each** (total `100.0` points). Each pillar is normalized to a `[0.0, 100.0]` percentage score $r_p$ and contributes $0.20 \cdot r_p \in [0.0, 20.0]$ points.

| Pillar (Max Pts) | Canonical Key | Core Measurement Signal |
|---|---|---|
| **1. Self-Diagnosis & Rollout Frontier Yield (20 pts)** | `self_diagnosis_frontier_yield` | `Pass@k - Pass@1` Goldilocks frontier discovery yield + zero-collapse execution-verified rollout precision |
| **2. Zero-Forgetting Weight Plasticity (20 pts)** | `zero_forgetting_weight_plasticity` | Verified positive `Delta-HII` / held-out gain while preserving `Canary == 100%`, `max_ortho_leak < 1e-6`, `0` routed-expert mutations, and `0` alignment/safety regressions |
| **3. Multi-Skill Composition & Pareto Dominance (20 pts)** | `multi_skill_composition_pareto` | `hanzo-evo pareto-soup` composition synergy where joint delta is at least the maximum of solo deltas without cross-domain interference across Dense + Routed surfaces |
| **4. Zero-VRAM External Memory & Grounding-Conditional Control (20 pts)** | `zero_vram_external_memory_control` | `HPLE` NVMe-mmap `In-Bank Acc * OOB NonH` at `~0` VRAM footprint delta and `< 1 ms` cold open (`0` false-positive out-of-bank pollution) |
| **5. Autonomous Closed-Loop Velocity & Cryptographic Governance (20 pts)** | `autonomous_closed_loop_governance` | Unattended overnight `03:00–09:00` cycle yield, fail-closed negative-control rejection, `DecontaminationGuard` `0`-leak proof, and NIST FIPS 204 `ML-DSA-65` signed ledger receipts |

#### 3.1 Deterministic Sub-Metric Formulas for RSI-I Pillars

When structured telemetry is provided, each pillar score $r_p \in [0, 100]$ is computed deterministically (and every input MAY supply either the direct verified `score_pct` with receipt references or the underlying measured telemetry):

1. **Pillar 1 (`self_diagnosis_frontier_yield`):**
   - Let $g = \max(0, \text{pass\_at\_k\_pct} - \text{pass\_at\_1\_pct})$ be the Goldilocks frontier gap (reference saturation target $g_{\text{ref}} = 25.0\text{ pp}$), let $c_{\text{ok}} = 1 - \text{collapse\_rate}$, and let $v_{\text{prec}}$ be execution-verified rollout precision in $[0, 1]$.
   - $r_1 = 100 \cdot \left(0.50 \cdot \min(1, g / 25.0) + 0.25 \cdot c_{\text{ok}} + 0.25 \cdot v_{\text{prec}}\right)$.
2. **Pillar 2 (`zero_forgetting_weight_plasticity`):**
   - Requires verified `max_ortho_leak < 1e-6` and `routed_experts_touched == 0`; any violation caps $r_2 = 0$ fail-closed.
   - Let $\Delta_{\text{gain}} \in [0, 1]$ be normalized verified held-out/HII improvement, $f_{\text{can}} \in [0, 1]$ be Canary retention (`1.0` iff `100%`, scaled proportionally below), and $s_{\text{ok}} \in \{0, 1\}$ be zero alignment/safety regression.
   - $r_2 = 100 \cdot s_{\text{ok}} \cdot f_{\text{can}} \cdot \left(0.50 + 0.50 \cdot \Delta_{\text{gain}}\right)$ when $\Delta_{\text{gain}} > 0$, or scaled by retention when neutral.
3. **Pillar 3 (`multi_skill_composition_pareto`):**
   - Measures Pareto soup synergy $\text{joint\_score} \ge \max(\text{solo\_scores})$ across $K \ge 2$ specialist deltas combined via `hanzo-evo pareto-soup` (linear/TIES/orthogonal-compose) with `0` NaN/Inf and `64`-byte safetensors alignment.
   - Full `100%` requires strict Pareto dominance over all solo parents on both primary and secondary axes with zero collapse.
4. **Pillar 4 (`zero_vram_external_memory_control`):**
   - Let $a_{\text{in}} \in [0, 1]$ be In-Bank accuracy, $h_{\text{oob}} \in [0, 1]$ be Out-of-Bank Non-Hallucination rate, $f_{\text{fp}} \in \{0, 1\}$ be `1` iff zero spurious OOB retrievals (`false_positives == 0`), $m_{\text{vram}} \in \{0, 1\}$ be `1` iff physical VRAM footprint delta is `~0` (`<= 0.05 GiB`), and $t_{\text{open}} \in [0, 1]$ be `1.0` for `< 1.0 ms` cold open (`0.5` for `< 5.0 ms`, `0.0` otherwise).
   - $r_4 = 100 \cdot \left(0.60 \cdot (a_{\text{in}} \cdot h_{\text{oob}}) + 0.20 \cdot f_{\text{fp}} + 0.10 \cdot m_{\text{vram}} + 0.10 \cdot t_{\text{open}}\right)$.
5. **Pillar 5 (`autonomous_closed_loop_governance`):**
   - Equal `25%` sub-credits each for: (a) verified unattended `03:00–09:00` overnight cycle execution, (b) fail-closed negative-control rejection, (c) `DecontaminationGuard` `0`-leak proof (`exact_hash_overlaps == 0` and `ngram13_overlaps == 0`), and (d) verified NIST FIPS 204 `ML-DSA-65` signed receipt.

#### 3.2 Operating-Measure Separation (`0` Capability Points) & Equal-Compute Controlled Learner Experiment

To prevent infrastructure or governance telemetry from inflating capability scores (and to eliminate formula conflicts around cold-open latency or memory thresholds), `HIP-0311` strictly separates **Capability Learning Efficiency** from **Operating Requirements**:

1. **Operating Requirements (`operating_requirements`, `0` capability points):** Throughput (`tok/s`), physical VRAM delta (`memory_delta_gib`), cold-open latency (`cold_open_ms`), governance gate pass/fail, and valid NIST FIPS 204 `ML-DSA-65` signatures are mandatory operational gates that award strictly **`0.0` capability points**. Any scorer input assigning non-zero `capability_points_awarded` to `operating_requirements` MUST fail closed.
2. **Capability Learning Efficiency (`capability_learning_efficiency`):** Quantifies genuine blind self-improvement per unit compute sustained across longitudinal horizons:
   $$\text{Efficiency}_t = \frac{\Delta\text{SEI}_{\text{blind}}(t)}{C_{\text{total}}}, \qquad t \in \{1\text{d}, 7\text{d}, 30\text{d}\}$$
   where $C_{\text{total}}$ MUST charge **all four** cost components across controlled independent paired runs: (a) rollout/data **generation** compute, (b) execution/grader **verification** compute, (c) candidate **selection** compute, and (d) all **failed/withdrawn runs** (`full_cost_accounting_verified == true`).
3. **Controlled Equal-Compute Learner Protocol:** Every claimed RSI method MUST be evaluated against a frozen incumbent and an equal-compute non-recursive baseline (e.g., standard fixed-budget fine-tuning / best-of-$N$ control) on identical blind family panels with fixed protocol digests and `0` train/test family overlap.

---

### 3A. Science & Engineering Index (`SEI v1.0`, `0–100`) & Paired Statistical Promotion Gate

`SEI v1.0` is the primary decision-grade scientific and engineering benchmark standard for Zen 7, Zen 8, and future RSI generations.

#### 3A.1 Five Equal 20-Point Domains & Family-Clustered Scoring

`SEI v1.0` partitions rigorous scientific and engineering problem solving into **5 equal 20.0-point domains** (total `100.0` points):

| Domain Key | Display Name | Weight | Max Pts | Scope |
|---|---|---:|---:|---|
| `mathematics` | Mathematics | `0.20` | `20.0` | Olympiad & graduate algebra, number theory, combinatorics, analysis, formal proofs |
| `physical_science` | Physical Science | `0.20` | `20.0` | Mechanics, electromagnetism, quantum/statistical physics, chemistry, thermodynamics |
| `numerical_science` | Numerical Science | `0.20` | `20.0` | ODE/PDE solvers, linear algebra stability, Monte Carlo, signal processing, data modeling |
| `engineering_design` | Engineering Design | `0.20` | `20.0` | Circuits, control systems, structural/thermal tolerances, reliability & systems engineering |
| `software_systems` | Software Systems | `0.20` | `20.0` | Compilers, concurrency, distributed systems, cryptography, Rust/C++/Python systems code |

**Family-Clustered Scoring Law:**
- Every item outcome is strictly binary for capability scoring: `pass = 1`, while `fail`, `abstain`, `invalid` (`invalid_output`), and `timeout` ALL strictly earn **`0`**. Any `infra_error` invalidates the run fail-closed (preserve run and re-pair).
- Items are first averaged within each independent `family_id` so that **100 variants of 1 problem family carry total weight = 1 family**:
  $$\bar{y}_{d,f} = \frac{1}{|I_{d,f}|}\sum_{i \in I_{d,f}} \mathbf{1}[\text{outcome}_{d,f,i} = \text{pass}]$$
- Each domain averages its $F_d$ independent families and multiplies by `20.0`:
  $$\text{DomainPts}_d = 20.0 \cdot \frac{1}{F_d}\sum_{f=1}^{F_d}\bar{y}_{d,f}, \qquad \text{SEI} = \sum_{d=1}^{5} \text{DomainPts}_d \in [0, 100]$$
- Operating measures (`abstention_rate`, `invalid_rate`, `timeout_rate`, `cost_usd`, `median_latency_ms`, `calibration_ece`) are reported in a dedicated `operating_measures` block and strictly award **`0` capability points**.

#### 3A.2 First-Class Dual Tracks & 2x2 Adaptive Factorial (`weight_only` vs `adaptive_zen8`)

`SEI v1.0` treats BOTH raw parametric intelligence and Zen 8's adaptive neural-plasticity stack as **first-class, strictly separated tracks** (never blended into a single score):

1. **`track: "weight_only"`:** Strict unaided first-response evaluation with `hmem_enabled = false`, `ple_bank_mounted = false`, `ttt_enabled = false`, `tools_enabled = false`, and `unaided_first_response = true`. Any violation fails closed.
2. **`track: "adaptive_zen8"`** (alias `system_track`): First-class Zen 8 Adaptive Intelligence & Neural Plasticity track measuring `HMEM=ON + PLE=ON (HPLE) + TTT-MLP=ON` with explicit `ple_bank_digest` and `vram_delta_mib` telemetry on identical blind panels and multi-episode longitudinal learning.

**2x2 Factorial Attribution Matrix:**

| Cell | Model Weights | Adaptive Stack (`HMEM + PLE + TTT`) | Track |
|---|---|---|---|
| **Cell 1** | Frozen Incumbent (`Zen 7`) | `OFF` | `weight_only` |
| **Cell 2** | Frozen Incumbent (`Zen 7`) | `ON` | `adaptive_zen8` |
| **Cell 3** | Candidate (`Zen 8`) | `OFF` | `weight_only` |
| **Cell 4** | Candidate (`Zen 8`) | `ON` | `adaptive_zen8` |

- `hanzo-evo index sei-compare` enforces **same-track matching by default** (failing closed on track mismatch). Passing `--allow-cross-track-factorial` computes the exact **Adaptive Lift** ($\text{Cell 4} - \text{Cell 1} = \text{Adaptive}_{\text{New}} - \text{Static}_{\text{Frozen}}$), and the 2x2 factorial analyzer computes exact **Super-Additive Synergy** ($\text{Cell 4} - \text{Cell 2} - \text{Cell 3} + \text{Cell 1}$).

#### 3A.3 Stratified 10,000-Bootstrap Paired Promotion Gate & Underpowered Withholding

`hanzo-evo index sei-compare` pairs incumbent and candidate runs fail-closed on identical `panel_digest`, `grader_version`, and exact `(domain, family_id, item_id)` sets:

1. **Stratified 10,000-Bootstrap:** Within each of the 5 domains, paired family differences $d_{d,f} = 100 \cdot (\bar{y}^{\text{cand}}_{d,f} - \bar{y}^{\text{inc}}_{d,f})$ are resampled `10,000` times with a deterministic SplitMix64 seed (`0x26_12_24`) to construct marginal percentile 95% confidence intervals for each domain and for total $\Delta\text{SEI}$.
2. **Underpowered Withholding Rule:** A domain 95% CI is **withheld** whenever `n_families < 20`, `discordant_families < 5`, or paired differences have `0` variance. If **any** domain CI is withheld, the total 95% CI is **suppressed** (`null`) and the gate MUST NOT promote (`INCONCLUSIVE`).
3. **Retention Reversals:** Exact item-level reversals are reported as $\text{reversals\_rate} = \text{raw\_losses} / \text{incumbent\_passed}$ alongside per-domain `wins`, `losses`, `ties`, and family-level reversals.
4. **Promotion Verdict (`release_authorized: false` always):**
   - `PROMOTE_FOR_REVIEW` **ONLY WHEN**: all 5 domain CIs are ready, `ci95_lower > min_gain` (default `2.0` pts), ALL 5 domain 95% CI lower bounds `> -max_domain_loss` (default `-2.0` pp), and `broken_grader_count == 0`.
   - `REJECT` when `broken_grader_count > 0`, any domain CI upper bound `< -max_domain_loss`, any domain CI lower bound violates `-max_domain_loss`, or total CI upper bound `< 0.0`.
   - `INCONCLUSIVE` otherwise (including whenever any domain CI is withheld).

#### 3A.4 Three-Cadence Longitudinal Protocol

| Cadence | Panel & Size | Statistical Rule | Allowed Decision |
|---|---|---|---|
| **1. Daily 100** | Fixed dev/anchor panel (20 families × 5 domains) | Point deltas + per-domain wins/losses + reversals | `DEVELOPMENT_ONLY` / `HISTORY_ONLY` (never promotes) |
| **2. Weekly / Release Blind** | Single-use sealed blind panel ($\ge 20$ families/domain, $\ge 5$ discordant) | Stratified 10,000-bootstrap paired 95% CI + domain loss cap | `PROMOTE_FOR_REVIEW` / `INCONCLUSIVE` / `REJECT` |
| **3. Monthly Lineage & Retention** | Fixed anchor replay (`Zen 1 → Zen 8`) + Day 1 / Day 7 / Day 30 retention | Fixed reference drift check + sustained `ΔSEI_blind / compute_unit` | Longitudinal audit & RSI efficiency certification |

---

### 4. Canonical Interchange Schema (`hanzo-evo-index-input/v1`) & Checkpoint-Keyed Ledger Rule

Every canonical ledger entry MUST be keyed strictly by `(model_id, artifact_digest)`:
- Every `measured` ledger write MUST carry a valid 64-character hexadecimal SHA-256 `artifact_sha256` / `artifact_digest` identifying the materialized checkpoint or delta (defaulting to `"unmaterialized_historical"` ONLY for legacy unmaterialized historical series explicitly tagged `historical_series: true`).
- Attempting to merge scores from a different `artifact_digest` (or missing/malformed digest, including against legacy measured rows lacking a digest) into an existing `model_id` MUST **fail closed** without mutating the ledger.
- Every ledger maintains an **append-only `run_history`** array recording EVERY run — including `failed` and `withdrawn` runs — with `run_id`, `timestamp_utc`, `model_id`, `artifact_digest`, `parent_digests`, `quantization`, `merge_scale`, `training_data_digest`, `protocol_digest`, `panel_digest`, `track`, `status`, `compute_hours`, and `receipt_sha256`. Failed/withdrawn runs append to `run_history` without mutating or promoting `entries`.
- Public leaderboard exports (`--format ts`, or any format with `--public-only`) apply a strict `public_release: true` allowlist and strip internal research notes (`PUBLIC_RELEASE_HOLD = true` when no entries are approved for public release).

Both `hanzo-gen bench multi` and external benchmark pipelines emit JSON conforming to `hanzo-evo-index-input/v1`:

```json
{
  "schema_version": "hanzo-evo-index-input/v1",
  "model_id": "zen7-base",
  "display_name": "Zen 7 Base (35B-A3B)",
  "generation": "zen7",
  "generation_order": 70,
  "variant": "base",
  "record_status": "measured",
  "track": "weight_only",
  "hmem_enabled": false,
  "ple_bank_mounted": false,
  "harness": null,
  "evaluated_at_utc": "2026-12-24T16:50:00Z",
  "artifact_sha256": "8aca016d464dceedfa01a46f010f5342d11859238f964cd3a679e9f1c4e5c3a8",
  "decontamination_verified": true,
  "suites": {
    "aa_lcr": { "status": "pending" },
    "ifbench": { "status": "measured", "score_pct": 30.0, "n": 100, "benchmark_id": "allenai/IFBench_test", "receipt_ref": "bench2_ifbench_summary.json" },
    "lcb_v6": { "status": "measured", "score_pct": 37.14, "n": 175, "benchmark_id": "livecodebench_v6_full175", "receipt_ref": "lcbv6-full175-zen7-ef92b56-mt4096.summary.json" },
    "aime_2025": { "status": "measured", "score_pct": 90.0, "n": 30, "benchmark_id": "aime2025.full30", "receipt_ref": "aime2025-65k-v2g-8bit-xhigh-p1-20261220.summary.json" },
    "aa_omniscience_v1_1_accuracy": { "status": "measured", "score_pct": 17.6667, "n": 300 },
    "aa_omniscience_v1_1_non_hallucination": { "status": "measured", "score_pct": 17.8138, "n": 300 },
    "canary_10": { "status": "measured", "score_pct": 100.0, "n": 10 }
  },
  "rsi": {
    "self_diagnosis_frontier_yield": { "status": "pending" },
    "zero_forgetting_weight_plasticity": { "status": "pending" },
    "multi_skill_composition_pareto": { "status": "pending" },
    "zero_vram_external_memory_control": { "status": "pending" },
    "autonomous_closed_loop_governance": { "status": "pending" }
  }
}
```

Shorthand cell values inside `suites` and `rsi` are also accepted for minimal emitters:
- A JSON number (e.g., `"lcb_v6": 37.14`) deserializes to `{"status": "measured", "score_pct": 37.14}`.
- `"pending"`, `"pending_audit"`, `"not_applicable"`, or `null` deserializes to the corresponding unmeasured status with `score_pct: null`.
- Dual-track inputs MAY supply `weight_only_suites` and `system_track_suites` simultaneously in one document; single-track inputs supply `track: "weight_only" | "system_track"` plus `suites`. When recording into an existing ledger via `hanzo-evo index record`, single-track updates merge into the matching `model_id` without overwriting or blending the opposite track.

---

### 5. Reference Pure-Rust CLI Contract (`hanzo-evo index`)

The reference Pure-Rust implementation in `hanzo-evo` (`#![deny(warnings)]`, zero environment-variable reads) exposes six subcommands:

```bash
# 1. Deterministically score an eval input (HII v1.0 + RSI-I v1.0) with optional strict evidence & ML-DSA-65 signature
hanzo-evo index score --input <eval_record.json> [--out <scored.json>] [--sign-key <key.json>] [--strict-evidence]

# 2. Validate schema + Lineage Guard + privacy guard + append-only run_history + atomic ledger update
hanzo-evo index record --ledger <ledger.json> --input <eval_record.json> [--sign-key <key.json>] [--strict-evidence]

# 3. Render Zen 1 -> Zen 8 -> Future RSI longitudinal leaderboard (markdown, json, or public-allowlist TypeScript)
hanzo-evo index leaderboard --ledger <ledger.json> [--format markdown|json|ts] [--public-only | --include-internal] [--out <file>]

# 4. Cryptographically verify a signed HII score, SEI score, SEI compare report, or ledger (SHA-256 + NIST FIPS 204 ML-DSA-65)
hanzo-evo index verify --input <scored_or_ledger_or_sei.json> [--pubkey <pub.json>] [--strict-evidence]

# 5. Family-clustered SEI v1.0 scoring (5 equal 20-pt domains, weight_only or adaptive_zen8, 0-pt operating measures)
hanzo-evo index sei-score --input <family_results.json> [--out <scored.json>] [--sign-key <key.json>]

# 6. Stratified 10,000-bootstrap paired SEI v1.0 promotion gate (same-track default; 2x2 factorial with --allow-cross-track-factorial)
hanzo-evo index sei-compare --incumbent <inc.json> --candidate <cand.json> [--min-gain 2.0] [--max-domain-loss 2.0] [--allow-cross-track-factorial] [--out <cmp.json>] [--sign-key <key.json>]
```

---

### 6. Cryptographic Attestation & Ledger Provenance

Every scored record (`hanzo-evo-index-score/v1`) and canonical ledger (`hanzo-evo-index-ledger/v1`) computes a deterministic lowercase 64-hex SHA-256 digest over its canonical unsigned JSON representation. When `--sign-key <key.json>` is supplied:

1. The signer key MUST be a valid NIST FIPS 204 (`ML-DSA-44`, `ML-DSA-65`, or `ML-DSA-87`; default **`ML-DSA-65`**) keypair conforming to `hanzo-evo-pq-keypair/v1`.
2. Domain separation contexts are fixed at:
   - `"hanzo-evo/v1/index-record"` for individual scored records
   - `"hanzo-evo/v1/index-ledger"` for longitudinal ledgers
3. Any post-signing modification to any score, coverage field, status, model metadata, or anchor invalidates both the SHA-256 digest and the FIPS 204 signature fail-closed.

---

### 7. Longitudinal Lineage Schema (`Zen 1 -> Zen 8 -> Future RSI`)

Every canonical lineage ledger tracks models in deterministic `generation_order`:

| Generation Order | Generation Key | Scope |
|---:|---|---|
| `10`–`60` | `zen1` .. `zen6` | Historical Zen generations (held as `pending_audit` until verified receipts are ingested) |
| `70`–`79` | `zen7` | Zen 7 family (`zen7-base`, `zen7-coder`, `zen7-cyber`, `zen7-mini`) |
| `80`–`89` | `zen8` | Zen 7.1/8 SOTA uniform-subspace & Pareto-soup champions (`soup2`, `r3_solo`, `soup_rftv2_r3_50_50_ties`, `soup_rftv2_r3_r2_45_35_20_ties`) |
| `90+` | `rsi-future` | Autonomous closed-loop RSI epochs |

TypeScript exports (`--format ts`) emit `HII_RSI_LEADERBOARD` and `AA_V51_REFERENCE_ANCHORS` in strict `.ts` syntax ready for publication on `https://hanzo.ai/benchmarks`.

---

### 8. Security, Privacy & Decontamination Guardrails

Before any record is scored, persisted to a ledger, or exported to a leaderboard, `hanzo-evo index` executes a recursive fail-closed text audit across every string field in the document and rejects on any match:

1. **Zero Street Addresses & Postal/ZIP Codes:** Rejects residential or corporate street addresses, suite numbers, PO boxes, and 5-digit US ZIP codes. Canonical corporate attribution is strictly `Hanzo AI, Inc. · San Francisco, CA` (`https://hanzo.ai`).
2. **Executive Leadership Accuracy:** Rejects erroneous or downgraded executive titles for corporate leadership. Canonical executive attribution is **Antje Worring** (CEO) and **Zach Kelling** (Founding CTO).
3. **Zero Local Filesystem & Private Repo Leaks:** Rejects workstation home directory paths, private internal repository references, API tokens, and private keys.
4. **Decontamination Verification:** Evaluation suites included in `HII v1.0` and `RSI-I v1.0` MUST pass lexical 13-gram and semantic TF-IDF cosine (`< 0.55`) decontamination against training corpora (`DecontaminationGuard`), with `0` exact-hash overlaps.

---

### 9. Backwards Compatibility

`HIP-0311` is purely additive. Existing `hanzo-evo` subcommands (`init`, `project`, `soup`, `compose`, `aggregate`, `archive`, `daily-plan`, `ingest`, `overnight`, `fleet`, `keygen`, `sign`, `verify`, `compress`, `decompress`, `ple-bank`, `pareto-soup`, `dashboard`) remain unchanged. `HII v1.0` weight keys preserve exact compatibility with `INDEX_V51_WEIGHTS` so existing evaluation pipelines require zero schema translation.

---

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
