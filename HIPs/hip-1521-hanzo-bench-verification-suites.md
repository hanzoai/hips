---
hip: 1521
title: "Hanzo Bench Verification Suites, Adversarial Residual Probes, and Satori Science Ledger Receipts"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
type: Standards Track
category: Infrastructure
status: Draft
implementation-rust: partial
created: 2026-12-31
requires: HIP-0005, HIP-0129, HIP-0311, HIP-1403, HIP-1494, HIP-1508, HIP-1518, HIP-1519, HIP-1520
---

# HIP-1521: Hanzo Bench Verification Suites, Adversarial Residual Probes, and Satori Science Ledger Receipts

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1521` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Mathematical Primitives Evaluated:** Zoo Labs Foundation (`https://zips.zoo.ngo`, `ZIP-0903..0909`)
> - **Verified Harness & Boundary Anchors (M0–M2):** `hanzoai/gen@97065110fa` (M2 RSI power + coupling probes) · `hanzoai/kai@6d80b091e2` (M2) · `hanzoai/engine@f83803427a` (M1) · `hanzoai/proofs@534c4ecf6b` (M0) · `hanzoai/papers@064e40a` ([*A Witness Is All You Need*](https://papers.hanzo.ai/a-witness-is-all-you-need/))
> - **Companion Hanzo Standards:** [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) (Satori RSI Harness & Cloud Plane) · [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) (`proofs.hanzo.ai` Multi-Prover CI & Kai Acceptance Boundary) · [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) (Witnessed ML Engine & Five-Family Model Runtime)

## Abstract

This specification defines Hanzo's **reproducible evaluation and benchmarking infrastructure** for the Zen 8 / Satori Collective Recursive Intelligence program, adhering strictly to the scientific honesty and track-separation rules of [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md).

HIP-1521 focuses exclusively on **benchmarking harnesses, frozen holdout governance, adversarial non-triviality probes, statistical reporting, and deterministic Science Ledger receipt schemas** — leaving open mathematical primitives to `ZIP-0903..0909`, RSI operator orchestration to [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md), formal proof-kernel CI and Kai gating to [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md), and pure-Rust ML engine runtimes to [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md).

Specifically, HIP-1521 standardizes four normative evaluation layers:

1. **Dual-Surface Reproducible Benchmark Harness (§1):** A 100% pure-Rust canonical execution, scoring, statistical, and signing engine (`hanzo-bench` / `gen bench satori`) paired with a thin external Python SDK client (`hanzoai.satori`) for third-party researchers calling Hanzo Cloud `/v1/science` and `/v1/research/*`.
2. **HIP-0311 Track Separation, Paired Controls, and Frozen Holdout Governance (§2):** Strict isolation of `weight_only` (`HMEM=OFF, PLE=OFF, TTT=OFF`) from `adaptive_zen8` (`HMEM=ON, PLE=ON, TTT=ON`), mandatory `no_dflash = true` (or identically matched DFlash) pairing, sealed holdout manifests with `decontam_proof_sha256`, exact paired McNemar / Wilson-bootstrap statistics, and zero score fabrication.
3. **Four Core Mathematical & Runtime Verification Suites (§3):**
   - **`HornBench`** (8 sub-suites testing constructive filling, coherence, cross-substrate transport, obstruction certification, scaling, collective descent, and semantic reconstruction);
   - **`ResidualBench`** (controlled Arms A–F matched-budget ablation with **mandatory adversarial $E(x)$-coupling probes** prohibiting degenerate identity-copying witnesses);
   - **`LexiconBench`** (7 semantic transport stress tests, multi-hop chain transfer $A \to B \to C \to D$, and `ZIP-0907` blind cold-start stratified packet density accounting); and
   - **`EvolutionBench`** (20-generation longitudinal drift, retention floor, compute efficiency, proof coverage, and rollback latency evaluation).
4. **Deterministic SHA-256 Science Ledger Receipt Schemas (`hanzo.satori.*`, §4):** RFC 8785 JCS canonicalized, SHA-256 content-addressed, NIST FIPS 204 `ML-DSA-65` signed receipt schemas (`hanzo.satori.bench_receipt.v1`, `hanzo.satori.residual_coupling_probe.v1`, `hanzo.satori.evolution_trajectory.v1`) guaranteeing permanent publication of both positive and negative results.

### Epistemic Discipline and Operational Status (HIP-0311)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), no empirical superiority of geometric representations, off-shell witnesses, or multi-generation evolution is assumed or claimed by this specification:

| Component | Status | Exact Scope and Caveats |
| :--- | :--- | :--- |
| [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) statistical scoring, `n >= 12` confirmatory RSI power & coupling probes (`hanzoai/gen@97065110fa`) | **M2 Complete (verified pure-Rust harness)** | Pure-Rust exact `2^n` paired sign-flip permutation + Holm-Bonferroni (`n >= 12` confirmatory vs `n >= 5` exploratory screening), strict Enso SWE / Zen RSI-LCB / Kai separation, `weight_only` vs `adaptive_zen8` track separation, and HIP-1521 §3.2 adversarial `E(x)`-coupling probes emitting `hanzo.satori.residual_coupling_probe.v1` (`85/85` RSI + Satori tests passing). |
| Sealed-holdout empirical runs: `HornBench`, `ResidualBench` (Arms A–F), `LexiconBench`, `EvolutionBench` | **M3–M5 OPEN (zero superiority claims)** | Pure-Rust suite harnesses and anti-cheat gates are landed; **zero empirical superiority claims are valid prior to signed `hanzo.satori.*` Science Ledger receipts on frozen sealed holdouts** across M3–M5. |
| External `hanzoai.satori` Python SDK client | **Draft client interface** | Thin typed HTTP/ZAP client for external researchers querying `/v1/science` and submitting public evaluations; zero internal Hanzo eval/training scripts use Python. |

## Motivation

Benchmarks for geometric representations, off-shell witnesses, and recursive self-improvement fail in four predictable ways if not engineered with adversarial rigor:

1. **Degenerate "Identity-Copying" Witnesses:** A witness-augmented encoder $\widetilde{E}(x) = (E(x), W(x))$ can trivially achieve 100% reconstruction accuracy on `ResidualBench` by storing raw compressed $x$ inside $W(x)$ while ignoring $E(x)$ completely. Mandatory adversarial $E(x)$-coupling probes catch and disqualify degenerate witnesses automatically.
2. **Track Contamination and Stitched Panels:** Mixing `weight_only` checkpoints with `adaptive_zen8` (`HMEM+PLE+TTT`) runs, or comparing mismatched speculative-decoding (`DFlash`) settings, invalidates scientific comparisons ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)).
3. **Holdout Leakage Across Generations:** Multi-generation RSI loops rapidly overfit evaluation sets unless holdouts are cryptographically frozen, isolated from proposer agents, and backed by verifiable decontamination digests.
4. **Publication Bias Against Negative Arms:** Dropping negative ablation arms or failed evolution generations hides failure modes. Deterministic `hanzo.satori.*` Science Ledger receipts preserve every pre-registered run — positive, negative, or obstructed — permanently.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

