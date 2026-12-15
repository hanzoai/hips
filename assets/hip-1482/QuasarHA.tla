------------------------------- MODULE QuasarHA -------------------------------
(***************************************************************************)
(* Quasar HA = Raft (Ongaro & Ousterhout 2014; Ongaro dissertation 2014)    *)
(* plus (a) client sessions and ReadIndex / lease reads (dissertation ch.6),*)
(* (b) a writer-lease state machine fenced by epoch, and (c) a defence-in-  *)
(* depth entry-identity binding on acknowledgements.                        *)
(*                                                                          *)
(* Transport: a SET of messages.  Delivery never consumes a message, so     *)
(* every message may be delivered any number of times (duplication) in any  *)
(* order (reordering); Drop removes a message (loss).  Messages are only    *)
(* ever created by honest actions: msrc is authentic (member-cert binding). *)
(*                                                                          *)
(* Persisted: currentTerm, votedFor, log.  Volatile: everything else.       *)
(* The replicated state machine is a FUNCTION of the committed log prefix   *)
(* (ApplyLog), so the session table and the lease table are part of it by   *)
(* construction and are rebuilt on restart.                                 *)
(***************************************************************************)
EXTENDS Integers, FiniteSets, Sequences, TLC

CONSTANTS Server, Client, Holders, Nil
CONSTANTS MaxTerm, MaxLog, MaxMsg, MaxRestart, MaxAppend, MaxHB, MaxEpoch
CONSTANTS ReadMode      \* "ReadIndex" | "Lease" | "Unsafe" (Unsafe = negative control)
CONSTANTS AllowDrop     \* BOOLEAN
CONSTANTS SessionDedupe \* BOOLEAN (FALSE = negative control)
CONSTANTS Skew, LeaseDur, Margin, MaxNow
CONSTANTS Reads        \* BOOLEAN: clients issue the read after their write (FALSE = slice without reads)
CONSTANTS Candidates   \* servers whose election timer may fire (a slice bound; Server = unrestricted)

Follower == "F"
Candidate == "C"
Leader == "L"

VARIABLES currentTerm, votedFor, log                    \* persisted
VARIABLES state, commitIndex, votesGranted, nextIndex, matchIndex
VARIABLES msgs
VARIABLES rd, hbSeq                                      \* ReadIndex state
VARIABLES now, lc, nvu, ackT                             \* clocks (lease read)
VARIABLES cphase, cunk, ackIdx, ackedW, floorW, floorR, readRes  \* clients
VARIABLES committed, elected, nApp, nRst                 \* ghosts
VARIABLES res, resMax                                    \* fenced resource

gTerm == <<currentTerm, votedFor>>
gLdr  == <<nextIndex, matchIndex>>
gRd   == <<rd, hbSeq>>
gClk  == <<now, lc, nvu, ackT>>
gCli  == <<cphase, cunk, ackIdx, ackedW, floorW, floorR, readRes>>
gGh   == <<committed, elected, nApp, nRst>>
gRes  == <<res, resMax>>

vars == <<currentTerm, votedFor, log, state, commitIndex, votesGranted, nextIndex,
          matchIndex, msgs, rd, hbSeq, now, lc, nvu, ackT, cphase, cunk, ackIdx,
          ackedW, floorW, floorR, readRes, committed, elected, nApp, nRst, res, resMax>>

\* ------------------------------------------------------------------ helpers
Min(a, b) == IF a < b THEN a ELSE b
Max(a, b) == IF a > b THEN a ELSE b
Quorum == {q \in SUBSET Server : Cardinality(q) * 2 > Cardinality(Server)}
IsPrefix(a, b) == Len(a) <= Len(b) /\ SubSeq(b, 1, Len(a)) = a
LastTerm(xs) == IF Len(xs) = 0 THEN 0 ELSE xs[Len(xs)].term
Entry(t, k, a, b) == [term |-> t, kind |-> k, a |-> a, b |-> b]
Range(s) == {s[i] : i \in 1..Len(s)}
EntryAt(lg, i) == IF i = 0 THEN Nil ELSE lg[i]

\* ------------------------------------------------- the replicated state machine
InitSM == [seq |-> <<>>, sess |-> [c \in Client |-> 0], at |-> [c \in Client |-> 0],
           holder |-> Nil, epoch |-> 0, hist |-> {}]

