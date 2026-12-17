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
reused. There is no pool: a sandbox is created for a lease and deleted at its
end; the reaper (every minute) ends expired leases and sleeps sandboxes idle
past an hour, and its orphan sweep deletes by name+UID precondition only what
carries the sandbox label inside the bound namespace, aborting whole when any
store is unreadable.

### The runtime

The target Linux launcher uses `kata-fc` only for qualified guest-local
scratch jobs. It selects `kata-clh` for host-served volumes, Disk leases and
the Zero Trust tunnel profile. Resolve an omitted API preference before
submission. Every Pod MUST carry the matching class. A caller cannot override
storage or network requirements. The host exception of §R5 is unavailable
through the sandbox API.

### Implementation status

**Draft.** These source observations do not establish what is running on a node.

- At `hanzoai/cloud@8cc7b59595`, `apps/sandbox/runtime.go` uses `kata-clh`
  for all leases and checks the RuntimeClass handler. Hold the split until
  §R8 passes. Verify the effective shim configuration and the VMM process.
  A class name alone cannot establish which hypervisor ran.
- Admission, renderer checks, installer, live audit, approval authentication
  and expiry enforcement require independent rollout evidence. No exception
  is granted by this HIP. Keep the IAM mapping disabled under HIP-0118 §8
  until the subject is verified.
- At `hanzoai/vm@154316a`, Linux exposes pause and resume over stdio.
  Linux x86_64 additionally exposes a local memory snapshot. The CLI disk
  checkpoint and `--persist` have no portable memory or device state.
  Both Linux storage backends reject NBD attachment at this revision.
  A local index may refer to host files, and S3 chunk archival alone
  cannot establish portable suspension. See §R3.
- `hanzo-vm` has no cluster RuntimeClass. The §R9 results remain unmeasured.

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
   | `kata-fc` | Firecracker | no: Firecracker has no virtio-fs | ephemeral jobs with guest-local scratch only |
   | `kata-clh` | Cloud Hypervisor | yes: virtio-fs | host-served volumes, PVCs, Disk leases and the Zero Trust tunnel profile (§R3) |

   Kata's Dragonball VMM joins the list as a further class only after §R9
   measures it against these two. A class is conformant on a platform only once
   it passes the contract test of §R8 item 4 there, and that test establishes
   which VMM the class started, not what the class is called.

   `hanzo-vm` is the developer runtime for `hanzo up` and `hanzo build`.
   Its platform APIs are listed in §R3.3. Cluster admission requires a
   containerd shim, a pinned RuntimeClass and a pass of §R8 on that platform.

   **Fail closed.** A platform with no conformant class runs no workload. macOS
   and Windows have none today, so a macOS or Windows host runs no workload of the
   platform, and a Linux node whose classes have not yet passed runs none either.
   There is no default runtime to fall back to.
2. Except for the explicitly authorized `runc` handler (§R5), accept a RuntimeClass only when its
   name is on the list and its `handler` matches the pinned VMM configuration.
   The `kata-fc` handler must launch Firecracker. The `kata-clh` handler
   must launch Cloud Hypervisor. The exception pins `runc` to handler `runc`. Creating, updating or deleting a RuntimeClass is
   restricted to an authorized writer under HIP-0118 §8. The operator can
   read the objects and report drift. It cannot change the list, RuntimeClass
   or approval. The live audit (§R8 item 3) compares each sandbox's
   class with the shim and the VMM process actually running for it.
