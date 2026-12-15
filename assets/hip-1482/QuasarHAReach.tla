------------------------------ MODULE QuasarHAReach ------------------------------
(***************************************************************************)
(* Directed reachability: a scripted prefix of QuasarHA actions, run from   *)
(* Init, that ends in the state a stale-read control needs; after the      *)
(* script the full Next is free.  Every step is an action of QuasarHA, so   *)
(* the end of the script is reachable by construction and the controls     *)
(* run from a TRUE reachable state.                                        *)
(*                                                                         *)
(* Story: s1 leads term 2 and commits a no-op on {s1,s2,s3}; the followers *)
(* accept s1's heartbeat at local time 0.  s2 times out, s3 (its lease     *)
(* wait over, clocks within Skew) votes for it, s2 leads term 3, commits   *)
(* c1's write and acknowledges it.  s1 never hears of term 3.  c1 reads    *)
(* from s1.                                                                *)
(***************************************************************************)
EXTENDS QuasarHA

VARIABLE pc
svars == <<vars, pc>>

a  == CHOOSE x \in Server : TRUE
b  == CHOOSE x \in Server \ {a} : TRUE
d  == CHOOSE x \in Server \ {a, b} : TRUE
c1 == CHOOSE x \in Client : TRUE

Msg(t, from, to) == {m \in msgs : m.mtype = t /\ m.msrc = from /\ m.mdst = to}

\* One scripted step: action A (given the message it consumes, if any) then pc' = k+1.
Rcv(k, t, from, to, Act(_)) == pc = k /\ \E m \in Msg(t, from, to) : Act(m) /\ pc' = k + 1
Do(k, A) == pc = k /\ A /\ pc' = k + 1
\* Clock steps only exist under lease reads.
Clk(k, A) == pc = k /\ (IF ReadMode = "Lease" THEN A ELSE UNCHANGED vars) /\ pc' = k + 1

ClientMsg(t, c, s) == {m \in msgs : m.mtype = t /\ m.mc = c /\ m.mdst = s}

Script ==
  \/ Do(0, Timeout(a))
  \/ Do(1, RequestVote(a, b))
  \/ Rcv(2, "RV", a, b, UpdateTerm)
  \/ Rcv(3, "RV", a, b, HandleRV)
  \/ Rcv(4, "RVR", b, a, HandleRVR)
  \/ Do(5, BecomeLeader(a))
  \/ Do(6, AppendNoop(a))
  \/ Do(7, AppendEntries(a, d))
  \/ Rcv(8, "AE", a, d, UpdateTerm)
  \/ Rcv(9, "AE", a, d, HandleAE)
  \/ Rcv(10, "AE", a, d, HandleAE)
  \/ Rcv(11, "AER", d, a, HandleAER)
  \/ Do(12, AppendEntries(a, b))
  \/ Rcv(13, "AE", a, b, HandleAE)
  \/ Rcv(14, "AE", a, b, HandleAE)
  \/ Rcv(15, "AER", b, a, HandleAER)
  \/ Do(16, AdvanceCommitIndex(a))
  \/ Clk(17, Tick)
  \/ Clk(18, Tick)
  \/ Clk(19, Tick)
  \/ Clk(20, Tick)
  \/ Clk(21, Tick)
  \/ pc = 22 /\ (ReadMode # "Lease" \/ (now = 5 /\ lc[a] = 4 /\ lc[d] = 6)) /\ UNCHANGED vars /\ pc' = 23
  \/ Do(23, Timeout(b))
  \/ Do(24, RequestVote(b, d))
  \/ Rcv(25, "RV", b, d, UpdateTerm)
  \/ Rcv(26, "RV", b, d, HandleRV)
  \/ Rcv(27, "RVR", d, b, HandleRVR)
  \/ Do(28, BecomeLeader(b))
  \/ Do(29, ClientSend(c1, b))
  \/ pc = 30 /\ (\E m \in ClientMsg("CReq", c1, b) : LeaderPropose(b, m)) /\ pc' = 31
  \/ Do(31, AppendEntries(b, d))
  \/ Rcv(32, "AE", b, d, HandleAE)
  \/ Rcv(33, "AE", b, d, HandleAE)
  \/ Rcv(34, "AER", d, b, HandleAER)
  \/ Do(35, AdvanceCommitIndex(b))
  \/ Do(36, ClientRespond(b, c1))
  \/ Do(37, ClientRecvAck(c1))
  \/ Do(38, ClientInvokeRead(c1))
  \/ Do(39, ClientReadSend(c1, a))

N == 40

\* After the script the model is free.
ScriptNext == Script \/ (pc = N /\ Next /\ pc' = N)

ScriptInit == Init /\ pc = 0
ScriptSpec == ScriptInit /\ [][ScriptNext]_svars

\* Witness: TLC violates this iff the scripted end state is reachable from Init.
ScriptNotDone == pc < N
\* The control: after the script, c1's read from s1 must not be stale.
=============================================================================
