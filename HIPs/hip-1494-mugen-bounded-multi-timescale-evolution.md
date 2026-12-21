---
hip: 1494
title: "Mugen — Bounded Multi-Timescale Evolution, External Stage-Gate Verification, and Deterministic Rollback"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-21
requires: HIP-0005, HIP-0043, HIP-0129, HIP-0200, HIP-0210, HIP-1332, HIP-1401, HIP-1403, HIP-1488, HIP-1491, HIP-1492, HIP-1493
---

# HIP-1494: Mugen — Bounded Multi-Timescale Evolution, External Stage-Gate Verification, and Deterministic Rollback

## Abstract

This proposal specifies **Mugen**, Hanzo AI's bounded, reversible, independently verified multi-timescale evolution architecture and external stage-gate verification protocol. Mugen organizes continuous system improvement across six distinct timescales — from sub-second in-pass adaptation to hardware-level runtime co-optimization — inside a strict six-stage closed loop (`Observe -> Propose -> Isolate -> Multi-Objective Eval -> Independent Validation -> Signed Atomic Consolidation & Rollback`).

Mugen enforces a hard architectural separation between **proposal** and **promotion**: the open-source Rust harness **`hanzoai/gen`** (`gen solve`, `gen gate`, `gen memory`) stays clean and standalone without embedding proprietary recursive self-improvement (RSI) internals, public **`hanzoai/mugen`** serves as educational overview and conceptual stage-gate contracts, and the private enterprise **Mugen** runtime composes `hanzoai/gen` with Hanzo AI's private RSI engine (`mugen = gen + rsi`, covering evolutionary genetics, multi-island quality-diversity, joint genome co-evolution, and sealed-holdout evaluation) to release qualified weights and artifacts cleanly as they pass external gates. Every transition is evaluated externally through **`gen gate`** (`hanzoai/gen`) and cleared for production promotion exclusively under non-bypassable **Nio** constitutional invariants ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)) with paired statistical significance and deterministic one-command rollback. This specification defines the public stage-gate protocol, repository taxonomy, statistical promotion criteria, and honest operational status: `gen gate` verification primitives are shipped in `hanzoai/gen`, while autonomous multi-timescale Mugen loops remain **Private Enterprise Alpha / Selected Researcher Access Only** with zero AGI claims and zero unverified held-out self-improvement gains claimed.

## Motivation

Iterative self-improvement loops without hard external containment fail in four predictable ways:

1. **Timescale conflation**: Mixing ephemeral session adaptations with durable weight updates or routing topology changes causes noisy transient discoveries to corrupt long-term general capabilities.
2. **Evaluator contamination (Goodhart's Law / reward hacking)**: Allowing a candidate proposer to read sealed evaluation splits, tune its own scoring rubric, or promote itself directly produces inflated proxy scores alongside real-world regressions.
3. **Irreversible drift**: Promoting incremental mutations without cryptographic snapshots, retention floors, and atomic rollback makes production degradation slow to detect and costly to undo.
4. **Unbounded compute burn**: Unbudgeted evolutionary search consumes GPU capacity without accounting for verified held-out intelligence gained per dollar, GPU-hour, and iteration.

HIP-1494 establishes the normative multi-timescale structure, external verification boundary (`gen gate`), statistical promotion rules, and Nio safety invariants governing Mugen.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Canonical Repository and Surface Taxonomy

All specifications, tooling, and documentation referencing Hanzo's evolution and recursive-improvement stack MUST preserve the following canonical repository boundaries:

| Repository | Visibility | Canonical Role |
| :--- | :--- | :--- |
| `hanzoai/ml` | Public (OSS) | **Hanzo ML** native tensor, active-inference, and kernel library |
| `hanzoai/engine` | Public (OSS) | **Hanzo Engine** multi-backend inference, MVCC overlay, and QSA/TTT serving runtime |
| `hanzoai/gen` | Public (OSS) | Standalone Rust agent, evaluation, and memory harness (`gen solve`, `gen gate`, `gen memory`); embeds zero proprietary RSI internals |
| `hanzoai/mugen` | Public (MIT) | Educational overview, public concepts, and multi-language stage-gate examples only |
| `hanzoai/zoo` | Public (OSS) | Zoo open research network tooling and community-participatory memory/model infrastructure |
| Private RSI Engine & Mugen Runtime (`mugen = gen + rsi`) | Private (Hanzo AI) | Private recursive self-improvement engine (evolutionary genetics, multi-island QD, joint genome co-evolution, sealed-holdout evaluation) composed with open `hanzoai/gen` on the backend; internal pipelines stay private while releasing qualified artifacts as they pass gates |

Legacy or informal names MUST NOT appear in new specifications, schemas, or API routes.

### §2 Six Learning Timescales

Mugen separates adaptation into six explicit timescales; faster timescales MUST NOT silently mutate slower timescales without passing the destination tier's verification and consent gates ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), [HIP-1491](./hip-1491-zen8-neural-moe.md)):

| # | Timescale | Horizon | Mechanism | Rollback Unit |
| :--- | :--- | :--- | :--- | :--- |
| **01** | **Immediate** | Milliseconds (per step) | In-pass adaptive depth, QSA selection, retrieval focus | Ephemeral turn buffer (zeroized) |
| **02** | **Session** | Minutes to hours | Working-memory synthesis & session-scoped fast weights (`RequestMemoryScope`) | MVCC `overlay_rev` zeroization on exit |
| **03** | **Continuous** | Hours to days | Verification-gated `.mem` / `.hmem` consolidation with verbatim quote gate ([HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) | Signed `.mem` revert commit / `.hmempkg` |
| **04** | **Evolutionary** | Days to weeks | Multi-objective candidate search (curricula, prompts, sparse adapters, solver heuristics) inside air-gapped sandboxes | Versioned candidate artifact quarantine |
| **05** | **Architectural** | Weeks | Controlled refinement of MoE routing policies, memory controllers, and compute allocation | Pinned controller manifest + checkpoint SHA-256 |
| **06** | **Infrastructure** | Continuous | Hardware-specific kernel, quantization, and scheduler co-optimization across CUDA, Metal, ROCm, and Vulkan on `Hanzo Engine` | Immutable binary build digest |

### §3 Six-Stage Closed Verification Loop

Every Mugen evolution cycle MUST execute six ordered stages with explicit budget bounds (`max_gpu_hours`, `max_usd_budget`, `max_iterations`, `wall_clock_deadline`):

```text
01 Observe (grounded telemetry & executable signals inside tenant boundary)
     |
     v
02 Propose (bounded candidate artifact: memory edit, routing update, adapter, or schedule)
     |
     v
03 Isolate (air-gapped sandbox; zero mutation of production weights, keys, or state)
     |
     v
04 Multi-Objective Eval (accuracy, retention floor, calibration, latency, cost, safety)
     |
     v
05 Independent Validation (external `gen gate` / locked Science harness unreachable by proposer)
     |
     v
06 Signed Atomic Consolidation & Rollback (Nio clearance + ML-DSA-65 receipt + atomic snapshot)
```

1. **Zero Self-Promotion**: The actor executing Stage 02 (`Propose`) MUST authenticate as an unprivileged `experimental-model` / `rsi` principal. It MUST NOT possess credentials to execute Stage 05 (`Independent Validation`) or Stage 06 (`Consolidation`).
2. **External Gate (`gen gate`)**: Stage 05 runs through an independently hosted verification harness (`gen gate` in `hanzoai/gen`, backed by [HIP-0129](./hip-0129-eval-the-judgment-plane.md) and [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) whose sealed evaluation splits, decontamination manifests, and grading code are cryptographically isolated from the proposer.
3. **Efficiency Metric**: Candidate ranking MUST report **verified held-out intelligence gained per dollar, GPU-hour, and iteration** alongside raw task scores; proxy volume or self-scored reward without held-out verification carries zero promotion weight.

### §4 Statistical Promotion and Deterministic Rollback Contract

A candidate `C` replacing incumbent `I` MAY advance to Stage 06 ONLY if ALL of the following fail-closed checks pass:

1. **Pre-Registration**: Hypothesis, target metric, control arm `I`, exact checkpoint `base_model_sha256`, and sample size `n` MUST be recorded in the Science Ledger before running Stage 05.
2. **Paired Statistical Significance**: Paired evaluation on identical sealed held-out items MUST report sample size `n`, Wilson 95% confidence interval on paired net win delta, and exact McNemar `p`-value (`p < 0.01` with strictly positive lower CI bound for capability-gain claims).
3. **Retention Floor**: Foundational capability suites and safety invariance checks MUST exhibit zero statistically significant regression (and `<= 0.5%` absolute drop on baseline retention suites per [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) §4.2).
4. **Decontamination Proof**: Candidate training or memory inputs MUST carry a valid `decontam_proof_sha256` confirming 13-gram and embedding separation from sealed splits.
5. **Signed Atomic Transition & Rollback**: Promotion commits an `ML-DSA-65`-signed snapshot referencing the prior incumbent `I`. If post-deployment canary telemetry violates SLA or safety invariants, operators or Nio circuit breakers MUST execute deterministic one-command rollback to `I` in under 5 seconds.

### §5 Non-Bypassable Nio Invariants

Per [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) §3, four surfaces MUST remain unconditionally unreachable from every Mugen loop:

1. **Immutable Authorization Rules**: Tenant boundaries, IAM roles, and Nio policy bundles.
2. **Zero Credential or Key Access**: KMS roots, `ML-DSA-65` signing keys, and production infrastructure secrets.
3. **Locked Evaluation Criteria**: Sealed held-out test sets, retention floors, and safety red-team harnesses.
4. **Signed Promotion Permissions**: Human-owner and Nio policy sign-off required for any production state transition.

### §6 Operational and Qualification Status

| Component | Status | Notes |
| :--- | :--- | :--- |
| `gen gate` / `gen solve` / `gen memory` verification CLI (`hanzoai/gen`) | **Shipped** | Open-source Rust harness with deterministic tests, file-size bounds, and `.mem` provenance (`hanzoai/gen#82`). |
| Public Mugen stage-gate reference examples (`hanzoai/mugen`) | **Shipped** | MIT-licensed examples in `curl`, Python, TypeScript, Go, and Rust demonstrating fail-closed rollback contracts. |
| Reversible weight-edit admission & MVCC `FastWeightState` (`hanzoai/engine`) | **Shipped** | Merged in `hanzoai/engine#379` and `hanzoai/engine#389`. |
| Mugen autonomous multi-timescale enterprise loops (private Mugen & RSI core) | **Private Enterprise Alpha / Selected Researcher Access** | Active research; no autonomous AGI claim and no unverified held-out multi-generation RSI gain claimed prior to signed M0–M5 receipts. |

## Rationale

- **Why compose `mugen = gen + private RSI engine` instead of embedding RSI inside `hanzoai/gen`?** Keeping `hanzoai/gen` (`gen solve`, `gen gate`, `gen memory`) clean, standalone, and open-source lets external researchers inspect and independently replicate the exact execution and promotion invariants while keeping proprietary evolutionary genetics, multi-island QD pipelines, and sealed holdout corpora protected against gaming.
- **Why require paired exact McNemar statistics?** Unpaired summary averages across changing item subsets hide regressions on previously solved tasks; paired tests make every win and every regression explicit.

## Security Considerations

- **Sandbox escape during Stage 03**: Candidate execution MUST run inside hardware-isolated microVMs ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)) with zero outbound network access and ephemeral credentials.
- **Sealed split leakage**: Evaluation receipts containing sealed test items MUST be stored private (`trainable: false`) and stripped of raw prompts before summary metrics return to the proposer.
- **Budget exhaustion DoS**: Every Mugen job MUST run under a Nio-enforced compute lease managed by `hanzod` + Quasar; lease expiration terminates candidate workers cleanly and rolls back partial artifacts.

## Backwards Compatibility

- Mugen composes strictly over existing `.hmem` ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md)), `.mem` ([HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)), `/v1/learning` ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)), and `Hanzo Engine` MVCC interfaces with zero breaking changes to static inference callers.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0043: LLM Inference Engine Standard](./hip-0043-llm-inference-engine-standard.md)
- [HIP-0129: Eval — The Judgment Plane](./hip-0129-eval-the-judgment-plane.md)
- [HIP-0200: Responsible AI Principles](./hip-0200-responsible-ai-principles.md)
- [HIP-0210: Safety Evaluation Framework](./hip-0210-safety-evaluation-framework.md)
- [HIP-1332: Kai — The Decision Model](./hip-1332-kai-the-decision-model.md)
- [HIP-1401: Evolutionary Candidate and Population Protocol](./hip-1401-evolutionary-candidate-and-population-protocol.md)
- [HIP-1403: Autonomous Scientific Research Protocol](./hip-1403-autonomous-scientific-research-protocol.md)
- [HIP-1488: Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)
- [HIP-1491: Zen 8: Neural Mixture of Experts (Neural MoE) Architecture](./hip-1491-zen8-neural-moe.md)
- [HIP-1492: Nio — Deterministic Fail-Closed Policy Guard](./hip-1492-nio-deterministic-policy-guard.md)
- [HIP-1493: HMEM and .mem — Pure-PQ ML-DSA-65 Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)
- [HIP-1495: Satori — Unified Cognitive Architecture Interface](./hip-1495-satori-unified-cognitive-architecture-interface.md)
- `hanzoai/mugen` — Public Mugen examples & stage-gate contracts
- `hanzoai/gen` — Open-source Rust harness (`gen solve`, `gen gate`, `gen memory`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
