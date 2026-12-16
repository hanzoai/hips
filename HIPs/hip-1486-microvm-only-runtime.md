---
hip: 1486
title: MicroVM-Only Runtime — No Workload Runs on the Host Kernel
author: Hanzo AI
type: Standards Track
category: Security
status: Draft
created: 2026-12-16
requires: HIP-0118, HIP-1146, HIP-1343, HIP-1414
---

# HIP-1486: MicroVM-Only Runtime — No Workload Runs on the Host Kernel

## Abstract

Every workload on a Hanzo node runs inside a hardware-virtualized microVM that
the host operating system's native hypervisor provides: KVM on Linux, Apple
Virtualization.framework on macOS, the Windows hypervisor on Windows. The control
is the Kubernetes RuntimeClass: one allowlist per platform names the microVM
classes, and a pod that names another class, or none, is rejected. On Linux
`kata-fc` (Kata Containers on the Firecracker VMM) is the default class.
`hanzo-vm` (`hanzoai/vm`), the native microVM, is the second implementation on
Linux and the implementation on macOS and Windows, behind the same contract.

Host features (`hostPath`, `hostNetwork`, `hostPID`, `privileged`, the container
runtime socket) are forbidden outside namespaces a SuperAdmin has approved.
Shared-kernel runtimes (`runc`, `runsc`, `visor`) are not on the allowlist; a
user can enable one only by an explicit, audited action, after reading the
warning in §6. The only host processes are `hanzod` and the node's OS services;
CI never runs on a host.

The admission policy, the manifest lint and the live audit that enforce this live
in `hanzoai/universe`; the reconciler lives in `hanzoai/operator`; the launcher
that writes the class into a sandbox's pod is `hanzoai/cloud` `apps/sandbox`
(HIP-1146); the native microVM is `hanzoai/vm`.

## Motivation

A container is a process on the host kernel. Every system call a workload makes
reaches the kernel the node, the kubelet and every other tenant also use, so one
kernel vulnerability reachable from one workload is reachable from all of them,
and the node holds the credentials of every tenant on it. Hanzo runs other
people's code — sandboxes, functions, builds, CI jobs, agents — so the host
kernel would be the only wall between tenants.

Two defaults make that the outcome unless something prevents it. An empty
`runtimeClassName` is valid Kubernetes and selects the node's default runtime,
which is `runc`. And any runtime installed on a node is selectable by anyone who
can create a pod. A microVM moves the wall to the hypervisor interface and the
VMM's small device model.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted
as in RFC 2119.

### 1. Scope and vocabulary

This HIP applies to every Kubernetes node that runs Hanzo workloads: clusters
Hanzo operates, clusters on Hanzo OS (HIP-1414), and machines linked to the mesh
(HIP-1475).

- **microVM** — a guest kernel under a hypervisor with hardware virtualization,
  with its own memory and a minimal virtual device set. The isolation unit.
- **sandbox** — a hosted lease of a microVM with policy (HIP-1146).
- **machine** — a host that runs microVMs (HIP-1172).
- **workload** — any pod, sandbox, runner, build, function or agent run that the
  platform or a tenant starts.
- **guest** — what runs on a microVM's own kernel. A guest belongs to one owner.
  A guest that runs its own Kubernetes node is the reference for a developer
  stack: `hanzo up` runs k3s and `hanzo build` runs BuildKit, each inside a
  `hanzo-vm` microVM on macOS and Linux. Its pods share only that owner's guest
  kernel, and nothing in it runs on the host kernel.
- **shared-kernel runtime** — any runtime whose workloads' system calls reach the
  host kernel, directly or through a user-space kernel: `runc`, `crun`, `runsc`,
  `visor`.

### 2. The allowlist

1. The allowlist is one setting per platform, `runtimeClasses`: an ordered list
   of RuntimeClass names for the nodes of one host OS family. The admission
   policy, the sandbox launcher, the operator and the CLI read it from one place.
   The microVM is always provided by the host OS's native hypervisor.

   | Platform | Native hypervisor | Default `runtimeClasses` | `hanzo-vm` backend today |
   |---|---|---|---|
   | Linux arm64 | KVM | `kata-fc` | KVM: shipped |
   | Linux x86_64 | KVM | `kata-fc` | cloud-hypervisor on KVM: shipped |
   | macOS, Apple Silicon | Apple Virtualization.framework | `hanzo-vm` | Linux arm64 guests: shipped; macOS guests: none |
   | Windows | Windows hypervisor (Hyper-V, Windows Hypervisor Platform) | `hanzo-vm` | none |

   `kata-fc` selects the Firecracker VMM; Kata Containers also provides Cloud
   Hypervisor and Dragonball VMMs, each a further class added under item 4. A
   list entry is conformant on a platform only once its class passes the contract
   test of §9 item 4 there. The macOS and Windows entries are not conformant yet:
   `hanzo-vm` has no Windows backend, and a Windows host cannot be conformant
   until one exists and passes.
