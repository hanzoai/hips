---
hip: 1526
title: "Clean-Room Hanzo CI Dashboard and On-Demand Factory Actions Telemetry Standard"
author: Hanzo AI
type: Standards Track
category: Platform
status: Draft
implementation-go: partial
created: 2026-12-31
requires: HIP-0026, HIP-0036, HIP-0119, HIP-0137, HIP-1122, HIP-1146, HIP-1232, HIP-1481, HIP-1506, HIP-1512, HIP-1514, HIP-1515, HIP-1517
---

# HIP-1526: Clean-Room Hanzo CI Dashboard and On-Demand Factory Actions Telemetry Standard

## Abstract

This specification defines the **Clean-Room Hanzo CI Dashboard and On-Demand Factory Actions Telemetry Standard** (`ci.hanzo.ai`, `platform.hanzo.ai/ci`, `/v1/git/*`, `/v1/deploy/*`, `/v1/ci/*`, `.hanzo/workflows/*.yml`), providing a 100% MIT/Apache-2.0 **100% static browser SPA** (zero backend/BFF server pods) and direct Cloud telemetry API built strictly around **ephemeral on-demand `hanzo-vm` `ci-worker` runners spawned on push**.

Conforming implementations enforce five normative contracts:

1. **On-Demand Ephemeral Runner Health Semantics (§1):** Hanzo Factory has **zero standing runners** — CI capacity is materialized on demand inside hardware-isolated `hanzo-vm` `ci-worker` microVMs ([HIP-1146](./hip-1146-sandbox-compute-primitive.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) §3) when a push or dispatch arrives and returns to `0 MiB` idle upon exit. Dashboards and APIs MUST judge CI health strictly by push-triggered workflow runs and MUST NEVER display standing-runner online/offline status panels as health signals or offer "restart/re-register runner" remediation actions.
2. **Push-Triggered Workflow DAG & Two-Plane Routing (§2):** Declarative `.hanzo/workflows/*.yml` DAG execution model with canonical `<org>-<os>-<arch>` runner label routing and strict two-plane trust isolation ([HIP-1514](./hip-1514-worker-bee-isolation-two-plane-trust-split.md)).
3. **Real-Time Binary ZAP & WebSocket Log Streaming (§3):** Monotonically sequenced, secret-scrubbed step logs streamed over Pure-PQ binary ZAP (`0x84` `StreamFrame`, [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)) and `/v1/ws` `BinaryMessage` with resumable SSE edge fallback.
4. **SHA-256 Artifact & `cd.hanzo.ai` Rollout Receipts (§4):** Immutable content-addressed build artifacts linked end-to-end from git commit SHA through CI job receipt to `cd.hanzo.ai` canary and production rollout verification ([HIP-1122](./hip-1122-deploy-gitops-plane.md)).
5. **`HIP-1517` Organization Group CI Rollups & Clean-Room Licensing (§5–§6):** Bounded subtree CI activity aggregation across `kind: "group"` umbrellas ([HIP-1517](./hip-1517-organization-groups.md)) with zero private code or secret leakage, authored strictly under MIT/Apache-2.0 ([HIP-0137](./hip-0137-one-license.md)).

## Motivation

Traditional CI dashboards assume persistent fleets of long-lived runner daemons polled for "online/offline" heartbeats. On Hanzo Factory — where every job boots a fresh ephemeral `hanzo-vm` `ci-worker` on push and destroys it immediately upon exit — displaying a standing-runner roster misleads operators into treating zero idle runners as an outage and triggers destructive runner re-registration loops instead of inspecting the actual push-triggered run.

Standardizing a clean-room MIT/Apache-2.0 CI dashboard and `/v1/ci/*` telemetry API aligned with ephemeral on-demand microVMs, `.hanzo/workflows/*.yml`, binary ZAP log streaming, SHA-256 CD receipts, and [HIP-1517](./hip-1517-organization-groups.md) Organization Groups gives engineers accurate, real-time delivery visibility across `hanzoai`, `luxdao`, `zooai`, `parsdao`, and `zenlm`.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

