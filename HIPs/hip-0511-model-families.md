---
hip: 0511
title: "Model Families and Seven Research Programs — Satori, Zen 8, HMEM, Jin, Sekai, Enso, and Kai"
author: Hanzo AI
type: Informational
category: Core
status: Living
created: 2026-09-25
updated: 2026-12-31
requires: HIP-0003, HIP-0007, HIP-0039, HIP-0510, HIP-1211, HIP-1332
---

# HIP-0511: Model Families and Seven Research Programs — Satori, Zen 8, HMEM, Jin, Sekai, Enso, and Kai

## Abstract

This Living standard is the canonical registry of **Hanzo's Model Families** and **Seven Research Programs**, together with their shared **RSI Bench** experimental framework ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) / `Z8-001..Z8-012`).

At the request-execution plane, Hanzo's operational model families remain split by job in one fixed signal-travel order: **Jin** predicts (latent state and one-step dynamics), **Enso** routes and coordinates (request selection, symbolic packets, and guarded pushouts), **Kai** decides (verifiable typed decisions under **Nio** deterministic policy), **Zen** generates and adapts (the open-weight `zenlm/*` generative family through **Zen 8**), and **Sekai** models the world (conformal geometric world models, local beliefs, counterfactuals, and active-inference policies). Above and across those five runtime model families sit **HMEM** (hierarchical witnessed persistent memory) and **Satori (Satori-1)** (recursive intelligence and constrained witness-preserving evolution powered by **Zen 8**). Together, **Satori**, **Zen 8**, **HMEM**, **Jin**, **Sekai**, **Enso**, and **Kai** form Hanzo's **Seven Research Programs**, consuming the open mathematical primitives of the **Zoo Labs Foundation** (`ZIP-0903..0909`) and verified through `proofs.hanzo.ai` ([HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md)), `papers.hanzo.ai`, and **RSI Bench** ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)).

It is Living: amended in place when a model family, research program, or serving surface ships, moves, or retires.

## Hanzo and Zen editions

Hanzo is the flagship commercial intelligence portfolio, including proprietary advancements (such as **Satori-1**) and managed offerings marketed on `hanzo.ai`. Zen is the open-weight edition and public checkpoint ecosystem published exclusively under `zenlm/*` (**100% Pure Apache-2.0** across canonical Zen 1–8 generations). This product distinction is independent of the functional family taxonomy and Seven Research Programs below.

Track commercial Hanzo releases and open-weight Zen releases separately. For each release record its family, edition, version, model identifier, architecture revision, license, capabilities, availability, evaluation evidence, and related releases. Do not infer checkpoint equivalence, feature parity, or a public license from a shared architecture or name. Comparative performance claims require version-specific, track-separated evidence under [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md).

The HIP registry owns architectural contracts; the model catalog owns release metadata. Marketing and platform surfaces should consume the same release metadata. The precise Hanzo-to-Zen mapping for each model must be verified against release manifests rather than inferred from branding.

## Motivation

One name can otherwise accumulate conflicting meanings across rapid research iterations: "Satori" once named an untrained Open-Sora video scaffold and later an early Zen 7 continual-reasoning precursor before converging on **Satori-1 powered by Zen 8**; "Enso" spans a router, a SKU line, and collective symbolic-packet/pushout coordination; "Jin" spanned a retired image-JEPA codebase before **Jin 2**; and quantized Zen builds risk confusion if non-ternary 2-bit experiments (`mlx-2bit`, `PQ2_0`) are conflated with true ternary `PTQ1_0`. A reader who wants to call a model, inspect its proof corpus, reproduce a benchmark, or cite a research program needs one authoritative table stating what every name is, where its HIP/ZIP contract lives, and its exact operational status.

## Specification

This HIP describes the canonical architecture and operational status without imposing new wire requirements beyond the referenced Standards Track HIPs. Status words: **shipped** (served or downloadable now), **alpha** (served or downloadable behind an opt-in), **research preview** (public contracts, proof corpus, or card; no public served model), **in progress** (code exists, nothing served), **retiring**, **baseline** (external reference used for comparison). Public serving and weight availability are checked against:

```sh
curl -s https://api.hanzo.ai/v1/models                               # what an unauthenticated caller sees served
curl -s https://api.hanzo.ai/v1/pricing/models                       # the public price catalog
curl -s https://api.hanzo.ai/v1/openapi.json                         # every operation
curl -s 'https://huggingface.co/api/models?author=zenlm&limit=500'   # canonical open weights (zenlm/* only)
curl -s 'https://huggingface.co/api/models?author=hanzoai'
```

All public Zen open-weight repositories live canonically under **`zenlm/*`** (zero duplicate `hanzoai/zen6*` mirrors, zero Flash aliases, and zero `qwen` aliases in Zen serving identifiers or runtime filenames).

### §1 Canonical Seven Research Programs and Shared RSI Bench Framework

Hanzo AI Research (with the **Zoo Labs Foundation** Open Mathematical Commons, `ZIP-0903..0909`) organizes its frontier research and runtime stack into **Seven Research Programs** unified by one shared experimental verification framework (**RSI Bench**):

