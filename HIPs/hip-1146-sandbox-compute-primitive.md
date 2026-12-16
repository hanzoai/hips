---
hip: 1146
title: Sandbox — A Lease on Isolated Compute
author: Hanzo AI
type: Standards Track
category: Infrastructure
capability: sandbox
status: Draft
implementation-go: partial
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
trios — the terminal is a WebSocket PTY and the screen a live display, streams no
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
§R2: `kata-fc` by default on Linux, and `kata-clh` for a sandbox that holds a
volume or a Disk lease. The launcher writes the class into the pod spec; an
empty class is refused, never defaulted. A caller may request a class from the
allowlist and the answer names the class it got. `runc` is selectable only in a
namespace a SuperAdmin has approved (§R5). Sections R1 to R10 below are the
runtime rule for every workload on the platform, not only sandboxes.

### Implementation status

This HIP is Draft because the runtime rule is not yet in force. What exists and
what does not:

- Built: the `/v1/sandbox` primitive in `hanzoai/cloud` `apps/sandbox`: the
  per-org store, leases, the exec channel, the reaper and the credential
  exchange.
- Not built: the launcher (`apps/sandbox/runtime.go`) defaults to the `visor`
  class, which is gVisor and shares the host kernel. It does not write `kata-fc`
  and does not refuse an empty class.
- Not built: a class named for a VMM is not yet run by that VMM. Kata derives its
  configuration from the name its shim was started as, and the installed shim is
  one symlink with no `KATA_CONF_FILE`, so `kata-fc` resolves to QEMU. Each class
  needs its own shim wrapper that sets the configuration for its VMM (§R2).
- Not built: enforcement. The admission policy, the manifest lint, the node
  installer and the live audit (§R8) are a change under review in the deployment
  repository and are applied to no cluster.
- Not built: the operator controller that removes expired approvals (HIP-0118
  §8), the API server's mapping of an IAM token to `hanzo:superadmin`, and the
  runc warning on the CLI and console surfaces (§R5).
- Not built: a RuntimeClass for `hanzo-vm`; `hanzoai/vm` has no containerd shim.
- Not measured: every cell of §R9.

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
(Apache-2.0) is the imported client; the Kata runtime (Apache-2.0) with its
Firecracker and Cloud Hypervisor VMMs is the microVM isolation boundary the pod
spec selects by RuntimeClass, run by the cluster, embedded by nothing here. The
native `hanzo-vm` (Apache-2.0) is the developer runtime and no cluster class.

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
- **single-owner guest node** — a Kubernetes node that is itself a guest of
  exactly one owner. `hanzo up` runs k3s and `hanzo build` runs BuildKit, each
  inside a `hanzo-vm` microVM on macOS and Linux. Its pods share only that
  owner's guest kernel, and nothing in it runs on the host kernel.
- **shared-kernel runtime** — a runtime whose workloads' system calls reach the
  host kernel. `runc` is the only one that can be enabled (§R5); no other is an
  option anywhere.

A single-owner guest node is exempt from §R2, §R4 and §R5 inside the guest: the
microVM is the boundary, and the one owner is the only party it separates the
host from. The exemption ends the moment the guest schedules a workload of a
second owner; that node is a node of this section like any other. The exemption
covers the guest's interior only: the VMM process that runs the guest is a host
process, one of those §R6 names.

### R2. The allowlist