ApplyEntry(sm, e, i) ==
  IF e.kind = "put" THEN
     IF ~SessionDedupe \/ e.b > sm.sess[e.a]
        THEN [sm EXCEPT !.seq = Append(@, <<e.a, e.b>>), !.sess[e.a] = e.b, !.at[e.a] = i]
        ELSE sm
  ELSE IF e.kind = "acq" THEN
     IF sm.holder = Nil
        THEN [sm EXCEPT !.holder = e.a, !.epoch = @ + 1, !.hist = @ \cup {<<sm.epoch + 1, e.a>>}]
        ELSE sm
  ELSE IF e.kind = "exp" THEN
     IF sm.holder # Nil /\ sm.epoch = e.a THEN [sm EXCEPT !.holder = Nil] ELSE sm
  ELSE sm

RECURSIVE ApplyLog(_, _)
ApplyLog(lg, n) == IF n = 0 THEN InitSM ELSE ApplyEntry(ApplyLog(lg, n - 1), lg[n], n)

SMOf(i)     == ApplyLog(log[i], commitIndex[i])
CommittedSM == ApplyLog(committed, Len(committed))

\* --------------------------------------------------------------------- init
Init ==
  /\ currentTerm = [s \in Server |-> 1]
  /\ votedFor = [s \in Server |-> Nil]
  /\ log = [s \in Server |-> <<>>]
  /\ state = [s \in Server |-> Follower]
  /\ commitIndex = [s \in Server |-> 0]
  /\ votesGranted = [s \in Server |-> {}]
  /\ nextIndex = [s \in Server |-> [t \in Server |-> 1]]
  /\ matchIndex = [s \in Server |-> [t \in Server |-> 0]]
  /\ msgs = {}
  /\ rd = [s \in Server |-> [c \in Client |-> Nil]]
  /\ hbSeq = [s \in Server |-> 0]
  /\ now = 0
  /\ lc = [s \in Server |-> 0]
  /\ nvu = [s \in Server |-> 0]
  /\ ackT = [s \in Server |-> [t \in Server |-> -1]]
  /\ cphase = [c \in Client |-> 0]
  /\ cunk = [c \in Client |-> FALSE]
  /\ ackIdx = [c \in Client |-> 0]
  /\ ackedW = {}
  /\ floorW = [c \in Client |-> {}]
  /\ floorR = [c \in Client |-> {}]
  /\ readRes = [c \in Client |-> <<>>]
  /\ committed = <<>>
  /\ elected = {}
  /\ nApp = 0
  /\ nRst = 0
  /\ res = <<>>
  /\ resMax = 0

\* ------------------------------------------------------------ raft: election
Timeout(i) ==
  /\ state[i] \in {Follower, Candidate} /\ i \in Candidates
  /\ currentTerm[i] < MaxTerm
  /\ state' = [state EXCEPT ![i] = Candidate]
  /\ currentTerm' = [currentTerm EXCEPT ![i] = @ + 1]
  /\ votedFor' = [votedFor EXCEPT ![i] = i]
  /\ votesGranted' = [votesGranted EXCEPT ![i] = {i}]
  /\ UNCHANGED <<log, commitIndex, gLdr, msgs, gRd, gClk, gCli, gGh, gRes>>

Restart(i) ==
  /\ nRst < MaxRestart
  /\ nRst' = nRst + 1
  /\ state' = [state EXCEPT ![i] = Follower]
  /\ votesGranted' = [votesGranted EXCEPT ![i] = {}]
  /\ nextIndex' = [nextIndex EXCEPT ![i] = [t \in Server |-> 1]]
  /\ matchIndex' = [matchIndex EXCEPT ![i] = [t \in Server |-> 0]]
  /\ commitIndex' = [commitIndex EXCEPT ![i] = 0]
  /\ rd' = [rd EXCEPT ![i] = [c \in Client |-> Nil]]
  /\ hbSeq' = [hbSeq EXCEPT ![i] = 0]
  /\ ackT' = [ackT EXCEPT ![i] = [t \in Server |-> -1]]
  /\ nvu' = [nvu EXCEPT ![i] = lc[i] + LeaseDur]   \* volatile lease-wait is re-armed
  /\ UNCHANGED <<gTerm, log, msgs, now, lc, gCli, committed, elected, nApp, gRes>>

RequestVote(i, j) ==
  /\ state[i] = Candidate /\ j \in Server \ votesGranted[i]
  /\ msgs' = msgs \cup {[mtype |-> "RV", mterm |-> currentTerm[i],
                         mlastTerm |-> LastTerm(log[i]), mlastIdx |-> Len(log[i]),
                         msrc |-> i, mdst |-> j]}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

