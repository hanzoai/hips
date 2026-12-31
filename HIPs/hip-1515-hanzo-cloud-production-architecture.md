---
hip: 1515
title: "Hanzo Cloud Production Architecture — 1:1 Service Bijection, Quasar ZapDB KV, and Four-Profile Ephemeral hanzo-vm Isolation"
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-12-30
updated: 2026-12-30
requires: HIP-0026, HIP-0027, HIP-0054, HIP-0106, HIP-0107, HIP-0118, HIP-0119, HIP-0120, HIP-0144, HIP-1122, HIP-1146, HIP-1232, HIP-1486, HIP-1498, HIP-1501, HIP-1507, HIP-1509, HIP-1510, HIP-1512, HIP-1513, HIP-1514
---

# HIP-1515: Hanzo Cloud Production Architecture — 1:1 Service Bijection, Quasar ZapDB KV, and Four-Profile Ephemeral hanzo-vm Isolation

## Abstract

This specification is the canonical production architecture record for **Hanzo Cloud** (`api.hanzo.ai/v1`). It unifies four shipped architectural invariants across control plane, storage, compute, git, networking, and continuous delivery:

1. **1:1 `/v1/<svc>` ↔ Repository Bijection:** Every registered `/v1/<svc>` service namespace maps 1:1 to a top-level public repository (`hanzoai/<repo>`) for open-source capabilities or a private enterprise repository (`hanzo-inc` organization) for enterprise-only self-service cloud surfaces. All traffic terminates at the unified `api.hanzo.ai/v1` endpoint with zero `/api/` prefix and zero `v2` version bumps.
2. **Storage Unification (`ZapDB` + `hanzod` Quasar KV):** Native **ZapDB** (`lux.network/zapdb` in Go, `lux-rs/zapdb` in Rust) is the sole embedded key-value engine across Go and Rust (zero BoltDB, Pebble, LevelDB, or RocksDB). Embedded Quasar-replicated ZapDB KV inside `hanzod` (`ZAP_MSG_KV_BIN = 302` on `:9182` with native atomic `CASDEL`, `CASEXTEND`, `RATELIMIT`, and `PUBLISH`) retires separate Valkey pods. All internal transport uses Pure-PQ binary ZAP (`ML-KEM-1024` + `ML-DSA-65/87`, zero JSON/base64 inside binary frames, zero plaintext TCP per [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)), alongside shared fleet data services (`hanzo-sql`, `hanzo-datastore`, `hanzo-kv`, `hanzo-s3`, `hanzo-base`).
3. **Stateless Control Plane & Four-Profile Ephemeral `hanzo-vm` Isolation:** `cloud` operates as a **3/3 active-active stateless control plane** serving `/v1/git/*`, `/v2/*` OCI, and `/v1/ssh/authorize` with **zero embedded `:2222` SSH server in `cloud`** and **zero HA `ds/git` DaemonSet**. Ephemeral **`hanzo-vm`** (`runtimeClassName: kvm` / `vm`, scrubbed environment, automatic idle exit) is the single compute isolation primitive across **four least-privilege profiles**: **`sandbox`**, **`ci-worker`**, **`git-worker`**, and **`ssh-worker`**.
4. **Auth, Secrets, Zero-Trust Networking & Zero-Downtime Delivery:** Hanzo IAM (`hanzo.id`) over native UDS/ZAP, Hanzo KMS (`kms.hanzo.ai`), RNS cryptographic discovery & federated `.zt` DNS ([HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md)) paired with the unified single-tunnel `hanzo link` Zero-Trust SOCKS5 mux, Hanzo Factory CI → canary → `cd.hanzo.ai` zero-downtime rollout invariants (`AlwaysAllow` PDBs, `maxUnavailable: 0`, `preStop` connection drain), and 3-node infrastructure Quasar HA (`dgx`, `evo`, `van`) coupled with 5-node consensus validators.

## Motivation

Cloud platforms accumulate accidental complexity along four seams: namespace-to-repository drift, redundant storage engines and cache pods, privileged stateful git/SSH/CI daemons co-located with control planes, and ad-hoc deployment procedures that cause rollout outages.

Eliminating those four seams simultaneously establishes a minimal, auditable, and strictly orthogonal production architecture where every layer has exactly one canonical implementation and zero legacy shims.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 1:1 `/v1/<svc>` ↔ Repository Bijection

1. **Unified Endpoint:** `api.hanzo.ai/v1` is the sole canonical API endpoint across all first-party capabilities ([HIP-0119](./hip-0119-hanzo-service-conventions.md), [HIP-0128](./hip-0128-resource-surface-standard.md)). Per-app gateway hops, `/api/` prefixes, and `/v2` API version bumps are forbidden; API evolution is strictly additive under `/v1/<svc>`.
2. **Exact Repository Bijection:** Every registered capability `<svc>` served under `/v1/<svc>` MUST correspond 1:1 to a single top-level repository:
   - Open-source capabilities live in `hanzoai/<repo>` (Apache-2.0 / MIT per [HIP-0135](./hip-0135-what-is-public.md) and [HIP-0137](./hip-0137-one-license.md)).
   - Enterprise-only self-service cloud capabilities (multi-tenant billing, plans, operator control surfaces) live in the private `hanzo-inc` organization without build tags or shims in public repositories ([HIP-0130](./hip-0130-open-core-split.md)).