2. Every workload MUST set `runtimeClassName` to a member of the list. A pod with
   an empty or absent `runtimeClassName` MUST be rejected. Nothing defaults it:
   no mutating webhook, no chart default, no admission rule fills it in. The
   launcher writes the class into the pod spec it builds; when the request names
   none it writes the first member of the list.
3. Every class on the list MUST declare `overhead` for the guest and a
   `scheduling` node selector that matches only nodes whose native hypervisor is
   available. A node without it runs no workload.
4. A class is added to the list for a platform only when it passes the contract
   test of §9 item 4 on that platform. The list is changed in the deployment repository
   by a SuperAdmin-reviewed change.
5. Admission covers Pods, ephemeral containers, and Deployments, StatefulSets,
   DaemonSets, ReplicaSets, Jobs and CronJobs, on create and update, with
   `failurePolicy: Fail`.

### 3. The runtime contract

A runtime class implements the same operations with the same meaning. The
implementation behind the class is not part of the contract.

| Operation | Requirement |
|---|---|
| start | Boot the guest from an image and a shape (vCPUs, memory, disk) and return when the guest agent answers the first command. |
| stop | Terminate the guest, release its memory and devices, and discard the writable disk unless a checkpoint was requested. Idempotent. |
| pause, resume | Freeze the guest's vCPUs with memory preserved; a paused guest uses no CPU. Resume continues the guest from the same state. |
| snapshot, restore | Write guest memory and disk to a snapshot and boot from it. A restore under a different VMM build or CPU architecture MUST fail with an error that names both (HIP-1343 §4). A snapshot is sealed before it leaves the node. |
| policy | Per tenant, enforced on the host side of the boundary: network egress allowlist (default none), mounts (read-only by default), secrets as placeholders substituted by a host-side proxy, CPU, memory and disk caps, lifetime. |
| measurement | Report one SHA-384 extend-only register over the kernel, its command line, the root image and the shape, so the same inputs give the same digest on every host (`hanzo-vm measure`). |

Each microVM's VMM process runs as an unprivileged user in its own mount, PID
and network namespace, under cgroup limits and a seccomp filter that admits only
the system calls the VMM needs (the Firecracker jailer is the reference). On
macOS the VMM process is sandboxed and holds the virtualization entitlement and
no other; a Windows backend states and tests its equivalent. The guest carries no
ServiceAccount token and no host credential.

### 4. Host features

1. A workload MUST NOT use `hostPath` volumes, `hostNetwork`, `hostPID`,
   `hostIPC`, `hostPort`, `privileged: true`, a mounted container runtime socket
   (docker, containerd, CRI-O), a host device, or a GPU resource claim.
2. The exception is a namespace with a SuperAdmin approval (§5), and only for the
   features that approval names. System components that cannot run in a microVM,
   such as the CNI and node agents, are approved namespaces like any other.
3. Static pods bypass admission. The kubelet's static pod path MUST be empty on
   every node, and the live audit (§9) reads the container runtime directly, not
   only the Kubernetes API.

### 5. Approval

1. An approver is a SuperAdmin: an identity whose IAM `owner` claim equals the
   reserved `admin` org (HIP-0118 §3). An org admin (`isAdmin`) is not an
   approver, and nobody approves their own request.
2. An approval is recorded on the namespace:

   | Key | Value |
   |---|---|
   | label `hanzo.ai/host-runtime` | `approved` |
   | annotation `hanzo.ai/host-runtime-permits` | comma-separated runtime class names and feature names the approval allows |
   | annotation `hanzo.ai/host-runtime-reason` | why the workload cannot run in a microVM |
   | annotation `hanzo.ai/host-runtime-approver` | the approver's IAM name |
   | annotation `hanzo.ai/host-runtime-expires` | an RFC 3339 time |