| # | Research Program | Canonical Identity & Technical Scope | Canonical Contracts | Status & Boundary |
|---|---|---|---|---|
| **1** | **Satori (`Satori-1`)** | **Recursive intelligence & constrained witness-preserving evolution** powered by **Zen 8** (`SATORI` recursive latent optimization, `gen satori` pure-Rust research operators, 10-objective Pareto frontier, Mugen bounded evolution). Supersedes the historical Zen 7 continual-reasoning precursor and the retired untrained `zenlm/satori` video scaffold. | [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md), [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) | Proprietary to Hanzo AI; **Research Preview Alpha · Researcher Access Only**; zero held-out M0/M0b gains claimed prior to signed receipts |
| **2** | **Zen 8** *(and Zen 1–7 lineage under `zenlm/*`)* | **Continual learning, 16-bit BF16-first MoE + shared `L16..39` backbone, test-time adaptation & witnessed memory.** 16-bit BF16-first primary training across all SKUs; Shared Routed MoE (`L16..39`, 91% of core MoE params) inherited with `0 GiB` duplicate expert RAM; true ternary **`PTQ1_0` GGUF (`1.75 bpw`) only** via BF16-teacher QAT (zero `mlx-2bit` / `PQ2_0`, zero `qwen` serving aliases); 100% pure native Rust stack (`hanzo-engine`, `hanzo-gate`, `hanzo-packager`). | [HIP-0039](./hip-0039-zen-model-architecture.md), [HIP-0904](./hip-0904-zen6.md), [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), [HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) | Zen 6 & Zen 7 open weights shipped under `zenlm/*` (Apache-2.0); **Zen 8** in Research Preview Alpha (`hanzo-zen8-witness` Rust runtime landed; weights gated behind `12/12` `hanzo-gate`) |
| **3** | **HMEM** | **Hierarchical witnessed persistent memory**: `MappedWitnessedPleBank` (`PLEWIT01` NVMe-`mmap`, `0 GiB` GPU VRAM), NIST FIPS 204 `ML-DSA-65` provenance & signed recall receipts, `WitnessedMemory<T>` with verbatim-span quote gate, `HmemHornRetriever`, and `HmemPushoutGuard`. | [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) | **Shipped substrate** (`hanzoai/gen`, `hanzoai/cloud`, `hanzoai/engine` `PLEWIT01`); adaptive Zen 8 memory tracks strictly isolated from `weight_only` evals |
| **4** | **Jin (`Jin 2`)** | **Formal intelligence, cross-modal `Cl(4,1)` alignment, four-state horn filling & obstruction recovery**: conformal geometric latent alignment (`ZIP-0904`), non-scalarized off-shell modal witnesses (`ZIP-0905`), four-state horn completion (`filled`, `partial_witness`, `obstructed`, `undecidable`), and `OBS-01..08` obstruction recovery (`ZIP-0906`). | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md), `ZIP-0904..0906` | **Research preview** (CPU Rust candidate ranker & `hanzoai/jin` contracts/SDK; `hanzo-jin-conformal` staged; no public served `/v1/models` id) |
| **5** | **Sekai (`Sekai 1`)** | **World intelligence & conformal geometric world models**: exact $Cl(4,1)$ 1-Lipschitz sign-preserving CSG/SDF world geometry, persistent local beliefs, off-shell state witnesses, causal replay, counterfactual rollouts, and active-inference policy simulation (`hanzo.sekai.plan.v1`). | [HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md), `ZIP-0904`, `ZIP-0905`, `ZIP-0908` | **Research alpha** (`hanzo.sekai.plan.v1` simulation-only schema; `hanzo-sekai-world` staged; zero execution authority) |
| **6** | **Enso** *(with Zoo Labs Foundation `ZIP-0903..0909`)* | **Collective intelligence, enriched Joyal species, symbolic packets & guarded categorical pushouts**: learned per-request routing (`model=auto`, `enso-*`), `ZIP-0907` stratified symbolic handoff packets (`U+2200..=U+22FF`), enriched Joyal-species compositional structures, and `ZIP-0909` guarded categorical pushout branch merges with conflict obstruction certificates. | [HIP-0510](./hip-0510-enso-learned-router.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md), `ZIP-0903..0909` | **Shipped** (`model=auto`, `enso-*` SKUs) + **Partial / Landed** (`hanzoai/enso` stratified handoffs & guarded pushouts) |
| **7** | **Kai** *(and **Nio**)* | **Verifiable typed decisions, independent acceptance boundary & root kernel $K_0$ verifier refinement**: zero-prose discrete decisions (`POST /v1/decisions`), six-verdict obstruction-aware epistemic acceptance boundary, `ZIP-0906` sheaf-descent gluing beneath **Nio**'s absorbing deterministic `DENY` lattice, and human-steward `ML-DSA-65`-gated root kernel $K_0$ verifier refinement ($V_t \to V_{t+1}$). | [HIP-1332](./hip-1332-kai-the-decision-model.md), [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md), [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) | **Shipped** (`POST /v1/decisions`, Nio deterministic guard) + **Partial / Staged** (six-verdict epistemic boundary & `proofs.hanzo.ai` kernel CI) |

#### §1.1 Shared Experimental Framework — RSI Bench (`HIP-1521` / `Z8-001..Z8-012`)

All seven research programs share one falsifiable, post-quantum-attested experimental and benchmarking spine:

