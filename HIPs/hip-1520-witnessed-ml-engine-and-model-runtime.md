---
hip: 1520
title: "Witnessed ML Engine and Five-Family Model Runtime Architecture (Zen 8, Kai, Jin, Sekai, Enso)"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-31
requires: HIP-0005, HIP-0311, HIP-0511, HIP-1332, HIP-1488, HIP-1489, HIP-1491, HIP-1492, HIP-1493, HIP-1495, HIP-1518, HIP-1519
---

# HIP-1520: Witnessed ML Engine and Five-Family Model Runtime Architecture (Zen 8, Kai, Jin, Sekai, Enso)

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1520` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Mathematical Primitives Consumed:** Zoo Labs Foundation (`https://zips.zoo.ngo`, `ZIP-0903..0909`)
> - **Runtime Anchors:** `hanzoai/engine@f83803427a` (`hanzo-zen8-witness`, M1) · `hanzoai/kai@6d80b091e2` (M2) · `hanzoai/enso@33a33499` · `hanzoai/papers@064e40a` ([*A Witness Is All You Need*](https://papers.hanzo.ai/a-witness-is-all-you-need/))
> - **Companion Hanzo Standards:** [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) (Satori RSI Harness & Cloud Plane) · [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) (`proofs.hanzo.ai` Multi-Prover CI & Kai Acceptance Boundary) · [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) (Hanzo Bench Verification Suites & Satori Ledger Receipts)

## Abstract

This specification defines Hanzo's **100% pure-Rust witnessed ML framework, inference/training engine architecture, and five-family model runtime** across **Zen 8**, **Kai**, **Jin**, **Sekai**, and **Enso** ([HIP-0511](./hip-0511-model-families.md)).

Strictly honoring the **Hanzo HIP vs. Zoo ZIP** architectural split ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §1), HIP-1520 does not duplicate mathematical derivations — it specifies the binary formats, memory-mapped storage contracts, runtime guards, zero-VRAM adapter registries, canonical 16-bit BF16-first training & quantization regimes, and cross-family execution pipelines that consume `ZIP-0903..0909` inside Hanzo's production Rust engine (`CUDA`, `Metal`, `ROCm`, `Vulkan`, `CPU`):

1. **Five-Family Primitive Consumption Matrix (§1):** Clean runtime mapping binding `ZIP-0903..0909` to Hanzo's five model families with zero duplicated math proofs and zero Python infrastructure scripts.
2. **Zen 8 Runtime (`hanzo-zen8-witness` in `hanzoai/engine@f83803427a`, §2):** `MappedWitnessedPleBank` (`PLEWIT01`, `0.0 GiB` GPU VRAM NVMe-`mmap`, FIPS 204 `ML-DSA-65`), real coupled `ExactFiberWitness` (`decode(E(x), w) == x`) strictly separated from `QuantizedBoundWitness`, typed `KnowledgeObject` `k = (φ, Γ, w, π, I, v, σ)` + monotonic provenance/retraction graph, `TypedTenGateCertificate`, `StrictK0Verifier`, atomic two-phase commit/rollback, `EpistemicBitDeltaRegistry` over frozen Shared Routed MoE (`L16..39`), millisecond `DegeneracyGate`, `HmemHornRetriever` & `HmemPushoutGuard`, bit-exact `zen7-ple2-v1 -> zen8-adaptive-v2` functor migration, and canonical 16-bit BF16-first training + `PTQ1_0` QAT distillation into `zenlm/*`.
3. **Kai Runtime (`hanzoai/kai@6d80b091e2`, §3):** Hardened obstruction-aware six-verdict decision verifier with FIPS 204 `ML-DSA-65` steward & prover-CI attestations, typed 10-gate `ProofKernelReceipt`, pinned `Lean4 4.14.0` / `Z3 5.5.0`, and `ZIP-0906` sheaf-descent gluing runtime beneath Nio's absorbing `DENY` lattice.
4. **Jin Runtime (`hanzo-jin-conformal`, §4):** Cross-modal $Cl(4,1)$ conformal latent alignment (`ZIP-0904`), non-scalarized off-shell modal residual witnesses (`ZIP-0905`), and modal 2-horn filling (`ZIP-0906`).
5. **Sekai Runtime (`hanzo-sekai-world`, §5):** Exact $Cl(4,1)$ conformal CSG/SDF world geometry (`ZIP-0904`), off-shell state witnesses (`ZIP-0905`), and multi-agent epistemic societies (`ZIP-0908`).
6. **Enso Runtime (`hanzoai/enso@33a33499`, §6):** `ZIP-0907` stratified symbolic handoff packets over canonical Unicode Mathematical Operators (`U+2200..=U+22FF`) and `ZIP-0909` categorical pushout branch merges with conflict obstruction certificates.

### Epistemic Discipline and Implementation Status (HIP-0311 / HIP-0511)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-0511](./hip-0511-model-families.md), this specification clearly distinguishes shipped Rust runtime modules from staged family integrations:

| Family / Crate | Repo Anchor | Status | Exact Scope |
| :--- | :--- | :--- | :--- |
| **Zen 8** (`hanzo-zen8-witness`) | `hanzoai/engine@f83803427a` | **M1 Complete (engineering substrate)** | Coupled `ExactFiberWitness` (`decode(E(x), w) == x`), separate `QuantizedBoundWitness`, typed `KnowledgeObject` `k = (φ, Γ, w, π, I, v, σ)` + monotonic provenance/retraction graph, `TypedTenGateCertificate`, `StrictK0Verifier`, atomic two-phase commit/rollback, `PLEWIT01` NVMe-`mmap` bank, `EpistemicBitDeltaRegistry`, `DegeneracyGate`, `HmemHornRetriever`, `HmemPushoutGuard`, and `zen7-ple2-v1 -> zen8-adaptive-v2` migration (`22/22` tests, `0` clippy warnings). **M3–M5 neural Zen 8 weights, longitudinal evolution, and collective scaling remain strictly OPEN** pending `12/12` `hanzo-gate` and [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md). |
| **Kai** (obstruction & sheaf verifier) | `hanzoai/kai@6d80b091e2` | **M2 Complete (hardened boundary)** | Six-verdict obstruction-aware verifier, sheaf-descent checks, pinned `Lean4 4.14.0` / `Z3 5.5.0`, FIPS 204 `ML-DSA-65` `HumanAuthorizationToken` + signed `ProverCiAttestation` + 10-gate `ProofKernelReceipt` (`29/29` tests, `0` clippy warnings); wired behind `POST /v1/decisions` ([HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) §5). M3–M5 live neural/collective gating remains strictly **OPEN**. |
| **Enso** (stratified handoffs & pushout merges) | `hanzoai/enso@33a33499` | **Partial / Landed** | `ZIP-0907` (`U+2200..=U+22FF`) stratified packet codec and `ZIP-0909` pushout branch reconciliation landed in `hanzoai/enso@33a33499`. |
| **Jin** (`hanzo-jin-conformal`) | `hanzoai/jin` / `hanzoai/engine` | **Draft / Staged** | Pure-Rust $Cl(4,1)$ cross-modal latent alignment, modal off-shell witnesses, and 2-horn filling runtime contract specified here. |
| **Sekai** (`hanzo-sekai-world`) | `hanzoai/sekai` / `hanzoai/engine` | **Draft / Staged** | Exact conformal CSG/SDF world engine, state witness rollback, and multi-agent epistemic society runtime contract specified here. |

## Motivation

Abstract mathematical primitives (`ZIP-0903..0909`) remain purely theoretical until compiled into zero-copy binary layouts, memory-safe Rust crates, millisecond quantization/degeneracy gates, and multi-backend hardware kernels:

1. **Zero-VRAM Adaptive Memory Scaling:** Auxiliary Per-Layer Embeddings (PLE) and structured off-shell witnesses can easily exceed GPU VRAM budgets. Memory-mapping cryptographically signed `PLEWIT01` banks directly from NVMe (`0.0 GiB` GPU VRAM) preserves adaptive capacity without displacing active MoE experts.
2. **Preventing Silent Quantization & TableFree Collapse:** Zero-shot ternary quantization (`PTQ1_0`) and un-distilled TableFree (`ple_layer_ids = []`) removal catastrophically collapse model coherence unless caught immediately by a deterministic `DegeneracyGate` and recovered via BF16-teacher QAT / KL distillation.
3. **Zero Base-Weight Mutation Under Hot-Swapped Lenses:** Serving Base, Coder, Cyber, Mini, and domain-specialized epistemic personas from one frozen Shared Routed MoE (`L16..39`) eliminates duplicate RAM while guaranteeing back-translation soundness (`ZIP-0908`).
4. **Uniform Pure-Rust Stack Across All Five Families:** Implementing Zen 8, Kai, Jin, Sekai, and Enso on one pure-Rust ML stack (`CUDA`, `Metal`, `ROCm`, `Vulkan`, `CPU`) with zero internal Python runtime scripts eliminates drift between training, quantization, verification, and serving.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

**Pure Native Rust Infrastructure Rule (Hard Rule):** All Hanzo AI training, alignment, QAT, LoRA/BitDelta merging (`hanzo-engine merge-lora`), quantization, gating (`hanzo-gate`), packaging (`hanzo-packager`), serving, and runtime execution MUST run on Hanzo's 100% pure native Rust stack across `CUDA`, `Metal`, `ROCm`, `Vulkan`, and `CPU`. Internal Hanzo ML engine and model repositories MUST contain zero Python training, QAT, evaluation, export, or serving scripts (external third-party `transformers` `trust_remote_code` `auto_map` adapters MAY be hosted on Hugging Face strictly for external users).

---

### 1. Five-Family Primitive Consumption Matrix

Every Hanzo model family ([HIP-0511](./hip-0511-model-families.md)) consumes a well-defined subset of `ZIP-0903..0909` primitives through dedicated Rust crates:

| Model Family | Role ([HIP-0511](./hip-0511-model-families.md)) | Rust Runtime Module / Repo | Consumed `ZIP` Primitives | Core Runtime Guarantee |
| :--- | :--- | :--- | :--- | :--- |
| **Zen 8** | Generates & adapts | `hanzo-zen8-witness` (`hanzoai/engine@f83803427a`) | `ZIP-0905`, `ZIP-0906`, `ZIP-0908`, `ZIP-0909` | Coupled `ExactFiberWitness` + `QuantizedBoundWitness`, typed `KnowledgeObject`, `StrictK0Verifier`, atomic two-phase commit/rollback, `0.0 GiB` VRAM signed `PLEWIT01` banks, 1-bit `BitDelta` over frozen `L16..39`, millisecond `DegeneracyGate`, bit-exact `zen7 -> zen8` migration |
| **Kai** | Decides & gates | `hanzoai/kai@6d80b091e2` | `ZIP-0906`, `ZIP-0903` | Hardened six-verdict obstruction-aware verifier (`ML-DSA-65` steward/CI attestations + 10-gate receipt + `Lean4 4.14.0`/`Z3 5.5.0` pins) & sheaf-descent gluing beneath Nio `DENY` |
| **Jin** | Predicts & perceives | `hanzo-jin-conformal` | `ZIP-0904`, `ZIP-0905`, `ZIP-0906` | Cross-modal $Cl(4,1)$ conformal latent alignment, off-shell modal residuals, modal 2-horn filling |
| **Sekai** | Models the world | `hanzo-sekai-world` | `ZIP-0904`, `ZIP-0905`, `ZIP-0908` | Exact conformal CSG/SDF world geometry, off-shell state rollback witnesses, multi-agent epistemic societies |
| **Enso** | Routes & coordinates | `hanzoai/enso@33a33499` | `ZIP-0907`, `ZIP-0909` | Stratified symbolic handoff packets (`U+2200..=U+22FF`) & categorical pushout branch merges |

---

### 2. Zen 8 Runtime (`hanzo-zen8-witness` in `hanzoai/engine@f83803427a`)

#### 2.1 `MappedWitnessedPleBank` (`PLEWIT01` Binary Format — `0.0 GiB` VRAM)

`MappedWitnessedPleBank` stores Per-Layer Embeddings (PLE) paired with structured off-shell witness payloads (`ZIP-0905`) in a read-only, page-aligned NVMe-`mmap` binary container consuming **`0.0 GiB` GPU VRAM**:

- **Magic & Header (`PLEWIT01`):** Fixed 8-byte ASCII magic `PLEWIT01`, format version (`u32`), `substrate_codec_id` (`zen7-ple2-v1 | zen8-adaptive-v2`), shard count, table directory offset, SHA-256 content root, and NIST FIPS 204 **`ML-DSA-65`** detached header signature (3,309 bytes) + signer `node_id`.
- **Fail-Closed Mount Verification:** `MappedWitnessedPleBank::open_verified(path, trust_roots)` MUST verify the `ML-DSA-65` signature and page-aligned Merkle root before exposing any `mmap` slice to inference threads; tampered or unsigned banks MUST fail closed with `Err(BankError::InvalidSignature)`.
- **Zero-VRAM Execution Contract:** PLE lookups and off-shell witness fetches execute from OS page cache / host RAM over zero-copy slices (`0.0 GiB` GPU VRAM allocation). Strict `weight_only` evaluation mode ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) MUST bypass `MappedWitnessedPleBank` completely (`PLE=OFF`).