3. Admission MUST reject any create, update or delete of these keys except by a
   SuperAdmin identity, or by the operator applying a register entry (item 4).
   The namespace's own owner and org admins are rejected.
4. Every approval is an entry in the approvals register in the deployment
   repository, with the same fields. An entry takes effect when it is merged
   with a SuperAdmin's approval, and the operator applies it to the namespace.
   The live audit reports an approved namespace that is not in the register, and
   a register entry whose namespace is not labelled. The operator removes the
   label when the approval expires.
5. A permit is per runtime class and per feature, never blanket. Admission allows
   a pod in an approved namespace only the classes and features its namespace
   permits, and an empty `runtimeClassName` stays rejected there too.

### 6. Shared-kernel runtimes and the warning

1. `runc`, `runsc` and `visor` are shared-kernel runtimes, and none is on the
   allowlist. Any other class is treated the same way until it is added to the
   list (§2 item 4).
2. A shared-kernel runtime is enabled for a namespace, never for a cluster. It
   takes two keys: the namespace's approval permits the class (§5), and the pod
   names the class in `runtimeClassName`. Neither alone is enough.
3. **The warning.** Every surface that offers, requests, approves or denies a
   shared-kernel runtime shows this text, unchanged:

   > Enabling runc runs this workload on the host kernel. A container escape gives the workload control of the node and every tenant on it. Enable it only for system components that cannot run in a microVM, in a namespace approved by a SuperAdmin.

   For another shared-kernel class, only the class name changes: `runc` is
   replaced by that class's name, such as `runsc` or `visor`. The surfaces are
   the CLI help, the console confirmation, the SuperAdmin approval, the
   admission denial message and the public docs. They quote this block and do
   not reword it.
4. Every enabling emits an audit event: the actor's IAM subject and org, the
   namespace, the workload, the class, the permitted features, the reason and the
   approver.

### 7. Host processes, CI and runners

1. The only host processes are `hanzod` (HIP-1414 §1.1), the node's kubelet and
   container runtime, the microVM shim and VMM, the native hypervisor's own
   services, `sshd` and the operating system. Every other service is a pod on a
   microVM class.
2. CI MUST NOT run on a host. No runner process, runner unit, runner binary or
   runner credential exists on a machine outside a microVM. A CI job is a
   workload under §2.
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

### 8. Inference and GPUs

Inference runs inside `hanzod` (HIP-1414 §1.1), a host process under §7. It is
not a microVM workload, and no physical GPU or other host device is passed
through into a pod or a microVM. The paravirtual graphics device
Virtualization.framework gives a macOS guest is a hypervisor device, not
passthrough. A workload that needs a model calls `hanzod` or `api.hanzo.ai`.

### 9. Conformance

Three independent checks (items 1 to 3) report non-microVM workloads, and a
failure of any one blocks a change. The contract test (item 4) gates the
allowlist.

1. **Admission.** A ValidatingAdmissionPolicy enforces §2, §4, §5 and §6. Its
   denial message for a shared-kernel class is the warning of §6.
2. **Manifest lint.** The deployment repository's CI renders every manifest, chart
   and kustomization and applies the same rules to the rendered output, so a
   chart default cannot supply what admission would reject.
3. **Live audit.** A scheduled audit lists every container on every node through
   the container runtime and the Kubernetes API, and reports each workload with
   no class or a class not on the allowlist, each host feature in use, each
   approval outside the register, and each process on a node outside §7. A
   non-zero count raises an alert.
4. **Contract test.** For each platform and class, a test exercises every
   operation of §3 and checks the VMM confinement of §3. A class enters the list
   for that platform on a pass.

### 10. Measured

The verdict between `kata-fc` and `hanzo-vm` is a measurement. This section holds
the method and the results; a cell is `—` until it is measured.

**Platforms.** Linux arm64 (KVM); Linux x86_64 (KVM); macOS on Apple Silicon
(Apple Virtualization.framework); Windows (the native hypervisor), a baseline
and a gap. On each platform an implementation runs on that platform's native
hypervisor. Where an implementation has no backend there the cell reads `n/a`:
`kata-fc` has none on macOS or Windows, and `hanzo-vm` has none on Windows today.
The Windows tables carry a third column, a Linux guest on Hyper-V, as the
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
a backend, so it is the list. A platform is conformant once a class on its list
passes §9 item 4.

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

