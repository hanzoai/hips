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
requires: HIP-0001, HIP-0020, HIP-0068, HIP-0117, HIP-0119, HIP-0120, HIP-0125, HIP-0128, HIP-0132, HIP-0135, HIP-0401, HIP-0402, HIP-0403, HIP-0405, HIP-0520, HIP-1165, HIP-1232, HIP-1240, HIP-1324, HIP-1341, HIP-1479
---

# HIP-1482: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts

## Abstract

This proposal establishes the unified, vendor-neutral standard for three coupled layers of Hanzo open-source infrastructure:

1. **Shared `hanzod`/Quasar Infrastructure Consensus and Write Fencing**: One durable, majority-voted infrastructure coordination group per deployment (`hanzoai/ha`, backed by `github.com/luxfi/consensus/protocol/quasar`, exposed by `hanzod` over ZAP and adapted for Kubernetes via `hanzoai/kine`). The group persists terms and commit state to non-volatile storage, issues self-verified writer leases with bounded TTLs and strictly monotonic `uint64` fencing epochs, enforces fencing across ingress and storage write paths, and fails closed on quorum loss with zero split-brain.
2. **Strict Separation of Infrastructure HA Quorum and Blockchain BFT Consensus, plus Dataservice HA Contracts**: Formal separation between crash-fault majority infrastructure coordination ($Q = \lfloor N/2 \rfloor + 1$) and Byzantine fault-tolerant validator consensus ($n = 3f + 1$ independent failure domains, $Q_{\text{BFT}} = \lfloor 2n/3 \rfloor + 1$), including the failure-domain proof demonstrating why four equal-weight validators requiring $3/4$ quorum cannot achieve single-host fault tolerance on three physical hosts; alongside uniform HA, replication, probing, and fencing contracts for SQL, KV, Datastore, S3, and Git storage.
3. **O11y-to-Proof-of-AI Verified Compute Receipts**: A canonical post-quantum (`ML-DSA-65`) compute receipt schema emitted from the observability plane ([HIP-1240](./hip-1240-o11y-the-observability-plane.md)), protected against replay, aggregated into deterministic Merkle epoch commitments, and settled idempotently through the A-chain Proof-of-AI attestation and destination-chain precompile of [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md).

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

Every Hanzo deployment MUST operate exactly one infrastructure coordination group (`hanzoai/ha`, backed by `github.com/luxfi/consensus/protocol/quasar`) for cluster membership, service discovery metadata, writer leases, monotonic fencing epochs, and Kubernetes control-plane state (via `hanzoai/kine`).

- `hanzod` (`hanzoai/node`) owns pure Quasar+ZAP coordination and local writer-lease publication for the host on which it runs.
- `hanzoai/kine` provides the loopback etcd-compatible adapter required by Kubernetes API servers over that same Quasar substrate; inter-node coordination traffic MUST travel over authenticated ZAP ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)) with post-quantum TLS 1.3 (`X25519MLKEM768` + `ML-DSA-65` peer certificates per [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)).
- `hanzoai/ingress` (`quasarHA` provider, [HIP-0068](./hip-0068-ingress-standard.md)) is the sole L4/L7 traffic routing and active connection-draining plane. Legacy standalone database proxies and embedded Rust proxies inside `hanzod` are retired and MUST NOT be deployed.
- Dataservices MUST NOT run independent, conflicting write-authority consensus groups that can grant a writer role outside the Quasar lease table.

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

### 2. Separation of Infrastructure HA Quorum and Blockchain BFT Validator Consensus

#### 2.1 Orthogonal Consensus Planes

Infrastructure coordination and blockchain block consensus solve different failure models and MUST remain architecturally, operationally, and cryptographically separate:

| Property | Plane A: Infrastructure HA Quorum (`hanzod` / `hanzoai/ha` / Quasar-Kine) | Plane B: Blockchain BFT Validator Consensus (`luxd` / `hanzod chain` / Lux BFT) |
|---|---|---|
| Responsibility | Cluster membership, writer leases, monotonic fencing epochs, k3s state (`kine`), Ingress failover | Sovereign L1 block ordering, EVM/VM state transitions, A-chain PoAI attestation, Warp finality ([HIP-0020](./hip-0020-blockchain-node-standard.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) |
| Primary Failure Model | Crash-fault majority (optionally PQ-certified): $Q = \lfloor N/2 \rfloor + 1$ | Byzantine fault tolerance: $n = 3f + 1$, $Q_{\text{BFT}} = \lfloor 2n/3 \rfloor + 1$ |
| Minimum Hosts for $f = 1$ Liveness | **3** independent physical hosts ($Q = 2/3$) | **4** independent failure domains ($Q_{\text{BFT}} = 3/4$) |
| State Size & Cadence | Kilobytes of lease/placement metadata; sub-second heartbeats | Unbounded immutable ledger blocks; cryptographic stake/validator sets |
| Failure Isolation | MUST NOT halt on blockchain stall or A-chain epoch delay | MUST NOT halt or equivocate on infrastructure lease renewal delay |
| Keys & Identity | Cluster PQ mTLS & voter identity ([HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)) | Dedicated validator staking + ML-DSA-65 / Corona attester keys ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) |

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

Every stateful Hanzo dataservice MUST conform to the common HA contract matrix below. All storage and control traffic between nodes MUST use authenticated ZAP or TLS 1.3 (`X25519MLKEM768`) over private/overlay interfaces; no dataservice port may be exposed directly to the public internet.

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
       │  1. Execute workload, measure tokens + compute, sign ML-DSA-65 receipt
       ▼
  O11y Plane (/v1/o11y, event.poai_receipt)
       │  2. Verify ML-DSA-65 sig, check (node_id, nonce) & receipt_id uniqueness,
       │     validate epoch window, persist durably in replicated Datastore/S3
       ▼
  Epoch Aggregator (on epoch close: t >= epoch_end + grace_window)
       │  3. Sort receipts by receipt_id, build Merkle root + claimsRoot,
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
  Settled $AI Balances (1T hard cap, zero double-mint)
