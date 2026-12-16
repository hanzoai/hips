---
hip: 1146
title: Sandbox — A Lease on Isolated Compute
author: Hanzo AI
type: Standards Track
category: Infrastructure
capability: sandbox
status: Final
implementation-go: shipped
created: 2026-08-20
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

Nineteen operations under `/v1/sandbox`
(`apps/sandbox/sandbox.go:241-296`). Thirteen are raw routes with prose
declared beside each (`openapi.Describe`): the collection and member CRUD,
`POST /{id}/exec`, `GET|POST /{id}/fs`, and the ticketed terminal and screen
trios — the terminal is a WebSocket PTY and the screen a live display, wires no
typed op can answer. Six ARE typed ops, registered from the same handlers the
internal plane serves (`lease`, `run`, `read`, `write`, `stop`, `end`), so an
agent at the fleet's MCP endpoint can name them; `stop` ends the WORK and `end` ends the
RESOURCE, two verbs because a run that went wrong is one somebody still wants
to look at.

There MUST be exactly one way into a sandbox — the Kubernetes exec subresource;
fs read/list/write are `cat`, `ls` and `tee` over that channel, never a second
one. Nothing runs in this package: no `os/exec`, ever
(`apps/sandbox/sandbox.go:47-50`).

### Addressing and lifetime

A sandbox is addressed by POD NAME through the apiserver, NEVER by IP: a pod
that dies on its own never runs a release path, and a row holding a stale IP is
served by whichever stranger the CNI handed that address to
(`apps/sandbox/sandbox.go:38-46`). Names are minted per sandbox and never
reused. There is no pool: a sandbox is created for a lease and deleted at its
end; the reaper (every minute) ends expired leases and sleeps sandboxes idle
past an hour, and its orphan sweep deletes by name+UID precondition only what
carries the sandbox label inside the bound namespace, aborting whole when any
store is unreadable.

### The runtime

Every sandbox pod sets `runtimeClassName` to a class on the microVM allowlist of
§R2, `kata-fc` by default on Linux. The launcher writes the class into the pod
spec; an empty class is refused, never defaulted. A caller may request a class
from the allowlist and the answer names the class it got. `runc` is selectable
only in a namespace a SuperAdmin has approved (§R5). Sections R1 to R10 below
are the runtime rule for every workload on the platform, not only sandboxes.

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
row (`manifest/apps.go:368`) declares no stage, and absent means `ga`. Upstream: `k8s.io/client-go`
(Apache-2.0) is the imported client; the Kata runtimes and the native
`hanzo-vm` (Apache-2.0) are the microVM isolation boundaries the pod spec
selects by RuntimeClass, run by the cluster, embedded by nothing here.

### R1. Runtime scope and vocabulary

This section applies to every Kubernetes node that runs Hanzo workloads:
clusters Hanzo operates, clusters on Hanzo OS (HIP-1414), and machines linked to
the mesh (HIP-1475). No workload runs on the host kernel.

- **microVM** — a guest kernel under a hypervisor with hardware virtualization,
  with its own memory and a minimal virtual device set. The isolation unit.
- **sandbox** — a hosted lease of a microVM with policy (this HIP).
- **machine** — a host that runs microVMs (HIP-1172).
- **workload** — any pod, sandbox, runner, build, function or agent run that the
  platform or a tenant starts.
- **guest** — what runs on a microVM's own kernel. A guest belongs to one owner.
  A guest that runs its own Kubernetes node is the reference for a developer
  stack: `hanzo up` runs k3s and `hanzo build` runs BuildKit, each inside a
  `hanzo-vm` microVM on macOS and Linux. Its pods share only that owner's guest
  kernel, and nothing in it runs on the host kernel.
- **shared-kernel runtime** — a runtime whose workloads' system calls reach the
  host kernel. `runc` is the only one that can be enabled (§R5); no other is an
  option anywhere.

### R2. The allowlist

