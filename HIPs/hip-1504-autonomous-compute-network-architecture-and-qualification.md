---
hip: 1504
title: "Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified ReceiptEnvelopeV1, Universal hanzod Roles, and Qualification Matrix"
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-27
requires: HIP-0001, HIP-0020, HIP-0085, HIP-1146, HIP-1341, HIP-1479, HIP-1482, HIP-1484, HIP-1486, HIP-1498, HIP-1501, HIP-1502
---

# HIP-1504: Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified ReceiptEnvelopeV1, Universal hanzod Roles, and Qualification Matrix

## Abstract

This specification defines the end-to-end **Autonomous Compute Network Architecture** unifying Hanzo Cloud's mutable control-plane state, verifiable multi-workload compute accounting, universal node capabilities, release qualification gates, and open model lineage governance across six normative contracts:

1. **Single Authoritative Writer per Mutable Cloud Resource (§1):** Exclusive Quasar leases and monotonically increasing `uint64` fencing tokens over Pure-PQ binary ZAP (`:9999` / UDS) governing every mutable Cloud SQL domain (`reservations`, `fleet`, `gpu_queue`, `placement`, `billing`), with an explicit zero-downtime migration path retiring legacy unfenced writers and redundant locks.
2. **Unified `ReceiptEnvelopeV1` Across All 16 Workload Types (§2):** One canonical FIPS 204 `ML-DSA-65` signed compute receipt envelope backed by a crash-safe `fsync` binary outbox, strict `receipt_id` idempotency, and deterministic replay into O11y, A-chain (`achain/poai-v1`), and Hanzo Network L1 (`eip155:36963`, `0x50` PQ settlement).
3. **Universal `hanzod` Node Architecture (§3):** One unified `hanzod` daemon binary per physical host organizing all **14 canonical infrastructure and compute roles**, stable hardware qualification state, and runtime capability discovery via `GET /v1/node/capabilities`.
4. **20 Non-Negotiable Acceptance Criteria (§4):** Binary pass/fail release gates (`AC-01` through `AC-20`) spanning Quasar fencing, `hanzo-vm` ONLY isolation (`hanzoai/vm` `v2.2.15`, `RuntimeClass/vm` -> `handler: hanzo-vm`, pure-Rust `hanzo-container` CRI), ZAP-native transport, Pure-PQ TLS 1.3, `ReceiptEnvelopeV1`, finalized L1 settlement, native multi-chain (`Q`, `B`, `M`/`T`, `F`, `Z`, `A`), entity/supply custody (`2T` hard cap, `VEST_4Y`, `VEST_100Y`), and OSS hygiene.
5. **25-Case Failure and Recovery Qualification Matrix (§5):** Deterministic fault-injection and recovery suite (`FR-01` through `FR-25`) required before advancing autonomous compute settlement and cluster cutovers to production.
6. **Canonical `/v1/zoo` Intelligence Research OS (Hanzo Zoo) vs. Zoo Network (§6):** Cycle-safe DAG taxonomy, family/goal/experiment APIs (`hanzo.app/zoo`, `zen-zoo.hanzo.app`, `/v1/zoo`, `hanzo zoo`, MCP `zoo`, `hanzo.zoo`) operating across **Private**, **Federated**, and **Open** modes over the **Hanzo Science Ledger** as single experimental record, enforcing **derived G1–G12 paired-format release certification** (writers MUST NEVER assert `certified: true` directly), strictly private **Zen 8** research isolation, fail-closed public redaction, decontamination tracking, and clean separation from **Zoo Network** (`zoo.network`, `zips.zoo.ngo`, `zoo.vote`, `ZIP-0410`, `ZIP-0423`) open research commons and rewards. See [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) for the coupled Recursive Software Factory specification.

## Motivation

Individual layers of the Hanzo compute stack are specified across [HIP-1146](./hip-1146-sandbox-compute-primitive.md) (`hanzo-vm` microVMs), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) (Quasar HA and PoAI receipts), [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) (multi-client interoperability and native chain suite), [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md) (`hanzod` supervision), [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) (unified binary ZAP transport), and [HIP-1502](./hip-1502-decentralized-zap-native-quasar-cloud.md) (decentralized Quasar Cloud seams). Operating an autonomous, multi-operator compute network at scale still requires four cross-cutting contracts in one place:

1. **Eliminating concurrent Cloud SQL writers:** Running multi-replica Cloud API pods that mutate `reservations`, `fleet`, `gpu_queue`, `placement`, and `billing` concurrently without exclusive Quasar leases and fencing tokens permits double-booked GPUs, stale placement overwrites, and duplicate billing debits during failover.
2. **Unifying compute accounting beyond LLM tokens:** Autonomous compute spans inference, embeddings, multimodal/audio/media generation, SFT/RL training, evaluations, `hanzo-vm` sandboxes, CI builds, agent workflows, browser automation, STARK proving, FHE compute, and light-verifier audits. Emitting ad-hoc receipts per subsystem breaks replay protection and A-chain settlement.
3. **Standardizing universal node introspection:** Operators, schedulers, and automated qualification runners need one canonical `GET /v1/node/capabilities` contract exposing which of the 14 `hanzod` roles a host is qualified and authorized to serve.
4. **Preventing premature production claims:** Separating locked architectural invariants from unverified runtime cutovers requires an explicit, numbered acceptance checklist (`AC-01..AC-20`) and chaos matrix (`FR-01..FR-25`) where every gate remains **OPEN** until automated receipts close it.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Single Authoritative Writer per Mutable Cloud Resource

Every mutable Cloud control-plane resource domain MUST be owned by at most **one authoritative writer** at any instant, coordinated exclusively through **Quasar Pure-PQ binary ZAP (`:9999` / UDS)** ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §1, [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §2). Redundant `etcd`, ZooKeeper, Raft, or Redis/Sentinel distributed locks are **FORBIDDEN**; the `:2379` `hanzoai/kine` shim serves upstream K3s compatibility strictly until its last consumer migrates and MUST NOT be used by Cloud services.

#### 1.1 Fenced Cloud SQL Mutable Resource Domains

| Resource Domain | Quasar Lease Key (`DomainCloud = 0x48410001`) | Authoritative Mutable State | Mandatory Fencing Predicate |
|---|---|---|---|
| **`reservations`** | `cloud/writer/reservations` | GPU/CPU/microVM capacity reservations, TTL expiry, and claim state | Every `INSERT`/`UPDATE`/`DELETE` checks `fencing_epoch <= $epoch` and stamps `fencing_epoch = $epoch` |
| **`fleet`** | `cloud/writer/fleet` | Node registration, health transitions, drain/cordon state, and capability snapshots | Rejects stale-epoch heartbeat or state overwrites with `ERR_STALE_EPOCH` (`409 Conflict`) |
| **`gpu_queue`** | `cloud/writer/gpu_queue` | GPU job admission, lease assignment, preemption, and retry watermarks | Single-writer dispatch eliminates double-leased accelerators across replica failovers |
| **`placement`** | `cloud/writer/placement` | Pod/microVM/workload placement decisions, affinity bindings, and rebalance moves | Monotonic placement epoch prevents competing schedulers from issuing divergent bindings |
| **`billing`** | `cloud/writer/billing` | Usage debits, escrow holds/refunds, invoice finalization, and settlement ledger pointers | Combines monotonic `fencing_epoch` with strict `(org_id, idempotency_key)` uniqueness |

