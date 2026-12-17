---
hip: 1481
title: Factory Coordination Plane — One Queue, Supersession, Cancel and Human Gates
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-14
requires: HIP-0036, HIP-0119, HIP-1452, HIP-1472, HIP-1478
---

# HIP-1481: Factory Coordination Plane — One Queue, Supersession, Cancel and Human Gates

## Abstract

Every build, test, benchmark, eval and experiment the Hanzo, Lux and Zoo orgs
run is a job on one queue: the Factory's (`factory.hanzo.ai`, served by
[hanzoai/git](https://github.com/hanzoai/git), the `gitd` forge of HIP-0036).
This HIP specifies how that queue is shared: which job runs next, when a newer
commit supersedes queued work, how a run is cancelled over `/v1`, and how
results come back as `hanzo.verification-receipt/1` receipts. Decisions that
need a person — a production rollout, a model publication, a merge without a
green run — are filed as HIP-1452 approvals and decided in the hanzo.team
Inbox. Nothing here adds a namespace or a second approval store.

## Motivation

The Factory serves each owner from that owner's own runners, ephemeral microVMs
(HIP-1146 §R6): no runner runs on a host and no runner pool serves two owners. A
cloud CI run fans out to about fifteen jobs, so one owner's runner slots are
taken by a single push, and runs for commits that a newer commit has already
replaced kept their places ahead of it. The API had no cancel route, so
clearing them meant the signed-in web UI. Benchmarks and evals (the NVFP4 qualification, Zen 7 evals)
ran beside the queue, so their capacity and their results were invisible to it.
And the decisions that need the owner were asked for in chat, where nothing
binds the answer to what was reviewed, nobody else can see it is pending, and
nothing records it.

The pieces to fix this already exist: Actions in the forge, the HIP-1452
approval record in `/v1/auto` with its `/v1/inbox` projection, the
`/v1/ci` read plane, and one receipt schema across engine, cli and app. This
HIP wires them into one plane instead of adding another.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted
as in RFC 2119.

### 1. One queue

1.1. Builds, tests, benchmarks, evals and experiments MUST be Factory workflow
jobs declared in `.hanzo/workflows/` of the repository that owns the work. A
benchmark or eval that runs on a host outside the Factory's runner microVMs is not
on the plane and its results MUST NOT be presented as Factory receipts.

1.2. Placement is by `runs-on` labels. A label names a capability
(`<org>-<os>-<arch>`, or a hardware class), never a host name, so capacity can
move without editing workflows. A hardware class that needs a GPU in the runner,
such as `gpu-nvfp4`, has no registered runner while device passthrough is
unspecified (HIP-1146 §R7), so a job naming it fails unstarted. A job naming no
registered label fails unstarted (existing forge behaviour) and MUST stay that
way: a job that can never run must not hold a queue position.

1.3. **Priority.** When a runner asks for work (`POST /v1/runner/task`), the
forge MUST offer the waiting job it is able to run with the highest class, and
the oldest within a class:

| Class | Event |
|---|---|
| 0 | a `v*` tag push (a release) |
| 1 | a push to the repository's default branch |
| 2 | any other push, a pull request |
| 3 | `workflow_dispatch` and `schedule` (benchmarks, evals, experiments) |

The class is derived from the run's event and ref; it is not caller-settable,
so a workflow cannot promote itself.

1.4. **Supersession.** When a push to a branch creates a run, every older run
of the same repository, ref, workflow source and trigger event MUST have the
jobs of its latest attempt that no runner has picked up cancelled. A job a
runner already holds MUST be left to finish; supersession reclaims queue
capacity and never interrupts work in flight. Tag pushes, pull requests,
dispatches and schedules are exempt, and so is a workflow that declares its own
workflow-level `concurrency:` — that declaration is its policy.

1.5. **Cancel.** `POST /v1/repos/{owner}/{repo}/actions/runs/{run}/cancel`
MUST cancel every unfinished job of the run's latest attempt: a queued job is
marked cancelled, a held job is stopped through its task. It requires repository
write on Actions, answers `202` with the run, `404` for an unknown run and `409`
for a finished one. The web view's Cancel MUST use the same server path.
Cancelling is reversible (rerun), so it is not an approval kind.

1.6. **Capacity.** Each runner registers the slots it serves. The read plane
(`/v1/ci`, HIP-1472) MUST expose the queue — waiting jobs with their class,
labels and age — beside `/v1/ci/runners`, so a person or agent can see why a
job waits without reading the forge's database.

### 2. Receipts

2.1. A benchmark, eval or experiment job MUST emit its result as a
`hanzo.verification-receipt/1` document uploaded as a run artifact named
`receipt.json`. Receipts are uploaded with the v3 artifact protocol: the v4
client refuses hosts other than GitHub's, so v4 uploads do not reach this forge
(see hanzoai/git `LLM.md`).

2.2. `/v1/ci` MUST index receipts by run, commit and subject so the dashboard
can list them, and HIP-1478 replication can cite them by digest. The receipt is
evidence, not authority (HIP-1472 §2.2): it MAY be attached to an approval and
MUST NOT approve anything on its own.

### 3. One approval primitive

3.1. A decision that needs a person MUST be filed as a HIP-1452 approval:
`POST /v1/inbox/approvals` (or the internal plane's
`/inbox/approvals/create`). The record lives in `/v1/auto`; `/v1/inbox` is its
projection. No service may keep its own approval table, hold flag or chat
convention for these decisions.

3.2. The payload carries the evidence the decider reviews and is bound by
`params_digest`: `commit`, `run_url`, `links` (`{label, url}`, https only) and
`receipts` (receipt URLs or digests). Changing the payload makes a new revision
and invalidates the pending one (HIP-1452 §5).

3.3. The Factory kinds, with the role `/v1/inbox` derives from the kind prefix:

| Kind | Decided by | Executed by |
|---|---|---|
| `platform.deploy.rollout` | SuperAdmin | the CD promotion of a pinned universe change |
| `platform.model.publish` | SuperAdmin | the job that publishes weights to Hugging Face |
| `platform.model.cutover` | SuperAdmin | the change of a default model route |
| `factory.merge.unverified` | org admin of the repository's org | the merge of a pull request without a green Factory run |

SuperAdmin is the IAM-validated `owner == "admin"` principal of the reserved
org, and nothing else (no brand-org `isAdmin`). A SuperAdmin MAY decide an
`org_admin` kind. Today `/v1/auto` refuses a decider who is SuperAdmin but not
an admin of the card's org; that predicate MUST be widened to this rule before
the `factory.*` kinds are enabled.

3.4. The executing job MUST call `POST /v1/inbox/approvals/{id}/consume`
immediately before its side effect and MUST NOT act unless consume returns the
single-use receipt. A denied, expired or superseded approval fails the job.

3.5. Every decision and consumption is audited by `/v1/auto` (HIP-1452); the
decision receipt's hash MUST be written into the run's log so the run and the
decision cite each other.

### 4. The hanzo.team surface

4.1. The Inbox's "Needs you" view MUST list pending approvals from
`GET /v1/inbox/approvals?status=pending`, each with its title, kind, requester,
required authority, expiry and evidence links, and one-press Approve and Deny.
A decision MUST send the `params_digest` and `policy_version` the person saw and
an `Idempotency-Key` derived from the revision and verdict, so a retried press
returns the first receipt. A `403` or `409` MUST be shown on the card in words.

4.2. A Factory view SHOULD show runs, the queue (§1.6), runners and receipts
(§2.2) from `/v1/ci`, with Cancel on a running run (§1.5).

### 5. Status

| Requirement | State |
|---|---|
| §1.4 supersession, §1.5 cancel | implemented in hanzoai/git (`feat/run-cancel-supersede`) |
| §4.1 Inbox decisions | implemented in hanzoai/team, PR hanzoai/team#87 |
| §1.3 priority | proposed; changes task selection in `routers/api/actions/runner.go` |
| §1.6 queue in `/v1/ci` | proposed; `forge.Queued` exists, `/v1/ci` does not expose it |
| §2.2 receipt index | proposed |
| §3.3 Factory kinds, SuperAdmin decider | proposed; needs the `/v1/auto` allowlist and decider predicate |
| §4.2 Factory view | proposed |

## Security Considerations

- Priority and supersession are derived from the event and ref the forge
  recorded, never from workflow input, so a workflow cannot jump the queue or
  cancel another repository's work. Supersession is scoped to one repository,
  ref, workflow source and trigger event.
- Cancel requires repository write; a read token is refused (`403`).
- Approvals are decided only by attested human principals with the derived
  role; agents and apps may file but never decide (HIP-1452). The decision is
  bound to the reviewed payload by digest, so an edited payload cannot ride an
  earlier approval.
- Evidence links are rendered only when they are https URLs.
- Receipts are evidence; they never satisfy an approval by themselves.

## References

HIP-0036, HIP-0119, HIP-0128, HIP-1122, HIP-1452, HIP-1472, HIP-1478.

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
