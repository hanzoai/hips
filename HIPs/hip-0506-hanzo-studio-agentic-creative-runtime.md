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
workspace and asset catalog of Hanzo OS. It exposes four independently testable
editor profiles: **Hanzo Image**, **Hanzo Film**, **Hanzo Effects**, and
**Hanzo Clips**. Each is an interactive, programmable, nondestructive editor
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

Studio is a workspace, not a replacement operating system. Image, Film, Effects
and Clips are the public product names and editor profiles. The four editors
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

The editor profiles are initially part of this standard and the Studio public
implementation. Separate HIPs and repository ownership MAY be split only once
distinct maintained public implementations exist. Reusable libraries MUST
remain public, forkable and usable without the managed product. The managed
product MUST implement this contract rather than become its only definition.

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

### 3. Shared resource and asset contract

Use the existing schema/base resource surface and authenticated principal.
Resource names below are proposed schema identifiers, not pre-existing routes.
Register the canonical types and expose their served projections through the
platform operation registry. Do not invent an alternate CRUD API.

| Resource | Required content |
|---|---|
| creative_project | ID, workspace, title, profile, current revision, manifest |
| creative_asset | Immutable content ID, storage reference, MIME/format, size, source, rights, metadata |
| creative_document | Native editor snapshot reference and normalized editable structure |
| creative_timeline | Stable track/clip IDs, rational timebase, source ranges, effects, audio/caption tracks |
| creative_composition | Layer graph, property/keyframe data, assets and render settings |
| creative_template | Versioned parameter schema, project/graph reference, preview and required capabilities |
| creative_brand | Versioned tokens, approved assets, fonts, rules and locale variants |
| creative_revision | Parent revision(s), immutable manifest hash, operation receipt, native state refs |
| creative_operation | Actor, typed command, inputs, before/after revision, status and error |
| creative_review | Exact revision/output hash, reviewer, comments, disposition |
| creative_publication | Destination, authorized revision, status, external receipt |
| creative_license | Source attribution, terms, consent and permitted use |

Tenant ownership is resolved from IAM and MUST NOT be trusted from an input
field. Personal and business workspaces are separate scopes under the same
contract. Every reference MUST be checked against authorized scope. Unknown and
foreign IDs MUST have indistinguishable not-found responses.

Original binaries are immutable objects; metadata references them rather than
embedding them in database records. Use the canonical Hanzo VFS/S3 disk and
journal architecture. The working set, proxy cache and temporary render output
are distinct from durable originals and committed exports. Garbage collection
MUST preserve referenced assets and active runs; caches MUST be bounded and
regenerable. Save atomically, retain recoverable revisions, preserve native
format data and unknown extensions. No silent flattening or lossy conversion.

Represent time as integer ticks or rational timestamps with an explicit
timebase; never accumulate floating-point frame positions. Represent color
space, transfer, alpha representation, sample rate, channel layout, pixel
aspect and orientation explicitly. Assets record checksums, source range,
provenance and rights. A project pins engine/adapter and schema versions,
native snapshots, referenced assets and optional Flow revision. Interchange
does not replace native state; unsupported fields MUST be reported and preserved
where representable.

### 4. Typed creative standard library

Rust SHOULD own portable performance-critical primitives. TypeScript/Go SDKs
and Python bindings project the public contract; WASM and native bindings
share semantic tests. Use the existing Hanzo SDK/package conventions and avoid
publishing a package name until ownership is checked. A shared creative library
MUST provide asset import/probe/search, project/session/revision management,
image/layer commands, timeline commands, compositing, audio, color, preview,
render, interchange, provenance and policy hooks. Implement adapters over the
selected approved upstream engines before consolidating codecs or renderers.

Each command declares stable ID, version, typed input/output, target type,
permissions, effects, reversibility, execution modes and resource requirements.
Expose discovery plus curated high-level commands to agents; generate lower
level schemas from the same registry. The UI, CLI, SDK, MCP and Flow nodes
MUST dispatch the same command semantics, not separate simulated operations.

Example command envelope (illustrative wire shape, to be registered):

```json
{
  "project_id": "p_01",
  "target_id": "timeline_01",
  "command": "creative.timeline.clip.trim",
  "version": 1,
  "expected_revision": "rev_42",
  "idempotency_key": "op_01",
  "parameters": {"clip_id": "c_12", "source_in": 24, "source_out": 96, "timebase": {"num": 1, "den": 24}}
}
```

The dispatcher validates permissions, input, revision, policy and capability;
invokes the adapter; verifies the result; atomically commits the revision
and receipt. Concurrent edits MUST either merge with proven structured
semantics or return a conflict; no last-writer-wins overwrites of native
documents. Agent turns support preview, grouped undo and rollback where
reversible. Irreversible side effects use separate activities and policy gates.
Receipts include actor, operation, revisions, engine/version, asset hashes,
run/activity ID when applicable, charges and error details. A retry MUST NOT
apply the edit twice.

Tool discovery MUST distinguish headless engine commands, interactive UI
commands and unsupported commands; no promise that every UI action is headless.
Preview APIs MUST expose frames, regions, contact sheets, audio waveforms and
structured edit diffs where supported. Agents MUST inspect rendered results
when validating visual edits. Undo history and project recovery are first-class.