1. The allowlist is one setting per platform, `runtimeClasses`: an ordered list
   of RuntimeClass names for the nodes of one host OS family, each with the
   handler it is pinned to (item 2). The admission policy, the sandbox launcher,
   the operator and the CLI read it from one place. The microVM is always
   provided by the host OS's native hypervisor.

   | Platform | Native hypervisor | `runtimeClasses` | Developer guest (`hanzo-vm`, not on any list) |
   |---|---|---|---|
   | Linux x86_64 | KVM | `kata-fc`, `kata-clh` | `vm-ch`, cloud-hypervisor |
   | Linux arm64 | KVM | `kata-fc`, `kata-clh` | `vm-linux`, its own KVM VMM |
   | macOS, Apple Silicon | Apple Virtualization.framework | none | `vm-darwin` |
   | Windows | Windows hypervisor (Hyper-V, Windows Hypervisor Platform) | none | none |

   Two classes are on the Linux lists, each a Kata runtime-rs class that selects
   one VMM:

   | Class | VMM | Serves a host directory to the guest | Runs |
   |---|---|---|---|
   | `kata-fc` | Firecracker | no: Firecracker has no virtio-fs | ephemeral CI, builds and sandboxes: every workload that holds no volume and no Disk |
   | `kata-clh` | Cloud Hypervisor | yes: virtio-fs | every workload that holds a volume or a Disk lease (§R3) |

   Kata's Dragonball VMM joins the list as a further class only after §R9
   measures it against these two. A class is conformant on a platform only once
   it passes the contract test of §R8 item 4 there, and that test establishes
   which VMM the class started, not what the class is called.

   `hanzo-vm` is the developer runtime: `hanzo up` and `hanzo build` boot it on a
   laptop with no cluster. It is not on any list. `hanzoai/vm` has no containerd
   shim or RuntimeClass, so it is not a cluster class; `vm-linux` and
   `vm-darwin` implement no pause or snapshot call (§R3); and there is no
   Windows backend. It enters a platform's list only with a shim and a pass of
   §R8 item 4 on that platform.

   **Fail closed.** A platform with no conformant class runs no workload. macOS
   and Windows have none today, so a macOS or Windows host runs no workload of the
   platform, and a Linux node whose classes have not yet passed runs none either.
   There is no default runtime to fall back to.
2. A class name is not a control. A RuntimeClass object is accepted only when its
   name is on the list and its `handler` is the one the list pins to that name:
   handler `kata-fc`, which containerd resolves to the Kata shim whose
   configuration names Firecracker, and handler `kata-clh`, whose configuration
   names Cloud Hypervisor. Creating, updating or deleting a RuntimeClass is
   admission-controlled and permitted only to a SuperAdmin and to the operator
   applying a list entry. The live audit (§R8 item 3) compares each sandbox's
   class with the shim and the VMM process actually running for it.
3. Every workload MUST set `runtimeClassName` to a member of the list. A pod with
   an empty or absent `runtimeClassName` MUST be rejected. Nothing defaults it:
   no mutating webhook, no chart default, no admission rule fills it in. A
   workload that mounts a host-served directory (a Disk, a volume-backed
   PersistentVolumeClaim, a virtio-fs share) MUST name a class that serves one
   (`kata-clh`); admission rejects that mount under `kata-fc`, and no volume is
   ever replaced by memory the guest discards. The launcher writes the class into
   the pod spec it builds; when a lease names none and holds no volume or Disk it
   writes `kata-fc`, and when it holds one it writes `kata-clh`. A caller may
   request a class from the list, and the answer names the class it got.
4. Every class on the list MUST declare `overhead` for the guest and a
   `scheduling` node selector that matches only nodes whose native hypervisor is
   available. A node without it runs no workload.
5. A class is added to the list for a platform only when it passes the contract
   test of §R8 item 4 on that platform. The list is changed in the deployment
   repository by a SuperAdmin-reviewed change.
6. Admission covers Pods, ephemeral containers, and Deployments, StatefulSets,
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

**A Disk.** A Disk (HIP-1342) reaches a microVM as a directory the host serves,
so a Disk lease runs on a class that serves one: `kata-clh`, over virtio-fs.
`kata-fc` has no shared filesystem, and a Disk is never attached to a `kata-fc`
guest (§R2 item 3). The guest receives no store credential, no Disk key and no
privilege to mount.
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
   `hostIPC`, `hostPort`, `privileged: true`, `allowPrivilegeEscalation`, added
   capabilities, a mounted container runtime socket (docker, containerd, CRI-O),
   a host device, or a GPU or other accelerator resource (§R7).
