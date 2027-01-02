---
hip: 1515
title: "Hanzo Cloud Production Architecture — 100% Stateless Deployment/cloud, Zero-Raft 5-Workload Quasar ZapDB, and Four-Profile Ephemeral hanzo-vm Isolation"
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-12-30
updated: 2026-12-31
requires: HIP-0026, HIP-0027, HIP-0054, HIP-0106, HIP-0107, HIP-0118, HIP-0119, HIP-0120, HIP-0144, HIP-1122, HIP-1146, HIP-1232, HIP-1486, HIP-1498, HIP-1501, HIP-1507, HIP-1509, HIP-1510, HIP-1512, HIP-1513, HIP-1514
---

# HIP-1515: Hanzo Cloud Production Architecture — 100% Stateless Deployment/cloud, Zero-Raft 5-Workload Quasar ZapDB, and Four-Profile Ephemeral hanzo-vm Isolation

## Abstract

This specification is the canonical production architecture record for **Hanzo Cloud** (`api.hanzo.ai/v1`). It locks in four architectural invariants across control plane, storage, messaging, compute, git, registries, networking, and continuous delivery:

1. **1:1 `/v1/<svc>` ↔ Repository Bijection & Embedded Zero-Extra-Pod Plugins:** Every registered `/v1/<svc>` service namespace maps 1:1 to a top-level public repository (`hanzoai/<repo>`) for open-source capabilities or a private enterprise repository (`hanzo-inc` organization) for enterprise-only self-service cloud surfaces. All traffic terminates at the unified `api.hanzo.ai/v1` endpoint with zero `/api/` prefix and zero `v2` version bumps. Registry and git control-plane plugins — **`hanzoai/oci`** (`hanzo.ai/oci` for `oci.hanzo.ai` / `oci.zt`), **`hanzoai/pkg`** (`hanzo.ai/pkg` for `pkg.hanzo.ai` / `pkg.zt`), and **`/v1/git`** — embed directly inside stateless `Deployment/cloud` with zero extra pods, while static SPAs (`o11y-web` and platform web consoles) are served via **`hanzoai/spa`** directly from Hanzo S3 (**zero pods, zero `hostPath`**).
2. **Zero-Raft 5-Workload Storage & Messaging Unification (`ZapDB` + `hanzod` Quasar `HZQ2`):** Native **ZapDB** (`lux.network/zapdb` in Go, `lux-rs/zapdb` in Rust) is the sole embedded storage engine across Go and Rust (zero BoltDB, Pebble, LevelDB, or RocksDB). **Zero Raft** exists anywhere in the data plane: Quasar `HZQ2` in `hanzod` is the sole consensus and replication stream across all five ZapDB namespaces (`0x01` KV, `0x02` SQL, `0x03` Datastore, `0x04` Ledger, and `0x05` **Hanzo PubSub / Hanzo Streams**; see [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md)). Unified **`hanzoai/kv`** (Pure-PQ ZAP `302` SDK, replacing archived `hanzoai/kv-v1`) retires separate cache pod fleets, **Hanzo PubSub / Hanzo Streams** runs natively over Pure-PQ ZAP at **`zap://pubsub.zt`** on ZapDB `0x05` (`ZAP1` opcodes `310..=315`, zero `nats://` / `nats-route://` / plaintext `:8222`), and stateless audit writes directly to **`zap://datastore.zt`** + **`zap://sql.zt`**. All internal transport enforces the single **`zap://`** scheme defaulting unconditionally to 100% Pure-PQ binary ZAP (`0x82`/`0x83`/`0x84`, `NextProtos: nil`, `TLS 1.3` + `ML-KEM-1024` + `ML-DSA-65/87`, default port **`:9999`**, zero plaintext TCP, zero hybrid `X25519MLKEM768`, zero `zap+pq://` / `zap+purepq://` / `zap+native+pq://` scheme soup per [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)).
3. **100% Stateless `Deployment/cloud` & Four-Profile Ephemeral `hanzo-vm` Isolation:** `Deployment/cloud` operates as a **100% stateless 3-replica (`replicas: 3`) active-active Deployment** mounted with **`emptyDir /tmp` only** (**zero PVCs, zero `hostPath`**), listening on the **single canonical default Pure-PQ ZAP port (`:9999`, `zap://cloud.zt`, `ML-KEM-1024` + `ML-DSA-65/87`, `NextProtos: nil`, `ClientSessionCache`, zero plaintext internal listeners, zero toggle env bloat)**, with **zero embedded `:2222` SSH server** and **zero HA `ds/git` DaemonSet**. On-demand hardware-isolated **`hanzo-vm`** microVMs (`runtimeClassName: kvm` / `vm`, scrubbed environment, automatic idle exit) form the single compute isolation primitive across **four least-privilege profiles**: **`sandbox`**, **`ci-worker`**, **`git-worker`**, and **`ssh-worker`**.
4. **Auth, Secrets, Zero-Trust Networking & Zero-Downtime Delivery:** Hanzo IAM (`hanzo.id`) over native UDS/ZAP, Hanzo KMS (`kms.hanzo.ai`), RNS cryptographic discovery & federated `.zt` DNS ([HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md)) paired with the unified single-tunnel `hanzo link` Zero-Trust SOCKS5 mux, Hanzo Factory CI → canary → `cd.hanzo.ai` zero-downtime rollout invariants (`AlwaysAllow` PDBs, `maxUnavailable: 0`, `preStop` connection drain), and 3-node infrastructure Quasar HA (`dgx`, `evo`, `van`) coupled with 5-node consensus validators.

