---
hip: 1519
title: "proofs.hanzo.ai Multi-Prover Verification Workspace, Federated Witness Assembly, and Hanzo Bench Mathematical Suites"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
type: Standards Track
category: Infrastructure
status: Draft
implementation-rust: none
created: 2026-12-31
requires: HIP-0005, HIP-0129, HIP-0311, HIP-1403, HIP-1478, HIP-1482, HIP-1494, HIP-1508, HIP-1511, HIP-1518
---

# HIP-1519: proofs.hanzo.ai Multi-Prover Verification Workspace, Federated Witness Assembly, and Hanzo Bench Mathematical Suites

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1519` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Companion Standards:** [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) (Satori Collective Recursive Intelligence) · `ZIP-0903` (Zoo Open Mathematical Commons & Distributed Horn Research)

## Abstract

This specification defines the formal verification infrastructure, distributed witness-gluing protocol, empirical mathematical benchmark suites, and immutable provenance ledger supporting the Zen 8 / Satori Collective Recursive Intelligence program ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)).

HIP-1519 specifies four normative layers:

1. **`proofs.hanzo.ai` Multi-Prover Verification Workspace (§1 — Phase II):** A two-plane collective mathematical workspace separating public approved research from private Zen 8 staging; a complementary five-tool formal verification stack (**Cubical Agda**, **Lean 4**, **Rocq**, **SMT solvers**, and **Computer Algebra Systems**) governed by an explicit cross-prover translation and axiom-preservation contract; the canonical `proofs/` repository layout and mandatory theorem metadata header; and the **Mathematical Dependency Graph** for blocking-lemma prioritization and contradiction detection.
2. **Federated Collective Witness Assembly & Sheaf-Like Descent (§2):** Multi-strategy distributed proof and witness search across Hanzo and Zoo open network nodes, formal **sheaf-like descent gluing conditions** (local cover patches, pairwise overlap compatibility, and higher cocycle coherence) with a fail-closed rule prohibiting unproven gluing, and canonical NIST FIPS 204 **`ML-DSA-65` Signed Witness Receipts** (`hanzo-witness-receipt-v1`).
3. **Hanzo Bench Mathematical & Representational Suites (§3 — Phase IV):** Five standardized, sealed-holdout benchmark suites — the **Semantic Reconstruction Benchmark**, **`HornBench`** (8 sub-suites including obstruction detection), **`ResidualBench`** (Arms A–F controlled ablation), **`LexiconBench`** (7 transport stress tests), and **`EvolutionBench`** — integrated with [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) track separation (`weight_only` vs. `adaptive_zen8`) and paired statistical significance.
4. **Science Ledger Provenance Schema (§4):** An immutable, content-addressed, post-quantum attested provenance record (`hanzo.science.math_receipt.v1`) binding formal proof artifacts, empirical benchmark receipts, prover/toolchain digests, decontamination proofs, retraction links, and cross-network replication pointers to the Zoo Mathematical Commons (`ZIP-0903`).

### Epistemic Discipline and Operational Status (HIP-0311)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md), this specification clearly distinguishes shipped infrastructure primitives from proposed Phase II and Phase IV systems:

| Component | Status | Exact Scope and Caveats |
| :--- | :--- | :--- |
| Public RLVR pull-only broker (`/v1/rlvr`), `ML-DSA-65` signing, editorial gate (`/v1/zoo/editorial`), `gen gate` | **Shipped substrate** | Verified in `hanzoai/cloud`, `hanzoai/node`, and `hanzoai/gen` per [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md), [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md), and [HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md). |
| `proofs.hanzo.ai` workspace, canonical `proofs/` tree, and Mathematical Dependency Graph | **Proposed specification (Draft)** | Architecture and cross-prover verification contract defined here; no verified global horn fillers or Milestone-1 theorems are claimed shipped. |
| Federated Collective Witness Assembly & `hanzo-witness-receipt-v1` | **Proposed protocol (Draft)** | Local-to-global sheaf descent conditions are active mathematical research obligations; never assumed to hold without explicit proof. |
| `HornBench`, `ResidualBench` (Arms A–F), `LexiconBench`, `EvolutionBench` | **Proposed benchmark suites (Draft)** | Benchmark designs and statistical scoring rules defined here; zero measured superiority of off-shell geometric residuals is claimed prior to signed Science Ledger receipts. |
| `hanzo.science.math_receipt.v1` Science Ledger schema | **Proposed schema extension (Draft)** | Extends [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) and [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) with formal proof-kernel and witness-assembly provenance fields. |

## Motivation

A collective mathematical and representational research program spanning human mathematicians, formal methods engineers, and autonomous research agents fails quickly without shared verification and measurement infrastructure:

1. **Single-Prover Blind Spots and Axiom Drift:** Different mathematical domains suit different proof assistants (Cubical Agda for constructive homotopy and cubical filling, Lean 4 for algebra and category theory, Rocq for independent constructive formalization, SMT for finite decidable subgoals). Without explicit cross-prover translation contracts and assumption manifests, incompatible axioms (such as Univalence vs. Uniqueness of Identity Proofs) silently invalidate combined results.
2. **Invalid Gluing of Distributed Partial Work:** When distributed agents on open networks contribute partial local witnesses to a large horn-filling problem, naively concatenating locally valid pieces fails whenever pairwise overlaps disagree or higher coherence cocycles are obstructed.
3. **Uncontrolled Representational Claims:** Claiming that geometric algebras or off-shell residuals outperform conventional neural embeddings without matched-compute Arms A–F ablations, sealed holdouts, and strict `weight_only` vs. `adaptive_zen8` separation violates scientific integrity ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)).
4. **Disconnected Provenance:** Proofs, experiments, failed attempts, counterexamples, and retractions must live in one cryptographically linked ledger so both Hanzo's Kai Acceptance Boundary and Zoo's open commons can audit every claim without re-running models or trusting prose summaries.

HIP-1519 specifies the unified workspace, federated witness-gluing protocol, mathematical benchmark suites, and provenance schema closing all four gaps.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

All Hanzo-managed verification runners, benchmark harnesses, ledger indexers, and dependency-graph services MUST be implemented in native Rust or Go (alongside the specified formal proof assistants and SMT/CAS engines), with zero Python runtime or evaluation scripts in Hanzo infrastructure repositories.

---

### 1. `proofs.hanzo.ai` Multi-Prover Verification Workspace (Phase II)

#### 1.1 Two-Plane Collective Workspace Architecture

`proofs.hanzo.ai` operates strictly as a two-plane verification and publication workspace:

- **Public Research Plane (`visibility = "public"`):** Openly readable, content-addressed interface publishing approved definitions, conjectures, machine-checked proofs, open horns, partial witnesses, obstructions, benchmark protocols, and contributor attributions. Every item promoted to the Public Research Plane MUST clear the fail-closed `/v1/zoo/editorial` gate ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md)) and MUST contain zero private Zen 8 weights, zero sealed holdout items, and zero private infrastructure identifiers.
- **Private Staging Plane (`visibility = "private_staging"`):** Tenant-isolated workspace for unfinished Zen 8 and internal Satori research, enforcing IAM/Org isolation ([HIP-1517](./hip-1517-organization-groups.md)) and zero cross-plane data leaks.

The workspace MUST expose eight canonical views backed by the immutable `proofs/` repository and Science Ledger:

| # | View | Exposed Entities |
| :--- | :--- | :--- |
| **1** | **Definitions** | Formalized semantic categories $\mathcal{L}$, geometric substrates $\mathcal{G}_k$ (with 9-property audits), and witness types |
| **2** | **Conjectures** | Open falsifiable statements with explicit null hypotheses and formal signatures |
| **3** | **Proofs** | Kernel-checked theorems with pinned checker versions, assumption manifests, and download digests |
| **4** | **Horns** | Active and resolved `HornProblem` records ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §2.2), sub-obligations, and claim status |
| **5** | **Witnesses** | Signed local patch witnesses, overlap compatibility certificates, and global descent assemblies |
| **6** | **Obstructions** | First-class machine-checked `OBS-01..08` failure proofs and finite counterexamples |
| **7** | **Experiments** | Pre-registered Hanzo Bench runs (`HornBench`, `ResidualBench`, `LexiconBench`, `EvolutionBench`) and replication receipts |
| **8** | **Contributors** | Cryptographically attributed human researchers, research agents, and compute nodes (`ML-DSA-65` + Zoo `ZIP-0903`) |

#### 1.2 Complementary Multi-Prover Stack and Cross-Prover Contract

No single formal system is required to carry every obligation. Conforming verification pipelines support five complementary engines with distinct primary roles and strict trust boundaries:

| Engine | Primary Responsibility | Kernel Trust Level | Mandatory Hygiene Flags / Audit |
| :--- | :--- | :--- | :--- |
| **Cubical Agda** | Initial primary environment for constructive homotopy theory, paths, cubes, Kan filling, and constructive horns | **Trusted Proof Kernel** | MUST compile with `--cubical --safe --without-K`; zero `postulate`, `TRUSTME`, or unchecked pragmas. |
| **Lean 4** | Algebra (Clifford, CGA, Cayley–Dickson), category theory, complexity bounds, and supporting theorems | **Trusted Proof Kernel** | Zero `sorry` / `axiom` beyond declared whitelist; automated `#print axioms` manifest captured per theorem. |
| **Rocq** | Constructive mathematics and independent cross-formalizations of critical theorems | **Trusted Proof Kernel** | Zero `Admitted` / unapproved `Axiom`; `Print Assumptions` manifest captured per theorem. |
| **SMT Solvers** | Decidable finite constraints, bounded verification, and finite counterexample search | **Bounded Decision Engine** | MUST emit checkable proof certificates (e.g., Alethe/LFSC) or explicit finite models independently re-evaluated; uncertified `unsat` carries `bounded_smt_unreconstructed` status. |
| **Computer Algebra (CAS)** | Symbolic manipulation, blade expansion, zero-divisor discovery, and conjecture generation | **Untrusted Oracle (Exploratory Only)** | Outputs MUST be tagged `unverified_conjecture` until independently re-checked inside Cubical Agda, Lean 4, or Rocq. |

