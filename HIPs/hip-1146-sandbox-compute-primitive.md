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
end; the reaper (every minute) ends expired leases, sleeps sandboxes idle past an
hour on a class that declares pause or snapshot (§R3), and ends them on any other
class; its orphan sweep deletes by name+UID precondition only what carries the
sandbox label inside the bound namespace, aborting whole when any store is
unreadable.

### The runtime

Every sandbox pod sets `runtimeClassName` to a class on the microVM allowlist of
§R2: `kata-fc` by default on Linux, and `kata-clh` for a sandbox that holds a
volume or a Disk lease. The launcher writes the class into the pod spec; an
empty class is refused, never defaulted. A caller may request a class from the
allowlist and the answer names the class it got. `runc` is selectable only in a
namespace a SuperAdmin has approved (§R5). Sections R1 to R10 below are the
runtime rule for every workload on the platform, not only sandboxes.

### Implementation status

This HIP is Draft because the runtime rule is not yet in force. What exists, and
what is required and not yet built:

- Built: the `/v1/sandbox` primitive in `hanzoai/cloud` `apps/sandbox`: the
  per-org store, leases, the exec channel, the reaper and the credential
  exchange.
- Not built: a launcher that writes `kata-fc` or `kata-clh` into the pod spec,
  chooses between them by whether the lease holds a host-served directory, and
  refuses an empty class (§R2 item 3).
- Not built: a shim wrapper per class that sets the configuration of that class's
  VMM, so the VMM a class names is the VMM that runs (§R2 item 2).
- Not built: the enforcement of §R8: the admission policy, the expiry webhook,
  the manifest lint, the node installer and the live audit.
- Not built: the operator controller that removes expired approvals (HIP-0118
  §8), the API server's mapping of an IAM token to `hanzo:superadmin`, and the
  runc warning on the CLI and console surfaces (§R5).
- Not built: a containerd shim and RuntimeClass for `hanzo-vm`.
- Not built: PersistentVolumeClaims served by Disk leases, and with them the move
  of stateful workloads and the S3 CSI node plugin off the host (§R10 item 6).
  Enforcing admission (§R10 item 3) waits for that, and no time-boxed approval
  stands in for it.
- Not built: two-person creation of `admin`-org identities in IAM (§R4 item 2).
  The live audit detects a missing second SuperAdmin after the fact and does not
  prevent it.
- Not built: the contract test of §R8 item 4, for any class.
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
host from. The exemption holds only while the node's control plane has exactly
one IAM owner and the node is registered with no other owner's cluster, no fleet
(HIP-0121) and no share pool (HIP-1475). It ends before any second owner's
workload can be scheduled, not when one arrives: enabling sharing, attaching the
node to a fleet or joining it to another owner's cluster is refused until the node
has been rebuilt as a node of this section, with its classes installed and
passed. The exemption covers the guest's interior only: the VMM process that runs
the guest is a host process, one of those §R6 names.

### R2. The allowlist

1. The allowlist is one setting per platform, `runtimeClasses`: an ordered list
   of entries for the nodes of one host OS family. An entry is a record in the
   deployment repository, and it pins the chain from name to hypervisor: the
   RuntimeClass name, the containerd `handler` it resolves to, the VMM that
   handler's configuration names, whether the class serves a host directory, and
   which optional operations of §R3 it declares. The admission policy, the sandbox
   launcher, the operator, the audit and the contract test read the entries from
   one place. The list is a preference order: a lease takes the first entry that
   suits it and is available, and falls back only to another entry of the list,
   never to a class outside it. The microVM is always provided by the host OS's
   native hypervisor.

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

   Kata's Dragonball VMM, or any other candidate, joins the list as a further
   class only after §R9 measures it against these two. A class is conformant on a platform only once
   it passes the contract test of §R8 item 4 there, and that test establishes
   which VMM the class started, not what the class is called.

   `hanzo-vm` is the developer runtime: `hanzo up` and `hanzo build` boot it on a
   laptop with no cluster. It is not on any list, because `hanzoai/vm` has no
   containerd shim or RuntimeClass, and it has no Windows backend. It enters a
   platform's list only with a shim and a pass of §R8 item 4 on that platform.

   **Fail closed.** A platform with no conformant class runs no workload. macOS
   and Windows have none today, so a macOS or Windows host runs no workload of the
   platform, and a Linux node whose classes have not yet passed runs none either.
   There is no default runtime to fall back to.
