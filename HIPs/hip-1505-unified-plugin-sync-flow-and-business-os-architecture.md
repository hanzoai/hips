---
hip: 1505
title: "Unified Plugin, Zero-Polling Sync, Flow, and Agentic Business OS Architecture"
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Platform
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-27
requires: HIP-0106, HIP-0111, HIP-0119, HIP-0120, HIP-0122, HIP-0126, HIP-0128, HIP-0139, HIP-0300, HIP-0523, HIP-1030, HIP-1062, HIP-1063, HIP-1064, HIP-1065, HIP-1104, HIP-1116, HIP-1120, HIP-1126, HIP-1134, HIP-1146, HIP-1153, HIP-1154, HIP-1472, HIP-1481, HIP-1501, HIP-1504
---

# HIP-1505: Unified Plugin, Zero-Polling Sync, Flow, and Agentic Business OS Architecture

## Abstract

This specification defines the canonical, zero-duplication architecture for the **Hanzo Software Factory & Agentic Business OS** across `hanzoai/cloud`, `hanzoai/framework`, `hanzoai/git`, `hanzoai/vm`, and `hanzoai/ui`.

Core Hanzo OS runs 100% natively in Go, Rust, and binary ZAP with **zero background polling** and **zero baked-in third-party runtimes**. The entire platform reduces to **four orthogonal nouns**:

1. **`app` (`/v1/<app>`):** Native Business OS and vertical applications (`/v1/crm`, `/v1/cms`, `/v1/post`, `/v1/git`, `/v1/base`, `/v1/commerce`, `/v1/science`) built on `apps/framework` DocTypes, Hanzo Base, and generic `@hanzo/ui` renderers — zero CRUD boilerplate.
2. **`plugin` (`/v1/plugins`):** **The single extension unit** across Hanzo OS — covering compiled `ZAP\x01` service binaries (`kind: "native"`), external KMS-custodied OAuth2/App/API-key integrations (`kind: "oauth"` / `"key"`), bidirectional group and 1:1 messaging channels (`kind: "channel"`), and remote MCP servers (`kind: "mcp"`). One lifecycle (`install`, `connect`, `configure`, `act`, `uninstall`), one per-org Hanzo KMS secret boundary, and automatic `/v1/mcp` projection.
3. **`sync` (`/v1/sync`):** Zero-polling, three-layer idempotent state mirror driven exclusively by verified webhooks, manual `/run`, and `singleflight`-throttled `?refresh=true` reads across any `plugin`s or `app`s.
4. **`flow` (`/v1/flows` + `/v1/autopilot` → `/v1/tasks`):** Concise IFTTT rules compiling deterministically into durable DAGs executed on `/v1/tasks` with one-shot `ScheduledAt` timers, invoking any `app` or `plugin` identically.

Every typed Go/ZAP definition on `zip.App` and `/v1/plugins` auto-projects with zero glue code to `/v1/` REST, `/v1/openapi.json`, `/v1/mcp`, `hanzo` CLI, and all language SDKs.

## Motivation

Multi-tenant AI platforms fracture when integrations, chat bridges, sync jobs, workflow builders, and business applications each invent separate nouns, credential vaults, HTTP clients, and polling loops:

1. **Noun proliferation creates duplicate registries.** Splitting extensions across overlapping labels causes the same external service to be registered twice — once for OAuth consent and once for automation actions — forcing IAM, KMS, `/v1/mcp`, CLI, and UI to reconcile contradictory catalogs.
2. **Polling loops waste capacity and break idempotency.** Background `time.Ticker` loops inside request-serving binaries burn external rate limits on idle tenants, leak goroutines as org counts grow, race against live webhooks, and duplicate side effects across restarts.
3. **Bespoke app CRUD multiplies security defects.** Hand-writing SQL tables, REST endpoints, form UIs, and vendor HTTP clients per business application duplicates authorization boundaries and breaks uniform agent operation over `/v1/mcp`.
4. **Unverified delivery paths break self-hosting.** A Software Factory that builds, deploys, and upgrades itself requires one deterministic loop from commit to immutable semver artifact to live verification receipt.

HIP-1505 eliminates all four failure modes by converging the entire Hanzo OS onto four orthogonal nouns, banning polling unconditionally, and projecting every capability automatically from one typed definition.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. The Four-Noun Architecture & Global Invariants

Every capability in Hanzo Cloud and the Agentic Business OS MUST map cleanly to one of four canonical nouns:

