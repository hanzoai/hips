---
hip: 1409
title: Hanzo Effects — Motion and Compositing
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2026-11-28
requires: HIP-1406, HIP-0504, HIP-1415
---

# HIP-1409: Hanzo Effects — Motion and Compositing

## Abstract

The programmable motion and compositing profile. The designated public implementation repository is `hanzoai/effects` (planned; establish or reconcile it before implementation). This is the normative implementation target, not a claim of shipping.

## Motivation

Creative work must be editable by people and agents without losing project fidelity or requiring a separate account, runtime or storage system.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### Editor requirements

**Purpose:** reusable, programmable compositions, animation, motion graphics
and visual effects integrated with the shared asset and timeline system.

The Effects profile MUST support typed compositions, raster/vector/text/shape
layers, nested compositions, parenting, masks/mattes, blending, transform
properties, keyframes and interpolation curves, declared effect parameters,
preview and render. Camera/light/3D, particles, tracking and advanced effects
MUST be capability-discovered. Each effect has a versioned parameter schema,
declared input/output types, color requirements and temporal dependency
window. Unknown effects MUST remain preserved and visibly unresolved.

Template instantiation MUST validate typed brand and content parameters and
produce an editable composition revision. A Film or Clips timeline MAY link
to a pinned composition revision and request a compatible preview or render;
updating the source MUST NOT silently modify an approved published revision.
Support Lottie interchange and alpha video/image sequence output where
conformance-tested. Export MUST report unsupported features.

Expressions execute only inside a bounded isolated evaluator with no ambient
filesystem, credentials, network or host process access. Untrusted scripts
MUST NOT be executed automatically on import. Resource/time limits apply to
expressions, rendering and plugin loading. Cache keys include composition,
assets, effect versions, fonts, color space and render parameters.

Required UX: composition viewer, layer tree, timeline, property/effect
inspector, curve editor, asset browser, reusable templates and agent panel.
Required tests: keyframe interpolation, layer dependency cycle rejection,
alpha/color fidelity, template parameters, expression isolation, revision-pinned
nested renders, and deterministic reference frame comparisons.

### Integration and release

Implement the shared standard in [HIP-1406 — Hanzo Creative — Shared Standard Library](./hip-1406-hanzo-creative-standard-library.md); the Studio catalog is the
project/asset owner, Flow authors graphs, Tasks owns durable runs and Auto owns
triggers. Long-running managed operations MUST return a Tasks run reference.
Expose the same typed, versioned commands through the UI, SDK, CLI, MCP and Flow;
unsupported operations fail closed and MUST NOT be advertised as shipped.
Honor local-only execution and project revision/authorization constraints.
Use Hanzo branding exclusively on product surfaces; retain required upstream
legal attribution in notices. All application chrome, layer tree, property and
effect inspectors, dialogs, and unified Hanzo Settings MUST conform to
[HIP-0504](./hip-0504-unified-design-system.md) (GPU/canvas viewports permitted
for the composition viewer and shader/curve renderers), and agent-generated
effect parameter sheets and template forms MUST render via `@hanzo/ui/a2ui` per
[HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md) without blocking frame
render threads. Publish real end-to-end fixtures, supported platform/format
matrix, pinned engine versions, hashes and run receipts.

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
