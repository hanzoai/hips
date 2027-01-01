---
hip: 0511
title: Model Families — Jin Predicts, Enso Routes, Kai Decides, Zen Generates, Sekai Models the World
author: Hanzo AI
type: Informational
category: Core
status: Living
created: 2026-09-25
updated: 2026-12-22
requires: HIP-0003, HIP-0007, HIP-0039, HIP-0510, HIP-1211, HIP-1332
---

# HIP-0511: Model Families — Jin Predicts, Enso Routes, Kai Decides, Zen Generates, Sekai Models the World

## Abstract

Hanzo's models fall into five families by the job each does, listed here in one fixed order.
**Jin** predicts: latent state, one step ahead. **Enso** routes: it picks what serves each
request. **Kai** decides: typed decisions. **Zen** generates: the open-weight generative
family. **Sekai** models the world: maintains local beliefs, predicts consequences, simulates counterfactuals and infers policies through active inference. **Policy**
governs: deterministic authority, not a model. This HIP is the one place that owns that order. It
maps every family and model line to its HIP, its API and where it runs, and states the order of
one request: Enso asks Kai before it asks Zen.

It is Living: amended when a model ships, moves or retires.

## Hanzo and Zen editions

Hanzo is the flagship commercial intelligence portfolio, including proprietary
advancements and managed offerings marketed on hanzo.ai. Zen is the open-weight
edition and public checkpoint ecosystem. This product distinction is independent
of the functional family taxonomy below.

Track commercial Hanzo releases and open-weight Zen releases separately. For each
release record its family, edition, version, model identifier, architecture revision,
license, capabilities, availability, evaluation evidence and related releases.
Do not infer checkpoint equivalence, feature parity or a public license from a
shared architecture or name. A commercial release may contain newer proprietary
advancements; comparative performance claims require version-specific evidence.

The HIP registry owns architectural contracts; the model catalog owns release
metadata. Marketing and platform surfaces should consume the same release metadata.
The precise Hanzo-to-Zen mapping for each model must be verified against release
manifests rather than inferred from branding.

## Motivation

One name carries several things: "Enso" is a router, a SKU family, a diffusion fork and a browser
fork; "Jin" is a retired image-JEPA codebase and a current latent world model; `hanzoai/kai-1`
holds baseline weights, not Kai. A reader who wants to call a model, run one or cite one needs
one table that says what a name is, where its spec is, and whether it exists.

## Specification

This HIP requires nothing of an implementation; it describes. Status words: **shipped** (served,
or downloadable, now), **alpha** (served or downloadable behind an opt-in), **research preview**
(public contracts and a card, no served model), **in progress** (code exists, nothing served),
**retiring**, **baseline** (not ours; used for comparison). Every fact is checked with:

```sh
curl -s https://api.hanzo.ai/v1/models                           # what an unauthenticated caller sees served
curl -s https://api.hanzo.ai/v1/pricing/models                   # the public price catalog
curl -s https://api.hanzo.ai/v1/openapi.json                     # every operation
curl -s 'https://huggingface.co/api/models?author=zenlm&limit=500'   # open weights, public
curl -s 'https://huggingface.co/api/models?author=hanzoai'
```

`zenlm` holds 108 public model repositories; `hanzoai` holds 11, and `hanzoai/zen7` is a card
only.

### §1 Families, in order

The order is the order a signal travels: a state is observed and predicted (Jin), a request is
routed (Enso), a bounded question is decided (Kai), open work is generated (Zen), and world beliefs, counterfactuals and policies are
inferred (Sekai). Every table, diagram and list that names more than one family MUST use it.

