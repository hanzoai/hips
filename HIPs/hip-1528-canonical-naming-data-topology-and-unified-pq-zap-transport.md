---
hip: 1528
title: "Canonical Naming, One-DB-Per-Service RLS, and Unified Pure-PQ ZAP Transport"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2027-01-02
requires: HIP-0026, HIP-0106, HIP-0119, HIP-0120, HIP-0122, HIP-0135, HIP-0402, HIP-1104, HIP-1350, HIP-1474, HIP-1510, HIP-1512, HIP-1522
---

# HIP-1528: Canonical Naming, One-DB-Per-Service RLS, and Unified Pure-PQ ZAP Transport

## Abstract

This specification codifies five mandatory architectural invariants across all
Hanzo, Lux, and Zoo repositories (`hanzoai/*`, `luxdao/*`, `zooai/*`,
`zap-proto/*`), services, operators, and deployments:

1. **Canonical CS/Systems Naming (§1):** Packages, types, directories, and
   symbols MUST use plain, standard computer-science and systems nouns (`db`,
   `lease`, `id`, `idempotency`, `redact`, `geo`, `meter`, `drain`, `rpc`,
   `cluster`, `testutil`) in flat namespaces with hidden internals. Poetic,
   literary, and thesaurus-Latin identifiers (`locus`, `tenure`, `mint`,
   `once`, `scrub`, `locate`, `supply`, `plane`, `coord`, `kit`, `seam`,
   `wire`, `forge`) are strictly **FORBIDDEN**.
2. **Canonical Data Topology (§2):** Every relational service maps 1:1 between
   OSS/local (`<service>.db` SQLite) and production (`<service>` PostgreSQL
   database on the single shared `hanzo-sql` cluster), isolating tenants via an
   `org_id` column and fail-closed PostgreSQL Row-Level Security (RLS).
   Per-tenant `s_<52>` schemas are strictly **FORBIDDEN**. Only `base`
   ([HIP-1104](./hip-1104-base-hosted-backend.md)) creates per-tenant isolation
   for user-defined custom tables, strictly lazily on first write. Heavy
   append-only and indexed datasets (`audit_log`, `people`/`leads`,
   observability telemetry, git search indices, CI logs) live in
   `hanzo-datastore` and `s3`, never PostgreSQL.
3. **Unified Pure-PQ ZAP `:9999` + Local UDS Transport (§3):** All native
   binary protocols (consensus P2P, Quasar, SQL, KV, Datastore, S3, MPC, KMS,
   IAM, Edge, Cloud) share ONE Pure-PQ mTLS 1.3 (`ML-KEM-1024 + ML-DSA-65/87`)
   ZAP port **`:9999`** (`zap://<host>.zt`, zero port numbers in config) over
   the network and **ZAP over UDS** locally. HTTP is strictly **FORBIDDEN** for
   consensus, P2P, bootstrap, or state-sync; legacy ports (`:9182`, `:2380`,
   `:9631`, `:19653`) are retired; optional HTTP JSON-RPC is bounded exclusively
   to `127.0.0.1:3690` (`hanzod` loopback), `:9630` (`luxd`), and `:2000`
   (`zood`).
4. **Canonical Machine Control-Plane (§4):** Physical and virtual compute nodes
   are addressed strictly under the top-level **`hanzo machines`** CLI noun and
   the canonical **`/v1/machines`** REST/ZAP surface, superseding `/v1/devices`
   and `hanzo compute machines`.
5. **Multi-Agent Coordination, `LLM.md`, Hanzo Factory, and Prompt Separation (§5):**
   All coding and research agents coordinate exclusively through **`hanzo-mcp`**
   (`memory`, `tracker`, `agent`/`inbox`, `think`, `research` ledger); every
   repository tracks ONE minimal `LLM.md` while keeping `CLAUDE.md`,
   `AGENTS.md`, `GEMINI.md`, and `QWEN.md` as local gitignored symlinks;
   **Hanzo Factory** (`git@git.zt` / `https://factory.hanzo.ai`) is the sole
   canonical Git host with zero GitHub pushes; and private cloud-API system
   prompts stay strictly in the private `hanzo-inc/*` enclave while OSS
   repositories (`hanzoai/*`, including `hanzoai/prompts`) carry only minimal
   public prompts.