- **RSI Bench (`Z8-001..Z8-012`):** Twelve standardized verification protocols spanning [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) (`HII v1.0`, `SEI v1.0`, `RSI-I v1.0`) and [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) (`HornBench`, `ResidualBench` Arms A–F with mandatory adversarial $E(x)$-coupling probes, `LexiconBench` multi-hop & stratified packet tests, and `EvolutionBench` 20-generation drift/retention trajectories).
- **Strict Track Separation ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)):** Every run separates `weight_only` (`HMEM=OFF, PLE=OFF, TTT=OFF`), `adaptive_zen8` (`HMEM=ON, PLE=ON, TTT=ON`), and `formal_kernel_only`, enforces `no_dflash = true` (or identically matched DFlash) in paired controls, and never stitches incompatible panels.
- **Public Verification Surfaces:**
  - Formal proofs & multi-prover CI (`Lean 4.14.0`, `Z3 5.5.0`, staged `Cubical Agda` / `Rocq`): [`proofs.hanzo.ai`](https://proofs.hanzo.ai) ([HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md)).
  - Research papers & reproducible technical reports: [`papers.hanzo.ai`](https://papers.hanzo.ai).
  - Open mathematical primitives & decentralized commons: [`zips.zoo.ngo`](https://zips.zoo.ngo) (`ZIP-0903..0909`).

#### §1.2 Operational Model Families, in Request Order

For single-request routing and inference telemetry, the five operational model families retain one fixed signal-travel order: a state is observed and predicted (**Jin**), a request is routed (**Enso**), a bounded question is decided (**Kai** under **Nio** Policy), open work is generated (**Zen**), and world beliefs, counterfactuals, and policies are simulated (**Sekai**), while **HMEM** supplies witnessed persistent memory and **Satori** orchestrates bounded recursive refinement across the stack. Every operational table, diagram, and list that names more than one runtime model family MUST preserve this signal-travel order:

| Family | Job | Version, as spelled | Output | HIP | Status |
|---|---|---|---|---|---|
| Jin | predicts | Jin 2, `jin-2` | conformal latent state, one-step ranking, four-state horn/obstruction evidence (uncalibrated) | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) | research preview: schemas, SDK, CPU ranker, and card in `hanzoai/jin`; no served id |
| Enso | routes & coordinates | Enso 1–3 (`auto`, `enso-*`) | model route, stratified symbolic handoffs, guarded pushout merges | [HIP-0510](./hip-0510-enso-learned-router.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) | shipped: `model=auto` and `enso-*` SKUs; stratified packets & pushouts landed in `hanzoai/enso` |
| Kai | decides | Kai 2, `kai-2`; `kai` is the alias | typed state: choice, score, predicate, defer, six-verdict epistemic boundary | [HIP-1332](./hip-1332-kai-the-decision-model.md), [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) | shipped: `POST /v1/decisions`; obstruction-aware verifier landed in `hanzoai/kai` |
| Zen | generates & adapts | Zen 8 (alpha), Zen 7 (`zen7`), Zen 6 (`zen6`) | text, code, embeddings, images, audio, video, witnessed adaptive inference | [HIP-0039](./hip-0039-zen-model-architecture.md), [HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) | Zen 6 shipped, Zen 7 open weights shipped + hosted alpha, Zen 8 Research Preview Alpha |
| Sekai | models the world | Sekai 1, `sekai-1` | conformal CSG world geometry, local beliefs, causal replay rollouts, candidate-plan terms | [HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) | research alpha: `hanzo.sekai.plan.v1` simulation-only schema; no served id |
| Policy (Nio) | governs | `nio/harm@1`, `nio/learning-boundary@1` | allow, ask, deny (`ALLOW < ASK < DENY`) | [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md), [HIP-1332](./hip-1332-kai-the-decision-model.md) §10 | shipped: deterministic fail-closed constitutional policy guard |

A model id is spelled as the surface that serves it spells it: `zen7`, `zen6`, `kai-2`. The prose name carries a space ("Zen 8", "Zen 7", "Satori-1").

| Family | Public API Surface |
|---|---|
| Jin | none of its own. The public SDK builds payloads for Kai and Zen operations below. |
| Enso | `model=auto` and the `enso*` ids on the Zen operations; `/v1/ai/router/*`, `/v1/ai/feedback` |
| Kai | `POST /v1/decisions` |
| Zen | `/v1/chat/completions`, `/v1/responses`, `/v1/messages`, `/v1/embeddings`, `/v1/rerank`, `/v1/images/*`, `/v1/audio/*`, `/v1/videos/*` |
| Sekai | none served. `/v1/worlds` ([HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md) §8) is in no public listing. |
| Satori / Research Plane | `/v1/research/*`, `/v1/science`, `/v1/zoo/witness` ([HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §4, draft specification; researcher access only). |

#### §1.3 Generation Register

The maintained family roadmaps include the following named generations. Generation names are distinct from public API identifiers, checkpoint availability, and production qualification. Absence from a public endpoint does not establish absence of internal development, and internal development does not establish public availability or verified benchmark gains.

| Family / Program | Generations | Latest named generation | Canonical contract |
|---|---|---|---|
| Satori | Satori-1 *(powered by Zen 8; supersedes Zen 7 precursor)* | Satori-1 | [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) |
| Zen | Zen 1, Zen 2, Zen 3, Zen 4, Zen 5, Zen 6, Zen 7, Zen 8 | Zen 8 | [HIP-0039](./hip-0039-zen-model-architecture.md), [HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) |
| HMEM | HMEM / `.mem` (MIF 1.0, `PLEWIT01`) | HMEM (`PLEWIT01`) | [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) |
| Jin | Jin 1, Jin 2 | Jin 2 | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) |
| Sekai | Sekai 1 | Sekai 1 | [HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) |
| Enso | Enso 1, Enso 2, Enso 3 | Enso 3 | [HIP-0510](./hip-0510-enso-learned-router.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) |
| Kai | Kai 1, Kai 2 | Kai 2 | [HIP-1332](./hip-1332-kai-the-decision-model.md), [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) |

Each generation requires a versioned model card, architecture and compatibility notes, implementation reference, evaluation receipt, and independently recorded availability. Enso 2 and Enso 3 release identifiers and generation-specific evidence remain to be reconciled; do not infer them from router SKU names.

### §2 Satori (`Satori-1`) and HMEM

#### §2.1 Satori (`Satori-1`) — Recursive Intelligence Powered by Zen 8

**Satori-1** is Hanzo's proprietary **Recursive Latent Architecture** and constrained witness-preserving evolution program powered by **Zen 8 Neural MoE** ([HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)):

- **Canonical Backbone & Bootstrap Lineage:** Satori-1 executes over **Zen 8** (16-bit BF16-first MoE with shared `L16..39` backbone, `MappedWitnessedPleBank`, and MVCC fast-weight isolation), bootstrapped from the **historical Zen 7 continual-reasoning precursor** (`zenlm/zen7-35b-a3b` as initial reasoning teacher and matched-compute control baseline) together with **Jin 2** predictive latent dynamics.
- **Retired Historical Identities:** Satori-1 explicitly supersedes both (a) the historical Zen 7 continual-reasoning precursor framing and (b) the retired, untrained `zenlm/satori` Open-Sora video-generation scaffold. No prior Satori-1 checkpoints were ever released.
- **Governance & Qualification:** Satori-1 is **Research Preview Alpha · Researcher Access Only (in training)**, served exclusively through Hanzo's Satori product (`hanzo.ai`) under **Kai + Nio safeguards**, with all empirical claims gated on **RSI Bench** (`Z8-001..Z8-012`, [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) and Gates M0 / M0b ([HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md) §4).

#### §2.2 HMEM — Hierarchical Witnessed Persistent Memory

**HMEM** ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md)) provides durable, post-quantum-attested memory across the Six-Tier Memory Hierarchy:

- **`MappedWitnessedPleBank` (`PLEWIT01`):** Page-aligned NVMe-`mmap` binary bank storing Per-Layer Embeddings and structured off-shell witnesses at **`0 GiB` GPU VRAM**, fail-closed verified with NIST FIPS 204 **`ML-DSA-65`** signatures.
- **`WitnessedMemory<T>` & Verbatim-Span Firewall:** Every persisted memory object pairs payload state with typed provenance, epistemic class (`verified_theorem`, `empirical_observation`, `unverified_conjecture`, `counterexample`, `model_assertion`), `ML-DSA-65` recall receipts, and verbatim quote gating (`HmemHornRetriever`, `HmemPushoutGuard`).
- **Track Isolation:** `weight_only` benchmark runs MUST disable HMEM and `MappedWitnessedPleBank` (`HMEM=OFF, PLE=OFF, TTT=OFF`); adaptive runs (`adaptive_zen8`) declare their exact `PLEWIT01` manifest digests ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)).

### §3 Jin (`Jin 2`)

| Item | HIP | Surface | Status |
|---|---|---|---|
| Jin 2 contracts, SDK, card, receipt, white paper | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) §1 | `hanzoai/jin` (MIT); the model is proprietary | research preview; every bundle is a development artifact |
| `hanzo-jin-conformal` runtime (cross-modal $Cl(4,1)$ alignment, four-state horn filling & `OBS-01..08` obstruction recovery) | [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §4, `ZIP-0904..0906` | `hanzoai/jin`, `hanzoai/engine` | draft / staged; CPU Rust candidate ranker verified |
| Jin 2 model and weights | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) §6 | none: no `jin*` id in `/v1/models` or `/v1/openapi.json` | not served, not downloadable |
| Jin 1 | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) §1 | third-party I-JEPA and Saccade-JEPA code, in the history of `hanzoai/jin` | no weights; not a Hanzo model |

### §4 Enso

