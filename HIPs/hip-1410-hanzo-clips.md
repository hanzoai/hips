---
hip: 1410
title: Hanzo Clips — Conversational Video Editing
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2026-11-28
requires: HIP-1406, HIP-0504, HIP-1415
---

# HIP-1410: Hanzo Clips — Conversational Video Editing

## Abstract

The conversational short-form editing profile. The designated public implementation repository is `hanzoai/clips` (planned; establish or reconcile it before implementation). This is the normative implementation target, not a claim of shipping.

## Motivation

Creative work must be editable by people and agents without losing project fidelity or requiring a separate account, runtime or storage system.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### Editor requirements

**Purpose:** accessible quick editing, social clips, webinar/podcast highlights,
screen recordings and agent-native video repurposing.

The Clips profile MUST preserve editable multitrack projects, trims/splits,
captions, aspect-ratio framing, transitions, text overlays, audio gain and
export. The quick editor MUST have a visible human-editable timeline, chat
assistant, preview, grouped agent-turn undo and explicit publishing approval.
No cloud upload is required for supported local operations. The selected
inference backend follows the existing Hanzo Engine/Enso policy.

The standard library MUST provide typed Flow nodes for transcription,
translation, scene detection, highlight selection, silence removal, reframing,
subtitle timing/styling, voice isolation, denoise, normalization, TTS,
background segmentation, image/video enhancement and format conversion.
Implement these independently using approved components; no additional
copyleft editor dependency or separate assistant runtime. Voice cloning, if
enabled, requires documented authorization for the voice and intended use.
Unsupported AI operations MUST fail as unavailable rather than return a fake
success. Models, licenses, hardware and locales are declared in discovery.

A transcript-derived edit MUST map words and selected ranges to source time,
retain original source media, and permit corrections. Multiple deliverables
may reference the same source and brand template without redundant uploads.
Clips and Film MUST share the common asset and normalized timeline contract;
until fidelity is demonstrated, use native session adapters and explicit
interchange. Do not declare a unified lossless native timeline prematurely.

Required tests: real long-form-to-short-form workflow, multilingual caption
fixtures for supported locales, A/V sync, vertical safe-area checks, agent
turn undo, local-only network denial, partial batch failure and editable
handoff to Film with loss report.

### Integration and release

Implement the shared standard in [HIP-1406 — Hanzo Creative — Shared Standard Library](./hip-1406-hanzo-creative-standard-library.md); the Studio catalog is the
project/asset owner, Flow authors graphs, Tasks owns durable runs and Auto owns
triggers. Long-running managed operations MUST return a Tasks run reference.
Expose the same typed, versioned commands through the UI, SDK, CLI, MCP and Flow;
unsupported operations fail closed and MUST NOT be advertised as shipped.
Honor local-only execution and project revision/authorization constraints.
Use Hanzo branding exclusively on product surfaces; retain required upstream
legal attribution in notices. All application chrome, chat assistant shell,
timeline/caption controls, dialogs, and unified Hanzo Settings MUST conform to
[HIP-0504](./hip-0504-unified-design-system.md) (GPU/canvas viewports permitted
for video preview), and conversational editing cards, caption/aspect-ratio
controls, and publishing approval sheets MUST render via `@hanzo/ui/a2ui` per
[HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md). Publish real end-to-end
fixtures, supported platform/format matrix, pinned engine versions, hashes and
run receipts.

## Security Considerations

Validate all asset and project references against IAM, isolate untrusted media and code, bound CPU/memory/disk/time/network, pin dependencies and model licenses, and reject unsupported or unauthorized operations. No ambient credentials, silent cloud fallback or cross-tenant data leakage.

## References

- [HIP-1406 — Hanzo Creative — Shared Standard Library](./hip-1406-hanzo-creative-standard-library.md)
- HIP-0506 — Studio
- HIP-1064 — Flow
- HIP-1062 — Workflow
- HIP-0010 — MCP
- [HIP-0504 — Unified Cross-Platform Design System](./hip-0504-unified-design-system.md)
- [HIP-1415 — Generative UI Protocol (A2UI 1.0)](./hip-1415-generative-ui-a2ui-protocol.md)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
