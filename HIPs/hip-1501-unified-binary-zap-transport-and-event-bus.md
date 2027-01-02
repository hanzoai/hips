---
hip: 1501
title: "Unified Binary ZAP Engine with /v1/zap, /v1/ws, /v1/sse, /v1/graphql, and /v1/mcp Adapters"
author: Hanzo AI
type: Standards Track
category: Interface
status: Final
implementation-go: shipped
implementation-rust: shipped
implementation-ts: shipped
created: 2026-12-25
updated: 2026-12-30
requires: HIP-0005, HIP-1341, HIP-1486
---

# HIP-1501: Unified Binary ZAP Engine with /v1/zap, /v1/ws, /v1/sse, /v1/graphql, and /v1/mcp Adapters

## Abstract

This proposal standardizes Hanzo's **single shared binary ZAP engine and composed service registry** (`sdk/zapmux` + `zip`) exposed through **five explicit production protocol adapters** on the Cloud host:

- **`/v1/zap`** — Primary native binary ZAP RPC & streaming over HTTP/2 (`POST /v1/zap`, `Content-Type: application/x-zap`) and ML-KEM-1024 QUIC WebTransport (`https://zap.hanzo.ai/v1/zap`).
- **`/v1/ws`** — Explicit full-duplex TCP fallback carrying raw binary ZAP frames over WebSocket with `permessage-deflate` disabled (zero nested JSON).
- **`/v1/sse`** — Explicit HTTP/2 Server-Sent Events (`text/event-stream`) compatibility boundary with `Last-Event-ID` / `?cursor=` replay backed by the exact same shared durable event bus.
- **`/v1/graphql`** — Native host-wide GraphQL engine (`GET` SDL + `POST` query/mutation execution across every composed Cloud capability, plus native `query { zap { wireVersion endpoints { zap ws sse graphql mcp } methods } }` introspection and binary ZAP tunneling via `MethodGraphQL = 0x0020`).
- **`/v1/mcp`** — Native host-wide Model Context Protocol server (`tools/list`, `tools/call` across every composed Cloud capability, plus `/mcp` 308 signpost and binary ZAP tunneling via `MethodMCP = 0x0021`).

All five endpoints are owned directly by the Cloud host, advertised in `GET /v1` `_links`, and backed by one IAM/ACL/metering boundary, one `.zap` / `zip` schema registry, and one multi-replica HA durable event bus (`seq: uint64`) across Go, Rust, and TypeScript. JSON/text conversion exists strictly at external compatibility boundaries (`/v1/sse`, `/v1/graphql`, `/v1/mcp`, third-party REST); application-level polling is retired.

## Motivation

Prior first-party services proliferated per-service endpoints, mixed transports (HTTP long-polling, SSE event streams, ad-hoc WebSockets), independent connections per daemon worker, and JSON serialization nested inside binary ZAP frames. That architecture caused four compounding defects:

1. **Redundant serialization & allocation overhead:** Encoding and decoding JSON inside binary ZAP envelopes burned CPU and heap allocations on every hot-path wake, heartbeat, task lease, and receipt.
2. **Connection & correlation-ID fragmentation:** Separate workers (`tasks_worker`, `network_worker`) opened parallel sockets and each reserved request/promise ID `1`, preventing shared multiplexing.
3. **Delivery reliability gaps:** Fire-and-forget socket writes counted receipts as submitted before server confirmation, while bounded process-local brokers dropped events under backpressure without cursor replay across pod restarts or failovers.
4. **Polling & idle memory waste:** Long-poll loops and per-message WebSocket compression (`permessage-deflate`) inflated idle memory and connection overhead across 10K–100K concurrent clients.

HIP-1501 resolves all four by unifying every first-party client and Cloud service onto a single typed binary `/v1/zap` gateway, a single `.zap` schema source of truth across Go, Rust, and TypeScript, and a multi-replica durable event bus backed by `sdk/cluster`.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Five Explicit Production Endpoints & Client Defaults

Every Hanzo Cloud deployment MUST mount all five explicit host-owned protocol adapters off the singular ZAP/zip definitions, giving ingress, proxies, and observability independent routing, timeouts, compression policies, and per-transport metrics while sharing zero-duplication auth, dispatch, schema projection, and event storage:

| Endpoint | Protocol | Payload | Purpose |
| :--- | :--- | :--- | :--- |
| **`/v1/zap`** | HTTP/2 (`POST`, `application/x-zap`) + QUIC WebTransport (`https://zap.hanzo.ai/v1/zap`, TLS 1.3 + `ML-KEM-1024` / `X25519MLKEM768`) | Binary ZAP v2 | **Primary native RPC and streaming** |
| **`/v1/ws`** | WebSocket (`wss://api.hanzo.ai/v1/ws`, **`permessage-deflate` MUST be disabled**) | Binary ZAP v2 | **Full-duplex TCP fallback** when UDP/QUIC is unavailable |
| **`/v1/sse`** | HTTP/2 SSE (`GET /v1/sse?topic=...`, `text/event-stream`, `Last-Event-ID` cursor replay) | Text / JSON | **External compatibility and simple unidirectional subscriptions** |
| **`/v1/graphql`** | HTTP/2 GraphQL (`GET` SDL + `POST` queries/mutations) + ZAP `MethodGraphQL (0x0020)` | GraphQL JSON / Binary ZAP | **Typed fleet query/mutation surface** projected from one Cloud definition (incl. `query { zap { ... } }`) |
| **`/v1/mcp`** | HTTP/2 JSON-RPC MCP (`POST /v1/mcp`, `/mcp` → 308) + ZAP `MethodMCP (0x0021)` | MCP JSON-RPC / Binary ZAP | **Agent tool catalog & execution** projected from the same Cloud definition |

Normative Client Transport Defaults:

| Client | Primary | Fallback |
| :--- | :--- | :--- |
| **Web** | Binary HTTP/2 streaming (`/v1/zap`) | Binary WSS (`/v1/ws`) for duplex |
| **Desktop** | QUIC WebTransport (`zap.hanzo.ai/v1/zap`) | Binary WSS (`/v1/ws`) |
| **Mobile** | QUIC WebTransport (`zap.hanzo.ai/v1/zap`) | Binary WSS (`/v1/ws`) |
| **CLI** | Binary HTTP/2 streaming (`/v1/zap`) | Binary WSS (`/v1/ws`) for duplex |
| **`hanzod`** | QUIC WebTransport (`zap.hanzo.ai/v1/zap`) | Binary WSS (`/v1/ws`) |
| **Third-party integrations** | HTTP/2 SSE (`/v1/sse`) | HTTP |
| **Internal services** (KV, PubSub, SQL, Datastore, HA `:9999` / UDS, Base-HA, Cloud) | Native binary ZAP (zero internal gRPC; [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)) | Native binary ZAP over Pure-PQ TLS 1.3 |

1. A dedicated WebTransport origin (`zap.hanzo.ai`) MUST be preserved where CDN proxies do not establish HTTP/3 to origin. Both `/v1/zap` and `/v1/dev/zap/<id>` share the single UDP/443 ML-KEM-1024 WebTransport listener.
2. WebSocket servers serving `/v1/ws` MUST disable `permessage-deflate` (`EnableCompression: false`) to prevent per-connection zlib sliding-window memory blowup under broadcast fanout. `/v1/zap` MUST NOT serve a competing WebSocket alias.
3. `/v1/sse` MUST set `Content-Type: text/event-stream; charset=utf-8`, `Cache-Control: no-cache, no-transform`, and `X-Accel-Buffering: no`, MUST emit monotonic `id: <seq>` headers on every event, and MUST replay missed events when `Last-Event-ID` or `?cursor=` is supplied.
4. First-party clients MUST NOT perform application-level HTTP polling or long-polling against ZAP-backed services.
5. **Single Quasar Pure-PQ ZAP coordination authority (`:9999` / UDS)**: All cluster coordination, exclusive writer leases, and monotonic fencing epochs run exclusively over Quasar Pure-PQ binary ZAP (`:9999` / UDS) with zero internal gRPC and zero redundant `etcd`, ZooKeeper, or Redis/Sentinel distributed locks ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md), [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)). The `:2379` K3s etcd-compat shim (`hanzoai/kine`) is retained strictly until its last upstream K3s consumer migrates.

### §2 ZAP v2 Router Envelope Wire Contract

All transports carry byte-identical ZAP v2 router envelopes (`zap-proto.io/go/rpc`, Rust `zaphttp`, TypeScript `sdk/zapmux/ts/zap.ts`):

