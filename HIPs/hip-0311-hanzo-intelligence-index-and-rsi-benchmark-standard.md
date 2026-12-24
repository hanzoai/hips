---
hip: "0311"
title: "Hanzo Intelligence Index (HII v1.0) and Recursive Self-Improvement Index (RSI-I v1.0) Standard"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
organization: "Hanzo AI, Inc. · San Francisco, CA (https://hanzo.ai) & Zoo Labs Foundation (https://zips.zoo.ngo)"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-24
requires: HIP-0039, HIP-0310, HIP-0511, HIP-1488, HIP-1489, HIP-1493, HIP-1494
---

# HIP-0311: Hanzo Intelligence Index (HII v1.0) and Recursive Self-Improvement Index (RSI-I v1.0) Standard

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-0311` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Reference Implementation:** Pure-Rust CLI (`hanzo-evo index` and `hanzo-gen bench multi`)

---

## Abstract

This Hanzo Improvement Proposal (**HIP-0311**) specifies two open, reproducible, cryptographically verifiable evaluation indices designed to measure frontier foundation models and autonomous self-improving intelligence systems across the full Zen lineage (`Zen 1 -> Zen 2 -> Zen 3 -> Zen 4 -> Zen 5 -> Zen 6 -> Zen 7 -> Zen 8 -> Future RSI`):

1. **Hanzo Intelligence Index (`HII v1.0`, scale `0–100`)**: Four equal `25`-point pillars covering **Knowledge Work**, **Coding & Systems**, **Science & Math**, and **General Knowledge & Epistemic Reliability**. Every component is backed by an open, reproducible, decontamination-audited evaluation suite with exact pillar weights compatible with Artificial Analysis Intelligence Index v5.1 (`INDEX_V51_WEIGHTS`) and open-suite proxies.
2. **Hanzo Recursive Self-Improvement Index (`RSI-I v1.0`, scale `0–100`)**: Five equal `20`-point pillars measuring true autonomous self-improvement capability — **Self-Diagnosis & Rollout Frontier Yield**, **Zero-Forgetting Weight Plasticity**, **Multi-Skill Composition & Pareto Dominance**, **Zero-VRAM External Memory & Grounding-Conditional Control**, and **Autonomous Closed-Loop Velocity & Cryptographic Governance**.

HIP-0311 enforces four non-negotiable scientific integrity invariants: (a) **Strict Track Separation** between `weight_only` (`HMEM=OFF`, `PLE-Bank=OFF`, raw inference) and `system_track` (`+ hanzo-gen` verification/doc-solve and/or `--ple-bank` NVMe-mmap external memory); (b) **Partial-Coverage Honesty** distinguishing `measured` from `pending` / `pending_audit` cells with explicit `measured_weight_coverage_pct`, `hii_score_observed`, and `hii_score_lower_bound`; (c) **Fail-Closed Privacy & Decontamination Guards** prohibiting PII, street addresses, postal/ZIP codes, leadership title errors, local filesystem paths, and train/test overlap; and (d) **Post-Quantum Cryptographic Attestation** using NIST FIPS 204 **ML-DSA-65** over canonical SHA-256 ledger digests.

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

#### 2.1 Slot Precedence and Auxiliary Diagnostic Suites

When an input supplies multiple aliases for the same slot (for example, both `aime_2025` and `gpqa` in slot 7), the scorer deterministically selects the highest-precedence measured key in the order listed in the table above (canonical `INDEX_V51_WEIGHTS` key first, followed by primary open proxy) and records the exact `selected_key` and `benchmark_id` in the scored receipt.

Additional diagnostic suites (`dev_24`, `heldout_36`, `canary_10`, `gpqa`, `aime_2025`, `lcb_v6`, `aa_lcr`, `ifbench`) MAY be attached inside the `suites` map. They are preserved verbatim in the scored receipt under `auxiliary_suites` for safety/regression gating and RSI delta auditing without double-counting in the `100`-point `HII v1.0` weight sum.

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

---

### 4. Canonical Interchange Schema (`hanzo-evo-index-input/v1`)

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

The reference Pure-Rust implementation in `hanzo-evo` (`#![deny(warnings)]`, zero environment-variable reads) exposes four subcommands:

```bash
# 1. Deterministically score an eval input (HII v1.0 + RSI-I v1.0) with optional ML-DSA-65 signature
hanzo-evo index score --input <eval_record.json> [--out <scored.json>] [--sign-key <key.json>]

# 2. Validate schema + fail-closed privacy guard + atomically append/update canonical ledger
hanzo-evo index record --ledger <ledger.json> --input <eval_record.json> [--sign-key <key.json>]

# 3. Render Zen 1 -> Zen 8 -> Future RSI longitudinal leaderboard (markdown, json, or TypeScript)
hanzo-evo index leaderboard --ledger <ledger.json> [--format markdown|json|ts] [--out <file>]

# 4. Cryptographically verify a signed score receipt or ledger (SHA-256 + NIST FIPS 204 ML-DSA-65)
hanzo-evo index verify --input <scored_or_ledger.json> [--pubkey <pub.json>]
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
2. **Executive Leadership Accuracy:** Rejects erroneous leadership titles (specifically `Co-CEO`). Canonical executive attribution is **Antje Worring** (CEO) and **Zach Kelling** (Founding CTO).
3. **Zero Local Filesystem & Private Repo Leaks:** Rejects workstation home directory paths, private internal repository references, API tokens, and private keys.
4. **Decontamination Verification:** Evaluation suites included in `HII v1.0` and `RSI-I v1.0` MUST pass lexical 13-gram and semantic TF-IDF cosine (`< 0.55`) decontamination against training corpora (`DecontaminationGuard`), with `0` exact-hash overlaps.

---

### 9. Backwards Compatibility

`HIP-0311` is purely additive. Existing `hanzo-evo` subcommands (`init`, `project`, `soup`, `compose`, `aggregate`, `archive`, `daily-plan`, `ingest`, `overnight`, `fleet`, `keygen`, `sign`, `verify`, `compress`, `decompress`, `ple-bank`, `pareto-soup`, `dashboard`) remain unchanged. `HII v1.0` weight keys preserve exact compatibility with `INDEX_V51_WEIGHTS` so existing evaluation pipelines require zero schema translation.

---

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
