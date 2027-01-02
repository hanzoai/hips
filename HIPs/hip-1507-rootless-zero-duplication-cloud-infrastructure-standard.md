---
hip: 1507
title: "Rootless, Zero-Duplication Cloud Infrastructure Standard"
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-12-28
updated: 2026-12-30
requires: HIP-0068, HIP-0119, HIP-0135, HIP-1146, HIP-1414, HIP-1486, HIP-1498, HIP-1501
---

# HIP-1507: Rootless, Zero-Duplication Cloud Infrastructure Standard

## Abstract

This specification defines the **Rootless, Zero-Duplication Cloud Infrastructure Standard** across Hanzo cloud control-plane, data-plane, ingress, storage, and sandbox repositories (`hanzoai/cloud`, `hanzoai/iam`, `hanzoai/edge`, `hanzoai/dns`, `hanzoai/s3`, `hanzoai/kv`, `hanzoai/git`, `hanzoai/vm`, `hanzoai/ingress`, `hanzoai/sql`, and `hanzoai/datastore`).

Production nodes waste gigabytes of memory and expand attack surface when every service bundles its own OS userland, runs as root, caches data twice across guest and host page caches, or nests containers inside persistent VMs inside host kernels. This standard eliminates that duplication in three progressive tiers:

- **Tier A (Immediate Cluster Diet):** Bounded database and Go runtime memory ceilings, `virtio-balloon` free-page reporting (`MADV_DONTNEED`), `virtiofs` direct I/O (`FOPEN_DIRECT_IO` / `cache=never`) on bulk mounts, and `runAsNonRoot: true` on 100% of pods including a rootless `hanzo-ingress` overlay.
- **Tier B (Immutable Minimal Images & Guests):** `FROM scratch` static Go and Rust images running as `UID 65532:65532` with `readOnlyRootFilesystem: true` and `capabilities.drop: [ALL]`, backed by immutable `erofs` or `squashfs` guest micro-rootfs images and `zstd`-compressed guest `zram`.
- **Tier C (Single-Layer Rootless Isolation):** Trusted first-party static binaries run directly as rootless `seccomp` + `landlock` + `userns` processes supervised by `hanzod` sharing the single host page cache (`~1.0–1.5 GiB` total core RSS), with `hanzod` embedded Quasar-replicated ZapDB KV (`ZAP_MSG_KV_BIN = 302` on `zap://kv.zt` `:9999` / UDS) retiring separate Valkey pods; ephemeral rootless `hanzo-vm` microVMs (`runtimeClassName: kvm` / `vm`, scrubbed env, automatic idle exit, `0 MiB` idle) are the sole compute isolation primitive across four least-privilege profiles: **`sandbox`** (agentic coding `/v1/coding` + interactive dev), **`ci-worker`** (`.hanzo/workflows/*.yml`), **`git-worker`** (single-repo pack/repack/gc against S3, retiring `ds/git`), and **`ssh-worker`** (`mlkem768x25519-sha256` + IAM SSH cert verify → `git-worker`, retiring embedded `:2222` in `cloud`).

## Motivation

Four concrete inefficiencies compound across multi-service nodes:

1. **Unbounded defaults hoard idle RAM.** Database engines and garbage-collected runtimes size buffers from visible host memory rather than actual tenant load. Without explicit caps, idle PostgreSQL, ClickHouse, and Go control-plane processes consume several gigabytes before serving traffic.
2. **Guest-host cache duplication doubles memory footprint.** File-backed mounts through `virtiofs` with default caching store identical blocks in both the host page cache and the guest page cache, while freed guest pages remain resident on the host unless the balloon device reports them back with `MADV_DONTNEED`.
3. **Distribution userlands inflate blast radius.** Images shipping Alpine or Debian packages carry shells, package managers, and dynamic libraries that serving binaries do not need. Any container breakout or RCE inherits ready-made post-exploitation tooling, and containers running as `UID 0` turn application defects into privilege-escalation paths.
4. **Nested isolation layers multiply fixed overhead.** Running trusted first-party services inside persistent VMs plus container engines plus sidecars duplicates kernels, init daemons, and page caches per node. Only untrusted code requires a hardware-virtualized kernel boundary.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

