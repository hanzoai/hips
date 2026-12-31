---
hip: 1527
title: "Managed Lab GPU Queue, Idle-Only Lease, and Qualification Budget Standard"
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-31
requires: HIP-0005, HIP-0026, HIP-0119, HIP-0311, HIP-1146, HIP-1482, HIP-1498, HIP-1504, HIP-1512, HIP-1515, HIP-1525
---

# HIP-1527: Managed Lab GPU Queue, Idle-Only Lease, and Qualification Budget Standard

## Abstract

This specification defines the normative **Managed Lab GPU Queue, Idle-Only Lease, and Qualification Budget Standard** governing all lab accelerator workloads across **Hanzo Cloud → Science Ledger ([HIP-1525](./hip-1525-science-ledger-api-schema-and-provenance.md)) → `hanzod` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md))**.

Every accelerator execution — including small probes, microbenchmarks, qualification sweeps, training runs, and checkpoint resumptions — MUST obey six non-negotiable operational invariants:

1. **Single Managed Queue & Zero Bypass (§1):** All lab GPU work routes exclusively through the authenticated Hanzo CLI (`hanzo gpu queue`) or MCP onto the canonical target queue **`gpu`** (treating historical `gpu-jobs` strictly as a read-only archive). Direct SSH, local shell, systemd scope, background waiter, or raw engine endpoint GPU execution is **FORBIDDEN**.
2. **Idempotent Submission & Four-Tuple Identity Reconciliation (§2):** Callers check for existing jobs by ID, submit once with an idempotency key, follow SSE/ZAP events, and preserve the four-tuple **`(namespace, job_id, run_id, attempt)`** end-to-end. After a Fleet `404`, lost stream, or timeout, callers MUST reconcile the exact run in the Science Ledger before taking any action; if status remains unknown, the job MUST be left untouched.
3. **Managed Idle-Only Lease & Utilization Thresholds (§3):** Qualification and background research jobs MUST execute under an idle-only managed lease enforcing authorized utilization thresholds (for qualification campaigns such as Zen 7 qualification: GPU utilization `<= 5%`, zero training, zero paid runs, and sealed holdouts intact).
4. **Accurate Unified-Memory Peak Accounting (§4):** Admission declarations MUST reflect true peak accelerator **and unified-memory** footprint plus any active parent reservations — recognizing that a CUDA device lock does NOT cover memory accounting. Lowering memory declarations to bypass admission is strictly **FORBIDDEN**.
5. **Dual Timeout Enforcement (§5):** Every managed command job MUST explicitly verify and honor **both** the queue's `per_attempt_timeout_seconds` **and** `input.max_compute_seconds` inside the exact Science Ledger run — preventing silent 600-second worker defaults when `max_compute_seconds` is omitted.
6. **Fail-Closed Timeout & Process Safety Rules (§6):** A timeout is strictly a failed attempt (`status: "timed_out"`), NEVER a benchmark score and NEVER automatic permission to retry. Operators and agents MUST NEVER stop or replace a running process from a pasted PID alone.

## Motivation

Shared lab accelerators (including unified-memory multi-GPU workstations and DGX hosts) fail catastrophically when multiple agents or engineers bypass queue admission:

1. **Double Admission & Memory OOM:** Submitting to two queues simultaneously, lowering memory declarations to slip past admission, or relying on a CUDA lock without unified-memory accounting causes OOM kills of long-running qualification or serving workloads.
2. **Phantom Duplicate Retries:** Fleet lookups by `job_id` can legitimately return `404` for an active or waiting execution (for example, a waiting job that retains identity without an active worker lease, or transient control-plane lag). Treating a `404`, failed read, or dropped SSE stream as an empty queue causes duplicate concurrent submissions of the same job.
3. **Silent 600s Worker Truncation:** Queue-level attempt timeouts (e.g., 4 hours) and Science run-level `input.max_compute_seconds` are independent limits. Omitting `input.max_compute_seconds` allows workers to apply a default 600-second cutoff mid-evaluation, wasting compute and corrupting campaign budgets.
4. **Unauthorized Training or Holdout Leakage:** Without machine-enforced idle-only leases, utilization ceilings (`<= 5%`), and budget policies, qualification runs can disrupt interactive workloads or violate sealed-holdout discipline ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)).

HIP-1527 locks one deterministic scheduling, reconciliation, memory-accounting, and dual-timeout contract across Hanzo Cloud, Science, and `hanzod`.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Single Managed Queue (`gpu`) and Prohibition of Direct Accelerator Execution

