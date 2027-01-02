---
hip: 1482
title: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-15
requires: HIP-0001, HIP-0020, HIP-0068, HIP-0117, HIP-0119, HIP-0120, HIP-0125, HIP-0128, HIP-0132, HIP-0135, HIP-0401, HIP-0402, HIP-0403, HIP-0405, HIP-0520, HIP-1146, HIP-1165, HIP-1232, HIP-1240, HIP-1324, HIP-1341, HIP-1350, HIP-1479
---

# HIP-1482: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts

## Abstract

This proposal establishes the unified, vendor-neutral standard for three coupled layers of Hanzo open-source infrastructure:

1. **Shared `hanzod`/Quasar Infrastructure Consensus, Unified ZAP Transport, and Write Fencing**: One durable, majority-voted infrastructure coordination group per deployment (`hanzoai/ha`, backed by `factory.hanzo.ai/luxdao/consensus/protocol/quasar`, exposed by `hanzod` over unified Pure-PQ binary ZAP on `:9999` / UDS and adapted for Kubernetes via `hanzoai/kine`). All internal services (KV, PubSub, SQL, Datastore, HA, Base-HA, and Cloud) run on **one binary ZAP protocol** with zero internal gRPC and one shared `ZapClient` per process, surfaced to clients through **three canonical transport endpoints** (`/v1/zap` HTTP/2 binary + QUIC WebTransport, `/v1/ws` raw binary WebSocket fallback, and `/v1/sse` external compatibility; [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)). The coordination group persists terms and commit state to non-volatile storage, issues self-verified writer leases with bounded TTLs and strictly monotonic `uint64` fencing epochs, enforces fencing across ingress and storage write paths, and fails closed on quorum loss with zero split-brain.
2. **Two Consensus Domains (Local Quasar HA vs. Hanzo Network L1) and Dataservice HA Contracts**: Formal separation between **Domain 1 — Local Quasar HA** (`:9999` / UDS, crash-fault majority operational coordination $Q = \lfloor N/2 \rfloor + 1$ over Pure-PQ binary ZAP that continues operating locally across WAN or L1 partitions) and **Domain 2 — Hanzo Network L1** (`chainId 36963`, `$AI` coin, Byzantine fault-tolerant validator consensus $n = 3f + 1$, $Q_{\text{BFT}} = \lfloor 2n/3 \rfloor + 1$ providing epoch-based economic finality and settlement), including the failure-domain proof demonstrating why four equal-weight validators requiring $3/4$ quorum cannot achieve single-host fault tolerance on three physical hosts; alongside uniform HA, replication, probing, and fencing contracts for SQL, KV, Datastore, S3, and Git storage.
3. **O11y-to-Proof-of-AI Verified Compute Receipts, Sign-Off Invariants, and Equal-Footing Settlement**: A canonical post-quantum (`FIPS 204 ML-DSA-65`) compute receipt schema emitted from the observability plane ([HIP-1240](./hip-1240-o11y-the-observability-plane.md)), protected against replay, aggregated into deterministic Merkle epoch commitments, dispatched through a durable replayable binary outbox, and settled idempotently on Hanzo Network L1 (`chainId 36963`) through [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) with verified on-chain finality (`status == 0x1` + finalized block height), verifiable cryptographic fault-proof slashing (zero slashing on partition or transient timeout alone), and strict **equal footing** where Hanzo production runs as the first operator on the exact same protocol, receipt schema, verification rules, and settlement contract as every external/community operator.

All contracts in this specification apply cleanly from a single-node local OSS workstation (`local`) to multi-node sovereign HA (`ha-3`) and multi-domain BFT validator clusters (`ha-bft`), with zero hardcoded hostnames, private network addresses, or proprietary runtime dependencies.

## Motivation

[HIP-0125](./hip-0125-consensus-plugin-placement-platform.md) established the control-plane/data-plane split for plugin placement and designated `hanzoai/ha` (backed by Quasar) and `hanzoai/ingress` (`quasarHA`) as the canonical coordination and L4/L7 failover authorities. [HIP-0117](./hip-0117-cloud-in-a-box.md) defined the single-artifact deployment modes, [HIP-1240](./hip-1240-o11y-the-observability-plane.md) specified the `/v1/o11y` observability plane, and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) specified cross-chain `$AI` emission through the A-chain and EVM precompile.

Four operational and protocol gaps remained across those specifications:

1. **Fragmented coordination and unsafe promotion paths**: Running independent leader election per dataservice (one quorum for Kubernetes, another for SQL, another for KV, another for S3) multiplies disk `fsync` contention and allows stale primaries to accept mutations after network partitions. Treating a bare TCP or TLS response as writer authority permits a standby or partitioned node to renew a lease it does not own.
2. **Conflation of infrastructure quorum with BFT validator quorum**: Operators routinely assume that a three-host HA cluster providing $N - 1$ survival for SQL, KV, and Ingress also provides $N - 1$ survival for a four-validator BFT chain. In fact, placing four $3/4$-quorum validators on three physical hosts forces one host to carry two validators, causing a total chain halt when that single host fails.
3. **Incomplete dataservice HA contracts**: While CRDs exist for SQL ([HIP-0402](./hip-0402-sql-crd.md)), KV ([HIP-0403](./hip-0403-kv-crd.md)), Datastore ([HIP-0401](./hip-0401-datastore-crd.md)), S3 ([HIP-0405](./hip-0405-s3-crd.md)), and Git hosting ([HIP-1232](./hip-1232-git-repository-hosting.md)), no single normative specification defined the uniform primary-verification probe, fencing enforcement boundary, heterogeneous-architecture replication rule, and fail-closed behavior across all five stateful planes.
4. **Missing off-chain-to-on-chain compute receipt bridge**: [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) defines the 274-byte A-chain attestation record (`lux/poai/record/v2`) and on-chain settlement, while [HIP-1240](./hip-1240-o11y-the-observability-plane.md) defines the `event.*` telemetry store. No normative schema linked raw O11y inference/compute telemetry to ML-DSA-65-signed receipts, replay protection, Merkle epoch commitments, and idempotent settlement.

This HIP closes all four gaps under one public, reproducible standard.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

### 1. Shared `hanzod`/Quasar Infrastructure Consensus Group

#### 1.1 Single Coordination Authority per Deployment

Every Hanzo deployment MUST operate exactly one infrastructure coordination group (`hanzoai/ha`, backed by `factory.hanzo.ai/luxdao/consensus/protocol/quasar`) for cluster membership, service discovery metadata, writer leases, monotonic fencing epochs, and Kubernetes control-plane state (via `hanzoai/kine`).

- `hanzod` (`hanzoai/node`, brandable as `hanzod`, `luxd`, or `zood` via `HANZO_BRAND={hanzo,lux,zoo}`) owns pure Quasar+ZAP operational coordination on unified port **`:9999`** (and local UDS), local writer-lease publication, and optional multi-network co-validation (`HANZO_CHAIN_MULTI=1`) for the host on which it runs. Exactly **one** unified node daemon runs per physical host.
- **One protocol, three transport endpoints, zero internal gRPC, zero JSON inside binary ZAP frames ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md))**: Every internal Hanzo service — **KV, PubSub, SQL, Datastore, HA, Base-HA, and Cloud** — MUST communicate exclusively over native binary ZAP ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)) with **zero gRPC internally** and **zero nested JSON inside binary ZAP frames**. Every daemon and first-party process MUST multiplex all Cloud RPC, streaming, workflow, and PoAI receipt traffic through **one shared `ZapClient`** (Rust `Arc<ZapClient>` / TypeScript `HanzoZapClient`) against the three canonical Cloud transport endpoints defined in [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md):
  - **`/v1/zap`** — Primary native binary ZAP over HTTP/2 (`POST`, `application/x-zap`) and ML-KEM-1024 QUIC WebTransport (`https://zap.hanzo.ai/v1/zap`).
  - **`/v1/ws`** — Explicit full-duplex raw binary ZAP WebSocket fallback (`permessage-deflate` disabled) when UDP/QUIC is unavailable.
  - **`/v1/sse`** — Explicit HTTP/2 Server-Sent Events (`text/event-stream`, `Last-Event-ID` / `?cursor=` replay) strictly for external compatibility.
  *(On the Cloud host, [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) also exposes schema-projected `/v1/graphql` and `/v1/mcp` adapters backed by the same ZAP engine; internal Hanzo subsystems MUST use binary ZAP directly.)*
- **Sole coordination authority on Quasar Pure-PQ ZAP (`:9999` / UDS) — zero redundant `etcd`, ZooKeeper, or Redis locks**: Inter-node coordination traffic on `:9999` MUST travel over authenticated native ZAP ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)) with **100% Pure-PQ TLS 1.3** (`FIPS 203 MLKEM1024` + `FIPS 204 ML-DSA-65/87` mTLS via `zap-proto.io/go@v1.9.7+` and `hanzo.ai/ha@v1.1.3+` per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) and [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)). `P-256`, `P-384`, `P-521`, `SecP256r1MLKEM768`, `ECDSA`, `RSA`, `Ed25519`, `X25519`-only, and `TLS 1.2` are banned internally; `X25519MLKEM768` / `MLKEM1024` over `TLS 1.3` minimum applies strictly at the external public internet edge. Embedded voter and lease KV storage MUST use native `factory.hanzo.ai/luxdao/zapdb` (`v1.10.7+`, banning `go.etcd.io/bbolt` / `boltdb` / `raft-boltdb` per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §3). Standalone `etcd`, Apache ZooKeeper, NuRaft, HashiCorp Raft, and Redis/Sentinel distributed locks MUST NOT run anywhere in the cluster. External wire-compatibility subsystems attach via thin, stateless loopback protocol adapters rather than running independent consensus islands or introducing internal gRPC:
  - **Kubernetes control-plane loopback shim (`:2379`, `hanzoai/kine`)**: strictly a localhost etcd-compat shim translating upstream `k3s` API-server calls onto the shared Quasar binary ZAP store, **retained only until its last upstream K3s consumer migrates**; internal Hanzo services (KV, PubSub, SQL, Datastore, HA, Base-HA, Cloud) MUST NOT use gRPC or `:2379` directly and MUST talk native binary ZAP on `:9999` / UDS.
  - **Keeper `LP-0400` adapter (`hanzoai/node#121`, `luxdao/lps` `LP-0400`)**: implements the ZooKeeper / ClickHouse Keeper binary TCP wire protocol (`daemon/src/ha/keeper_server.rs` + `keeper_adapter.rs`, opt-in via `HANZO_HA_KEEPER_LISTEN`) directly atop the existing shared Quasar BFT `StorageBackend` with zero NuRaft and zero second voting committee. Shadow-qualified (`8/8` live `ReplicatedMergeTree` pass over Quasar BFT; live production Datastore cutover held pending multi-arch image publication and cutover runbook).
  - **S3 Quasar master (`hanzoai/s3`)**: coordinates versioned placement policies, fenced allocations, and conditional `If-None-Match: *` CAS directly against the shared Quasar group over native binary ZAP.
- `hanzoai/ingress` (`quasarHA` provider, [HIP-0068](./hip-0068-ingress-standard.md)) is the sole L4/L7 traffic routing and active connection-draining plane across all canonical network planes (`sql`, `kv`, `s3`, `datastore`, `pubsub`, `git`, `zt`, `cd`, `bridge`, `visor`), each isolated by its distinct Quasar `ChainID` (`0x48410003`–`0x4841000D` plus deterministic hashed extension IDs per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §2.1). Legacy standalone database proxies, standalone Sentinel/NuRaft/HashiCorp-Raft coordinators, and embedded Rust proxies inside `hanzod` are retired and MUST NOT be deployed.
- Dataservices MUST NOT run independent, conflicting write-authority consensus groups that can grant a writer role outside the Quasar lease table.

