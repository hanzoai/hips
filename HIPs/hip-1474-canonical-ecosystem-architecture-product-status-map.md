---
hip: 1474
title: Canonical Ecosystem Architecture and Product-Status Map
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-11-29
requires: HIP-0000, HIP-0139, HIP-1418, HIP-1400
---

# HIP-1474: Canonical Ecosystem Architecture and Product-Status Map

## Abstract

This HIP establishes the canonical architecture of the Hanzo ecosystem and a
machine-verifiable product-status map. It defines the canonical product set
(Hanzo AI, Bot, Team, OS, Dev, Science, Cyber, Commerce, Business Graph,
Cloud, Enso, Kai, Zen, Network, $AI), a status taxonomy
(`live` | `beta` | `in_development` | `proposed` | `unverified`), and the
evidence requirements for each status (proof URL and `last_verified` date). It
also specifies the probe rule: a `live` item must pass three consecutive daily
automated probes; a `live` item that fails reverts to `beta` automatically.
This HIP provides a JSON schema for the machine-readable export
(`ecosystem-status.json`) and an initial populated table derived from
evidence present in this repository and public documentation. Status values
are filled only where evidence exists; otherwise they are marked
`unverified` pending probe.

## Motivation

The Hanzo ecosystem has grown to 97 applications (HIP-1418), multiple model
families (HIP-0511), and layered infrastructure (HIP-1400), but there is no
single authoritative map that:

- Names the canonical products and their status with a consistent taxonomy
- Requires verifiable evidence (proof URL + verification date) for every claim
- Defines an automated probe rule to prevent stale `live` labels
- Provides a machine-readable export for consumers (CLI, dashboard, API)

Existing documents (HIP-1418, HIP-0511, HIP-1400, HIP-0000) contain overlapping
but incomplete status information. This HIP consolidates them into one
normative reference with a defined evidence contract.

## Specification

### 1. Canonical Product Set

The following 15 products constitute the canonical Hanzo ecosystem. Each
product MUST have exactly one owning HIP (or meta-reference for model
families) and exactly one entry in the ecosystem status map.

| Canonical ID | Display Name | Owning Reference |
|--------------|--------------|------------------|
| `hanzo-ai` | Hanzo AI | HIP-1418 (application catalog brand) |
| `hanzo-bot` | Hanzo Bot | HIP-1107 |
| `hanzo-team` | Hanzo Team | HIP-1048 |
| `hanzo-os` | Hanzo OS | HIP-1414 |
| `hanzo-dev` | Hanzo Dev | HIP-1330 |
| `hanzo-science` | Hanzo Science | HIP-1403 |
| `hanzo-cyber` | Hanzo Cyber | HIP-1418 §11 (proposed) |
| `hanzo-commerce` | Hanzo Commerce | HIP-1220 |
| `hanzo-business-graph` | Hanzo Business Graph | HIP-1198 (graph capability) |
| `hanzo-cloud` | Hanzo Cloud | HIP-1230 |
| `enso` | Enso (Router Family) | HIP-0510 |
| `kai` | Kai (Decision Model) | HIP-1332 |
| `zen` | Zen (Generative Family) | HIP-0039, HIP-0904 |
| `network` | Network (Zero Trust Overlay) | HIP-1173 |
| `dollar-ai` | $AI (Native Currency) | HIP-0001 |

**Notes:**
- `hanzo-cyber` is proposed in HIP-1418 §11; no owning HIP exists yet.
- `hanzo-business-graph` maps to the `graph` capability (HIP-1198) and the
  `business-graph` subsystem; no dedicated application entry exists in
  `app-catalog.json` yet.
- Draft [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) proposes amending [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) to divide the `2T` AI ceiling equally between the Hanzo DAO and fair mining. The proposal provides no sale, ICO or auction. Activation requires separate approval and ledger reconciliation.

### 2. Status Taxonomy

Every product in the map carries exactly one of the following status values:

