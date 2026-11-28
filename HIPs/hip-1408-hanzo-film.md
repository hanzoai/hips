---
hip: 1408
title: Hanzo Film — Nonlinear Editing
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2026-11-28
requires: HIP-1406, HIP-0504, HIP-1415
---

# HIP-1408: Hanzo Film — Nonlinear Editing

## Abstract

The frame-accurate nonlinear editing profile. The designated public implementation repository is `hanzoai/film` (planned; establish or reconcile it before implementation). This is the normative implementation target, not a claim of shipping.

## Motivation

Creative work must be editable by people and agents without losing project fidelity or requiring a separate account, runtime or storage system.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### Editor requirements

**Purpose:** frame-accurate professional editing and mastering with durable
projects and agent-manipulable timelines.

The Film profile MUST provide source and program monitors, bins, multitrack
video/audio/captions, insert/overwrite, split, trim, ripple, roll, slip, slide,
nested sequences, keyframes, transitions, markers, color controls, scopes,
audio mixing, proxies and export. Engine capability discovery MUST distinguish
supported codec decode/encode and platform acceleration; it MUST NOT imply
support for every profile of a named codec.

Timeline commands use stable clip/track IDs, exact source and destination time,
explicit frame/sample rates and revision preconditions. Implement import/export
for OpenTimelineIO, FCPXML, AAF, EDL and OMF according to a tested matrix;
native timeline state remains authoritative for nonrepresentable features.
Relinking MUST validate asset identity and report missing media. A/V sync and
drop-frame timecode MUST be exact for supported fixtures. Proxy generation
MUST NOT modify source media or alter edit timing.

Zen plans and edits through typed commands, Koma supplies generated footage,
Iro supplies stills, Koe and approved speech providers supply narration and
transcription, Oto and Uta supply sound and score, Effects supplies versioned
compositions. Generated footage is a referenced source asset, not an
unreviewable replacement of original footage. Agent rough cuts MUST produce
editable tracks and a reviewable diff.

Required UX: source/program monitors, timeline with precise trimming,
project bins, grade/audio workspaces, keyboard shortcuts, render queue view
(projected from Tasks), agent preview and undo. Required tests: rational time,
trim semantics, A/V sync, proxy equivalence, interchange round-trip/loss
report, cancellation, resumable render, and exported frame inspection.

### Integration and release

Implement the shared standard in [HIP-1406 — Hanzo Creative — Shared Standard Library](./hip-1406-hanzo-creative-standard-library.md); the Studio catalog is the
project/asset owner, Flow authors graphs, Tasks owns durable runs and Auto owns
triggers. Long-running managed operations MUST return a Tasks run reference.
Expose the same typed, versioned commands through the UI, SDK, CLI, MCP and Flow;
unsupported operations fail closed and MUST NOT be advertised as shipped.
Honor local-only execution and project revision/authorization constraints.
Use Hanzo branding exclusively on product surfaces; retain required upstream
legal attribution in notices. All application chrome, bins, inspectors, render
queue views, dialogs, and unified Hanzo Settings MUST conform to [HIP-0504](./hip-0504-unified-design-system.md)
(GPU/canvas viewports permitted for video monitors, scopes, and high-FPS
timeline scrubbing), and agent-generated rough-cut diffs, grading, and export
panels MUST render via `@hanzo/ui/a2ui` per [HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md)
without blocking playback or render threads. Publish real end-to-end fixtures,
supported platform/format matrix, pinned engine versions, hashes and run receipts.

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