| Family | Job | Version, as spelled | Output | HIP | Status |
|---|---|---|---|---|---|
| Jin | predicts | Jin 2, `jin-2` | a latent state and a one-step candidate ranking, as uncalibrated evidence | HIP-0003 | research preview: schemas, SDK and card in `hanzoai/jin`; no served id |
| Enso | routes | Enso 1 (a name in the Jin contracts; no id) | a model per request | HIP-0510 | shipped: `model=auto` and the `enso-*` SKUs |
| Kai | decides | Kai 2, `kai-2`; `kai` is the alias | typed state: choice, score, predicate, defer | HIP-1332 | shipped: `POST /v1/decisions` |
| Zen | generates | Zen 7, `zen7`; Zen 6, `zen6` | text, code, embeddings, images, audio, video | HIP-0039 | Zen 7 open weights and hosted alpha, Zen 6 shipped |
| Sekai | models the world | Sekai 1, `sekai-1` | local beliefs, rollouts and candidate-plan terms | HIP-0007 | research alpha: one public plan schema; no served id |
| Policy (Nio) | governs | `nio/harm@1`, `nio/learning-boundary@1` | allow, ask, deny (`ALLOW < ASK < DENY`) | HIP-1492, HIP-1332 §10 | shipped: deterministic fail-closed policy guard |

A model id is spelled as the surface that serves it spells it: `zen7`, `zen6`, `kai-2`. The
prose name carries a space ("Zen 7"). The Jin contracts spell the versions Jin 2, Enso 1, Kai 2,
Zen 7 and Sekai 1.

| Family | API |
|---|---|
| Jin | none of its own. The public SDK calls the Kai and Zen operations below. |
| Enso | `model=auto` and the `enso*` ids on the Zen operations; `/v1/ai/router/*`, `/v1/ai/feedback` |
| Kai | `POST /v1/decisions` |
| Zen | `/v1/chat/completions`, `/v1/responses`, `/v1/messages`, `/v1/embeddings`, `/v1/rerank`, `/v1/images/*`, `/v1/audio/*`, `/v1/videos/*` |
| Sekai | none served. `/v1/worlds` (HIP-0007 §8) is in no public listing. |

### §1.1 Generation register

The maintained family roadmaps include the following named generations, as confirmed by Hanzo leadership. Generation names are distinct from public API identifiers, checkpoint availability and production qualification. The evidence tables below describe independently documented availability; absence from a public endpoint does not establish absence of internal development.

| Family | Generations | Latest named generation | Canonical contract |
|---|---|---|---|
| Jin | Jin 1, Jin 2 | Jin 2 | HIP-0003 |
| Enso | Enso 1, Enso 2, Enso 3 | Enso 3 | HIP-0510 |
| Kai | Kai 1, Kai 2 | Kai 2 | HIP-1332 |

Each generation should have a versioned model card, architecture and compatibility notes, implementation reference, evaluation receipt, and independently recorded availability. Enso 2 and Enso 3 release identifiers and generation-specific evidence remain to be reconciled; do not infer them from router SKU names.

### §2 Jin

| Item | HIP | Surface | Status |
|---|---|---|---|
| Jin 2 contracts, SDK, card, receipt, white paper | HIP-0003 §1 | `hanzoai/jin` (MIT); the model is proprietary | research preview; every bundle is a development artifact |
| Jin 2 model and weights | HIP-0003 §6 | none: no `jin*` id in `/v1/models` or `/v1/openapi.json` | not served, not downloadable |
| Jin 1 | HIP-0003 §1 | third-party I-JEPA and Saccade-JEPA code, in the history of `hanzoai/jin` | no weights; not a Hanzo model |

### §3 Enso

| Member | HIP | API | Runs | Status |
|---|---|---|---|---|
| Router | HIP-0510 §1–§4 | `model=auto` (alias `zen-router`); the response header `X-Routed-Model` names what served | Hanzo Cloud (`hanzoai/ai`); the `xᵀWp` engine (`hanzoai/engine`) is built, not wired | shipped |
| SKUs | HIP-0510 §5 | `enso-auto`, `enso-flash`, `enso-pro`, `enso-max`, `enso-ultra` (public price catalog; absent from unauthenticated `/v1/models`) | Hanzo Cloud only | shipped |
| Router model | HIP-0510 §8 | none | open weights (`zenlm/zen-router`); on no serving path | experimental |
| Enso Diffusion | HIP-0510 §8 | none | code only (`zenlm/enso`) | research code; no weights |
| Enso Browser | HIP-0510 §8 | none | none | unreleased private fork |

### §4 Kai

