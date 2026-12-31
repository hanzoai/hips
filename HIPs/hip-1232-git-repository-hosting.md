---
hip: 1232
title: Git — Repository Hosting
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-08-20
updated: 2026-12-30
requires: HIP-0026, HIP-0106, HIP-0139, HIP-1146
capability: git
---

# HIP-1232: Git — Repository Hosting

## Abstract

`git` is Git hosting for an org on **Hanzo Factory** (`git.hanzo.ai` / `api.hanzo.ai/v1/git`): create repos, clone, push, browse, and measure usage. In the shipped production architecture ([HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)), **stateless control-plane routing is strictly separated from ephemeral microVM repository execution**:

- **`cloud` (3/3 active-active stateless Deployment)** serves `/v1/git/*` control/browse/smart-HTTP coordination, `/v2/*` OCI registry endpoints, and **`/v1/ssh/authorize`**, with **zero embedded `:2222` SSH server** and **zero HA `ds/git` DaemonSet**.
- **Ephemeral `hanzo-vm` `git-worker`** (`runtimeClassName: kvm` / `vm`, scrubbed env, idle exit to `0 MiB`) executes all single-repository `git` pack, repack, and gc operations directly against **`hanzo-s3`** under Quasar ref-write fencing (`DomainGit = 0x48410009`), ensuring zero cross-repo disk visibility.
- **Ephemeral `hanzo-vm` `ssh-worker`** terminates post-quantum SSH (`mlkem768x25519-sha256`), validates short-lived **Hanzo IAM SSH certificates** against `/v1/ssh/authorize`, and delegates repository pack I/O strictly to a single-repo **`git-worker`**.

## Motivation

Running an embedded `:2222` SSH server inside `cloud` or maintaining a persistent host-mounted `ds/git` DaemonSet placed untrusted pack parsing, SSH key exchange, and multi-tenant bare repository disks inside shared control-plane pods and nodes. Moving `cloud` to a 3/3 active-active stateless control plane, storing authoritative pack objects in `hanzo-s3`, and executing every git and SSH session inside an ephemeral single-repo `hanzo-vm` microVM (`git-worker` / `ssh-worker`) eliminates shared-host blast radius and stateful DaemonSet failover hazards.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be
interpreted as in RFC 2119.

### The stores & zero `ds/git`

Authoritative repository objects, packs, and refs are persisted in **`hanzo-s3`** coordinated by Quasar ref-write fencing leases (`DomainGit = 0x48410009`, [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)). Per-org repository metadata lives in `git.db` through the org-store seam. Persistent host-mounted `ds/git` DaemonSets and shared bare-repo node disks are retired.

### The addresses & worker isolation

Every HTTP route is under `/v1/git` (plus `/v2/*` OCI and `/v1/ssh/authorize` on the stateless 3/3 `cloud` Deployment): repos CRUD, `usage`, smart-HTTP at `/v1/git/:org/:repo/...` and `/v1/git/:org/:project/:repo/...`, and browse routes at `/v1/git/explore` and `/v1/git/:org/:repo{,/tree,/blob,/commits}`.

- **Zero embedded `:2222` in `cloud`:** `cloud` MUST NOT bind an embedded SSH daemon or execute host-local `git` pack subprocesses on control-plane pods.
- **`git-worker` (`hanzo-vm` profile):** Every smart-HTTP or SSH `upload-pack` / `receive-pack` / `repack` / `gc` runs inside an ephemeral single-repo `hanzo-vm` microVM (`runtimeClassName: kvm` / `vm`, scrubbed env, zero host credentials, idle exit) reading/writing exclusively that repository's `hanzo-s3` prefix under Quasar ref-write fencing.
- **`ssh-worker` (`hanzo-vm` profile):** SSH transport terminates in an ephemeral `hanzo-vm` `ssh-worker` enforcing post-quantum key exchange (**`mlkem768x25519-sha256`**) and verifying short-lived Hanzo IAM SSH certificates via `POST /v1/ssh/authorize`, then piping pack streams directly to a single-repo `git-worker`.

Repos, usage, pulls and control operations are typed. Smart-HTTP pack routes carry git's native pkt-line framing and side-band streams rather than JSON.

### Tenancy

The org is the IAM-validated claim (HIP-0026), with an optional project sub-scope; every query is scoped by it, so one org can never read, clone, push to or delete another's repos. On pack routes the path org MUST equal the authenticated org. A push is never anonymous; public repositories permit read-only fetch. Over SSH, `ssh-worker` verifies the presented IAM SSH certificate against `/v1/ssh/authorize` and spawns `git-worker` strictly bound to the authorized `(org, repo)` scope.

### Free, in those words

The capability is free: the plugin declares `Price: cloud.Free`, and no handler gates or meters spend. Usage is measured per-repo and in total at `/v1/git/usage`, emitting structured `git.usage` telemetry lines.

### Events, observability, stage

A landed `receive-pack` emits `push.landed` on the internal event bus and triggers Hanzo Factory CI workflows (`.hanzo/workflows/*.yml`, executed in ephemeral `ci-worker` microVMs per [HIP-0036](./hip-0036-ci-cd-build-system-standard.md) and [HIP-1146](./hip-1146-sandbox-compute-primitive.md)). Its stage is `ga`.

### Upstreams

- `go-git/go-git` v5 (Apache-2.0) — repository metadata/read helpers.
- `golang.org/x/crypto/ssh` (BSD-3-Clause) with `mlkem768x25519-sha256` PQ KEX — isolated inside ephemeral `ssh-worker` microVMs.
- system `git` binary (GPL-2.0) — invoked strictly inside ephemeral single-repo `git-worker` `hanzo-vm` microVMs for pack/repack/gc streaming against `hanzo-s3`.

## Rationale

Retiring embedded `:2222` in `cloud` and HA `ds/git` DaemonSets keeps the `cloud` control plane 100% stateless (3/3 active-active zero-downtime rolls with `maxUnavailable: 0` and `AlwaysAllow` PDBs) while isolating every git parser and SSH session in a single-repo, scrubbed-environment `hanzo-vm` microVM that exits cleanly to `0 MiB` idle.

## Security Considerations

- **Single-Repo MicroVM Blast Radius:** A malformed packfile or SSH protocol exploit executes solely inside an ephemeral `git-worker` or `ssh-worker` microVM scoped to one repository with zero access to control-plane tokens, sibling repositories, or host filesystems.
- **Post-Quantum SSH & Short-Lived IAM Certs:** Enforcing `mlkem768x25519-sha256` plus `/v1/ssh/authorize` verification of short-lived IAM SSH certificates eliminates static long-lived SSH keys and protects git transport against harvest-now-decrypt-later attacks.
- **Path-vs-Identity Guard:** Pack routes MUST enforce equality between the authenticated org/repo authorization and the requested repository path.

## References

- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity and Access Management
- [HIP-0036](./hip-0036-ci-cd-build-system-standard.md) — CI/CD Build System Standard
- [HIP-0106](./hip-0106-hanzo-plugin-contract.md) — The Hanzo Plugin Contract
- [HIP-0139](./hip-0139-capability.md) — Capability
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute (`hanzo-vm` profiles)
- [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) — Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard
- [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) — Hanzo Cloud Production Architecture

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