| Noun | Canonical Surface | Single Responsibility | Explicit Boundary |
| --- | --- | --- | --- |
| **`app`** | `/v1/<app>` (`apps/framework` + Hanzo Base + `@hanzo/ui`) | Native Business OS & vertical apps (`/v1/crm`, `/v1/cms`, `/v1/post`, `/v1/git`, `/v1/base`, `/v1/commerce`, `/v1/science`) | Always-on Core Hanzo OS; zero CRUD boilerplate; delegates external I/O to `plugin` and future scheduling to `/v1/tasks` |
| **`plugin`** | `/v1/plugins` (`plugin/<app>`, `ZAP\x01`, `plugins.lock`, per-org KMS) | **The single extension unit** — `kind: "native"` (compiled `ZAP\x01` service binary / DocType bundle), `kind: "oauth"` / `"key"` (external KMS-sealed service), `kind: "channel"` (bidirectional messaging adapter), `kind: "mcp"` (remote MCP server) | One lifecycle (`install`, `connect`, `configure`, `act`, `uninstall`), one per-org KMS boundary, automatic `/v1/mcp` projection; never bakes third-party runtimes into Core Hanzo OS |
| **`sync`** | `/v1/sync` (`apps/sync`) | Zero-polling, three-layer idempotent state mirror across any `plugin`s or `app`s | Pure event-driven webhooks + manual `/run` + read `?refresh=true` (`singleflight` 30s cooldown); stateless `SyncPlugin` contract |
| **`flow`** | `/v1/flows` + `/v1/autopilot` → `/v1/tasks` | IFTTT autopilot rules compiling deterministically into durable DAGs executed on `/v1/tasks` with one-shot `ScheduledAt` timers | Invokes any `app`, `plugin`, or `/v1/mcp` tool identically with human approval gates and per-event idempotency |

#### 1.1 Naming Convergence Invariant

1. **One extension noun (`plugin`):** Every extension to Hanzo OS — whether a compiled local `ZAP\x01` binary, a DocType/UI/workflow app bundle, a third-party OAuth/API-key integration, a bidirectional messaging channel, or a remote MCP server — MUST be modeled and surfaced as a **`plugin`** under `/v1/plugins`.
2. **Retirement of fragmented vocabulary:** Legacy workflow-step and split integration synonyms are RETIRED and MUST NOT appear in new code, schemas, CLI flags, UI copy, or documentation. The legacy `/v1/provider` route converges into `/v1/plugins` with zero duplicate registries. This refines [HIP-0126](./hip-0126-integrations-connectors-and-the-extension-runtime.md) §1 into a single unified extension noun while preserving its single-registry mandate.
3. **Zero baked-in third-party runtimes:** Core Hanzo OS (`/v1/crm`, `/v1/cms`, `/v1/content`, `/v1/post`, `/v1/git`, `/v1/base`, `/v1/commerce`, `/v1/science`, `/v1/sync`, `/v1/flows`, `/v1/autopilot`, `/v1/tasks`, `/v1/mcp`) runs 100% natively in Go, Rust, and ZAP. Any optional customer-connected third-party tool (including external schedulers such as Postiz, CRMs, or SaaS databases) attaches strictly as a `plugin` on `/v1/plugins`.

#### 1.2 Global Zero-Polling Invariant

1. **Zero background polling loops:** Serving binaries (`hanzoai/cloud` and mounted `plugin`s) MUST NOT spawn background `time.Ticker`, `time.Sleep`, or periodic polling goroutines to pull external APIs, sweep sync state, dispatch scheduled posts, or evaluate automation triggers.
2. **Four permitted triggers only:** Every state transition MUST enter through exactly one of four event-driven paths:
   - A cryptographically verified inbound webhook (`POST /v1/plugins/:id/webhook`).
   - An explicit authenticated API, CLI, or `/v1/mcp` call.
   - A read-triggered on-demand refresh (`?refresh=true`) bounded by `singleflight` and a 30-second per-resource cooldown.
   - A durable one-shot timer (`ScheduledAt`) materialized and fired by `/v1/tasks` ([HIP-1062](./hip-1062-tasks-the-durable-run.md)).
3. **Opportunistic maintenance:** Expiring deduplication rows (`> 24h`) and ephemeral cache cleanup MUST execute opportunistically on live request paths or explicit `/v1/tasks` jobs, never via resident tickers.

---

### 2. Unified Plugin Standard (`/v1/plugins`)

#### 2.1 Four Orthogonal Plugin Kinds Under One Lifecycle

Every `plugin` registered in `/v1/plugins` MUST declare one `kind` and satisfy one uniform lifecycle (`install` → `connect` → `configure` → `act` → `uninstall`):

