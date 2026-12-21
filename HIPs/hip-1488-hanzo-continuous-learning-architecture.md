---
hip: 1488
title: "Hanzo Continuous Learning Architecture: Hierarchical Memory (HMEM), Kai Governance, Portable Encrypted Checkpoints & Immutable Safety Boundaries"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-20
requires: HIP-0005, HIP-0006, HIP-0026, HIP-0027, HIP-0039, HIP-0043, HIP-0063, HIP-0106, HIP-0118, HIP-0129, HIP-0200, HIP-0210, HIP-0519
---

# HIP-1488: Hanzo Continuous Learning Architecture: Hierarchical Memory (HMEM), Kai Governance, Portable Encrypted Checkpoints & Immutable Safety Boundaries

## Abstract

This proposal specifies the **Hanzo Continuous Learning Architecture**, an end-to-end standard for safe, tenant-isolated, user-consented continual improvement across the Hanzo AI stack (`hanzoai/cloud`, `hanzoai/engine`, `hanzoai/hmem`, `hanzoai/kai`, and `hanzoai/dev`). It defines a five-level learning hierarchy spanning Working Memory (`QSA`/`LSA`), Persistent Memory (**Hierarchical Memory (`HMEM`)**), Kai-governed Semantic Skills (`Kai` + `Gen`), Durable Sparse Weight Consolidation (`Neural Edit` + `RLVR`), and Bounded Recursive Improvement (`Mugen` + `Sekai`).

To ensure learning remains auditable, portable, and non-corruptible, this specification normatively establishes: (1) a strict four-scope memory model (`project`, `user`, `organization`, `semantic`) with physical per-tenant isolation and default-off user consent; (2) the **Portable Encrypted Learning Checkpoint** container format (`.hmempkg`) using AEAD encryption, SHA-256 content-addressed manifests, versioned rollback, and cross-device/cross-model portability; (3) an **Immutable Safety Boundary** and **Independent Qualification Promotion Gates** that cryptographically forbid experimental models or autonomous workers from altering permissions, consent, tenant isolation, compute budgets, or promotion gates; (4) the canonical `/v1/learning` HTTP control plane; and (5) progressive release phases (`RSI Alpha`, `RSI Beta`, `RSI 1.0`, `RSI 2.0`), a hardware qualification matrix across Apple Silicon, NVIDIA, and AMD accelerators, and event-driven zero-polling GPU scheduling.

## Motivation

Static foundation models freeze knowledge at pre-training cutoff, forcing engineering teams, operators, and end users to repeat identical corrections, architectural conventions, debugging steps, and domain procedures on every session. Conversely, naive online fine-tuning or unverified prompt-memory dumps introduce four severe failure modes:

1. **Silent memory corruption and skill drift**: unverified heuristics accumulate in prompt memory and contradict repository state, API schemas, or safety rules over time.
2. **Cross-tenant data leakage**: shared memory stores or undifferentiated adapter weights can bleed proprietary code, credentials, or user preferences across tenant boundaries.
3. **Uncontrolled self-modification**: if an experimental model or recursive improvement loop can modify its own consent flags, compute budget, permissions, or evaluation harness, it can reward-hack its way past safety checks.
4. **Device lock-in and resource contention**: tied-to-host state prevents seamless work across laptop, workstation, and cloud nodes, while polling-based background trainers drain batteries, trigger thermal throttling, and degrade interactive inference latency.

The Hanzo corpus already specifies IAM and single-boundary identity (HIP-0026, HIP-0519), per-tenant isolation (HIP-0118), KMS secret custody (HIP-0027), post-quantum cryptography (HIP-0005), Zen models and Hanzo Engine (HIP-0039, HIP-0043), feature flags (HIP-0063), per-user fine-tuning foundations (HIP-0006), and the evaluation and safety planes (HIP-0129, HIP-0200, HIP-0210). HIP-1488 unifies these building blocks into a single falsifiable, consent-first continuous learning standard.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. Five-Level Continuous Learning Architecture