2. A class name is not a control. A RuntimeClass object is accepted only when its
   name is on the list and its `handler` is the one that entry pins to that name:
   handler `kata-fc`, which containerd resolves to the Kata shim whose
   configuration names Firecracker, and handler `kata-clh`, whose configuration
   names Cloud Hypervisor. Every such configuration sets
   `privileged_without_host_devices = true` (§R4 item 5). Creating, updating or deleting a RuntimeClass is
   admission-controlled and permitted only to a SuperAdmin and to the operator
   applying a list entry. The live audit (§R8 item 3) compares each sandbox's
   class with the shim and the VMM process actually running for it.
3. Every workload MUST set `runtimeClassName` to a member of the list. A pod with
   an empty or absent `runtimeClassName` MUST be rejected. Nothing defaults it:
   no mutating webhook, no chart default, no admission rule fills it in. A
   host-served directory is one the host serves into the guest over a shared
   filesystem: a Disk lease, a `hostPath`, a virtio-fs share. A PersistentVolumeClaim
   for a microVM is a Disk lease (§R3): the directory `hanzod` serves into the guest.
   No CSI node plugin and no local-path provisioner runs on a host (§R4 item 6).
   ConfigMap, Secret, downward API,
   projected and `emptyDir` volumes are not: the guest holds their content in its
   own memory and disk and discards it with the guest, so they run on `kata-fc`.
   A workload that mounts a host-served directory MUST name a class that serves
   one (`kata-clh`); admission rejects that mount under `kata-fc`, and no volume
   is ever replaced by memory the guest discards. The launcher writes the class
   into the pod spec it builds: for a lease that holds no host-served directory
   the first entry of the list, `kata-fc`, and for one that holds one the first
   entry that serves a directory, `kata-clh`; when that entry is unavailable it
   takes the next entry that suits, and when none does it refuses the lease. A
   caller may request a class from the list, and the answer names the class it
   got.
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

A runtime class implements every mandatory operation with the same meaning and
declares in its allowlist entry (§R2 item 1) which optional operations it
implements. The implementation behind the class is not part of the contract.

**Mandatory**

| Operation | Requirement |
|---|---|
| start | Boot the guest from an image and a shape (vCPUs, memory, disk) and return when the guest agent answers the first command. |
| stop | Terminate the guest, release its memory and devices, and discard the writable disk unless a checkpoint was requested. Idempotent. |
| isolation | One guest per pod sandbox, with its own kernel and memory. Concurrent guests cannot reach each other's vsock, agent channel or memory. A guest is handed no host device node, a privileged container included (§R4 item 5). |
| policy | Per tenant, enforced on the host side of the boundary: network egress allowlist (default none), mounts (read-only by default), secrets as placeholders substituted by a host-side proxy, CPU, memory and disk caps, lifetime. |
| boot record | Report what booted, read from the host side: the VMM binary and its configuration, the guest kernel and its command line, the root image digest, and the shape. |

**Optional, declared per class**

| Operation | Requirement |
|---|---|
| pause, resume | Freeze the guest's vCPUs with memory preserved; a paused guest uses no CPU. Resume continues the guest from the same state. |
| snapshot, restore | Write guest memory and device state to a snapshot taken while paused, and boot from it. A snapshot is sealed by a Cipher the caller supplies (HIP-1342 §3) before it leaves the node, and a restore refuses one that fails authentication. A restore under a different VMM build or CPU architecture MUST fail with an error that names both. |
| measurement register | Report one SHA-384 extend-only register over the kernel, its command line, the root image and the shape, so the same inputs give the same digest on every host (`hanzo-vm measure`). |

A class refuses an optional operation it does not declare, with an error that
names the operation as unsupported; nothing emulates it. Sandbox sleep and
resume, the reaper's idle sleep, need pause or snapshot: the launcher offers them
only on a class that declares one, and on any other class it ends an idle sandbox.
Kata exposes none of the optional operations through the container runtime
interface, so `kata-fc` and `kata-clh` declare none of them.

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
Round its caller holds. On a class that declares snapshot, to suspend, the caller
stops the writers, delivers the acknowledged writes to the host mount, and
detaches the Disk (HIP-1342 §6, §8); to resume, it attaches the Disk at a higher
Round and then restores. The restored guest's filesystem is re-attached and is
never carried in the snapshot.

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
   `hostIPC`, `hostPort`, a host device, a mounted container runtime socket
   (docker, containerd, CRI-O), or a GPU or other accelerator resource (§R7); and,
   on `runc`, `privileged: true`, `allowPrivilegeEscalation` or added
   capabilities.