## Motivation

Three recurring classes of architectural drift degrade reliability, security,
and maintainability across a multi-language platform:

1. **Identifier Drift:** Inventing literary or thesaurus-Latin synonyms for
   ordinary systems primitives obscures code ownership, fragments searchability,
   and forces engineers to translate jargon back into standard CS concepts on
   every read.
2. **PostgreSQL Schema Sprawl:** Creating per-tenant `s_<52>` schemas inside
   relational service databases multiplies `pg_class`/`pg_attribute` catalog
   rows linearly with org count, triggers `EMFILE` file-descriptor exhaustion,
   thrashes connection-pool query plans, slows physical and logical replication,
   and breaks parity with local SQLite development.
3. **Port & Transport Fragmentation:** Assigning separate per-service or
   per-subsystem ports (`:9182`, `:2380`, `:9631`, `:19653`) or exposing HTTP
   for consensus/P2P/bootstrap expands firewall and attack surfaces, duplicates
   TLS/PKI configuration, and prevents uniform zero-trust routing over
   `zap://<host>.zt`.

Locking all three invariants into one normative specification ensures one
vocabulary, one storage topology, and one post-quantum binary transport across
the entire stack.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT,
RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in
RFC 2119.

### 1. Canonical CS/Systems Naming Standard

#### 1.1 Permitted Plain CS/Systems Nouns

All packages, modules, directories, exported types, and public symbols MUST use
plain, standard computer-science and systems engineering nouns. Canonical
package and subsystem names include:

- `db` — database handles, migrations, and query helpers
- `lease` — distributed or local time-bounded locks and ownership renewals
- `id` — identifier generation, parsing, and validation
- `idempotency` — request deduplication keys and replay guards
- `redact` — secret, token, and PII masking/sanitization
- `geo` — geographic coordinates, regions, and IP/location resolution
- `meter` — usage accounting, rate limits, and quota enforcement
- `drain` — graceful shutdown and in-flight connection/work draining
- `rpc` — remote procedure call client/server bindings
- `cluster` — node membership, topology, and cluster state
- `testutil` — shared test fixtures and harnesses

#### 1.2 Banned Poetic, Literary, and Thesaurus-Latin Identifiers

Poetic, literary, metaphorical, or thesaurus-Latin package, directory, type, or
symbol names MUST NOT be introduced in any codebase. The following identifiers
are explicitly **FORBIDDEN** and MUST be replaced with their canonical plain CS
counterparts:

| Banned Identifier | Mandatory Canonical Replacement |
| :--- | :--- |
| `locus` | `geo` / `addr` |
| `tenure` | `lease` |
| `mint` | `id` / `issue` |
| `once` | `idempotency` |
| `scrub` | `redact` |
| `locate` | `geo` / `resolve` |
| `supply` | `meter` / `quota` |
| `plane` | `cluster` / `rpc` / `control` / `data` |
| `coord` | `cluster` / `lease` |
| `kit` | `testutil` / domain noun |
| `seam` | `interface` / `adapter` |
| `wire` | `codec` / `rpc` |
| `forge` | `factory` (Hanzo Factory) / `build` |

#### 1.3 Flat Namespaces, No Compound Words, Hidden Internals

1. **Flat namespaces:** Package paths MUST be flat, single-concept directories
   (e.g., `clients/gateway`, NOT `clients/gatewaysvc` or nested abstract
   wrapper layers).
2. **No compound words:** Avoid artificial concatenated suffixes (`*svc`,
   `*mgr`, `*ctx`, `*helper`); use the bare domain noun (`gateway`, `lease`,
   `meter`). Standard `testutil` is the sole permitted utility package name.
