---
hip: "0039"
title: Zen — The Open-Weight Generative Family
author: Hanzo AI
type: Standards Track
category: Core
status: Final
created: 2025-01-15
requires: HIP-1211
---

# HIP-0039: Zen — The Open-Weight Generative Family

## Abstract

Zen is Hanzo's generative model family: models that write text and code and make images,
speech, music, video and 3D, plus the embedding, rerank and guard models published beside them.
It ships two ways: open weights in the `zenlm` organization on
Hugging Face, and served SKUs on `api.hanzo.ai` (HIP-1211). This HIP says what a Zen name means,
what an open-weight release must carry, and what exists.

```text
Jin     predicts    latent state, one step ahead   HIP-0003
Enso    routes      model=auto, the Enso SKUs      HIP-0510
Kai     decides     typed decisions                HIP-1332
Zen     generates   open weights, served SKUs      this HIP; Zen6 in HIP-0904
Sekai   plans       simulation-only world planning HIP-0007
Policy  governs     deterministic authority        HIP-1332 §10
```

HIP-0511 owns that order and maps every family to its HIP, API and host.

Zen 7 is the active 2026 open-weight flagship **Sparse Hybrid MoE** generation (§4.1; strictly **Qwen 4**, `Qwen4-35B-A3B`, 30 GDN + 10 QSA + 256 routed MoE + per-layer N-gram embeddings, native 1M context, 19-tool MCP, **Apache-2.0**). Check each hosted model’s access state.
Zen 6 (HIP-0904; **Qwen 3.6 → 3.8**, `Qwen3.6-35B-A3B` → `Qwen3.8-27B` + 1.58-bit Hadamard Ternary QAT, **Apache-2.0**) remains active without a waitlist. **Zen 8** (**Neural MoE**, [HIP-1491](./hip-1491-zen8-neural-moe.md), **Apache-2.0**) is our active **Research** horizon—built on the **Zen 7 (`Qwen 4`) backbone** with Hanzo’s native continual-learning and recursive architecture (Unlimited QSA + Titans TTT + DeltaProduct + Shortcut MoE)—with no public checkpoints and no held-out M0 or M0b gains claimed yet.

## Motivation

Three places describe the family, and they disagree:

- `@zenlm/models` 1.0.4 lists the zen5 lineup and has no zen5.8, zen6 or zen7;
- `/v1/models` serves zen6 and zen7 and no zen5;
- Hugging Face holds 108 public `zenlm` repositories.

A reader cannot tell which Zen models exist, which are open, or what a served id runs. A family
name that means something different in each place is not a contract.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### §1 Names

1. The canonical lineage runs from **Zen 1** through **Zen 8** (**100% Pure Apache-2.0**). A generation id follows
   `zen<N>[-<role>]`. Write "Zen 8" in prose and `zen8` as the id.
   The number records family history. It implies no shared tensor layout,
   weight availability, service access or context size. `Zen 5.8` was a
   historical bridge revision harmonized into `Zen 6.0` (`Qwen3.6-35B-A3B`).
2. An unversioned line is `zen-<role>`, for example `zen-embedding`, `zen-guard` or `zen-vl`.
3. The same id MAY name both an open-weight repository and a served SKU. They are still two
   artifacts (§2.3).
4. `zen-router` names two things: the Hugging Face classifier `zenlm/zen-router`, and HIP-0510's
   alias for `auto`. Nothing in this HIP assumes one is the other.

### §2 Open weights and served SKUs

1. **Open weights** are a public Hugging Face repository under `zenlm`.
2. **Served SKUs.** A served SKU is an id that `GET https://api.hanzo.ai/v1/models` lists with
   `owned_by: zenlm`. A SKU is live if and only if that list contains it. A site, doc or catalog
   MUST NOT call a SKU available when that list does not contain it. Where an entry carries
   `access.state: waitlist`, the SKU is an opt-in alpha: listed, and callable only by accounts
   admitted to it.
3. **A shared name is not a shared artifact.**
   - A served SKU's contract is its id, context window and capabilities, as `/v1/models`
     reports them. It does not promise the weights of the repository with the same name, and a
     caller MUST NOT infer either one from the other.
   - Which model serves a SKU, and at what price, is out of scope here (HIP-0130 §3).

### §3 Release contract

Every new open-weight repository in `zenlm` MUST meet all six of the following:

1. **Upstream.** Card front matter carries `license` and `base_model`. `base_model` names the
   repository or repositories whose bytes were copied, quantized or fine-tuned, not just an
   ancestor of them.
2. **Licence files.** The repository contains `LICENSE`, and also `NOTICE` where the upstream
   has one.
3. **Base.** Every canonical generation from Zen 1 through Zen 8 is **Apache-2.0** (beginning with `Qwen 2` in Zen 1). Active 2026+ releases (`Zen 6`–`Zen 8`) MUST descend from an Apache-2.0 Qwen3-or-later foundation (`Qwen 3.6 → 3.8` for Zen 6, strictly `Qwen 4` for Zen 7, and the Zen 7 `Qwen 4` backbone for Zen 8), reached directly or through a named chain of `base_model` repositories.
4. **What changed.** The card says what Zen changed relative to the upstream: a re-host, a
   quantization, a config edit, or a fine-tune together with its recipe. A card MUST NOT call a
   re-host trained.
5. **Config wins.** Where the card and `config.json` disagree, `config.json` is the fact and the
   card is the defect.
6. **Numbers carry receipts.** A number on a card comes with the harness, its revision, the
   hardware and the date, or with a receipt file in the repository. zen6's `qualification.json`
   is the form to follow (HIP-0904 §6).

Measured 2026-12-16 against the 108 public repositories (`config.json` and card front matter,
read through the Hugging Face API):

- **Base (§3.3):** 66 declare a Qwen3-or-later lineage.
  - 7 `zen7` quantizations declare `zenlm/zen7-35b-a3b` as their base. That repository declares
    none; its `config.json` says `Qwen4MoeForConditionalGeneration` (`qwen4_moe`), which is
    Qwen3-or-later, so the chain holds only by the config.
  - 14 declare another base: zen5-mini-gguf (MiniMax), zen5-pro-gguf and zen5-max-gguf
    (DeepSeek), zen-embedding-2 (EmbeddingGemma), zen3-guard (Granite), zen3-image-fast (FLUX),
    zen3-image-ssd (SSD-1B), zen-world, zen-director and zen-video-i2v (Wan), zen-musician (YuE),
    zen-3d (TRELLIS), and zen3-image and zen-image-edit (Qwen-Image, which carries no generation
    number).
  - 21 declare no base. Among them: zen7-35b-a3b and its GGUF and five MLX quantizations; zen6-flash,
    zen6-gguf, zen6-mlx and the eight zen6-nano repositories; zen-scribe, zen-translator and
    zen-family. That is a §3.1 defect each.
- **Licence files (§3.2):** 7 repositories carry no `LICENSE`: zen6 (HIP-0904 §8), zen-router,
  zen-embedding-2, zen7-35b-a3b-mlx-4bit and the three zen7 `loop-lora` repositories.
- **Licences:** 104 declare `apache-2.0`, 3 `mit` (the zen5 DeepSeek GGUFs and zen-3d), 1
  `modified-mit` (zen5-mini-gguf).
- **Upstream (§3.1):** zen5-gguf's card declares `Qwen/Qwen3.6-35B-A3B`. Its prose says the GGUF
  was quantized from `huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated`, and its file name agrees
  with the prose.

### §4 Lineup

This section is a measurement, not a normative list. The lineup changes with every release; the
definitions in §2 do not. It is taken with:

```sh
curl -s https://api.hanzo.ai/v1/models \
  | jq -r '.data[] | select(.owned_by=="zenlm") | "\(.id) \(.context_window)"'
curl -s 'https://huggingface.co/api/models?author=zenlm&limit=500' | jq -r '.[].id'
```

The unauthenticated listing returns 108 repositories. `zen5-flash-gguf`, `zen5-nano-{0.8B,2B,4B}-gguf`
and `zen6-coder` are not in it: they are private, or gone. A served id may also be `owned_by: hanzo`
(`zen-scribe`, `zen-voice-mini`); those are not Zen weights. `hanzo/zen` is `owned_by: zenlm`.

#### §4.1 Generations