| Status | Meaning | Evidence Required |
|--------|---------|-------------------|
| `live` | Shipped and verified operational. Publicly accessible at the stated route. | Proof URL (public endpoint returning 200) + `last_verified` date (ISO 8601). Must pass 3 consecutive daily probes. |
| `beta` | Functioning scoped experience with documented limitations. Accessible to admitted users. | Proof URL (beta endpoint or gated route) + `last_verified` date. |
| `in_development` | Actively being built; code exists in a public repository. | Repository URL + `last_verified` date (commit SHA or tag). |
| `proposed` | Design exists (HIP drafted); no implementation code in public repo. | HIP number + `last_verified` date (HIP creation date). |
| `unverified` | No evidence found in this repo or public docs. Default pending probe. | None (probe pending). |

**Status transitions:**
- `proposed` → `in_development`: Public repo created with implementation code.
- `in_development` → `beta`: Functioning endpoint accessible to admitted users.
- `beta` → `live`: Public endpoint verified by 3 consecutive daily probe passes.
- `live` → `beta`: Automated probe fails (see §4 Probe Rule).
- Any status → `unverified`: Evidence link rot or repo archived without replacement.

### 3. Evidence Contract

Each product entry in the machine-readable export MUST contain:

```json
{
  "canonical_id": "string",
  "display_name": "string",
  "owning_hip": "string",
  "status": "live | beta | in_development | proposed | unverified",
  "proof_url": "string | null",
  "last_verified": "string | null",
  "notes": "string"
}
```

Rules:
- `proof_url` MUST be a publicly reachable HTTPS URL (for `live`/`beta`) or a
  public GitHub repository URL (for `in_development`), or the HIP URL (for
  `proposed`). It MUST be `null` for `unverified`.
- `last_verified` MUST be an ISO 8601 date (YYYY-MM-DD) when the evidence was
  last confirmed. It MUST be `null` for `unverified`.
- `notes` MAY contain additional context (e.g., "gated behind beta flag",
  "route: /chat", "HIP-1418 §11 proposed").
- For `live` items, the `proof_url` MUST be an endpoint that returns HTTP 200
  and serves the product (not a marketing page). For Hanzo apps, the
  `hanzo.app/<route>` or `hanzo.team` endpoints are canonical.
- Status `unverified` means: "No evidence found in this repository
  (`hips/`, `app-catalog.json`, `standard.json`, public docs) as of the HIP
  creation date. A probe is pending."

### 4. Probe Rule

**Purpose:** Prevent stale `live` labels.

**Mechanism:**
- An automated probe runs daily against every `live` item's `proof_url`.
- The probe is a simple HTTP GET expecting 200 OK within 10 seconds.
- A `live` item MUST pass **3 consecutive daily probes** to retain `live`
  status.
- If a `live` item fails **any single probe**, its status is automatically
  changed to `beta` in the next `ecosystem-status.json` regeneration.
- The probe runner MUST record the probe result (pass/fail, timestamp,
  HTTP status) in an append-only log (out of scope for this HIP; the probe
  runner is a separate implementation).
- Re-promotion from `beta` to `live` requires a new 3-day consecutive pass
  streak.

**Implementation note:** The probe rule is a normative requirement. The
actual probe runner (cron job, GitHub Action, or Hanzo Task) is an
implementation detail. This HIP only specifies the rule and its effect on
status.

### 5. JSON Schema for Machine-Readable Export

