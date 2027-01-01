---
hip: 0904
title: Zen6 — Dense, Flash and Nano Checkpoints
author: Hanzo AI
type: Standards Track
category: Core
status: Final
created: 2026-09-25
updated: 2026-12-16
requires: HIP-0039
---

# HIP-0904: Zen6 — Dense, Flash and Nano Checkpoints

## Abstract

Zen6 is the Zen generation served without a waitlist (HIP-0039). Its open weights are three
families of Hugging Face repository under `zenlm`, all Apache-2.0:

- **`zen6`.** A 27B dense, 64-layer hybrid-attention model in mixed NVFP4 and FP8, with a DFlash 2
  drafter bundled beside it and YaRN scaling to 1,048,576 positions. A re-host.
- **`zen6-flash`** (and `zen6-gguf`, which holds the same files). The same 27B shape as ternary
  GGUF, with a vision projector and a DFlash 2 drafter. Fine-tuned from an upstream ternary model.
- **`zen6-nano`** (and `zen6-nano-2b`, `-4b`, `-9b`, each with an `-mlx` build, and `zen6-mlx`).
  Ternary GGUF at 2B, 4B and 9B, and MLX builds.

Four ids are served on `/v1/models`: `zen6`, `zen6-flash`, `zen6-coder` and `zen6-max`. Under
HIP-0039 §2.3 they do not promise these weights. `zen6-coder` and `zen6-max` have no public
repository.

This HIP records the layout of each repository, where each file came from, what is measured and
what is only claimed, and the defects.

> **Canonical Taxonomy Alignment:** `zen6-flash` is a retired Flash alias and `PQ2_0`/`Q2_0` are retired 2-bit formats. Active Zen 6 serving and open-weight releases standardize exclusively on `zenlm/zen6` (`NVFP4`, `MLX 4-bit`, `GGUF` `Q4_K_M`/`Q8_0`), `zenlm/zen6-nano` (`0.8B`/`2B`/`4B`/`9B`), and True Ternary `PTQ1_0` GGUF (`1.75 bpw`, GGML type `143`) quantized fresh from the canonical 16-bit BF16 master after BF16-teacher QAT recovery passes `hanzo-gate`. Sections §1–§8 below preserve the forensic byte-and-header audit of the initial archived repositories verbatim.

## Motivation

A reader choosing between the repositories needs the artifacts, not the cards: what each file
is, where it came from, what runs it, and which numbers carry a receipt. Cards and files can
disagree, and the file is the fact (HIP-0039 §3.5).

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

Every fact below is read from the Hugging Face API
(`https://huggingface.co/api/models/<id>?blobs=true`) and from the files at the revision in §1.
GGUF metadata is read from the file headers with HTTP range requests.

### §1 Repositories

| Checkpoint | Hugging Face @ revision | Bytes | Licence | Served SKU |
|:--|:--|--:|:--|:--|
| zen6 | `zenlm/zen6` @ `dd5027d2` | 25,794,103,573 | apache-2.0 | `zen6` |
| zen6-flash | `zenlm/zen6-flash` @ `9e3ba0b7` | 24,395,665,130 | apache-2.0 | `zen6-flash` |
| zen6-gguf | `zenlm/zen6-gguf` @ `0be8136a` | 24,395,664,735 | apache-2.0 | none |
| zen6-nano | `zenlm/zen6-nano` @ `07d3a593` | 15,809,101,177 | apache-2.0 | none |
| zen6-nano-9b, -4b, -2b | `zenlm/zen6-nano-9b` @ `2a62df6f`, `-4b` @ `3ca6341b`, `-2b` @ `e1652791` | 12,766,587,519; 7,200,532,180; 2,529,250,748 | apache-2.0 | none |
| zen6-mlx, zen6-nano-mlx, zen6-nano-{9b,4b,2b}-mlx | one repository each | 8,608,718,396 for `zen6-mlx`; about 3.6 GB for the nano builds | apache-2.0 | none |

