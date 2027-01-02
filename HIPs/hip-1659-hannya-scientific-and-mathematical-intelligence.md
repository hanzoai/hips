---
hip: 1659
title: "Hannya (般若) — Scientific and Mathematical Intelligence, Continual Learning, and Verifiable RLVR"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
type: Standards Track
category: Core
status: Draft
implementation-rust: none
created: 2027-01-02
requires: HIP-0039, HIP-0311, HIP-0511, HIP-1403, HIP-1488, HIP-1491, HIP-1511, HIP-1518, HIP-1519, HIP-1520, HIP-1521
---

# HIP-1659: Hannya (般若) — Scientific and Mathematical Intelligence, Continual Learning, and Verifiable RLVR

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1659` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Mathematical Commons:** Zoo Labs Foundation (`https://zips.zoo.ngo`, `ZIP-0903..0909`)
> - **Factory Research Lane & Repository:** `zen8-hannya` · `hanzoai/hannya` (`git@git.hanzo.zt:hanzoai/hannya.git`, dual `Apache-2.0 OR MIT`)
> - **Verification Substrate:** `hanzoai/proofs@534c4ecf6b` (Lean 4.14.0 + Z3 5.5.0, [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md)) · `hanzoai/gen@97065110fa` ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md))
> - **Unified Zen 8 Stack:** **Sho** perceives (under **Jin**, [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md)) · **Enso** routes ([HIP-0510](./hip-0510-enso-learned-router.md)) · **HMEM** remembers ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) · **Jin** reasons ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) · **Hannya** specializes in scientific & mathematical intelligence (`HIP-1659`) · **Kai** decides ([HIP-1332](./hip-1332-kai-the-decision-model.md)) · **Koan** accelerates generation ([HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md)) · **Satori** learns ([HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)) · **Koku** provides shared global KV & memory infrastructure ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) · **Sekai** models the world ([HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md)) · **Zen** unifies them ([HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md))

## Abstract

This specification defines **Hannya** (般若, *transcendent wisdom*), the **scientific and mathematical intelligence specialization curriculum, continual-pretraining replay contract, multi-teacher verifiable SFT pipeline, and staged long-context Reinforcement Learning with Verifiable Rewards (RLVR)** standard for **Zen 8** ([HIP-1491](./hip-1491-zen8-neural-moe.md)).

Hannya specializes Zen 8 checkpoints for formal mathematics, theoretical physics, computational chemistry, algorithmic synthesis, and quantitative scientific reasoning **without catastrophic forgetting of general capabilities and without runaway reasoning-token bloat**, through four normative stages:

1. **Continual Scientific Pretraining with 20% General Replay (§1):** Domain-curated scientific, formal-proof, symbolic-math, and reproducible code corpora interleaved with a mandatory **>= 20% general capability replay floor** and strict cryptographic decontamination against sealed holdouts.
2. **Multi-Teacher Verifiable Reasoning SFT (§2):** Diverse teacher solution trajectories filtered strictly through machine-checkable verifiers (Lean 4.14.0, Z3 5.5.0, symbolic algebra, and numeric equivalence harnesses) so only verified derivations enter BF16 supervised fine-tuning.
3. **Staged 32K -> 64K Context RLVR with Formal & Numeric Verifiers (§3):** Two-stage on-policy reinforcement learning expanding active reasoning horizon from `32,768` tokens to `65,536` tokens against deterministic clean-room verifiers ([HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md), [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md)).
4. **Length-Budget Control & Anti-Runaway Regularization (§4):** Explicit token-budget conditioning, diminishing-return length penalties, and calibrated early stopping to prevent degenerate repetitive chains of thought while preserving deep multi-step proof search.

### Epistemic Discipline and Operational Status (HIP-0311 / HIP-0511)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-0511](./hip-0511-model-families.md), Hannya distinguishes verified formal verification infrastructure from unexecuted training runs:

| Layer / Obligation | Anchor | Status | Exact Scope and Caveats |
| :--- | :--- | :--- | :--- |
| **Pinned Clean-Room Verifiers** | `hanzoai/proofs@534c4ecf6b` (Lean 4.14.0 / Z3 5.5.0) · [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) | **Complete (M0 baseline)** | Deterministic, isolated formal checking kernels with strict transitive `{propext, Quot.sound}` allowlist and `ML-DSA-65` signed receipts. |
| **Statistical Evaluation Harness** | `hanzoai/gen@97065110fa` · [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) | **Complete (M2 baseline)** | Exact `2^n` paired sign-flip permutation + Holm-Bonferroni (`n >= 12` confirmatory gate) and strict `weight_only` vs `adaptive_zen8` separation. |
| **Hannya Continual Pretraining, SFT & RLVR Checkpoints** | `hanzoai/hannya` | **OPEN (not claimed)** | Empirical training runs, formal-proof pass rates, and SEI/HII scientific benchmark improvements remain open falsifiable obligations pending signed Science Ledger receipts. |

## Motivation

General-purpose language models frequently hallucinate algebraic manipulations, abuse proof tactics, or collapse into endless repetitive reasoning loops on frontier scientific problems:

1. **Catastrophic Forgetting Under Naive Domain Fine-Tuning:** Specializing a sparse MoE solely on mathematics and scientific corpora degrades general instruction following, tool calling, and software engineering unless guarded by an explicit general replay floor (`>= 20%`) and multi-domain retention gates.
2. **Unverified Synthetic Chains Poison SFT:** Training on unverified teacher rationales teaches models plausible-sounding fallacies. Requiring independent formal or numeric verification for every SFT trace ensures ground-truth correctness.
3. **Horizon Cliff Between 32K and 64K Proofs:** Frontier Olympiad, formal Lean 4 synthesis, and multi-lemma derivations frequently require `20K–55K` reasoning tokens, yet naive long-context RL suffers reward sparsity and variance explosion unless staged from `32K` to `64K` with curriculum difficulty progression.
4. **Runaway Reasoning Loops:** Unconstrained outcome-only RL induces verbose circular self-checks that waste inference compute and hit context truncation. Explicit length-budget controls teach calibrated compute allocation proportional to problem hardness.

```text
Base Canonical BF16 Zen 8 Checkpoint
   |
   v
[Stage 1: Continual Scientific Pretraining]
   80% Curated Science / Formal Math / Symbolic Code
 + 20% General Capability Replay Floor (mandatory)
 + Decontamination Proof (`decontam_proof_sha256`)
   |
   v
[Stage 2: Multi-Teacher Verifiable Reasoning SFT]
   Diverse Teacher Traces ---> Clean-Room Verifiers (Lean 4 / Z3 / CAS / Numeric)
                          ---> Only Verified Traces Retained -> BF16 SFT
   |
   v
[Stage 3A: 32K Context RLVR]  ---> [Stage 3B: 64K Context RLVR]
   Deterministic Verifier Rewards + Length-Budget Control + KL Anchor
   |
   v
[Stage 4: Sealed-Holdout Qualification (HIP-0311 / HIP-1521)]
   Confirmatory Paired Eval (n >= 12) + General Retention Floor + Science Ledger Receipt
```

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

### 1. Stage 1 — Continual Scientific Pretraining with 20% Replay

1. **Corpus Composition:** Scientific continual pretraining mixtures MUST contain domain-curated peer-reviewed scientific literature, formal proof corpora (Lean 4, SMT-LIB2, Isabelle/Rocq structured theorems), symbolic computation traces, and verified numerical simulation code, combined with **at least 20.0% general replay tokens** sampled from the base model's general instruction, code, and natural-language pretraining distribution.
2. **Cryptographic Decontamination Gate:** Before Stage 1 begins, the data pipeline MUST execute exact and fuzzy $n$-gram / semantic decontamination against all sealed holdout benchmark manifests ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) and emit a signed `decontam_proof_sha256` receipt to `/v1/science`.
3. **BF16 Master Preservation:** All Stage 1 updates MUST operate in canonical 16-bit BF16 master precision per [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md); low-bit quantization MAY occur only after all post-training stages clear `hanzo-gate`.

### 2. Stage 2 — Multi-Teacher Verifiable Reasoning SFT