The canonical export file is `ecosystem-status.json` at the repository root.
It MUST validate against the following JSON Schema (Draft 2020-12):

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://hips.hanzo.ai/schemas/ecosystem-status.json",
  "title": "Hanzo Ecosystem Status Map",
  "type": "object",
  "required": ["schema_version", "generated_at", "products"],
  "properties": {
    "schema_version": {
      "type": "string",
      "const": "1.0.0",
      "description": "Schema version for this export format"
    },
    "generated_at": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp when this export was generated"
    },
    "source_hip": {
      "type": "string",
      "const": "HIP-1474",
      "description": "The HIP that defines this export format"
    },
    "products": {
      "type": "array",
      "minItems": 15,
      "maxItems": 15,
      "items": {
        "type": "object",
        "required": [
          "canonical_id",
          "display_name",
          "owning_hip",
          "status",
          "proof_url",
          "last_verified",
          "notes"
        ],
        "properties": {
          "canonical_id": {
            "type": "string",
            "pattern": "^[a-z0-9-]+$",
            "description": "Stable machine-readable identifier"
          },
          "display_name": {
            "type": "string",
            "description": "Human-readable product name"
          },
          "owning_hip": {
            "type": "string",
            "pattern": "^HIP-\\d{4}$",
            "description": "Owning HIP number (or meta-reference)"
          },
          "status": {
            "type": "string",
            "enum": ["live", "beta", "in_development", "proposed", "unverified"],
            "description": "Current status per taxonomy"
          },
          "proof_url": {
            "type": ["string", "null"],
            "format": "uri",
            "description": "Publicly reachable evidence URL (null for unverified)"
          },
          "last_verified": {
            "type": ["string", "null"],
            "format": "date",
            "description": "ISO 8601 date when evidence was last verified (null for unverified)"
          },
          "notes": {
            "type": "string",
            "description": "Additional context (route, gating, caveats)"
          }
        },
        "additionalProperties": false
      }
    }
  },
  "additionalProperties": false
}
```

**Generation:** The `ecosystem-status.json` file is generated by a script
(not included in this HIP) that reads the canonical table below, validates
each entry against the schema, and writes the file. The script SHOULD be run
as part of the HIPs CI pipeline and on every merge to `main`.

### 6. Initial Ecosystem Status Table

The table below is the initial populated state. Status values are filled
**only where evidence exists in this repository (`app-catalog.json`,
`standard.json`, HIPs front matter, public docs)**. Items without evidence
are marked `unverified` pending probe.

| # | Canonical ID | Display Name | Owning HIP | Status | Proof URL | Last Verified | Notes |
|---|--------------|--------------|------------|--------|-----------|---------------|-------|
| 1 | `hanzo-ai` | Hanzo AI | HIP-1418 | `live` | https://hanzo.app/chat | 2026-11-29 | Brand entry point via Chat; app-catalog.json live_count=10 |
| 2 | `hanzo-bot` | Hanzo Bot | HIP-1107 | `live` | https://hanzo.app/bots | 2026-11-29 | app-catalog.json status=live, live_route=/bots |
| 3 | `hanzo-team` | Hanzo Team | HIP-1048 | `live` | https://hanzo.team | 2026-11-29 | app-catalog.json status=live, live_route=https://hanzo.team |
| 4 | `hanzo-os` | Hanzo OS | HIP-1414 | `beta` | https://factory.hanzo.ai/hanzoai/os | 2026-11-29 | HIP-1414 status=Draft, implementation-go absent; repo exists |
| 5 | `hanzo-dev` | Hanzo Dev | HIP-1330 | `live` | https://hanzo.app/dev | 2026-11-29 | app-catalog.json status=live, live_route=/dev |
| 6 | `hanzo-science` | Hanzo Science | HIP-1403 | `live` | https://hanzo.app/science | 2026-11-29 | app-catalog.json status=live, live_route=/science |
| 7 | `hanzo-cyber` | Hanzo Cyber | HIP-1418 §11 | `proposed` | https://factory.hanzo.ai/hanzoai/hips/blob/main/HIPs/hip-1418-hanzo-ai-application-catalog.md | 2026-11-29 | Proposed in HIP-1418 §11; no owning HIP or repo yet |
| 8 | `hanzo-commerce` | Hanzo Commerce | HIP-1220 | `beta` | https://factory.hanzo.ai/hanzoai/commerce | 2026-11-29 | app-catalog.json status=beta; repo exists, no public route |
| 9 | `hanzo-business-graph` | Hanzo Business Graph | HIP-1198 | `in_development` | https://factory.hanzo.ai/hanzoai/cloud/tree/main/apps/graph | 2026-11-29 | Graph capability (HIP-1198) shipped in cloud; no app entry |
| 10 | `hanzo-cloud` | Hanzo Cloud | HIP-1230 | `beta` | https://factory.hanzo.ai/hanzoai/cloud | 2026-11-29 | app-catalog.json status=beta; repo exists, no public route |
| 11 | `enso` | Enso (Router Family) | HIP-0510 | `live` | https://api.hanzo.ai/v1/models | 2026-11-29 | HIP-0510 status=Final, implementation-go=shipped; router served |
| 12 | `kai` | Kai (Decision Model) | HIP-1332 | `beta` | https://factory.hanzo.ai/hanzoai/kai | 2026-11-29 | HIP-1332 status=Draft, implementation-rust=partial; no public endpoint |
| 13 | `zen` | Zen (Generative Family) | HIP-0039, HIP-0904 | `live` | https://huggingface.co/zenlm | 2026-11-29 | HIP-0039 status=Final; open weights on HF; SKUs on api.hanzo.ai |
| 14 | `network` | Network (Zero Trust Overlay) | HIP-1173 | `live` | https://api.hanzo.ai/v1/network | 2026-11-29 | HIP-1173 status=Final, implementation-go=shipped; served at /v1/network |
| 15 | `dollar-ai` | $AI (Native Currency) | HIP-0001 | `proposed` | https://factory.hanzo.ai/hanzoai/hips/blob/main/HIPs/hip-0001-ai-coin-hanzos-native-currency.md | 2026-11-29 | HIP-0001 status=Final; chain/token params pending; ico.hanzo.network not changed |

**Evidence Sources Consulted:**
- `app-catalog.json` (schema_version 1.1.0, verified_at 2026-11-29): 10 live, 89 beta apps with `status`, `live_route`, `tier` fields
- `standard.json` (schema_version 1.0.0, version 1.2.0): 9 HIPs across 9 layers with repository mappings
- HIP front matter in `HIPs/`: `status`, `implementation-go`, `implementation-rust`, `capability` fields
- Public documentation at `https://hips.hanzo.ai`, `https://docs.hanzo.ai`, `https://api.hanzo.ai`

