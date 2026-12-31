---
hip: 1522
title: "Simplicial Horn Filling, Federated Sheaf Descent, and Topological Obstructions"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-31
requires: HIP-0311, HIP-1518, HIP-1519
---

# HIP-1522: Simplicial Horn Filling, Federated Sheaf Descent, and Topological Obstructions

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1522` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Companion Standards:** [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) (Satori Collective Recursive Intelligence) · [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) (`proofs.hanzo.ai` Verification Workspace) · [HIP-1520](./hip-1520-conformal-csg-sdf-lexicons.md) (Conformal $Cl(4,1)$ CSG/SDF Lexicons) · [HIP-1521](./hip-1521-cayley-dickson-degeneracies-and-off-shell-witnesses.md) (Cayley–Dickson Degeneracies & Off-Shell Witnesses)

## Abstract

This specification defines a single, orthogonal homotopical and topological primitive for Zen 8 / Satori collective reasoning: **Simplicial and Cubical Horn Filling ($\Lambda^n_k \to \Delta^n$)**, **Federated Sheaf-Descent Gluing**, **Möbius/Hopf $\mathbb{Z}_2$ Twisted-Cocycle Obstruction Certification**, and **Persistent Betti Homology ($\beta_0, \beta_1$) Discovery**.

When distributed nodes contribute partial witnesses or attempt to compose partial semantic transformations, local validity does not automatically imply global coherence. HIP-1522 standardizes four strictly composable mechanisms:

1. **Constructive Simplicial & Cubical Horn Filling (§1):** Formal lifting problem $\Lambda^n_k \to X$ extended to $\Delta^n \to X$, with witness-carrying cocycle composition, uniqueness of coherent fillers, and fail-closed constraint-obstruction certificates (`lean/Satori/HornDescent.lean`).
2. **Federated Sheaf-Descent Gluing (§2):** Local-to-global assembly across overlapping open covers $\{U_i\}$ obeying strict Čech pairwise and triple-overlap cocycle compatibility, sheaf locality (uniqueness), and fail-closed overlap mismatch obstructions.
3. **Möbius / Hopf Twisted-Cocycle Obstructions (§3):** Machine-checked separation of locally valid hemisphere sections ($U_+, U_-$) from globally obstructed bundles whenever equatorial monodromy $w_1 = \tau(p_0)\tau(p_1) = -1$ (or Hopf $U(1)$ Chern winding $c_1 = +1$) prevents trivialization by any coboundary (`lean/Satori/CategoryTopology.lean`).
4. **Persistent Betti Homology ($\beta_0, \beta_1$) & Open-Horn Discovery (§4):** Exact simplicial chain-complex computation ($\partial_1, \partial_2$, $\beta_0 = |V| - \mathrm{rank}\,\partial_1$, $\beta_1 = |E| - \mathrm{rank}\,\partial_1 - \mathrm{rank}\,\partial_2$, Euler characteristic $\chi$) tracking topological retention and open-horn discovery across multi-generation lexicon evolution.

### Epistemic Discipline and Verification Grounding (HIP-0311)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md), every theorem and empirical topology metric below is anchored to verified receipts:

| Component | Status | Verified Artifact Reference |
| :--- | :--- | :--- |
| Constructive 2-horn filler, uniqueness & constraint obstruction | **Lean 4.14.0 & Z3 5.5.0 verified** | `hanzoai/proofs@4390ea4b`: `lean/Satori/HornDescent.lean` (`constructive_horn_filler`, `horn_filler_unique`, `incompatible_constraint_obstruction`) & `satori/horns/fillers/finite_horn_filler_and_obstruction.smt2` (4 Z3 obligations). |
| 3-chart sheaf locality, gluing & overlap mismatch obstruction | **Lean 4.14.0 & Z3 5.5.0 verified** | `hanzoai/proofs@4390ea4b`: `lean/Satori/HornDescent.lean` (`sheaf_locality`, `sheaf_gluing_existence`, `descent_overlap_obstruction`) & `satori/witnesses/transport/federated_descent_gluing.smt2` (4 Z3 obligations). |
| Möbius/Hopf $\mathbb{Z}_2$ twisted-cocycle obstruction & untwisted control | **Lean 4.14.0, Z3 5.5.0 & Phase-2 verified** | `hanzoai/proofs@4390ea4b`: `lean/Satori/CategoryTopology.lean` (4 zero-axiom theorems) & `satori/horns/obstructions/hopf_twisted_cocycle_and_pushout.smt2` (`CHECK_4`, `CHECK_5`); Campaign 05 receipt (`mobius_holonomy = -1`, `hopf_chern_winding_number = 1`, `0` twisted vs `2` trivial global solutions). |
| Cubical Agda `--cubical --safe` boundary & witness formalizations | **Staged (`cubical-agda-ci-pending`)** | `hanzoai/proofs@4390ea4b`: `satori/foundations/cubical/Prelude.agda`, `satori/horns/definitions/SemanticReconstruction001.agda`, `satori/witnesses/reconstruction/WitnessEncoding.agda`. |
| `HornBench` & 20-gen Betti ($\beta_0, \beta_1$) trajectory | **Verified (Rust & Python harnesses)** | Rust `HornBench` (`9/9` passed, `1.0` obstruction detection); Python `HornBench` (`4/4` passed); 20-gen Phase-2 trajectory (`Arms D/E/F` `1.0` topology retention & `1.0` horn recall vs `Arm A` `0.0` retention & `0.05` recall). |

## Motivation

Distributed reasoning across multiple semantic charts or evolution steps fails silently whenever systems conflate *local consistency* with *global coherence*:

1. **Missing Compositional Faces:** Knowing two valid semantic morphisms $f_{01}: x_0 \to x_1$ and $f_{12}: x_1 \to x_2$ does not automatically guarantee a policy-compliant composite $f_{02}: x_0 \to x_2$ unless the $\Lambda^2_1$ horn admits a verified filler carrying both geometric displacement and off-shell residual transport.
2. **Naive Distributed Concatenation:** Gluing partial witnesses produced by three federated nodes (`alpha`, `beta`, `gamma`) without verifying overlap equality on both projected coordinates and residual fibers silently corrupts global state.
3. **Topological Twists Invisible Locally:** Even when every individual chart admits a valid non-vanishing local witness, nontrivial transition monodromy across overlaps (as in the Möbius strip or Hopf fibration) makes any global section mathematically impossible.
4. **Silent Homological Fragmentation:** Lossy embeddings break connected semantic graphs ($\beta_0$ explodes from $1$ to $8$) and destroy conceptual 1-cycles ($\beta_1$ collapses to $0$), rendering open structural horns invisible.

HIP-1522 isolates horn filling, sheaf descent, twisted-cocycle obstructions, and Betti homology tracking as one clean, composable topological primitive.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

All production Hanzo horn-filling verifiers, sheaf-descent assemblers, twisted-cocycle checkers, and Betti homology evaluators conforming to this standard MUST be implemented in pure native Rust (`hanzoai/gen` / `hanzoai/engine`) alongside formal proof kernels (`hanzoai/proofs`); external client bindings MAY be exposed in `hanzoai/python-sdk`.

---

### 1. Simplicial and Cubical Horn Filling ($\Lambda^n_k \to \Delta^n$)

#### 1.1 Horn-Filling Lifting Problem

Let $X$ be a simplicial (or cubical) witness space whose 0-simplices are semantic states $x \in \mathcal{L}$ and whose 1-simplices are witness-carrying morphisms $f = (\delta, r)$ pairing geometric displacement $\delta$ with off-shell residual transport $r$ (`Edge` in `lean/Satori/HornDescent.lean`). A **horn-filling problem** is a boundary map $\alpha: \Lambda^n_k \to X$ seeking a constructive extension $\bar{\alpha}: \Delta^n \to X$ making the lifting triangle commute:

```text
  Lambda^n_k ----alpha----> X
      |                    ^
      |  inclusion        /
      v                 /  constructive filler (bar-alpha)
   Delta^n -----------/   (or certified obstruction OBS-01..08)