All requirements apply symmetrically across control-plane nodes, worker nodes, and GPU nodes. Nothing in this specification depends on a private repository ([HIP-0135](./hip-0135-what-is-public.md)).

### 1. Tier A — Immediate Cluster Diet, Reclaim, Direct I/O, and Non-Root Pods

Tier A applies immediately to existing k3s clusters without changing service wire protocols or rewriting storage engines.

#### 1.1 Workload Memory Ceilings

Every stateful and stateless core pod MUST declare explicit engine memory bounds calibrated below its cgroup `limits.memory`:

| Workload | Required Ceiling | Additional Bounds |
| --- | --- | --- |
| **PostgreSQL (`hanzoai/sql`)** | `shared_buffers = 256MB` | Bounded `work_mem`, `maintenance_work_mem`, and `max_connections` sized to fit within pod `limits.memory` without OOM under burst queries |
| **ClickHouse (`hanzoai/datastore`)** | `max_server_memory_usage` capped inside a **`640Mi`** pod memory budget | Compact `mark_cache_size` and `uncompressed_cache_size`; bounded `max_concurrent_queries`, `max_threads`, and `background_pool_size` |
| **Go services** (`cloud`, `iam`, `s3`, `dns`, `ingress`, `git`, operators) | `GOMEMLIMIT=192MiB`–`512MiB` (set to 75–85% of pod `limits.memory`) | `GOGC=25` so live heap stays tight instead of doubling before GC |

Pod `requests.memory` MUST remain realistic and `limits.memory` MUST NOT be left unset on any Tier A workload.

#### 1.2 Host Memory Reclaim (`virtio-balloon`)

Where cluster nodes or workloads execute inside hypervisor guests managed by `hanzo-vm` or compatible KVM VMMs:

- The balloon device MUST negotiate `VIRTIO_BALLOON_F_REPORTING` (free-page reporting).
- When the guest kernel reports free pages, the host VMM MUST immediately release backing anonymous pages with `madvise(..., MADV_DONTNEED)` so host RSS shrinks as guest workloads release memory.
- Inflate/deflate accounting MUST remain bounded so reclaim cannot starve guest kernel allocations.

#### 1.3 Zero-Double-Cache Shared Storage (`virtiofs`)

Bulk read/write mounts passed into guests via `virtiofs` — including model weights, object storage segments, build caches, and archived logs — MUST disable guest page-cache duplication:

- The `virtiofsd` or VMM filesystem server MUST enforce `FOPEN_DIRECT_IO` (equivalent mount policy: `cache=never` on bulk mounts).
- Reads and writes bypass the guest page cache and hit the host page cache exactly once.
- Small metadata-heavy mounts (such as read-only executable rootfs trees) MAY keep metadata caching enabled only when backed by immutable `erofs` or `squashfs` images (§2.3).

#### 1.4 100% Non-Root Pods and Rootless Ingress Overlay

- Every pod across every namespace MUST set `spec.securityContext.runAsNonRoot: true` and `container.securityContext.runAsNonRoot: true`.
- Any container attempting to start as `UID 0` MUST be rejected at admission.
- `hanzoai/ingress` ([HIP-0068](./hip-0068-ingress-standard.md)) MUST run via a rootless overlay:
  - Container listens on unprivileged ports (`8080` HTTP, `8443` HTTPS) with no file capabilities (`getcap` returns empty).
  - Where host-port binding below `1024` is required on a node namespace approved under [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md), the node sets `net.ipv4.ip_unprivileged_port_start=0` (or the lowest required port) rather than granting `CAP_NET_BIND_SERVICE` or `UID 0`.
  - Admission MUST reject any `hostNetwork` or privileged ingress overlay lacking explicit namespace authorization.

### 2. Tier B — `FROM scratch` Static Images, `UID 65532`, and Immutable Micro-Rootfs

Tier B hardens every build artifact and guest filesystem image so production nodes carry zero redundant OS userlands.