## Motivation

Cloud platforms accumulate accidental complexity along four seams: namespace-to-repository drift, redundant storage engines, cache/broker pods, and auxiliary Raft clusters, privileged stateful git/SSH/registry/frontend pods co-located with control planes, and ad-hoc deployment procedures that cause rollout outages.

Eliminating those four seams simultaneously establishes a minimal, auditable, 100% stateless control plane backed by a single Zero-Raft 5-workload ZapDB storage plane and Pure-PQ `ML-KEM-1024` transport where every layer has exactly one canonical implementation and zero legacy shims.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 1:1 `/v1/<svc>` ↔ Repository Bijection

1. **Unified Endpoint:** `api.hanzo.ai/v1` is the sole canonical API endpoint across all first-party capabilities ([HIP-0119](./hip-0119-hanzo-service-conventions.md), [HIP-0128](./hip-0128-resource-surface-standard.md)). Per-app gateway hops, `/api/` prefixes, and `/v2` API version bumps are forbidden; API evolution is strictly additive under `/v1/<svc>` (with OCI Distribution mounted at `/v2/*` solely as required by the OCI registry wire spec on `oci.hanzo.ai` / `oci.zt`).
2. **Exact Repository Bijection:** Every registered capability `<svc>` served under `/v1/<svc>` MUST correspond 1:1 to a single top-level repository:
   - Open-source capabilities live in `hanzoai/<repo>` (Apache-2.0 / MIT per [HIP-0135](./hip-0135-what-is-public.md) and [HIP-0137](./hip-0137-one-license.md)).
   - Enterprise-only self-service cloud capabilities (multi-tenant billing, plans, operator control surfaces) live in the private `hanzo-inc` organization without build tags or shims in public repositories ([HIP-0130](./hip-0130-open-core-split.md)).