BecomeLeader(i) ==
  /\ state[i] = Candidate /\ votesGranted[i] \in Quorum
  /\ state' = [state EXCEPT ![i] = Leader]
  /\ nextIndex' = [nextIndex EXCEPT ![i] = [t \in Server |-> Len(log[i]) + 1]]
  /\ matchIndex' = [matchIndex EXCEPT ![i] = [t \in Server |-> 0]]
  /\ ackT' = [ackT EXCEPT ![i] = [t \in Server |-> -1]]
  /\ elected' = elected \cup {<<currentTerm[i], i>>}
  /\ UNCHANGED <<gTerm, log, commitIndex, votesGranted, msgs, gRd, now, lc, nvu, gCli,
                 committed, nApp, nRst, gRes>>

\* leader steps down in the SAME term (CheckQuorum): no term change, no vote change.
StepDown(i) ==
  /\ state[i] = Leader
  /\ state' = [state EXCEPT ![i] = Follower]
  /\ UNCHANGED <<gTerm, log, commitIndex, votesGranted, gLdr, msgs, gRd, gClk, gCli, gGh, gRes>>

\* A message with a higher term moves the receiver to that term as follower.
\* Under lease reads a follower that heard a leader within the lease ignores
\* RequestVote entirely (no term bump, no vote).
Ignore(i, m) == ReadMode = "Lease" /\ m.mtype = "RV" /\ lc[i] < nvu[i]

UpdateTerm(m) ==
  LET i == m.mdst IN
  /\ m.mtype \in {"RV", "RVR", "AE", "AER"} /\ m.mterm > currentTerm[i] /\ ~Ignore(i, m)
  /\ currentTerm' = [currentTerm EXCEPT ![i] = m.mterm]
  /\ state' = [state EXCEPT ![i] = Follower]
  /\ votedFor' = [votedFor EXCEPT ![i] = Nil]
  /\ UNCHANGED <<log, commitIndex, votesGranted, gLdr, msgs, gRd, gClk, gCli, gGh, gRes>>

HandleRV(m) ==
  LET i == m.mdst  j == m.msrc
      logOk == \/ m.mlastTerm > LastTerm(log[i])
               \/ /\ m.mlastTerm = LastTerm(log[i]) /\ m.mlastIdx >= Len(log[i])
      grant == /\ m.mterm = currentTerm[i] /\ logOk /\ votedFor[i] \in {Nil, j}
  IN /\ m.mtype = "RV" /\ m.mterm <= currentTerm[i]
     /\ votedFor' = IF grant THEN [votedFor EXCEPT ![i] = j] ELSE votedFor
     /\ msgs' = msgs \cup {[mtype |-> "RVR", mterm |-> currentTerm[i], mgrant |-> grant,
                            msrc |-> i, mdst |-> j]}
     /\ UNCHANGED <<currentTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

HandleRVR(m) ==
  LET i == m.mdst IN
  /\ m.mtype = "RVR" /\ m.mterm = currentTerm[i] /\ state[i] = Candidate
  /\ votesGranted' = IF m.mgrant THEN [votesGranted EXCEPT ![i] = @ \cup {m.msrc}] ELSE votesGranted
  /\ UNCHANGED <<gTerm, state, log, commitIndex, gLdr, msgs, gRd, gClk, gCli, gGh, gRes>>

\* ------------------------------------------------------ raft: log replication
AppendEntries(i, j) ==
  /\ state[i] = Leader /\ i # j
  /\ LET prevIdx == nextIndex[i][j] - 1
         prevTerm == IF prevIdx > 0 THEN log[i][prevIdx].term ELSE 0
         lastE == Min(Len(log[i]), nextIndex[i][j])
     IN msgs' = msgs \cup {[mtype |-> "AE", mterm |-> currentTerm[i], mprevIdx |-> prevIdx,
                            mprevTerm |-> prevTerm,
                            mentries |-> SubSeq(log[i], nextIndex[i][j], lastE),
                            mcommit |-> Min(commitIndex[i], lastE), mctx |-> 0,
                            msendLc |-> lc[i], msrc |-> i, mdst |-> j]}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

