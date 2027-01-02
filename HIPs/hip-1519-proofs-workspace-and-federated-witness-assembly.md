---
hip: 1519
title: "proofs.hanzo.ai Multi-Prover Verification Pipeline, Federated Witness Assembly, and Kai Epistemic Acceptance Boundary"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
type: Standards Track
category: Infrastructure
status: Draft
implementation-rust: partial
created: 2026-12-31
requires: HIP-0005, HIP-0129, HIP-0311, HIP-1332, HIP-1403, HIP-1478, HIP-1482, HIP-1492, HIP-1494, HIP-1508, HIP-1511, HIP-1518
---

# HIP-1519: proofs.hanzo.ai Multi-Prover Verification Pipeline, Federated Witness Assembly, and Kai Epistemic Acceptance Boundary

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1519` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Mathematical Commons:** Zoo Labs Foundation (`https://zips.zoo.ngo`, `ZIP-0903..0909`)
> - **Verification Corpus Anchor (M0):** `hanzoai/proofs@534c4ecf6b` (`crates/hanzo-witness-abi`, `provers/`, `manifest/away_theorems.yaml`) · **Kai Verifier Anchor (M2):** `hanzoai/kai@6d80b091e2` · **Paper Anchor:** `hanzoai/papers@064e40a` ([*A Witness Is All You Need*](https://papers.hanzo.ai/a-witness-is-all-you-need/))
> - **Companion Hanzo Standards:** [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) (Satori RSI Harness & Cloud Plane) · [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) (Witnessed ML Engine & Model Runtime) · [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) (Hanzo Bench Verification Suites & Satori Ledger Receipts)

## Abstract

This specification defines Hanzo's **multi-prover CI verification pipeline (`proofs.hanzo.ai`), 80-node Mathematical Dependency Graph, federated witness assembly receipts, independent verifier-evolution trust boundary, and Kai `POST /v1/decisions` six-verdict epistemic acceptance boundary**.

In accordance with the **Hanzo HIP vs. Zoo ZIP** architectural split ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §1), all open mathematical primitives — conformal $Cl(4,1)$ CSG lexicons (`ZIP-0904`), Cayley–Dickson degeneracy and off-shell pullback recovery (`ZIP-0905`), simplicial/cubical horn filling and sheaf descent (`ZIP-0906`), stratified symbolic packets (`ZIP-0907`), epistemic lenses and artificial societies (`ZIP-0908`), and natural-transformation substrate co-evolution (`ZIP-0909`) — live in the Zoo Open Mathematical Commons (`ZIP-0903`). Empirical benchmark suites (`HornBench`, `ResidualBench`, `LexiconBench`, `EvolutionBench`) live in [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md). HIP-1519 focuses strictly on Hanzo's formal verification infrastructure and epistemic gating:

1. **Multi-Prover Verification Architecture & Universal Witness ABI (§1):** Standardizes the pure-Rust Universal `Witness` ABI (`crates/hanzo-witness-abi`), Goguen–Burstall Logical Institutions $\mathfrak{I} = (\mathrm{Sign}, \mathrm{Sen}, \mathrm{Mod}, \models)$ with witness-carrying translations ("Unify witnesses, not foundational logics"), checked witness composition $(g, w_g) \circ (f, w_f) = (g \circ f, w_g \star w_f)$, the **16-prover tiered matrix** (`P0`: Lean 4, Cubical Agda, Z3, cvc5, Kani, Verus; `P1`: Rocq, Isabelle/HOL, TLA+/TLC, Apalache, F*, Gappa/Flocq; `P2`: Dafny, Metamath; `Research`: Dedukti/Lambdapi, Maude), and the **8-Point Paper Verification Release Gate** with its shared `AWAY-*` theorem-to-artifact YAML manifest (`manifest/away_theorems.yaml`).
2. **`proofs.hanzo.ai` Two-Plane Workspace & 80-Node Dependency Graph (§2):** Public vs. `private_staging` workspace architecture behind `/v1/zoo/editorial` ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md)), canonical `proofs/` layout, machine-readable `<artifact>.meta.json` manifests, and the deterministic **80-node Mathematical Dependency Graph** for blocking-lemma prioritization, cycle/axiom-conflict rejection, and retraction propagation.
3. **Federated Witness Assembly & FIPS 204 `ML-DSA-65` Receipts (§3):** Clean-room ingestion of distributed local patch witnesses from the Zoo Mathematical Commons (`ZIP-0903`), fail-closed `ZIP-0906` sheaf-descent gluing enforcement, and canonical `hanzo-witness-receipt-v1` post-quantum receipts.
4. **Independent Verifier-Evolution Trust Boundary (§4):** Seven-gate fail-closed upgrade protocol for $V_t \longrightarrow V_{t+1}$ anchored in FIPS 204 **`ML-DSA-65` human steward authorization tokens**, preventing self-modifying models or RSI loops from weakening proof kernels, holdouts, or acceptance policies.
5. **Kai `POST /v1/decisions` Six-Verdict Epistemic Acceptance Boundary (§5):** Integration of `hanzoai/kai@6d80b091e2` beneath **Nio**'s absorbing deterministic `DENY` lattice ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)), enforcing six epistemic verdicts over FIPS 204 `ML-DSA-65` attested 10-gate kernel receipts and empirical Science Ledger receipts while strictly prohibiting Kai from replacing proof kernels.
6. **Science Ledger Verification Receipt Schema (§6):** Immutable, post-quantum attested provenance record (`hanzo.science.math_receipt.v1`) binding kernel outputs, witness assemblies, Kai verdicts, and retractions across Hanzo Cloud and Zoo (`ZIP-0903`).