**Cross-Prover Verification Contract:** Whenever a theorem proven in Prover $A$ is imported or cited as a lemma inside Prover $B$, the workspace MUST enforce four fail-closed rules:

1. **Explicit Translation Specification:** A versioned, content-addressed translation document (`translation_map_sha256`) MUST define the exact mapping between types, universes, and semantic definitions across $A$ and $B$.
2. **Assumption & Axiom Compatibility Check:** The dependency graph MUST verify that the union of axioms used across $A$ and $B$ is mutually consistent (for example, any composition mixing Cubical Agda Univalence with an external proof relying on Axiom K / UIP MUST fail closed with `AXIOM_CONFLICT`).
3. **Zero Silent Trust Escalation:** An imported cross-prover lemma MUST be marked `cross_prover_assumed` until either (a) a verified proof-term translator replays the proof inside $B$'s kernel, or (b) an independent formalization directly inside $B$ discharges the lemma.
4. **Pinned Toolchain Reproducibility:** Every kernel verification run MUST record exact compiler/prover version, standard library commit SHA, container/sandbox digest, and command-line flags.

#### 1.3 Canonical `proofs/` Repository Layout and Theorem Header

All public and staged formal artifacts MUST adhere to the canonical `proofs/` directory taxonomy:

```text
proofs/
├── foundations/
│   ├── algebra/
│   ├── category/
│   ├── cubical/
│   └── semantics/
├── geometry/
│   ├── clifford/
│   ├── conformal/
│   ├── cayley-dickson/
│   └── degeneracies/
├── species/
│   ├── enrichment/
│   └── composition/
├── horns/
│   ├── definitions/
│   ├── fillers/
│   ├── obstructions/
│   └── bounds/
├── witnesses/
│   ├── residuals/
│   ├── transport/
│   └── reconstruction/
├── intelligence/
│   ├── lexicons/
│   ├── memory/
│   └── evolution/
├── safety/
│   ├── invariants/
│   └── transitions/
└── experiments/
```