1. The allowlist is one setting per platform, `runtimeClasses`: an ordered list
   of RuntimeClass names for the nodes of one host OS family. The admission
   policy, the sandbox launcher, the operator and the CLI read it from one place.
   The microVM is always provided by the host OS's native hypervisor.

   | Platform | Native hypervisor | Default `runtimeClasses` | `hanzo-vm` backend |
   |---|---|---|---|
   | Linux arm64 | KVM | `kata-fc` | `vm-linux`, its own KVM VMM |
   | Linux x86_64 | KVM | `kata-fc` | `vm-ch`, cloud-hypervisor |
   | macOS, Apple Silicon | Apple Virtualization.framework | `hanzo-vm` | `vm-darwin` |
   | Windows | Windows hypervisor (Hyper-V, Windows Hypervisor Platform) | `hanzo-vm` | none |

   `kata-fc` selects the Firecracker VMM; Kata Containers also provides Cloud
   Hypervisor and Dragonball VMMs, each a further class added under item 4. A
   list entry is conformant on a platform only once its class passes the contract
   test of §R8 item 4 there. The `hanzo-vm` entries are not conformant yet:
   `hanzoai/vm` has no containerd shim or RuntimeClass, `vm-linux` and
   `vm-darwin` implement no pause or snapshot call (§R3), and there is no Windows backend. A
   Windows host cannot be conformant until one exists and passes.
2. Every workload MUST set `runtimeClassName` to a member of the list. A pod with
   an empty or absent `runtimeClassName` MUST be rejected. Nothing defaults it:
   no mutating webhook, no chart default, no admission rule fills it in. The
   launcher writes the class into the pod spec it builds; when a lease names
   none, it writes the first member of the list. A caller may request a class
   from the list, and the answer names the class it got.
3. Every class on the list MUST declare `overhead` for the guest and a
   `scheduling` node selector that matches only nodes whose native hypervisor is
   available. A node without it runs no workload.
4. A class is added to the list for a platform only when it passes the contract
   test of §R8 item 4 on that platform. The list is changed in the deployment
   repository by a SuperAdmin-reviewed change.
5. Admission covers Pods, ephemeral containers, and Deployments, StatefulSets,
   DaemonSets, ReplicaSets, Jobs and CronJobs, on create and update, with
   `failurePolicy: Fail`.

### R3. The runtime contract

A runtime class implements the same operations with the same meaning. The
implementation behind the class is not part of the contract.

| Operation | Requirement |
|---|---|
| start | Boot the guest from an image and a shape (vCPUs, memory, disk) and return when the guest agent answers the first command. |
| stop | Terminate the guest, release its memory and devices, and discard the writable disk unless a checkpoint was requested. Idempotent. |
| pause, resume | Freeze the guest's vCPUs with memory preserved; a paused guest uses no CPU. Resume continues the guest from the same state. |
| snapshot, restore | Write guest memory and device state to a snapshot taken while paused, and boot from it. A snapshot is sealed by a Cipher the caller supplies (HIP-1342 §3) before it leaves the node, and a restore refuses one that fails authentication. A restore under a different VMM build or CPU architecture MUST fail with an error that names both. |
| policy | Per tenant, enforced on the host side of the boundary: network egress allowlist (default none), mounts (read-only by default), secrets as placeholders substituted by a host-side proxy, CPU, memory and disk caps, lifetime. |
| measurement | Report one SHA-384 extend-only register over the kernel, its command line, the root image and the shape, so the same inputs give the same digest on every host (`hanzo-vm measure`). |

Each microVM's VMM process runs as an unprivileged user in its own mount, PID
and network namespace, under cgroup limits and a seccomp filter that admits only
the system calls the VMM needs (the Firecracker jailer is the reference). On
macOS the VMM process is sandboxed and holds the virtualization entitlement and
no other; a Windows backend states and tests its equivalent. The guest carries no
ServiceAccount token and no host credential.

**A Disk.** A Disk (HIP-1342) reaches a microVM as a directory the host serves.
The guest receives no store credential, no Disk key and no privilege to mount.
An `fsync`, `fdatasync`, `msync` with `MS_SYNC` or `syncfs` in the guest returns
only after the Disk's daemon has acknowledged the corresponding sync (HIP-1342
§8). A Disk is attached read-write to at most one microVM at a time, under the
Round its caller holds. To suspend, the caller stops the writers, delivers the
acknowledged writes to the host mount, and detaches the Disk (HIP-1342 §6, §8);
to resume, it attaches the Disk at a higher Round and then restores. The
restored guest's filesystem is re-attached and is never carried in the snapshot.

**Confinement independent of the harness.** An agent harness requests effects; it
does not grant its own authority. A shell command, a native browser or computer
action, an MCP call and a generated program pass the same independently enforced
capability boundary. Scoped mounts, process, system call and resource limits,
explicit egress, credential grants, revocation and audit are enforced outside
model-controlled code. Secret scrubbing and policy instructions are defence in
depth and are not isolation. If the confinement runtime is unavailable the
effect is refused. Supervision of a first-party backend does not make that
backend process a sandbox.

