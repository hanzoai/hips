---
hip: 1660
title: "Sho (照) — Full-Duplex Sensory and Multimodal Perception Layer for Jin"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research"
type: Standards Track
category: Core
status: Draft
implementation-rust: none
created: 2027-01-02
requires: HIP-0003, HIP-0311, HIP-0511, HIP-1491, HIP-1492, HIP-1520, HIP-1521
---

# HIP-1660: Sho (照) — Full-Duplex Sensory and Multimodal Perception Layer for Jin

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1660` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Architectural Placement (CRITICAL):** **Sho** (照, *illumination*) is the **internal full-duplex sensory and multimodal perception research codename under Jin** ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)), **NOT a standalone public model family** ([HIP-0511](./hip-0511-model-families.md)). Public model family identity remains **Jin** (`hanzoai/jin`).
> - **Factory Research Lane:** `zen8-sho` (cross-linked under `hanzoai/jin`; existing historical repository `hanzoai/sho` holds separate diffusion-LLM research and is preserved untouched)
> - **Unified Zen 8 Stack:** **Sho** perceives (internal layer under **Jin**, [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), `HIP-1660`) · **Enso** routes ([HIP-0510](./hip-0510-enso-learned-router.md)) · **HMEM** remembers ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) · **Jin** reasons ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) · **Hannya** specializes in scientific & mathematical intelligence ([HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md)) · **Kai** decides ([HIP-1332](./hip-1332-kai-the-decision-model.md)) · **Koan** accelerates generation ([HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md)) · **Satori** learns ([HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md), [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md), [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md)) · **Koku** provides shared global KV & memory infrastructure ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)) · **Sekai** models the world ([HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md)) · **Zen** unifies them ([HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md))

## Abstract

This specification defines **Sho** (照, *illumination*), the **internal full-duplex sensory and multimodal perception layer** operating beneath **Jin** ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)) inside the **Zen 8** unified architecture ([HIP-1491](./hip-1491-zen8-neural-moe.md), [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md)).

To preserve the strict five-family canonical taxonomy of [HIP-0511](./hip-0511-model-families.md) (**Jin**, **Enso**, **Kai**, **Zen**, **Sekai**), **Sho is explicitly scoped as an internal perception subsystem and research lane (`zen8-sho`) under Jin — never a standalone external model family or public API model name**. Sho provides real-time, continuous, bidirectional sensory encoding and emission contracts feeding Jin's coordinate-bound predictive latent space:

1. **Full-Duplex Multimodal Stream Ingestion (§1):** Continuous, low-latency frame-synchronized ingestion of vision (screen, camera, 3D depth), audio (speech, environmental acoustics), UI/DOM structured telemetry, and tactile/proprioceptive sensor streams into fixed-cadence sensory tokens.
2. **Conformal Cross-Modal Alignment & Non-Scalarized Off-Shell Witnesses (§2):** Projecting heterogeneous modalities into Jin's shared $Cl(4,1)$ conformal latent manifold (`hanzo-jin-conformal`, [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §4, `ZIP-0904`) while preserving exact raw/compressed sensory residual witnesses (`ZIP-0905`) so lossy perceptual encoding never silently discards forensic detail.
3. **Full-Duplex Barge-In, Turn-Taking & Bounded Latency Control (§3):** Concurrent listening/observing while downstream Zen/Jin streams emit responses, with deterministic voice/visual barge-in cancellation and explicit frame-drop backpressure.
4. **Canonical Boundary With Jin, Enso, Kai, and Sekai (§4):** Enforcing that Sho emits strictly typed, uncalibrated sensory state packets (`hanzo.jin.state.v1` extensions) to **Jin** for latent reasoning and never bypasses **Kai** ([HIP-1332](./hip-1332-kai-the-decision-model.md)) or **Nio** ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)) to execute actions directly.

### Epistemic Discipline and Operational Status (HIP-0311 / HIP-0511)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-0511](./hip-0511-model-families.md), Sho separates canonical architectural scope from open research implementation:

| Component / Obligation | Anchor | Status | Exact Scope and Caveats |
| :--- | :--- | :--- | :--- |
| **Taxonomy Placement (Sub-Layer of Jin)** | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) · [HIP-0511](./hip-0511-model-families.md) · This HIP | **Normative design** | Sho is an internal perception layer under Jin (`hanzoai/jin`), NOT a sixth standalone model family. |
| **Historical `hanzoai/sho` Repository** | `hanzoai/sho` (Factory) | **Preserved / Distinct** | Existing repository `hanzoai/sho` holds separate earlier diffusion-LLM research (`Python`) and MUST NOT be overwritten or conflated with the `zen8-sho` perception layer under `hanzoai/jin`. |
| **Full-Duplex Perception Runtime & Benchmarks** | `hanzoai/jin` + `hanzo-jin-conformal` ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md)) | **OPEN (not claimed)** | Real-time end-to-end audio/video full-duplex latency, barge-in precision, and cross-modal reconstruction fidelity remain open falsifiable research obligations pending signed Science Ledger receipts. |

## Motivation

Real-world embodied, desktop, and conversational agents cannot operate effectively in half-duplex turn-based request/response loops:

1. **Perceptual Blindness During Generation:** Conventional turn-based pipelines freeze sensory input while a model generates a response, missing mid-utterance user corrections, UI state mutations, and physical environment changes.
2. **Modality Siloing & Information Loss:** Converting video, audio, and UI trees into ad-hoc text captions discards timing, spatial geometry, prosody, and fine visual cues before Jin or Zen ever sees them.
3. **Need for Explicit Non-Family Discipline:** Naming an internal perception research lane (`zen8-sho`) accelerates engineering clarity without fragmenting Hanzo's public model taxonomy ([HIP-0511](./hip-0511-model-families.md)); external developers and APIs interact with **Jin** (and unified **Zen**), never a proliferated set of raw encoder names.
4. **Shared Sensory Backbone for Desktop, Hardware, and World Models:** Full-duplex perception serves both interactive agents (audio/video/DOM) and **Sekai** world-model grounding ([HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md)) through one unified, timestamped sensory bus.

```text
Continuous Real-Time Sensory Streams
  [Audio PCM]  [Video / Screen Frames]  [UI / DOM Tree]  [Sensor Telemetry]
       \                 |                     |                /
        v                v                     v               v
  +----------------------------------------------------------------------+
  | Sho (照) — Internal Full-Duplex Perception Layer (under Jin)         |
  |  • Synchronized Monotonic Clock Framing (10–40 ms audio / adaptive   |
  |    keyframe+delta video)                                             |
  |  • Full-Duplex Concurrent Ingest + Barge-In / Interrupt Signaling    |
  |  • Cl(4,1) Conformal Projection + Off-Shell Residual Witness Buffer  |
  +----------------------------------+-----------------------------------+
                                     |
         Typed Sensory Latent State  |  (hanzo.jin.state.v1 + witness_ref)
                                     v
                        [Jin — Latent State & Reasoning]
                        (HIP-0003 / hanzoai/jin)
                         /           |            \
                        v            v             v
              [Enso Routes]   [Zen Generates]   [Sekai Models World]