GitHub has `zenlm/zen6` and `zenlm/zen6-flash`. They hold the card, plus a `training/` recipe
for zen6, and no weights.

### §2 zen6

The target model is a `Qwen3_5ForConditionalGeneration` (`model_type: qwen3_5`):

| Field | Value (`config.json`) |
|:--|:--|
| layers | 64: 48 `linear_attention` (Gated DeltaNet) and 16 `full_attention`, one full every 4 |
| hidden, intermediate | 5,120 and 17,408 |
| full attention | 24 query heads, 4 key/value heads, head dim 256, output gate |
| linear attention | 16 key heads and 48 value heads, head dim 128, conv kernel 4 |
| vocabulary | 248,320 |
| MTP | 1 layer |
| vision | 27-layer vision tower, hidden 1,152; image and video tokens; `language_model_only: false` |
| positions | 262,144 native; `rope_type: yarn`, `factor: 4.0` → 1,048,576; `rope_theta` 10,000,000; `partial_rotary_factor` 0.25; interleaved mRoPE |

Quantization is NVIDIA ModelOpt 0.47.0.dev0 `MIXED_PRECISION`:

- **NVFP4** (4-bit float weights and activations, group size 16) on 193 modules: every
  `gate_proj`, `up_proj` and `down_proj`, plus `lm_head`.
- **FP8** (8-bit float weights and activations) on 208 modules: every attention projection,
  linear and full.
- **KV cache:** FP8.
- **Unquantized:** MTP.

The weights are three safetensors shards holding 2,194 tensors and 21,921,428,072 bytes: 1,842
language-model tensors, 333 vision, 15 MTP and 4 `lm_head`.

The drafter is `dflash2/`: `DFlash2DraftModel` in bfloat16, 3,848,817,896 bytes.

| Field | Value (`dflash2/config.json`) |
|:--|:--|
| layers | 5, `sliding_attention`, window 2,048 |
| hidden | 5,120; 32 query heads, 8 key/value heads |
| `block_size` | 8 |
| `target_layer_ids` | 5, 19, 33, 47, 61 |
| positions | 262,144, `rope_type: default` |

### §3 zen6-flash and zen6-gguf

`zen6-flash` and `zen6-gguf` hold the same six GGUF files, `zen6-27b-*`, plus `LICENSE`,
`NOTICE`, `SHA256SUMS`, `chat_template.jinja` and `eval_report.json` in `zen6-flash`.

| File | Bytes |
|:--|--:|
| `zen6-27b-PQ2_0.gguf` | 7,206,169,120 |
| `zen6-27b-PTQ1_0.gguf` | 5,946,649,120 |
| `zen6-27b-Q2_0.gguf` | 7,626,009,120 |
| `zen6-27b-mmproj-Q8_0.gguf` | 629,247,168 |
| `zen6-27b-mmproj-BF16.gguf` | 931,146,048 |
| `zen6-27b-DFlash2-Q8_0.gguf` | 2,056,415,360 |

The PQ2_0 GGUF header gives:

| Field | Value (PQ2_0 GGUF header) |
|:--|:--|
| `general.architecture` | `qwen35` |
| blocks | 64, one full-attention block every 4 |
| embedding, FFN | 5,120 and 17,408 |
| attention | 24 heads, 4 key/value heads, key and value length 256 |
| context | 262,144 |
| transform | a Walsh–Hadamard pre-rotation over the ternary weights, block 1,024, recorded under `prism.hadamard.*` |

A loader MUST implement the custom ternary GGML type and apply the recorded Hadamard transform
before these weights mean anything.

`eval_report.json` records the fine-tune: 24 steps, cross-entropy 2.32 to 0.96, a mean of 0.39%
of ternary weights updated (at most 0.89% in one layer). It carries four generation samples
(identity, tool call, persona) and no benchmark score.

### §4 zen6-nano

