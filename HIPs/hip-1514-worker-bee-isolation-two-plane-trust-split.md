---
hip: 1514
title: Worker-Bee Isolation and Two-Plane Trust Split (Plane-0 corp-private vs Plane-1 community-oss)
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-12-30
updated: 2026-12-30
requires: HIP-0026, HIP-0119, HIP-0139, HIP-1146, HIP-1482, HIP-1504
---

# HIP-1514: Worker-Bee Isolation and Two-Plane Trust Split (Plane-0 corp-private vs Plane-1 community-oss)

## Abstract

This specification defines a strict, fail-closed **Two-Plane Trust Split** separating corporate and production compute (**Plane 0: `corp-private`**) from untrusted community `hanzod` + `hanzo-vm` worker bees (**Plane 1: `community-oss`**). Community operators can safely execute public open-source CI (`oss-ci`), reproducible open research (`open-research`), and free-tier sandbox (`free-sandbox`) workloads over outbound-only HTTPS/PQ-ZAP with zero access to corporate production clouds, private org IAM, KMS secrets, private repositories, kubeconfigs, or the internal `.zt` fabric. Execution outputs are attested with FIPS 204 `ML-DSA-65` receipts (`ComputeReceiptEnvelope`) and gated by **2-of-2 deterministic digest quorum** (or verified `confidential-cc` / `confidential-tee-io` hardware TEE attestation) before promotion or Proof-of-AI (PoAI) credit.

## Motivation

Open-source ecosystems benefit substantially from community-contributed compute capacity for public CI checks, open-science evaluations, and free developer sandboxes. Allowing external, untrusted nodes anywhere near corporate infrastructure, private repositories, or secret-bearing build pipelines introduces unacceptable lateral movement, credential exfiltration, and supply-chain poisoning risks.

A single unified worker pool with best-effort label matching fails open when Plane 0 saturates or when a job is misconfigured. Enforcing an explicit, fail-closed two-plane trust boundary with mandatory microVM sandboxing, short-lived secret-stripped leases, and post-quantum signed quorum verification allows community worker bees to accelerate public OSS workloads with zero blast radius to Plane 0.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Canonical Trust Planes

Every compute worker and CI runner MUST belong to one of two canonical trust planes:

| Trust Plane | Identifier | Network & Credentials | Required Isolation | Eligible Workloads |
|---|---|---|---|---|
| **Plane 0** | `corp-private` | IAM-attested corporate fleet on internal fabric | Prod fleet / ephemeral `hanzo-vm` (`sandbox`, `ci-worker`, `git-worker`, `ssh-worker`) / TEE | Corporate, private-repo, secret-bearing, production, and fallback public workloads |
| **Plane 1** | `community-oss` | Outbound-only HTTPS or PQ-ZAP; zero internal fabric; zero prod IAM, KMS, or kubeconfig | Mandatory ephemeral `hanzo-vm` microVM (`ci-worker` / `sandbox` profiles; `host_mounts=false`, `wipe_on_exit=true`, `zt_access=false`, idle exit) | Explicitly public, secret-free jobs in `{oss-ci, open-research, free-sandbox}` outside private/corp scopes |

Workers with an empty or unrecognized `trust_plane` MUST fail closed and MUST NOT be admitted by the scheduler.

### 2. Fail-Closed Job Classification and Routing

`ClassifyJobPlane(job)` MUST fail closed to `corp-private`. A job is eligible for `community-oss` if and only if ALL of the following hold:

1. `visibility == "public"` and (when set) `repo_visibility == "public"`.
2. `has_secrets == false` and `confidentiality` is empty or `"public"`.
3. `workload_class` is in the closed allowlist `{"oss-ci", "open-research", "free-sandbox"}`.
4. The job's owning org and repository are outside private/corp namespaces (corporate orgs such as `hanzo-inc`, `lux-private`, `zoo-private`, and private estate namespaces under `hanzo`, `lux`, and `zoo`).
5. `requested_plane` does not pin the job to `corp-private`.

`CheckDispatchToWorker(job, worker)` MUST enforce:

- A `corp-private` job MUST NEVER spill to a `community-oss` worker even when Plane 0 capacity is zero (saturated).
- A `community-oss` worker MUST advertise `sandbox: "hanzo-vm"` (ephemeral microVM, `host_mounts: false`, `zt_access: false`, outbound-only transport `"https"` or `"pq-zap"`). Any worker lacking `hanzo-vm` isolation MUST be rejected fail-closed (`403 Forbidden`).
- Community workers attempting to claim private GPU fleet queues (`/v1/gpus/queue/:id/claim`) MUST be rejected fail-closed (`403 Forbidden`).

### 3. Outbound-Only Scoped Community Leases (`<= 15m`)

When an eligible Plane-1 worker claims a job via `POST /v1/compute/worker-bees/claim`, the control plane MUST mint a `ScopedCommunityLease` satisfying:

- **Bounded TTL:** `lease_ttl_seconds <= 900` (15 minutes maximum; default 600s). Requests exceeding 900s MUST be rejected (`400 Bad Request`).
- **Read-Only Public Repository Descriptor:** `repo.read_only == true` with public `https://` `clone_url` stripped of any embedded userinfo credentials.
- **Short-Lived Pre-Signed Upload Targets:** `upload.artifacts_url` and `upload.logs_url` MUST be public `https://` URLs with `upload.expires_at <= lease.expires_at`.
- **Internal Endpoint Rejection:** Any URL targeting internal mesh/cluster suffixes (`.zt`, `.internal`, `.local`, `.svc`, `.svc.cluster.local`), `localhost`, loopback, RFC 1918 private ranges, link-local ranges, or CGNAT (`100.64.0.0/10`) MUST be rejected fail-closed.
- **Zero Secrets:** Environment maps MUST strip all secret, token, key, password, KMS, IAM, kubeconfig, database, and internal-fabric entries before serialization.
- **Sandbox Policy Binding:** The lease MUST embed `sandbox_policy` pinning `runtime: "hanzo-vm"`, `ephemeral: true`, `host_mounts: false`, `wipe_on_exit: true`, `network_mode: "outbound-https-only"`, and `zt_access: false`.

### 4. Post-Quantum Receipt Verification and 2-of-2 Deterministic Digest Quorum

Every completed Plane-1 execution is fenced by Quasar ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)) and signed as a `hanzo.receipt/v1` `ComputeReceiptEnvelope` using FIPS 204 `ML-DSA-65` over canonical SHA3-256 `input_commitment`, `output_commitment`, and `workload_commitment`.

`RequireQuorum(workload_class, promotion_kind)` and `VerifyQuorum(submissions)` enforce:

1. **Non-Release PR Checks (`oss-ci` / `free-sandbox` with `promotion_kind: "pr-check"`):** Single verified `ML-DSA-65` receipt is promotable (`mode: "single-run"`).
2. **Release & Open-Research Promotion (`promotion_kind: "release"` or `"open-research"`, or `workload_class: "open-research"`):** Promotion and PoAI credit MUST NOT be granted until EITHER:
   - **2-of-2 Independent Worker Quorum (`mode: "quorum-2-of-2"`):** At least 2 distinct independent worker IDs submit valid `ML-DSA-65` receipts for the same `job_id` with identical 64-hex SHA3-256 `output_commitment`. Multiple submissions from the same `worker_id` MUST NOT count as independent workers.
   - **Hardware TEE Exemption (`mode: "tee-attested"`):** A single verified `ML-DSA-65` receipt from a worker with `attestation_ready == true` and `tee_tier` in `{"confidential-cc", "confidential-tee-io"}`. Unverified quotes (`attestation_ready == false`) MUST fail closed.
3. **Conflict & Forgery Handling:**
   - Any output digest disagreement between two verified workers MUST fail closed (`ErrQuorumDigestMismatch`, HTTP `409 Conflict`) and block promotion and PoAI credit.
   - Any missing, malformed, or untrusted `ML-DSA-65` signature MUST fail closed (`ErrQuorumInvalidReceipt`, HTTP `422 Unprocessable Entity`).

### 5. Control-Plane API Surface

All endpoints conform to [HIP-0119](./hip-0119-hanzo-service-conventions.md) and [HIP-0139](./hip-0139-capability.md):

- `POST /v1/compute/worker-bees/claim` — Outbound-only Plane-1 claim returning a `<= 15m` secret-stripped `ScopedCommunityLease` and signed `ML-DSA-65` claim receipt.
- `POST /v1/compute/worker-bees/receipts` — Outbound-only execution completion gated by Quasar fencing token; emits `ML-DSA-65` completion receipt and returns live `QuorumDecision`.
- `POST /v1/compute/worker-bees/quorum/verify` — Offline verification of signed `ComputeReceiptEnvelope` batches against the compute plane's trusted `ML-DSA-65` public key.
- `GET /v1/ci/runners?plane=corp-private|community-oss` — Surfaces `trustPlane` and ephemeral `sandbox` classification across Hanzo Factory CI runners.

## Security Considerations

- **Lateral Movement Prevention:** Plane-1 worker bees never receive `.zt` membership, corporate IAM tokens, KMS credentials, or Kubernetes kubeconfigs. Even full compromise of a community host yields zero pivot path into Plane 0.
- **Host Escape Containment:** Requiring ephemeral `hanzo-vm` microVMs with `host_mounts: false` and `wipe_on_exit: true` isolates untrusted OSS build scripts both from the community operator's host OS and across consecutive leases.
- **Sybil & Poisoning Resistance:** Requiring 2 distinct independent workers with identical SHA3-256 `output_commitment` and valid `ML-DSA-65` signatures prevents a single malicious worker from poisoning release artifacts or farming unverified PoAI credits.

## Backwards Compatibility

All new worker registration fields (`trust_plane`, `sandbox`) and CI runner metadata fields (`trustPlane`, `sandbox`) are additive and `omitempty`. Existing Plane-0 `corp-private` workers, `/v1/compute/fleet/*`, `/v1/gpus/*`, and `/v1/ci/runners` clients remain wire-compatible without modification.

## Reference Implementation

- `hanzoai/cloud`: `apps/compute/worker_bee.go`, `apps/compute/worker_bee_test.go`, `apps/compute/compute.go`, `apps/compute/fleet.go`, `apps/compute/board.go`, `apps/compute/gpu_queue.go`, `apps/ci/worker_bee.go`, `apps/ci/worker_bee_test.go`, `apps/ci/factory.go`.
