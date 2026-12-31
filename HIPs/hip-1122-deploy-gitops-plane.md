---
hip: 1122
title: Deploy — Unified Composable CD Plane (Hanzo, Lux, Zoo & Decentralized Cloud)
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Infrastructure
capability: deploy
status: Final
implementation-go: shipped
created: 2026-08-20
updated: 2026-12-28
requires: HIP-0026, HIP-0106, HIP-0118, HIP-0139, HIP-0142, HIP-1323, HIP-1501
---

# HIP-1122: Deploy — Unified Composable CD Plane (Hanzo, Lux, Zoo & Decentralized Cloud)

## Abstract

`/v1/cd` (mounted at `/v1/deploy` and `/v1/cd` in `hanzoai/cloud/apps/deploy`) is the **one and only** continuous delivery engine across **Hanzo, Lux, Zoo**, and decentralized self-service customers. Following the orthogonal adapter architecture of [HIP-1323](./hip-1323-kafka-the-wire-every-client-speaks.md) (one native core engine, thin stateless protocol/format adapters at the boundary) and the five-kind manifest algebra of [HIP-0142](./hip-0142-one-manifest-five-kinds.md), every deployment format — Docker/OCI images, `compose.yml`, standard Helm v3 charts (`charts/app`, `charts/universe`, or customer charts), Functions (`fn`), and raw Kubernetes manifests — compiles as a pure function into one canonical Kubernetes object set and executes through the **single** SQL-backed release engine on `hanzo-vm` microVMs.

This specification supersedes the earlier CR-watching draft: it retires separate Argo/CR reconcilers and standalone `hanzo-operator` App CRD runtimes, locks authentication exclusively to **Hanzo IAM (`MLDSA65`)**, enforces **Pure-PQ ZAP (`ML-KEM-1024` / `ML-DSA-65`)** with zero P-256 or static S2S tokens, and defines ordered deterministic state transitions across the entire universe.

## Motivation

Running multiple delivery engines (Argo/CR controllers, standalone workload operators, ad-hoc `kubectl` scripts, and separate customer PaaS CRDs) causes three failure modes:

1. **Split-brain state and drift:** Out-of-band `kubectl` edits or competing reconcilers fight each other, reverting fixes silently or stranding rollouts behind conflicting locks.
2. **Duplicate memory and control-plane bloat:** Every extra controller and CRD runtime duplicates watches, caches, and reconciliation loops on every node ([HIP-1507](./hip-1507-rootless-zero-duplication-cloud-infrastructure-standard.md)).
3. **Platform vs. customer divergence:** If internal `hanzo`/`lux`/`zoo` services use one delivery mechanism and external decentralized customers use another, customer deploy paths rot and break silently when operators are retired.

One decomplected engine solves all three: immutable numbered releases in SQL (`deploy_apps`, `deploy_releases`), thin stateless front-door adapters for every major container/K8s/Helm standard, and one IAM-enforced tenancy boundary.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL are to be interpreted as in RFC 2119.

### §1 One Engine, Thin Adapters (Composable Core)

Deployment is decomplected into two strictly orthogonal layers:

```text
Docker / OCI image (charts/app) ──┐
compose.yml                     ──┤
Standard Helm v3 chart + values ──┼──► pure compiler ──► canonical K8s objects ──► ONE engine (/v1/cd SQL release + roll.go)
Function (fn)                   ──┤
Raw Kubernetes YAML             ──┘
```

1. **Canonical Value:** An application is a closed set of standard Kubernetes objects in **one** namespace (`apps/deploy/store.go`). A release is that complete object set stored under a monotonically increasing integer revision (`1, 2, 3, ...`) in platform SQL (`deploy_apps`, `deploy_releases`).
2. **Native Standards Compatibility:** Standard OCI/Docker images (`linux/amd64`, `linux/arm64`), standard Kubernetes v1.35 APIs, and standard Helm v3 charts (`charts/app`, `charts/universe`, or customer-supplied charts) MUST be supported natively via thin pure-function front-door compilers that emit canonical Kubernetes objects before calling `/v1/cd`.
3. **Zero Duplicate Engines:** Separate CR-driven GitOps controllers, standalone ArgoCD controllers, and redundant `hanzo.ai/v1` App/Service CRD operators MUST NOT run alongside `/v1/cd`. Every internal (`hanzo`, `lux`, `zoo`) and external customer deployment executes through the same `/v1/cd` release pipeline.

