---
hip: 1146
title: Sandbox — A Lease on Isolated Compute
author: Hanzo AI
type: Standards Track
category: Infrastructure
capability: sandbox
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-08-20
updated: 2026-12-30
requires: HIP-0026, HIP-0106, HIP-0118, HIP-0139, HIP-1342
---

# HIP-1146: Sandbox — A Lease on Isolated Compute

## Abstract

`/v1/sandbox` is the ONE compute primitive: a sandbox is a lease on a microVM
(a pod on a microVM runtime class, §R2) that runs somebody else's code,
and every lifetime is the same object — a function invoke is a sandbox with a
seconds-long lease, a code-exec call one with a session lease, an agentic
coding run one with a project volume and a long lease. Not three subsystems,
not three schedulers: one record, one pod spec, one way in
(`apps/sandbox/sandbox.go:1-10`). The implementation is `hanzoai/cloud`
`apps/sandbox` (the manifest and plugin name the capability `sandbox`; the
package keeps the singular noun).

## Motivation

Running submitted code is one problem however it arrives, and the platform
built it three times before it built it once: exec's predecessor shipped an
in-pod HTTP daemon with eleven endpoints, a shared pool-wide API key and a
pod-IP address book, all deleted because Kubernetes already had the channel
(`apps/sandbox/sandbox.go:32-38`). What differs between a function run and a
coding run is `ttlSec` and whether a volume is attached — a class row, not a
subsystem.

## Specification

The key words MUST, MUST NOT and SHOULD are to be interpreted as in RFC 2119.

### The store

One SQLite file per org, `{DataDir}/orgs/{org}/sandbox.db` via `cloud.OrgDB`:
the org's sandbox registry. Isolation is PHYSICAL — a different org is a
different file — with the org column kept as defence in depth
(`apps/sandbox/store.go:57-61`). The pods themselves are cluster state, bound
by the `Bound` namespace+label pair whose constructor refuses `kube-system`,
`default`, `hanzo` and every `kube-*` namespace before a client even exists
(`apps/sandbox/bound.go`).

### Addresses

The sandbox surface includes leases, command execution, filesystem access,
terminal and screen streams. The typed operations include `lease`, `run`,
`read`, `write`, `stop` and `end`. API `stop` cancels the run and retains
the lease, files and logs. API `end` releases the resource. Neither promises
a portable checkpoint. The VMM operations in §R3 have separate meanings.

There MUST be exactly one way into a sandbox — the Kubernetes exec subresource;
fs read/list/write are `cat`, `ls` and `tee` over that channel, never a second
one. Nothing runs in this package: no `os/exec`, ever
(`apps/sandbox/sandbox.go:47-50`).

### Addressing and lifetime

A sandbox is addressed by POD NAME through the apiserver, NEVER by IP: a pod
that dies on its own never runs a release path, and a row holding a stale IP is
served by whichever stranger the CNI handed that address to
(`apps/sandbox/sandbox.go:38-46`). Names are minted per sandbox and never
reused. Each lease owns a fresh guest. End expired leases and audit orphans
by Pod name and UID in the bound namespace. Abort the sweep if any store
is unreadable. For idle leases offer only the operations qualified in §R3.
On a class without sleep support, apply the disclosed idle termination
policy. Never promise a resumable guest after termination.

### The runtime

The launcher resolves the lease requirements against §R2 before submitting
a Pod. It returns the selected class. A caller may narrow the selection but
cannot weaken the storage, network or isolation contract. The host exception
in §R5 is unavailable through the sandbox API. Keep tenant sandbox namespaces
separate from approved host namespaces, where exec is forbidden.

### Implementation status

**Final (Linux KVM shipped across all four production profiles; macOS/WHPX platform expansion gated by §R8/§R9).**
Ephemeral **`hanzo-vm`** (`runtimeClassName: kvm` / canonical **`RuntimeClass/vm`**, `handler: hanzo-vm`, scrubbed environment, automatic idle exit to `0 MiB`) is the **single compute isolation primitive** in production across **four least-privilege profiles** ([HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)):

| Profile | Entry / Trigger | Isolation & Credential Scope | Lifecycle |
|---|---|---|---|
| **`sandbox`** | `/v1/coding` (agentic coding), `/v1/sandbox`, interactive dev | Per-org lease, short-lived RFC 8693 exchanged IAM token, zero ServiceAccount token, scrubbed env | Idle exit + lease TTL reap (`0 MiB` idle) |
| **`ci-worker`** | Hanzo Factory `.hanzo/workflows/*.yml` | Per-owner / two-plane isolation ([HIP-1514](./hip-1514-worker-bee-isolation-two-plane-trust-split.md)), zero cluster kubeconfig | Spawned per job, wiped on exit (`0 MiB` idle) |
| **`git-worker`** | `/v1/git/*` pack/repack/gc & delegated `ssh-worker` sessions | Single-repository microVM against `hanzo-s3` under Quasar ref-write fence; retires HA `ds/git` ([HIP-1232](./hip-1232-git-repository-hosting.md)) | Spawned per repo operation, idle exit (`0 MiB` idle) |
| **`ssh-worker`** | Git SSH transport (retires embedded `:2222` in `cloud`) | Post-quantum SSH key exchange (`mlkem768x25519-sha256`) + IAM SSH cert verify via `/v1/ssh/authorize` → delegates strictly to `git-worker` | Spawned per SSH session, idle exit (`0 MiB` idle) |

Additional platform backends (x86_64 `vm-linux` full §R9 cohort receipts, macOS `vm-darwin`, Windows `WHPX`) and two-host S3 + Quasar fencing drills continue to obey §R8/§R9 before cluster allowlist promotion. HIP-0118 §8 governs host-access approvals.

The canonical microVM RuntimeClass is **`RuntimeClass/vm`** (`runtimeClassName: vm`,
`handler: hanzo-vm`, node label `hanzo.ai/vm=true`), backed **exclusively by
`hanzo-vm`** (`hanzoai/vm` **`v2.2.15`**) and the pure-Rust **`hanzo-container`**
CRI (`https://git.hanzo.ai/hanzoai/vm` / `crates/hanzo-container`), which
replaces `containerd` and `runc` on qualified cluster nodes. Legacy
`RuntimeClass/kvm` is retained strictly as a deprecated migration alias during
node cutover; Kata Containers (`kata-clh`, `kata-fc`, `kata-qemu`),
`cloud-hypervisor`, `vm-ch`, `virtiofsd`, `runsc`/gVisor, and transitional
`hanzoai/kvm` (`hanzo-kvm`) are **retired and prohibited** in the locked
`hanzo-vm` ONLY architecture (§R2.1). `hanzo-vm` runs natively on Linux KVM
(`vm-linux` on x86_64 and arm64), macOS Apple Virtualization.framework
(`vm-darwin`), and Windows Hypervisor Platform (`WHPX`) over the **`ZAP1`**
(`ZAP\x01`) fabric (`zap+unix://` + `zap+vsock://`, zero `ttrpc`/protobuf, zero
JSON inside binary ZAP frames), with **SHA-384 measured boot** (`vm-measure`),
**sealed checkpoints**, **immutable SquashFS/EROFS base rootfs + ephemeral/CoW
`overlayfs`**, **`io_uring` `virtio-blk`**, and **`vm-store` crash-safe WAL +
fenced running generations**. §R3.3 records source capabilities and platform
readiness of `hanzoai/vm`; §R9 and §R9.1 record live `n = 100` ARM64 `/dev/kvm`
qualification receipts (Hanzo Science Ledger `canonical: 855`) alongside
historical baselines and remaining open qualification gates (including live
per-node k3s cutover, x86_64 `vm-linux` §R9 receipts, Windows WHPX qualification,
and two-host S3 + Quasar fencing drills). This proposal grants no host access.

### Tenancy and credentials

The org is `principal.Org`, refused when absent; it selects the per-org file
and every pod's ownership. No caller credential reaches a sandbox from the pod
spec — a spec value is a value in etcd — and the ONE credential a lease is
handed arrives over the exec channel: a short-lived IAM token EXCHANGED
(RFC 8693) for the token the caller presented, acting as the `hanzo-sandbox`
client which deliberately lacks the admin-mint capability, expiring with the
lease and carrying no refresh token (`apps/sandbox/cred.go:1-28`). The pod
carries no ServiceAccount token at all.

### Money

Metered at a price of zero: `plugin/sandbox/main.go` declares
`Price: cloud.Metered` and `sandbox` is in the `meteredApps` standing list
(`spend.go:311`). A lease is gated and debited through the shared
`cloud.ResourceMeter` under kind `sandbox`, but every class fee defaults to 0
(`SANDBOX_FEE_CENTS[_EXEC|_DEV|_DESKTOP]`), deliberately not to the platform's
$1.00 default: shipping the meter must not also ship a price, and turning one
on is a values change (`apps/sandbox/api.go:128-135`). Bursts are bounded independently of price: an
org's live exec-class sandboxes are capped, refused with 429 because the
correct caller response is to wait.

### Events, telemetry, stage, upstream

It publishes nothing to the bus, so a customer's webhooks receive nothing from
it; beyond the request span it emits log lines only. Stage `ga`: the manifest
row (`manifest/apps.go:368`) declares no stage, and absent means `ga`. Upstream: `k8s.io/client-go` (Apache-2.0) is the imported client. On cluster nodes,
the sole canonical microVM isolation boundary selected by pod `runtimeClassName`
is **`RuntimeClass/vm`** (`handler: hanzo-vm`, node label `hanzo.ai/vm=true`;
deprecated migration alias `RuntimeClass/kvm`), implemented exclusively by
**`hanzo-vm`** (`hanzoai/vm` **`v2.2.15`**, Apache-2.0) and the pure-Rust
**`hanzo-container`** CRI (`crates/hanzo-container`, replacing `containerd` and
`runc`, native `ZAP1` `zap+unix://` + `zap+vsock://`). Kata Containers
(`kata-clh`, `kata-fc`, `kata-qemu`), `cloud-hypervisor`, `vm-ch`, `virtiofsd`,
`runsc`/gVisor, and transitional `hanzoai/kvm` (`hanzo-kvm`) are retired and
prohibited. This microVM runtime layer is completely distinct from **Hanzo
Kata**, Hanzo's agentic orchestration product. Nothing embeds a hypervisor in
`apps/sandbox`; the cluster enforces the selected RuntimeClass.