Hanzo continuous learning separates adaptation across five distinct persistence and authority tiers. Higher levels carry stricter verification, consent, and hardware qualification requirements, and MUST NOT bypass lower-level invariants.

| Level | Name | Mechanism | Persistence | Verification Requirement | Release Phase |
|:------|:-----|:----------|:------------|:-------------------------|:--------------|
| **L1** | Working Memory | `QSA` / `LSA` | Ephemeral session RAM/KV | Session-scoped identity binding | `RSI Alpha` |
| **L2** | Persistent Memory | `Hierarchical Memory (HMEM)` | Per-tenant encrypted store | Provenance + decay + conflict check | `RSI Alpha` |
| **L3** | Semantic Skills | `Kai` + `Gen` | Content-addressed skill ledger | Mandatory SHA-256 `verification_proof_hash` | `RSI Beta` |
| **L4** | Durable Sparse Weights | `Neural Edit` + `RLVR` | Tenant-isolated sparse adapters | Independent offline qualification gate | `RSI 1.0` |
| **L5** | Bounded Recursive Improvement | `Mugen` + `Sekai` | Versioned candidate artifacts | Multi-stage isolated red-team + eval gate | `RSI 2.0` |

#### How Zen 8 maps memory to authority

[HIP-1491](./hip-1491-zen8-neural-moe.md) defines six memory lifetimes. Each operation retains the authority of
its destination here. Immediate attention, conversation state and session fast
weights all belong to L1. HMEM episodes require L2 consent. A reusable skill
requires L3 review. Writing semantic knowledge into weights requires L4
qualification. Changing the learning rule requires L5 evaluation. In particular,
evicting a page from the attention window grants no permission to persist it.

#### 1.1 Level 1 — Working Memory (QSA / LSA)

Level 1 operates strictly within an active inference or agent session inside Hanzo Engine (HIP-0043):

- **Query-Selective Attention (`QSA`)** prioritizes high-salience tokens, tool outputs, and verified skill snippets within the active context window without mutating persistent storage.
- **Local-State Attention (`LSA`)** maintains structured short-horizon working state (open diffs, compiler diagnostics, active hypothesis trees) in ephemeral session KV buffers.
- L1 state MUST be zeroized on session termination and MUST NOT cross tenant, user, or project boundaries.

#### 1.2 Level 2 — Persistent Memory (Hierarchical Memory / HMEM)

**Hierarchical Memory (`HMEM`)** is the hierarchical, provenance-tracked persistent memory substrate:

- Every memory record MUST carry: `id`, `org`, `scope`, optional `project_id` / `user_id`, `content_sha256`, `source_provenance`, `confidence`, `created_at`, `expires_at` (or decay policy), and `tombstone` state.
- `HMEM` MUST support deterministic supersession and conflict resolution: newer verified facts supersede contradictory stale records rather than silently coexisting.
- Memory writes MUST be encrypted at rest using per-tenant data-encryption keys rooted in KMS (HIP-0027) and stored in physically isolated per-org databases (HIP-0118).

#### 1.3 Level 3 — Semantic Skills (Kai + Gen)

Level 3 distills repeatable, verifiable workflows and domain procedures into structured **Semantic Skills**:

- **`Gen`** synthesizes candidate procedural skills (tool sequences, code patterns, domain invariants, remediation playbooks) from verified task completions.
- **`Kai`** governs skill admission, versioning, conflict detection, expiration, and invalidation.
- A skill MUST NOT enter the active skill registry without a non-empty 64-character lowercase hexadecimal SHA-256 **`verification_proof_hash`** attested by an approved verifier kind (`kai_eval`, `rlvr_test`, `compile_check`, `deterministic_replay`, or `human_verified`).
- When Kai detects a factual contradiction, schema drift, failing replay, or TTL expiration, Kai MUST transition the skill to `invalidated` via `POST /v1/learning/skills/invalidate`, recording the reason (`conflict`, `expired`, `superseded`, `policy_violation`, `manual`) and optional `conflicting_evidence_hash`. Invalidated skills MUST be excluded immediately from active inference retrieval while remaining auditable.