**What each backend supports today.** Read from `hanzoai/vm` at commit
`e3ad22d`; paths are under `crates/`. Nothing in this table was run for this
HIP; the measurements of §R9 exercise it.

| Capability | Linux x86_64: `vm-ch` (cloud-hypervisor) | Linux arm64: `vm-linux` (own KVM VMM) | macOS: `vm-darwin` (Virtualization.framework) | Windows |
|---|---|---|---|---|
| Guest booted | Linux | Linux arm64 | Linux arm64 (`VZLinuxBootLoader`, `bootloader.rs`); no macOS guest | none |
| start, stop | `vm-ch/src/vm.rs` | `vm-linux/src/vm.rs` | `vm-darwin/src/vm.rs` | none |
| pause, resume | implemented: `pause()`, `resume()` call cloud-hypervisor `vm.pause`, `vm.resume` (`vm.rs`) | not implemented: `can_pause()`, `can_resume()` return `false` (`vm.rs`) | query only: `can_pause()`, `can_resume()` read `canPause`, `canResume`, and `VmState` maps Paused, Pausing, Resuming (`vm.rs`); no call pauses or resumes | none |
| memory snapshot, restore | implemented: `snapshot(dir)` pauses and writes memory and device state, leaving the guest paused; `restore(dir)` returns it paused (`vm.rs`) | none | none | none |
| disk checkpoint | `hanzo-vm checkpoint` clones the root disk or saves a chunk index (`vm-cli/src/checkpoint.rs`); disk only, on every backend | same | same | none |
| virtio-fs | one `virtiofsd` per shared directory (`vm.rs`) | in-process FUSE passthrough, minimal operations (`kvm/virtio_fs.rs`) | `VZVirtioFileSystemDevice` (`directory_sharing.rs`) | none |
| vsock | hybrid vsock socket (`vm.rs`) | vhost-vsock (`kvm/devices.rs`, `vm.rs`) | socket device (`vm.rs`) | none |
| memory balloon | none: placeholder (`memory_balloon.rs`) | none: placeholder (`memory_balloon.rs`) | `VZVirtioTraditionalMemoryBalloon` (`memory.rs`) | none |
| measurement | `vm-measure`, through `hanzo-vm measure`, on every backend | same | same | none |

`vm-cli`, `vm-sdk`, `vm-proto` and `vm` call none of pause, resume, snapshot or
restore, so no command, SDK method or protocol frame reaches them today.
`hanzoai/vm` has no containerd shim, so `hanzo-vm` is not yet a RuntimeClass.
Attestation (`attest`) asks `/dev/sev-guest` or `/dev/tdx_guest` and answers
`"platform": "none"` where neither exists.

### R4. Host features

1. A workload MUST NOT use `hostPath` volumes, `hostNetwork`, `hostPID`,
   `hostIPC`, `hostPort`, `privileged: true`, a mounted container runtime socket
   (docker, containerd, CRI-O), a host device, or a GPU resource claim.
2. The exception is a namespace with a SuperAdmin approval (HIP-0118 §8), and
   only for the features that approval names. System components that cannot run
   in a microVM, such as the CNI and node agents, are approved namespaces like
   any other.
3. Static pods bypass admission. The kubelet's static pod path MUST be empty on
   every node, and the live audit (§R8) reads the container runtime directly, not
   only the Kubernetes API.

### R5. Enabling runc, and the warning

1. `runc` is the only shared-kernel runtime that can be enabled. It is not on the
   allowlist, and a class that is not on the allowlist is rejected unless this
   section enables it. No approval permits any other shared-kernel runtime, and
   admission rejects every class but `runc` that is not on the allowlist.
2. `runc` is enabled for a namespace, never for a cluster, and takes two keys:
   the namespace's approval permits `runc` (HIP-0118 §8), and the pod names
   `runtimeClassName: runc`. Neither alone is enough, and an empty
   `runtimeClassName` stays rejected in an approved namespace.
3. **The warning.** Every surface that offers, requests, approves or denies
   `runc` shows this text, unchanged:

   > Enabling runc runs this workload on the host kernel. A container escape gives the workload control of the node and every tenant on it. Enable it only for system components that cannot run in a microVM, in a namespace approved by a SuperAdmin.

   The surfaces are the CLI help, the console confirmation, the SuperAdmin
   approval, the admission denial message and the public docs. They quote this
   block and do not reword it.
4. Every enabling emits an audit event: the actor's IAM subject and org, the
   namespace, the workload, the permitted features, the reason and the approver.