3. **Composition Over Pod Sprawl (Embedded Zero-Extra-Pod Plugins & S3 SPAs):**
   - Plugins satisfy [HIP-0106](./hip-0106-hanzo-plugin-contract.md) over `zip` and Pure-PQ binary ZAP (`zap://`, default `:9999`), declaring live routes for runtime discovery without deploying redundant per-service Deployment fleets.
   - **`hanzoai/oci`** (`hanzo.ai/oci`) embeds directly into `Deployment/cloud` to serve **`oci.hanzo.ai` / `oci.zt`** backed by Hanzo S3 and ZapDB metadata with zero extra registry pods.
   - **`hanzoai/pkg`** (`hanzo.ai/pkg`) embeds directly into `Deployment/cloud` to serve **`pkg.hanzo.ai` / `pkg.zt`** (Go, Rust, TypeScript, Python, and container package registries) backed by Hanzo S3 with zero extra package-registry pods.
   - **`/v1/git`** control plane embeds directly into `Deployment/cloud` and delegates all repository pack and SSH transport execution exclusively to on-demand hardware-isolated **`git-worker`** and **`ssh-worker`** microVMs.
   - Static Single-Page Applications (**`o11y-web`**, platform consoles, and documentation sites) are built as immutable static bundles and served via **`hanzoai/spa`** directly from **Hanzo S3** — **zero frontend container pods** and **zero `hostPath`** static mounts.
4. **Canonical Chain RPC Paths:** Blockchain RPC endpoints MUST be mounted strictly at `/v1/chain/<alias>/rpc` (e.g., `/v1/chain/c/rpc`, `/v1/chain/q/rpc`, `/v1/chain/hanzo/rpc`, `/v1/chain/zoo/rpc`), never `/ext/` or `/ext/bc/`.

### §2 Zero-Raft Storage & Messaging Unification: 5-Workload ZapDB, Unified `hanzoai/kv`, and Hanzo PubSub / Streams

1. **Sole Embedded Engine (`ZapDB`) & Zero Raft:** Native **ZapDB** (`lux.network/zapdb` in Go and `lux-rs/zapdb` in Rust) is the **sole** canonical embedded storage engine across all Hanzo, Lux (`luxdao`), and Zoo services ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §3, [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md)). `bbolt`/`boltdb`, `pebble`, `leveldb`, and `rocksdb` are prohibited in first-party runtime code. **Zero Raft** consensus instances exist anywhere across the data plane: Quasar **`HZQ2`** inside `hanzod` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)) is the sole consensus and replication stream for all five ZapDB workloads (`0x01` KV, `0x02` SQL, `0x03` Datastore, `0x04` Ledger, and `0x05` Hanzo PubSub / Hanzo Streams).
2. **Unified `hanzoai/kv` (Pure-PQ ZAP `302` SDK, Replacing Archived `hanzoai/kv-v1`):**
   - `hanzod` exposes Quasar-replicated ZapDB KV (namespace `0x01`) on local `0600` UDS `/run/hanzo/zapdb.sock` and unified Pure-PQ mTLS 1.3 `:9999` (`zap://kv.zt`) using binary opcode **`ZAP_MSG_KV_BIN = 302`** ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §3).
   - `ZAP_MSG_KV_BIN = 302` implements linearizable, fenced key-value primitives including native atomic **`CASDEL`** (compare-and-delete), **`CASEXTEND`** (compare-and-extend lease TTL), **`RATELIMIT`** (atomic sliding/token-bucket rate limiting), and **`PUBLISH`** (atomic pub/sub fanout).
   - **`hanzoai/kv`** (canonical Go module **`hanzo.ai/kv`**, sub-modules **`hanzo.ai/kv/o11y`**, **`hanzo.ai/kv/metrics`**, **`hanzo.ai/kv/cmd`**) is the single unified Pure-PQ ZAP `302` KV client SDK and service namespace, replacing legacy `github.com/hanzokv/go/v9` and archived `hanzoai/kv-v1` and retiring separate cache pod fleets. Cloud cluster coordination (`sdk/cluster`) executes directly over `hanzod` Quasar ZapDB KV with zero standalone cache cluster sprawl.