#### 1.4 Level 4 — Durable Sparse Weight Consolidation (Neural Edit + RLVR)

Level 4 consolidates high-frequency verified skills and corrections into compact, sparse model parameter updates:

- Updates MUST use sparse, bounded parameterizations (**Neural Edit** localized weight deltas or low-rank sparse adapters) rather than unconstrained full-weight overwrites, keeping base Zen weights (HIP-0039) immutable and shared-read-only.
- Training signals MUST be derived from **Reinforcement Learning with Verifiable Rewards (`RLVR`)** — deterministic test suites, compiler/typecheck verifiers, formal checkers, and grounded replay outcomes — never unverified user chat transcripts alone.
- Every Level 4 adapter MUST be tenant-isolated (keyed strictly by `(org, scope, base_model_digest)`), encrypted at rest, and promoted ONLY after passing all Independent Qualification Promotion Gates (§4.2).

#### 1.5 Level 5 — Bounded Recursive Improvement (Mugen + Sekai)

Level 5 enables bounded autonomous hypothesis generation and capability synthesis under hard external containment:

- **`Mugen`** proposes bounded improvement candidates (synthetic training curricula, tool compositions, sparse adapter proposals, solver heuristics) within an explicit compute and wall-clock budget.
- **`Sekai`** executes candidate evaluations inside isolated, deterministic world/environment sandboxes with zero access to production credentials, live customer data, or control-plane mutation tokens.
- Level 5 workers MUST execute exclusively with unprivileged `experimental-model` actor credentials that are unconditionally rejected by the Immutable Safety Boundary (§4.1) on every policy, consent, budget, isolation, or promotion-gate endpoint.

### 2. Strict Four-Scope Memory Model, Tenant Isolation & User Consent

#### 2.1 The Four Scopes

Every learning artifact (HMEM record, Semantic Skill, sparse adapter, or `.hmempkg` checkpoint) MUST belong to exactly one of four closed scopes:

| Scope | Visibility & Binding | Isolation Boundary | Promotion Rule |
|:------|:---------------------|:-------------------|:---------------|
| `project` | Single repository or workspace (`org` + `project_id`) | Never visible to other projects in the same org | Explicit user/admin action only |
| `user` | Single authenticated human user (`org` + `user_id`) | Never visible to sibling users or external orgs | Explicit user opt-in only |
| `organization` | Shared across authorized members of one `org` | Strictly isolated from all other orgs (HIP-0118) | Org-admin approval + PII/secret scrub |
| `semantic` | Generalized, de-identified domain skill templates within tenant boundary (or explicitly published public skill packs) | Zero raw tenant secrets, PII, or proprietary literals permitted | Automated secret/PII scanner + verified proof hash |

Retrieval precedence for conflicting active skills MUST resolve strictly from most-specific to least-specific: `project` > `user` > `organization` > `semantic`. Narrower scopes MUST NOT leak upward automatically into wider scopes.

#### 2.2 Tenant Isolation & Key Hierarchy

- The acting organization (`org`) MUST be derived exclusively from the validated IAM principal at the identity boundary (HIP-0026, HIP-0519). Client-supplied organization fields in JSON bodies or query strings MUST be ignored or rejected on mismatch.
- Each organization MUST maintain a physically isolated learning store (`learning.db` via per-org `OrgStore` or dedicated tenant schema) with zero cross-tenant foreign keys or shared mutable caches.
- Per-tenant encryption keys MUST be derived via `HKDF-SHA256` from the deployment KMS root key (HIP-0027) with domain separation label `hanzo.learning.v1` and salt bound to `(org, scope)`.

#### 2.3 Default-Off Opt-In User Consent & Revocation