### Epistemic Discipline and Verified Corpus Baseline (HIP-0311)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), HIP-1519 distinguishes currently machine-checked artifacts from staged or proposed verification infrastructure:

| Component | Status | Verified Baseline / Exact Scope |
| :--- | :--- | :--- |
| Universal Rust `Witness` ABI (`hanzoai/proofs@534c4ecf6b`, `crates/hanzo-witness-abi`) | **M0 Complete (verified pure-Rust baseline)** | Zero-dependency `std`-only Rust crate implementing `Witness`, all 16 `FoundationId` institutions, fail-closed `verify_translation`, checked `compose_witnesses`, `DegeneracyGate`, and `#[cfg(kani)]` bounded harnesses (`13/13` tests + negative controls + release microbenchmarks passing; `0` clippy warnings). |
| Lean 4.14.0 verification corpus (`hanzoai/proofs@534c4ecf6b`) | **M0 Complete (machine-checked baseline)** | `114/114` Satori theorems across `10` modules and `386/386` total theorems across `47` corpus modules (`ZIP-0904..0909` anchors, including typed 10-gate `HardGateRecord`, 5-way `HornOutcome`, and constructive fiber lower bound `|F_g| <= 2^b`) pass under strict transitive `{propext, Quot.sound}` allowlist with `0 sorry`, `0` custom axioms, and `hanzo-proof-check --strict-satori` (`11/11`). |
| Z3 5.5.0 SMT obligation suite (`hanzoai/proofs@534c4ecf6b`) | **M0 Complete (machine-checked baseline)** | `48/48` Satori SMT obligations (`satori/**/*.smt2`) plus `9/9` `provers/smt/` `QF_LRA` + `QF_FP` (`PTQ1_0` ternary quantization and IEEE-754 `DegeneracyGate`) obligations (`57/57` total) verified `unsat` in `< 1s`. |
| P0/P1 multi-prover harnesses (`provers/` in `hanzoai/proofs@534c4ecf6b`) | **Active / Staged CI** | `provers/verus/certified_transition.rs` (Verus), `provers/cubical-agda/CayleyDicksonHorn.agda` (`--cubical --safe`), `provers/cvc5/check_alethe.sh` (dual Z3 + cvc5 Alethe runner), and `provers/tla/CertifiedLineage.tla` (TLA+/Apalache). |
| Mathematical Dependency Graph & `AWAY-*` Manifest (`hanzoai/proofs@534c4ecf6b`) | **M0 Complete** | Indexes verified definitions, theorems, SMT obligations, and obstruction anchors alongside `manifest/away_theorems.yaml` enforcing the 8-Point Release Gate (`G1..G8`) and typed 10-gate `HardGateRecord`. |
| Kai 6-verdict epistemic boundary (`hanzoai/kai@6d80b091e2`) | **M2 Complete (hardened boundary)** | Pinned `Lean4 4.14.0` / `Z3 5.5.0`, real FIPS 204 `ML-DSA-65` `HumanAuthorizationToken` verification over canonical `(target_version, target_root_sha256, steward_id)`, signed `ProverCiAttestation`, and complete typed 10-gate `ProofKernelReceipt` (`29/29` tests passing, `0` clippy warnings). Live M3–M5 multi-generation neural/collective RSI gating remains strictly **OPEN**. |
| `proofs.hanzo.ai` public web workspace & federated `/v1/zoo/witness` assembly | **M5 OPEN (Draft / Partial)** | Extends shipped `/v1/rlvr`, `/v1/zoo/editorial`, and `ML-DSA-65` receipt infrastructure ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md), [HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md)); multi-node federated commons execution remains strictly open. |

## Motivation

Collective formal research spanning human mathematicians, distributed Zoo nodes, and Hanzo's autonomous Satori agents fails without hard verification boundaries:

1. **Multi-Prover Axiom Soundness:** Combining Lean 4 algebraic libraries, Z3 bounded decision procedures, and Cubical Agda constructive homotopy proofs without an explicit translation and axiom-compatibility gate risks silently mixing incompatible foundations (e.g., Univalence and Axiom K / UIP).
2. **Fail-Closed Gluing of Distributed Witnesses:** Partial local witnesses contributed across open networks (`ZIP-0903`) cannot be concatenated by trust; overlap compatibility and cocycle descent (`ZIP-0906`) must be checked in clean-room CI or rejected as first-class `gluing_obstruction` artifacts.
3. **Immutable Verifier Trust Boundary:** An evolving system that can alter its own proof kernels, holdouts, or acceptance rules collapses into Goodhart proxy gaming. Updates to $V_t$ require cryptographic `ML-DSA-65` human steward authorization outside the reach of any model principal.
4. **Hard Separation Between Statistical Policy and Deductive Truth:** Learned decision models (`Kai`) excel at calibrated operational policy and deferral under uncertainty, but deductive validity belongs strictly to small, auditable formal proof kernels.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