3. **Hanzo PubSub & Hanzo Streams on ZapDB `0x05`:**
   - All durable event streaming, work queues, and sub-millisecond pub/sub fanout run natively on ZapDB **Workload `0x05`** (`StreamMetaKey`, `StreamMsgKey`, `ConsumerAckKey`) via pure binary `ZAP1` opcodes **`310..=315`** (`STREAM_APPEND`, `STREAM_READ`, `STREAM_ACK`, `STREAM_TRIM`, `STREAM_INFO`, `STREAM_WAIT` with `<1ms` broadcast wake on both local append and Quasar `HZQ2` follower apply; see [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md) §5).
   - Consolidating **Hanzo PubSub** and **Hanzo Streams** onto ZapDB `0x05` under Quasar `HZQ2` over Pure-PQ ZAP (`zap://pubsub.zt`, default `:9999`) eliminates standalone messaging broker pods, legacy `nats://` / `nats-route://` / plaintext `:8222` listeners, and secondary consensus clusters across the entire fleet.
4. **100% Pure-PQ Binary ZAP Wire (`zap://`, Default `:9999`, Zero Scheme Soup, Zero Plaintext TCP):**
   - All internal storage, messaging, consensus, audit, and service-to-service traffic uses the single **`zap://`** scheme defaulting unconditionally to Pure Native Binary PQ ZAP (`0x82`/`0x83`/`0x84`, `TLS 1.3` + **`ML-KEM-1024`** + **`ML-DSA-65/87`**, `NextProtos: nil`, single default port **`:9999`**, [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md), [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)) with zero JSON/base64 inside binary frames, **zero plaintext TCP**, **zero hybrid `X25519MLKEM768`**, and **zero `zap+pq://` / `zap+purepq://` / `zap+native+pq://` scheme soup**. Canonical internal URLs carry **zero port numbers**: `zap://cloud.zt`, `zap://s3.zt`, `zap://sql.zt`, `zap://kv.zt`, `zap://datastore.zt`, `zap://pubsub.zt`, `zap://dns.zt`, `zap://git.zt`, `zap://dds.zt`, `zap://mpc.zt`, `zap://chain.zt`.
5. **Stateless Audit & One Shared Instance per Data Service:**
   - Fleet stateful services follow [HIP-0144](./hip-0144-where-state-lives.md) with exactly one shared instance each — `hanzo-sql` (`zap://sql.zt`, PostgreSQL / `zap_tam`), `hanzo-datastore` (`zap://datastore.zt`, ClickHouse / ZapDB `0x03`), `hanzo-kv` (`zap://kv.zt`, `hanzod` Quasar ZapDB `0x01`), **Hanzo PubSub / Hanzo Streams** (`zap://pubsub.zt`, `hanzod` Quasar ZapDB `0x05`), `hanzo-s3` (`zap://s3.zt`, native object store), and `hanzo-base` (per-org/per-user SQLite backed by native S3 / `hanzo-sql`) — with zero per-app database instances and zero document-DB sprawl.
   - Control-plane and tenant audit logs stream statelessly from `Deployment/cloud` directly to **`zap://datastore.zt`** (Hanzo Datastore) and **`zap://sql.zt`** (`hanzo-sql`) — zero local audit files, zero `hostPath` log mounts, and zero per-pod audit PVCs.
   - All incremental backups stream once through `hanzo.ai/vfs` ([HIP-0107](./hip-0107-streaming-replication-over-vfs.md)).

### §3 Compute & Git Isolation: 100% Stateless `Deployment/cloud` + Four Ephemeral `hanzo-vm` Profiles