```

#### 4.1 Canonical Signed Compute Receipt (`hanzo.poai.receipt/v1`)

Every inference, training, embedding, or verifiable agent compute unit eligible for Proof-of-AI accounting MUST emit one canonical receipt record (`schema_version = "hanzo.poai.receipt/v1"`). Binary encoding uses fixed big-endian integers with no trailing bytes; JSON projection over `/v1/o11y/poai/receipts` uses exact snake_case field names with lowercase `0x`-prefixed hex for byte fields:

| Field | Wire Type | Bytes | Normative Requirement |
|---|---|---|---|
| `version` | `uint8` | 1 | MUST equal `0x01` (`hanzo.poai.receipt/v1`) |
| `workload_id` | `bytes32` | 32 | Deterministic `SHA3-256` of tenant/session/request or task execution ID |
| `node_id` | `bytes32` | 32 | `SHA3-256(mldsa65_pubkey)` bound to a valid [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) workload certificate |
| `mldsa65_pubkey` | `bytes1952` | 1952 | NIST FIPS 204 ML-DSA-65 public key of the executing compute node |
| `provider_addr` | `bytes20` | 20 | EVM address receiving the provider emission share ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) |
| `user_addr` | `bytes20` | 20 | EVM address receiving the user emission share (or zero-address if governed by self-serve policy) |
| `dest_chain_id` | `uint64` | 8 | Target EVM chain ID (`chainId == networkId`, e.g., `36963` Hanzo Mainnet, `36962` Testnet) |
| `model_hash` | `bytes32` | 32 | SHA-256 digest of the executed model weights/quantization manifest (OCI/GGUF/safetensors root) |
| `hardware_class` | `uint16` | 2 | Registry enum identifying attested accelerator class (CPU, Metal, CUDA, ROCm, TEE-GPU) |
| `compute_units` | `uint64` | 8 | Measured normalized compute work units (must be `>= 1`) |
| `prompt_tokens` | `uint64` | 8 | Measured input/prompt token count |
| `completion_tokens` | `uint64` | 8 | Measured output/completion token count |
| `total_tokens` | `uint64` | 8 | MUST equal `prompt_tokens + completion_tokens`; mismatch MUST reject receipt |
| `latency_ms` | `uint64` | 8 | Measured wall-clock execution duration in milliseconds (`>= 1`) |
| `quality_hint` | `uint8` | 1 | Runtime telemetry quality indicator (`0..100`); final `quality` is assigned/validated by A-chain verifiers |
| `era` | `uint32` | 4 | Emission era index per [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) |
| `epoch` | `uint32` | 4 | Epoch index within `era` (`epoch < eraEpochs`) |
| `timestamp_unix` | `uint64` | 8 | Execution completion UTC unix timestamp in seconds; MUST fall inside `[epoch_start, epoch_end]` |
| `nonce` | `uint64` | 8 | Strictly monotonic per-node sequence counter (`>= 1`) persisted across restarts |
| `receipt_id` | `bytes32` | 32 | Derived: `SHA3-256("hanzo/poai/receipt/v1" \|\| node_id \|\| workload_id \|\| era \|\| epoch \|\| nonce)` |
| `signature` | `bytes3309` | 3309 | NIST FIPS 204 ML-DSA-65 signature over `SHA3-256("hanzo/poai/receipt-sig/v1" \|\| canonical_body_bytes)` |

Normative signing rules:

1. **Strict post-quantum identity**: Receipts MUST be signed with `ML-DSA-65` (FIPS 204). Unsigned receipts and classical-only signatures (`Ed25519`, `ECDSA`, `RSA`) MUST be rejected at O11y ingest and by A-chain verifiers.
2. **Exact body coverage**: `canonical_body_bytes` consists of all fields from `version` through `receipt_id` in exact wire order (2,160 bytes total before `signature`). Modifying any single bit of `model_hash`, token counts, `compute_units`, `dest_chain_id`, `era`, `epoch`, or `nonce` MUST invalidate the signature.
3. **No secrets or raw prompts**: A compute receipt MUST NEVER include raw prompt text, completion text, API keys, or tenant PII; it carries only cryptographic digests and numeric telemetry measurements.

#### 4.2 Replay Protection

Replay attacks MUST be defeated at three independent boundaries:

1. **Node & O11y ingest boundary**:
   - Each node MUST persist its `nonce` high-water mark to durable local storage before emitting a signed receipt.
   - O11y ingest (`/v1/o11y/poai/receipts`) MUST reject any receipt with: (a) invalid ML-DSA-65 signature, (b) `receipt_id` already present in `event.poai_receipt`, (c) duplicate `(node_id, nonce)`, (d) `total_tokens != prompt_tokens + completion_tokens`, or (e) `timestamp_unix` outside the active epoch window (beyond bounded clock skew $\le 60$ s) or targeting an already-closed epoch.
2. **A-chain verifier boundary ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md))**:
   - The A-chain aggregates verified receipts per `(era, epoch, node_id, provider_addr, user_addr, dest_chain_id)` into a deterministic claim identity:
     `claimId = SHA3-256("lux/poai/claim/v1" || node_id || epoch_claim_nonce)`
     where `epoch_claim_nonce = SHA3-256("hanzo/poai/epoch-claim/v1" || era || epoch || provider_addr || user_addr || receipts_merkle_root)`.
   - The A-chain MUST issue at most one 274-byte `lux/poai/record/v2` per `claimId` and MUST reject any re-submission of a closed epoch or previously included `receipt_id`.
3. **Destination EVM precompile boundary**:
   - The precompile at `0x0300000000000000000000000000000000000000` enforces `destChain == block.chainid`, `block.timestamp <= expiry`, `seq >= seqFloor`, and marks `claimId` permanently spent in chain state, reverting any replay with `ErrAlreadyClaimed`.

#### 4.3 Deterministic Merkle Epoch Commitment

At epoch close (`now >= epoch_end + grace_window_sec`, default `grace_window_sec = 300`), the O11y PoAI aggregator seals the epoch deterministically:

1. **Canonical ordering**: Collect all valid, deduplicated receipts for `(era, epoch)` and sort them strictly ascending by `receipt_id` (32-byte lexicographic order).
2. **Domain-separated binary Merkle tree**:
   - Leaf hash (`0x00` domain prefix):
     `leaf_i = SHA3-256(0x00 || receipt_id || node_id || model_hash || compute_units || total_tokens || quality_hint)`
   - Internal node hash (`0x01` domain prefix, sorted-pair):
     `node = SHA3-256(0x01 || min(left, right) || max(left, right))`
   - Odd leaf promotion: if a level has an odd number of nodes, the trailing node is promoted unchanged to the next level (no duplicate-leaf padding, preventing second-preimage malleability).
   - Empty epoch root: `bytes32(0)`.
3. **Commitment record**:

```text
EpochCommitment {
    version              : uint8     // 0x01
    era                  : uint32
    epoch                : uint32
    receipt_count        : uint64
    total_compute_units  : uint64
    total_prompt_tokens  : uint64
    total_output_tokens  : uint64
    receipts_merkle_root : bytes32   // SHA3-256 Merkle root over all receipts in epoch
    claims_merkle_root   : bytes32   // keccak256 sorted-pair root aligned with HIP-1479 claimsRoot
    archive_s3_sha256    : bytes32   // SHA-256 of canonical compressed receipt bundle in S3
    sealed_at_unix       : uint64
}
```

4. **Verifiable archival**: The sealed `EpochCommitment` and canonical receipt bundle MUST be stored in `event.poai_epoch_commitment` (Datastore) and replicated `hanzoai/s3` using conditional `If-None-Match: *` write-once semantics so any node, A-chain validator, or independent auditor can verify any receipt's inclusion in $O(\log M)$ hashes.

#### 4.4 Idempotent On-Chain Settlement

Every stage of the O11y $\rightarrow$ A-chain $\rightarrow$ EVM pipeline MUST be safely retryable under crashes, network partitions, or HA failover:

1. **O11y receipt ingest (`POST /v1/o11y/poai/receipts`)**: Submitting an identical signed receipt (`same receipt_id`, byte-identical payload) returns `200 OK` (`idempotent_duplicate: true`) without double-counting; submitting a different payload with a colliding `receipt_id` or `(node_id, nonce)` MUST return `409 Conflict`.
2. **Epoch commitment submission**: Submitting the same `(era, epoch, receipts_merkle_root)` commitment to the A-chain is idempotent; submitting a conflicting root for a sealed `(era, epoch)` is rejected.
3. **Precompile settlement (`mint(envelope)`)**: Because [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) binds `claimId`, `destChain`, `era`, `epoch`, `gross`, `fee`, and `seq` inside the strict-PQ signed record and records `claimId` in the destination chain's spent set, any relayer may retry `mint(envelope)` after timeout or failover. Exactly one transaction succeeds and credits `user` and `provider`; every duplicate call reverts cleanly with `ErrAlreadyClaimed`.
4. **O11y settlement ledger**: O11y records the finalized transaction hash and block number in `event.poai_settlement` keyed by `claimId`, closing the observability loop from execution span to on-chain finality.

### 5. Local OSS Edition Portability Contract

To guarantee clean, vendor-neutral open-source reproducibility ([HIP-0135](./hip-0135-what-is-public.md)):

1. **Zero hardcoded topology**: Public OSS repositories (`hanzoai/*`), container images, Compose files, systemd templates, and Kubernetes manifests MUST NOT contain hardcoded private hostnames, RFC 1918 LAN IP literals tied to private deployments, private container registry namespaces, or embedded credentials.
2. **Declarative peer injection**: Cluster peers, datastore connection files, and coordination endpoints MUST be injected solely via environment variables, declarative configuration files, or DNS discovery. Documentation and conformance tests MUST use loopback (`127.0.0.1`, `::1`) or RFC 5737 documentation IP blocks (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`).
3. **One binary, composable profiles**: Local OSS operators MUST be able to run the identical `hanzod`, `hanzoai/cloud`, `hanzoai/ingress`, `hanzoai/sql`, `hanzoai/kv`, `hanzoai/datastore`, `hanzoai/s3`, and `hanzoai/git` public images across `local` (1 node), `ha-3` (3 nodes), and `ha-bft` ($\ge 4$ independent failure domains) by changing only declarative topology configuration.

## Rationale

- **One Quasar coordination group over per-service consensus**: Running separate consensus engines for Kubernetes, SQL failover, KV failover, and S3 metadata creates independent split-brain surfaces and excessive disk `fsync` jitter on workstation NVMe drives. Consolidating all writer-lease authority into one Quasar-backed `hanzoai/ha` group reduces operational failure modes while keeping consensus strictly off the high-throughput data plane.
- **Self-verified primary probing over remote health-check leasing**: Letting node A renew a lease for node B because B accepted a TCP socket conflates network reachability with database primary authority. Requiring each node to authenticate against its own local backend (`pg_is_in_recovery() = false`, `ROLE == master`) and speak only for itself eliminates an entire class of split-brain promotion bugs.
- **Explicit 3-host vs. 4-domain boundary**: Publishing the Pigeonhole Principle proof normatively prevents operators from deploying fragile 4-validator-on-3-host topologies that silently violate $N - 1$ chain liveness.
- **O11y as the compute receipt pipeline**: Inference and agent runtimes already emit execution telemetry to `/v1/o11y` ([HIP-1240](./hip-1240-o11y-the-observability-plane.md)). Signing canonical receipts at execution time and committing Merkle roots per epoch reuses the existing observability and S3 archive planes without putting per-request cryptographic settlement on the EVM hot path.

## Security Considerations

- **Split-brain & zombie writers**: Mitigated by durable `fsync` term persistence, non-preemptive bounded leases, active Ingress connection draining on epoch change, and storage-layer `epoch` CAS / `If-Match` rejection. Residual risk: extreme local monotonic-clock drift exceeding $\Delta_{\text{skew}}$; mitigated by enforcing NTP/PTP drift monitors that trigger voluntary step-down if clock skew exceeds threshold.
- **Quorum compromise**: Voter communication requires mutual post-quantum TLS (`X25519MLKEM768` + `ML-DSA-65`, [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)). Compromising a minority ($< Q$) of voters cannot forge leases or advance epochs.
- **Sybil and wash-compute farming on PoAI receipts**: A malicious node with a valid ML-DSA-65 key could attempt to emit fabricated receipts. Mitigated by (a) hardware/node certificate attestation in [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md), (b) A-chain verifier quality scoring and challenge audits ([HIP-0095](./hip-0095-qos-challenge-system.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)), (c) per-request `Ceiling` and fixed `EpochBudget` pro-rata caps preventing over-emission above the 1T hard cap, and (d) fee-burn coupling (`fee >= gross` on the A-chain).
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
6. **PoAI receipt & Merkle determinism**: Re-encoding and verifying a `hanzo.poai.receipt/v1` test vector with `ML-DSA-65` MUST succeed, flipping any body bit MUST fail verification, duplicate `(node_id, nonce)` MUST be rejected, two independent runs over the same receipt set MUST yield byte-identical `receipts_merkle_root`, and duplicate `mint(envelope)` submission MUST revert with `ErrAlreadyClaimed`.
7. **OSS hygiene gate**: Automated static scanning of public OSS templates and tests MUST find zero private cluster hostnames, zero RFC 1918 production IP literals, and zero hardcoded secrets.

## Backwards Compatibility

- Extends [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md), [HIP-0068](./hip-0068-ingress-standard.md), [HIP-0117](./hip-0117-cloud-in-a-box.md), [HIP-0520](./hip-0520-serving-topology.md), [HIP-1240](./hip-1240-o11y-the-observability-plane.md), and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) without breaking any existing Final API route or wire format.
- Legacy standalone `hanzo-ha-proxy`, embedded Rust HA proxies in `hanzod`, and compiled-in topology peer lists are retired; configuration keys naming those retired paths MUST be rejected at startup rather than silently ignored.
- Existing O11y telemetry tables (`event.event`, `event.log`, `event.span`, `event.metric`, `event.error`) remain unchanged; PoAI receipt accounting adds `event.poai_receipt`, `event.poai_epoch_commitment`, and `event.poai_settlement` as additive tables under `/v1/o11y/poai/*`.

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
- [HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md) — Encrypted SQLite Replication Standard
- [HIP-0401](./hip-0401-datastore-crd.md) — Datastore CRD
- [HIP-0402](./hip-0402-sql-crd.md) — SQL CRD
- [HIP-0403](./hip-0403-kv-crd.md) — KV CRD
- [HIP-0405](./hip-0405-s3-crd.md) — S3 CRD
- [HIP-0520](./hip-0520-serving-topology.md) — Serving Topology
- [HIP-1165](./hip-1165-s3-buckets-and-objects.md) — S3 Buckets and Objects
- [HIP-1232](./hip-1232-git-repository-hosting.md) — Git Repository Hosting
- [HIP-1240](./hip-1240-o11y-the-observability-plane.md) — O11y: The Observability Plane
- [HIP-1324](./hip-1324-kv-buckets-of-versioned-values.md) — KV Buckets of Versioned Values
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA: Post-Quantum PKI and Workload Identity
- [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md) — Disk: A Filesystem on an Object Store
- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation
- [HIP-1481](./hip-1481-factory-coordination-plane.md) — Factory Coordination Plane
- NIST FIPS 203 (ML-KEM) and NIST FIPS 204 (ML-DSA)
- RFC 5737 — IPv4 Address Blocks Reserved for Documentation

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
