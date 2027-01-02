---
hip: 1486
title: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard
author: Hanzo AI
type: Standards Track
category: Security
status: Final
implementation-go: shipped
created: 2026-12-17
updated: 2026-12-30
requires: HIP-0005, HIP-0036, HIP-0068, HIP-0111, HIP-0119, HIP-0120, HIP-0125, HIP-0135, HIP-0144, HIP-1062, HIP-1146, HIP-1341, HIP-1482
---

# HIP-1486: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard

## Abstract

This specification establishes the mandatory, end-to-end infrastructure and security standard across the Hanzo open-source cloud substrate (`zap-proto.io/go`, `hanzoai/ha`, `lux.network/zapdb`, `lux-rs/zapdb`, `hanzoai/iam`, `hanzoai/tasks`, `hanzoai/ingress`, `hanzoai/cloud`, and `hanzoai/universe`). It closes four fleet-wide operational and cryptographic boundaries with hard, CI-verifiable invariants:

1. **Two-Tier Post-Quantum Cryptography (Ban NIST P-256)**: Internal service, ZAP, Quasar HA, dataservice, ingress-to-backend, and control-plane links MUST negotiate **100% Pure-PQ `TLS 1.3 + FIPS 203 MLKEM1024 + FIPS 204 ML-DSA-65/87`** (`zap-proto.io/go@v1.9.7+`, `hanzo.ai/ha@v1.1.3+`, zero JSON/base64 inside binary frames, zero plaintext TCP); `P-256`, `P-384`, `P-521`, `SecP256r1MLKEM768`, `ECDSA`, `RSA`, `Ed25519`, `X25519`-only, and `TLS 1.2` are banned. External public internet edges MUST enforce **`TLS 1.3` minimum + `X25519MLKEM768` or `MLKEM1024`** with zero `P-256` and zero `TLS 1.2`.
2. **Unified Quasar HA Consensus**: One consensus and leasing plane (`hanzo.ai/ha@v1.1.3+`) governs all infrastructure and network planes (`sql`, `kv`, `s3`, `datastore`, `pubsub`, `git`, `zt`, `cd`, `bridge`, `visor`) across the 3-node infrastructure Quasar HA topology (`dgx`, `evo`, `van`) + 5-node consensus validators with distinct `ChainID` domain separation (`0x48410003`–`0x4841000D` plus deterministic extension IDs), strictly monotonic fencing tokens, and fail-closed demotion. Standalone Raft, Sentinel, ZooKeeper, and classic multi-cluster `etcd` sprawl are banned.
3. **Native ZapDB Embedded Storage (`lux.network/zapdb` / `lux-rs/zapdb`) & `hanzod` Quasar KV**: Native **ZapDB** (`lux.network/zapdb` in Go, `lux-rs/zapdb` in Rust) is the sole canonical embedded key-value engine across Go and Rust (LSM/MVCC, lock-free concurrent reads, atomic `WriteBatch`); **BoltDB (`bbolt`), Pebble, LevelDB, and RocksDB** are banned in all first-party runtime paths (with legacy BoltDB files permitted solely as a one-shot startup migration with `.bolt.bak` archival). Embedded Quasar-replicated ZapDB KV inside `hanzod` (`ZAP_MSG_KV_BIN = 302` on `zap://kv.zt` `:9999` / UDS with native atomic `CASDEL`, `CASEXTEND`, `RATELIMIT`, and `PUBLISH`) retires separate Valkey pods.
4. **Native Hanzo IAM & Workload Discipline**: Per-caller Hanzo IAM (`hanzo.id`) JWTs with least-privilege OAuth scopes only (static hardcoded machine/reader subjects banned); one canonical multi-arch container workload (`DaemonSet`/`StatefulSet`/`Deployment` with Kubernetes Downward API and digest-pinned images exclusively from the sovereign, S3-backed, IAM-gated `oci.hanzo.ai` registry — `oci.hanzo.ai/hanzoai/*`, `oci.hanzo.ai/luxdao/*`, `oci.hanzo.ai/zooai/*` — prohibiting external third-party registries such as `ghcr.io` for production) per service; mandatory sovereign package publication of all first-party packages (npm `@hanzo/*`/`@luxdao/*`/`@zooai/*`, PyPI, Go modules, Cargo crates, Helm charts) to the S3-backed, IAM-gated **`pkg.hanzo.ai`** registry (with public registries such as `registry.npmjs.org` and `pypi.org` permitted as secondary public distribution mirrors, never as the sole authoritative home); one scheduler (`hanzoai/tasks` `cron.hanzo.ai` ConfigMaps, zero host systemd timers or `/etc/cron.d`); and **`hanzo-vm` ONLY** microVM isolation (`hanzoai/vm` `v2.2.15`, **`RuntimeClass/vm`** / `kvm` -> `handler: hanzo-vm`, pure-Rust **`hanzo-container`** CRI replacing `containerd`/`runc`, scrubbed env, idle exit, across four least-privilege profiles **`sandbox`**, **`ci-worker`**, **`git-worker`**, **`ssh-worker`**, retiring embedded `:2222` in `cloud` and HA `ds/git` per [HIP-1146](./hip-1146-sandbox-compute-primitive.md) and [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)).