[Zen LM on Hanzo Factory](https://factory.hanzo.ai/zenlm) hosts the source and research archive, co-developed by **Zoo Labs Foundation Inc.** (501(c)(3)) in partnership with **Hanzo AI, Inc.** (San Francisco). Every canonical generation from **Zen 1** through **Zen 8** is **100% Pure Apache-2.0**: **Zen 1–5** are retired/archival Apache-2.0 generations, **Zen 6–7** are active 2026 Apache-2.0 releases, and **Zen 8** is our Apache-2.0 continual-learning research horizon built on the Zen 7 (`Qwen 4`) backbone.

| Generation | Upstream Foundation | Zen LM Release | License | Intelligence Paradigm | Intermediate Releases | Status | Served SKUs / Open Weights (`zenlm/…`) |
|:--|:--|:--|:--|:--|:--|:--|:--|
| **Zen 1** | **Qwen 2** (`Qwen2-7B-Instruct`, Jun 2024) | **Sep 2025** (`zooai/{nano,eco,coder}-1` `2025-09-12`; `zenlm/zen` `2025-09-24`; archival `Dec 2026`) | **Apache-2.0** | **Language & Knowledge** (Multilingual, MoE, 128K ctx) | `Zen 1.0` (Qwen 2) | Retired / Archival | `zen1` archive (`zenlm/zen1`) |
| **Zen 2** | **Qwen 2.5** (`Qwen2.5-7B-Instruct`, Sep 2024) | **Nov 2025** (`zen-vl-*` `2025-11-04`; `zen-world`/`musician` `2025-11-13`; archival `Dec 2026`) | **Apache-2.0** | **Specialization** (Coding, mathematics & reasoning) | `Zen 2.0` (Qwen 2.5), `Zen 2.1` (Coder), `Zen 2.2` (Math), `Zen 2.5` (QwQ-32B) | Retired / Archival | `zen2` archive (`zenlm/zen2`) |
| **Zen 3** | **Qwen 3** (`Qwen3-8B`, Apr 2025) | **Feb 2026** (`zen3-{nano,omni,vl,guard}` `2026-02-24`; `asr`/`tts` `2026-05-30`; `image` `2026-06-16`) | **Apache-2.0** | **Reasoning** (Hybrid thinking, reasoning & sparse MoE) | `Zen 3.0` (Qwen 3), `Zen 3.1` (2507), `Zen 3.2` (Coder), `Zen 3 Omni` / `VL` | Retired / Archival | SKUs: `zen3-image`, `zen3-tts`; weights: `zen3-asr*`, `zen3-guard`, `zen3-image*`, `zen3-nano`, `zen3-omni`, `zen3-tts*`, `zen3-vl` |
| **Zen 4** | **Qwen 3-Next** (`Qwen3-Next-80B-A3B`, Sep 2025) | **Feb 2026** (`factory.hanzo.ai/zenlm/zen4*` `2026-02-10`) | **Apache-2.0** | **Efficiency** (Hybrid attention, Gated DeltaNet & ultra-sparse MoE) | `Zen 4.0` (Qwen 3-Next), `Zen 4.1` (Coder-Next) | Retired / Archival | `zen4` archive (`zenlm/zen4`) |
| **Zen 5** | **Qwen 3.5** (`Qwen3.5-9B`, Feb 2026) | **Mar–May 2026** (`factory.hanzo.ai/zenlm/zen5` `2026-03-03`; `zen5-*-gguf` `2026-05-29`–`30`) | **Apache-2.0** | **Multimodality** (Native vision/audio & edge) | `Zen 5.0` (Qwen 3.5) | Retired / Archival | Weights: `zen5-gguf`, `zen5-coder-gguf`, `zen5-mini-gguf`, `zen5-pro-gguf`, `zen5-max-gguf`, `zen5-nano-9B-gguf` |
| **Zen 6** | **Qwen 3.6 → 3.8** (`Qwen3.6-35B-A3B` → `Qwen3.8-27B` + True Ternary `PTQ1_0` QAT, May–Aug 2026; `6.0` harmonized w/ `zen5.8`, `6.1`) | **Sep–Nov 2026** (`zen6` `2026-09-21`; `zen6-nano-*`/`mlx` `2026-11-11`–`15`) | **Apache-2.0** | **Agency** (Native multimodality, autonomous agents & True Ternary `PTQ1_0` QAT) | `Zen 6.0` (Qwen 3.6; harmonized w/ historical `zen5.8`), `Zen 6.1` (Qwen 3.8) | **Active 2026** | SKUs: `zen6`, `zen6-coder`, `zen6-max`; weights: `zen6`, `zen6-gguf`, `zen6-mlx`, `zen6-nano*` (HIP-0904; Flash aliases retired) |
| **Zen 7** | **Qwen 4** (`Qwen4-35B-A3B`, Dec 2026) | **Dec 2026** (`zen7-35b-a3b-*` `2026-12-07`–`19`) | **Apache-2.0** | **Memory & neural editing** (Per-layer N-gram embeddings, efficient MoE, native 1M ctx, 19-tool MCP) | `Zen 7.0` (strictly Qwen 4) | **Active 2026 Flagship** | SKUs: `zen7`, `zen7-mini`, `zen7-coder`, `zen7-cyber` (waitlist); weights: `zen7-35b-a3b` (BF16) + `NVFP4`, `MLX 4-bit`, `GGUF` (`Q4_K_M`/`Q8_0`), `zen7-mini-35b-a3b-GGUF` (True Ternary `PTQ1_0`), `zen7-coder-*`, `zen7-cyber-*` |
| **Zen 8** | **Zen 7 (`Qwen 4`) backbone + Hanzo continual-learning & recursive architecture** | **Dec 2026** open research (`hanzoai/zen8`) | **Apache-2.0** | **Continual learning & recursive self-improvement** (Unlimited QSA + Titans TTT + DeltaProduct + Shortcut MoE) | Research Preview ([HIP-1491](./hip-1491-zen8-neural-moe.md)) | **Research** | Planned open release through Zen LM and Zoo Labs Foundation |

> **Historical note on earlier multi-family experimental siblings:** Every canonical Zen 1–8 generation above is **100% Apache-2.0 licensed**. Earlier multimodal, creative, safety, and routing experiments also explored complementary open-weight siblings—including **Granite Guardian**, **FLUX.1-schnell**, **SSD-1B**, **GLM-4.7-Flash**, **DeepSeek-V4**, and **MiniMax-M2.5**—each preserving exact upstream attribution and licensing on its model card.

Notes on the table:

- **Zen 7 — Sparse Hybrid MoE (strictly Qwen 4, Dec 2026, Apache-2.0).**
  - `zenlm/zen7-35b-a3b` is the canonical BF16 checkpoint, Apache-2.0, with `LICENSE` and
    `NOTICE`, built strictly on **Qwen 4** (`Qwen4-35B-A3B`). Its card describes 35B total and 3B active parameters, 40 layers, 256 routed
    experts with top-8 routing, per-layer N-gram embeddings (PLE), native 19-tool MCP support, and a 1,048,576-position context; `config.json` agrees on
    layers, experts, top-8 and positions. Of the other zen7 repositories, seven declare it as base, six (the GGUF and the five MLX builds) declare none, and the three `*-loop-lora` adapters declare `zenlm/zen7-35b-a3b-mlx-3bit` and `Qwen/Qwen4-35B-A3B`.
  - The card reports one aggregate benchmark on a 1,214-question suite. The repository holds a
    bake manifest and a BF16 manifest, and no evaluation receipt, so HIP-0039 §3.6 is not met for
    those numbers. The card does not declare `base_model` (§3.1).
  - A served zen7 id is a different artifact from the repository (§2.3). `/v1/models` reports
    1,048,576 tokens for the listed Zen 7 variants. An advertised window alone
    cannot establish recall accuracy across that distance.
  - The zen7-mini GGUF and MLX builds and the zen7-coder and zen7-cyber nvfp4 and MLX builds
    declare `zenlm/zen7-35b-a3b` as base, so they are quantizations or fine-tunes of it, not
    separate pretrains. The coder, cyber and ternary `loop-lora` adapters declare the 3-bit MLX
    build and `Qwen/Qwen4-35B-A3B`.
- **Zen 8 — Continual Learning & Recursive Self-Improvement (Research, Apache-2.0).** Built on the **Zen 7 (`Qwen 4`) backbone** with Hanzo’s native continual-learning and recursive architecture (**Unlimited QSA + Titans TTT + DeltaProduct + Shortcut MoE**, [HIP-1491](./hip-1491-zen8-neural-moe.md)).
  It studies how a stream can continue after earlier pages leave the active window while adapting online without catastrophic forgetting. Kai and Nio safeguards apply to all staged industry and researcher evaluations. Checkpoints remain unreleased during research preview, and no held-out M0 or M0b gains are claimed yet. A stream horizon, a request limit and a measured recall distance MUST be reported separately.
- **The `zenlm/zen5` repository.** On GitHub it describes a routed "Mixture of Diverse Experts"
  design. No checkpoint of that design is published. The Zen 5 open weights are the
  single-upstream repositories listed in the table. Historical `zen5.8` was harmonized into `Zen 6.0` (`Qwen3.6-35B-A3B`).
- **Open-only and served-only.** zen5-max is open weights with no served SKU. zen6-max, and
  every zen7 id other than the open repositories above, are served ids with no repository of the
  same name, and zen6-coder's repository is not public.

#### §4.2 Unversioned lines

| Line | Open weights (`zenlm/…`) | Served SKU |
|:--|:--|:--|
| embedding | zen-embedding, zen-embedding-2, zen-embedding-0.6B, zen-embedding-0.6B-GGUF, zen-embedding-4B, zen-embedding-8B, zen-embedding-8B-GGUF | zen-embedding, zen-embedding-3 |
| rerank | zen-reranker, zen-reranker-0.6B, zen-reranker-0.6B-GGUF, zen-reranker-4B, zen-reranker-4B-GGUF, zen-reranker-8B, zen-reranker-8B-GGUF | none |
| guard | zen-guard, zen-guard-gen, zen-guard-gen-8b, zen-guard-stream, zen-guard-stream-4b | none (`zen-guard` is in the price catalog, not in `/v1/models`) |
| vision-language | zen-vl-4b-instruct, zen-vl-4b-agent, zen-vl-8b-instruct, zen-vl-8b-agent, zen-vl-30b-instruct, zen-vl-30b-agent | zen-vl |
| omni | zen-omni, zen-omni-30b-instruct, zen-omni-30b-thinking | none |
| small | zen-nano, zen-nano-0.6b, zen-eco, zen-eco-instruct, zen-eco-4b-instruct, zen-eco-4b-thinking, zen-eco-4b-agent-gguf, zen-eco-4b-agent-mlx, zen-agent-4b | none |
| domain | zen-pro, zen-family, zen-blog, zen-finance, zen-legal, zen-medical, zen-multilingual, zen-sql, zen-translate | none |
| design | zen-designer-235b-a22b-instruct, zen-designer-235b-a22b-thinking, zen-designer-gguf | none |
| image, video, 3D | zen3-image family above, zen-image-edit, zen-world, zen-director, zen-video-i2v, zen-3d | zen-image, zen3-image, zen-video, zen-director, zen-3d |
| speech, music | zen3-tts and zen3-asr families above, zen-dub-live, zen-scribe, zen-translator, zen-musician | zen3-tts, zen-voice, zen-music, zen-musician, zen-foley |
| router | zen-router | none |
| served only | none | zen-bolt, zen-coder, zen-ocr, zen-relational, zen-tabular, and `hanzo/zen` (the free lane) |

**Not served.** zen-rerank, zen-free and zen-guard are not in `/v1/models` (§2.2). The media ids
above are listed with no context window and no `endpoint` for some (zen-foley, zen-music,
zen-musician, zen-voice, zen3-tts); a caller reads each entry's `endpoint` rather than assuming
chat.

#### §4.3 Served context windows

| Context (tokens) | SKUs |
|:--|:--|
| 1,048,576 | zen6, zen6-coder, zen6-max, zen7, zen7-coder, zen7-cyber, zen7-mini, zen-ocr, zen-relational, zen-tabular |
| 1,000,000 | zen-bolt, zen-coder, zen-vl, hanzo/zen |
| 32,768 | zen-embedding, zen-embedding-3 |

#### §4.4 Catalog

`@zenlm/models` 1.0.4 (published 2026-08-15; `factory.hanzo.ai/zenlm/models` has moved on to
`0467fd2`) calls itself the single source of truth for Zen model definitions. It covers the zen3
and zen5 generations and the unversioned lines. It has no zen5.8, zen6 or zen7, so it is behind
§4.1.

### §5 Future reasoning-model research

Large reasoning-model research belongs to the Zen family and the existing
Train and Research standards, not a new production model family merely
because a parameter target was proposed. A candidate MUST identify total
and active parameters, architecture, routing, training objective, data and
license provenance, precision, inference and training resource estimates,
checkpoint hashes, evaluation gates and comparison baselines. A ten-trillion
parameter experiment MAY be proposed as a research hypothesis; neither a
checkpoint nor its feasibility is established by this text. Model size alone
MUST NOT be represented as measured intelligence or a universal scaling
plateau. Compare quality, recall, reasoning, tool use, calibration, cost,
latency and energy with frozen tasks and smaller baselines. Assign a release
name and availability only under this HIP's existing release contract.

### §6 Evolutionary model research

Zen's generative reasoning model candidates MAY use HIP-1401/1403 for architecture, distillation, curricula, quantization and inference policies. Pin base weights, model license, training lineage and evaluator; qualify on sealed quality, safety, efficiency and compatibility gates with independent replication. Do not change Zen's open-weight licensing requirements, publish an exploratory score as a release, or turn Kai's typed decision contract into generative output. Use the existing model release and rollback process.


## Rationale

- **Why the lineup is a measurement.** Written as a normative list, it would be wrong at the next
  release. The durable rule is §2.2: live means listed by `/v1/models`. That rule is what
  exposes a stale site, doc or catalog.
- **Why SKUs and weights are separate artifacts.** Zen publishes weights for local use and sells
  a served contract. Binding the two by name would promise callers something the serving path
  is not bound to keep, and would make every serving change a breaking change to a model card.
- **Why one base lineage.** It leaves one upstream to track for runtime support in
  `hanzoai/engine` (HIP-0043) and one provenance chain to audit per release. The 15 exceptions in
  §3 are listed rather than hidden, so each can be retired or re-based on purpose.

## Security Considerations

- **Refusal training.** zen5-gguf is quantized from an abliterated variant: refusal training has
  been removed, and its card says so. Open weights carry no refusal guarantee. A deployer that
  needs content safety MUST put a classifier in front, such as the zen-guard line. A served SKU is
  governed by whatever serves it (§2.3), not by these weights.
- **Re-hosts.** A re-host is as trustworthy as its upstream. The zen6 files are byte-identical to
  their named upstreams, checked by LFS SHA-256 (HIP-0904 §5). A loader SHOULD pin a commit
  rather than `main`, which can change under it.
- **Remote code.** zen-guard-stream and zen-guard-stream-4b carry the `custom_code` tag, so
  loading them runs Python from the repository. Pin the revision and read that code first. No
  other `zenlm` repository carries the tag.
- **Zen7 tokenizer code.** `zen7-35b-a3b`'s `tokenizer_config.json` maps `AutoTokenizer` to
  `tokenization_qwen4.Qwen4Tokenizer`, a Python file in the repository, and the repository is not
  tagged `custom_code`. Loading it with `trust_remote_code` runs that file. Pin the revision and
  read it first, or use the tokenizer files in `tokenizer-compat/`.
- **Missing licence files.** A release without `LICENSE` does not give recipients a copy of the
  license, which Apache-2.0 §4(a) requires. §3.2 closes this for new releases. The zen6 gap is
  recorded in HIP-0904 §8.
- **What an audit covers.** Auditing an open-weight repository does not audit the served SKU of
  the same name (§2.3).

## References

- HIP-0003 Jin; HIP-0007 Sekai; HIP-0043 inference engine; HIP-0130 open-core split, §3; HIP-0135 what is public.
- HIP-0510 Enso router; HIP-0511 model families; HIP-0904 Zen6; HIP-1211 model API; HIP-1332 Kai.
- Zen7 weights: https://huggingface.co/zenlm/zen7-35b-a3b
- Weights: https://huggingface.co/zenlm
- Catalog: https://factory.hanzo.ai/zenlm/models (`@zenlm/models` 1.0.4)
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8 Neural Mixture of Experts
- [Zen 7: Open-Weight 35B-A3B Mixture-of-Experts with Configurable Recurrent Depth, Ternary/NVFP4 Quantization, and Dense-Only Alignment](https://papers.hanzo.ai/pdfs/zen7.pdf) (2026-12-15, Hanzo Research Paper)
- [Zen 6: Hybrid Attention-State-Space Architecture, Nano Edge Inference, and Cyber Specialization](https://papers.hanzo.ai/pdfs/zen6.pdf) (2026-11-20, Hanzo Research Paper)
- [Zen 6 Nano and Zen 6: Hadamard-Rotated 1.58-Bit Ternary Post-Training and Multi-Runtime Open Weights](https://papers.hanzo.ai/pdfs/zen6-ternary-qat.pdf) (2026-11-15, Hanzo Research Paper)
- [Zen 5: Reasoning-Native Frontier MoE and Coding Specialists (zen5.8, zen5.8-coder)](https://papers.hanzo.ai/pdfs/zen5.pdf) (2026-06-30, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