3. **Hide internals:** Implementation details MUST remain unexported
   (`internal/` in Go; private modules or `pub(crate)` in Rust). Public APIs
   expose only the minimal orthogonal contract.

### 2. Canonical Data Topology (1 DB per Service + `org_id` + RLS)

#### 2.1 Single Shared Data Stores

Every deployment operates exactly ONE shared cluster of each storage class —
never per-application instances:

- **`hanzo-sql`** — shared PostgreSQL cluster ([HIP-0402](./hip-0402-sql-crd.md))
- **`hanzo-datastore`** — shared columnar analytical and index store (ClickHouse)
- **`hanzo-kv`** — shared key-value store
- **`hanzo-s3`** — shared native object store

#### 2.2 1:1 OSS/Local and Production Service Database Parity

Every stateful relational service MUST map 1:1 between local/OSS SQLite and
production PostgreSQL on the single shared `hanzo-sql` cluster:

| Service | OSS / Local (SQLite) | Production (`hanzo-sql` PostgreSQL DB) |
| :--- | :--- | :--- |
| IAM | `iam.db` | `iam` |
| KMS | `kms.db` | `kms` |
| MPC | `mpc.db` | `mpc` |
| Finance | `finance.db` | `finance` |
| Commerce | `commerce.db` | `commerce` |
| Agents | `agents.db` | `agents` |
| Git / Factory | `git.db` | `git` |
| Any `<service>` | `<service>.db` | `<service>` |

Table definitions, column names, and migration invariants MUST preserve 1:1
logical parity between `<service>.db` and the `<service>` PostgreSQL database.

#### 2.3 Multi-Tenancy via `org_id` + Fail-Closed PostgreSQL RLS

1. **Mandatory `org_id` and RLS Policy:** Inside each service database, every
   tenant-scoped table MUST carry a `NOT NULL` `org_id` column and MUST enable
   and force fail-closed PostgreSQL Row-Level Security:

   ```sql
   ALTER TABLE <table_name> ENABLE ROW LEVEL SECURITY;
   ALTER TABLE <table_name> FORCE ROW LEVEL SECURITY;

   CREATE POLICY org_isolation ON <table_name>
     USING (org_id = NULLIF(current_setting('app.org_id', true), ''))
     WITH CHECK (org_id = NULLIF(current_setting('app.org_id', true), ''));
   ```

2. **Fail-Closed Semantics:** Every request-scoped transaction MUST bind
   `SET LOCAL app.org_id = '<validated_org_id>'` from the verified IAM
   principal ([HIP-0026](./hip-0026-identity-access-management-standard.md)).
   When `app.org_id` is unset or empty, `NULLIF(..., '')` returns `NULL`,
   causing `org_id = NULL` to evaluate false and returning zero rows rather
   than leaking cross-tenant records.
3. **Prohibition of Per-Tenant `s_<52>` Schemas:** Creating per-tenant
   PostgreSQL schemas (including `s_<52>` or per-org schema namespaces) inside
   service databases is strictly **FORBIDDEN**. All tenants share one schema
   per `<service>` database, isolated strictly by `org_id` + RLS.

#### 2.4 Sole Exception — `base` (User-Defined Custom Tables)

Only `base` ([HIP-1104](./hip-1104-base-hosted-backend.md)), which allows
customers to define arbitrary custom tables and collections, MAY maintain
per-tenant storage isolation. Per-tenant isolation in `base` MUST be
provisioned **strictly lazily on first write** — NEVER pre-created as empty
shells on org creation, service startup, or read-only requests.

#### 2.5 Heavy Append-Only and Indexed Data Offload

High-volume append-only, analytical, search-index, and blob workloads MUST
reside in **`hanzo-datastore` + `s3`**, NEVER in PostgreSQL (`hanzo-sql`):

