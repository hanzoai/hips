# Quasar HA conformance plan

Spec: HIP-1482 section 1.7 (the Raft safety profile). Model: `QuasarHA.tla`. This file maps every invariant to an executable test, names the regression test for each counterexample already found, and records what the model checker did and did not establish. Test names are `snake_case` identifiers for the Rust test crate `ha-sim` (the daemon is Rust); rename mechanically if the harness lands elsewhere. Nothing here was run against `hanzod`; the code was deliberately not read.

## 1. Harness (what the tests run on)

The node under test runs behind three injected interfaces and nothing else: `Transport` (send/recv of authenticated frames), `Storage` (append, fsync, read; persisted term/vote/log), `Clock` (monotonic now, timers). No wall clock, thread or socket is touched outside them. The deterministic simulator provides:

- a single-threaded event queue with virtual time and one seeded PRNG; every failure prints `seed`, and `HA_SEED=<n> cargo test <name>` replays it bit for bit;
- network faults per link and direction: drop, duplicate (any number of times, any later time), reorder, delay, symmetric and asymmetric partition, heal;
- crash and restart at every persist/send boundary, with torn-tail writes and fsync-lie injection (the second is expected to be detected or to stop the member, 1.7 P1.3), restarting from the persisted bytes only;
- clock faults (offset, rate drift up to `epsilon`, member pause) used only by the lease-read tests;
- forged-sender and wrong-role frames injected by a test peer (transport tests).

After **every** simulator step the harness evaluates state invariants (names mirror the TLA predicates) and after every transition the action properties. A violation aborts with the seed and the event trace. Each scenario is run as (a) a scripted schedule and (b) a swarm of random schedules (default 10^5 seeds in CI, 10^7 nightly).

A second tier runs the real binary on a three-node sandbox cluster (never on the production hosts) under fault injection (`iptables`/netem in a namespace, `kill -9`, SIGSTOP) with a Jepsen-style client, producing histories for the checkers of section 3.

## 2. Invariant to test

