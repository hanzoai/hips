---
hip: 1525
title: "Science Ledger API, Schema, and Cross-Org Provenance Standard"
author: Hanzo AI & Zoo Labs Foundation
type: Standards Track
category: Platform
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-31
requires: HIP-0005, HIP-0026, HIP-0119, HIP-0311, HIP-1103, HIP-1334, HIP-1403, HIP-1482, HIP-1504, HIP-1508, HIP-1515, HIP-1516, HIP-1518, HIP-1519, HIP-1521
---

# HIP-1525: Science Ledger API, Schema, and Cross-Org Provenance Standard

## Abstract

This specification defines the normative **Hanzo Science Ledger API (`/v1/science/*`), immutable record schemas, storage boundary, read-back verification protocol, and cross-organization provenance contract** referenced across [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), [HIP-1491](./hip-1491-zen8-neural-moe.md)–[HIP-1521](./hip-1521-hanzo-bench-verification-suites.md), and the Zoo Open Mathematical Commons (`ZIP-0903`).

Specifically, HIP-1525 establishes five non-negotiable invariants:

1. **One Canonical Shared Ledger Across Hanzo Science and Zoo Labs Foundation (§1):** A single append-only experimental evidence ledger spanning Hanzo AI (`hanzoai`) and Zoo Labs Foundation (`zooai`) with strict `private | federated | public` visibility isolation enforced by the editorial firewall ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md)).
2. **Strict Client API Boundary & Cloud Storage Ownership (§2):** Clients (CLIs, SDKs, agents, researchers, and CI jobs) MUST access the Science Ledger exclusively through the authenticated Hanzo Cloud `/v1/science/*` API (HTTP or Pure-PQ ZAP). Clients MUST NEVER open underlying storage files, databases, or KV engines directly. Cloud owns storage backend selection (`ZapDB` namespace `0x04` Ledger / `hanzo-sql` in Cloud; local `hanzo up` MAY use Hanzo Base with its configured backend including SQLite).
3. **Immutable Run, Receipt, Grant, and Artifact Schemas (§3):** RFC 8785 JCS canonicalized, SHA-256 content-addressed schemas with append-only state transitions that preserve complete history and grants permanently.
4. **Read-Back-by-Stable-Identity Verification (§4):** Every write returns a deterministic stable identity and content digest; callers MUST verify writes by reading back by stable identity and checking the signed receipt before reporting success.
5. **NIST FIPS 204 `ML-DSA-65` Signed Receipts & Provenance DAG (§5):** Cryptographic non-repudiation linking software commits, datasets, sealed holdout manifests ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)), GPU executions, proofs ([HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md)), and grants.

## Motivation

Fourteen companion HIPs ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), [HIP-1491](./hip-1491-zen8-neural-moe.md) through [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)) rely on the Science Ledger as the single source of truth for experiment plans, GPU runs, failure logs, benchmark receipts, holdout attestations, and research grants. Without a dedicated normative API and schema specification:

1. **Direct-Storage Bypass Breaks Invariants:** Scripts or agents opening local SQLite/ZapDB files directly bypass IAM authorization, visibility redaction, fencing epochs, and `ML-DSA-65` receipt signing.
2. **History Erasure Corrupts Scientific Rigor:** Mutating or deleting failed runs, timed-out attempts, or negative ablation arms introduces publication bias and breaks [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) auditability.
3. **Cross-Org Provenance Fragments:** Splitting Hanzo private research and Zoo open scientific replication across incompatible schemas forces brittle ETL bridges and loses end-to-end cryptographic lineage.

HIP-1525 locks one canonical API, schema set, and verification discipline across all producers and consumers.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Canonical Cross-Org Ledger and Visibility Model

The Science Ledger serves both **Hanzo Science** (`hanzoai`) and **Zoo Labs Foundation** (`zooai`) through one uniform data model and `/v1/science/*` surface:

| Visibility Tier | Permitted Readers | Mutation & Publication Rules |
| :--- | :--- | :--- |
| **`private`** | Originating `org_id` IAM principals with `science:read` | Default for internal research (including `Zen 8` private runs, private receipts, and internal failure diagnostics). MUST NEVER leak onto public endpoints or Zoo Network. |
| **`federated`** | Explicitly granted partner `org_id`s via signed `Grant` records | Read-only scoped replication for cross-org verification (e.g., independent Zoo verification of Hanzo pre-registered suites). |
| **`public`** | Unauthenticated / public researchers (`GET /v1/science/public/*`) | Promotion from `private`/`federated` to `public` MUST pass the fail-closed `/v1/zoo/editorial` gate ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) §1) and record an immutable `EditorialGateReceipt`. |

**Append-Only History Rule:** Records in the Science Ledger are strictly append-only. Cleanup, archival, or superseding operations MUST record explicit lifecycle annotations (`superseded_by`, `archived_at`, `retraction_reason`) and MUST preserve historical runs, failed attempts, negative results, and grant records intact.

### 2. Strict Client API Boundary and Storage Ownership