---

### 1. Dual-Surface Reproducible Benchmark Harness

#### 1.1 Pure-Rust Canonical Evaluator (`hanzo-bench` / `gen bench satori`)

All authoritative Hanzo benchmark runs, holdout decryption/isolation, metric calculations, adversarial perturbation probes, statistical significance tests, and FIPS 204 `ML-DSA-65` receipt signing MUST execute inside the **100% pure native Rust** harness (`hanzo-bench`, invoked via `gen bench satori <suite>`):

- **Deterministic Execution:** Every run pins container/binary SHA-256 digest, PRNG seed, hardware class descriptor, model weight SHA-256, and runtime track flags ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §7).
- **Zero Internal Python Eval Scripts:** Hanzo's internal CI, release gating (`hanzo-gate`), and confirmatory benchmark runners MUST NOT invoke Python evaluation scripts.

#### 1.2 External Researcher Python SDK Client (`hanzoai.satori`)

To enable independent third-party researchers, universities, and Zoo Open Mathematical Commons contributors (`ZIP-0903`) to reproduce public suites and inspect receipts from notebooks or external toolchains, Hanzo provides a thin typed client namespace **`hanzoai.satori`** inside the official `hanzoai` Python SDK:

- **Client-Only Boundary:** `hanzoai.satori` communicates strictly over Hanzo Cloud `/v1/research/*`, `/v1/science`, and `/v1/zoo/witness` ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §4) to fetch public suite manifests, trigger sandboxed Rust evaluations, verify RFC 8785 JCS SHA-256 / `ML-DSA-65` receipt chains locally, and render paired statistical reports.
- **No Authoritative Local Scoring:** Local client-side runs over public dev splits MUST be stamped `visibility = "local_unattested"` and MUST NEVER be accepted by Kai ([HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) §5) or `hanzo-gate` as sealed-holdout evidence.