| Item | HIP | API | Runs | Status |
|---|---|---|---|---|
| Kai 2 (`kai`, `kai-2`, `hanzo/kai`) | HIP-1332 | `POST /v1/decisions` (§17); `enso.decide` in process (§13) | Hanzo Cloud only (§20) | shipped; $0.021 per million input tokens, output free; code private; no checkpoint published |
| kai-1 | HIP-1332 §22 | `POST /v1/decisions` | not listed in `/v1/models` | the build HIP-1332 §3 and §18 measure |
| `hanzoai/kai` (GitHub) | HIP-1332 | none | examples, cards and recipes only | public; not the model |
| `hanzoai/kai-1`, `kai-1-multilingual`, `kai-1-agent` (Hugging Face) | HIP-1332 §18 | none | private | baseline weights; not a Kai version |
| Laya, Jev | HIP-1332 §18 | none | upstream | baseline; not ours |

### §5 Zen

Open weights live under `zenlm/` on Hugging Face (**100% Pure Apache-2.0** across all canonical Zen 1–8 generations), licence and base per model card. Hanzo Cloud
serves the ids in the third column (`GET /v1/models`; `owned_by` is `zenlm`, except `zen-scribe` and `zen-voice-mini`, which are `hanzo`).

| Line | Upstream Foundation (Apache-2.0) | Zen LM Release | Open weights (`zenlm/…`) | Hanzo Cloud | Status |
|---|---|---|---|---|---|
| **Zen 1** | **Qwen 2** (`Qwen2-7B-Instruct`, Jun 2024) — *Language & Knowledge* | **Sep 2025** (`zooai/{nano,eco,coder}-1` `2025-09-12`; `zenlm/zen` `2025-09-24`; archival `Dec 2026`) | `zenlm/zen1` (`Zen 1.0`) | none | Retired / Archival (Apache-2.0) |
| **Zen 2** | **Qwen 2.5** (`Qwen2.5-7B-Instruct`, Sep 2024; `2.1` Coder, `2.2` Math, `2.5` QwQ-32B) — *Specialization* | **Nov 2025** (`zen-vl-*` `2025-11-04`; `zen-world`/`musician` `2025-11-13`; archival `Dec 2026`) | `zenlm/zen2` | none | Retired / Archival (Apache-2.0) |
| **Zen 3** | **Qwen 3** (`Qwen3-8B`, Apr 2025; `3.1` 2507, `3.2` Coder, Omni, VL) — *Reasoning* | **Feb 2026** (`zen3-{nano,omni,vl,guard}` `2026-02-24`; `asr`/`tts` `2026-05-30`; `image` `2026-06-16`) | Zen 3 speech, vision, Omni and Nano | `zen3-image`, `zen3-tts` | Retired / Archival (Apache-2.0) |
| **Zen 4** | **Qwen 3-Next** (`Qwen3-Next-80B-A3B`, Sep 2025; `4.1` Coder-Next) — *Efficiency* | **Feb 2026** (`factory.hanzo.ai/zenlm/zen4*` `2026-02-10`) | `zenlm/zen4` | none | Retired / Archival (Apache-2.0) |
| **Zen 5** | **Qwen 3.5** (`Qwen3.5-9B`, Feb 2026) — *Multimodality* | **Mar–May 2026** (`factory.hanzo.ai/zenlm/zen5` `2026-03-03`; `zen5-*-gguf` `2026-05-29`–`30`) | GGUF: `zenlm/zen5-gguf`, `zen5-coder-gguf`, `zen5-mini-gguf`, `zen5-pro-gguf`, `zen5-max-gguf`, `zen5-nano-9B-gguf` | none in `/v1/models`; price catalog legacy entries | Retired / Archival (Apache-2.0) |
| **Zen 6** | **Qwen 3.6 → 3.8** (`Qwen3.6-35B-A3B` → `Qwen3.8-27B` + True Ternary `PTQ1_0` QAT, May–Aug 2026; `6.0` harmonized w/ `zen5.8`, `6.1`) — *Agency* | **Sep–Nov 2026** (`zen6` `2026-09-21`; `zen6-nano-*`/`mlx` `2026-11-11`–`15`) | `zenlm/zen6`, `zen6-gguf`, `zen6-nano` (0.8B, 2B, 4B, 9B), and MLX 4-bit builds | `zen6`, `zen6-coder`, `zen6-max` | **Active 2026** (Apache-2.0; HIP-0904; Flash aliases retired) |
| **Zen 7** | Strictly **Qwen 4** (`Qwen4-35B-A3B`, Dec 2026; per-layer N-gram embeddings, 1M ctx, 19-tool MCP) — *Memory & neural editing* | **Dec 2026** (`zen7-35b-a3b-*` `2026-12-07`–`19`) | `zenlm/zen7-35b-a3b` (BF16, Apache-2.0) and its `NVFP4`, `MLX 4-bit`, and `GGUF` (`Q4_K_M`/`Q8_0`) builds; `zen7-mini-35b-a3b-GGUF` (True Ternary `PTQ1_0`), `zen7-coder`, `zen7-cyber` | `zen7`, `zen7-mini`, `zen7-coder`, `zen7-cyber` (waitlist) | **Active 2026 Flagship** (Apache-2.0; HIP-0039 §4.1) |
| **Zen 8** | **Zen 7 (`Qwen 4`) backbone + Hanzo continual-learning & recursive architecture** (Unlimited QSA + Titans TTT + DeltaProduct + Shortcut MoE) — *Continual learning & recursive self-improvement* | **Dec 2026** open research (`hanzoai/zen8`) | Planned open release (Zen LM / Zoo Labs Foundation) | Research Preview (no public API id) | **Research** (Apache-2.0; HIP-1491) |
| Vision-language | Unnumbered multimodal line | 2025–2026 | `zenlm/zen-vl-{4b,8b,30b}-{instruct,agent}`, `zenlm/zen3-vl` | `zen-vl` | shipped |
| Embedding | Unnumbered retrieval line | 2025–2026 | `zenlm/zen-embedding`, `zen-embedding-2`, `zen-embedding-{0.6B,4B,8B}`, GGUF for 0.6B and 8B | `zen-embedding`, `zen-embedding-3` | shipped |
| Guard | Unnumbered safety line | 2025–2026 | `zenlm/zen-guard`, `zen-guard-gen`, `zen-guard-gen-8b`, `zen-guard-stream`, `zen-guard-stream-4b`, `zen3-guard` | price catalog only | open weights; not in `/v1/models` |
| Reranker | Unnumbered retrieval line | 2025–2026 | `zenlm/zen-reranker`, `zen-reranker-{0.6B,4B,8B}` and their GGUF | not listed | open weights only |
| Speech, music | Unnumbered audio line | 2025–2026 | `zenlm/zen3-asr*`, `zen3-tts*`, `zen-dub-live`, `zen-musician` | `zen3-tts`, `zen-voice`, `zen-music`, `zen-musician`, `zen-foley` | open weights; ids served |
| Image, video, 3D | Unnumbered media line | 2025–2026 | `zenlm/zen3-image*`, `zen-image-edit`, `zen-director`, `zen-world`, `zen-video-i2v`, `zen-3d` | `zen-image`, `zen3-image`, `zen-video`, `zen-director`, `zen-3d` | open weights; ids served |
| Served only | Hosted-only SKUs | 2025–2026 | none | `zen-bolt`, `zen-coder`, `zen-ocr`, `zen-relational`, `zen-tabular`, `hanzo/zen` | no repository of the same name |
| Earlier lines | Unnumbered domain & Eco lines | 2025–2026 | `zenlm/zen-nano*`, `zen-eco*`, `zen-omni*`, `zen-pro`, `zen-agent-4b`, `zen-designer*`, `zen3-nano`, `zen3-omni`, `zen-finance`, `zen-legal`, `zen-medical`, `zen-sql`, `zen-multilingual`, `zen-translate`, `zen-translator`, `zen-blog`, `zen-scribe`, `zen-family` | not listed | open weights; not served |