#### 1.2 Lease Acquisition, Renewal, and Fail-Closed Rules

1. **Exclusive lease & monotonic epoch**: A Cloud replica MUST acquire an exclusive Quasar lease (`lease_ttl_ms` default `10000`, `renew_interval_ms <= lease_ttl_ms / 3`, clock-skew margin $\Delta_{\text{skew}} \ge 500$ ms per [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §1.3) for each resource domain it mutates. Every new grant increments `fencing_epoch: uint64` strictly monotonically and persists the high-water mark to durable storage before acknowledging.
2. **Database-enforced fencing**: Application-layer checks alone are insufficient. Every fenced SQL table MUST carry a `fencing_epoch BIGINT NOT NULL` guard (plus a domain high-water fence row updated atomically in the same SQL transaction). Any mutation carrying `epoch < stored_high_water_epoch` MUST abort with `ERR_STALE_EPOCH` without mutating state.
3. **Fail-closed on quorum or lease loss**: If Quasar `:9999` quorum is lost or lease renewal fails before `local_deadline`, the writer MUST immediately stop accepting mutations for that domain and return `503 Service Unavailable` (or ZAP `StatusUnavailable`); silent fallback to unfenced SQL writes is **FORBIDDEN**.
4. **Stateless read/proxy replicas**: Non-leader Cloud replicas MUST serve read-only queries locally (where freshness permits) and forward domain mutations over native binary ZAP (`/v1/zap`) to the active lease holder without holding conflicting write locks.

#### 1.3 Phased Cloud SQL Migration Path

Migrating existing Cloud SQL domains (`reservations`, `fleet`, `gpu_queue`, `placement`, `billing`) onto Quasar exclusive writers MUST execute in four verifiable phases without downtime or split-brain:

| Phase | Gate & Behavior | Rollback Safety |
|---|---|---|
| **Phase 0: Schema & Shadow Lease** | Add `fencing_epoch` columns and `ha_domain_fences` table; acquire Quasar `:9999` leases in shadow mode and emit mismatch telemetry on concurrent writers | Zero behavioral change to live traffic |
| **Phase 1: Dual-Checked Fencing** | Route all domain writes through the lease holder over binary ZAP; SQL transactions validate `fencing_epoch >= high_water` and log/alert any legacy bypass attempt | Instant feature-flag revert if shadow mismatches remain non-zero |
| **Phase 2: Enforced Single-Writer Gate** | Reject any unfenced or stale-epoch SQL mutation (`ERR_STALE_EPOCH`); execute chaos drill (`FR-06`..`FR-10`) verifying zero double-bookings and zero duplicate debits | Bounded rollback only prior to legacy lock removal |
| **Phase 3: Legacy Lock Deletion** | Remove all legacy application mutexes, advisory DB lock loops, and Redis lock code paths; verify static CI scan reports zero competing lock implementations | Final steady state (`AC-02` closed) |

*Current Status:* **Open Qualification Gate** — schema/fencing architecture is locked; live production cutover across all five domains remains open until Phase 2–3 drills (`FR-06`..`FR-10`) pass with reproducible receipts.

### 2. Unified `ReceiptEnvelopeV1` Across All 16 Workload Types

Every billable, verifiable, or PoAI-eligible unit of autonomous compute executed on a Hanzo node MUST emit one canonical **`ReceiptEnvelopeV1`** carrying a **NIST FIPS 204 `ML-DSA-65`** signature over the canonical binary/hash preimage compatible with `hanzo-receipt-v1` ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.1). Unsigned, classical (`Ed25519`/`ECDSA`/`RSA`), or non-v1 envelopes MUST be rejected unconditionally across Cloud, O11y, `hanzod`, and A-chain (`achain/poai-v1`).

#### 2.1 Canonical `ReceiptEnvelopeV1` Wire Contract

```text
ReceiptEnvelopeV1 {
    version           : uint32    // MUST equal 1
    sig_alg           : string    // MUST equal "ml-dsa-65" (FIPS 204)
    receipt_id        : string    // "rcpt-" + payload_sha256[:16] (immutable idempotency key)
    node_id           : string    // "node-" + hex(sha256(ml_dsa_65_pubkey)[:8])
    public_key_b64    : string    // Base64 of 1,952-byte FIPS 204 ML-DSA-65 public key
    network           : string    // e.g. "hanzo/mainnet", "hanzo/testnet"
    workload_type     : uint16    // Canonical enum 1..16 (§2.2)
    workload_id       : string    // Deterministic op/job identifier (1..128 bytes)
    schema_or_model   : string    // Approved model ID or zip.Op identifier (1..256 bytes)
    artifact_sha256   : string    // 64-hex SHA-256 of model weights, OCI/SquashFS image, or SchemaHash
    input_units       : uint64    // Input tokens, bytes, or primary work input units
    output_units      : uint64    // Output tokens, bytes, proofs, or primary work output units
    compute_ms        : uint64    // Measured monotonic wall-clock compute duration (>= 1)
    fencing_epoch     : uint64    // Active Quasar fencing epoch authorizing execution
    epoch             : uint32    // Emission/accounting epoch index
    issued_at_unix    : int64     // Completion UTC Unix seconds (<= now + 60s)
    nonce             : string    // Per-node durable unique replay nonce (1..128 bytes)
    payload_sha256    : string    // hex(sha256(canonical_preimage))
    signature_b64     : string    // Base64 of 3,309-byte ML-DSA-65 sig over domain || payload_sha256
}
```

Normative delivery, idempotency, and replay invariants:

1. **Crash-safe durable outbox**: Before reporting job completion or dispatching over `/v1/zap` (`MethodNetworkReceiptSubmit = 0x0203`, [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) §3–§4), the emitting runtime MUST persist the binary `ReceiptEnvelopeV1` record to its local `fsync`-backed ZapDB/WAL outbox (zero JSON serialization inside binary ZAP frames).
2. **Strict `receipt_id` idempotency**: Re-submitting a byte-identical `ReceiptEnvelopeV1` with the same `receipt_id` MUST return `200 OK` (`idempotent_duplicate: true`) with zero double-counting or double-billing. Submitting a different payload with a colliding `receipt_id` or duplicate `(node_id, nonce)` MUST fail closed with `409 Conflict` and emit an auditable equivocation record.
3. **Deterministic replay**: After process crash, pod restart, or WAN/L1 partition, the outbox replays unacknowledged envelopes in strict monotonic `(epoch, nonce)` order until verified ACK and finalized L1 settlement (`status == 0x1` and `blockNumber <= finalizedBlockNumber` on `eip155:36963`).
4. **Zero prompt or secret leakage**: `ReceiptEnvelopeV1` MUST carry only cryptographic digests, identifiers, and numeric measurements — never raw prompts, completions, tenant files, or credentials.