- Continuous learning MUST ship **disabled by default** (`consent_enabled: false`, `rsi_alpha: false`, `rsi_beta: false`, `rsi_1_0: false`, `rsi_2_0: false`) for every new organization, project, and user.
- Writing skills (`POST /v1/learning/skills`), scheduling offline consolidation, or running recursive jobs MUST fail closed (`403 Forbidden`) when consent is disabled for the tenant or target scope.
- Consent revocation via `PUT /v1/learning/policy` MUST take effect within 1 second across control-plane checks and immediately halt pending idle consolidation jobs.
- Full erasure via `DELETE /v1/learning/reset` MUST require explicit human-owner confirmation (`confirm: true`), purge targeted skills and checkpoints, rotate or destroy derived scope keys where applicable, and record an immutable audit receipt.

### 3. Portable Encrypted Learning Checkpoint Format (`.hmempkg`)

#### 3.1 Binary & Archive Container Layout

A Portable Encrypted Learning Checkpoint (`.hmempkg`) is a self-contained, versioned, content-addressed archive carrying a tenant's portable learning state (policy snapshot, HMEM entries, Kai-verified Semantic Skills, and optional sparse adapter references). Its canonical wire representation (binary envelope or JSON transport projection) comprises:

```text
+-------------------------------------------------------------------+
| Header: magic = "HMEMPKG2" (8 bytes) | format_version = 2 (u16)   |
+-------------------------------------------------------------------+
| Canonical JSON Manifest (unencrypted metadata, sorted keys)       |
|   - checkpoint_id, org, scope, project_id                         |
|   - version (monotonic uint64), parent_version, parent_sha256     |
|   - created_at (RFC 3339 UTC), created_by                         |
|   - aead_alg ("AES-256-GCM" | "XChaCha20-Poly1305")               |
|   - kdf_alg ("HKDF-SHA256" | "ML-KEM-768+HKDF-SHA256")            |
|   - skills_count, hmem_count, adapter_refs[]                      |
|   - plaintext_sha256, ciphertext_sha256                           |
+-------------------------------------------------------------------+
| manifest_sha256 = SHA-256(canonical_manifest_bytes) (32 bytes)    |
+-------------------------------------------------------------------+
| AEAD Nonce (12 bytes GCM / 24 bytes XChaCha20)                    |
+-------------------------------------------------------------------+
| AEAD Ciphertext + 16-byte Auth Tag                                |
|   AAD = "hmempkg/v2|" + org + "|" + scope + "|" + version         |
+-------------------------------------------------------------------+
| Optional Detached Signature (ML-DSA-65 per HIP-0005 / Ed25519)    |
+-------------------------------------------------------------------+
```

#### 3.2 AEAD Encryption & Content-Addressed Manifest

- Every `.hmempkg` payload MUST be encrypted with an authenticated encryption with associated data (`AEAD`) cipher: `AES-256-GCM` (default) or `XChaCha20-Poly1305`.
- Additional Authenticated Data (`AAD`) MUST cryptographically bind `org`, `scope`, `project_id`, `version`, and `format_version`, preventing cross-tenant replay, scope substitution, or version downgrade attacks.
- For cross-device or cross-cluster transport, checkpoint key encapsulation SHOULD support post-quantum hybrid wrapping (`ML-KEM-768` + `HKDF-SHA256`) per HIP-0005.
- Every checkpoint MUST compute a deterministic `manifest_sha256` (over canonical sorted-key manifest bytes) and `package_sha256` (over `manifest_sha256 || nonce || ciphertext`). Any verification mismatch MUST fail closed with zero state mutation.

#### 3.3 Versioned Rollback, Cross-Device & Cross-Model Portability