2. The exception is a namespace with a SuperAdmin approval (HIP-0118 §8), and
   only for what the approval names. System components that cannot run in a
   microVM, such as the CNI and node agents, are approved namespaces like any
   other. An approval is two records, and admission enforces each:
   - **Host access** (label `hanzo.ai/host-runtime`). It names `runc` and any of
     the features `hostNetwork`, `hostPort` and `hostPath`.
   - **Root** (label `hanzo.ai/host-runtime-root`). It names any of the features
     `privileged`, `allowPrivilegeEscalation`, `capabilities`, `hostPID`,
     `hostIPC` and `hostDevice`. A pod with one of these is the node's root
     whatever else the approval says, and no `hostPath` deny-list bounds it. So it
     is its own approval, gated like `runc` (§R5), with its own reason and expiry,
     the warning of §R5 item 3 shown first, and the nodes it covers in
     `hanzo.ai/host-runtime-root-nodes`. A root feature in a namespace without the
     root record is rejected, and neither record grants the other's features.

   Both records are bound by these rules, and each has a named checker:
   - **Approver.** The `-approver` annotation of a record equals the IAM subject
     of the identity that wrote it, and the root record's writer differs from the
     host-access record's. Admission checks both against the request's user. The
     `admin` org itself is two-person: creating an `admin`-org identity needs two
     SuperAdmins, IAM's audit log records both, and the live audit reports an
     `admin`-org identity with no second SuperAdmin on record.
   - **ServiceAccounts.** The record names the ServiceAccounts, by name, that may
     use it. A pod running as any other ServiceAccount in the namespace, `default`
     included, gets no host feature and no `runc`: it is a microVM workload like
     any other. Admission checks it.
   - **Features.** From the two lists above and no other. A container runtime
     socket and a GPU or other accelerator are on neither, so no approval permits
     either. Admission checks it.
   - **Writers.** Only a SuperAdmin and the operator may create, update or patch
     a Pod, Deployment, StatefulSet, DaemonSet, ReplicaSet, Job or CronJob, a
     ConfigMap, a Secret, a ServiceAccount, Role or RoleBinding, or create
     `serviceaccounts/token`, in an approved namespace, and RBAC grants no one else
     those verbs. The one exception is the built-in controllers, whose
     ServiceAccounts in `kube-system` are `deployment-controller`,
     `replicaset-controller`, `statefulset-controller`, `daemon-set-controller`,
     `job-controller` and `cronjob-controller`: each may create the object it
     owns (a ReplicaSet, a Pod, or a Job) only with a controller ownerReference to
     a workload object that exists in that namespace with that UID and that the
     record's `-permits` annotation names; the register entry carries the same
     list. The webhook of §R5
     item 4 checks both. An approval is written only to a namespace that holds no
     workload outside that list, and the webhook checks that too. k3s's own
     controllers, `servicelb` and the helm controller, are not on this list and
     are disabled on every node; the live audit reads the server's flags. The
     namespace that runs the operator is under the same rule, whether or not it
     holds a host feature, because whoever can change the operator is the
     operator. The namespace's own owner and org admins are rejected like anyone
     else.
   - **Images.** The record pins every container image, init and ephemeral
     containers included, by digest (`name@sha256:...`). Admission rejects a pod
     with any image outside that list, and rejects a change to the `image`,
     `command` or `args` of a workload in the namespace by any subject but a
     SuperAdmin or the operator. A namespace that carries both records is held to
     the intersection of the two lists.
   - **Nodes, for the root record.** A pod with a root feature selects, by
     `nodeSelector` or required node affinity (the one a DaemonSet adds for its node
     included), only nodes named in `hanzo.ai/host-runtime-root-nodes`; admission
     checks it. Each named node must carry the label
     `hanzo.ai.node-restriction.kubernetes.io/accelerator=none`, which only the
     operator sets, from the node's own inventory, and a kubelet cannot write; the
     webhook of §R5 item 4 checks it when the record is written, and a node
     without the label is treated as holding an accelerator.
   - **Subresources.** In an approved namespace admission rejects `pods/exec`,
     `pods/attach`, `pods/portforward` and ephemeral containers for every
     subject. A shell into a pod that holds a host feature is the takeover the
     approval exists to exclude.