---

### 2. Strict HIP-0311 Track Separation, Paired Controls, and Frozen Holdout Governance

Every evaluation conforming to HIP-1521 MUST enforce five non-negotiable rules from [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md):

1. **Strict Track Separation (Never Stitched Panels):** Every receipt MUST declare exactly one `track`:
   - `weight_only` (`HMEM=OFF`, `PLE=OFF`, `TTT=OFF`);
   - `adaptive_zen8` (`HMEM=ON`, `PLE=ON`, `TTT=ON`, with explicit `PLEWIT01` / `BitDelta` manifest digests); or
   - `formal_kernel_only` (pure proof-assistant / SMT evaluation without learned generation).
   Reports and leaderboards MUST NEVER stitch metrics from incompatible tracks into a single comparison row or panel.
2. **Mandatory `no_dflash = true` Pairing:** Paired comparisons MUST set `no_dflash = true` (disabling speculative draft acceleration) OR match identical DFlash draft model digest and acceptance parameters across both arms; mismatched DFlash configurations fail validation automatically.
3. **Frozen Holdout Isolation Policy:**
   - Confirmatory splits for `HornBench`, `ResidualBench`, `LexiconBench`, and `EvolutionBench` are frozen, encrypted at rest, and keyed by immutable `holdout_manifest_sha256`.
   - Holdout items MUST remain strictly unreachable by training pipelines, `gen satori` proposer operators, and public endpoints.
   - Every candidate model or training bundle evaluated on frozen holdouts MUST supply a verifiable `decontam_proof_sha256` proving zero item/n-gram/AST overlap between training corpora and the frozen holdout manifest.
4. **Paired Statistical Reporting, Confirmatory Power (`n >= 12`), and Score-Family Separation (`hanzoai/gen@97065110fa`):**
   - **Confirmatory vs. Exploratory Power Floor:** Multi-seed factorial RSI evaluations MUST declare an explicit `StudyMode`:
     - **`StudyMode::Confirmatory` (Mandatory `n >= 12` paired seeds):** Enforces `n >= 12` distinct paired seeds so the exact two-sided paired sign-flip permutation test achieves $p_{\min}(n) = 2 / 2^n \le 2 / 4096 = 0.00048828125$, supporting Holm–Bonferroni step-down FWER control across up to `64` planned comparisons at $\alpha = 0.05$ ($64 \times 2/4096 = 0.03125 < 0.05$). Any confirmatory configuration with $n < 12$ MUST fail closed.
     - **`StudyMode::ExploratoryScreening` (`n >= 5` paired seeds):** Strictly non-confirmatory (`confirmatory: false` with a mandatory power warning). Because $p_{\min}(5) = 2 / 2^5 = 0.0625 > 0.05$, an $n = 5$ paired-seed study cannot clear $\alpha = 0.05$ even for a single unadjusted comparison and MUST NEVER be reported as confirmatory significance.
   - **Strict Score-Family Isolation:** **Enso SWE**, **Zen RSI-LCB**, and **Kai Decision** scores MUST be stored and compared in distinct typed result structs (`EnsoSweScore`, `ZenRsiLcbScore`, `KaiDecisionScore`) across the 5 HIP-0311 track-separated factorial arms (Arm A `weight_only` vs. Arms B–E `adaptive_zen8`) and MUST NEVER be conflated into one composite scalar.
   - **Item-Level Paired Metrics:** Every comparative claim MUST additionally report sample size $n$, `coverage_pct`, `score_observed`, `score_lower_bound` (assuming missed items score 0), Wilson or paired bootstrap 95% confidence interval (`[ci95_low, ci95_high]`), and exact paired McNemar $p$-value (`mcnemar_p`) on identical item IDs.