All Hanzo-managed CI runners, dependency-graph indexers, receipt verifiers, and Kai decision-plane services MUST be implemented in native Rust or Go alongside the pinned formal proof assistants and SMT engines, with zero Python runtime or verification scripts in Hanzo infrastructure repositories.

---

### 1. Unified Multi-Prover Verification Architecture ("Unify Witnesses, Not Foundational Logics")

#### 1.1 Goguen–Burstall Logical Institutions and Witness-Carrying Translations

Attempting to collapse constructive homotopy type theory, classical SMT decision procedures, Rust operational semantics, IEEE-754 floating-point arithmetic, and temporal protocol logic into one monolithic foundation creates unsoundness or unusable encodings. HIP-1519 adopts the **Goguen–Burstall Logical Institution** principle: **unify witnesses, not foundational logics**.

Each verification system $p \in \mathcal{F}$ is modeled as an independent logical institution:

$$\mathfrak{I}_p = (\mathrm{Sign}_p,\ \mathrm{Sen}_p,\ \mathrm{Mod}_p,\ \models_p)$$

where $\mathrm{Sign}_p$ is the category of signatures, $\mathrm{Sen}_p : \mathrm{Sign}_p \to \mathbf{Set}$ assigns sentences, $\mathrm{Mod}_p : \mathrm{Sign}_p^{\mathrm{op}} \to \mathbf{Cat}$ assigns models, and $\models_p$ is the satisfaction relation satisfying the satisfaction condition under signature morphisms.

Cross-prover interoperability happens strictly through **witness-carrying institution translations** (`InstitutionTranslation`) between $\mathfrak{I}_A$ and $\mathfrak{I}_B$. Every translation between two foundations MUST carry its **own independent `translation_witness: WitnessId`** certifying the formal signature/sentence map and MUST obey checked witness composition:

$$(g, w_g) \circ (f, w_f) = (g \circ f,\ w_g \star w_f)$$

where composition checks exact domain/codomain alignment ($\mathrm{cod}(f) = \mathrm{dom}(g)$ across foundation, claim ID, witness ID, and canonical `proposition_hash`), computes the deterministic assumption union and axiom closure under policy, and chains cryptographic digests into $w_g \star w_f$.

#### 1.2 Sixteen-Prover Tiered Verification Matrix

Conforming `proofs.hanzo.ai` pipelines organize **16 formal foundations** (`FoundationId` in `crates/hanzo-witness-abi`) into four explicit operational tiers:

| Tier | Foundation (`FoundationId`) | Canonical ID | Institution / Primary Verification Role | Default Axiom Profile & Mandatory Audit |
| :--- | :--- | :--- | :--- | :--- |
| **`P0`** | **Lean 4** | `lean4` | Primary algebraic, categorical, witnessed-morphism, and safety-invariant kernel (`4.14.0`, `114/114` Satori / `386/386` corpus) | Strict transitive `{propext, Quot.sound}` allowlist in Satori core; zero `sorry`/`admit`; automated `hanzo-proof-check --strict-satori` (`11/11`) axiom audit. |
| **`P0`** | **Cubical Agda** | `cubical-agda` | Constructive homotopy theory, 2D Kan horn filling (`hfill`), and witnessed reconstruction equivalence (`provers/cubical-agda/CayleyDicksonHorn.agda`) | `ConstructiveCore`, `FunExt`, `Univalence`; strictly `--cubical --safe` (implies `--without-K`, rejects `AxiomK`). |
| **`P0`** | **Z3** | `z3` | Bounded algebraic (`QF_LRA`/`QF_NRA`), IEEE-754 floating-point (`QF_FP`), and finite-model counterexample search (`5.5.0`, `57/57` obligations) | `ClassicalLogic`, `BoundedSmtDecision`; deterministic timeout (`-T:10`) and explicit `CHECK_*_EXPECT_(UNSAT\|SAT)` verdicts. |
| **`P0`** | **cvc5** | `cvc5` | Dual-SMT cross-verification emitting independently checkable Alethe proof certificates (`provers/cvc5/check_alethe.sh`) | `ClassicalLogic`, `BoundedSmtDecision`, `AletheProofCertificate`; `--produce-proofs --dump-proofs --proof-format=alethe`. |
| **`P0`** | **Kani** | `kani` | Bit-precise Rust MIR bounded model checking (`#[cfg(kani)] #[kani::proof]` in `crates/hanzo-witness-abi/src/harnesses.rs`) | `ClassicalLogic`, `BoundedModelChecking`, `RustOperationalSemantics`; explicit unwind bounds and zero panics/UB. |
| **`P0`** | **Verus** | `verus` | Deductive Rust verification of `CertifiedTransition` safety preservation and `VerifierRefinement` (`provers/verus/certified_transition.rs`) | `ClassicalLogic`, `BoundedSmtDecision`, `RustOperationalSemantics`; ghost `spec`/`proof` separation with SMT discharge. |
| **`P1`** | **Rocq** | `rocq` | Independent constructive CIC cross-formalization of high-impact theorems | `ConstructiveCore`, `IntensionalTypeTheory`; zero `Admitted`; `Print Assumptions` manifest captured per theorem. |
| **`P1`** | **Isabelle/HOL** | `isabelle-hol` | LCF-kernel higher-order logic cross-verification and Sledgehammer proof reconstruction | `ClassicalLogic`, `ClassicalChoice`, `HigherOrderLogic`; pure LCF kernel derivation. |
| **`P1`** | **TLA+ / TLC** | `tla-plus` | Multi-agent certified lineage and distributed protocol safety invariants (`provers/tla/CertifiedLineage.tla`) | `ClassicalLogic`, `ZfcSetTheory`, `TemporalFiniteModel`; exhaustive TLC state-space checking. |
| **`P1`** | **Apalache** | `apalache` | Symbolic SMT-backed model checking over typed TLA+ (Snowcat) specifications | `ClassicalLogic`, `ZfcSetTheory`, `BoundedSmtDecision`; inductive invariant discharge. |
| **`P1`** | **F\*** | `f-star` | Dependent refinement types and Low\*/KaRaMeL cryptographic implementation verification | `ClassicalLogic`, `BoundedSmtDecision`, `DependentRefinementTypes`. |
| **`P1`** | **Gappa / Flocq** | `gappa-flocq` | Certified IEEE-754 floating-point rounding-error enclosure bounds replayed in Rocq/Flocq | `ConstructiveCore`, `FloatingPointIeee754`; kernel-checked interval enclosures. |
| **`P2`** | **Dafny** | `dafny` | Imperative contract verification for auxiliary algorithms and reference models | `ClassicalLogic`, `BoundedSmtDecision`; Boogie VC discharge. |
| **`P2`** | **Metamath** | `metamath` | Ultra-minimal substitution-kernel cross-check for foundational arithmetic/set lemmas | `ClassicalLogic`, `ZfcSetTheory`; tiny independent verifier check. |
| **`Research`** | **Dedukti / Lambdapi** | `dedukti-lambdapi` | $\lambda\Pi$-calculus modulo rewriting logical-framework proof-term exchange | `LogicalFrameworkEncoding`; confluent rewrite-system conversion checking. |
| **`Research`** | **Maude** | `maude` | Rewriting logic and explicit-state LTL specification for algebraic rewrite semantics | `RewritingLogic`; equational coherence and reachability checking. |

