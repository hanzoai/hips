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
> - **Verification Corpus Anchor:** `hanzoai/proofs@d2c1310d` · **Kai Verifier Anchor:** `hanzoai/kai@28320b01`
> - **Companion Hanzo Standards:** [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) (Satori RSI Harness & Cloud Plane) · [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) (Witnessed ML Engine & Model Runtime) · [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) (Hanzo Bench Verification Suites & Satori Ledger Receipts)

## Abstract

This specification defines Hanzo's **multi-prover CI verification pipeline (`proofs.hanzo.ai`), 80-node Mathematical Dependency Graph, federated witness assembly receipts, independent verifier-evolution trust boundary, and Kai `POST /v1/decisions` six-verdict epistemic acceptance boundary**.

In accordance with the **Hanzo HIP vs. Zoo ZIP** architectural split ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §1), all open mathematical primitives — conformal $Cl(4,1)$ CSG lexicons (`ZIP-0904`), Cayley–Dickson degeneracy and off-shell pullback recovery (`ZIP-0905`), simplicial/cubical horn filling and sheaf descent (`ZIP-0906`), stratified symbolic packets (`ZIP-0907`), epistemic lenses and artificial societies (`ZIP-0908`), and natural-transformation substrate co-evolution (`ZIP-0909`) — live in the Zoo Open Mathematical Commons (`ZIP-0903`). Empirical benchmark suites (`HornBench`, `ResidualBench`, `LexiconBench`, `EvolutionBench`) live in [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md). HIP-1519 focuses strictly on Hanzo's formal verification infrastructure and epistemic gating:

1. **Multi-Prover CI Verification Pipeline (§1):** Clean-room reproducible verification across **Lean 4.14.0** (`59/59` Satori theorems / `331/331` total corpus passing at `hanzoai/proofs@d2c1310d` with zero `sorry` and automated `#print axioms` audit), **Z3 5.5.0** (`40/40` bounded SMT obligations passing), **Cubical Agda** (staged with `--cubical --safe --without-K`), **Rocq** (independent cross-formalization), and **CAS** (strictly untrusted exploratory oracle), governed by a fail-closed cross-prover translation and axiom-compatibility contract.
2. **`proofs.hanzo.ai` Two-Plane Workspace & 80-Node Dependency Graph (§2):** Public vs. `private_staging` workspace architecture behind `/v1/zoo/editorial` ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md)), canonical `proofs/` layout, machine-readable `<artifact>.meta.json` manifests, and the deterministic **80-node Mathematical Dependency Graph** for blocking-lemma prioritization, cycle/axiom-conflict rejection, and retraction propagation.
3. **Federated Witness Assembly & FIPS 204 `ML-DSA-65` Receipts (§3):** Clean-room ingestion of distributed local patch witnesses from the Zoo Mathematical Commons (`ZIP-0903`), fail-closed `ZIP-0906` sheaf-descent gluing enforcement, and canonical `hanzo-witness-receipt-v1` post-quantum receipts.
4. **Independent Verifier-Evolution Trust Boundary (§4):** Seven-gate fail-closed upgrade protocol for $V_t \longrightarrow V_{t+1}$ anchored in FIPS 204 **`ML-DSA-65` human steward authorization tokens**, preventing self-modifying models or RSI loops from weakening proof kernels, holdouts, or acceptance policies.
5. **Kai `POST /v1/decisions` Six-Verdict Epistemic Acceptance Boundary (§5):** Integration of `hanzoai/kai@28320b01` beneath **Nio**'s absorbing deterministic `DENY` lattice ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)), enforcing six epistemic verdicts over independent kernel and empirical Science Ledger receipts while strictly prohibiting Kai from replacing proof kernels.
6. **Science Ledger Verification Receipt Schema (§6):** Immutable, post-quantum attested provenance record (`hanzo.science.math_receipt.v1`) binding kernel outputs, witness assemblies, Kai verdicts, and retractions across Hanzo Cloud and Zoo (`ZIP-0903`).

### Epistemic Discipline and Verified Corpus Baseline (HIP-0311)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), HIP-1519 distinguishes currently machine-checked artifacts from staged or proposed verification infrastructure:

| Component | Status | Verified Baseline / Exact Scope |
| :--- | :--- | :--- |
| Lean 4.14.0 verification corpus (`hanzoai/proofs@d2c1310d`) | **Machine-checked baseline** | `59/59` Satori theorems (`ZIP-0904..0909` anchors) and `331/331` total `hanzoai/proofs` theorems pass with `0 sorry` and audited axiom manifests. |
| Z3 5.5.0 SMT obligation suite (`hanzoai/proofs@d2c1310d`) | **Machine-checked baseline** | `40/40` bounded SMT obligations (`satori/**/*.smt2`) verified with deterministic `unsat` / explicit witness checks. |
| 80-node Mathematical Dependency Graph (`hanzoai/proofs`) | **Active baseline** | Indexes `80` verified definitions, theorems, SMT obligations, and obstruction anchors across the Satori corpus. |
| Kai 6-verdict epistemic boundary (`hanzoai/kai@28320b01`) | **Partial / Staged integration** | Obstruction-aware decision verifier and sheaf-descent hooks landed in `hanzoai/kai@28320b01`; full multi-generation RSI gating remains gated behind Milestone-1 ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §5.3). |
| Cubical Agda (`--cubical --safe --without-K`) & Rocq CI runners | **Staged** | Constructive open-box Kan filling and cross-prover translation pipelines staged for Campaign 08 and independent re-formalization. |
| `proofs.hanzo.ai` public web workspace & federated `/v1/zoo/witness` assembly | **Draft / Partial** | Extends shipped `/v1/rlvr`, `/v1/zoo/editorial`, and `ML-DSA-65` receipt infrastructure ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md), [HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md)). |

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