| `kind` | Execution / Custody Model | Primary Use Cases |
| --- | --- | --- |
| **`native`** | Compiled `ZAP\x01` binary (`plugin/<app>`, [HIP-0106](./hip-0106-hanzo-plugin-contract.md), [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)) pinned by SHA-256 in `plugins.lock` and isolated in `hanzo-vm` ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)); zero gRPC, protobuf, or ttrpc | Project-local APIs, `apps/framework` DocType/UI/workflow app bundles, domain compute services |
| **`oauth`** / **`key`** | Single OAuth 2.0 (PKCE + auto-refresh), App installation, or verified API-key engine backed exclusively by per-org **Hanzo KMS** ([HIP-1134](./hip-1134-kms-secret-custody.md), [HIP-1065](./hip-1065-connectors-a-users-own-credentials.md)) | 200+ external integrations: Google Workspace, Microsoft Graph, GitHub App, GitLab, Salesforce, QuickBooks, X, LinkedIn, Meta, TikTok, YouTube, Bluesky, Reddit, Linear, Cloudflare, optional customer-connected Postiz, SaaS DBs |
| **`channel`** | Thin three-edge bidirectional `ChatBridge` adapter (§3) layered atop KMS-sealed platform credentials | Unified group + 1:1 messaging across Slack, Discord, Telegram, WhatsApp, Microsoft Teams, Meta DM, Email/SMS (`apps/notify`) |
| **`mcp`** | Authenticated remote MCP endpoint with per-org KMS bearer/OAuth custody and schema introspection | External MCP tool servers projected uniformly into the org's `/v1/mcp` catalog |

#### 2.2 Per-Org Hanzo KMS Custody & Shared Vendor Host Apps

1. **Secrets never leave the plugin boundary:** Every OAuth token, refresh token, signing secret, and API key MUST reside exclusively in per-org Hanzo KMS ([HIP-1134](./hip-1134-kms-secret-custody.md)). Zero plaintext secrets MAY enter Hanzo Base SQLite, `hanzo-sql`, logs, traces, or error responses.
2. **Fail-closed credential checks:** Missing credentials or scopes MUST fail closed with a structured error naming the missing `plugin` ID and required scope; simulated or partial success is FORBIDDEN.
3. **Shared vendor host apps:** One registered host OAuth/App identity MUST light up every plugin in that vendor family without redundant app registrations:
   - `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` → Drive, Gmail, Calendar, Sheets, Ads, Analytics, BigQuery.
   - `MICROSOFT_CLIENT_ID` / `MICROSOFT_CLIENT_SECRET` → Microsoft Teams and Microsoft Graph (Mail, Calendar, OneDrive, SharePoint, Directory).
   - GitHub App (`GITHUB_APP_ID` + KMS private key) → Repositories, Issues, Pull Requests, Checks/CI, Pages, Webhooks.
   - GitLab OAuth (`GITLAB_CLIENT_ID` / `GITLAB_CLIENT_SECRET`) → Projects, Merge Requests, Pipelines, Webhooks.

#### 2.3 Single Action Execution Contract (`POST /v1/plugins/:id/act`)

Every plugin capability MUST declare its inputs once (`PropSpec`) and execute through one contract (`POST /v1/plugins/:id/act`, with `/v1/provider/:id/action` converging onto the identical dispatcher):

```text
Action {
    Name        : string          // canonical verb, e.g. "send_message", "create_issue"
    DisplayName : string
    Description : string
    Props       : []PropSpec      // single schema driving UI forms, OpenAPI, and /v1/mcp
    Run         : func(ctx context.Context, rc RunContext) (any, error)
}

RunContext {
    Org         : string                                  // validated IAM org (attribution only)
    Input       : map[string]any                          // validated against Props
    PrevOutputs : map[string]any                          // upstream flow outputs
    Token       : func(secretName string) ([]byte, error) // bound strictly to (Org, pluginID)
}
```

Normative rules:

1. **Zero duplicate external HTTP clients:** Native `app`s, `sync`, and `flow` MUST invoke external services exclusively through `/v1/plugins` (`act` / typed helpers). Implementing separate OAuth refresh logic or external vendor HTTP clients inside business apps is FORBIDDEN.
2. **Strict tenant & plugin confinement:** `RunContext.Token` MUST be bound at dispatch time to the validated Hanzo IAM org ([HIP-0111](./hip-0111-iam-authentication-standard.md)) and the target `plugin` ID. No action MAY read another tenant's or another plugin's KMS secret.
3. **Event-driven triggers only:** Plugin trigger declarations MUST use only `WEBHOOK`, `APP_WEBHOOK`, or `MANUAL`. Polling triggers are RETIRED and MUST fail registration.

---

### 3. Bidirectional Channels Contract (`kind: "channel"`, `ChatBridge`)