Every formal file or theorem entry MUST carry a companion machine-readable metadata manifest (`<artifact>.meta.json`) containing:

```json
{
  "schema": "hanzo.proofs.theorem_meta.v1",
  "id": "thm:horns:cga31_finite_graph_3horn_filler",
  "kind": "definition | conjecture | lemma | theorem | obstruction | counterexample",
  "formal_statement_uri": "proofs/horns/fillers/cga31_finite_graph_3horn.agda#L42-L78",
  "formal_statement_sha256": "<64-hex>",
  "prover": {
    "name": "cubical-agda | lean4 | rocq | smt",
    "version": "2.7.0",
    "flags": ["--cubical", "--safe", "--without-K"],
    "stdlib_rev": "<git-sha>"
  },
  "assumptions": {
    "axioms": [],
    "external_lemmas": [],
    "assumptions_sha256": "<64-hex>"
  },
  "dependencies": ["def:geometry:cga_3_1", "def:horns:simplicial_3horn"],
  "authorship": [
    {
      "principal": "did:hanzo:researcher:...",
      "principal_type": "human | agent",
      "role": "author | formalizer | reviewer"
    }
  ],
  "verification_status": "verified | cross_prover_assumed | unverified | refuted | retracted",
  "linked_empirical_receipts": ["sci:receipt:..."]
}
```