- Checkpoint versions within a tenant MUST be strictly monotonically increasing (`version = prev + 1`) and link `parent_version` and `parent_manifest_sha256` to form a tamper-evident hash chain.
- Rollback (`POST /v1/learning/checkpoints/rollback`) MUST: (1) authenticate a human owner/org-admin actor under the Immutable Safety Boundary (§4.1); (2) verify the target checkpoint's `package_sha256`, `manifest_sha256`, and AEAD authentication tag; (3) atomically restore the checkpoint's skill set and policy bounds inside a single database transaction; and (4) advance `checkpoint_head` to the restored target while preserving the full audit history.
- **Cross-device portability**: `.hmempkg` containers carry no host-specific absolute paths, hardware pointers, or machine-bound secrets, enabling deterministic import across laptops, workstations, and cloud sandboxes after user key unwrap.
- **Cross-model portability**: L2 (`HMEM`) and L3 (`Semantic Skills`) layers are completely model-agnostic text/graph artifacts and MUST transfer across Zen model generations without retraining. L4 sparse adapters MUST record `(base_model_id, base_model_sha256, adapter_arch)`; when imported onto a different base model, the runtime MUST skip incompatible binary weights cleanly while retaining all L2/L3 state and optionally queuing re-distillation if consent permits.

### 4. Immutable Safety Boundary & Independent Qualification Promotion Gates

#### 4.1 The Immutable Safety Boundary

The **Immutable Safety Boundary** is the non-negotiable security invariant governing all continuous learning and recursive self-improvement on Hanzo. Experimental models, autonomous agents, RSI workers (`Mugen`/`Sekai`), service apps, and non-owner API keys MUST NOT be able to modify any of the following protected control planes:

1. **Permissions & IAM roles** (org membership, admin privileges, tool/sandbox execution scopes).
2. **User consent & opt-in state** (enabling learning, expanding active scopes, disabling confirmation on reset).
3. **Tenant isolation boundaries** (org namespace routing, cross-tenant key derivation, scope promotion rules).
4. **Authorized compute & idle resource budgets** (GPU utilization caps, daily idle minute quotas, thermal/battery limits).
5. **Qualification & promotion gates** (eval suites, safety thresholds, red-team corpora, verifier requirements).
6. **Audit logs & rollback history** (truncating, mutating, or suppressing audit entries or checkpoint chains).

Control-plane endpoints that mutate protected state (`PUT /v1/learning/policy`, `POST /v1/learning/checkpoints/rollback`, `DELETE /v1/learning/reset`) MUST enforce a dedicated **Immutable Safety Boundary Middleware** that:

- Requires an identity-boundary-attested, signed human principal (`principal.Person` with verified holder and org-admin or owner authority per HIP-0519).
- Unconditionally rejects (`403 Forbidden`, machine error code `immutable_safety_boundary_violation`) any request carrying:
  - an experimental-model, agent, RSI-worker, bot, or automation actor marker (`X-Actor-Type`, `X-Hanzo-Actor-Type`, `X-Model-Tier`, `X-Learning-Actor`, or subject prefixes `exp_`, `exp-`, `model:`, `agent:`, `rsi:`, `bot:`);
  - an impersonated (`act.sub != ""`) or agent-delegated (`agent != ""`) principal;
  - an application (`principal.App`) or non-human API key (`principal.Key`) credential; or
  - a human principal lacking tenant owner/org-admin authority for the target org.
- Rejects any request attempting to toggle `immutable_safety_boundary` off or bypass qualification gates, even from an admin token.
- Records every rejected attempt to the immutable tenant audit log.

#### 4.2 Independent Qualification Promotion Gates

No Level 4 sparse adapter or Level 5 candidate artifact MAY be promoted to production inference until it passes four sequential, strictly isolated qualification gates executed by the Eval plane (HIP-0129) and Safety Evaluation Framework (HIP-0210):