### 1. Multi-Prover CI Verification Pipeline

#### 1.1 Five-Engine Verification Stack and Verified Baseline

Conforming `proofs.hanzo.ai` CI pipelines support five complementary engines with strictly enforced trust tiers and pinned toolchain manifests:

| Engine | Pinned Baseline / Stage | Primary Verification Role | Kernel Trust Tier | Mandatory Hygiene & Audit |
| :--- | :--- | :--- | :--- | :--- |
| **Lean 4** | **`4.14.0`** (`59/59` Satori, `331/331` total at `hanzoai/proofs@d2c1310d`) | Primary algebraic, categorical, substrate-evolution, and safety-invariant corpus (`ZIP-0904..0909`) | **Trusted Proof Kernel** | Zero `sorry` or unapproved `axiom`; automated `#print axioms` manifest captured per theorem. |
| **Z3** | **`5.5.0`** (`40/40` obligations at `hanzoai/proofs@d2c1310d`) | Bounded finite constraints, sedenion zero-divisor checks, pushout/cocycle counterexample search | **Bounded Decision Engine** | Deterministic pinned flags and solver digest; checkable proof certificates or independently re-evaluated finite models; uncertified `unsat` tagged `bounded_smt_unreconstructed`. |
| **Cubical Agda** | **Staged** (`--cubical --safe --without-K`) | Constructive homotopy theory, paths, cubes, and open-box Kan filling (`ZIP-0906`) | **Trusted Proof Kernel** | Zero `postulate`, `TRUSTME`, or unchecked pragmas; strictly `--safe --without-K`. |
| **Rocq** | **Staged** | Independent constructive cross-formalizations of high-impact theorems | **Trusted Proof Kernel** | Zero `Admitted` / unapproved `Axiom`; `Print Assumptions` manifest captured per theorem. |
| **CAS** | **Exploratory only** | Symbolic simplification, blade expansion, and conjecture generation | **Untrusted Oracle** | Output MUST be tagged `unverified_conjecture` and NEVER enters verified premise sets without independent kernel checking. |

#### 1.2 Cross-Prover Translation and Axiom-Compatibility Contract

Whenever a lemma verified in Prover $A$ is cited or imported into Prover $B$, the verification pipeline MUST enforce four fail-closed rules:

1. **Explicit Translation Map:** A content-addressed `translation_map_sha256` MUST define exact type, universe, and semantic mappings between $A$ and $B$.
2. **Axiom-Compatibility Gate (`AXIOM_CONFLICT`):** The pipeline MUST compute the union of `#print axioms` / `Print Assumptions` / flags across transitive dependencies and fail closed with `AXIOM_CONFLICT` if mutually inconsistent axioms are composed (for example, Cubical Agda Univalence combined with external Axiom K / UIP).
3. **Zero Silent Trust Escalation:** Imported cross-prover lemmas MUST carry status `cross_prover_assumed` until either a verified proof-term translator replays the proof inside $B$'s kernel or an independent proof directly inside $B$ discharges the lemma.
4. **Clean-Room Pinned Reproducibility:** Every CI run MUST execute inside an unprivileged, network-isolated container recording exact prover version, stdlib commit SHA, container digest, CLI flags, CPU/RAM caps, and wall-clock timeout.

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

`proofs.hanzo.ai` maintains an append-only, deterministically rebuilt **Mathematical Dependency Graph** $G = (V, E)$ (baseline: **`80` indexed Satori nodes** anchored to `hanzoai/proofs@d2c1310d`, expanding monotonically as new definitions, theorems, SMT obligations, obstructions, and experiments land):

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

**Kai** (`POST /v1/decisions`, [HIP-1332](./hip-1332-kai-the-decision-model.md), `hanzoai/kai@28320b01`) enforces the typed epistemic policy boundary over independently generated proof-kernel and empirical Science Ledger receipts, composed strictly beneath **Nio**'s absorbing deterministic `DENY` lattice (`v_eff = v_det ⊔ v_kai`, [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)).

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
    "prover_or_service": "lean4@4.14.0 | z3@5.5.0 | cubical-agda | kai@28320b01",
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

- **Why pair Lean 4.14.0 (`59/59` Satori / `331/331` total) + Z3 5.5.0 (`40/40`) with staged Cubical Agda:** Lean 4 and Z3 deliver immediate machine-checked coverage for algebraic, categorical, and bounded constraint theorems (`ZIP-0904..0909`), while staged Cubical Agda adds constructive homotopy and open-box Kan filling behind a strict axiom-compatibility gate.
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
