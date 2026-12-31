---
hip: "0119"
title: Hanzo Service Conventions
author: Hanzo AI Team
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
created: 2026-06-25
updated: 2026-12-30
requires: HIP-0027, HIP-0068, HIP-0111, HIP-0400
---


# HIP-0119: Hanzo Service Conventions

## Abstract

This is the one and only shape of a Hanzo backend service. Every first-party
service — across Hanzo, **and across Lux (LPs) and Zoo (ZIPs), which run on the
same substrate** — exposes the same listeners on the same ports, serves its API
under the same prefix, answers health on the same paths, ships metrics the same
way, is configured by the same environment variables, and is deployed by the same
operator through the same CRD. Read this one document and you can build, deploy,
probe, observe, and call any service in the estate without guessing.

It exists because the shape had drifted. The same service's liveness path was
written three different ways in three places — `/api/health` in the committed
manifest, `/v1/health` in the live cluster, `/health` in the binary — and a deploy
that should have been a version bump became an outage. That is the cost of an
unstated contract. This HIP states it.

The governing principle is **decomplection** (Hickey) expressed with **one obvious
way** (Pike): product traffic and operational traffic are different concerns, so
they live on different listeners; operational health is not an API call, so it is not
versioned; readiness and liveness are different questions, so they have different
paths. Product diagnostics are distinct, namespaced API operations. Nothing here is novel. It is the absence of choice that is the feature.

HIP-0400 defines the `Service`/`LLM` CRD (the deployment *mechanism*). HIP-0112
defines the request path through the estate (the *topology*). This HIP defines the
*service itself* — the contract a process MUST satisfy to be a citizen of the
platform. Where they touch, this HIP is authoritative on the service's own surface.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are to be interpreted as
in RFC 2119.

### §1 Two listeners, orthogonal

A service MUST bind exactly two HTTP listeners, and they MUST NOT share a port:

| Listener | Port (default) | Env override | Serves | Auth |
|----------|----------------|--------------|--------|------|
| **app**  | `8080`         | `CLOUD_LISTEN` | the product API, under `/v1/<svc>` only | per HIP-0111 |
| **ops**  | `9090`         | `CLOUD_HEALTH_LISTEN` | `/healthz`, `/readyz`, `/metrics`   | none (cluster-internal) |

The split is the contract, not an optimization. Operational traffic (probes,
scrapes, drains) MUST NOT traverse the app listener, and the app listener MUST NOT
serve operational endpoints. This is what makes a readiness flap independent of API
load, lets `NetworkPolicy` expose `:9090` only to the cluster, and means a probe
never carries a JWT. A service MAY bind additional protocol listeners (e.g. a ZAP
transport per HIP-0114, gRPC); those are declared the same way, on their own ports,
and are out of scope here.

### §2 API surface — `/v1/<svc>` and only `/v1/<svc>`

`/v1/<svc>` is the **only canonical first-party service namespace**:

```
/v1/<svc>
/v1/<svc>/<resource>
/v1/<svc>/<resource>/<id>
```

Every first-party product operation MUST be registered under its owning service's
canonical namespace: `/v1/<svc>` or `/v1/<svc>/<resource-or-operation>` on the
unified **`api.hanzo.ai/v1`** endpoint. `<svc>` MUST satisfy a **1:1 `/v1/<svc>` ↔ repository bijection**: every OSS capability maps 1:1 to a top-level `hanzoai/<repo>`, and every enterprise-only self-service cloud capability maps 1:1 to a private `hanzo-inc` repository ([HIP-0130](./hip-0130-open-core-split.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)). `<svc>` MUST be an existing, authoritative registered service identifier from the native
service registry, not an execution location, a proxy target or an arbitrary path
segment. REST routes MUST be generated directly from the native service registry
(per HIP-0128); arbitrary proxying and duplicated hand-maintained route
definitions MUST be removed. The resource grammar and structural authorization
rules of HIP-0128 apply within that namespace. For example, IAM owns `/v1/iam/*`,
AI owns `/v1/ai/*`, KMS owns `/v1/kms/*`, and Eval owns `/v1/eval/*`. Chain RPCs MUST be mounted strictly at `/v1/chain/<alias>/rpc` (never `/ext/` or `/ext/bc/`). A service
root MAY be served only if it is an explicitly registered operation of that
service.

The same canonical operation, schema and authorization semantics MUST hold across
local, desktop, browser, self-hosted, air-gapped and hosted execution. The native
runtime resolves placement and upstream discovery; applications MUST NOT construct
backend-specific proxy paths or infer permission to send data remotely from the
presence of a bearer token. Local-only and air-gapped execution MUST fail closed on
disallowed egress. Remote fallback requires explicit applicable placement permission.