3. **hostPath.** A `hostPath` volume is read-only. The exception is a writable
   path the record names that no other pod can write. A volume's path equals a
   path the record names exactly, and its `type` is `Directory`: there is no
   subpath. A path the record names is refused if it equals, contains or sits
   under an entry of this deny-list, which is fixed by this HIP and changed only
   by amending it:
   - container runtime sockets and runtime state: `/run/containerd`,
     `/var/run/containerd`, `/run/crio`, `/var/run/crio`, `/run/docker.sock`,
     `/var/run/docker.sock`, `/run/k3s`, `/var/lib/containerd`, `/var/lib/docker`;
   - `/proc`, because `/proc/<pid>/root` is the root filesystem of that process;
     `/sys`; and `/dev`, which holds every device node;
   - the kubelet's directories, `/var/lib/kubelet` and `/etc/kubernetes`;
   - the k3s server's manifests and auto-deploy directory,
     `/var/lib/rancher/k3s/server/manifests`, whose files are applied to the
     cluster as its administrator, and the static pod path,
     `/var/lib/rancher/k3s/agent/pod-manifests`;
   - `/var/lib/rancher` and `/etc/rancher`, which hold the server token and the
     cluster's kubeconfigs;
   - the host's runtime, code and scheduled work: `/opt/kata`,
     `/etc/kata-containers`, `/etc/containerd`, `/usr`, `/etc/systemd`,
     `/etc/cron*` and `/boot`;
   - the home directories, `/root` and `/home`, which hold `hanzod`'s state
     directory, `~/.hanzo`: its binaries, licence and share policy.

   Because a path that contains an entry is refused, `/`, `/etc`, `/opt`, `/run`,
   `/var` and `/var/lib` are refused too. Admission checks the path and the type. It
   also rejects a PersistentVolume with a `hostPath` or `local` source for every
   subject: a volume is a Disk lease (item 6), and a PersistentVolume is
   cluster-scoped, outside every approval.
   The kubelet follows symlinks when it mounts a path, so each named path must be
   a directory owned by root, writable by no pod but the one a writable path is
   named for, and holding no symlink that leaves it. Admission cannot see the
   node's filesystem; the live audit (§R8 item 3) checks owner, mode and symlinks
   of each named path on every node.
4. Static pods bypass admission. The kubelet's static pod path MUST be empty on
   every node, and the live audit (§R8) reads the container runtime directly, not
   only the Kubernetes API.
5. **Privileged inside a guest.** On a class on the list, `privileged: true`,
   `allowPrivilegeEscalation` and added capabilities act on the guest kernel
   only. They are not host features, and BuildKit and Docker-in-Docker run so in
   any namespace. Every class on the list is configured with
   `privileged_without_host_devices = true`, so a privileged container in the
   guest is handed none of the host's device nodes, and the contract test (§R8
   item 4) checks it. On `runc` the same three are root features (item 2).
6. **No CSI node plugin runs on a host.** A node plugin mounts volumes in the
   kubelet's mount namespace on the host kernel, so it has no runtime class and
   no approval permits one. Volumes for a microVM are Disk leases (§R3), and the
   local-path provisioner is replaced by them. The S3 CSI node plugin has no
   runtime class until it is rebuilt as a lease; that is open (§R10).

### R5. Enabling runc, and the warning

1. `runc` is the only shared-kernel runtime that can be enabled. It is not on the
   allowlist, and a class that is not on the allowlist is rejected unless this
   section enables it. No approval permits any other shared-kernel runtime, and
   admission rejects every class but `runc` that is not on the allowlist.
2. `runc` is enabled for a namespace, never for a cluster, and takes four keys:
   the namespace's host-access record permits `runc` (HIP-0118 §8), the pod runs
   as a ServiceAccount that record names, every image of the pod is one the
   record pins by digest (§R4 item 2), and the pod names
   `runtimeClassName: runc`. No one key is enough, and an empty
   `runtimeClassName` stays rejected in an approved namespace.