1. **100% Stateless `Deployment/cloud` Target Topology:**
   - `Deployment/cloud` runs as a **100% stateless 3-replica (`replicas: 3`) active-active Deployment** with **`emptyDir` on `/tmp` only**, **zero PVCs**, and **zero `hostPath`** mounts.
   - **Single Default Pure-PQ ZAP Port (`:9999`, `zap://cloud.zt`):** `cloud` binds **one** internal Pure-PQ ZAP listener on the canonical default port **`:9999`** enforcing `TLS 1.3` + `ML-KEM-1024` + `ML-DSA-65/87` (`NextProtos: nil`, `0x82`/`0x83`/`0x84`) with `ClientSessionCache` session resumption, **zero plaintext internal listeners**, and **zero toggle env bloat** (no runtime environment flags that disable Pure-PQ mTLS, open cleartext fallback ports, or revive deprecated transport shims).
   - **Embedded Zero-Extra-Pod Plugins:** `Deployment/cloud` embeds **`hanzoai/oci`** (`hanzo.ai/oci` → `oci.hanzo.ai` / `oci.zt`), **`hanzoai/pkg`** (`hanzo.ai/pkg` → `pkg.hanzo.ai` / `pkg.zt`), and the **`/v1/git`** + `/v1/ssh/authorize` control plane directly in-process with zero auxiliary registry pods.
   - **Static SPAs via `hanzoai/spa` on Hanzo S3:** Static web applications (`o11y-web`, consoles, docs) are served via **`hanzoai/spa`** backed by Hanzo S3 (**zero pods, zero `hostPath`**).
   - **Zero embedded `:2222` SSH server in `cloud`:** `cloud` MUST NOT bind an embedded SSH daemon or execute host-local `git` pack subprocesses on shared control-plane pods.
   - **Zero HA `ds/git` DaemonSet:** Persistent host-mounted `ds/git` DaemonSets and bare repository disk mounts on shared nodes are retired ([HIP-1232](./hip-1232-git-repository-hosting.md)). Authoritative repository objects and packs persist in `hanzo-s3` coordinated by Quasar ref-write fencing leases.
2. **Single Ephemeral Compute Primitive (`hanzo-vm`):**
   - Every untrusted, tenant-scoped, or repository-scoped execution runs in an on-demand hardware-isolated ephemeral **`hanzo-vm`** microVM (`runtimeClassName: kvm` / canonical `vm` per [HIP-1146](./hip-1146-sandbox-compute-primitive.md)) with a scrubbed environment (zero host secrets, zero cluster kubeconfig, zero ServiceAccount token) and deterministic **idle exit** returning idle memory consumption to `0 MiB` ([HIP-1507](./hip-1507-rootless-zero-duplication-cloud-infrastructure-standard.md)).
3. **Four Least-Privilege Ephemeral `hanzo-vm` Profiles:**

| Profile | Trigger / Entry Surface | Scope & Isolation Boundary | Ephemeral Lifecycle |
| :--- | :--- | :--- | :--- |
| **`sandbox`** | `/v1/coding` (agentic coding), `/v1/sandbox`, interactive dev | Per-org lease, scrubbed env, short-lived RFC 8693 exchanged IAM token, zero host mounts | Idle exit + lease TTL reap (`0 MiB` idle) |
| **`ci-worker`** | Hanzo Factory `.hanzo/workflows/*.yml` | Per-owner / per-plane isolation ([HIP-1514](./hip-1514-worker-bee-isolation-two-plane-trust-split.md)), scoped build cache & KMS fetch, no cluster credentials | Spawned per job, wiped on exit (`0 MiB` idle) |
| **`git-worker`** | `/v1/git/*` pack/repack/gc & delegated `ssh-worker` sessions | Single-repository scoped microVM operating directly against `hanzo-s3` under Quasar ref-write fence; zero cross-repo disk visibility | Spawned per repo operation, idle exit (`0 MiB` idle) |
| **`ssh-worker`** | Git SSH transport (zero embedded `:2222` in `cloud`) | Post-quantum external SSH key exchange + IAM SSH certificate verification via `/v1/ssh/authorize` → delegates repo pack I/O strictly to a single-repo **`git-worker`** | Spawned per SSH session, idle exit (`0 MiB` idle) |

### §4 Auth, Secrets, Networking, and Zero-Downtime Delivery