### §2 Deterministic Release Lifecycle & Atomic Rollout (`roll.go`)

Every state transition MUST pass through the single rollout state machine driven by the `deploy:gitops-reconcile` lease holder (`apps/deploy/engine.go`, `apps/deploy/roll.go`):

1. **Pre-flight Admission (`admit`):**
   - Refuses any raw `Secret` object (secrets flow exclusively via Hanzo KMS, [HIP-0136](./hip-0136-one-secret-one-path.md)).
   - Refuses any object outside the application's single bound namespace or owned by another app/controller.
   - Refuses any container image without an immutable `@sha256:` digest pin.
   - Refuses any workload whose label selector collides with another live workload.
   - Refuses any P-256 / classical TLS configuration or non-Pure-PQ wire config ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)).
2. **Dry-Run Gate:** Every object in the release MUST pass Kubernetes server-side dry-run before any live mutation occurs. A single refusal aborts the release with zero cluster writes.
3. **Pre-Pull & Ordered Apply:**
   - Stateful/registry-backed workloads (such as `s3`) MUST pre-pull target digest images onto target nodes before evicting running replicas so self-hosted OCI registries never deadlock on missing volume peers.
   - Services, ConfigMaps, PDBs, and NetworkPolicies are written first; workloads roll **one at a time**, each verified healthy before advancing.
4. **Live Probes & Automatic Rollback:**
   - The application's configured health probes are evaluated continuously during rollout and for a **30-second** post-roll soak window.
   - Four consecutive probe misses, an unhealthy workload, or a 15-minute release timeout automatically reverts the cluster to the last known-good release and records the failure reason in `deploy_releases`.
5. **Deterministic Revision Transitions (Forward & Back):**
   - `POST /v1/cd/applications/{name}/adopt` captures existing live objects as release `1`.
   - `POST /v1/cd/applications/{name}/releases` creates a new numbered release from pinned images, compiled Helm/Compose/Docker objects, or canonical manifests.
   - `POST /v1/cd/applications/{name}/sync` with `{"revision": "n"}` transitions deterministically to the exact object set recorded in release `n` (recording a new forward revision number in history).
   - Between releases, the leader reconciles the active release every 5 minutes to eliminate out-of-band drift, skipping any workload carrying an explicit `hanzo.ai/hold` annotation.

### §3 Universe Promotion Waves (Hanzo, Lux, Zoo)

Coordinated fleet transitions across the canonical desired-state universe (`hanzoai/universe` + private production overlay, `releases/lockfile.yaml` + `charts/universe` umbrella Helm chart) MUST execute via **Factory CI → canary → `cd.hanzo.ai`** in four protocol-safe waves across the 3-node infrastructure Quasar HA topology (`dgx`, `evo`, `van`) and 5-node consensus validators:

| Wave | Scope | Invariant |
| --- | --- | --- |
| **Wave 0** | CRDs, RBAC, minimal orthogonal admission policies, `AlwaysAllow` PDBs | Never blocks the reconciler; fail-closed on undeclared mutations once enabled; `unhealthyPodEvictionPolicy: AlwaysAllow` prevents deadlocked drains |
| **Wave 1** | Image pre-pull + Data plane (`hanzo-sql`, `hanzo-kv` / `hanzod` ZapDB KV, `hanzo-s3`, `hanzo-datastore`, `hanzo-base`) | Pre-pull all nodes while `3/3` healthy; roll StatefulSets one partition at a time (`partition: 2 → 1 → 0`), honoring `hanzo.ai/hold`; never touch two machines at once or the sole fresh copy of a database |
| **Wave 2** | Stateless active-active services & protocol clients (`cloud` 3/3, `dmz`, `dds`, `lux-bridge`, `explorer`) | Enforce `maxUnavailable: 0`, `preStop` connection drain, and `AlwaysAllow` PDBs on stateless active-active Deployments; upgrade protocol clients/dialers (Pure-PQ `ML-KEM-1024`) BEFORE tightening strict server listeners; single-leader Deployments MUST NOT use `maxUnavailable: 0` when standbys return `503` on `/readyz` |
| **Wave 3** | Edge plane (`ds/edge`, `OnDelete` under `edge-pdb`) | Evict 1 non-leader follower via `policy/v1` Eviction, verify public health + IAM + Hanzo Factory + `0` Pure-PQ TLS errors, then roll remaining follower and ZT leader last |