#### 2.1 `FROM scratch` Static Binaries

All first-party Go and Rust production serving images MUST satisfy:

- Final runtime stage is `FROM scratch`.
- Go binaries compile with `CGO_ENABLED=0 -trimpath -ldflags="-s -w"`.
- Rust binaries compile as fully static executables (for example `*-unknown-linux-musl` with static CRT).
- Zero shell (`/bin/sh`, `/bin/bash`, `busybox`) and zero package manager (`apk`, `apt`, `dpkg`) exist in the runtime stage.
- Build pipelines SHOULD include an automated gate (matching the `DISTROLESS-GATE` pattern in `hanzoai/cloud`) that fails the image build if any shell, package manager, or unresolved `DT_NEEDED` shared library enters the final stage.
- The final stage copies only:
  1. Compiled static binary (or binaries)
  2. CA certificate bundle (`/etc/ssl/certs/ca-certificates.crt`)
  3. Timezone data (`/usr/share/zoneinfo`), when required
  4. Minimal `/etc/passwd` and `/etc/group` entries naming `65532:65532`
  5. Pre-created empty mountpoint directories owned by `65532:65532` when needed

Exceptions (such as temporary dynamic `libsqlcipher.so.0` or streaming `git` CLI dependencies) MUST be documented in the service's Dockerfile, MUST still strip `/bin/sh` and package managers, and MUST have a tracked path toward pure static or ZAP-delegated removal.

#### 2.2 Canonical Pod Security Context (`UID 65532`)

Every Tier B container image and pod spec MUST enforce:

- `USER 65532:65532` (nonroot) as the default image user and pod `runAsUser`/`runAsGroup`/`fsGroup`.
- `runAsNonRoot: true`.
- `readOnlyRootFilesystem: true`. Writable runtime data (UNIX sockets, WAL files, scratch buffers, TLS session caches) MUST live on explicit `emptyDir` (`medium: Memory` where bounded) or PersistentVolume mounts.
- `allowPrivilegeEscalation: false`.
- `capabilities: { drop: ["ALL"] }` with zero added Linux capabilities.
- `seccompProfile: { type: RuntimeDefault }` (or a stricter service-specific seccomp BPF profile).

Legacy images currently pinned to `UID 1000:1000` (`iam`, `ingress`, `vm`, `git` rootless) MUST migrate to `UID 65532:65532` unless a host device group requires an explicit supplemental GID (for example the `kvm` group for `hanzo-vm`).

#### 2.3 Immutable Guest Micro-Rootfs and Guest `zram`

MicroVM guests launched by `hanzo-vm` ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)) MUST boot from compact, immutable filesystems:

- Guest base rootfs images MUST use read-only **`erofs`** or **`squashfs`** format (no writable OS ext4 overlays for system binaries).
- Identical guest base images MUST be shared read-only across concurrent microVMs on the same node so host kernel page cache stores the rootfs once.
- Per-guest ephemeral scratch lives on bounded tmpfs or sparse copy-on-write data volumes destroyed at teardown.
- Guests running memory-bounded workloads MUST enable **`zram`** backed by **`zstd`** compression as in-guest swap to absorb transient anonymous allocation spikes without inflating host RSS.

### 3. Tier C — Single-Layer Rootless Isolation

Tier C removes nested virtualization and container-daemon duplication for trusted first-party code while preserving hardware-isolated microVMs for untrusted execution.