All CI, Git, and deployment telemetry endpoints MUST mount exclusively under `/v1/git/*`, `/v1/deploy/*`, and `/v1/ci/*` on `api.hanzo.ai` ([HIP-0119](./hip-0119-hanzo-service-conventions.md)) with zero `/api/` path segments.

**100% Static Browser SPA Mandate (Zero Backend/BFF Pods):** The CI dashboard (`ci.hanzo.ai` and `platform.hanzo.ai/ci`) MUST be delivered strictly as a **100% static browser SPA** compiled with the native Bun toolchain (`bun build --target browser`, zero Vite) and served directly from Hanzo S3 (`s3://hanzo-sites/hanzo/ci-hanzo-ai`) via edge `staticFiles` middleware ([HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) §3). Implementations MUST NOT deploy dedicated dashboard backend-for-frontend (BFF) server pods, containers, or standing Kubernetes Deployments. The browser SPA MUST talk directly to `https://api.hanzo.ai/v1/git/*` and `https://api.hanzo.ai/v1/deploy/*` (plus `/v1/ci/*` where mounted) using Hanzo IAM session credentials or Bearer tokens, configurable via `window.__HANZO_CI_CONFIG__`, with a zero-network deterministic demo fallback when unauthenticated and client-side defense-in-depth secret scrubbing prior to DOM rendering.

### 1. On-Demand Ephemeral Runner Health Semantics

1. **Zero Standing Runners:** Hanzo Factory CI capacity is provisioned exclusively on demand by spawning ephemeral `hanzo-vm` `ci-worker` microVMs when a git push, pull request, schedule, or `workflow_dispatch` event arrives. Idle compute capacity is `0 MiB` by design.
2. **Run-Driven Health Truth:** The sole authoritative health signal of Hanzo Factory CI is whether a push to a repository carrying `.hanzo/workflows/*.yml` creates a `WorkflowRun`, transitions through `queued → provisioning_vm → running → succeeded | failed | cancelled | timed_out`, and emits verifiable step logs and artifact digests.
3. **Forbidden Standing-Runner UI/API Anti-Patterns:**
   - Conforming CI dashboards MUST NOT render a persistent "Runners Online / Offline" fleet counter as a CI health indicator.
   - Conforming APIs and UIs MUST NOT expose "Restart Runner" or "Re-Register Standing Runner" actions to diagnose red or missing CI runs.
   - Instead, the UI MUST surface **ephemeral VM provisioning latency (`vm_boot_ms`)**, **queue wait duration (`queue_wait_ms`)**, **active in-flight microVM count**, and **trigger/webhook dispatch audit status** for each push.
4. **Canonical Workflow Location:** Only workflows under `.hanzo/workflows/*.yml` (or `.yaml`) are executed by Hanzo Factory Actions. Legacy `.github/workflows/` files MUST be flagged in dashboard diagnostics as inactive/ignored rather than silently queued.

### 2. Push-Triggered Workflow DAG and Label Routing

#### 2.1 Workflow Run and Job Graph Schema

```json
{
  "run_id": "cirun_01J...",
  "org_id": "hanzoai",
  "group_id": "hanzo",
  "repo": "hanzoai/cloud",
  "workflow_path": ".hanzo/workflows/ci.yml",
  "trigger": "push",
  "ref": "refs/heads/main",
  "commit_sha": "0123456789abcdef0123456789abcdef01234567",
  "status": "running",
  "queue_wait_ms": 180,
  "created_at": "2026-12-31T21:00:00Z",
  "jobs": [
    {
      "job_id": "cijob_01J...",
      "name": "test-go",
      "needs": [],
      "runner_label": "hanzo-linux-amd64",
      "trust_plane": "untrusted-build",
      "vm_id": "vm_01J...",
      "vm_boot_ms": 420,
      "status": "running",
      "steps": [
        {"index": 1, "name": "Checkout", "status": "succeeded", "duration_ms": 1400},
        {"index": 2, "name": "Go Test", "status": "running", "duration_ms": 8200}
      ]
    }
  ]
}
```