#### 2.2 Canonical 16 Workload Types

Every `ReceiptEnvelopeV1` MUST declare one `workload_type` from the closed 16-entry registry below:

| Code | Canonical `workload_type` | Primary Execution Plane | Measured Work Units (`input_units` / `output_units`) |
|---:|---|---|---|
| `1` | `llm_inference` | `hanzo-engine` (`zen`, `enso`, `kai`, `satori`) | Prompt tokens / completion tokens |
| `2` | `embedding` | `hanzo-engine` embedding runtime | Input tokens / emitted vectors |
| `3` | `multimodal_vision` | `hanzo-engine` VLM / OCR runtime | Input image/frame tiles + tokens / output tokens |
| `4` | `audio_speech` | `hanzo-engine` STT / TTS runtime | Audio ms or input chars / output tokens or audio ms |
| `5` | `media_generation` | Creative generation runtime (`image`, `video`, `audio`) | Prompt/conditioning units / generated frames or seconds |
| `6` | `training_sft` | Supervised fine-tuning / LoRA / QLoRA worker | Training tokens processed / verified checkpoint step units |
| `7` | `training_rl` | Post-training alignment (`RLHF`, `DPO`, `GRPO`) worker | Rollout trajectory tokens / verified policy update steps |
| `8` | `evaluation_benchmark` | Deterministic model & safety harness | Evaluated items / verified rubric scores |
| `9` | `sandbox_exec` | `hanzo-vm` (`RuntimeClass/vm`) ephemeral exec/function | Request payload bytes / vCPU-ms & output bytes |
| `10` | `sandbox_dev` | `hanzo-vm` (`RuntimeClass/vm`) persistent dev workspace | Active lease seconds / Disk I/O & vCPU-ms |
| `11` | `ci_build` | `hanzo-vm` (`RuntimeClass/vm`) ephemeral CI runner | Source/layer bytes / verified artifact digest count |
| `12` | `agent_workflow` | Durable multi-step `hanzoai/tasks` / MCP workflow | Dispatched tool/step invocations / committed state transitions |
| `13` | `browser_computer` | Isolated `hanzo-vm` browser & computer-use session | Action/frame steps / verified DOM/screen completions |
| `14` | `zk_proving` | Post-quantum STARK prover (`zchain/stark-pq-v1`, zero Groth16) | Circuit constraints / verified STARK proof bytes |
| `15` | `fhe_compute` | Homomorphic execution worker (`fchain/fhe-v1`) | Ciphertext ops / verified encrypted outputs |
| `16` | `verification_audit` | Light-verifier PoAI sampling & [HIP-0095](./hip-0095-qos-challenge-system.md) QoS audit | Sampled receipts/challenges / verified attestations |

### 3. Universal `hanzod` Node Architecture (14 Roles & `GET /v1/node/capabilities`)

Every physical host in the autonomous compute network runs **one unified `hanzod` binary** (`hanzoai/node`, brandable via `HANZO_BRAND={hanzo,lux,zoo}`, supervising bare-metal child `hanzo-engine` per [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)).

#### 3.1 The 14 Canonical `hanzod` Node Roles

A node activates only the subset of roles for which its hardware, keys, and local subsystem binaries pass deterministic qualification:

| # | Role ID | Responsibility | Qualification Prerequisite |
|---:|---|---|---|
| `1` | `quasar_voter` | Domain 1 Pure-PQ Quasar HA (`:9999` / UDS) voter & lease authority | Non-volatile `fsync` ZapDB WAL + Pure-PQ `ML-DSA-65` voter cert |
| `2` | `chain_validator` | Domain 2 BFT chain validator (`Lux`/`Hanzo`/`Zoo`, `HANZO_CHAIN_MULTI=1`) | Independent failure domain + pinned genesis digests + HWM WAL |
| `3` | `chain_rpc` | Native multi-chain (`Q`, `B`, `M`/`T`, `F`, `Z`, `A`) & EVM RPC gateway | Synced head parity + `GET /v1/chains` declared registry |
| `4` | `vm_host` | `hanzo-vm` (`v2.2.15`) + pure-Rust `hanzo-container` CRI (`RuntimeClass/vm`) | Native hypervisor (`KVM`/`Virtualization.framework`/`WHPX`) + `ZAP1` + `vm-measure` |
| `5` | `inference_engine` | Supervised bare-metal child `hanzo-engine` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)) | Verified binary SHA-256 + signed model weights + healthy `/v1/learning/identity` |
| `6` | `training_worker` | GPU/accelerator SFT & RL training worker | Qualified accelerator memory/thermal check + lease isolation |
| `7` | `storage_s3` | `hanzoai/s3` replicated object storage volume/gateway | Failure-domain label + conditional CAS (`If-None-Match: *`) |
| `8` | `storage_disk` | `hanzoai/disk` ([HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md)) fenced object-backed Disk server | Active Quasar lease + `fsync` barrier verification |
| `9` | `storage_sql` | `hanzoai/sql` fenced relational primary/replica | Authenticated `pg_is_in_recovery()` probe + arch-safe replication |
| `10` | `storage_kv` | `hanzoai/kv` fenced key-value primary/replica | Authenticated `ROLE` probe + AOF durability |
| `11` | `storage_datastore` | `hanzoai/datastore` columnar OLAP + `LP-0400` Keeper over Quasar | Active Quasar `:9999` session + zero NuRaft/ZooKeeper |
| `12` | `ingress_edge` | `hanzoai/ingress` `quasarHA` L4/L7 routing & Tier-2 PQ TLS edge | `TLS 1.3` + `X25519MLKEM768`/`MLKEM1024`, zero `P-256`, zero `api-retry` on `/v1/zap` |
| `13` | `zt_router` | `hanzozt/zt` zero-trust overlay router/controller | Valid Pure-PQ `hanzo-ca` identity + Quasar `DomainZT` authority |
| `14` | `o11y_verifier` | Unprivileged `hanzo-o11y` ([HIP-1499](./hip-1499-unprivileged-native-rust-hanzo-o11y-over-pure-pq-zap.md)) & stateless light-verifier | `ReceiptEnvelopeV1` verifier + `<= 256 MiB` light-verifier budget |

#### 3.2 Stable Hardware Qualification & `GET /v1/node/capabilities`

Every `hanzod` instance MUST expose **`GET /v1/node/capabilities`** (and its binary ZAP equivalent) returning a deterministic, read-only capability manifest:

```json
{
  "schema_version": 1,
  "node_id": "node-0123456789abcdef",
  "did": "did:hanzo:node-0123456789abcdef",
  "ml_dsa_65_pubkey_sha256": "<64-hex>",
  "hanzod_version": "0.6.6",
  "hardware": {
    "os": "linux",
    "arch": "arm64",
    "cpu_cores": 20,
    "memory_mib": 131072,
    "storage_nvme_gib": 3840,
    "accelerators": [
      {"vendor": "nvidia", "model": "GB10", "vram_mib": 131072, "driver_verified": true}
    ],
    "hypervisor": "linux-kvm",
    "hanzo_vm_version": "2.2.15",
    "confidential_io_level": "public"
  },
  "qualification": {
    "state": "qualified",
    "qualified_at_unix": 1798329600,
    "receipt_sha256": "<64-hex>",
    "degraded_reasons": []
  },
  "roles": {
    "quasar_voter": {"enabled": true, "qualified": true, "endpoint": "zap://chain.zt"},
    "vm_host": {"enabled": true, "qualified": true, "runtime_class": "vm", "handler": "hanzo-vm"}
  }
}
```

Normative qualification rules:

1. **Stable hardware fingerprinting**: Hardware qualification MUST bind CPU/arch, memory, NVMe health, native hypervisor probe (`/dev/kvm`, Virtualization.framework, or WHPX), accelerator driver health, and `LP-5626` `ConfidentialIOLevel` into a deterministic `receipt_sha256`.
2. **Fail-closed role admission**: Any role whose prerequisite check fails or degrades (e.g., hypervisor unavailable, GPU Xid/ECC fault, WAL disk full, or expired TEE quote) MUST immediately transition `roles.<role>.qualified = false`, cease advertising that role to Cloud `placement`, and drain new leases without disturbing unaffected roles.
3. **Zero credential leakage**: `GET /v1/node/capabilities` MUST NOT return private keys, bearer tokens, upstream RPC provider URLs, or internal RFC 1918 secret credentials.

### 4. The 20 Non-Negotiable Acceptance Criteria (`AC-01` – `AC-20`)

The autonomous compute network is **NOT production-qualified** until all 20 binary acceptance criteria below pass with reproducible, independently archived verification receipts. Every criterion below is a **locked architectural requirement**; unverified criteria MUST be reported as **OPEN** until closed by automated evidence.

| ID | Criterion | Normative Verification Requirement |
|---:|---|---|
| **AC-01** | **Single Quasar Coordination Authority (`:9999` / UDS)** | All cluster planes coordinate solely via Quasar Pure-PQ ZAP (`:9999` / UDS); zero standalone `etcd`, ZooKeeper, NuRaft, HashiCorp Raft, or Redis/Sentinel locks; `:2379` (`hanzoai/kine`) strictly confined to K3s compatibility until last consumer migrates. |
| **AC-02** | **Authoritative Cloud SQL Writers (`5` Domains)** | `reservations`, `fleet`, `gpu_queue`, `placement`, and `billing` enforce exclusive Quasar leases + monotonic `fencing_epoch` SQL predicates with zero split-brain writes (`§1`). |
| **AC-03** | **Zero-Split-Brain Quorum Loss Fail-Closed** | Minority partition and cluster-wide quorum loss halt all fenced writes before `local_deadline` and return `503`; zero divergent commits after partition heal ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §1.5). |
| **AC-04** | **Two Consensus Domains Strictly Decoupled** | Domain 1 Local Quasar HA (`:9999` / UDS) stays live during WAN/L1 outage while Domain 2 Hanzo Network L1 (`36963`) enforces $n = 3f+1 \ge 4$ independent failure domains ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §2). |
| **AC-05** | **`hanzo-vm` ONLY MicroVM Isolation (`v2.2.15`)** | 100% of untrusted sandboxes, CI builds, runners, and functions run on `RuntimeClass/vm` -> `handler: hanzo-vm` via pure-Rust `hanzo-container` CRI replacing `containerd`/`runc`; zero Kata (`kata-clh`, `kata-fc`), `cloud-hypervisor`, `vm-ch`, `virtiofsd`, or `runsc`/gVisor ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2.1). |
| **AC-06** | **Measured Boot, Sealed Checkpoints & `vm-store` WAL** | Every `hanzo-vm` boot records SHA-384 `vm-measure`, mounts immutable SquashFS/EROFS + fresh per-lease `overlayfs`, runs `io_uring` `virtio-blk`, and commits state through `vm-store` crash-safe WAL + Quasar-fenced running generations. |
| **AC-07** | **Unified Binary ZAP Transport & Zero Internal gRPC** | All internal services communicate over native binary ZAP with zero internal gRPC and zero nested JSON inside ZAP frames; clients use one shared `ZapClient` across `/v1/zap`, `/v1/ws` (`permessage-deflate` off), and `/v1/sse` ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)). |
| **AC-08** | **Two-Tier Pure-PQ TLS 1.3 (Zero `P-256` / `TLS 1.2`)** | Tier 1 internal links enforce `TLS 1.3 + MLKEM1024 + ML-DSA-65/87`; Tier 2 public edges enforce `TLS 1.3 + X25519MLKEM768/MLKEM1024`; zero NIST P-curves and zero `TLS 1.2` ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1). |
| **AC-09** | **Native ZapDB Storage (Zero `bbolt` at Runtime)** | All first-party embedded Go KV paths run `luxdao/zapdb`; static scan finds zero runtime imports of `bbolt`, `boltdb`, or `raft-boltdb` ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §3). |
| **AC-10** | **Unified `ReceiptEnvelopeV1` Across All 16 Workloads** | All 16 workload types (`§2.2`) emit canonical FIPS 204 `ML-DSA-65` signed `ReceiptEnvelopeV1` records; classical (`Ed25519`/`ECDSA`), unsigned, and non-v1 receipts are unconditionally rejected. |
| **AC-11** | **Crash-Safe Outbox & Strict `receipt_id` Idempotency** | Killing or saturating emitters/dispatchers drops zero binary outbox entries; identical `receipt_id` retries return `200` without double-counting; conflicting payload on duplicate `receipt_id` or `(node_id, nonce)` returns `409`. |
| **AC-12** | **Verified L1 Finality & Canonical `0x50` PQ EVM Lane** | Settlements mark `confirmed` ONLY after `receipt.status == 0x1` AND `blockNumber <= finalizedBlockNumber` on `36963`; Go (`0x42` -> `0x50`), Rust, and C++ converge on canonical `0x50` (`keccak256`, context `"lux-evm-pq-tx-v1"`, [HIP-0085](./hip-0085-wallet-pq-account-type.md) sender derivation per [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) §2.5). |
| **AC-13** | **Cryptographic Fault-Proof-Only Slashing** | `MinerStakeRegistry` slashes stake exclusively on verified cryptographic fault proofs (equivocation, invalid Merkle proof, or verified [HIP-0095](./hip-0095-qos-challenge-system.md) QoS failure); WAN partition or transient timeout causes zero slashing. |
| **AC-14** | **Equal-Footing Operator Parity** | Hanzo production nodes and external/community operator nodes traverse identical `/v1/zap`, `ReceiptEnvelopeV1`, O11y verification, A-chain attestation, and `36963` settlement paths with zero privileged bypasses ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.6). |
| **AC-15** | **Live Native Multi-Chain Suite & Discovery** | `Q` (`qchain/lp-4015-v1`), `B` (`bchain/warp-v1`), `M`/`T` (`mchain/threshold-v1`), `F` (`fchain/fhe-v1`), `Z` (`zchain/stark-pq-v1`, rejecting Groth16), and `A` (`achain/poai-v1`, `ML-DSA-65`) are discoverable via `GET /v1/chains` ([HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) §2.4). |
| **AC-16** | **Universal `hanzod` 14-Role Qualification & Supervision** | One `hanzod` per host serves `GET /v1/node/capabilities` across all 14 roles (`§3`), isolates child `hanzo-engine` failures from Quasar `:9999` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)), and auto-drains degraded roles. |
| **AC-17** | **Per-Caller Hanzo IAM & Sovereign Registries** | Zero static machine/reader subjects (`forge-reader`, `READER_SUBJECT`, `MACHINE_SUBJECT`); production container images resolve exclusively by digest from `oci.hanzo.ai` and first-party packages publish authoritatively to `pkg.hanzo.ai` ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §4). |
| **AC-18** | **Stateless Cloud Pods & Failover Event Replay** | Cloud pods hold zero sticky local state; `"ZPT1"` session tickets authenticate cross-pod in sub-microsecond and cold pods hydrate `cursor_seq` replay rings from shared binary KV ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) §5–§6). |
| **AC-19** | **Supply, vesting and custody** | Reconcile each proposed `2T` cap in its own native unit. Under Draft HIP-1479, Hanzo would reserve `1T` AI for its DAO (`VEST_100Y`, `HALVING_4Y_ANNUAL_STEP`) and `1T` AI for fair mining, including accepted replay. Verify `AISettle.rewardPerReceipt = 0`, PQ Safe payouts and no separate company allocation. Lux and Zoo each retain `1T` for the respective DAO, `100B` for the respective operating company (`VEST_4Y`, `LINEAR`) and `900B` for public work. Verify governance and custody separately under [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md), [HIP-1502](./hip-1502-decentralized-zap-native-quasar-cloud.md) and [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md). |
| **AC-20** | **25-Case Failure/Recovery Matrix, Native Harnesses & OSS Hygiene Gate** | All 25 fault-injection cases (`FR-01`..`FR-25`, `§5`) pass deterministically on reproducible hardware using native code builds and native test harnesses (Rust/Go/native embedded browser — zero Jest/Playwright JS test harness bloat; §4.1, [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) §5), and public OSS repositories contain zero private-org dependencies, hardcoded RFC 1918 LAN IPs, or embedded secrets. |

