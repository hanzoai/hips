---
hip: 1498
title: "Zero-Raft Native hanzod Quasar HA and Hot-Swappable Bare-Metal hanzo-engine Supervision"
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-12-21
updated: 2026-12-30
requires: HIP-0043, HIP-0120, HIP-0125, HIP-1482, HIP-1486, HIP-1495
---

# HIP-1498: Zero-Raft Native hanzod Quasar HA and Hot-Swappable Bare-Metal hanzo-engine Supervision

## Abstract

This proposal specifies the canonical node architecture of **`hanzod`**: every cluster consensus and high-availability plane (K3s Kine, SQL, KV, Datastore `:9999` / UDS, PubSub, ZT controller, and Git/OCI) executes strictly on **native `hanzod` Quasar** with **zero Raft, zero ZooKeeper, zero consensus sidecars, and zero privileged containers**, while `hanzod` supervises **`hanzo-engine`** (serving `zen`, `enso`, `kai`, `sekai`, `jin`, `nio`, and `satori`) as a **separate, hot-swappable bare-metal child process** that is never compiled into `hanzod`.

## Motivation

Cluster infrastructure nodes fail in two opposing ways when consensus and AI inference are deployed carelessly:

1. **Consensus sidecar sprawl**: Deploying separate Raft, `NuRaft`, ZooKeeper, Redis Sentinel, or `etcd` sidecars alongside K3s, SQL, KV, Datastore, PubSub, ZT, and Git multiplies split-brain surfaces, consumes gigabytes of redundant RAM, and reintroduces classical non-PQ quorum protocols.
2. **Daemon/inference coupling**: Compiling GPU ML frameworks and model runtimes directly into the core node daemon (`hanzod`) ties consensus availability to frequent inference engine releases, GPU driver faults, and heavy memory allocations — so an inference OOM or CUDA/Metal/ROCm driver fault can knock a node out of Quasar quorum.

HIP-1498 establishes a strict two-process separation: rock-solid `hanzod` owns native Quasar HA and node supervision; hot-swappable child `hanzo-engine` owns GPU/CPU model execution.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Zero-Raft / Zero-ZK Native `hanzod` Quasar HA

Every consensus, metadata, and leader-leasing plane in a Hanzo cluster MUST run exclusively on native **`hanzod` Quasar** (`hanzo.ai/ha` + `ML-DSA-65` domain-separated `ChainID`s per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §2):

| Cluster Plane | Canonical Interface | Quasar Authority | Banned Substitutes |
| :--- | :--- | :--- | :--- |
| **K3s Control Plane** | `hanzoai/kine` (`:2379` etcd-compat shim) | Native `hanzod` Quasar (`:9999` / UDS); `:2379` retained strictly until its last upstream K3s consumer migrates | External `etcd`, Raft |
| **SQL (`hanzoai/sql`)** | Primary lease + epoch fence | Native `hanzod` Quasar (`:9999` / UDS, `DomainDataSQL`) | Patroni, Raft, ZooKeeper |
| **KV (`hanzo-kv`, `ZAP_MSG_KV_BIN = 302`)** | Embedded Quasar-replicated ZapDB KV on `zap://kv.zt` (`:9999` / UDS; `CASDEL`/`CASEXTEND`/`RATELIMIT`/`PUBLISH`) | Native `hanzod` Quasar (`:9999` / UDS, `DomainDataKV`) across 3-node infra HA (`dgx`/`evo`/`van`) + 5-node validators | Separate Valkey / Redis pods, Redis Sentinel, Raft |
| **Datastore (`hanzoai/datastore`)** | Keeper wire `zap://datastore.zt` (`:9999` / UDS, LP-0400) | Native `hanzod` Quasar (`DomainDataDatastore`) | Apache ZooKeeper, ClickHouse Keeper (`NuRaft`) |
| **PubSub (`hanzoai/pubsub`)** | Broker & partition leases | Native `hanzod` Quasar (`DomainPubSub`) | ZooKeeper, KRaft |
| **ZT Controller (`hanzozt/zt`)** | Enrollment & route authority | Native `hanzod` Quasar (`DomainZT`) | Raft, external SQL lock |
| **Git & OCI (`hanzoai/git`, `oci.hanzo.ai`)** | Ref-write & manifest leases | Native `hanzod` Quasar (`DomainGit`) | Raft, sidecar lock daemons |