`zen6-nano` holds the 2B, 4B and 9B tiers as PQ2_0, PTQ1_0 and Q2_0 GGUF; the 9B and 4B tiers
add an MTP build, and every tier a DFlash 2 drafter or a projector. Each tier is also a repository
of its own, with an MLX build. `eval_report.json` records a 28-step fine-tune of the 9B tier,
cross-entropy 3.53 to 0.10, a mean of 0.88% of ternary weights updated. No card names the
upstream the nano weights were fine-tuned from, and this HIP does not assert one.

### §5 Provenance

Files match their upstream when the LFS SHA-256 or git blob id is equal, against each upstream's
file listing from the same API.

| Checkpoint | Upstream | What matches | What differs |
|:--|:--|:--|:--|
| zen6 | `RadixArk/Qwen3.8-27B-NVFP4` (base `Qwen/Qwen3.8-27B` @ `e13a4f0e`) | every file except two: all shards, the index, the tokenizer files, the chat template, and the conversion, audit and qualification receipts | `config.json`, in three fields (below); the README; no `LICENSE`, which the upstream ships |
| zen6 | `incoai/Qwen3.8-27B-DFlash2` | `config.json` and `model.safetensors`, placed under `dflash2/` | none |
| zen6-flash | `prism-ml/Ternary-Bonsai-2-27B-gguf` (base `Qwen/Qwen3.8-27B`), `ProCreations/Ternary-Bonsai-2-27B-DFlash2` | none of the six GGUF files | all six, each by hash. Each is the upstream's size plus 192 bytes (the drafter plus 256), a rewritten header. The three weight files also carry the fine-tune of §3; the projectors and drafter are not claimed to |
| zen6-nano | not declared | | |

The three fields that differ in zen6's `config.json`, all under `text_config.rope_parameters`:

- `rope_type`: `default` → `yarn`
- `factor`: absent → `4.0`
- `original_max_position_embeddings`: absent → `262144`

zen6 descends from Qwen3.8, and zen6-flash from the same base, so both meet HIP-0039 §3.3. The
zen6-nano repositories name no base.

### §6 Measured

The only benchmark receipt in any Zen6 repository is zen6's `qualification.json` with its
`qualification-criteria.json`. Both are byte-identical to the upstream's.

| Field | Value |
|:--|:--|
| task | GSM8K, 1,283 correct of 1,319 = 0.9727, against a gate of 0.965 |
| failures | 0 empty generations, 0 truncations, 0 request errors |
| harness | `sgl-eval` @ `6690895` |
| server | SGLang @ `2948168` |
| hardware | 4 × NVIDIA GB300, tensor parallel 4 |
| KV cache | FP8 E4M3; scales not calibrated, so they default to 1.0 |
| speculation | NEXTN on the MTP head, resolved as EAGLE; final acceptance length 2.775 |
| sampling | thinking on, temperature 1.0, top-p 0.95, top-k 20 |

**What the receipt covers.** It measures the upstream checkpoint with its upstream config. No
receipt covers the YaRN edit, any context above 262,144, or the DFlash 2 drafter.

**Unmeasured claims.** The cards' throughput tables, DFlash 2 speedups, retention percentages and
benchmark comparisons carry no receipt. This HIP relies on none of them.

**Serving.** The live SKUs `zen6`, `zen6-coder`, `zen6-flash` and `zen6-max` report a
1,048,576-token window on `/v1/models`. Under HIP-0039 §2.3, that window is the SKU's contract
and says nothing about these files.

**zen6-flash and zen6-nano.** Neither repository holds a benchmark receipt. The only figures are
the fine-tune loss and updated-weight fractions in `eval_report.json` (§3, §4).

### §7 Runtimes

The upstream receipt names only one runtime for these weights: SGLang @ `2948168` running zen6
(§6).

`hanzoai/engine` @ `d25f18e` contains:

- a `qwen4exp` model (`hanzo-engine/src/models/qwen4exp.rs` and `quantized_qwen4exp.rs`);
- a `--dflash <dir>` draft option;
- an `--mtp-model` option.

The zen6-flash and zen6-nano cards say `PQ2_0`, `PTQ1_0` and `Q2_0` run on `hanzo-engine`.
Whether it loads any of these checkpoints is not measured here.