1. **Multi-Teacher Trajectory Diversity:** Candidate reasoning traces SHOULD be collected from diverse teacher policies and formal proof searchers (including `gen satori` operator rollouts per [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)) to avoid stylistic monoculture and brittle tactic collapse.
2. **Mandatory Verifier Filter (Zero Unverified Traces):** Every SFT example MUST pass at least one deterministic machine verifier before inclusion:
   - **Formal Proofs:** Type-checked cleanly by pinned `Lean 4.14.0` (with zero `sorry`, zero custom axioms outside `{propext, Quot.sound}`) or `Z3 5.5.0` under [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md).
   - **Symbolic & Exact Mathematics:** Verified via canonical symbolic equivalence (exact rational/algebraic normalization and randomized multi-point substitution checks).
   - **Numerical & Scientific Computation:** Executed in an unprivileged network-isolated sandbox verifying physical unit consistency, conservation laws, and tolerance-bounded numerical outputs.
3. **Negative-Diagnostic Curriculum:** Kernel-rejected proof attempts MAY be included ONLY as explicitly tagged error-recovery / counterexample-refutation pairs (`OBS-01..08`, [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) §1.2), never as positive target solutions.

### 3. Stage 3 — Staged 32K -> 64K Context RLVR

On-policy Reinforcement Learning with Verifiable Rewards (RLVR) MUST execute in two explicit horizon stages over clean-room verifier sandboxes ([HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md)):

1. **Stage 3A (`32,768`-Token Horizon):** Optimize on medium-to-hard verifiable math, formal theorem proving, and scientific synthesis tasks with maximum generation horizon $L_{\max} = 32{,}768$ tokens until validation pass@1 and verifier formatting stability plateau.
2. **Stage 3B (`65,536`-Token Horizon):** Resume from the verified Stage 3A checkpoint, expanding maximum generation horizon to $L_{\max} = 65{,}536$ tokens on frontier multi-lemma proofs, hard research-level derivations, and long-horizon scientific code synthesis, backed by **Koku** shared global KV ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) for memory-bounded rollout throughput.
3. **Verifier Isolation & Reward Integrity:** Verifier rewards MUST be computed strictly out-of-process inside network-isolated sandboxes with zero reward-model proxy shortcuts. Binary/graded verifier outcomes MUST follow:
   $$R(y) = R_{\text{verify}}(y) - \lambda_{\text{len}} \cdot P_{\text{budget}}(|y|, B_{\text{target}}) - \lambda_{\text{rep}} \cdot P_{\text{loop}}(y)$$
   where $R_{\text{verify}}(y) \in \{0, 1\}$ (or formal sub-goal graded score strictly bounded below full verification), $P_{\text{budget}}$ enforces length-budget compliance (§4), and $P_{\text{loop}}$ penalizes degenerate $n$-gram repetition cycles.

### 4. Length-Budget Control Against Runaway Reasoning

Conforming Hannya checkpoints MUST implement explicit length-budget control to prevent runaway chain-of-thought inflation:

1. **Budget-Conditioned Prompts & Soft-Cap Penalty:** Training rollouts sample target token budgets $B_{\text{target}} \in \{4\text{K}, 8\text{K}, 16\text{K}, 32\text{K}, 64\text{K}\}$. Outputs exceeding $B_{\text{target}}$ incur a smooth monotonic penalty $P_{\text{budget}}$ that saturates to `0` net reward at hard truncation $L_{\max}$, eliminating incentives to ramble into context cutoff.
2. **Repetition & Entropy Circuit Breaker:** During both RLVR rollouts and inference serving, a deterministic repetition detector flags repeating reasoning spans (`k >= 3` identical block cycles) and triggers calibrated summary termination or **Kai** epistemic escalation ([HIP-1332](./hip-1332-kai-the-decision-model.md)).
3. **Efficiency Pareto Reporting:** Every Hannya evaluation receipt MUST report both accuracy (`pass@1`, `pass@k`) and median/p95 reasoning tokens consumed per solved task, enabling direct Pareto comparison against base Zen 8 checkpoints.

### 5. Qualification and Verification Gates