| Spec | Model name | Test (simulator unless noted) | Failure it must detect |
|---|---|---|---|
| I1 Election Safety, durable vote | `ElectionSafety`, `VoteOncePerTerm` | `inv_election_safety_swarm`; `vote_survives_restart` (crash after vote persisted, before reply, then re-solicited by a rival in the same term); `vote_not_persisted_is_refused` (storage fails on `fsync`: member must not reply) | two leaders in one term; vote cast twice after restart |
| I1 authenticated leader | `AuthenticatedLeader` | `leader_identity_is_cert_bound` (transport tier: frame with `leaderId` of another member over a valid cert is dropped and logged) | forged leader accepted |
| I2 Term monotone | `TermMonotone` | `term_monotone_across_restart`; `unreadable_term_blocks_start` (corrupt term file: member does not start or vote) | term reset to 0 |
| I3 Leader Append-Only | `LeaderAppendOnly` | `leader_never_truncates_own_log` (action property across every swarm step) | leader rewrites its log |
| I4 Log Matching | `LogMatching` | `inv_log_matching_swarm` | divergent logs share an (index, term) |
| I5 Leader Completeness | `LeaderCompleteness` | `committed_entry_in_every_later_leader` (swarm: record every committed entry, check against each new leader at election); `stale_log_cannot_win` (candidate with shorter log of the same last term is refused a vote) | acknowledged write missing after failover |
| I6 State Machine Safety | `StateMachineSafety` | `inv_state_machine_safety_swarm`: apply streams of all members are prefixes of one another | two members apply different entries at one index |
| I7 Commit rule | `CommitCurrentTermByCount` | `no_commit_of_prior_term_by_count` (the figure-8 schedule of Raft paper section 5.4.2, with restarts); `commit_requires_quorum_acks` | prior-term entry committed on a count and later lost |
| I8 Bound acknowledgements | `MatchIndexSound` | `ack_wrong_entry_id_ignored`; `ack_wrong_prev_term_ignored`; `ack_stale_term_ignored`; `ack_duplicate_and_reordered_idempotent` | a reply for entry X counted for entry Y |
| I9 Truncation | `NoOverwriteCommitted` | `conflicting_suffix_truncated_on_catch_up`; `follower_never_deletes_at_or_below_commit_index` (assertion trips if an AppendEntries asks it to) | committed entry changed; orphan survives |
| I10 Proposal identity, exactly-once | `ClientAckStable`, `ExactlyOnce` | `retry_same_pid_applies_once` (same pid appended at two indexes by two leaders, applied once); `result_survives_leader_change`; `session_table_rebuilt_on_restart`; `session_table_in_snapshot` | double apply; ack for an effect later absent |
| I11 No definitive failure on doubt | structural | `lost_response_is_unknown_never_reject` (drop every reply, assert the client API returns `Unknown`, never `Rejected`); `not_leader_is_hint_not_outcome`; `unknown_then_retry_returns_stored_result` | client told "failed" for a committed write |
| I12 Linearizable reads | `ReadLinearizable` | `read_index_*` below; linearizability checks of section 3 | stale or dirty read |
| I12 ReadIndex mechanics | `ReadStart/ReadAck/ReadDone` | `read_waits_for_current_term_commit`; `read_stale_heartbeat_ack_not_counted` (ack for ctx n does not satisfy read n+1); `read_isolated_leader_blocks`; `read_after_higher_term_abandoned` | read served by a deposed leader |
| I13 Leadership only by term/vote | `DeposalOnlyByTerm`, `DropIsInert` | `transport_error_does_not_depose` (reset every connection of a leader, assert term, vote, log, role unchanged until the election timer fires); `no_leader_without_vote_quorum`; `partitioned_leader_steps_down_only_on_term_or_checkquorum` | a member leaves or takes leadership by any non-term path |
| I14 Fencing | `FencingSafe` | `lease_epoch_strictly_increases`; `old_holder_write_rejected_after_new_epoch`; `resource_restart_keeps_max_epoch`; `fencing_holds_under_arbitrary_clock_skew` (skew and pauses larger than any TTL) | two writers accepted by the resource |
| I15 Lease-read safety | `ReadLinearizable` with `ReadMode = "Lease"` | `lease_read_ok_within_assumption` (rates up to `epsilon`); `lease_read_restart_waits` (restart then immediate rival election must be refused); `lease_read_violated_beyond_assumption` (negative: drift past `epsilon` must be able to produce a stale read, proving the check has teeth) | stale read under lease |
| I16 Transport | `AuthenticatedLeader` | `no_plaintext_listener` (port scan of every bound socket in the sandbox); `tls_downgrade_refused`; `client_cert_rejected_on_peer_port`; `peer_cert_rejected_on_client_port`; `cert_member_id_not_in_set_refused`; `sender_field_differs_from_cert_dropped` | plaintext or role confusion |

Mutation gate: each row is accompanied by a one-line mutation of the implementation (drop the bound check, skip the persist, count the ack without the term check, compare terms only, skip the session lookup, serve reads without the heartbeat) that the named test must turn red. CI runs the mutation list once per release; a mutation that survives is a test gap.

## 3. Linearizability checking

