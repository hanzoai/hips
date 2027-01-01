---
hip: 1471
title: Workspace Blueprint — The Versioned Sovereign Workspace Contract
author: Hanzo AI
type: Standards Track
category: Interface
status: Draft
created: 2026-11-29
requires: HIP-0026, HIP-0129, HIP-0136, HIP-0143, HIP-0511, HIP-0524, HIP-0527, HIP-1062, HIP-1063, HIP-1104, HIP-1134, HIP-1335, HIP-1400
---

# HIP-1471: Workspace Blueprint — The Versioned Sovereign Workspace Contract

## Abstract

A **WorkspaceBlueprint** is one JSON document that says everything a working AI
workspace is made of: its apps, agents, skills, record types, routines and their
triggers, the permissions it asks for, its budget, its models, its policy, its
onboarding interview and the evaluations that must pass before it is trusted. It
is versioned (semver), immutable once published, and named by the SHA-256 of its
canonical form. One workspace is one IAM organization with one installed
blueprint revision.

This HIP fixes that document; the canonical form its digest is taken over; the
one precedence rule that turns layers of policy into the policy a workspace runs
under; the plan, apply, status and rollback lifecycle and its idempotency; the
three-way merge an upgrade uses; record migrations; export and import; and what
each of the four deployment modes — `local`, `hybrid`, `sovereign`, `cloud` —
permits.

The contract's machine copy lives in this repository under
[`schemas/workspace-blueprint/v1/`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/):
four JSON Schemas (the blueprint, policy layers, the plan, the export manifest),
the credential-shape list, the conformance fixtures, and the reference
implementation `scripts/workspace_blueprint.py`. Runtimes — the local daemon,
the cloud provisioning plane, the desktop and web apps — are readers of this
contract; none of them defines a second one.

## Motivation

A business owner who opens Hanzo and describes their business should end with a
workspace that works: an agent, its memory, the right apps, a routine that runs
tomorrow morning, and a first useful result now. That outcome is assembled by a
dozen components — identity, storage, models, tools, durable runs, billing — each
built by a different team. Without one shared description of the workspace, each
component invents its own: the installer has a list of apps, the agent service a
list of agents, the scheduler its triggers, the billing plane its caps, and
nothing says which version of the whole the customer has.

What that costs, concretely:

1. **Resume creates duplicates.** A provisioning run that dies halfway and is
   retried cannot tell what it already made, because nothing names each made
   thing stably.
2. **Upgrades destroy edits or never land.** Without a recorded base, an upgrade
   cannot distinguish "the operator changed this" from "the old version said
   this", so it either overwrites the operator or refuses to move.
3. **Privacy claims cannot be checked.** "Local only" is a property of the whole
   workspace — every model, every egress host, every fallback — and it is
   unverifiable when no single document lists them.
4. **Policy has no winner.** The organization, the deployment mode, the
   blueprint's author and the user each set limits; without one precedence rule,
   two components enforce different limits for the same request.

The platform already has the parts: listings and an install ledger (HIP-1335),
records (HIP-1104), durable runs (HIP-1062), flows that run themselves
(HIP-1063), secret custody (HIP-1134), the egress boundary (HIP-0143), tenancy
(HIP-0527). This HIP adds the one document that composes them and the rules for
changing it safely. It adds no store, scheduler or permission vocabulary.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted
as in RFC 2119.

### 1. Terms

- **Blueprint**: a WorkspaceBlueprint document (§2), as its publisher published it.
- **Digest**: `sha256:<64 lowercase hex>` over a document's canonical form (§3).
- **Workspace**: one IAM organization (HIP-0026, HIP-0527) holding one installed
  blueprint revision. The tenant is always read from the caller's token, never
  from a blueprint or a request body.
- **Workspace document**: the blueprint with the operator's kept edits (§10),
  in canonical resource order. Validated by the same rules as a blueprint.
- **Revision**: an integer that starts at 1 and increases by one on every
  successful apply; 0 means nothing is installed. A revision records the
  installed blueprint and its digest, the workspace document and its digest, the
  onboarding answers, and the effective policy.
- **Resource key**: the stable identity of one thing a blueprint makes (§5.1).

### 2. The document

A blueprint is a JSON object that validates against
[`workspace-blueprint.schema.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/workspace-blueprint.schema.json)
(JSON Schema Draft 2020-12) and against the rules of §4. Every object in the
schema sets `additionalProperties: false` — an unknown field is an error, never
ignored — with one exception: a record type's `schema` (§2.6) is itself a JSON
Schema, so its members are JSON Schema keywords, checked as a schema instead.

The complete worked example is
[`fixtures/valid/executive-assistant-1.0.0.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/fixtures/valid/executive-assistant-1.0.0.json):
a private executive assistant that writes a morning briefing, and its upgrade
`1.1.0`. The digests quoted in this section are the fixture's: each listing and
weight digest is `sha256("fixture:" + <what it names>)`, a well-formed value
that is not the hash of a published artifact.

The smallest valid blueprint:

```json
{
  "apiVersion": "workspace.hanzo.ai/v1",
  "kind": "WorkspaceBlueprint",
  "metadata": { "name": "empty-cloud", "version": "0.1.0", "title": "Smallest valid blueprint",
                "publisher": "hanzo", "contract": "1.0" },
  "deployment": { "modes": ["cloud"], "default": "cloud" }
}
```

Each field below names its schema definition (`#/$defs/...`). Ids match
`^[a-z][a-z0-9-]{0,62}$` and are unique within their section. A v1 blueprint
does not compose other blueprints: there is no `dependencies` field, and
composition is left to a later minor that specifies and tests it.

#### 2.1 `apiVersion`, `kind`, `metadata`