1. **DAG Integrity:** Job `needs` dependencies MUST form a strict DAG (`422 Unprocessable Entity` on cycles). Downstream jobs MUST NOT boot their `ci-worker` microVM until all upstream `needs` jobs succeed (unless explicitly marked `if: always()` / `failure()`).
2. **Canonical Runner Labels:** Jobs declare target compute using the canonical `<org>-<os>-<arch>` form (e.g., `hanzo-linux-amd64`, `hanzo-linux-arm64`, `lux-linux-amd64`, plus explicit documented aliases).
3. **Two-Plane Isolation:** Build/test jobs (`untrusted-build`) execute strictly without production cluster credentials or signing keys; release/promotion jobs execute in a separate privileged plane with explicit provenance verification ([HIP-1514](./hip-1514-worker-bee-isolation-two-plane-trust-split.md)).

### 3. Binary ZAP and WebSocket Live Log Streaming

1. **Internal Wire (`0x84` `StreamFrame`):** Each `ci-worker` microVM streams step stdout/stderr frames over Pure-PQ binary ZAP (`0x84` `StreamFrame`, [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)) into Hanzo Streams (ZapDB `0x05`, `zap://pubsub.zt`, [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md)) and archives compressed log segments to Hanzo S3 (`zap://s3.zt`) upon job completion.
2. **Browser / CLI Edge Transport:**
   - Primary stream: `/v1/ws` carrying raw ZAP `0x84` `BinaryMessage` frames ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §4) with monotonic `seq: uint64` cursors so reconnecting clients resume cleanly with `after_seq=<n>` without duplicate or missed lines.
   - Edge fallback: `GET /v1/ci/runs/{run_id}/jobs/{job_id}/logs/stream` (`text/event-stream` SSE carrying `id: <seq>` and structured JSON line frames) for lightweight CLI/HTTP clients.
3. **Mandatory Secret Scrubbing:** Every log chunk MUST pass through an in-flight secret redactor before persistence or broadcast, replacing KMS-injected secret values, bearer tokens, private key headers, and short-lived IAM certificates with `[REDACTED]`.

### 4. SHA-256 Artifact Manifests and `cd.hanzo.ai` Rollout Receipts

Every workflow run that builds binaries, OCI images (`oci.hanzo.ai`), or packages (`pkg.hanzo.ai`) MUST emit a signed **`CIArtifactManifest`** linking source revision to deployment receipts:

```json
{
  "manifest_id": "cimf_01J...",
  "run_id": "cirun_01J...",
  "repo": "hanzoai/cloud",
  "commit_sha": "0123456789abcdef0123456789abcdef01234567",
  "artifacts": [
    {
      "name": "oci.hanzo.ai/hanzoai/cloud",
      "kind": "oci_image",
      "sha256": "<64-hex>",
      "byte_size": 48291840
    }
  ],
  "cd_rollout_receipt": {
    "rollout_id": "cd_01J...",
    "environment": "production",
    "canary_verified": true,
    "deployed_sha256": "<64-hex>",
    "verified_at": "2026-12-31T21:12:00Z"
  },
  "sig_alg": "ml-dsa-65",
  "signature_b64": "<base64>"
}
```

1. **Digest Continuity:** `cd.hanzo.ai` ([HIP-1122](./hip-1122-deploy-gitops-plane.md)) MUST verify that `deployed_sha256` matches an artifact digest emitted by a green CI run on the expected branch before promoting from canary to production.
2. **Independent Receipt Inspection:** The CI dashboard MUST render the full traceability chain (`Git Commit → Workflow Run → SHA-256 Artifact → Canary Verification → cd.hanzo.ai Production Receipt`) for every release.

### 5. Canonical `/v1/ci/*` API and `HIP-1517` Organization Group Rollups