- **History capture.** The client wrapper records, per operation, `invoke(ts, client, op)` and `return(ts, client, result)`. Timestamps come from the simulator's virtual clock (tier 1) or a single monotonic source on the load generator (tier 2). An operation with no observed response (timeout, connection lost, `Unknown`) is recorded with no `return`; it is indeterminate (1.7 P8.6) and may take effect at any later point or never.
- **Checkers.** Histories are exported as JSON lines and checked by Porcupine (Go, `porcupine.CheckOperations` with a model per object) and, for the etcd list-append workload, by Elle (`jepsen.elle`) as a cross-check. A failed check writes the minimal history and an HTML timeline.
- **Models.** (1) Register with `get/put/cas`, where `cas` returns a deterministic committed result. (2) Queue: `enqueue`, `claim(slot)`, `ack`; the claim result names the claimant, so a second caller cannot be told it holds a slot it does not. (3) Lease: `acquire`, `expire`, `fenced_write(epoch)`; legal histories have accepted writes with non-decreasing epochs and one holder per epoch. (4) Session retry: a retried `(clientId, requestId)` returns the first result; the model forbids two effects.
- **Workloads.** Mixed read/write/cas on few keys (to force contention), queue claim storm with retries after dropped replies, lease churn with expiry and failover. Nemeses: partition (random halves, isolate leader, bridge), kill and restart, pause, clock skew (lease reads only), packet duplication and reordering. 10^3 histories per nemesis nightly, 30 s per history in tier 2.
- **Acceptance.** Zero non-linearizable histories. Histories with `Unknown` writes are accepted only when some placement of each unknown write explains the reads.

## 4. Regression tests for the counterexamples already found

Each test is deterministic (scripted schedule, no seed dependence) and also has a swarm variant that hunts the same bug class. For each: the scenario, the pass condition, the invariant that governs it, and the mutation that must turn it red.

1. **`regress_two_writers_share_term`**. Two members both lead term `T`. Script: partition so that `m1` and `m2` each hold a vote quorum in term `T` by counting a vote cast in `T` and a replayed vote after a restart that lost `votedFor`; also, a leader-election path that does not require a quorum of votes in a strictly higher term. Pass: the second election never completes; with `votedFor` persisted and the vote rule enforced, at most one member holds `T`; a forged `AppendEntries(T, m2)` over `m1`'s certificate is dropped. Governs I1, I13, SPEC 3.2, 11.2. Mutation: do not persist `votedFor` before replying, or accept `leaderId` from the message body.
2. **`regress_replica_acks_identical_entries_from_two_writers`**. Two writers of one term (the previous scenario with I1 deliberately bypassed in a unit harness) send entries with the same `(term, index)` but different payloads; a follower acknowledges the one it holds. Pass: a leader counts the acknowledgement only for the entry whose `matchEntryId` it holds; the other writer's entry never reaches `matchIndex` on that replica; neither commits on a count that mixes them; reordered and duplicated acknowledgements change nothing. Governs I8, D2, D3. Mutation: count by `(term, matchIndex)` only; compare terms only on conflict.
3. **`regress_committed_write_reported_failed_after_concurrent_read`**. A write commits; its response is lost; a read from another client runs concurrently and observes (or races) the same entry; the original client's retry or the read path then yields a failure. Pass: the client sees `Unknown` at worst, never `Rejected`; the retry with the same `(clientId, requestId)` returns the stored OK result; the Porcupine register model accepts the history; no code path derives a write outcome from the result of a read. Governs I10, I11, I12, SPEC 8.4, 8.5. Mutation: derive the write result by re-reading current state at response time; return `Rejected` when the leader lost leadership after appending.
4. **`regress_queue_slot_taken_by_another_caller`**. Caller A and caller B claim the same queue slot; A's response is lost and A retries after B's later claim has been applied. Pass: A's retry returns A's stored first result (A won, or A lost deterministically), B's result is B's; at no point does the response for `pid` A report B's claim; the queue model accepts. Governs I10, SPEC 8.2, 8.4. Mutation: recompute the claim result at retry time from current slot state; evict the stored result before the retry window.
5. **`regress_orphaned_suffix_survives_catch_up`**. A deposed leader holds uncommitted entries at indexes `k..k+2`; it is partitioned, the new leader commits different entries at `k..`; the old leader rejoins (also variant: restarts first). Pass: after catch-up the old leader's log equals the new leader's from `k` on; none of its old entries is ever applied, acknowledged or re-advertised; `commitIndex` of any member never covers an orphan; the committed prefix never changed (`NoOverwriteCommitted`). Governs I4, I9, I3, SPEC 7.5. Mutation: truncate only on a term mismatch at `prevLogIndex` and never beyond it; append without deleting a conflicting suffix; restart replays a stale log tail.
6. **`regress_unilateral_deposal`**. A member (or a monitor) deposes the leader, or promotes itself, because of transport errors: resets, refused handshakes, failing health probes, an expired lease timer. Pass: every one of those events leaves `currentTerm`, `votedFor`, log and role unchanged on the leader; a new leader appears only through a candidate incrementing the term and winning a vote quorum; a member that merely times out follows the normal election path and the old leader steps down only on seeing the higher term. Governs I13, SPEC 11.5. Mutation: any code path that sets role from a connection error, health result or lease timeout without a term.