- **16-byte ZAP Header:** `[0..4] = "ZAP\x00"`, `[4..6] = uint16 LE Version2 (2)`, `[6..8] = uint16 LE (200 << 8)`, `[8..12] = uint32 LE rootOffset (16)`, `[12..16] = uint32 LE totalLength`.
- **Request Object (fixed 28 bytes at offset 16):** `Method: u32 @0`, `PromiseID: u32 @4`, `Target: u32 @8`, `Cap: (relOff u32, len u32) @12`, `Payload: (relOff u32, len u32) @20`.
- **Response / Push Object (fixed 20 bytes at offset 16):** `Status: u32 @0`, `PromiseID: u32 @4`, `Body: (relOff u32, len u32) @12`.

### §3 Zero-JSON Binary Payload Standard & Method Registry

Payloads inside ZAP envelopes MUST be encoded using compact little-endian binary structs generated from the single canonical schema **`sdk/zapmux/schema/zap.zap`** (`WireVersion = 1`). Nesting `encoding/json`, `serde_json`, or `JSON.stringify`/`JSON.parse` inside first-party ZAP payloads is **FORBIDDEN**.

Canonical primitive encodings:
- Integers & floats: fixed-width little-endian (`u8`, `u16`, `u32`, `u64`, `i64`, `f64`).
- `str`: `[u16 LE byte_len][UTF-8 bytes]`.
- `bytes`: `[u32 LE byte_len][raw bytes]` (decoded as zero-copy borrowed slices in Rust `&'a [u8]`, Go `[]byte` views, and TypeScript `Uint8Array.subarray`).
- `str_list`: `[u16 LE count][str...]`.

Canonical Method-ID Allocation Table:

| Range / Method ID | Name | Direction | Purpose |
| :--- | :--- | :--- | :--- |
| `0x0001` | `MethodAuth` | Client → Server | Authenticate shared session once via IAM bearer in `Cap` |
| `0x0002` | `MethodPing` | Client → Server | Binary keepalive returning `[u8 ver=1][i64 LE server_ns]` |
| `0x0003` | `MethodTicket` | Client → Server | Mint 5m stateless cross-pod `"ZPT1"` AES-256-GCM session resumption ticket |
| `0x0010` | `MethodSubscribe` | Client → Server | Subscribe to `topic` from `cursor_seq: u64`; replays missed events |
| `0x0011` | `MethodUnsubscribe` | Client → Server | Cancel subscription by `sub_id: u32` |
| `0x0012` | `MethodAck` | Client → Server | Explicit client acknowledgment of event/receipt sequence |
| `0x0013` | `MethodEventPush` | Server → Client | `[u32 0x0013][u8 ver=1][u64 seq][u32 sub_id][str topic][bytes payload]` |
| `0x0020` | `MethodGraphQL` | Client → Server | `[u8 ver=1][str query][str operationName][bytes variables]` → host `/v1/graphql` |
| `0x0021` | `MethodMCP` | Client → Server | `[u8 ver=1][str method][bytes params]` → host `/v1/mcp` |
| `0x0200..0x0204` | `network.*` | Duplex | Community compute attach (`0x0200`), state (`0x0201`), task push (`0x0202`), ACK-confirmed receipt submit (`0x0203`), settle push (`0x0204`) |
| `0x0300..0x0302` | `workflow.*` | Duplex | Science & fleet GPU worker attach (`0x0300`), ready update (`0x0301`), instant wake push (`0x0302`) |
| `302` (`0x012E`, `:9999` / UDS) | `ZAP_MSG_KV_BIN` | Duplex | `hanzod` embedded Quasar-replicated ZapDB KV on `zap://kv.zt` (`:9999` / UDS; `GET`/`SET`/`DEL` + native atomic `CASDEL`, `CASEXTEND`, `RATELIMIT`, `PUBLISH`), retiring separate Valkey pods ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)) |

### §4 Single Shared Client, Correlation IDs, and Guaranteed Delivery

