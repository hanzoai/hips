---
hip: 1476
title: Three-Node Minimal-Footprint N-1 Production Stack — ZAP-Native SQL, KV, S3, Active-Active Cloud, and Quasar-Kine K8s
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-05
requires: HIP-0020, HIP-0043, HIP-0068, HIP-0079, HIP-0106, HIP-0107, HIP-0113, HIP-0117, HIP-0119, HIP-0120, HIP-0132, HIP-0302, HIP-0402, HIP-0403, HIP-0405, HIP-0510, HIP-0520, HIP-1062, HIP-1113, HIP-1133, HIP-1165, HIP-1324, HIP-1325, HIP-1341, HIP-1350
---

# HIP-1476: Three-Node Minimal-Footprint N-1 Production Stack — ZAP-Native SQL, KV, S3, Active-Active Cloud, and Quasar-Kine K8s

## Abstract

This proposal specifies the **Three-Node Minimal-Footprint N-1 Production Stack** across `hanzoai/cloud`, `hanzoai/kine`, `hanzoai/sql`, `hanzoai/kv`, `hanzoai/s3`, `hanzoai/enso`, `hanzoai/tasks`, `hanzoai/ingress`, and `hanzoai/node` (`hanzod`). Any three commodity or workstation nodes — including heterogeneous `x86_64` and `arm64` fleets such as `evo` + `dgx` + `van` — form a complete, self-hosted cloud, AI inference, and blockchain production cluster where **all three nodes actively serve traffic** and **any single node may fail or be physically removed with zero downtime and zero committed data loss** (`N - 1` fault tolerance).