## 5. Model-checking results

Model: `QuasarHA.tla`, run with TLC 2026.12 (`tla2tools.jar` latest release) under Java 17 on a LAN host with `nice 19`, never on the production control path. Transport is a message set: delivery never consumes (so every message can be delivered any number of times: duplication) and any delivery order is allowed (reordering); `Drop` removes a message (loss). Because delivery does not consume, any behaviour containing a drop is matched by one that merely never delivers the dropped message; `Drop` therefore adds no reachable non-message state and is switched off (`AllowDrop = FALSE`) in the exhaustive runs and on in the run that checks `DropIsInert`.

Run on evo (Linux amd64, Java 17.0.21, `tla2tools.jar` 2026.12.15, `nice 19`, 3-8 workers) on 2026-12-15. Each row names its `.cfg`; raw logs are not committed. All rows use 3 members and `Inv` (section 5 of SPEC) plus the action properties `LeaderAppendOnly TermMonotone VoteOncePerTerm NoOverwriteCommitted CommitCurrentTermByCount DeposalOnlyByTerm DropIsInert`, except the reachability and negative-control rows, which check one named predicate.

**Positive runs (expected: no violation)**

| Config | Bounds | Result |
|---|---|---|
| `QuasarHA_tiny.cfg` | 3 servers, 2 clients, terms <= 2, log <= 2, appends <= 2, no restart, no reads, no leases, all 3 members may time out, loss off | **Exhaustive, completed, no error.** 200,098,634 states generated, 13,431,917 distinct, depth 32. |
| `QuasarHA.cfg` (full bounds) BFS | 3 servers, 2 clients, terms <= 3, log <= 3, appends <= 4, 1 restart, ReadIndex, 3 lease holders, loss on, dup/reorder inherent | **Not exhaustive.** Stopped (time-box) with 44,762,654 generated, 6,321,158 distinct, 4,284,146 on queue, BFS complete through depth 14, no violation. Full-bound exhaustive search is beyond this budget (about 1M new states per minute and still widening). |
| `QuasarHA.cfg` random simulation | same bounds, depth 60 | 78,228,105 states checked over 600,177 random traces (mean length 48), no violation of any invariant (simulation mode; the action properties are not claimed here). A sample, not a proof. |
| `QuasarHA_readpath.cfg` | 1 client, only s1 may time out, log <= 1, ReadIndex with heartbeat quorum, no restart | Not exhaustive: 59,530,570 generated, 6,603,414 distinct, BFS complete through depth 25, no violation. The reachability row below shows read completion at depth 23, so completed reads were checked. |
| `QuasarHA_fence.cfg` | only s1 may time out, 2 writer-lease holders, epochs <= 2, log <= 3 | Not exhaustive: 21,864,726 generated, 3,637,834 distinct, complete through depth 15, no violation (fencing reachable at depth below that, see below). |
| `QuasarHA_drop.cfg` | loss ON (`AllowDrop`), 1 restart, ReadIndex heartbeat, 1 holder | Not exhaustive: 29,934,788 generated, 3,998,287 distinct, complete through depth 15, no violation (`DropIsInert` included). |