HandleAE(m) ==
  LET i == m.mdst  j == m.msrc  idx == m.mprevIdx
      logOk == IF idx = 0 THEN TRUE ELSE (idx <= Len(log[i]) /\ m.mprevTerm = log[i][idx].term)
      reply(ok, mi, me) == [mtype |-> "AER", mterm |-> currentTerm[i], msuccess |-> ok,
                            mmatch |-> mi, mprevIdx |-> idx, mprevTerm |-> m.mprevTerm,
                            mentry |-> me, mctx |-> m.mctx, msendLc |-> m.msendLc,
                            msrc |-> i, mdst |-> j]
      nvuU == IF ReadMode = "Lease" /\ m.mterm = currentTerm[i]
                 THEN [nvu EXCEPT ![i] = lc[i] + LeaseDur] ELSE nvu
      nIdx == idx + 1
  IN /\ m.mtype = "AE" /\ m.mterm <= currentTerm[i]
     /\ \/ /\ m.mterm < currentTerm[i]
           /\ msgs' = msgs \cup {reply(FALSE, 0, Nil)}
           /\ UNCHANGED <<state, log, commitIndex, nvu>>
        \/ /\ m.mterm = currentTerm[i] /\ state[i] = Follower /\ ~logOk
           /\ msgs' = msgs \cup {reply(FALSE, 0, Nil)}
           /\ nvu' = nvuU
           /\ UNCHANGED <<state, log, commitIndex>>
        \/ /\ m.mterm = currentTerm[i] /\ state[i] = Candidate
           /\ state' = [state EXCEPT ![i] = Follower]
           /\ nvu' = nvuU
           /\ UNCHANGED <<msgs, log, commitIndex>>
        \/ /\ m.mterm = currentTerm[i] /\ state[i] = Follower /\ logOk /\ Len(m.mentries) = 0
           /\ commitIndex' = [commitIndex EXCEPT ![i] = Max(@, Min(m.mcommit, idx))]
           /\ msgs' = msgs \cup {reply(TRUE, idx, EntryAt(log[i], idx))}
           /\ nvu' = nvuU
           /\ UNCHANGED <<state, log>>
        \/ /\ m.mterm = currentTerm[i] /\ state[i] = Follower /\ logOk /\ Len(m.mentries) > 0
           /\ Len(log[i]) >= nIdx /\ log[i][nIdx] = m.mentries[1]
           /\ commitIndex' = [commitIndex EXCEPT ![i] = Max(@, Min(m.mcommit, nIdx))]
           /\ msgs' = msgs \cup {reply(TRUE, nIdx, m.mentries[1])}
           /\ nvu' = nvuU
           /\ UNCHANGED <<state, log>>
        \/ \* conflicting suffix: truncate (never below commitIndex by Log Matching + Leader Completeness)
           /\ m.mterm = currentTerm[i] /\ state[i] = Follower /\ logOk /\ Len(m.mentries) > 0
           /\ Len(log[i]) >= nIdx /\ log[i][nIdx] # m.mentries[1]
           /\ log' = [log EXCEPT ![i] = SubSeq(@, 1, Len(@) - 1)]
           /\ nvu' = nvuU
           /\ UNCHANGED <<state, commitIndex, msgs>>
        \/ /\ m.mterm = currentTerm[i] /\ state[i] = Follower /\ logOk /\ Len(m.mentries) > 0
           /\ Len(log[i]) = idx
           /\ log' = [log EXCEPT ![i] = Append(@, m.mentries[1])]
           /\ nvu' = nvuU
           /\ UNCHANGED <<state, commitIndex, msgs>>
     /\ UNCHANGED <<gTerm, votesGranted, gLdr, gRd, now, lc, ackT, gCli, gGh, gRes>>

\* Leader consumes an acknowledgement.  Bound to (term, index, prevLogTerm, entry id).
HandleAER(m) ==
  LET i == m.mdst  j == m.msrc
      bound == /\ m.mmatch <= Len(log[i]) /\ m.mprevIdx <= m.mmatch
               /\ (IF m.mmatch = 0 THEN TRUE ELSE log[i][m.mmatch] = m.mentry)
               /\ IF m.mprevIdx = 0 THEN m.mprevTerm = 0
                  ELSE m.mprevIdx <= Len(log[i]) /\ log[i][m.mprevIdx].term = m.mprevTerm
  IN /\ m.mtype = "AER" /\ m.mterm = currentTerm[i] /\ state[i] = Leader
     /\ ackT' = [ackT EXCEPT ![i][j] = Max(@, m.msendLc)]
     /\ IF m.msuccess
        THEN IF bound
             THEN /\ nextIndex' = [nextIndex EXCEPT ![i][j] = m.mmatch + 1]
                  /\ matchIndex' = [matchIndex EXCEPT ![i][j] = Max(@, m.mmatch)]
             ELSE UNCHANGED gLdr
        ELSE /\ nextIndex' = [nextIndex EXCEPT ![i][j] = Max(@ - 1, 1)]
             /\ UNCHANGED matchIndex
     /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, msgs, gRd, now, lc, nvu,
                    gCli, gGh, gRes>>