1. **Sole Execution Path:** All lab GPU work — regardless of duration or size (probes, smoke checks, benchmarks, evaluations, training, or resumptions) — MUST be submitted through **Hanzo Cloud → Science → `hanzod`** using the authenticated `hanzo` CLI (`hanzo gpu queue`) or authorized Hanzo MCP tools over `/v1/gpu/queue/*` ([HIP-0119](./hip-0119-hanzo-service-conventions.md)).
2. **Prohibited Bypass Paths:** Starting accelerator workloads directly via SSH, interactive/local shell, `systemd-run` / systemd scope, ad-hoc background waiters, or raw local inference/engine HTTP endpoints is **MUST NOT / FORBIDDEN**.
3. **Target Queue (`gpu`) and Legacy `gpu-jobs` Boundary:**
   - The sole canonical target queue for all new work is **`gpu`**, fenced by the Quasar authoritative writer `cloud/writer/gpu_queue` ([HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §1).
   - Legacy `gpu-jobs` MUST be treated strictly as the read-only historical location of earlier executions.
   - Callers and operators MUST NEVER submit the same request to two queues, MUST NEVER relabel historical `gpu-jobs` records onto `gpu`, and during queue migrations MUST verify that the deployed Cloud writer and `hanzod` workers agree on the active queue name before admitting new work.

### 2. Four-Tuple Identity, Idempotent Submission, and Reconciliation

Every managed GPU execution is uniquely identified by the immutable four-tuple:

```text
JobIdentity {
    namespace : string   // Logical project/campaign namespace (e.g., "zen7-qual")
    job_id    : string   // Stable caller/queue job identifier
    run_id    : string   // Authoritative Science Ledger run_id (HIP-1525)
    attempt   : uint32   // Strictly monotonic 1-based attempt counter
}
```

#### 2.1 Pre-Check, One Idempotent Submission, and Stream Following

1. **Pre-Submission Lookup:** Before submitting, the caller MUST query existing jobs by `(namespace, job_id)` via `GET /v1/gpu/queue/jobs/{job_id}` and reconcile any existing Science Ledger record (`GET /v1/science/runs/{run_id}`).
2. **Single Idempotent Submit:** Submit exactly once to queue `gpu` with a deterministic `Idempotency-Key` bound to `(namespace, job_id, attempt)` so concurrent writers cannot admit duplicate executions of the same attempt.
3. **Reactive Event Following:** Callers MUST follow execution progress via `GET /v1/gpu/queue/jobs/{job_id}/events` (SSE or Pure-PQ binary ZAP stream, [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)) rather than tight polling loops.

#### 2.2 Mandatory Fail-Safe Reconciliation Protocol

Because a Fleet lookup by `job_id` can return `404` for an existing execution (and a `queued` / waiting job can retain its identity without holding an active worker lease):

1. **Never Treat Failed Read as Empty Queue:** A `404`, `5xx`, network error, or dropped SSE stream from Fleet or Queue read APIs MUST NEVER be interpreted as "queue empty" or "job absent".
2. **Science-First Reconciliation:** After any `404`, lost stream, or timeout, the caller MUST query the authenticated Science Ledger API ([HIP-1525](./hip-1525-science-ledger-api-schema-and-provenance.md) §4) by exact `(namespace, job_id, run_id, attempt)` to determine authoritative state.
3. **Leave Unknown Jobs Alone:** If authoritative status remains unknown after reconciliation, the caller MUST STOP and leave the job untouched — MUST NOT cancel, MUST NOT kill, and MUST NOT submit a duplicate retry.

### 3. Managed Idle-Only Lease and Qualification Policy

Every GPU job declares a `lease_policy` enforced by `hanzod` prior to and during execution:

```json
{
  "queue": "gpu",
  "lease_mode": "idle_only",
  "max_ambient_gpu_util_pct": 5,
  "allow_training": false,
  "allow_paid_runs": false,
  "sealed_holdouts": true,
  "peak_memory_mib": 49152,
  "unified_memory_mib": 49152,
  "per_attempt_timeout_seconds": 14400,
  "input": {
    "max_compute_seconds": 3600
  }
}
```

1. **Idle-Only Admission Gate:** Under `lease_mode: "idle_only"`, `hanzod` MUST verify before admitting the workload that ambient GPU utilization across target devices has remained at or below `max_ambient_gpu_util_pct` over the stability window (default `30s`) AND that no interactive or higher-priority reservation is active.
2. **Qualification Campaign Profile (e.g., Zen 7 Qualification):** Qualification campaigns MUST enforce:
   - `lease_mode == "idle_only"` with `max_ambient_gpu_util_pct <= 5`,
   - `allow_training == false` (zero fine-tuning or gradient-update jobs permitted),
   - `allow_paid_runs == false` (zero external paid API or paid cloud burst spend), and
   - `sealed_holdouts == true` ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md): holdout corpora remain strictly sealed from candidate access and prompt dumps).
3. **Authorized Budget Ceiling:** Every campaign MUST bind an explicit compute and cost budget recorded in the Science Ledger (`ExperimentPlan.budget_limits`); admission MUST fail closed (`402` / `429`) when the approved budget is exhausted.

### 4. Unified-Memory Peak Accounting

On unified-memory architectures (such as Apple Silicon and NVIDIA Grace Hopper / GB10/GB200/DGX unified pools) as well as discrete GPU hosts:

1. **CUDA Lock Insufficient:** A CUDA device lock or GPU mutex does **NOT** provide memory accounting. `hanzod` MUST track explicit memory reservations summing dedicated VRAM, pinned host buffers, KV-cache allocations, and **unified-memory** peak footprint.
2. **Honest Peak Declaration:** Callers MUST declare the true expected `peak_memory_mib` and `unified_memory_mib` and confirm actual measured peak plus any active parent reservation before resizing or modifying a job.
3. **Prohibition of Admission-Bypass Under-Declaration:** Deliberately lowering `peak_memory_mib` or `unified_memory_mib` below real workload requirements to slip past queue admission is strictly **FORBIDDEN** and constitutes a policy violation. `hanzod` enforces hard cgroup / memory-limit containment and records actual `observed_peak_memory_mib` in the Science Ledger receipt.

### 5. Dual Timeout Enforcement

Managed command jobs are governed by **two separate, independent limits** that MUST BOTH be explicitly checked and declared before submission:

| Limit Field | Owner | Default Risk if Omitted | Normative Requirement |
| :--- | :--- | :--- | :--- |
| **`queue.per_attempt_timeout_seconds`** | Cloud Queue / `hanzod` lease | Queue ceiling (e.g., `14400` s / 4 hours) | Bounds maximum wall-clock duration of one worker attempt lease |
| **`input.max_compute_seconds`** | Exact Science Ledger run ([HIP-1525](./hip-1525-science-ledger-api-schema-and-provenance.md)) | **Workers may default to `600` seconds** even when queue allows 4 hours | MUST be declared explicitly as a **positive integer** satisfying `1 <= input.max_compute_seconds <= min(approved_budget_seconds, queue.per_attempt_timeout_seconds)` |

1. **Preserve Stricter Limits:** Whenever a campaign policy, queue ceiling, or parent plan specifies a stricter limit, the effective limit is strictly `min(campaign_limit, queue.per_attempt_timeout_seconds, input.max_compute_seconds)`. Callers MUST NOT weaken stricter limits.
2. **Explicit Rejection of Missing/Zero Compute Budget:** Cloud admission MUST reject managed command submissions missing a valid positive integer `input.max_compute_seconds` (`422 Unprocessable Entity`) rather than silently falling back to an undocumented 600-second worker default.

### 6. Fail-Closed Timeout Semantics and Process Safety

1. **Timeout Is a Failed Attempt Only:** When either `per_attempt_timeout_seconds` or `input.max_compute_seconds` expires, `hanzod` MUST terminate the workload cleanly, release the GPU lease, and record `status: "timed_out"` with an `ML-DSA-65` signed failure receipt in the Science Ledger ([HIP-1525](./hip-1525-science-ledger-api-schema-and-provenance.md)).
   - A timeout MUST NEVER be reported or imputed as a valid benchmark score.
   - A timeout MUST NEVER be treated as automatic permission to retry; any retry requires explicit root-cause reconciliation and a new monotonic `attempt` budget check.
2. **Zero Raw-PID Kill / Replace:** Operators and agents MUST NEVER stop, signal, or replace a host process based solely on a pasted numeric PID. Process lifecycle actions MUST route exclusively through the authenticated queue/control API referencing verified `(namespace, job_id, run_id, attempt)` identity and confirmed ownership.
3. **Private Receipt Recording:** All plans, successful runs, timeouts, admission failures, and private receipts MUST be persisted via `/v1/science/*` ([HIP-1525](./hip-1525-science-ledger-api-schema-and-provenance.md)) and read back by stable identity before reporting completion.

## Rationale

Separating queue-level attempt leases (`per_attempt_timeout_seconds`) from run-level compute budgets (`input.max_compute_seconds`), unifying all accelerator traffic on the single Quasar-fenced `gpu` queue, enforcing honest unified-memory accounting, and requiring Science Ledger reconciliation before any retry or cancellation eliminates the primary failure modes of shared multi-agent GPU labs — duplicate runs, OOM cascades, silent 600s truncations, and accidental kills of active workloads.

## Security Considerations

- **Bypass & Privilege Escalation:** Forbidding SSH/shell/systemd GPU execution ensures every workload is authenticated by Hanzo IAM, metered under Quasar fencing, and isolated inside `hanzod` / `hanzo-vm` boundaries.
- **Holdout & Data Leakage:** Enforcing `sealed_holdouts: true` and `visibility: "private"` receipts ensures qualification jobs cannot exfiltrate sealed benchmark data into public logs or training datasets.
- **PID Reuse & Collateral Termination:** Prohibiting raw-PID kills prevents PID-reuse race conditions from terminating unrelated production services or sibling tenant workloads.
- **Budget Exhaustion & Starvation:** Mandatory positive-integer `input.max_compute_seconds`, idle-only utilization ceilings (`<= 5%`), and fail-closed timeout handling prevent runaway retry loops from starving shared lab hardware.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index and RSI Benchmark Standard
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md) — Native hanzod Quasar HA and Child Engine Supervision
- [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) — Autonomous Compute Network Architecture
- [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Pure Native Binary PQ ZAP and Binary WebSocket Transport
- [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) — Hanzo Cloud Production Architecture
- [HIP-1525](./hip-1525-science-ledger-api-schema-and-provenance.md) — Science Ledger API, Schema, and Cross-Org Provenance Standard

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