Reading the "complete through depth d" rows: BFS visits every state reachable in at most `d` steps before moving on, so these are exhaustive bounded checks of all behaviours of up to `d` actions, not of all behaviours.

**Reachability (the invariants are not vacuous)** — each is an invariant that TLC is expected to violate, the trace being the witness:

| Predicate | Result |
|---|---|
| `NeverAcked` (a write is acknowledged to a client) | violated, 17-state trace: election, propose, replicate, commit by count, `ClientRespond`, `ClientRecvAck` (`QuasarHA_sanity_NeverAcked.cfg`) |
| `NeverReadDone` (a ReadIndex read completes) | violated at depth 23 (`QuasarHA_sanity_NeverReadDone.cfg`) |
| `NeverFencedWrite` (the resource accepts a write under a committed epoch) | violated (`QuasarHA_sanity_NeverFencedWrite.cfg`) |

**Mutation control (session table off)**: `QuasarHA_nodedupe.cfg` sets `SessionDedupe = FALSE` (apply ignores the session table). `Inv` is violated at depth 19: one proposal id appended twice by one leader, both committed and applied, so `ExactlyOnce` fails.

**Directed controls, run from `Init` through a scripted prefix** (`QuasarHAReach.tla`). The script is a fixed sequence of ordinary `QuasarHA` actions (election of s1 in term 2, no-op committed on all three members at local time 0, five clock ticks, s2 times out and wins s3's vote in term 3, c1's write is committed and acknowledged by s2, c1 reads from s1); after the last step the full `Next` is free. The script is therefore reachable from `Init` by construction, and TLC confirms it: the witness invariant `ScriptNotDone` is violated, i.e. the script runs to its end (`QuasarHAReach_unsafe_reachable.cfg`: 41 states; `QuasarHAReach_lease_reachable.cfg`: 2,140 generated, 200 distinct). This replaces the hand-built start state of the previous revision.

| Config | Read mode | Result from the scripted state |
|---|---|---|
| `QuasarHAReach_unsafe.cfg` | `Unsafe` (deposed leader answers with no quorum check) | `ReadLinearizable` violated: the read misses c1's acknowledged write (1,400 generated, 546 distinct) |
| `QuasarHAReach_lease_margin0.cfg` | `Lease`, `Margin = 0`, clock offsets within `Skew = 1` | `ReadLinearizable` violated, the same stale read (5,668 generated, 1,739 distinct) |
| `QuasarHAReach_readindex.cfg` | `ReadIndex` | **Exhaustive over everything reachable after the script, no error**: 1,292,661 generated, 68,064 distinct, depth 53. The deposed leader cannot complete a ReadIndex read because the heartbeat replies carry term 3 |
| `QuasarHAReach_lease_margin4.cfg` | `Lease`, `Margin = 4 = 4*Skew` | Not exhaustive: stopped at 6,469,912 generated, 996,778 distinct, BFS complete through depth 46, no violation (the run ended when the host became unreachable). The free phase after the script includes every clock choice and message delivery, so it is large |