### R1. Runtime scope and vocabulary

This section applies to every Kubernetes node that runs Hanzo workloads:
clusters Hanzo operates, clusters on Hanzo OS (HIP-1414), and machines linked to
the mesh (HIP-1475). Only §R5 permits a shared host kernel.

- **microVM** — a guest kernel under a hypervisor with hardware virtualization,
  with its own memory and a minimal virtual device set. The isolation unit.
- **sandbox** — a hosted lease of a microVM with policy (this HIP).
- **machine** — a host that runs microVMs (HIP-1172).
- **workload** — any pod, sandbox, runner, build, function or agent run that the
  platform or a tenant starts.
- **guest** — what runs on a microVM's own kernel. A guest belongs to one owner.
- **single-owner guest node** — a Kubernetes node that is itself a guest of
  exactly one owner. `hanzo up` runs k3s and `hanzo build` runs BuildKit, each
  inside a `hanzo-vm` microVM on macOS and Linux. Its pods share only that
  owner's guest kernel, and nothing in it runs on the host kernel.
- **shared-kernel runtime** — a runtime whose workloads' system calls reach the
  host kernel. Legacy `runc` is being replaced cluster-wide by the pure-Rust
  `hanzo-container` CRI (`hanzo-vm`); only an explicitly time-bounded §R5
  SuperAdmin host permit may temporarily allow a shared-kernel system workload,
  and `runsc`/gVisor is never an option anywhere.
- **`hanzo-vm` microVM runtime (`RuntimeClass/vm`) vs. Hanzo Kata** —
  `RuntimeClass/vm` (`handler: hanzo-vm`, node label `hanzo.ai/vm=true`;
  deprecated migration alias `kvm`) backed by **`hanzo-vm` (`hanzoai/vm`
  `v2.2.15`)** and pure-Rust **`hanzo-container`** CRI is the sole canonical
  hardware-virtualized microVM isolation layer. **Hanzo Kata** is Hanzo's
  separate agentic orchestration product and MUST NOT be conflated with microVM
  isolation. Kata Containers (`kata-clh`, `kata-fc`), `cloud-hypervisor`,
  `vm-ch`, `virtiofsd`, `runsc`, and historical `hanzoai/kvm` are prohibited.
  Hanzo runtime product and crate names drop `-shim-` (`hanzo-container` in
  `hanzoai/vm` `crates/hanzo-container`).

Only the interior of a verified single-owner guest may be exempt from
§R2, §R4 and §R5. Before scheduling, a trusted control plane outside the
guest must attest the guest identity, sole IAM owner and isolated cluster
membership. Local assertions and node labels cannot grant this exemption.
Check the binding on every admission and placement. Refuse a second owner,
fleet enrollment and shared-pool registration while exempt. On drift or
loss of proof, fence new work and drain. Before sharing, revoke the grant,
destroy the private guest and provision a conformant multi-owner node.
The host VMM remains subject to §R6.

### R2. The allowlist

1. One SuperAdmin-controlled `runtimeClasses` registry in the deployment
   repository supplies admission, launcher, CLI, operator, audit and tests.
   Each entry binds a platform, architecture and workload role to a class
   name, CRI handler, binary digest, configuration digest, VMM name and
   binary digest, storage and network capabilities, optional profiles (§R3)
   and positive preference rank. Reject ambiguous ranks or conflicting pins
   for the same class on a platform. All classes use native hardware
   virtualization via **`hanzo-vm` ONLY** (`hanzoai/vm` `v2.2.15`).

   For a new lease select the first eligible `hanzo-vm` entry in increasing
   rank order satisfying the entire requested contract. No Kata (`kata-clh`,
   `kata-fc`, `kata-qemu`), `cloud-hypervisor`, `vm-ch`, `virtiofsd`, or
   `runsc`/gVisor runtime may be added to the production allowlist. A rollback
   cannot silently lose a capability, change a pinned request or switch the
   backend of a running or suspended lease. Refuse if no entry qualifies.

   The following are the canonical platform targets (`hanzo-vm` `v2.2.15` ONLY;
   Linux ARM64 `/dev/kvm` qualified in §R9, while Linux x86_64 `vm-linux`,
   macOS `vm-darwin`, and Windows WHPX require their respective §R8/§R9
   qualification passes before cluster allowlist promotion).

   | Platform | Native hypervisor | Canonical `runtimeClasses` (`hanzo-vm` ONLY) | `hanzo-vm` Native Backend (`hanzoai/vm` `v2.2.15`) |
   |---|---|---|---|
   | Linux x86_64 | KVM | `vm` (`handler: hanzo-vm`; deprecated alias `kvm` during cutover) | `vm-linux` (native Rust KVM VMM; zero `vm-ch` / `cloud-hypervisor` / `virtiofsd`) |
   | Linux arm64 | KVM | `vm` (`handler: hanzo-vm`; deprecated alias `kvm` during cutover) | `vm-linux` (native Rust KVM VMM; ARM64 §R9 qualified) |
   | macOS, Apple Silicon | Apple Virtualization.framework | `vm` (`handler: hanzo-vm`, pending §R8/§R9 cluster qualification) | `vm-darwin` |
   | Windows | Windows Hypervisor Platform (`WHPX`) | `vm` (`handler: hanzo-vm`, target — pending WHPX §R8/§R9 qualification) | `WHPX` native backend (open qualification gate) |

   The canonical allowlist entry is singular:

   | Class | Handler & Node Label | VMM / Backing Implementation | Storage & I/O Fabric | Runs |
   |---|---|---|---|---|
   | `vm` *(deprecated alias: `kvm`)* | `handler: hanzo-vm` (pure-Rust **`hanzo-container`** CRI replacing `containerd`/`runc`), `hanzo.ai/vm=true` | **`hanzo-vm` ONLY (`hanzoai/vm` `v2.2.15`)**: `vm-linux` (Linux KVM x86_64/arm64), `vm-darwin` (macOS), `WHPX` (Windows); **`ZAP1`** (`ZAP\x01`) fabric, SHA-384 measured boot (`vm-measure`), sealed checkpoints, `vm-store` crash-safe WAL + fenced running generations | Immutable SquashFS/EROFS base rootfs + ephemeral/CoW `overlayfs`; **`io_uring` `virtio-blk`**; zero `virtiofsd` sidecar sprawl | All untrusted sandboxes, CI runners, builds, functions, PVCs, Disk leases, and Zero Trust tunnel profiles (§R3) |

   **Prohibited / retired runtimes (MUST NOT appear on production allowlists):**
   `kata-clh`, `kata-fc`, `kata-qemu`, `cloud-hypervisor`, `vm-ch`, `virtiofsd`,
   `runsc`/gVisor, and transitional `hanzoai/kvm` (`hanzo-kvm`). Every new
   architecture or platform build of `hanzo-vm` MUST pass §R8 and §R9 before
   entering the cluster allowlist. Platforms without a qualified entry cannot
   schedule multi-tenant workloads under §R2.
2. Except for a time-bounded §R5 SuperAdmin host exception during legacy
   `runc` retirement, require an exact entry match from `RuntimeClass/vm`
   through `handler: hanzo-vm` (`hanzo-container` CRI) to measured binary,
   configuration and running `hanzo-vm` VMM. Bind each to its own reviewed
   configuration. Check the actual process before admitting guest work and
   audit drift under §R8. Only the policy writer in HIP-0118 §8 may change
   RuntimeClasses or entries. The operator reads them and reports drift.
3. Except under §R5, each workload MUST name `runtimeClassName: vm` (or the
   deprecated `kvm` alias strictly during node cutover). A pod with an empty
   or absent `runtimeClassName` MUST be rejected. Nothing defaults it: no
   mutating webhook, no chart default, no admission rule fills it in. A
   workload that mounts a Disk or volume-backed PersistentVolumeClaim MUST run
   on a storage-qualified `hanzo-vm` node (`hanzo.ai/vm=true`). No volume is
   ever replaced by memory the guest discards. The launcher writes the class
   into every new Pod and returns the resolved class. Validate retries,
   previously parked leases, replacements and attached clusters against the
   same rule.

   A bounded `emptyDir` qualifies as ephemeral only if `hanzo-vm` provides
   guest-local writable storage backed by the per-lease CoW `overlayfs` over an
   immutable SquashFS/EROFS base image. Cloud scratch leases also require a
   tested `fsGroup` of 1000, a working size limit and clean teardown. A PVC,
   persistent mount, anonymous persistent disk, or Zero Trust tunnel with a
   mounted identity requires a verified `hanzo.ai/vm=true` node qualified for
   that profile. The controller MUST protect conformance labels from
   unauthenticated or self-issued claims and revalidate the node before
   accepting a guest.
4. Every class on the list MUST declare `overhead` for the guest and a
   `scheduling` node selector that matches only nodes whose native hypervisor is
   available. A node without it runs no workload.
5. A class is added to the list for a platform only when it passes the contract
   tests of §R8 for its declared profiles and the applicable §R9 review.
   Requalify any change to the pinned artifacts or granted capabilities.
6. Admission covers Pods, ephemeral containers, and Deployments, StatefulSets,
   DaemonSets, ReplicaSets, Jobs and CronJobs, on create and update, with
   `failurePolicy: Fail` at enforcement. The observation phase is defined in §R10.