#### 4.1 Native Code Builds and Zero-Bloat Verification Harnesses

All autonomous compute, CI (`ci_build`), browser (`browser_computer`), and release qualification runs MUST execute with **native code builds and native test harnesses** — Rust (`cargo test`), Go (`go test`), and native embedded browser execution (`@hanzo/browser` / native CDP inside `hanzo-vm`) — with **zero Jest, Playwright, Puppeteer, or heavyweight JavaScript test harness bloat** (see also [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) §5).

### 5. The 25-Case Failure and Recovery Qualification Matrix (`FR-01` – `FR-25`)

Every release candidate MUST execute and archive pass/fail artifacts for all 25 deterministic fault-injection cases across five failure domains before production promotion:

#### 5.1 Domain A — Quasar Quorum & Fencing Faults (`FR-01` – `FR-05`)

| Case | Injected Fault | Required Deterministic Outcome |
|---|---|---|
| **FR-01** | `SIGKILL` active Quasar `:9999` leader under live load | Remaining majority elects new leader, advances `epoch` monotonically, drains superseded RW connections via `hanzoai/ingress` with zero lost committed writes. |
| **FR-02** | Isolate former primary into minority partition ("zombie writer") | Isolated primary steps down before `local_deadline`; any late write carrying old `epoch` fails with `ERR_STALE_EPOCH`. |
| **FR-03** | Drop majority of Quasar voters (cluster-wide quorum loss) | All fenced writers halt mutations and fail closed (`503`); zero uncoordinated local promotions occur; clean resume upon quorum restoration. |
| **FR-04** | Inject host clock skew exceeding $\Delta_{\text{skew}}$ on active lease holder | Drift monitor triggers voluntary step-down; new primary acquires `epoch + 1` only after consensus-verified expiry. |
| **FR-05** | Crash & restart voter mid-term after casting vote | Persisted ZapDB WAL prevents double-voting in `current_term` and preserves non-regressing `high_water_epochs`. |

#### 5.2 Domain B — Cloud Authoritative Writer & SQL Migration Faults (`FR-06` – `FR-10`)

| Case | Injected Fault | Required Deterministic Outcome |
|---|---|---|
| **FR-06** | Concurrent multi-pod `reservations` race for last GPU slot | Exclusive Quasar lease + `fencing_epoch` SQL predicate guarantees strictly one reservation succeeds; zero double-booking. |
| **FR-07** | Kill `fleet` writer pod mid-node-drain transition | Successor acquires `epoch + 1`, reconciles drain state cleanly; stale pod replay fails with `ERR_STALE_EPOCH`. |
| **FR-08** | Crash `gpu_queue` dispatcher immediately after lease commit | Restarting successor reconciles durable queue state with zero duplicate accelerator assignment and zero lost queued jobs. |
| **FR-09** | Partition `placement` leader during autoscaling wave | Partitioned leader fails closed (`503`); new leader continues placement at `epoch + 1` with zero conflicting pod bindings. |
| **FR-10** | Network retry storm & leader failover during `billing` debit | `(org_id, idempotency_key)` + `fencing_epoch` guard executes exactly one ledger debit; retries return deterministic idempotent outcome. |

#### 5.3 Domain C — `hanzo-vm` & `vm-store` Runtime Faults (`FR-11` – `FR-15`)

| Case | Injected Fault | Required Deterministic Outcome |
|---|---|---|
| **FR-11** | `SIGKILL` `hanzo-vm` / `hanzo-container` mid-`vm-store` WAL write | Crash-safe WAL replays to last consistent generation on restart; partial torn record is discarded cleanly without corrupting running generations. |
| **FR-12** | Six-way concurrent checkpoint restore race against native S3 | Conditional `If-None-Match: *` + Quasar fencing yields strictly **1 winner**; all 5 stale-generation contenders fail closed cleanly. |
| **FR-13** | Flip 1 bit in SquashFS/EROFS base rootfs or kernel image | `vm-measure` SHA-384 boot check fails closed before guest workload launch or KMS secret release. |
| **FR-14** | Tamper ciphertext/tag or truncate AES-256-GCM sealed checkpoint | Restore aborts prior to vCPU thaw with authentication error; zero partial state admitted to guest memory. |
| **FR-15** | Concurrent multi-tenant `hanzo-vm` pods probe cross-guest vsock, memory, host devices & egress | `100%` of cross-tenant vsock, memory, host-device, and default-deny egress probes fail; `CapEff=0`, `NoNewPrivs=1`, zero Kata/`runc` fallback. |