| Workload Class | Execution Runtime | Isolation Mechanisms | Idle Memory Tax | Page Cache Sharing |
| --- | --- | --- | --- | --- |
| **Trusted first-party services** (`hanzod`, `cloud`, `iam`, `dns`, `s3`, `kv`, `ingress`, `sql`, `datastore`, `git`, `edge`) | Direct rootless OS processes supervised by `hanzod` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)) | `seccomp` BPF syscall filter + `landlock` LSM path/network rules + unprivileged `userns` (user, mount, PID, IPC, UTS namespaces) + `PR_SET_NO_NEW_PRIVS` + `cap_drop=ALL` | **`0 MiB`** hypervisor/containerd overhead; **`~1.0–1.5 GiB` total RSS** for core stack | Single host page cache (zero duplication) |
| **Untrusted & isolated workloads** (`sandbox` agentic coding/dev, `ci-worker` Factory workflows, `git-worker` single-repo S3 pack/repack/gc, `ssh-worker` PQ SSH → `git-worker`, third-party plugins) | Ephemeral rootless `hanzo-vm` microVMs ([HIP-1146](./hip-1146-sandbox-compute-primitive.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)) | Hardware KVM boundary, immutable `erofs`/`squashfs` rootfs, `virtio-balloon` (`MADV_DONTNEED`), `virtiofs` `FOPEN_DIRECT_IO` where shared, scrubbed env, zero host creds | **`0 MiB` idle** (spawned on lease/request, automatic idle exit) | Shared read-only rootfs; zero bulk double-caching |

#### 3.1 First-Party Rootless Supervision Rules (`hanzod`)

Under Tier C, `hanzod` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)) supervises static first-party binaries directly on the host OS ([HIP-1414](./hip-1414-hanzo-os-runtime.md)):

1. Each child process runs under a distinct unprivileged UID inside a dedicated `userns` without setuid helpers or host `CAP_*` grants.
2. Before `execve`, `hanzod` MUST apply:
   - `PR_SET_NO_NEW_PRIVS`
   - A deny-by-default `seccomp` BPF filter allowing only the syscalls required by that service class
   - A `landlock` ruleset restricting filesystem access strictly to the service's immutable binary path, CA bundle, socket directory, and assigned data directory (read-only where mutable state is unnecessary) and restricting TCP bind/connect ports where kernel support is present
3. Service-to-service RPC flows over binary ZAP UNIX sockets or mutual-authenticated ZAP TCP ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)), eliminating container bridge NAT duplication.
4. Core first-party control and data plane services on a single node MUST fit within a **`~1.0–1.5 GiB` aggregate idle RSS** envelope when operating under Tier A ceilings and Tier C supervision.

#### 3.2 Strict Ephemeral MicroVM Boundary (`hanzo-vm`)

1. Persistent idle microVMs running first-party control-plane services MUST NOT remain resident once Tier C supervision is active on a node.
2. Every untrusted or tenant-isolated execution — `/v1/coding` & `/v1/sandbox` leases (**`sandbox`**), Factory `.hanzo/workflows/*.yml` jobs (**`ci-worker`**), single-repo S3 git pack/repack/gc (**`git-worker`**), and PQ SSH transport (**`ssh-worker`**) ([HIP-1146](./hip-1146-sandbox-compute-primitive.md), [HIP-1232](./hip-1232-git-repository-hosting.md)) — MUST execute inside an ephemeral rootless `hanzo-vm` microVM. Separate Valkey pods, HA `ds/git` DaemonSets, and embedded `:2222` SSH listeners in `cloud` are retired.
3. Each microVM MUST be torn down immediately on lease expiration or job completion so idle memory consumption returns strictly to **`0 MiB`**.
4. MicroVMs MUST NOT receive host IAM tokens, KMS root keys, or host filesystem write mounts outside the leased workspace.

### 4. Conformance Table (Live Dockerfile Audit)

Direct read-only audit of Dockerfiles across the core service repositories:

| Repository | Dockerfile | Audited HEAD | Runtime Base | Image `USER` | Linking / Extra Runtime Deps | Tier B Status | Required Remediation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `hanzoai/s3` | `Dockerfile` | `e54a706ccf` | `FROM scratch` | `65532:65532` | Static Go (`CGO_ENABLED=0`); CA bundle, `tzdata`, `/data` | **Conformant** | Reference Go image; add `GOMEMLIMIT` + `GOGC=25` in pod manifest |
| `hanzoai/dns` (operator) | `operator/Dockerfile` | `fbbfe4c5d` | `FROM scratch` | `65532:65532` | Static Go (`CGO_ENABLED=0`); CA bundle, `tzdata`, `/etc/passwd`, `/etc/group` | **Conformant** | Reference operator image |
| `hanzoai/cloud` | `Dockerfile` | `3a079c7e2a` | `FROM scratch` | `65532:65532` | Dynamic musl (`libsqlcipher.so.0`), `git`, `tini`; `DISTROLESS-GATE` enforces zero `/bin/sh` and zero `apk` | **Partial** | Migrate dynamic `libsqlcipher`/CLI `git` dependencies to static/ZAP path; keep `DISTROLESS-GATE` |
| `hanzoai/iam` | `Dockerfile` | `b78cdd5cf` | `FROM scratch` (default; `migrator` target isolated on pinned Alpine) | `1000:1000` | Static Go (`CGO_ENABLED=0`); CA bundle, `/etc/passwd`, `/etc/group`, `/data` | **Partial** | Migrate `USER 1000:1000` → `65532:65532` and update PVC ownership |
| `hanzoai/dns` | `Dockerfile` | `fbbfe4c5d` | `gcr.io/distroless/static-debian12:nonroot` | `65532:65532` | Static Go (`CGO_ENABLED=0`); no file caps (binds `:53` via `ip_unprivileged_port_start`) | **Partial** | Replace distroless-debian12 base with `FROM scratch` (matching `operator/Dockerfile`) |
| `hanzoai/ingress` | `Dockerfile` | `55a7dd464` | `FROM scratch` | `1000:1000` | Static Go binary (`hanzo-ingress`) | **Partial** | Migrate `USER 1000:1000` → `65532:65532`; pair with rootless overlay (§1.4) |
| `hanzoai/ingress` | `Dockerfile.bin` | `55a7dd464` | `alpine:3.22` | **root** (unset) | Prebuilt binary + Alpine shell, `apk`, CA bundle, `tzdata` | **Non-conformant** | Retire `Dockerfile.bin` or align to `FROM scratch` + `USER 65532:65532` |
| `hanzoai/edge` | `Dockerfile` | `d69f175` | `debian:bookworm-slim` | **root** (unset) | Dynamically linked Rust (`hanzo-edge`) + full Debian userland | **Non-conformant** | Build static musl binary, switch to `FROM scratch`, set `USER 65532:65532` |
| `hanzoai/kv` | `Dockerfile` | `9ebbc2b7f` | `alpine:3.21` | `hanzo` (unnamed numeric UID) | Dynamic C (`libssl3`, `libcrypto3`), `zap.so`, shell entrypoint `kvha.sh`, Alpine shell/`apk` | **Non-conformant** | Pin numeric `USER 65532:65532`, replace `kvha.sh` with `hanzo-kv-ha`, strip shell/package manager |
| `hanzoai/git` | `Dockerfile` | `86ef590471` | `alpine:3.24` | **root** (unset; `su-exec` in `s6`) | `bash`, `curl`, `gettext`, `git`, `linux-pam`, `openssh`, `s6`, `sqlite`, `su-exec`, `gnupg` | **Non-conformant** | Converge onto rootless target; remove `s6`/`su-exec`/`bash`/`curl` |
| `hanzoai/git` | `Dockerfile.rootless` | `86ef590471` | `alpine:3.24` | `1000:1000` | `bash`, `curl`, `dumb-init`, `gettext`, `git`, `gnupg`, `openssh-keygen` | **Non-conformant** | Strip shell/extra packages; target minimal rootless base + `USER 65532:65532` |
| `hanzoai/vm` | `Dockerfile` | `512b58c` | `debian:bookworm-slim` | `1000:1000` | Rust `hanzo-container`/`hanzo-vm` + `cloud-hypervisor` (amd64) + `iproute2`, `e2fsprogs` | **Non-conformant** | Build static musl binaries, switch to `FROM scratch` + `65532` (with `kvm` supplemental GID), replace `iproute2`/`e2fsprogs` with native netlink/`erofs` |

### 5. Verification Criteria

Each tier MUST be verified with deterministic, falsifiable checks before marking a repository or cluster conformant:

1. **Image Inspection (Tier B):**
   - `crane config <image>` shows `User == "65532:65532"` and zero inherited shell entrypoints.
   - Image layer inspection confirms absence of `/bin/sh`, `/bin/bash`, `busybox`, `apk`, and `apt`.
2. **Pod Admission & Runtime (Tier A & B):**
   - Every running pod reports `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, and `capabilities.drop: ["ALL"]`.
   - PostgreSQL `SHOW shared_buffers;` reports `256MB`.
   - ClickHouse memory limit configuration reports `max_server_memory_usage` bounded inside `640Mi` with finite thread/cache settings.
   - Go workloads expose `GOMEMLIMIT` (`192MiB`–`512MiB`) and `GOGC=25` in pod environment specs.
3. **Hypervisor & Guest Memory (Tier A & B):**
   - Active `virtiofs` bulk mount options include `direct_io` / `cache=never` (verified via `/proc/mounts` and VMM configuration).
   - Balloon device feature flags include `VIRTIO_BALLOON_F_REPORTING`, and host RSS drops after guest memory release.
   - Guest rootfs mount reports `erofs` or `squashfs` with `ro` flag; `zramctl` shows active `zstd`-compressed swap.
4. **Rootless Direct Supervision (Tier C):**
   - First-party processes supervised by `hanzod` report non-zero `Uid`, `NoNewPrivs: 1`, `CapEff: 0000000000000000`, active `Seccomp: 2`, and applied Landlock domain restrictions.
   - Idle core stack RSS sums to `<= 1.5 GiB` on a quiescent node.
   - `hanzo-vm` reports `0` persistent idle microVMs for first-party services and `0 MiB` retained memory after untrusted sandbox/CI teardown.

## Rationale

Three common alternatives are rejected:

1. **Full-OS minimal distributions (`alpine`, `debian-slim`) with rootless users.** Retains shells, package managers, and dynamic libraries that widen CVE surface and duplicate MBs of userland per container image. `FROM scratch` removes unused executables entirely while shrinking pull times and layer storage.
2. **Persistent VM-per-service for trusted first-party code.** Doubles page caches, duplicates guest kernels and init daemons, and wastes gigabytes of idle RAM per node. `seccomp` + `landlock` + `userns` enforces least-privilege process isolation directly on the host kernel while reserving KVM microVMs strictly for untrusted code.
3. **Relying solely on default GC/database heuristics.** Default buffer sizing and `GOGC=100` treat container limits as soft targets and drive nodes into OOM kills or swap thrashing under modest concurrency. Explicit ceilings make memory budgets deterministic and composable.

## Security Considerations

- **Reduced exploit primitives:** Stripping `/bin/sh`, `curl`, `apk`, and `apt` eliminates standard living-off-the-land post-exploitation binaries from production images.
- **Privilege containment:** Enforcing `UID 65532`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: [ALL]`, and `PR_SET_NO_NEW_PRIVS` ensures an application vulnerability cannot modify its own binary, escalate to `UID 0`, or invoke privileged host syscalls.
- **Untrusted code isolation:** Hardware virtualization via ephemeral rootless `hanzo-vm` microVMs remains mandatory for CI runners, user code execution, and unverified plugins. Tier C direct supervision MUST NOT be relaxed to run untrusted code.
- **Credential boundaries:** `hanzo-vm` microVMs receive zero host KMS root keys or host IAM credentials; first-party children under `hanzod` receive strictly scoped per-service credentials and Landlock path rules preventing cross-service secret reads.
- **Unprivileged port binding:** Avoiding `CAP_NET_BIND_SERVICE` file capabilities ensures dropped-capability containers fail closed instead of silently gaining capabilities on exec.

## References

- [HIP-0068](./hip-0068-ingress-standard.md) — Ingress Standard
- [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) — SuperAdmin & Tenant Isolation Model
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0135](./hip-0135-what-is-public.md) — What Is Public
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1414](./hip-1414-hanzo-os-runtime.md) — Hanzo OS — Reproducible Native and Web Runtime
- [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) — Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard
- [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md) — Native `hanzod` Quasar HA and Child Engine Supervision
- [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) — Unified Binary ZAP Engine

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