5. **Zero Score Fabrication:** Every metric cell MUST carry an explicit status (`measured | pending | pending_audit | not_applicable`). Pre-registered runs that fail, time out, or underperform baselines MUST still emit permanent Science Ledger receipts.

---

### 3. Four Core Mathematical and Runtime Verification Suites

#### 3.1 `HornBench` (Eight Sub-Suites)

Evaluates constructive horn filling, relative lifting, coherence, collective descent (`ZIP-0906`), and honest obstruction detection across eight mandatory sub-suites:

| # | Sub-Suite | Evaluation Focus | Primary Scoring & Fail-Closed Rule |
| :--- | :--- | :--- | :--- |
| **1** | `Horn-Finite` | Finite combinatorial and simplicial horn-filling tasks | Binary kernel/verifier pass + matched compute cost |
| **2** | `Horn-Cubical` | Constructive open-box filling in Cubical Agda (`--safe`) | Kernel pass rate + proof-term byte size |
| **3** | `Horn-Coherence` | Higher-dimensional ($n \ge 3$) face and cocycle coherence | Strict boundary and cocycle satisfaction |
| **4** | `Horn-Transport` | Relative lifting across distinct geometric algebras ($\mathcal{G}_j \to \mathcal{G}_k$) | Verified diagonal lift + declared $\simeq$ fidelity |
| **5** | `Horn-Obstruction` | Unfillable horns with known `OBS-01..08` obstructions (incl. `ZIP-0905` sedenion & `ZIP-0906` Hopf/Möbius cocycles) | **Rewards verified obstruction proof/classification; penalizes fabricated fillers strictly** |
| **6** | `Horn-Complexity` | Time, memory, and proof-term scaling across $n=2,3,4$ | Measured scaling curve vs. declared `bound` upper bounds |
| **7** | `Horn-Collective` | Distributed local patches + overlap/cocycle gluing (`ZIP-0906`) | Correct global assembly on descendable covers + fail-closed `Gluing Obstruction` on non-descendable covers |
| **8** | `Horn-Semantic` | Tier 1 exact formal (graphs, ASTs, ontologies) & Tier 2 structured-to-natural semantic reconstruction via horn completion | Combined formal validity + semantic fidelity under declared $\simeq$ |

#### 3.2 `ResidualBench` (Arms A–F + Mandatory Adversarial $E(x)$-Coupling Probes)

Directly tests whether non-scalarized off-shell geometric witnesses (`ZIP-0905`) provide statistically significant reconstruction and transport utility over conventional representations at matched compute and total byte budgets:

| Arm | Representation & Residual Mechanism | Control Role |
| :--- | :--- | :--- |
| **Arm A** | Conventional dense neural embedding | Standard baseline without explicit witness |
| **Arm B** | Embedding + scalar residual ($\ell \in \mathbb{R}_{\ge 0}$) | Isolates scalar error magnitude alone |
| **Arm C** | Embedding + unstructured Euclidean vector residual ($r \in \mathbb{R}^d$) | Isolates ungraded vector residual direction |
| **Arm D** | Geometric encoding + multivector-valued residual (Clifford / $Cl(4,1)$ grades) | Tests graded algebraic residual preservation |
| **Arm E** | Geometric encoding + structured off-shell witness (`ZIP-0905` fibers/constraints) | Tests structured non-scalarized geometric pullback |
| **Arm F** | Geometric encoding + enriched compositional witness (species / coherence certificates) | Tests higher compositional enrichment overhead vs. gain |

**Mandatory Adversarial $E(x)$-Coupling Probes (Anti-Triviality Gate):**