#### 2.2 `EpistemicBitDeltaRegistry` Over Frozen Shared MoE (`L16..39`)

To support Base, Coder, Cyber, Mini, and domain-specific epistemic lenses without duplicating expert memory:

- **Shared Backbone Inheritance:** Shared Routed MoE Experts across layers **`L16..39`** (91% of core MoE parameters) remain frozen in memory (`0 GiB` duplicate expert RAM across concurrent SKUs), while per-SKU dense projections (`L24..35`, 57 modules) are fused into each SKU's canonical 16-bit BF16 master prior to quantization.
- **1-Bit `BitDelta` & `ZIP-0908` `EpistemicLens` Hot-Loading:** `EpistemicBitDeltaRegistry` loads signed 1-bit sign-scale `BitDelta` overlays and hot-loadable `EpistemicLens` pairs $(F, G)$ (`ZIP-0908`) per tenant or request context with **zero mutation of underlying base weights**.
- **Back-Translation Soundness Check:** Every registered `EpistemicLens` MUST declare its `back_translate` inverse map and pass validity-preserving back-translation checks (`ZIP-0908`) before activation in adaptive serving (`adaptive_zen8`).

#### 2.3 Millisecond `DegeneracyGate` (`hanzo-gate`)

`DegeneracyGate` provides a deterministic, sub-millisecond pre-flight and release verification gate inside `hanzo-gate` and `hanzo-engine`:

