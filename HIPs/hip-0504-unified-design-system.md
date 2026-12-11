---
hip: "0504"
title: Unified Cross-Platform Design System
author: Hanzo AI Team
type: Standards Track
category: Interface
status: Final
created: 2026-06-24
requires: HIP-0036
---


# HIP-0504: Unified Cross-Platform Design System

## Abstract

This proposal defines the canonical design-system architecture for every Hanzo, Lux, and Zoo surface — web, native (React Native / Expo), and desktop (Tauri). It establishes one substrate (`@hanzo/gui`), one component library (`@hanzo/ui`), one semantic token layer (`@hanzo/design`), and brands as values (`@luxfi/ui`, `@zooai/ui`) rather than forks. A component is defined once, themed many times, and rendered everywhere — across greenfield apps, adopted/forked open-source applications, and agent-generated surfaces (`HIP-1415`). The standard is binding: per-brand component forks, brand-scoped substrates, and un-themed upstream UI chrome are non-conformant.

## Motivation

Maintaining separate component forks per brand or preserving disparate upstream UI toolkits inside adopted applications fractures keyboard shortcuts, dark/light theming, accessibility, settings persistence, and security review. Converging every product shell, inspector, dialog, settings panel, and agent-generated surface onto one token-driven design system makes every Hanzo application cohesive and keeps visual, accessibility, and security updates centralized.

## Specification

### Two orthogonal axes

Design-system concerns separate along two independent axes. Brand is one axis; it is **not** the substrate axis.

- **Substrate** (mechanism — how to render on web/native/desktop): tokens, themes, the compiler, accessible primitives. Brand- and app-agnostic.
- **Components** (composition — the parts): the design language, composed from substrate primitives. The single public surface apps import.
- **Brand** (values): theme tokens (color, type, radius, motion) plus a small set of brand-specific compositions. Brands re-implement nothing.

| | Substrate | Components |
|---|---|---|
| Generic | `@hanzo/gui` | `@hanzo/ui` |
| Domain (web3) | `@hanzo/gui-web3` | `@hanzo/ui-web3` |
| Brand (lux/zoo) | — *(forbidden)* | `@luxfi/ui`, `@zooai/ui` |

### Normative rules

1. **MUST — one definition.** Every component is defined exactly once (in `@hanzo/ui` / `@hanzo/ui-web3`). No duplicate component implementation may exist elsewhere in the dependency tree.
2. **MUST — substrate splits by domain, never by brand.** Cross-platform capability lives in `@hanzo/gui` (generic) or a domain module such as `@hanzo/gui-web3` (wallet-connect, chain selector, address/amount inputs, native QR/camera, hardware-wallet bridge). A brand-scoped substrate package (e.g. `@luxfi/gui`) is **non-conformant** — domain primitives are brand-agnostic and shared by Lux and Zoo alike.
3. **MUST — brand is a value, not a place.** `@luxfi/ui` / `@zooai/ui` are theme tokens plus brand-only compositions over `@hanzo/ui`. A new brand is a token set, not a component fork. Adding `@parsdao/ui` means writing a theme.
4. **MUST — one import per app.** An app depends only on its brand `ui` (`@hanzo/ui` for Hanzo). Importing `@hanzo/gui` directly from an app is non-conformant; the substrate is internal.
5. **MUST — stable public API.** Re-basing `@hanzo/ui` onto `@hanzo/gui` preserves its import surface; consuming apps upgrade without source changes.
6. **MUST — visual-regression gate.** Each migration phase is gated by a Playwright visual-regression suite: rendered output MUST match the pre-migration baseline within tolerance before the phase merges. Decomplecting the implementation MUST NOT change the user-visible pixels.
7. **MUST — native web compilation (`hanzoai/spa`).** Web builds of `@hanzo/gui`, `@hanzo/ui`, `@hanzo/design`, `Zen Mono` (`@hanzo/font`), and brand overlays (`@luxfi/ui`, `@zooai/ui`) MUST compile through `hanzoai/spa` (`spa build` / `hanzo build`) per [HIP-0115](./hip-0115-hanzo-frontend-delivery.md), which enforces `.web.*` platform resolution and single-instance `react` and `@hanzo/gui` context deduping. Native mobile targets (Expo, React Native Metro, Xcode, Gradle) remain documented platform-tooling exceptions under HIP-0115 §6.

### Dependency spine

```text
@hanzo/gui ──┬── @hanzo/gui-web3        substrate: generic + crypto domain (shared)
             ▼
@hanzo/ui ───┴── @hanzo/ui-web3         components composed from the substrate
             ▼
@luxfi/ui  = @hanzo/ui(+web3) + lux theme + lux-only compositions
@zooai/ui  = @hanzo/ui(+web3) + zoo theme + zoo-only compositions
             ▼
Lux apps → @luxfi/ui   Zoo apps → @zooai/ui   Hanzo apps → @hanzo/ui   (one import each)
```

### Migration phases

Each phase builds green and passes the visual-regression gate before the next begins. No big-bang.

- **Phase 0 — Foundation.** `@hanzo/ui` takes a dependency on `@hanzo/gui` and re-bases its components as substrate compositions, keeping the public API identical. Standalone primitives are deleted.
- **Phase 1 — Brands.** `@luxfi/ui` and `@zooai/ui` become token/theme overlays on the new `@hanzo/ui`; brand-unique widgets re-expressed as substrate compositions.
- **Phase 2 — Adopt.** Sites and apps move to the unified brand `ui` and inherit web / native / desktop.

### Adopted & Forked Open-Source Applications