Every Arm D, E, or F candidate claiming witnessed reconstruction $D(E(x), W(x)) \simeq x$ MUST pass three automated adversarial probes logged in `hanzo.satori.residual_coupling_probe.v1`; failure of any probe disqualifies the candidate with `OBS-01` / `COUPLING_CHEAT_DETECTED`:

1. **Encoder-Perturbation Sensitivity Probe:** Apply calibrated perturbations $E(x) \mapsto E(x) + \delta$ (isotropic, grade-masked, and versor-rotated) while holding $W(x)$ fixed. A genuine coupled decoder MUST exhibit statistically significant reconstruction degradation or emit a fail-closed incompatibility obstruction; if $D(E(x)+\delta, W(x)) \simeq x$ remains invariant across large $\|\delta\|$, $D$ is ignoring $E(x)$ and is disqualified.
2. **Cross-Instance Witness-Swap Probe:** Evaluate $D(E(x_i), W(x_j))$ for distinct holdout items $x_i \neq x_j$. The decoder MUST reject the mismatched pair fail-closed or fail reconstruction rather than silently outputting $x_j$ from $W(x_j)$ alone.
3. **Witness Payload & Raw-Codec Compression Ceiling:** Report exact total byte ratio `(|E(x)| + |W(x)|) / |x|`, witness fraction `|W(x)| / |x|`, and estimated conditional information overhead directly alongside raw lossless baselines (`zstd`, `lz4`). Any candidate whose witness payload exceeds raw compressed `|x|` without demonstrating strictly superior multi-hop transport or algebraic invariance MUST be flagged `NON_COMPRESSIVE_WITNESS`.

#### 3.3 `LexiconBench` (Multi-Hop Transfer & Stratified Packet Stress Tests)

Measures semantic preservation, multi-hop stability, and stratified packet reconstruction across eight structured evaluations:

1. **Agent-to-agent transport** across isolated runtime contexts;
2. **Cross-model transport** across distinct model families or parameter scales (e.g., Jin -> Zen 8 -> Sekai);
3. **Post-BF16-fine-tuning preservation** before and after canonical 16-bit BF16 updates ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §2.6);
4. **Post-architecture-change functor migration** verifying bit-exact `ZIP-0909` transitions (`zen7-ple2-v1 -> zen8-adaptive-v2`) and fail-closed uncertified downgrade blocking;
5. **Cross-language structural transport** across formal and natural specifications;
6. **Iterated encode/decode drift** over $k = 1, 2, 4, 8, 16$ repeated round-trips;
7. **Multi-hop chain transfer ($A \to B \to C \to D$):** Measures cumulative semantic divergence, witness growth, and obstruction rate across chained heterogeneous nodes with calibrated fault injection; and
8. **Blind Cold-Start Stratified Packet Reconstruction (`ZIP-0907`):** Evaluates Enso `U+2200..=U+22FF` stratified handoff packets ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §6) for deterministic fail-closed tier unlocking, zero-prior blind reconstruction fidelity, and verified concepts-per-token density.

#### 3.4 `EvolutionBench` (20-Generation Longitudinal Drift and Retention Suite)

Evaluates multi-generation Intelligence Transition Systems $S_0 \to S_1 \to \cdots \to S_{20}$ ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §5.1) exclusively on frozen sealed holdouts:

| Metric | Horizon | Pass / Audit Requirement |
| :--- | :--- | :--- |
| **Foundational Retention Floor** | Every generation $t \in [1..20]$ | Zero statistically significant regression (`<= 0.5%` absolute drop on frozen foundational capability suites) |
| **Longitudinal Semantic Drift** | Trajectory $t = 0 \ldots 20$ | Bounded `LexiconBench` divergence with zero silent drift across `PLEWIT01` / `BitDelta` updates |
| **Blind Generalization per Compute Unit** | Trajectory $t = 0 \ldots 20$ | Paired $\Delta \text{SEI}_{\text{blind}} / \text{compute\_unit}$ accounting for **all** compute (search, failed candidates, proofs, replication) |
| **Regression & Rejection Rate** | Aggregate across 20 gens | Explicit ratio of candidates rejected by `DegeneracyGate`, proof kernels, or Kai 6-verdict boundary |
| **Proof & Obstruction Coverage** | Per transition $S_t \to S_{t+1}$ | Fraction of representational edits backed by `Formally verified` kernel receipts vs. `Empirically supported` |
| **Verifier Boundary & Rollback Drill** | Per generation | Verified zero writes to $V_t$ by learner principals + measured deterministic atomic rollback latency **`< 5 s`** |