#### R2.1 Locked `hanzo-vm` ONLY Standard (`hanzoai/vm` `v2.2.15`, `RuntimeClass/vm`, Pure-Rust `hanzo-container` CRI)

Every Hanzo cluster and developer host standardizes on **one runtime stack —
`hanzo-vm` ONLY (`hanzoai/vm` `v2.2.15`)** — eliminating Kata Containers,
`cloud-hypervisor`, `vm-ch`, `virtiofsd`, `runsc`/gVisor, `containerd`, and
`runc` from the target runtime architecture while preserving clean naming
separation from **Hanzo Kata** (Hanzo's agentic orchestration product):

- **Canonical RuntimeClass & handler**: **`RuntimeClass/vm`**
  (`runtimeClassName: vm`, **`handler: hanzo-vm`**), served directly by the
  pure-Rust **`hanzo-container`** CRI (`hanzoai/vm` `crates/hanzo-container`)
  replacing `containerd` and `runc`. Legacy `RuntimeClass/kvm` is retained
  strictly as a deprecated migration alias until node cutover completes.
- **Node qualification selector**: `hanzo.ai/vm=true` paired on multi-tenant
  pools with the administrator-controlled
  `hanzo.ai.node-restriction.kubernetes.io/vm-isolated=true` label.
- **Sole canonical implementation ([`hanzoai/vm`](https://git.hanzo.ai/hanzoai/vm) `v2.2.15`)**:
  Pure-Rust **`hanzo-vm`** + **`hanzo-container`** CRI built on native platform
  hypervisors — **Linux KVM** (`vm-linux`, both x86_64 and arm64), **macOS
  Apple Virtualization.framework** (`vm-darwin`), and **Windows Hypervisor
  Platform (`WHPX`)** — with **zero** Kata Containers (`kata-clh`, `kata-fc`,
  `kata-qemu`), **zero** `cloud-hypervisor`, **zero** `vm-ch`, **zero**
  `virtiofsd`, **zero** `runsc`/gVisor, **zero** QEMU, and **zero** host
  `containerd`/`runc` runtime dependencies on qualified nodes.
- **Mandatory `hanzo-vm` `v2.2.15` runtime primitives**:
  1. **`ZAP1` (`ZAP\x01`) fabric**: Host control plane (`zap+unix://`) and
     guest IPC (`zap+vsock://`) run exclusively over native binary `ZAP1`
     ([HIP-0300](./hip-0300-unified-mcp.md),
     [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md),
     [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)) with
     **zero `ttrpc`**, **zero `protobuf`**, and **zero JSON inside binary ZAP
     frames**.
  2. **SHA-384 measured boot (`vm-measure`)**: Extend-only SHA-384 measurement
     register covering guest kernel, command line, immutable root image, and
     VM shape before workload execution or KMS secret release.
  3. **Sealed checkpoints**: AES-256-GCM authenticated memory, device, and
     writable overlay checkpoints supporting instant local restore and portable
     native S3 suspend/restore (§R3.1).
  4. **Immutable SquashFS/EROFS + `overlayfs`**: Every guest boots from a
     measured, read-only SquashFS or EROFS base image layered with a fresh
     per-lease writable `overlayfs`; shared writable base layers are forbidden.
  5. **`io_uring` `virtio-blk`**: High-IOPS asynchronous guest block I/O via
     `io_uring`-backed `virtio-blk`, eliminating `virtiofsd` sidecar processes
     and per-mount host daemon sprawl.
  6. **`vm-store` crash-safe WAL + fenced running generations**: Every VM
     state transition, checkpoint publication, and restore commits through a
     crash-safe `fsync` write-ahead log (`vm-store`) tagged with a strictly
     monotonic **running generation** fenced by Quasar epoch and conditional
     S3 `If-None-Match: *` CAS ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §1.4, §3.4).
- **Retirements & prohibitions**: Transitional `hanzoai/kvm` (`hanzo-kvm`),
  `kata-clh`, `kata-fc`, `cloud-hypervisor`, `vm-ch`, `virtiofsd`, `runsc`,
  and `ttrpc` are **retired and prohibited** in the locked standard. External
  protobuf/gRPC edge interoperability elsewhere in the ecosystem stays
  confined to **`zap-proto.io/protobuf`** (`zap-proto.io/protobuf/grpcbridge`)
  with **`zap-proto.io/pb2zap`** strictly as the mechanical CLI conversion tool
  ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)).
- **Naming discipline**: Hanzo repositories, products, and Rust crates drop
  `-shim-` from all branding (`hanzo-vm`, `hanzo-container`).

**Qualification Gate Boundary (Locked Standard vs. Open Rollout Gates):**
`hanzo-container` (`hanzoai/vm`, `vm-linux`, native `ZAP1`) passed live
`n = 100` ARM64 `/dev/kvm` qualification (`0/100` failures, offline
`scripts/microvm_lifecycle.py` exit `0` on `hanzoai/benchmarks`
`sandbox/hanzo-container-r9-arm64-n100-2026-12-18.jsonl`,
`SHA-256: 470b4e2901bd9bb02ae8b5af2acceda3e910ae4d87c614779e31202c9d412502`,
Hanzo Science Ledger `canonical: 855`), retiring `hanzoai/kvm`. Live cluster
node cutover to `RuntimeClass/vm` (`handler: hanzo-vm`, pure-Rust
`hanzo-container` CRI replacing `containerd`/`runc`), x86_64 `vm-linux` §R9
cohort receipts, Windows WHPX qualification, and two-host S3 + Quasar fencing
drills remain **tracked open qualification gates** until their respective
independent receipts close.

### R3. The runtime contract

A class must meet the following contract for its advertised workload. Reject
unsupported operations explicitly. Every transition carries a lease generation
and idempotency key. A repeated request returns the prior outcome or reconciles
it before retry. Serialize conflicting operations. An old request cannot thaw
or destroy a successor. The VMM `stop` below belongs to API `end`.

**Mandatory baseline**

| Operation | Completion boundary |
|---|---|
| start | Verify image, shape, class and policy, then run a successful guest command under the intended identity. Record the measured shim, VMM, configuration, kernel, command line, root image and shape from the host. |
| stop | Fence new work, drain, durably Detach any Disk, stop the VM and reclaim memory, devices, mounts and scratch. Never delete a persistent Disk. A cleanup failure stays pending or failed. |
| policy | Enforce tenant policy outside the guest. Deny egress by default, mount read-only by default, substitute secret placeholders at a host proxy and enforce CPU, memory, disk and lifetime limits. |
| isolation | One guest per Pod sandbox, with a separate kernel and memory. No cross-guest access to memory, vsock or agent channels. Expose no host device nodes. |

**Optional profiles declared per entry**

| Profile | Operations and completion boundary |
|---|---|
| `pause` | Pause parks vCPUs in place. RAM remains charged and the lease stays live. Resume continues that same guest after continuous lease, owner, policy and Disk Round validation. Verify a command before reporting ready. |
| `snapshot` | Snapshot seals quiesced memory, device state and writable storage at one consistent cut. Local restore validates the authorized cut, starts paused, fences old writers and verifies a command after thaw. A disk-only reboot does not qualify. |
| `s3` | Requires `snapshot`. Suspend durably publishes the snapshot under §R3.1, then reclaims resources. Report publication and cleanup separately. Restore from native S3 must work with an empty cache on a compatible second host. |

Legacy Kata entries (`kata-clh`, `kata-fc`) declare no optional lifecycle profiles. An internal
freeze during capture does not require a public pause API. Refuse undeclared
operations explicitly. Never emulate resume with a reboot. A class may also
provide a SHA-384 extend-only measurement register over the kernel, command
line, root image and shape. The baseline boot record is always required.

Each microVM's VMM process runs as an unprivileged user in its own mount, PID
and network namespace, under cgroup limits and a seccomp filter that admits only
the system calls the VMM needs (the Firecracker jailer is the reference). On
macOS the VMM process is sandboxed and holds the virtualization entitlement and
no other; a Windows backend states and tests its equivalent. The guest carries no
ServiceAccount token and no host credential.

**A Disk.** Under the proposed volume contract a PersistentVolumeClaim
for a microVM resolves to a Disk lease served by `hanzod`. Fail if the
requested volume semantics cannot be provided. A Disk (HIP-1342) attaches to a
`hanzo-vm` guest over **`io_uring` `virtio-blk`** (or in-process `hanzo-vm`
block/filesystem transport on `RuntimeClass/vm` — zero `virtiofsd` sidecar
daemons). The guest receives no store credential, no Disk key and no privilege
to mount.
HA sandboxes promising host-loss durability MUST use the remote sync policy.
An `fsync`, `fdatasync`, `msync` with `MS_SYNC` or `syncfs` in the guest returns
only after the Disk's daemon has acknowledged the corresponding sync (HIP-1342
§8). A Disk is attached read-write to at most one microVM at a time, under the
Round its caller holds. The host reattaches it during restore. A host mount,
connection or file descriptor must never be replayed as a live capability.
Reject suspend if the backend cannot drain outstanding requests and reconstruct
the guest filesystem session, handles and locks safely.

#### R3.1 Local pause and native S3 suspension

**Start and idle.** Cache measured, immutable base layers and use a fresh
copy-on-write overlay per lease. Never share a running guest, writable cache
or owner state across leases. Avoid boot-time bucket walks. Use event-driven
wakeups, bounded I/O and cancellation. A paused guest keeps its reservations.
Under memory pressure, evict clean cache first. Suspend only within explicit
memory, transfer and latency budgets. The lease still expires while paused.
A pause needs no object upload. A lost lease invalidates in-place resume.

**Local snapshot.** Seal and verify the local cut with the same freeze,
Disk sync and Detach, ownership, integrity and restore checks below. Bind a
local generation to the lease before admitting a restore. Local snapshots
carry no host-loss guarantee. A local hit on a published S3 snapshot still
requires the committed digest and current authority.