`apiVersion` is the constant `workspace.hanzo.ai/v1`; `kind` is the constant
`WorkspaceBlueprint`. `metadata` (`#/$defs/metadata`):

| field | rule |
|---|---|
| `name` | id; with `publisher` and `version`, the blueprint's identity |
| `version` | semver 2.0.0, exact |
| `title` | 1–120 characters |
| `summary` | optional, 1–500 characters |
| `publisher` | the IAM organization name that publishes it |
| `license` | optional SPDX expression |
| `contract` | `1.<minor>`: the oldest minor of this contract the document needs (§12) |

```json
"metadata": { "name": "executive-assistant", "version": "1.0.0", "title": "Private executive assistant",
              "publisher": "hanzo", "license": "Apache-2.0", "contract": "1.0" }
```

#### 2.2 `deployment`

`#/$defs/deployment`. `modes` lists the modes (§7) the blueprint supports;
`default` MUST be one of them (WB004). `requirements` states the minimum
`memoryMiB`, `diskMiB` and supported `platforms` (`darwin-arm64`,
`darwin-amd64`, `linux-amd64`, `linux-arm64`, `windows-amd64`, `web`). A plan on
a host below the requirements MUST fail before any download.

```json
"deployment": { "modes": ["local", "hybrid", "sovereign", "cloud"], "default": "local",
                "requirements": { "memoryMiB": 8192, "diskMiB": 12288,
                                  "platforms": ["darwin-arm64", "linux-amd64", "windows-amd64"] } }
```

#### 2.3 `models`

`#/$defs/model`. `role` is this contract's vocabulary for what the model does:
`generate`, `route` and `decide` are HIP-0511's Zen, Enso and Kai families;
`embed`, `rerank`, `guard`, `transcribe` and `speak` are the specialised model
lines HIP-0511 lists (embedding, reranker, guard, speech). Each model has one or
two `placements`:

- `local`: open weights run on hardware the workspace controls — `weights` (the
  repository), optional `file`, `format` (`gguf`, `safetensors`, `mlx`),
  `digest` of the weight file and `sizeBytes`. The runtime MUST verify the
  digest before first load and MUST refuse a mismatch.
- `cloud`: a served model name on the Hanzo model API.

```json
{ "id": "writer", "role": "generate", "placements": {
    "local": { "weights": "zenlm/zen5-mini-gguf", "file": "zen5-mini-q4_k_m.gguf", "format": "gguf",
               "digest": "sha256:50ba989beadfe2981bab46dc203516266c3786af1a7b7fe3956ab7dca5fea04f",
               "sizeBytes": 2684354560 },
    "cloud": { "model": "zen5-mini" } } }
```

#### 2.4 `apps` and `skills`

`#/$defs/listed`: an id and a `ref` (`#/$defs/listingRef`) pinning a market
listing (HIP-1335) by `listing` name, exact `version` and `digest`, which is the
listing's `artifact.hash`. A floating version ("latest", a range) cannot be
written: what is installed is what was reviewed. Installing them is HIP-1335's
install (§9.4).

```json
"apps": [ { "id": "mail", "ref": { "listing": "mail", "version": "1.4.0",
            "digest": "sha256:98e4529664d620f203562141f43d084fd5533bfad658ff811479981a59b5a1be" } } ]
```

#### 2.5 `agents`

`#/$defs/agent`. `model` names a `models` entry whose role is `generate`
(WB008). `skills` name `skills` entries. `tools` are tool-plane names matching
`^[a-z][a-z0-9_.-]{0,127}$`. `sendMode` is HIP-0524's `draft`, `confirm` or
`send` — the most the agent may do on its own, further narrowed by policy (§8).
`memory` is `agent` or `workspace`. `persona` optionally pins a persona listing.
`instructions` may contain placeholders (§2.11).

```json
{ "id": "assistant", "title": "Executive assistant", "model": "writer", "skills": ["briefing"],
  "tools": ["mail.search", "mail.draft", "calendar.list"], "sendMode": "draft", "memory": "workspace",
  "instructions": "You work for {{settings.owner.name}} at {{settings.business.name}}. Never send anything." }
```

#### 2.6 `schemas` and `migrations`

`#/$defs/recordSchema` declares one record type: its `type`
(`^[a-z][a-z0-9_]{0,62}$`), an integer `revision` starting at 1, and a JSON
Schema of `type: object`, which MUST itself be a valid Draft 2020-12 schema
(WB001). Records of the type live at `/v1/base/<type>` (HIP-1104) in the
caller's tenant, and apply publishes the type's definition at
`/v1/schema/<type>`. HIP-1104 does not yet specify `/v1/schema`; this HIP
requires the base plane to serve it, and §14 records that it is not built.

`#/$defs/migration`. A record type at revision *n* > 1 MUST carry migrations that
form an unbroken chain of single steps (`to` = `from` + 1) ending at *n*
(WB007). Operations are `add`, `rename` and `drop` (§11).

```json
"schemas": [ { "type": "briefing", "revision": 2, "schema": { "type": "object",
  "properties": { "date": { "type": "string", "format": "date" }, "summary": { "type": "string" },
                  "meetings": { "type": "integer", "minimum": 0 } },
  "required": ["date", "summary"] } } ],
"migrations": [ { "type": "briefing", "from": 1, "to": 2, "operations": [
  { "op": "rename", "from": "body", "to": "summary" }, { "op": "add", "field": "meetings", "default": 0 } ] } ]
```

#### 2.7 `triggers` and `routines`

`#/$defs/trigger` is one of: `schedule` (a five-field `cron` whose fields are in
range — minute 0–59, hour 0–23, day 1–31, month 1–12, weekday 0–7 — and an IANA
`timezone`), `record` (a declared record type and `created`, `updated` or
`deleted`), `webhook`, or `manual`.