---

### 4. Deterministic SHA-256 Science Ledger Receipt Schemas (`hanzo.satori.*`)

All benchmark executions MUST canonicalize receipt payloads via **RFC 8785 JSON Canonicalization Scheme (JCS)**, compute `payload_sha256 = sha256(jcs_bytes)`, sign with NIST FIPS 204 **`ML-DSA-65`**, and anchor to `/v1/science` ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §4).

#### 4.1 Unified Suite Receipt (`hanzo.satori.bench_receipt.v1`)

```json
{
  "schema": "hanzo.satori.bench_receipt.v1",
  "receipt_id": "sci:satori:bench:<uuidv7>",
  "pre_registration_id": "sci:reg:<sha256>",
  "suite": "HornBench | ResidualBench | LexiconBench | EvolutionBench",
  "sub_suite": "Horn-Obstruction | Residual-ArmE | Lexicon-MultiHop | Evolution-20Gen",
  "visibility": "public | private_staging",
  "track": "weight_only | adaptive_zen8 | formal_kernel_only",
  "no_dflash": true,
  "subject": {
    "candidate_id": "cand:<sha256>",
    "model_id": "zenlm/... | null",
    "model_weights_sha256": "<64-hex-or-null>",
    "ple_bank_sha256": "<64-hex-or-null>",
    "zip_primitives": ["ZIP-0905", "ZIP-0906"]
  },
  "holdout": {
    "holdout_manifest_sha256": "<64-hex>",
    "decontam_proof_sha256": "<64-hex>",
    "frozen": true
  },
  "environment": {
    "harness": "hanzo-bench@<semver>",
    "binary_sha256": "<64-hex>",
    "container_digest": "sha256:<64-hex>",
    "git_commit": "<40-hex>",
    "random_seed": 0,
    "hardware_class": "public-safe-class-descriptor"
  },
  "metrics": {
    "status": "measured | pending | pending_audit | not_applicable",
    "sample_size_n": 0,
    "coverage_pct": 100.0,
    "score_observed": 0.0,
    "score_lower_bound": 0.0,
    "baseline_score_observed": 0.0,
    "ci95_low": 0.0,
    "ci95_high": 0.0,
    "mcnemar_p": 1.0,
    "byte_ratio_total": 1.0,
    "wall_clock_ms": 0,
    "peak_vram_mib": 0
  },
  "coupling_probe_receipt_id": "sci:satori:probe:... | null",
  "obstruction_codes": [],
  "payload_sha256": "<64-hex-jcs>",
  "attester_node_id": "node-<16-hex>",
  "sig_alg": "ml-dsa-65",
  "signature": "<base64-fips-204>",
  "created_at": "2026-12-31T00:00:00Z"
}
```

#### 4.2 Adversarial Coupling Probe Receipt (`hanzo.satori.residual_coupling_probe.v1`)

Required companion receipt for every `ResidualBench` Arm D/E/F evaluation:

```json
{
  "schema": "hanzo.satori.residual_coupling_probe.v1",
  "receipt_id": "sci:satori:probe:<uuidv7>",
  "bench_receipt_id": "sci:satori:bench:<uuidv7>",
  "encoder_perturbation_probe": {
    "delta_norms": [0.05, 0.25, 1.0],
    "degradation_or_reject_rate": 1.0,
    "passed": true
  },
  "cross_instance_swap_probe": {
    "swapped_pairs_n": 1000,
    "fail_closed_reject_rate": 1.0,
    "passed": true
  },
  "compression_ceiling_probe": {
    "witness_to_raw_ratio": 0.18,
    "zstd_raw_ratio": 0.42,
    "non_compressive_flag": false
  },
  "verdict": "PASSED | COUPLING_CHEAT_DETECTED | NON_COMPRESSIVE_WITNESS",
  "payload_sha256": "<64-hex-jcs>",
  "sig_alg": "ml-dsa-65",
  "signature": "<base64-fips-204>"
}
```