1. **Hanzo IAM (`hanzo.id`) over UDS/ZAP:** IAM is the sole identity, OAuth2 PKCE, `MLDSA65` JWT, and IAM SSH certificate authority ([HIP-0026](./hip-0026-identity-access-management-standard.md), [HIP-0111](./hip-0111-iam-authentication-standard.md), [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)). Internal services verify identity natively over UDS/ZAP without HTTP auth sidecars or bespoke session schemes.
2. **Hanzo KMS (`kms.hanzo.ai`):** Sole secret custody plane ([HIP-0027](./hip-0027-secrets-management-standard.md), [HIP-0136](./hip-0136-one-secret-one-path.md), [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md)) backed by 3-of-6 / 4-of-6 multi-cloud + local hardware PQ HSM quorums and Three-Tier Pure-PQ SPIFFE mTLS ([HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)).
3. **Global `.zt` Split-DNS (`~zt` → `hanzo-dns` / `zap://dns.zt`), RNS Discovery & Unified `hanzo link` ZT SOCKS5 Mux:** Internal services resolve via global `.zt` Zero-Trust split-DNS (`~zt` → `hanzo-dns` / `zap://dns.zt`, zero public DNS leakage) and federated cryptographic discovery ([HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md)) with zero public CDN hairpinning, and operator/developer access to `.zt` services (`git@git.zt`, portless `zap://<svc>.zt` RPCs, mesh hosts) multiplexes over one authenticated `hanzo link` Zero-Trust SOCKS5 tunnel ([HIP-0054](./hip-0054-zero-trust-architecture-standard.md)).
4. **Zero-Downtime Delivery & HA Topology:**
   - Every production change flows strictly along **Hanzo Factory CI green → canary on a non-live copy → real-request verification → one-at-a-time promotion via `cd.hanzo.ai`** ([HIP-1122](./hip-1122-deploy-gitops-plane.md)).
   - Stateless active-active workloads (`Deployment/cloud`, `replicas: 3`, `emptyDir /tmp` only) enforce **`unhealthyPodEvictionPolicy: AlwaysAllow`** PodDisruptionBudgets, **`maxUnavailable: 0`** rolling updates, and **`preStop` graceful connection drain** so rollouts complete with zero dropped requests.
   - Cluster consensus runs **3-node infrastructure Quasar HA** (`dgx`, `evo`, `van`) for operational leases and all five ZapDB data/messaging planes (Zero Raft) alongside **5-node BFT validators** for chain finality.

## Rationale

Making `Deployment/cloud` 100% stateless (`replicas: 3`, `emptyDir /tmp` only, zero PVCs, zero `hostPath`, single canonical default Pure-PQ ZAP port `:9999` / `zap://cloud.zt` with `ClientSessionCache` and zero toggle env bloat), embedding `hanzoai/oci`, `hanzoai/pkg`, and `/v1/git` without extra pods, serving static SPAs via `hanzoai/spa` on Hanzo S3, isolating untrusted compute/git/SSH into four ephemeral `hanzo-vm` profiles, and unifying KV (`hanzoai/kv` ZAP `302`), SQL, Datastore, Ledger, and Hanzo PubSub / Hanzo Streams (`0x05`, `zap://pubsub.zt`, zero `nats://`/`:8222`) onto a single Zero-Raft `hanzod` Quasar ZapDB plane eliminates split-brain, lateral movement, pod sprawl, and operational drift while keeping the entire cloud substrate composable from a single workstation to a sovereign HA cluster.

## Security Considerations