The pair `lease_margin0` / `lease_margin4` differs only in `Margin`, and the script contains the exact clock configuration of the margin argument (leader slow by `Skew`, voter fast by `Skew`, heartbeat acknowledged at local time 0, vote after the voter's lease wait). Together with `QuasarHA_nodedupe.cfg` (above) these show that `ReadLinearizable` and `ExactlyOnce` fail when the mechanism they guard is removed.

**Model bounds and reductions, stated plainly**

- The exhaustive row is a reduced configuration (terms <= 2, logs <= 2); the requested bounds (terms <= 3, log <= 3) are covered only by the partial BFS and the sample above. No counterexample was found in any run; none of the runs is a proof at the requested bounds.
- `SYMMETRY` over servers and clients is used when `Holders` is all or none of the servers and `Candidates` is all servers; slices that restrict `Candidates` or `Holders` use client symmetry only.
- `MaxMsg` bounds the size of the message set (the state constraint `BoundC`), which also bounds how long a behaviour can run.
- Loss is off in the exhaustive runs, by the argument above, and on in `QuasarHA_drop.cfg`.
- Not modeled: snapshots, membership change, real clock rates (a bounded offset `Skew` stands in), TLS, storage faults, liveness.

## 5a. Compositional checking: which slice discharges what, and when composition is sound

The full model is too large to check exhaustively at the requested bounds (attempts on evo, dgx and a 64 GB workstation, below), so it is split into slices. **None of the slices completed**; the slice bounds are the ones the checks were aimed at, and the table in 5a-results records how far each run got. Runs used a user-local JDK 21 (Temurin 21.0.13), `-Xmx24g` (12-16 GB when two ran together), 3-6 workers, normal I/O class; the workstation was shared with heavy builds (load above 240), so throughput varied by a factor of five.

| Slice | Config | Bounds | Discharges (invariant / property) |
|---|---|---|---|
| A. Log and election core | `QuasarHA_core.cfg` | 3 servers, 1 client, terms <= 3, log <= 3, appends <= 5, 1 restart, sessions on, reads and leases off, message loss ON, duplication and reordering inherent | I1 `ElectionSafety`, `AuthenticatedLeader`, `VoteOncePerTerm`; I2 `TermMonotone`; I3 `LeaderAppendOnly`; I4 `LogMatching`; I5 `LeaderCompleteness`; I6 `StateMachineSafety`; I7 `CommitCurrentTermByCount`; I8 `MatchIndexSound`; I9 `NoOverwriteCommitted`; I10 `ExactlyOnce` and `ClientAckStable` for one client across three terms; I13 `DeposalOnlyByTerm`, `DropIsInert` |
| B. Client sessions | `QuasarHA_session.cfg` | 3 servers, 2 clients, terms <= 2, log <= 3, appends <= 4, 1 restart, reads and leases off, loss ON | I10 `ExactlyOnce` and `ClientAckStable` with two clients interleaved; the log invariants again at two clients |
| C. Reads | `QuasarHA_readpath.cfg`, `QuasarHAReach_*.cfg` | unchanged (section 5) | I12 `ReadLinearizable` for ReadIndex; I15 for lease reads; the directed controls |
| D. Fencing | `QuasarHA_fence.cfg` | unchanged (section 5) | I14 `FencingSafe` |

**Why composing A, B, C and D is sound, and where it is not.**

1. *The log layer is data independent.* No action of election, replication or commit reads an entry's payload: `HandleAE`, `HandleAER` and `AdvanceCommitIndex` compare entries only as whole values for equality and read only `.term`; `Propose` only constructs entries. So the log invariants (I1-I9, I13) are properties of opaque values, and slice A, with the payloads `noop` and `put(c1,1)` (two distinct values, hence both equality and inequality are exercised), stands for every payload alphabet. This is an argument by inspection plus data independence, not a mechanised cutoff theorem; the alphabet size needed by the equality checks (at most a handful of distinct entries per index) is covered by `noop`, `put` and, in slice B, `put(c2,1)`.
2. *The state machine is a function of one sequence.* `SMOf(s)` and `CommittedSM` apply the committed prefix, and State Machine Safety (slice A) says every member's committed prefix is a prefix of the single ghost sequence `committed`. So the session, exactly-once and lease properties are properties of `ApplyLog` over sequences that the log layer can produce, and need not be re-proved with every leader-change schedule: they need the log layer only through "the committed sequence is the same everywhere and only grows". Slices B and D check these properties over the sequences the real protocol generates within their bounds.
3. *Clients are independent in the session table.* `sess[c]` and `at[c]` are per-client; clients interact only through their positions in the log. Slice B (two clients) therefore covers the interaction; a third client adds no new pairwise interaction beyond symmetry. This is by symmetry, not by a larger run.
4. *Loss is inert.* A behaviour with a dropped message is matched by the same behaviour in which the message is never delivered (delivery does not consume messages), so loss adds no reachable non-message state; slices A and B still run with loss on, and `DropIsInert` is a checked property.

### 5a-results. Slice runs on the workstation (2026-12-15)

All: no violation of any invariant or action property, none completed. "Through depth d" means every behaviour of at most d actions was checked.

| Slice | Config | Distinct states at stop | Through depth | Notes |
|---|---|---|---|---|
| A, as specified (loss ON, no message cap) | `QuasarHA_core.cfg` | 4,167,378 | 14 | queue still growing; stopped for the cap run below |
| A, message-set cap 8, loss off | `QuasarHA_core_cap8.cfg` | 8,388,691 (48,102,599 generated) | 16 | queue 5.06M and growing |
| A, appends <= 3, cap 8, loss off | `QuasarHA_core_a3.cfg` | 3,400,151 (18,894,429 generated) | 14 | queue 2.07M and growing |
| B sessions, 2 clients, terms <= 2, cap 8, loss off | `QuasarHA_session.cfg` | 5,436,332 (34,453,315 generated) | 16 | queue 3.39M and growing |
| C reads, unchanged | `QuasarHA_readpath.cfg` | 3,594,067 (29,367,219 generated) | 23 | queue 1.28M and growing |
| D fencing, unchanged | `QuasarHA_fence.cfg` | 5,734,288 (36,271,238 generated) | 16 | queue 3.30M and growing |

The only exhaustive results remain the reduced configurations of section 5 (terms <= 2, log <= 2: 13,431,917 distinct states) and the ReadIndex slice after the scripted failover (68,064). Consequently the compositional argument of 5a rests on exhaustive evidence for the reduced bounds, bounded evidence for the stated bounds, and the structural arguments (data independence, state machine as a function of one sequence); it should be read that way. To finish a slice exhaustively the model itself must be reduced (for example abstracting the AE batch to one entry and the commit index out of the message, or fixing the election order), which changes what is checked and is a decision for the reviewer.

Where composition is **not** established by a run, stated exactly:

- **Cross-client sessions over three terms.** Slice B is limited to terms <= 2 and slice A to one client. Two clients retrying across three leaders is covered only by the argument in 3 above.
- **Reads across leader changes at three terms.** Slice C is exhaustive only for the scripted failover (ReadIndex) and the bounded BFS; it is not exhaustive over all three-term schedules with restarts. I12 at full bounds is therefore discharged by the bounded runs, the directed controls and the proof structure (ReadIndex needs a current-term commit, a quorum round and a fresh ctx), not by one exhaustive run.
- **Fencing across a leader change.** Slice D lets only s1 time out, so no failover occurs inside it. Epoch uniqueness and monotonicity across a failover follow from item 2 (the lease table is a function of the committed sequence, which slice A shows is agreed on); resource-side fencing is a guard on `WriterWrite`, independent of leadership. Not checked together.
- **Lease reads and restarts** are checked only through the scripted state (`QuasarHAReach_lease_*`), with `Restart` disabled there.
- The data-independence claim in item 1 is an inspection argument; a change that makes any log-layer action read a payload invalidates it and requires re-running slice A with that payload alphabet.

## 6. What the model does not show

It is finite: terms <= 3, logs <= 3, 3 members, 2 clients, one write plus one read each, a single lease name, a cap on the number of in-flight messages. A pass is a proof for those bounds, not an unbounded proof; the unbounded argument is the Raft paper's, extended per SPEC 12. It abstracts TLS, real clock rates (replaced by a bounded offset), snapshots and membership change, storage corruption, and liveness. The conformance tests of section 2 carry the abstracted parts.