> **Historical note on earlier multi-family experimental siblings:** Every canonical Zen 1–8 generation above is **100% Apache-2.0 licensed**. Earlier multimodal, creative, safety, and routing experiments also explored complementary open-weight siblings—including **Granite Guardian**, **FLUX.1-schnell**, **SSD-1B**, **GLM-4.7-Flash**, **DeepSeek-V4**, and **MiniMax-M2.5**—each preserving exact upstream attribution and licensing on its model card.

The [Zen lineage](./hip-0039-zen-model-architecture.md) runs from Zen 1
through Zen 8 (**100% Pure Apache-2.0**). Zen 7 is strictly built on **Qwen 4** (`Qwen4-35B-A3B`: 30 GDN + 10 QSA + 256 routed MoE + per-layer N-gram embeddings, 1M context, 19-tool MCP). Zen 8 builds on the **Zen 7 (`Qwen 4`) backbone** with Hanzo’s native continual-learning and recursive architecture (**Unlimited QSA + Titans TTT + DeltaProduct + Shortcut MoE**, [HIP-1491](./hip-1491-zen8-neural-moe.md)). Zen LM and Zoo Labs Foundation plan an eventual Apache-2.0 open release once qualification completes under Kai and Nio safeguards; Zen 8 weights remain unreleased during research preview and no held-out M0 or M0b gains are claimed yet.

