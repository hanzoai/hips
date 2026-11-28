---
hip: 1064
title: Flow — The Canvas Plane
author: Hanzo AI
type: Standards Track
category: Interface
capability: flow
status: Final
implementation-go: shipped
created: 2026-08-20
requires: HIP-0026, HIP-0106, HIP-0119, HIP-0139
---

# HIP-1064: Flow — The Canvas Plane

## Abstract

Hanzo Flow is the visual agent-workflow product — a canvas, a graph engine and a
component library — and it lives in its own repository, `hanzoai/flow`, written in
Python. `/v1/flow` is the cloud's endpoint onto it.

This HIP specifies what the endpoint adds and, more importantly, what it refuses to
add. The cloud contributes exactly three things: identity, the tenant boundary,
and the unified surface. It contributes no data model, because a plane that
remodels a product's shapes can drift from them. The implementation is
`hanzoai/cloud` `apps/flow`.

## Motivation

Two failure modes bracket this kind of endpoint.

The first is reimplementation: cloud grows its own workflow model beside the
product's, and the two diverge until a graph saved through one cannot be read
through the other. The second is the honest-looking document: an address list is
authored for the product's full intent, published, and answers nothing —
measured, an authored spec for this product carried paths that returned a
route-level 404 everywhere they were probed. A client cannot tell an unimplemented
operation from a broken one.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as
in RFC 2119.

### The product owns its shapes

Every operation is a typed passthrough. Responses relay the product's own payloads
verbatim — a workflow is the product's workflow object, a page is its own
pagination envelope, a run is its own run response. This plane MUST NOT remodel
them, and therefore cannot drift from them.

Typing here describes the envelope and the address, not the product's interior.
That is the whole point of the relay: the schema this plane publishes is a
promise it can keep.

### The tenant boundary is the product's own project

The product runs as a single shared deployment reached with one platform
credential, so the org boundary MUST be enforced in the cloud, on a primitive the
product already has: each org's workflows live in a project named by the org id,
resolved server-side per request.

Consequently:

- The org comes from the validated principal (HIP-0026) and is never an input
  field.
- A create pins the project server-side. A caller cannot name one.
- Every per-workflow read or mutation verifies the workflow is in the caller's
  project and answers 404 otherwise. **A foreign id and an unknown id MUST be
  indistinguishable**, so existence never leaks.
- The project primitive itself gets no route. Exposing it would hand a caller the
  address of another org's project, which is the one thing the boundary rests on.

### Failure is attributed correctly

- No validated principal: refused before any upstream byte.
- The upstream refusing the platform credential: **503**. That is a deployment
  fault, and reporting it as an authorization failure would send the caller to
  debug their own credentials for a problem they cannot see.
- Upstream 5xx: 502. Unreachable upstream: 503.

An empty platform credential is a valid posture for a development deployment and
MUST NOT be treated as an error at mount.

### The honest slice

What is mounted is the subset the product's server genuinely answers, each
operation proven against a live backend before it shipped. Everything else gets
**no route at all** — a smaller true surface rather than a larger fake one — and
the refused families are a closed ledger with a reason each
(`apps/flow/typed_wire_test.go:46`), measured against the live router: 404 there,
absent from the document.

The reasons fall in two groups, and the distinction is normative because the
remedies differ:

1. **Primitives this product does not have.** The authored intent carried a
   component model, connection, trigger-queue and key-value vocabulary from a
   different lineage. Those belong to capabilities that exist elsewhere in the
   fleet — connectors at `/v1/connectors` (HIP-1065), triggers and the piece
   runtime on the automation plane (HIP-1063), keyed storage in its own product.
   Such a family MUST NOT be revived here; it is already served.
2. **Product surface not yet proven against a real backend.** These may ship, and
   shipping one is a deliberate edit to the ledger plus an operation proven
   against a live server. Never a drive-by.

Every route on this surface is a typed operation and the count of untyped routes
is held at zero, so a raw handler added later fails rather than shipping without a
schema.

The addresses are the operations at `/v1/flow` (plugin/flow/openapi.json):
workflows (list, create, get, patch, delete), runs (start, list), and the
`/status` reachability lens.

### What it owns, and what a run costs

The capability owns no store: workflows and runs live in the product's own
database upstream, and the honest slice reads them back verbatim.

It is metered. The plugin declares `Price: cloud.Metered`
(plugin/flow/main.go:23), and the unit is one **run**. Running a workflow
executes its whole component graph upstream, and those components call model
providers, so the meter sits on `POST /v1/flow/runs` and nowhere else —
everything else is bookkeeping against rows already held (apps/flow/billing.go).
The price per run is the deployment's `CLOUD_FLOW_FEE_CENTS_RUN` (then
`CLOUD_FLOW_FEE_CENTS`, then the platform default
`cloud.DefaultResourceFeeCents`, 100 cents). The gate authorizes exactly the
amount the meter debits — one fee read serves both, so the number a caller is
refused for and the number they are charged cannot drift — and the debit lands
through the resource meter after the upstream returned: work that never ran is
work nobody owes for.