- `audit_log` (immutable security and administrative audit trails)
- `people` / `leads` (high-cardinality CRM/contact graphs and event streams)
- `o11y` (traces, metrics, and structured logs)
- `git` search index (full-text and symbol indices)
- CI logs and build artifacts

### 3. Unified Pure-PQ ZAP `:9999` + Local UDS Transport

#### 3.1 Single Network Port (`:9999`) over Pure-PQ mTLS 1.3

1. **One Port for All Native Binary Protocols:** Every networked native binary
   protocol across the estate — **consensus P2P, Quasar, SQL, KV, Datastore,
   S3, MPC, KMS, IAM, Edge, and Cloud** — MUST share ONE single network port:
   **`:9999`**, carrying Pure Native Binary PQ ZAP ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md),
   [HIP-1522](./hip-1522-pure-pq-zero-alloc-zap-v2-protocol.md)) over Pure-PQ
   mTLS 1.3 (**NIST FIPS 203 `ML-KEM-1024` + FIPS 204 `ML-DSA-65/87`** per
   [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)).
2. **Portless Zero-Trust Addresses:** All network service endpoints MUST be
   configured as portless Zero-Trust URLs **`zap://<host>.zt`** (e.g.,
   `zap://sql.zt`, `zap://kv.zt`, `zap://datastore.zt`, `zap://s3.zt`,
   `zap://mpc.zt`, `zap://kms.zt`, `zap://iam.zt`, `zap://edge.zt`,
   `zap://cloud.zt`, `zap://chain.zt`). Configuration files and manifests MUST
   contain **zero explicit port numbers** for `zap://` targets.
3. **Fail-Closed Pure-PQ Handshake:** Classical-only TLS, hybrid key-exchange
   downgrades, and plaintext internal network listeners MUST fail closed.

#### 3.2 Local IPC — ZAP over UDS

When two components execute on the same host (including native Hanzo IAM auth
plugins, local `hanzod` services, and co-resident sidecars), communication MUST
use **ZAP over Unix Domain Sockets (UDS)** (or direct in-process dispatch when
linked into one binary per [HIP-0106](./hip-0106-hanzo-plugin-contract.md) and
[HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) §6) — never
an HTTP sidecar or loopback TCP hop.

#### 3.3 Zero HTTP for Consensus & Zero Legacy Ports

1. **Zero HTTP for Consensus and Node Sync:** HTTP MUST NOT be used for
   consensus, P2P messaging, validator bootstrap, or state-sync. All node-to-node
   and consensus traffic rides Pure-PQ ZAP on `:9999` (`zap://<host>.zt`).
2. **Retirement of Legacy Ports:** Legacy internal ports **`:9182`**,
   **`:2380`**, **`:9631`**, and **`:19653`** are strictly **FORBIDDEN** and
   MUST NOT be bound, exposed in Kubernetes Services/CRDs, or referenced in
   active client configs.

#### 3.4 Bounded Optional HTTP JSON-RPC Listeners

Optional HTTP JSON-RPC listeners for external wallets, CLIs, or local tooling
are strictly restricted to three canonical bindings:

| Daemon | Canonical Optional HTTP JSON-RPC Binding | Scope |
| :--- | :--- | :--- |
| `hanzod` | `127.0.0.1:3690` | Loopback-only local JSON-RPC |
| `luxd` | `:9630` | Optional Lux HTTP JSON-RPC |
| `zood` | `:2000` | Optional Zoo HTTP JSON-RPC |

No other HTTP RPC ports MAY be opened by consensus or chain daemons.

### 4. Canonical Machine Control-Plane (`hanzo machines` & `/v1/machines`)

1. **Top-Level CLI Noun:** Machine discovery, registration, status, lease
   dispatch, and sharing MUST live under the top-level **`hanzo machines`** CLI
   command family. Nested legacy aliases such as `hanzo compute machines` are
   superseded and MUST NOT be introduced in new documentation or code.