All group and 1:1 messaging across Slack, Discord, Telegram, WhatsApp, Microsoft Teams, Meta DM, and Email/SMS (`apps/notify`) MUST execute through one platform-agnostic `ChatBridge` core (`channel.go`) backed by the canonical channel store of [HIP-0523](./hip-0523-channels-one-store-two-views-many-bridges.md).

#### 3.1 Three-Edge Thin Adapter Contract

Every `kind: "channel"` plugin implements strictly three thin edges around the shared core:

```text
Inbound HTTP Webhook (<= 1 MiB body)
  │
  ├─ Edge 1: Platform-Native Cryptographic Verification
  │     Slack HMAC-SHA256 | Teams Bot Framework JWT | Discord Ed25519
  │     Telegram Secret-Token | Meta/WhatsApp HMAC-SHA256 | Email DKIM/Sig
  │     (Fail closed with 401/403 before parsing untrusted payloads)
  │
  ├─ Edge 2: Normalize to Canonical `Inbound` Envelope
  │     { Plugin, ExternalID, User, Channel, ThreadID, MessageID,
  │       Text, DedupeKey, Public, Group, Attachments }
  │
  ├─ Shared Platform-Blind Core:
  │     1. OrgForExternalID(Plugin, ExternalID)   --> Tenant Isolation Root
  │     2. Store.MarkEvent(Plugin, DedupeKey)     --> Durable Atomic Dedupe (24h TTL)
  │     3. orgLimiter (32 global / 8 per-org cap) --> Bounded Concurrency Pool (110s deadline)
  │     4. Dispatch: Agent `RunOnBehalf` (linked IAM principal) and/or CRM Thread (`/v1/crm`)
  │
  └─ Edge 3: Adapter `reply` Closure
        Posts formatted reply + attachments back into origin ThreadID / Channel
```

Normative isolation and idempotency invariants:

1. **`OrgForExternalID` isolation root:** The tenant org MUST come exclusively from `OrgForExternalID(plugin, externalID)` on a signature-verified payload — never from a client-supplied header or unsigned field.
2. **Atomic durable deduplication (`bridge_events`):** Platform retries MUST collapse via one atomic `INSERT INTO bridge_events (plugin, event_key, created_at) VALUES (?, ?, ?) ON CONFLICT(plugin, event_key) DO NOTHING` where `RowsAffected == 1` is the sole authorization for a billed agent turn. Any database error MUST fail closed (skip execution) rather than risk a double charge. Rows older than `24h` MUST be reaped opportunistically on webhook arrivals.
3. **Bounded per-org concurrency:** The shared `orgLimiter` MUST cap simultaneous turns globally (default `32`, override `BRIDGE_AGENT_CONCURRENCY`) and per-org (default `8`, override `BRIDGE_AGENT_ORG_CONCURRENCY`) with a `110s` per-turn deadline so one workspace cannot starve other orgs.

---

### 4. Zero-Polling, Fully Idempotent Sync Standard (`/v1/sync`)

#### 4.1 Hard Zero-Polling Mandate

`apps/sync` (`/v1/sync`, [HIP-1154](./hip-1154-sync-endpoint-reconciliation.md)) MUST contain **zero** background polling goroutines or `time.Ticker` loops. Legacy `poll` triggers MUST fail closed at creation.

#### 4.2 Three Pure On-Demand Triggers Driving One `runOne` Core

Every reconciliation MUST enter one shared `runOne(ctx, store, sync, event)` core through strictly three triggers:

| Trigger | Entry Point | Coalescing / Guard Behavior |
| --- | --- | --- |
| **(a) Verified Real-Time Webhook** | `POST /v1/plugins/:id/webhook` → `cloud.SyncEvent` → `reconcileEvent` | Cryptographically verified at the plugin edge; resolves matching org `Sync` rows by `(org, kind, plugin)` |
| **(b) Explicit Manual Reconcile** | `POST /v1/sync/:id/run` | Authenticated org call executing `runOne` directly or via `/v1/tasks` with `Manual: true` |
| **(c) Read-Triggered On-Demand Refresh** | `GET /v1/sync?refresh=true` (`GET /v1/sync/:id?refresh=true`) | Coalesced via `singleflight.Group` keyed by `sync_id` with a mandatory **30-second per-sync cooldown**; concurrent or within-cooldown readers receive current state without hitting upstream APIs |

#### 4.3 Three-Layer Loop & Replay Idempotency

Bidirectional and tridirectional sync MUST enforce all three loop-breaking layers simultaneously:

1. **Layer A — Durable content-hash link rows & cursors:** Every mirrored entity records `(sync_id, origin_id, remote_id, content_sha256, cursor)`. Unchanged digest or cursor short-circuits `runOne` as a zero-write no-op.
2. **Layer B — Embedded provenance markers:** Synchronized prose bodies (issues, pull/merge requests, review comments, CMS docs, CRM notes) embed:
   ```html
   <!-- hanzo-sync:origin=<origin-plugin>:<origin-id>:sha256=<digest> -->
   ```
   Inbound webhooks carrying a local peer origin marker and matching digest are dropped without outbound writes.