Every internal control, storage, workflow, telemetry, consensus, and inference plane speaks **ZAP** (the Cap'n-Proto-derived zero-copy binary envelope defined in [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)) with **zero gRPC** on internal wires. The specification defines six replicated infrastructure layers — Edge & Gateway (`cloudflared` + `hanzo-ingress`), Active-Active Cloud (`hanzo-local-cloud`, `CLOUD_REPLICAS=3`), Replicated SQL (`ghcr.io/hanzoai/sql:18`), Replicated KV (`ghcr.io/hanzoai/kv:9`), Replicated S3 (`hanzoai/s3`), and ZAP-Native Quasar K8s (`hanzoai/kine` `quasar://` with zero SQLite, zero etcd, and zero Raft) — together with a seventh Native Local AI & Agent Mesh layer (`hanzod` + `hanzo-engine` + `hanzo-app`), deterministic N-1 failover drills, `CLOUD_KMS_MASTER_KEY_REF`-derived mTLS peer authority, and LAN-only firewall isolation.

## Motivation

Conventional high-availability cloud stacks force operators to choose between fragile single-node deployments ([HIP-0117](./hip-0117-cloud-in-a-box.md) Mode 1) and sprawling multi-tier datacenter clusters that demand dedicated etcd ensembles, separate database control planes, external object storage services, homogeneous CPU architectures, and heavy gRPC service meshes. Small teams, sovereign operators, research labs, and edge deployments typically own three capable workstations or bare-metal servers — often a mix of `x86_64` AMD/Intel machines and `arm64` NVIDIA Grace or Apple/ARM servers — and need production N-1 survival without sacrificing one node solely as an idle standby or paying for hyperscaler control planes.

At the same time, four concrete defects recur in ad-hoc three-node clusters:

1. **Hidden single points of failure**: Putting an active-active API behind a single SQLite file, a single database primary without automatic proxy following, a single S3 filer, or an un-replicated Kubernetes datastore turns a three-node cluster into a one-node failure domain.
2. **Mixed-architecture replication breakage**: Physical PostgreSQL WAL streaming fails across `x86_64` and `arm64` due to `PGDATA` binary alignment differences, causing heterogeneous three-node fleets to lose either quorum or replication coverage.
3. **Protocol fragmentation and gRPC sprawl**: Mixing gRPC (etcd, Temporal, OTLP, inter-service RPC), HTTP/JSON, and custom protocols duplicates connection pools, identity propagation, TLS configuration, and CVE surface across every layer.
4. **Heavyweight consensus overhead on low-end hardware**: Running separate etcd/Raft clusters for Kubernetes alongside Raft for object storage and Raft/Patroni for databases multiplies disk `fsync` jitter on consumer NVMe drives and stalls under GPU inference load.

This specification eliminates all four defects by defining one minimal-footprint, ZAP-native, three-node active-active-active architecture where every stateful layer achieves N-1 quorum survival and every internal wire uses ZAP.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. Architecture Principle — Maximal Low-End Three-Node N-1 Fault Tolerance

#### 1.1 Three-Node Active-Active-Active Invariant

A conformant cluster consists of exactly three peer nodes, denoted `N1`, `N2`, and `N3` (for example, a mixed-architecture workstation fleet: `evo` [`x86_64`, AMD ROCm], `dgx` [`arm64`, NVIDIA CUDA], and `van` [`x86_64`, NVIDIA CUDA or CPU]). Every node MUST satisfy the following invariants:

1. **Symmetric active serving**: All three nodes MUST actively serve external ingress, cloud API traffic, object storage requests, and local AI inference concurrently. No node MAY be relegated to a passive cold standby.
2. **N-1 fault survival**: Loss of any single node (`N1`, `N2`, or `N3`) — whether via graceful drain, `SIGKILL`, kernel panic, network partition, or physical power removal — MUST preserve cluster availability with zero client-visible downtime beyond bounded failover convergence (`RTO <= 15 s` across all stateful layers) and zero loss of acknowledged writes (`RPO = 0` for quorum-committed and S3-CAS-fenced state).
3. **Maximal low-end footprint**: All six infrastructure layers MUST operate within a bounded baseline overhead of `<= 4 GiB` RAM and `<= 2` vCPU cores per node when idle (excluding user workloads, database buffer pools, and loaded LLM weights), enabling commodity 32–128 GiB workstations to dedicate the vast majority of memory and GPU VRAM to AI inference, agent sandboxes, and blockchain validators.
4. **Heterogeneous ISA support**: Every container image and static binary in the stack MUST be published as multi-architecture (`linux/amd64` and `linux/arm64`) manifests under `ghcr.io/hanzoai/*` and MUST interoperate seamlessly across mixed `x86_64` + `arm64` clusters.

#### 1.2 Reference Cluster Topology

```text
                       Internet (TLS 1.3 / HTTPS / WSS)
                                      |
                    Cloudflare Edge (Multi-Origin Tunnel)
                   /                  |                  \
    +--------------------+  +--------------------+  +--------------------+
    |  Node 1 (e.g. evo) |  |  Node 2 (e.g. dgx) |  |  Node 3 (e.g. van) |
    |  x86_64 / ROCm GPU |  |  arm64 / CUDA GPU  |  |  x86_64 / CUDA/CPU |
    +--------------------+  +--------------------+  +--------------------+
    | L1: cloudflared +  |  | L1: cloudflared +  |  | L1: cloudflared +  |
    |     hanzo-ingress  |  |     hanzo-ingress  |  |     hanzo-ingress  |
    |   (sticky.cookie)  |  |   (sticky.cookie)  |  |   (sticky.cookie)  |
    +--------------------+  +--------------------+  +--------------------+
    | L2: hanzo-local-   |<-|--- mTLS :8443 ---->|->| L2: hanzo-local-   |
    |     cloud (rep 1)  |  | L2: hanzo-local-   |  |     cloud (rep 3)  |
    |     HRW shardrouter|  |     cloud (rep 2)  |  |     HRW shardrouter|
    |     ZAP :9653      |  |     ZAP :9653      |  |     ZAP :9653      |
    +--------------------+  +--------------------+  +--------------------+
    | L3: sql:18 Primary |==| L3: sql:18 Logical |  | L3: sql:18 Physical|
    |     zap_fdw :9651  |  |     Standby (arm64)|  |     Standby+Arbiter|
    |     ha-proxy :5435 |  |     ha-proxy :5435 |  |     ha-proxy :5435 |
    |     ZAP proxy:9655 |  |     ZAP proxy:9655 |  |     ZAP proxy:9655 |
    +--------------------+  +--------------------+  +--------------------+
    | L4: kv:9 Primary + |==| L4: kv:9 Replica + |==| L4: kv:9 Replica + |
    |     Sentinel (:26379) |     Sentinel (:26379) |     Sentinel (:26379)
    |     Proxy :6381    |  |     Proxy :6381    |  |     Proxy :6381    |
    +--------------------+  +--------------------+  +--------------------+
    | L5: s3 Master :9333|==| L5: s3 Master :9333|==| L5: s3 Master :9333|
    |     Volume (rack1) |  |     Volume (rack2) |  |     Volume (rack3) |
    |     Filer->sql:18  |  |     Filer->sql:18  |  |     Filer->sql:18  |
    |     GW :9000/:18901|  |     GW :9000/:18901|  |     GW :9000/:18901|
    +--------------------+  +--------------------+  +--------------------+
    | L6: hanzoai/kine   |==| L6: hanzoai/kine   |==| L6: hanzoai/kine   |
    |     quasar://:2380 |  |     quasar://:2380 |  |     quasar://:2380 |
    |     zapdb+GraphDB  |  |     zapdb+GraphDB  |  |     zapdb+GraphDB  |
    |     K8s+Validators |  |     K8s+Validators |  |     K8s+Validators |
    +--------------------+  +--------------------+  +--------------------+
    | L7: hanzod + enso  |==| L7: hanzod + enso  |==| L7: hanzod + enso  |
    |     hanzo-engine   |  |     hanzo-engine   |  |     hanzo-engine   |
    |     tasks :9999    |  |     tasks :9999    |  |     tasks :9999    |
    +--------------------+  +--------------------+  +--------------------+
             \________________________|________________________/
                 Private LAN / WireGuard Mesh (Default-Deny WAN)
```

### 2. ZAP-Native Everywhere — Zero gRPC on Internal Planes

Per [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), every Hanzo inter-service wire MUST speak **ZAP** (Cap'n-Proto-derived zero-copy binary envelope, frame magic `0x5A415001`, split `Input -> []byte -> View` lifecycle). Internal control, storage, workflow, telemetry, consensus, and inference planes MUST NOT use gRPC (`google.golang.org/grpc`) or HTTP/2 gRPC framing.

#### 2.1 Canonical Internal Port and Wire Registry

| Service / Component | Repository | Internal Port(s) | Wire Protocol | Role in 3-Node Stack |
|---|---|---|---|---|
| `hanzoai/sql:18` FDW | `hanzoai/sql` | `:9651` | ZAP (`zap_fdw`) | Foreign-data-wrapper and cross-service ZAP SQL plane |
| `hanzo-ha-proxy` | `hanzoai/sql` | `:5435`, `:9655` | PostgreSQL wire, ZAP | Local primary-following SQL (`:5435`) and ZAP (`:9655`) proxy |
| `hanzoai/cloud` RPC | `hanzoai/cloud` | `:9653` | ZAP | Inter-subsystem and cross-node cloud RPC |
| `hanzoai/cloud` Telemetry | `hanzoai/cloud` | `:4317` | OTLP-over-ZAP | Traces, metrics, and logs per [HIP-0132](./hip-0132-one-telemetry-plane.md) (ZAP transport, never OTLP-gRPC) |
| `hanzoai/cloud` Peer Forward | `hanzoai/cloud` | `:8443` | mTLS HTTP/ZAP | `shardrouter.go` HRW peer request forwarding |
| `hanzoai/s3` Gateway | `hanzoai/s3` | `:18901`, `:9000` | ZAP, S3 HTTP | Native ZAP object plane (`:18901`) and S3-compatible HTTP (`:9000`) |
| `hanzoai/s3` Master | `hanzoai/s3` | `:9333` | Master Raft / ZAP | 3-node volume topology metadata quorum |
| `hanzoai/enso` | `hanzoai/enso` | `:4100` | ZAP | Learned model router and inference mesh ([HIP-0510](./hip-0510-enso-learned-router.md)) |
| `hanzoai/tasks` (`tasksd`) | `hanzoai/tasks` | `:9999` | ZAP | Durable workflow & activity engine ([HIP-1062](./hip-1062-tasks-the-durable-run.md)), replacing legacy Temporal gRPC |
| `hanzoai/kine` Quasar | `hanzoai/kine` | `:2380` | ZAP (`quasar://`) | Quasar 2/3 quorum K8s state replication frames |
| `hanzoai/kv:9` Proxy | `hanzoai/kv` | `:6381`, `:26379` | RESP3/ZAP, Sentinel | Local Sentinel-aware KV proxy (`:6381`) and Sentinel quorum (`:26379`) |
| `hanzod` / `hanzo-engine` | `hanzoai/node` | `:9652` / Unix socket | ZAP | Local node daemon, inference worker, and agent mesh ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)) |