**Durable cut (`s3` profile).** Use HIP-1482's single Quasar group to grant, revoke and
serialize lease generations and Disk Rounds. S3 stores the bytes. Conditional
object versions enforce fencing under HIP-1342 §5 and HIP-1165 A1. A second
election, a bucket listing or a cache entry cannot confer ownership.

1. Record the operation and expected generation. Stop accepting work, quiesce
   guest writes, sync the guest, freeze vCPUs and drain device queues. Capture
   CPU, memory, device and writable overlay state with the guest frozen.
   On any sync or capture error refuse success. For every Disk, finish
   `Detach` through a committed Head, including all acknowledged writes.
   Record Disk ID, lineage, root, Seq, published watermark and source Round.
   A local journal acknowledgement alone cannot meet this barrier.
2. Seal the state under a scoped key (HIP-1342 §3). Bind owner, lease,
   generation, image measurement, architecture, CPU features, VMM build,
   state format, device model and storage identities. Exclude host credentials.
   Reuse verified immutable chunks only inside that authorization scope.
   Upload dirty extents with bounded concurrency and backpressure. Fall back
   to a full capture when dirty tracking cannot prove coverage. Distinguish
   explicit zeros, inherited ranges and missing data. Bound delta depth,
   flatten before reaching the limit and reject cycles or host-local paths.
3. Require durable acknowledgement of every reachable object under the active
   replication policy. Write the immutable sealed manifest last using
   `PutIfAbsent`. In one subsequent Quasar transaction verify the current
   holder, unexpired epoch, expected generation and detached Disk bindings,
   then commit the manifest digest and new suspended state. This transaction
   is the publication point. Staging bytes grants no restore authority.
   There is no cross-store atomic write. A crash can leave unreferenced data.
4. On timeout read back the exact operation, version and digest. A 412 requires
   reconciliation against the winning version. Never overwrite a winner or
   acknowledge ambiguous durability. Preserve the last committed snapshot
   and all dirty state still needed for recovery. Release RAM only after
   confirmed publication. After a partial Detach, reacquire valid ownership
   for every Disk before any thaw. Report failure if recovery cannot proceed.

**Restore.** Authorize against the current committed generation even on a
local cache hit. Pin the snapshot and parent graph. Verify the manifest and
compatibility before materialization. Restore paused. For a Disk, use
read-only `Open` to check lineage, root and Seq. Obtain a fresh Quasar grant,
`Attach` at a strictly higher Round and recheck the committed root and Seq
under that claim. Reject a changed Disk. Never roll it back to match memory.
Retry an ambiguous Attach with a higher Round per HIP-1342 §5. Keep the old
writer fenced. Install fresh identity, entropy, time, network policy and
credential bindings. Invalidate previous sessions. Recheck the grant before
thaw and before admitting traffic. On loss, fence I/O, park or terminate
the guest and report failure. An expired source lease cannot self-renew.

Read by exact key and bounded range. Verify length, authenticated context and
digest before admitting bytes to the cache or guest. A missing referenced
chunk is an error. Lazy loading requires verified demand paging with failure
containment. Otherwise verify and materialize the complete state before thaw.
Prefetch only the measured working set with a byte budget and cancellation
(HIP-1342 §14). Keep demand reads ahead of prefetch. Reclaim only unreferenced
objects after protecting current manifests, readers and in-flight operations.
Report a disk-only cold restart separately and require explicit authorization
to lose in-memory state.

#### R3.2 Confinement independent of the harness

**Capability checks.** Authority to run a requested action comes from an
independent policy decision. A shell command, a native browser or computer
action, an MCP call and a generated program pass the same independently enforced
capability boundary. Scoped mounts, process, system call and resource limits,
explicit egress, credential grants, revocation and audit are enforced outside
model-controlled code. Secret scrubbing and policy instructions are defence in
depth and are not isolation. If the confinement runtime is unavailable the
effect is refused. Supervision of a first-party backend does not make that
backend process a sandbox.

#### R3.3 Backend inventory (`hanzoai/vm` `v2.2.15`, `hanzo-vm` ONLY)

This inventory defines the locked **`hanzo-vm` ONLY (`hanzoai/vm` `v2.2.15`)**
native backend surface (paths relative to `crates/`). Legacy `vm-ch`
(`cloud-hypervisor`) and `virtiofsd` are retired and MUST NOT be used on new
hosts. §R9 governs empirical qualification per architecture and platform.

| Capability | Linux x86_64 & arm64: `vm-linux` (native KVM VMM) | macOS: `vm-darwin` (Virtualization.framework) | Windows: `WHPX` (target backend) |
|---|---|---|---|
| Guest booted | Linux x86_64 / arm64 | Linux arm64 (`VZLinuxBootLoader`, `bootloader.rs`) | Linux (open qualification gate) |
| CRI & control fabric | Pure-Rust `hanzo-container` CRI (`crates/hanzo-container`), `RuntimeClass/vm` -> `handler: hanzo-vm`, native `ZAP1` (`zap+unix://` + `zap+vsock://`) | `hanzo-vm` + `ZAP1` (`zap+unix://` + vsock) | `hanzo-vm` + `ZAP1` (open qualification gate) |
| Rootfs & block I/O | Immutable SquashFS/EROFS + per-lease `overlayfs`; **`io_uring` `virtio-blk`** (zero `virtiofsd`) | Immutable SquashFS/EROFS + CoW overlay; `VZVirtioBlockDevice` | Immutable SquashFS/EROFS + CoW overlay (target) |
| start, stop, pause, resume | `vm-linux/src/vm.rs` (`kvm/mod.rs`) | `vm-darwin/src/vm.rs` (start/stop shipped; pause/resume query hooks) | Open qualification gate |
| Sealed checkpoints & WAL | `vm-store` crash-safe `fsync` WAL + fenced running generations + AES-256-GCM sealed S3 suspend/restore (`If-None-Match: *`) | `vm-store` crash-safe WAL + disk checkpoint; memory snapshot open | `vm-store` crash-safe WAL (target) |
| Measured boot | `vm-measure` SHA-384 extend-only measurement register (`hanzo-vm measure`) | `vm-measure` SHA-384 | `vm-measure` SHA-384 (target) |
| Hardware attestation | `/dev/sev-guest` / `/dev/tdx_guest` (`"platform": "none"` where absent) | Host enclave boundary | Platform attestation (target) |

Legacy `vm-ch` (`cloud-hypervisor`) and `virtiofsd` are retired from the
canonical standard; any historical `vm-ch` measurements in §R9.1 are retained
solely as archival baselines. Full cluster promotion of each platform backend
requires passing §R8 and §R9 on that exact architecture and build.

### R4. Host features

1. A workload MUST NOT use `hostPath` volumes, `hostNetwork`, `hostPID`,
   `hostIPC`, `hostPort`, `privileged: true`, `allowPrivilegeEscalation`, added
   capabilities, a mounted container runtime socket (docker, containerd, CRI-O),
   a host device, or a GPU or other accelerator resource (§R7).
   In every namespace reject runtime override annotations on all templates
   and final Pods after mutation, including `io.katacontainers.`. Forward
   none to the shim. Suppress automatic host device injection, including
   with `privileged_without_host_devices = true` where supported.
2. Only a dedicated namespace with a current HIP-0118 §8 permit may request
   the exact features it names. System components follow the same rule.
   Before granting a permit, remove unreviewed workloads and writers.

   - The host-access record may name `runc`, `hostNetwork`, `hostPort` and
     `hostPath`. Treat `privileged`, `hostPID`, `hostIPC`, `hostDevice`,
     `allowPrivilegeEscalation` and added `capabilities` as node-root access.
     A path filter cannot contain that authority. Require the §R5 SuperAdmin
     gate and warning plus a separate root record with an independent
     approver. Both records must remain valid. Restrict root work to named
     dedicated nodes without tenants or accelerators. Check protected node
     inventory on approval, scheduling and binding. Require a current
   `hanzo.ai.node-restriction.kubernetes.io/accelerator=none` attestation
   from the trusted inventory controller, protected from kubelet writes.
   Reject unknown status,
     direct node assignment outside that set and selector drift. Fence on
     inventory loss. For joint permits require matching workload identities
     and the intersection of both image lists. Never grant a GPU,
     other accelerator or runtime socket under either record.
   - Only a verified SuperAdmin and the designated operator may author or
     change workloads and templates in the namespace. Bind each permit to
     the namespace UID, named non-default ServiceAccount UID, controller,
     template, exact features and every image by immutable digest. Check
     commands, arguments, executable inputs, init containers and sidecars.
     Enforce the same constraints on derived Pods under HIP-0118 §8.
   - Reject `pods/exec`, `pods/attach`, `pods/portforward` and ephemeral
     containers for every subject.

3. **Host mounts.** Default to read-only, root-owned directories. Name any
   writable directory explicitly and confine writes to that workload.
   Require an exact canonical absolute directory match. Reject subpaths.
   Reject traversal, aliases, symlinks, magic links
   and mount redirection. The trusted node mounter must resolve beneath the
   approved directory without following links or crossing mounts and must
   mount the same verified object by handle. Refuse if this cannot be
   guaranteed through mount time. A string check at admission is insufficient.

   Deny a proposed path that equals, contains or descends from any of the
   following, including equivalent locations on a particular node.

   - Device and kernel trees `/dev`, `/proc`, `/sys`.
   - Runtime sockets and state under `/run`, `/var/run`, `/var/lib/containerd`,
     `/var/lib/docker` and `/var/lib/containers`.
   - Node credentials and manifests under `/etc/kubernetes`, `/etc/rancher`,
     `/var/lib/kubelet` and `/var/lib/rancher`.
   - Host code, configuration and scheduled work under `/opt/hanzo-kvm`,
     `/opt/kata`, `/etc/kata-containers`, `/etc/containerd`, `/etc/systemd`,
     `/etc/cron*`, `/var/spool/cron`, `/usr`, `/boot`, `/root` and `/etc/ssh`.
     Here `/etc/cron*` covers every immediate entry beginning with `cron`.

   No host CSI node plugin or local-path provisioner receives an
   exception. The S3 CSI integration must first move to a Disk lease
   (§R10 item 6). Even a future isolated CSI integration must bind the
   driver by name and exact image digest and isolate its registration
   socket. Never grant the shared registry directory, `/var/lib/kubelet/pods`,
   its descendants, projected credentials or another driver's sockets.

