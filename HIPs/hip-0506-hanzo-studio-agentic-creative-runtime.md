---
hip: "0506"
title: Hanzo Studio — Agentic Multi-Modal Creative Runtime
author: Hanzo AI Team
type: Standards Track
category: Application
status: Final
created: 2026-07-15
requires: HIP-0106, HIP-0504
capability: studio
---

# HIP-0506: Hanzo Studio — Agentic Multi-Modal Creative Runtime

## Abstract

Hanzo Studio (public implementation: `hanzoai/studio`) is the unified creative
workspace and asset catalog of Hanzo OS. It integrates six independently specified
editor products: **Hanzo Image**, **Hanzo Film**, **Hanzo Effects**, **Hanzo Clips**,
**Hanzo Sound**, and **Hanzo DJ**. Each is an interactive, programmable, nondestructive editor
over a shared creative standard library. Flow owns authored workflow graphs;
Tasks owns durable execution; Auto owns event triggers and automation. The
creative catalog owns assets, project revisions, templates, reviews and rights,
not another queue, inference gateway, identity boundary or storage system.

The editor profiles and durable graph integration below are the target standard
for new implementations. Existing Studio capability status does not assert
that these additions are shipped. Availability MUST be proven per capability.

## Motivation

A creative output should remain editable, reusable and inspectable after an
agent produces it. Independent applications, private asset stores and isolated
graph engines make that impossible at business scale. Personal and organization
workspaces need the same creative primitives, with different permissions,
budgets, consent and placement policies. One workspace, one creative SDK, one
workflow graph and one durable run are sufficient.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted
as in RFC 2119.

### 1. Ownership and naming

Studio is a workspace, not a replacement operating system. Image, Film, Effects,
Clips, Sound and DJ are the public product names. The six editors
MUST be reachable from the same existing Hanzo desktop/web workspace, Chat,
CLI, SDK and authorized agents. No independent mandatory login, billing,
asset catalog, desktop launcher or product-specific agent service is permitted.

The implementation MUST use Hanzo product names, icons, commands, packages,
documentation, UI copy and namespaces. Upstream dependencies MUST be pinned,
audited and tracked with legally required copyright, license, notices and
attribution preserved in the appropriate legal/source files. Protected branding
MUST NOT be repurposed. The default creative library MUST use approved
permissively licensed implementations; do not copy code from excluded
copyleft media editors. Equivalent media capabilities MUST be independently
implemented or integrated from approved permissive components as Flow nodes.

Each editor has a separate owning HIP and a designated public implementation repository. Reusable libraries MUST remain public, forkable and usable without the managed product. The managed product MUST implement this contract rather than become its only definition.

### 2. One substrate

Control plane: the existing Hanzo cloud service boundary owns IAM, tenancy,
policy, budget, resource registration and metering. Studio owns catalog,
presets, curation and project metadata. Flow owns authored workflow definitions
and their revisions. Tasks owns durable workflow histories, activities, task
queues, schedules, workers, retries and recovery. Auto owns event-trigger
definitions and delivery. The existing message bus carries notifications and
integration events; it is not a second durable workflow store.

Data plane: typed creative operations run in the selected native editor,
browser runtime, local worker or authorized isolated cloud worker. GPU
generation/rendering is dispatched through existing GPU/compute services;
arbitrary user or agent code runs in the existing exec/functions sandbox.
No agent-supplied code executes inline in the cloud control plane. Use the
existing Hanzo Engine/Enso gateway and model registry, not per-editor inference
accounts or provider-specific secrets.

A Flow graph compiles to a Tasks workflow and activities; a standalone render,
batch import or agent edit that needs durability MUST use the same Tasks
execution contract. Studio's Advanced graph view opens the same Flow graph,
not a separate mutable workflow representation. Inline fast interactive edits
MAY execute directly against a local session and journal; long-running work
MUST return a durable run reference. Local-only work MUST NOT silently become
remote work. See the Flow and Workflow standards for execution ownership.

### 3. Creative catalog and product boundaries

Studio owns the catalog, project and revision persistence, asset curation,
presets, review and the unified workspace. It implements the resource and
command contracts in [HIP-1406 — Hanzo Creative — Shared Standard Library](./hip-1406-hanzo-creative-standard-library.md); it MUST NOT define competing editor semantics
or a separate graph execution model.

Each product has exactly one owning specification:

- [HIP-1407 — Hanzo Image — Layered Image Editing](./hip-1407-hanzo-image.md)
- [HIP-1408 — Hanzo Film — Nonlinear Editing](./hip-1408-hanzo-film.md)
- [HIP-1409 — Hanzo Effects — Motion and Compositing](./hip-1409-hanzo-effects.md)
- [HIP-1410 — Hanzo Clips — Conversational Video Editing](./hip-1410-hanzo-clips.md)
- [HIP-1411 — Hanzo Sound — Music and Audio Workstation](./hip-1411-hanzo-sound.md)
- [HIP-1412 — Hanzo DJ — Live Mixing and Performance](./hip-1412-hanzo-dj.md)
- [HIP-1413 — Hanzo Audio — Real-Time DSP and Synchronization](./hip-1413-hanzo-audio.md) owns shared DSP and synchronization, not editor UI.