#### 2.2 External Boundary Rule

External edge traffic terminates at Layer 1 (`cloudflared` + `hanzo-ingress`) over HTTPS or WebSocket. The only permitted non-ZAP binary adapter inside a node is the loopback Unix-domain or `127.0.0.1` etcd-v3 wire facade inside `hanzoai/kine` required by upstream `kube-apiserver`; every byte leaving `hanzoai/kine` to peer nodes MUST travel as ZAP frames on `:2380` (or over `hanzo-ha-proxy` during the SQL bridge phase).

### 3. Layer 1 — Edge and Gateway (`cloudflared` + `hanzo-ingress`)

Every node runs an active `cloudflared` tunnel connector ([HIP-1113](./hip-1113-cloudflare.md)) and an active `hanzo-ingress` reverse proxy ([HIP-0068](./hip-0068-ingress-standard.md), [HIP-1133](./hip-1133-ingress-embedded-edge.md)).

1. **Multi-origin active tunnel**: All three `cloudflared` daemons MUST register against the same tunnel ID so Cloudflare Anycast load-balances across all three nodes simultaneously. Stopping any single `cloudflared` instance drains only that node's connectors within `<= 3 s`.
2. **Sticky cookie session affinity**: `hanzo-ingress` MUST set a signed, `HttpOnly`, `Secure`, `SameSite=Lax` affinity cookie (`sticky.cookie`, cookie name `hanzo_replica`) carrying the serving replica ID so multi-request sessions, WebSocket reconnects, and SSE streams prefer the org's active HRW shard owner without extra peer hops.
3. **Active health checks**: `hanzo-ingress` MUST probe upstream backends on two distinct endpoints:
   - `GET /ping` — lightweight process liveness check (interval `2 s`, timeout `1 s`).
   - `GET /readyz` — deep readiness check verifying local `hanzo-ha-proxy` SQL reachability, KV proxy reachability, S3 gateway reachability, and peer ring membership (interval `3 s`, timeout `2 s`, unhealthy threshold `2` consecutive failures, healthy threshold `2` consecutive passes).
4. **Fail-open cookie override**: If the replica named in `sticky.cookie` fails `/readyz`, `hanzo-ingress` MUST immediately route the request to a healthy peer and overwrite `sticky.cookie` on the response.

### 4. Layer 2 — Active-Active Cloud (`hanzo-local-cloud`, `CLOUD_REPLICAS=3`)

All three nodes run `hanzoai/cloud` (`hanzo-local-cloud`) in active-active mode with `CLOUD_REPLICAS=3` and the full M3 durable plane enabled.

#### 4.1 Deterministic HRW Per-Org Writer Pinning (`shardrouter.go`)

1. **Rendezvous hashing (HRW)**: `shardrouter.go` MUST compute a deterministic Highest Random Weight ordering over the live peer set `P = {N1, N2, N3}` for every tenant organization ID:
   ```text
   score(org_id, peer_id) = BLAKE3-256("hanzo:hrw:org:v1" || peer_id || 0x00 || org_id)
   owner(org_id)          = argmax_{p in Live(P)} score(org_id, p)
   ```
2. **Single-writer per org**: Exactly one live replica owns write authority for a given `org_id`'s local `org-db` SQLite/ZAP state at any epoch. Read-only requests MAY be served locally when bounded staleness is permitted; all mutations MUST execute on `owner(org_id)`.
3. **Loop-free mTLS peer forwarding (`:8443`)**: When replica `R_recv != owner(org_id)` receives a mutating or strongly-consistent request for `org_id`, `shardrouter.go` MUST forward the request over the persistent mTLS peer channel on `:8443` with headers `X-Hanzo-Forwarded-From: <R_recv>` and `X-Hanzo-Shard-Epoch: <epoch>`. A receiving peer MUST reject a forwarded request whose hop count exceeds `1` with HTTP `503` (`Retry-After: 1`) to guarantee loop freedom during transient membership convergence.

#### 4.2 S3 `org-db` Atomic CAS Durability and Cold Hydration (M3 Durable Plane)

1. **Epoch-fenced atomic CAS commits**: Every `org-db` WAL segment and manifest update MUST be committed to Layer 5 (`hanzoai/s3`) using RFC 9110 conditional writes (`If-Match: <prev_etag>` or `If-None-Match: *` per [HIP-1165](./hip-1165-s3-buckets-and-objects.md) Amendment A1) encrypted with `age` ML-KEM-768+X25519 ([HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md), [HIP-0107](./hip-0107-streaming-replication-over-vfs.md)).
2. **Split-brain fencing**: If a partitioned former owner attempts to flush an `org-db` manifest after a successor has incremented the epoch ETag, `hanzoai/s3` MUST return `412 Precondition Failed`. Upon receiving `412`, the stale replica MUST immediately close its local writer handle for `org_id`, evict its local dirty pages, and revert to forwarding mode.
3. **Automatic cold hydration on failover**: When `owner(org_id)` fails peer health checks for `>= 6 s`, the next highest-weight live peer `owner_2(org_id)` promotes itself:
   - Fetches the latest `org-db` manifest ETag and base snapshot + WAL delta from Layer 5 `hanzoai/s3` over ZAP `:18901` (or S3 `:9000`).
   - Atomically claims the writer lease via `PUT manifest.json` with `If-Match: <prev_etag>` incrementing `epoch = prev_epoch + 1`.
   - Hydrates the local NVMe `org-db` directory, replays WAL frames to the committed tip, and opens the writer handle.
   - Cold hydration of a `<= 256 MiB` `org-db` over 1–10 GbE LAN MUST complete in `<= 5 s` with `RPO = 0` for all previously acknowledged writes.