Flat product paths such as `/v1/health`, `/v1/capabilities`, `/v1/models`,
`/v1/chat/completions`, `/v1/embeddings`, and `/v1/decisions`, alias namespaces
such as `/v1/identity/*` and `/v1/secrets/*`, `/__local/*`, `/__cloud/*`, `/1/*`,
`/api/*`, and other API version prefixes MUST NOT be canonical first-party routes.
The API evolves **forward only**: add fields or operations under the owning
`/v1/<svc>` namespace rather than introducing `/v2`. A documented external
protocol adapter MAY retain a protocol-mandated path (e.g. OpenAI-compatible
inference on `/v1/models`, `/v1/chat/completions`, `/v1/embeddings`, OAuth
discovery or a well-known endpoint), provided it maps to the same canonical
operation and enforces equivalent authorization and placement controls. Such
adapters are explicitly classified and MUST NOT be used as a competing canonical
first-party contract. UI and static asset paths are outside this API grammar and
are governed by [HIP-0115](./hip-0115-hanzo-frontend-delivery.md) (`hanzoai/spa`
native compilation, static serving, and dev proxying of `/v1/*` to `:8080` or
`hanzod`); SPA HTML fallbacks MUST NEVER intercept `/v1/<svc>` API errors.

#### §2.1 Canonical namespace migration table

Legacy, proxy, alias, and flat first-party routes MUST be removed or migrated to
their canonical `/v1/<svc>` target:

| Remove / migrate       | Canonical target          |
| ---------------------- | ------------------------- |
| `/__local/health`      | `/v1/platform/health`     |
| `/__local/hanzod/*`    | `/v1/node/*`              |
| `/__local/engine/*`    | `/v1/ai/*` for inference  |
| `/__cloud/*`           | `/v1/<svc>/*`             |
| `/api/quote`           | `/v1/bridge/quote`        |
| `/v1/models`           | `/v1/ai/models`           |
| `/v1/chat/completions` | `/v1/ai/chat/completions` |
| `/v1/embeddings`       | `/v1/ai/embeddings`       |
| `/v1/decisions`        | `/v1/ai/decisions`        |
| `/v1/identity/*`       | `/v1/iam/*`               |
| `/v1/secrets/*`        | `/v1/kms/*`               |

Migration follows HIP-0128: retire obsolete first-party addresses with a structured
410 and verified successor where appropriate; unknown API operations return a
structured API error, never a successful HTML fallback. Do not remove a documented
external protocol adapter as part of an internal route rename. The route registry
and generated API specification MUST reject an unknown or mismatched service owner;
CI MUST reject nonconforming first-party API routes by inspecting registered
routes, capability registries (`capabilities.json`), and generated specifications
(rather than blindly grepping prose or migration tests); release conformance MUST
verify registered operations, authorization, and callers.

### §3 Health and readiness — on the ops listener, unversioned

Operational health is infrastructure, not API, so it is not versioned and is not
on the app listener. Product diagnostic operations are separate.

- **`GET /healthz`** (liveness) — MUST return `200` while the process is running
  and not wedged. It MUST NOT check downstream dependencies. A failing `/healthz`
  means "restart me."
- **`GET /readyz`** (readiness) — MUST return `200` only when the service can serve
  product traffic (migrations applied, required deps reachable, caches warm). It
  MUST return `503` otherwise. A failing `/readyz` means "take me out of rotation,"
  not "restart me."

Both MUST be on the **ops** listener (`:9090`), unauthenticated, and respond in
under one second. Application-visible diagnostics MAY be registered at
`/v1/<svc>/health` and `/v1/<svc>/capabilities`, with access governed by the operation's
policy and without leaking private infrastructure topology. Aggregate platform
health and capabilities belong to the registered `platform` namespace, not flat
`/v1/health` or `/v1/capabilities`. These diagnostics do not substitute for process
liveness or readiness; Kubernetes probes target the ops listener.

### §4 Observability — `/metrics` on the ops listener

A service MUST expose Prometheus metrics at **`GET /metrics`** on the ops listener.
It MUST NOT expose `/metrics` on the app listener.

### §5 Configuration — environment, deterministic names

Configuration is by environment variable. Names are stable and shared:
`CLOUD_LISTEN`, `CLOUD_HEALTH_LISTEN`, `LOG_LEVEL`, `BRAND`, `DOMAIN`. Identity, datastore, and secret
material follow the referenced HIPs (`IAM_*` per HIP-0111, `KMS_*` per HIP-0027). A
service MUST start with zero required flags — every input has a documented env var
and a working default for local single-node dev. Secrets MUST come from KMS
(HIP-0027) and MUST NOT be baked into the image or committed in plaintext.

### §6 Identity & secrets

Authentication and token validation MUST be done exactly as HIP-0111 specifies
(`@hanzo/iam`, `/v1/iam/oauth/*`, `<org>-<app>` client IDs). Secrets MUST be sourced
from KMS per HIP-0027. Neither is redefined here.

### §7 Deployment — Factory CI → canary → `cd.hanzo.ai`, and nothing else