2. The exception is a namespace with a SuperAdmin approval (HIP-0118 §8), and
   only for what the approval names. System components that cannot run in a
   microVM, such as the CNI and node agents, are approved namespaces like any
   other. An approval is bound four ways, and admission enforces each:
   - **ServiceAccounts.** It names the ServiceAccounts, by name, that may use it.
     A pod running as any other ServiceAccount in the namespace, `default`
     included, gets no host feature and no `runc`: it is a microVM workload like
     any other.
   - **Features.** It names features from this closed list and no other:
     `hostNetwork`, `hostPID`, `hostIPC`, `hostPort`, `hostPath`, `hostDevice`,
     `privileged`, `allowPrivilegeEscalation`, `capabilities`. A container
     runtime socket and a GPU or other accelerator are not on it, so no approval
     permits either.
   - **hostPath prefixes.** `hostPath` is permitted only with the absolute path
     prefixes the approval names, and a volume's path, after removing `.` and
     `..` segments, must equal or sit under one of them. A prefix is refused if
     it equals, contains or sits under an entry of the deny-list below.
   - **Subresources.** In an approved namespace admission rejects
     `pods/exec`, `pods/attach`, `pods/portforward` and ephemeral containers for
     every subject. A shell into a pod that holds a host feature is the takeover
     the approval exists to exclude.
3. **The hostPath deny-list** is fixed by this HIP and changed only by amending
   it. No approval permits an entry:
   - container runtime sockets and runtime state: `/run/containerd`,
     `/var/run/containerd`, `/run/crio`, `/var/run/crio`, `/run/docker.sock`,
     `/var/run/docker.sock`, `/run/k3s`, `/var/lib/containerd`, `/var/lib/docker`;
   - `/proc`, because `/proc/<pid>/root` is the root filesystem of that process;
   - the kubelet's directories, `/var/lib/kubelet` and `/etc/kubernetes`, except
     that the approval of a CSI node plugin may permit
     `/var/lib/kubelet/plugins`, `/var/lib/kubelet/plugins_registry` and
     `/var/lib/kubelet/pods`;
   - the k3s server's manifests and auto-deploy directory,
     `/var/lib/rancher/k3s/server/manifests`, whose files are applied to the
     cluster as its administrator, and the static pod path,
     `/var/lib/rancher/k3s/agent/pod-manifests`;
   - `/var/lib/rancher` and `/etc/rancher`, which hold the server token and the
     cluster's kubeconfigs.

   Because a prefix that contains an entry is refused, `/`, `/etc`, `/run`, `/var`
   and `/var/lib` are refused too.
4. Static pods bypass admission. The kubelet's static pod path MUST be empty on
   every node, and the live audit (§R8) reads the container runtime directly, not
   only the Kubernetes API.

### R5. Enabling runc, and the warning

1. `runc` is the only shared-kernel runtime that can be enabled. It is not on the
   allowlist, and a class that is not on the allowlist is rejected unless this
   section enables it. No approval permits any other shared-kernel runtime, and
   admission rejects every class but `runc` that is not on the allowlist.
2. `runc` is enabled for a namespace, never for a cluster, and takes three keys:
   the namespace's approval permits `runc` (HIP-0118 §8), the pod runs as a
   ServiceAccount that approval names (§R4 item 2), and the pod names
   `runtimeClassName: runc`. No one key is enough, and an empty
   `runtimeClassName` stays rejected in an approved namespace.
3. **The warning.** Every surface that offers, requests, approves or denies
   `runc` shows this text, unchanged:

   > Enabling runc runs this workload on the host kernel. A container escape gives the workload control of the node and every tenant on it. Enable it only for system components that cannot run in a microVM, in a namespace approved by a SuperAdmin.

   The surfaces are the CLI help, the console confirmation, the SuperAdmin
   approval, the admission denial message and the public docs. They quote this
   block and do not reword it.
4. **Expiry.** An approval ends at the time in its `expires` annotation, and it
   lasts at most 30 days from the day it is given; a longer one is rejected when
   it is written. Admission rejects the create or update of any workload in a
   namespace whose `expires` has passed, is absent or does not parse, comparing it
   with the API server's clock. The operator removing the label is housekeeping
   and is not the control. The live audit evicts every workload still running in
   such a namespace and raises an alert. A renewal is a new approval with its own
   reason.
