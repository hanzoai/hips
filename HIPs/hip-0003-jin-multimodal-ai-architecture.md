---
hip: "0003"
title: Jin — Predictive Latent State and Bounded One-Step Dynamics
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2025-01-09
updated: 2026-12-16
requires: HIP-0039
---

# HIP-0003: Jin — Predictive Latent State and Bounded One-Step Dynamics

## Abstract

Jin is the first model in Hanzo's intelligence stack (HIP-0511). **Jin 2** (`jin-2`) projects
frozen, versioned multi-view observations into one coordinate-bound latent space and predicts,
one step ahead, how a candidate action moves that state. It hands the result as typed,
uncalibrated evidence to **Enso**, **Kai** and **Zen**, and is the dynamics model under
**Sekai**'s simulation-only planner. Jin 2 emits no text and executes nothing.

```text
z(t+1) = z(t) + Ws·z(t) + Wa·a(t) + b        one step, action-conditioned, linear and additive
```

What is public, in `hanzoai/jin` (MIT): seven JSON Schemas, Python and TypeScript SDK helpers,
runnable examples, the model card, one sanitized benchmark receipt and the white paper. What is
not: the fitted weights, the training and fitting code and the native runtime. The model card
declares the model proprietary. Every evaluated bundle is a development artifact,
`qualification: "not_qualified"`.

**Jin 1** is the earlier I-JEPA and Saccade-JEPA image-representation research. Its code is a
third party's MIT work, and no Jin 1 weights are published.

This HIP is Draft. It records what Jin is and what it is not, fixes the invariants every Jin
output carries, and states what must hold before Jin 2 is a served model (§6).

## Motivation

`hanzoai/jin` is public and carries Jin 2. Three things need saying precisely, because a
reader can take each for something it is not:

- **Jin 2 is not a callable model.** Nothing named `jin` is in `GET /v1/models` or
  `GET /v1/openapi.json`. The public SDK calls Kai and Zen, never Jin.
- **The numbers are development numbers.** They come from small corpora, are tagged
  `development`, and the model card says a static closed-form baseline beats the learned head on
  static retrieval. They are not a claim of improvement.
- **The older papers carry numbers with no receipt.** `hanzoai/papers` `hanzo-jin/` and
  `hanzo-jin-architecture/` report 82.1% zero-shot ImageNet accuracy for an architecture of
  which no checkpoint or harness exists.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### §1 What exists