\* Commit by counting replicas, current-term entries only.
AdvanceCommitIndex(i) ==
  /\ state[i] = Leader
  /\ LET agree(n) == {i} \cup {k \in Server \ {i} : matchIndex[i][k] >= n}
         ok == {n \in 1..Len(log[i]) : agree(n) \in Quorum /\ log[i][n].term = currentTerm[i]}
         newCI == IF ok # {} THEN Max(commitIndex[i], CHOOSE n \in ok : \A m \in ok : n >= m)
                  ELSE commitIndex[i]
     IN /\ commitIndex' = [commitIndex EXCEPT ![i] = newCI]
        /\ committed' = IF Len(committed) < newCI
                           THEN committed \o SubSeq(log[i], Len(committed) + 1, newCI)
                           ELSE committed
  /\ UNCHANGED <<gTerm, state, log, votesGranted, gLdr, msgs, gRd, gClk, gCli, elected, nApp, nRst, gRes>>

\* ------------------------------------------------------------ leader proposals
Propose(i, e) ==
  /\ state[i] = Leader /\ Len(log[i]) < MaxLog /\ nApp < MaxAppend
  /\ log' = [log EXCEPT ![i] = Append(@, e)]
  /\ nApp' = nApp + 1
  /\ UNCHANGED <<gTerm, state, commitIndex, votesGranted, gLdr, msgs, gRd, gClk, gCli,
                 committed, elected, nRst, gRes>>

AppendNoop(i) == Propose(i, Entry(currentTerm[i], "noop", 0, 0))
LeaseAcquire(i, h) == Propose(i, Entry(currentTerm[i], "acq", h, 0))
LeaseExpire(i, e) == Propose(i, Entry(currentTerm[i], "exp", e, 0))
LeaderPropose(i, m) ==
  /\ m \in msgs /\ m.mtype = "CReq" /\ m.mdst = i /\ state[i] = Leader
  /\ SMOf(i).sess[m.mc] < m.mr
  /\ Propose(i, Entry(currentTerm[i], "put", m.mc, m.mr))

\* ------------------------------------------------------------- clients (writes)
ClientSend(c, s) ==
  /\ cphase[c] = 0
  /\ msgs' = msgs \cup {[mtype |-> "CReq", mc |-> c, mr |-> 1, mdst |-> s]}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

ClientTimeout(c) ==
  /\ cphase[c] \in {0, 2} /\ ~cunk[c]
  /\ cunk' = [cunk EXCEPT ![c] = TRUE]
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, msgs, gRd, gClk,
                 cphase, ackIdx, ackedW, floorW, floorR, readRes, gGh, gRes>>

\* Leader answers with the dedicated result of proposal (c, r) once its effect is committed.
ClientRespond(i, c) ==
  /\ state[i] = Leader /\ SMOf(i).sess[c] >= 1
  /\ msgs' = msgs \cup {[mtype |-> "CResp", mc |-> c, mr |-> 1, midx |-> SMOf(i).at[c]]}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

ClientRecvAck(c) ==
  /\ cphase[c] = 0
  /\ \E m \in msgs : /\ m.mtype = "CResp" /\ m.mc = c
                     /\ cphase' = [cphase EXCEPT ![c] = 1]
                     /\ ackIdx' = [ackIdx EXCEPT ![c] = m.midx]
                     /\ ackedW' = ackedW \cup {c}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, msgs, gRd, gClk,
                 cunk, floorW, floorR, readRes, gGh, gRes>>

\* ------------------------------------------------------------- clients (reads)
ClientInvokeRead(c) ==
  /\ Reads /\ cphase[c] = 1
  /\ cphase' = [cphase EXCEPT ![c] = 2]
  /\ cunk' = [cunk EXCEPT ![c] = FALSE]
  /\ floorW' = [floorW EXCEPT ![c] = ackedW]
  /\ floorR' = [floorR EXCEPT ![c] = {readRes[k] : k \in {k2 \in Client : cphase[k2] = 3}}]
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, msgs, gRd, gClk,
                 ackIdx, ackedW, readRes, gGh, gRes>>