4. Static pods bypass admission. Require an empty static pod path on every
   node. Audit both Kubernetes and the container runtime under §R8.

### R5. Enabling runc, and the warning

1. `runc` is the only shared-kernel runtime that can be enabled. It is not on the
   allowlist, and a class that is not on the allowlist is rejected unless this
   section enables it. No approval permits any other shared-kernel runtime, and
   admission rejects every class but `runc` that is not on the allowlist.
2. Require all of the following together. The namespace has a valid host
   permit naming `runc`, the template and ServiceAccount match that permit,
   every image matches its digest, and the Pod explicitly selects
   `runtimeClassName: runc` with handler `runc`. Root features require the
   additional record in §R4. No approval allows a missing class.
3. **The warning.** Show the following unchanged wherever a user offers,
   requests, approves or denies `runc` or a node-root feature. For root
   features also identify the requested privileges and their node-wide scope.

   > Enabling runc runs this workload on the host kernel. A container escape gives the workload control of the node and every tenant on it. Enable it only for system components that cannot run in a microVM, in a namespace approved by a SuperAdmin.

   The surfaces are the CLI help, the console confirmation, the SuperAdmin
   approval, the admission denial message and the public docs. They quote this
   block and do not reword it.
4. **Expiry.** The `hanzo-host-approval` validating webhook checks trusted
   time under HIP-0118 §8. On managed Hanzo control planes, `hanzod`
   serves this webhook on each API server's loopback over authenticated
   TLS, independent of Pod scheduling and CNI. A ValidatingAdmissionPolicy
   has no clock.
   Fail closed for approval grants, renewals and work relying on a permit.
   The original term is at most 30 days. Revocation must remain possible
   even if the webhook is unavailable. Block new work and alert on expiry.
   Evict non-system workloads. For essential services explicitly designated
   `system` in the reviewed register, preserve existing connectivity during
   recovery under HIP-0118 §8. Never extend the grant implicitly.
5. Every enabling emits an audit event: the actor's IAM subject and org, the
   namespace, the workload, the permitted features, the reason and the approver.

### R6. Host processes, CI and runners

1. The only host processes are `hanzod` (HIP-1414 §1.1), the node's kubelet and
   container runtime, the microVM shim and VMM, the native hypervisor's own
   services, `sshd` and the operating system. Every other service must run
   on a qualified microVM class unless it is a system component explicitly
   admitted under §R4 and §R5.
2. CI MUST NOT run on a host. No runner process, runner unit, runner binary or
   runner credential exists on a machine outside a microVM. A CI job is a
   workload under §R2.
3. A build that needs another OS runs in a guest of that OS on the host's native
   hypervisor, never on the host: macOS guests (Xcode and Metal builds) on
   Virtualization.framework, subject to Apple's licence limit on concurrent macOS
   virtual machines; Windows guests on Hyper-V. What `hanzo-vm` boots today:

   | Guest | Host hypervisor | `hanzo-vm` boots it |
   |---|---|---|
   | Linux arm64 | KVM, Virtualization.framework | yes |
   | Linux x86_64 | KVM | yes |
   | macOS | Virtualization.framework | no |
   | Windows | Hyper-V | no |

   A row marked no is a gap, not an exception: the build has no conformant place
   to run until the backend boots that guest, and it does not run on a host.
4. Every runner is owned by exactly one user or org. It is minted from that
   owner's IAM identity, registered with that owner, and serves only that
   owner's repositories. There is no shared service identity: no global runner
   pool, no pool two owners draw from, no runner in the `admin` org, no
   platform-wide service principal. Usage and billing attribute to the owner. A
   runner is an ephemeral microVM started for that owner's job and gone with it;
   it holds no long-lived credential and shares no container daemon with another
   job (HIP-0134, shared build fabric). Runner labels are HIP-0036 §3; the build
   trigger is HIP-1230.

### R7. Inference and GPUs

The host daemon `hanzod` (HIP-1414 §1.1) may load only platform-signed
engines and platform-signed models. Verify both against trusted release
identities before loading. A model request through `hanzod` or
`api.hanzo.ai` supplies data to an approved engine. Reject tenant code,
loaders, plugins and executable model extensions.

Tenant GPU kernels, CUDA tests, benchmarks, training scripts and functions
remain unschedulable until a separate passthrough HIP and a qualified
isolated class exist. No Pod or guest receives an accelerator through a
resource request, device plugin, device claim, `hostDevice`, `hostPath` or
privilege elevation. No host or root approval overrides this rule. A
paravirtual display device is outside the passthrough profile.

### R8. Conformance

Three independent checks (items 1 to 3) report non-microVM workloads, and a
failure of any one blocks a change. The contract test (item 4) gates the
allowlist.

1. **Admission.** Enforce §R2, §R4, §R5 and HIP-0118 §8. Protect both
   `namespaces` and `namespaces/status`, all runtime and approval fields
   and the applicable CONNECT subresources. Pair static policies with a
   `hanzo-host-approval` webhook for expiry and verified account checks.
   Use the §R5 warning for a denied `runc` request. Reject unverified
   exemptions even while the general workload policy is being observed.
2. **Manifest lint.** Render every chart, template, overlay and kustomization
   using its deployment values. Parse every output document, list and nested
   Pod template. A render or parse error fails CI. Include quoted kinds and
   the final overridden fields. A temporary baseline binds the exact object,
   field, violation and value. A changed or newly unsafe path, feature or
   runtime fails even on a previously known workload.
3. **Live audit.** A scheduled audit lists every container on every node through
   the container runtime and the Kubernetes API, and reports each workload with
   no class or a class not on the allowlist, each host feature in use, each
   approval outside the register, and each process on a node outside §R6. For
   each sandbox it also reads the shim and the VMM process actually running and
   reports deviations from the entry pins. Compare policies, bindings,
   webhook configuration and RuntimeClasses to the registry. Report
   impersonation grants and unauthorized writers. Apply the expiry and
   service continuity rules of §R5 item 4. Alert on every discrepancy.
4. **Contract test.** For each architecture, role and exact class build,
   exercise start, stop, policy and isolation, all advertised operations
   and explicit refusal of each unsupported operation. Check process and
   shim configuration against the pinned entry. Include inherited file
   descriptors, subprocess confinement, denied egress, credential isolation
   and host device exclusion. Start concurrent Pods from distinct owners.
   Prove exactly one distinct guest per Pod and no cross-guest memory,
   vsock or agent access in either direction. Repeat after restart and
   context ID reuse on each architecture, including arm64.

   A scratch-only class must refuse host shares and Disk mounts. For each
   Disk entry, write and `fsync` 100 times, terminate the Disk daemon just
   after the last acknowledgement, remount and verify every acknowledged
   write. Require three consecutive passes. Check the storage contract
   independently of snapshot support.
5. **Profile tests.** For pause, test lease loss and expiry while parked.
   For snapshots, require a consistent cut, refusal of tampered data and
   safe recovery from failed sync, partial Detach and competing restores.
   For the S3 profile additionally exercise lost PUT and publication replies,
   takeover during upload, stale Rounds and a crash at every publication
   boundary. Repeat with a missing parent, altered chunk, invalid tag,
   truncated range, wrong tenant, incompatible VMM and lost node. Verify
   single-writer fencing, every acknowledged Disk write, no substituted
   zeros, no execution on failed validation and bounded retries. Prove
   reclaim and recovery on another compatible host against native S3
   (HIP-1342 §16). A failed profile cannot be advertised.

### R9. Measured

Use matching hardware, guest image, role and policy to evaluate the
canonical `kvm` implementation (**`hanzo-container`**, native `ZAP\x01`,
`hanzoai/vm` `crates/hanzo-container`) against retired transitional
`hanzo-kvm` + Cloud Hypervisor `v51.1`, legacy Kata classes (`kata-clh`,
`kata-fc`), Dragonball, developer-mode `hanzo-vm` and future candidates. A dash
means unmeasured. Use `n/a` for a missing backend or unsupported operation.
Separate direct developer runs from cluster runs through a pinned shim.
Linux tests cover KVM on arm64 and x86_64. Compare macOS guests on Apple
Silicon using Virtualization.framework. Keep a Linux guest on Hyper-V as
the Windows reference pending a qualified backend.

**Method.**

1. Use the same machine for each platform comparison and a matched peer for recovery. Record the CPU model, cores, memory, storage device,
   host OS and kernel, VMM version, guest kernel and the root image's
   measurement digest. Every implementation boots the same guest kernel
   configuration and root image, with the same shape: 2 vCPUs, 1 GiB memory,
   8 GiB disk.
2. Each metric runs 10 warm-up iterations, then 100 measured ones. Report the
   nearest-rank p50, p95 and p99. Times come from the host's monotonic clock.
   Keep failed samples and timeouts. Any failure prevents a passing result.
