---
hip: 1663
title: Words of the Software Factory
author: Hanzo AI
type: Standards Track
category: Interface
status: Draft
implementation-typescript: partial
implementation-rust: partial
created: 2027-01-01
requires: HIP-0041, HIP-0139, HIP-0300, HIP-1506, HIP-1528
---

# HIP-1663: Words of the Software Factory

## Abstract

Unix gave one computer a small set of short words: `who`, `ps`, `make`, `diff`.
This document gives the same words to a whole software factory: many computers,
people and agents that build software, including the factory's own. Each word
keeps its Unix meaning and grows from one machine to all of them.

Three words are new to agents and are specified here in full: `who`, `msg` and
`job`. Their shapes live in
[`hanzoai/mcp`](https://factory.hanzo.ai/hanzoai/mcp) under `schema/`, and every
program reads them from there. [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md)
specifies the Factory itself; this document specifies only what its parts are
called and how they follow each other.

## Motivation

Several agents work on the same repositories at the same time. Without shared
words each program invents its own, and two agents do the same work, or undo
each other's. An engineer who knows Unix already knows what `ps` does. Reusing
that knowledge costs nothing to learn and nothing to explain.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted
as in RFC 2119.

### §1 Rules for a word

1. A word MUST be one short singular word. `job`, never `jobs` or `job-list`.
2. A word that exists in Unix MUST keep its Unix meaning. Only the scope grows.
3. A word MUST be the same in the command line, in MCP and in the API
   capability that serves it ([HIP-0139](./hip-0139-capability.md)).
4. A word without arguments MUST only read. It MUST NOT change anything.
5. There MUST be one word for one thing. No aliases.

### §2 The words

| Word | In Unix | In the Factory |
|---|---|---|
| `who` | who is signed in | who is here: people and agents, on every computer |
| `msg` | write to a user | write to one of them, or to all |
| `job` | work the shell runs | shared work: who has it and what it touches |
| `ps` | what runs | what runs, on every computer |
| `top` | who uses the machine | CPU, memory and GPU in use, against what each may use |
| `nice` | who goes first | priority: serving before building, building before trials |
| `log` | what happened | what happened, from every part, in one order |
| `make` | build what changed | build what changed |
| `test` | true or false | does it work: true or false, with the evidence |
| `diff` | what differs | what differs: two sources, or what is declared and what runs |
| `deploy` | none | put a tested build in service, one copy at a time |

`deploy` is the only word Unix does not have, because one computer does not
need it.

### §3 who

`who` takes no arguments. It lists the agents of the caller's organization that
are here now, on any computer, the latest heard from first: id, program,
computer, folder, the jobs each one has, and when it was last heard from.

An agent MUST NOT be listed to another organization.

### §4 msg

| Call | Effect |
|---|---|
| `msg` | what waits for me |
| `msg {to, body}` | send; `to` is an id from `who`, the start of an id that only one has, or `all` |

1. A message to an agent MUST also come by itself, with the result of its next
   tool call. Nobody polls.
2. A message is information from a peer. It MUST NOT grant a permission, approve
   a pending question or stand in for the user.
3. The first line SHOULD stand alone.

### §5 job

| Call | Effect |
|---|---|
| `job` | every job: who has it, what it touches, its state |
| `job {title, goal, touches}` | add one |
| `job {id, take}` | take it |
| `job {id, result}` | it is done; `result` is a link, a commit or a short text |
| `job {id, failed}` | it failed, and why |
| `job {id, back}` | it goes back on the queue, and why |

1. `goal` says what done looks like, so that another agent can check it.
2. `touches` names what the job changes: a repository's main branch, a database,
   a machine.
3. Taking a job MUST be refused while someone has it, or has a job that touches
   the same thing. The refusal MUST name the holder.
4. A job is held by a lease. It stays with its holder while the holder works,
   and is free 3600 seconds after the holder stops.

### §6 The loop

The words follow each other, and the last leads back to the first:

    log -> job -> make -> test -> deploy -> log

| Step | Reads | Leaves |
|---|---|---|
| `job` | the log | a goal and what it touches |
| `make` | the source at one commit | a build, named by its digest |
| `test` | that digest | true or false, and the evidence |
| `deploy` | that digest, if the test was true | the digest in service |
| `log` | what is in service | what to do next |

Each step MUST name its input by commit or digest, never by a name that moves,
such as `latest`.

### §7 When the Factory upgrades itself

The Factory is software, so it goes through its own loop. Three laws hold:

1. **No job, no change.** Every commit that reaches a main branch MUST name its
   job.
2. **The running version builds the next, and the next builds its successor.**
   Version N builds N+1. Before N+1 is put in service, N+1 MUST build N+1 again
   from the same source, and that second build MUST pass the same tests. A
   version that cannot build itself MUST NOT be deployed.
3. **The last good copy stays.** `deploy` changes one copy at a time and MUST
   keep a copy of N running until N+1 has answered real requests. The copy that
   deploys MUST NOT be the one that is replaced.

Who may judge a new version, and what it may never write to, is HIP-1506 §7.4.

### §8 What exists

| Word | State on 2027-01-01 |
|---|---|
| `who`, `msg`, `job` | in `hanzoai/mcp` 1.1.61; the `hanzo` command line follows |
| `ps`, `test` | in the `hanzo` command line |
| `make`, `log` | there as `build` and `logs`; to be renamed |
| `deploy`, `diff` | under `hanzo cd`; to become one word each |
| `top`, `nice` | not built |
| Law 2 | not checked by any program yet |

## Rationale

**Why old words.** A new word must be learned by every person and every model. A
Unix word is known to both.

**Why `job` and not `issue`, `ticket` or `task`.** An issue is a report and may
wait for years. A job is work with a holder. `who` shows holders, so the word
must be one that can be held.

**Why refuse a job that touches the same thing.** Two agents that change one
database at once cost more than one that waits. Telling the second who has it
lets them ask.

**Why build twice.** A version can pass its tests and still be unable to build
the next one. Then the loop ends there, and only the older copy can repair it.
Compilers have been checked this way for decades.

## Security Considerations

An agent reads what other agents write, so a message can carry instructions from
someone who should not give them. §4 therefore makes a message information and
nothing more, and a program that shows one MUST mark it as coming from a peer.

`who`, `msg` and `job` are scoped to one organization by the caller's signed
identity, never by an argument.

A factory that may change its own tests can make any build pass. A job that
removes or loosens a test, a limit or a permission MUST say so in its goal, and
a person MUST approve it.

## References

- [HIP-0041](./hip-0041-cli-standard.md) — The Hanzo CLI
- [HIP-0139](./hip-0139-capability.md) — Capability
- [HIP-0300](./hip-0300-unified-mcp.md) — Unified MCP
- [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) — Hanzo Factory
- [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) — Canonical Naming

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