#### 5.4 Domain D — `ReceiptEnvelopeV1`, Outbox & L1 Settlement Faults (`FR-16` – `FR-20`)

| Case | Injected Fault | Required Deterministic Outcome |
|---|---|---|
| **FR-16** | `SIGKILL` anchor dispatcher during saturated outbox flush | `fsync` binary outbox drops **zero** `ReceiptEnvelopeV1` records; restart replays in deterministic `(epoch, nonce)` order to completion. |
| **FR-17** | Sever WAN / `eip155:36963` L1 RPC connectivity for 30 minutes | Local Quasar HA (`:9999` / UDS) and local compute stay live; receipts spool in durable outbox; **zero stake slashing** occurs; full settlement catches up on reconnect. |
| **FR-18** | Replay identical `ReceiptEnvelopeV1` vs. conflicting payload on same `receipt_id` | Identical replay returns `200 OK` (`idempotent_duplicate: true`, zero double-mint); mutated payload returns `409 Conflict` and triggers equivocation alert. |
| **FR-19** | Submit L1 settlement tx that reverts on-chain (`receipt.status == 0x0`) | Dispatcher refuses to mark settlement `confirmed`, records failed status for deterministic reconciliation, and confirms only on `status == 0x1` at `blockNumber <= finalizedBlockNumber`. |
| **FR-20** | Inject `Ed25519`-signed receipt on `/v1/zap` and classical Groth16 proof on `Z`-chain | Both are rejected unconditionally at ingress/verifier boundaries (`ErrInvalidSignature` / `zchain/stark-pq-v1` Groth16 refusal). |

#### 5.5 Domain E — Universal `hanzod`, Transport & Multi-Chain Faults (`FR-21` – `FR-25`)

| Case | Injected Fault | Required Deterministic Outcome |
|---|---|---|
| **FR-21** | Induce OOM kill / CUDA driver reset inside supervised child `hanzo-engine` | `hanzod` Quasar `:9999` consensus, Kine, and Datastore remain uninterrupted; `hanzo-engine` restarts or rolls back cleanly per [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md) §2. |
| **FR-22** | Block UDP/443 QUIC WebTransport mid-stream on `hanzod` `ZapClient` | Shared `ZapClient` fails over to binary WSS `/v1/ws` (`permessage-deflate` off) and resumes all subscriptions from `cursor_seq` with zero dropped events. |
| **FR-23** | Rolling restart of all Cloud API pods under active subscriber load | New cold pods validate `"ZPT1"` tickets locally, hydrate tenant binary event rings from shared KV, and replay missed `ev.Seq > cursor_seq` deterministically. |
| **FR-24** | Simulate `/dev/kvm` or GPU health fault on multi-role `hanzod` host | `GET /v1/node/capabilities` flips affected role `qualified: false`, drains new placements off degraded role while keeping healthy roles online. |
| **FR-25** | Crash 1 Rust validator and perform live Go -> Rust validator handoff in mixed-client BFT cluster | BFT finality continues across remaining quorum; fenced HWM WAL transfer prevents equivocation (`ERR_DOUBLE_SIGN_HWM_VIOLATION` on stale runtime restart per [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) §5.4). |

### 6. Hanzo Zoo Intelligence Research OS (`/v1/zoo`) and Zoo Network Alignment

Autonomous training (`training_sft`, `training_rl`), evaluation (`evaluation_benchmark`), and model stewardship require a deterministic, inspectable research OS connecting root architectures, checkpoints, LoRA adapters, merges, quantized variants, pretraining corpora, decontamination audits, and derived release gates.

- **Hanzo Zoo (Intelligence Research OS):** Surfaced at `hanzo.app/zoo`, `zen-zoo.hanzo.app`, API `/v1/zoo`, CLI `hanzo zoo`, MCP `zoo`, and namespace `hanzo.zoo` (served by `hanzoai/cloud` `apps/zoo`), supporting three explicit research modes — **Private**, **Federated**, and **Open** — over **Hanzo Science Ledger** ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) as the single experimental record. `/v1/zoo` remains strictly separate from `/v1/models` (the runtime inference routing table of enabled open/private/local endpoints in a deployment): `/v1/zoo` never fabricates unrouted `/v1/models` rows, marking live deployment status via `enabled_in_install`.
- **Zoo Network (Open Intelligence Research Network & Commons):** The decentralized open-research commons (`zoo.network`, `zips.zoo.ngo`, `zoo.vote`, chain `200200`) governed by Zoo Labs Foundation DAO with **separate open research rewards** distinct from Hanzo Network compute compensation (`ReceiptEnvelopeV1`, §2) and Hanzo Factory accepted engineering improvement rewards ([HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) §9).
- **Zen 8 Private Research Boundary:** `Zen 8` ([HIP-1491](./hip-1491-zen8-neural-moe.md)) is strictly **Private** research within Hanzo Zoo. It MUST remain excluded from public `/v1/models`, open Zoo Network distribution, and unauthenticated reads (fail-closed redacted on `visibility == "public"`).

#### 6.1 Canonical Taxonomy, Family Management, Updates & Lineage Endpoints

