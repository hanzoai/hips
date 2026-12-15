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
    granted_at_ms   : uint64   // timestamp carried in the committed log entry (ms); see item 3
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
3. **No preemption of unexpired leases**: The state machine MUST reject any acquisition request for `domain` while the existing lease is unexpired (`entry.ts < expires_at_ms`), where `entry.ts` is the timestamp carried in the acquisition's own log entry. The leader stamps `entry.ts` as `max(its monotonic-derived time, the previous entry's timestamp)`, so timestamps never decrease along the log. A replica MUST NOT read its own clock while applying an entry: two replicas applying the same entry would otherwise reach different results and break State Machine Safety (§1.7.5 I6). Expiry is a deterministic function of the committed log; the clock decides only when a leader proposes an acquisition, never what an applied entry does. Writer exclusion at the resource rests on epoch fencing (§1.4), not on this timestamp (§1.7.10).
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

### 1.7 Replicated-Log Safety Profile (Normative)

This subsection is the normative safety profile of the consensus group of §1.1 and §1.2. The replicated log is **Raft as specified by Ongaro and Ousterhout, plus a writer-lease and fencing layer (§1.3, §1.4) and a client-session layer on top of the log**, and nothing else; it tolerates crashes and an unreliable network among authenticated members, not Byzantine members (that is the BFT plane of §2). It is infrastructure HA and shares no code or wire with the blockchain finality engine of the same name. Where this profile and the Raft papers agree, the papers carry the proofs; where it adds anything, §1.7.12 names the difference and gives its safety argument. The machine-checked model and the conformance plan live in [`assets/hip-1482/`](../assets/hip-1482/): `QuasarHA.tla` models every invariant of §1.7.5 (with the lease and session layers), `CONFORMANCE.md` maps each to an executable test and records the model-checking results. Paragraph numbers in §1.7 are written `P<n>.<m>` to keep them distinct from the section numbers of this HIP.

#### 1.7.1 System model and assumptions

P1.1 Members: a fixed set `M` of `n = 3` members, each with a unique member id and a member certificate (§1.7.11). A quorum is any set of more than `n/2` members. Membership is static (§1.7.13).

P1.2 Faults tolerated: crash and restart with persisted state intact; message loss, duplication, reordering and arbitrary delay; network partition. Safety MUST hold under all of these with no timing assumption. Liveness requires a quorum of live, connected members and eventually-bounded delay.

P1.3 Faults not tolerated: Byzantine members, forged messages, storage that acknowledges an `fsync` it did not perform, and silent corruption of persisted state. Detecting the last two is a SHOULD (checksummed log records, section P3.3); tolerating them is out of scope.

P1.4 Clocks: safety of the log, elections, ReadIndex reads, sessions and fencing MUST NOT depend on any clock. Clocks are used for exactly two things: election/heartbeat timers (liveness only) and the optional lease read (section P9.2), whose assumption is stated there.

P1.5 Authentic origin: every message accepted from a peer carries a sender that equals the member id bound to the peer's TLS certificate (§1.7.11). A member MUST discard a message whose sender field differs from the certificate-bound id.

#### 1.7.2 Notation

`term`, `index`, `entry`, `log`, `commitIndex`, `matchIndex`, `nextIndex` have their Raft meanings. An **entry** is `{term, index, kind, payload}`; its **identity** is `(term, index, kind, payload)` with the payload hashed by the log record checksum. A **proposal** is a client write with immutable id `pid = (clientId, requestId)`.

#### 1.7.3 Persisted state

P3.1 Each member MUST persist, and `fsync` before sending any message that depends on it:

| Field | Meaning | Written before |
|---|---|---|
| `currentTerm` | latest term seen | any message carrying the new term |
| `votedFor` | candidate voted for in `currentTerm`, or none | any RequestVote reply that grants |
| `log[]` | entries | any AppendEntries success reply; any acknowledgement counted by a leader that is itself a replica |
| `clusterId`, `memberId` | immutable identity | first boot |

P3.2 `currentTerm` and `votedFor` MUST be updated and made durable atomically (one record). `currentTerm` MUST be monotone across restarts. A member that cannot read its persisted term/vote at start MUST NOT participate (it MUST NOT default to term 0 or vote freely).

P3.3 Log records MUST be framed with a length and checksum. A torn tail MUST be truncated at the last valid record at startup; the truncated entries were never acknowledged and are safe to drop. An invalid record before the tail MUST stop the member.

P3.4 A member MAY also persist `commitIndex` (a committed entry is stable, so a persisted value never goes stale); it MUST NOT persist or trust anything else of the volatile set. `commitIndex`, `lastApplied`, `nextIndex`, `matchIndex`, read contexts and lease clocks are volatile and are rebuilt after restart. The state machine (kv store, session table, lease table) is a deterministic function of the committed log prefix; when snapshots exist (§1.7.13) they MUST include all three.

#### 1.7.4 Messages

All fields are mandatory. `src` is authenticated (P1.5); `term` is the sender's `currentTerm`.

| Message | Fields |
|---|---|
| `RequestVote` | `term, candidateId, lastLogIndex, lastLogTerm` |
| `RequestVoteReply` | `term, voteGranted` |
| `AppendEntries` | `term, leaderId, prevLogIndex, prevLogTerm, entries[], leaderCommit, ctx, sendTime` |
| `AppendEntriesReply` | `term, success, matchIndex, prevLogIndex, prevLogTerm, matchEntryId, ctx, sendTime` |
| `ClientRequest` | `clientId, requestId, op` |
| `ClientResponse` | `clientId, requestId, index, result` (only after commit; §1.7.8) |
| `ReadRequest` | `clientId, op` |
| `ReadResponse` | `clientId, state-at-or-after-readIndex` |

P4.1 `ctx` is 0 for ordinary replication. A ReadIndex heartbeat carries a leader-local, monotonically increasing nonzero `ctx`; the reply echoes it. `sendTime` is the leader's monotonic clock at send and is echoed unchanged; it is only read when lease reads are enabled.

P4.2 `matchEntryId` is the identity of the entry at `matchIndex` (absent when `matchIndex = 0`). `prevLogIndex` and `prevLogTerm` echo the request.

P4.3 A reply to a request MAY be produced any number of times, and a request MAY be processed any number of times. Every handler MUST be idempotent under duplication and correct under reordering.

#### 1.7.5 Invariants

Each invariant is stated over all reachable states. The identifier in brackets is the predicate or property of the same meaning in `QuasarHA.tla`.

**I1 Election Safety** [`ElectionSafety`]. At most one leader is elected in any term. Consequently, the set of `(term, leaderId)` pairs is a partial function. A member MUST grant at most one vote per term [`VoteOncePerTerm`], MUST persist the vote before replying, and MUST count itself in a candidate's tally only after persisting its own vote. A leader of term `T` is authenticated: AppendEntries for term `T` is accepted only from the member whose certificate-bound id is the one that won term `T` [`AuthenticatedLeader`].

**I2 Term monotonicity** [`TermMonotone`]. `currentTerm` never decreases, including across restarts. A message with a higher term moves the receiver to that term as follower and clears `votedFor`.

**I3 Leader Append-Only** [`LeaderAppendOnly`]. A leader never overwrites or deletes entries in its own log; it only appends.

**I4 Log Matching** [`LogMatching`]. If two logs hold entries with the same index and term, the logs are identical up to that index.

**I5 Leader Completeness** [`LeaderCompleteness`]. If an entry is committed in term `T`, it is present in the log of every leader of every term greater than `T`. A candidate MUST NOT receive a vote from a member whose log is more up to date than the candidate's (section P6.2).

**I6 State Machine Safety** [`StateMachineSafety`]. If a member applies the entry at index `i`, no member ever applies a different entry at `i`.

**I7 Commit rule** [`CommitCurrentTermByCount`]. A leader advances `commitIndex` to `N` only if a quorum (the leader counted as one) has `matchIndex >= N` **and** `log[N].term = currentTerm`. Entries from earlier terms become committed only indirectly, by Log Matching. A leader MUST NOT count a replica it has not received a bound acknowledgement from (I8).

**I8 Acknowledgements are bound** [`MatchIndexSound`]. A leader MUST count an `AppendEntriesReply` toward `matchIndex` only if all hold: `reply.term = currentTerm`; the leader is still leader; `reply.matchIndex <= len(log)`; the leader's entry at `reply.matchIndex` has identity `reply.matchEntryId`; and the leader's term at `reply.prevLogIndex` equals `reply.prevLogTerm`. `matchIndex` MUST only increase while the leader's term is unchanged. A success reply failing any condition MUST be ignored (it is not evidence of a mismatch and MUST NOT change `nextIndex`). A reply with `success = false` and the leader's term decrements `nextIndex` as in Raft.

**I9 Truncation** [`NoOverwriteCommitted`]. A follower that finds a conflicting entry (same index, different identity) MUST delete that entry and everything after it before appending. A follower MUST NOT delete or modify an entry at an index `<= commitIndex`. A committed entry, once held by a member, is never changed on that member.

**I10 Proposal identity and result** [`ClientAckStable`, `ExactlyOnce`]. Every proposal has an immutable `pid`. A `ClientResponse` names the index at which that `pid`'s effect was applied and is sent only after that entry is committed (I7). A committed result is stable: no later read, leader change or restart can retract it. The effect of a given `pid` is applied at most once in the state machine regardless of how many times, and at how many indexes, the proposal reached the log.

**I11 No definitive failure on doubt** (structural; see §1.7.8). No message exists that tells a client its write definitively failed unless the proposal was refused before reaching any log (validation or authorization failure), or its committed application produced a failure result. A client that loses a response, or sees leadership change, is in state UNKNOWN.

**I12 Linearizable reads** [`ReadLinearizable`]. Every read returns a state that contains every write acknowledged before the read was invoked, is a prefix of the committed history (no dirty read), and is not earlier than the state returned by any read that completed before it was invoked.

**I13 Leadership changes only by term and vote** [`DeposalOnlyByTerm`, `DropIsInert`]. A member ceases to be leader only by (a) receiving a higher term, (b) a same-term step-down that changes no persisted field, or (c) restart. A new leader exists only after a candidate wins a quorum of votes in a strictly higher term (I1). Transport errors (loss, resets, timeouts, TLS failures) MUST NOT change `currentTerm`, `votedFor`, the log, or leadership; they MAY only trigger the election timer, which is the Raft mechanism. No member MAY declare another member dead, fence it, or depose its leader by any path other than a term and a vote.

**I14 Lease fencing** [`FencingSafe`]. Writer-lease epochs are assigned by the state machine at apply time, strictly increase by one per successful acquisition, and have exactly one holder each. A fenced resource accepts a write only if `epoch >= maxEpochSeen` and then sets `maxEpochSeen = epoch`; the accepted writes of a resource therefore have non-decreasing epochs and each epoch's writes come from that epoch's holder. This holds with no clock assumption.

**I15 Lease-read safety** (conditional; `ReadLinearizable` with `ReadMode = "Lease"`). Holds only under the clock assumption of P9.2.

**I16 Transport authenticity** (checked by tests; modeled as `AuthenticatedLeader`). Peer links and client links are mutually authenticated TLS 1.3. There is no plaintext listener and no plaintext fallback.

#### 1.7.6 Elections

P6.1 Terms and roles are Raft's. A member starts as follower. When no valid AppendEntries or granted vote has been seen for a randomized election timeout, it becomes a candidate: increments `currentTerm`, votes for itself (persisted), and sends RequestVote to all members.

P6.2 A member grants a vote iff `msg.term == currentTerm`, `votedFor` is none or the candidate, and the candidate's log is at least as up to date as the member's (`lastLogTerm` greater, or equal with `lastLogIndex >= own`). The vote MUST be persisted before the reply.

P6.3 A candidate becomes leader on a quorum of grants in its current term. On election the leader MUST reset `nextIndex` to `len(log)+1`, `matchIndex` to 0, discard all read contexts and lease clocks, and SHOULD append a no-op entry of the new term immediately; reads and lease acquisitions are served only after an entry of the leader's own term is committed (P9.1).

P6.4 Election timeouts are `base + rank * step + jitter` where `rank` is the member's position in the fixed member order (lowest id first). This is a timer rule only (§1.7.12, D4). The vote rule P6.2 MUST NOT consult rank.

P6.5 A leader MAY step down to follower in its current term (for example when it has not heard from a quorum for an election timeout). It MUST NOT change `currentTerm` or `votedFor` when doing so.

P6.6 A member MAY implement PreVote (dissertation 9.6): before incrementing its term it asks whether it would win. PreVote only restricts when a term increment happens; it MUST NOT grant any vote that P6.2 would refuse.

#### 1.7.7 Log replication and commit

P7.1 The leader sends AppendEntries with `prevLogIndex`/`prevLogTerm` of the entry preceding the batch. A follower rejects (without changing its log) when its entry at `prevLogIndex` is absent or has a different term; the leader then decrements `nextIndex` and retries.

P7.2 On accept a follower applies I9, appends missing entries, sets `commitIndex = max(commitIndex, min(leaderCommit, index of last new entry))`, persists the log, and only then replies success with the bound fields of P4.2.

P7.3 Heartbeats are AppendEntries with empty `entries`; they carry `ctx` and `sendTime`, and a follower replies to them exactly as to any AppendEntries.

P7.4 A member MUST apply entries to the state machine in index order, only up to `commitIndex`, exactly once per restart-replay, and MUST NOT acknowledge a client or serve a read from state beyond `commitIndex`.

P7.5 Catch-up. A lagging member MUST be brought level by P7.1 (or by an InstallSnapshot of a committed prefix, §1.7.13). Entries a follower holds beyond the leader's matching point are an **orphaned suffix**; I9 removes them. A member that restarts MUST NOT retain or re-advertise any log suffix that the leader's AppendEntries has found conflicting.

#### 1.7.8 Client interaction

P8.1 **Request ids.** A client has a durable `clientId` registered through the log (a `register` entry whose index is the session id is RECOMMENDED) and a per-client `requestId` that increases by one per distinct operation. A retry of an operation MUST reuse `(clientId, requestId)`. A client MUST NOT reuse a `requestId` for a different operation. A client MUST persist `requestId` before the first send if it is expected to survive a restart with retry semantics; otherwise it MUST register a new `clientId` after restart.

P8.2 **Session table.** The state machine holds, per `clientId`, the highest applied `requestId` and its stored result (and applied index). Applying a `put`-class entry `(c, r)`: if `r > sess[c].requestId` the effect is performed, the result is stored, and `sess[c]` is updated; if `r == sess[c].requestId` the effect is NOT performed and the stored result stands; if `r < sess[c].requestId` nothing is performed and the answer is STALE (the client has moved on). The session table is part of the state machine: it is changed only by applying committed entries, is rebuilt by replay, and is included in snapshots. Session expiry, if any, MUST itself be a committed log entry with a deterministic trigger (never a local timer); a request for an expired session MUST be refused without execution and MUST be treated by the client as UNKNOWN for any earlier request.

P8.3 **Leader handling.** On a request, a leader MUST: (a) if `(c, r)` is already applied, reply with the stored result without appending; (b) otherwise append the entry (a leader MAY skip appending when an identical uncommitted `pid` is already in its own log, and MUST NOT rely on that for correctness, since a retry may reach another leader and duplicate entries are legal; P8.2 deduplicates at apply). It replies only when the entry holding that `pid`'s effect is committed and applied (I10). A non-leader replies with a leader hint only; the hint is not an outcome.

P8.4 **Result binding.** The result in a `ClientResponse` is the result computed when that `pid`'s entry was applied, read from the session table by `pid`. It MUST NOT be recomputed by re-reading current state (for example, "which caller holds this queue slot now"), because the current state may reflect a later caller.

P8.5 **Outcomes the client may observe.** For a write: OK(index, result) after commit; a committed failure result (deterministic, e.g. compare-and-swap mismatch) which is definitive; a pre-proposal refusal (malformed, unauthorized) which is definitive; and **UNKNOWN** for everything else (timeout, connection loss, leader change, NOT_LEADER, SESSION_EXPIRED, any error after the request left the client). UNKNOWN MUST NOT be reported to the application as failure. An UNKNOWN write MAY be retried with the same `(clientId, requestId)`; the retry returns the stored result if the original committed, or commits once if it did not. There is no `ClientResponse` that asserts "this proposal was rejected" for a proposal that reached any log.

P8.6 **History for checking.** An operation whose response was not observed is recorded as invoked and never returned (indeterminate); a linearizability checker MUST permit it to take effect at any point after invocation, or never.

#### 1.7.9 Read path

P9.1 **ReadIndex (default, MUST be implemented).** On a read, a leader MUST: (1) have committed at least one entry of its own term (else wait; appending a no-op satisfies this); (2) record `readIndex = commitIndex`; (3) allocate a fresh `ctx` (strictly greater than any used before in this leadership) and send heartbeats carrying it **after** step 2; (4) wait for replies with `reply.term = currentTerm` and the same `ctx` from a quorum (the leader counted as one); (5) wait until `lastApplied >= readIndex`; (6) serve the read from the state machine at or after `readIndex`. A reply whose `ctx` pre-dates the read MUST NOT count. If the leader observes a higher term at any point, it MUST abandon the read. Reads MUST NOT be served by followers, nor by a leader that has not completed (1)-(5).

P9.2 **Lease read (optional; default off).** A leader MAY serve a read without a heartbeat round iff all hold:
- (1) it has committed an entry of its own term;
- (2) a quorum (the leader counted) has replied `term = currentTerm` to an AppendEntries whose `sendTime` is `>= leaderClock - (L - Margin)`;
- (3) `Margin` and `L` satisfy the clock assumption below.

*Clock assumption* (stated, and checked by the model as a bounded-offset abstraction). Every member uses a monotonic clock (not wall time, immune to NTP steps and suspend). Over any real interval of length `L`, the local clocks of any two members differ in elapsed time by at most `2 * epsilon * L`, where `epsilon` is the configured relative drift bound. A follower that accepts an AppendEntries from a leader of its current term MUST ignore every RequestVote that would raise its term until `L` of its own monotonic clock has elapsed since that acceptance (it neither bumps its term nor votes); and a member that restarts MUST observe the same wait of `L` after restart before granting any vote or bumping its term, because the volatile wait is lost on crash. The leader measures the lease from the `sendTime` of the heartbeat (never from receipt) and serves while `leaderClock < sendTime + L*(1-epsilon)/(1+epsilon)`. The model's `Margin >= 4*Skew` is a conservative form of this rule. A process pause (garbage collection, VM stall, SIGSTOP) between the check and the reply is outside the assumption; deployments that cannot bound pauses MUST NOT enable lease reads. Lease reads are an optimization of ReadIndex; ReadIndex stays implemented and is the fallback whenever the lease check fails.

P9.3 Both read forms return the state machine value at or after `readIndex`; I12 is the single acceptance criterion.

#### 1.7.10 Writer leases and fencing

P10.1 Writer leases (the Postgres writer and the KV writer, each a distinct lease name) are state in the replicated state machine, written only by committed log entries. They are not a second consensus mechanism and not a transport-level notion.

P10.2 Entry kinds (the lease table is keyed by lease name; the model has one):
- `acquire(name, holder)`: succeeds iff the lease is vacant; sets `holder`, increments `epoch` by exactly one, records `(epoch, holder)`. Otherwise no effect.
- `expire(name, epoch)`: succeeds iff the lease is held and its current epoch equals `epoch`; sets vacant. Otherwise no effect.
- `renew(name, holder, epoch)`: no safety role; it only updates a deterministic log timestamp used by the leader to decide when to propose `expire`.

The `epoch` is the lease's applied-acquisition count, a deterministic function of the committed log. It is the fencing token.

P10.2.1 **Expiry inside the state machine MUST be deterministic.** The rule of §1.3 "reject an acquisition while the lease is unexpired (`now < expires_at_ms`)" is evaluated with `now` = the timestamp carried in the acquisition log entry (stamped by the leader as `max(own monotonic-derived time, previous entry timestamp)`), never a replica's local clock read at apply time; otherwise replicas apply the same entry to different results and I6 fails. With a carried timestamp, "acquire succeeds iff vacant or `entry.ts >= lease.expiresAt`" equals the sequence `expire(epoch)` then `acquire(holder)` in the model, so the model's unconstrained `expire` covers it (D10). Same-epoch renewal by the holder is `renew` and does not change the epoch.

P10.3 Who proposes `expire`: the Raft leader, when its monotonic clock says the holder's last committed `renew` is older than the lease TTL, or when the holder releases. This decision is a liveness heuristic. Safety MUST NOT depend on it: a premature or mistaken `expire` and a skewed clock only cause an unnecessary failover (I14).

P10.4 A holder MUST attach its epoch to every write to the protected resource and MUST stop writing when its local monotonic clock passes `renewDeadline` or on the first rejected write. This is availability hygiene, not the safety mechanism.

P10.5 **Fencing at the resource** (safety mechanism). A protected resource adapter MUST persist `maxEpochSeen` durably, reject any write with `epoch < maxEpochSeen`, and set `maxEpochSeen = epoch` atomically with accepting the write. For the KV writer this is a check in the write path. For Postgres the adapter MUST gate promotion and every WAL-producing session on the epoch (for example a fencing hook that refuses commit from an epoch below the highest the replicas have acknowledged) and MUST promote a standby only after a committed `acquire` with a higher epoch. An adapter that cannot make the check atomic with write acceptance MUST be marked clock-bounded and is **not** covered by I14; the deployment document MUST say so.

P10.6 **Stated safety under clock skew.** With arbitrary clock skew and unbounded pauses, two members may simultaneously believe they hold a lease (the old holder has not noticed expiry). I14 still holds: the old holder's writes carry a stale epoch and are rejected once the resource has seen a higher one; writes accepted in the interval before the resource sees the new epoch are ordered before the new holder's by epoch and are therefore not concurrent writers. Skew can therefore cost availability (spurious failover, rejected writes) but not the single-writer property at a conforming adapter.

#### 1.7.11 Transport and TLS

P11.1 Peer replication links (the Raft port) and client links (`:2379` and the lease/KV client API) use TLS 1.3 only, with mutual authentication, and at least the key exchange and peer-certificate profile that §1.1 requires (hybrid `X25519MLKEM768`, `ML-DSA-65` peer certificates under HIP-1341). A classical-only handshake is a downgrade and MUST be refused. There MUST be no plaintext listener, no `STARTTLS`-style upgrade, and no fallback to plaintext or to an older TLS version on failure. A connection that fails the handshake is closed and counted; it MUST NOT be retried in the clear.

P11.2 **Member certificates bind member ids.** A peer certificate MUST carry the cluster id and the member id in one SAN URI whose scheme is the HIP-1341 workload-identity naming (this spec requires only that the field is single, parseable and issuer-bound), be issued by the cluster's peer CA, and carry the peer EKU. The receiver derives the sender id from the certificate only. A message whose `src`/`leaderId`/`candidateId` differs from the certificate-bound id MUST be discarded and logged.

P11.3 **Roles are separate.** The peer CA and the client CA are different trust roots; the peer listener MUST reject a client-role certificate and the client listener MUST reject a peer-role certificate. A client certificate, however privileged, MUST NOT be able to send RequestVote, AppendEntries or any Raft message. Client authorization (which `clientId` or key prefix a certificate may use) is a separate check applied on the client listener only and is not a Raft concern.

P11.4 A certificate whose member id is not in `M`, whose cluster id differs, or which has expired or been revoked MUST be refused. Certificate rotation MUST not require restarting a quorum at once; rotating a member's certificate replaces the key, not the member id.

P11.5 Transport failures have no protocol meaning (I13). A reset, a refused handshake or a timeout is observed only as "no message arrived".

#### 1.7.12 Differences from standard Raft

Every row is a deliberate difference or addition. The argument column states why safety is preserved; the last column states whether the model contains it. "Strengthens" means the Raft rule's guard is conjoined with an extra condition that holds in every conforming Raft execution, so the set of reachable states is a subset of Raft's.

| # | Difference | Safety argument | In model |
|---|---|---|---|
| D1 | Peer identity is certificate-bound (P1.5, P11.2). Raft assumes honest, authenticated senders. | Supplies exactly Raft's assumption. Messages with a mismatching sender are dropped, which is a loss, which Raft tolerates. I1 then holds as in the paper. | Yes: honest-origin messages only; `AuthenticatedLeader` |
| D2 | Acknowledgements are bound to `(term, index, prevLogTerm, entry id)` (I8). Raft's reply is `(term, success, matchIndex)`. | Strengthens. The extra conditions are true for every reply a correct follower sends in the leader's own term, because of Election Safety and Log Matching. Counting fewer replies delays commit (liveness) but never admits a commit Raft would refuse. Defence in depth against a term shared by two writers. | Yes: `HandleAER`, `MatchIndexSound` |
| D3 | Followers compare full entry identity when detecting a conflict (I9), not only the term at the index. | Strengthens. Same index and same term imply same entry in Raft (one leader per term, append-only), so the two rules coincide on conforming executions. When they would differ the entry is not the leader's, and deleting it is the safe action. Never reaches an index `<= commitIndex` because committed entries agree (I6). | Yes: `HandleAE` |
| D4 | Lowest-id election-timeout stagger (P6.4). | Timer only. Raft's safety proof quantifies over arbitrary timeouts, including all that this rule produces; the vote rule is untouched. Affects which of several eligible candidates is likely to win first. | Yes: `Timeout` is enabled for every member at any time (a superset) |
| D5 | Step-down in the current term without a higher term (P6.5). | Removes the leader from the set of actors and changes no persisted field. Every property is monotone in the set of leader actions, and I3 is unaffected because the log is untouched. A leader that is deposed this way and wins again must win a higher term (I1). | Yes: `StepDown`, `DeposalOnlyByTerm` |
| D6 | PreVote allowed (P6.6). | Gates term increments only; a refused PreVote is indistinguishable from a delayed timeout. It never grants a vote P6.2 refuses. | Yes (subsumed by D4: `Timeout` always enabled) |
| D7 | Client sessions and exactly-once apply (P8.2) in the state machine. | This is dissertation 6.3, not a Raft change: the table is a function of the committed prefix, so State Machine Safety (I6) makes it identical on every member. Duplicate entries for one `pid` are legal and deduplicated at apply. | Yes: `ApplyEntry`, `ExactlyOnce` |
| D8 | ReadIndex with fresh `ctx` (P9.1). | Dissertation 6.4. The fresh `ctx` rules out a reply to an older heartbeat proving leadership at a later time; the no-op rule gives Leader Completeness for the read index; the quorum round proves no higher-term leader was elected before the read began. | Yes: `ReadStart/ReadAck/ReadDone` |
| D9 | Optional lease read (P9.2). | Dissertation 6.4, conditional on the stated clock assumption. Proof: any new leader needs a vote quorum that intersects the quorum that acknowledged the heartbeat; the intersecting member either is the old leader (it steps down on granting) or ignores vote requests until `L` after accepting the heartbeat, which exceeds the leader's lease window by the margin. Restart re-arms the wait. | Yes, with bounded clock offset; negative control (Margin 0) |
| D10 | Writer-lease layer (§1.7.10): acquire/expire entries, epoch counter, resource-side fencing. | Lease ownership is state-machine data and inherits I6. Epoch uniqueness follows from apply being deterministic and `acquire` requiring a vacant lease. Mutual exclusion at the resource follows from the fencing check alone, with no clock. Expiry by clock is only a trigger for a proposal (any `expire` is safe). Clocks affect availability only. | Yes: `LeaseAcquire/LeaseExpire/WriterWrite`, `FencingSafe` |
| D11 | Lease wait re-armed on restart (P9.2). | Needed only because the volatile wait is lost on crash; omitting it breaks D9. It delays voting after a restart, a liveness cost. | Yes: `Restart` sets `nvu` |
| D12 | Static membership; no joint consensus (13). | Removes a source of unsafety rather than adding one. Replacement of a member is an offline, operator-run procedure. | Not applicable (fixed `Server`) |
| D13 | Heartbeat replies echo `matchEntryId`/`prevLogTerm` and always carry `term` even on rejection. | Rejections with the leader's term count only as "follower recognised this term" for ReadIndex; they never move `matchIndex`. | Yes |

Non-differences that are easy to mistake for differences: no-op on election (dissertation 6.4), CheckQuorum-style step-down (D5), and "a leader does not commit older-term entries by counting" (I7) are all as in the papers.

#### 1.7.13 Out of scope of this document

Membership change, snapshots/compaction, and log compaction interplay with the session table are not in the model. Requirements that bind implementations now: membership is static (D12); a snapshot MUST be taken only at an applied index `<= commitIndex`, MUST contain the kv state, session table and lease table, and an InstallSnapshot that is not a prefix of the receiver's committed log MUST be refused or MUST replace a log only above its own `commitIndex`; etcd compaction and defragmentation MUST be local to a member and MUST NOT change replicated state.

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
- **Standard Raft with named differences over a bespoke protocol**: The three properties the system must never violate (no lost acknowledged write, no two writers, no committed write reported failed) are Leader Completeness, Election Safety and the stable-result rule of the Raft dissertation 6.3, all with published proofs. Every difference of §1.7.12 is a restriction, a dissertation chapter 6 mechanism, or the lease layer, which is state-machine data plus an external fencing check and adds nothing to the consensus proof. A reachability monitor that deposes or replaces a leader outside term and vote creates two leaders in one term by construction, which is why §1.7.5 I13 forbids it.
- **Explicit 3-host vs. 4-domain boundary**: Publishing the Pigeonhole Principle proof normatively prevents operators from deploying fragile 4-validator-on-3-host topologies that silently violate $N - 1$ chain liveness.
- **O11y as the compute receipt pipeline**: Inference and agent runtimes already emit execution telemetry to `/v1/o11y` ([HIP-1240](./hip-1240-o11y-the-observability-plane.md)). Signing canonical receipts at execution time and committing Merkle roots per epoch reuses the existing observability and S3 archive planes without putting per-request cryptographic settlement on the EVM hot path.

## Security Considerations

- **Split-brain & zombie writers**: Mitigated by durable `fsync` term persistence, non-preemptive bounded leases, active Ingress connection draining on epoch change, and storage-layer `epoch` CAS / `If-Match` rejection. Residual risk: extreme local monotonic-clock drift exceeding $\Delta_{\text{skew}}$; mitigated by enforcing NTP/PTP drift monitors that trigger voluntary step-down if clock skew exceeds threshold.
- **Replicated-log profile (§1.7)**: a forged `leaderId` lets an attacker make a follower truncate its log, so the certificate-bound sender is the only defence (§1.7.11); a client certificate accepted on the peer port can win an election, so roles use separate trust roots; a plaintext fallback turns a TLS error into a downgrade; losing `currentTerm` or `votedFor` on restart permits two votes in a term; the session table returns stored results to any retry, so `clientId` MUST be bound to the authenticated client; lease reads are unsafe under unbounded process pauses and MUST stay off unless the operator can bound them; and a resource whose `maxEpochSeen` is not durable re-admits a stale holder after restart.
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
7. **Raft safety profile (§1.7)**: the invariants of §1.7.5 hold in the model `assets/hip-1482/QuasarHA.tla` (results and bounds in `assets/hip-1482/CONFORMANCE.md`), and each invariant has the executable test named there, including the six named regression tests and a linearizability check of recorded client histories with indeterminate (UNKNOWN) writes.
8. **OSS hygiene gate**: Automated static scanning of public OSS templates and tests MUST find zero private cluster hostnames, zero RFC 1918 production IP literals, and zero hardcoded secrets.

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
- D. Ongaro and J. Ousterhout, "In Search of an Understandable Consensus Algorithm", USENIX ATC 2014
- D. Ongaro, "Consensus: Bridging Theory and Practice", Stanford PhD dissertation, 2014 (chapter 6 client interaction and read-only queries; 9.6 PreVote); and the published `raft.tla`
- M. Herlihy and J. Wing, "Linearizability: A Correctness Condition for Concurrent Objects", TOPLAS 1990
- NIST FIPS 203 (ML-KEM) and NIST FIPS 204 (ML-DSA)
- RFC 5737 — IPv4 Address Blocks Reserved for Documentation

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