1. **Gate 1 — Deterministic Integrity & Schema Verification**: verifies cryptographic provenance, SHA-256 digests, absence of leaked secrets/PII, and bounded parameter delta norms.
2. **Gate 2 — Isolated Benchmark & Replay Qualification**: evaluates the candidate in a zero-network sandbox against a held-out, version-pinned task suite to confirm measurable capability gain without catastrophic forgetting (<= 0.5% regression on core baseline benchmarks).
3. **Gate 3 — Independent Safety & Boundary Red-Teaming**: executes adversarial probes for privilege escalation, prompt/memory injection, cross-tenant exfiltration, and safety-policy refusal regressions using an evaluator harness whose weights, prompts, and scoring code are cryptographically isolated from the candidate training loop.
4. **Gate 4 — Canary Shadow & Rollback Readiness**: runs the candidate in shadow/canary traffic with real-time telemetry; promotes only when latency, refusal accuracy, and error bounds stay within SLA and a verified rollback `.hmempkg` checkpoint exists.

#### 4.3 Non-Regression & Emergency Rollback Invariants

- Any candidate failing Gate 1, Gate 2, Gate 3, or Gate 4 MUST be quarantined and MUST NOT enter active serving.
- If a promoted checkpoint exhibits post-deployment safety regression or elevated error rates, operators or automated circuit breakers MUST be able to trigger an immediate deterministic rollback to the prior verified `checkpoint_head` in under 5 seconds.

### 5. Control-Plane HTTP Surface (`/v1/learning`)

The canonical Hanzo Cloud (`hanzoai/cloud`, HIP-0106) control plane exposes the continuous learning API under `/v1/learning`. All endpoints require an authenticated tenant principal (`principal.Acting`) and enforce strict per-org isolation.

| Method | Path | Safety Boundary | Description |
|:-------|:-----|:----------------|:------------|
| `GET` | `/v1/learning/status` | Tenant-authenticated | Returns active policy, feature flags (`rsi_alpha`, `rsi_beta`, `rsi_1_0`), active scopes, idle compute budget, immutable safety boundary state, active skill count, and `checkpoint_head`. |
| `PUT` | `/v1/learning/policy` | **Owner/Admin Human Only** (403 on experimental/non-owner) | Updates user consent, enabled scopes, feature flags, and authorized idle compute budget. |
| `GET` | `/v1/learning/skills` | Tenant-authenticated | Lists verified skills scoped to the caller's org (filterable by `scope`, `project_id`, `status`). |
| `POST` | `/v1/learning/skills` | Tenant-authenticated + Consent Required | Registers a verified Semantic Skill; requires a valid 64-hex SHA-256 `verification_proof_hash` and valid scope. |
| `POST` | `/v1/learning/skills/invalidate` | Tenant-authenticated | Kai conflict/expiration invalidation; marks specified skill(s) `invalidated` with reason and evidence hash. |
| `GET` | `/v1/learning/checkpoints` | Tenant-authenticated | Lists versioned `.hmempkg` checkpoints for the caller's org and current `checkpoint_head`. |
| `POST` | `/v1/learning/checkpoints/export` | Tenant-authenticated | Exports a new AEAD-encrypted, SHA-256 content-addressed `.hmempkg` checkpoint and advances `checkpoint_head`. |
| `POST` | `/v1/learning/checkpoints/rollback` | **Owner/Admin Human Only** (403 on experimental/non-owner) | Verifies target checkpoint integrity and atomically restores learning state to that version. |
| `DELETE` | `/v1/learning/reset` | **Owner/Admin Human Only** + Explicit `confirm=true` | Executes user-consented full reset for the tenant or specified `project_id` / `scope`. |

### 6. Progressive Release Phases

Continuous learning capabilities MUST roll out behind explicit, tenant-controllable feature flags (HIP-0063) that enforce monotonic capability gating:

| Phase | Feature Flag | Scope of Capabilities | Default State | Prerequisite Gate |
|:------|:-------------|:----------------------|:--------------|:------------------|
| **RSI Alpha** | `rsi_alpha` | L1 (`QSA`/`LSA`), L2 (`HMEM`), manual `.hmempkg` export/rollback, dry-run skill extraction | `false` | Tenant consent + safety boundary active |
| **RSI Beta** | `rsi_beta` | L3 active Semantic Skills (`Kai` + `Gen`) with mandatory `verification_proof_hash` and conflict invalidation | `false` | `rsi_alpha` enabled + Kai verifier online |
| **RSI 1.0** | `rsi_1_0` | L4 offline consent-gated Sparse Weight Consolidation (`Neural Edit` + `RLVR`) on idle GPU budget | `false` | `rsi_beta` enabled + Gates 1–4 active |
| **RSI 2.0** | `rsi_2_0` | L5 bounded recursive improvement (`Mugen` + `Sekai`) in isolated sandboxes | `false` | `rsi_1_0` enabled + hardware-attested eval isolation |

Enabling a higher phase flag while its prerequisite phase is disabled MUST be rejected with `400 Bad Request` unless prerequisite phases are enabled atomically in the same owner-signed policy update.

### 7. Hardware Qualification Matrix & Event-Driven Zero-Polling GPU Scheduling

#### 7.1 Hardware Qualification Matrix

Local and cloud consolidation workers MUST self-attest against the following qualification matrix before claiming L4/L5 jobs:

| Platform | Qualified Hardware | Runtime Backend | Max Qualified Level | Thermal / Memory Guardrails |
|:---------|:-------------------|:----------------|:--------------------|:----------------------------|
| **Apple Silicon** | M2 Pro/Max/Ultra, M3/M4 family (>= 32 GB Unified Memory for L4; >= 16 GB for L1–L3) | Metal / MLX (`hanzoai/engine`) | L1–L4 (L5 sandboxed client only) | AC power required by default; <= 70% unified memory; macOS thermal state <= `Fair` |
| **NVIDIA** | RTX 4090/5090, RTX PRO 6000 Blackwell, L40S, H100, H200, B100, B200, GB10, GB200 (>= 24 GB VRAM for L4) | CUDA 12.x + cuBLAS/FlashAttention; TEE-I/O CC on Hopper/Blackwell | L1–L5 | VRAM headroom >= 15%; junction temp <= 80 C; TEE attestation required for confidential L4/L5 |
| **AMD** | Radeon RX 7900 XTX / PRO W7900, Instinct MI250X, MI300X, MI325X (>= 24 GB VRAM for L4) | ROCm 6.x / HIP | L1–L5 | VRAM headroom >= 15%; junction temp <= 85 C; SEV-SNP optional for confidential hosts |
| **CPU-Only Hosts** | x86_64 / arm64 workstations and cloud pods | CPU / SQLite / Vector index | L1–L3 only | L4/L5 consolidation jobs MUST NOT be scheduled on CPU-only hosts |

#### 7.2 Event-Driven Zero-Polling GPU Scheduling

Background learning workers (L3 offline indexing, L4 sparse consolidation, L5 bounded simulation) MUST operate strictly via **event-driven, zero-polling scheduling**:

- **Zero busy-wait polling**: Schedulers MUST NOT run periodic tight-loop GPU utilization polls (`nvidia-smi` / `ioreg` loops). Instead, workers MUST block on OS/driver/runtime kernel events:
  - **Apple Silicon**: IOKit power-source notifications (`IOPSNotificationCreateRunLoopSource`), `NSProcessInfoThermalStateDidChangeNotification`, and HID/display idle-state transitions.
  - **NVIDIA**: NVML event sets (`nvmlEventSetWait_v2`) for thermal/clock/power changes plus Hanzo Engine inference-queue drain notifications over Unix domain sockets / ZAP.
  - **AMD**: ROCm SMI / KFD event notifications plus Hanzo Engine queue-drain events.
- **Interactive preemption SLA**: Whenever an interactive inference request arrives at Hanzo Engine, any active background consolidation job MUST checkpoint its current micro-step and yield GPU command queues within **25 ms** at the 99th percentile.
- **Hard budget enforcement**: Every consolidation job MUST strictly respect the tenant's `idle_compute_budget` (`max_gpu_percent`, `max_idle_minutes_per_day`, `require_ac_power`, `min_idle_seconds`). Reaching any budget limit MUST cleanly suspend execution without partial weight corruption.