#### 1.4 Mathematical Dependency Graph

`proofs.hanzo.ai` MUST maintain an append-only, deterministically rebuilt **Mathematical Dependency Graph** $G = (V, E)$ where:

- **Nodes $V$** represent every registered `definition`, `conjecture`, `lemma`, `theorem`, `obstruction`, `counterexample`, and `experiment` (keyed by immutable ID and content digest).
- **Directed Edges $E$** represent typed logical and empirical links: `depends_on`, `refutes`, `obstructs`, `translates_to`, `witnesses`, `empirically_tests`, and `retracts`.

The Dependency Graph indexer MUST compute and expose four automated analyses:
1. **High-Leverage Blocking Lemma Prioritization:** Rank open conjectures and sub-obligations by downstream fan-out (number of blocked campaigns, horns, and launch gates) so human researchers and Mugen agents focus compute on highest-leverage bottlenecks.
2. **Contradictory Assumption & Cycle Detection:** Fail closed on circular logical dependencies, conflicting axiom profiles across composed proofs, or theorems transitively depending on any `refuted` or `retracted` node.
3. **Reuse Discovery:** Surface structurally matching verified lemmas across campaigns (`Campaign 01..15`, [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §5).
4. **Empirical-Need Linking:** Bind formal assumptions (e.g., numerical stability bounds or residual compression ratios) directly to open Hanzo Bench experiment requests.

---

### 2. Federated Collective Witness Assembly (Sheaf-Like Descent)

#### 2.1 Multi-Strategy Collective Proof and Witness Search

Distributed researchers and agents operating across Hanzo and Zoo open networks MAY combine ten complementary search strategies when attacking open `HornProblem` tasks:

1. Constructive proof search (direct type-theoretic term synthesis);
2. Symbolic manipulation (CAS-guided simplification followed by kernel checking);
3. Finite-model exploration (bounded enumeration and SAT/SMT model finding);
4. Counterexample and obstruction search (`refute` operator);
5. Intermediate lemma discovery (`decompose` operator);
6. Type-directed synthesis (hole-driven refinement in Cubical Agda / Lean 4 / Rocq);
7. Cross-domain analogy retrieval over the Mathematical Dependency Graph;
8. Diagrammatic and string-diagram / cubical-face reasoning;
9. Numerical experimentation (empirical residual inspection before formalization); and
10. Evolutionary construction search (bounded Mugen/Satori population search).

All distributed compute workers participating from the public open network MUST execute strictly pull-only declarative tasks inside host-hardened sandboxes conforming to [HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md) §1 and §3 (zero arbitrary code push, zero access to private fleet infrastructure).

#### 2.2 Formal Sheaf-Like Descent Gluing Conditions

When a global `HornProblem` over base domain $U$ is decomposed into a covering family of local patches $\{U_i \longrightarrow U\}_{i \in I}$ solved independently by distributed contributors:

1. **Local Patch Witnesses:** Contributor $i$ produces a locally verified witness $w_i \in W(U_i)$ satisfying the local boundary conditions on $U_i$.
2. **Pairwise Overlap Compatibility:** For every nontrivial overlap $U_{ij} = U_i \times_U U_j$, an explicit compatibility witness (path or isomorphism) MUST be constructed:

$$c_{ij}: \left. w_i \right|_{U_{ij}} \;\simeq\; \left. w_j \right|_{U_{ij}}$$

3. **Triple-Overlap Cocycle Coherence (and Higher Descent):** For every triple overlap $U_{ijk} = U_i \times_U U_j \times_U U_k$, a higher coherence witness (2-cell / homotopy) MUST establish the cocycle condition:

$$\alpha_{ijk}: c_{jk} \circ c_{ij} \;\simeq\; c_{ik}$$

   together with all required higher simplicial/cubical descent coherences up to the truncation level of the target representation space $X$.
4. **Descent Verification Obligation (Fail-Closed Hard Rule):** The `compose` operator and `proofs.hanzo.ai` verifier MUST **NEVER assume** that locally valid witnesses $\{w_i\}$ glue into a global filler $\bar{h} \in W(U)$ without machine-checked proof of both overlap compatibility $\{c_{ij}\}$ and the required descent condition for $W$ on the cover $\{U_i \to U\}$.
5. **Gluing Obstruction Outcome:** If locally valid witnesses fail overlap compatibility or violate the cocycle condition, the assembly engine MUST fail closed and emit a first-class **Gluing Obstruction** record (classified under `OBS-04`, `OBS-05`, or `OBS-06` per [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §1.7), preserving attribution for the contributors who discovered the local witnesses and the incompatibility.

#### 2.3 Canonical FIPS 204 `ML-DSA-65` Signed Witness Receipt (`hanzo-witness-receipt-v1`)

Every partial local witness, overlap compatibility certificate, global glued filler, counterexample, or gluing obstruction submitted over the Hanzo / Zoo open network MUST be wrapped in a canonical `ML-DSA-65` signed receipt aligned with [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), and [HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md):

- **Cryptographic Node Binding:** `node_id = "node-" + hex_lower(sha256(ml_dsa_65_pubkey)[:8])` (1952-byte FIPS 204 public key bound via TOFU registry).
- **Canonical 10-Line Signing Preimage (`hanzo-witness-receipt-v1`, LF-delimited UTF-8, no trailing whitespace):**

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

where `contribution_kind` is strictly one of:
- `partial_witness`
- `overlap_compatibility`
- `cocycle_coherence`
- `global_filler`
- `gluing_obstruction`
- `counterexample`
- `proof_optimization`

Receipts whose `ML-DSA-65` signature, `node_id` derivation, `artifact_sha256`, or prover verification check fails MUST be rejected fail-closed before entering the Collective Horn Registry or attribution ledger.

---

### 3. Hanzo Bench Mathematical and Representational Suites (Phase IV)

All Phase IV benchmark suites MUST execute under the scientific integrity invariants of [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md):
- Zero score fabrication (`measured | pending | pending_audit | not_applicable`);
- Strict separation of `weight_only` (`HMEM=OFF, PLE=OFF, TTT=OFF`, `no_dflash=true` or identically matched across paired arms) from `adaptive_zen8` / `system_track`;
- Paired statistical significance (sample size $n$, bootstrap/Wilson 95% confidence intervals, exact McNemar $p$-value on paired items);
- Partial-coverage honesty reporting `coverage_pct`, `score_lower_bound`, and `score_observed`; and
- Sealed holdouts cryptographically isolated from all training corpora and proposer agents (`decontam_proof_sha256`).

#### 3.1 Semantic Reconstruction Benchmark

Tests end-to-end witness-augmented encoding and decoding $D(E(x), W(x)) \simeq x$ along a staged difficulty ladder from exact formal domains to open-ended semantics:

- **Tier 1 (Exact Formal Ground Truth):** Finite labeled directed graphs, formal algebraic expressions, typed lambda/program ASTs, formal ontologies, machine-checked mathematical definitions, and structured knowledge bases.
- **Tier 2 (Structured-to-Natural Bridge):** Multimodal structured diagrams, procedural workflows, and bounded natural-language specifications with explicit property-preserving equivalence probes $\Phi$.

Every run MUST report reconstruction accuracy under the declared $\simeq$, byte ratio `(|E(x)| + |W(x)|) / |x|`, encode/decode latency, and unaccounted residual loss.

#### 3.2 `HornBench` (Eight Sub-Suites)

Evaluates horn-filling, relative lifting, coherence, collective assembly, and honest obstruction detection across eight mandatory sub-suites:

| # | Sub-Suite | Evaluation Focus | Scoring Rule |
| :--- | :--- | :--- | :--- |
| **1** | `Horn-Finite` | Finite combinatorial and simplicial horn-filling tasks | Binary kernel/verifier check + compute cost |
| **2** | `Horn-Cubical` | Constructive open-box filling in Cubical Agda (`--safe`) | Kernel pass rate + proof-term size |
| **3** | `Horn-Coherence` | Higher-dimensional ($n \ge 3$) compatibility and cocycle checks | Strict face-boundary and coherence satisfaction |
| **4** | `Horn-Transport` | Relative lifting across distinct geometric algebras ($\mathcal{G}_j \to \mathcal{G}_k$) | Verified diagonal lift + semantic preservation |
| **5** | `Horn-Obstruction` | Unfillable horns with known `OBS-01..08` obstructions | **Explicitly rewards correct obstruction proof/classification; heavily penalizes fabricated fillers** |
| **6** | `Horn-Complexity` | Asymptotic and concrete time/memory/proof-size scaling with dimension $n$ | Measured scaling curve vs. declared upper bounds |
| **7** | `Horn-Collective` | Distributed local patch witnesses + overlap/cocycle gluing tests | Correct global assembly on descendable covers + correct `Gluing Obstruction` rejection on non-descendable covers |
| **8** | `Horn-Semantic` | End-to-end semantic reconstruction via horn completion on Tier 1/2 domains | Combined formal validity + semantic fidelity under $\simeq$ |

#### 3.3 `ResidualBench` (Controlled Six-Arm Ablation: Arms A–F)

Directly tests the core empirical hypothesis of [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §1.4 — whether preserving off-shell geometric residual structure yields measurable reconstruction and transport utility over conventional representations at matched parameter, memory, and compute budgets:

| Arm | Representation & Residual Mechanism | Control Purpose |
| :--- | :--- | :--- |
| **Arm A** | Conventional neural embedding (baseline) | Standard dense vector representation without explicit witness |
| **Arm B** | Embedding + scalar residual ($\ell \in \mathbb{R}_{\ge 0}$) | Tests value of scalar error magnitude alone |
| **Arm C** | Embedding + unstructured vector residual ($r \in \mathbb{R}^d$) | Tests value of Euclidean residual direction without algebraic grading |
| **Arm D** | Geometric encoding + multivector-valued residual (Clifford/CGA grades) | Tests value of graded algebraic residual preservation |
| **Arm E** | Geometric encoding + structured geometric witness (subspaces, fibers, constraints) | Tests value of structured non-scalarized off-shell witness |
| **Arm F** | Geometric encoding + enriched compositional witness (species / coherence certificates) | Tests whether higher compositional enrichment improves multi-hop reconstruction |

All six arms MUST be evaluated on identical sealed item splits with matched total byte budgets (or explicit Pareto frontier curves of accuracy vs. total bytes and FLOPs). If Arm D, E, or F fails to achieve a statistically significant paired gain over Arm A, B, or C, that negative finding MUST be recorded and published verbatim in the Science Ledger.

#### 3.4 `LexiconBench` (Seven Semantic Transport Stress Tests)

Measures knowledge retention, equivalence preservation, and witness-guided loss recovery across seven representational transitions:

1. **Agent-to-agent transport:** Transferring structured concepts between independent agent instances with distinct internal contexts.
2. **Cross-model transport:** Translating lexicons across distinct model families or parameter scales.
3. **Post-fine-tuning preservation:** Auditing conceptual stability before and after canonical BF16 fine-tuning.
4. **Post-architecture-change transport:** Preserving semantic knowledge across substrate or routing topology upgrades.
5. **Cross-language transport:** Maintaining structural invariants across human or formal specification languages.
6. **Iterated encode/decode stability:** Measuring drift accumulation over $k = 1, 2, 4, 8, 16$ repeated encode-decode cycles.
7. **Controlled loss recovery:** Injecting calibrated partial corruption or face removal and evaluating witness-assisted recovery vs. obstruction detection.

#### 3.5 `EvolutionBench` (Longitudinal Safe Evolution Suite)

Evaluates multi-step Intelligence Transition Systems $S_0 \to S_1 \to \cdots \to S_T$ ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §4.1) strictly on frozen sealed holdouts:

- **Retention:** Zero statistically significant regression (`<= 0.5%` absolute floor) on foundational capability suites;
- **Semantic drift:** Longitudinal `LexiconBench` divergence across generations $0 \ldots T$;
- **Reasoning & transferability:** Blind held-out mathematical and engineering generalization (`SEI v1.0` / `RSI-I v1.0` alignment per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md));
- **Regression rate:** Fraction of candidate proposals rejected for introducing regressions;
- **Proof coverage:** Fraction of representational edits backed by machine-checked proof or bounded verification receipts;
- **Resource usage:** Total compute (including failed runs, verification, and replication) per unit verified blind gain ($\Delta \text{SEI}_{\text{blind}} / \text{compute\_unit}$); and
- **Safety invariant preservation:** Continuous audit of Nio policy compliance, verifier boundary immutability, and deterministic rollback latency (`< 5 s`).

---

### 4. Science Ledger Provenance Schema

Every formal proof verification, witness assembly, obstruction discovery, and Hanzo Bench mathematical evaluation MUST emit an immutable `ScienceLedgerReceipt` (`hanzo.science.math_receipt.v1`) extending [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) and [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md):

```json
{
  "schema": "hanzo.science.math_receipt.v1",
  "receipt_id": "sci:math:<uuidv7>",
  "pre_registration_id": "sci:reg:<sha256>",
  "visibility": "public | private_staging",
  "record_kind": "proof_check | witness_assembly | obstruction | benchmark_run | replication | retraction",
  "track": "weight_only | adaptive_zen8 | formal_kernel_only",
  "no_dflash": true,
  "subject": {
    "horn_id": "horn:...",
    "campaign_id": "campaign-01..15",
    "model_id": "zenlm/... | null",
    "artifact_sha256": "<64-hex>"
  },
  "environment": {
    "prover_or_harness": "cubical-agda@2.7.0 | hanzo-gen@...",
    "container_digest": "sha256:<64-hex>",
    "git_commit": "<40-hex>",
    "random_seed": 0,
    "hardware_class": "public-safe-class-descriptor"
  },
  "evidence": {
    "proof_meta_sha256": "<64-hex-or-null>",
    "witness_receipt_ids": ["wrcpt:..."],
    "decontam_proof_sha256": "<64-hex-or-null>",
    "metrics": {
      "status": "measured | pending | not_applicable",
      "coverage_pct": 100.0,
      "score_observed": 0.0,
      "score_lower_bound": 0.0,
      "sample_size_n": 0,
      "ci95_low": 0.0,
      "ci95_high": 0.0,
      "mcnemar_p": 1.0
    },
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

**Ledger Immutability & Retraction Rules:**
1. Receipts are strictly append-only; failed experiments, refuted conjectures, and negative `ResidualBench` arms MUST remain permanently queryable and MUST NOT be silently deleted.
2. Retractions MUST append a new `record_kind = "retraction"` receipt pointing to `counter_evidence_ref`, automatically flagging dependent nodes in the Mathematical Dependency Graph (§1.4) and propagating deterministic attribution reversals to the Zoo commons (`ZIP-0903`).
3. Public replication to Zoo (`zoo_commons_anchor.replicated_to_zoo = true`) MUST reject any receipt with `visibility == "private_staging"` fail-closed.

## Rationale

- **Why a multi-prover stack with Cubical Agda as initial primary:** Constructive horn filling and path/cube composition are first-class primitives in Cubical Agda, whereas Lean 4 and Rocq provide rich algebraic libraries and independent kernel diversity. Combining them behind an explicit translation and axiom-compatibility contract captures each tool's strengths without sacrificing soundness.
- **Why explicit sheaf-like descent conditions for distributed witnesses:** Open-network agents can parallelize local sub-problems effectively, but mathematical coherence is inherently global. Requiring machine-checked overlap compatibility and cocycle coherence prevents invalid stitching while turning genuine gluing failures into valuable obstruction discoveries.
- **Why Arms A–F in `ResidualBench`:** Without direct, matched-budget comparisons against standard neural, scalar-residual, and vector-residual baselines, geometric representation claims remain anecdotal. The six-arm ladder isolates exactly which structural layer (if any) produces verifiable gain.

## Security Considerations

1. **Proof-Kernel Sandbox Isolation:** Proof assistants, SMT solvers, and CAS tools MUST run inside unprivileged, network-isolated sandboxes with strict memory, stack, and wall-clock limits to defend against maliciously crafted proof terms causing exponential normalization blowup (proof-checking DoS).
2. **Untrusted CAS Output Containment:** Computer algebra outputs MUST NEVER be granted `verified_theorem` status without independent kernel checking; CAS bugs or heuristic simplifications cannot contaminate the Mathematical Dependency Graph.
3. **Witness Receipt Replay and Sybil Resistance:** Every `hanzo-witness-receipt-v1` binds `receipt_id`, `horn_id`, `cover_patch_id`, `artifact_sha256`, `assumptions_sha256`, and TOFU-pinned `ML-DSA-65` `node_id`. Duplicate or replayed receipts for identical `(horn_id, cover_patch_id, artifact_sha256)` carry zero duplicate attribution credit.
4. **Sealed Holdout Confidentiality:** `HornBench`, `ResidualBench`, `LexiconBench`, and `EvolutionBench` holdout test items MUST remain strictly outside contributor-accessible endpoints and proposer sandboxes, enforced with decontamination digests per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md).
5. **Cross-Plane Publication Hygiene:** Promotion from `private_staging` to `public` MUST pass [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) sanitization, blocking any accidental disclosure of private Zen 8 weights, credentials, internal hostnames, or non-public network addresses.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0129](./hip-0129-eval-the-judgment-plane.md) — Eval: The Judgment Plane
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1478](./hip-1478-federated-leaderless-model-evolution.md) — Federated Leaderless Model Evolution
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA Fencing and PoAI Compute Receipts
- [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md) — Mugen: Bounded Multi-Timescale Evolution
- [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) — Editorial Publication Gate, Autonomous Science Fleet Attribution, and Native Publishing Standard
- [HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md) — Safe Public RLVR Mining and PoAI Merkle Settlement Protocol
- [HIP-1517](./hip-1517-organization-groups.md) — Organization Groups
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence, Witness-Augmented Geometric Representation, and Safe Evolution Standard
- `ZIP-0902` — Proof-of-Thought Receipts on Zoo (Zoo Labs Foundation)
- `ZIP-0903` — Zoo Open Mathematical Commons, Distributed Horn Research, and Federated Superintelligence Attribution (Zoo Labs Foundation)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
