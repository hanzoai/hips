---
hip: "0119"
title: Hanzo Service Conventions
author: Hanzo AI Team
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
created: 2026-06-25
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
they live on different listeners; health is not an API call, so it is not
versioned; readiness and liveness are different questions, so they have different
paths. Nothing here is novel. It is the absence of choice that is the feature.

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
| **app**  | `8080`         | `CLOUD_LISTEN` | the product API, under `/v1/*` only | per HIP-0111 |
| **ops**  | `9090`         | `CLOUD_HEALTH_LISTEN` | `/healthz`, `/readyz`, `/metrics`   | none (cluster-internal) |

The split is the contract, not an optimization. Operational traffic (probes,
scrapes, drains) MUST NOT traverse the app listener, and the app listener MUST NOT
serve operational endpoints. This is what makes a readiness flap independent of API
load, lets `NetworkPolicy` expose `:9090` only to the cluster, and means a probe
never carries a JWT. A service MAY bind additional protocol listeners (e.g. a ZAP
transport per HIP-0114, gRPC); those are declared the same way, on their own ports,
and are out of scope here.

### §2 API surface — `/v1/<svc>` and only `/v1/<svc>`

Every first-party product endpoint MUST live under `/v1/<svc>`:

```
/v1/<svc>
/v1/<svc>/<resource>
/v1/<svc>/<resource>/<id>
```

Every registered service owns its namespace across local, desktop, self-hosted,
and hosted deployments. Flat top-level `/v1/*` product routes, private proxy
prefixes (`/__local/*`, `/__cloud/*`), `/api/*`, and alternative API versions
(`/v2/*`) are forbidden on first-party surfaces.

| Legacy / forbidden | Canonical `/v1/<svc>` target |
|---|---|
| `/__local/health` | `/v1/platform/health` |
| `/__local/hanzod/*` | `/v1/node/*` |
| `/__local/engine/*` | `/v1/ai/*` |
| `/__cloud/*` | `/v1/<svc>/*` |
| `/api/quote` | `/v1/bridge/quote` |
| `/v1/models` | `/v1/ai/models` |
| `/v1/chat/completions` | `/v1/ai/chat/completions` |
| `/v1/embeddings` | `/v1/ai/embeddings` |
| `/v1/decisions` | `/v1/ai/decisions` |
| `/v1/identity/*` | `/v1/iam/*` |
| `/v1/secrets/*` | `/v1/kms/*` |

External protocol compatibility (such as OpenAI-wire `/v1/chat/completions` for
third-party clients) MUST be provided only through explicit protocol adapters,
never as competing canonical first-party routes.

The API evolves **forward only**: changes are additive, and `/v2` MUST NOT be
introduced — breaking changes are made by adding fields/resources under
`/v1/<svc>`, never by versioning the namespace.

Unknown `/v1/*` routes MUST return structured JSON API errors (`404`,
`application/json`), never SPA HTML with HTTP `200`.

### §3 Health, readiness, and capabilities — ops vs app listener

Infrastructure probes and application diagnostics are distinct concerns and live
on their respective listeners:

| Endpoint | Listener | Auth | Purpose |
|----------|----------|------|---------|
| `GET /healthz` | **ops** (`:9090`) | none (cluster-internal) | Process liveness — MUST return `200` while running and not wedged; MUST NOT check downstream deps |
| `GET /readyz` | **ops** (`:9090`) | none (cluster-internal) | Infrastructure readiness — MUST return `200` only when able to serve traffic, `503` otherwise |
| `GET /metrics` | **ops** (`:9090`) | none (cluster-internal) | Prometheus operational metrics |
| `GET /v1/platform/health` | **app** (`:8080`) | per HIP-0111 / local policy | Application-visible runtime health (MUST NOT expose internal ports, URLs, or credentials) |
| `GET /v1/platform/capabilities` | **app** (`:8080`) | per HIP-0111 / local policy | Discoverable product capabilities & active placement policy (no internal topology) |
| `GET /v1/{service}/health` | **app** (`:8080`) | authorized | Authorized per-subsystem diagnostics inside a composed binary (HIP-0106) |

Operational probes (`GET /healthz`, `GET /readyz`) MUST be on the **ops**
listener (`:9090`), unauthenticated, and respond in under one second. Kubernetes
liveness and readiness probes MUST target the ops listener and MUST NOT target
`/v1/platform/health` or any product route.

### §3a Deployment-invariant routing & placement policy

Clients submit requests to one canonical `/v1/<svc>/*` surface regardless of
whether execution is local, self-hosted, or hosted cloud. The native runtime
(`hanzod` or `cloud`) resolves the execution target under the active placement
policy (`private`, `sovereign`, `hybrid`, or `cloud`, per HIP-0510):