#### 1.1.1 Single-Daemon Tri-Network Co-Validation Mesh and Auto-Discovery

To eliminate per-network daemon sprawl, duplicate signing keys, and competing background timers on operator and developer machines:

1. **One unified node binary per host**: A single installed binary (`hanzoai/node`, `v0.6.5+`, fleet upgraded to `v0.6.6`) serves all three ecosystem brands (`HANZO_BRAND={hanzo,lux,zoo}`). When `HANZO_CHAIN_MULTI=1` is enabled, that single process co-validates all nine canonical networks (`{hanzo,lux,zoo}/{mainnet,testnet,devnet}`) inside one shared heterogeneous Quasar BFT committee across Linux ARM64, Linux x86_64, and macOS Apple Silicon hosts, with zero duplicate signing identities and zero standalone per-host user timers.
2. **Unified single-daemon auto-discovery across desktop apps and CLIs**: Any ecosystem desktop application or CLI (Hanzo App, Lux App, Zoo App) MUST probe the host for an already-installed or running daemon via the loopback `:3690/health` endpoint (`brand` / `service` fields) and platform service labels (`ai.hanzo.hanzod`, `network.lux.luxd`, `ai.zoo.zood`) before starting a node. When any brand daemon is present, the client MUST bind to that existing daemon as the sole host node and MUST NEVER spawn a second daemon process or mint a duplicate signing identity (see also [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)).
3. **One primary tray brand, unified private AI & peer-mesh exposure**: Each machine presents **one** primary menu-bar or system-tray brand (the user's chosen primary network) while co-validating Hanzo, Lux, and Zoo simultaneously. The daemon's embedded or supervised local private AI engine (`hanzo-engine`) and connected peer-mesh models are exposed uniformly to Hanzo App, Lux App, Zoo App, and the owner's linked machines (`/v1/machines`, CLI `hanzo machines`) without duplicating model weights or daemon state.
4. **Shared open AI mining and post-quantum public-goods security**: Co-validating hosts contribute open-model Proof-of-AI compute receipts over open Zen, Enso, and Kai models (§4; aligned with `zoo-apps/ZIPs` `ZIP-0419` and `ZIP-0822`) while anchoring shared post-quantum (`ML-DSA-65` / Quasar BFT) finality as a public-goods security layer through Lux (`luxdao/lps` `LP-0185`; unified desktop auto-discovery aligned with `HIP-1350` and `ZIP-0806`).

#### 1.2 Durable Majority Voting and Persisted Term State

A Quasar infrastructure coordination group consists of $N$ voting members across $N$ independent failure domains, with majority quorum:

$$Q = \left\lfloor \frac{N}{2} \right\rfloor + 1, \qquad f_{\text{crash}} = \left\lfloor \frac{N - 1}{2} \right\rfloor$$

| Profile | Voters ($N$) | Quorum ($Q$) | Tolerated Host Failures ($f_{\text{crash}}$) | Intended Deployment |
|---|---|---|---|---|
| `local` | 1 | 1 | 0 | Single-box local OSS workstation or developer laptop ([HIP-0117](./hip-0117-cloud-in-a-box.md) Mode 1) |
| `ha-3` | 3 | 2 | 1 | Minimal-footprint $N - 1$ sovereign HA cluster |
| `ha-5` | 5 | 3 | 2 | Multi-zone or maintenance-plus-failure HA cluster |
| `ha-7` | 7 | 4 | 3 | Large multi-zone or strict-PQ BFT-certified coordination quorum ([HIP-0125](./hip-0125-consensus-plugin-placement-platform.md)) |

Every voting member MUST durably persist its consensus state to local non-volatile storage (`fsync`/`fdatasync` on write-ahead log and metadata directory) BEFORE sending any vote response, leader heartbeat, or commit acknowledgment:

```text
PersistedVoterState {
    cluster_id        : [32]byte   // immutable cluster genesis digest
    node_id           : string     // stable member identifier (never ephemeral IP)
    current_term      : uint64     // strictly monotonic voting term
    voted_for         : string     // candidate voted for in current_term (or empty)
    commit_index      : uint64     // highest durably committed log index
    applied_index     : uint64     // highest index reduced into state machine
    high_water_epochs : map[string]uint64 // per-domain highest observed fencing epoch
}
```

Normative persistence invariants:

1. **No volatile voters in HA**: A voter in any $N \ge 3$ profile MUST refuse to start if its WAL or term metadata resides on tmpfs/memory-backed storage.
2. **Single vote per term**: Across crashes and restarts, a voter MUST NEVER vote for two distinct candidates in the same `current_term`.
3. **Non-regressing high-water marks**: Every node MUST persist `high_water_epochs[domain]` and MUST reject any coordination read returning `epoch < high_water_epochs[domain]` as stale; stale reads MUST authorize nothing.
4. **Compare-and-swap mutations**: Every lease acquisition, renewal, revocation, or takeover MUST execute as an atomic compare-and-swap (CAS) keyed on `(domain, expected_mod_revision)`.

#### 1.3 Writer Lease Model, TTLs, and Self-Verified Primary Authority

Each stateful domain (e.g., `sql`, `kv`, `datastore`, `s3`, `git`, or `cloud-shard/<org>/<plugin>`) has at most one canonical lease record in the Quasar state machine:

```text
WriterLease {
    domain          : string   // canonical stateful domain identifier
    holder_node_id  : string   // stable voting or worker node ID holding the lease
    target_addr     : string   // routable host:port advertised to hanzoai/ingress
    epoch           : uint64   // strictly monotonic fencing token (> 0)
    term            : uint64   // consensus term in which the lease was granted/renewed
    mod_revision    : uint64   // state machine revision for CAS updates
    lease_ttl_ms    : uint64   // bounded validity duration in milliseconds
    granted_at_ms   : uint64   // leader consensus logical/UTC timestamp (ms)
    expires_at_ms   : uint64   // expiry deadline (granted_at_ms + lease_ttl_ms)
}
```

Lease timing bounds:

- Default `lease_ttl_ms`: `10000` (10 s). Permitted range: `[3000, 60000]`.
- Renewal interval `renew_interval_ms`: MUST be $\le \lfloor \text{lease\_ttl\_ms} / 3 \rfloor$ (default `3000` ms).
- Clock-skew safety margin $\Delta_{\text{skew}}$: MUST be at least `500` ms (or measured NTP/PTP bound, whichever is greater). A writer's local remaining-lease computation MUST subtract $\Delta_{\text{skew}}$ from its monotonic local deadline.

Self-speaking and non-preemption invariants:

1. **Self-verified primary only**: Each `hanzod` instance MUST speak ONLY for its own local dataservice processes. A node MUST NEVER renew or acquire a lease on behalf of a remote peer.
2. **Authenticated primary probe**: Before requesting or renewing a lease for `domain`, the local coordinator MUST pass an authenticated, read-only primary-authority probe against the local backend (defined in §3). Completing a TCP or TLS handshake alone MUST NOT be treated as proof of primary authority.
3. **No preemption of unexpired leases**: The consensus group MUST reject any acquisition request for `domain` while the existing lease is unexpired (`now < expires_at_ms`).
4. **Same-epoch renewal, higher-epoch acquisition**: The active `holder_node_id` renews at the SAME `epoch` while its local primary probe succeeds and `target_addr` matches the configured service address. The instant the local probe fails or the served address changes, the holder MUST stop renewing and allow the lease to expire (or explicitly release it).
5. **Bounded takeover**: After lease expiry, the former holder MAY reacquire at `epoch + 1` once verified primary. Another node MAY acquire at `epoch + 1` ONLY after (a) confirming expiry through majority quorum, (b) passing local primary verification (or completing an operator-authorized promotion), and (c) having explicit takeover policy enabled (`takeover=true` or operator grant).
6. **Operator grant**: Manual operator intervention via `POST /v1/ha/grant` MUST still require a verified local primary, MUST NOT preempt an unexpired lease, and MUST append an immutable audit entry to the local action ledger.

#### 1.4 Monotonic Fencing Tokens Enforced on Write Paths

A fencing token (`epoch`) prevents a paused, partitioned, or GC-stalled former primary ("zombie writer") from corrupting state after a new primary takes ownership at `epoch + 1`. Routing alone is NEVER sufficient for safety ([HIP-0520](./hip-0520-serving-topology.md)); fencing MUST be enforced across three independent boundaries:

```text
  Client Write
       │
       ▼
  [1. Ingress Fence]  hanzoai/ingress (quasarHA):
                      - routes RW only to holder of max observed epoch
                      - drains/closes stale TCP/ZAP sessions on epoch advance
                      - fails closed (503 / TCP reset) when lease expires
       │
       ▼
  [2. Writer Fence]   Local dataservice / plugin writer:
                      - checks monotonic local lease timer < (expires_at - skew)
                      - steps down to read-only immediately on lease loss
                      - stamps every storage mutation / WAL push with epoch
       │
       ▼
  [3. Storage Fence]  Authoritative storage sink / replica boundary:
                      - validates incoming epoch >= persisted high_water_epoch
                      - S3/VFS uses conditional CAS (If-Match / generation-match)
                      - rejects stale epoch with ERR_STALE_EPOCH (HTTP 409 / ZAP reject)
```

Normative fencing rules:

1. **Strict monotonicity**: For any two consecutive distinct writer leases $L_1, L_2$ on the same `domain`, $L_2.\text{epoch} > L_1.\text{epoch}$. Epochs MUST NEVER reset to `1` after cluster restart or snapshot compaction.
2. **Active connection draining**: When `hanzoai/ingress` observes `new_epoch > active_epoch` or a change in `target_addr` for a domain, it MUST immediately reject new RW connections to the old target and actively close existing pooled/long-lived RW connections to the superseded writer.
3. **Storage-layer rejection**: Any write path committing to shared object storage (S3/VFS log-ship per [HIP-0107](./hip-0107-streaming-replication-over-vfs.md) / [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md)), replicated storage volumes, or SQL/KV/Git mutation gates MUST verify that its fencing epoch is $\ge$ the durable high-water epoch and MUST reject any lower epoch deterministically.

#### 1.5 Fail-Closed Behavior on Quorum Loss (Zero Split-Brain)

| Failure Scenario | Coordination Quorum State | Writer Behavior | Ingress Behavior | Safety Guarantee |
|---|---|---|---|---|
| Single coordination endpoint unreachable (majority healthy) | Quorum intact | Rotate to healthy peer endpoint; renew unexpired lease normally | Rotate watch endpoint; DO NOT revoke unexpired verified lease | Zero spurious failover |
| Watch stream disconnected | Quorum intact | Reconnect and resume from `last_revision`, falling back to full snapshot | Hold unexpired lease until `expires_at_ms`; resync on reconnect | Bounded recovery without traffic blackhole |
| Minority partition (node cannot reach $Q$ voters) | Quorum lost on minority | Renewals fail; writer MUST step down to read-only before `local_deadline` | Refuse new RW traffic once `expires_at_ms` elapses | Zero split-brain writes |
| Majority of voters offline (cluster-wide quorum loss) | Quorum lost cluster-wide | All renewals fail; every writer halts writes at `local_deadline`; NO promotions | All RW listeners fail closed (`503` / TCP close); RO reads serve ONLY if `stale_reads=allow` explicitly configured | Placement frozen; zero divergent state |
| Partition heals after majority elected new writer ($E+1$) | Quorum restored | Former primary ($E$) observes $E+1 > E$, stays demoted, resyncs as replica | All traffic pinned to $E+1$; stale $E$ connections already drained | Strict linearizable history |

A node MUST NEVER fall back to uncoordinated local-primary mode when configured for an HA profile ($N \ge 3$). Silent degradation from HA to split-brain single-node writes is FORBIDDEN.

#### 1.6 Canonical `/v1/ha` Control Surface

Per [HIP-0119](./hip-0119-hanzo-service-conventions.md) and [HIP-0128](./hip-0128-resource-surface-standard.md), infrastructure HA status and operator controls MUST be exposed under `/v1/ha` (never `/api/ha` or `/__local/ha`):

| Method & Path | Auth / Scope | Purpose |
|---|---|---|
| `GET /v1/ha` | Local operator / authenticated IAM admin | Current quorum status, `current_term`, active leases per domain, local `high_water_epochs`, and latest primary probe verdicts |
| `GET /v1/ha/leases/{domain}` | Local operator / Ingress watcher | Authoritative `WriterLease` record and `mod_revision` for `domain` |
| `POST /v1/ha/grant` | SuperAdmin / local operator (ledger-audited) | Explicit operator lease grant for `{"domain":"sql"|"kv"|"datastore"|"s3"|"git"}`; enforces verified primary and non-preemption |
| `POST /v1/ha/step-down` | SuperAdmin / local operator (ledger-audited) | Voluntary immediate lease release and writer demotion for planned maintenance |
| `GET /healthz`, `GET /readyz` | Operational listener | Process liveness (`/healthz`) vs. quorum-and-dependency readiness (`/readyz`, returns `503` on quorum loss) |

### 2. Two Consensus Domains: Local Quasar HA (`:9999` / UDS) vs. Hanzo Network L1 (`chainId 36963`)

#### 2.1 Orthogonal Consensus Domains

Operational infrastructure coordination and economic blockchain settlement solve distinct failure models, latency budgets, and partition semantics. They MUST remain architecturally, operationally, and cryptographically separate as **two consensus domains**:

| Property | Domain 1: Local Quasar HA (`:9999` / UDS, Operational Coordination) | Domain 2: Hanzo Network L1 (`chainId 36963`, Economic Finality & Settlement) |
|---|---|---|
| Primary Role | Cluster membership, writer leases, monotonic fencing epochs, KV/PubSub/SQL/Datastore/S3/Git/Base-HA/Cloud coordination, Ingress failover | Epoch-based economic finality, PoAI Merkle root anchoring, `$AI` coin emission & settlement, operator staking, verifiable fault-proof slashing ([HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0020](./hip-0020-blockchain-node-standard.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) |
| Wire Endpoint & Asset | Native Pure-PQ binary ZAP on **`:9999`** / UDS (`zap://chain.zt`, zero internal gRPC; [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)) | Hanzo Network L1 (`chainId 36963` Mainnet / `36962` Testnet), native **`AI`** coin |
| Primary Failure Model | Crash-fault majority (Pure-PQ certified): $Q = \lfloor N/2 \rfloor + 1$ | Byzantine fault tolerance: $n = 3f + 1$, $Q_{\text{BFT}} = \lfloor 2n/3 \rfloor + 1$ |
| Minimum Hosts for $f = 1$ Liveness | **3** independent physical hosts ($Q = 2/3$) | **4** independent failure domains ($Q_{\text{BFT}} = 3/4$) |
| State Size & Cadence | Kilobytes of lease/placement metadata; sub-second heartbeats | Immutable ledger blocks; epoch-based Merkle commitments & settlement |
| Partition Behavior | **Continues operating locally on WAN/L1 partition**; local leases, dataservices, and workloads stay live while L1 anchors spool in the durable binary outbox (§4.5.3) | Continues finalizing across connected $\ge Q_{\text{BFT}}$ validators; **MUST NEVER slash** a partitioned operator on partition or timeout alone (§4.5.4) |
| Keys & Identity | Cluster Pure-PQ mTLS & voter identity ([HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)) | Dedicated validator staking + unified `FIPS 204 ML-DSA-65` PoAI & attester keys (§4.5.1, [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) |

Normative cross-domain decoupling rule:
- **Local Quasar HA (`:9999` / UDS) MUST continue operating locally during any WAN or Hanzo Network L1 partition.** Loss of connectivity to `chainId 36963` RPC or A-chain validators MUST NOT revoke healthy local writer leases, halt local KV/PubSub/SQL/Datastore/S3/Base-HA/Cloud operations, or drop compute receipts. Pending epoch commitments and settlement envelopes MUST buffer in the durable binary outbox (§4.5.3) and settle idempotently once L1 reachability is restored.

#### 2.2 Failure-Domain Proof: Why Four $3/4$-Quorum Validators Require Four Independent Failure Domains

Let a blockchain chain configure $n = 4$ equal-weight validators $V = \{v_1, v_2, v_3, v_4\}$ with BFT finality threshold $Q_{\text{BFT}} = \lfloor 2(4)/3 \rfloor + 1 = 3$ (75% voting weight).

Suppose an operator deploys $V$ across only $H = 3$ physical hosts $\{h_1, h_2, h_3\}$.

1. By the Pigeonhole Principle, at least one host $h^* \in \{h_1, h_2, h_3\}$ MUST host at least $\lceil 4/3 \rceil = 2$ validators (say $v_1$ and $v_2$).
2. A single physical host failure of $h^*$ (power loss, kernel panic, NVMe failure, NIC failure, or OS reboot) simultaneously removes both $v_1$ and $v_2$ from the active validator set.
3. The remaining live voting weight is $4 - 2 = 2 < 3 = Q_{\text{BFT}}$.
4. Therefore, **a single physical host failure halts block finality across the entire chain**, even though the infrastructure HA quorum on $\{h_1, h_2, h_3\}$ retains $2/3 \ge Q$ voters and continues serving SQL, KV, S3, Cloud, and Ingress without interruption.

```text
  INVALID for f=1 BFT (3 physical hosts, 4 validators):
    Host 1: [hanzod-ha-1] [val-1, val-2]  <-- failure of Host 1 drops 2/4 validators -> BFT HALT (2 < 3)
    Host 2: [hanzod-ha-2] [val-3]         <-- Infra HA quorum survives (2/3), Chain HALTS
    Host 3: [hanzod-ha-3] [val-4]

  VALID for f=1 BFT (4 independent failure domains, 4 validators):
    Domain 1: [hanzod-ha-1] [val-1]       <-- failure of ANY 1 domain leaves 3/4 validators -> BFT LIVE
    Domain 2: [hanzod-ha-2] [val-2]
    Domain 3: [hanzod-ha-3] [val-3]
    Domain 4: [witness/val] [val-4]       <-- 4th independent physical host / zone / operator
```

#### 2.3 Normative Failure-Domain Placement Rules

1. **BFT liveness requires $n$ independent failure domains**: Any production chain claiming $f$-fault BFT liveness with quorum $Q_{\text{BFT}} = \lfloor 2n/3 \rfloor + 1$ MUST distribute validator voting weight across independent failure domains such that removing ANY $f$ failure domains leaves strictly $\ge Q_{\text{BFT}}$ active voting weight. In particular, an equal-weight 4-validator chain targeting $f = 1$ MUST run on at least **4** independent physical hosts or fault zones.
2. **No double-validator anti-pattern on 3 hosts**: Automated deployment templates and operator reconcilers MUST NOT pack two equal-weight BFT validators onto one physical host while advertising $N - 1$ BFT fault tolerance. When only 3 physical hosts are available:
   - Infrastructure HA (`ha-3`) achieves full $N - 1$ ($2/3$) crash fault tolerance.
   - Blockchain validators MUST either (a) add a 4th independent failure domain (physical host or remote witness validator) to satisfy $3/4$ BFT liveness, or (b) explicitly declare non-BFT dev/staging single-operator mode with warning diagnostics.
3. **Never share validator signing keys via HA replication**: Validator private keys MUST NEVER be replicated across hosts for active-active failover; running two instances with the same validator key causes double-signing (equivocation) and slashing. Each validator is bound to one failure domain; HA survives a validator loss through the BFT quorum of the remaining $\ge 3f$ validators, NOT by migrating a validator key across hosts.

### 3. Standard Dataservice HA Contracts

Every stateful Hanzo dataservice MUST conform to the common HA contract matrix below. All storage and control traffic between nodes MUST use authenticated Pure-PQ ZAP (`TLS 1.3 + FIPS 203 MLKEM1024 + FIPS 204 ML-DSA-65/87`, zero `P-256`, zero `TLS 1.2` per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)) over private/overlay interfaces; no dataservice port may be exposed directly to the public internet.

| Dataservice | Canonical Repo & CRD | Primary Verification Probe (Local, Authenticated) | Replication & Arch Rule | Write Fencing Mechanism | Quorum-Loss Behavior |
|---|---|---|---|---|---|
| **SQL** | `hanzoai/sql` ([HIP-0402](./hip-0402-sql-crd.md)) | `SELECT pg_is_in_recovery()` returns `false` | Physical WAL streaming for homogeneous arch; logical replication (or homogeneous pool) across mixed `x86_64`/`arm64` | Ingress RW `quasarHA` fence + `default_transaction_read_only = on` on demotion + `hanzo_ha_epoch` check | RW fails closed (`503`/disconnect); RO serves only if policy allows |
| **KV** | `hanzoai/kv` ([HIP-0403](./hip-0403-kv-crd.md), [HIP-1324](./hip-1324-kv-buckets-of-versioned-values.md)) | `ROLE` returns `master` | Primary-to-replica streaming + AOF (`appendonly yes`); `min-replicas-to-write 1` in HA | Ingress KV `quasarHA` fence + `REPLICAOF` demotion on lease expiry; Sentinel advisory only | Primary halts writes on lease loss or replica shortage; Ingress closes RW |
| **Datastore** | `hanzoai/datastore` ([HIP-0401](./hip-0401-datastore-crd.md), [HIP-1240](./hip-1240-o11y-the-observability-plane.md)) | Local replica health + Keeper/Quasar session active | Replicated columnar tables coordinated by shared Quasar metadata; `insert_quorum >= 2` in HA | Idempotent block deduplication keyed on `(event_id, epoch)` + Quasar metadata lock | New quorum inserts fail closed; local O11y ingest spools durably for replay |
| **S3** | `hanzoai/s3` ([HIP-0405](./hip-0405-s3-crd.md), [HIP-1165](./hip-1165-s3-buckets-and-objects.md)) | Local volume/filer health + fenced SQL/Quasar metadata check | Cross-domain volume replication (min 2 failure domains, e.g. rack-aware `010` or erasure coding) + quorum master | Conditional object CAS (`If-Match` / `If-None-Match` / generation match) for WAL/lease fences | Writes fail closed if replication quorum or metadata lease unavailable |
| **Git** | `hanzoai/git` ([HIP-1232](./hip-1232-git-repository-hosting.md)) | Fenced SQL primary + active repo writer lease (`git` domain) | Metadata in fenced `hanzoai/sql`; LFS/packages in replicated `hanzoai/s3`; ref+packfile sync or fenced `hanzoai/disk` | Pre-receive hook verifies active `epoch` before updating any ref; single writer per repository | `git-receive-pack` (push) fails closed (`503`); `git-upload-pack` (clone) MAY remain read-only |

#### 3.1 SQL HA Contract (`hanzoai/sql`)

1. **Primary verification**: `hanzod` MUST probe local SQL via authenticated connection (`conninfo` loaded from a mode-`0600` file, never hardcoded credentials) executing `SELECT pg_is_in_recovery()`. A node returning `true`, error, or timeout MUST NOT acquire or renew the `sql` lease.
2. **Heterogeneous CPU architecture safety**: PostgreSQL binary `PGDATA` and physical WAL streaming are architecture-dependent. In mixed `x86_64` + `arm64` clusters, cross-architecture replicas MUST use logical replication (or pair physical standbys strictly within identical CPU architectures) so promotion never encounters incompatible binary page formats.
3. **Zero split-brain promotion**: Before promoting a standby to primary, the former primary's `sql` lease MUST be expired in the Quasar quorum (or confirmed fenced/demoted to `default_transaction_read_only = on`). Promotion MUST advance `epoch` via CAS before `hanzoai/ingress` routes RW traffic to the new primary.
4. **Local OSS single-node mode**: Under `local` ([HIP-0117](./hip-0117-cloud-in-a-box.md) Mode 1), a single `hanzoai/sql` instance or embedded encrypted SQLite ([HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md)) operates with local epoch `1` and zero external dependencies.

#### 3.2 KV HA Contract (`hanzoai/kv`)

1. **Primary verification**: `hanzod` MUST authenticate and execute `ROLE` against the local KV instance; only a verified `master` role with healthy replication satisfies the probe.
2. **Single writer authority**: External Sentinel or gossip daemons MUST NOT override or inject writer leases into `hanzoai/ha`. Quasar lease ownership is the sole authority for Ingress KV RW routing.
3. **Write durability in HA**: HA profiles MUST enable `appendonly yes`, `appendfsync everysec` (or `always`), and `min-replicas-to-write 1` with `min-replicas-max-lag` strictly less than `lease_ttl_ms`, preventing a partitioned primary from acknowledging un-replicated writes.

#### 3.3 Datastore HA Contract (`hanzoai/datastore`)

1. **No second coordination island**: Replicated Datastore tables MUST coordinate DDL and part merges through the shared Quasar-backed coordination layer rather than deploying an isolated, unmonitored secondary consensus cluster.
2. **Idempotent ingestion**: Telemetry and compute receipt writes into `event.*` tables MUST carry deterministic unique keys (`event_id` or `receipt_id`) so retries during node failover produce zero duplicate rows.
3. **Graceful single-node degradation**: In `local` mode, if the columnar Datastore process is absent, analytics queries degrade fail-closed (`503`) on `/v1/o11y` query endpoints while core IAM, Cloud, and local receipt spooling continue unaffected ([HIP-0117](./hip-0117-cloud-in-a-box.md)).

#### 3.4 S3 Object Storage HA Contract (`hanzoai/s3`)

1. **Failure-domain placement**: Volume servers MUST be labeled by independent failure domain (`rack` / `zone` / `host`). Replicated writes MUST commit copies across at least two distinct failure domains before returning `200 OK`, guaranteeing zero committed object loss on single-host failure.
2. **Filer metadata durability**: S3 filer metadata MUST reside in fenced `hanzoai/sql` (or Quasar-replicated metadata store), never in a single-node local file in HA profiles.
3. **Conditional CAS primitive**: `hanzoai/s3` MUST honor HTTP `If-Match` and `If-None-Match` conditional headers atomically so higher-layer write fences (including [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md) per-shard epoch CAS and PoAI epoch archive publishing) reject stale-epoch writes deterministically.
4. **One placement authority.** Commit the desired copy count, failure-domain
   policy, topology revision and monotonically increasing policy version in
   this same Quasar group. Apply a policy change with an expected-version
   comparison and an unexpired S3 lease in one transaction. No independent
   S3 election or local fallback may authorize a mutation. A lease must
   survive validation through the storage commit. An epoch number alone
   is insufficient. Keep coordination records small. Transfer payloads
   directly between storage nodes.
5. **Dynamic placement.** Distinguish a new allocation default from migration
   of existing data. Preview each migration against free bytes, reserved
   headroom, current placements, links, lag and verified independent domains.
   Reject infeasible targets. Rate-limit copies per node, pause under pressure,
   persist progress and resume from verified offsets. Add, verify and commit
   the replacement before considering removal. Never discard a divergent or
   last healthy copy. Quarantine conflicts for explicit reconciliation.
   A change to the Kubernetes replica count never changes object durability.
6. **Operational evidence.** Track desired, observed and verified placements
   separately, with policy revision, lease epoch, oldest unreplicated change,
   bytes outstanding and last progress. Readers must have independent wakeup
   lifetimes even when names match. On disconnect resume from acknowledged
   offsets with bounded backoff. Never advance a failed replay or poll a closed
   channel. Test duplicate subscriptions, reconnect storms, lost quorum and
   concurrent old and new writers. Compare steady and recovering CPU, I/O and
   replication progress at the same load.
7. **VM snapshots.** HIP-1146 §R3.1 uses the same authority to bind a sealed
   manifest digest, generation and verified HIP-1342 Disk cut. Publish only
   after the bytes meet the configured durability policy. Prove recovery
   across a host failure before claiming the portable profile.

#### 3.5 Git Storage HA Contract (`hanzoai/git`)

1. **Stateless web/API, fenced ref writes**: Git HTTP/SSH frontends MAY run active-active across all nodes behind `hanzoai/ingress`, backed by fenced `hanzoai/sql` (issues, permissions, Factory queue per [HIP-1481](./hip-1481-factory-coordination-plane.md)) and replicated `hanzoai/s3` (LFS, packages, OCI layers, CI artifacts).
2. **Single-writer ref integrity**: Every `git-receive-pack` mutation MUST execute on the node holding the active Quasar writer lease for `git` (or `git/<repo_shard>`), verified inside the server-side `pre-receive` gate. Commits and ref updates MUST replicate to at least one standby failure domain (or commit to fenced replicated storage per [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md)) before returning push success.
3. **Fail-closed on lease loss**: If the `git` writer lease expires or quorum is lost, push endpoints MUST return `503 Service Unavailable`; divergent ref histories across nodes are FORBIDDEN.

### 4. O11y-to-Proof-of-AI Verified Compute Receipt Schema

This section specifies the canonical bridge between [HIP-1240](./hip-1240-o11y-the-observability-plane.md) (`/v1/o11y`), [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) (`ML-DSA-65` node identity), and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) (A-chain Proof-of-AI attestation and EVM precompile settlement).

```text
  Inference / Agent / Training Runtime (hanzod / hanzo-engine / enso / cloud)
       │  1. Execute workload, measure tokens + compute_ms, sign v1 ML-DSA-65 receipt
       ▼
  O11y Plane (/v1/o11y, event.compute_receipt)
       │  2. Verify v1 ML-DSA-65 sig, check (node_id, nonce) & receipt_id uniqueness,
       │     validate issued_at_unix skew & epoch window, persist in replicated Datastore/S3
       ▼
  Epoch Aggregator (on epoch close: t >= epoch_end + grace_window)
       │  3. Sort receipts by receipt_id, build Merkle root + recordsRoot,
       │     archive bundle to S3, submit EpochCommitment + proofs to A-chain
       ▼
  Lux A-Chain (aivm, HIP-1479)
       │  4. Verify node certs, quality scores, Merkle commitment & epoch budget;
       │     emit canonical 274-byte strict-PQ signed lux/poai/record/v2
       ▼
  Destination EVM Chain Precompile (0x0300000000000000000000000000000000000000)
       │  5. Verify PQ envelope, destChain, era/epoch bounds, unspent claimId;
       │     credit user & provider idempotently (ErrAlreadyClaimed on replay)
       ▼
  Proposed settlement limits under Draft HIP-1479
  2T AI ceiling = 1T DAO (VEST_100Y) + 1T fair mining (including accepted replay once)
```

#### 4.1 Canonical Signed Compute Receipt (`hanzo-receipt-v1`, `version = 1`)

Every inference, training, embedding, or verifiable agent compute unit eligible for Proof-of-AI accounting MUST emit one canonical **v1** compute receipt matching `hanzo.ai/o11y/pkg/poaireceipt/receipt.go` byte-for-byte (`version = 1`, `sig_alg = "ml-dsa-65"`), generalized across all 16 autonomous compute workload types by `ReceiptEnvelopeV1` in [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §2:

| Field | Wire Type | Normative Requirement |
|---|---|---|
| `version` | `uint32` | MUST equal `1` (the single canonical v1 standard; non-v1 and unsigned payloads MUST be rejected) |
| `sig_alg` | `string` | MUST equal `"ml-dsa-65"` (NIST FIPS 204 ML-DSA-65) |
| `receipt_id` | `string` | Derived: `"rcpt-" + payload_sha256[:16]` (21 ASCII bytes) |
| `node_id` | `string` | Derived: `"node-" + hex(sha256(ml_dsa_65_pubkey)[:8])` bound to a valid [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) workload identity |
| `public_key_b64` | `string` | Standard Base64 encoding of the raw 1,952-byte NIST FIPS 204 ML-DSA-65 public key (`ml_dsa_65_pubkey`) |
| `network` | `string` | Target network identifier (e.g., `hanzo/mainnet`, `hanzo/testnet`); MUST match verifier network |
| `workload_id` | `string` | Non-empty deterministic workload/request identifier (`1..128` bytes) |
| `model` | `string` | Non-empty approved model identifier (`1..256` bytes, trimmed non-empty) |
| `model_hash` | `string` | Normalized 64-character lowercase hex SHA-256 digest of executed model weights/manifest (`lower(strip_0x(trim(model_hash)))`, 32 bytes) |
| `input_tokens` | `uint64` | Measured input/prompt token count (`input_tokens + output_tokens >= 1`) |
| `output_tokens` | `uint64` | Measured output/completion token count (`input_tokens + output_tokens >= 1`) |
| `compute_ms` | `uint64` | Measured wall-clock compute duration in milliseconds (`>= 1`) |
| `epoch` | `uint32` | Epoch index within the active emission era ([HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) |
| `issued_at_unix` | `int64` | Execution completion UTC Unix timestamp in seconds (`<= now_unix + 60` s; within bounded `max_age_sec` and active epoch window) |
| `nonce` | `string` | Non-empty per-node unique replay nonce (`1..128` bytes) persisted across restarts |
| `payload_sha256` | `string` | Derived: `hex(sha256(preimage))` (64 lowercase hex chars) |
| `signature_b64` | `string` | Standard Base64 encoding of the 3,309-byte FIPS 204 ML-DSA-65 signature over `"hanzo-receipt-v1:" + payload_sha256` with empty context (`ctx = empty`) |

Canonical v1 derivation and signing formulas (byte-for-byte with `hanzo.ai/o11y/pkg/poaireceipt/receipt.go`):

```text
node_id        = "node-" + hex(sha256(ml_dsa_65_pubkey)[:8])
preimage       = join("\n", [
                   "hanzo-receipt-v1",
                   sig_alg,
                   node_id,
                   network,
                   workload_id,
                   model,
                   lower(strip_0x(model_hash)),
                   input_tokens,
                   output_tokens,
                   compute_ms,
                   epoch,
                   issued_at_unix,
                   nonce
                 ])
payload_sha256 = hex(sha256(preimage))
receipt_id     = "rcpt-" + payload_sha256[:16]
signature      = ML-DSA-65.Sign(sk, "hanzo-receipt-v1:" + payload_sha256, ctx=empty)
```

Normative signing rules:

1. **Strict post-quantum v1 identity**: Receipts MUST carry `version = 1` and `sig_alg = "ml-dsa-65"` (FIPS 204 ML-DSA-65, 1,952-byte public key, 3,309-byte signature, empty context `ctx = empty`). Non-v1 receipts, unsigned receipts, and classical signatures (`Ed25519`, `ECDSA`, `RSA`) MUST be rejected at Cloud ingestion, O11y ingest, epoch aggregation, and A-chain verification.
2. **Exact preimage & digest binding**: Integers in `preimage` (`input_tokens`, `output_tokens`, `compute_ms`, `epoch`, `issued_at_unix`) are formatted in canonical base-10 ASCII with no leading zeros or whitespace, separated by `"\n"` (`0x0a`). Verifiers MUST recompute `node_id`, `payload_sha256`, and `receipt_id` independently from `public_key_b64` and `preimage`, and verify `signature_b64` over `"hanzo-receipt-v1:" + payload_sha256` with `ctx = empty`. Modifying any single byte of `model`, `model_hash`, token counts, `compute_ms`, `network`, `epoch`, `issued_at_unix`, or `nonce` MUST fail verification (`ErrTampered` / `ErrInvalidSignature`).
3. **Fail-closed node & model registries**: When configured with `allowed_nodes` (`node_id -> public_key_b64`) or `approved_models` (`model -> 64-hex model_hash`), O11y MUST fail closed on unknown nodes (`ErrUnknownNode`), unapproved models (`ErrUnapprovedModel`), or mismatched weight digests (`ErrModelHashMismatch`).
4. **No secrets or raw prompts**: A compute receipt MUST NEVER include raw prompt text, completion text, API keys, or tenant PII; it carries only cryptographic digests, identifiers, and numeric telemetry measurements.

#### 4.2 Replay Protection

Replay attacks MUST be defeated at three independent boundaries:

1. **Node & O11y ingest boundary**:
   - Each node MUST persist its `nonce` high-water state to durable local storage before emitting a signed receipt.
   - O11y ingest (`/v1/o11y/poai/receipts`, writing `event.compute_receipt`) MUST reject any receipt with: (a) `version != 1` or `sig_alg != "ml-dsa-65"` or invalid ML-DSA-65 signature over `"hanzo-receipt-v1:" + payload_sha256` (`ctx = empty`), (b) derived `node_id`, `payload_sha256`, or `receipt_id` mismatch (`ErrTampered`), (c) `receipt_id` already present in `event.compute_receipt` with a conflicting payload or duplicate `(node_id, nonce)`, (d) `compute_ms == 0` or `input_tokens + output_tokens == 0`, or (e) `issued_at_unix > now_unix + 60` (`ErrFutureReceipt`), expired beyond `max_age_sec` (`ErrStaleReceipt`), or targeting an already-closed epoch.
2. **A-chain verifier boundary ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md))**:
   - The A-chain aggregates verified receipts per `(era, epoch, node_id, provider_addr, user_addr, dest_chain_id)` into a deterministic claim identity:
     `claimId = SHA3-256("lux/poai/claim/v1" || node_id || epoch_claim_nonce)`
     where `epoch_claim_nonce = SHA3-256("hanzo/poai/epoch-claim/v1" || era || epoch || provider_addr || user_addr || receipts_merkle_root)`.
   - The A-chain MUST issue at most one 274-byte `lux/poai/record/v2` per `claimId` and MUST reject any re-submission of a closed epoch or previously included `receipt_id`.
3. **Destination EVM precompile boundary**:
   - The precompile at `0x0300000000000000000000000000000000000000` enforces `destChain == block.chainid`, `block.timestamp <= expiry`, `seq >= seqFloor`, and marks `claimId` permanently spent in chain state, reverting any replay with `ErrAlreadyClaimed`.

#### 4.3 Deterministic Merkle Epoch Commitment

At epoch close (`now >= epoch_end + grace_window_sec`, default `grace_window_sec = 300`), the O11y PoAI aggregator seals the epoch deterministically:

1. **Canonical ordering**: Collect all valid, deduplicated receipts for `(era, epoch)` and sort them strictly ascending by `receipt_id` (ASCII byte lexicographic order over `"rcpt-" + payload_sha256[:16]`).
2. **Domain-separated binary Merkle tree**:
   - Leaf hash (`0x00` domain prefix):
     `leaf_i = SHA3-256(0x00 || receipt_id || payload_sha256 || node_id || model_hash || input_tokens || output_tokens || compute_ms)`
   - Internal node hash (`0x01` domain prefix, sorted-pair):
     `node = SHA3-256(0x01 || min(left, right) || max(left, right))`
   - Odd leaf promotion: if a level has an odd number of nodes, the trailing node is promoted unchanged to the next level (no duplicate-leaf padding, preventing second-preimage malleability).
   - Empty epoch root: `bytes32(0)`.
3. **Commitment record (`event.poai_epoch_commitment`)**:

```text
EpochCommitment {
    network              : string    // target network (e.g. "hanzo/mainnet")
    era                  : uint32
    epoch                : uint32
    dest_chain           : uint64    // target EVM chainId (36963 mainnet / 36962 testnet)
    merkle_root          : bytes32   // SHA3-256 Merkle root over all v1 receipts in epoch
    records_root         : bytes32   // keccak256 sorted-pair root aligned with HIP-1479 claimsRoot
    receipt_count        : uint64
    total_requests       : uint64
    total_work           : uint64
    total_input_tokens   : uint64
    total_output_tokens  : uint64
    total_compute_ms     : uint64
    total_gross_wei      : string
    total_fee_wei        : string
    epoch_budget_wei     : string
    archive_s3_sha256    : bytes32   // SHA-256 of canonical compressed receipt bundle in S3
    closed_at_unix       : uint64
}
```

4. **Verifiable archival**: The sealed `EpochCommitment` and canonical receipt bundle MUST be stored in `event.poai_epoch_commitment` (Datastore) and replicated `hanzoai/s3` using conditional `If-None-Match: *` write-once semantics so any node, A-chain validator, or independent auditor can verify any receipt's inclusion in $O(\log M)$ hashes.

#### 4.4 Idempotent On-Chain Settlement

Every stage of the O11y $\rightarrow$ A-chain $\rightarrow$ EVM pipeline MUST be safely retryable under crashes, network partitions, or HA failover:

1. **O11y receipt ingest (`POST /v1/o11y/poai/receipts`)**: Submitting an identical signed receipt (`same receipt_id`, byte-identical payload) returns `200 OK` (`idempotent_duplicate: true`) without double-counting; submitting a different payload with a colliding `receipt_id` or `(node_id, nonce)` MUST return `409 Conflict`.
2. **Epoch commitment submission**: Submitting the same `(era, epoch, receipts_merkle_root)` commitment to the A-chain is idempotent; submitting a conflicting root for a sealed `(era, epoch)` is rejected.
3. **Precompile settlement (`mint(envelope)`)**: Because [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) binds `claimId`, `destChain`, `era`, `epoch`, `gross`, `fee`, and `seq` inside the strict-PQ signed record and records `claimId` in the destination chain's spent set, any relayer may retry `mint(envelope)` after timeout or failover. Exactly one transaction succeeds and credits `user` and `provider`; every duplicate call reverts cleanly with `ErrAlreadyClaimed`.
4. **O11y settlement ledger**: O11y records the finalized transaction hash and finalized block number in `event.poai_settlement` keyed by `claimId` ONLY AFTER verifying on-chain execution success (`status == 0x1`) and finalized block height on Hanzo Network L1 (`chainId 36963`, §4.5.2), closing the observability loop from execution span to verified on-chain finality.

#### 4.5 Production Sign-Off Invariants (Mandatory Pre-Settlement Gates)

**Production mining payouts and automatic slashing remain HELD until end-to-end verification of canonical v1 receipts (`hanzo-receipt-v1`, `version = 1`, `sig_alg = "ml-dsa-65"`), durable replayable outbox, and verified `chainId 36963` finality passes.** Economic `$AI` settlement and automatic slashing on Hanzo Network L1 (`chainId 36963`) MUST remain disabled until ALL FOUR of the following production sign-off invariants are implemented, verified by automated end-to-end conformance tests, and enforced identically across Cloud, O11y, `hanzod`, and the Quasar anchor dispatcher:

1. **Unified FIPS 204 `ML-DSA-65` Canonical v1 PoAI Receipt Signatures (Zero `Ed25519` Split)**:
   - Every PoAI compute receipt emitted by ANY node — Hanzo production clusters AND external/community operators alike — and submitted to Cloud ingestion (`/v1/zap` `MethodNetworkReceiptSubmit = 0x0203` per [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) or `/v1/o11y/poai/receipts`) MUST conform byte-for-byte to canonical **v1** (`hanzo-receipt-v1`, `version = 1`, `sig_alg = "ml-dsa-65"`, §4.1) carrying a valid **NIST FIPS 204 `ML-DSA-65`** signature (`1,952`-byte public key, `3,309`-byte signature, empty context `ctx = empty`) over `"hanzo-receipt-v1:" + payload_sha256`.
   - Maintaining a classical `Ed25519` path for community or legacy nodes alongside `ML-DSA-65` for production nodes — or accepting non-v1 receipts — is **FORBIDDEN**. Cloud ingestion, O11y ingest, epoch aggregators, and A-chain verifiers MUST unconditionally reject `Ed25519`, `ECDSA`, `RSA`, non-v1, and unsigned receipts.
2. **Verified On-Chain Finality Before Confirmed Settlement**:
   - Receiving a transaction hash from `eth_sendRawTransaction` (or mempool submission acceptance) MUST NEVER mark a PoAI anchor or settlement as confirmed.
   - The Quasar anchor dispatcher, Cloud, and O11y (`event.poai_settlement`) MUST transition a settlement record to `confirmed` ONLY AFTER querying Hanzo Network L1 (`chainId 36963`) and verifying BOTH:
     - the transaction receipt is present and reports **`status == 0x1`** (a receipt with `status == 0x0` MUST be recorded as reverted/failed for deterministic reconciliation and MUST NEVER be marked confirmed), AND
     - the receipt's `blockNumber` is less than or equal to the chain's **finalized block height** on `chainId 36963`.
3. **Durable, Replayable Binary Outbox with Idempotent Settlement**:
   - The Quasar anchor dispatcher MUST write every sealed `EpochCommitment` and L1 settlement envelope into a **durable, `fsync`-backed binary outbox** (persisted in ZapDB / replicated storage with zero JSON serialization) BEFORE attempting L1 submission or acknowledging completion.
   - Under channel saturation, RPC backpressure, WAN/L1 partition, or process crash/restart, the dispatcher MUST drop **zero** outbox records. On restart or reconnect, it MUST replay every unconfirmed outbox entry in deterministic order using its immutable idempotency key `(era, epoch, claimId)` until verified on-chain finality (§4.5.2) is recorded (or `ErrAlreadyClaimed` confirms a previously finalized on-chain execution).
4. **Verifiable Cryptographic Fault-Proof Slashing (Zero Partition/Timeout Slashing)**:
   - Slashing an operator's staked `$AI` on Hanzo Network L1 (`chainId 36963`) MUST require an objective, independently verifiable **cryptographic fault proof** validated on-chain — specifically: (a) two conflicting `ML-DSA-65`-signed v1 receipts or equivocating consensus votes for the same `(node_id, nonce)` or `(height, round)`, (b) a cryptographically invalid Merkle commitment or inclusion proof signed by the operator, or (c) a cryptographically attested failure of a deterministic QoS verification challenge ([HIP-0095](./hip-0095-qos-challenge-system.md)).
   - A **network partition, WAN outage, L1 RPC unavailability, or transient heartbeat/settlement timeout alone MUST NEVER slash operator stake**. Partitioned nodes continue local operational service under Domain 1 (`:9999` / UDS) and flush their durable binary outbox (§4.5.3) upon reconnection without economic penalty.

#### 4.6 Equal-Footing Operator Principle

**Hanzo production runs as the first operator on the exact same protocol, transport, receipt schema, verification rules, and settlement contract as every external and community operator:**

1. **Identical wire protocol and schema**: Hanzo production nodes emit the exact same canonical v1 (`hanzo-receipt-v1`, `version = 1`, `sig_alg = "ml-dsa-65"`) receipt signed with `FIPS 204 ML-DSA-65` over the same `/v1/zap` (`0x0203`) / `/v1/ws` `ZapClient` transport ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)) as external/community operators.
2. **Zero privileged bypasses**: Cloud ingestion, O11y receipt validation, epoch Merkle aggregation, A-chain verification, and the `chainId 36963` settlement contract MUST apply identical signature verification, replay bounds, quality scoring, finality checks, and cryptographic fault-proof slashing rules to Hanzo-operated nodes and external/community nodes alike. Privileged unsigned ingestion routes, allow-listed signature exemptions, or separate settlement contracts for Hanzo production are FORBIDDEN.