3. **The warning.** Every surface that offers, requests, approves or denies
   `runc`, or a root feature, shows this text, unchanged:

   > Enabling runc runs this workload on the host kernel. A container escape gives the workload control of the node and every tenant on it. Enable it only for system components that cannot run in a microVM, in a namespace approved by a SuperAdmin.

   The surfaces are the CLI help, the console confirmation, the SuperAdmin
   approval, the admission denial message and the public docs. They quote this
   block and do not reword it.
4. **Expiry.** An approval ends at the time in its `expires` annotation, and it
   lasts at most 30 days from the day it is written; a renewal is a new approval
   with its own reason. A ValidatingAdmissionPolicy has no clock, so the clock is a
   validating webhook, `hanzo-host-approval`. `hanzod` (HIP-1414 §1.1) serves it on
   the loopback address of each control-plane node, and that node's API server
   calls it by URL. It is a host process under §R6, so it needs no pod network, no
   CNI and no scheduling, and the namespaces it gates cannot deadlock it. It
   matches every write of an approval's label and annotations and every create or
   update of a workload in a labelled namespace, and it compares with its own
   clock. It rejects an approval whose `expires` is more than 30 days ahead, an approval
   written to a namespace that holds a workload its `-permits` does not name, a
   root record that names a node without the accelerator label (§R4 item 2), a
   controller-created object without a matching owner (§R4 item 2), and a workload
   whose namespace's `expires` has passed, is absent or does not parse.
   Its `failurePolicy` is `Fail`: when it cannot answer, new approvals and new
   workloads in approved namespaces are rejected, and no namespace without an
   approval is affected. It does not gate the removal of an approval.
   - The live audit evicts every workload still running past `expires` in a
     non-system approval, and raises an alert.
   - An expired system approval, one the register marks `system` (the CNI and node
     agents), evicts nothing. The audit raises an alert and the webhook rejects
     writes in that namespace, as for any expired approval, until a SuperAdmin
     renews or removes it.
   - Break-glass: a SuperAdmin may delete the ValidatingWebhookConfiguration. The
     API server's audit log records the deletion under that SuperAdmin's subject,
     the live audit reports every interval in which it is absent, and the operator
     restores it from the deployment repository within 15 minutes.

   The operator removing the label is housekeeping and is not the control.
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
node's GPUs. It is not a microVM workload. `hanzod` runs platform-signed engines
and platform-signed models, and it runs no tenant-supplied code: tenant code on
the host kernel and the GPU driver is the host-kernel exposure §R1 rules out. A
workload that needs a model calls `hanzod` or `api.hanzo.ai`; a model call is a
request to an engine, not code run on it.

Tenant code that needs a GPU has no place to run: a CUDA kernel, a CUDA test, a
benchmark, a training script, or a function that loads a framework onto a GPU. It
has none until a device-passthrough HIP specifies a class that gives a guest a GPU
and passes §R8 item 4. That HIP does not exist, and the passthrough is unbuilt.

No pod and no microVM is given a GPU or any other accelerator: not a resource
claim (`nvidia.com/gpu`, `amd.com/gpu`), not a device node (`/dev/nvidia*`,
`/dev/dri`, `/dev/kfd`), not a device-plugin allocation, not a `hostDevice` or
`hostPath` onto one. No approval permits it. That includes the root approval:
`privileged`, `hostDevice` and a `/dev` mount hand a pod every device node of its
node, so a root approval covers only nodes that hold no accelerator (§R4 item 2),
and admission rejects it for a node that holds one. A node that holds an
accelerator therefore runs no root pod: its network plugin is embedded in the
host, a host process under §R6, and not a node-agent pod. The paravirtual graphics
device Virtualization.framework gives a macOS guest is a hypervisor device, not
passthrough.

### R8. Conformance

Three independent checks (items 1 to 3) report non-microVM workloads, and a
failure of any one blocks a change. The contract test (item 4) gates the
allowlist.

1. **Admission.** A ValidatingAdmissionPolicy enforces §R2, §R4, §R5 and
   HIP-0118 §8, except what needs a clock, which is the webhook of §R5 item 4. It
   covers the RuntimeClass objects (name and pinned handler, §R2 item 2),
   PersistentVolume objects (§R4 item 3) and every write of an approval's label
   and annotations. Its denial message for
   `runc` is the warning of §R5. The policy, its binding and the webhook
   configuration are edited only by a SuperAdmin, and each edit is an audit event.