Normative constraints:
- **Embedded Quasar-replicated ZapDB KV (`ZAP_MSG_KV_BIN = 302`)**: `hanzod` serves linearizable, Quasar-replicated ZapDB KV directly on `zap://kv.zt` (`:9999` / UDS) via binary opcode `ZAP_MSG_KV_BIN = 302` with native atomic `CASDEL`, `CASEXTEND`, `RATELIMIT`, and `PUBLISH`, retiring separate Valkey pods across the 3-node infrastructure Quasar HA topology (`dgx`, `evo`, `van`) + 5-node consensus validators ([HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)).
- **Sole coordination authority (`:9999` / UDS) & zero redundant locks**: Quasar Pure-PQ ZAP (`:9999` / UDS) is the sole cluster coordination authority. `hashicorp/raft`, `NuRaft`, Apache ZooKeeper, KRaft, standalone `etcd`, separate Valkey pods, and Redis/Sentinel distributed locks MUST NOT run in any production cluster plane. The `:2379` K3s etcd-compat shim (`hanzoai/kine`) is retained strictly until its last upstream K3s consumer migrates.
- **Zero consensus sidecars & zero internal gRPC**: Consensus adapters MUST talk directly to `hanzod` over native Pure-PQ binary ZAP / UDS (zero internal gRPC, zero JSON inside binary ZAP frames per [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)) rather than spawning per-pod consensus sidecar containers.
- **Zero privileged containers**: Neither `hanzod` workloads nor Datastore/SQL/KV/Kine pods MAY request `privileged: true` or host-root capabilities.
- **Universal 14-role node & `GET /v1/node/capabilities`**: Role activation, stable hardware qualification, and capability discovery for every `hanzod` host are governed by [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §3.

### §2 Hot-Swappable Bare-Metal Child `hanzo-engine` Supervision

`hanzod` supervises **`hanzo-engine`** (`hanzoai/engine` over **Hanzo ML** `hanzoai/ml`, serving `zen`, `enso`, `kai`, `sekai`, `jin`, `nio`, and `satori`) under four mandatory invariants:

1. **Never compiled into `hanzod`**: `hanzo-engine` MUST be built and distributed as a separate native binary (linked against platform GPU runtimes: CUDA, Metal, ROCm, Vulkan, or CPU). Linking ML tensor/GPU libraries directly into `hanzod` is **FORBIDDEN**.
2. **Process-level fault isolation**: `hanzod` spawns `hanzo-engine` as a supervised bare-metal child process with explicit cgroup/memory limits and communicates over local UDS / Pure-PQ ZAP. A crash, OOM kill, or GPU driver fault in `hanzo-engine` MUST NOT interrupt `hanzod` Quasar consensus heartbeats, Kine, Datastore `:9999`, or node telemetry.
3. **Zero-downtime hot-swap**: Upgrading `hanzo-engine` MUST execute via atomic binary digest verification (SHA-256), graceful drain of in-flight inference requests, child restart with bounded exponential backoff, and automatic rollback to the prior verified binary if `/v1/learning/identity` or health readiness fails within the startup deadline — without restarting `hanzod` or dropping any Quasar lease.
4. **Identity & lease binding**: Before admitting inference or evaluation traffic to the child `hanzo-engine`, `hanzod` MUST verify the child's binary digest, loaded `base_model_sha256`, and active compute lease ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) §7.3).

```text
+----------------------------------------------------------------------+
| hanzod (rock-solid cluster daemon — zero GPU libs linked)            |
|  ├─ Native Quasar HA (Kine, SQL, KV, Datastore :9999, PubSub, ZT,    |
|  │                    Git/OCI — zero Raft, zero ZooKeeper)           |
|  ├─ Embedded hanzo-o11y (unprivileged Rust, HIP-1499)                |
|  └─ Child Process Supervisor (UDS / Pure-PQ ZAP, hot-swap, drain)    |
+---------------------------------+------------------------------------+
                                  │ spawns & supervises (never linked)
                                  ▼
+----------------------------------------------------------------------+
| hanzo-engine (separate bare-metal child process, hot-swappable)      |
|  └─ Hanzo ML (hanzoai/ml): zen, enso, kai, sekai, jin, nio, satori   |
+----------------------------------------------------------------------+
```

## Rationale

Consolidating every HA plane onto native `hanzod` Quasar cuts consensus operational complexity from seven distinct protocols down to one post-quantum engine. Decoupling `hanzo-engine` into a supervised bare-metal child process ensures rapid cognitive-stack iteration (new Zen checkpoints, Unlimited QSA kernels, or Satori adapters) never risks cluster control-plane stability.

## Security Considerations

- **Key-boundary isolation between `hanzod` and `hanzo-engine`**: The child `hanzo-engine` process MUST NOT inherit `hanzod`'s Quasar validator private key, KMS root credentials, or cluster-admin kubeconfig. It receives only scoped inference/memory credentials over its supervised IPC boundary.
- **Binary tampering prevention**: `hanzod` MUST verify the cryptographic SHA-256 digest (and release signature when configured) of any candidate `hanzo-engine` binary before `exec`.
- **Fail-closed quorum demotion**: On Quasar quorum loss, `hanzod` MUST immediately demote all local writer leases (Kine, SQL, KV, Datastore `:9999`, PubSub, ZT, Git/OCI) per [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md).

## Backwards Compatibility

- Datastore clients and ClickHouse-compatible DDL/replication tooling connect seamlessly to `zap://datastore.zt` (`:9999` / UDS) via the native Quasar LP-0400 Keeper wire protocol with zero ZooKeeper processes.
- Inference clients calling `hanzo-engine` over `/v1/*` experience zero API changes across hot-swaps thanks to graceful request draining.

## References

- [HIP-0043: LLM Inference Engine Standard](./hip-0043-llm-inference-engine-standard.md)
- [HIP-0120: ZAP — Native Transport and gRPC Elimination](./hip-0120-zap-native-transport-and-grpc-elimination.md)
- [HIP-0125: Consensus Plugin Placement Platform](./hip-0125-consensus-plugin-placement-platform.md)
- [HIP-1482: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)
- [HIP-1486: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- [HIP-1488: Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)
- [HIP-1495: Satori — Unified Cognitive Architecture Interface](./hip-1495-satori-unified-cognitive-architecture-interface.md)
- [HIP-1499: Unprivileged Native Rust hanzo-o11y Telemetry over Pure-PQ ZAP](./hip-1499-unprivileged-native-rust-hanzo-o11y-over-pure-pq-zap.md)
- [HIP-1501: Unified Binary ZAP Engine with /v1/zap, /v1/ws, /v1/sse, /v1/graphql, and /v1/mcp Adapters](./hip-1501-unified-binary-zap-transport-and-event-bus.md)
- [HIP-1504: Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified ReceiptEnvelopeV1, Universal hanzod Roles, and Qualification Matrix](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
