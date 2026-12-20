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

Zen 6 (HIP-0904) is the generation served without a waitlist. Zen 7 (§4.1) is the current
**Sparse Hybrid MoE** generation (35B-A3B: 30 GDN + 10 QSA + 256 routed MoE + PLE; open weights
public, hosted inference on waitlist; initial reasoning teacher for Zen 8 and Satori-1).
**Zen 8 (∞)** (**Neural MoE**, *Neural Mixture of Experts*) and **Satori-1** (**SATORI**,
*Self-Adaptive Test-time Optimization for Recursive Intelligence* — **Recursive Latent
Architecture**) are **Research Preview Alpha · Researcher Access Only** while in training
(HIP-1490), with no public checkpoints and no held-out M0 or M0b gains claimed yet. Satori-1
supersedes the retired, untrained `zenlm/satori` Open-Sora video scaffold — no prior Satori-1
weights were ever released.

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

1. A generation id is `zen<N>[-<role>]`. The generations are `zen3`, `zen4`, `zen5`,
   `zen5.8`, `zen6`, `zen7`, and `zen8` (Research Preview Alpha · Researcher Access Only,
   HIP-1490). `N` orders releases. It says nothing about architecture, size or
   modality. Prose spells the name with a space, "Zen 7" or "Zen 8"; the id has none.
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
3. **Base.** The base is Qwen3 or later, reached directly or through a named chain of
   `base_model` repositories.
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

| Generation | Status | Served SKUs | Open weights (`zenlm/…`) |
|:--|:--|:--|:--|
| zen3 | open weights only; SKUs retired | none | zen3-asr, zen3-asr-0.6B, zen3-asr-aligner, zen3-guard, zen3-image, zen3-image-fast, zen3-image-ssd, zen3-nano, zen3-omni, zen3-tts, zen3-tts-0.6B, zen3-tts-custom-voice, zen3-tts-voice-design, zen3-vl |
| zen4 | retired | none | none |
| zen5 | open weights only; not in `/v1/models` | none (the public price catalog, `GET /v1/pricing/models`, still lists zen5, zen5-coder, zen5-flash, zen5-mini, zen5-pro) | zen5-gguf, zen5-coder-gguf, zen5-mini-gguf, zen5-pro-gguf, zen5-max-gguf, zen5-nano-9B-gguf |
| zen5.8 | retired | none | none |
| zen6 | shipped | zen6, zen6-coder, zen6-flash, zen6-max | zen6, zen6-flash, zen6-gguf, zen6-mlx, zen6-nano, zen6-nano-{2b,4b,9b}, and an `-mlx` build of each (HIP-0904) |
| zen7 | alpha (Sparse Hybrid MoE): open weights public, hosted inference on waitlist; initial reasoning teacher for Zen 8 & Satori-1 | zen7, zen7-mini, zen7-coder, zen7-cyber, zen7+kai2 (`access.state: waitlist`, 131,072 tokens) | zen7-35b-a3b and its GGUF, NVFP4 and MLX (2, 3, 4, 6, 8 bit) builds; zen7-mini-35b-a3b-GGUF and -mlx-2bit; zen7-coder-35b-a3b-nvfp4, -mlx-4bit, -loop-lora; zen7-cyber-35b-a3b-nvfp4, -mlx-4bit, -loop-lora; zen7-35b-a3b-ternary-loop-lora |
| zen8 | Research Preview Alpha · Researcher Access Only (Neural MoE, in training; HIP-1490) | none (researcher access only; not in public `/v1/models`) | none (in training; no public weights) |

Notes on the table:

- **Zen 7 (Sparse Hybrid MoE — Learned intelligence).**
  - `zenlm/zen7-35b-a3b` is the canonical BF16 checkpoint, Apache-2.0, with `LICENSE` and
    `NOTICE`. Its architecture is a **Sparse Hybrid MoE** (35B total, 3B active parameters;
    40 layers composed of 30 GDN + 10 QSA, 256 routed MoE experts with top-8 routing, and
    Per-Layer Embeddings (PLE); 1,048,576-position context); `config.json` agrees on
    layers, experts, top-8 and positions. Zen 7 ships as open weights plus hosted inference and
    serves as the initial reasoning teacher for Zen 8 and Satori-1. Of the other zen7 repositories, seven declare it as base, six (the GGUF and the five MLX builds) declare none, and the three `*-loop-lora` adapters declare `zenlm/zen7-35b-a3b-mlx-3bit` and `Qwen/Qwen4-35B-A3B`.
  - The card reports one aggregate benchmark on a 1,214-question suite. The repository holds a
    bake manifest and a BF16 manifest, and no evaluation receipt, so HIP-0039 §3.6 is not met for
    those numbers. The card does not declare `base_model` (§3.1).
  - A served zen7 id is a different artifact from the repository (§2.3). `/v1/models` reports
    131,072 tokens for them, not the architecture's 1,048,576.
  - The zen7-mini GGUF and MLX builds and the zen7-coder and zen7-cyber nvfp4 and MLX builds
    declare `zenlm/zen7-35b-a3b` as base, so they are quantizations or fine-tunes of it, not
    separate pretrains. The coder, cyber and ternary `loop-lora` adapters declare the 3-bit MLX
    build and `Qwen/Qwen4-35B-A3B`.
- **Zen 8 (∞) (Neural MoE — Adaptive intelligence).** Specified in HIP-1490 as **Neural Mixture
  of Experts (Neural MoE)** with five capabilities — Neural Plasticity, Neural Editing, Neural
  Hacking, Infinite Context (unbounded stream processing with bounded active compute and memory;
  retention and exact recall measured separately), and Adaptive Depth — over a six-level memory
  hierarchy. Status: **Research Preview Alpha · Researcher Access Only** while in training; no
  public weights, no public served SKU, and no held-out M0 or M0b gain claimed yet.
- **Satori-1 (SATORI — Recursive Latent Architecture — Recursive intelligence).** Specified in
  HIP-1490 as **SATORI** (*Self-Adaptive Test-time Optimization for Recursive Intelligence*),
  powered by Zen 8 Neural MoE and bootstrapped from Zen 7 (initial reasoning teacher) plus Jin 2
  JEPA-TTT. Status: **Research Preview Alpha · Researcher Access Only** while in training; no
  public weights, no public served SKU, and no held-out M0 or M0b gain claimed yet. Satori-1
  supersedes the retired, untrained `zenlm/satori` Open-Sora video-generation scaffold — no prior
  Satori-1 weights were ever released.
- **The `zenlm/zen5` repository.** On GitHub it describes a routed "Mixture of Diverse Experts"
  design. No checkpoint of that design is published. The Zen5 open weights are the
  single-upstream repositories listed in the table.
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
| 1,048,576 | zen6, zen6-coder, zen6-flash, zen6-max, zen-ocr, zen-relational, zen-tabular |
| 1,000,000 | zen-bolt, zen-coder, zen-vl, hanzo/zen |
| 131,072 | zen7, zen7+kai2, zen7-mini, zen7-coder, zen7-cyber |
| 32,768 | zen-embedding, zen-embedding-3 |

#### §4.4 Catalog

`@zenlm/models` 1.0.4 (published 2026-08-15; `github.com/zenlm/models` has moved on to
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
- HIP-0510 Enso router; HIP-0511 model families; HIP-0904 Zen6; HIP-1211 model API; HIP-1332 Kai; HIP-1490 Zen 8 (Neural MoE) and Satori-1 (Recursive Latent Architecture).
- Zen7 weights: https://huggingface.co/zenlm/zen7-35b-a3b
- Weights: https://huggingface.co/zenlm
- Catalog: https://github.com/zenlm/models (`@zenlm/models` 1.0.4)
- Retired Satori video scaffold (untrained, zero weights released; superseded by Satori-1 in HIP-1490): https://github.com/zenlm/satori

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