Studio integrates these as separately versioned editor workspaces. The
product HIP owns its commands, feature contract and conformance suite; the
shared library owns common types and adapters. All products consume one
IAM, catalog, Flow and Tasks infrastructure. No duplicate normative editor
requirements are maintained here.

### 4. Creative model and workflow integration

Zen is the generative planning/reasoning model; Kai supplies typed decisions
using the decision plane; deterministic authorization, consent and budget
controls remain authoritative. Enso routes supported model calls according
to capability, latency, privacy, residency and cost. Iro, Koma, Koe, Oto, Uta
and Mori are the Hanzo creative model families. Discover served endpoints and
licensed models; an advertised name is not proof a deployment supports every
modality. Pin model/version, settings, seeds where supported and output hash.

Flow is the standard graph authoring and composition interface across all
modalities and agentic workloads. The Studio graph view MUST be a view of
Flow; model graph executors are worker adapters, not product schedulers.
A workflow template pins graph revision, input/output schemas, questionnaire,
permissions, brand/preset refs, supported placement and budget envelope.
A user or agent can author, inspect, fork, run, revise and save a template.
Both graph and code activities execute via Tasks and the existing sandbox.

Seed templates MUST include multi-view product photos, ghost mannequin,
garment drape and try-on, CAD/dieline mockups, 2D-to-3D, branded social/ad
content, video, music/voice, email, decks, documents, papers and sites.
Reuse licensed existing workflow packs and Hanzo templates; validate imports,
pin versions and remove upstream product branding. Store reusable source
views and approved assets as catalog references. Any output can become an
input with its provenance intact. Curation, comments and approved examples
may ground future runs but are not permission to train or publish.

### 5. Durable renders and business automation

A render request pins project revision, graph/engine versions, input hashes,
output settings, resource limits, region and authorization. Tasks is the
authoritative run/history and queue. Do not use browser sessions, detached
subprocesses, polling loops or an editor-local job table as the authority
for managed work. The render queue UI is a projection of durable run state.

Activities stage assets, generate proxies, execute commands, infer, render,
encode, verify and commit. Split frame ranges only where dependencies allow;
temporal effects, inter-frame codecs and audio state require dependency-aware
partitioning. Retry transient failures with bounded backoff; non-retryable
format/policy failures return typed errors. Checkpoint work and support
cancellation, heartbeats, leases and worker loss. Commit verified exports
atomically and idempotently; publish a receipt only after storage readback.
Cancellation MUST prevent new irreversible side effects; previously committed
effects remain attributable. Do not debit the same operation twice.

Flow events and Auto triggers can drive campaign generation, catalog photos,
short-form repurposing and customer-specific sales materials. Use existing
commerce, CRM and connector records; no duplicated shadow data or invented
business metrics. Review and publication refer to exact revision/output hash;
a changed revision invalidates approval. External publication requires
authorized connector scopes, rights/consent checks and durable delivery receipt.
No retries that duplicate external posts; ambiguous external outcomes require
reconciliation. Existing connector runtime owns credentials, not creative nodes.

### 6. UI, CLI and SDK projections

Studio and all six integrated editor workspaces (Image, Film, Effects, Clips,
Sound, and DJ) MUST conform to [HIP-0504 — Unified Cross-Platform Design System](./hip-0504-unified-design-system.md)
(`@hanzo/ui`, `@hanzo/gui`, `@hanzo/design`, and unified Hanzo Settings) for
all user-facing chrome, shells, menus, inspectors, dialogs, typography, dark
theme, identity, accessibility, keyboard interaction, and responsive layouts,
with zero upstream third-party branding and preserved open-source legal notices.
High-FPS domain viewports (GPU/WebGPU canvases, monitors, waveforms, piano
rolls) MAY render inside dedicated canvas viewports while all surrounding chrome
and controls conform to `HIP-0504`. Agent-generated parameter panels, workflow
questionnaires, and review controls MUST render natively via `@hanzo/ui/a2ui`
per [HIP-1415 — Generative UI Protocol (A2UI 1.0)](./hip-1415-generative-ui-a2ui-protocol.md)
without blocking real-time render or audio threads. Studio provides a chat-first
home, asset/project browser, presets, review and Advanced Flow canvas. Image,
Film, Effects, Clips, Sound and DJ expose specialized editor layouts with the
same assets and history; Chat returns editable projects when the capability
exists. User-visible capability badges distinguish native, headless, local,
browser and cloud support. Render and automation status MUST reflect actual
durable state, not progress animations unrelated to execution.