## Motivation

Prior proposals defined individual planes — post-quantum primitives ([HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md), [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)), ZAP transport ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)), Quasar HA fencing ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)), state ranking ([HIP-0144](./hip-0144-where-state-lives.md)), IAM wire contracts ([HIP-0111](./hip-0111-iam-authentication-standard.md)), durable workflows ([HIP-1062](./hip-1062-tasks-the-durable-run.md)), and microVM sandboxes ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)) — but left transitional loopholes that silently re-introduced fragile legacy patterns:

1. **Classical and NIST P-curve downgrade risk**: Transitional hybrid exceptions allowed `P-256`, `SecP256r1MLKEM768`, `ECDSA`, `RSA`, `Ed25519`, and `TLS 1.2` to persist on internal east-west connections and TLS termination points.
2. **Embedded storage lock contention**: Legacy BoltDB (`go.etcd.io/bbolt`) single-writer page locking and whole-file `fsync` stalls (`16.75 ms` per `WriteTx` on Apple M1 Max) bottlenecked high-frequency metadata, DNS, queue, and lease stores by more than three orders of magnitude relative to LSM/MVCC storage.
3. **Consensus and scheduler fragmentation**: Deploying separate Raft/Sentinel/ZooKeeper/etcd committees per service or ad-hoc host `systemd` timers / `/etc/cron.d` entries creates invisible failure surfaces outside Kubernetes and `hanzoai/tasks`.
4. **Static subjects and per-host workload drift**: Hardcoded machine/reader subjects (`forge-reader`, `READER_SUBJECT`, `MACHINE_SUBJECT`), per-host suffixed Kubernetes manifests, hardcoded LAN IP literals, host-mounted binaries, and unisolated `runc` build runners break zero-trust auditability, multi-arch portability, and tenant isolation.

This HIP closes every loophole with a single, shipped, hardware-benchmarked standard.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

### 1. Two-Tier Post-Quantum Cryptography Standard (Ban P-256)

Every TLS and transport listener in the Hanzo ecosystem belongs to exactly one of two tiers. Classical-only TLS, NIST prime-field elliptic curves (`P-256`, `P-384`, `P-521`), and `TLS 1.2` or earlier are forbidden across both tiers.

| Tier | Boundary | Minimum TLS | Required Key Exchange (KEM) | Required Certificates & Signatures | Banned Primitives (MUST NOT) |
|---|---|---|---|---|---|
| **Tier 1 (Internal)** | All ZAP links, Quasar HA voters, dataservices (`sql`, `kv`, `s3`, `datastore`, `pubsub`, `git`, `zt`, `cd`, `bridge`, `visor`), `hanzoai/cloud`, ingress-to-backend upstreams, control-plane RPC | `TLS 1.3` (`0x0304`) | **Pure FIPS 203 `MLKEM1024`** only | **Pure FIPS 204 `ML-DSA-65` or `ML-DSA-87`** (`x509.MLDSA`, `MLDSA65` / `MLDSA87`) | `P-256`, `P-384`, `P-521`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`, `X25519`-only, `X25519MLKEM768` (internal), `ECDSA`, `RSA`, `Ed25519`, `TLS 1.2` or older |
| **Tier 2 (External Edge)** | Public internet edge (`hanzoai/ingress`, public HTTPS APIs, browser/CLI edge listeners) | `TLS 1.3` (`0x0304`) | **`X25519MLKEM768` or `MLKEM1024`** | CA-trusted public leaf certs (migrating to FIPS 204 `ML-DSA` as browser trust stores adopt it); zero NIST P-curve KEMs | `P-256`, `P-384`, `P-521`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`, `TLS 1.2` or older, weak ciphers |

#### 1.1 Tier 1 Internal Pure-PQ Enforcement (`zap-proto.io/go@v1.9.7+`)