2. **Canonical API Surface:** All machine inventory, organization attachments,
   sharing scopes, provider accounts, and dispatch endpoints MUST be mounted
   under **`/v1/machines`** (e.g., `GET /v1/machines`,
   `GET /v1/machines/{id}/orgs`, `PATCH /v1/machines/{id}/share`,
   `POST /v1/machines/{id}/dispatch`, `GET /v1/machines/accounts`), superseding
   legacy `/v1/devices` paths ([HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)).

### 5. Multi-Agent Coordination, `LLM.md`, Hanzo Factory, and Prompt Separation

#### 5.1 Multi-Agent Coordination over `hanzo-mcp`

Autonomous and interactive agents (Claude, Codex, Antigravity, Hanzo) operating
across shared repositories or cluster resources MUST coordinate exclusively
through **`hanzo-mcp`**:

- `memory` — shared architecture facts, invariants, and active decisions
- `tracker` — issue/work-item claiming to prevent duplicate branches or edits
- `agent` / `inbox` — peer handoffs, review requests, and completion notices
- `think` — structured reasoning logs attached to complex changes
- `research` — Science Ledger attribution, experiment runs, and artifact hashes

#### 5.2 Single Tracked `LLM.md` + Gitignored Local Symlinks

1. Every repository MUST maintain **ONE** minimal, tracked project memory file
   at the repository root: **`LLM.md`**.
2. Agent-specific filenames (**`CLAUDE.md`**, **`AGENTS.md`**, **`GEMINI.md`**,
   and **`QWEN.md`**) MUST be listed in `.gitignore`, MUST NEVER be tracked in
   Git, and MAY exist locally only as symlinks pointing to `LLM.md`.

#### 5.3 Hanzo Factory Only (`git@git.zt`)

1. **Sole Canonical Git Host:** All source pushes, branches, pull requests,
   code reviews, issues, releases, and CI workflows live exclusively on **Hanzo
   Factory** (`git@git.zt` / `git@git.hanzo.zt`, web UI
   `https://factory.hanzo.ai`).
2. **Zero GitHub Pushes:** Agents and contributors MUST NOT push branches or
   tags to GitHub. Public GitHub mirrors are written solely by the Factory
   mirror app.

#### 5.4 Strict Private vs. OSS Prompt Separation

Per [HIP-0135](./hip-0135-what-is-public.md):

1. Private cloud-API system prompts and internal operational instructions MUST
   reside strictly inside the private **`hanzo-inc/*`** enclave (never indexed
   publicly or exposed in public feeds).
2. Public OSS repositories (**`hanzoai/*`**, including **`hanzoai/prompts`**)
   MUST carry only minimal public prompts and MUST NOT embed private cloud-API
   system prompts.

### 6. Conformance Gates

CI across all conforming repositories MUST enforce:

1. **Naming Lint:** Reject newly introduced package directories or exported
   identifiers matching the banned list in §1.2 (`locus`, `tenure`, `mint`,
   `once`, `scrub`, `locate`, `supply`, `plane`, `coord`, `kit`, `seam`,
   `wire`, `forge`).
2. **Data Topology & RLS Gate:** Reject migrations that emit `CREATE SCHEMA`
   for per-tenant namespaces (`s_<52>`) outside `base`, and assert every
   tenant-scoped PostgreSQL table enables and forces RLS with
   `USING (org_id = NULLIF(current_setting('app.org_id', true), ''))`.
3. **Transport & Port Gate:** Reject manifests or configs specifying explicit
   port numbers on `zap://<host>.zt` URLs, reject any listener binding
   `:9182`, `:2380`, `:9631`, or `:19653`, and reject HTTP endpoints on
   consensus/P2P/bootstrap/state-sync paths.
4. **Machine Surface Gate:** Reject new `/v1/devices` routes and
   `hanzo compute machines` commands in favor of `/v1/machines` and
   `hanzo machines`.