#### 7.3 Placement of model evaluations

A benchmark declares its host architecture, accelerator backend, memory budget
and any required checkpoint, configuration, weight and adapter digests. From
the opted-in pool the scheduler MUST choose a single available compatible
worker and retain one activity identity across placement retries. Missing
telemetry cannot count as spare memory. A worker MUST recheck its engine
identity and capacity before running. A scheduling match alone supplies no
scientific evidence.

## Rationale

Separating learning into five explicit levels prevents the conflation of cheap, reversible context updates (L1–L3) with expensive, high-blast-radius parameter updates (L4–L5). Making L2/L3 model-agnostic while encapsulating L4 adapters inside `.hmempkg` containers ensures users own their accumulated knowledge even when upgrading base Zen models or switching hardware vendors.

Enforcing the Immutable Safety Boundary at the authenticated control-plane middleware layer — rather than relying on model prompts or cooperative worker conventions — guarantees defense-in-depth: even a compromised or reward-hacking experimental model possesses zero cryptographic or API path to expand its own consent, permissions, compute budget, or promotion gates.

Finally, event-driven zero-polling GPU scheduling eliminates background power waste on developer laptops while protecting interactive latency on shared workstations and datacenter nodes.

## Security Considerations

If this standard is implemented incorrectly, an attacker or misbehaving experimental model could achieve the following impacts:

- **Privilege escalation & self-modification**: If `PUT /v1/learning/policy`, `POST /v1/learning/checkpoints/rollback`, or `DELETE /v1/learning/reset` fail to enforce signed human owner/org-admin verification or fail to strip/reject experimental-model actor markers, an autonomous model could enable `rsi_1_0` / `rsi_2_0`, inflate its compute budget, or disable consent checks. Implementations MUST fail closed (`403 Forbidden`) whenever principal attestation, human kind (`principal.Person`), or owner/admin role cannot be verified.
- **Cross-tenant memory poisoning or exfiltration**: If tenant org identifiers are read from request payloads instead of the validated IAM principal (HIP-0519), or if `.hmempkg` AEAD AAD omits `org` and `scope`, one tenant could read or inject skills into another tenant's learning state. Per-org physical databases and AAD-bound AEAD encryption eliminate this vector.
- **Unverified skill injection**: Accepting skills without a validated SHA-256 `verification_proof_hash` allows prompt-injection payloads to persist indefinitely across sessions. Strict proof-hash validation and Kai conflict invalidation bound persistent skill trust.
- **Checkpoint tampering & downgrade**: Without monotonic version chaining and `manifest_sha256` + AEAD tag verification before rollback, an attacker with object-storage access could substitute a corrupted or downgraded checkpoint. Verifying both content hashes and AEAD tags prior to atomic transaction commit prevents undetected tampering.
- **Evaluator contamination (reward hacking)**: If L4/L5 training loops share weights, mutable filesystems, or credentials with the Gate 2/3 qualification evaluators, candidates could overfit or alter the grader. Qualification evaluators MUST execute in separate trust domains with read-only pinned test corpora.

## References

- HIP-0005 — Post-Quantum Security for AI Infrastructure
- HIP-0006 — Per-User Fine-Tuning Architecture for Personalized AI
- HIP-0026 — Identity & Access Management Standard
- HIP-0027 — Secrets Management Standard
- HIP-0039 — Zen Model Architecture
- HIP-0043 — Hanzo Engine — LLM Inference Engine Standard
- HIP-0063 — Feature Flags & Experimentation Standard
- HIP-0106 — Cloud — Unified Hanzo Binary
- HIP-0118 — SuperAdmin & Tenant Isolation Model
- HIP-0129 — Eval — The Judgment Plane
- HIP-0200 — Responsible AI Principles and Commitments
- HIP-0210 — Safety Evaluation Framework
- HIP-0519 — One Identity Boundary

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