3. **Layer C — One-hop origin-tagged status contexts & hop ceiling:** Mirrored CI status checks append `<ctx> [sync:<origin>]`; any status already carrying `[sync:*]` MUST NEVER re-propagate. `runOne` additionally filters events authored by `Sync.Actor` and enforces a hard propagation ceiling of `maxHops = 8`.

#### 4.4 Tridirectional Code/Collab/CI & Stateless `SyncPlugin`

`apps/sync/engine.go` remains domain-blind by delegating reconciliation to stateless single-method implementations registered at mount:

```text
SyncPlugin {
    Kind() string
    Reconcile(ctx context.Context, sy Sync, ev Event) (changed bool, err error)
}
```

1. **Tridirectional `Factory ⇆ GitHub ⇆ GitLab`:**
   - `git`: Bidirectional ref synchronization upholding [HIP-1154](./hip-1154-sync-endpoint-reconciliation.md) — Hanzo Factory (`factory.hanzo.ai`) is canonical, and inbound mirrors MAY only fast-forward Factory refs (non-fast-forward writes fail closed with an auditable conflict).
   - `collab`: Bidirectional issues, pull/merge requests, labels, and comments protected by content-hash link rows and `<!-- hanzo-sync:origin=... -->` markers.
   - `ci`: Commit and check status mirroring protected by one-hop `<ctx> [sync:<origin>]` context tagging.
2. **Pluggable external & Business OS kinds:** Synchronizing Google Drive, Gmail, CRM, CMS, or SaaS databases registers a stateless `SyncPlugin` invoking external endpoints strictly through `/v1/plugins` with zero changes to `engine.go`.

---

### 5. Automatic Multi-Surface Projection (`zip` + `/v1/mcp`)

Every typed Go/ZAP handler on `zip.App` ([HIP-0122](./hip-0122-zip-zap-native-application-server.md)) and every `plugin` action (`PropSpec`) MUST be defined **once** and auto-projected with zero hand-rolled glue to all five surfaces:

| Projected Surface | Canonical Address | Authority & Tenant Scope |
| --- | --- | --- |
| **HTTP/REST API** | `https://api.hanzo.ai/v1/<svc>/*` ([HIP-0119](./hip-0119-hanzo-service-conventions.md), [HIP-0128](./hip-0128-resource-surface-standard.md)) | Enforced by `zip.App` + native Hanzo IAM UDS auth |
| **OpenAPI Specification** | `GET /v1/openapi.json` & `GET /v1/{name}` ([HIP-1030](./hip-1030-openapi-the-served-contract.md)) | Generated directly from typed Go/ZAP structs and `PropSpec`s |
| **Native MCP Tools** | `POST /v1/mcp` ([HIP-0300](./hip-0300-unified-mcp.md)) | Auto-projects Core `app` tools PLUS every `plugin` (`native`, `oauth`/`key`, `channel`, `mcp`) installed/connected in the caller's IAM org |
| **CLI** | `hanzo <svc> <verb>` | Driven directly from projected OpenAPI / ZAP schemas |
| **Language SDKs** | Go, Rust, TypeScript, Python | Generated strictly from `/v1/openapi.json` and ZAP schemas |

Installing or connecting any `plugin` immediately lights up its typed actions inside that org's `/v1/mcp` session, `/v1/autopilot` triggers, `/v1/flows` nodes, and `/v1/sync` targets — with zero manual MCP wrapper code and with all secrets locked inside Hanzo KMS.

---

### 6. IFTTT Autopilot → Flow DAG → Durable Queue (`/v1/autopilot` → `/v1/flows` → `/v1/tasks`)

#### 6.1 Deterministic Compilation

1. **IFTTT Autopilot (`/v1/autopilot` / `/v1/auto`, [HIP-1063](./hip-1063-auto-flows-that-run-themselves.md)):** Users and agents declare simple trigger-condition-action rules over any `app` event or verified `plugin` webhook.
2. **Canonical `/v1/flows` DAG ([HIP-1064](./hip-1064-flow-the-canvas-plane.md)):** Every autopilot rule compiles deterministically into a `/v1/flows` DAG. Flow nodes invoke any `app` DocType action, `plugin` action, or `/v1/mcp` tool through one identical typed contract.
3. **Durable `/v1/tasks` Execution ([HIP-1062](./hip-1062-tasks-the-durable-run.md)):** Flow runs persist step checkpoints on `/v1/tasks` with deterministic retry backoff and full audit receipts.