Every first-party service MUST deploy strictly through **Hanzo Factory CI → canary → `cd.hanzo.ai`** ([HIP-1122](./hip-1122-deploy-gitops-plane.md)), declaring desired state in `hanzoai/universe` (`releases/lockfile.yaml` + `charts/app`). Active-active stateless Deployments MUST enforce zero-downtime rollout invariants: `unhealthyPodEvictionPolicy: AlwaysAllow` PodDisruptionBudgets, `maxUnavailable: 0`, and a `preStop` graceful drain hook. The probe defaults MUST target the ops listener per §3.

Out-of-band deploy paths — hand-run `kubectl`, bespoke scripts, or ad-hoc host binary swaps — MUST NOT be used for first-party platform services. There is one path; drift between desired state and the live cluster is a defect, not a state.

### §8 Image & naming

- Images are `ghcr.io/<org>/<svc>:vX.Y.Z` — **v-prefixed semver**. Floating tags
  (`:latest`, `:main`, branch names) MUST NOT be deployed (per HIP-0036).
- IAM client IDs are `<org>-<app>` (HIP-0111).
- One service, one repo, one image, one CR. A binary that composes subsystems
  (HIP-0106) is still one service with one app listener and one ops listener.

### §9 Forbidden — the anti-patterns this HIP exists to kill

- A first-party API path outside its registered `/v1/<svc>` namespace (including
  flat `/v1/health`, `/v1/capabilities`, `/v1/decisions`, alias namespaces
  `/v1/identity/*` and `/v1/secrets/*`, `/api/*`, `/1/*`, `/__local/*`,
  `/__cloud/*`).
- Arbitrary proxying or duplicated hand-maintained route definitions diverging
  from the native service registry.
- A versioned operational probe (e.g. `/v2/healthz`).
- Operational liveness, readiness, or metrics on the **app** listener.
- Client-side topology routing or implicit remote fallback based on credentials.
- An unknown API route returning successful HTML instead of an API error.
- Kubernetes probes pointed at the app listener or at a product/API path.
- A single listener serving both product and operational traffic.
- Per-service bespoke ports for the same role (everyone's app is `:8080`, ops is
  `:9090`).
- Floating image tags in a CR; hand-deployed drift; a second deploy mechanism.

### §10 One contract across Hanzo, Lux, and Zoo

Lux and Zoo run on this same substrate (shared IAM, KMS, operator, gateway,
ingress) under white-label branding. **LPs and ZIPs adopt this HIP by reference and
MUST NOT restate or fork the service contract.** What differs between ecosystems is
*values* — brand, domain, theme, the org segment of `<org>-<app>` and
`ghcr.io/<org>/…` — never *shape*. An LP or ZIP that needs a backend service points
at HIP-0119; the contract is identical up, down, left, right, in, and out. That
identity is the whole point: it is what makes the platform one way.

## Reference implementation

`hanzo/cloud` (HIP-0106) is the reference: it binds the app listener (`CLOUD_LISTEN`,
`:8080`) for registered `/v1/<svc>` operations and the ops listener (`CLOUD_HEALTH_LISTEN`, `:9090`) for
`/healthz`, `/readyz`, `/metrics`; the `cloud-api` `Service` CR probes the ops
listener. iam and gateway follow the same split.

## Conformance checklist (build a service against this in one pass)

1. App listener on `:8080` (`CLOUD_LISTEN`); every canonical product operation under
   its registered `/v1/<svc>` namespace. Explicitly inventory external protocol adapters.
   Prove the registry and spec gate reject an unregistered or wrong owner.
2. Ops listener on `:9090` (`CLOUD_HEALTH_LISTEN`, default
   `127.0.0.1:9090`): `/healthz` (liveness, no deps), `/readyz`
   (readiness, deps), `/metrics` (Prometheus). Unauthenticated.
3. Probes (in the CR) target `:9090/healthz` and `:9090/readyz`.
4. Starts with zero required flags; secrets from KMS (HIP-0027); auth via
   `@hanzo/iam` (HIP-0111).
5. Image `ghcr.io/<org>/<svc>:vX.Y.Z`; deployed by one `Service`/`LLM` CR
   (HIP-0400) reconciled by the operator.
6. Nothing from §9. Verify clients use canonical operations across deployment profiles,
   no unapproved egress, and route/authorization conformance after migration.

The namespace amendment specifies a target contract; existing flat routes are
migration work and MUST NOT be counted as conforming merely because this text lands.

## References

- HIP-0027 Secrets Management · HIP-0519 One Identity Boundary
- HIP-0068 Ingress · HIP-0106 Unified Cloud Binary · HIP-0111 IAM Authentication · [HIP-0115](./hip-0115-hanzo-frontend-delivery.md) Frontend Delivery (the frontend peer)
- HIP-0128 Resource Surface Standard · HIP-0132 One Telemetry Plane · HIP-0400 Service CRD
- Paper I — [Vertical Composition for Agentic Cloud Systems](https://papers.hanzo.ai/pdfs/vertical-composition.pdf) (2026-12-20, Hanzo Research Paper)