### 5. Layer 3 — Three-Node Replicated SQL (`ghcr.io/hanzoai/sql:18`)

Relational metadata (S3 filer tables, IAM/billing ledgers, Kine SQL bridge, and application PostgreSQL workloads per [HIP-0402](./hip-0402-sql-crd.md)) runs on `ghcr.io/hanzoai/sql:18` with the native `zap_fdw` extension listening on `:9651`.

#### 5.1 Mixed-Architecture Replication Topology

Because PostgreSQL physical WAL blocks encode CPU endianness, alignment, and `PGDATA` catalog layout, a mixed `x86_64` + `arm64` three-node cluster MUST deploy a hybrid physical + logical + arbiter topology:

1. **Primary (`N1`, e.g., `x86_64`)**: Runs read-write `ghcr.io/hanzoai/sql:18` with `wal_level = logical`, `max_replication_slots >= 8`, `max_wal_senders >= 8`, and `synchronous_commit = on` against the same-arch physical standby (or quorum-commit across reachable standbys).
2. **Same-architecture physical streaming standby (`N3`, e.g., `x86_64`)**: Streams physical WAL synchronously (`synchronous_standby_names = 'ANY 1 (sql_phys_standby)'` when healthy, degrading cleanly to local commit only when explicitly fenced under operator policy or promoted), providing byte-exact `RPO = 0` failover and `pg_rewind` rejoin.
3. **Cross-architecture logical streaming standby (`N2`, e.g., `arm64`)**: Subscribes via `CREATE PUBLICATION hanzo_all FOR ALL TABLES` / `CREATE SUBSCRIPTION` with `copy_data = true` and periodic sequence advancement (`pg_sequences` sync every `1 s` + on-promotion sync). When the cluster is homogeneous (all three `x86_64` or all three `arm64`), both standbys SHOULD run physical streaming replication.
4. **Third-node quorum arbiter**: All three nodes participate in a lightweight ZAP consensus arbiter (`quorum = 2`) tracking `(term, primary_node_id, lsn, lease_expiry)`. A standby MUST NOT promote itself unless it acquires votes from at least two of the three nodes, preventing dual-primary split-brain during a network partition.

#### 5.2 Automatic Primary Following (`hanzo-ha-proxy` `:5435` + `:9655`)

Every node MUST run `hanzo-ha-proxy` bound locally on:

- `:5435` — PostgreSQL wire proxy forwarding all read-write connections to the current arbiter-elected primary.
- `:9655` — Native ZAP SQL/FDW proxy forwarding ZAP queries and `zap_fdw` traffic to `:9651` on the current primary.

`hanzo-ha-proxy` MUST probe candidate primaries every `1 s` via both the arbiter lease state and `SELECT NOT pg_is_in_recovery()`, immediately terminating stale connections to a demoted primary upon term change and routing new connections to the promoted primary within `<= 3 s`.

### 6. Layer 4 — Three-Node Replicated KV (`ghcr.io/hanzoai/kv:9`)

Ephemeral state, rate limits, session caches, pub/sub channels, and locks ([HIP-0403](./hip-0403-kv-crd.md), [HIP-1324](./hip-1324-kv-buckets-of-versioned-values.md)) run on `ghcr.io/hanzoai/kv:9`:

1. **Data plane (1 Primary + 2 Live Replicas)**: One node runs the `kv:9` primary and the other two run live streaming replicas (`replicaof <primary> 6379`) with AOF persistence (`appendonly yes`, `appendfsync everysec`) and `min-replicas-to-write 1`, `min-replicas-max-lag 5` so an isolated primary stops accepting un-replicated writes.
2. **Control plane (3-Node Sentinel Quorum)**: Every node runs a Sentinel instance (`:26379`) configured with `quorum = 2`, `down-after-milliseconds = 3000`, `parallel-syncs = 1`, and `failover-timeout = 15000`. Loss of any single node leaves two healthy Sentinels able to elect a new primary in `<= 5 s`.
3. **Local Sentinel-aware proxy (`:6381`)**: Every node MUST run a local Sentinel-aware KV proxy on `127.0.0.1:6381` (and cluster bridge). The proxy subscribes to Sentinel `+switch-master` events, verifies `ROLE` (`master`) before forwarding traffic, drops connections to the old primary on failover, and presents a single stable `127.0.0.1:6381` endpoint to `hanzoai/cloud`, `hanzo-ingress`, and `hanzod`.

### 7. Layer 5 — Three-Node Replicated S3 (`hanzoai/s3`)

Object storage for `org-db` durability, AI model weight caching, container artifacts, and user buckets ([HIP-0405](./hip-0405-s3-crd.md), [HIP-1165](./hip-1165-s3-buckets-and-objects.md)) runs on `hanzoai/s3` across all three nodes:

1. **Three-master Raft quorum (`:9333`)**: Each node runs one `s3 master` instance (`-peers=N1:9333,N2:9333,N3:9333`), tolerating the loss of any single master while retaining write quorum.
2. **Three-rack volume replication (`replication=010`)**: Each node runs one `s3 volume` server tagged with a distinct rack identifier (`-rack=rack-n1`, `-rack=rack-n2`, `-rack=rack-n3`). The default replication policy MUST be **`010`** (one additional copy placed on a different rack, guaranteeing two physically distinct nodes hold every committed chunk so any single node removal preserves 100% object readability and writability). Critical metadata buckets (`org-db`, KMS backups, validator snapshots) MAY set `replication=020` (all three racks).
3. **Three stateless filers backed by Layer 3 `sql:18`**: Each node runs an `s3 filer` configured with its PostgreSQL metadata store pointing to local `hanzo-ha-proxy` (`127.0.0.1:5435`). Filers MUST NOT store authoritative metadata in local LevelDB/SQLite files. Backing all three filers with Layer 3 `sql:18` guarantees atomic `If-Match` / `If-None-Match` CAS preconditions ([HIP-1165](./hip-1165-s3-buckets-and-objects.md) A1) across every gateway node.
4. **Three active S3 and ZAP gateways (`:9000` / `:18901`)**: Every node exposes the S3 HTTP gateway on `:9000` and the native ZAP binary object gateway on `:18901`, both fronting the local filer. Internal Hanzo services (`hanzoai/cloud`, `hanzod`, `hanzo-engine`, `hanzoai/tasks`) SHOULD prefer ZAP `:18901` for zero-copy streaming.

### 8. Layer 6 — ZAP-Native Quasar K8s (`hanzoai/kine` `quasar://`)

The Kubernetes control plane eliminates **SQLite**, **etcd**, and **Raft** by running `hanzoai/kine` (`github.com/hanzoai/kine`, forked from `k3s-io/kine`) as the datastore backend for all three K8s API servers.

#### 8.1 `quasar://` Driver over `server.Backend`

`hanzoai/kine` MUST implement a native `quasar` driver (`pkg/drivers/quasar`) satisfying the full 12-method `server.Backend` interface (`pkg/server/types.go`):

```go
type Backend interface {
    Start(ctx context.Context) error
    Get(ctx context.Context, key string, revision int64, keysOnly bool) (int64, *KeyValue, error)
    Create(ctx context.Context, key string, value []byte, lease int64) (int64, error)
    Delete(ctx context.Context, key string, revision int64) (int64, *KeyValue, bool, error)
    List(ctx context.Context, key, end string, limit, revision int64, keysOnly bool) (int64, []*KeyValue, error)
    ListStream(ctx context.Context, key, end string, limit, revision int64, keysOnly bool) ListResult
    Count(ctx context.Context, key, end string, revision int64) (int64, int64, error)
    Update(ctx context.Context, key string, value []byte, revision, lease int64) (int64, *KeyValue, bool, error)
    Watch(ctx context.Context, revision int64) WatchResult
    DbSize(ctx context.Context) (int64, error)
    CurrentRevision(ctx context.Context) (int64, error)
    Compact(ctx context.Context, revision int64) (int64, error)
}
```

Normative requirements for `quasar://`:

1. **Lux Quasar 2/3 quorum consensus**: Every mutating operation (`Create`, `Update`, `Delete`, `Compact`) proposes a monotonically ordered `(revision, key, prev_rev, lease, value_hash)` state transition across the three-node peer set using Lux Quasar consensus ([HIP-0079](./hip-0079-q-chain-finality-blocks.md), supermajority threshold `alpha >= 2/3`, i.e., `2` of `3` nodes). A write MUST NOT return success to `kube-apiserver` until a 2/3 Quasar finality certificate is assembled.
2. **ZAP binary peer transport (`:2380`)**: All Quasar poll, vote, certificate, catch-up, and watch-fanout messages MUST travel over `:2380` using ZAP frames protected by cluster mTLS (§11.1). Zero gRPC and zero Raft heartbeat loops exist on `:2380`.
3. **Local `zapdb` + GraphDB persistence**: Committed revisions persist locally in an append-only ZAP binary WAL (`0x5A415001` frames) indexed by `zapdb` (MVCC key-revision index + lease TTL index) and GraphDB (owner-reference and label-selector adjacency index for low-latency `List` / `Watch` queries), with continuous encrypted WAL archiving to Layer 5 `hanzoai/s3` per [HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md).
4. **Endpoint URI contract**: `hanzoai/kine` accepts:
   ```text
   --endpoint="quasar://n1:2380,n2:2380,n3:2380?node=n1&data-dir=/var/lib/hanzo/kine&quorum=2"
   ```
   Every node runs a local `kube-apiserver` connected to its local `hanzoai/kine` Unix socket; any node can serve reads and propose writes without a Raft single-leader bottleneck.

#### 8.2 Immediate Zero-SQLite / Zero-etcd Production Bridge (`hanzoai/sql:18`)

Prior to full rollout of the `quasar://` driver, production three-node clusters MUST use `hanzoai/kine`'s `pgsql` driver pointed at Layer 3 `hanzo-ha-proxy` (`postgres://kine:***@127.0.0.1:5435/kine?sslmode=require`):

1. This bridge immediately achieves **zero SQLite** and **zero etcd** on every K8s control-plane node using shipped `hanzoai/sql:18` replication.
2. Transitioning from the SQL bridge to native `quasar://` MUST be supported via an offline or rolling snapshot migration (`kine migrate --from postgres://... --to quasar://...`) that preserves exact `ModRevision`, `CreateRevision`, and `Lease` state.

#### 8.3 Hosted Blockchain Validator and MPC Clusters

Layer 6 hosts the stateful Kubernetes workloads for the **Hanzo, Lux, and Zoo blockchain validator networks** ([HIP-0020](./hip-0020-blockchain-node-standard.md), [HIP-0079](./hip-0079-q-chain-finality-blocks.md)) and **threshold MPC / Teleport signing nodes** (HIP-0413, [HIP-0102](./hip-0102-omnichain-bridge.md)):

- Validator and MPC StatefulSets MUST declare `topologySpreadConstraints` (`maxSkew: 1`, `topologyKey: kubernetes.io/hostname`, `whenUnsatisfiable: DoNotSchedule`) so threshold shares and validator replicas spread 1-per-node across `N1`, `N2`, and `N3`, ensuring a 2-of-3 threshold MPC signer or 3-validator quorum survives single-node loss without halting block production or bridge signing.