1. **Authenticated API Exclusive Access:** Every client — including `hanzo` CLI, `hanzoai` SDKs, autonomous agents, CI workflows, and `hanzod` workers — MUST perform all reads, writes, cleanups, and verifications exclusively through the authenticated Hanzo Cloud `/v1/science/*` API (HTTP/JSON or Pure-PQ binary ZAP over `zap://cloud.zt`).
2. **Zero Direct Storage Access:** Clients MUST NEVER open, lock, copy, or query the ledger's underlying database files, KV tables, or WAL segments directly. Any tool attempting direct filesystem storage access for authoritative Science Ledger operations is non-conforming.
3. **Cloud Storage Ownership:**
   - **Hanzo Cloud Production:** Hanzo Cloud owns backend storage selection and persists ledger state on Quasar-replicated **ZapDB** namespace `0x04` (Ledger, [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md)) paired with `hanzo-sql` (`zap://sql.zt`) indexes and Hanzo S3 (`zap://s3.zt`) content-addressed artifacts. Note: ZapDB is Hanzo KV/Ledger storage; clients never assume a specific physical layout.
   - **Local `hanzo up` Development:** Local single-host `hanzo up` instances MAY back `/v1/science/*` with **Hanzo Base** using its configured backend (including SQLite), exposing the exact same `/v1/science/*` HTTP/ZAP contract and schema validation.

### 3. Canonical Immutable Schemas

All Science Ledger objects MUST serialize deterministically via **RFC 8785 JSON Canonicalization Scheme (JCS)** prior to SHA-256 hashing (`content_sha256`) and FIPS 204 `ML-DSA-65` signing.

#### 3.1 `ExperimentPlan` (`science.plan.v1`)

Pre-registered research hypothesis, model/dataset inputs, evaluation protocol, and resource budget (`plan_id`, `org_id`, `namespace`, `visibility`, `title`, `hypothesis`, `holdout_manifest_sha256?`, `budget_limits`, `created_by`, `created_at`, `content_sha256`).

#### 3.2 `ScienceRun` (`science.run.v1`)

```json
{
  "schema_version": "science.run.v1",
  "run_id": "srun_01J...",
  "plan_id": "splan_01J...",
  "org_id": "hanzoai",
  "namespace": "zen7-qual",
  "visibility": "private",
  "job_id": "gpu_01J...",
  "attempt": 1,
  "status": "succeeded",
  "track": "weight_only",
  "input": {
    "software_git_sha": "0123456789abcdef0123456789abcdef01234567",
    "max_compute_seconds": 3600,
    "peak_memory_mib": 49152,
    "params": {}
  },
  "metrics": {},
  "artifact_ids": ["sart_01J..."],
  "started_at": "2026-12-31T18:00:00Z",
  "finished_at": "2026-12-31T18:42:10Z",
  "content_sha256": "<64-hex>"
}
```

Valid terminal statuses are strictly `succeeded`, `failed`, `timed_out`, `cancelled`, and `obstructed`. A `timed_out` run MUST NEVER be promoted as a benchmark score.

#### 3.3 `ScienceReceipt` (`science.receipt.v1`)

Cryptographically signed attestation over any immutable plan, run, benchmark ([HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)), proof ([HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md)), or cleanup action:

```json
{
  "schema_version": "science.receipt.v1",
  "receipt_id": "srcpt_01J...",
  "subject_kind": "run",
  "subject_id": "srun_01J...",
  "subject_sha256": "<64-hex>",
  "org_id": "hanzoai",
  "visibility": "private",
  "issuer_id": "hanzod:node-a1b2c3d4",
  "parent_receipt_ids": [],
  "issued_at": "2026-12-31T18:42:11Z",
  "sig_alg": "ml-dsa-65",
  "public_key_b64": "<base64>",
  "signature_b64": "<base64>"
}
```

#### 3.4 `ScienceGrant` (`science.grant.v1`)

Immutable authorization or stewardship record (`grant_id`, `grantor_org_id`, `grantee_org_id`, `scope` (`read_run | replicate_artifact | compute_budget | holdout_access`), `subject_ids[]`, `expires_at?`, `revoked_at?`, `receipt_id`). Revocations append a new revocation receipt rather than deleting the grant record.

#### 3.5 `ScienceArtifact` (`science.artifact.v1`)

Content-addressed reference (`artifact_id`, `run_id`, `org_id`, `visibility`, `media_type`, `byte_size`, `sha256`, `s3_opaque_key`, `created_at`). Artifacts MUST be verified against `sha256` on ingest and read.

### 4. Canonical `/v1/science/*` API Surface and Read-Back Verification

All endpoints enforce Hanzo IAM authentication ([HIP-0026](./hip-0026-identity-access-management-standard.md)), idempotency via `Idempotency-Key` header on writes, and `/v1/` conventions ([HIP-0119](./hip-0119-hanzo-service-conventions.md)):