It publishes no events on the platform bus, so a customer's webhooks (HIP-1310)
receive nothing from it, and it emits nothing to observability beyond the
request span every route gets.

The stage is `ga` — the manifest row declares none, and absent is `ga`
(HIP-0139 §8).

The product implementation is `hanzoai/flow`. Upstream source and license attribution remain in its legal and source notices; the public product, graph vocabulary and component catalog use Hanzo branding. The cloud side forks none of it — every operation is the typed passthrough this HIP already requires.

### Durable graph execution profile — target standard

This profile is normative for new graph execution integrations, including
creative, model, agent, business and developer workloads. The existing shipped
wire and metering described above remain the baseline until a migration is
implemented and verified. This profile is not a claim that the new execution
path is currently served.

#### Ownership and compilation

Flow owns graph definitions, revisions, visual canvas, component registry,
typed connections, graph import/export and interactive authoring. Workflow
(HIP-1062), implemented by `hanzoai/tasks`, owns durable run history, activity
scheduling, task queues, workers, heartbeats, timers, retries, cancellation,
signals and recovery. Auto (HIP-1063) owns event triggers and autonomous
business automation. MQ/pubsub own message delivery; Base and VFS/S3 own
resource metadata and binary objects. Flow MUST NOT implement a competing
durable job scheduler, copy Tasks' state as authority, or treat the browser
or graph engine process as the durable run.

A graph revision MUST compile to a deterministic execution plan containing
typed input/output ports, pinned component versions, dependency edges,
conditional branches, bounded fanout/fanin, explicit iteration limits,
timeouts, retry policy, resource requirements and permission declarations.
Compilation validates graph connectivity, port schemas, cycles (only explicit
bounded loop constructs permitted), missing capabilities and policy. A plan
is immutable for the lifetime of a run; edits create another revision.
Workflow replay MUST make the same scheduling decisions from recorded inputs
and history. Nondeterministic model, clock, random, IO and external operations
MUST be activities with recorded results, never unrecorded workflow logic.

The graph can be authored visually, from an SDK, imported from an approved
node pack or produced by an agent. All forms MUST normalize to the same
versioned graph and component registry. Import MUST validate types, versions,
licenses and permissions, report unsupported nodes and preserve unresolved
metadata. No automatic execution on import. The Studio advanced view is a
Flow view, not a parallel graph product. Domain renderers and tensor/model
graph executors are activity implementations, not durable runtimes.

#### Execution contract

A run request carries a graph revision, typed inputs or authorized asset
references, idempotency key, placement/residency requirements, budget and
execution policy. The validated principal supplies org and actor; a caller
MUST NOT select a foreign tenant. Resolve and pin the graph and input assets
before accepting. Return the durable Workflow run ID and a Flow projection;
duplicate submission with the same key and same normalized inputs MUST resolve
to the same run. Reuse of the key with different inputs MUST fail.

The platform owner of the embedded Tasks engine accepts the workflow using
its existing interface. Flow does not open or share the engine's store.
Nodes become activities or child workflows, not arbitrary execution on the
control plane. Activities use scoped credentials, declare resource requirements
and resolve compatible CPU/GPU/local/remote workers through the existing
compute and sandbox services. Large binary inputs and outputs are referenced
through authorized immutable asset IDs; do not copy media or tensors into
workflow histories. Flow projects the authoritative run state, activity attempts,
outputs, failures and review signals. Read views MUST survive graph server,
worker and browser restarts. Run state vocabulary is mapped from Tasks, not
invented as a separate state machine.

Pause, approval and human review MUST use durable waits/signals; a graph
must not occupy a worker while waiting for a human. Retry only transient
failures, with bounded backoff and deadlines. Non-retryable schema, policy
or missing-capability errors fail with typed reasons. Cancellation propagates
to children/activities and prevents new commits. External side effects use
idempotency and reconciliation; exactly-once delivery MUST NOT be promised.
Checkpoints and output hashes permit work to resume after worker eviction.
Cache only pure operations with key including inputs, code/model/component
versions, configuration, scope and placement; never reuse outputs across
unauthorized tenants. A completed result requires verified durable readback.

#### Standard component catalog

Each component manifest declares stable Hanzo namespace, version, schema,
artifact/data types, implementation digest, supported placements, permissions,
side effects, deterministic/cacheability classification, resource limits,
retry/cancellation behavior, license and test fixtures. A node references
the same registered SDK/MCP capability as its non-graph callers. Tool nodes
invoke the existing authorized MCP infrastructure. Custom code runs in
exec/functions isolation; no ambient filesystem, network, secrets or
unreviewed package install. Model nodes use the existing Engine/Enso gateway
and model discovery. Zen plans; Kai supplies typed decisions; deterministic
policy authorizes execution. A decision cannot grant a permission the principal
does not hold.