**Untrusted Exploratory Oracles (CAS):** Computer Algebra Systems remain strictly outside the 16 trusted foundations (`Axiom::UntrustedExternalOracle`). CAS outputs MUST be tagged `unverified_conjecture` and are unconditionally rejected by `AxiomPolicy::check_profile` even if explicitly requested.

#### 1.3 Universal Pure-Rust `Witness` ABI and Axiom-Compatibility Contract (`crates/hanzo-witness-abi`)

All 16 foundations emit, consume, and compose witnesses through the canonical zero-dependency Rust ABI implemented in `crates/hanzo-witness-abi`:

```rust
pub struct Witness {
    pub claim: ClaimId,
    pub foundation: FoundationId,
    pub assumptions: Vec<AssumptionId>,
    pub certificate: ArtifactId,
    pub dependencies: Vec<WitnessId>,
    pub verifier: VerifierId,
    pub semantics: SemanticsId,
    pub source_commit: CommitId,
    pub artifact_digest: Digest,
    pub signature: Signature,
}
```

**Fail-Closed Verification & Composition Contract (`verify_witness`, `verify_translation`, `compose_witnesses`):**

Every witness verification, cross-prover translation, and witness composition MUST fail closed (`Err(WitnessError::...)`) on any of five mandatory invariants:

1. **Zero Silent Axiom Escalation or Conflict:** Rejects any translation or composition introducing an axiom outside the active `AxiomPolicy` (for example, `ClassicalChoice` or `Univalence` entering a strict constructive target) or combining mutually inconsistent axioms (`AxiomConflict`, e.g. `Univalence` + `AxiomK`).
2. **Zero Dropped Assumptions:** Every assumption in the source witness and in `translation_witness` MUST appear in both `InstitutionTranslation::preserved_assumptions` and the target witness (`DroppedAssumptions`).
3. **Zero Proposition or Claim Hash Drift:** Source, target, and translation witnesses MUST agree on the canonical semantic `proposition_hash` and bound `ClaimId`s (`PropositionHashDrift` / `ClaimHashDrift`).
4. **Cryptographic Integrity:** Every participating witness MUST match its raw artifact SHA-256 `artifact_digest` and verify its signature against a registered verifier key (`ArtifactDigestMismatch`, `UnknownVerifierKey`, `InvalidSignature`).
5. **Complete Acyclic Dependency Lineage:** Missing `translation_witness`, missing transitive `dependencies`, or cyclic witness graphs fail closed (`MissingWitness`, `MissingDependency`, `DependencyCycle`).

**Measured Pure-Rust Release Benchmarks (`crates/hanzo-witness-abi`, `cargo test --release -- --nocapture`, 4 KiB artifacts, zero external dependencies):**