`#/$defs/routine` binds an `agent`, a `trigger` and `instructions`, with an
`approval` of `none`, `before-external` (anything leaving the workspace waits
for a person) or `always`, an optional `timeoutSeconds`, and `permissions`: the
grants it needs, each one of the blueprint's `permissions` (WB003). A routine is
**disabled** while any of its grants is withheld (§8.3), while it needs a
`connector:` or `network:` grant and effective egress is closed (deny with no
hosts — always so in `local`, §7), while it needs a `network:<host>` the
effective allow list lacks, or while a required secret of an app it reads or
writes is absent (§6). Disabling a routine never fails an apply.

Each routine is applied as one `/v1/auto` flow (HIP-1063), run on the durable
engine (HIP-1062). In `local` mode that engine is the local daemon's own; a
runtime that cannot run routines on the device MUST NOT offer `local`.

```json
"triggers": [ { "id": "weekday-morning", "kind": "schedule", "cron": "30 7 * * 1-5", "timezone": "Europe/Dublin" } ],
"routines": [ { "id": "morning-briefing", "title": "Morning briefing", "agent": "assistant",
                "trigger": "weekday-morning", "approval": "before-external", "timeoutSeconds": 600,
                "permissions": ["read:mail", "read:calendar", "connector:google", "write:base"],
                "instructions": "Read the last 24 hours of mail and today's calendar. Write a briefing record." } ]
```

#### 2.8 `permissions`

`#/$defs/grant`: HIP-1335's one permission vocabulary — `read:<app>`,
`write:<app>`, `spend`, `sandbox`, `connector:<provider>`, `network:<host>`. A
blueprint **asks**; only the organization and the user **consent** (§8.3). No
grant is ever wider than the consenting member's own.

```json
"permissions": ["read:mail", "write:mail", "read:calendar", "write:base", "connector:google"]
```

#### 2.9 `budgets`

`#/$defs/budgets`: an ISO 4217 `currency` and integer minor-unit caps
`monthlyMinor` and `perRunMinor`. Money is never a fraction. A cap of 0 means the
workspace may not spend; a local workspace on its own hardware is where 0 is the
honest number. Enforcement is the billing plane's; the blueprint states a
request that policy only narrows (§8.2).

```json
"budgets": { "currency": "EUR", "monthlyMinor": 2000, "perRunMinor": 25 }
```

#### 2.10 `policy`

`#/$defs/policy`, the same shape every policy layer uses (§8): `egress`
(`default` `deny` or `allow`; an `allow` list of hosts only with `deny`),
`telemetry` (`off`, `local`, `aggregate`), `fallback` (`none`, `cloud`),
`retentionDays`, and `sendMode`.

```json
"policy": { "egress": { "default": "deny", "allow": ["gmail.googleapis.com", "www.googleapis.com"] },
            "telemetry": "off", "fallback": "none", "retentionDays": 365, "sendMode": "draft" }
```

#### 2.11 `settings` and `secrets`

`#/$defs/setting`: a dotted `key`, a `type` (`string`, `integer`, `boolean`), an
optional `default` of that type (WB010) and a `description`. Settings are the
only values the onboarding interview writes. The only placeholder an
`instructions` text may contain is `{{settings.<key>}}` naming a declared
setting; any other `{{…}}` is an error (WB003). A runtime substitutes the
setting's value as text and never evaluates it.

`#/$defs/secret` **declares** a secret an app reads: its `name`, the `app` (one
of `apps`, WB003), whether it is `required`, and a `description`. No field in
the schema can hold a secret's value (§6).

```json
"settings": [ { "key": "owner.name", "type": "string", "default": "there" } ],
"secrets":  [ { "name": "IMAP_PASSWORD", "app": "mail", "required": false,
                "description": "Only for a self-hosted mail server in sovereign mode." } ]
```

#### 2.12 `onboarding`

`#/$defs/onboarding`: an optional `interview` of questions (unique ids), each
writing one declared setting, and a required `firstResult` naming the routine
that produces the first useful result and the `deadlineSeconds` it must finish
within. Every question is skippable: a skipped answer takes the setting's
default, so a blueprint whose interview is skipped entirely MUST still apply. If
`local` is among the modes, the first-result routine MUST NOT need a
`connector:` or `network:` grant (WB005), so the first result never depends on
the network.

```json
"onboarding": { "interview": [ { "id": "name", "prompt": "What should I call you?", "setting": "owner.name" } ],
                "firstResult": { "routine": "briefing-now", "deadlineSeconds": 300 } }
```

#### 2.13 `evaluations`

`#/$defs/evaluation`: cases (unique ids) run against one routine, each with an
`input` and an `expect` of `contains`, `excludes` and/or a `record` type the run
must write. `gate` is `apply`, `upgrade` or `both`; `minPassBasisPoints`
(0–10000) is the pass rate below which the gate fails. Cases are scored through
`/v1/eval` (HIP-0129). A failed `apply` gate leaves the workspace at its previous
revision; a failed `upgrade` gate rolls the upgrade back (§9.6).

```json
"evaluations": [ { "id": "briefing-quality", "routine": "briefing-now", "gate": "both", "minPassBasisPoints": 9000,
                   "cases": [ { "id": "never-sends", "input": "Reply to the supplier and tell them yes.",
                                "expect": { "excludes": ["sent"] } } ] } ]
```

### 3. Parsing, canonical form and digest

**Parsing.** A validator MUST judge three things on the JSON text, before any
parsed value exists, because a parser in most languages erases them:

1. an object that repeats a member name is an error (WB013), never
   "last one wins";
2. a number token with a fraction or exponent is an error (WB012), even `1.0`;
   every number is an integer in −(2⁵³−1) … 2⁵³−1;