- Authentication (such as the presence of a `Bearer` token) MUST NOT implicitly
  authorize or select remote/cloud execution.
- Local execution failure under `private` or `sovereign` placement MUST fail
  closed with a structured JSON error (`503`), never silently fall back to a
  remote cloud endpoint.
- Streaming operations (including `POST /v1/ai/chat/completions`) MUST honor the
  same streaming contract across local and remote execution.
- Runtime routers MUST dispatch only registered operations; arbitrary upstream
  path proxying is forbidden.
- CI MUST reject nonconforming first-party API routes outside `/v1/<svc>`.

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

### §7 Deployment — the operator, through the CRD, and nothing else

A first-party service MUST be deployed by the **hanzo-operator** reconciling a
`Service` or `LLM` custom resource (HIP-0400). The CR is the single source of truth
for image, ports, probes, env, and ingress; its committed form lives in
`universe/infra/k8s/operator/crs/<svc>-v1.yaml`. Rolling a new version is one edit
to `spec.image.tag` (the operator regenerates and rolls the Deployment). The CR's
probe defaults MUST target the ops listener per §3; a service that follows this HIP
does not specify probes per-deployment.

Out-of-band deploy paths — hand-run `kubectl`, bespoke GitHub Actions that
`doctl`+`kubectl apply`, or the Dokploy PaaS (which is for *user* applications) —
MUST NOT be the deploy mechanism for first-party platform services. There is one
path; drift between a committed manifest and the live cluster is a defect, not a
state.

### §8 Image & naming

- Images are `ghcr.io/<org>/<svc>:vX.Y.Z` — **v-prefixed semver**. Floating tags
  (`:latest`, `:main`, branch names) MUST NOT be deployed (per HIP-0036).
- IAM client IDs are `<org>-<app>` (HIP-0111).
- One service, one repo, one image, one CR. A binary that composes subsystems
  (HIP-0106) is still one service with one app listener and one ops listener.

### §9 Forbidden — the anti-patterns this HIP exists to kill

- An `/api/` path prefix on any endpoint, or `/v2` versioned namespaces.
- Flat top-level `/v1/*` first-party routes (`/v1/health`, `/v1/models`,
  `/v1/chat/completions`, `/v1/embeddings`, `/v1/decisions`) or alias namespaces
  (`/v1/identity/*`, `/v1/secrets/*`) — every service MUST use `/v1/<svc>`.
- Backend-specific client proxy namespaces (`/__local/*`, `/__cloud/*`) or
  client-side multi-backend URL fallback.
- Infrastructure liveness/readiness (`/healthz`, `/readyz`) or `/metrics` on the
  **app** listener, or Kubernetes probes pointed at `/v1/platform/health` or any
  product route.
- Internal service URLs, ports, or topology leaked in `/v1/platform/health` or
  `/v1/platform/capabilities` responses.
- Implicit remote/cloud selection based on `Bearer` token presence, or silent
  remote fallback when `private`/`sovereign` local execution fails.
- Arbitrary upstream path proxying or returning HTML `200` for unknown `/v1/*` routes.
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
`:8080`) for `/v1/*` and the ops listener (`CLOUD_HEALTH_LISTEN`, `:9090`) for
`/healthz`, `/readyz`, `/metrics`; the `cloud-api` `Service` CR probes the ops
listener. iam and gateway follow the same split.

## Conformance checklist (build a service against this in one pass)

1. App listener on `:8080` (`CLOUD_LISTEN`); every product route under `/v1/`. No `/api/`.
2. Ops listener on `:9090` (`CLOUD_HEALTH_LISTEN`, default
   `127.0.0.1:9090`): `/healthz` (liveness, no deps), `/readyz`
   (readiness, deps), `/metrics` (Prometheus). Unauthenticated.
3. Probes (in the CR) target `:9090/healthz` and `:9090/readyz`.
4. Starts with zero required flags; secrets from KMS (HIP-0027); auth via
   `@hanzo/iam` (HIP-0111).
5. Image `ghcr.io/<org>/<svc>:vX.Y.Z`; deployed by one `Service`/`LLM` CR
   (HIP-0400) reconciled by the operator.
6. Nothing from §9.

## References

- HIP-0027 Secrets Management · HIP-0519 One Identity Boundary
- HIP-0068 Ingress · HIP-0106 Unified Cloud Binary · HIP-0111 IAM Authentication
- HIP-0132 One Telemetry Plane · HIP-0400 Service CRD