| Member | HIP / ZIP | API / Surface | Runs | Status |
|---|---|---|---|---|
| Router | [HIP-0510](./hip-0510-enso-learned-router.md) §1–§4 | `model=auto` (alias `zen-router`); response header `X-Routed-Model` names what served | Hanzo Cloud (`hanzoai/ai`); the `xᵀWp` engine (`hanzoai/engine`) is built, not wired | shipped |
| SKUs | [HIP-0510](./hip-0510-enso-learned-router.md) §5 | `enso-auto`, `enso-flash`, `enso-pro`, `enso-max`, `enso-ultra` (public price catalog; absent from unauthenticated `/v1/models`) | Hanzo Cloud only | shipped |
| Collective Intelligence (enriched Joyal species, `ZIP-0907` symbolic packets `U+2200..=U+22FF`, `ZIP-0909` guarded categorical pushouts) | [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §6, `ZIP-0903..0909` | `hanzoai/enso`, Zoo Mathematical Commons (`zips.zoo.ngo`) | Pure-Rust `hanzoai/enso` runtime | partial / landed |
| Router model | [HIP-0510](./hip-0510-enso-learned-router.md) §8 | none | open weights (`zenlm/zen-router`); on no serving path | experimental |
| Enso Diffusion | [HIP-0510](./hip-0510-enso-learned-router.md) §8 | none | code only (`zenlm/enso`) | research code; no weights |
| Enso Browser | [HIP-0510](./hip-0510-enso-learned-router.md) §8 | none | none | unreleased private fork |

### §5 Kai (and Nio)

| Item | HIP | API / Surface | Runs | Status |
|---|---|---|---|---|
| Kai 2 (`kai`, `kai-2`, `hanzo/kai`) | [HIP-1332](./hip-1332-kai-the-decision-model.md) | `POST /v1/decisions` (§17); `enso.decide` in process (§13) | Hanzo Cloud only (§20) | shipped; $0.021 per million input tokens, output free; code private; no checkpoint published |
| Independent Epistemic Acceptance Boundary & Root Kernel $K_0$ Verifier Refinement ($V_t \to V_{t+1}$) | [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) §4–§5, [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §3 | `POST /v1/decisions`, `proofs.hanzo.ai` multi-prover CI (`Lean 4`, `Z3`, staged `Cubical Agda`/`Rocq`) | `hanzoai/kai` beneath Nio absorbing `DENY` lattice; human-steward `ML-DSA-65` token required for $K_0$ / $V_t$ updates | partial / staged integration |
| Policy Guard (**Nio**) | [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) | `nio/harm@1`, `nio/learning-boundary@1` | Deterministic Rust/Go constitutional policy plane | shipped |
| `kai-1` | [HIP-1332](./hip-1332-kai-the-decision-model.md) §22 | `POST /v1/decisions` | not listed in `/v1/models` | the build [HIP-1332](./hip-1332-kai-the-decision-model.md) §3 and §18 measure |
| `hanzoai/kai` (Hanzo Factory) | [HIP-1332](./hip-1332-kai-the-decision-model.md) | none | examples, cards, recipes, and obstruction-aware verifier client | public |
| `hanzoai/kai-1`, `kai-1-multilingual`, `kai-1-agent` (Hugging Face) | [HIP-1332](./hip-1332-kai-the-decision-model.md) §18 | none | private | baseline weights; not a Kai version |
| Laya, Jev | [HIP-1332](./hip-1332-kai-the-decision-model.md) §18 | none | upstream | baseline; not ours |

### §6 Zen (`Zen 1–8` Lineage under `zenlm/*`)

Open weights live exclusively under **`zenlm/`** on Hugging Face (**100% Pure Apache-2.0** across all canonical Zen 1–8 generations), license and provenance per model card. Hanzo Cloud serves the ids in the fourth column (`GET /v1/models`; `owned_by` is `zenlm`, except `zen-scribe` and `zen-voice-mini`, which are `hanzo`).

#### §6.1 Canonical Training, Shared Backbone, and Quantization Discipline

All canonical Zen 6, Zen 7, and Zen 8 training, quantization, gating, and serving follow four hard engineering rules ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §2):

1. **16-Bit BF16-First Primary Training:** Every primary capability, alignment, neutrality, identity, privacy, MCP tool-use, and specialist run executes on the canonical 16-bit BF16 master (`zenlm/*`). Primary weights are never trained on 4-bit quantized checkpoints.
2. **Shared Backbone Inheritance (`L16..39`):** In Zen 7 and Zen 8, Shared Routed MoE Experts across layers `L16..39` (91% of core MoE parameters) are inherited across Base, Coder, Cyber, and Mini SKUs with `0 GiB` duplicate expert RAM, while per-SKU dense projections (`L24..35`, 57 modules) fuse into each SKU's BF16 master prior to fresh quantize-down.
3. **True Ternary = `PTQ1_0` GGUF Only (Zero `mlx-2bit` / `PQ2_0`, Zero `qwen` Aliases):** True ternary weights use **`PTQ1_0` GGUF** (GGML type `143`, `{-1, 0, +1} * d`, `1.75 bpw`) recovered via BF16-teacher QAT before passing `hanzo-gate`. Four-level 2-bit formats (`mlx-2bit`, `PQ2_0`, `Q2_0`) are retired from the ternary release ladder. Zen serving surfaces, registries, and Hugging Face `auto_map` filenames use canonical `zen*` identifiers exclusively (zero `qwen` aliases or `qwen*` filenames; zero Flash aliases).
4. **Pure Native Rust Infrastructure:** All Hanzo training, alignment, QAT, LoRA/BitDelta merging (`hanzo-engine merge-lora`), quantization, gating (`hanzo-gate`), packaging (`hanzo-packager`), and serving run natively in Rust across CUDA, Metal, ROCm, Vulkan, and CPU.

#### §6.2 Zen Lineage Registry

| Line | Architectural Milestone (Apache-2.0) | Zen LM Release | Open weights (`zenlm/…`) | Hanzo Cloud | Status |
|---|---|---|---|---|---|
| **Zen 1** | *Language & Knowledge* (7B-class initial open instruct lineage) | **Sep 2025** (`zooai/{nano,eco,coder}-1` `2025-09-12`; `zenlm/zen` `2025-09-24`; archival `Dec 2026`) | `zenlm/zen1` (`Zen 1.0`) | none | Retired / Archival (Apache-2.0) |
| **Zen 2** | *Specialization* (`2.1` Coder, `2.2` Math, `2.5` reasoning) | **Nov 2025** (`zen-vl-*` `2025-11-04`; `zen-world`/`musician` `2025-11-13`; archival `Dec 2026`) | `zenlm/zen2` | none | Retired / Archival (Apache-2.0) |
| **Zen 3** | *Reasoning* (`3.1` instruct, `3.2` Coder, Omni, VL, speech) | **Feb 2026** (`zen3-{nano,omni,vl,guard}` `2026-02-24`; `asr`/`tts` `2026-05-30`; `image` `2026-06-16`) | Zen 3 speech, vision, Omni and Nano | `zen3-image`, `zen3-tts` | Retired / Archival (Apache-2.0) |
| **Zen 4** | *Efficiency* (80B-A3B sparse MoE; `4.1` Coder-Next) | **Feb 2026** (`factory.hanzo.ai/zenlm/zen4*` `2026-02-10`) | `zenlm/zen4` | none | Retired / Archival (Apache-2.0) |
| **Zen 5** | *Multimodality* (native multimodal MoE & coding specialists) | **Mar–May 2026** (`factory.hanzo.ai/zenlm/zen5` `2026-03-03`; `zen5-*-gguf` `2026-05-29`–`30`) | GGUF: `zenlm/zen5-gguf`, `zen5-coder-gguf`, `zen5-mini-gguf`, `zen5-pro-gguf`, `zen5-max-gguf`, `zen5-nano-9B-gguf` | none in `/v1/models`; price catalog legacy entries | Retired / Archival (Apache-2.0) |
| **Zen 6** | *Agency* (hybrid attention/SSM `0.8B/2B/4B/9B/27B`, 16-bit BF16-first + True Ternary `PTQ1_0` QAT) | **Sep–Nov 2026** (`zen6` `2026-09-21`; `zen6-nano-*`/`mlx` `2026-11-11`–`15`) | `zenlm/zen6`, `zen6-gguf`, `zen6-nano` (0.8B, 2B, 4B, 9B), and MLX 4-bit builds | `zen6`, `zen6-coder`, `zen6-max` | **Active 2026** (Apache-2.0; [HIP-0904](./hip-0904-zen6.md); Flash aliases retired) |
| **Zen 7** | *Memory & Neural Editing* (Sparse Hybrid MoE `35B-A3B`: 30 GDN + 10 QSA + 256 routed MoE + PLE `L2`, 1M ctx, 19-tool MCP, shared `L16..39` backbone) | **Dec 2026** (`zen7-35b-a3b-*` `2026-12-07`–`19`) | `zenlm/zen7-35b-a3b` (BF16, Apache-2.0), `NVFP4`, `MLX 4-bit`, `GGUF` (`Q4_K_M`/`Q8_0`), `zen7-mini-35b-a3b-GGUF` (True Ternary `PTQ1_0`), `zen7-coder`, `zen7-cyber` | `zen7`, `zen7-mini`, `zen7-coder`, `zen7-cyber` (waitlist) | **Active 2026 Flagship** (Apache-2.0; [HIP-0039](./hip-0039-zen-model-architecture.md) §4.1) |
| **Zen 8** | *Continual Learning & Witnessed Adaptation* (Neural MoE: shared `L16..39` BF16-first backbone + Unlimited QSA + Titans TTT + `MappedWitnessedPleBank` + 1-bit `BitDelta` + `DegeneracyGate`) | **Dec 2026** open research (`hanzoai/zen8`, `hanzo-zen8-witness`) | Planned Apache-2.0 open release under `zenlm/*` (Zen LM / Zoo Labs Foundation) after `12/12` `hanzo-gate` | Research Preview Alpha (no public API id) | **Research Preview Alpha** (Apache-2.0; [HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md)) |
| Vision-language | Unnumbered multimodal line | 2025–2026 | `zenlm/zen-vl-{4b,8b,30b}-{instruct,agent}`, `zenlm/zen3-vl` | `zen-vl` | shipped |
| Embedding | Unnumbered retrieval line | 2025–2026 | `zenlm/zen-embedding`, `zen-embedding-2`, `zen-embedding-{0.6B,4B,8B}`, GGUF for 0.6B and 8B | `zen-embedding`, `zen-embedding-3` | shipped |
| Guard | Unnumbered safety line | 2025–2026 | `zenlm/zen-guard`, `zen-guard-gen`, `zen-guard-gen-8b`, `zen-guard-stream`, `zen-guard-stream-4b`, `zen3-guard` | price catalog only | open weights; not in `/v1/models` |
| Reranker | Unnumbered retrieval line | 2025–2026 | `zenlm/zen-reranker`, `zen-reranker-{0.6B,4B,8B}` and their GGUF | not listed | open weights only |
| Speech, music | Unnumbered audio line | 2025–2026 | `zenlm/zen3-asr*`, `zen3-tts*`, `zen-dub-live`, `zen-musician` | `zen3-tts`, `zen-voice`, `zen-music`, `zen-musician`, `zen-foley` | open weights; ids served |
| Image, video, 3D | Unnumbered media line | 2025–2026 | `zenlm/zen3-image*`, `zen-image-edit`, `zen-director`, `zen-world`, `zen-video-i2v`, `zen-3d` | `zen-image`, `zen3-image`, `zen-video`, `zen-director`, `zen-3d` | open weights; ids served |
| Served only | Hosted-only SKUs | 2025–2026 | none | `zen-bolt`, `zen-coder`, `zen-ocr`, `zen-relational`, `zen-tabular`, `hanzo/zen` | no repository of the same name |
| Earlier lines | Unnumbered domain & Eco lines | 2025–2026 | `zenlm/zen-nano*`, `zen-eco*`, `zen-omni*`, `zen-pro`, `zen-agent-4b`, `zen-designer*`, `zen3-nano`, `zen3-omni`, `zen-finance`, `zen-legal`, `zen-medical`, `zen-sql`, `zen-multilingual`, `zen-translate`, `zen-translator`, `zen-blog`, `zen-scribe`, `zen-family` | not listed | open weights; not served |

> **Provenance note:** Exact upstream foundation model cards and third-party attributions for every Zen 1–7 generation are recorded verbatim in each `zenlm/*` repository's `README.md` / `NOTICE` and in [HIP-0039](./hip-0039-zen-model-architecture.md). Earlier multimodal, creative, safety, and routing experiments also explored complementary open-weight siblings, each preserving upstream attribution and licensing on its model card. Zen 8 weights remain unreleased during Research Preview Alpha and no held-out M0 or M0b gains are claimed prior to signed **RSI Bench** receipts ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)).

#### §6.3 Creative Intelligence and Studio

Studio exposes named creative model selections alongside the Zen media lines. The following names and operation mappings are present in [Studio's executor source](https://factory.hanzo.ai/hanzoai/cloud/blob/1df19a9aed08f353a0c1a1c9e5f6841776a8ff9b/apps/studio/exec.go).

| Name | Versioned selection | Studio operation |
|---|---|---|
| Iro | `iro-1` | Image and frame generation/editing |
| Koe | `koe-1` | Speech synthesis |
| Uta | `uta-1` | Music generation |
| Oto | `oto-1` | Audio selections for speech and music |
| Koma | `koma-1` | Video generation |
| Mori | `mori-1` | 3D model generation |

Iro, Koe, Uta, Koma, and Mori are the corresponding default Studio selections. These names are runtime selections, not evidence of distinct trained checkpoints, public API availability, or completed generation jobs. Keep the Zen media lines above as separately documented model identifiers.

### §7 Sekai and Other Names

**Sekai** ([HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §5) is Hanzo's world-intelligence family and conformal geometric active-inference runtime, not merely a planner. It combines $Cl(4,1)$ **1-Lipschitz sign-preserving CSG/SDF** world geometry (`ZIP-0904`), off-shell state witnesses (`ZIP-0905`), **causal replay**, persistent local beliefs, counterfactual rollouts, and expected-free-energy policy inference over sparse event-driven factors. Jin supplies action-conditioned latent dynamics; Sekai composes those predictions with observations and local beliefs across candidate trajectories. Simulation and recommendation do not grant execution authority.

| Name | HIP | Status |
|---|---|---|
| Sekai (`Sekai 1`) | [HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §5 | research alpha. `hanzo.sekai.plan.v1` (`model_id: "sekai-1"`, `dynamics_model_id: "jin-2"`) is the public simulation-only plan envelope; `hanzo-sekai-world` runtime is experimental and unlisted |
| HLLM | [HIP-0002](./hip-0002-hamiltonian-large-language-models-hllms-specification.md) | a specification; no model or weights exist |

### §8 One Request, in Order

[HIP-1332](./hip-1332-kai-the-decision-model.md) §13 makes Kai native to Enso. Enso splits every operation into a bounded decision or a generation. Jin 2, when a caller supplies its evidence, is an input to each, never a verdict; HMEM supplies `ML-DSA-65`-verified memory recall; and Satori orchestrates bounded multi-step refinement under Nio:

```text
HMEM (MappedWitnessedPleBank / WitnessedMemory<T>, ML-DSA-65, 0 GiB VRAM) ──┐
observation ─▶ Jin 2 ─▶ Cl(4,1) latent + four-state horn evidence           │
                          │  enso_advice │ __jin_abstain__ │ untrusted ref  │
request ─▶ Enso ◀─────────┴─────────────────────────────────────────────────┘
            ├─ bounded decision: model, context depth, tools, reasoning budget,
            │  stop, retry, escalate, epistemic acceptance
            │     └─▶ Kai (6-verdict / K_0 boundary) ─▶ Policy (Nio: ALLOW < ASK < DENY) ─▶ act
            │            └─ defer ─▶ Zen (Zen 6 / Zen 7 / Zen 8 + Satori-1)
            └─ generation ─▶ Zen, on the model Enso chose (with optional Satori-1 recursive loop)
Jin 2 dynamics ─▶ Sekai 1 ─▶ conformal CSG causal-replay plan (simulation-only; never executed by Sekai)
```

A Decision Program ([HIP-1332](./hip-1332-kai-the-decision-model.md) §5) is the graph form of the same split. Its nodes are deterministic, Kai, Zen, solver, simulation, or human, and only the Zen nodes generate, so an agent workflow spends generative compute only where generation is the work.

The routing decision is the router's own policy ([HIP-0510](./hip-0510-enso-learned-router.md) §1): per-org overrides, ε = 0.1 exploration, then the prefer table that the reward-mean trainer rewrites every 15m. The `xᵀWp` engine is built (`hanzoai/engine`) but not wired (`router.endpoint` is empty). Kai takes a decision over one program at a time, `shadow`, then `advisory`, then `enforced` ([HIP-1332](./hip-1332-kai-the-decision-model.md) §13.1).

### §9 Calling Each Family

```sh
# Enso picks the model; X-Routed-Model says which one served.
curl https://api.hanzo.ai/v1/chat/completions \
  -H "Authorization: Bearer $HANZO_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model":"auto","messages":[{"role":"user","content":"Summarize this diff."}]}'

# A Zen model by name.
curl https://api.hanzo.ai/v1/responses \
  -H "Authorization: Bearer $HANZO_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model":"zen6","input":"Write a failing test for this bug."}'

# Tell the router how it did (HIP-0510 §2).
curl https://api.hanzo.ai/v1/ai/feedback \
  -H "Authorization: Bearer $HANZO_API_KEY" -H 'Content-Type: application/json' \
  -d '{"request_id":"<id from the response>","reward":1}'

# Kai (HIP-1332 §17).
curl https://api.hanzo.ai/v1/decisions \
  -H "Authorization: Bearer $HANZO_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model":"kai","state":{"subject":"Charged twice this month"},
       "questions":{"team":{"type":"choice","instructions":"Which team handles this ticket?",
         "criteria":{"billing":"charges, refunds","technical":"errors, outages","account":"sign-in, access"}}}}'
```

Jin 2 has no call of its own. Its public SDK builds the Kai request above and the Zen reference payload ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) §2) offline and sends them to these operations.

### §10 Names That Collide

- **Satori:** Canonical **Satori-1** is Hanzo's recursive latent architecture powered by **Zen 8** ([HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)). It supersedes the historical Zen 7 continual-reasoning precursor and the retired, untrained `zenlm/satori` Open-Sora video-generation scaffold.
- **`zen-router`:** Both the gateway's alias for `auto` ([HIP-0510](./hip-0510-enso-learned-router.md) §1) and the experimental router model `zenlm/zen-router`. The alias never calls the model.
- **Enso:** Names the router/SKU family, the collective symbolic-packet/pushout runtime (`hanzoai/enso`), and the research codebase Enso Diffusion (`zenlm/enso`), which does not route. The unreleased Enso Browser fork carries its upstream's name ("Zen Browser"), distinct from the Zen generative family.
- **`hanzoai/kai-1*`:** Carry the Kai name and baseline weights; not a served Kai version.
- **Jin:** Names Jin 2 and, in older papers and in the history of `hanzoai/jin`, Jin 1, a retired third-party codebase.
- **True Ternary vs. 2-Bit:** Only `PTQ1_0` GGUF (`1.75 bpw`, `{-1, 0, +1} * d`) is true ternary; retired 4-level 2-bit formats (`mlx-2bit`, `PQ2_0`, `Q2_0`) MUST NOT be labeled ternary.

## Rationale

Families are split by job, not by vendor or marketing tier, because the job decides the API, verification boundary, and cost. A generation spends tokens; a decision has a known answer space and generates none; a prediction is evidence, not an answer; a world model simulates without acting; persistent memory carries cryptographic provenance at zero GPU VRAM; and recursive evolution must remain strictly subordinate to independent formal kernels and deterministic policy.

Aligning the five operational model families with the **Seven Research Programs** (**Satori**, **Zen 8**, **HMEM**, **Jin**, **Sekai**, **Enso**, **Kai**) and **RSI Bench** (`HIP-1521` / `Z8-001..Z8-012`) gives every HIP, paper, proof, and product page one non-contradictory taxonomy.

## Revision History

- **2026-09-25:** Initial Living specification defining the five operational model families (Jin, Enso, Kai, Zen, Sekai) and signal-travel request order.
- **2026-12-22:** Added Hanzo vs. Zen edition boundary, Creative Intelligence Studio selections (`iro-1`..`mori-1`), Zen 1–8 lineage table, and Policy (Nio) governance row.
- **2026-12-31:** Reconciled canonical **Model Families & Seven Research Programs** (**Satori-1** powered by **Zen 8** superseding the historical Zen 7 continual-reasoning precursor, **Zen 8** 16-bit BF16-first / shared `L16..39` / `PTQ1_0`-only discipline, **HMEM** `MappedWitnessedPleBank` + `WitnessedMemory<T>`, **Jin 2** $Cl(4,1)$ four-state horn filling, **Sekai** 1-Lipschitz conformal CSG + causal replay, **Enso** + Zoo `ZIP-0903..0909` enriched Joyal species / symbolic packets / guarded pushouts, **Kai** + Nio independent acceptance boundary & $K_0$ verifier refinement) and unified **RSI Bench** (`HIP-1521` / `Z8-001..Z8-012`) cross-links to `HIP-0311`, `HIP-1518..1521`, `ZIP-0903..0909`, `proofs.hanzo.ai`, and `papers.hanzo.ai`.

## References

- [HIP-0002](./hip-0002-hamiltonian-large-language-models-hllms-specification.md) — HLLM
- [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) — Jin, predictive latent & formal intelligence
- [HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md) — Sekai, active inference & world models
- [HIP-0039](./hip-0039-zen-model-architecture.md) — Zen, the open-weight generative family (`zenlm/*`); [HIP-0904](./hip-0904-zen6.md) — Zen 6
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md) — Satori-1: Recursive Latent Architecture (SATORI) powered by Zen 8
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso, the router & collective coordination family
- [HIP-1211](./hip-1211-ai-the-model-api.md) — AI, the model API
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai, the decision model and decision plane
- [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) — Hanzo Continuous Learning Architecture
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8: Neural Mixture of Experts (Neural MoE) Architecture
- [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) — Nio: Deterministic Fail-Closed Policy Guard and Constitutional Authority Plane
- [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) — HMEM and `.mem`: Pure-PQ `ML-DSA-65` Memory Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0 Interoperability
- [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md) — Mugen: Bounded Multi-Timescale Evolution, External Stage-Gate Verification, and Deterministic Rollback
- [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md) — Satori: Unified Cognitive Architecture Interface and Ten-Pillar Stack Orchestration
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence — Hanzo RSI Harness, Pure-Rust Research Operators, and Cloud Research Plane
- [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) — `proofs.hanzo.ai` Multi-Prover Verification Pipeline, Federated Witness Assembly, and Kai Epistemic Acceptance Boundary
- [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) — Witnessed ML Engine and Five-Family Model Runtime Architecture (Zen 8, Kai, Jin, Sekai, Enso)
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites (`RSI Bench` / `Z8-001..Z8-012`), Adversarial Residual Probes, and Satori Science Ledger Receipts
- `ZIP-0903..0909` — Zoo Open Mathematical Commons & Orthogonal Mathematical Primitives ([`zips.zoo.ngo`](https://zips.zoo.ngo))
- [`proofs.hanzo.ai`](https://proofs.hanzo.ai) — Multi-prover formal verification workspace (`Lean 4`, `Z3`, staged `Cubical Agda`, `Rocq`)
- [`papers.hanzo.ai`](https://papers.hanzo.ai) — Hanzo AI Research papers, technical reports, and reproducible monographs
- `https://factory.hanzo.ai/hanzoai/jin` — public Jin 2 contracts, SDK, card, and receipt

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