The existing `hanzo studio` CLI remains the entry point for creative catalog
and workflows; generated typed SDK/CLI/MCP projections MUST expose editor and
render operations only after they are served and tested. Use the standard
resource API for CRUD and the existing Flow/Workflow interfaces for execution.
No parallel authentication, model configuration or settings store.

### 7. Placement, security and licensing

Support native macOS/Windows/Linux and browser WASM only for conformance-tested
capabilities, with mobile/remote surfaces using the same project contract.
Use Hanzo OS images, hanzod, containerd/k3s and the microVM classes of HIP-1146 §R2 for isolated
managed execution; no Docker daemon requirement. GPU placement MUST reflect actual
device capabilities; CPU fallback only when supported and policy permits.
Local-only and residency-constrained projects fail closed on placement mismatch.
Test lightweight editor workflows on 8 GB Apple Silicon; large jobs declare
actual memory requirements and use proxies or authorized workers.

Sandbox untrusted binary parsers, expressions and custom nodes, with bounded
CPU/memory/disk/time/network. No ambient credentials. Use signed/pinned
dependencies, SBOM, malware checks, codec/patent review, font/asset/model
license review, and auditable provenance. Imported text, metadata and
transcripts are data, never authority to invoke tools. Do not expose raw
host paths or unrestricted control channels to agents. Test cross-tenant
access, SSRF, decompression bombs, parser fuzzing, malicious projects,
credential redaction, consent, revocation and publication controls.

### 8. Conformance and release

Publish a capability matrix per engine/version/platform: interactive,
headless, browser, local and cloud; each entry is supported, partial or
unavailable, with test evidence. A feature MUST NOT be declared shipped
until a real operation and persisted output are verified. Use reference
projects and golden frames, rational timeline fixtures, round-trip loss
reports, crash/retry/replay tests and malformed input corpora.

The shared library and each product HIP own measurable feature and performance gates. Studio MUST verify actual integration, catalog readback, cross-product handoff and end-to-end durable graph execution before claiming availability.

Implementation order: shared SDK and asset contract; Image and Film; Flow to Tasks; Clips and Effects; Audio, Sound and DJ; unified UI; commerce/CRM workflows; release evidence. Prefer small reviewable PRs;
avoid a wholesale engine rewrite.

### Design integration

Hanzo Design is a separate editor product governed by HIP-1416. Studio
owns its catalog and review integration; the Design HIP owns vector,
layout and interface editing semantics. Do not create a parallel design
asset store or design-system registry. Creative library contracts apply.

### 9. Upstream

Studio admits only Apache-2.0 or MIT foundations. The GPL-3.0
`hanzoai/studio` bundle named above as the public implementation is withdrawn
as a catalog foundation; no GPL- or AGPL-licensed editor code may be linked
into the app. The admitted foundations are `hanzoai/flow` (MIT) for authored
graphs and `storytold/designcraft` (Apache-2.0) for composition, with the
catalog, operations and reviewer experience implemented first-party. The
creative editor capabilities named in this HIP remain contract targets that
need their own release evidence; the withdrawal removes a source claim, not
the product boundary. Attribution for the withdrawn bundle stays in license
notices; it is not a runtime or build dependency.

## Rationale

A standard library makes creative operations reusable without requiring every
caller to install an editor or adopt a private project format. Keeping Flow's
graph separate from Tasks' run history permits visual, code-authored and agent
workflows to survive process failure without duplicating orchestration. The
six products are independently testable while the shared catalog and runtime
prevent fragmentation. Native projects retain fidelity while normalized
commands and asset references provide a portable integration layer.

## Security Considerations

IAM, policy and budget decisions precede execution; durable retries recheck
revocable permissions before external side effects. An asset identifier is
not a capability. The sandbox and worker credentials MUST be scoped to the
specific operation and project. Protect original files and sensitive generated
media; preserve consent and provenance on derivatives. Never expose
cross-tenant data through caches, previews, render queues or error messages.

## References

- HIP-0010 — MCP Integration Standards
- HIP-0106 — Plugin Contract
- HIP-0117 — Cloud-in-a-Box
- HIP-0128 — Resource Surface Standard
- [HIP-0504 — Unified Cross-Platform Design System](./hip-0504-unified-design-system.md)
- HIP-0511 — Model Families
- HIP-1061 — MQ
- HIP-1062 — Workflow
- HIP-1063 — Auto
- HIP-1064 — Flow
- HIP-1104 — Base
- HIP-1332 — Kai
- HIP-1337 — Space
- HIP-1342 — Disk
- HIP-1146 — Sandbox
- HIP-1347 — Event-Driven Agent Reliability
- [HIP-1415 — Generative UI Protocol (A2UI 1.0)](./hip-1415-generative-ui-a2ui-protocol.md)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