3. Except under §R5, each workload MUST name a class on the list. A pod with
   an empty or absent `runtimeClassName` MUST be rejected. Nothing defaults it:
   no mutating webhook, no chart default, no admission rule fills it in. A
   workload that mounts a host-served directory (a Disk, a volume-backed
   PersistentVolumeClaim, a virtio-fs share) MUST name a class that serves one
   (`kata-clh`); admission rejects that mount under `kata-fc`, and no volume is
   ever replaced by memory the guest discards. The launcher writes the class into
   every new Pod and returns the resolved class. Validate retries, previously
   parked leases, replacements and attached clusters against the same rule.

   A bounded `emptyDir` qualifies as ephemeral only if the VMM provides
   guest-local writable storage without a host directory. Cloud scratch
   leases also require a tested `fsGroup` of 1000, a working size limit and
   clean teardown. Require `hanzo.ai/kata-fc-emptydir=true` on both the
   RuntimeClass selector and the verified node, alongside that node's
   `hanzo.ai/kata-fc=true`. A missing capability refuses placement. A PVC,
   persistent mount, anonymous persistent disk, host share or Zero Trust
   tunnel with a mounted identity always requires
   `kata-clh` and a verified `hanzo.ai/kata-clh=true` node. The controller
   MUST protect all conformance labels from unauthenticated or self-issued
   claims and revalidate the node before accepting a guest.
4. Every class on the list MUST declare `overhead` for the guest and a
   `scheduling` node selector that matches only nodes whose native hypervisor is
   available. A node without it runs no workload.
5. A class is added to the list for a platform only when it passes the contract
   test of §R8 item 4 on that platform. The list is changed in the deployment
   repository by a SuperAdmin-reviewed change.
6. Admission covers Pods, ephemeral containers, and Deployments, StatefulSets,
   DaemonSets, ReplicaSets, Jobs and CronJobs, on create and update, with
   `failurePolicy: Fail` at enforcement. The observation phase is defined in §R10.

### R3. The runtime contract

A class must meet the following contract for its advertised workload. Reject
unsupported operations explicitly. Every transition carries a lease generation
and idempotency key. A repeated request returns the prior outcome or reconciles
it before retry. Serialize conflicting operations. An old request cannot thaw
or destroy a successor. The VMM `stop` below belongs to API `end`.

| Operation | Completion boundary |
|---|---|
| start | Verified image, shape, class and policy, then a successful guest command under the intended identity. |
| stop | Fence new work, drain, durably Detach any Disk, stop the VM and reclaim memory, devices, mounts and scratch. Never delete a persistent Disk. A cleanup failure stays pending or failed. |
| pause | Park vCPUs in place. RAM remains charged and the lease remains live. No guest CPU runs. |
| resume | Continue the same paused guest only while its lease, owner, policy and any Disk Round remain continuously valid. Verify a command before reporting ready. |
| snapshot | Seal paused memory, device state and writable storage at one consistent cut. A disk-only reboot cannot satisfy this operation. |
| suspend | Publish a durable snapshot under §R3.1, then reclaim resources. Report publication and reclamation separately. |
| restore | Restore paused from the authorized generation, validate all bindings and fence prior writers before allowing guest execution. Report ready after a successful guest command. |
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

**Durable cut.** Use HIP-1482's single Quasar group to grant, revoke and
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

#### R3.3 Backend inventory

This inventory comes from `hanzoai/vm@154316a`. Paths are relative to
`crates/`. The table records source capabilities. §R9 requires measurements.

| Capability | Linux x86_64: `vm-ch` (cloud-hypervisor) | Linux arm64: `vm-linux` (own KVM VMM) | macOS: `vm-darwin` (Virtualization.framework) | Windows |
|---|---|---|---|---|
| Guest booted | Linux | Linux arm64 | Linux arm64 (`VZLinuxBootLoader`, `bootloader.rs`); no macOS guest | none |
| start, stop | `vm-ch/src/vm.rs` | `vm-linux/src/vm.rs` | `vm-darwin/src/vm.rs` | none |
| pause, resume | implemented: `pause()`, `resume()` call cloud-hypervisor `vm.pause`, `vm.resume` (`vm.rs`) | `pause()` and `resume()` call the KVM backend (`vm.rs`, `kvm/mod.rs`) | query only: `can_pause()`, `can_resume()` read `canPause`, `canResume`, and `VmState` maps Paused, Pausing, Resuming (`vm.rs`); no call pauses or resumes | none |
| memory snapshot, restore | implemented: `snapshot(dir)` pauses and writes memory and device state, leaving the guest paused; `restore(dir)` returns it paused (`vm.rs`) | none | none | none |
| disk checkpoint | `hanzo-vm checkpoint` clones the root disk or saves a chunk index (`vm-cli/src/checkpoint.rs`); disk only, on every backend | same | same | none |
| virtio-fs | one `virtiofsd` per shared directory (`vm.rs`) | in-process FUSE passthrough, minimal operations (`kvm/virtio_fs.rs`) | `VZVirtioFileSystemDevice` (`directory_sharing.rs`) | none |
| vsock | hybrid vsock socket (`vm.rs`) | vhost-vsock (`kvm/devices.rs`, `vm.rs`) | socket device (`vm.rs`) | none |
| memory balloon | none: placeholder (`memory_balloon.rs`) | none: placeholder (`memory_balloon.rs`) | `VZVirtioTraditionalMemoryBalloon` (`memory.rs`) | none |
| measurement | `vm-measure`, through `hanzo-vm measure`, on every backend | same | same | none |