5. Every enabling emits an audit event: the actor's IAM subject and org, the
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
   pool, no pool two owners draw from, no runner in the `admin` org, no
   platform-wide service principal. Usage and billing attribute to the owner. A
   runner is an ephemeral microVM started for that owner's job and gone with it;
   it holds no long-lived credential and shares no container daemon with another
   job (HIP-0134, shared build fabric). Runner labels are HIP-0036 §3; the build
   trigger is HIP-1230.

### R7. Inference and GPUs

Inference runs inside `hanzod` (HIP-1414 §1.1), a host process under §R6, on the
node's GPUs. It is not a microVM workload. GPU access is one thing: a `hanzod`
engine. A workload that needs a model calls `hanzod` or `api.hanzo.ai`; a job
that needs GPU compute, a CUDA test or a benchmark, is served by an engine, not
by a device in its guest.

No pod and no microVM is given a GPU or any other accelerator: not a resource
claim (`nvidia.com/gpu`, `amd.com/gpu`), not a device node (`/dev/nvidia*`,
`/dev/dri`, `/dev/kfd`), not a device-plugin allocation, not a `hostDevice` or
`hostPath` onto one. No approval permits it (§R4 item 2), and admission rejects
it in an approved namespace as it does anywhere else. Device passthrough into a
microVM, such as VFIO, is unspecified and unbuilt. Putting a GPU in a guest needs
its own HIP and a pass of §R8 item 4 first. The paravirtual graphics device
Virtualization.framework gives a macOS guest is a hypervisor device, not
passthrough.

### R8. Conformance

Three independent checks (items 1 to 3) report non-microVM workloads, and a
failure of any one blocks a change. The contract test (item 4) gates the
allowlist.

1. **Admission.** A ValidatingAdmissionPolicy enforces §R2, §R4, §R5 and
   HIP-0118 §8. It covers the RuntimeClass objects (name and pinned handler,
   §R2 item 2) and every write of an approval's label and annotations. Its denial
   message for `runc` is the warning of §R5.
2. **Manifest lint.** The deployment repository's CI renders every manifest,
   chart and kustomization and applies the same rules to the rendered output, so
   a chart default cannot supply what admission would reject.
3. **Live audit.** A scheduled audit lists every container on every node through
   the container runtime and the Kubernetes API, and reports each workload with
   no class or a class not on the allowlist, each host feature in use, each
   approval outside the register, and each process on a node outside §R6. For
   each sandbox it also reads the shim and the VMM process actually running and
   reports one that is not the shim and VMM its class is pinned to. It evicts the
   workloads of an expired approval (§R5 item 4). A non-zero count raises an
   alert.
4. **Contract test.** For each platform and class, a test exercises every
   operation of §R3, the Disk rules where the class serves a host directory, and
   the VMM confinement, including direct shell escape attempts, inherited
   descriptors, subprocesses, cross-tenant access, and denied network and
   credential use. It reads which VMM actually started, from the VMM process on
   the node and the shim's configuration, and fails a class whose VMM is not the
   one the allowlist names for it, whatever the class is called. On a class that
   serves no host directory it checks that a Disk or volume mount is refused.
   Two of its checks, on `kata-clh`: write and `fsync` 100 times in the guest,
   kill the Disk's daemon with SIGKILL the instant the last `fsync` returns,
   remount, and find every acknowledged write (three consecutive passes); alter
   one byte of a stored snapshot and see the restore refuse it. A class enters the
   list for that platform on a pass; a platform is conformant once a class on its
   list has passed.

### R9. Measured

Which VMM serves which class is a measurement. On Linux the candidates are
`kata-fc`, `kata-clh` and Kata's Dragonball VMM; on macOS and Windows, `hanzo-vm`.
This section holds the method and the results; a cell is `—` until it is
measured.

**Platforms.** Linux arm64 (KVM); Linux x86_64 (KVM); macOS on Apple Silicon
(Apple Virtualization.framework); Windows (the native hypervisor), a baseline
and a gap. On each platform an implementation runs on that platform's native
hypervisor. Where an implementation has no backend there the cell reads `n/a`:
the Kata VMMs have none on macOS or Windows, and `hanzo-vm` has none on Windows
today. The Windows table carries a column for a Linux guest on Hyper-V, as the
baseline the missing backend is measured against. `hanzo-vm` is not measured on
Linux: it has no cluster shim and is the developer runtime (§R2 item 1).