### R6. Host processes, CI and runners

1. The only host processes are `hanzod` (HIP-1414 §1.1), the node's kubelet and
   container runtime, the microVM shim and VMM, the native hypervisor's own
   services, `sshd` and the operating system. Every other service is a pod on a
   microVM class.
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
   pool, no runner in the `admin` org, no platform-wide service principal. Usage
   and billing attribute to the owner. A runner is ephemeral, holds no long-lived
   credential, and shares no container daemon with another job (HIP-0134, shared
   build fabric). Runner labels are HIP-0036 §3; the build trigger is HIP-1230.

### R7. Inference and GPUs

Inference runs inside `hanzod` (HIP-1414 §1.1), a host process under §R6. It is
not a microVM workload, and no physical GPU or other host device is passed
through into a pod or a microVM. The paravirtual graphics device
Virtualization.framework gives a macOS guest is a hypervisor device, not
passthrough. A workload that needs a model calls `hanzod` or `api.hanzo.ai`.

### R8. Conformance

Three independent checks (items 1 to 3) report non-microVM workloads, and a
failure of any one blocks a change. The contract test (item 4) gates the
allowlist.

1. **Admission.** A ValidatingAdmissionPolicy enforces §R2, §R4, §R5 and
   HIP-0118 §8. Its denial message for `runc` is the warning of §R5.
2. **Manifest lint.** The deployment repository's CI renders every manifest,
   chart and kustomization and applies the same rules to the rendered output, so
   a chart default cannot supply what admission would reject.
3. **Live audit.** A scheduled audit lists every container on every node through
   the container runtime and the Kubernetes API, and reports each workload with
   no class or a class not on the allowlist, each host feature in use, each
   approval outside the register, and each process on a node outside §R6. A
   non-zero count raises an alert.
4. **Contract test.** For each platform and class, a test exercises every
   operation of §R3, the Disk rules, and the VMM confinement, including direct
   shell escape attempts, inherited descriptors, subprocesses, cross-tenant
   access, and denied network and credential use. Two of its checks: write and
   `fsync` 100 times in the guest, kill the Disk's daemon with SIGKILL the
   instant the last `fsync` returns, remount, and find every acknowledged write
   (three consecutive passes); alter one byte of a stored snapshot and see the
   restore refuse it. A class enters the list for that platform on a pass; a
   platform is conformant once a class on its list has passed.

### R9. Measured

The verdict between `kata-fc` and `hanzo-vm` is a measurement. This section holds
the method and the results; a cell is `—` until it is measured.

**Platforms.** Linux arm64 (KVM); Linux x86_64 (KVM); macOS on Apple Silicon
(Apple Virtualization.framework); Windows (the native hypervisor), a baseline
and a gap. On each platform an implementation runs on that platform's native
hypervisor. Where an implementation has no backend there the cell reads `n/a`:
`kata-fc` has none on macOS or Windows, and `hanzo-vm` has none on Windows today.
The Windows table carries a third column, a Linux guest on Hyper-V, as the
baseline the missing backend is measured against.

**Method.**

1. One machine per platform. Record the CPU model, cores, memory, storage device,
   host OS and kernel, VMM version, guest kernel and the root image's
   measurement digest. Both implementations boot the same guest kernel
   configuration and root image, with the same shape: 2 vCPUs, 1 GiB memory,
   8 GiB disk.
2. Each metric runs 10 warm-up iterations, then 100 measured ones. Report the
   median, p95 and p99. Times come from the host's monotonic clock.
3. Metrics:
   - **Cold boot to first command** — the start request to the first byte of
     `echo ok` on the host, with the host page cache cold and warm.
   - **Snapshot restore** — the restore request to the first command answered,
     from a snapshot of a guest that has run the filesystem workload.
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
     IOPS and p99 latency.
4. Each result carries the command that produced it, the harness commit and the
   date. Raw samples are published with the table.

**Verdict rule.** On a platform with more than one implementation, one is
preferred when its median cold boot and median snapshot restore are lower, and
its idle memory, density and filesystem results are each better than or within
10% of the other's. The preferred implementation is placed first in
`runtimeClasses` for that platform. On macOS and Windows only `hanzo-vm` can have
a backend, so it is the list.

**Results.**

Linux arm64 (KVM)

| Metric | Unit | kata-fc | hanzo-vm |
|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — |
| Cold boot to first command, warm cache | ms | — | — |
| Snapshot restore | ms | — | — |
| Pause / resume | ms | — | — |
| Idle memory | MiB | — | — |
| Density | microVMs | — | — |
| Filesystem workload | MiB/s, IOPS | — | — |