1. **Mandatory pure-PQ mTLS**: Every internal network dialer and listener MUST require mutual TLS 1.3 with `CurvePreferences = []tls.CurveID{tls.MLKEM1024}` and FIPS 204 `ML-DSA-65` or `ML-DSA-87` peer and chain certificates issued by Hanzo CA ([HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)).
2. **Post-handshake state verification**: Every internal connection MUST pass `transport.VerifyPurePQTLSState(state)` (`zap-proto.io/go/transport@v1.9.7+`), which verifies:
   - `state.Version == tls.VersionTLS13`
   - `state.CurveID == tls.MLKEM1024`
   - `len(state.PeerCertificates) > 0` and every peer certificate and verified chain certificate satisfies `transport.IsPQCert(cert)` (`PublicKeyAlgorithm == x509.MLDSA` with `MLDSA65` or `MLDSA87` for production workloads).
3. **Fail-closed rejection**: Any internal peer attempting `TLS 1.2`, classical curves (`P-256`, `P-384`, `P-521`, `X25519`), NIST P-curve hybrids (`SecP256r1MLKEM768`, `SecP384r1MLKEM1024`), classical hybrids (`X25519MLKEM768`), or classical certificates (`ECDSA`, `RSA`, `Ed25519`) MUST be rejected immediately with `transport.ErrPurePQRequired`. Silent downgrade is FORBIDDEN.
4. **In-cluster loopback and UDS**: Same-process calls require no transport; same-machine plugin hops SHOULD use ZAP over Unix Domain Sockets ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) §6); every TCP/QUIC network hop MUST enforce Tier 1 Pure-PQ mTLS.

#### 1.2 Tier 2 External Public Edge Enforcement (`hanzoai/ingress`)

1. **TLS 1.3 floor**: Public edge listeners MUST set `MinVersion = tls.VersionTLS13` and MUST NOT negotiate `TLS 1.2`, `TLS 1.1`, or `TLS 1.0`.
2. **Approved PQ key exchange**: Public edge `CurvePreferences` MUST advertise only `[]tls.CurveID{tls.X25519MLKEM768, tls.MLKEM1024}` (ordered for modern browser and CLI compatibility while enabling pure `MLKEM1024` clients).
3. **Zero NIST P-curves**: `CurveP256`, `CurveP384`, `CurveP521`, `SecP256r1MLKEM768`, and `SecP384r1MLKEM1024` MUST NOT appear in edge `CurvePreferences` or TLS policy configurations. Edge ingress termination MUST validate negotiated handshakes against `transport.VerifyPQTLSState` where PQ-enforced endpoints are exposed.

### 2. Unified Quasar HA Consensus (`hanzo.ai/ha@v1.1.3+`)

Every Hanzo deployment MUST run exactly **one** consensus and writer-leasing plane — `hanzo.ai/ha@v1.1.3+` backed by `lux.network/consensus/protocol/quasar` ([HIP-0125](./hip-0125-consensus-plugin-placement-platform.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)) — across all infrastructure, control, and data planes.

#### 2.1 Domain-Separated `ChainID` Registry

Every Quasar `WeightedQuorumCert` (`ML-DSA-65`, FIPS 204 signing context `Hanzo/HA/Quasar/v1`, `DefaultNetworkID = 0x48414E5A`, `DefaultProfileID = 0x48410100`) MUST bind its plane's unique `uint32` `ChainID` inside `QuorumMessageEnvelope` so a certificate signed for one plane can never be replayed in another:

| Plane / Domain Constant | Domain String | `ChainID` (`uint32`) | Authority Scope |
|---|---|---|---|
| `DomainCloud` | `cloud` | `0x48410001` | Control-plane singletons and `hanzoai/cloud` coordination |
| `DomainIngress` | `ingress` | `0x48410002` | `hanzoai/ingress` `quasarHA` route updates and active drain fences |
| `DomainDataSQL` | `data.sql` | `0x48410003` | `hanzoai/sql` primary writer lease and failover epochs |
| `DomainDataKV` | `data.kv` | `0x48410004` | `hanzoai/kv` primary writer lease and AOF/replica fences |
| `DomainDataS3` | `data.s3` | `0x48410005` | `hanzoai/s3` master/filer metadata lease and placement versions |
| `DomainDataDatastore` | `data.datastore` | `0x48410006` | `hanzoai/datastore` `LP-0400` Keeper adapter and DDL coordination |
| `DomainDataBase` | `data.base` | `0x48410007` | `hanzoai/base` per-tenant shard placement and writer leases |
| `DomainChain` | `chain` | `0x48410008` | Chain validator checkpoint attestation (`QCTypeChainCheckpoint`) |
| `DomainGit` | `service.git` | `0x48410009` | `hanzoai/git` repository ref-write lease and pre-receive fence |
| `DomainZT` | `service.zt` | `0x4841000A` | `hanzoai/zt` zero-trust controller authority and enrollment lease |
| `DomainPubSub` | `data.pubsub` | `0x4841000B` | `hanzoai/pubsub` broker leader and partition ownership leases |
| `DomainCD` | `service.cd` | `0x4841000C` | `hanzoai/cd` GitOps reconciler lock and deployment promotion fence |
| `DomainBridge` | `service.bridge` | `0x4841000D` | Cross-chain bridge relayer/signer coordination lease |
| Extension planes (e.g., `service.visor`) | `service.visor` | `uint32(SHA-256("hanzo/ha/domain/v1:" + domain)[:4])` | `hanzoai/visor` autoscaler/fleet placement leader (sentinel `0x4841FFFF` if hash prefix is zero) |