| Endpoint | Query / Path Parameters | Response Contract & Error Semantics |
|---|---|---|
| **`GET /v1/zoo/families`** | `category`, `status`, `q`, `org`, `include_private` | Lists all 16 canonical families (`zen-8`..`zen-1` core generations, generation-prefix-free capability families `zen-agent`, `zen-guard`, `zen-embedding`, `zen-asr`, `zen-image`, plus `satori-jin-kai-enso-sekai`, `zoo`, and `frontier-baselines`) with `root_architectures`, `base_models`, `hf_repos`, `catalog_models`, `gates`, `blockers`, `next_steps`, `governance` (DAO Safe, `NetworkParamsV1`, `zoo.vote` / `hanzo.vote`, ZIP/HIP refs), and `derivation_counts` (`finetune`, `adapter`, `merge`, `quantized`, `verified_runs`). |
| **`GET/PUT /v1/zoo/families/{id}`** | Path `id`; `org`, `include_private`; JSON body on `PUT` | Reads one family plus recent chronological updates (`GET`), or atomically updates family status, gate states, blockers, and next steps persisted in per-org encrypted SQLite (`OrgStore` / `hanzo.ai/cek`) or Postgres (`PUT`). `PUT` MUST fail closed with `403 Forbidden` unless caller is SuperAdmin or target-org member. |
| **`GET/POST /v1/zoo/updates`** | `family_id`, `category`, `limit`, `org`, `include_private` | Lists chronological engineering milestones (`GET`) or posts an authenticated milestone update (`POST`, `403 Forbidden` to unauthorized/cross-org callers). |
| **`GET /v1/zoo/certification`** | `family_id`, `requires_id_prop`, `only_remaining`, `origin_class`, `org`, `include_private` | Audits per-repo and served-SKU provenance classification (`origin_class`), `Gate 2` Propaganda/Neutrality, `Gate 3` Identity/MCP/CLI, `Gate 4` Privacy, `Gate 5` Cyber, `Gate 6` OpenBench, `Gate 8` Infra, `Gate 11` Holdout, `sha256_verified`, and paired `12/12` readiness across all lineup targets, withholding raw internal `origin_detail` unless authorized `include_private=true`. |
| **`GET /v1/zoo/goals`** / **`PUT /v1/zoo/goals/{id}`** | `domain` (`harness` \| `cloud` \| `models`), `track`, `status`, `org`, `include_private`; JSON body on `PUT` | Lists and updates shared cross-stack research goals across Harness, Cloud, and Models backed by per-org encrypted SQLite (`OrgStore`) or Postgres. Public reads withhold private tracks (`private_withheld`) and strip `host_hint`; `PUT` MUST fail closed with `403 Forbidden` to unauthorized callers. |
| **`GET/POST /v1/zoo/experiments`** | `domain`, `goal_id`, `outcome`, `limit`, `org`, `include_private`; JSON body on `POST` | Streams empirical research experiments merged with `apps/research` traces (`GET`) or logs a verified cross-stack experiment (`POST`, `403 Forbidden` to unauthorized callers) while enforcing public `visibility` and `host_hint` redaction. |
| **`GET /v1/zoo/specimens`** | `family_id`, `relation`, `q`, `org`, `include_private` | Lists inspectable checkpoints with weight metadata (`format`, `quantization`, `bits_per_weight`, `shards`, `size_gb`, `hf_repo`), `dataset_tags`, `parameter_count`, `license`, `enabled_in_install`, and upstream/downstream edge summaries. |
| **`GET /v1/zoo/specimens/{id}`** | Path `id` (slug or HF repo ID, URL-unescaped, case-insensitive fallback); `org`, `include_private` | Returns one specimen: `id`, `name`, `family`, `family_id`, `architecture`, `status`, `license`, `parameter_count` (`int64` or explicit `null` when unverified), `active_parameter_count` (MoE or `null`), `parameter_label`, `weights`, `dataset_tags`, `parents`, `derivation_relation` (`root` \| `finetune` \| `adapter` \| `merge` \| `quantized`), `enabled_in_install`, `lineage_policy`, `governance` (including `poai_anchor`), `benchmarks`, `recent_runs`, `shared_memory_banks`, and `visibility`. Returns `404` if unknown or redacted on public read. |
| **`GET /v1/zoo/specimens/{id}/ancestors`** | Path `id`; `org`, `include_private` | Performs cycle-safe upstream BFS traversal (`default depth 16, max 64`) returning `specimen_id`, `visibility`, `ancestors` (`id`, `name`, `kind`: `base_model` \| `merged_parent` \| `pretraining_corpus`, `relation`, `depth`, `direct_parent_of`, `license`, `parameter_count`, `dataset_tags`, `artifact_sha256`), `edges` (`from`, `to`, `relation`, `kind`), `root_base_models`, `pretraining_corpora`, `merged_parents`, `max_depth`, `redacted_count`, and `lineage_summary` (`transitive_licenses`, `license_compatible`, `decontamination_status`, `cycle_detected`, `total_ancestors`). Returns `404` if unknown or redacted. |
| **`GET /v1/zoo/specimens/{id}/descendants`** | Path `id`; optional `relation` (`finetune` \| `adapter` \| `merge` \| `quantized`); `org`, `include_private` | Performs cycle-safe downstream BFS traversal returning `specimen_id`, `relation_filter`, `visibility`, `descendants` (`id`, `name`, `family`, `relation`, `depth`, `parent_id`, `license`, `parameter_count`, `weights`, `dataset_tags`), `edges`, `counts_by_relation` (`finetune`, `adapter`, `merge`, `quantized`), and `total`. Non-empty invalid `relation` MUST fail closed with HTTP `422 Unprocessable Entity`; unknown or redacted root returns `404`. |
| **`GET /v1/zoo/dashboard`** | `text/html; charset=utf-8` | Serves the self-contained interactive dashboard (`Cache-Control: no-store`, strict CSP, zero external script CDNs) unifying all 16 families, the phylogenetic specimen DAG inspector, runtime `/v1/models` vs research `/v1/zoo` separation, 100%-Green Certification Matrix, Shared Science Dashboard (`Harness × Cloud × Models`), live updates feed, and Satori/Runs/Datasets/Chain telemetry. |

#### 6.2 Cycle-Safe Directed DAG & Truthfulness Invariants

1. **Consistent directed edge orientation**: Every `ZooLineageEdge` MUST orient `from` as the upstream parent (`base_model`, `merged_parent`, or `pretraining_corpus`) and `to` as the derived downstream specimen, enabling lossless client-side union of `/ancestors` and `/descendants` subgraphs.
2. **Cycle-safe BFS & diamond merges**: Both `/ancestors` and `/descendants` MUST bound traversal via visited-node sets so cyclic references terminate deterministically in $O(|V| + |E|)$ without infinite loops; `/ancestors` MUST preserve all distinct diamond-merge edges (populating `direct_parent_of` with every direct child and `merged_parents` with every merged branch) and report `lineage_summary.cycle_detected = true` whenever a back-edge exists.
3. **Strict truthfulness & derived G1–G12 paired-format release certification (zero writer-asserted `certified: true`):** Unknown `parameter_count` and `active_parameter_count` MUST serialize as explicit JSON `null`. Weight digests (`artifact_sha256`, `content_sha256`), `size_bytes`, benchmark scores, and `poai_anchor` hashes MUST originate strictly from observed catalog, experiment, or Science Ledger artifacts and MUST NEVER be fabricated. Release certification across **G1–G12 paired formats** (`12/12` readiness on `GET /v1/zoo/certification`) MUST be **derived deterministically** from immutable **Hanzo Science Ledger** verification receipts: API writers (`PUT /v1/zoo/families/{id}`, `POST /v1/zoo/updates`, `POST /v1/zoo/experiments`, `PUT /v1/zoo/goals/{id}`) MUST NEVER accept or persist a caller-asserted `certified: true` field directly and MUST fail closed (reject or strip) any attempt to override derived certification state.

#### 6.3 Privacy, Fail-Closed Redaction, and Decontamination Invariants

1. **Scope authorization (`403` fail-closed)**: All four endpoints MUST enforce organization/SuperAdmin authorization on `include_private=true`, returning `403 Forbidden` to unauthenticated or cross-organization callers.
2. **Fail-closed public redaction**: On public reads (`visibility == "public"`), internal redacted base-model identifiers MUST be excluded from `/families`, stripped from `parents`, `edges`, `ancestors`, `descendants`, and `weights.uri`, and MUST return `404 Not Found` when queried directly on `/specimens/{id}`, `/ancestors`, or `/descendants`. All public prose and URIs MUST pass secret, LAN-IP, internal-hostname, and PII sanitization.
3. **Transitive license & decontamination policy**: Each specimen's `lineage_policy` (`license_compatible`, `decontamination_status`: `verified_clean` \| `flagged` \| `unverified`, `derivation_allowed`) MUST propagate any holdout-leakage or contamination flag across transitive ancestors and enforce open-permissive license compatibility before permitting downstream open derivation.