5. **Repo Hygiene & Factory Gate:** Reject tracked `CLAUDE.md`, `AGENTS.md`,
   `GEMINI.md`, or `QWEN.md` files; verify `.gitignore` excludes them and root
   `LLM.md` exists; enforce `git@git.zt` Factory remotes and private vs. OSS
   prompt separation.

## Rationale

- **Why plain CS nouns instead of branded internal metaphors:** Every engineer
  and automated agent already knows what `lease`, `idempotency`, `redact`,
  `meter`, and `drain` mean. Invented synonyms add zero semantic precision and
  create permanent translation friction.
- **Why 1 DB per service + RLS instead of per-tenant `s_<52>` schemas:**
  Per-tenant schemas push tenant cardinality directly into PostgreSQL's system
  catalogs and filesystem descriptors, turning routine tenant growth into
  `EMFILE` outages and multi-minute schema migrations. A single schema per
  service database with `org_id` + forced RLS scales cleanly to millions of
  organizations while maintaining 1:1 SQL parity with local `<service>.db`
  SQLite files.
- **Why one `:9999` Pure-PQ ZAP port + UDS instead of per-protocol ports:**
  Multiplexing all binary protocols over one Pure-PQ mTLS 1.3 ZAP port
  eliminates port registries, guarantees uniform post-quantum encryption and
  SPIFFE identity checks, and keeps local same-host calls kernel-local over UDS.

## Security Considerations

- **Fail-Closed Tenancy:** Using `NULLIF(current_setting('app.org_id', true), '')`
  with `FORCE ROW LEVEL SECURITY` ensures that even the table owner or a
  buggy query omitting an explicit `WHERE org_id = ...` clause cannot read or
  write another organization's rows, and an unset session variable fails closed
  to zero rows.
- **Post-Quantum Confidentiality & Authentication:** Mandating Pure-PQ mTLS 1.3
  (`ML-KEM-1024 + ML-DSA-65/87`) on `:9999` eliminates classical downgrade and
  harvest-now-decrypt-later vectors across every internal protocol, including
  consensus P2P and database wires.
- **Local UDS Boundary:** Replacing local HTTP sidecars (such as IAM auth
  sidecars) with ZAP over UDS enforces OS-level socket permissions and removes
  loopback port exposure.
- **Reduced Surface Area:** Retiring `:9182`, `:2380`, `:9631`, and `:19653`
  and prohibiting HTTP on consensus/P2P/bootstrap/state-sync eliminates entire
  classes of unauthenticated peer and control-path attacks.

## References

- [HIP-0026: Identity & Access Management Standard](./hip-0026-identity-access-management-standard.md)
- [HIP-0106: The Hanzo Plugin Contract](./hip-0106-hanzo-plugin-contract.md)
- [HIP-0119: Hanzo Service Conventions](./hip-0119-hanzo-service-conventions.md)
- [HIP-0120: ZAP-Native Transport & gRPC Elimination](./hip-0120-zap-native-transport-and-grpc-elimination.md)
- [HIP-0122: zip — The ZAP-Native Application Server Core](./hip-0122-zip-zap-native-application-server.md)
- [HIP-0135: What Is Public](./hip-0135-what-is-public.md)
- [HIP-0402: SQL CRD](./hip-0402-sql-crd.md)
- [HIP-1104: Base — The Hosted Backend](./hip-1104-base-hosted-backend.md)
- [HIP-1350: Linked Desktops, Provider Accounts, Usage & Routing](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)
- [HIP-1474: Canonical Ecosystem Architecture and Product-Status Map](./hip-1474-canonical-ecosystem-architecture-product-status-map.md)
- [HIP-1510: Three-Tier Pure-PQ Internal Network PKI & Zero-Wildcard SPIFFE mTLS Standard](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)
- [HIP-1512: Pure Native Binary PQ ZAP and Binary WebSocket Transport](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)
- [HIP-1522: Pure-PQ Zero-Alloc ZAP v2 Handshake, Connection Pool, and Flow-Control Protocol](./hip-1522-pure-pq-zero-alloc-zap-v2-protocol.md)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