ClientReadSend(c, s) ==
  /\ cphase[c] = 2
  /\ msgs' = msgs \cup {[mtype |-> "CRead", mc |-> c, mdst |-> s]}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

ClientRecvRead(c) ==
  /\ cphase[c] = 2
  /\ \E m \in msgs : /\ m.mtype = "CReadR" /\ m.mc = c
                     /\ cphase' = [cphase EXCEPT ![c] = 3]
                     /\ readRes' = [readRes EXCEPT ![c] = m.mval]
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, msgs, gRd, gClk,
                 cunk, ackIdx, ackedW, floorW, floorR, gGh, gRes>>

\* ------------------------------------------------------------------ read path
CurTermCommitted(i) == \E n \in 1..commitIndex[i] : log[i][n].term = currentTerm[i]

ReadReply(i, c) == [mtype |-> "CReadR", mc |-> c, mval |-> SMOf(i).seq]

\* ReadIndex: record commitIndex, then confirm leadership by a heartbeat round
\* that is SENT AFTER the read arrived (fresh ctx).
ReadStart(i, c) ==
  /\ ReadMode = "ReadIndex"
  /\ state[i] = Leader /\ CurTermCommitted(i) /\ hbSeq[i] < MaxHB
  /\ [mtype |-> "CRead", mc |-> c, mdst |-> i] \in msgs
  /\ rd' = [rd EXCEPT ![i][c] = [idx |-> commitIndex[i], term |-> currentTerm[i],
                                 ctx |-> hbSeq[i] + 1, acks |-> {i}]]
  /\ hbSeq' = [hbSeq EXCEPT ![i] = @ + 1]
  /\ msgs' = msgs \cup {[mtype |-> "AE", mterm |-> currentTerm[i],
                         mprevIdx |-> nextIndex[i][j] - 1,
                         mprevTerm |-> IF nextIndex[i][j] > 1 THEN log[i][nextIndex[i][j] - 1].term ELSE 0,
                         mentries |-> <<>>, mcommit |-> 0, mctx |-> hbSeq[i] + 1,
                         msendLc |-> lc[i], msrc |-> i, mdst |-> j] : j \in Server \ {i}}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gClk, gCli, gGh, gRes>>

ReadAck(i, c) ==
  /\ rd[i][c] # Nil /\ state[i] = Leader /\ currentTerm[i] = rd[i][c].term
  /\ \E m \in msgs : /\ m.mtype = "AER" /\ m.mdst = i /\ m.mterm = currentTerm[i]
                     /\ m.mctx = rd[i][c].ctx
                     /\ rd' = [rd EXCEPT ![i][c].acks = @ \cup {m.msrc}]
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, msgs, hbSeq, gClk, gCli, gGh, gRes>>

ReadDone(i, c) ==
  /\ rd[i][c] # Nil /\ state[i] = Leader /\ currentTerm[i] = rd[i][c].term
  /\ rd[i][c].acks \in Quorum /\ commitIndex[i] >= rd[i][c].idx
  /\ msgs' = msgs \cup {ReadReply(i, c)}
  /\ rd' = [rd EXCEPT ![i][c] = Nil]
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, hbSeq, gClk, gCli, gGh, gRes>>

\* Lease read: valid iff a quorum (self included) acknowledged an AE SENT within
\* LeaseDur - Margin of the leader's local clock.  Margin MUST be >= 4*Skew.
LeaseValid(i) ==
  {i} \cup {j \in Server \ {i} : ackT[i][j] >= 0 /\ ackT[i][j] + LeaseDur - Margin > lc[i]} \in Quorum

ReadLease(i, c) ==
  /\ ReadMode = "Lease"
  /\ state[i] = Leader /\ CurTermCommitted(i) /\ LeaseValid(i)
  /\ [mtype |-> "CRead", mc |-> c, mdst |-> i] \in msgs
  /\ msgs' = msgs \cup {ReadReply(i, c)}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

ReadUnsafe(i, c) ==
  /\ ReadMode = "Unsafe"
  /\ state[i] = Leader
  /\ [mtype |-> "CRead", mc |-> c, mdst |-> i] \in msgs
  /\ msgs' = msgs \cup {ReadReply(i, c)}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

\* ---------------------------------------------------------------------- clocks
\* Offsets (lc - now) stay within [-Skew, Skew]; local clocks are monotone.
Tick ==
  /\ ReadMode = "Lease" /\ now < MaxNow
  /\ now' = now + 1
  /\ \E f \in [Server -> 0..(MaxNow + Skew)] :
        /\ \A s \in Server : f[s] >= lc[s] /\ f[s] + Skew >= now + 1 /\ f[s] <= now + 1 + Skew
        /\ lc' = f
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, msgs, gRd, nvu, ackT,
                 gCli, gGh, gRes>>