### 11. Migration

1. Install the microVM classes on every node and pass the contract test (§9 item 4).
2. Run the live audit in report mode. Every workload it reports either moves to
   a class on the list or gets an approval with a reason (§5).
3. Enable the admission policy with `failurePolicy: Fail`, then make the manifest
   lint a required check.
4. Remove runner processes, units, binaries and credentials from every host, and
   re-register runners per owner (§7).
5. Remove the RuntimeClass objects of shared-kernel runtimes that no approval
   permits.

Where another HIP names `runc`, `runsc` or `visor` as an acceptable boundary, or
describes one runner serving several orgs, this HIP governs.

## Rationale

*MicroVM, not a hardened container.* seccomp profiles, user namespaces and a
user-space kernel such as gVisor shrink the system call surface but leave the
workload on the host kernel, so a flaw in the host kernel or in the user-space
kernel is an escape (HIP-1343, Security Considerations). A microVM puts a
hypervisor and a small VMM device model in that position. The cost is a guest
kernel's memory per workload, lower density, and no GPU passthrough.

*One list, two implementations.* The contract (§3) lets `kata-fc` and `hanzo-vm`
be measured against each other and swapped by changing one setting. Committing to
one VMM before the measurement would put the verdict in the spec; §10 keeps it
in the data.

*Reject, never default.* A defaulted class is a silent hole, and a rejected pod
is a visible error the author fixes. A default also hides which class a workload
ran under.

*SuperAdmin approval.* An org admin is self-service and tenant-scoped
(HIP-0118). Host access is a platform privilege, so the approver is the platform
scope, and the requester is never the approver.

## Security Considerations

**The threat is a shared-kernel escape.** Code running in a workload reaches the
host kernel, becomes root on the node, and reads every tenant's mounts and
tokens and the kubelet's credentials. The microVM boundary means the same code
also needs a hypervisor or VMM flaw.

**VMM attack surface.** The guest reaches the VMM through its virtual devices
(network, block, vsock, shared directory). §3 confines each VMM process so that
a VMM flaw yields an unprivileged, seccomp-filtered process in its own
namespaces, not the node. Shared directories are read-only by default and limited
to a declared path; never the host root, a runtime socket or a device node. The
host treats everything from the guest, including the guest agent's replies, as
untrusted input.

**Co-tenancy.** Two tenants' microVMs share CPU cores and caches. Nodes MUST run
the host kernel's microarchitectural mitigations, and a node that serves more
than one tenant SHOULD disable SMT or schedule so two tenants never share a
physical core.

**Credentials and snapshots.** A guest holds no ServiceAccount token and no store
credential. A snapshot holds whatever the guest's memory held, so it is sealed
before it leaves the node and an unsealed or altered one is refused on restore
(HIP-1343 §4).

**GPU and device passthrough** exposes device DMA and firmware to the guest, and
isolation depends on the device. It is excluded (§8): inference stays inside
`hanzod`.

**Approval abuse.** A label on a namespace is the largest blast radius in this
design, so only a SuperAdmin or the operator applying a SuperAdmin-approved
entry may set it. Each approval names the features it permits, carries a reason
and an expiry, and has a register entry the audit compares against. A tenant who
can edit a namespace still cannot approve it.

**Fail closed.** Admission fails closed, so an unavailable policy engine blocks
workloads and does not admit them. The policy is installed before the first
workload on a new cluster. The audit reads the container runtime, so a workload
started outside the API (a static pod, a direct runtime call) is reported.

## References

- HIP-0036 — CI/CD Build System Standard
- HIP-0118 — SuperAdmin & Tenant Isolation Model
- HIP-0134 — One Process, One Socket, One Identity
- HIP-1146 — Sandbox: A Lease on Isolated Compute
- HIP-1172 — Compute: Machines You Rent or Link
- HIP-1230 — Platform: The Container Plane
- HIP-1343 — Visor: The Sandbox Runtime
- HIP-1414 — Hanzo OS: Reproducible Native and Web Runtime
- HIP-1475 — Opt-In Compute Sharing
- Kubernetes RuntimeClass and ValidatingAdmissionPolicy
- Kata Containers and Firecracker (Apache-2.0)
- `hanzoai/vm` — `hanzo-vm`, the native microVM
- RFC 2119 — Key words for use in RFCs

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