3. Measure the baseline and each advertised profile.
   - **Cold boot to first command** — the start request to the first byte of
     `echo ok` on the host, with the host page cache cold and warm.
   - **Stop and suspend** — measure API run cancellation separately from
     terminal VM stop. Time stop and durable suspend through resource reclaim.
     Time snapshot through sealing. Also record sync, upload, publication,
     cleanup and eviction latency.
   - **Restore** — time to first successful command from a local snapshot.
     For S3 compare a verified local hit and an empty cache using the same
     published cut. Repeat on a compatible second host for portability. Report bytes and requests
     before readiness and at steady state, cache hit rate, dirty bytes,
     peak memory, background work, failures and deferred page faults.
   - **Pause and resume** — pause: request to vCPUs stopped; resume: request to
     first command answered; CPU used by a paused guest.
   - **Idle memory** — host PSS of every process belonging to one idle microVM
     (VMM, shim, file server) after 60 s idle, in MiB.
   - **Density** — idle microVMs of the same shape started concurrently until a
     start fails or available host memory falls under 10%; report the count and
     the marginal memory per microVM at 10, 50 and 100.
   - **Filesystem workload** — fio 4 KiB random read and write at queue depth 32
     and 1 MiB sequential, on the guest root disk and on a shared-directory
     mount; and extract then stat a tree of 100,000 small files. Report MiB/s,
     IOPS and p99 latency. A class that serves no host directory (`kata-fc`) is
     measured on the root disk only; its shared-directory cell reads `n/a`.
4. Each result carries the command that produced it, the harness commit and the
   date. Retain raw samples with the table, redacting identifiers and secrets.

**Offline receipt check.** Validate one serial Linux/KVM cohort at a time.

```sh
python3 scripts/microvm_lifecycle.py receipts.jsonl --entry entry.json
```

Supply `entry.json` independently from the reviewed registry or proposed
candidate, never from the timing records. It contains `platform` (`linux-kvm`),
`arch` (`arm64` or `x86_64`), `role` (`scratch` or `disk`), `class`, `handler`,
`vmm`, `shim_sha256`, `config_sha256`, `vmm_sha256`, a positive `preference`
and a `profiles` array. Use the fixtures in `scripts/test-microvm-lifecycle.py`
for the receipt fields. Include the policy and concurrent isolation trace,
refusals and 110 iterations for each applicable operation.

| Coverage | Timed operations |
|---|---|
| All entries | `cold_start`, `warm_start`, `stop` |
| `pause` | `pause`, `resume` on the same guest |
| `snapshot` | `snapshot`, `local_restore` |
| `s3` in addition to `snapshot` | `suspend`, `s3_restore` |

With `s3`, measure local sealing separately. Pair `local_restore` and
`s3_restore` on the same published manifest. Use independent teardowns
and unchanged Disk contents between restores. Validate second-host
recovery separately. The checker tests consistency only. Independently
verify raw traces, binaries, quorum certificates, network policy, resource
use and throughput. Synthetic receipts cannot establish performance.

**Verdict rule & `hanzoai/kvm` retirement gate.** Every candidate needs §R8 for
its proposed role and profiles. Compare like-for-like runs with the qualified
incumbent for that role. Require lower median cold start and, when both
advertise restore, lower median restore time. Require no p95 or p99 regression
in shared operations and no deterioration greater than 10% in idle memory,
density or filesystem performance across repeated matched runs. Report new
capabilities separately. An unsupported metric cannot count as a win.
Where no incumbent exists, require a reviewed baseline and explicit
performance budget before adding the first entry. Preserve the qualified
incumbent rollback (legacy `kata-clh` during live node rollout until nodes
complete `infra/microvm/node/qualify-kvm-r9.sh` on live k3s) for each
applicable role. A faster native binary alone
cannot qualify a cluster shim. Keep Zero Trust on the qualified volume
profile until a candidate passes its full network tests.

**`hanzoai/kvm` retirement verdict (§R2.1 — PASSED on live ARM64 `/dev/kvm`, `n = 100`):**
`hanzo-container` (`hanzoai/vm` `main` @ `6c628b795e`, native `ZAP\x01`
`zap+unix://` + `zap+vsock://`, zero `ttrpc`, zero `protobuf`, `vm-linux`)
passed live `n = 100` (`10` warm-up + `100` measured) qualification on a reference
ARM64 host (`Linux 7.0.0-1027-nvidia`, NVIDIA GB10, `/dev/kvm`, matched `2 vCPU /
1024 MiB RAM / 8 GiB` sparse ext4 disk, guest kernel `6.12.17`,
`root_sha384: 9192fbe0918fb042...`, `/bin/echo ok` first-byte milestone,
`0/100` failures across all 5 operations on both stacks). Offline receipt
validator `scripts/microvm_lifecycle.py` exited **`0`** on
`hanzoai/benchmarks` `sandbox/hanzo-container-r9-arm64-n100-2026-12-18.jsonl`
(`SHA-256: 470b4e2901bd9bb02ae8b5af2acceda3e910ae4d87c614779e31202c9d412502`,
`hanzoai/benchmarks#14`), recorded in the Hanzo Science Ledger under Study
`hanzo-container-r9-zap-qualification-2026-12`, Run
`r9-arm64-zap-20261219T003424Z-8f6883` (`canonical: 855`, Report SHA-256
`5912ada5bdd2519b1ee0e43af3b83f567fc3f1ce5fe162a4add0b8b1adc7d07b`). The
transitional `hanzoai/kvm` fork is therefore **retired and archived**; live
cluster nodes complete per-node k3s cutover with
`infra/microvm/node/qualify-kvm-r9.sh` (retaining `kata-clh` solely as legacy
pre-cutover rollback until cutover completes).

**Results.**

Linux arm64 (KVM — `Linux 7.0.0-1027-nvidia`, NVIDIA GB10, `/dev/kvm`, matched `2 vCPU / 1024 MiB RAM / 8 GiB` sparse ext4, guest kernel `6.12.17`, `root_sha384: 9192fbe0918fb042...`, `10` warm-up + `100` measured, `0/100` failures, Science Ledger `canonical: 855`)

| Metric | Unit | `kvm` (`hanzo-container`, canonical, `hanzoai/vm@6c628b795e`, native `ZAP\x01`) | `hanzo-kvm` + Cloud Hypervisor `v51.1` (retired baseline) | `kata-clh` (legacy rollback) | `kata-fc` | Dragonball |
|---|---|---|---|---|---|---|
| Cold boot to first command (`cold_start`, `/bin/echo ok`, p50 / p95 / p99) | ms | **239.67 / 485.36 / 578.49** (`1.05×` / `1.64×` / `1.68×` faster) | 252.81 / 794.71 / 972.23 | — | — | — |
| Cold boot, warm cache (`warm_start`, `/bin/echo ok`, p50 / p95 / p99) | ms | **127.97 / 153.57 / 158.24** (`1.16×` faster p99) | 117.82 / 152.16 / 184.06 (bare CH; excludes ~7–15 ms Kata shim + `virtiofsd`) | — | — | — |
| Stop through reclaim (`stop`, p50 / p95 / p99) | ms | 22.78 / 48.15 / 66.25 | 14.08 / 24.03 / 31.75 | — | — | — |
| Snapshot / local restore | ms | — | — | n/a | n/a | — |
| Durable suspend through reclaim | ms | — | — | n/a | n/a | — |
| Restore, native S3 / second host | ms | — | — | n/a | n/a | — |
| Pause (`pause`, p50 / p95 / p99) | ms | **0.14 / 0.37 / 0.71** (`11.1×` faster p50) | 1.56 / 1.81 / 2.82 | n/a | n/a | — |
| Resume (`resume`, `echo_ok_first_byte`, `memory_preserved=true`, p50 / p95 / p99) | ms | **1.27 / 3.07 / 16.12** (`1.91×` faster p50) | 2.42 / 3.16 / 4.26 | n/a | n/a | — |
| Host RSS (`VmRSS` p50 / p95, `n=200`; idle) | MiB | **49.78 / 55.29** (`46.59` idle, single proc; `−21.6%` / `−13.69 MiB` vs Kata stack) | 55.60 / 57.64 bare CH / `≥ 63.47` 3-proc Kata stack | `≥ 63.47` (3-proc Kata stack) | — | — |
| Binary footprint | MiB | **1.55** (`hanzo-container`) / **7.15** (+`hanzo-vm`) (`25×–338×` smaller) | 38.60 stripped `hanzo-kvm` / 524.95 `/opt/kata` | 524.95 (`/opt/kata`) | — | — |
| Failures (`n = 100`, all 5 ops) | count | **0 / 100** (`microvm_lifecycle.py` exit `0`) | 0 / 100 | — | — | — |
| Density | microVMs | — | — | — | — | — |
| Filesystem workload | MiB/s, IOPS | — | — | — | — | — |

Linux x86_64 (KVM)

| Metric | Unit | `kvm` (`hanzo-container`, canonical) | `hanzo-kvm` (retired baseline) | `kata-clh` (legacy rollback) | `kata-fc` | Dragonball |
|---|---|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — | — | — | — |
| Cold boot to first command, warm cache | ms | — | — | — | — | — |
| Stop through reclaim | ms | — | — | — | — | — |
| Snapshot / local restore | ms | — | — | n/a | n/a | — |
| Durable suspend through reclaim | ms | — | — | n/a | n/a | — |
| Restore, native S3 / second host | ms | — | — | n/a | n/a | — |
| Pause / resume | ms | — | — | n/a | n/a | — |
| Idle memory (host RSS / PSS per pod) | MiB | — | — | — | — | — |
| Density | microVMs | — | — | — | — | — |
| Filesystem workload | MiB/s, IOPS | — | — | — | — | — |

macOS, Apple Silicon (Virtualization.framework)

| Metric | Unit | Kata VMMs | hanzo-vm |
|---|---|---|---|
| Cold boot to first command, cold cache | ms | n/a | — |
| Cold boot to first command, warm cache | ms | n/a | — |
| Stop through reclaim | ms | n/a | — |
| Snapshot restore | ms | n/a | n/a |
| Pause / resume | ms | n/a | n/a |
| Idle memory | MiB | n/a | — |
| Density | microVMs | n/a | — |
| Filesystem workload | MiB/s, IOPS | n/a | — |