#### 2.2 Fencing, Fail-Closed Demotion, and Banned Consensus Sprawl

1. **Monotonic fencing tokens**: Every lease grant carries a strictly monotonic `uint64` epoch enforced by `ha.EpochFence` across Ingress, Writer, and Storage boundaries ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §1.4).
2. **Fail-closed demotion**: Whenever quorum is lost, a lease renewal fails, or a peer presents a higher certified epoch, the coordinator MUST immediately invoke synchronous demotion (`DemoteOnQuorumLoss`), revoke local write authorization, and reject mutations (`503` / `ERR_STALE_EPOCH`).
3. **Sole coordination authority (`:9999` / UDS) and banned consensus islands**: **Quasar Pure-PQ ZAP (`:9999` / UDS)** is the sole coordination authority across every cluster plane. First-party services MUST NOT deploy independent consensus committees or redundant distributed locks — specifically standalone `hashicorp/raft`, `NuRaft`, Redis/Sentinel locks, standalone Apache ZooKeeper, or standalone `etcd` clusters. Kubernetes control-plane compatibility (`:2379`, `hanzoai/kine`) is retained strictly until its last upstream K3s consumer migrates; Datastore coordination rides the `LP-0400` Keeper wire adapter over the same Quasar group.

### 3. Native `lux.network/zapdb` Embedded Storage Standard (Ban `bbolt`)

#### 3.1 Sole Canonical Embedded KV Engine

`lux.network/zapdb` (`v1.10.7+`) is the **sole canonical embedded key-value storage engine** for all first-party Go services that require local, embedded KV persistence (coordination metadata, WAL indexes, DNS zone stores, local durable queues, state caches, and node ledgers).

Normative properties provided by `lux.network/zapdb`:

- **LSM-tree with MVCC snapshots**: Lock-free concurrent readers never block writers, and write transactions avoid global B+tree page locks.
- **Atomic `WriteBatch` commits**: Multi-key updates commit atomically with deterministic durability semantics and streaming replication compatibility ([HIP-0107](./hip-0107-streaming-replication-over-vfs.md), [HIP-0302](./hip-0302-encrypted-sqlite-replication-standard.md)).
- **Coexistence with [HIP-0144](./hip-0144-where-state-lives.md)**: Per-tenant relational/application state remains Rank 1 encrypted SQLite (`hanzoai/base`); embedded binary KV persistence uses `lux.network/zapdb`.

#### 3.2 Ban on Legacy Embedded KV Libraries

The following embedded KV engines are **MUST NOT / BANNED** for all first-party Go and Rust runtime storage paths (replaced solely by native ZapDB: `lux.network/zapdb` in Go and `lux-rs/zapdb` in Rust):

- `go.etcd.io/bbolt`, `github.com/boltdb/bolt`, `github.com/hashicorp/raft-boltdb` (BoltDB)
- `github.com/cockroachdb/pebble` (Pebble)
- `github.com/syndtr/goleveldb` / LevelDB
- RocksDB (`rocksdb`, `rust-rocksdb`)

#### 3.3 Bounded Legacy BoltDB One-Shot Migration Exception

Existing deployments that carry legacy BoltDB data files MAY include an isolated, startup-only migration helper subject to all five constraints:

1. **Startup-only trigger**: Executes once at startup only when a legacy `.bolt` / `.db` BoltDB file exists and the target `zapdb` directory has not yet been marked migrated.
2. **Read-only source open**: Opens the legacy file read-only, streams every bucket and key-value pair into `zapdb` using atomic `WriteBatch` chunks, and verifies key count and digest parity before committing the migration marker.
3. **Archival rename**: Immediately renames the legacy source file to `<original>.bolt.bak` (mode `0600`) upon verified completion so subsequent startups never reopen BoltDB.
4. **Zero runtime usage**: No request handler, background worker, or consensus path MAY import or invoke BoltDB at runtime.
5. **Isolated package boundary**: The one-shot reader MUST live in an explicitly named migration package (e.g., `internal/migratebolt`) excluded from runtime builds once legacy files are retired.

### 4. Native Hanzo IAM & Workload Discipline

#### 4.1 Pure Native Hanzo IAM (`hanzo.id`) Authentication

1. **Per-caller JWT + OAuth scopes only**: Every human user, agent, CI job, and internal service caller MUST authenticate with a short-lived Hanzo IAM (`hanzo.id` / brand origin per [HIP-0111](./hip-0111-iam-authentication-standard.md)) JWT carrying explicit least-privilege OAuth scopes (e.g., `repo:read`, `repo:write`, `factory:dispatch`, via RFC 6749 `client_credentials` or RFC 8693 token exchange).
2. **Banned static subjects**: Hardcoded static machine or reader subject identifiers — specifically `forge-reader`, `READER_SUBJECT`, `MACHINE_SUBJECT`, and any shared static subject string or env-var allowlist that bypasses per-caller IAM scope evaluation — are **MUST NOT / BANNED** in source code, manifests, and runtime configuration.
3. **Fail-closed authorization**: Requests missing a valid IAM JWT, carrying an unverified issuer/audience, or lacking the required OAuth scope MUST fail closed with HTTP `401` / `403` (or ZAP unauthorized error).

#### 4.2 One Canonical Multi-Arch Container Workload & Sovereign Registries (`oci.hanzo.ai` / `pkg.hanzo.ai`)

1. **Single workload manifest & sovereign `oci.hanzo.ai` registry only**: Every cluster service MUST be defined by exactly **one** canonical Kubernetes workload (`DaemonSet`, `StatefulSet`, or `Deployment`) using multi-arch (`linux/amd64` and `linux/arm64`) OCI images served **exclusively** from the sovereign, S3-backed, Hanzo IAM-gated **`oci.hanzo.ai`** registry under canonical organization namespaces (`oci.hanzo.ai/hanzoai/*`, `oci.hanzo.ai/hanzo-inc/*`, `oci.hanzo.ai/luxdao/*`, `oci.hanzo.ai/zooai/*`) and pinned by immutable SHA-256 digest (`oci.hanzo.ai/<org>/<service>@sha256:...`). External third-party container registries — specifically `ghcr.io` — are **MUST NOT / BANNED** for production deployments across Hanzo, Lux, and Zoo, and floating tags (`:latest`, `:main`, or unpinned semver) MUST be rejected by deployment admission and CI gates.
2. **Sovereign `pkg.hanzo.ai` package registry (mandatory authoritative home)**: Every first-party package across Hanzo, Lux, and Zoo — including npm packages (`@hanzo/*`, `@luxdao/*`, `@zooai/*`), PyPI distributions, Go modules, Cargo crates, and Helm charts — MUST be published to the sovereign, S3-backed, Hanzo IAM-gated **`pkg.hanzo.ai`** registry ([HIP-1144](./hip-1144-registry-artifact-control-plane.md)). Public upstream registries (`registry.npmjs.org`, `pypi.org`, `crates.io`, `proxy.golang.org`) remain **PERMITTED** solely as secondary public distribution mirrors alongside `pkg.hanzo.ai` and **MUST NEVER** serve as the sole authoritative home for any first-party release; internal CI/CD and cluster builds MUST be able to resolve every first-party package directly from `pkg.hanzo.ai`.
3. **Downward API node binding**: Node identity, host bind IP, and failure-domain topology MUST be injected dynamically through the Kubernetes Downward API (`status.hostIP`, `spec.nodeName`, `metadata.namespace`) and declarative DNS/ConfigMaps — never baked into images or manifests.
4. **Banned per-host drift**: Per-host suffixed workload copies (`<service>-<hostname>` / `<service>-<node>`), hardcoded private RFC 1918 LAN IP literals in manifests or source, and `hostPath`-mounted host binaries are **MUST NOT / BANNED**.

#### 4.3 One Scheduler (`hanzoai/tasks` / `cron.hanzo.ai`)