The stdio RPC surface in `vm-cli/src/stdio.rs` reaches Linux pause and
resume through `vm/src/sandbox.rs`. The snapshot RPC is available on Linux
x86_64. The backend's local restore method has no corresponding stdio RPC.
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
     any other. Bind the ServiceAccount UID, controller and immutable
     workload template to the reviewed permit under HIP-0118 §8. Reject
     untrusted workloads selecting that account.
   - **Features.** It names features from this closed list and no other:
     `hostNetwork`, `hostPID`, `hostIPC`, `hostPort`, `hostPath`, `hostDevice`,
     `privileged`, `allowPrivilegeEscalation`, `capabilities`. A container
     runtime socket and a GPU or other accelerator are not on it, so no approval
     permits either.
   - **hostPath prefixes.** Admit only absolute canonical paths with
     segment-boundary matches. Reject traversal, alternate spellings,
     symlink redirection and unverified mounts. Resolve the actual path at
     mount time under the same policy. A prefix cannot contain, equal or
     descend from a denied entry.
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
   - the kubelet's directories, `/var/lib/kubelet` and `/etc/kubernetes`.
     A CSI plugin may use only its own reviewed plugin and registration
     endpoints under the kubelet directory. No permit covers the pods tree.
     A driver requiring broader access remains blocked.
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
5. Reject tenant Kata configuration annotations on Pods and templates,
   including the `io.katacontainers.` prefix. Configure the shim to forward
   no tenant overrides. Inspect init, regular and ephemeral containers.
   Require exact capabilities, ports, devices and paths within a permit.
   Treat privileged workloads as node-trusted. Keep them off tenant nodes.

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
4. **Expiry.** Apply HIP-0118 §8 on every admission using a trusted
   clock. Reject expired, malformed or absent evidence. The maximum term
   is 30 days from the original approval. Withdrawal also revokes access.
   Evict affected workloads and alert. Cleanup cannot extend approval.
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

1. **Admission.** Enforce §R2, §R4, §R5 and HIP-0118 §8. Protect both
   `namespaces` and `namespaces/status`, all runtime and approval fields
   and the applicable CONNECT subresources. Pair static policies with a
   trusted time-aware validator for expiry and verified account checks.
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
   reports one that is not the shim and VMM its class is pinned to. It evicts the
   workloads of an expired approval (§R5 item 4). A non-zero count raises an
   alert.
4. **Contract test.** Include item 5 for durable operations. For each platform and class, a test exercises every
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
5. **Recovery tests.** On isolated nodes exercise lost PUT and publication
   replies, failed guest sync, partial Detach, competing restores, takeover
   during upload, a stale Round, lease expiry while paused and a crash at
   each publication boundary. Repeat with a missing parent, altered chunk,
   invalid tag, truncated range, wrong tenant, incompatible VMM and lost node.
   Prove exactly one authorized writer, no acknowledged Disk write lost,
   no silent zero substitution, no guest execution on failed validation
   and no unbounded retries. Verify reclaim and read-back after restart.
   Use real native S3 for the durability tests in HIP-1342 §16.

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
   nearest-rank p50, p95 and p99. Times come from the host's monotonic clock.
   Keep failed samples and timeouts. Any failure prevents a passing result.
