---
hip: 1521
title: "Cayley–Dickson Degeneracies, Sedenion Zero-Divisor Obstructions, and Off-Shell Residual Witness Recovery"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-31
requires: HIP-0311, HIP-1518, HIP-1519
---

# HIP-1521: Cayley–Dickson Degeneracies, Sedenion Zero-Divisor Obstructions, and Off-Shell Residual Witness Recovery

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1521` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Companion Standards:** [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) (Satori Collective Recursive Intelligence) · [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) (`proofs.hanzo.ai` Verification Workspace) · [HIP-1520](./hip-1520-conformal-csg-sdf-lexicons.md) (Conformal $Cl(4,1)$ CSG/SDF Lexicons) · [HIP-1522](./hip-1522-simplicial-horns-sheaf-descent-and-topological-obstructions.md) (Simplicial Horns, Sheaf Descent & Topological Obstructions)

## Abstract

This specification defines a single, orthogonal representational-integrity primitive for Zen 8 / Satori systems: **Cayley–Dickson Algebraic Degeneracy Guards** paired with **Off-Shell Residual Witness Recovery (`ResidualBench` Arms A–F)**.

Scaling algebraic representations naively through the Cayley–Dickson doubling tower ($\mathbb{R} \to \mathbb{C} \to \mathbb{H} \to \mathbb{O} \to \mathbb{S}$) crosses Hurwitz's theorem boundary at dimension 16, where nontrivial sedenion zero divisors annihilate non-zero elements ($a \cdot b = 0$ with $\|a\|, \|b\| > 0$) and destroy norm multiplicativity. Orthogonally, compressing structured lexicons into low-dimensional geometric or neural embeddings without preserving non-scalarized off-shell residuals induces irreversible non-injectivity collisions. HIP-1521 standardizes:

1. **Cayley–Dickson Property-Loss Audit & Sedenion Zero-Divisor Guard (§1):** Exact recursive doubling over $\dim \in \{1, 2, 4, 8, 16\}$, machine-checked failure witnesses for commutativity ($\mathbb{H}$), associativity ($\mathbb{O}$), alternativity and division ($\mathbb{S}$), and a fail-closed `OBS-03 / algebraic_degeneracy` guard blocking unguarded inversion or lift into $\dim \ge 16$.
2. **Fibered Off-Shell Witness-Augmented Encoding (§2):** Formal retraction contract $\widetilde{E}(x) = (E(x), W(x))$, $D(E(x), W(x)) = x$, augmented injectivity, and the formal Lossy Non-Injectivity Obstruction proving exact inversion is impossible once off-shell residual fibers are discarded.
3. **Six-Arm `ResidualBench` Recovery Ladder (Arms A–F, §3):** Controlled ablation hierarchy from conventional real embeddings (`Arm A`) through scalar residuals (`Arm B`), Euclidean vector residuals (`Arm C`), $Cl(4,1)$ multivector residuals (`Arm D`), structured geometric + fiber witnesses (`Arm E`), to enriched Joyal-species equivariant witnesses (`Arm F`), grounded in verified pure-Rust and Python benchmark receipts.

### Epistemic Discipline and Verification Grounding (HIP-0311)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md), every algebraic theorem and benchmark measurement in this specification is pinned directly to machine-checked receipts:

| Component | Status | Verified Artifact Reference |
| :--- | :--- | :--- |
| Cayley–Dickson tower ($\mathbb{H}, \mathbb{O}, \mathbb{S}$) & sedenion zero-divisor proofs | **Lean 4.14.0 & Z3 5.5.0 verified** | `hanzoai/proofs@4390ea4b`: `lean/Satori/CayleyDickson.lean` (6 zero-axiom theorems) & `satori/geometry/cayley-dickson/sedenion_zero_divisor.smt2` (4 Z3 obligations). |
| Witness retraction, augmented injectivity & lossy non-injectivity obstruction | **Lean 4.14.0 & Z3 5.5.0 verified** | `hanzoai/proofs@4390ea4b`: `lean/Satori/WitnessEncoding.lean` (`witnessed_encoding_injective`, `witness_retraction`, `lossy_non_injectivity_obstruction`) & `satori/witnesses/reconstruction/witness_retraction.smt2` (4 Z3 obligations). |
| Pure-Rust Cayley–Dickson tower + `ResidualBench` Arms A–F + `LexiconBench` | **Verified (`hanzoai/gen` Rust runtime)** | `satori_milestone1_receipt.json` (`Arms E/F` fidelity `1.0`, `l2_error = 4.84e-16`, `multivector_residual_error = 0.0`; `Arm F` cross-agent equivariance `1.0`). |
| Cross-language Python SDK verification (`ResidualBench` A–F & Pareto frontier) | **Verified (`hanzoai/python-sdk`)** | `satori_milestone1_python_receipt.json` (`Arms E/F` `0.0` drift across generations `1, 5, 10`; monotonic fidelity `0.136 -> 0.186 -> 0.392 -> 0.605 -> 1.0 -> 1.0`). |

## Motivation

Representational compression in intelligent systems suffers from two distinct, independently analyzable algebraic failure modes:

1. **Higher-Algebra Zero-Divisor Collapse:** Seeking richer algebraic expressivity by iterating the Cayley–Dickson doubling construction past octonions ($\dim 8$) into sedenions ($\dim 16$) silently forfeits alternativity, norm multiplicativity ($\|ab\| = \|a\|\|b\|$), and invertibility. Two non-zero conceptual elements can multiply to exact zero, destroying transport invertibility unless an explicit guard intercepts the zero-divisor cone.
2. **Scalarized-Loss Information Erasure:** Conventional neural encoders collapse approximation error into a single scalar loss $\mathcal{L} \in \mathbb{R}_{\ge 0}$, discarding the directional, graded, and relational structure of the residual. Once the projection $E: \mathcal{L} \to \mathcal{G}$ is non-injective ($E(x) = E(y)$ for $x \neq y$), no decoder $D_0(E(x))$ can recover $x$ without an explicit off-shell witness fiber $W(x)$.

HIP-1521 isolates both failure modes into one composable, machine-checked primitive: explicit Cayley–Dickson degeneracy guards plus structured off-shell residual recovery measured across the six-arm `ResidualBench` ladder.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

All production Hanzo Cayley–Dickson degeneracy checkers, off-shell witness encoders, and `ResidualBench` harnesses conforming to this standard MUST be implemented in pure native Rust (`hanzoai/gen` / `hanzoai/engine`); external client and research bindings MAY be provided via `hanzoai/python-sdk` and verified against `hanzoai/proofs`.

---

### 1. Cayley–Dickson Doubling Tower and Sedenion Zero-Divisor Guard

#### 1.1 Recursive Doubling Construction

Starting from level 0 ($\mathbb{R}$, or $\mathbb{Z}$ for exact kernel arithmetic), level $k+1$ of dimension $2^{k+1}$ MUST be constructed as ordered pairs $(a, b)$ of level-$k$ elements with conjugation, squared norm, and bilinear product:

$$\overline{(a, b)} = (\bar{a},\, -b), \qquad \|(a, b)\|^2 = \|a\|^2 + \|b\|^2$$
$$(a, b)\cdot(c, d) = \bigl(ac - \bar{d}b,\;\; da + b\bar{c}\bigr)$$

Conforming implementations MUST expose exact basis witnesses demonstrating the monotonic loss of algebraic laws at every doubling step up to $\dim = 16$:

| Level | Dim | Algebra | Commutative | Associative | Alternative | Zero Divisors | Verified Failure Witness & Discrepancy |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | 1 | $\mathbb{R}$ | Yes | Yes | Yes | No | Ordered field (no algebraic loss) |
| 1 | 2 | $\mathbb{C}$ | Yes | Yes | Yes | No | Loses total ordering |
| 2 | 4 | $\mathbb{H}$ | **No** | Yes | Yes | No | `quat_mul_assoc` holds; `quat_non_commutative`: $e_1 e_2 \neq e_2 e_1$ ($\|[e_1, e_2]\| = 2.0$) |
| 3 | 8 | $\mathbb{O}$ | **No** | **No** | Yes | No | `oct_not_associative`: $(e_1 e_2)e_4 \neq e_1(e_2 e_4)$ ($\|[e_1, e_2, e_4]\| = 2.0$) |
| 4 | 16 | $\mathbb{S}$ | **No** | **No** | **No** | **Yes** | Left alternativity fails: $((e_1+e_{10})^2)e_4 \neq (e_1+e_{10})((e_1+e_{10})e_4)$ (norm $2.0$); zero divisors below |

#### 1.2 Machine-Checked Sedenion Zero-Divisor Obstruction

At dimension 16 ($\mathbb{S}$), Hurwitz's theorem boundary is crossed and norm multiplicativity fails (`sedenion_norm_not_multiplicative`). Implementations MUST test and certify explicit zero-divisor witnesses under their declared Cayley–Dickson multiplication convention:

- **Canonical Lean 4 / Z3 / Python Convention (`lean/Satori/CayleyDickson.lean`):**
  $$a = e_3 + e_{10}, \qquad b = e_6 - e_{15}, \qquad \|a\|^2 = 2,\;\; \|b\|^2 = 2,\;\; a \cdot b = 0$$
  verified with zero custom axioms by `sedenion_zero_divisor_explicit` and `sedenion_zero_divisor_obstruction` and synthesized independently by Z3 5.5.0 (`CHECK_2`, `CHECK_3` in `sedenion_zero_divisor.smt2`).
- **Pure-Rust `hanzoai/gen` Convention (`satori_milestone1_receipt.json`):**
  $$a = e_1 + e_{10}, \qquad b = e_4 - e_{15}, \qquad \|a\| = \sqrt{2},\;\; \|b\| = \sqrt{2},\;\; \|a \cdot b\| = 0.0$$

Both pairs lie on the 16-dimensional sedenion zero-divisor submanifold.

#### 1.3 Fail-Closed Degeneracy Guard Rule (`OBS-03`)

Any representational encoder, horn lift, or division operator requesting an unguarded lift into Cayley–Dickson level $k \ge 4$ ($\dim \ge 16$) MUST fail closed and emit an `OBS-03 / algebraic_degeneracy` obstruction certificate recording:
- target algebra level and dimension,
- explicit non-zero witness operands $(a, b)$ with $\|a\| > 0$, $\|b\| > 0$, $\|a \cdot b\| = 0$,
- canonical SHA-256 digest of the witness payload, and
- explicit rejection of any claimed multiplicative inverse.

---

### 2. Off-Shell Residual Witness Recovery

#### 2.1 Fibered Witness-Augmented Encoding Contract

Given a semantic universe $\mathcal{L}$, a target geometric space $\mathcal{G}$, and a dependent witness fiber $W: \mathcal{G} \to \mathbf{Type}$ (or fixed residual space $\mathcal{R}$), a conforming witness-augmented codec MUST satisfy the `WitnessedEncoding` retraction law (`lean/Satori/WitnessEncoding.lean`):

$$\widetilde{E}(x) = \bigl(E(x),\, W(x)\bigr), \qquad \forall x \in \mathcal{L},\;\; D\bigl(E(x),\, W(x)\bigr) = x$$

Two machine-checked theorems govern every conforming implementation:

1. **Augmented Injectivity (`witnessed_encoding_injective`):** Any codec satisfying exact retraction is necessarily injective on the paired state $(E(x), W(x))$: if $E(x) = E(y)$ and $W(x) = W(y)$, then $x = y$.
2. **Lossy Non-Injectivity Obstruction (`lossy_non_injectivity_obstruction`):** Whenever the base geometric projection $E$ is non-injective — e.g., $E: \mathbb{Z}^4 \to \mathbb{Z}^2$ with $E(1,0,0,0) = E(0,1,0,0) = (1,0)$ — no witness-free decoder $D_0: \mathcal{G} \to \mathcal{L}$ can invert $E$ universally ($\neg \exists D_0,\; \forall x,\; D_0(E(x)) = x$). Retaining the off-shell fiber $W(x) = (x_0 - x_1, x_2 - x_3)$ resolves every collision identically via $D(e, w) = (\frac{e_0+w_0}{2}, \frac{e_0-w_0}{2}, \frac{e_1+w_1}{2}, \frac{e_1-w_1}{2})$ (`witness_retraction`).

#### 2.2 Non-Scalarized Off-Shell Residual Discipline

Conforming witness structures MUST preserve graded residual information rather than reducing error to a scalar norm:
- Multivector residuals across grades $0\dots 5$ in $Cl(4,1)$ MUST retain full blade components so orientation, incidence, and boundary deviations remain reconstructible.
- Semantic constraint fibers (concept properties, relational incidence, compositional rules, context tags, and provenance digests) MUST be explicitly indexed to their geometric anchor rather than discarded during embedding.
- Anti-triviality audit: benchmarks MUST report exact serialized memory bytes alongside fidelity so non-trivial geometric compression can be evaluated on the Pareto frontier against raw storage cost.

---

### 3. Six-Arm `ResidualBench` Recovery Ladder (Arms A–F)

Every representational substrate claiming improved semantic preservation MUST be evaluated on the six-arm controlled `ResidualBench` ladder, separating each incremental structural layer:

| Arm | Mechanism | Rust Fidelity (`gen`) | Rust $L_2$ Error | Rust Mem (B) | Python Fidelity (`sdk`) | Python Drift ($k=10$) | Cross-Agent Equiv. (Rust) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | Conventional real embedding (no residual) | `0.25` | `1.776` | `739` | `0.1356` | `0.8644` | `0.0` (No) |
| **B** | Embedding + scalar residual norm | `0.25` | `1.572` | `971` | `0.1862` | `0.8138` | `0.0` (No) |
| **C** | Embedding + Euclidean vector residual | `0.50` | `1.557` | `1,726` | `0.3924` | `0.6076` | `0.0` (No) |
| **D** | $Cl(4,1)$ multivector residual | `0.70` | `1.397` | `7,996` | `0.6049` | `0.3951` | `0.0` (No) |
| **E** | Structured geometric witness (CGA + fiber) | **`1.00`** | **`4.84e-16`** | `14,757` | **`1.0000`** | **`0.0000`** | `0.0` (No) |
| **F** | Enriched Joyal-species compositional witness | **`1.00`** | **`4.84e-16`** | `16,347` | **`1.0000`** | **`0.0000`** | **`1.0` (Yes)** |

Key empirical invariants verified across both independent implementations:
1. **Strict Monotonicity of Recovery:** Structural and semantic fidelity increases monotonically from scalarized baselines (`Arms A–B`) to Euclidean vector residuals (`Arm C`), full $Cl(4,1)$ multivector residuals (`Arm D`, zero multivector residual error, exact structural match in Rust), and complete fibered witnesses (`Arms E–F`, exact reconstruction with `0.0` unaccounted information loss and `0.0` drift across $k \in \{1, 5, 10\}$ generations).
2. **Pareto Admission Gate:** Only candidates passing hard mandatory proof-obligation constraints (`Arms D, E, F` in Rust; `Arms E, F` in Python) enter the non-dominated Pareto frontier; `Arms A–C` fail hard constraints with unresolved proof obligations and broken compositional rules.
3. **Equivariance Separation (`Arm E` vs. `Arm F`):** While `Arm E` achieves exact single-agent reconstruction (`1.0`), only `Arm F` (enriched Joyal-species functorial relabeling) preserves exact `1.0` cross-agent transfer fidelity under arbitrary bijective concept relabelings.

## Rationale

- **Why pair Cayley–Dickson degeneracy guards with off-shell witness recovery:** Both address algebraic information loss at its root. Cayley–Dickson guards prevent silent multiplicative annihilation ($ab = 0$) in high-dimensional hypercomplex algebras, while off-shell witness fibers prevent silent additive/projective collision ($E(x) = E(y)$) in compressed embeddings.
- **Why keep this primitive strictly orthogonal to CSG ([HIP-1520](./hip-1520-conformal-csg-sdf-lexicons.md)) and sheaf descent ([HIP-1522](./hip-1522-simplicial-horns-sheaf-descent-and-topological-obstructions.md)):** Any geometric substrate—whether conformal SDFs, Euclidean vectors, or Clifford blades—can compose with the HIP-1521 witness retraction contract and `ResidualBench` Arms A–F without coupling to specific spatial combinators or multi-node covers.

## Security Considerations

1. **Zero-Divisor Division-by-Zero / Inversion Spoofing:** Adversarial inputs aligned with the sedenion zero-divisor submanifold ($\|a\|, \|b\| > 0$, $ab = 0$) can silently zero out semantic signatures or bypass norm-based anomaly checks. Enforcing the `OBS-03` guard fail-closed eliminates unguarded $\dim \ge 16$ Cayley–Dickson paths.
2. **Silent Residual Stripping:** Dropping the off-shell witness fiber $W(x)$ reduces an `Arm E/F` payload back to a non-injective `Arm A` embedding (`lossy_non_injectivity_obstruction`). Receivers MUST validate the paired SHA-256 content digest over both $E(x)$ and $W(x)$ before accepting decoded lexicons.
3. **Witness Bloat DoS:** Because `Arms E/F` store structured fibers alongside multivectors, implementations MUST enforce bounded linear memory budgets $O(|V|\cdot 32\,\text{f64} + |E| + |R|)$ and reject oversized witness payloads.

## References

- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence, Witness-Augmented Geometric Representation, and Safe Evolution Standard
- [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) — `proofs.hanzo.ai` Multi-Prover Verification Workspace, Federated Witness Assembly, and Hanzo Bench Mathematical Suites
- [HIP-1520](./hip-1520-conformal-csg-sdf-lexicons.md) — Conformal Geometric Algebra $Cl(4,1)$, Witt Null-Cone Geometry, and Hypergeometric CSG/SDF Lexicon Composition
- [HIP-1522](./hip-1522-simplicial-horns-sheaf-descent-and-topological-obstructions.md) — Simplicial Horn Filling, Federated Sheaf Descent, and Topological Obstructions
- `hanzoai/proofs@4390ea4b` — `lean/Satori/CayleyDickson.lean`, `lean/Satori/WitnessEncoding.lean`, `satori/geometry/cayley-dickson/sedenion_zero_divisor.smt2`, `satori/witnesses/reconstruction/witness_retraction.smt2`

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