3. **Composition Over Monolith:** Plugins satisfy [HIP-0106](./hip-0106-hanzo-plugin-contract.md) over `zip` and Pure-PQ binary ZAP, declaring their own live routes for runtime discovery rather than linking into a monolithic host binary.
4. **Canonical Chain RPC Paths:** Blockchain RPC endpoints MUST be mounted strictly at `/v1/chain/<alias>/rpc` (e.g., `/v1/chain/c/rpc`, `/v1/chain/q/rpc`, `/v1/chain/hanzo/rpc`, `/v1/chain/zoo/rpc`), never `/ext/` or `/ext/bc/`.

### §2 Storage Unification: Native ZapDB & `hanzod` Quasar KV

1. **Sole Embedded KV Engine (`ZapDB`):** Native **ZapDB** (`lux.network/zapdb` in Go and `lux-rs/zapdb` in Rust) is the **sole** canonical embedded key-value engine across all Hanzo, Lux (`luxdao`), and Zoo services ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §3). `bbolt`/`boltdb`, `pebble`, `leveldb`, and `rocksdb` are prohibited in first-party runtime code.
2. **Embedded Quasar-Replicated ZapDB KV in `hanzod` (Retiring Separate Valkey Pods):**
   - `hanzod` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)) embeds Quasar-replicated ZapDB KV directly on the `:9182` Pure-PQ ZAP coordination port using binary opcode **`ZAP_MSG_KV_BIN = 302`** ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §3).
   - `ZAP_MSG_KV_BIN = 302` implements linearizable, fenced key-value primitives including native atomic **`CASDEL`** (compare-and-delete), **`CASEXTEND`** (compare-and-extend lease TTL), **`RATELIMIT`** (atomic sliding/token-bucket rate limiting), and **`PUBLISH`** (atomic pub/sub fanout).
   - Separate Valkey / Redis pod fleets are retired; `hanzo-kv` and Cloud coordination (`sdk/coord`) execute directly over `hanzod` Quasar ZapDB KV with zero standalone cache cluster sprawl.
3. **Pure-PQ Binary ZAP Wire:** All internal storage, consensus, and service-to-service traffic uses Pure-PQ binary ZAP (`TLS 1.3` + `ML-KEM-1024` + `ML-DSA-65/87`, [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md), [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)) with zero JSON/base64 inside binary frames and zero plaintext TCP.
4. **One Shared Instance per Data Service:** Fleet stateful services follow [HIP-0144](./hip-0144-where-state-lives.md) with exactly one shared instance each — `hanzo-sql` (PostgreSQL), `hanzo-datastore` (ClickHouse), `hanzo-kv` (`hanzod` Quasar ZapDB KV), `hanzo-s3` (native object store), and `hanzo-base` (per-org/per-user SQLite backed by native S3 / `hanzo-sql`) — with zero per-app database instances and zero MongoDB/DocDB. All incremental backups stream once through `hanzo.ai/vfs` ([HIP-0107](./hip-0107-streaming-replication-over-vfs.md)).

### §3 Compute & Git Isolation: Stateless 3/3 `cloud` + Four Ephemeral `hanzo-vm` Profiles

1. **Stateless 3/3 Active-Active `cloud` Control Plane:**
   - `cloud` runs as a **3/3 active-active stateless Deployment** serving `/v1/git/*`, `/v2/*` OCI registry routes, and `/v1/ssh/authorize`.
   - **Zero embedded `:2222` SSH server in `cloud`:** `cloud` MUST NOT bind an embedded SSH daemon or execute host-local `git` pack subprocesses on shared control-plane pods.
   - **Zero HA `ds/git` DaemonSet:** Persistent host-mounted `ds/git` DaemonSets and bare repository disk mounts on shared nodes are retired ([HIP-1232](./hip-1232-git-repository-hosting.md)). Authoritative repository objects and packs persist in `hanzo-s3` coordinated by Quasar ref-write fencing leases.
2. **Single Ephemeral Compute Primitive (`hanzo-vm`):**
   - Every untrusted, tenant-scoped, or repository-scoped execution runs in an ephemeral **`hanzo-vm`** microVM (`runtimeClassName: kvm` / canonical `vm` per [HIP-1146](./hip-1146-sandbox-compute-primitive.md)) with a scrubbed environment (zero host secrets, zero cluster kubeconfig, zero ServiceAccount token) and deterministic **idle exit** returning idle memory consumption to `0 MiB` ([HIP-1507](./hip-1507-rootless-zero-duplication-cloud-infrastructure-standard.md)).
3. **Four Least-Privilege Ephemeral `hanzo-vm` Profiles:**