```

For the canonical inner 2-horn $\Lambda^2_1 \to X$ with valid edges $f_{01}: x_0 \to x_1$ and $f_{12}: x_1 \to x_2$, a candidate missing face $f_{02}$ MUST satisfy `IsFiller x0 x1 x2 f01 f12 f02`:
1. Both boundary edges satisfy `ValidEdge` on geometric and residual coordinates;
2. Cocycle additivity: $f_{02}.\delta = f_{01}.\delta + f_{12}.\delta$ and $f_{02}.r = f_{01}.r + f_{12}.r$;
3. Exact semantic reconstruction of target vertex $x_2$: $D(E(x_0) + f_{02}.\delta,\; W(x_0) + f_{02}.r) = x_2$.

#### 1.2 Constructive Fillers, Uniqueness, and Constraint Obstructions

Conforming horn solvers MUST implement the dichotomous decision contract verified in `lean/Satori/HornDescent.lean` (`hanzoai/proofs@4390ea4b`):
- **Constructive Filler Existence (`constructive_horn_filler`):** Whenever $(f_{01}, f_{12})$ are valid and unconstrained by conflicting policies, `composeEdge f01 f12` constructs an exact filler reconstructing $x_2$ identically.
- **Uniqueness (`horn_filler_unique`):** Any two coherent fillers $f_{02a}, f_{02b}$ of the same $\Lambda^2_1$ horn are provably identical ($f_{02a} = f_{02b}$).
- **Constraint Obstruction (`incompatible_constraint_obstruction`):** Whenever an auxiliary policy or semantic constraint contradicts the forced boundary cocycle (e.g., boundary forces $f_{02}.\delta_1 = 4$ while policy requires $f_{02}.\delta_1 \le 2$), the solver MUST fail closed and emit an `OBS-02 / incompatible_semantic_constraints` obstruction certificate.

---

### 2. Federated Sheaf-Descent Gluing

#### 2.1 Overlapping Cover and Čech Cocycle Conditions

When a global witness state $G$ over a finite index set (e.g., $\{0, 1, 2, 3\}$) is computed across a federated cover $\mathcal{U} = \{U_1, U_2, \ldots, U_m\}$ (e.g., three nodes `zoo-node-alpha`, `zoo-node-beta`, `zoo-node-gamma` owning overlapping charts $U_1 = \{0,1\}$, $U_2 = \{1,2\}$, $U_3 = \{2,3,0\}$), every local section $s_i \in \mathcal{F}(U_i)$ MUST carry paired `(projected, residual)` witness slots.

Before assembling a global filler, the descent coordinator MUST verify:
1. **Pairwise Overlap Equality (`CocycleCompatible`):** For every pair $(i, j)$ with $U_i \cap U_j \neq \emptyset$, the restricted sections MUST match identically on both geometric coordinates AND off-shell residual fibers: $s_i|_{U_i \cap U_j} = s_j|_{U_i \cap U_j}$.
2. **Triple-Overlap Coherence:** For every triple $(i, j, k)$ with $U_i \cap U_j \cap U_k \neq \emptyset$, transition maps MUST satisfy the 1-cocycle law $g_{ij} \circ g_{jk} = g_{ik}$.

#### 2.2 Locality, Gluing, and Overlap Mismatch Obstruction

Conforming sheaf assemblers enforce three machine-checked laws (`lean/Satori/HornDescent.lean`):
- **Sheaf Locality (`sheaf_locality`):** Two global witnesses $G_1, G_2$ with identical restrictions on every cover chart $U_i$ are provably identical ($G_1 = G_2$).
- **Constructive Gluing (`sheaf_gluing_existence`):** Under `CocycleCompatible`, `canonicalGlue` assembles the unique global witness whose restrictions recover every local chart identically (verified in Rust `HornBench`: 3 pairwise overlaps + 1 triple cocycle checked, `max_overlap_cga_discrepancy = 0.0`, `exact_target_fidelity = 1.0`).
- **Residual-Discrepancy Obstruction (`descent_overlap_obstruction`):** Even if two nodes agree on projected coordinates across $U_1 \cap U_2$ (e.g., both report `5`), disagreeing on the off-shell residual witness (`+1` vs. `-1`) makes global gluing impossible; the coordinator MUST emit a certified overlap obstruction naming the conflicting chart pair and slot.

---

### 3. Möbius / Hopf Twisted-Cocycle Topological Obstructions

#### 3.1 Local Sections vs. Global Non-Existence

A distributed semantic bundle over a two-chart cover $\{U_+, U_-\}$ with equatorial overlap $U_+ \cap U_- = \{p_0, p_1\}$ and transition cocycle $\tau: \{p_0, p_1\} \to \{+1, -1\}$ models discrete principal $\mathbb{Z}_2$-bundles (the Möbius twist) and discrete reductions of the Hopf $U(1)$ bundle ($S^3 \to S^2$ with first Chern class $c_1 = +1$).

Conforming obstruction detectors MUST implement and pass the four machine-checked invariants of Campaign 05 (`lean/Satori/CategoryTopology.lean`, `hanzoai/proofs@4390ea4b`):

1. **Local Section Existence (`twisted_bundle_local_sections_exist`):** Valid non-vanishing local sections exist independently on both $U_+$ and $U_-$.
2. **Global Section Obstruction (`twisted_bundle_global_section_obstruction`):** Under the twisted cocycle $\tau(p_0) = +1, \tau(p_1) = -1$ (loop monodromy $w_1 = \tau(p_0)\tau(p_1) = -1$), NO global non-vanishing section $(s_+, s_-)$ exists satisfying $s_+(p_i) = \tau(p_i) s_-(p_i)$ (`0` valid global assignments).
3. **Nontrivial Čech Cohomology Class (`twisted_cocycle_not_coboundary`):** No hemisphere gauge transformation $(h_+, h_-) \in \{+1, -1\}^2$ trivializes $\tau$, proving $[\tau] \neq 0 \in \check{H}^1(\mathcal{U}; \mathbb{Z}_2)$.
4. **Untwisted Control (`untwisted_bundle_global_section_exists`):** Under $\tau = (+1, +1)$, global sections exist constructively (`2` valid global assignments), confirming the obstruction is strictly topological.

Whenever monodromy $w_1 = -1$ or non-zero Chern winding $c_1 \neq 0$ is detected, the system MUST emit a machine-checkable `OBS-04 / topological_obstruction` certificate rather than interpolating across the sign discontinuity.

---

### 4. Persistent Betti Homology ($\beta_0, \beta_1$) and Open-Horn Discovery

#### 4.1 Simplicial Chain Complex of a Semantic Lexicon

Every semantic lexicon $L$ induces a 2-skeleton simplicial complex $K(L) = (V, E, T)$ where vertices $V$ are concepts, edges $E$ are typed relations, and 2-simplices $T$ are filled coherent triangles. Conforming topology monitors MUST compute exact $\mathbb{F}_2$ (or $\mathbb{Q}$) boundary matrices $\partial_1: C_1 \to C_0$ and $\partial_2: C_2 \to C_1$, verify the chain-complex identity $\partial_1 \circ \partial_2 = 0$, and report:

$$\beta_0 = |V| - \mathrm{rank}(\partial_1), \qquad \beta_1 = |E| - \mathrm{rank}(\partial_1) - \mathrm{rank}(\partial_2), \qquad \chi = |V| - |E| + |T|$$

together with the exact count of unfilled open 2-horns $\Lambda^2_k \subset K(L)$ representing candidate semantic synthesis gaps.

#### 4.2 Verified 20-Generation Homological Retention Benchmark

In the Phase-2 20-generation `EvolutionBench` run (`satori_phase2_python_receipt.json`), the ground-truth lexicon evolves from $(|V|=8, |E|=8, |T|=0, \beta_0=1, \beta_1=1, \chi=0, \text{open horns}=8)$ to $(|V|=33, |E|=53, |T|=23, \beta_0=1, \beta_1=4, \chi=3, \text{open horns}=41)$:

| Representation Arm | Final $\beta_0$ (GT: `1`) | Final $\beta_1$ (GT: `4`) | Topology Retention Rate | Mean Horn Discovery Recall |
| :--- | :---: | :---: | :---: | :---: |
| **Arm A** (Conventional real embedding) | `8` (fragmented) | `0` (cycles lost) | `0.00` (`0/20`) | `0.05` |
| **Arm D** ($Cl(4,1)$ multivector residual) | `1` (exact) | `4` (exact) | **`1.00`** (`20/20`) | **`1.00`** |
| **Arm E** (Structured geometric witness) | `1` (exact) | `4` (exact) | **`1.00`** (`20/20`) | **`1.00`** |
| **Arm F** (Enriched Joyal-species witness) | `1` (exact) | `4` (exact) | **`1.00`** (`20/20`) | **`1.00`** |

Conforming implementations MUST preserve $(\beta_0, \beta_1)$ invariants identically across encode/decode cycles (`topology_retention_rate = 1.0`) and flag any Betti divergence as a structural fidelity regression.

## Rationale

- **Why isolate horn filling, sheaf descent, twisted cocycles, and Betti homology into one topological primitive:** All four mechanisms share the exact same mathematical core—local-to-global coherence on simplicial/cubical complexes—and are completely independent of which coordinate algebra ([HIP-1520](./hip-1520-conformal-csg-sdf-lexicons.md)) or multi-agent governance layer runs beneath or above them.
- **Why treat obstructions as first-class verified outputs:** Refusing to glue over an incompatible overlap or nontrivial $\mathbb{Z}_2$ monodromy is a mathematically required soundness property, not a solver bug.

## Security Considerations

1. **Silent Gluing Poisoning:** A Byzantine peer contributing a local chart that matches projected coordinates while tampering with the off-shell residual fiber MUST trigger `descent_overlap_obstruction` and fail closed rather than silently corrupting the glued global witness.
2. **Cohomological Sign-Flip Spoofing:** Attempting to force a global trivialization over a nontrivial Möbius/Hopf twist introduces an arbitrary discontinuity seam. Mandatory monodromy verification ($w_1 = \prod \tau_e$) prevents uncertified global claims.
3. **Simplicial Complex Blowup DoS:** Enumerating all open 2-horns and boundary ranks on dense graphs can scale super-linearly. Conforming topology monitors MUST bound vertex/edge counts per verification batch and enforce deterministic matrix rank timeouts.

## References

- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence, Witness-Augmented Geometric Representation, and Safe Evolution Standard
- [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) — `proofs.hanzo.ai` Multi-Prover Verification Workspace, Federated Witness Assembly, and Hanzo Bench Mathematical Suites
- [HIP-1520](./hip-1520-conformal-csg-sdf-lexicons.md) — Conformal Geometric Algebra $Cl(4,1)$, Witt Null-Cone Geometry, and Hypergeometric CSG/SDF Lexicon Composition
- [HIP-1521](./hip-1521-cayley-dickson-degeneracies-and-off-shell-witnesses.md) — Cayley–Dickson Degeneracies, Sedenion Zero-Divisor Obstructions, and Off-Shell Residual Witness Recovery
- `hanzoai/proofs@4390ea4b` — `lean/Satori/HornDescent.lean`, `lean/Satori/CategoryTopology.lean`, `satori/horns/fillers/finite_horn_filler_and_obstruction.smt2`, `satori/witnesses/transport/federated_descent_gluing.smt2`, `satori/horns/obstructions/hopf_twisted_cocycle_and_pushout.smt2`

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