- **Zero Control-Plane Disk State & Zero Plaintext Listeners:** Restricting `Deployment/cloud` to `emptyDir /tmp` only (zero PVCs, zero `hostPath`), one default Pure-PQ ZAP port (`:9999`, `zap://cloud.zt`, `ML-KEM-1024` + `ML-DSA-65/87`, `NextProtos: nil`, `ClientSessionCache`), zero plaintext internal listeners, and zero toggle env bloat eliminates misconfiguration downgrades and persistent host-disk compromises.
- **No Shared Git/SSH Blast Radius:** Removing `:2222` from `cloud` and retiring `ds/git` guarantees a parser or pack bug in git/SSH executes strictly inside an ephemeral single-repo `hanzo-vm` microVM with scrubbed environment and zero access to control-plane tokens or sibling repositories.
- **100% Pure-PQ Internal Mesh:** All internal `zap://<svc>.zt` links (unified `:9999` and local UDS, zero explicit port numbers in config; e.g., `zap://cloud.zt`, `zap://s3.zt`, `zap://sql.zt`, `zap://kv.zt`, `zap://datastore.zt`, `zap://pubsub.zt`, `zap://dns.zt`, `zap://git.zt`, `zap://dds.zt`, `zap://mpc.zt`, `zap://chain.zt`) enforce `TLS 1.3` + `ML-KEM-1024` + `ML-DSA-65/87` (`NextProtos: nil`, zero plaintext TCP, zero hybrid `X25519MLKEM768`, zero `zap+pq://` scheme soup), paired with global `~zt` split-DNS (`hanzo-dns` / `zap://dns.zt`), RNS `DestHash` announcements, and KMS HSM wrapping to prevent classical downgrade, public DNS leakage, and harvest-now-decrypt-later attacks.
- **Strict Tenant & SuperAdmin Boundaries:** SuperAdmin (`owner == "admin"`, provision-never-promote) remains orthogonal to self-service org admin (`isAdmin`), enforced uniformly from ingress through IAM, stateless audit (`zap://datastore.zt` + `zap://sql.zt`), and `/v1/cd`.

## References

- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0027](./hip-0027-secrets-management-standard.md) — Secrets Management Standard
- [HIP-0054](./hip-0054-zero-trust-architecture-standard.md) — Zero Trust Architecture Standard
- [HIP-0106](./hip-0106-hanzo-plugin-contract.md) — The Hanzo Plugin Contract
- [HIP-0107](./hip-0107-streaming-replication-over-vfs.md) — Streaming Replication over VFS
- [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) — SuperAdmin & Tenant Isolation Model
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport & gRPC Elimination
- [HIP-0144](./hip-0144-where-state-lives.md) — Where State Lives
- [HIP-1122](./hip-1122-deploy-gitops-plane.md) — Deploy — Unified Composable CD Plane (Hanzo, Lux, Zoo & Decentralized Cloud)
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1232](./hip-1232-git-repository-hosting.md) — Git — Repository Hosting
- [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) — Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard
- [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md) — Zero-Raft Native hanzod Quasar HA and Hot-Swappable Bare-Metal hanzo-engine Supervision
- [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) — Unified Binary ZAP Engine with /v1/zap, /v1/ws, /v1/sse, /v1/graphql, and /v1/mcp Adapters
- [HIP-1507](./hip-1507-rootless-zero-duplication-cloud-infrastructure-standard.md) — Rootless, Zero-Duplication Cloud Infrastructure Standard
- [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) — Sovereign Multi-Cloud & Hardware Post-Quantum HSM Standard for Hanzo Cloud
- [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md) — Three-Tier Pure-PQ Internal Network PKI & Zero-Wildcard SPIFFE mTLS Standard
- [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Pure Native Binary PQ ZAP and Binary WebSocket Transport
- [HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md) — RNS Cryptographic Discovery and Federated Zero-Trust DNS
- [HIP-1514](./hip-1514-worker-bee-isolation-two-plane-trust-split.md) — Worker-Bee Isolation and Two-Plane Trust Split (Plane-0 corp-private vs Plane-1 community-oss)
- [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md) — Unified Cross-Architecture ZapDB Storage Engine — Zero-Raft Pluggable 1x Per-Node Storage Plane for KV, Hanzo SQL (zap_tam), Hanzo Datastore, Quasar Ledger, and Hanzo PubSub/Streams

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