#### 6.2 Durable One-Shot Timers, Approvals & Idempotency

1. **One-shot `ScheduledAt` timers replace all polling:** Every delayed or recurring action (scheduled social posts, CRM follow-ups, digest runs) MUST enqueue a durable `/v1/tasks` job carrying a UTC `ScheduledAt` timestamp; recurring jobs schedule the next one-shot `ScheduledAt` upon completion. Zero 30-second or 60-minute polling loops MAY exist.
2. **Human-in-the-loop approvals:** Privileged nodes MAY pause durably on a [HIP-1481](./hip-1481-factory-coordination-plane.md) inbox approval gate and resume deterministically upon signed approval.
3. **Per-event idempotency keys:** Every trigger dispatch carries `(org_id, trigger_id, event_key)` so webhook retries and worker failovers NEVER execute duplicate side effects.

---

### 7. Native Business OS Apps & Recursive Software Factory

#### 7.1 Zero-Boilerplate `app` Architecture (`apps/framework` + Hanzo Base + `@hanzo/ui`)

Adding a native Business OS `app` requires zero hand-written CRUD endpoints or boilerplate UI:

1. **DocType & Role Declaration (`apps/framework`, [HIP-1126](./hip-1126-framework-doctype-engine.md)):** Declare entities, schemas, naming rules, lifecycle states (`Draft → Submitted → Cancelled`), and IAM roles once as DocTypes.
2. **Unified Data Plane (Hanzo Base, [HIP-1104](./hip-1104-base-hosted-backend.md)):** Persist automatically into per-org SQLite files (backed by Hanzo S3 for local dev/OSS) or shared production `hanzo-sql` (selected strictly by DSN). Per-app standalone database instances are FORBIDDEN.
3. **Generic `@hanzo/ui` DocType Renderer:** List views, detail views, kanban boards, forms, validation, and audit logs render directly from DocType metadata, while every DocType operation auto-projects to `/v1/mcp`.

#### 7.2 Canonical Business OS Surfaces

| Surface | Canonical Route & Package | Domain Responsibility & Zero-Runtime-Bloat Contract |
| --- | --- | --- |
| **`crm.hanzo.ai`** | `/v1/crm` (`apps/crm` on `apps/framework`, [HIP-1120](./hip-1120-crm-sales-pipeline.md)) | Owns all individual interaction tracking (`Contact`, `Company`, `Deal`, `Lead`, `Interaction`, `Outreach`) unified across all `kind: "channel"` plugins (Slack, Discord, Telegram, WhatsApp, Teams, Meta DM, Email/SMS) |
| **`cms.hanzo.ai`** | `/v1/cms` + `/v1/content` (`apps/cms` DocTypes + `apps/content`, [HIP-1116](./hip-1116-content.md)) | Owns structured editorial DocTypes and content workflows; integrates directly with `/v1/post` and social/channel `plugin`s for multi-channel publishing |
| **`post.hanzo.ai`** | `/v1/post` (`apps/social`, [HIP-1153](./hip-1153-social-transport-publishing.md)) | 100% native Hanzo publishing and scheduling over `/v1/plugins` social/channel targets plus durable `/v1/tasks` one-shot `ScheduledAt` timers — zero baked-in third-party runtimes and zero polling loops (optional customer-connected external schedulers such as Postiz attach strictly as a `plugin` on `/v1/plugins`) |
| **Vertical & Core OS Apps** | `/v1/git`, `/v1/base`, `/v1/commerce`, `/v1/science`, ERP, Finance | Built identically on `apps/framework` + Hanzo Base + Hanzo IAM + Hanzo KMS + `/v1/tasks` |

#### 7.3 Recursive Self-Upgrading Software Factory

Hanzo OS upgrades itself continuously through one closed, auditable Software Factory loop ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md), [HIP-1481](./hip-1481-factory-coordination-plane.md), [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)):

```text
1. Commit to `factory.hanzo.ai` (canonical Hanzo Git; tridirectional `/v1/sync` mirrors GitHub/GitLab)
        │
        ▼
2. `hanzo-ci` on Ephemeral `hanzo-vm` Runners (`POST /v1/platform/runner`, BuildKit)
        │  - Runs unit, integration, and conformance suites
        │  - Emits FIPS 204 `ML-DSA-65` signed `ReceiptEnvelopeV1` (HIP-1504)
        ▼
3. Immutable Semver Release (`vX.Y.Z` image + `plugins.lock` SHA-256 digests; zero floating tags)
        │
        ▼
4. Declarative Semver CR Pin in Cluster Universe Repository
        │
        ▼
5. Operator Reconciliation & `cd.hanzo.ai` Canary Rollout (auto-rollback on failed probes)
        │
        ▼
6. Live Verification & Science Ledger Recording
        - Real API + Playwright UI behavioral verification (never bare HTTP status codes)
        - Signed release and benchmark receipts recorded in Science Ledger (`/v1/research`)
```