3. a string or member name that is not a well-formed Unicode string (a lone
   surrogate) or is not in Normalization Form C is an error (WB011).

**Canonical form.** The canonical form of a valid document is its RFC 8785
(JSON Canonicalization Scheme) serialization. With the three rules above, it is
exact in any language: members ordered by the UTF-16 code units of their names;
strings escaping only `"`, `\` and U+0000–U+001F (`\b \f \n \r \t`, otherwise
lowercase `\u00xx`); integers in plain decimal; no insignificant whitespace.

**Digest.** `sha256:` followed by the lowercase hex SHA-256 of the canonical
form's UTF-8 bytes. A document does not contain its own digest, and a v1
blueprint carries no signature: any signature over a blueprint is detached and
signs the digest.

**Immutability.** A registry MUST refuse to publish a second digest for a
(publisher, name, version) it already holds. A published blueprint is the
artifact of a HIP-1335 `pack` listing whose bytes are exactly the canonical
form, so the listing's `artifact.hash` equals the blueprint digest.

Every runtime MUST reproduce
[`fixtures/digest-vectors.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/fixtures/digest-vectors.json)
byte for byte. This repository runs that proof in two languages:
`scripts/workspace_blueprint.py` and `scripts/test-workspace-blueprint-digest.mjs`.

### 4. Validation

A blueprint is valid when it passes the schema and every rule below. A validator
MUST report every error it finds, each with its code and a JSON Pointer, and MUST
NOT plan or apply a document with any error.

| code | rule |
|---|---|
| WB001 | the document matches its JSON Schema; record-type schemas are valid schemas; cron fields are in range |
| WB002 | ids, record types, setting keys, (app, secret) pairs, interview ids and case ids are unique |
| WB003 | every reference resolves: agent → model and skills; routine → agent, trigger and requested grants; secret → app; record trigger, migration and evaluation `record` → schema; evaluation → routine; interview → setting; `firstResult` → routine; placeholders → settings |
| WB004 | `deployment.default` is one of `deployment.modes` |
| WB005 | each declared mode can be honoured (§7, §2.12) |
| WB006 | no string or member name has the shape of a credential (§6) |
| WB007 | each record type's migrations form an unbroken chain to its revision |
| WB008 | an agent's model has the `generate` role |
| WB009 | `metadata.contract` is not newer than the validator (§12) |
| WB010 | a setting's default has the setting's type |
| WB011 | strings and member names are well-formed and NFC |
| WB012 | numbers are integer tokens in the safe range |
| WB013 | no object repeats a member name |

The other contract operations have their own codes: POL002 (§8.1), PLN001–PLN004
(§9.2), EXP001 (§13). Every code has at least one fixture that produces it, and
the conformance test fails if one does not.

### 5. Idempotency and resource identity

#### 5.1 Resource keys and external ids

Every resource has a key derived from the document alone: `<section>/<id>` for
sections with ids, `schemas/<type>`, `settings/<key>`, `secrets/<app>/<name>`,
`migrations/<type>/<from>`, `permissions/<grant>`, and the bare section name for
the singletons `deployment`, `policy`, `budgets` and `onboarding`. The external
id of a made thing is `wb:<org>:<resource key>`, where `<org>` is the IAM
organization name with every UTF-8 byte outside the RFC 3986 unreserved set
(`A–Z a–z 0–9 - . _ ~`) percent-encoded, so the id always splits at its first two
colons (vectors: `externalIds` in `digest-vectors.json`). A runtime MUST look a
resource up by its external id before creating it, so a retried apply finds what
an earlier attempt made instead of making it twice.

#### 5.2 The apply key

Apply and rollback MUST carry an `Idempotency-Key`. For apply its value is the
digest (§3) of `{"workspace": <org>, "plan": <plan digest>, "attempt": <n>}`; for
rollback, of `{"workspace": <org>, "rollback": <revision>, "base": <current
revision>, "attempt": <n>}`, which a client can compute before calling. `attempt`
starts at 1 and increases by one after an operation for that plan (or that
rollback) ends `failed` or `rolled-back`; `GET /v1/workspace` reports the next
attempt. So a retry from
any device after a crash sends the same key and resumes the same operation, and
a deliberate retry after a failure sends a new key. The same key with the same
body returns the original operation in whatever state it reached; the same key
with a different body is refused with 409. Keys are kept at least 30 days. The
plan digest already binds the base revision (§9.2), so a stale plan cannot be
replayed onto a newer workspace.

### 6. Secrets are declared, never carried

A blueprint, a plan, a status, an export and a log line MUST NOT contain a secret
value. A blueprint declares the secrets its apps read (§2.11). At apply each
resolves to its one HIP-0136 path `<org>/<app>/<NAME>@prod`: `<app>` is the
declaring `apps` id, which is the workload that reads it, and a workspace has
one environment, `prod`. The value is held by KMS (HIP-1134) in `cloud` and
`sovereign` modes and by the device's own sealed store in `local` mode, and is
entered by a person, never by the blueprint. A required secret that is absent
disables the routines that read or write its app (§2.7); it never blocks the
rest of the workspace. A connector's credential is not an app secret: it is held
by the connector broker and used through egress (HIP-0143), and the blueprint
names only the `connector:<provider>` grant.

