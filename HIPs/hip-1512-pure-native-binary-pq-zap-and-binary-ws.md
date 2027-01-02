---
hip: 1512
title: Pure Native Binary PQ ZAP and Binary WebSocket Transport
author: Hanzo AI Team
type: Standards Track
category: Core
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-12-30
updated: 2026-12-31
requires: HIP-0005, HIP-0106, HIP-0114, HIP-0120, HIP-0122, HIP-1341
---

# HIP-1512: Pure Native Binary PQ ZAP and Binary WebSocket Transport

## Abstract

This specification defines **Pure Native Binary PQ ZAP (v2)** and the **Native
Binary WebSocket (`/v1/ws`)** edge transport across the canonical Hanzo
transport and service repositories (`zap-proto/go`, `zap-proto/zip`,
`hanzoai/node`, `hanzoai/k3s`, `hanzoai/gateway`, and `hanzoai/ingress`). It
completes wire convergence across the entire stack by replacing all legacy
`gRPC`, `ttrpc`, `kine.sock`, `ZooKeeper`/`NuRaft`, `zap-proto.io/http`,
`zap-stream/1`, `nats://` / `nats-route://` / plaintext `:8222`, and UTF-8
Server-Sent Events (SSE) transports with one uniform binary frame protocol
(`[be32 len][ZAP\0 v2]`) carrying `0x82` (`OpRequest`), `0x83` (`OpResponse`),
and `0x84` (`StreamFrame`) over Strict Pure-PQ TLS 1.3 (`ML-KEM-1024` + FIPS
204 `ML-DSA-65`, empty ALPN `NextProtos: nil`).

It locks in the **single canonical URI scheme `zap://`** defaulting
unconditionally to fail-closed Pure Native Binary PQ ZAP on the **single
default port `:9999`** (analogous to `https://` defaulting to `:443`), so
canonical Zero-Trust service URLs carry **zero port numbers** and **zero scheme
soup** (`zap://cloud.zt`, `zap://s3.zt`, `zap://sql.zt`, `zap://kv.zt`,
`zap://datastore.zt`, `zap://pubsub.zt`, `zap://dns.zt`, `zap://git.zt`,
`zap://dds.zt`, `zap://mpc.zt`, `zap://chain.zt`). It further specifies the
unified `:9999` Pure-PQ ZAP node multiplexer (and local UDS) uniting Quasar Tree
(`0x39`–`0x3D`), Leases (`0x40`–`0x45`), RNS Mesh (`0x55`–`0x56`), and
Chain/Service RPC (`0x82`–`0x84`) on a single mTLS connection, the direct
in-process `k3s` `storage.Interface` + `WatchHub` eliminating `kine.sock`, and
`/v1/ws` carrying raw ZAP frames in RFC 6455 `BinaryMessage` packets at the
browser and client edge.

## Motivation

Earlier iterations of the Hanzo transport stack eliminated first-party gRPC
([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)) but left
behind transitional envelopes and subsystem-specific RPC shims:

1. **Envelope & ALPN Fragmentation**: `zap-proto.io/http` wrapped HTTP/1.1 text
   headers inside ZAP frames, while `zap-stream/1` relied on TLS ALPN protocol
   switching. Maintaining separate unary and streaming wire paths duplicated
   parsers, increased allocations, and leaked protocol metadata in TLS
   handshakes.
2. **Cluster Storage & Coordination Overhead**: Running `k3s` through a
   `kine.sock` gRPC/protobuf adapter and backing distributed state with
   `ZooKeeper` or `NuRaft` introduced extra daemons, loopback sockets, and
   protobuf marshal/unmarshal passes on every API object write and watch event.
3. **Edge Stream Re-Serialization**: Converting binary internal streams into
   UTF-8 Server-Sent Events (`text/event-stream`) at the gateway forced base64
   or JSON escaping, doubled memory copies, broke native binary multiplexing,
   and prevented bidirectional cancellation from browsers and CLIs.
4. **Classical & Hybrid Handshake Exposure**: Allowing mixed classical or hybrid
   TLS parameters on internal links expanded the attack surface and prevented a
   single fail-closed cryptographic audit boundary.