Linux x86_64 (KVM)

| Metric | Unit | kata-fc | hanzo-vm |
|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — |
| Cold boot to first command, warm cache | ms | — | — |
| Snapshot restore | ms | — | — |
| Pause / resume | ms | — | — |
| Idle memory | MiB | — | — |
| Density | microVMs | — | — |
| Filesystem workload | MiB/s, IOPS | — | — |

macOS, Apple Silicon (Virtualization.framework)

| Metric | Unit | kata-fc | hanzo-vm |
|---|---|---|---|
| Cold boot to first command, cold cache | ms | n/a | — |
| Cold boot to first command, warm cache | ms | n/a | — |
| Snapshot restore | ms | n/a | — |
| Pause / resume | ms | n/a | — |
| Idle memory | MiB | n/a | — |
| Density | microVMs | n/a | — |
| Filesystem workload | MiB/s, IOPS | n/a | — |

Windows (native hypervisor): baseline and gap

| Metric | Unit | kata-fc | hanzo-vm | Linux guest on Hyper-V |
|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | n/a | n/a | — |
| Cold boot to first command, warm cache | ms | n/a | n/a | — |
| Snapshot restore | ms | n/a | n/a | — |
| Pause / resume | ms | n/a | n/a | — |
| Idle memory | MiB | n/a | n/a | — |
| Density | microVMs | n/a | n/a | — |
| Filesystem workload | MiB/s, IOPS | n/a | n/a | — |

### R10. Migration

1. Install the microVM classes on every node and pass the contract test (§R8
   item 4).
2. Run the live audit in report mode. Every workload it reports either moves to
   a class on the list or gets an approval with a reason (HIP-0118 §8).
3. Enable the admission policy with `failurePolicy: Fail`, then make the manifest
   lint a required check.
4. Remove runner processes, units, binaries and credentials from every host, and
   re-register runners per owner (§R6).
5. Remove every RuntimeClass object that is not on a platform's list, except
   `runc` where an approval permits it.

## Rationale

One primitive with a class row, instead of per-product runtimes, is the whole
design: every fact a sandbox must get right — tenant file, pod addressing,
lease, credential ceiling, reaper — is written once and inherited by function
invokes, code exec and coding runs alike, where three subsystems were three
places to get one of them half-right. The closed `classes` table exists because
its predecessor — three tables in two files — let a new class be half-added
silently: missing from the TTL map it was reaped before its caller finished
reading the reply (`apps/sandbox/sandbox.go:92-101`).

The runtime rule sits in this HIP, beside the primitive it isolates, so the
allowlist, the contract and the warning change together and there is one place to
read what may run where. It has one way to run a workload, a microVM on the host
OS's native hypervisor, and one way to leave it, the enable path of §R5; a second
shared-kernel option would be a second way, so there is none. The `kata-fc`
versus `hanzo-vm` choice is a measurement (§R9): the contract of §R3 is what both
must pass, and the allowlist is where the winner goes first.

## Security Considerations

This capability's job is running hostile code, so the attacker is assumed to be
inside the pod, which is inside a microVM guest and not on the host kernel
(§R2). What the wrong implementation hands them: a platform credential
(closed by the exchange ceiling — the acting client cannot mint for reserved
orgs, so even an operator's lease starts unprivileged); another tenant's pod (a
stale IP in a row — closed by name-only addressing; a recycled name — closed by
UID preconditions on delete); or the cluster itself (a sweep with a hurried
selector once deleted kube-system DaemonSet pods, which is why the
namespace+label bound is a type no call site can construct half of). The
per-org file plus the org column is the read boundary; the missing
ServiceAccount token is what makes the pod's inside worth less than its
outside.

## References

- HIP-0026 — Identity and Access Management
- HIP-0106 — The Hanzo Plugin Contract
- HIP-0036 — CI/CD Build System Standard
- HIP-0118 — SuperAdmin & Tenant Isolation Model (§8, host access approval)
- HIP-0134 — One Process, One Socket, One Identity
- HIP-0139 — Capability
- HIP-1172 — Compute: Machines You Rent or Link
- HIP-1230 — Platform: The Container Plane
- HIP-1342 — Disk: A Filesystem on an Object Store
- HIP-1414 — Hanzo OS: Reproducible Native and Web Runtime
- HIP-1475 — Opt-In Compute Sharing
- RFC 8693 — OAuth 2.0 Token Exchange

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