| Operation | Measured Latency | Throughput | Verified Scope |
| :--- | :--- | :--- | :--- |
| Witness create + HMAC-SHA256 sign | `4,045 ns/op` | `247,218 ops/s` | Canonical length-prefixed preimage + RFC 2104 MAC |
| `verify_witness` (4 KiB SHA-256 + sig + DAG) | `24,651 ns/op` | `40,567 ops/s` | Full FIPS 180-4 digest + constant-time MAC + axiom check |
| `verify_translation` (`Lean4 -> Z3`) | `114,326 ns/op` | `8,747 ops/s` | 3-witness DAG + assumption & axiom closure + proposition hash |
| `compose_witnesses` (`w_g ★ w_f`) | `344,267 ns/op` | `2,905 ops/s` | Dual translation checks + domain/codomain + digest chaining |
| `DegeneracyGate` `PTQ1_0` quantize + admit | `3.5 ns/op` | `282,303,256 ops/s` | Exact integer ternary `{-1,0,+1}*d` half-step + norm gate |

#### 1.4 Eight-Point Paper Verification Release Gate & `AWAY-*` Manifest Schema

Every formal paper or protocol release anchored on `proofs.hanzo.ai` MUST pass all eight gates (`G1..G8`) recorded in a deterministic theorem-to-artifact YAML manifest (canonical reference: `manifest/away_theorems.yaml` in `hanzoai/proofs`):

| Gate | Mandatory Release Check | Fail-Closed Condition |
| :--- | :--- | :--- |
| **`G1`** | Zero `sorry` / `admit` / `Admitted` / `TRUSTME` across all verified corpus modules | Any unfinished proof token blocks release. |
| **`G2`** | Zero custom axioms (and zero `Classical.choice` in constructive core) via kernel `#print axioms` / `Print Assumptions` audit | Any undeclared or conflicting axiom blocks release. |
| **`G3`** | Exact 1-to-1 symbol correspondence between every numbered paper theorem (`AWAY-*`) and machine-checked formal symbols | Unmapped theorem IDs or renamed symbols block release. |
| **`G4`** | Executable negative controls proving forged witnesses, dropped assumptions, axiom escalations, and policy mutations fail closed | Any negative control returning `Ok` blocks release. |
| **`G5`** | Constructive non-vacuity witnesses inhabiting every major structure, category, and counterexample | Vacuously true implications without concrete witnesses block release. |
| **`G6`** | Independent secondary-prover cross-check (Z3 5.5.0 / cvc5 Alethe / Kani / Verus / Cubical Agda) | Divergent verdict or solver error blocks release. |
| **`G7`** | Strict epistemic separation between formally proven theorems, empirical finite-domain benchmarks, and open conjectures ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)) | Labeling empirical results or conjectures as proven blocks release. |
| **`G8`** | Reproducible offline build (`lake build`, `cargo test`, `z3 -T:10`) and deterministic SHA-256 receipt regeneration | Non-deterministic receipts or network-dependent builds block release. |

**Canonical `AWAY-*` Theorem-to-Artifact YAML Manifest Schema (`manifest/away_theorems.yaml`):**

```yaml
schema_version: "1.0.0"
paper_title: "<Canonical Paper Title>"
prover:
  lean_version: "4.14.0"
  z3_version: "5.5.0"
  verify_command: "./scripts/verify-lean.sh && ./scripts/verify-z3.sh"
  satori_modules: 10
  satori_theorems_verified: 114
  corpus_modules: 47
  corpus_theorems_verified: 386
  z3_obligations_verified: 57
  custom_axioms: 0
  classical_choice: 0
  sorry_count: 0
  admit_count: 0

release_gate_8point:
  - id: G1 # .. G8
    check: "<Normative gate description>"
    status: pass | fail

theorems:
  - id: "AWAY-1.1"
    section: 1
    title: "<Numbered Theorem Title>"
    file: "lean/Satori/WitnessAlgebra.lean"
    lean_symbols:
      - "Satori.WitnessAlgebra.witnessed_morphism_comp_valid"
    custom_axioms: 0
    admitted: 0
    negative_control: "Satori.WitnessAlgebra.witnessed_invalid_rejected"
    non_vacuity: "Satori.WitnessAlgebra.witnessed_morphism_concrete_nonvacuous"
```

---

### 2. `proofs.hanzo.ai` Two-Plane Workspace and 80-Node Dependency Graph

#### 2.1 Two-Plane Publication Architecture

`proofs.hanzo.ai` enforces strict two-plane isolation:
- **Public Research Plane (`visibility = "public"`):** Content-addressed read/query interface publishing approved definitions, conjectures, machine-checked proofs, open horns, partial witnesses, `OBS-01..08` obstructions, benchmark protocols, and contributor attributions. Every promotion MUST clear `/v1/zoo/editorial` ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md)) and MUST contain zero private Zen 8 weights, zero sealed holdout items, and zero internal infrastructure identifiers.
- **Private Staging Plane (`visibility = "private_staging"`):** Tenant-isolated staging plane enforced via IAM/Org boundaries ([HIP-1517](./hip-1517-organization-groups.md)) with zero cross-plane leaks.

The workspace exposes eight canonical views: **Definitions**, **Conjectures**, **Proofs**, **Horns**, **Witnesses**, **Obstructions**, **Experiments** (linked to [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)), and **Contributors** (`ML-DSA-65` + `ZIP-0903`).