Converging every subsystem onto Pure Native Binary PQ ZAP (`0x82`/`0x83`/`0x84`)
internally and `/v1/ws` (`BinaryMessage`) at the client edge yields one parser,
one cryptographic profile, and zero transcoding across the entire platform.

## Specification

The key words MUST, MUST NOT, SHALL, SHOULD, SHOULD NOT and MAY are to be
interpreted as in RFC 2119.

### 1. Transport Security and ALPN Invariant

Every networked Pure Native Binary PQ ZAP connection MUST negotiate the Strict
Pure-PQ TLS 1.3 profile defined in
[HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) §5.2:

- **Key Exchange**: Pure NIST FIPS 203 **`ML-KEM-1024`** only.
- **Mutual Authentication**: NIST FIPS 204 **`ML-DSA-65`** leaf certificates
  chained to a brand's name-constrained **`ML-DSA-87`** Root CA (`*.hanzo.zt`,
  `*.lux.zt`, `*.zoo.zt`), or 128-bit `DestHash` pinning for permissionless
  `<dest_hash>.rns.zt` peers ([HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md)).
- **ALPN**: **`NextProtos: nil`** (empty ALPN extension). Implementations MUST
  NOT advertise or accept `h2`, `http/1.1`, `zap-proto.io/http`, or
  `zap-stream/1` on internal PQ ZAP sockets.
- **Banned Primitives**: NIST P-256, P-384, RSA, ECDSA, Ed25519, X25519, and
  hybrid constructions (including X-Wing and `X25519MLKEM768`) MUST be rejected
  unconditionally on internal PQ ZAP links.
- **Same-Machine Fast Path**: Co-located processes on the same host SHOULD use
  Unix Domain Sockets (UDS) per
  [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) §6 with
  the exact same `[be32 len][ZAP\0 v2]` binary framing.

#### 1.1 Canonical `zap://` URI Scheme, Default Port `:9999`, and Zero Scheme Soup

1. **Single Scheme (`zap://`) — Fail-Closed Pure-PQ by Default**:
   - **`zap://`** is the **sole** networked ZAP URI scheme across the Hanzo,
     Lux, and Zoo ecosystems.
   - `zap://` defaults **unconditionally** to Pure Native Binary PQ ZAP
     (`0x82`/`0x83`/`0x84`, `NextProtos: nil`) over Strict Pure-PQ TLS 1.3
     (`ML-KEM-1024` + FIPS 204 `ML-DSA-65`). Connections MUST fail closed on
     any plaintext, classical TLS, or hybrid KEM peer; there is zero plaintext
     mode and zero classical fallback.
   - **Zero Scheme Soup**: Variant schemes including `zap+pq://`,
     `zap+purepq://`, `zap+native+pq://`, `zaps://`, and `zap+tls://` are
     **MUST NOT / FORBIDDEN**. Every networked ZAP endpoint is simply `zap://`
     (local same-host sockets MAY use `zap+unix://` solely to name a filesystem
     UDS path).
2. **Single Default Port (`:9999`) — Portless Service URLs**:
   - TCP port **`:9999`** is the single canonical default port for **`zap://`**
     (just as `https://` defaults to `:443`). Any `zap://<host>` URI without an
     explicit port MUST resolve to `<host>:9999`, and every first-party ZAP
     service listener MUST bind `:9999` by default.
   - Legacy per-service port sprawl (`:9653`, `:9651`, `:9996`, `:18901`,
     `:4222`, `:8222`) is retired from service URLs; canonical internal `.zt`
     URLs carry **zero port numbers**:

| Service | Canonical Portless URL | Default Wire & Port | Replaced Legacy Surface |
| :--- | :--- | :--- | :--- |
| Cloud Control Plane | **`zap://cloud.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | `:9653`, plaintext HTTP |
| Object Storage (S3) | **`zap://s3.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | `zap+pq://s3.zt:18901`, plaintext S3 HTTP |
| SQL | **`zap://sql.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | `:9651`, plaintext `:5432` |
| Key-Value (KV) | **`zap://kv.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | `:9653`, plaintext RESP `:6379` |
| Datastore (OLAP) | **`zap://datastore.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | `zap+pq://datastore-zap.zt:9996`, plaintext HTTP |
| Native PubSub / Streams | **`zap://pubsub.zt`** | Pure-PQ ZAP (`0x82`–`0x84` / `ZAP1` `310..=315`, `:9999`) | `nats://`, `nats-route://`, plaintext `:8222` |
| Federated `.zt` DNS | **`zap://dns.zt`** | Pure-PQ ZAP (`0x56` / `0x82`–`0x84`, `:9999`) + split-DNS `~zt` | Public DNS leakage, static hosts |
| Git / Factory | **`zap://git.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | `git.zt:9653`, plaintext Git RPC |
| Distributed Data Service | **`zap://dds.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | Legacy RPC / custom TCP |
| MPC Custody & Signing | **`zap://mpc.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | `:9653` / `:9801` / `:9802` |
| Chain RPC & Consensus | **`zap://chain.zt`** | Pure-PQ ZAP (`0x82`–`0x84`, `:9999`) | Legacy HTTP/gRPC chain ports |

3. **Native PubSub Over Pure-PQ ZAP**: PubSub and streaming messaging run
   natively over Pure-PQ ZAP at **`zap://pubsub.zt`** (default `:9999`, backed
   by ZapDB `0x05` per [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md)).
   Legacy `nats://`, `nats-route://`, and plaintext `:8222` monitoring
   endpoints are **MUST NOT / FORBIDDEN**.

### 2. Wire Frame Layout (`[be32 len][ZAP\0 v2]`)

All messages on a ZAP stream — over Pure-PQ TLS 1.3 TCP, UDS, or `/v1/ws`
`BinaryMessage` — use one big-endian binary envelope:

```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                       frame_len (be32)                        |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|       'Z'     |       'A'     |       'P'     |     0x00      |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|  version(0x02)|    opcode     |     flags     |   reserved    |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                                                               |
+                        stream_id (be64)                       +
|                                                               |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                       payload bytes ...                       |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

#### 2.1 Common Header Fields

| Field | Size | Encoding | Normative Requirement |
| :--- | :--- | :--- | :--- |
| `frame_len` | 4 B | `be32` | Exact byte length of everything following `frame_len` (minimum `16` bytes: magic + version/opcode/flags/reserved + `stream_id`). Receivers MUST reject frames exceeding the configured maximum frame limit (default `64 MiB`) before allocating. |
| `magic` | 4 B | ASCII + NUL | Fixed bytes `0x5A 0x41 0x50 0x00` (`"ZAP\0"`). Any mismatch MUST terminate the connection immediately. |
| `version` | 1 B | `u8` | MUST equal `0x02` for Pure Native Binary PQ ZAP v2. |
| `opcode` | 1 B | `u8` | Operation discriminator (§2.3, §3). |
| `flags` | 1 B | `u8` bitmask | Opcode-scoped control flags (§2.3). Unused bits MUST be `0`. |
| `reserved` | 1 B | `u8` | MUST be `0x00` on send; receivers MUST reject non-zero values in strict mode. |
| `stream_id` | 8 B | `be64` | Connection-unique request/stream identifier. Client-initiated streams use odd non-zero IDs; server-initiated streams use even non-zero IDs. |

#### 2.2 Compact Binary `[u16]` KV Headers

HTTP/1.1 text headers and HPACK dynamic tables are prohibited on the ZAP wire.
Header blocks in `0x82`, `0x83`, and terminal `0x84` frames use compact binary
length-prefixed key-value pairs:

```text
[header_count: be16]
  repeat header_count times:
    [key_len: be16][key: key_len bytes (UTF-8 lowercase ASCII)]
    [val_len: be16][val: val_len bytes (opaque binary or UTF-8)]