- **Cayley–Dickson & Off-Shell Degeneracy Diagnostics:** Implements the `ZIP-0905` `OBS-03` guard (detecting norm collapse, zero-divisor fiber hits, NaN/Inf multivector drift, and rank/entropy collapse across active expert activations).
- **Mandatory Collapse Catches (Fail-Closed):**
  1. **Zero-Shot `PTQ1_0` Quantization Collapse:** Immediately rejects any un-recovered `PTQ1_0` ternary checkpoint whose KL divergence or token-entropy profile against the canonical 16-bit BF16 teacher exceeds gate tolerances (preventing the proven `8/8 BF16 -> 1/7` collapse of zero-shot ternary weights).
  2. **Un-Distilled TableFree (`ple_layer_ids = []`) Collapse:** Immediately rejects any checkpoint that strips Layer-2 PLE (`ple_layer_ids = []`) without completing Stage-1 BF16 PLE-teacher -> BF16 TableFree KL distillation and clearing full `12/12` `hanzo-gate`.
- **Runtime Circuit Breaker:** When triggered during live `adaptive_zen8` inference or TTT fast-weight updates, `DegeneracyGate` aborts the active adapter delta, falls back deterministically to the last verified checkpoint state, and emits an `OBS-03` diagnostic event.

#### 2.4 `HmemHornRetriever` and `HmemPushoutGuard`