| Artifact | Where | Terms |
|:--|:--|:--|
| Schemas: `hanzo.jin.state.v1`, `hanzo.jin.ranking.v1`, `hanzo.jin.enso_advice.v1`, `hanzo.jin.zen_evidence.v1`, `hanzo.jin.action_proposal.v1`, `hanzo.sekai.plan.v1`, and the Kai decision request | `hanzoai/jin` `schemas/` | MIT |
| SDK helpers: types, validators, a client for `api.hanzo.ai` | `hanzoai/jin` `sdk/python`, `sdk/typescript` | MIT, no dependencies |
| Examples: curl, Python, TypeScript, Go, Rust | `hanzoai/jin` `examples/` | MIT; offline by default, `--live` needs a key |
| Model card | `hanzoai/jin` `MODEL_CARD.md` | declares `license: proprietary`, API-only |
| Benchmark receipt | `hanzoai/jin` `receipts/2026-12-15-open-science-jin-ablation.json` | sanitized aggregates |
| White paper | `hanzoai/jin` `papers/hanzo-jin-whitepaper.pdf` | |
| Jin 2 weights, fitting code, native runtime | not public | proprietary |
| Jin 1 code | the history of `hanzoai/jin` through `9f3d7d0e`; removed from the tree by `3f2c16de` | MIT, © 2023 LumenPallidium (the `jepa/` history is the upstream author's) |
| Jin weights of any version | Hugging Face `hanzoai/jin`, `zenlm/jin` | none; both answer 401 unauthenticated |

GitHub `zenlm/vjepa2` is a public fork of `facebookresearch/vjepa2`. It is not Jin.

### §2 Role

Jin 2 sits first in the stack's order, Jin, Enso, Kai, Zen, Sekai (HIP-0511 §1). It consumes
observations; every consumer keeps its own job.

| Consumer | What it receives | Surface |
|:--|:--|:--|
| Enso 1 (HIP-0510) | `hanzo.jin.enso_advice.v1`: auxiliary features, `route_override: false`, `calibration_status: "uncalibrated"` | an input to a separately fitted router; no endpoint of its own |
| Kai 2 (HIP-1332) | a typed choice request over the ranked candidates, with the reserved `__jin_abstain__` option | `POST /v1/decisions` |
| Zen 7 (HIP-0039) | `hanzo.jin.zen_evidence.v1`, at most 16,384 bytes, `evidence_kind: "unverified_prediction"` | `POST /v1/chat/completions`, as reference data |
| Sekai 1 (HIP-0007) | Jin 2 as the dynamics model of `hanzo.sekai.plan.v1`, simulation-only | none served |

### §3 Invariants

Every Jin output MUST:

1. **Say what its score is.** `score_semantics` is `latent_rmse_uncalibrated`: a distance in
   one checkpoint's basis, never a probability, a reachability proof or a value.
2. **Stay one step.** Serving is `horizon: 1`, at most 64 candidates, latent dimension at most
   4,096.
3. **Carry its provenance.** `model_id`, the artifact's `bundle_sha256`, `classification`
   (`development` or `qualified`) and `kind` (`observed` or `predicted`).
4. **Carry its scope.** `{org_id, project_id}` and a `data_policy`. A private artifact whose
   scope differs from the caller's MUST fail closed with `scope_mismatch`. A `development`
   artifact is denied unless the run explicitly permits it.
5. **Never authorize.** `execution_verified: false` on every ranking, proposal and plan. A Jin
   ranking MUST NOT be the only input to an action.
6. **Never override.** `route_override: false` on Enso advice.
7. **Never be a prompt.** Zen evidence MUST NOT be sent as a system prompt, MUST NOT be
   truncated silently, and is untrusted reference data.
8. **Always allow abstention.** A Kai request built from Jin evidence MUST carry
   `__jin_abstain__`, and a candidate MUST NOT claim that label.

### §4 What a surface may say

- A site, doc or catalog MAY present Jin 2 as a research preview and link the model card, the
  SDK and the schemas.
- It MUST NOT list `jin-2` as a model that can be called or downloaded, in `/v1/models`, in
  `/v1/openapi.json` or in a catalog, until §6 is met.
- It MUST NOT cite a Jin number without its receipt. A number from `hanzo-jin/` or
  `hanzo-jin-architecture/` has none.

Measured 2026-12-16: `/v1/models` lists no `jin*` id; `/v1/openapi.json` has no Jin path;
`hanzo.ai/jin` is titled "Jin 2", labelled "Research preview" and says "No model runs here";
`docs.hanzo.ai/docs/jin` answers 404.

### §5 Evidence

The receipt and model card report, on development bundles: a 32-dimensional latent from a frozen
384-dimension text encoder; 38,496 trainable head parameters on 1,754 real agent transitions,
cross-view recall at 1 of 3.01% against 0.30% chance, and dynamics error 0.2457 of the
persistence baseline on 332 held-out transitions; and a 20-case paired pilot against Zen 7 and
Kai 2. The same card records that a closed-form orthogonal alignment beats the learned head on
static retrieval (7.23% against 3.01%), and that a nonlinear predictor trails the linear one on
ranking. These figures are the card's, with its receipt; this HIP adds none.

### §6 Release contract

This HIP moves to Final only when all of the following hold:

1. **Qualified bundle.** A bundle with `classification: "qualified"`, calibrated against a
   shadow-routing gate that is itself public as a receipt.
2. **A served surface.** `jin-2`, or the operation that exposes it, is listed in
   `/v1/models` or `/v1/openapi.json` under `/v1/`, with its terms.
3. **Terms stated.** If weights are published, the release meets HIP-0039 §3 items 1, 2, 4, 5
   and 6, in safetensors (a pickled checkpoint runs code when loaded). If they are not, the card
   says the model is API-only and this HIP says what the caller is promised.
4. **Resolvable contracts.** Each schema's `$id` resolves. Measured 2026-12-16: the `$id` host
   `schemas.hanzo.ai` answers 404.
5. **Rewrite.** This HIP is amended to the modalities and objective the released model has. The
   model card states text and structured records only; visual encoders, nonlinear predictors and
   longer plans are proposed.

## Rationale

- **Why a HIP for a research preview.** HIP-0019 and hanzo.ai cite Jin, and numbers are never
  reused. The accurate target for those references is a Draft that says what is public and what
  is not.
- **Why the order puts Jin first.** Jin reads state and the others act on it: Enso routes,
  Kai decides, Zen generates, Sekai plans. A prediction is evidence for each, never a verdict.
- **Why uncalibrated and one step.** A latent distance is not a feasibility proof. The card's own
  offline short-hops planner exists because multi-step latent proximity is not.
- **Why Draft and not Final.** Final means the thing exists in code. The contracts do; the
  model does not yet meet §6.

## Security Considerations

- **Evidence is untrusted input.** A prediction reaches Zen as data a tool returned. Putting it
  in a system prompt would let a poisoned state steer the model, so §3 item 7 forbids it.
- **Tenant isolation.** A latent vector can leak what it encodes. Scope and `data_policy` travel
  with every artifact, and a mismatch fails closed rather than falling back to a default.
- **Authority.** A ranking that looks decisive is still a distance. `execution_verified: false`
  and `__jin_abstain__` keep it from being read as permission.
- **Attribution.** The Jin 1 code is MIT. Any redistribution MUST keep the upstream copyright
  notice, and the `hanzoai/jin` `LICENSE` does.
- **Claims without receipts.** The papers' 82.1% figure has no checkpoint behind it. §4 is the
  control, and is checked by fetching the surfaces it names.

## References

- HIP-0007 active inference, Sekai; HIP-0019 tensor operations; HIP-0039 Zen; HIP-0510 Enso;
  HIP-0511 model families; HIP-1332 Kai.
- https://factory.hanzo.ai/hanzoai/jin: `README.md`, `MODEL_CARD.md`, `schemas/`, `sdk/`,
  `receipts/2026-12-15-open-science-jin-ablation.json`, `papers/hanzo-jin-whitepaper.pdf`.
- Jin 1 upstream: https://github.com/LumenPallidium/jepa (MIT).
- I-JEPA: https://arxiv.org/abs/2301.08243
- [Jin 2: Predictive Latent World-Model State and Bounded One-Step Dynamics](https://papers.hanzo.ai/pdfs/hanzo-jin.pdf) (2026-12-15, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