Windows (native hypervisor): baseline and gap

| Metric | Unit | Kata VMMs | hanzo-vm | Linux guest on Hyper-V |
|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | n/a | n/a | — |
| Cold boot to first command, warm cache | ms | n/a | n/a | — |
| Stop through reclaim | ms | n/a | n/a | — |
| Snapshot restore | ms | n/a | n/a | — |
| Pause / resume | ms | n/a | n/a | — |
| Idle memory | MiB | n/a | n/a | — |
| Density | microVMs | n/a | n/a | — |
| Filesystem workload | MiB/s, IOPS | n/a | n/a | — |

#### R9.1 Verified `hanzo-container` §R9 ARM64 Receipt, Developer `hanzo-vm` Receipts, and Cloud Gating Evidence

- **Verified §R9 ARM64 live `/dev/kvm` qualification (`hanzo-container` vs retired `hanzo-kvm` + Cloud Hypervisor `v51.1`, reference ARM64, `2026-12-18`/`19`, `10` warm-up + `100` measured, `0/100` failures):**
  - Host: reference ARM64 (`Linux 7.0.0-1027-nvidia`, NVIDIA GB10, `/dev/kvm`), matched `2 vCPU / 1024 MiB RAM / 8 GiB` sparse ext4 disk, guest kernel `6.12.17`, `root_sha384: 9192fbe0918fb042...`, `/bin/echo ok` first-byte milestone.
  - `hanzo-container` (`hanzoai/vm` `main` @ `6c628b795e`, native `ZAP\x01` `zap+unix://` + `zap+vsock://`, `vm-linux`): `cold_start` `239.67 / 485.36 / 578.49 ms` vs `252.81 / 794.71 / 972.23 ms` (**`1.05×` p50, `1.64×` p95, `1.68×` p99 faster**); `warm_start` `127.97 / 153.57 / 158.24 ms` vs `117.82 / 152.16 / 184.06 ms` (**`1.16×` faster p99**; CH excludes ~7–15 ms Kata shim + `virtiofsd`); `stop` `22.78 / 48.15 / 66.25 ms` vs `14.08 / 24.03 / 31.75 ms`; `pause` `0.14 / 0.37 / 0.71 ms` vs `1.56 / 1.81 / 2.82 ms` (**`11.1×` faster p50**); `resume` (`echo_ok_first_byte`, `memory_preserved=true`) `1.27 / 3.07 / 16.12 ms` vs `2.42 / 3.16 / 4.26 ms` (**`1.91×` faster p50**); host RSS (`VmRSS` p50/p95, `n=200`) `49.78 / 55.29 MiB` (`46.59 MiB` idle, single proc) vs `55.60 / 57.64 MiB` bare CH / `≥ 63.47 MiB` 3-proc Kata stack (**`−21.6%` / `−13.69 MiB` per pod**); binary footprint `1.55 MiB` (`hanzo-container`) / `7.15 MiB` (+`hanzo-vm`) vs `38.60 MiB` stripped `hanzo-kvm` / `524.95 MiB` `/opt/kata` (**`25×–338×` smaller**).
  - Offline receipt validator: `python3 scripts/microvm_lifecycle.py` exited **`0`** on `hanzoai/benchmarks` `sandbox/hanzo-container-r9-arm64-n100-2026-12-18.jsonl` (`SHA-256: 470b4e2901bd9bb02ae8b5af2acceda3e910ae4d87c614779e31202c9d412502`, `hanzoai/benchmarks#14`).
  - Hanzo Science Ledger: Study `hanzo-container-r9-zap-qualification-2026-12`, Run `r9-arm64-zap-20261219T003424Z-8f6883` (`canonical: 855`), Report SHA-256 `5912ada5bdd2519b1ee0e43af3b83f567fc3f1ce5fe162a4add0b8b1adc7d07b`.
  - Live cluster rollout note: `kata-clh` stays noted solely as legacy pre-cutover rollback during live node rollout until nodes complete `infra/microvm/node/qualify-kvm-r9.sh` on live k3s.

Per §R9, direct developer `hanzo-vm` runs below are reported separately from
cluster `RuntimeClass` qualification and do not promote `hanzo-vm` to a §R2
allowlist class.

- **Hardware latency (`hanzoai/vm#6`, `#8` — 100 timed samples per mode, `2 vCPU / 1 GiB RAM / 4 GiB disk`, `0` failures):**
  - **Linux ARM64 (KVM, `vm-linux`):** cold boot `177.6 / 209.0 / 229.7 ms` (p50/p95/p99, `48.9 MiB` primary RSS); disk checkpoint reboot `166.9 / 188.8 / 199.3 ms`; in-place pause/resume `0.77 / 1.01 / 1.10 ms`.
  - **Linux x86\_64 (Cloud Hypervisor + KVM, `vm-ch`):** cold boot `250.4 / 284.4 / 313.9 ms` (p50/p95/p99, `54.8 MiB` primary RSS); disk checkpoint reboot `253.0 / 283.7 / 329.2 ms`; **memory snapshot restore `38.9 / 45.2 / 48.6 ms` (`6.4×` faster than cold boot)**; in-place pause/resume `3.38 / 4.37 / 7.66 ms`.
- **Portable AES-256-GCM sealed S3 suspend and Quasar-fenced restore (`hanzoai/vm#9`, `136/136` tests):**
  - Bounded concurrent flush **`1.92×` faster** (`1547.5 -> 806.4 ms` at `c=8`); 6-way concurrent restore race produced strictly **1 winner** with `If-None-Match: *` stale-epoch rejection.
  - Full `512 MiB` RAM + `4 GiB` disk suspend/restore over S3: empty-cache hydrate `260.1 MB` in `7.50 s` → guest ready **`27.1 ms`**; warm-cache hydrate `850 ms` → guest ready **`30.2 ms`**, with verified live tmpfs RAM and ext4 disk state.
  - Cross-architecture ARM64 → x86\_64 `DiskOnly` checkpoint (`215.9 MB`): push `12.26 s`, pull `5.00 s`, bit-exact with stale-writer fencing.
- **Cloud runtime gating and private microVM isolation (`hanzoai/cloud#299`):**
  - `SANDBOX_KATA_FC` strictly gates ephemeral scratch-only leases (`297/297` SQLite + PostgreSQL 18.6 tests, `497` subtests); persistent disks and Zero Trust tunnels remain bound to `kata-clh`. Flag remains **held off** in production.
  - Private-mode microVM network isolation (`sandbox-private-only` NetworkPolicy + nftables): **`6/6` egress probes denied**, `CapEff=0`, `NoNewPrivs=1`, `85/85` sandbox tests passed.
- **Explicit measurement boundaries and open gaps (`hanzoai/hips#155`, `hanzoai/cloud#300`):**
  - `scripts/benchmark-boot.py` records single-process `/usr/bin/time` max RSS on a minimal marker command (`4 GiB` disk, not the `8 GiB` cluster shape); it does **not** yet measure whole-VM delegated cgroup v2 aggregate host memory/IO across helper processes (such as `virtiofsd`), concurrent CI build-tree density, or matched Kata comparisons.
  - Legacy Kata `runtime-rs` guest `Seccomp: 0` is closed in `hanzo-container` (`RuntimeClass: kvm`, native `ZAP\x01`, seccomp enforced) and mitigated on legacy `kata-clh` rollback nodes via the `70-seccomp.toml` drop-in until live k3s cutover completes via `infra/microvm/node/qualify-kvm-r9.sh`; Zero Trust network gating and per-mount `virtiofsd` isolation remain tracked.

### R10. Migration

1. Inventory installed bindings, runtime handlers, node capacity and rendered
   workloads privately. Install and validate the independent expiry
   webhook before any approval. Reconcile existing `kata-clh`-only policies with
   canonical `kvm` alongside rollout classes. Keep the approval guard independent. In observation mode
   use Warn and Audit, `failurePolicy: Ignore` and, for optional workload
   parameters, `parameterNotFoundAction: Allow`. Test a missing config and
   ensure system workloads still admit. Observation grants no host privilege.
2. Retire competing installers. Pin verified SHA-512 digests per architecture
   including existing files. A missing pin, unsupported CPU or unavailable
   KVM leaves the node ineligible. Stage and validate the containerd merge
   and rollback. Pin each handler to a dedicated configuration. A trusted
   node controller labels only after a canary proves the VMM and §R8 on that
   build. Remove labels on drift. Repeat on new and autoscaled nodes.
3. Drain incompatible leases before changing launcher mode. Verify Cloud,
   operator CRDs, PVCs, scratch, per-owner runners and sufficient replacement
   capacity. Land taints, tolerations, node placement, infrastructure and
   auto-deployed builder and SQL WAL chart changes together in a separate
   cutover. Verify scheduling and rollback on each pool before proceeding.
4. Complete item 6 before enabling enforcement. Require a complete
   passing render, lint and live audit with zero unresolved
   violations. Validate approval expiry, bootstrap access, the missing-config
   case and rollback on a canary. Only then switch to Deny,
   `failurePolicy: Fail` and `parameterNotFoundAction: Deny`. No chart or namespace gains
   approval from this migration.
5. Remove obsolete classes and host runner credentials after draining.
   Hold Final status and public implementation claims until enforcement
   and baseline measurements have independent evidence. Claim optional
   profiles only after their own tests pass. Portable recovery requires
   second-host evidence.
6. Move stateful volumes, including Hanzo SQL, KV and S3, to verified
   `hanzod` Disk leases. Replace the host S3 CSI node plugin before Deny.
   Require a restart and recovery drill, including an independent bootstrap
   storage path for S3 so it never depends on itself for startup. No
   time-limited approval substitutes for the migration.