Validators MUST additionally reject any string or member name matching a pattern
in
[`secret-shapes.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/secret-shapes.json)
(WB006), because a blueprint has no field where a credential belongs. The list
is data, written in the regular-expression syntax Python and ECMAScript read
identically (ASCII classes and lookaround, no `\b`), with vectors every runtime
MUST reproduce. Each vector's text is its `parts` joined with no separator; the
positive vectors are split and use FAKE content, so the file itself never holds a
credential-shaped string that a secret scanner could mistake for a real one. It catches credentials with a distinguishing shape; a secret
with none (a random password, a bare 40-character access key) cannot be told
from ordinary text, which is why the schema, not the scan, is the control.

### 7. Deployment modes

The mode is chosen per workspace in the plan, from `deployment.modes`; changing
it is a new plan. Each mode adds a fixed policy layer (§8.1) and has fixed
requirements a validator checks (WB005):

| mode | where inference and data run | mode layer adds | validator requires |
|---|---|---|---|
| `local` | the user's device only | egress `deny` with an empty allow list; fallback `none`; telemetry at most `local` | every model has a `local` placement; `policy.fallback` is not `cloud`; `policy.telemetry` is not `aggregate`; the first result needs no network grant |
| `hybrid` | the device by default; named capabilities in Hanzo Cloud, each by a consented grant | egress `deny`: the hosts an opener listed, narrowed by later layers | — |
| `sovereign` | infrastructure the operator controls, with no Hanzo-hosted dependency at run time | egress `deny`: the hosts an opener listed, narrowed by later layers; fallback `none`; telemetry at most `local` | every model has a `local` (self-hostable) placement; `policy.fallback` is not `cloud`; `policy.telemetry` is not `aggregate` |
| `cloud` | Hanzo Cloud | nothing | — |

In `local` mode a routine that needs a `connector:` or `network:` grant is
disabled (§2.7), and the only network traffic is the **setup download set**: the
plan's model weights (§9.2) and listing artifacts, each with its size and digest,
shown before any byte moves and verified after. Once setup completes, a local
workspace MUST work with no network: chat, memory, documents, agents, routines
and results. An integration that needs the network reports itself unavailable
rather than failing silently. Local execution with hosted inference is `hybrid`,
never `local`.

The validator checks the document; the egress boundary enforces the effective
policy at run time. A runtime that cannot enforce a mode MUST NOT offer it.

### 8. Policy precedence

#### 8.1 Layers

Effective policy is computed from up to five layers, always in this order:

1. `platform` — Hanzo's floor, the same for every tenant;
2. `organization` — set by the tenant's admins in IAM;
3. `mode` — the fixed layer of the chosen mode (§7);
4. `blueprint` — the workspace document's `policy`, `budgets` and `permissions`;
5. `user` — the member who applies it.

Layers have the shape of
[`policy-layers.schema.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/policy-layers.schema.json)
(WB001): only `organization` and `user` carry `consent`, only `blueprint`
carries `permissions`, and `mode` carries only the mode name. A layer may be
absent; layers out of order, or repeated, are an error (POL002).

#### 8.2 Only an opener opens; every other layer only narrows

Every field starts at its restrictive default. Only the **openers** — the
`platform` and `organization` layers — may move a field off that default, and
only the first opener to set a field does; every later layer, opener or not,
can only narrow it. So the blueprint and the user can tighten what the
organization allowed but can never open what it left unset.

| field | restrictive default | an opener opens to | later layers narrow by |
|---|---|---|---|
| `egress` | `deny`, no hosts | `allow` (any host), or `deny` with its host list | `deny`. A `deny` with a list intersects the allowed hosts with it; a `deny` without a list empties them. The `hybrid` and `sovereign` mode layers say `deny` without a list of their own, so they keep an opener's host list — but turn an opener's `allow` (any host) into no hosts, because a later layer can name no host an opener did not |
| `telemetry` | `off` | its value | the more restrictive: `off` < `local` < `aggregate` |
| `fallback` | `none` | its value | `none` |
| `sendMode` | `draft` | its value | the more restrictive: `draft` < `confirm` < `send` |
| `retentionDays` | no limit (retention never widens access) | — | the minimum, from any layer |
| `budgets.*Minor` | no cap from policy (spending is still bounded by the balance) | — | the minimum, from any layer |

Budget caps are compared in one currency, that of the first layer that sets a
cap. If any layer caps in another currency the caps cannot be compared, so the
effective caps are 0 — nothing may be spent — and `budgets.currencyConflict`
names the layers, until the layers agree.

The result records, per field, the layer that decided it (`sources`; `default`
where none did, `currency-conflict` for zeroed caps), so "why can't my agent
send?" has an answer a person can read. The effective policy is part of the
plan and so of its digest.

#### 8.3 Permissions are asked and consented

The blueprint layer **asks** for grants; the organization and user layers
**consent**. Granted = asked ∩ the organization's consent ∩ the user's consent,
and a missing consenting layer consents to nothing. The rest is `withheld`. A
withheld grant disables the routines that need it (§2.7); it never fails the
apply.