Every Hanzo product — whether built greenfield or adopted/forked from upstream open-source projects, including the Creative Suite (Image, Film, Effects, Clips, Sound, DJ), Studio, Flow, Dev, Bot, Team, and Platform — MUST converge its user-facing presentation layer onto this standard:

1. **Unified chrome and tokens.** All application shells, menus, toolbars, inspectors, property panels, modals, dialogs, typography, and semantic design tokens MUST converge onto `@hanzo/ui`, `@hanzo/gui`, and `@hanzo/design`.
2. **Unified Settings.** Product preferences, account/workspace identity, model/provider configuration, keyboard shortcuts, and diagnostics MUST converge onto unified **Hanzo Settings** (`@hanzo/dev` / `@hanzo/settings`). Parallel per-app settings stores or independent login/account chrome are non-conformant.
3. **Zero upstream branding, intact legal attribution.** Shipped Hanzo product surfaces MUST contain zero upstream third-party branding and zero un-themed upstream UI frameworks. Legally required upstream copyright, license, and attribution notices MUST be preserved intact in **About / Open-Source Licenses** and source legal files, while maintaining strict license boundaries between permissive core packages (MIT/Apache-2.0) and excluded copyleft upstreams.
4. **High-FPS domain viewports.** Domain-specialized high-FPS viewports — including WebGL/WebGPU canvases, shader compositors, waveform and piano-roll renderers, video monitors, and scrubbers — MAY render directly inside GPU or canvas viewports to meet real-time frame and latency budgets, provided ALL surrounding application chrome, inspectors, dialogs, settings, and AI generative controls conform to this HIP and [HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md).

### Generated interfaces and Generative UI (HIP-1415)

The renderer MUST support a versioned declarative view representation
over the same registered components and token system. A view describes
component identifiers, typed properties, layout, accessibility labels
and declared bindings/actions; it MUST NOT carry executable script.
Validate trees, limits and supported props before rendering. Preserve
focus, keyboard navigation, reduced motion, contrast and responsive
layout; unsupported components fail visibly or use an explicitly defined
safe representation. First-party authored and generated views resolve
to the same component definitions. HIP-0528 owns permissions, layer
persistence, action dispatch, user approval and mod isolation; the
rendering substrate MUST NOT create another authorization or storage
model. Browser Linux windows are optional compatibility surfaces
under HIP-1414, not the default rendering path.

The canonical wire protocol and renderer for declarative generated interfaces is
**`@hanzo/ui/a2ui`** as specified in [HIP-1415 — Generative UI Protocol (A2UI 1.0)](./hip-1415-generative-ui-a2ui-protocol.md):

1. Every conforming Hanzo product surface that hosts agent interaction MUST support on-demand declarative generative panels and controls via `@hanzo/ui/a2ui` over the allowlisted `@hanzo/ui` / `@hanzo/gui` / `@hanzo/design` token catalog (zero `eval`, zero raw HTML injection), inheriting the active brand and dark/light theme automatically.
2. Domain-specific generative controls (creative inspectors, DAW rack strips, timeline/render sheets, research comparators) MUST extend `defaultA2UICatalog` under the `HIP-1415` zero-trust contract rather than embedding untrusted iframes or bespoke widget frameworks.
3. When bound to real-time creative or audio engines (`HIP-1413`), generative UI reconciliation MUST execute asynchronously on the UI thread and communicate strictly via lock-free parameter/command rings without blocking DSP or frame render threads.

### Protocol boundary

HIP-1415 is the owning standard for generative UI message shapes, catalog
identity and agent emission. This HIP owns the component/token/rendering
substrate; HIP-0528 owns the application shell, grants and persistent
customizations. HIP-1416 owns editable design documents, not the renderer.
No second generative UI wire protocol is defined here.

## Conformance

A package or app is conformant iff: it imports exactly one `ui` package (its brand's); it defines no component that already exists upstream; it contributes no brand-scoped substrate; adopted/forked products converge all surrounding chrome, inspectors, dialogs, and Settings onto `@hanzo/ui` + `@hanzo/design` + unified Hanzo Settings with zero third-party branding outside legal notices; agent-capable surfaces render declarative panels via `@hanzo/ui/a2ui` (`HIP-1415`); and (for migration PRs) it passes the visual-regression gate. The `@hanzo/gui` developer reference is the gui-docs Architecture page; this HIP is the binding form.

## Security Considerations

The web3 substrate (`@hanzo/gui-web3`) is the single place key-handling primitives (wallet connect, hardware-wallet bridge, address entry) live, so security review and supply-chain scrutiny concentrate on one audited module rather than N brand forks. Brand packages, holding only tokens and compositions, carry no key-handling surface. Agent-generated panels rendered via `@hanzo/ui/a2ui` (`HIP-1415`) enforce an allowlisted declarative catalog with zero `eval`, zero raw HTML injection, safe URL/JSON-Pointer validation, and scoped `action.event.context` submission under `HIP-0528` authorization.

## References

- [HIP-0036 — CI/CD Build System Standard](./hip-0036-ci-cd-build-system-standard.md)
- [HIP-0115 — Hanzo Frontend Delivery](./hip-0115-hanzo-frontend-delivery.md)
- [HIP-0528 — Mods: The App SDK](./hip-0528-mods-the-app-sdk.md)
- [HIP-1413 — Hanzo Audio — Real-Time DSP and Synchronization](./hip-1413-hanzo-audio.md)
- [HIP-1414 — Hanzo OS — Native and Web Runtime](./hip-1414-hanzo-os-runtime.md)
- [HIP-1415 — Generative UI Protocol (A2UI 1.0)](./hip-1415-generative-ui-a2ui-protocol.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