3. Metrics:
   - **Cold boot to first command** — the start request to the first byte of
     `echo ok` on the host, with the host page cache cold and warm.
   - **Stop and suspend** — measure API run cancellation separately from
     terminal VM stop. Time stop and durable suspend through resource reclaim.
     Also record sync, upload, publication, cleanup and eviction latency.
   - **Restore** — time to first successful command from the same sealed cut
     with verified local data and with an empty cache on native S3. Repeat
     on a compatible second host for portability. Report bytes and requests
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

**Offline receipt check.** Run `python3 scripts/microvm_lifecycle.py receipts.jsonl`
on each serial Linux/KVM cohort. The synthetic fixture in
`scripts/test-microvm-lifecycle.py` defines the fields. Record 110 iterations
each of `cold_start`, `warm_start`, `pause`, `resume`, `suspend`, `local_restore`,
`s3_restore` and terminal VMM `stop`. Pair restored images by digest. Use
independent teardowns and unchanged Disk contents between paired restores.
The script checks timing and evidence consistency only. Verify actual VMMs,
quorum receipts, node-loss recovery, resource use and throughput separately.
Do not publish synthetic timing as a benchmark.

**Verdict rule.** Use the roles of §R2 for comparisons. Keep Zero Trust on
`kata-clh` until the complete network profile has passed independently.
Dragonball or another candidate can replace an incumbent only after passing
§R8 items 4 and 5 for that role. Require lower median cold boot and restore
times, no lifecycle p95 or p99 regression across repeated matched runs,
and idle memory, density and filesystem results within 10% or better.
A native guest benchmark alone cannot qualify a cluster shim.

**Results.**

Linux arm64 (KVM)

| Metric | Unit | kata-fc | kata-clh | Dragonball |
|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — | — |
| Cold boot to first command, warm cache | ms | — | — | — |
| Stop through reclaim | ms | — | — | — |
| Durable suspend through reclaim | ms | — | — | — |
| Restore, local / native S3 / second host | ms | — | — | — |
| Pause / resume | ms | — | — | — |
| Idle memory | MiB | — | — | — |
| Density | microVMs | — | — | — |
| Filesystem workload | MiB/s, IOPS | — | — | — |

Linux x86_64 (KVM)

| Metric | Unit | kata-fc | kata-clh | Dragonball |
|---|---|---|---|---|
| Cold boot to first command, cold cache | ms | — | — | — |
| Cold boot to first command, warm cache | ms | — | — | — |
| Stop through reclaim | ms | — | — | — |
| Durable suspend through reclaim | ms | — | — | — |
| Restore, local / native S3 / second host | ms | — | — | — |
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

1. Inventory installed bindings, runtime handlers, node capacity and rendered
   workloads privately. Reconcile existing `kata-clh`-only policies with
   both classes. Keep the approval guard independent. In observation mode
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
4. Require a complete passing render, lint and live audit with zero unresolved
   violations. Validate approval expiry, bootstrap access, the missing-config
   case and rollback on a canary. Only then switch to Deny,
   `failurePolicy: Fail` and `parameterNotFoundAction: Deny`. No chart or namespace gains
   approval from this migration.
5. Remove obsolete classes and host runner credentials after draining.
   Keep public implementation claims and Final status on hold until enforcement,
   portable recovery and measurements have independent evidence.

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

The shared-kernel exception is the other attack surface. An approved namespace
holds host features, so what an approval binds is what keeps a pod in it from
becoming the node: the ServiceAccounts that may use it, a closed list of
features, the `hostPath` prefixes against a fixed deny-list, no exec, attach,
port-forward or ephemeral container, a term of at most 30 days that admission
itself enforces, and an authenticated approval writer under HIP-0118 §8. The RuntimeClass
handler is pinned and the audit reads the VMM that runs (§R2 item 2,
§R8).

## References

- HIP-0026 — Identity and Access Management
- HIP-0106 — The Hanzo Plugin Contract
- HIP-0036 — CI/CD Build System Standard
- HIP-0118 — SuperAdmin & Tenant Isolation Model (§8, host access approval)
- HIP-1165 — S3 conditional writes (A1)
- HIP-1482 — Quasar writer authority and S3 HA (§1 and §3.4)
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