\* -------------------------------------------------- writer lease: fenced resource
WriterWrite(h, e) ==
  /\ <<e, h>> \in CommittedSM.hist /\ Len(res) < 3
  /\ e >= resMax
  /\ res' = Append(res, <<e, h>>)
  /\ resMax' = e
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, msgs, gRd, gClk, gCli, gGh>>

\* ------------------------------------------------------------------- transport
Drop(m) ==
  /\ AllowDrop /\ m \in msgs
  /\ msgs' = msgs \ {m}
  /\ UNCHANGED <<gTerm, state, log, commitIndex, votesGranted, gLdr, gRd, gClk, gCli, gGh, gRes>>

Receive(m) ==
  \/ UpdateTerm(m) \/ HandleRV(m) \/ HandleRVR(m) \/ HandleAE(m) \/ HandleAER(m)

Next ==
  \/ \E i \in Server : Timeout(i) \/ Restart(i) \/ BecomeLeader(i) \/ StepDown(i)
                       \/ AppendNoop(i) \/ AdvanceCommitIndex(i)
  \/ \E i, j \in Server : RequestVote(i, j) \/ AppendEntries(i, j)
  \/ \E i \in Server, h \in Holders : LeaseAcquire(i, h)
  \/ \E i \in Server, e \in 1..MaxEpoch : LeaseExpire(i, e)
  \/ \E m \in msgs : Receive(m) \/ Drop(m) \/ \E i \in Server : LeaderPropose(i, m)
  \/ \E c \in Client, s \in Server : ClientSend(c, s) \/ ClientReadSend(c, s)
  \/ \E c \in Client : ClientTimeout(c) \/ ClientRecvAck(c) \/ ClientInvokeRead(c) \/ ClientRecvRead(c)
  \/ \E i \in Server, c \in Client : ClientRespond(i, c) \/ ReadStart(i, c) \/ ReadAck(i, c)
                                     \/ ReadDone(i, c) \/ ReadLease(i, c) \/ ReadUnsafe(i, c)
  \/ Tick
  \/ \E h \in Holders, e \in 1..MaxEpoch : WriterWrite(h, e)

Spec == Init /\ [][Next]_vars

BoundC == Cardinality(msgs) <= MaxMsg
Sym == Permutations(Server) \cup Permutations(Client)
SymC == Permutations(Client)   \* use when Holders is a strict subset of Server

\* =============================================================== INVARIANTS
\* Election Safety (+ authenticated leader identity: only an elected leader of
\* term T ever originates AE for T).
ElectionSafety == \A a, b \in elected : a[1] = b[1] => a[2] = b[2]
AuthenticatedLeader ==
  \A m \in msgs : m.mtype = "AE" => <<m.mterm, m.msrc>> \in elected

LogMatching ==
  \A i, j \in Server : \A n \in 1..Min(Len(log[i]), Len(log[j])) :
     log[i][n].term = log[j][n].term => SubSeq(log[i], 1, n) = SubSeq(log[j], 1, n)

LeaderCompleteness ==
  \A s \in Server : state[s] = Leader =>
     \A n \in 1..Len(committed) :
        committed[n].term < currentTerm[s] => (n <= Len(log[s]) /\ log[s][n] = committed[n])

StateMachineSafety ==
  \A s \in Server : \A n \in 1..commitIndex[s] : n <= Len(committed) /\ log[s][n] = committed[n]

MatchIndexSound ==
  \A s \in Server : state[s] = Leader =>
     \A f \in Server \ {s} : matchIndex[s][f] > 0 =>
        \/ currentTerm[f] > currentTerm[s]
        \/ (matchIndex[s][f] <= Len(log[f]) /\ matchIndex[s][f] <= Len(log[s])
            /\ log[f][matchIndex[s][f]] = log[s][matchIndex[s][f]])

NoDupEffect(sm) == \A a, b \in 1..Len(sm.seq) : sm.seq[a] = sm.seq[b] => a = b
ExactlyOnce == NoDupEffect(CommittedSM) /\ \A s \in Server : NoDupEffect(SMOf(s))