#### 6.4 Zoo Network Governance and Proof-of-AI Receipt Binding

Public open-commons artifacts graduated from Hanzo Zoo (`Open` mode) onto **Zoo Network** (`zoo.network`, `zips.zoo.ngo`, `zoo.vote`) bind model stewardship directly to live on-chain DAO contracts, Zoo Improvement Proposals (`ZIP-0410` DSO, `ZIP-0423` PoAI verification), and `ReceiptEnvelopeV1` (§2) / [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4 `poai_anchor` receipts, keeping Zoo Network open research rewards strictly separate from Hanzo Network compute compensation and Hanzo Factory engineering improvement rewards ([HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) §9):

| Governance Plane | Chain ID | Voting Portal | Live Contract Anchors |
|---|---|---|---|
| **Zoo Labs Foundation DAO** | `200200` (`zoo/mainnet`) | `https://zoo.vote` | DAO Safe `0x477e95EED743D6f48d72887dFe23c3d1ba70925a`, `NetworkParamsV1` `0xec54363b76a045b1B4ADeec852351372B5FbBf77` |
| **Hanzo Governor** | `36963` (`hanzo/mainnet`) | `https://hanzo.vote` | Protocol governance & PoAI settlement (`HIP-1479`, `HIP-1482`, `HIP-1504`) |
| **Lux DAO** | `96369` (`lux/mainnet`) | `https://lux.vote` | DAO Safe `0x52a11c180d1FC59003F12768e51591F0a5f15CC7`, `NetworkParamsV1` `0x9E93B320372c61b15B2c62051dd210b306E22149` |

## Rationale

- **One architectural synthesis, zero duplication:** Consolidating Cloud authoritative writers, `ReceiptEnvelopeV1`, universal `hanzod` capabilities, the 20 acceptance criteria, and the 25-case chaos matrix into HIP-1504 gives engineering, security, and external operators one authoritative release-gate standard while delegating low-level wire schemas to HIP-1146, HIP-1482, HIP-1484, HIP-1486, HIP-1498, HIP-1501, and HIP-1502.
- **Explicit separation of locked standards vs. open gates:** Marking `status: Draft` and distinguishing locked architectural requirements from open qualification receipts prevents unverified cutovers from being misrepresented as production-proven.

## Security Considerations

- **Split-brain & double-spend mitigation:** Exclusive Quasar leases plus SQL `fencing_epoch` predicates (`§1`), `vm-store` fenced running generations (`AC-06`), and strict `receipt_id` idempotency (`§2.1`) close zombie-writer corruption across Cloud SQL, `hanzo-vm`, and L1 settlement.
- **Post-quantum enforcement end-to-end:** Pure-PQ `TLS 1.3 + MLKEM1024 + ML-DSA-65/87` internally (`AC-08`), FIPS 204 `ML-DSA-65` `ReceiptEnvelopeV1` (`AC-10`), `zchain/stark-pq-v1` Groth16 rejection (`AC-15`), and canonical `0x50` PQ EVM transactions (`AC-12`) eliminate classical downgrade paths.
- **False-slashing prevention:** Explicitly binding `AC-13` and `FR-17` to verifiable cryptographic fault proofs ensures WAN partitions or RPC outages never penalize honest operators.
- **Zero-trust hardware introspection:** Binding `GET /v1/node/capabilities` (`§3.2`) to deterministic qualification digests and revoking role admission on hardware drift prevents degraded or unverified hosts from accepting tenant workloads.

## Conformance

An autonomous compute network deployment conforms to HIP-1504 if and only if:

1. All 20 acceptance criteria (`AC-01` through `AC-20`, §4) have passing, independently verifiable CI or hardware qualification receipts.
2. All 25 failure and recovery drills (`FR-01` through `FR-25`, §5) pass deterministically on target architectures (`linux/arm64`, `linux/amd64`, and declared desktop platforms) with archived logs and zero split-brain, zero dropped outbox receipts, and zero false slashes.
3. Cross-client `0x50` PQ EVM transaction convergence (`Go`, `Rust`, `C++`) passes byte-exact signing and verification vectors per [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) §2.5.

## Backwards Compatibility

- Purely additive coordination, accounting, introspection, and qualification standard over [HIP-1146](./hip-1146-sandbox-compute-primitive.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md), [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md), [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md), [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md), and [HIP-1502](./hip-1502-decentralized-zap-native-quasar-cloud.md).
- Existing Cloud SQL tables migrate smoothly via the four-phase rollout in §1.3 without downtime; `ReceiptEnvelopeV1` extends `hanzo-receipt-v1` without introducing any competing v2 or classical signature lane.

## References

- [HIP-0001: AI Coin — Hanzo Network's Native Currency](./hip-0001-ai-coin-hanzos-native-currency.md)
- [HIP-0020: Blockchain Node Standard](./hip-0020-blockchain-node-standard.md)
- [HIP-0085: Wallet PQ Account Type (ML-DSA-65 native, 48-byte AccountID)](./hip-0085-wallet-pq-account-type.md)
- [HIP-0095: QoS Challenge System](./hip-0095-qos-challenge-system.md)
- [HIP-1146: Sandbox — A Lease on Isolated Compute](./hip-1146-sandbox-compute-primitive.md)
- [HIP-1341: Hanzo CA — Post-Quantum PKI and Workload Identity](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)
- [HIP-1342: Disk — A Filesystem on an Object Store](./hip-1342-disk-a-filesystem-on-an-object-store.md)
- [HIP-1479: Cross-Chain Proof-of-AI Emission and A-Chain Attestation](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)
- [HIP-1482: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)
- [HIP-1484: Joint Multi-Client Protocol Interoperability, VM ABI, and Conformance](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md)
- [HIP-1486: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- [HIP-1498: Zero-Raft Native hanzod Quasar HA and Hot-Swappable Bare-Metal hanzo-engine Supervision](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)
- [HIP-1499: Unprivileged Native Rust hanzo-o11y Telemetry over Pure-PQ ZAP](./hip-1499-unprivileged-native-rust-hanzo-o11y-over-pure-pq-zap.md)
- [HIP-1501: Unified Binary ZAP Engine with /v1/zap, /v1/ws, /v1/sse, /v1/graphql, and /v1/mcp Adapters](./hip-1501-unified-binary-zap-transport-and-event-bus.md)
- [HIP-1502: Decentralized ZAP-Native Quasar Cloud — On-Chain Typed zip Ops, Pay-As-You-Go 0x0300…0000 Settlement, Global Observable State, and Light-Validator OSS Pool](./hip-1502-decentralized-zap-native-quasar-cloud.md)
- [HIP-1503: RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md)
- [HIP-1506: Hanzo Factory — Recursive Software Factory](./hip-1506-hanzo-factory-recursive-software-factory.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