### 9. Layer 7 — Native Local AI and Agent Mesh (`hanzod` + `hanzo-engine` + `hanzo-app`)

Every node participates in the local AI inference and agent execution fabric ([HIP-0043](./hip-0043-llm-inference-engine-standard.md), [HIP-0113](./hip-0113-cognitive-sidecar-and-hanzo-engine-provider-runtime.md), [HIP-0510](./hip-0510-enso-learned-router.md), [HIP-0520](./hip-0520-serving-topology.md), [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md), [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)):

1. **Multi-node heterogeneous GPU inference pool**: `hanzod` supervises `hanzo-engine` locally on each node — binding AMD ROCm backends on `x86_64` AMD nodes (e.g., `evo`) and NVIDIA CUDA backends on `arm64`/`x86_64` NVIDIA nodes (e.g., `dgx`, `van`) — and advertises accelerator inventory, VRAM headroom, loaded model digests, and KV-cache prefix hashes over ZAP to `hanzoai/enso` (`:4100`).
2. **Reference production model tier**: The cluster MUST be capable of serving sparse Mixture-of-Experts models such as **`zen7` / `Qwen4-35B-A3B`** across both ROCm and CUDA workers simultaneously, with `hanzoai/enso` routing requests by prefix-cache affinity, live queue depth, and hardware health. Loss of any single GPU node automatically shifts inference traffic to the remaining two nodes with zero API error for new requests.
3. **Durable agent workflows (`tasksd :9999`)**: Long-running agent loops, tool invocations, and scheduled jobs execute through `hanzoai/tasks` (`tasksd` on ZAP `:9999`, [HIP-1062](./hip-1062-tasks-the-durable-run.md)), replacing legacy Temporal gRPC workers and persisting workflow histories into Layer 2 / Layer 3 durable storage.
4. **Full HuggingFace Model Browser in `hanzo-app`**: `hanzo-app` surfaces (web, desktop, and mobile) MUST expose an integrated HuggingFace Model Browser backed by `/v1/engine/models` that supports:
   - Live search, filtering by architecture/quantization (`GGUF`, `MLX`, `Safetensors`, `FP8`, `Q4_K_M`, `Q8_0`), license metadata, and live VRAM fit estimation against the 3-node GPU pool.
   - **Download-once cluster seeding**: Model weights pulled from HuggingFace are verified by SHA-256, stored once in Layer 5 `hanzoai/s3` (`s3://hanzo-models/<org>/<repo>/<rev>/`), and streamed over LAN ZAP `:18901` to any node loading the model into `hanzo-engine`, eliminating redundant WAN downloads.

### 10. Shipped Versus Proposed Status Matrix

Because this proposal is `status: Draft`, the table below separates components already shipped in Hanzo repositories from proposed extensions specified here:

| Layer / Capability | Status | Authoritative Repo / Spec | Notes |
|---|---|---|---|
| ZAP wire & zero-gRPC gate | Shipped | `hanzoai/cloud`, [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) | Zero first-party gRPC imports across core services |
| Layer 1 (`cloudflared` + `hanzo-ingress`) | Shipped | `hanzoai/ingress`, [HIP-0068](./hip-0068-ingress-standard.md), [HIP-1133](./hip-1133-ingress-embedded-edge.md) | Multi-origin tunnels + `/ping` & `/readyz` active checks |
| Layer 2 (`hanzo-local-cloud`, `shardrouter.go`, S3 CAS) | Partial / Shipped | `hanzoai/cloud`, [HIP-1165](./hip-1165-s3-buckets-and-objects.md) | S3 atomic CAS shipped; 3-node HRW + cold hydration M3 hardening in progress |
| Layer 3 (`sql:18`, `zap_fdw`, `hanzo-ha-proxy`) | Partial / Shipped | `hanzoai/sql`, [HIP-0402](./hip-0402-sql-crd.md) | `sql:18` + `zap_fdw` shipped; mixed-arch logical/physical + ZAP arbiter orchestration proposed |
| Layer 4 (`kv:9` + Sentinel + `:6381` proxy) | Shipped | `hanzoai/kv`, [HIP-0403](./hip-0403-kv-crd.md) | Standard 3-node Sentinel quorum + local proxy |
| Layer 5 (`hanzoai/s3` 3-master + 3-rack + SQL filer) | Shipped / Partial | `hanzoai/s3`, [HIP-0405](./hip-0405-s3-crd.md), [HIP-1165](./hip-1165-s3-buckets-and-objects.md) | 3-master + `010` rack replication + SQL filer shipped; ZAP `:18901` unified streaming extension |
| Layer 6 SQL Bridge (`hanzoai/kine` + `sql:18`) | Shipped | `hanzoai/kine`, `hanzoai/sql` | Immediate zero-SQLite, zero-etcd K8s datastore |
| Layer 6 Native `quasar://` (`hanzoai/kine` + `zapdb` + GraphDB) | Proposed (Draft) | `hanzoai/kine` | `pkg/drivers/quasar` implementing `server.Backend` over `:2380` ZAP frames |
| Layer 7 (`hanzod` + `hanzo-engine` + `enso` + `tasksd` + HF Browser) | Partial / Shipped | `hanzoai/node`, `hanzoai/enso`, `hanzoai/tasks` | Multi-node ROCm+CUDA pool and HF Model Browser in active rollout |

### 11. Verification and N-1 Failover Drills

Before a three-node cluster is certified production-ready, operators MUST execute and record all three single-node failure drills under synthetic continuous read/write load (API mutations, SQL transactions, KV read/write, S3 `PUT`/`GET` with CAS, K8s ConfigMap CRUD, and live LLM inference).

#### 11.1 N-1 Failover Drill Matrix