```

- Keys MUST be lowercase ASCII (e.g. `content-type`, `x-org-id`, `x-user-id`,
  `x-request-id`, `authorization`).
- Values MAY carry raw binary bytes without base64 or percent-encoding.
- Receivers MUST validate bounds before slicing and MUST reject truncated or
  trailing garbage bytes within the header block.

#### 2.3 Canonical Service RPC Opcodes (`0x82`, `0x83`, `0x84`)

| Opcode | Name | Flags | Payload Structure |
| :--- | :--- | :--- | :--- |
| `0x82` | **`OpRequest`** | `EdgeFlagStreaming` (`0x01`) | `[method_len: u8][method][path_len: be16][path][kv_headers (§2.2)][body_len: be32][body]` |
| `0x83` | **`OpResponse`** | `EdgeFlagStreaming` (`0x01`) | `[status_code: be16][kv_headers (§2.2)][body_len: be32][body]` |
| `0x84` | **`StreamFrame`** | `StreamFlagData` (`0x01`), `StreamFlagEnd` (`0x02`), `StreamFlagCancel` (`0x04`) | When `StreamFlagData`: `[chunk_len: be32][chunk]`. When `StreamFlagEnd`: optional `[trailer_kv_headers (§2.2)]`. When `StreamFlagCancel`: `[reason_code: be16][msg_len: be16][msg]`. |

Streaming semantics:

1. **Unary RPC**: Client sends `0x82` (`flags = 0x00`); server replies with a
   single `0x83` (`flags = 0x00`) carrying the complete binary response body.
2. **Server-Streaming RPC**: Client sends `0x82` (`flags = 0x00` or
   `EdgeFlagStreaming`); server replies with `0x83` carrying
   **`EdgeFlagStreaming` (`0x01`)** (initial status and response headers),
   followed by zero or more `0x84` frames with **`StreamFlagData` (`0x01`)**,
   terminated by a `0x84` frame with **`StreamFlagEnd` (`0x02`)** (which MAY be
   combined with `StreamFlagData` on the final chunk).
3. **Client-Streaming & Bidirectional RPC**: Client sends `0x82` with
   **`EdgeFlagStreaming` (`0x01`)**, followed by `0x84` (`StreamFlagData`)
   chunks and `0x84` (`StreamFlagEnd`). Either peer MAY abort an active stream
   at any time by sending `0x84` with **`StreamFlagCancel` (`0x04`)**; the
   receiver MUST release stream buffers immediately upon receiving cancellation.

### 3. Unified `:9999` Pure-PQ ZAP Multiplexer

Every node exposes a single persistent Pure-PQ TLS 1.3 ZAP listener on TCP port
**`:9999`** (`zap://<host>.zt`, zero port numbers in config; ZAP over UDS locally)
that multiplexes all control-plane, consensus, coordination,
discovery, and application RPC traffic over one authenticated socket. Legacy
internal ports (`:9182`, `:2380`, `:9631`, `:19653`) and external
coordination daemons (`ZooKeeper`, `NuRaft`, standalone `etcd`, and `kine`) are
eliminated.

| Opcode Range | Subsystem | Operations | Replaces |
| :--- | :--- | :--- | :--- |
| **`0x39`–`0x3D`** | **Quasar Tree** | `0x39` Get, `0x3A` Put/CAS, `0x3B` Delete, `0x3C` Range/PrefixList, `0x3D` WatchSubscribe/Event | `ZooKeeper`, `NuRaft`, `etcd` gRPC, `kine.sock` |
| **`0x40`–`0x45`** | **Leases** | `0x40` Grant, `0x41` KeepAlive, `0x42` Revoke, `0x43` TTLQuery, `0x44` LeaderCampaign, `0x45` EphemeralBind | `ZooKeeper` ephemeral nodes, `etcd` lease gRPC |
| **`0x55`–`0x56`** | **RNS Mesh** | `0x55` Signed `RnsAnnounce` multi-hop gossip push/pull; `0x56` `hanzo-dns` `plugin/rnszt` resolution query ([HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md)) | Static IP catalogs, external service registries |
| **`0x82`–`0x84`** | **Chain & Service RPC** | `0x82` `OpRequest`, `0x83` `OpResponse`, `0x84` `StreamFrame` for chain RPCs, `zip.App` services, CA issuance, and streaming inference | `gRPC`, `ttrpc`, `zap-proto.io/http`, `zap-stream/1` |
| **`302` (`ZAP_MSG_KV_BIN`)** | **Quasar ZapDB KV** | Linearizable `hanzod` embedded Quasar-replicated ZapDB KV (`GET`/`SET`/`DEL` + native atomic `CASDEL`, `CASEXTEND`, `RATELIMIT`, `PUBLISH`) ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)) | Separate Valkey / Redis pods, Redis Sentinel |