1. Each authenticated process (`hanzod`, Desktop, browser tab, CLI session) MUST instantiate **one shared ZAP client** (`ZapClient` in Rust, `HanzoZapClient` in TypeScript) multiplexed across all subsystems (`tasks_worker`, `network_worker`, fleet, science, factory, dev).
2. All outbound RPC calls on a shared connection MUST allocate strictly unique, monotonic `PromiseID`s via atomic counter (`AtomicU32` in Rust, monotonic integer in TypeScript) and resolve explicit server acknowledgments via per-promise correlation (`call_ack` / `call`).
3. Side-effecting submissions (including PoAI compute receipts `0x0203`, which MUST carry unified `FIPS 204 ML-DSA-65` signatures with zero `Ed25519` split and equal-footing validation across Hanzo production and external/community operators per [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.5–§4.6) MUST NOT be marked submitted or accepted until the matching server `PromiseID` ACK envelope is decoded and verified, and MUST be backed by a durable replayable binary outbox when bridging to Hanzo Network L1 (`chainId 36963`). Connection drops MUST fail in-flight waiters cleanly so callers perform idempotent retries.
4. Reconnect loops MUST use exponential backoff with randomized jitter (500 ms base, 30 s cap) and MUST automatically re-establish all active subscriptions from each subscription's highest received `cursor_seq`.

### §5 Multi-Replica HA Event Bus & Failover Replay

1. Cloud replicas MUST attach `zapmux.Default()` to Hanzo Cloud's AES-GCM-sealed, replay-protected cluster event bus (`sdk/cluster`, subject `zapmux/events`) using zero-JSON binary replica frames:
   `[u8 ver=1][u64 LE seq][str org][str topic][bytes payload]`.
2. When Pod A publishes an event for `(org, topic)`, it appends the event to its tenant-isolated replay ring, pushes immediately to local subscribers, and publishes one sealed binary frame to `sdk/cluster`.
3. Peer Pod B receives the frame, records the event in its local tenant replay ring (advancing its monotonic sequence watermark and deduplicating by `seq`), and pushes immediately to Pod B's matching subscribers without re-broadcasting.
4. If a client disconnects from Pod A and reconnects to Pod B passing its last processed `cursor_seq`, Pod B deterministically replays every missed event with `ev.Seq > cursor_seq` for that tenant and topic.

### §6 Stateless Pods: KV-Backed Cold-Pod Replay & Cross-Pod `"ZPT1"` Session Tickets

Production Cloud pods MUST remain **100% stateless** (zero sticky-session requirement, zero lost state across rolling deploys or autoscaling) by riding `hanzod` embedded Quasar-replicated ZapDB KV (`ZAP_MSG_KV_BIN = 302` on `zap://kv.zt` `:9999` / UDS via `sdk/cluster.Values("zapmux")`, retiring separate Valkey pods) and deployment master secret (`sdk/cluster.Cluster.DeriveKey`):

1. **KV-Backed Cold-Pod Replay Hydration:**
   - Every `Publish(org, topic, payload)` asynchronously persists the tenant's bounded binary event ring (`EncodeEventRingBin`, up to 256 latest events, 24 h TTL, zero JSON) under `log:<org>` in `KV_URL`.
   - On `MethodSubscribe(..., cursor_seq > 0)`, warm pods serve replay directly from RAM (0 µs); if a brand-new cold pod lacks events back to `cursor_seq`, it performs ONE binary KV read (`kv.Get("log:" + org)`), hydrates its ring, and replays every missed event in exact sequence order.
2. **Stateless Cross-Pod AES-256-GCM Session Resumption Tickets (`"ZPT1"`):**
   - Any authenticated session MAY mint a 5-minute stateless resumption ticket via `MethodTicket (0x0003)` sealed under the deployment-wide 32-byte key derived from `coord.DeriveKey("hanzo zapmux ticket v1")`.
   - Wire format: `[4B "ZPT1"][12B GCM nonce][AES-256-GCM ciphertext of: ver, exp_unix, session_id, flags, org, subject, user]`.
   - Presenting a `"ZPT1"` ticket in `call.Cap` on ANY replica (`POST /v1/zap`, `GET /v1/ws`, or QUIC WebTransport `/v1/zap`) authenticates locally in **sub-microsecond** via AES-256-GCM open with zero IAM/OIDC/JWKS or KV roundtrips.
3. **Zero-Retry Edge Ingress Routing:**
   - Production ingress (`hanzoai/ingress` core route configuration per [HIP-0068](./hip-0068-ingress-standard.md)) MUST mount explicit high-priority routes for `/v1/zap` (`service: cloud-zap`), `/v1/ws` (`service: cloud`), and `/v1/sse` (`service: cloud-zap`) with `never-cache-headers` and **without `api-retry`** so binary streaming, SSE streams, and WebSocket upgrades are never buffered or replayed mid-stream.

## Benchmarks & Reference Implementation

### Reference Implementations (Shipped)

- **Go Gateway, HA Bus, QUIC WebTransport & Codegen (`hanzoai/cloud`):**
  - `sdk/zapmux/zapmux.go` — `/v1/zap` dispatcher, WS (`EnableCompression: false`), HTTP/2 `POST /v1/zap`, WebTransport handler, tenant-isolated durable replay ring.
  - `sdk/zapmux/cluster.go` — multi-replica HA fanout & failover replay over `sdk/cluster`.
  - `apps/dev/zap.go` — unified ML-KEM-1024 QUIC WebTransport listener serving `/v1/zap` and `/v1/dev/zap/<id>`.
  - `sdk/zapmux/schema/zap.zap` & `sdk/zapmux/gen/main.go` — single canonical `.zap` schema and zero-JSON TypeScript codec generator.
  - `apps/network/zap.go` & `apps/workflow/zap.go` — zero-JSON binary handlers registered on `zapmux.Default()`.
- **Rust Shared Daemon Client (`hanzoai/node`):**
  - `daemon/src/zap_ws.rs` — QUIC WebTransport primary → binary WS fallback, zero-copy borrowed `BinReader<'a>` views.
  - `daemon/src/zap_client.rs` — single daemon-wide `Arc<ZapClient>` wired into both `TasksWorker` and `NetworkWorker` in `daemon/src/main.rs` and `daemon/src/lib.rs`.
- **TypeScript Zero-JSON Client (`hanzoai/cloud/sdk/zapmux/ts/`):**
  - `codecs.ts` (generated from `zap.zap`) & `zap.ts` (`HanzoZapClient` with WebTransport → WS → HTTP/2 `fetch` `application/x-zap` and zero-copy `DataView`/`Uint8Array` views).

### Measured Codec Microbenchmark (Apple M1 Max, Go 1.25)

| Operation (EventPush encode + decode) | Latency | Memory / Op | Allocations / Op | Speedup |
| :--- | ---: | ---: | ---: | ---: |
| Legacy JSON-in-ZAP (`BenchmarkJSONEventEncodeDecode`) | 898.7 ns/op | 240 B/op | 4 allocs/op | 1.0× |
| **HIP-1501 Binary ZAP (`BenchmarkBinaryZAPEventEncodeDecode`)** | **50.80 ns/op** | **80 B/op** | **2 allocs/op** | **17.7×** |

## Security Considerations

- **Single authentication boundary:** Every `/v1/zap` session MUST validate an IAM bearer token (`MethodAuth` or first-frame `Cap`) through Cloud's identity verifier before any service method or topic subscription executes; application-scoped tokens are rejected for user ZAP sessions.
- **Tenant isolation:** Event logs, sequence replay, and live subscriptions are strictly keyed by authenticated `org` (`org + "\x00" + topic`); cross-tenant subscription or replay is structurally impossible.
- **Post-quantum transport:** WebTransport sessions pin TLS 1.3 key exchange to `ML-KEM-1024` / `X25519MLKEM768` per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md).
- **Cross-replica integrity:** Cross-pod `sdk/cluster` frames are AES-GCM sealed under the deployment master key with sender sequence/timestamp freshness checks, dropping forged or replayed frames unread.

## Backwards Compatibility & Zero Competing Layers

- **One engine, one route per protocol:** Legacy per-service WebSocket routes (`/v1/network/zap/:device_id`, `/v1/workflow/zap/:worker_id`), the competing `GET /v1/zap` WS alias, and per-worker standalone socket loops in `hanzod` are **removed**. All network (`0x0200..0x0204`) and workflow (`0x0300..0x0302`) ZAP traffic multiplexes strictly over `/v1/zap` (QUIC WebTransport / HTTP/2) and `/v1/ws` (binary WS fallback).
- External third-party REST/JSON endpoints remain untouched at the external API boundary.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0068: Ingress Standard](./hip-0068-ingress-standard.md)
- [HIP-1341: Hanzo CA — Post-Quantum PKI and Workload Identity](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)
- [HIP-1482: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)
- [HIP-1486: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- [HIP-1500: Native Pure-PQ SCRAM-SHA-256-PLUS Channel Binding for ML-DSA Certificates](./hip-1500-native-pure-pq-scram-sha-256-plus-channel-binding.md)
- [HIP-1504: Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified ReceiptEnvelopeV1, Universal hanzod Roles, and Qualification Matrix](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)