| Profile | Trigger / Entry Surface | Scope & Isolation Boundary | Ephemeral Lifecycle |
| :--- | :--- | :--- | :--- |
| **`sandbox`** | `/v1/coding` (agentic coding), `/v1/sandbox`, interactive dev | Per-org lease, scrubbed env, short-lived RFC 8693 exchanged IAM token, zero host mounts | Idle exit + lease TTL reap (`0 MiB` idle) |
| **`ci-worker`** | Hanzo Factory `.hanzo/workflows/*.yml` | Per-owner / per-plane isolation ([HIP-1514](./hip-1514-worker-bee-isolation-two-plane-trust-split.md)), scoped build cache & KMS fetch, no cluster credentials | Spawned per job, wiped on exit (`0 MiB` idle) |
| **`git-worker`** | `/v1/git/*` pack/repack/gc & delegated `ssh-worker` sessions | Single-repository scoped microVM operating directly against `hanzo-s3` under Quasar ref-write fence; zero cross-repo disk visibility | Spawned per repo operation, idle exit (`0 MiB` idle) |
| **`ssh-worker`** | Git SSH transport (zero embedded `:2222` in `cloud`) | Post-quantum SSH key exchange (**`mlkem768x25519-sha256`**) + IAM SSH certificate verification via `/v1/ssh/authorize` → delegates repo pack I/O strictly to a single-repo **`git-worker`** | Spawned per SSH session, idle exit (`0 MiB` idle) |

### §4 Auth, Secrets, Networking, and Zero-Downtime Delivery

1. **Hanzo IAM (`hanzo.id`) over UDS/ZAP:** IAM is the sole identity, OAuth2 PKCE, `MLDSA65` JWT, and IAM SSH certificate authority ([HIP-0026](./hip-0026-identity-access-management-standard.md), [HIP-0111](./hip-0111-iam-authentication-standard.md), [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)). Internal services verify identity natively over UDS/ZAP without HTTP auth sidecars or bespoke session schemes.
2. **Hanzo KMS (`kms.hanzo.ai`):** Sole secret custody plane ([HIP-0027](./hip-0027-secrets-management-standard.md), [HIP-0136](./hip-0136-one-secret-one-path.md), [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md)) backed by 3-of-6 / 4-of-6 multi-cloud + local hardware PQ HSM quorums and Three-Tier Pure-PQ SPIFFE mTLS ([HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)).
3. **RNS `.zt` Discovery & Unified Single-Tunnel `hanzo link` ZT SOCKS5 Mux:** Internal services resolve via federated cryptographic `.zt` DNS ([HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md)) with zero public CDN hairpinning, and operator/developer access to `.zt` services (`git@git.hanzo.zt`, internal RPCs, mesh hosts) multiplexes over one authenticated `hanzo link` Zero-Trust SOCKS5 tunnel ([HIP-0054](./hip-0054-zero-trust-architecture-standard.md)).
4. **Zero-Downtime Delivery & HA Topology:**
   - Every production change flows strictly along **Hanzo Factory CI green → canary on a non-live copy → real-request verification → one-at-a-time promotion via `cd.hanzo.ai`** ([HIP-1122](./hip-1122-deploy-gitops-plane.md)).
   - Stateless active-active workloads enforce **`unhealthyPodEvictionPolicy: AlwaysAllow`** PodDisruptionBudgets, **`maxUnavailable: 0`** rolling updates, and **`preStop` graceful connection drain** so rollouts complete with zero dropped requests.
   - Cluster consensus runs **3-node infrastructure Quasar HA** (`dgx`, `evo`, `van`) for operational leases and data planes alongside **5-node BFT validators** for chain finality.

## Rationale

Separating stateless API routing (`cloud` 3/3) from ephemeral single-purpose hardware-virtualized workers (`sandbox`, `ci-worker`, `git-worker`, `ssh-worker`) and collapsing embedded KV + distributed cache onto `hanzod` Quasar ZapDB (`ZAP_MSG_KV_BIN = 302`) eliminates entire classes of split-brain, lateral movement, memory hoarding, and operational drift while keeping the entire cloud substrate composable from a single workstation to a sovereign HA cluster.

## Security Considerations

- **No Shared Git/SSH Blast Radius:** Removing `:2222` from `cloud` and retiring `ds/git` guarantees a parser or pack bug in git/SSH executes strictly inside an ephemeral single-repo `hanzo-vm` microVM with scrubbed environment and zero access to control-plane tokens or sibling repositories.
- **Post-Quantum End-to-End:** Internal ZAP (`ML-KEM-1024` + `ML-DSA-65/87`, `NextProtos: nil`), SSH worker key exchange (`mlkem768x25519-sha256` + short-lived IAM SSH certificates), RNS `DestHash` announcements, and KMS HSM wrapping prevent classical downgrade and harvest-now-decrypt-later attacks.
- **Strict Tenant & SuperAdmin Boundaries:** SuperAdmin (`owner == "admin"`, provision-never-promote) remains orthogonal to self-service org admin (`isAdmin`), enforced uniformly from ingress through IAM and `/v1/cd`.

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

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