### §4 Single-Path Hanzo IAM Auth & Multi-Tenant Isolation

Authentication and authorization MUST use **Hanzo IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md)) ONLY** — zero secondary auth systems, zero static shared-secret S2S bearer tokens, and zero P-256 / RSA / ES256 signing keys (`id_token_signing_alg_values_supported: ["MLDSA65"]` only):

1. **Identity Boundary (`SanitizeIdentity`):** All client-supplied authority headers (`X-Org-Id`, `X-User-IsAdmin`, etc.) MUST be stripped before token verification. Identity and org scope are derived strictly from verified `MLDSA65` IAM JWTs or IAM OAuth PKCE cookies.
2. **Platform Orgs (`hanzo`, `lux`, `zoo`) vs. Self-Service Tenants ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)):**
   - Reserved platform organizations (`hanzo`, `lux`, `zoo`, `pars`, `admin`, `built-in`) MUST admit only explicitly authorized Hanzo/Lux/Zoo employees; self-service signup MUST charter external users into their own derived personal/org tenant (`orgChoiceMode: "create"`).
   - SuperAdmin (`Home() == "admin"`) manages cluster-wide platform releases (`hanzo`, `lux-mainnet`, `zoo-mainnet`, `hanzo-mpc`, `kube-system`).
   - Tenant org admins deploy Docker images, Helm charts, Compose stacks, and K8s manifests through the **same `/v1/cd` release engine**, strictly pinned to their dedicated `tenant-<org>` namespace.
3. **Mandatory Tenant Namespace Controls:** Every `tenant-<org>` namespace MUST synchronously enforce:
   - `NetworkPolicy` (default-deny cross-tenant ingress; Pure-PQ ZT egress only),
   - `ResourceQuota` (bounded CPU, memory, pod, and PVC ceilings),
   - `LimitRange` (bounded per-container defaults and max ceilings),
   - `hanzo-vm` microVM runtime isolation (`RuntimeClass: vm`) for all untrusted/customer code.
4. **Uniform Control Surface (CLI & MCP):** Autonomous agents and developers MUST invoke `/v1/cd` identically via `hanzo` CLI (`hanzo deploy` / `hanzo cd`) and native `hanzo-mcp` tools using IAM `MLDSA65` tokens — never requiring raw `kubeconfig` access for normal deployments.

### §5 Runtime & Memory Hygiene ([HIP-1507](./hip-1507-rootless-zero-duplication-cloud-infrastructure-standard.md))

1. **Minimal Orthogonal Admission Policies:** Overlapping cluster `ValidatingAdmissionPolicy` rules (e.g. duplicate microVM, image, and CD guards) MUST be consolidated into one orthogonal policy per invariant so there is a single source of enforcement and zero policy contradiction.
2. **Zero Memory Waste:** Retiring redundant CR reconcilers and standalone operators, enforcing explicit `GOMEMLIMIT`/`GOGC=25` and database ceilings, and enabling `virtio-balloon` free-page reclaim (`MADV_DONTNEED`) + `virtiofs` direct I/O on `hanzo-vm` guests eliminates multi-gigabyte idle RAM hoarding across `dgx`, `evo`, and `van`.

## Security Considerations

- **No Secret Leakage:** `Secret` objects are rejected by `admit` and excluded from `/v1/cd` reads; all runtime credentials flow through Hanzo KMS.
- **No Cross-Tenant Escalation:** Tenant `/v1/cd` calls derive target namespace `tenant-<org>` solely from the verified IAM `MLDSA65` token, never from request parameters or headers.
- **Zero Classical Crypto:** All internal mTLS, ZT links (`:1280`, `:3022`, `:6262`, `:10080`), ZAP buses, and OIDC ID tokens require Pure-PQ `ML-KEM-1024` + `ML-DSA-65`.

## References

- HIP-0026 — Identity and Access Management
- HIP-0106 — Hanzo Plugin Contract
- HIP-0118 — SuperAdmin and Tenant Isolation Model
- HIP-0136 — One Secret, One Path
- HIP-0139 — Capability
- HIP-0142 — One Manifest, Five Kinds
- HIP-1323 — Kafka: The Wire Every Client Speaks (Core Engine + Thin Adapter Pattern)
- HIP-1501 — Unified Binary ZAP Transport and Event Bus
- HIP-1507 — Rootless, Zero-Duplication Cloud Infrastructure Standard

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