**Items marked `unverified` (none in initial table):** All 15 canonical products have at least
proposal-level evidence (HIP or repo). If a product had zero evidence, it
would be `unverified` with `proof_url: null`, `last_verified: null`.

### 7. Mandatory Cross-Ecosystem Architectural Invariants

Every canonical product in the ecosystem map MUST conform to the three
platform-wide invariants specified in
[HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md):

1. **Canonical CS/Systems Naming:** Packages, modules, types, and symbols MUST
   use plain CS/systems nouns (`db`, `lease`, `id`, `idempotency`, `redact`,
   `geo`, `meter`, `drain`, `rpc`, `cluster`, `testutil`) in flat namespaces
   with no compound words and hidden internals. Poetic/thesaurus-Latin names
   (`locus`, `tenure`, `mint`, `once`, `scrub`, `locate`, `supply`, `plane`,
   `coord`, `kit`, `seam`, `wire`, `forge`) are forbidden.
2. **Canonical Data Topology:** Every relational service maps 1:1 between
   OSS/local (`<service>.db` SQLite) and production (`<service>` PostgreSQL DB
   on the single shared `hanzo-sql` cluster), isolating tenants via `org_id` +
   fail-closed PostgreSQL RLS
   (`USING (org_id = NULLIF(current_setting('app.org_id', true), ''))`).
   Per-tenant `s_<52>` schemas are forbidden; only `base`
   ([HIP-1104](./hip-1104-base-hosted-backend.md)) creates per-tenant isolation
   for user-defined custom tables, strictly lazily on first write. Heavy
   append-only and indexed datasets (`audit_log`, `people`/`leads`, `o11y`, git
   search indices, CI logs) live in `hanzo-datastore` + `s3`, never Postgres.