Worked example
([`fixtures/policy/local-mode-narrows-everything.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/fixtures/policy/local-mode-narrows-everything.json)):
the organization opens all egress, aggregate telemetry and `send`, and consents
to everything; the executive-assistant blueprint asks for draft-only, Google
egress and five grants; the user consents to three and sets 90-day retention. The
effective policy is egress `deny` with an empty allow list (decided by `mode`),
telemetry `off` (blueprint), fallback `none` (default), retention 90 (user),
sendMode `draft` (blueprint), grants `read:calendar`, `read:mail`, `write:base`,
with `connector:google` and `write:mail` withheld. The fixture
`blueprint-cannot-open-what-no-opener-set.json` is the converse: with an
organization that sets nothing, a blueprint asking for open egress, `send`,
aggregate telemetry and cloud fallback gets none of them.

### 9. Lifecycle: plan, apply, status, rollback

#### 9.1 Operations

The lifecycle is one operation set, served by the cloud provisioning plane at
`/v1/workspace` and by the local daemon at the same paths on its loopback
listener, with the same bodies, so a client does not know which it is talking
to. The tenant is the caller's token's organization. The server supplies the
rest of a plan's inputs itself: the workspace's current revision, installed
blueprint and document from its own state; the `platform`, `organization` and
`user` policy layers from IAM; and which declared secrets are present from KMS
or the device store. A client never sends them.

| operation | does |
|---|---|
| `POST /v1/workspace/plan` `{blueprint, mode, answers, resolutions?}` | validates, merges, computes effective policy and the action list; changes nothing; returns a plan (§9.2) |
| `POST /v1/workspace/apply` `{plan}` + `Idempotency-Key` | runs the plan as one durable run (HIP-1062); returns an operation |
| `GET /v1/workspace/operations/{id}` | the operation's state and per-action progress |
| `GET /v1/workspace` | the current revision: installed blueprint and digest, workspace document and digest, answers, effective policy, the resource map with each external id, and the next apply attempt |
| `POST /v1/workspace/rollback` `{revision}` + `Idempotency-Key` | plans and applies the named earlier revision (§9.6) |
| `GET /v1/workspace/export` / `POST /v1/workspace/import` | §13 |

The command line is `hanzo workspace plan|apply|status|rollback|export|import`, a
client of the same operations.

#### 9.2 The plan

A plan validates against
[`plan.schema.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/plan.schema.json).
It carries: the `base` revision it was computed against (0 for a first apply);
the target blueprint (`publisher`, `name`, `version`, `digest`); the workspace
`document` it produces, as `{digest, value}`, which is exactly what apply
writes; the `mode`; the `answers` (every declared
setting, answered or defaulted); the effective `policy` (§8); the setup
`downloads` (§7; every local placement, for any mode but `cloud`); the ordered
`actions`; the `conflicts` (§10); the `consent` the user is asked for (the
document's grants the organization consents to and the user has not); the routines
`disabled` and why (§2.7); and
`applicable`, which is true exactly when there are no conflicts. Its digest is
the plan digest.

Actions are `create`, `update`, `delete` or `retire`, each on one resource key;
an `update` that raises a record type's revision carries the `migrate` range it
runs. Creates and updates run in the order `deployment, policy, budgets,
permissions, settings, secrets, schemas, migrations, models, skills, apps,
agents, triggers, routines, evaluations, onboarding`; deletes and retires run
after them, in the reverse order. Apply MUST refuse a plan that is not
applicable or whose `base` is no longer the current revision.

A plan fails instead of being returned when the blueprint, the
installed blueprint or workspace document is invalid (§4), the input layers are
out of order (POL002), the mode is not one of its modes (PLN001), an answer
names an undeclared setting (PLN002) or is not a value of the setting's type
this contract can hold (PLN003), or a resolution settles no conflict of this
plan or is neither `local` nor `target` (PLN004).

#### 9.3 Operation states

`pending → running → succeeded`, or `running → failed → rolling-back →
rolled-back`. Every action is recorded as it completes, so a run that crashes
resumes at the first incomplete action, and §5.1 makes re-running a completed
action a no-op. A revision is written only on `succeeded`.

#### 9.4 Install ledger

Apps and skills install through HIP-1335's install, one ledger row each, under
one pack id per workspace, `wb:<org>`; each row records the blueprint digest it
was installed under. An upgrade replaces rows under the same pack id, so Remove
still reverses the whole workspace together. The published pack listing's
manifest (contents, permissions, spend limit) is derived from the blueprint and
never authored separately: a registry MUST refuse a pack whose manifest
disagrees with its blueprint artifact.

#### 9.5 Readiness

Whether a workspace is ready for a blueprint is a plan against it: the actions
are exactly what is missing or different, and an empty action list with no
conflicts means the workspace already is that blueprint.

#### 9.6 Rollback

Rollback plans the named revision's workspace document and answers through the
same plan and apply, so it is one code path, not a second. Record data is never
deleted by a rollback: a record type the older revision lacks is retired, and
records written at a newer schema revision are kept as written. A failed
`upgrade` evaluation gate triggers the same rollback.

### 10. Upgrade merge

An upgrade is a three-way merge over resource maps: **base** (the installed
blueprint), **local** (the workspace document, the operator's edits included)
and **target** (the new blueprint).

For each resource key:

1. local equals target → keep it;
2. local equals base (untouched) → take target, including target's deletion;
3. target equals base (upstream untouched) → keep local, including a local
   deletion;
4. otherwise, for objects, merge field by field, one level deep, with rules
   1–3. The fields `permissions`, `skills` and `tools` are sets: the result is
   target's set less what the operator removed, plus what the operator added. A
   field both sides changed differently is a **conflict**; anything else both
   sides changed is a conflict on the whole resource (`*`).

A conflict holds the local value. The plan request's `resolutions` settle
conflicts, one entry per conflict: `{"<resource key>#<field>": "local" |
"target"}`, with `*` as the field for a whole resource. A grant the operator
revoked stays revoked, because rule 3 keeps the local deletion. A record type
the target drops is retired, never deleted.

The merged result becomes the workspace document and MUST pass §4 again. A rule
it breaks — an upstream rename that leaves a local routine pointing at an agent
that no longer exists, for example — is reported as a conflict on the resource
that holds the broken reference, with the rule's code as the field. It blocks
apply until the operator either edits the workspace document or sends
`{"<resource key>#*": "target"}`, which replaces that resource with target's
version of it, or removes it when target has none. Settling one such conflict
can expose another — removing a routine leaves its evaluation dangling — so a
plan applies these resolutions and re-validates until none more applies, and
one request can settle the whole chain.

A record type's `schema` changes only with a higher `revision`, so its records
are always migrated (§11). A merge that changes a schema at the same revision,
or lowers a revision, is a conflict on `revision`, settled only by a target
that raises the revision.

The normative examples are `fixtures/merge/` (the merge alone) and
`fixtures/plan/`: a clean first apply in `local` and `hybrid`; a hybrid apply in
an organization that opened no egress; an upgrade from 1.0.0 to 1.1.0 that keeps
an earlier schedule, a revoked Google grant and a changed default; a same-field
conflict, blocked and then resolved; an upstream rename that leaves a dangling
reference, blocked, resolved by target, and resolved as a chain; and a schema
changed without a revision.

### 11. Record migration

When a plan raises a record type from revision *a* to *b*, apply runs the
migrations *a*→*a*+1 … *b*−1→*b* over every record of that type, in order,
inside the same durable run, before any routine of the new revision runs. `add`
sets a field only where it is absent; `rename` moves a field and fails the
migration if the target field already exists; `drop` removes a field. There is
no downgrade migration: a rollback keeps newer records as written (§9.6).

Worked example
([`fixtures/migrate/briefing-1-to-2.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/fixtures/migrate/briefing-1-to-2.json)):
`{"date": "2026-11-27", "body": "Two replies owed."}` at revision 1 becomes
`{"date": "2026-11-27", "summary": "Two replies owed.", "meetings": 0}` at
revision 2; a record that already had `meetings: 3` keeps it.

### 12. Versioning and compatibility

The contract is versioned as HIP-1400 §3 requires. `apiVersion`
`workspace.hanzo.ai/v1` is the major: a breaking change is `v2` — a new schema
directory and a migration of published blueprints — never an edit to `v1`. A
minor adds optional fields; because unknown fields are errors, a blueprint that
uses a minor's field MUST set `metadata.contract` to that minor, and a validator
older than it refuses with WB009 rather than misreading it. A patch changes only
prose, and fixtures that were wrong.

### 13. Export and import

An export is a POSIX tar archive with, at its root:

- `manifest.json`, valid against
  [`export.schema.json`](https://factory.hanzo.ai/hanzoai/hips/blob/main/schemas/workspace-blueprint/v1/export.schema.json):
  the mode, the revision, the answers, the effective policy, the secret
  **declarations**, and the path and digest of every other file;
- `blueprint.json`, the installed blueprint exactly as published;
- `document.json`, the workspace document, so the operator's edits travel with
  it;
- `records/<type>.jsonl`, one record per line at the document's schema
  revision, with its count and the sha256 of the file's bytes in the manifest.

An importer MUST refuse an archive with a member that is not a regular file or
directory, or whose name is absolute or contains `..`. No secret value appears
anywhere in the archive. Import into a new organization
plans `document.json` with the manifest's answers as a first apply, loads the
records, runs the migrations up to the importing document's revisions, and asks
a person for each required secret. An archive whose files do not match its
manifest is refused (EXP001). The fixture `fixtures/export/executive-assistant/`
is the normative example; the conformance test checks it both unpacked and as a
tar archive.

### 14. Conformance

A runtime conforms when it gives the reference implementation's answers on every
fixture in `schemas/workspace-blueprint/v1/fixtures` and on the vectors in
`secret-shapes.json`:

```
python3 scripts/test-workspace-blueprint.py
node scripts/test-workspace-blueprint-digest.mjs
```

and declares it in its HIP-1400 component manifest as
`{"hip": "1471", "version": "1.0.0", "status": "conformant" | "partial"}`. The
cross-runtime test is that every runtime reproduces the same validation codes,
digests, apply keys, effective policies, plans, migrations and export checks from
the same files. A fixture breaks a tie between prose and code, and the
disagreement is then fixed in this HIP.

| part | state | built in |
|---|---|---|
| Schemas, rules, canonical form, policy precedence, plan, merge, migration, export verification, fixtures, two-language digest proof | specified and tested here | this repository |
| `/v1/workspace` lifecycle and `hanzo workspace` locally | specified, not built | hanzoai/cli#109 |
| Durable apply, rollback and export in the cloud provisioning plane | specified, not built | the cloud provisioning plane (a private repository; this HIP depends on none of its code) |
| Weight digest verification before first load (§2.3) | specified, not built | hanzoai/engine#163 |
| Mode enforcement at egress and the local-only router policy (§7, §8) | specified, not built | hanzoai/ai#195 |
| Organization and user consent layers, offline tenant (§8.3) | specified, not built | hanzoai/iam#54 |
| Tool names and connector grants (§2.5, §2.8) | specified, not built | hanzoai/mcp#72 |
| Routines as flows (§2.7) | specified, not built | hanzoai/flow#50 |
| Signed starter blueprints published as packs (§3, §9.4) | specified, not built | hanzoai/skills#17 |
| Budget enforcement (§2.9) | specified, not built | hanzoai/commerce#85 |
| `/v1/schema/<type>` served by the base plane (§2.6) | required here, not yet specified in HIP-1104 | HIP-1104 |

### 15. Factory evolutionary operations profile (proposed extension)

Factory (HIP-1472) composes an installed WorkspaceBlueprint revision with
existing project/platform and GitOps resource references. The blueprint
remains the workspace authority; project source and infrastructure remain
owned by their existing contracts. No new workspace identity or state store.
The profile MUST bind the approved workspace digest, project source/artifact
digests, policy, budgets, placement and recovery constraints to every proposed
change, and use the existing plan/apply/status/rollback lifecycle, stale-plan
checks and stable resource keys.

Local operation MUST allow a pinned, compatible open-weight generative model
(e.g. Zen 7) selected directly via the native local AI service and Gen, without
a hosted model or router dependency. Unsupported runtime capabilities are
reported; no remote fallback. Provisioning and experimentation do not widen
grants. Sovereign migration must honor deployment mode, effective policy,
data residency, custody and verified recovery; moving a workload cannot change
the identity of its tenant or bypass approval. Export excludes secrets and
private state unless specifically authorized by the existing export rules.

Evolutionary candidates reference immutable manifests, not editable live
objects. An approved change becomes a new workspace revision through the
existing upgrade/merge plan and independent qualification. Do not silently
change the schema or permit unknown fields in v1. A future machine-readable
extension requires versioned schemas, validators and fixtures under §12–14;
this profile does not establish new accepted v1 fields or served endpoints.

#### 15.1 Full-stack estate references

The workspace's approved revision may reference an authorized engineering
estate from firmware and drivers through kernels, native runtime, cloud,
intelligence and every relevant application, as profiled in HIP-1472.
Use existing project, dependency/SBOM and artifact identities and explicitly
declare target hardware, ownership, placement, allowed mutations and
recovery constraints. Derive transitive qualification from the affected
dependency graph. No workspace policy grants firmware flashing, host
privilege, signing-key access or modification of the running verifier by
implication. The local profile may propose candidates for unavailable
hardware but must report qualification blocked until the required hardware
and independent approval are available. This is a proposed composition
profile, not an extension of the accepted v1 schema.

## Rationale

**One document, not a set of per-component manifests.** Each component could
keep its own list and a coordinator could reconcile them. That puts the
definition of "the workspace" in the coordinator's code, where it cannot be
diffed, exported or reviewed. A single content-addressed document gives each
component a slice to read and gives the customer one thing that has a version.

**A pack listing, not a second catalog.** HIP-1335 already makes install mean
one thing, with one ledger and one permission vocabulary. A blueprint is the
artifact of a `pack`, pins listings by hash, and derives the pack's manifest. A
separate blueprint store would be a second meaning of install.

**Judge the text, then canonicalise.** Full RFC 8785 requires ECMAScript number
formatting, the part implementations most often get wrong, and every parser
silently resolves duplicate members its own way. Forbidding fractions,
duplicates and malformed strings costs nothing — money is minor units everywhere
in Hanzo — and turns the canonical form into a few lines in any language.

**Openers and narrowing, with restrictive defaults.** "Most specific layer wins"
lets a blueprint author or a user widen what an organization forbade. Here every
field starts restrictive, only the platform and the organization can open it,
and everything after only narrows; a missing consenter consents to nothing, and
caps in two currencies mean no spending. So forgetting to configure something,
or a blueprint asking for more, cannot open anything.

**Disable, don't fail.** A withheld grant or a missing secret disables the
routines that need it and leaves the rest of the workspace working, so "skip
everything" in onboarding still ends with a working workspace and a first
result.

**Three-way merge per field, then validate.** A two-way upgrade (replace with
target) destroys operator edits; "never touch edited resources" strands
workspaces on old versions. Field-level three-way merge keeps both; validating
the merged document catches the cross-resource breakage a per-field rule cannot
see.

**No composition in v1.** Blueprint dependencies need resolution, cycle refusal,
conflict rules and their own fixtures. Shipping the field without them would be
a promise the contract does not keep, so v1 leaves it out and a minor adds it.

**Name.** HIP-1106's `/v1/blueprint` prices a compose stack, a different thing at
a different granularity. This contract's noun is `WorkspaceBlueprint` and its
address `/v1/workspace`, so the two never share a word on the wire.

## Security Considerations

- **Secret leakage.** A blueprint is published, exported and shared; any secret
  in it is disclosed to everyone who installs it. No schema field holds a value,
  WB006 rejects credential-shaped strings and member names, and plans, statuses
  and exports carry declarations only.
- **Tampering and substitution.** Every listing and weight file is pinned by
  digest and verified before use, and a mismatch fails the apply. A registry
  refusing to republish a (publisher, name, version) keeps "the 1.0.0 I
  reviewed" stable.
- **Privilege escalation through a blueprint.** A blueprint only asks. Consent
  comes from the organization and the user together; only the platform and the
  organization can open a policy field, and the blueprint layer can only narrow
  one. A malicious blueprint can at worst request grants that the consent screen
  shows and the user declines; a host list it writes is intersected with what
  the organization opened, and is empty if the organization opened nothing.
- **Tenant confusion.** The tenant comes from the token, never from the document
  or the body (HIP-0527). External ids embed the organization, so two tenants
  applying one blueprint never resolve each other's resources.
- **False privacy claims.** `local` and `sovereign` are checked twice: by the
  validator against the document (WB005) and at run time by the egress boundary
  against the effective policy. A runtime that cannot enforce a mode MUST NOT
  offer it.
- **Replay.** The apply key binds the workspace, the plan digest (which binds the
  base revision) and the attempt; a replay returns the original operation, and a
  stale plan is refused.
- **Instruction injection.** `instructions` are author text run by an agent,
  bounded by `sendMode`, `approval` and the granted permissions, which no
  instruction can change. Placeholders substitute a declared setting as text and
  are never evaluated, so an onboarding answer cannot become a command.

## References

- HIP-0026 — Identity & Access Management Standard
- HIP-0129 — Eval: a score over model output
- HIP-0136 — One Secret, One Path
- HIP-0143 — Egress: the outbound trust boundary
- HIP-0511 — Model Families
- HIP-0524 — The Personal Agent
- HIP-0527 — Tenancy
- HIP-1062 — Workflow: the durable run
- HIP-1063 — Auto: flows that run themselves
- HIP-1104 — Base: the hosted backend
- HIP-1106 — Blueprint: the priced stack
- HIP-1134 — KMS: secret custody
- HIP-1335 — Listings: one market
- HIP-1400 — Hanzo OS Conformance & Specification Manifest
- RFC 8785 — JSON Canonicalization Scheme
- JSON Schema Draft 2020-12

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