Integrates witnessed representations into Hanzo's continuous-learning memory substrate ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)):

- **`HmemHornRetriever`:** Executes `ZIP-0906` local-to-global horn-completion retrieval over `ML-DSA-65`-signed `.mem` / `WitnessedMemory` entries, preserving immutable `epistemic_class` tags (`verified_theorem`, `empirical_observation`, `unverified_conjecture`, `counterexample`, `model_assertion`) and enforcing [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) verbatim-span quote gating.
- **`HmemPushoutGuard`:** Mediates concurrent `.mem` bank merges and cross-session consolidations via `ZIP-0909` categorical knowledge pushouts; whenever two branches assert incompatible semantic constraints over a shared key, `HmemPushoutGuard` MUST fail closed and emit an explicit `OBS-05` conflict obstruction certificate rather than silently overwriting memory.

#### 2.5 Bit-Exact `zen7-ple2-v1 -> zen8-adaptive-v2` Functor Migration

Live upgrades of memory banks, PLE tables, and witness codecs across generations MUST implement `ZIP-0909` `CertifiedMigration` ($\tilde{\eta}: \text{zen7-ple2-v1} \to \text{zen8-adaptive-v2}$):

- **Naturality & Bit-Exactness Verification:** Migration tooling verifies $D_{\text{zen8}} \circ \tilde{\eta} \circ \tilde{E}_{\text{zen7}} = \mathrm{id}$ across golden semantic fixtures and anchors the resulting `PLEWIT01` bank digest in the Science Ledger.
- **Fail-Closed Uncertified Downgrade Prevention:** Any attempt to load a `zen8-adaptive-v2` bank into an uncertified `zen7-ple2-v1` decoder without a certified inverse functor MUST abort fail-closed (`Err(MigrationError::UncertifiedDowngrade)`), preventing silent truncation corruption (`ZIP-0909` §3).