```

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

### 1. Canonical Taxonomy and Naming Boundary

1. **Subordinate to Jin:** Sho MUST be documented, architected, and packaged strictly as an internal perception subsystem under **Jin** ([HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md)).
2. **No Standalone Public Model ID:** Public `/v1/models` registries and external SDK surfaces MUST NOT expose `sho` as a standalone top-level model family alongside Jin, Enso, Kai, Zen, and Sekai ([HIP-0511](./hip-0511-model-families.md)).
3. **Preservation of Existing `hanzoai/sho` History:** The existing Factory repository `hanzoai/sho` (historical diffusion-LLM research) MUST be preserved intact; canonical Sho perception schemas and Rust interfaces live under `hanzoai/jin` and `hanzoai/engine` (`hanzo-jin-conformal`).

### 2. Full-Duplex Multimodal Stream Contract

Conforming Sho runtimes MUST support simultaneous non-blocking ingress and egress over Pure-PQ ZAP (local UDS / `*.zt:9999`) or real-time media transports:

1. **Monotonic Stream Framing:** Every sensory packet MUST carry a monotonic microsecond capture timestamp (`capture_ts_us`), modality tag (`audio_pcm | video_frame | screen_delta | dom_snapshot | sensor_vec`), sequence counter, and stream correlation ID.
2. **Continuous Duplex Channels:**
   - **Audio Track:** Streaming acoustic frames (`10–40 ms` stride) encoded continuously even while downstream synthesis is active, with explicit acoustic echo-cancellation reference binding so self-generated audio never triggers false barge-in.
   - **Visual / Screen Track:** Adaptive keyframe + temporal-delta patch tokenization governed by a deterministic token-rate budget so static frames consume near-zero bandwidth while rapid motion increases sampling resolution up to the configured cap.
   - **Structured UI / Telemetry Track:** Diff-encoded accessibility/DOM trees and hardware sensor vectors aligned to the same monotonic clock.
3. **Deterministic Backpressure:** Under compute saturation, Sho MUST shed stale intermediate visual deltas deterministically (preserving latest keyframe state and monotonic clock continuity) and emit an explicit `frame_dropped` telemetry counter rather than accumulating unbounded queue latency.

### 3. Conformal Alignment and Off-Shell Sensory Witnesses

Consistent with `hanzo-jin-conformal` ([HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) §4):

1. **Unified Conformal Latent Projection:** Modality-specific encoders project each framed observation into Jin's coordinate-bound $Cl(4,1)$ conformal latent representation (`ZIP-0904`) tagged with encoder digest and `calibration_status`.
2. **Non-Scalarized Residual Witnesses:** Whenever lossy perceptual tokenization drops high-frequency detail (small UI text, dense equations, audio prosody), Sho MAY attach a bounded off-shell residual witness reference (`ZIP-0905`) stored in ephemeral session memory or **HMEM** ([HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) so downstream **Jin** or **Zen** can request verbatim zoomed re-inspection without keeping full raw video in GPU HBM.
3. **Modal 2-Horn Consistency (`ZIP-0906`):** Cross-modal misalignment (for example, audio speech contradicting on-screen caption or timestamp skew exceeding threshold) MUST be surfaced as an explicit structured uncertainty/obstruction signal (`OBS-05` / `OBS-06`) rather than silently averaged away.

### 4. Full-Duplex Barge-In and Downstream Safety Boundary

1. **Sub-Frame Barge-In Signaling:** When Sho detects a high-confidence user interrupt (voice onset after echo cancellation or explicit UI/hardware gesture), it MUST emit a typed `interrupt_signal` event immediately to **Enso** and **Zen**, allowing active generation streams to cancel cleanly and checkpoint partial state without corrupting KV caches ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)).
2. **Zero Direct Actuation:** Identical to [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), Sho emits strictly typed sensory state and evidence packets to **Jin**; it MUST NEVER emit unguarded executable actions or bypass **Kai** ([HIP-1332](./hip-1332-kai-the-decision-model.md)) and **Nio** ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)).

### 5. Qualification and Verification Gates

Promotion of Sho perception modules inside Jin requires signed Science Ledger receipts ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) verifying:

1. **Full-Duplex Latency SLOs:** Measured end-to-end ingress-to-latent encoding latency and barge-in interrupt latency (`p50`, `p95`, `p99`) on quiet-host reference hardware.
2. **Echo-Suppressed Barge-In Precision/Recall:** Paired testing distinguishing real user interruptions from self-audio playback and ambient noise.
3. **Cross-Modal Grounding & Witness Fidelity:** Verified exact re-inspection accuracy on fine-grained UI/OCR/equation frames using off-shell witness references versus caption-only baselines.
4. **Consent & Privacy Boundary Verification:** Zero persistence of raw audio/video frames beyond ephemeral session buffers unless explicitly authorized under [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) consent rules.

## Rationale

- **Why keep Sho as an internal layer under Jin instead of a 6th model family:** Users and system integrators reason cleanly over five canonical responsibilities (Jin predicts/perceives, Enso routes, Kai decides, Zen generates, Sekai models the world). Keeping Sho internal under Jin preserves taxonomy clarity while giving full-duplex sensory perception a dedicated research lane (`zen8-sho`).
- **Why pair lossy latent tokens with optional off-shell sensory witnesses:** Full-resolution continuous video overwhelms KV memory even under **Koku** ([HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md)), whereas retaining lightweight off-shell witness pointers allows exact forensic inspection on demand.

## Security Considerations

1. **Ephemeral Sensory Privacy:** Raw audio and video buffers MUST remain strictly ephemeral in volatile memory and MUST NEVER be persisted to **HMEM** or logged to telemetry without explicit user consent and redaction policy clearance ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md), [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)).
2. **Prompt-Injection Quarantine Across Modalities:** OCR text, on-screen overlays, and spoken audio ingested by Sho MUST be strictly marked as untrusted observational data (`epistemic_class: empirical_observation`, never privileged system instruction) before entering **Jin**, **Enso**, or **Zen**.
3. **Denial-of-Service Protection:** Bounded frame-rate, resolution, and byte-rate ceilings MUST be enforced at the Sho ingress boundary to prevent adversarial media streams from exhausting host RAM or GPU encoders.

## References

- [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) — Jin: Predictive Latent State and Bounded One-Step Dynamics
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index and RSI Benchmark Standard
- [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md) — Satori-1 Recursive Latent Architecture
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso Learned Router
- [HIP-0511](./hip-0511-model-families.md) — Model Families — Jin Predicts, Enso Routes, Kai Decides, Zen Generates, Sekai Models the World
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai: The Decision Model
- [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) — Hanzo Continuous Learning Architecture
- [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) — Programmable Memory Banks (`.hmem`) and Marketplace
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8: Neural Mixture of Experts (Neural MoE) Architecture
- [HIP-1492](./hip-1492-nio-deterministic-policy-guard.md) — Nio Deterministic Policy Guard
- [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) — HMEM Pure-PQ Provenance, Verbatim Quote Gate, and MIF 1.0
- [HIP-1495](./hip-1495-satori-unified-cognitive-architecture-interface.md) — Satori: Unified Cognitive Architecture Interface
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence
- [HIP-1520](./hip-1520-witnessed-ml-engine-and-model-runtime.md) — Witnessed ML Engine and Five-Family Model Runtime Architecture
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites and Science Ledger Receipts
- [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) — Koku: Shared Global KV Cache, Dual-Subspace Adapters, and Long-Context Memory Infrastructure
- [HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md) — Koan: Block-Diffusion Parallel Drafting and Autoregressive Verification
- [HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md) — Hannya: Scientific and Mathematical Intelligence
- [HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md) — Sekai: Predictive and Generative World Models
- `ZIP-0904` — Conformal Geometric Algebra $Cl(4,1)$ and Hypergeometric CSG Semantic Lexicons (`https://zips.zoo.ngo`)
- `ZIP-0905` — Cayley–Dickson Degeneracy Diagnostics and Off-Shell Witness Pullback Recovery (`https://zips.zoo.ngo`)
- `ZIP-0906` — Simplicial Horn Filling, Sheaf Descent, and Topological Obstructions (`https://zips.zoo.ngo`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