3. **Unified Pure-PQ ZAP `:9999` + UDS Transport:** All native binary protocols
   (consensus P2P, Quasar, SQL, KV, Datastore, S3, MPC, KMS, IAM, Edge, Cloud)
   share ONE Pure-PQ mTLS 1.3 (`ML-KEM-1024 + ML-DSA-65/87`) ZAP port `:9999`
   (`zap://<host>.zt`, zero port numbers in config) over the network and ZAP
   over UDS locally. Zero HTTP for consensus, P2P, bootstrap, or state-sync;
   zero legacy ports (`:9182`, `:2380`, `:9631`, `:19653`); optional HTTP
   JSON-RPC bounded strictly to `127.0.0.1:3690` (`hanzod` loopback), `:9630`
   (`luxd`), and `:2000` (`zood`).

## Rationale

### Why a separate HIP instead of extending HIP-1418?
HIP-1418 is the **application catalog** (97 user-facing apps). This HIP is the
**architecture map** (15 canonical products including infrastructure, model
families, and currency). They serve different audiences: HIP-1418 for
customers/partners browsing apps; this HIP for engineers/integrators needing
a verified status map with machine-readable export.

### Why these 15 products?
Derived from HIP-0000's mental model, HIP-1418's brand structure, HIP-0511's
model families, HIP-1400's specification layers, and HIP-0001's currency. The
set is stable; additions require a new HIP amending this one.

### Why the probe rule?
Marketing pages and launch announcements age poorly. A `live` label that
persists after an endpoint fails misleads users and integrators. The 3-day
consecutive pass requirement filters flaky endpoints; auto-reversion to `beta`
is safe (users retain access) and visible (dashboard shows the change).

### Why `unverified` instead of assuming `proposed`?
`proposed` means a HIP exists. `unverified` means **no evidence at all** in
the corpus. They are semantically different: one is "designed not built," the
other is "unknown." Conflating them hides gaps.

## Security Considerations

- The `proof_url` for `live`/`beta` items MUST be HTTPS. HTTP or localhost
  URLs are invalid and MUST be rejected by the generator.
- The probe runner MUST NOT follow redirects to non-HTTPS destinations.
- `last_verified` dates MUST be validated as not in the future.
- The `ecosystem-status.json` export MUST be served with `Content-Type:
  application/json` and appropriate CORS headers for dashboard consumption.
- Probe logs (out of scope) MUST NOT contain authentication tokens or PII.

## References

- HIP-0000 — Hanzo AI Architecture & Framework
- HIP-0001 — AI Coin: Hanzo Network's Native Currency
- HIP-0039 — Zen — The Open-Weight Generative Family
- HIP-0510 — Enso — The Router Family
- HIP-0511 — Model Families
- HIP-0904 — Zen6
- HIP-1107 — Bot Runs on a Surface
- HIP-1048 — Team
- HIP-1173 — Network — An Org-Scoped Overlay
- HIP-1198 — Graph — The Assertion Plane
- HIP-1220 — Commerce — The Merchant Half
- HIP-1230 — Platform — The Container Plane
- HIP-1330 — Dev — The Agent Loop
- HIP-1332 — Kai — The Decision Model and the Decision Plane
- HIP-1403 — Autonomous Scientific Research Protocol
- HIP-1414 — Hanzo OS — Reproducible Native and Web Runtime
- HIP-1418 — Hanzo AI — Application Catalog and Launch Contract
- HIP-1400 — Hanzo OS Conformance & Specification Manifest
- [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) — Canonical Naming, One-DB-Per-Service RLS, and Unified Pure-PQ ZAP Transport

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