### §5.1 Creative intelligence and Studio

Studio exposes named creative model selections alongside the Zen media lines. The
following names and operation mappings are present in [Studio's executor source](https://factory.hanzo.ai/hanzoai/cloud/blob/1df19a9aed08f353a0c1a1c9e5f6841776a8ff9b/apps/studio/exec.go).

| Name | Versioned selection | Studio operation |
|---|---|---|
| Iro | iro-1 | Image and frame generation/editing |
| Koe | koe-1 | Speech synthesis |
| Uta | uta-1 | Music generation |
| Oto | oto-1 | Audio selections for speech and music |
| Koma | koma-1 | Video generation |
| Mori | mori-1 | 3D model generation |

Iro, Koe, Uta, Koma and Mori are the corresponding default Studio selections.
These names are runtime selections, not evidence of distinct trained checkpoints,
public API availability or completed generation jobs. Keep the Zen media lines above
as separately documented model identifiers. Marketing and platform catalogs should
use these names consistently and distinguish available, preview and research offerings
using authenticated execution receipts and current provider mappings.

### §6 Sekai and other names

Sekai is Hanzo's world-model family and active-inference runtime, not merely a planner.
HIP-0007 specifies observation likelihoods, controlled dynamics, persistent local beliefs,
uncertainty, counterfactual rollouts and expected-free-energy policy inference. Sparse,
event-driven updates and bounded local factors are intended to avoid reconstructing the
entire world for each decision. Information gain guides what to observe next; preferences
guide which admissible outcomes to pursue. Jin supplies action-conditioned latent dynamics;
Sekai composes those predictions with observations and beliefs across candidate trajectories.
Simulation and recommendation do not grant execution authority. Profile conformance and
measured compute costs must be reported separately from the architectural objective.


| Name | HIP | Status |
|---|---|---|
| Sekai | HIP-0007 | research alpha. `hanzo.sekai.plan.v1` (`model_id: "sekai-1"`, `dynamics_model_id: "jin-2"`) is the one public artifact, a simulation-only plan envelope; its world runtime is experimental and unlisted |
| HLLM | HIP-0002 | a specification; no model or weights exist |

### §7 One request, in order

HIP-1332 §13 makes Kai native to Enso. Enso splits every operation into a bounded decision or a
generation. Jin 2, when a caller supplies its evidence, is an input to each, never a verdict:

```text
observation ─▶ Jin 2 ─▶ ranked one-step predictions (uncalibrated, execution_verified: false)
                          │  enso_advice │ __jin_abstain__ option │ untrusted reference data
request ─▶ Enso ◀───────────┘
            ├─ bounded decision: model, context depth, tools, reasoning budget,
            │  stop, retry, escalate
            │     └─▶ Kai ─▶ typed answer ─▶ Policy (allow < ask < deny) ─▶ act
            │            └─ defer ─▶ Zen
            └─ generation ─▶ Zen, on the model Enso chose
Jin 2 dynamics ─▶ Sekai 1 ─▶ simulated plan (simulation-only; never executed by Sekai)
```

A Decision Program (HIP-1332 §5) is the graph form of the same split. Its nodes are
deterministic, Kai, Zen, solver, simulation or human, and only the Zen nodes generate, so an
agent workflow spends generative compute only where generation is the work.

The routing decision is the router's own policy (HIP-0510 §1): per-org overrides, ε = 0.1
exploration, then the prefer table that the reward-mean trainer rewrites every 15m. The `xᵀWp`
engine is built (`hanzoai/engine`) but not wired (`router.endpoint` is empty). Kai takes a
decision over one program at a time, `shadow`, then `advisory`, then `enforced` (HIP-1332
§13.1). No program has made that move: no repository implements `enso.decide`.

### §8 Calling each family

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

Jin 2 has no call of its own. Its public SDK builds the Kai request above and the Zen reference
payload (HIP-0003 §2) offline, and sends them to these operations.

### §9 Names that collide

- `zen-router` is both the gateway's alias for `auto` (HIP-0510 §1) and the router model
  `zenlm/zen-router`. The alias never calls the model.
- The Enso Browser tree still carries its upstream's name, "Zen Browser", which is also the
  generative family's name.
- `hanzoai/kai-1*` carry the Kai name and baseline weights.
- Enso names both the router family and Enso Diffusion, which does not route.
- Jin names Jin 2 and, in older papers and in the history of `hanzoai/jin`, Jin 1, a different
  and unrelated codebase.

## Rationale

Families are split by job, not by architecture or vendor, because the job decides the API and
the cost. A generation spends tokens; a decision has a known answer space and generates none; a
prediction is evidence, not an answer. Putting routing and decisions in their own families lets a
request reach a generative model only when generation is the work.

One order, owned here, so that every table, diagram and list agrees. The order means something:
it is the direction evidence travels.

## References

- HIP-0003 — Jin; HIP-0007 — Sekai, active inference
- HIP-0510 — Enso, the router family
- HIP-1332 — Kai, the decision model and the decision plane
- HIP-0039 — Zen, the open-weight generative family; HIP-0904 — Zen6
- HIP-1491 — Zen 8: Neural Mixture of Experts (Neural MoE) Architecture
- HIP-1492 — Nio: Deterministic Fail-Closed Policy Guard and Constitutional Authority Plane
- HIP-1493 — HMEM and .mem: Pure-PQ ML-DSA-65 Memory Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0 Interoperability
- HIP-1494 — Mugen: Bounded Multi-Timescale Evolution, External Stage-Gate Verification, and Deterministic Rollback
- HIP-1495 — Satori: Unified Cognitive Architecture Interface and Ten-Pillar Stack Orchestration
- HIP-1211 — AI, the model API
- HIP-0002 — HLLM
- https://factory.hanzo.ai/hanzoai/jin — the public Jin 2 contracts, SDK, card and receipt
- [Jin 2: Predictive Latent World-Model State and Bounded One-Step Dynamics](https://papers.hanzo.ai/pdfs/hanzo-jin.pdf) (2026-12-15, Hanzo Research Paper)
- [Kai 2: Second-Generation Typed Decision Intelligence](https://papers.hanzo.ai/pdfs/kai2.pdf) (2026-12-15, Hanzo Research Paper)
- [Kai: Typed Decisions under Deterministic Policy](https://papers.hanzo.ai/pdfs/kai.pdf) (2026-10-22, Hanzo Research Paper)
- [Enso 2: Learned Per-Request Routing to Frontier Intelligence, and Enso Ultra's Training-Free Fan-Out Synthesis](https://papers.hanzo.ai/pdfs/enso.pdf) (2026-12-15, Hanzo Research Paper)
- [Zen 7: Open-Weight 35B-A3B Mixture-of-Experts with Configurable Recurrent Depth, Ternary/NVFP4 Quantization, and Dense-Only Alignment](https://papers.hanzo.ai/pdfs/zen7.pdf) (2026-12-15, Hanzo Research Paper)
- [Zen 6: Hybrid Attention-State-Space Architecture, Nano Edge Inference, and Cyber Specialization](https://papers.hanzo.ai/pdfs/zen6.pdf) (2026-11-20, Hanzo Research Paper)
- [Zen 5: Reasoning-Native Frontier MoE and Coding Specialists (zen5.8, zen5.8-coder)](https://papers.hanzo.ai/pdfs/zen5.pdf) (2026-06-30, Hanzo Research Paper)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