### 5. Hanzo Image — raster and layered image profile

**Purpose:** manual and agent-directed nondestructive image editing,
photography, product imagery, design assets and batch image production.

The Image profile MUST support an editable document with stable layer IDs,
raster/text/vector/adjustment layers as supported, transforms, masks, selection,
blend modes, opacity, crop/resize, color corrections, filters, undo/redo,
atomic save and export. An operation on a selected region MUST NOT change
unselected pixels unless declared by the operation. Preserve original assets.
Native project state, PSD import/export, PNG/JPEG/WebP/TIFF and alpha/ICC
metadata MUST be covered by an explicit compatibility matrix. Unsupported
format features MUST produce a warning, not silent loss.

Canonical command families: `creative.image.open`, `crop`, `resize`,
`select`, `mask`, `composite`, `adjust`, `filter`, `export`;
`creative.layer.add`, `transform`, `reorder`, `remove`.
Exact IDs and schemas are generated by the command registry.

Iro image generation/editing MUST enter the project as a new editable
layer or masked nondestructive operation with source and generation metadata.
Segmentation, background removal, inpainting, expand, upscale and product
variants are capability-discovered operations, not fabricated availability.
Batch processing MUST compile to Tasks activities over a manifest of asset
references with per-item results, partial failure reporting and bounded fanout.

Required UX: canvas, zoom/pan, layer and properties panels, history, asset
browser, mask/selection tools, visual before/after, agent panel and editable
handoff from Chat. Required tests: layer/mask round-trip, unaffected pixels,
color and alpha fidelity, unsupported PSD feature report, crash recovery,
undo of an agent turn, and a real batch product-photo export.

### 6. Hanzo Film — nonlinear video profile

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

### 7. Hanzo Effects — motion graphics and compositing profile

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

### 8. Hanzo Clips — conversational short-form video profile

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

### 9. Creative model and workflow integration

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

### 10. Durable renders and business automation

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

### 11. UI, CLI and SDK projections

The shared Hanzo UI/design system governs navigation, typography, dark theme,
identity, accessibility, keyboard interaction and responsive layouts. Studio
provides a chat-first home, asset/project browser, presets, review and
Advanced Flow canvas. Image, Film, Effects and Clips expose specialized
editor layouts with the same assets and history; Chat returns editable projects
when the capability exists. User-visible capability badges distinguish native,
headless, local, browser and cloud support. Render and automation status MUST
reflect actual durable state, not progress animations unrelated to execution.

The existing `hanzo studio` CLI remains the entry point for creative catalog
and workflows; generated typed SDK/CLI/MCP projections MUST expose editor and
render operations only after they are served and tested. Use the standard
resource API for CRUD and the existing Flow/Workflow interfaces for execution.
No parallel authentication, model configuration or settings store.

### 12. Placement, security and licensing

Support native macOS/Windows/Linux and browser WASM only for conformance-tested
capabilities, with mobile/remote surfaces using the same project contract.
Use Hanzo OS images, hanzod, containerd/k3s and Visor for isolated managed
execution; no Docker daemon requirement. GPU placement MUST reflect actual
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

### 13. Conformance and release

Publish a capability matrix per engine/version/platform: interactive,
headless, browser, local and cloud; each entry is supported, partial or
unavailable, with test evidence. A feature MUST NOT be declared shipped
until a real operation and persisted output are verified. Use reference
projects and golden frames, rational timeline fixtures, round-trip loss
reports, crash/retry/replay tests and malformed input corpora.

Initial acceptance targets (not measurements): exact frame/sample timing on
supported fixtures; 100% expected serialization and supported export validity;
zero silent unsupported-data loss; zero cross-tenant reads; zero duplicate
committed side effects in retry/failure tests; p95 under 100 ms for lightweight
warm commands on declared reference hardware; 30 FPS cached 1080p proxy
playback on declared reference hardware; at least 95% successful completion on
a versioned scoped agent benchmark. Measure and publish fixture, hardware,
engine/model version, command and date. GPU generation and encoding performance
have separate budgets. Fail rather than claim unmeasured parity.

Implementation order: (1) upstream legal/build audit and shared SDK/asset
contract, (2) Image and Film headless/native vertical slices, (3) Flow
compilation to Tasks and node catalog, (4) Clips and Effects, (5) unified UI
and native/browser matrix, (6) real commerce and CRM workflows, (7) security,
performance, release evidence and documentation. Prefer small reviewable PRs;
avoid a wholesale engine rewrite.

## Rationale

A standard library makes creative operations reusable without requiring every
caller to install an editor or adopt a private project format. Keeping Flow's
graph separate from Tasks' run history permits visual, code-authored and agent
workflows to survive process failure without duplicating orchestration. The
four profiles are independently testable while the shared catalog and runtime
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
- HIP-0504 — Unified Design System
- HIP-0511 — Model Families
- HIP-1061 — MQ
- HIP-1062 — Workflow
- HIP-1063 — Auto
- HIP-1064 — Flow
- HIP-1104 — Base
- HIP-1332 — Kai
- HIP-1337 — Space
- HIP-1342 — Disk
- HIP-1343 — Visor
- HIP-1347 — Event-Driven Agent Reliability

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