#### 2.2 Canonical `proofs/` Layout and Theorem Metadata Manifest

Formal artifacts MUST adhere to the canonical `proofs/` taxonomy (`foundations/`, `geometry/`, `species/`, `horns/`, `witnesses/`, `intelligence/`, `safety/`, `experiments/`) and carry a companion `<artifact>.meta.json` manifest:

```json
{
  "schema": "hanzo.proofs.theorem_meta.v1",
  "id": "thm:satori:cga41_witt_null_cone",
  "kind": "definition | conjecture | lemma | theorem | smt_obligation | obstruction | counterexample",
  "zip_refs": ["ZIP-0904"],
  "formal_statement_uri": "lean/Satori/ConformalCSG.lean#L12-L58",
  "formal_statement_sha256": "<64-hex>",
  "prover": {
    "name": "lean4 | z3 | cubical-agda | rocq",
    "version": "4.14.0",
    "flags": [],
    "stdlib_rev": "<git-sha>"
  },
  "assumptions": {
    "axioms": [],
    "external_lemmas": [],
    "assumptions_sha256": "<64-hex>"
  },
  "dependencies": ["def:satori:cl41_metric"],
  "authorship": [
    {
      "principal": "did:hanzo:researcher:...",
      "principal_type": "human | agent",
      "role": "author | formalizer | reviewer"
    }
  ],
  "verification_status": "verified | cross_prover_assumed | unverified | refuted | retracted",
  "linked_empirical_receipts": ["sci:satori:..."]
}
```

#### 2.3 Deterministic 80-Node Mathematical Dependency Graph

`proofs.hanzo.ai` maintains an append-only, deterministically rebuilt **Mathematical Dependency Graph** $G = (V, E)$ (anchored to `hanzoai/proofs@534c4ecf6b`, expanding monotonically as new definitions, theorems, SMT obligations, obstructions, and experiments land):

- **Typed Edges $E$:** `depends_on`, `refutes`, `obstructs`, `translates_to`, `witnesses`, `empirically_tests`, and `retracts`.
- **Mandatory Automated Graph Audits:**
  1. **Blocking-Lemma Prioritization:** Rank open conjectures and sub-obligations by downstream fan-out across campaigns and launch gates.
  2. **Cycle, Axiom-Conflict & Retraction Propagation:** Fail closed on circular dependencies, cross-prover `AXIOM_CONFLICT`, or any theorem transitively depending on a `refuted` or `retracted` node.
  3. **Cross-Campaign Reuse Discovery:** Surface verified lemmas reusable across `Campaign 01..15` ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §5.2).
  4. **Empirical-Link Binding:** Connect formal numerical or complexity assumptions directly to signed Hanzo Bench receipts ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)).

---

### 3. Federated Witness Assembly and FIPS 204 `ML-DSA-65` Receipts

#### 3.1 Fail-Closed Sheaf-Descent Verification (`ZIP-0903` / `ZIP-0906`)

Distributed human researchers and pull-only open-network agents ([HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md), `ZIP-0903`) submit partial local witnesses over `/v1/zoo/witness` ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §4). The `proofs.hanzo.ai` assembly service MUST enforce `ZIP-0906` sheaf-descent gluing strictly fail-closed:

1. Verify every local patch witness $w_i$ independently in clean-room CI.
2. Require machine-checked pairwise overlap compatibility witnesses $c_{ij}$ and triple-overlap cocycle coherence $\alpha_{ijk}$ (plus higher coherences where required by truncation level) before minting a `global_filler` status.
3. If locally valid witnesses fail overlap compatibility or cocycle descent, fail closed and emit a first-class **`gluing_obstruction`** artifact (`OBS-04`, `OBS-05`, or `OBS-06`) preserving attribution for both local contributors and the obstruction discoverer.

#### 3.2 Canonical `hanzo-witness-receipt-v1` Signing Preimage

Every witness, overlap certificate, global filler, counterexample, or gluing obstruction entering Hanzo's verification plane MUST carry a NIST FIPS 204 `ML-DSA-65` signature aligned with [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) and [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md):

- **Node Identity Binding:** `node_id = "node-" + hex_lower(sha256(ml_dsa_65_pubkey)[:8])` (1952-byte FIPS 204 public key bound via TOFU registry).
- **Canonical 10-Line UTF-8 LF-Delimited Preimage (no trailing whitespace):**

```text
hanzo-witness-receipt-v1
<receipt_id>
<horn_id>
<cover_patch_id>
<contribution_kind>
<artifact_sha256>
<prover_id>@<prover_version>
<assumptions_sha256>
<parent_receipts_merkle_root>
<node_id>
```

Allowed `contribution_kind` values: `partial_witness`, `overlap_compatibility`, `cocycle_coherence`, `global_filler`, `gluing_obstruction`, `counterexample`, `proof_optimization`. Duplicate `(horn_id, cover_patch_id, artifact_sha256)` submissions carry zero duplicate attribution credit.

---

### 4. Independent Verifier-Evolution Trust Boundary ($V_t \to V_{t+1}$)