---

### 8. Conformance & Acceptance Gates

An implementation conforms to HIP-1505 only when all ten falsifiable gates pass:

| Gate ID | Normative Verification Criterion |
| --- | --- |
| **BOS-01** | Static scan of Core Hanzo OS (`apps/sync`, `apps/social`, `apps/crm`, `apps/cms`, `apps/auto`, `apps/flow`, `/v1/plugins`) finds **zero** background polling tickers (`time.Ticker` / `time.NewTicker`) driving external pulls or scheduled dispatch. |
| **BOS-02** | Runtime and static audit confirms **zero** external secrets stored outside per-org Hanzo KMS; 100% of external calls acquire credentials exclusively via `RunContext.Token` bound to `(org, plugin_id)`. |
| **BOS-03** | Shared-host consent tests verify `GOOGLE_CLIENT_ID` lights up Drive, Gmail, Calendar, Sheets, Ads, Analytics, and BigQuery, and `MICROSOFT_CLIENT_ID` lights up Teams and Graph under one org connection lifecycle. |
| **BOS-04** | Adversarial `ChatBridge` tests prove invalid signatures fail closed (`401`/`403`), spoofed org headers are ignored in favor of `OrgForExternalID`, and replayed `(plugin, event_key)` events never trigger a second billed turn. |
| **BOS-05** | Concurrent `GET /v1/sync?refresh=true` load test proves `singleflight` coalescing and 30-second per-sync cooldown cap upstream calls to `<= 1` per sync per 30-second window. |
| **BOS-06** | Tridirectional `Factory ⇆ GitHub ⇆ GitLab` loop tests prove zero infinite echo across `git`, `collab` (`<!-- hanzo-sync:origin=... -->`), and `ci` (`<ctx> [sync:<origin>]`), and prove non-fast-forward inbound Git pushes to Factory fail closed. |
| **BOS-07** | Contract diff confirms 100% parity between `zip.App` / `/v1/plugins` declarations and projected `/v1/openapi.json` and `/v1/mcp` tool schemas for connected org plugins. |
| **BOS-08** | Plugin boot tests prove any `kind: "native"` plugin missing a valid `ZAP\x01` handshake or matching `plugins.lock` SHA-256 digest fails closed and executes isolated inside `hanzo-vm`. |
| **BOS-09** | Autopilot-to-Tasks test verifies an IFTTT rule compiles deterministically into `/v1/flows`, executes on `/v1/tasks` with one-shot `ScheduledAt` timers, and deduplicates replays via `(org_id, trigger_id, event_key)`. |
| **BOS-10** | Live Playwright and API verification proves `crm.hanzo.ai` (`Contact`..`Outreach` over `channel` plugins), `cms.hanzo.ai` (DocType → `/v1/post`), and `post.hanzo.ai` (`/v1/post` scheduled via `/v1/tasks`) operate natively with zero baked-in third-party runtimes and record signed receipts in `/v1/research`. |

## Rationale

1. **Why four nouns (`app`, `plugin`, `sync`, `flow`) instead of separate vocabularies for connectors, providers, channels, and extensions?**
   Less is more. Calling every extension unit a **`plugin`** — differentiated cleanly by `kind` (`native`, `oauth`/`key`, `channel`, `mcp`) under one lifecycle (`install`, `connect`, `configure`, `act`, `uninstall`) — removes dual registries, collapses IAM/KMS enforcement to one surface, and guarantees that `/v1/mcp`, `/v1/sync`, and `/v1/flows` address every extension through one uniform contract.
2. **Why ban background polling unconditionally?**
   A 60-second ticker across 10,000 tenant syncs emits 167 wasted external requests per second when nobody is watching, exhausts vendor rate limits, complicates graceful shutdown, and races against live webhooks. Verified webhooks handle real-time updates, `singleflight`-guarded `?refresh=true` with a 30-second cooldown handles on-demand reads, and durable `/v1/tasks` `ScheduledAt` timers handle explicit future schedules with crash recovery.
3. **Why compile `/v1/autopilot` into `/v1/flows` on `/v1/tasks`?**
   Evaluating IFTTT rules inline inside webhook handlers blocks webhook acknowledgments, loses state across restarts, and duplicates retries, approvals, and tracing already solved once by `/v1/flows` and `/v1/tasks`.