2. **Manifest lint.** The deployment repository's CI renders every manifest,
   chart and kustomization and applies the same rules to the rendered output, so
   a chart default cannot supply what admission would reject.
3. **Live audit.** A scheduled audit lists every container on every node through
   the container runtime and the Kubernetes API, and reports each workload with
   no class or a class not on the allowlist, each host feature in use, each
   approval outside the register, and each process on a node outside §R6. For
   each sandbox it also reads the shim and the VMM process actually running and
   reports one that is not the shim and VMM its entry pins. It reports each grant
   of `impersonate`, and each admission policy, binding, webhook configuration or
   RuntimeClass that differs from the deployment repository. On every node it
   checks each `hostPath` path a record names for owner, mode and symlinks (§R4
   item 3), and that k3s runs with `servicelb` and the helm controller disabled
   (§R4 item 2). It reports an `admin`-org identity with no second SuperAdmin on record
   (§R4 item 2). It evicts the workloads of an expired non-system approval and
   alerts on an expired system one (§R5 item 4). A non-zero count raises an
   alert.
4. **Contract test.** For each platform and class, a test exercises every
   mandatory operation of §R3, each optional operation the class declares, the
   Disk rules where the class serves a host directory, and the VMM confinement,
   including direct shell escape attempts, inherited descriptors, subprocesses,
   cross-tenant access, and denied network and credential use. It starts several
   guests at once and checks that each pod sandbox has exactly one guest and that
   no guest can reach another's vsock or agent channel. It starts a privileged
   container and checks that the guest holds no host device node. It reads which
   VMM actually started, from the VMM process on the node and the shim's
   configuration, and fails a class whose VMM is not the one its entry names,
   whatever the class is called. It proves a separate kernel: the VMM process
   holds the KVM device, and the guest's kernel and boot id differ from the
   host's. On a class that serves no host directory it
   checks that a Disk or volume mount is refused, and on one that does not declare
   an optional operation it checks that the operation is refused as unsupported.
   Two of its checks, on `kata-clh`: write and `fsync` 100 times in the guest,
   kill the Disk's daemon with SIGKILL the instant the last `fsync` returns,
   remount, and find every acknowledged write (three consecutive passes). On a
   class that declares snapshot: alter one byte of a stored snapshot and see the
   restore refuse it. A class enters the list for that platform on a pass; a
   platform is conformant once a class on its list has passed.

### R9. Measured

Which VMM serves which class is a measurement. On Linux the candidates are
`kata-fc`, `kata-clh`, Kata's Dragonball VMM and `hanzo-vm`; on macOS and
Windows, `hanzo-vm`. This section holds the method and the results; a cell is `—`
until it is measured, and `n/a` where the class has no such operation.

**Platforms.** Linux arm64 (KVM); Linux x86_64 (KVM); macOS on Apple Silicon
(Apple Virtualization.framework); Windows (the native hypervisor), a baseline
and a gap. On each platform an implementation runs on that platform's native
hypervisor. Where an implementation has no backend there the cell reads `n/a`:
the Kata VMMs have none on macOS or Windows, and `hanzo-vm` has none on Windows
today. The Windows table carries a column for a Linux guest on Hyper-V, as the
baseline the missing backend is measured against. `hanzo-vm` is a candidate with
no cluster shim, and it is not qualified on any platform (§R2 item 1); its Linux
columns stay `—` until it has one.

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
and `kata-clh` serves those that do (§R2 item 1). Any candidate, Dragonball,
`hanzo-vm` or another, joins the list, as a further class or in place of one,
only when for that role its median cold boot is lower than the incumbent's, its
median snapshot restore is lower where both declare snapshot, its idle memory,
density and filesystem results are each better than or within 10% of it, and it
passes §R8 item 4. On macOS and Windows only `hanzo-vm` can have a backend, so it
is the list once it has a shim and passes.

**Results.**

Linux arm64 (KVM)

| Metric | Unit | kata-fc | kata-clh | Dragonball | hanzo-vm |
|---|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — | — | — |
| Cold boot to first command, warm cache | ms | — | — | — | — |
| Snapshot restore | ms | n/a | n/a | — | — |
| Pause / resume | ms | n/a | n/a | — | — |
| Idle memory | MiB | — | — | — | — |
| Density | microVMs | — | — | — | — |
| Filesystem workload | MiB/s, IOPS | — | — | — | — |