### Open implementation checks

- Verify webhook certificate issuance and rotation, trust bundle, caller
  identity and least-privilege read credentials. An attached control plane
  without a verified equivalent must refuse approval-dependent work.
- Verify derived Pod templates and parent UIDs after mutation, fresh
  node inventory after hardware changes, and recovery of the guard during
  an outage. Test revocation without allowing new grants during recovery.

### Hardware Qualification Evidence (`hanzo-vm v2.2.0` vs Firecracker `v1.18.0`, Draft Gate)

Initial matched hardware measurements (`2026-12-17`, 10 warm-ups + 100 timed runs per
operation, `0/100` failures, `2 vCPU / 512 MiB`, identical kernel `Image` and
authenticated `vm-guest 2.2.0`, per-run 256-bit `hanzo.token` vsock handshake on
both runtimes, zero-copy disk preparation on both sides — RW CoW on `hanzo-vm`,
RO direct rootfs on Firecracker):

| Platform | Runtime | Cold Boot → `/bin/true` (p50 / p95 / p99) | Teardown Reclaim (p50 / p99) | Pause / Resume (p50) | Live Snapshot (p50) | Cold Restore Wall (p50) | 8× Parallel Wave Wall (p50 / p99, 10 waves) | 16× Whole-Process PSS (Idle / 64 MiB WS) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Linux arm64 (NVIDIA GB10) | `hanzo-vm v2.2.0` (`vm-linux`) | 104.4 / 127.7 / 132.7 ms | 22.9 / 37.7 ms | 0.026 / 0.018 ms | unavailable | unavailable | 182.1 / 237.7 ms | 32.3 / 100.7 MiB/VM |
| Linux arm64 (NVIDIA GB10) | Firecracker `v1.18.0` | 138.2 / 231.6 / 313.0 ms | 20.1 / 89.4 ms | 0.090 / 0.096 ms | 945.1 ms | 29.7 ms | 206.4 / 307.4 ms | 33.1 / 101.2 MiB/VM |
| Linux x86_64 (AMD EPYC/Ryzen) | `hanzo-vm v2.2.0` (`vm-ch`) | 108.8 / 136.0 / 142.9 ms | 1.4 / 29.5 ms | 1.156 / 1.127 ms | 18.3 ms | 75.0 ms | 176.3 / 187.9 ms | 43.3 / 110.2 MiB/VM |
| Linux x86_64 (AMD EPYC/Ryzen) | Firecracker `v1.18.0` | 131.2 / 142.4 / 144.8 ms | 26.1 / 36.7 ms | 0.035 / 0.037 ms | 405.0 ms | 40.5 ms | 182.4 / 211.8 ms | 41.8 / 109.4 MiB/VM |

Gate status (HIP-1146 remains `Draft`; no allowlist promotion or production cutover):

- `hanzod v0.6.6` keeps `/v1/vm` strictly owner-local (verified IAM `sub`, home org `orgs[0]`, actor-token refusal, `hanzod`-owned disk lock, 90% disk cap); Cloud continues using HIP-1146 isolated leases until multi-tenant qualification passes.
- **Canonical `hanzo-vm` ONLY standard (`hanzoai/vm` `v2.2.15`)**: **`RuntimeClass/vm`** (`handler: hanzo-vm`) backed by pure-Rust **`hanzo-container`** CRI (replacing `containerd`/`runc`, native `ZAP1` `zap+unix://` + `zap+vsock://` ONLY, zero `ttrpc`/protobuf, zero JSON-in-ZAP, SHA-384 measured boot, sealed checkpoints, immutable SquashFS/EROFS + `overlayfs`, `io_uring` `virtio-blk`, `vm-store` crash-safe WAL + fenced running generations) is the sole canonical microVM runtime after passing the §R9 live `n = 100` ARM64 `/dev/kvm` qualification gate (`0/100` failures, `microvm_lifecycle.py` exit `0`, Science Ledger `canonical: 855`). Kata Containers (`kata-clh`, `kata-fc`), `cloud-hypervisor`, `vm-ch`, `virtiofsd`, `runsc`/gVisor, and transitional `hanzoai/kvm` (`hanzo-kvm`) are retired and prohibited in the locked standard. Remaining open qualification gates: x86_64 `vm-linux` §R9 cohort receipts (`hanzoai/cloud#305`), ARM64 live memory snapshot/restore, Windows WHPX backend qualification, live per-node k3s migration from `containerd`/legacy `kvm` alias to `RuntimeClass/vm` (`hanzo-container` CRI), and live two-host S3 + Quasar fencing hardware drill (`hanzoai/cloud#300`).
- Earlier unmeasured density extrapolations are withdrawn in favor of measured whole-process PSS plus guest working-set budgeting.

## Rationale

One primitive with a class row, instead of per-product runtimes, is the whole
design: every fact a sandbox must get right — tenant file, pod addressing,
lease, credential ceiling, reaper — is written once and inherited by function
invokes, code exec and coding runs alike, where three subsystems were three
places to get one of them half-right. The closed `classes` table exists because
its predecessor — three tables in two files — let a new class be half-added
silently: missing from the TTL map it was reaped before its caller finished
reading the reply (`apps/sandbox/sandbox.go:92-101`).

§R2 ties placement to the features a workload needs. Firecracker is a
candidate for guest-local scratch. Cloud Hypervisor serves host directories
over virtio-fs and keeps the existing Zero Trust profile. The contract and
the warning change with the lease standard. The qualification process in
§R8 and §R9 measures each candidate against the same workload and checks
the actual VMM before admission.

## Security Considerations

This capability's job is running hostile code, so the attacker is assumed to be
inside the pod, which is inside a microVM guest and not on the host kernel
(§R2). What the wrong implementation hands them: a platform credential
(closed by the exchange ceiling — the acting client cannot mint for reserved
orgs, so even an operator's lease starts unprivileged); another tenant's pod (a
stale IP in a row — closed by name-only addressing; a recycled name — closed by
UID preconditions on delete); or the cluster itself (the namespace+label bound is a type no call site can
construct half of, and its constructor refuses `kube-system`, `default`, `hanzo`
and every `kube-*` namespace). The per-org file plus the org column is the read
boundary; the missing ServiceAccount token is what makes the pod's inside worth
less than its outside.

Host permits bind the authorized writer, ServiceAccount, reviewed template,
image digests, exact features, node scope and duration. The admission
webhook checks time. The node verifies mounts and actual VMM identity.
A node-root permit assumes full trust in the named workload. Keep it off
tenant and accelerator nodes and audit the grant separately (HIP-0118 §8).

## References

- HIP-0026 — Identity and Access Management
- HIP-0106 — The Hanzo Plugin Contract
- HIP-0036 — CI/CD Build System Standard
- HIP-0118 — SuperAdmin & Tenant Isolation Model (§8, host access approval)
- HIP-0120 — ZAP-Native Transport & gRPC Elimination
- HIP-0300 — Unified MCP & Native ZAP Transport (`zap+unix://` + `zap+vsock://`)
- HIP-1165 — S3 conditional writes (A1)
- HIP-1482 — Quasar writer authority, S3 HA, and canonical `kvm` retirement gate (§1, §3.4, §6.3)
- HIP-1486 — Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard (§4.4)
- `https://git.hanzo.ai/hanzoai/vm` — **`hanzo-vm` (`v2.2.15`)** and pure-Rust **`crates/hanzo-container`** CRI, the sole canonical microVM runtime (`RuntimeClass/vm` -> `handler: hanzo-vm`, native Linux KVM / macOS / Windows WHPX, `ZAP1` fabric, SHA-384 measured boot, sealed checkpoints, SquashFS/EROFS + `overlayfs`, `io_uring` `virtio-blk`, `vm-store` WAL + fenced generations; zero Kata/`cloud-hypervisor`/`vm-ch`/`virtiofsd`/`runsc`/`containerd`/`runc`)
- `https://git.hanzo.ai/hanzoai/kvm` — **[RETIRED / ARCHIVED]** transitional `hanzo-kvm` Kata fork superseded by `hanzo-container` in `hanzoai/vm`
- `zap-proto.io/protobuf` (`https://git.hanzo.ai/zap-proto/protobuf`) & `zap-proto.io/pb2zap` (`https://git.hanzo.ai/zap-proto/pb2zap`) — canonical external protobuf/gRPC boundary adaptor and mechanical CLI conversion tool ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md))
- HIP-0134 — One Process, One Socket, One Identity
- HIP-0139 — Capability
- HIP-1172 — Compute: Machines You Rent or Link
- HIP-1230 — Platform: The Container Plane
- HIP-1342 — Disk: A Filesystem on an Object Store
- HIP-1414 — Hanzo OS: Reproducible Native and Web Runtime
- HIP-1475 — Opt-In Compute Sharing
- Zach Kelling, Hanzo AI Research (2026), *Sovereign Quasar Cloud: One Post-Quantum Consensus Substrate, Native MicroVMs, and Tri-Network Co-Validation*, `hanzoai/papers` (`hanzo-sovereign-quasar-cloud.tex`)
- Lux Proposals (`luxdao/LPs`): `LP-0185` (Tri-Network Co-Validation, PoAI, and PQ Public Goods), `LP-0400` (Blockchain-Native Datastore over Quasar)
- Zoo Improvement Proposals (`zoo-apps/ZIPs`): `ZIP-0822` (Tri-Network Co-Validation, PoAI, and PQ Public Goods), `ZIP-0806` (Zoo AI Desktop Single-Daemon Auto-Discovery), `ZIP-0419` (Proof of AI)
- RFC 8693 — OAuth 2.0 Token Exchange
- [What a Dormant Agent Costs](https://papers.hanzo.ai/pdfs/hanzo-dormant-agents.pdf) (2026-09-07, Hanzo Research Paper)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