4. **Why DocType-first Business OS apps over per-app microservices?**
   Declaring `crm.hanzo.ai`, `cms.hanzo.ai`, `post.hanzo.ai`, ERP, and Finance on `apps/framework` + Hanzo Base + `@hanzo/ui` eliminates per-app databases, auth middleware, CRUD boilerplate, and manual MCP wrappers.

## Security Considerations

1. **Cross-tenant webhook spoofing:** An attacker forging a webhook payload or injecting an `org_id` header could trigger billed agent turns or corrupt another org's CRM threads. Mandatory mitigation (§3.1): verify platform-native cryptographic signatures before parsing JSON, cap bodies at `1 MiB`, and resolve tenancy exclusively via `OrgForExternalID(plugin, externalID)`.
2. **Cross-tenant or cross-plugin secret exfiltration:** Sharing raw KMS clients or ambient tokens with action handlers risks leaking credentials across plugins or orgs. Mandatory mitigation (§2.3): `RunContext.Token` is scoped strictly to the validated `(org, plugin_id)` pair; secrets never persist outside Hanzo KMS.
3. **Webhook amplification and billing exhaustion:** Platform retries or message floods could trigger duplicate LLM runs. Mandatory mitigation (§3.1): atomic `INSERT ... ON CONFLICT DO NOTHING` deduplication in `bridge_events` fails closed on database error, and `orgLimiter` bounds turns globally (`32`) and per-org (`8`) with a `110s` deadline.
4. **Sync echo storms and history tampering:** Naive bidirectional mirrors amplify writes infinitely or allow external mirrors to overwrite canonical history. Mandatory mitigation (§4.3–§4.4): content-hash link rows, `<!-- hanzo-sync:origin=... -->` provenance markers, one-hop `[sync:<origin>]` CI tags, actor filtering, `maxHops = 8`, and fast-forward-only inbound Git writes to Hanzo Factory.
5. **Supply-chain tampering in plugins and releases:** Floating tags or unverified binaries allow arbitrary code execution in the control plane. Mandatory mitigation (§2.1, §7.3): immutable `plugins.lock` SHA-256 verification, `hanzo-vm` microVM isolation for `native` plugins, immutable semver cluster CR pins, and FIPS 204 `ML-DSA-65` signed `ReceiptEnvelopeV1` attestations.

## References

- [HIP-0106](./hip-0106-hanzo-plugin-contract.md) — The Hanzo Plugin Contract
- [HIP-0111](./hip-0111-iam-authentication-standard.md) — IAM Authentication Standard
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport and gRPC Elimination
- [HIP-0122](./hip-0122-zip-zap-native-application-server.md) — zip — The ZAP-Native Application Server Core
- [HIP-0126](./hip-0126-integrations-connectors-and-the-extension-runtime.md) — Integrations, Connectors & the Extension Runtime
- [HIP-0128](./hip-0128-resource-surface-standard.md) — Resource Surface Standard
- [HIP-0139](./hip-0139-capability.md) — Capability Contract
- [HIP-0300](./hip-0300-unified-mcp.md) — Unified Model Context Protocol (MCP)
- [HIP-0523](./hip-0523-channels-one-store-two-views-many-bridges.md) — Channels — One Store, Two Views, Many Bridges
- [HIP-1030](./hip-1030-openapi-the-served-contract.md) — OpenAPI — The Served Contract
- [HIP-1062](./hip-1062-tasks-the-durable-run.md) — Tasks — The Durable Run
- [HIP-1063](./hip-1063-auto-flows-that-run-themselves.md) — Auto — Flows That Run Themselves
- [HIP-1064](./hip-1064-flow-the-canvas-plane.md) — Flow — The Canvas Plane
- [HIP-1065](./hip-1065-connectors-a-users-own-credentials.md) — Connectors — A User's Own Credentials
- [HIP-1104](./hip-1104-base-hosted-backend.md) — Base — Hosted Backend
- [HIP-1116](./hip-1116-content.md) — Content
- [HIP-1120](./hip-1120-crm-sales-pipeline.md) — CRM — Sales Pipeline
- [HIP-1126](./hip-1126-framework-doctype-engine.md) — Framework — The DocType Engine
- [HIP-1134](./hip-1134-kms-secret-custody.md) — KMS — Secret Custody
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox Compute Primitive (`hanzo-vm`)
- [HIP-1153](./hip-1153-social-transport-publishing.md) — Social — Publishing to Connected Transports
- [HIP-1154](./hip-1154-sync-endpoint-reconciliation.md) — Sync — Two Endpoints Kept in Step
- [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) — Decentralized Intelligence Factory
- [HIP-1481](./hip-1481-factory-coordination-plane.md) — Factory Coordination Plane
- [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) — Unified Binary ZAP Transport and Event Bus
- [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) — Autonomous Compute Network Architecture and Qualification Matrix

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