### 5. Local OSS Edition Portability Contract

To guarantee clean, vendor-neutral open-source reproducibility ([HIP-0135](./hip-0135-what-is-public.md)):

1. **Zero hardcoded topology**: Public OSS repositories (`hanzoai/*`), container images, Compose files, systemd templates, and Kubernetes manifests MUST NOT contain hardcoded private hostnames, RFC 1918 LAN IP literals tied to private deployments, private container registry namespaces, or embedded credentials.
2. **Declarative peer injection**: Cluster peers, datastore connection files, and coordination endpoints MUST be injected solely via environment variables, declarative configuration files, or DNS discovery. Documentation and conformance tests MUST use loopback (`127.0.0.1`, `::1`) or RFC 5737 documentation IP blocks (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`).
3. **One binary, composable profiles**: Local OSS operators MUST be able to run the identical `hanzod`, `hanzoai/cloud`, `hanzoai/ingress`, `hanzoai/sql`, `hanzoai/kv`, `hanzoai/datastore`, `hanzoai/s3`, and `hanzoai/git` public images across `local` (1 node), `ha-3` (3 nodes), and `ha-bft` ($\ge 4$ independent failure domains) by changing only declarative topology configuration.

### 6. Verified Empirical Qualification and Held Production Cutover Gates

This section records reproducible verification receipts gathered across the public repositories implementing HIP-1482 and its companion compute/storage standards ([HIP-1146](./hip-1146-sandbox-compute-primitive.md), [HIP-0405](./hip-0405-s3-crd.md), [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md)). Proven measurements are strictly separated from production cutovers that remain held pending operational gates.

#### 6.1 Measured Receipts (Proven)

| Subsystem & Public Source | Measured Evidence | Scope & Verification Conditions |
|---|---|---|
| **Pure-PQ ZAP, Quasar HA & ZapDB core microbenchmarks** (`zap-proto.io/go@v1.9.7`, `hanzo.ai/ha@v1.1.3`, `factory.hanzo.ai/luxdao/zapdb@v1.10.7`, measured `2026-12-17`) | Pure-PQ mTLS handshake (`TLS 1.3 + MLKEM1024 + ML-DSA-65`): **`2.04 ms`**; parallel ZAP unary RPC: **`46.9k ops/s`**; peak ZAP stream: **`750 MB/s`**; 3-of-4 `ML-DSA-65` Quasar verify: **`1.03 ms`**; certified Quasar HA failover: **`3.43 ms`**; ZapDB `WriteTx`: **`8.2 µs`** vs legacy `bbolt` `16.75 ms` (**`2,033×`** faster) | `Apple M1 Max`, `go1.27.1` (reproducible `go test -bench` receipts codified in [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §5) |
| **Tri-network single-daemon co-validation mesh** (`hanzoai/node` `v0.6.6`, `#113`, `#117`, `#118`, `#120`, measured `2026-12-17 UTC`) | 5 heterogeneous nodes (1 ARM64 Linux GPU node, 2 x86\_64 Linux nodes, 2 Apple Silicon nodes) running 1 unified binary per host (`HANZO_BRAND={hanzo,lux,zoo}`, `HANZO_CHAIN_MULTI=1`): shared Quasar BFT committee `quorum=4/5` (`ML-DSA-65`), **`36/36` connected peers** across all 9 chains, `0` duplicate signers, **100% height parity** (`lux/mainnet` `1,082,822`, `zoo/mainnet` `841`, `hanzo/testnet` `121`), **`600/600` zero-error `:19630` EVM RPCs** (`5.2–16.6 ms` p50 LAN, `28.0–64.3 ms` p50 remote Apple Silicon), live `4/5` `ML-DSA-65` quorum retry-to-finality **`265.7 ms` p50** (`lux/mainnet`), **`402.6 ms` p50** (`zoo/mainnet`), **`387.4 ms` p50** (`hanzo/testnet`) on 60 s heartbeat cadence | Multi-arch live co-validation mesh (`n=20`/chain/node after warmup); unified `/v1/machines` heartbeat + embedded `hanzo-engine` |
| **Native Explorer, AMM Subgraph, DEX, Bridge, Inference & Synthetic Qualify** (measured `2026-12-17 UTC`) | Cluster-local (`20/20` HTTP 200): Explorer `v1.5.59` (9 chains) `/health` **`3.89 ms`** p50, Lux `/v1/stats` **`4.54 ms`**, Hanzo Testnet **`10.93 ms`**, Zoo **`37.40 ms`**; in-process GraphQL AMM subgraphs `cchain/amm` **`3.19–10.32 ms`** p50 (32 pools) and `zoo/amm` **`6.65 ms`** p50; native DEX `trade` (`dex:v1.14.56`) **`3.54 ms`** p50; `lux-bridge` `/api/tokens` **`4.58 ms`** p50 (public HTTPS edge: Explorer `189–216 ms`, AMM `110–125 ms`). Inference on reference ARM64 CUDA: `kai-2` guard **`2.57 ms` p50 / `3.97 ms` p95** (`10/10` 200), `zen7` streaming TTFT **`377.6 ms` p50** / `7.24 tok/s` p50 under shared live load, `api.hanzo.ai/v1/models` **568 models** (`125.5 ms` p50). External synthetic qualify (`09:45:41Z`): **`19/19` PASS**, `0` critical failures (commerce warm catalog `177.8 / 218.6 ms` p50/p95) | Low-impact live production probes (`n=20` cluster-local, `n=10` public HTTPS); live `lux-bridge` currently runs `BRIDGE_CLASSICAL_COMPAT_UNSAFE` pending PQ bridge cutover |
| **Datastore `LP-0400` Keeper adapter on shared Quasar BFT** (`hanzoai/node#121`, `c821fe44`) | Real ZooKeeper / ClickHouse Keeper TCP binary wire server (`keeper_server.rs` + `keeper_adapter.rs`, opt-in `HANZO_HA_KEEPER_LISTEN`) over existing Quasar BFT `StorageBackend` (**zero NuRaft**, zero second voting committee): **`24/24` `ha::tests` PASS** (including 4-voter Full Lux Quasar BFT failover & restart recovery); **live shadow `ReplicatedMergeTree` qualification `8/8` PASS** (2 live Datastore `26.6.1` server replicas backed exclusively by 3 `hanzod ha-serve` Quasar + `LP-0400` Keeper nodes): `ruok=imok`/`isro=rw`/`system.zookeeper`, `ReplicatedMergeTree` CREATE (`is_readonly=0`, `active_replicas=2/2`, `absolute_delay=0`), 100-row watch-driven replication + `SYSTEM SYNC REPLICA` parity (`100` rows / sum `4950`), atomic `multi` dedup (`ZNODEEXISTS` at exact op index), 20 concurrent inserts + `ALTER TABLE` DDL + `OPTIMIZE TABLE FINAL`, `SIGKILL` Keeper failover (both replicas stayed RW and replicated 10 more rows), replica crash + 5 s ephemeral `is_active` reaping (`active_replicas=1`), and dual restart recovery to byte-for-byte parity (`142` rows, checksum `6795489018648345347`) | Shadow-qualified live `ReplicatedMergeTree` proof; production Datastore cutover held pending multi-arch image publication and cutover runbook (see §6.2) |
| **Hanzo S3 replay, idle efficiency & throughput** (`hanzoai/s3#76`, `#77`) | 3-node reconnect soak (4 disconnect/reconnect cycles): **100% SHA-256 convergence in `0.22 s`**, post-reconnect idle CPU `0.0047–0.0073` cores, `0.0 KiB` idle disk I/O, `0` duplicate peer subscriptions. Direct 4–16 MiB PUT after removing triple-MD5 and 4→8 MiB `chunkBufferPool` cliff: 8 MiB NVMe **`3.05×`** (`314.7 -> 960.1 MB/s`), tmpfs **`1,271.3 MB/s`**, 16 MiB 2-volume **`4.14×`** (`222.3 -> 921.1 MB/s`), gateway CPU **`-69%`**, volume CPU **`-46%`** | Reproducible benchmark & soak suite in `hanzoai/s3` |
| **Hanzo S3 Quasar BFT-4 master & Pure-PQ ZAP** (`hanzoai/s3#78`, `#79`) | BFT-4 `ML-DSA-65` Quasar master: **`41.26 ms/op`** fenced allocations, deterministic `placement_plan.go`, fail-closed **HTTP `503`** on quorum loss, verified epoch rollback `1 -> 2 -> 3`; Pure-PQ `ML-KEM-1024 + ML-DSA-65` over `zap-proto v1.9.7` + `hanzoai/ha v1.1.3` | Qualification test suite (`hanzoai/s3#78`, `#79`); live cluster cutover remains held (see §6.2) |
| **Native `hanzo-container` §R9 ARM64 live `/dev/kvm` qualification** (`hanzoai/vm` `main` @ `6c628b795e`, `hanzoai/benchmarks#14`, Science Ledger `canonical: 855`, measured `2026-12-18`/`19`) | Matched `n = 100` (`10` warm-up + `100` measured, `0/100` failures across all 5 ops, reference ARM64 `Linux 7.0.0-1027-nvidia`, NVIDIA GB10, `2 vCPU / 1024 MiB RAM / 8 GiB` sparse ext4, guest `6.12.17`, `root_sha384: 9192fbe0918fb042...`): native `ZAP\x01` `hanzo-container` (`vm-linux`) vs retired `hanzo-kvm` + Cloud Hypervisor `v51.1` — `cold_start` **`239.67 / 485.36 / 578.49 ms`** vs `252.81 / 794.71 / 972.23 ms` (**`1.05×` p50, `1.64×` p95, `1.68×` p99 faster**); `warm_start` **`127.97 / 153.57 / 158.24 ms`** vs `117.82 / 152.16 / 184.06 ms` (**`1.16×` faster p99**); `stop` `22.78 / 48.15 / 66.25 ms` vs `14.08 / 24.03 / 31.75 ms`; `pause` **`0.14 / 0.37 / 0.71 ms`** vs `1.56 / 1.81 / 2.82 ms` (**`11.1×` faster p50**); `resume` (`memory_preserved=true`) **`1.27 / 3.07 / 16.12 ms`** vs `2.42 / 3.16 / 4.26 ms` (**`1.91×` faster p50**); host RSS (`VmRSS` p50/p95, `n=200`) **`49.78 / 55.29 MiB`** (`46.59 MiB` idle, single proc) vs `55.60 / 57.64 MiB` bare CH / `≥ 63.47 MiB` 3-proc Kata stack (**`−21.6%` / `−13.69 MiB`/pod**); footprint **`1.55 MiB`** / `7.15 MiB` vs `38.60 MiB` `hanzo-kvm` / `524.95 MiB` `/opt/kata` (**`25×–338×` smaller**). Offline `microvm_lifecycle.py` exited **`0`** (`SHA-256: 470b4e2901bd9bb02ae8b5af2acceda3e910ae4d87c614779e31202c9d412502`); Ledger Study `hanzo-container-r9-zap-qualification-2026-12`, Run `r9-arm64-zap-20261219T003424Z-8f6883`, Report `SHA-256: 5912ada5bdd2519b1ee0e43af3b83f567fc3f1ce5fe162a4add0b8b1adc7d07b` | Retired transitional `hanzoai/kvm`; `hanzo-container` is sole canonical `RuntimeClass: kvm` backend; legacy `kata-clh` kept solely as pre-cutover rollback during live node rollout until `infra/microvm/node/qualify-kvm-r9.sh` completes on live k3s ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2.1, §R9) |
| **Native microVM developer hardware benchmarks** (`hanzoai/vm#6`, `#8`) | 100 timed samples per supported mode (`2 vCPU / 1 GiB RAM / 4 GiB disk`, `0` failures): **ARM64 Linux KVM** cold boot `177.6 / 209.0 / 229.7 ms` (p50/p95/p99, `48.9 MiB` primary RSS), disk checkpoint reboot `166.9 / 188.8 / 199.3 ms`, in-place pause/resume `0.77 / 1.01 / 1.10 ms`; **x86\_64 Linux Cloud Hypervisor + KVM** cold boot `250.4 / 284.4 / 313.9 ms` (`54.8 MiB` primary RSS), disk checkpoint reboot `253.0 / 283.7 / 329.2 ms`, **memory snapshot restore `38.9 / 45.2 / 48.6 ms` (`6.4×` faster than cold boot)**, in-place pause/resume `3.38 / 4.37 / 7.66 ms` | Direct developer `hanzo-vm` small-guest latency harness (`scripts/benchmark-boot.py`); not a cluster `RuntimeClass` or whole-VM delegated cgroup v2 density comparison (see [HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R9) |
| **Portable AES-256-GCM sealed S3 suspend & Quasar-fenced restore** (`hanzoai/vm#9`) | `136/136` tests passed; bounded concurrent flush **`1.92×`** faster (`1547.5 -> 806.4 ms` at `c=8`); 6-way concurrent restore race strictly **1 winner** with `If-None-Match: *` stale-epoch rejection; full 512 MiB RAM + 4 GiB disk suspend/restore over S3: empty-cache hydrate `260.1 MB` in `7.50 s` → guest ready **`27.1 ms`** (warm cache `850 ms` → **`30.2 ms`**) with verified live tmpfs RAM + ext4 disk state; cross-arch ARM64→x86\_64 `DiskOnly` `215.9 MB` push `12.26 s` / pull `5.00 s` bit-exact with stale-writer fencing | End-to-end `vm-store` + `vm-cli` tests in `hanzoai/vm#9` |
| **Cloud runtime gating & private-mode microVM isolation** (`hanzoai/cloud#299`, `#309`) | `SANDBOX_KATA_FC` strictly gates ephemeral scratch-only leases (`297/297` SQLite + PostgreSQL 18.6 tests, `497` subtests) while persistent disks and Zero Trust tunnels stay on Cloud Hypervisor (`kata-clh`); private-mode `sandbox-private-only` NetworkPolicy + nftables verification: **`6/6` egress probes denied**, `CapEff=0`, `NoNewPrivs=1`, `85/85` sandbox tests passed; Hanzo Factory pure native IAM repo-scope identity (`hanzoai/cloud#309`) | Unit, integration, and live sandbox network-isolation suites; `SANDBOX_KATA_FC` remains held off in production (see §6.2) |

#### 6.2 Held Production Cutovers and Tracked Open Gaps

The following cutovers and hardening items are **explicitly held** and MUST NOT be claimed as live production state until their release gates close:

| Item | Current State | Blocking Gate / Tracking |
|---|---|---|
| **S3 Quasar master live cutover (`010` replication)** | **HELD** | Pending full backup verification and cross-node replica reconciliation before switching live master authority |
| **Datastore live cutover to Keeper `LP-0400`** | **HELD** | Shadow-qualified (`8/8` live `ReplicatedMergeTree` pass over Quasar BFT, zero NuRaft, `hanzoai/node#121`); live production cutover held pending multi-arch image publication and production cutover runbook |
| **Legacy Kata (`kata-clh`, `kata-fc`) & `containerd`/`runc` retirement** | **OPEN ROLLOUT GATE** | `hanzo-vm` ONLY (`hanzoai/vm` `v2.2.15`, `RuntimeClass/vm` -> `handler: hanzo-vm`, pure-Rust `hanzo-container` CRI replacing `containerd`/`runc`) is the locked target standard (§6.3, [HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2.1). `SANDBOX_KATA_FC` remains held off and legacy `kata-clh` / `containerd` nodes remain open rollout gates until live per-node cutover, x86_64 `vm-linux` §R9 receipts, Windows WHPX qualification, and two-host S3 + Quasar fencing drills complete (`hanzoai/cloud#300`, `hanzoai/cloud#305`) |
| **Full-node SQL/KV HA failover qualification** | **IN PROGRESS** | Live failover and ingress connection-draining qualification is actively underway; end-to-end production failover is not yet claimed complete |
| **Production `$AI` mining payouts and automatic slashing on Hanzo Network L1 (`chainId 36963`)** | **HELD** | Production mining payouts and automatic slashing remain HELD until end-to-end verification of canonical v1 receipts (`hanzo-receipt-v1` / `ReceiptEnvelopeV1`, `version = 1`, `sig_alg = "ml-dsa-65"`, zero `Ed25519` split), durable replayable binary outbox with idempotent settlement, verified `chainId 36963` finality (`status == 0x1` + finalized block height), cryptographic fault-proof-only slashing, and equal-footing operator parity (§4.5–§4.6) passes |
| **Cloud SQL authoritative writer migration (`reservations`, `fleet`, `gpu_queue`, `placement`, `billing`)** | **OPEN QUALIFICATION GATE** | Single authoritative writer enforcement via Quasar exclusive leases + monotonic fencing tokens, unified `ReceiptEnvelopeV1` (16 workload types), universal `hanzod` 14-role `GET /v1/node/capabilities`, and the 20 Acceptance Criteria / 25-case Failure/Recovery Qualification Matrix are normatively locked in [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) and remain open qualification gates until automated chaos/soak receipts close |

#### 6.3 Locked `hanzo-vm` ONLY Standard (`hanzoai/vm` `v2.2.15`, `RuntimeClass/vm`, Pure-Rust `hanzo-container` CRI)

To eliminate external hypervisor/shim sprawl and disambiguate hardware-virtualized microVM isolation from **Hanzo Kata** (Hanzo's agentic orchestration product), every cluster and developer host standardizes on **`hanzo-vm` ONLY (`hanzoai/vm` `v2.2.15`)** with **`RuntimeClass/vm`** (`runtimeClassName: vm`, **`handler: hanzo-vm`**, node label `hanzo.ai/vm=true`; legacy `RuntimeClass/kvm` retained strictly as a deprecated migration alias during node cutover; full contract in [HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2.1):

1. **Sole canonical implementation ([`hanzoai/vm`](https://git.hanzo.ai/hanzoai/vm) `v2.2.15` / `crates/hanzo-container`)**: Pure-Rust **`hanzo-vm`** + **`hanzo-container`** CRI replacing `containerd` and `runc` on qualified cluster nodes across native **Linux KVM** (`vm-linux` x86_64/arm64), **macOS Apple Virtualization.framework** (`vm-darwin`), and **Windows Hypervisor Platform (`WHPX`)**. Core locked primitives:
   - **`ZAP1` (`ZAP\x01`) fabric** (`zap+unix://` host control plane + `zap+vsock://` guest IPC; **zero `ttrpc`**, **zero `protobuf`**, **zero JSON inside binary ZAP frames**).
   - **SHA-384 measured boot** (`vm-measure`) and **AES-256-GCM sealed checkpoints**.
   - **Immutable SquashFS/EROFS base rootfs + per-lease `overlayfs`** and **`io_uring` `virtio-blk`**.
   - **`vm-store` crash-safe `fsync` WAL + fenced running generations** coordinated via Quasar epoch and conditional S3 `If-None-Match: *` CAS.
   *(External protobuf/gRPC boundary interoperability elsewhere in the stack stays confined to `zap-proto.io/protobuf` / `zap-proto.io/protobuf/grpcbridge`, with `zap-proto.io/pb2zap` strictly as the mechanical CLI conversion tool.)*
2. **Prohibited & retired runtimes**: Kata Containers (`kata-clh`, `kata-fc`, `kata-qemu`), `cloud-hypervisor`, `vm-ch`, `virtiofsd`, `runsc`/gVisor, transitional `hanzoai/kvm` (`hanzo-kvm`), and `ttrpc` are **retired and prohibited** in the locked architecture. Following live `n = 100` ARM64 `/dev/kvm` §R9 qualification (`0/100` failures, `microvm_lifecycle.py` exit `0`, Hanzo Science Ledger `canonical: 855`), `hanzoai/kvm` is archived; live cluster node cutover from legacy `containerd`/`kata-clh` and x86_64/WHPX platform qualification remain tracked open gates (§6.2).
3. **Autonomous Compute Network & Open Model Lineage integration**: Authoritative Cloud SQL resource fencing (`reservations`, `fleet`, `gpu_queue`, `placement`, `billing`), unified `ReceiptEnvelopeV1` across all 16 workload types, universal `hanzod` 14-role capabilities (`GET /v1/node/capabilities`), the 20 Acceptance Criteria / 25-case Failure/Recovery Qualification Matrix, and the canonical `/v1/zoo` Open Model Evolution & Specimen Lineage API (`GET /v1/zoo/families`, `GET /v1/zoo/specimens/{id}`, `/ancestors`, `/descendants?relation=finetune|adapter|merge|quantized`, binding Zoo Labs Foundation DAO `zoo.vote` / `ZIP-0410` / `ZIP-0423` governance and `poai_anchor` receipts) are specified normatively in [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) (§1–§6).

## Rationale

- **One Quasar coordination group over per-service consensus**: Running separate consensus engines for Kubernetes, SQL failover, KV failover, and S3 metadata creates independent split-brain surfaces and excessive disk `fsync` jitter on workstation NVMe drives. Consolidating all writer-lease authority into one Quasar-backed `hanzoai/ha` group reduces operational failure modes while keeping consensus strictly off the high-throughput data plane.
- **Self-verified primary probing over remote health-check leasing**: Letting node A renew a lease for node B because B accepted a TCP socket conflates network reachability with database primary authority. Requiring each node to authenticate against its own local backend (`pg_is_in_recovery() = false`, `ROLE == master`) and speak only for itself eliminates an entire class of split-brain promotion bugs.
- **Explicit 3-host vs. 4-domain boundary**: Publishing the Pigeonhole Principle proof normatively prevents operators from deploying fragile 4-validator-on-3-host topologies that silently violate $N - 1$ chain liveness.
- **O11y as the compute receipt pipeline**: Inference and agent runtimes already emit execution telemetry to `/v1/o11y` ([HIP-1240](./hip-1240-o11y-the-observability-plane.md)). Signing canonical receipts at execution time and committing Merkle roots per epoch reuses the existing observability and S3 archive planes without putting per-request cryptographic settlement on the EVM hot path.

## Security Considerations

- **Split-brain & zombie writers**: Mitigated by durable `fsync` term persistence, non-preemptive bounded leases, active Ingress connection draining on epoch change, and storage-layer `epoch` CAS / `If-Match` rejection. Residual risk: extreme local monotonic-clock drift exceeding $\Delta_{\text{skew}}$; mitigated by enforcing NTP/PTP drift monitors that trigger voluntary step-down if clock skew exceeds threshold.
- **Quorum compromise**: Voter communication requires 100% Pure-PQ mutual TLS (`TLS 1.3 + MLKEM1024 + ML-DSA-65/87`, zero `P-256`, zero classical fallback per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) and [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)). Compromising a minority ($< Q$) of voters cannot forge leases or advance epochs.
- **Sybil and wash-compute farming on PoAI receipts.** A signed receipt alone cannot establish that a job was useful. Check the hardware or node certificate under [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) and apply A-chain quality scoring and challenge audits under [HIP-0095](./hip-0095-qos-challenge-system.md) and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md). Require `fee >= gross`, the per-request `Ceiling` and the pro-rata `EpochBudget` across all destinations. If the HIP-1479 amendment to [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) takes effect, all mining claims together may consume at most `1T` AI. Unused DAO principal cannot increase that limit.
- **Receipt replay and cross-chain double-mint**: Closed independently by `(node_id, nonce)` uniqueness in O11y, single-record-per-`claimId` indexing on the A-chain, `dest_chain_id` binding inside the signed record, and the permanent `claimId` spent set in the destination precompile.
- **Privacy of workloads**: Receipts contain only `workload_id` and `model_hash` digests plus numeric counters; no user prompts, completions, or credentials cross into O11y PoAI tables or S3 epoch bundles.
- **Public/private boundary**: Enforced by CI static audits refusing private-org slugs, internal hostnames, or non-RFC-5737 private IP literals in public OSS specifications and templates.

## Conformance

An implementation is conformant with HIP-1482 when it passes all of the following deterministic verification gates:

1. **Persisted term & crash recovery**: Killing and restarting a voter after voting in term $T$ MUST NOT allow it to vote for another candidate in term $T$ or return a `high_water_epoch` lower than before crash.
2. **Self-verified primary probe**: A standby SQL (`pg_is_in_recovery() = true`) or replica KV (`ROLE == slave`) MUST fail to acquire or renew the domain writer lease even when its TCP port is reachable.
3. **Epoch monotonicity & write-path fencing**: After a failover from epoch $E$ to $E + 1$, (a) Ingress drains active RW connections to the epoch-$E$ holder, and (b) any delayed write carrying epoch $E$ against the storage fence MUST fail deterministically with `ERR_STALE_EPOCH`.
4. **Fail-closed quorum loss**: Partitioning a writer away from majority quorum MUST cause the writer to halt writes before `expires_at_ms` and Ingress RW listeners to fail closed (`503` / connection close) with zero split-brain commits after partition heal.
5. **Failure-domain validator lint**: A topology validator MUST reject any configuration claiming $f = 1$ BFT liveness for 4 equal-weight validators mapped onto fewer than 4 distinct failure domains.
6. **PoAI canonical v1 receipt, unified `ML-DSA-65`, & Merkle determinism**: Encoding and verifying a canonical v1 (`hanzo-receipt-v1`, `version = 1`, `sig_alg = "ml-dsa-65"`) test vector matching `hanzo.ai/o11y/pkg/poaireceipt/receipt.go` (`node_id = "node-" + hex(sha256(ml_dsa_65_pubkey)[:8])`, `payload_sha256 = hex(sha256(preimage))`, `receipt_id = "rcpt-" + payload_sha256[:16]`, `ML-DSA-65.Sign(sk, "hanzo-receipt-v1:" + payload_sha256, ctx=empty)`) MUST succeed, any non-v1 / `Ed25519` / classical / unsigned receipt MUST be rejected across both production and external/community operator paths, flipping any preimage byte MUST fail verification, duplicate `(node_id, nonce)` MUST be rejected, two independent runs over the same receipt set MUST yield byte-identical `merkle_root`, and duplicate `mint(envelope)` submission MUST revert with `ErrAlreadyClaimed`.
7. **Unified binary ZAP transport & zero internal gRPC**: Internal KV, PubSub, SQL, Datastore, HA (`:9999` / UDS), Base-HA, and Cloud paths MUST run over native binary ZAP with zero internal gRPC; every first-party client MUST use one shared `ZapClient` multiplexed across `/v1/zap`, `/v1/ws` (`permessage-deflate` disabled), and external-compatibility `/v1/sse` ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)).
8. **Production sign-off invariants & equal-footing settlement**: Production mining payouts and automatic slashing on `chainId 36963` remain HELD until end-to-end tests verify: (a) canonical v1 `ML-DSA-65` receipts pass byte-for-byte between `hanzod`, Cloud, and O11y, (b) bare tx hashes without `status == 0x1` and finalized block height on `chainId 36963` are NEVER marked confirmed, (c) killing or saturating the Quasar anchor dispatcher drops zero binary outbox entries and replays idempotently after restart, (d) partitioning an operator from `chainId 36963` allows Local Quasar HA (`:9999` / UDS) to continue operating and causes zero stake slashing (slashing triggers ONLY on verified cryptographic fault proof), and (e) Hanzo production operator receipts traverse the identical verification and settlement contract path as external/community operators.
9. **OSS hygiene gate**: Automated static scanning of public OSS templates and tests MUST find zero private cluster hostnames, zero RFC 1918 production IP literals, and zero hardcoded secrets.

## Backwards Compatibility

- Extends [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md), [HIP-0068](./hip-0068-ingress-standard.md), [HIP-0117](./hip-0117-cloud-in-a-box.md), [HIP-0520](./hip-0520-serving-topology.md), [HIP-1240](./hip-1240-o11y-the-observability-plane.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md), and [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) without breaking any existing Final API route or wire format.
- Legacy standalone `hanzo-ha-proxy`, embedded Rust HA proxies in `hanzod`, and compiled-in topology peer lists are retired; configuration keys naming those retired paths MUST be rejected at startup rather than silently ignored.
- Existing O11y telemetry tables (`event.event`, `event.log`, `event.span`, `event.metric`, `event.error`) remain unchanged; PoAI receipt accounting adds `event.compute_receipt`, `event.poai_epoch_commitment`, and `event.poai_settlement` as additive tables under `/v1/o11y/poai/*`.

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — `$AI` Coin Emission and Cap
- [HIP-0020](./hip-0020-blockchain-node-standard.md) — Blockchain Node Standard
- [HIP-0068](./hip-0068-ingress-standard.md) — Ingress Standard (`hanzoai/ingress`, `quasarHA`)
- [HIP-0095](./hip-0095-qos-challenge-system.md) — QoS Challenge System
- [HIP-0107](./hip-0107-streaming-replication-over-vfs.md) — Streaming Replication over VFS
- [HIP-0117](./hip-0117-cloud-in-a-box.md) — Cloud-in-a-Box: One Binary, Three Modes
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP Native Transport and gRPC Elimination
- [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md) — Consensus-Backed Plugin-Placement Platform
- [HIP-0128](./hip-0128-resource-surface-standard.md) — Resource Surface Standard
- [HIP-0132](./hip-0132-one-telemetry-plane.md) — One Telemetry Plane
- [HIP-0135](./hip-0135-what-is-public.md) — What Is Public
- [HIP-0300](./hip-0300-unified-mcp.md) — Unified MCP & Native ZAP Transport (`zap+unix://` + `zap+vsock://`)
- [HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md) — Encrypted SQLite Replication Standard
- [HIP-0401](./hip-0401-datastore-crd.md) — Datastore CRD
- [HIP-0402](./hip-0402-sql-crd.md) — SQL CRD
- [HIP-0403](./hip-0403-kv-crd.md) — KV CRD
- [HIP-0405](./hip-0405-s3-crd.md) — S3 CRD
- [HIP-0520](./hip-0520-serving-topology.md) — Serving Topology
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox: A Lease on Isolated Compute (microVM Runtime Contract, §R2.1 Canonical `kvm` RuntimeClass, §R3.1 S3 Suspend/Restore, §R9 Measurements)
- [HIP-1165](./hip-1165-s3-buckets-and-objects.md) — S3 Buckets and Objects
- [HIP-1232](./hip-1232-git-repository-hosting.md) — Git Repository Hosting
- [HIP-1240](./hip-1240-o11y-the-observability-plane.md) — O11y: The Observability Plane
- [HIP-1324](./hip-1324-kv-buckets-of-versioned-values.md) — KV Buckets of Versioned Values
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA: Post-Quantum PKI and Workload Identity
- [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md) — Disk: A Filesystem on an Object Store
- [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) — Linked Sources: Desktops, Browsers, Single-Daemon Auto-Discovery, and Routing
- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation
- [HIP-1481](./hip-1481-factory-coordination-plane.md) — Factory Coordination Plane
- [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) — Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard
- [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) — Unified Binary ZAP Engine with `/v1/zap`, `/v1/ws`, `/v1/sse`, `/v1/graphql`, and `/v1/mcp` Adapters
- [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) — RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship
- [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) — Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified `ReceiptEnvelopeV1`, Universal `hanzod` Roles, and Qualification Matrix
- [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) — Hanzo Factory — Recursive Software Factory
- Zach Kelling, Hanzo AI Research (2026), *Sovereign Quasar Cloud: One Post-Quantum Consensus Substrate, Native MicroVMs, and Tri-Network Co-Validation*, `hanzoai/papers` (`hanzo-sovereign-quasar-cloud.tex`)
- Lux Proposals (`luxdao/lps`): `LP-0185` — *Tri-Network Co-Validation, Shared Open AI Mining (PoAI), and Post-Quantum Public-Goods Security*; `LP-0400` — *Blockchain-Native Datastore (Quasar-Coordinated OLAP)*
- Zoo Improvement Proposals (`zoo-apps/ZIPs`): `ZIP-0822` — *Tri-Network Co-Validation, Shared Open AI Mining (PoAI), and Post-Quantum Public-Goods Security*; `ZIP-0806` — *Zoo AI Desktop (Unified Single-Daemon Auto-Discovery)*; `ZIP-0419` — *Proof of AI (PoAI)*
- NIST FIPS 203 (ML-KEM) and NIST FIPS 204 (ML-DSA)
- RFC 5737 — IPv4 Address Blocks Reserved for Documentation
- [Hanzo AI Chain (AIVM)](https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf) (2026-08-18, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