| Method & Path | Semantics |
| :--- | :--- |
| `POST /v1/science/plans` | Create an immutable `ExperimentPlan`; returns `plan_id`, `content_sha256`, and signed `receipt_id`. |
| `GET /v1/science/plans/{plan_id}` | Read back plan by stable ID (enforcing visibility ACL). |
| `POST /v1/science/runs` | Register or append a `ScienceRun` attempt keyed idempotently by `(namespace, job_id, run_id, attempt)`. |
| `GET /v1/science/runs/{run_id}` | Authoritative read-back of run state, `input.max_compute_seconds`, metrics, artifacts, and linked receipts. |
| `POST /v1/science/runs/{run_id}/events` | Append immutable progress, failure, timeout, or reconciliation event to an active run. |
| `POST /v1/science/receipts` | Submit or mint a FIPS 204 `ML-DSA-65` `ScienceReceipt` over an existing subject digest. |
| `GET /v1/science/receipts/{receipt_id}` | Read back receipt and verify cryptographic signature and provenance parents. |
| `POST /v1/science/artifacts` | Register a content-addressed artifact and obtain a scoped S3 upload/download grant. |
| `GET /v1/science/artifacts/{artifact_id}` | Retrieve artifact metadata and SHA-256 verification digest. |
| `POST /v1/science/grants` | Issue or append revocation to a cross-org or resource `ScienceGrant`. |
| `GET /v1/science/grants/{grant_id}` | Inspect immutable grant and revocation history. |
| `GET /v1/science/provenance/{subject_id}` | Traverse the bounded provenance DAG (`max_depth = 32`) of parent receipts, runs, and artifacts. |

#### 4.1 Mandatory Read-Back-by-Stable-Identity Protocol

Before reporting any Science Ledger mutation (plan creation, run completion, failure recording, cleanup, or grant issuance) as successful, conforming clients and agents MUST:

1. Capture the returned stable identifier (`run_id`, `receipt_id`, `plan_id`, or `grant_id`) and `content_sha256`.
2. Execute an authoritative `GET` read-back by that exact stable identifier against `/v1/science/*`.
3. Verify that the returned `content_sha256` matches the submitted JCS payload AND that the attached `ML-DSA-65` receipt signature verifies against a trusted issuer key.
4. On HTTP `404`, `5xx`, or network timeout during write or read-back, treat the state as **unknown** until reconciled by stable ID; never assume silent success or overwrite with a duplicate untracked ID.

### 5. Cross-Org Provenance and Cryptographic Receipt Rules

1. **Pure-PQ Signatures Only:** Every authoritative `ScienceReceipt` MUST use NIST FIPS 204 `ML-DSA-65` (`sig_alg == "ml-dsa-65"`). Unsigned or classical-only receipts MUST be rejected fail-closed (`422 Unprocessable Entity`).
2. **Acyclic Provenance DAG:** Every `ScienceReceipt` MAY cite `parent_receipt_ids[]` (e.g., training run receipt → benchmark receipt → editorial gate receipt). The ledger MUST reject cycles and verify that every referenced parent exists and is readable within the caller's authority.
3. **Zero Fabricated Certification:** Consistent with [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §6 and [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) §1, clients MUST NEVER assert `certified: true` or `gate_passed: true` directly; certification is strictly derived from verified signed receipts.

## Rationale

Centralizing all experimental plans, runs, receipts, artifacts, and grants behind one authenticated `/v1/science/*` API with RFC 8785 JCS hashing, FIPS 204 `ML-DSA-65` signatures, and mandatory read-back verification eliminates storage-layer coupling, prevents accidental history erasure, and enables seamless verifiable collaboration between Hanzo Science and Zoo Labs Foundation without leaking private research.

## Security Considerations

- **Direct-Storage Tampering:** Prohibiting client filesystem access to ZapDB/SQLite ensures every mutation traverses IAM auth, Quasar fencing epochs, and cryptographic signing.
- **Private Research Exfiltration:** Enforcing fail-closed visibility ACLs (`private` by default) and requiring an `EditorialGateReceipt` ([HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md)) before promoting any run or artifact to `public` protects sealed holdouts ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)) and private model runs.
- **Receipt Forgery & Replay:** Binding `subject_sha256`, `org_id`, `issuer_id`, and `parent_receipt_ids` under `ML-DSA-65` prevents retroactive metric alteration or cross-run receipt substitution.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index and RSI Benchmark Standard
- [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) — Audit Tamper-Evident Trail
- [HIP-1334](./hip-1334-research-unified-runtime.md) — Research Unified Runtime
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) — Autonomous Compute Network Architecture
- [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) — Editorial Publication Gate, Autonomous Science Fleet Attribution, and Native LaTeX/arXiv/CMS Publishing Standard
- [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) — Hanzo Cloud Production Architecture
- [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md) — Unified Cross-Architecture ZapDB Storage Engine
- [HIP-1518](./hip-1518-satori-collective-recursive-intelligence.md) — Satori Collective Recursive Intelligence
- [HIP-1519](./hip-1519-proofs-workspace-and-federated-witness-assembly.md) — Proofs Workspace and Federated Witness Assembly
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites, Adversarial Residual Probes, and Satori Science Ledger Receipts

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