\* A client acknowledgement names an effect that is, and stays, in the committed log.
ClientAckStable ==
  \A c \in Client : cphase[c] >= 1 =>
     /\ ackIdx[c] >= 1 /\ ackIdx[c] <= Len(committed)
     /\ committed[ackIdx[c]].kind = "put" /\ committed[ackIdx[c]].a = c
     /\ <<c, 1>> \in Range(CommittedSM.seq)

ReadLinearizable ==
  \A c \in Client : cphase[c] = 3 =>
     /\ \A w \in floorW[c] : <<w, 1>> \in Range(readRes[c])        \* sees every write acked before invoke
     /\ \A q \in floorR[c] : IsPrefix(q, readRes[c])                \* reads do not go backwards
     /\ IsPrefix(readRes[c], CommittedSM.seq)                       \* no dirty read

FencingSafe ==
  /\ \A a, b \in 1..Len(res) : a < b => res[a][1] <= res[b][1]
  /\ \A a, b \in 1..Len(res) : res[a][1] = res[b][1] => res[a][2] = res[b][2]
  /\ \A a \in 1..Len(res) : res[a] \in CommittedSM.hist
  /\ \A x, y \in CommittedSM.hist : x[1] = y[1] => x[2] = y[2]
  /\ CommittedSM.epoch = Cardinality(CommittedSM.hist)

Inv == /\ ElectionSafety /\ AuthenticatedLeader /\ LogMatching /\ LeaderCompleteness
       /\ StateMachineSafety /\ MatchIndexSound /\ ExactlyOnce /\ ClientAckStable
       /\ ReadLinearizable /\ FencingSafe

\* ========================================================== ACTION PROPERTIES
LeaderAppendOnly == [][\A s \in Server : state[s] = Leader => IsPrefix(log[s], log'[s])]_vars
TermMonotone == [][\A s \in Server : currentTerm'[s] >= currentTerm[s]]_vars
VoteOncePerTerm ==
  [][\A s \in Server : (currentTerm'[s] = currentTerm[s] /\ votedFor[s] # Nil) => votedFor'[s] = votedFor[s]]_vars
NoOverwriteCommitted ==
  [][\A s \in Server : \A n \in 1..Min(Len(log[s]), Len(committed)) :
        log[s][n] = committed[n] => (n <= Len(log'[s]) /\ log'[s][n] = committed[n])]_vars
CommitCurrentTermByCount ==
  [][committed' # committed =>
       \E s \in Server : /\ state'[s] = Leader /\ Len(committed') <= Len(log'[s])
                         /\ log'[s][Len(committed')].term = currentTerm'[s]
                         /\ ({s} \cup {k \in Server \ {s} : matchIndex'[s][k] >= Len(committed')}) \in Quorum]_vars
\* Leadership is lost only through a higher term, a same-term step-down that
\* touches no persisted state, or a crash.  Transport actions change nothing else.
DeposalOnlyByTerm ==
  [][\A s \in Server : (state[s] = Leader /\ state'[s] # Leader) =>
        \/ currentTerm'[s] > currentTerm[s]
        \/ (currentTerm'[s] = currentTerm[s] /\ votedFor'[s] = votedFor[s] /\ log'[s] = log[s])]_vars
DropIsInert ==
  [][(msgs' \subseteq msgs /\ msgs' # msgs) => <<currentTerm, votedFor, log, state, commitIndex, votesGranted,
                               nextIndex, matchIndex, rd, hbSeq, now, lc, nvu, ackT,
                               cphase, ackedW, committed, elected, res>> =
                             <<currentTerm', votedFor', log', state', commitIndex', votesGranted',
                               nextIndex', matchIndex', rd', hbSeq', now', lc', nvu', ackT',
                               cphase', ackedW', committed', elected', res'>>]_vars

\* ===================================================== REACHABILITY (sanity)
\* Each is expected to be VIOLATED by TLC: the violation trace shows the
\* scenario is reachable, so the safety invariants are not vacuous.
NeverAcked        == \A c \in Client : cphase[c] < 1
NeverReadDone     == \A c \in Client : cphase[c] < 3
NeverTwoTerms     == \A a, b \in elected : a[1] = b[1]
NeverCommit2      == Len(committed) < 2
NeverTruncate     == ~(\E s \in Server : Len(log[s]) = 0 /\ \E t \in Server : Len(log[t]) > 0 /\ nRst > 0)
NeverFencedWrite  == Len(res) = 0
NeverLeaseTwice   == CommittedSM.epoch < 2
NeverStaleLeaderRead == ~(\E c \in Client : cphase[c] = 3 /\ \E w \in floorW[c] : TRUE)

=============================================================================