The verification environment $V_t$ comprises pinned proof-kernel container digests, Dependency Graph rules, sealed holdout manifest hashes ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)), Kai acceptance policies (§5), and Nio deterministic guard bundles ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)).

**Hard Immutability Rule:** No model $M_t$, `gen satori` operator, or Mugen evolutionary loop MAY hold write credentials to $V_t$. Every update $V_t \longrightarrow V_{t+1}$ MUST pass seven ordered gates:

1. **Explicit Versioned Specification Diff:** A signed HIP/RFC diff documenting every kernel, benchmark, or policy rule change.
2. **Preservation or Refinement Proof:** Formal or formal-bounded demonstration that $V_{t+1}$ does not silently weaken safety invariants $I$ or admit previously rejected invalid proofs.
3. **Independent Clean-Room Audit Build:** Reproducible rebuild of verifier binaries and policy bundles in a build pipeline unreachable by experimental model principals.
4. **Versioned Cryptographic Trust Roots:** Pinning of updated prover digests, policy SHA-256 hashes, and `ML-DSA-65` root keys.
5. **Golden & Adversarial Regression Replay:** Full replay of positive, negative, adversarial, and `OBS-01..08` obstruction vectors confirming zero silent regressions.
6. **Multi-Party `ML-DSA-65` Human Steward Authorization Tokens:** Explicit quorum sign-off using hardware-backed FIPS 204 **`ML-DSA-65` human steward authorization tokens** (verified over `hanzo-verifier-upgrade-v1\n<v_t_sha256>\n<v_t1_sha256>\n<epoch>\n<steward_did>`) anchored on the immutable audit ledger before activation.
7. **Pre-Tested Deterministic Rollback:** Verified atomic rollback restoring $V_t$ within `< 5 s` and quarantining all state transitions admitted solely under $V_{t+1}$.

---

### 5. Kai `POST /v1/decisions` Six-Verdict Epistemic Acceptance Boundary

**Kai** (`POST /v1/decisions`, [HIP-1332](./hip-1332-kai-the-decision-model.md), `hanzoai/kai@6d80b091e2`) enforces the typed epistemic policy boundary over independently generated, FIPS 204 `ML-DSA-65` attested 10-gate proof-kernel receipts and empirical Science Ledger receipts, composed strictly beneath **Nio**'s absorbing deterministic `DENY` lattice (`v_eff = v_det ⊔ v_kai`, [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)).

#### 5.1 Hard Separation From Proof Kernels

- **Kai NEVER replaces a proof kernel.** A learned decision model MUST NOT certify mathematical truth, bypass Lean 4 / Z3 / Cubical Agda / Rocq checks, or override a failed kernel verdict or `OBS-01..08` obstruction.
- **Deterministic Pre-Filter:** Before Kai evaluates any transition or witness promotion, the runtime deterministically verifies all attached `ML-DSA-65` signatures, `hanzo.science.math_receipt.v1` digests, `hanzo.satori.*` benchmark digests, and Nio guard rules; any cryptographic or kernel failure short-circuits directly to `Contradicted` or `Unverified`.

#### 5.2 Six-Verdict Epistemic Acceptance Taxonomy

Every candidate transition, proof claim, or memory promotion entering `POST /v1/decisions` MUST be classified into exactly one of six normative verdicts:

| Verdict State | Mandatory Evidence Condition | Automatic Promotion Permitted? |
| :--- | :--- | :--- |
| **`Formally verified`** | Clean-room proof-kernel receipt passes under pinned $V_t$ with zero unapproved axioms + zero Dependency Graph conflicts | **Eligible** (subject to Nio pass + empirical non-regression + rollback snapshot) |
| **`Empirically supported`** | Pre-registered sealed-holdout Hanzo Bench run passes paired significance ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) | **Eligible strictly for empirical tracks**; MUST NOT be labeled formally proven |
| **`Unverified`** | Missing kernel receipt, incomplete replication, `cross_prover_assumed`, or open obligations in $P$ | **Blocked** (quarantined) |
| **`Contradicted`** | Refuted by finite counterexample, verified `OBS-01..08` obstruction, `DegeneracyGate` failure, or failed replication | **Blocked** (rejected + archived permanently as negative result) |
| **`Outside formal model`** | Claim touches unformalized domain or unverified TCB assumptions outside $I(S_t)$ | **Blocked** from automatic promotion; routed to explicit scoping |
| **`Requiring human review`** | Architectural substrate upgrade, $V_t$ change, or Kai epistemic uncertainty/deferral above policy threshold | **Blocked** pending `ML-DSA-65` human steward sign-off |

---

### 6. Science Ledger Verification Receipt Schema

Every proof check, federated witness assembly, obstruction proof, Kai acceptance verdict, and retraction MUST emit an append-only, `ML-DSA-65`-signed `hanzo.science.math_receipt.v1` record anchored on `/v1/science` ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §4). Benchmark-specific evaluation receipts (`hanzo.satori.*`) are normatively specified in [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) §4 and linked here by digest:

```json
{
  "schema": "hanzo.science.math_receipt.v1",
  "receipt_id": "sci:math:<uuidv7>",
  "pre_registration_id": "sci:reg:<sha256>",
  "visibility": "public | private_staging",
  "record_kind": "proof_check | witness_assembly | obstruction | kai_verdict | verifier_upgrade | retraction",
  "verifier_env_sha256": "<64-hex-V_t>",
  "subject": {
    "horn_id": "horn:...",
    "campaign_id": "campaign-01..15",
    "artifact_sha256": "<64-hex>"
  },
  "environment": {
    "prover_or_service": "lean4@4.14.0 | z3@5.5.0 | cubical-agda | kai@6d80b091e2",
    "container_digest": "sha256:<64-hex>",
    "git_commit": "<40-hex>"
  },
  "evidence": {
    "proof_meta_sha256": "<64-hex-or-null>",
    "witness_receipt_ids": ["wrcpt:..."],
    "bench_receipt_ids": ["sci:satori:..."],
    "kai_verdict": "Formally verified | Empirically supported | Unverified | Contradicted | Outside formal model | Requiring human review | null",
    "obstruction_codes": []
  },
  "replication": {
    "status": "unreplicated | replicated | failed_replication | retracted",
    "replicator_receipt_ids": [],
    "counter_evidence_ref": null
  },
  "zoo_commons_anchor": {
    "replicated_to_zoo": false,
    "zoo_epoch_root": "<bytes32-hex-or-null>",
    "attribution_ids": []
  },
  "attester_node_id": "node-<16-hex>",
  "sig_alg": "ml-dsa-65",
  "signature": "<base64-fips-204>",
  "created_at": "2026-12-31T00:00:00Z"
}
```

**Immutability & Retraction Invariants:**
1. Receipts are strictly append-only; failed checks, counterexamples, and `Contradicted` verdicts MUST remain permanently queryable.
2. Retractions MUST append a `record_kind = "retraction"` receipt referencing `counter_evidence_ref`, automatically tainting downstream nodes in the 80-node Dependency Graph (§2.3) and propagating attribution reversals to Zoo (`ZIP-0903`).
3. Public replication (`replicated_to_zoo = true`) MUST reject any `private_staging` receipt fail-closed via `/v1/zoo/editorial` ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md)).

## Rationale

- **Why pair Lean 4.14.0 (`114/114` Satori across `10` modules / `386/386` total across `47` corpus modules) + Z3 5.5.0 (`57/57`) with staged Cubical Agda:** Lean 4 and Z3 deliver immediate machine-checked coverage for algebraic, categorical, and bounded constraint theorems (`ZIP-0904..0909`), while staged Cubical Agda adds constructive homotopy and open-box Kan filling behind a strict axiom-compatibility gate.
- **Why require `ML-DSA-65` human steward tokens for $V_t \to V_{t+1}$:** Cryptographically binding verifier upgrades to hardware-backed human quorum tokens physically enforces the separation between self-improving learners and the verification root of trust.
- **Why split benchmarking into [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md):** Decoupling formal verification infrastructure (`HIP-1519`) from empirical evaluation harnesses (`HIP-1521`) mirrors the fundamental epistemic separation between deductive proof checking and statistical benchmarking.

## Security Considerations

1. **Proof-Kernel Sandbox DoS Containment:** All Lean 4, Z3, Cubical Agda, Rocq, and CAS jobs MUST run in unprivileged, network-isolated containers with strict memory, stack, and wall-clock limits to defend against exponential type-checking / normalization blowup attacks.
2. **Untrusted CAS Isolation:** CAS outputs MUST never receive `verified` status without independent kernel checking.
3. **Witness Receipt Replay & Sybil Resistance:** `hanzo-witness-receipt-v1` binds `receipt_id`, `horn_id`, `cover_patch_id`, `artifact_sha256`, `assumptions_sha256`, and TOFU-pinned `ML-DSA-65` `node_id`; replays carry zero duplicate credit.
4. **Steward Token Protection:** `ML-DSA-65` human steward keys authorizing $V_t$ upgrades MUST reside in hardware security modules / isolated steward devices unreachable from compute or RSI worker planes.
5. **Cross-Plane Sanitization:** All `private_staging -> public` transitions MUST pass [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) fail-closed sanitization.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0129](./hip-0129-eval-the-judgment-plane.md) — Eval: The Judgment Plane
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai: The Decision Model
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1478](./hip-1478-federated-leaderless-model-evolution.md) — Federated Leaderless Model Evolution
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA Fencing and PoAI Compute Receipts
- [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) — Nio Deterministic Policy Guard
- [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md) — Mugen: Bounded Multi-Timescale Evolution
- [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) — Editorial Publication Gate, Autonomous Science Fleet Attribution, and Native Publishing Standard
- [HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md) — Safe Public RLVR Mining and PoAI Merkle Settlement Protocol
- [HIP-1517](./hip-1517-organization-groups.md) — Organization Groups
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence — Hanzo RSI Harness, Pure-Rust Research Operators, and Cloud Research Plane
- [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) — Witnessed ML Engine and Five-Family Model Runtime Architecture (Zen 8, Kai, Jin, Sekai, Enso)
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites, Adversarial Residual Probes, and Satori Science Ledger Receipts
- `ZIP-0903..0909` — Zoo Open Mathematical Commons & Orthogonal Mathematical Primitives (`https://zips.zoo.ngo`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