### §8 Defects

Against the revisions in §1. A card fix is a new revision of that repository, and §1 moves with
it.

1. **Licence files.** zen6 carries no `LICENSE` or `NOTICE`, which HIP-0039 §3.2 requires; its
   upstream ships a `LICENSE`. zen6-flash, zen6-gguf and the nano repositories carry both.
2. **`base_model`.** zen6-flash, zen6-gguf, zen6-mlx and all eight nano repositories declare none
   (HIP-0039 §3.1).
3. **Duplicate.** `zen6-gguf` is `zen6-flash`'s weights under another name; two repositories
   hold one artifact.
4. **Not HIP-0039 §3.4.** zen6's card does not say it is a re-host. zen6-flash's card says
   "post-trained", and the record behind that is a 24-step fine-tune of under 1% of the weights.
5. **Commands that cannot run.** The `hanzo-engine serve` commands on the zen6 card pass
   `--context-window`, `--kv-cache-quant` and `--mtp`. The engine at `d25f18e` defines none of
   them.

## Rationale

- **Why re-host.** It puts a current checkpoint under the Zen name the day upstream publishes
  one, with no training cost. Its price is that zen6 is exactly as good as its upstream, and the
  card has to say so (HIP-0039 §3.4). The flash and nano tiers go one step further, a small
  fine-tune, and carry no benchmark receipt for it.
- **Why the files are the specification.** `config.json`, the GGUF headers and LFS hashes are
  what a runtime reads and what a reader can re-check. Card prose is neither.
- **Why the defects are listed here.** A HIP that repeated the cards would carry their errors.
  One that silently corrected them would hide that the published cards are wrong. Listing the
  defects lets each be fixed, then dropped from §8.

## Security Considerations

- **Pin revisions.** A loader SHOULD pin the revision in §1, or its successor, and check LFS
  SHA-256 against the upstream (§5).
- **zen6-flash `SHA256SUMS`.** It lists every file the repository ships, and each GGUF digest
  equals its LFS object id. Check it after download.
- **YaRN beyond the receipt.** The zen6 YaRN edit takes the model outside its measured regime. A
  runtime that applies YaRN statically scales every position, including the short prompts the
  receipt measured. A deployment that relies on either long context or short-prompt accuracy MUST
  measure its own.
- **Uncalibrated KV cache.** The FP8 KV cache ran with uncalibrated scales, and the qualification
  record says so. This affects accuracy, not isolation.
- **Custom tensor types.** zen6-flash stores weights as GGML type 142 behind a Hadamard
  transform. Only a runtime that implements that type decodes them; any other loader MUST refuse
  the file rather than guess.
- **Remote code.** No Zen6 repository ships Python, and none carries the `custom_code` tag.

## References

- HIP-0039 Zen; HIP-0043 inference engine; HIP-0510 Enso router; HIP-0511 model families.
- https://huggingface.co/zenlm/zen6 · https://huggingface.co/zenlm/zen6-flash ·
  https://huggingface.co/zenlm/zen6-nano
- Upstreams: `RadixArk/Qwen3.8-27B-NVFP4`, `incoai/Qwen3.8-27B-DFlash2`,
  `prism-ml/Ternary-Bonsai-2-27B-gguf`, `ProCreations/Ternary-Bonsai-2-27B-DFlash2`.
- https://factory.hanzo.ai/zenlm/zen6 · https://factory.hanzo.ai/zenlm/zen6-flash
- [Zen 6: Hybrid Attention-State-Space Architecture, Nano Edge Inference, and Cyber Specialization](https://papers.hanzo.ai/pdfs/zen6.pdf) (2026-11-20, Hanzo Research Paper)
- [Zen 6 Nano and Zen 6: Hadamard-Rotated 1.58-Bit Ternary Post-Training and Multi-Runtime Open Weights](https://papers.hanzo.ai/pdfs/zen6-ternary-qat.pdf) (2026-11-15, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