1. **Single declarative schedule authority**: All recurring maintenance, reconciliation, compaction, backup verification, and tenant schedules MUST be registered with `hanzoai/tasks` ([HIP-1062](./hip-1062-tasks-the-durable-run.md)) via declarative `cron.hanzo.ai` Kubernetes ConfigMaps or `/v1/workflow` schedule APIs.
2. **Banned host cron sprawl**: Ad-hoc host `systemd` timers (`*.timer`), per-user `crontab` entries, and `/etc/cron.d/*` scripts on cluster nodes are **MUST NOT / BANNED**.

#### 4.4 `hanzo-vm` ONLY MicroVM Isolation (`RuntimeClass/vm`)

1. **Hardware-virtualized isolation mandatory (`hanzo-vm` ONLY)**: Every untrusted workload — including CI/CD builds ([HIP-0036](./hip-0036-ci-cd-build-system-standard.md)), Factory runners, agent tool executions, and multi-tenant sandboxes ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2.1) — MUST run exclusively inside **`hanzo-vm`** (`hanzoai/vm` **`v2.2.15`**) microVMs using the canonical **`RuntimeClass/vm`** (`runtimeClassName: vm`, **`handler: hanzo-vm`**, node label `hanzo.ai/vm=true`; deprecated migration alias `kvm`), backed by the pure-Rust **`hanzo-container`** CRI (`https://git.hanzo.ai/hanzoai/vm` `crates/hanzo-container`, replacing `containerd`/`runc`, distinct from **Hanzo Kata**, Hanzo's agentic orchestration product). `hanzo-vm` runs natively on Linux KVM (`vm-linux`), macOS Apple Virtualization.framework (`vm-darwin`), and Windows Hypervisor Platform (`WHPX`) with **`ZAP1`** (`ZAP\x01`) fabric (`zap+unix://` + `zap+vsock://`, zero `ttrpc`/protobuf/JSON-in-ZAP), **SHA-384 measured boot** (`vm-measure`), **sealed checkpoints**, **immutable SquashFS/EROFS + `overlayfs`**, **`io_uring` `virtio-blk`**, and **`vm-store` crash-safe WAL + fenced running generations**. (External protobuf/gRPC edges elsewhere in the ecosystem stay confined to **`zap-proto.io/protobuf`** / `zap-proto.io/protobuf/grpcbridge`, with **`zap-proto.io/pb2zap`** strictly as the mechanical CLI conversion tool per [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md).)
2. **Banned runtimes for untrusted workloads**: Kata Containers (`kata-clh`, `kata-fc`, `kata-qemu`), `cloud-hypervisor`, `vm-ch`, `virtiofsd`, `runsc`/gVisor, transitional `hanzoai/kvm`, QEMU, and unisolated host-kernel `runc` containers are **MUST NOT / BANNED** for untrusted builds, runners, or tenant sandboxes. Admission policy MUST reject untrusted pods lacking `runtimeClassName: vm` (or the deprecated `kvm` alias strictly during live node cutover under [HIP-1146](./hip-1146-sandbox-compute-primitive.md)).

### 5. Verified Hardware Benchmark Receipts

All measurements below were collected on `Apple M1 Max` (arm64, 10-core) running `go1.27.1` on `2026-12-17` against the shipped canonical modules (`zap-proto.io/go@v1.9.7`, `hanzo.ai/ha@v1.1.3`, `lux.network/zapdb@v1.10.7`):

| Subsystem | Metric | Measured Result | Baseline / Reference | Reproducible Command |
|---|---|---|---|---|
| **Pure-PQ ZAP Transport** (`zap-proto.io/go@v1.9.7`) | Pure-PQ mTLS handshake (`TLS 1.3 + MLKEM1024 + ML-DSA-65`) | **`2.04 ms`** | Full mutual FIPS 203 + FIPS 204 handshake | `go test -bench=BenchmarkPurePQHandshake -benchmem ./transport` |
| **Pure-PQ ZAP Transport** (`zap-proto.io/go@v1.9.7`) | Parallel ZAP unary RPC throughput | **`46.9k ops/s`** | Over Pure-PQ mTLS pooled transport | `go test -bench=BenchmarkPurePQUnaryParallel -benchmem ./transport` |
| **Pure-PQ ZAP Transport** (`zap-proto.io/go@v1.9.7`) | Peak ZAP stream throughput | **`750 MB/s`** | Sustained Pure-PQ TLS 1.3 stream | `go test -bench=BenchmarkPurePQStream -benchmem ./transport` |
| **Quasar HA Consensus** (`hanzo.ai/ha@v1.1.3`) | 3-of-4 `ML-DSA-65` `WeightedQuorumCert` verify | **`1.03 ms`** | FIPS 204 threshold verification (`quasarha`) | `go test -bench=BenchmarkQuasarVerify3of4 -benchmem ./quasarha` |
| **Quasar HA Consensus** (`hanzo.ai/ha@v1.1.3`) | Certified Quasar HA failover | **`3.43 ms`** | End-to-end epoch advance + cert verification | `go test -bench=BenchmarkCertifiedFailover -benchmem ./adapters` |
| **ZapDB Embedded KV** (`lux.network/zapdb@v1.10.7`) | Single `WriteTx` commit latency | **`8.2 µs`** | Legacy `go.etcd.io/bbolt`: `16.75 ms` (**`2,033×`** faster) | `go test -bench=BenchmarkWriteTx -benchmem .` |

## Rationale

- **Pure-PQ internally, `X25519MLKEM768` / `MLKEM1024` externally**: Hanzo controls both ends of every internal connection, so internal links require zero classical fallback and can immediately enforce 100% FIPS 203 `MLKEM1024` + FIPS 204 `ML-DSA-65/87` at `2.04 ms` handshake and `750 MB/s` stream speed. External public internet edges must serve modern web browsers and CLI tools whose TLS 1.3 stacks negotiate `X25519MLKEM768` or `MLKEM1024` while still eliminating `P-256` and `TLS 1.2` completely.
- **Banning NIST P-curves (`P-256`/`P-384`/`P-521` and `SecP256r1MLKEM768`)**: Eliminating all NIST elliptic curves from every TLS preference list removes curve-downgrade ambiguity and standardizes the entire fleet on audited lattice cryptography (`ML-KEM`, `ML-DSA`) with `X25519MLKEM768` solely at the public browser edge.
- **Replacing `bbolt`/Pebble/LevelDB/RocksDB with `lux.network/zapdb` / `lux-rs/zapdb`**: An `8.2 µs` LSM/MVCC `WriteTx` vs `16.75 ms` in `bbolt` (`2,033×`) removes the primary latency cliff on single-node and HA control-plane storage while retaining embedded zero-daemon simplicity and lock-free reads.
- **One Quasar plane, one workload, one scheduler, one KVM isolation boundary**: Every duplicate coordinator, per-host manifest copy, host cron timer, or static reader subject creates an unaudited parallel control path. Enforcing one canonical mechanism per concern collapses operational surface area and makes security audits mechanical.

## Security Considerations

1. **Harvest-now-decrypt-later & downgrade attacks**: Enforcing `VerifyPurePQTLSState` internally and `TLS 1.3` + `X25519MLKEM768`/`MLKEM1024` externally prevents passive ciphertext harvesting and active classical downgrade attacks across every hop.
2. **Cross-plane certificate replay**: Distinct `ChainID` values (`0x48410001`–`0x4841000D` + hashed extensions) bound into every `QuorumMessageEnvelope` ensure a Quasar quorum certificate issued for one plane (e.g., `data.kv`) is cryptographically invalid on any other plane (e.g., `data.sql` or `service.git`).
3. **Privilege escalation via static subjects**: Banning `forge-reader`, `READER_SUBJECT`, and `MACHINE_SUBJECT` ensures every repository, factory, and API read is attributed to a revocable, scope-bounded Hanzo IAM principal with full audit lineage.
4. **Container escape on untrusted workloads**: Requiring `runtimeClassName: vm` (`handler: hanzo-vm`, backed exclusively by `hanzo-vm` `v2.2.15` and pure-Rust `hanzo-container` CRI over native `ZAP1` with SHA-384 measured boot and immutable SquashFS/EROFS + `overlayfs` per [HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2.1) prevents kernel-sharing container escapes from untrusted CI builds, agent code execution, and tenant sandboxes, while banning Kata (`kata-clh`, `kata-fc`, `kata-qemu`), `cloud-hypervisor`, `vm-ch`, `virtiofsd`, `runsc`/gVisor, and QEMU eliminates external VMM and sidecar attack surface.
5. **Supply-chain & binary tampering**: Serving digest-pinned multi-arch images exclusively from the sovereign, S3-backed, IAM-gated `oci.hanzo.ai` registry (`oci.hanzo.ai/{hanzoai,luxdao,zooai}/<service>@sha256:...`), prohibiting external third-party container registries such as `ghcr.io` in production, mandating authoritative publication of all first-party packages (npm `@hanzo/*`/`@luxdao/*`/`@zooai/*`, PyPI, Go modules, Cargo crates, Helm charts) to the sovereign, S3-backed, IAM-gated `pkg.hanzo.ai` registry (with `registry.npmjs.org` and `pypi.org` permitted only as secondary public mirrors), and banning `hostPath`-mounted host binaries ensure full sovereign custody over every running pod and package artifact.

## Conformance

A Hanzo repository or cluster deployment conforms to HIP-1486 if and only if all six automated checks pass:

1. **Pure-PQ internal TLS gate**: Internal ZAP and Quasar HA tests assert that `VerifyPurePQTLSState` accepts `TLS 1.3 + MLKEM1024 + ML-DSA-65/87` and rejects `TLS 1.2`, `P-256`, `SecP256r1MLKEM768`, `X25519`, `ECDSA`, `RSA`, and `Ed25519` with `ErrPurePQRequired`.
2. **Edge TLS gate**: Public ingress listeners negotiate `TLS 1.3` with `X25519MLKEM768` or `MLKEM1024` and refuse `TLS 1.2` and NIST P-curve handshakes.
3. **Zero `bbolt` runtime gate**: Source scan across first-party non-migration `.go` files finds zero imports of `go.etcd.io/bbolt`, `github.com/boltdb/bolt`, or `github.com/hashicorp/raft-boltdb`.
4. **Zero static IAM subject gate**: Static scan across source and manifests finds zero occurrences of `forge-reader`, `READER_SUBJECT`, or `MACHINE_SUBJECT`.
5. **Workload, sovereign registry & scheduler hygiene gate**: Cluster manifest validation verifies zero per-host suffixed workload duplicates, zero hardcoded RFC 1918 LAN IP literals, zero `hostPath` binary mounts, digest-pinned `oci.hanzo.ai` images exclusively (`oci.hanzo.ai/{hanzoai,luxdao,zooai}/*@sha256:...`, with zero `ghcr.io` or other external third-party registry references in production), release pipeline publication of all first-party packages (npm `@hanzo/*`/`@luxdao/*`/`@zooai/*`, PyPI, Go modules, Cargo crates, Helm charts) to sovereign `pkg.hanzo.ai` (never solely to external public registries such as `registry.npmjs.org` or `pypi.org`), and zero host `systemd` timers or `/etc/cron.d` jobs outside `hanzoai/tasks` (`cron.hanzo.ai`).
6. **MicroVM isolation gate**: Kubernetes admission validation verifies that 100% of untrusted build, runner, and sandbox pods specify `runtimeClassName: vm` (`handler: hanzo-vm`, or deprecated `kvm` alias strictly during live node cutover) with zero Kata (`kata-clh`, `kata-fc`, `kata-qemu`), zero `cloud-hypervisor`/`vm-ch`/`virtiofsd`, zero `runsc`/gVisor, and zero untrusted `runc` execution.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0036](./hip-0036-ci-cd-build-system-standard.md) — CI/CD Build System Standard
- [HIP-0068](./hip-0068-ingress-standard.md) — Ingress Standard
- [HIP-0111](./hip-0111-iam-authentication-standard.md) — Hanzo IAM Authentication Standard
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport & gRPC Elimination
- [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md) — Consensus-Backed Plugin-Placement Platform
- [HIP-0135](./hip-0135-what-is-public.md) — What Is Public
- [HIP-0144](./hip-0144-where-state-lives.md) — Where State Lives
- [HIP-1062](./hip-1062-tasks-the-durable-run.md) — Workflow — The Durable Run (`hanzoai/tasks`)
- [HIP-1144](./hip-1144-registry-artifact-control-plane.md) — Registry — The Artifact Control Plane (`oci.hanzo.ai` and `pkg.hanzo.ai`)
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute (`hanzo-vm` ONLY `v2.2.15`, `RuntimeClass/vm` -> `handler: hanzo-vm`, pure-Rust `hanzo-container` CRI over native `ZAP1`)
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA — Post-Quantum PKI and Zero-Trust Workload Identity
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- NIST FIPS 203 — Module-Lattice-Based Key-Encapsulation Mechanism Standard (`ML-KEM`)
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (`ML-DSA`)
- Engineering Report — [Hanzo Vertical Agentic Cloud](https://papers.hanzo.ai/pdfs/hanzo-vertical-agentic-cloud.pdf) (2026-12-19, Hanzo Research Paper)
- Paper II — [ZAP: A Binary Transport for Secure, Low-Overhead RPC](https://papers.hanzo.ai/pdfs/zap-binary-transport.pdf) (2026-12-19, Hanzo Research Paper)
- Paper V — [Resource Efficiency in Integrated Cloud Data Services](https://papers.hanzo.ai/pdfs/cloud-data-services.pdf) (2026-12-20, Hanzo Research Paper)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