Normative multiplexer rules:

1. **Strict Partitioning**: Opcode ranges MUST NOT overlap. An implementation
   receiving an unregistered opcode MUST reply with an explicit `0x83` status
   `501` (or subsystem error frame) on the matching `stream_id` without tearing
   down unrelated active streams.
2. **Interleaved Concurrency**: Frames from different `stream_id` values MAY
   interleave freely on the same `:9999` connection; head-of-line blocking
   across independent streams is prevented by bounding individual `StreamFrame`
   chunk sizes (recommended default `64 KiB` per `0x84` frame).
3. **Authorization Scope**: Control-plane opcodes (`0x39`–`0x3D`, `0x40`–`0x45`)
   MUST require a verified organization CA certificate chain
   ([HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) §5).
   Permissionless `<dest_hash>.rns.zt` peers MUST be restricted to explicitly
   permitted `0x55` gossip and public `0x82`–`0x84` endpoints.

### 4. Direct In-Process `k3s` Pure-PQ ZAP `storage.Interface` and `WatchHub`

`hanzoai/k3s` eliminates `kine.sock`, loopback gRPC, and protobuf storage shims
by implementing the Kubernetes `k8s.io/apiserver/pkg/storage.Interface`
directly in-process over a persistent Pure-PQ ZAP client targeting `:9999` (or local UDS):

```text
  k3s API Server (in-process)
    ├── storage.Interface (Get / Create / GuaranteedUpdate / Delete / List)
    │     └── Pure-PQ ZAP Client (:9999 / UDS) ──► Quasar Tree (0x39–0x3C) + Leases (0x40–0x45)
    └── WatchHub (in-process fan-out)
          └── Single Multiplexed ZAP Watch (0x3D) ──► Revision-Ordered Informer Streams
```

Normative requirements:

1. **Direct Quasar Mapping**: `Create`, `Get`, `GetList`, `Delete`, and
   `GuaranteedUpdate` (CAS on `modRevision`) translate directly to `:9999` / UDS
   Quasar Tree opcodes (`0x39`–`0x3C`) with zero intermediate SQL translation or
   gRPC framing. Object TTLs bind directly to `:9999` / UDS Leases (`0x40`–`0x45`).
2. **In-Process `WatchHub`**: Each `k3s` API server maintains a single
   multiplexed Quasar watch stream (`0x3D`) per key prefix family and fans out
   revision-ordered events (`ADDED`, `MODIFIED`, `DELETED`, `BOOKMARK`) in
   memory to all registered local watchers.
3. **Monotonic Revisions & Compaction**: `WatchHub` MUST preserve strict
   monotonic `resourceVersion` ordering per keyspace. If a watcher requests a
   revision older than the compacted Quasar window, `WatchHub` MUST return a
   canonical `410 Gone` (`Expired`) error so clients relist cleanly.
4. **Slow-Consumer Isolation**: Each subscriber registered on `WatchHub` MUST
   have a bounded ring buffer. If a slow consumer overflows its buffer,
   `WatchHub` MUST close only that consumer's watch channel with a relist signal
   and MUST NEVER stall the upstream `0x3D` Quasar commit stream.
5. **Zero `kine.sock` Invariant**: Conformant `hanzoai/k3s` binaries MUST NOT
   spawn `kine`, bind `kine.sock`, or import `google.golang.org/grpc` for
   apiserver storage.

### 5. Native Binary WebSocket (`/v1/ws`) at the Browser and Client Edge

At the external browser and client edge (`ingress` → `gateway` → `zip.App`),
**`/v1/ws`** replaces UTF-8 Server-Sent Events (`text/event-stream` SSE) as the
single canonical bidirectional streaming transport:

1. **RFC 6455 `BinaryMessage` Only**: Every WebSocket message on `/v1/ws` MUST
   use RFC 6455 opcode `0x2` (`BinaryMessage`) and carry one complete
   `[be32 len][ZAP\0 v2]` frame (`0x82`, `0x83`, or `0x84`).
2. **Rejection of Text / UTF-8 SSE Re-Serialization**:
   - `/v1/ws` servers MUST reject RFC 6455 `TextMessage` (`0x1`) frames with
     close code `1003` (Unsupported Data).
   - Edge gateways and first-party SDKs MUST NOT re-serialize internal ZAP
     streams (`0x84`) into UTF-8 `text/event-stream` (`data: ...\n\n`) for
     `/v1/ws` sessions.
3. **Identity Minting at the Gateway**: During the HTTP Upgrade handshake for
   `/v1/ws`, `gateway` validates the caller's Hanzo IAM bearer token or session
   cookie, strips any client-supplied `x-org-id` / `x-user-id` /
   `x-user-isadmin` headers from inbound `0x82` compact `[u16]` KV header
   blocks, and injects the gateway-minted identity headers before forwarding
   the binary ZAP frame to the upstream `zip.App` service.
4. **Full-Duplex Multiplexing & Cancellation**: A single `/v1/ws` connection
   multiplexes arbitrary concurrent `stream_id` RPCs and supports immediate
   client-initiated stream cancellation via `0x84` (`StreamFlagCancel`),
   eliminating SSE's half-duplex reconnect and abort-race defects.

### 6. Stack-Wide Wire Convergence Matrix

All 22 canonical Hanzo subsystems converge on Pure Native Binary PQ ZAP and
`/v1/ws`:

| Subsystem | Canonical Wire | Eliminated Legacy Wire(s) |
| :--- | :--- | :--- |
| `node`, `vm`, `k3s`, `chain` | `zap://chain.zt` (`:9999` / UDS) Pure-PQ ZAP (`0x39`–`0x3D`, `0x40`–`0x45`, `0x55`–`0x56`, `0x82`–`0x84`) + in-process `storage.Interface` / `WatchHub` | `gRPC`, `ttrpc`, `kine.sock`, `ZooKeeper`, `NuRaft`, `:9182`, `:2380`, `:9631`, `:19653` |
| `datastore`, `sql`, `orm`, `kv`, `s3`, `base`, `dds` | `zap://{datastore,sql,kv,s3,dds}.zt` (`:9999` / UDS) Pure-PQ ZAP (`0x82`–`0x84`) | `gRPC`, `ZooKeeper`, `NuRaft`, `zap-proto.io/http`, `zap+pq://`, `:9182` |
| `pubsub` | `zap://pubsub.zt` (default `:9999`, `0x82`–`0x84` & ZapDB `0x05` `310..=315`) | `nats://`, `nats-route://`, plaintext `:8222` |
| `cloud`, `ai`, `engine`, `git`, `iam`, `mpc`, `tasks`, `mcp`, `zip` | `zap://{cloud,git,iam,mpc}.zt` (default `:9999`) / UDS Pure-PQ ZAP (`0x82`–`0x84`, `NextProtos: nil`) + `/v1/ws` (`BinaryMessage`) | `gRPC`, `zap-proto.io/http`, `zap-stream/1`, UTF-8 SSE, `:9653` |
| `ingress`, `dmz`, `gateway` | Public TLS edge (`/v1/ws` `BinaryMessage` + REST) → internal `zap://<svc>.zt` (`:9999`, `0x82`–`0x84`, `NextProtos: nil`) | `gRPC`, `zap-proto.io/http`, `zap-stream/1`, UTF-8 SSE |
| `cli` | Portless `.zt` `zap://` (`:9999`, `0x82`–`0x84`) + `/v1/ws` (`BinaryMessage`) | `gRPC`, UTF-8 SSE, `zap+pq://` |
| `dns` | `zap://dns.zt` (`:9999` / UDS) Pure-PQ ZAP (`0x56` `plugin/rnszt`) + global `~zt` split-DNS (`hanzo-dns`) | Public DNS `.zt` leakage, static hosts / external control-plane RPCs, `:9182` |