#### 2.6 Canonical 16-Bit BF16-First Training & True-Ternary `PTQ1_0` Release Regime (`zenlm/*`)

All Zen 6, Zen 7, and Zen 8 training, QAT, quantization, and publication pipelines MUST enforce four hard rules:

1. **16-Bit BF16-First Primary Training:** All primary capability, alignment, neutrality, identity, privacy, MCP tool-use, and specialist training MUST run strictly on canonical 16-bit BF16 masters (`zenlm/*` lineage). Primary capability or alignment weights MUST NEVER be trained on 4-bit quantized checkpoints.
2. **Quantized Training = QAT / KL Distillation Recovery ONLY (Against BF16 Teacher):** Training through quantized or reduced-table weights is permitted solely for:
   - **(a) True-Ternary `PTQ1_0` QAT Recovery:** Short STE / KL-distillation QAT from the canonical 16-bit BF16 teacher into true-ternary `PTQ1_0` (`W_ij = d_g * t_ij`, `t_ij in {-1, 0, +1}`, GGML type `143`, `1.75 bpw`) to eliminate post-quantization logit drift; and
   - **(b) Stage-1 TableFree KL Distillation (`ple_layer_ids = []`):** BF16 PLE-teacher -> BF16 TableFree student KL distillation verified by `DegeneracyGate` and `12/12` `hanzo-gate`.
3. **Fresh Quantize-Down From Canonical BF16 — Clean Non-Conflicting Serving Formats:** Every serving artifact MUST be freshly quantized from its SKU's canonical 16-bit BF16 master (never tensor-patched onto stale seeds):
   - **Canonical BF16:** `zenlm/zen7-35b-a3b` (and Zen 8 successor masters);
   - **NVIDIA Blackwell:** `NVFP4` (`zenlm/zen7-35b-a3b-nvfp4`, Base / Coder / Cyber, `ple_layer_ids=[2]`);
   - **Apple Silicon:** `MLX 4-bit` freshly quantized from BF16 (`zenlm/zen7-35b-a3b-mlx-4bit`, Base / Coder / Cyber, `ple_layer_ids=[2]`);
   - **Cross-Platform GGUF:** `Q4_K_M` / `Q8_0` (`zenlm/zen7-35b-a3b-GGUF`);
   - **True-Ternary Mini (`PTQ1_0` GGUF ONLY):** `zenlm/zen7-mini-35b-a3b-GGUF` (`PTQ1_0`, GGML type `143`, `1.75 bpw`, `10.35 GB` core + host-RAM `PLE-Q4_0.gguf` `11.52 GB` at `0 GiB` GPU VRAM until Stage-1 TableFree KL clears `hanzo-gate`). Nano and Mini denote memory-efficiency tiers; True Ternary (`PTQ1_0` GGUF) is an independent technical designation, and 4-level 2-bit non-ternary formats are retired from the ternary ladder.
4. **Canonical `zenlm/*` Org & `12/12` `hanzo-gate` Gate:** All public Zen weights publish exclusively under `zenlm/*` only after passing independent `12/12` `hanzo-gate` (including full 803-prompt neutrality, identity, and privacy gates).

---

### 3. Kai Runtime (`hanzoai/kai@6d80b091e2`) — Obstruction-Aware Verifier & Sheaf-Descent Gluing

The pure-Rust Kai inference and decision runtime ([HIP-1332](./hip-1332-kai-the-decision-model.md), `hanzoai/kai@6d80b091e2`) implements two runtime extensions behind `POST /v1/decisions`:

1. **Obstruction-Aware 6-Verdict Decision Pipeline:** Ingests deterministic pre-verification envelopes (`hanzo.science.math_receipt.v1`, `hanzo.satori.*`, `ML-DSA-65` signatures, and `OBS-01..08` obstruction tags) and emits calibrated decisions constrained to the six epistemic verdicts of [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) §5 beneath Nio's absorbing `DENY` lattice ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)).
2. **Runtime Sheaf-Descent Gluing Check (`ZIP-0906`):** Before approving multi-chart evidence aggregation or cross-agent consensus decisions, Kai's deterministic gluing module validates pairwise overlap compatibility and triple-overlap cocycle coherence across submitted evidence shards, failing closed to `Contradicted` (`OBS-04`/`OBS-05`) or `Unverified` (`OBS-06`) when local evidence cannot coherently glue.

---

### 4. Jin Runtime (`hanzo-jin-conformal`) — Cross-Modal $Cl(4,1)$ Conformal Latent Alignment

The pure-Rust Jin multimodal runtime (`hanzo-jin-conformal`) aligns vision, audio, text, and action streams using three composed Zoo primitives:

1. **Cross-Modal $Cl(4,1)$ Conformal Latent Space (`ZIP-0904`):** Maps modality-specific encoder features onto the Witt split-signature null cone of $Cl(4,1)$, representing cross-modal alignments as grade-preserving conformal versors (translations, rotations, dilations, inversions) with exact algebraic distance invariants.
2. **Off-Shell Modal Residual Witnesses (`ZIP-0905`):** Preserves modality-specific projection discrepancies (e.g., high-frequency visual texture or acoustic prosody lost during cross-modal alignment) as structured multivector/subspace off-shell witnesses rather than discarding them into a scalar contrastive loss.
3. **Modal 2-Horn Filling (`ZIP-0906`):** Formulates missing-modality prediction (e.g., reconstructing aligned audio/action embeddings from observed vision + text faces of a 2-horn $\Lambda^2_k \to X$) as explicit constructive horn filling, emitting an `OBS-05` / `OBS-06` obstruction signal whenever observed modalities contradict one another rather than hallucinating a silent blend.

---

### 5. Sekai Runtime (`hanzo-sekai-world`) — Conformal CSG/SDF Geometry & Epistemic Societies

The pure-Rust Sekai world-simulation runtime (`hanzo-sekai-world`) executes deterministic interactive environments backed by three Zoo primitives:

1. **Exact Conformal CSG/SDF World Geometry (`ZIP-0904`):** Encodes world primitives as $Cl(4,1)$ dual spheres and hyperplanes composed via the exact Hypergeometric CSG lattice (`union`, `intersection`, `difference`, smooth-minimum blending), applying rigid/conformal physics transforms via grade-preserving versor sandwich products without mesh discretization drift.
2. **Off-Shell State Witnesses (`ZIP-0905`):** Captures sub-grid physical residuals, contact impulses, and state-transition deltas as structured off-shell witnesses enabling bit-exact state rollback, deterministic replay, and collision-anomaly auditing.
3. **Multi-Agent Epistemic Societies (`ZIP-0908`):** Composes multiple autonomous world agents into categorical research societies ($\mathbf{AI} \to \mathbf{Soc}$) equipped with hot-loadable `EpistemicLens` role frames and back-translation checks so agents operating under distinct sensory or disciplinary views can collaborate over shared world geometry without corrupting canonical scene state.

---

### 6. Enso Runtime (`hanzoai/enso@33a33499`) — Stratified Symbolic Handoffs & Pushout Merges

The Enso agent routing and orchestration runtime (`hanzoai/enso@33a33499`) implements two deterministic multi-agent coordination protocols:

1. **Stratified Symbolic Handoff Packets (`ZIP-0907`, `U+2200..=U+22FF`):** Encodes compact cross-agent context handoffs as self-bootstrapping `StratifiedPacket` envelopes using canonical Unicode Mathematical Operators (`U+2200..=U+22FF`) from Tier 0 axiom seed through Tier $T$ semantic payload. Receiving agents MUST execute fail-closed deterministic tier unlocking and record concepts-per-token density telemetry (`LexiconBench`, [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) §3.3); any malformed or un-unlockable tier MUST reject the handoff rather than passing corrupted context to downstream tools.
2. **Categorical Pushout Branch Merges (`ZIP-0909`):** When parallel agent branches diverge from a shared state snapshot $A$ into updated states $B$ and $C$, Enso computes the categorical knowledge pushout $B \sqcup_A C$ with witness-preserving naturality. If $B$ and $C$ introduce incompatible state mutations over shared keys, Enso MUST fail closed and emit an explicit `OBS-05` conflict obstruction certificate routed to Kai / human conflict resolution rather than applying silent last-write-wins overwrites.