The initial library MUST define the following families, with support reported
per implementation rather than guessed:

| Family | Representative nodes |
|---|---|
| Control | input, validate, branch, map, join, bounded loop, approval, checkpoint, output |
| Agent | plan, reason, decide, retrieve, memory read/write, tool call, structured extraction, evaluate |
| Inference | text, embedding, image, video, speech, music, sound, 3D, model graph, batch |
| Asset | import, probe, search, hash, relink, rights check, version, persist |
| Image | layer, mask, crop, resize, composite, background removal, inpaint, upscale, color |
| Film | scene detect, transcript align, rough cut, timeline edit, proxy, render, encode |
| Effects | composition, template, keyframe, animation, overlay, alpha render |
| Clips | highlight, silence remove, reframe, captions, translate, short-form variants |
| Audio | isolate, denoise, normalize, mix, speech, authorized voice synthesis, score |
| Business | commerce/CRM record, connector, review, schedule request, publication |
| Developer | sandbox code, artifact build, test, inspect, deploy through authorized capability |

The media catalog is independently implemented from approved components.
There is no mandatory external editing suite, separate model scheduler or
copyleft editor dependency. All product-facing node names and UI are Hanzo
branded; legal provenance is retained in dependency notices. Graph import
compatibility MAY support external technical formats, but MUST NOT make
external product branding or runtime a dependency of the core.

#### Triggers, metering and lifecycle

Auto registers event subscriptions and schedule intents on the existing
platform services and starts Flow graphs through the same durable run
submission contract. Events carry version, ID, source, tenant scope, causal
reference and timestamp. Deduplicate on event/trigger/graph revision and
enforce bounded fanout. An event acknowledgment MUST NOT be used as proof
that the graph succeeded. The authoritative outcome is the Tasks run and
activity receipts. Where lifecycle events are introduced, emit them through
the existing bus/outbox pattern after durable state changes; they are a
new served capability requiring tests, not a claim about the current wire.

Retain the existing Flow run fee contract until explicitly migrated; do not
silently change a published pricing unit. Authorize budget before dispatch,
record actual model/compute/storage usage using existing meters, and deduplicate
charges by durable operation/attempt receipt. Failed submissions are not
successful executions. Report any intentional fee plus underlying usage
clearly and avoid charging twice for the same unit. Graph editing itself
does not create compute charges. An unavailable engine must fail closed.

#### Migration and acceptance

First pin current graph serialization and current wire behavior. Implement
the durable compiler and worker adapter in the owning repositories; shadow
validation MAY compare plans but MUST NOT double-execute side effects.
Move execution behind the existing run operation only after old clients
can read the resulting run projection. Preserve historical graph/run reads.
Do not expose new API routes, nodes or MCP tools until actually implemented
and conformance-tested. The existing closed refusal ledger and typed operation
tests remain authoritative.

Acceptance requires: a real image-to-film-to-effects-to-clips graph with
editable outputs; an agent graph with tool call and decision; a scheduled
business graph; a custom isolated code node; graph server and worker restart
mid-run; deterministic workflow replay; checkpoint recovery; cancellation;
human approval without worker occupation; duplicate submission and external
side-effect reconciliation; bounded loops/fanout; local-only placement
denial; cross-tenant isolation; accurate billing and durable artifact readback.
Record graph revision, run ID, activity receipts, output hashes and test
command/date. No mock render, fabricated output, hidden remote fallback or
independent run database can satisfy acceptance.

## Rationale

The alternative to a shared deployment with a cloud-side boundary is one
deployment per org. It gives isolation by construction and costs a per-org
lifecycle, a per-org credential, and idle capacity for every org that has drawn
one graph. The project-per-org boundary keeps a single deployment and puts the
isolation in tested code paths on the cloud side, where the identity already is.

## Security Considerations

One shared upstream credential means the upstream cannot distinguish tenants; the
endpoint is the only thing that can. Two properties carry it: the project is pinned
server-side on write, and every per-workflow operation passes an ownership check
whose negative answer is identical to the not-found answer.

The credential itself is delivered from the key store into the process
environment and never appears in a response. An upstream rejection of it is
reported as a deployment fault precisely so that a misconfigured credential can
never be mistaken for a caller-side authorization result.

## References

- HIP-0026 — Identity and Access Management
- HIP-0106 — Hanzo Plugin Contract
- HIP-0119 — Hanzo Service Conventions
- HIP-1063 — Auto — Flows That Run Themselves
- HIP-1065 — Connectors — A User's Own Credentials

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