## Rationale

- **Why `[u16]` binary KV headers instead of `zap-proto.io/http`**: Parsing
  HTTP/1.1 start lines and colon-delimited headers inside a binary frame wastes
  CPU and forces text-escaping of binary metadata. Length-prefixed `[u16]` KV
  pairs validate in a single linear pass with zero string-splitting allocations.
- **Why empty ALPN (`NextProtos: nil`) instead of `zap-stream/1`**: Carrying a
  custom ALPN string forces TLS handshake branching and couples transport
  versioning to the TLS layer. Because Pure-PQ ZAP sockets carry only ZAP
  frames, `NextProtos: nil` keeps the TLS layer uniform and moves all opcode
  dispatch cleanly into the authenticated `[be32 len][ZAP\0 v2]` header.
- **Why unify Quasar Tree, Leases, RNS Mesh, and RPC on `:9999`**: Running
  separate TCP listeners and external coordination clusters (`ZooKeeper`,
  `NuRaft`, `kine`, legacy `:9182`) multiplies failure modes, firewall rules, and certificate
  rotation surfaces. One authenticated `:9999` multiplexer (and local UDS) handles consensus
  state, leases, discovery, and RPC with one identity and one connection pool.
- **Why `/v1/ws` `BinaryMessage` instead of UTF-8 SSE**: SSE is unidirectional,
  UTF-8-only, and cannot transmit binary frames or mid-stream cancellation
  without out-of-band HTTP POST calls. Sending raw ZAP frames in WebSocket
  `BinaryMessage` packets lets browser and CLI clients share the exact same
  framing, multiplexing, and cancellation state machine as backend services.

## Security Considerations

1. **Pre-Allocation Frame Size Enforcement**: Receivers MUST check `frame_len`
   against the configured hard cap before allocating buffers to prevent
   single-packet memory exhaustion DoS on `:9999` and `/v1/ws`.
2. **Protocol & Cipher Downgrade Prevention**: Making `zap://` unconditionally
   fail-closed with `NextProtos: nil` and Strict Pure-PQ TLS 1.3
   (`ML-KEM-1024` + `ML-DSA-65`/`ML-DSA-87`) — while banning `zap+pq://` /
   `zap+purepq://` / `zap+native+pq://` scheme variants that imply an insecure
   plaintext `zap://` default — prevents cross-protocol confusion, accidental
   plaintext misconfiguration, and classical downgrade attacks.
3. **Header Spoofing on `/v1/ws`**: Because external clients construct raw
   `0x82` binary frames on `/v1/ws`, `gateway` MUST strip all trusted identity
   keys (`x-org-id`, `x-user-id`, `x-user-email`, `x-user-isadmin`) from
   inbound `[u16]` KV headers and overwrite them exclusively from the validated
   IAM session before forwarding upstream.
4. **Control-Plane Opcode Isolation**: `:9999` servers MUST enforce certificate
   authorization per opcode family so unprivileged or permissionless RNS peers
   cannot invoke Quasar Tree (`0x39`–`0x3D`) or Lease (`0x40`–`0x45`) mutations.
5. **Text-Frame Injection Rejection**: Closing `/v1/ws` immediately with `1003`
   on any `TextMessage` prevents content-type confusion and browser text-framing
   smuggling.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0106](./hip-0106-hanzo-plugin-contract.md) — The Hanzo Plugin Contract
- [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md) — ZAP — Inter-VM Cognitive Transport for Thinking Chains
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport & gRPC Elimination
- [HIP-0122](./hip-0122-zip-zap-native-application-server.md) — zip — The ZAP-Native Application Server Core
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA — Post-Quantum PKI and Zero-Trust Workload Identity
- [HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md) — RNS Cryptographic Discovery and Federated Zero-Trust DNS
- NIST FIPS 203 — Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM)
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (ML-DSA)
- RFC 6455 — The WebSocket Protocol

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