| Drill ID | Target Node Removed | Primary Roles Impacted | Fault Injection | Mandatory Acceptance Assertions | Target RTO / RPO |
|---|---|---|---|---|---|
| **D1** | **Node 1** (e.g. `evo`, `x86_64` ROCm) | SQL Primary, KV Primary, S3 Master 1 + Rack 1, ~1/3 HRW org writers, K8s API 1, ROCm GPU | Hard stop (`poweroff -f` or LAN NIC down) | `hanzo-ingress` drains N1 in `<= 5 s`; `hanzo-ha-proxy :5435/:9655` switches to promoted SQL primary (`N3`) in `<= 10 s`; Sentinel elects new KV primary (`N2` or `N3`) and `:6381` follows in `<= 8 s`; S3 Raft maintains 2/3 quorum and serves all `010` objects from Racks 2+3; affected HRW orgs cold-hydrate on `N2`/`N3` via S3 CAS in `<= 5 s`; K8s `quasar://` (or SQL bridge) stays 2/3 writable; `enso :4100` shifts inference to CUDA nodes | `RTO <= 15 s`, `RPO = 0` |
| **D2** | **Node 2** (e.g. `dgx`, `arm64` CUDA) | Cross-arch SQL Logical Standby, KV Replica 1, S3 Master 2 + Rack 2, ~1/3 HRW org writers, K8s API 2, CUDA GPU | Hard stop (`poweroff -f` or LAN NIC down) | SQL Primary (`N1`) and physical standby (`N3`) preserve synchronous 2-node write quorum with zero stall; KV Primary (`N1`) + Replica (`N3`) + 2 Sentinels remain writable (`min-replicas-to-write 1` satisfied); S3 serves all `010` objects from Racks 1+3; affected HRW orgs hydrate on `N1`/`N3`; K8s maintains 2/3 quorum; `enso :4100` serves inference on `N1` + `N3` | `RTO <= 5 s`, `RPO = 0` |
| **D3** | **Node 3** (e.g. `van`, `x86_64`) | SQL Physical Standby / Arbiter, KV Replica 2, S3 Master 3 + Rack 3, ~1/3 HRW org writers, K8s API 3, Sentinel 3 | Hard stop (`poweroff -f` or LAN NIC down) | SQL Primary (`N1`) + Arbiter/Logical peer (`N2`) maintain 2/3 quorum and continuous writes; KV Primary (`N1`) + Replica (`N2`) + 2 Sentinels stay healthy; S3 serves all `010` objects from Racks 1+2; affected HRW orgs hydrate on `N1`/`N2`; K8s maintains 2/3 quorum; blockchain validators & 2-of-3 MPC signers continue signing without epoch halt | `RTO <= 5 s`, `RPO = 0` |

#### 11.2 Rejoin and Anti-Entropy Convergence Drill (D4)

After each of D1–D3, the removed node MUST be powered back on with no manual data surgery:

1. **SQL rejoin**: A demoted former primary MUST automatically detect the newer arbiter term, refuse read-write traffic, synchronize via `pg_rewind` (same-arch) or logical slot catch-up (cross-arch), and re-enter the standby pool.
2. **KV rejoin**: The returning `kv:9` node MUST re-attach as a replica of the current Sentinel-elected primary and complete partial/full resync.
3. **S3 volume repair**: `s3 master` MUST detect under-replicated volumes (`< 2` rack copies) and trigger background volume rebalancing until every volume returns to `010` (or `020`) compliance.
4. **Kine Quasar catch-up**: The returning `hanzoai/kine` node MUST stream missing ZAP WAL frames from either healthy peer over `:2380`, verify Quasar finality certificates, and rejoin the 3-node quorum before its local `kube-apiserver` marks `/readyz` healthy.
5. **Cloud HRW rebalance**: When the returning node passes `/readyz`, `shardrouter.go` MUST perform graceful org handoff (flush WAL + release S3 CAS epoch cleanly before transferring ownership) with zero `5xx` responses.

## Rationale

### Why Three Nodes Instead of Two or Five

Two nodes cannot form a split-brain-free quorum under network partition without an external tiebreaker, violating self-hosted sovereignty. Five nodes raises baseline hardware, power, and rack footprint by 67% while adding little resilience for workstation and edge deployments. Three nodes is the unique mathematical minimum (`2f + 1` for `f = 1`) that delivers simultaneous active-active serving, autonomous quorum failover, and zero single points of failure.

### Why Hybrid Physical + Logical SQL Replication

Mixed `x86_64` + `arm64` fleets are common in AI workstations (for example, pairing AMD `x86_64` hosts with NVIDIA Grace `arm64` hosts). Requiring homogeneous CPU architectures would prevent real-world GPU pools from forming a single cluster. Pairing a same-arch physical standby (for byte-exact fast failover) with a cross-arch logical standby and a 3-node ZAP arbiter preserves N-1 safety across mixed silicon without sacrificing standard PostgreSQL 18 tooling.

### Why Quasar `quasar://` Over etcd/Raft for Kubernetes

Running etcd/Raft on commodity workstations creates acute tail-latency sensitivity to NVMe `fsync` stalls whenever local LLM model loads or container builds saturate disk I/O, and introduces a second gRPC control plane violating [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md). Implementing `server.Backend` in `hanzoai/kine` over Lux Quasar consensus and ZAP binary WAL (`zapdb` + GraphDB) unifies the K8s datastore with Hanzo's existing consensus, post-quantum finality, and zero-copy wire layers — while `hanzoai/sql:18` provides a battle-tested zero-SQLite, zero-etcd bridge today.

### Why `replication=010` Over Erasure Coding by Default

On a three-node cluster, Reed-Solomon erasure coding (such as `2+1` or `4+2`) either lacks fault tolerance on small clusters or increases write amplification and small-object latency for `org-db` WAL chunks. Rack-aware `010` replication places two complete copies on two distinct physical nodes, providing instant local reads, `O(1)` single-node survival, and clean `020` upgradeability for critical buckets.

## Security Considerations

### 1. Deterministic mTLS Peer Authority Derived from `CLOUD_KMS_MASTER_KEY_REF`