**Method.**

1. One machine per platform. Record the CPU model, cores, memory, storage device,
   host OS and kernel, VMM version, guest kernel and the root image's
   measurement digest. Every implementation boots the same guest kernel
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
     IOPS and p99 latency. A class that serves no host directory (`kata-fc`) is
     measured on the root disk only; its shared-directory cell reads `n/a`.
4. Each result carries the command that produced it, the harness commit and the
   date. Raw samples are published with the table.

**Verdict rule.** On Linux, `kata-fc` serves workloads that hold no host directory
and `kata-clh` serves those that do (§R2 item 1). Dragonball joins the list, as a
further class or in place of one, only when for that role its median cold boot
and median snapshot restore are lower than the incumbent's, its idle memory,
density and filesystem results are each better than or within 10% of it, and it
passes §R8 item 4. On macOS and Windows only `hanzo-vm` can have a backend, so it
is the list once it has a shim and passes.

**Results.**

Linux arm64 (KVM)

| Metric | Unit | kata-fc | kata-clh | Dragonball |
|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — | — |
| Cold boot to first command, warm cache | ms | — | — | — |
| Snapshot restore | ms | — | — | — |
| Pause / resume | ms | — | — | — |
| Idle memory | MiB | — | — | — |
| Density | microVMs | — | — | — |
| Filesystem workload | MiB/s, IOPS | — | — | — |

Linux x86_64 (KVM)

| Metric | Unit | kata-fc | kata-clh | Dragonball |
|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — | — |
| Cold boot to first command, warm cache | ms | — | — | — |
| Snapshot restore | ms | — | — | — |
| Pause / resume | ms | — | — | — |
| Idle memory | MiB | — | — | — |
| Density | microVMs | — | — | — |
| Filesystem workload | MiB/s, IOPS | — | — | — |

macOS, Apple Silicon (Virtualization.framework)

| Metric | Unit | Kata VMMs | hanzo-vm |
|---|---|---|---|
| Cold boot to first command, cold cache | ms | n/a | — |
| Cold boot to first command, warm cache | ms | n/a | — |
| Snapshot restore | ms | n/a | — |
| Pause / resume | ms | n/a | — |
| Idle memory | MiB | n/a | — |
| Density | microVMs | n/a | — |
| Filesystem workload | MiB/s, IOPS | n/a | — |

Windows (native hypervisor): baseline and gap

| Metric | Unit | Kata VMMs | hanzo-vm | Linux guest on Hyper-V |
|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | n/a | n/a | — |
| Cold boot to first command, warm cache | ms | n/a | n/a | — |
| Snapshot restore | ms | n/a | n/a | — |
| Pause / resume | ms | n/a | n/a | — |
| Idle memory | MiB | n/a | n/a | — |
| Density | microVMs | n/a | n/a | — |
| Filesystem workload | MiB/s, IOPS | n/a | n/a | — |

### R10. Migration

1. Install the microVM classes on every node, each behind its own shim wrapper
   that sets its VMM's configuration, and pass the contract test (§R8 item 4).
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
shared-kernel option would be a second way, so there is none. Two Linux classes
exist because one VMM cannot serve both jobs: Firecracker has no shared
filesystem, so it runs everything that holds no volume; Cloud
Hypervisor serves a host directory over virtio-fs, so it runs everything that
does. Which VMM serves which class is a measurement (§R9): the contract of §R3 is
what every one must pass, and the allowlist is where a winner goes.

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

The shared-kernel exception is the other attack surface. An approved namespace
holds host features, so what an approval binds is what keeps a pod in it from
becoming the node: the ServiceAccounts that may use it, a closed list of
features, the `hostPath` prefixes against a fixed deny-list, no exec, attach,
port-forward or ephemeral container, a term of at most 30 days that admission
itself enforces, and a writer who is a SuperAdmin identified by the API server's
own token mapping (§R4, §R5, HIP-0118 §8). A class name alone proves nothing: the
RuntimeClass handler is pinned and the audit reads the VMM that runs (§R2 item 2,
§R8).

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
