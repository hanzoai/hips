---
hip: 1520
title: "Conformal Geometric Algebra Cl(4,1), Witt Null-Cone Geometry, and Hypergeometric CSG/SDF Lexicon Composition"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-31
requires: HIP-0311, HIP-1518, HIP-1519
---

# HIP-1520: Conformal Geometric Algebra Cl(4,1), Witt Null-Cone Geometry, and Hypergeometric CSG/SDF Lexicon Composition

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1520` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Companion Standards:** [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) (Satori Collective Recursive Intelligence) · [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) (`proofs.hanzo.ai` Verification Workspace) · [HIP-1521](./hip-1521-cayley-dickson-degeneracies-and-off-shell-witnesses.md) (Cayley–Dickson Degeneracies & Off-Shell Witnesses) · [HIP-1522](./hip-1522-simplicial-horns-sheaf-descent-and-topological-obstructions.md) (Simplicial Horns, Sheaf Descent & Topological Obstructions)

## Abstract

This specification defines a single, orthogonal representational primitive for the Zen 8 / Satori architecture: **Conformal Geometric Algebra ($Cl(4,1)$) Signed Distance Field (SDF) Lexicons** grounded in **Witt split-signature null-cone geometry** and composed via a **Hypergeometric Constructive Solid Geometry (CSG) Lattice**.

Rather than embedding semantic concepts as isolated Euclidean points lacking exact set-theoretic boundaries, HIP-1520 standardizes:

1. **Witt Split-Signature Null-Cone Basis (§1):** Canonical hyperbolic generators $e_0 = \frac{1}{2}(e_- - e_+)$ and $e_\infty = e_- + e_+$ inside the 32-dimensional associative Clifford algebra $Cl(4,1)$, obeying $e_0^2 = e_\infty^2 = 0$, $e_0 \cdot e_\infty = -1$, hyperbolic bivector $E^2 = (e_\infty \wedge e_0)^2 = +1$, and orthogonal Witt idempotents $P_\pm = \frac{1}{2}(1 \pm E)$.
2. **Conformal Point, Sphere, and Hyperplane SDF Primitives (§2):** Exact null-cone point lifts $P(x) = x + \frac{1}{2}\|x\|^2 e_\infty + e_0$, dual conformal spheres $S(c, r) = P(c) - \frac{1}{2}r^2 e_\infty$, hyperplanes $\Pi(\hat{n}, d) = \hat{n} + d e_\infty$, inner-product signed distance evaluation, and grade-preserving versor sandwich transport $V S \widetilde{V}$.
3. **Hypergeometric CSG Lexicon Composition Lattice (§3):** Exact Boolean/metric SDF combinators (`union = min`, `intersect = max`, `complement = -`, `difference = max(a, -b)`) obeying distributive lattice, involution, De Morgan, and 1-Lipschitz preservation laws, paired with bounded smooth-minimum hypergeometric blending (`smin_lse`, `smin_poly`) whose Eikonal deviation is explicitly tracked rather than discarded.

### Epistemic Discipline and Verification Grounding (HIP-0311)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md), this specification strictly separates verified formal and empirical artifacts from staged Draft targets:

| Component | Status | Verified Artifact / Target Reference |
| :--- | :--- | :--- |
| Witt split-signature null cone & polarization theorems | **Lean 4.14.0 & Z3 5.5.0 verified** | `hanzoai/proofs@4390ea4b`: `lean/Satori/CategoryTopology.lean` (`witt_isotropic_null_vector_exists`, `split_polarization_identity`, `witt_null_cone_characterization`) and `satori/horns/obstructions/hopf_twisted_cocycle_and_pushout.smt2` (`CHECK_6`). |
| Campaign 06 $Cl(4,1)$ Witt null-cone numerical invariants | **Verified (Rust & Python harnesses)** | `e0_sq_norm = 0.0`, `e_inf_sq_norm = 0.0`, `e0_dot_e_inf = -1.0`, `witt_index = 1`, `anisotropic_orthogonality_error = 0.0`, `hyperbolic_bivector_sq_error = 0.0`, `idempotent_zero_divisor_error = 0.0`, `max_null_cone_point_error = 0.0` across 5 probe points. |
| $Cl(4,1)$ 32-blade conformal point & versor arithmetic | **Shipped partial (Rust & Python)** | `hanzoai/gen` pure-Rust Satori runtime (`cga_cl41_point_null = true`, `cga_cl41_roundtrip_error = 0.0`) and `hanzoai/python-sdk` research bindings. |
| Hypergeometric CSG SDF lattice & De Morgan formalization | **Proposed formalization target (Draft)** | Planned companion Lean 4 module `lean/Satori/HypergeometricCSG.lean` in `hanzoai/proofs`; algebraic laws and bounds normatively specified in §3 below. |

## Motivation

Standard vector embeddings map concepts to isolated coordinates in $\mathbb{R}^d$ where proximity is evaluated solely by cosine similarity or Euclidean $L_2$ distance. That representation lacks exact geometric primitives for three operations fundamental to structured semantic lexicons:

1. **Exact Conceptual Boundaries and Negation:** A point vector cannot express whether a query lies strictly inside, on the boundary of, or outside a conceptual region, nor can it invert a concept ("everything not in $B$") without collapsing into antipodal heuristics.
2. **Closed Compositional Algebra:** Combining conceptual constraints ($A \cup B$, $A \cap B$, $A \setminus B$, or smooth interpolation between $A$ and $B$) requires an associative geometric algebra and a closed functional lattice obeying De Morgan dualities.
3. **Metric-Faithful Conformal Transport:** Rigid translations, rotations, uniform scalings, and sphere inversions should act uniformly as linear algebraic products rather than ad hoc non-linear coordinate warps.

Conformal Geometric Algebra $Cl(4,1)$ solves all three requirements inside a finite, associative 32-blade Clifford algebra whose null cone is governed by Witt split-signature geometry and whose dual spheres induce exact Signed Distance Fields composable under a CSG lattice.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

All production Hanzo $Cl(4,1)$ encoders, Witt invariant checkers, and CSG/SDF evaluators conforming to this standard MUST be implemented in pure native Rust (`hanzoai/gen` / `hanzoai/engine`); external client bindings MAY be provided in `hanzoai/python-sdk` and cross-verified against `hanzoai/proofs`.

---

### 1. Witt Split-Signature Null-Cone Geometry in $Cl(4,1)$

#### 1.1 Algebraic Generators and Metric Signature

Conforming implementations MUST construct the 32-dimensional associative Clifford algebra $Cl(4,1)$ over $\mathbb{R}$ from five mutually orthogonal basis vectors $\{e_1, e_2, e_3, e_+, e_-\}$ satisfying:

$$e_1^2 = e_2^2 = e_3^2 = +1, \qquad e_+^2 = +1, \qquad e_-^2 = -1, \qquad e_a \cdot e_b = 0 \;\; (a \neq b)$$

The Euclidean subspace $\mathbb{R}^{3,0} = \mathrm{span}(e_1, e_2, e_3)$ carries anisotropic spatial coordinates, while the Minkowski plane $\mathbb{R}^{1,1} = \mathrm{span}(e_+, e_-)$ supplies Witt index $\nu = 1$.

#### 1.2 Canonical Witt Null Basis and Machine-Checked Invariants

Implementations MUST define the origin null vector $e_0$ and point-at-infinity null vector $e_\infty$ as:

$$e_0 = \frac{1}{2}(e_- - e_+), \qquad e_\infty = e_- + e_+$$

Every conforming $Cl(4,1)$ substrate MUST enforce five mandatory invariants (grounded in `hanzoai/proofs@4390ea4b`, `lean/Satori/CategoryTopology.lean`):

1. **Null-Cone Isotropy:** $e_0^2 = 0$ and $e_\infty^2 = 0$. In the integer split-signature model $\mathbb{Z}^{1,1}$ with $Q(u, v) = u^2 - v^2$, a vector is isotropic if and only if it lies on one of the two Witt null rays $u = v$ or $u = -v$ (`witt_null_cone_characterization`).
2. **Non-Degenerate Hyperbolic Pairing:** $e_0 \cdot e_\infty = \frac{1}{2}(e_0 e_\infty + e_\infty e_0) = -1$, corresponding to the split-signature bilinear pairing $B((1,1), (1,-1)) = 2 \neq 0$ (`witt_isotropic_null_vector_exists`) and polarization identity $Q(x + y) - Q(x) - Q(y) = 2 B(x, y)$ (`split_polarization_identity`).
3. **Hyperbolic Plane Bivector:** $E = e_\infty \wedge e_0$ MUST satisfy $E^2 = +1$.
4. **Orthogonal Witt Idempotents:** $P_+ = \frac{1}{2}(1 + E)$ and $P_- = \frac{1}{2}(1 - E)$ MUST satisfy $P_+^2 = P_+$, $P_-^2 = P_-$, $P_+ P_- = P_- P_+ = 0$, and $P_+ + P_- = 1$.
5. **Anisotropic Orthogonality:** For every $i \in \{1, 2, 3\}$, $e_i \cdot e_0 = 0$ and $e_i \cdot e_\infty = 0$.

#### 1.3 Mandatory Nine-Property Substrate Audit (HIP-1518 §1.2)

| Property | $Cl(4,1)$ Specification |
| :--- | :--- |
| **Admissible objects & morphisms** | 32-component graded multivectors $M = \sum_{k=0}^{5} \langle M \rangle_k$; conformal versors $V$ acting by $M \mapsto V M \widetilde{V}$. |
| **Composition & identity** | Strictly associative, unital geometric product with multiplicative identity $1$. |
| **Invertibility conditions** | Versors $V$ with $V \widetilde{V} \neq 0$ are strictly invertible via $V^{-1} = \widetilde{V} / (V \widetilde{V})$; null vectors ($x^2 = 0$) and Witt idempotents ($P_\pm$) are non-invertible. |
| **Associativity status** | Globally associative across all 32 blades (`(AB)C = A(BC)`). |
| **Zero divisors & degeneracies** | Controlled split-signature null cone ($P(x)^2 = 0$) and Witt idempotents ($P_+ P_- = 0$); explicitly guarded, never confused with division-algebra units. |
| **Metric & topology** | Indefinite quadratic form of signature $(4, 1)$ with Witt index $1$; induces exact Euclidean metric on normalized null-cone points. |
| **Representation capacity** | $\binom{5}{0}+\binom{5}{1}+\binom{5}{2}+\binom{5}{3}+\binom{5}{4}+\binom{5}{5} = 1+5+10+10+5+1 = 32$ real degrees of freedom. |
| **Computational complexity** | Dense geometric product: $O(32^2) = 1024$ scalar multiplications; grade-1 inner product: $O(5)$ ops; versor sandwich: $O(2 \cdot 32^2)$ worst-case, $O(32)$ sparse. |
| **Numerical stability** | IEEE-754 `f64` null-cone residual $|P(x)^2| \le 10^{-12}$; versors re-normalized whenever $|V \widetilde{V} - 1| > 10^{-12}$. |

---

### 2. Conformal Point, Sphere, and Hyperplane SDF Primitives

#### 2.1 Null-Cone Point Embedding and Inverse Projection

A Euclidean coordinate $x \in \mathbb{R}^3$ MUST map to its canonical conformal point $P(x) \in \langle Cl(4,1) \rangle_1$ via:

$$P(x) = x + \frac{1}{2}\|x\|^2 e_\infty + e_0$$

satisfying $P(x)^2 = 0$ and $P(x) \cdot e_\infty = -1$. Given any non-zero null vector $X \in \langle Cl(4,1) \rangle_1$ with $X \cdot e_\infty \neq 0$, canonical inverse projection MUST recover $x \in \mathbb{R}^3$ by normalizing $\widehat{X} = -X / (X \cdot e_\infty)$ and reading the Euclidean grade-1 coefficients $(\widehat{X} \cdot e_1, \widehat{X} \cdot e_2, \widehat{X} \cdot e_3)$.

For any two conformal points $P(x), P(y)$, their inner product encodes exact squared Euclidean distance:

$$P(x) \cdot P(y) = -\frac{1}{2}\|x - y\|^2$$

#### 2.2 Dual Conformal Spheres and Hyperplanes

Primitive conceptual regions in a lexicon MUST be represented as grade-1 dual conformal blades:

1. **Conformal Sphere $S(c, r)$** with center $c \in \mathbb{R}^3$ and signed radius $r \in \mathbb{R}$:
   $$S(c, r) = P(c) - \frac{1}{2}r^2 e_\infty = c + \frac{1}{2}\bigl(\|c\|^2 - r^2\bigr) e_\infty + e_0, \qquad S(c, r)^2 = r^2$$
2. **Conformal Hyperplane $\Pi(\hat{n}, d)$** with unit normal $\hat{n} \in S^2$ ($\|\hat{n}\| = 1$) and signed offset $d \in \mathbb{R}$:
   $$\Pi(\hat{n}, d) = \hat{n} + d\, e_\infty, \qquad \Pi(\hat{n}, d)^2 = 1$$

#### 2.3 Signed Distance Field Evaluation and Conformal Versor Action

Evaluating the algebraic inner product between a query point $P(x)$ and a dual sphere $S(c, r)$ yields:

$$-2\,\bigl(P(x) \cdot S(c, r)\bigr) = \|x - c\|^2 - r^2$$

Conforming SDF evaluators MUST compute exact normalized signed distances as:

$$\phi_{S(c,r)}(x) = \sqrt{\max\!\bigl(0,\; -2\, P(x) \cdot P(c)\bigr)} - r = \|x - c\| - r$$
$$\phi_{\Pi(\hat{n}, d)}(x) = P(x) \cdot \Pi(\hat{n}, d) = x \cdot \hat{n} - d$$

Sign convention (mandatory across all conforming encoders):
- $\phi(x) < 0$: strict interior (concept membership);
- $\phi(x) = 0$: exact boundary ($\partial \Omega$);
- $\phi(x) > 0$: strict exterior.

Conformal motions MUST act via grade-preserving versor sandwich products $S' = V S \widetilde{V}$:
- **Translation by $t \in \mathbb{R}^3$:** $T_t = 1 - \frac{1}{2} t e_\infty$ ($T_t \widetilde{T}_t = 1$).
- **Rotation in bivector plane $B$ ($B^2 = -1$) by angle $\theta$:** $R_{B,\theta} = \cos(\theta/2) - B \sin(\theta/2)$ ($R \widetilde{R} = 1$).
- **Uniform dilation by scale $\lambda > 0$:** $D_\lambda = \cosh(\frac{1}{2}\ln\lambda) + E \sinh(\frac{1}{2}\ln\lambda)$ ($D_\lambda \widetilde{D}_\lambda = 1$).
- **Sphere inversion in $S_0$ ($S_0^2 = r_0^2 > 0$):** $S' = -S_0 S S_0 / r_0^2$.

---

### 3. Hypergeometric CSG Lexicon Composition Lattice

#### 3.1 Exact CSG Lattice Operators and Algebraic Laws

Composite lexicon concepts MUST be formed over primitive SDFs via the **CSG Composition Lattice** $(\mathcal{F}_{\mathrm{SDF}}, \cup, \cap, \neg, \setminus, \bot, \top)$:

| Operator | Symbol | Pointwise SDF Definition | Lattice Role |
| :--- | :---: | :--- | :--- |
| **Union** | $\phi_A \cup \phi_B$ | $\min\bigl(\phi_A(x),\, \phi_B(x)\bigr)$ | Lattice join (interior union) |
| **Intersection** | $\phi_A \cap \phi_B$ | $\max\bigl(\phi_A(x),\, \phi_B(x)\bigr)$ | Lattice meet (interior intersection) |
| **Complement** | $\neg \phi_A$ | $-\phi_A(x)$ | Order-reversing involution |
| **Difference** | $\phi_A \setminus \phi_B$ | $\max\bigl(\phi_A(x),\, -\phi_B(x)\bigr)$ | Relative complement $\phi_A \cap (\neg \phi_B)$ |
| **Empty ($\bot$)** | $\bot$ | $+\infty$ (bounded sentinel $+M$) | Identity for $\cup$, absorbing for $\cap$ |
| **Universal ($\top$)** | $\top$ | $-\infty$ (bounded sentinel $-M$) | Identity for $\cap$, absorbing for $\cup$ |

Every conforming CSG evaluator (and target Lean 4 formalization `lean/Satori/HypergeometricCSG.lean`) MUST satisfy five exact laws for all $\phi_A, \phi_B, \phi_C \in \mathcal{F}_{\mathrm{SDF}}$:

1. **Distributive Lattice Laws:** Commutativity, associativity, idempotence, absorption, and mutual distributivity of $(\min, \max)$.
2. **Double Negation Involution:** $\neg(\neg \phi_A) = \phi_A$.
3. **De Morgan Dualities:**
   $$\neg(\phi_A \cup \phi_B) = (\neg \phi_A) \cap (\neg \phi_B), \qquad \neg(\phi_A \cap \phi_B) = (\neg \phi_A) \cup (\neg \phi_B)$$
4. **Difference Duality:** $\phi_A \setminus \phi_B = \phi_A \cap (\neg \phi_B) = \neg\bigl((\neg \phi_A) \cup \phi_B\bigr)$.
5. **1-Lipschitz Closure:** If $\phi_A, \phi_B$ satisfy $|\phi(x) - \phi(y)| \le \|x - y\|$ for all $x, y \in \mathbb{R}^3$, then $\phi_A \cup \phi_B$, $\phi_A \cap \phi_B$, $\neg \phi_A$, and $\phi_A \setminus \phi_B$ are all 1-Lipschitz.

#### 3.2 Smooth-Minimum Hypergeometric Blending and Error Bounds

When differentiable conceptual transitions are required, conforming evaluators MAY apply either of two bounded smooth-minimum operators:

1. **Log-Sum-Exp Smooth-Min ($\mathrm{smin}^{\mathrm{LSE}}_k$, $k > 0$):**
   $$\mathrm{smin}^{\mathrm{LSE}}_k(a, b) = -\frac{1}{k}\ln\!\bigl(e^{-ka} + e^{-kb}\bigr) = \min(a, b) - \frac{1}{k}\ln\!\bigl(1 + e^{-k|a - b|}\bigr)$$
   which is $C^\infty$, commutative, associative, obeys De Morgan duality $\mathrm{smax}^{\mathrm{LSE}}_k(a, b) = -\mathrm{smin}^{\mathrm{LSE}}_k(-a, -b)$, and satisfies the strict uniform error bound:
   $$0 < \min(a, b) - \mathrm{smin}^{\mathrm{LSE}}_k(a, b) \le \frac{\ln 2}{k}$$

2. **Polynomial Quadratic Smooth-Min ($\mathrm{smin}^{\mathrm{poly}}_r$, blend radius $r > 0$):**
   $$h = \frac{\max(r - |a - b|,\, 0)}{r}, \qquad \mathrm{smin}^{\mathrm{poly}}_r(a, b) = \min(a, b) - \frac{1}{4} r\, h^2$$
   which is $C^1$-smooth, exact outside the collar $|a - b| \ge r$, and satisfies $0 \le \min(a, b) - \mathrm{smin}^{\mathrm{poly}}_r(a, b) \le \frac{r}{4}$.

**Eikonal Residual Accounting Rule:** Because smooth blending breaks idempotence ($\mathrm{smin}_k(a, a) < a$) and perturbs the Eikonal condition $|\nabla \phi| = 1$ inside the blend zone, every smooth-min node MUST record its operator kind, parameter ($k$ or $r$), and analytical discrepancy bound ($\frac{\ln 2}{k}$ or $\frac{r}{4}$) in its CSG metadata so downstream witness layers ([HIP-1521](./hip-1521-cayley-dickson-degeneracies-and-off-shell-witnesses.md)) never lose exact boundary geometry.

#### 3.3 Canonical CSG Lexicon Expression Schema (`hanzo.satori.csg_lexicon.v1`)

```json
{
  "schema": "hanzo.satori.csg_lexicon.v1",
  "algebra": "Cl(4,1)",
  "witt_index": 1,
  "primitives": [
    {
      "id": "prim_sphere_0",
      "kind": "conformal_sphere",
      "center": [0.0, 0.0, 0.0],
      "radius": 1.0,
      "blades_32_sha256": "<64-hex>"
    }
  ],
  "expression": {
    "op": "difference | union | intersect | complement | smin_lse | smin_poly",
    "param": 16.0,
    "max_blend_error": 0.043321698785,
    "children": []
  },
  "witt_audit_passed": true
}
```

## Rationale

- **Why isolate $Cl(4,1)$ + Witt null cone + CSG/SDF as a standalone primitive:** Conformal geometry and CSG lattice semantics are completely orthogonal to higher Cayley–Dickson degeneracies ([HIP-1521](./hip-1521-cayley-dickson-degeneracies-and-off-shell-witnesses.md)), simplicial horn filling ([HIP-1522](./hip-1522-simplicial-horns-sheaf-descent-and-topological-obstructions.md)), and network evolution. Keeping HIP-1520 strictly self-contained lets any runtime adopt conformal SDF lexicons without importing unrelated consensus or multi-agent machinery.
- **Why explicit Witt null-cone auditing:** Split-signature algebras contain non-zero isotropic vectors ($e_0^2 = e_\infty^2 = 0$) and idempotent zero divisors ($P_+ P_- = 0$). Explicitly auditing Witt invariants guarantees that null-cone geometry is exploited constructively for exact Euclidean distances without triggering silent division-by-zero bugs.

## Security Considerations

1. **Metric Signature Flip Attacks:** Flipping the sign of $e_+^2$ or $e_-^2$ corrupts squared distances and breaks null-cone isotropy. Implementations MUST execute the five-point Witt null-cone self-test (§1.2) at startup and reject any serialized $Cl(4,1)$ state failing $|P(x)^2| \le 10^{-12}$.
2. **Smooth-Min Boundary Collapse:** Unbounded smoothing parameters ($k \to 0^+$ or $r \to \infty$) can inflate $\frac{\ln 2}{k}$ or $\frac{r}{4}$ until disjoint conceptual regions merge spuriously. Evaluators MUST enforce explicit finite bounds ($k \ge k_{\min} > 0$, $0 < r \le r_{\max}$).
3. **CSG Expression Tree DoS:** Deeply nested or cyclic CSG trees can exhaust stack or evaluation budgets. Conforming parsers MUST verify acyclicity and enforce strict limits (`max_depth <= 64`, `max_nodes <= 4096`).

## References

- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence, Witness-Augmented Geometric Representation, and Safe Evolution Standard
- [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) — `proofs.hanzo.ai` Multi-Prover Verification Workspace, Federated Witness Assembly, and Hanzo Bench Mathematical Suites
- [HIP-1521](./hip-1521-cayley-dickson-degeneracies-and-off-shell-witnesses.md) — Cayley–Dickson Degeneracies, Sedenion Zero-Divisor Obstructions, and Off-Shell Residual Witness Recovery
- [HIP-1522](./hip-1522-simplicial-horns-sheaf-descent-and-topological-obstructions.md) — Simplicial Horn Filling, Federated Sheaf Descent, and Topological Obstructions
- `hanzoai/proofs@4390ea4b` — `lean/Satori/CategoryTopology.lean` (Witt null-cone theorems) & `satori/horns/obstructions/hopf_twisted_cocycle_and_pushout.smt2`

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