All inter-node traffic — including Cloud peer forwarding (`:8443`), ZAP RPC (`:9653`, `:9651`, `:9655`, `:4100`, `:4317`, `:9999`, `:18901`), Quasar Kine replication (`:2380`), SQL replication, and KV replication — MUST be mutually authenticated with TLS 1.3 (`X25519MLKEM768` preferred post-quantum hybrid key exchange per [HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md) and [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)).

1. **Zero manual certificate sprawl**: The cluster peer Certificate Authority MUST be deterministically derived from `CLOUD_KMS_MASTER_KEY_REF` (32-byte root secret stored in KMS / sealed host keyring) using HKDF-SHA512 with explicit domain separation:
   ```text
   ca_seed   = HKDF-SHA512(ikm = CLOUD_KMS_MASTER_KEY_REF, salt = cluster_id, info = "hanzo:3node:peer-ca:v1")
   leaf_seed = HKDF-SHA512(ikm = ca_seed, salt = node_id || epoch, info = "hanzo:3node:zap-mtls:v1")
   ```
2. **SPIFFE SAN enforcement**: Every node leaf certificate MUST carry a URI SAN `spiffe://<cluster-domain>/node/<node-id>` (plus per-service workload SANs for `cloud`, `sql`, `kv`, `s3`, `kine`, `enso`, `tasks`, `hanzod`), with a maximum validity of `24 hours` and automatic rotation at `50%` lifetime.
3. **Fail-closed startup**: If `CLOUD_KMS_MASTER_KEY_REF` is absent or malformed in production mode (`CLOUD_REPLICAS > 1`), services MUST refuse to start rather than falling back to plaintext or self-signed unverified peers.
4. **Credential scoping**: `CLOUD_KMS_MASTER_KEY_REF` MUST remain isolated inside the root supervisor / KMS broker process and MUST NOT be leaked into untrusted user sandboxes (`hanzoai/visor`) or LLM tool subprocesses.

### 2. LAN-Only Firewall Isolation

1. **Default-deny external perimeter**: Host firewalls (`nftables` / `ufw`) on all three nodes MUST default-deny all inbound traffic on public/WAN interfaces.
2. **Zero public exposure of internal ports**: Ports `:2380`, `:4100`, `:4317`, `:5432`, `:5435`, `:6379`, `:6381`, `:8443`, `:9000`, `:9333`, `:9651`, `:9652`, `:9653`, `:9655`, `:9999`, `:18901`, and `:26379` MUST bind strictly to `127.0.0.1` or the dedicated private LAN / WireGuard mesh subnet (e.g., `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, or `fd00::/8`) and MUST be dropped at the external interface.
3. **Outbound-only tunnel ingress**: When deployed behind `cloudflared`, zero inbound WAN ports need to be opened on any node. When direct public ingress is required, only `hanzo-ingress` (`:443` TLS 1.3) MAY be exposed on the perimeter interface.

### 3. Encryption at Rest and Split-Brain Resistance

- All `org-db` snapshots, WAL archives, and `zapdb` backups written to Layer 5 `hanzoai/s3` MUST be encrypted client-side using `hanzoai/age` (`age1pq` hybrid X25519 + ML-KEM-768 keys derived per service from `CLOUD_KMS_MASTER_KEY_REF` with `hanzo:replicate:` domain separation per [HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md)).
- A compromised or stolen single node disk MUST NOT allow decryption of cluster backups or impersonation of peer nodes once `CLOUD_KMS_MASTER_KEY_REF` is rotated and the revoked node's SPIFFE ID is removed from the live peer set.

## References

- [HIP-0020](./hip-0020-blockchain-node-standard.md) — Blockchain Node Standard
- [HIP-0043](./hip-0043-llm-inference-engine-standard.md) — LLM Inference Engine Standard
- [HIP-0068](./hip-0068-ingress-standard.md) — Ingress Standard
- [HIP-0079](./hip-0079-q-chain-finality-blocks.md) — Q-Chain Finality Blocks (Quasar Consensus)
- [HIP-0102](./hip-0102-omnichain-bridge.md) — Omnichain Bridge & MPC Teleport
- [HIP-0106](./hip-0106-hanzo-plugin-contract.md) — Hanzo Plugin Contract
- [HIP-0107](./hip-0107-streaming-replication-over-vfs.md) — Streaming Replication over VFS
- [HIP-0113](./hip-0113-cognitive-sidecar-and-hanzo-engine-provider-runtime.md) — Cognitive Sidecar and Hanzo Engine Provider Runtime
- [HIP-0117](./hip-0117-cloud-in-a-box.md) — Cloud-in-a-Box — One Binary, Three Modes
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport & gRPC Elimination
- [HIP-0132](./hip-0132-one-telemetry-plane.md) — One Telemetry Plane
- [HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md) — Hanzo Replicate: Encrypted SQLite Durability for Base Services
- [HIP-0402](./hip-0402-sql-crd.md) — SQL CRD
- [HIP-0403](./hip-0403-kv-crd.md) — KV CRD
- [HIP-0405](./hip-0405-s3-crd.md) — S3 CRD
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso Learned Router
- [HIP-0520](./hip-0520-serving-topology.md) — Serving Topology
- [HIP-1062](./hip-1062-tasks-the-durable-run.md) — Workflow — The Durable Run (`hanzoai/tasks`)
- [HIP-1113](./hip-1113-cloudflare.md) — Cloudflare Edge Integration
- [HIP-1133](./hip-1133-ingress-embedded-edge.md) — Ingress Embedded Edge
- [HIP-1165](./hip-1165-s3-buckets-and-objects.md) — S3 — Buckets and Objects (Atomic CAS)
- [HIP-1324](./hip-1324-kv-buckets-of-versioned-values.md) — KV — Buckets of Versioned Values
- [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) — Node — Your Machines on a Socket
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA: Post-Quantum PKI and Workload Identity
- [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) — Linked Desktops, Provider Accounts, Usage, and Routing

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