---

### 7. Hardware Backends, Determinism, and Runtime Mode Isolation

1. **Multi-Backend Parity:** All `hanzo-zen8-witness`, `hanzo-jin-conformal`, and `hanzo-sekai-world` kernels MUST run natively across `CUDA`, `Metal`, `ROCm`, `Vulkan`, and `CPU` backends with pinned numerical tolerance budgets (`f32`/`bf16`/`f64`) verified in CI.
2. **Explicit Runtime Track Flags:** Every engine session MUST expose immutable runtime flags (`weight_only` vs `adaptive_zen8`, `ple_enabled`, `hmem_enabled`, `ttt_enabled`, `no_dflash`) logged verbatim into inference telemetry and Science Ledger receipts ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) §2).

## Rationale

- **Why keep `HIP-1520` strictly focused on Rust ML engine & runtime contracts:** Separating runtime binary formats (`PLEWIT01`), zero-VRAM `mmap` safety, `BitDelta` registries, millisecond `DegeneracyGate` checks, BF16-first quantization discipline, and five-family crate contracts from pure mathematical definitions (`ZIP-0903..0909`) ensures engine engineers have an exact, unambiguous systems spec without wading through redundant mathematical proofs.
- **Why unify all five model families on `ZIP-0903..0909`:** Sharing one witnessed representation vocabulary across Zen 8, Kai, Jin, Sekai, and Enso allows a world state produced by Sekai, perceived by Jin, routed by Enso, reasoned over by Zen 8, and gated by Kai to carry end-to-end cryptographic provenance and explicit obstruction certificates.

## Security Considerations

1. **`PLEWIT01` NVMe-`mmap` Memory Safety:** `MappedWitnessedPleBank` MUST verify `ML-DSA-65` signatures, bounds-check every shard table offset against file length, open backing files read-only (`PROT_READ`), and reject symlinks or mutable writable mappings to prevent TOCTOU memory corruption.
2. **Adapter & Lens Isolation:** `EpistemicBitDeltaRegistry` MUST isolate per-tenant `BitDelta` and `EpistemicLens` states strictly by validated IAM tenant ID and MUST never mutate shared `L16..39` weights across tenants.
3. **Fail-Closed Downgrade & Pushout Guards:** Both `zen7-ple2-v1 -> zen8-adaptive-v2` migration and Enso/HMEM pushout merges MUST reject uncertified downgrades or conflicting branches fail-closed rather than silently dropping witness fields.
4. **Pure-Rust Supply-Chain Integrity:** Eliminating Python runtime scripts from internal Hanzo training, quantization, gating, and serving pipelines reduces dynamic deserialization attack surfaces (e.g., pickle/arbitrary-code weight loaders) and guarantees deterministic binary builds.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-0511](./hip-0511-model-families.md) — Model Families — Jin Predicts, Enso Routes, Kai Decides, Zen Generates, Sekai Models the World
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai: The Decision Model
- [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) — Hanzo Continuous Learning Architecture
- [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) — Programmable Memory Banks (`.hmem`) and Marketplace
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8 Neural MoE Architecture
- [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) — Nio Deterministic Policy Guard
- [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) — HMEM Pure-PQ Provenance, Verbatim Quote Gate, and MIF 1.0
- [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md) — Satori: Unified Cognitive Architecture Interface
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence — Hanzo RSI Harness, Pure-Rust Research Operators, and Cloud Research Plane
- [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) — `proofs.hanzo.ai` Multi-Prover Verification Pipeline, Federated Witness Assembly, and Kai Epistemic Acceptance Boundary
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites, Adversarial Residual Probes, and Satori Science Ledger Receipts
- `ZIP-0903..0909` — Zoo Open Mathematical Commons & Orthogonal Mathematical Primitives (`https://zips.zoo.ngo`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