Linux x86_64 (KVM)

| Metric | Unit | kata-fc | kata-clh | Dragonball | hanzo-vm |
|---|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — | — | — |
| Cold boot to first command, warm cache | ms | — | — | — | — |
| Snapshot restore | ms | n/a | n/a | — | — |
| Pause / resume | ms | n/a | n/a | — | — |
| Idle memory | MiB | — | — | — | — |
| Density | microVMs | — | — | — | — |
| Filesystem workload | MiB/s, IOPS | — | — | — | — |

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
   Install the expiry webhook (§R5 item 4) on each control-plane node before any
   approval is written.
2. Run the live audit in report mode. Every workload it reports either moves to
   a class on the list or gets an approval with a reason (HIP-0118 §8), except the
   S3 CSI node plugin, which can have neither (§R4 item 6).
3. Enable the admission policy with `failurePolicy: Fail`, then make the manifest
   lint a required check. This step waits until the S3 CSI node plugin is rebuilt
   as a lease (item 6): the plugin has no approval, and none is time-boxed for it,
   so enforcing earlier would reject a running component.
4. Remove runner processes, units, binaries and credentials from every host, and
   re-register runners per owner (§R6).
5. Remove every RuntimeClass object that is not on a platform's list, except
   `runc` where an approval permits it.
6. Stateful workloads wait. A workload that holds a volume, the datastore tier of
   HIP-0401 (SQL, KV, S3) included, moves behind Disk leases that `hanzod`
   serves (§R3). Until that exists the audit reports it and it stays where it
   runs, and step 3 waits. The S3 CSI node plugin has no runtime class until it is
   rebuilt as a lease.

### Open items

- The webhook's serving certificate is not specified: its issuance, its rotation,
  the `caBundle` of the webhook configuration, and the Kubernetes credential
  `hanzod` uses to read objects.
- A managed or bring-your-own control plane (HIP-0121) cannot host the loopback
  webhook, so §R5 item 4 covers only clusters whose control plane the platform
  runs.
- A pod a controller creates is not compared with its owner's pod template. The
  ServiceAccount and image rules of §R4 item 2 bind it, and nothing else does.
- The source of the `accelerator=none` node label is not named, and the label is
  not re-checked after a node gains a GPU.
- The operator restores the webhook configuration within 15 minutes of a
  break-glass deletion (§R5 item 4). Pausing that restore while a SuperAdmin holds
  break-glass is not specified.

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
UID preconditions on delete); or the cluster itself (the namespace+label bound is a type no call site
can construct half of, and its constructor refuses `kube-system`, `default`,
`hanzo` and every `kube-*` namespace). The per-org file plus the org column is the read
boundary; the missing ServiceAccount token is what makes the pod's inside worth
less than its outside.

The shared-kernel exception is the other attack surface. An approved namespace
holds host features, so what an approval binds is what keeps a pod in it from
becoming the node: the ServiceAccounts that may use it, a closed list of
features, the only subjects who may write a workload there, the image digests,
read-only `hostPath` paths named exactly, against a fixed deny-list, no exec,
attach, port-forward or ephemeral container, and a term of at most 30 days. The
policy enforces everything but the term; the term is checked by the expiry
webhook, because a policy has no clock. `hanzod` serves it on each control-plane
node's loopback, so it needs no pod network, and it fails closed; an expired
system approval alerts and blocks writes but evicts nothing, and a SuperAdmin can
delete the webhook configuration, which is audited and restored (§R5 item 4).
Features that make a pod the node's root are a second approval by a second
SuperAdmin, on nodes with no accelerator, and the deny-list does not bound them.
A writer is a SuperAdmin identified by the API server's own token mapping, the
approver is the writer, and no subject holds `impersonate` (§R4 item 2, §R8 item
3, HIP-0118 §8). A class name alone proves nothing: the RuntimeClass handler is
pinned in the allowlist entry and the audit reads the VMM that runs (§R2 item 2,
§R8).

Tenant code that needs a GPU has no place to run, because the only host process
that touches a GPU is `hanzod`, which runs platform-signed engines and models
(§R7).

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