Before a Hannya checkpoint is promoted to Research Preview or release:

1. **Confirmatory Paired Scientific Gain:** Paired `n >= 12` confirmatory evaluation ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) on sealed formal-math (Lean 4 / Z3), quantitative science, and reasoning suites with exact sign-flip permutation and Holm-Bonferroni correction.
2. **General Retention Floor:** Zero statistically significant regression beyond pre-registered tolerance on general coding, instruction following, and safety benchmarks (validating the 20% replay contract).
3. **Runaway-Token Ceiling:** Truncation rate (`|y| == L_max`) on sealed holdouts MUST remain strictly below pre-registered threshold (`<= 5%` at 64K horizon) with zero verifier-bypass hacks.
4. **Weight-Only vs. Adaptive Separation:** Evaluation receipts MUST tag `weight_only` vs. `adaptive_zen8` strictly and anchor all digests to `/v1/science`.

## Rationale

- **Why 20% general replay during continual scientific pretraining:** Empirical continual learning studies demonstrate that replay floors near 20% preserve broad MoE expert routing diversity and prevent router collapse onto narrow mathematical token distributions.
- **Why stage RLVR from 32K to 64K rather than starting at 64K:** Starting at 32K establishes dense verifiable reward signal and crisp proof structure before paying the rollout compute cost of 64K horizons, dramatically stabilizing advantage estimation.
- **Why treat length-budget control as a first-class normative requirement:** Frontier reasoning models trained with outcome-only RL frequently inflate output length 3x–5x for marginal accuracy gains; explicit budget conditioning preserves both latency SLOs and context headroom.

## Security Considerations

1. **Sandbox Containment of Scientific Code & Proof Verifiers:** All Lean 4, Z3, CAS, and numeric simulation verifiers executed during SFT filtering and RLVR rollouts MUST run inside unprivileged, ephemeral, network-isolated microVMs with strict CPU, memory, and wall-clock caps ([HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md), [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md)).
2. **Anti-Reward-Hacking Kernel Guards:** Lean 4 checking MUST enforce `--strict-satori` axiom allowlists (`{propext, Quot.sound}` only) and reject `sorry`, `axiom`, `native_decide`, or metaprogramming kernel-bypass tricks automatically.
3. **Dual-Use Bio/Chem/Cyber Screening:** Scientific continual pretraining corpora and RLVR task pools MUST pass Nio policy screening ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)) before ingestion to exclude hazardous dual-use synthesis protocols.

## References

- [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) — Jin: Predictive Latent State and Bounded One-Step Dynamics
- [HIP-0039](./hip-0039-zen-model-architecture.md) — Zen Model Architecture
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and RSI Index (`RSI-I v1.0`)
- [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md) — Satori-1 Recursive Latent Architecture
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso Learned Router
- [HIP-0511](./hip-0511-model-families.md) — Model Families
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai: The Decision Model
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) — Hanzo Continuous Learning Architecture
- [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) — Programmable Memory Banks (`.hmem`) and Marketplace
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8: Neural Mixture of Experts (Neural MoE) Architecture
- [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) — Nio Deterministic Policy Guard
- [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) — HMEM Pure-PQ Provenance, Verbatim Quote Gate, and MIF 1.0
- [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md) — Satori: Unified Cognitive Architecture Interface
- [HIP-1511](./hip-1511-safe-public-rlvr-mining-and-poai-merkle-settlement.md) — Safe Public RLVR Mining and PoAI Merkle Settlement Protocol
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence
- [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) — `proofs.hanzo.ai` Multi-Prover Verification Pipeline, Federated Witness Assembly, and Kai Epistemic Acceptance Boundary
- [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) — Witnessed ML Engine and Five-Family Model Runtime Architecture
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites and Science Ledger Receipts
- [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) — Koku: Shared Global KV Cache, Dual-Subspace Adapters, and Long-Context Memory Infrastructure
- [HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md) — Koan: Block-Diffusion Parallel Drafting and Autoregressive Verification
- [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md) — Sho: Full-Duplex Multimodal Perception for Jin
- [HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md) — Sekai: Predictive and Generative World Models

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