| Method & Path | Authorization | Semantics |
| :--- | :--- | :--- |
| `GET /v1/ci/runs` | Authenticated org member | List push/PR/dispatch runs filtered by `org`, `repo`, `branch`, `commit_sha`, `status`. |
| `GET /v1/ci/runs/{run_id}` | Authenticated org member | Return full workflow DAG, job/step states, `queue_wait_ms`, `vm_boot_ms`, and artifact manifest IDs. |
| `POST /v1/ci/runs/{run_id}/cancel` | Repo writer / org admin | Immediately terminate active `ci-worker` microVMs for `{run_id}` and mark run `cancelled`. |
| `POST /v1/ci/runs/{run_id}/rerun` | Repo writer / org admin | Spawn a fresh attempt (`attempt + 1`) preserving prior attempt logs and receipts immutably. |
| `GET /v1/ci/runs/{run_id}/artifacts` | Authenticated org member | List SHA-256 artifacts and linked `cd.hanzo.ai` rollout receipts. |
| `GET /v1/ci/groups/{group}/summary` | `group_owner` or `group_security_admin` ([HIP-1517](./hip-1517-organization-groups.md)) | Aggregate CI pass rates, active ephemeral VM counts, queue latencies, and recent CD rollout receipts across `{group}`'s descendant `kind: "org"` subtree (bounded `max_depth = 8`). |

**Strict Group Isolation Invariant:** `GET /v1/ci/groups/{group}/summary` returns strictly caller-authorized metadata rollups (`org_id`, `repo`, `run_id`, `status`, `duration_ms`, `deployed_sha256`) and MUST NEVER expose private repository source contents, raw build logs, or KMS secrets across sibling or descendant orgs without explicit org-level RBAC ([HIP-1517](./hip-1517-organization-groups.md) §3).

### 6. Clean-Room MIT/Apache-2.0 Licensing & Zero-Pod Static Delivery Boundary

The CI dashboard frontend (`ci.hanzo.ai` / `platform.hanzo.ai/ci`) MUST be authored clean-room under dual `Apache-2.0 OR MIT` ([HIP-0137](./hip-0137-one-license.md)) as a 100% static browser SPA using the native Bun toolchain (`bun build`, `bun test`, zero Vite, zero ad-hoc build scripts, zero BFF server pods, zero copyleft dependencies). Direct Cloud API surfaces (`/v1/git/*`, `/v1/deploy/*`, `/v1/ci/*`) are served by the unified Hanzo Cloud gateway without any per-dashboard K8s pod or sidecar.

## Rationale

Modeling the CI dashboard directly on Hanzo Factory's on-demand ephemeral `hanzo-vm` architecture eliminates false standing-runner alerts, prevents wasted operator cycles, and surfaces the metrics that actually govern delivery velocity: trigger dispatch, microVM boot time, step DAG progress, secret-scrubbed live logs, and end-to-end SHA-256 artifact-to-CD receipts.

## Security Considerations

- **Secret Leakage in Logs:** Mandatory in-flight secret scrubbing before writing to ZapDB `0x05` or S3 prevents accidental exposure of KMS credentials or IAM tokens in dashboard views.
- **Cross-Org Visibility Leaks:** Enforcing [HIP-1517](./hip-1517-organization-groups.md) metadata-only rollups on `GET /v1/ci/groups/{group}/summary` prevents parent group administrators from reading private build logs or source code in isolated descendant orgs without explicit grants.
- **Two-Plane Compromise Containment:** Isolating untrusted PR/branch builds inside scrubbed ephemeral `ci-worker` microVMs with zero cluster credentials prevents malicious pull requests from pivoting into `cd.hanzo.ai` or signing keys.

## References

- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0036](./hip-0036-ci-cd-build-system-standard.md) — CI/CD Build System Standard
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0137](./hip-0137-one-license.md) — One License
- [HIP-1122](./hip-1122-deploy-gitops-plane.md) — Deploy — Unified Composable CD Plane
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1232](./hip-1232-git-repository-hosting.md) — Git — Repository Hosting
- [HIP-1481](./hip-1481-factory-coordination-plane.md) — Factory Coordination Plane
- [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) — Hanzo Factory — Recursive Software Factory
- [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Pure Native Binary PQ ZAP and Binary WebSocket Transport
- [HIP-1514](./hip-1514-worker-bee-isolation-two-plane-trust-split.md) — Worker Bee Isolation and Two-Plane Trust Split
- [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) — Hanzo Cloud Production Architecture
- [HIP-1517](./hip-1517-organization-groups.md) — Organization Groups

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