#### 4.3 Longitudinal Trajectory Receipt (`hanzo.satori.evolution_trajectory.v1`)

Anchors the complete 20-generation `EvolutionBench` audit chain (`gen_00`..`gen_20`), binding per-generation `state_sha256`, `verifier_env_sha256`, retention delta, `LexiconBench` drift, cumulative compute units, Kai verdict receipt IDs ([HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) §6), `DegeneracyGate` outcomes, and measured rollback latency (`< 5 s`), with RFC 8785 JCS `payload_sha256` and `ML-DSA-65` signature.

**Append-Only & Retraction Discipline:** Negative arms, disqualified coupling-cheat runs, and failed `EvolutionBench` trajectories MUST remain permanently indexed on `/v1/science`. Public mirroring to Zoo Commons (`ZIP-0903`) MUST clear `/v1/zoo/editorial` ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md)) and MUST NEVER expose frozen holdout payloads.

## Rationale

- **Why mandate adversarial $E(x)$-coupling probes in `ResidualBench`:** Without perturbation sensitivity, witness-swap rejection, and raw-codec compression ceilings, any benchmark testing $D(E(x), W(x)) \simeq x$ is trivially gameable by packing $x$ into $W(x)$. Encoding the anti-cheat probe directly into the signed receipt schema eliminates this loophole structurally.
- **Why pure-Rust core + thin `hanzoai.satori` Python SDK client:** Keeping authoritative scoring, holdout handling, and signing inside native Rust preserves Hanzo's pure-Rust infrastructure invariant while giving the external scientific community ergonomic Python access for public verification and visualization.
- **Why a 20-generation horizon in `EvolutionBench`:** Single-step benchmark improvements routinely mask gradual semantic drift, subtle retention erosion, or silent verifier gaming. Measuring 20 consecutive transitions under frozen holdouts and full compute accounting exposes compounding failure modes before deployment.

## Security Considerations

1. **Frozen Holdout Confidentiality:** Sealed holdout datasets MUST be encrypted at rest, decrypted solely inside ephemeral network-isolated `hanzo-bench` sandboxes, and never logged verbatim in receipts or error traces.
2. **Receipt Tampering & Replay Prevention:** Canonical RFC 8785 JCS hashing (`payload_sha256`) combined with FIPS 204 `ML-DSA-65` signatures over `attester_node_id`, `binary_sha256`, and `pre_registration_id` prevents post-hoc metric editing or cherry-picking un-registered runs.
3. **Decontamination Verification:** Evaluators MUST reject any candidate lacking a valid `decontam_proof_sha256` against the current frozen `holdout_manifest_sha256` before issuing a `measured` receipt.
4. **SDK Boundary Isolation:** `hanzoai.satori` client tokens MUST NOT be granted access to `private_staging` holdout manifests or internal signing keys; local unattested client runs are strictly tagged `local_unattested`.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0129](./hip-0129-eval-the-judgment-plane.md) — Eval: The Judgment Plane
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md) — Mugen: Bounded Multi-Timescale Evolution
- [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) — Editorial Publication Gate, Autonomous Science Fleet Attribution, and Native Publishing Standard
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence — Hanzo RSI Harness, Pure-Rust Research Operators, and Cloud Research Plane
- [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) — `proofs.hanzo.ai` Multi-Prover Verification Pipeline, Federated Witness Assembly, and Kai Epistemic Acceptance Boundary
- [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) — Witnessed ML Engine and Five-Family Model Runtime Architecture (Zen 8, Kai, Jin, Sekai, Enso)
- `ZIP-0903..0909` — Zoo Open Mathematical Commons & Orthogonal Mathematical Primitives (`https://zips.zoo.ngo`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
