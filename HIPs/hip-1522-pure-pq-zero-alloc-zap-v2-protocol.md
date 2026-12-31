---
hip: 1522
title: "Pure-PQ Zero-Alloc ZAP v2 Handshake, Connection Pool, and Flow-Control Protocol"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-31
requires: HIP-0005, HIP-0120, HIP-0122, HIP-1341, HIP-1501, HIP-1510, HIP-1512
---

# HIP-1522: Pure-PQ Zero-Alloc ZAP v2 Handshake, Connection Pool, and Flow-Control Protocol

## Abstract

This specification extends [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) (`[be32 len][ZAP\0 v2]`, opcodes `0x82`–`0x84`, portless `zap://` defaulting to `:9999`, `NextProtos: nil`) with the normative **zero-allocation memory lifecycle, pooled Pure-PQ handshake state machine, session resumption, striped connection pooling, and credit-based multiplexed stream flow control** required for high-throughput internal service meshes and node interconnects.

Specifically, conforming Go and Rust ZAP v2 implementations MUST guarantee:

1. **Zero-Allocation Steady-State Framing (§1):** `0 B/op` and `0 allocs/op` per 64 KiB frame encode, decode, AEAD seal, and AEAD open via deterministic slab/arena `sync.Pool` buffer recycling with fail-closed ownership guards.
2. **Bounded Cold Pure-PQ Handshake & Zero-Alloc Key Schedule (§2):** Pooled NIST FIPS 203 `ML-KEM-1024` and FIPS 204 `ML-DSA-65` handshake scratchpads holding cold handshake heap overhead to `<= 32 KiB/op`, while `DeriveSession`, `Ratchet`, and `TranscriptFull` execute strictly at `0 B/op` (`0 allocs/op`).
3. **Pure-PQ Session Resumption (§3):** Forward-secret resumption tickets (`ClientSessionCache`) combining cached `ML-DSA-65` peer identity verification with fresh `ML-KEM-1024` ephemeral encapsulation and strict single-use anti-replay windows.
4. **Multiplexed Connection Pool & Credit Flow Control (§4–§5):** Per-peer striped connection pools, half-open detection, per-stream and connection-level credit backpressure (`0x85` `WindowUpdate`, `0x86` `StreamReset`, `0x87` `Ping`/`Pong`), and deterministic cancellation without head-of-line stalling.
5. **Cross-Ecosystem Wire Compatibility (§6):** Full binary interoperability with Lux Network companion specification **`LP-0225`** (Pure-PQ Zero-Alloc ZAP v2 Transport & Handshake Profile) across `hanzoai/*` and `luxdao/*` services.

## Motivation

[HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) converged all internal Hanzo, Lux, and Zoo transports onto Pure Native Binary PQ ZAP v2 over `ML-KEM-1024` and `ML-DSA-65`. At high RPC rates (tens of thousands of 64 KiB storage, KV, consensus, and inference frames per second), naive post-quantum TLS and frame framing implementations suffer four bottlenecks:

1. **Per-Frame Heap Churn:** Allocating fresh 64 KiB read/write slices, header scratch buffers, and AEAD nonces on every `0x82`/`0x83`/`0x84` frame saturates garbage collectors in Go and allocator caches in Rust, inflating tail latency (`p99`).
2. **Large PQ Handshake Objects:** `ML-KEM-1024` encapsulation keys (`1,568 B`), ciphertexts (`1,568 B`), decapsulation keys (`3,168 B`), and `ML-DSA-65` public keys (`1,952 B`) + signatures (`3,309 B`) allocate hundreds of kilobytes per handshake when transcript buffers, HKDF labels, and verification scratch arrays are heap-allocated on every dial.
3. **Re-Dial Verification Cost:** Short-lived bursts or pool scale-out pay full `ML-DSA-65` certificate-chain verification latency unless bounded PQ session resumption caches authenticated peer policy safely.
4. **Unbounded Multiplexed Queues:** Sharing one Pure-PQ connection across hundreds of concurrent unary (`0x82`/`0x83`) and streaming (`0x84`) channels without explicit per-stream credit accounting allows a single slow consumer to exhaust connection memory or starve control frames.

Locking the arena lifecycle, allocation budgets, resumption semantics, pool invariants, and flow-control wire opcodes into one normative standard guarantees predictable sub-millisecond tail latency across all Go (`zap-proto/go`, `hanzoai/cloud`) and Rust (`zap-proto/rs`, `hanzod`, `hanzo-engine`) implementations.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Zero-Allocation Buffer Pool and Arena Lifecycle

All ZAP v2 transports implementing [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §2 MUST manage frame memory through typed, size-classed buffer pools (`sync.Pool` in Go; fixed-capacity slab arenas / `Arc<AlignedPool>` in Rust).

#### 1.1 Canonical Size Classes and Frame Alignment

| Class ID | Payload Capacity | Total Backing Buffer (Header + Tag + Alignment) | Intended Workload |
| :--- | ---: | ---: | :--- |
| `POOL_SMALL` | `4,096 B` (4 KiB) | `4,224 B` (64-byte cache-line aligned) | Control frames, KV `302` ops, RPC metadata |
| `POOL_STD` | `65,536 B` (64 KiB) | `65,792 B` (64-byte cache-line aligned) | Default steady-state RPC, SQL, and streaming chunks |
| `POOL_LARGE` | `1,048,576 B` (1 MiB) | `1,048,832 B` (page-aligned) | Bulk S3/ZapDB/tensor stream frames |

1. **In-Place AEAD Seal/Open:** Backing buffers MUST reserve a fixed 24-byte prefix (`[be32 frame_len][ZAP\0][ver][op][flags][rsv][be64 stream_id][be32 seq]`) and a 16-byte AEAD authentication tag suffix so encryption (`Seal`) and decryption (`Open`) execute strictly in place with zero secondary slice copies.
2. **Steady-State Allocation Invariant:** For any frame with payload size `<= 65,536 B` (`POOL_STD`), steady-state `WriteFrame`, `ReadFrame`, `SealFrame`, and `OpenFrame` MUST execute with **`0 B/op` and `0 allocs/op`** once the pool is warmed.
3. **Fail-Closed Buffer Ownership & Scrubbing:**
   - Returning a buffer to the pool (`Release()`) MUST be guarded by an atomic reference/generation counter; double-release MUST be caught in test/debug builds and ignored safely without corrupting pool state in release builds.
   - Buffers carrying cryptographic key material or handshake transcripts MUST be zeroized (`crypto/subtle` / `zeroize::Zeroize`) prior to pool return.
   - Frames exceeding `POOL_LARGE` (`> 1 MiB`) MUST NOT be pooled and MUST be bounded by the negotiated `max_frame_size` (default `4 MiB`, hard ceiling `16 MiB`); oversize frames MUST terminate the connection with `ERR_FRAME_SIZE`.

### 2. Pooled Pure-PQ Handshake State and Zero-Alloc Key Schedule

Every networked ZAP v2 connection negotiates Pure-PQ TLS 1.3 / ZAP-PQ (`ML-KEM-1024` + FIPS 204 `ML-DSA-65`, `NextProtos: nil`) per [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) and [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §1.

#### 2.1 Handshake Scratchpad Pool (`HandshakeState`)

Implementations MUST pool per-handshake state structures (`HandshakeScratchPool`) containing pre-sized fixed arrays for:

- `ML-KEM-1024` encapsulation key (`1,568 B`), decapsulation key (`3,168 B`), ciphertext (`1,568 B`), and shared secret (`32 B`);
- `ML-DSA-65` leaf public key (`1,952 B`), signature (`3,309 B`), and bounded certificate chain buffer (`<= 16,384 B`);
- Pre-allocated SHA-384 / SHA-256 running transcript hasher state and HKDF-Expand scratch buffer (`128 B`).

#### 2.2 Normative Allocation Budgets

Conforming implementations MUST enforce the following benchmark gates in CI (`go test -bench` / `cargo bench` with allocation counting):

| Operation | Maximum Heap Allocation | Maximum Allocs/Op | Notes |
| :--- | ---: | ---: | :--- |
| Steady-state 64 KiB `WriteFrame` + `ReadFrame` | **`0 B/op`** | **`0`** | Warmed `POOL_STD` slab, in-place AEAD |
| `DeriveSession` (HKDF-Extract/Expand traffic keys) | **`0 B/op`** | **`0`** | Stack/scratch-backed fixed `[32]byte` keys and `[12]byte` IVs |
| `Ratchet` (in-session forward-secret key update) | **`0 B/op`** | **`0`** | Deterministic epoch ratchet without allocating new cipher objects |
| `TranscriptFull` (final handshake transcript digest) | **`0 B/op`** | **`0`** | Fixed stack digest array `[48]byte` / `[32]byte` |
| Cold Pure-PQ handshake (`ML-KEM-1024` + `ML-DSA-65`) | **`<= 32,768 B/op`** (`<= 32 KiB/op`) | Bounded | With pooled `HandshakeScratchPool` and cached trust roots |

All scratchpads MUST be explicitly zeroized before returning to `HandshakeScratchPool`, including on handshake error, timeout, or peer abort.

#### 2.3 Key Ratcheting (`Ratchet`)

Long-lived pooled connections MUST perform symmetric traffic-key ratcheting (`Ratchet`) at least once every `2^24` frames or `1 GiB` of encrypted payload or `1 hour` of wall-clock uptime (whichever comes first), deriving next-epoch read/write keys via HKDF-Expand-Label over the current application traffic secret with `0 B/op` heap allocation and zeroizing prior epoch keys immediately after the epoch transition frame is acknowledged.

### 3. Pure-PQ Session Resumption (`ClientSessionCache`)

To minimize connection establishment latency during pool scale-out or reconnects without compromising post-quantum forward secrecy:

1. **Ticket Scope:** A server MAY issue an opaque, AEAD-encrypted `SessionTicket` (wrapped under a server-local rotating 256-bit ticket key, rotated every `<= 1 hour`, retained for decrypt at most `2 hours`) binding:
   - Peer `ML-DSA-65` leaf certificate fingerprint (SHA-256) and verified SPIFFE ID ([HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md));
   - Certificate `NotAfter` timestamp (ticket TTL MUST NEVER exceed `min(not_after, now + 15m)`);
   - Negotiated ZAP v2 capability bitmap and `max_concurrent_streams`.
2. **Mandatory Fresh `ML-KEM-1024` Encapsulation:** Resumption skips repeated `ML-DSA-65` full-chain signature verification **only**; every resumed handshake MUST still perform a fresh ephemeral **`ML-KEM-1024`** key exchange mixed into the PSK key schedule so compromise of a ticket key never compromises past or future session confidentiality.
3. **Single-Use Anti-Replay & Zero 0-RTT Mutating Requests:** Servers MUST maintain a bounded bloom/window cache of ticket IDs for the ticket lifetime and reject duplicate ticket presentations (forcing a full handshake). Application writes (`0x82` `OpRequest` with non-idempotent semantics) MUST NOT execute over 0-RTT early data; traffic begins strictly after server handshake finish.
4. **Revocation Check:** If the peer's certificate fingerprint or SPIFFE identity appears on the local revocation/CRL delta, the server MUST reject resumption and force a full fail-closed verification.

### 4. Connection Pool Architecture

Every ZAP v2 client (`zap.Pool` in Go, `ZapPool` in Rust) managing `zap://<host>` endpoints MUST implement deterministic striped connection pooling:

1. **Per-Target Striped Connections:** Maintain `min_conns` (default `1`) to `max_conns` (default `min(GOMAXPROCS, 8)`) active Pure-PQ connections per resolved target, dispatching new `stream_id` allocations across stripes via least-inflight selection to avoid single-socket lock contention.
2. **Stream ID Parity & Exhaustion:** Client-initiated streams MUST use odd `uint64` IDs (`1, 3, 5, ...`); server-initiated streams MUST use even `uint64` IDs (`2, 4, 6, ...`); `stream_id == 0` is reserved exclusively for connection-level control frames. Before a connection approaches `2^62` streams or hits its `max_conn_age` (default `24h`), the pool MUST transparently open a replacement connection and drain existing streams gracefully.
3. **Liveness & Half-Open Detection:** Idle connections send `0x87` `Ping` frames on `keepalive_interval` (default `15s`); failure to receive a matching `Pong` within `keepalive_timeout` (default `5s`) MUST mark the connection dead, fail all in-flight streams on that socket with `ERR_CONN_CLOSED`, and evict it from the pool.
4. **Graceful Drain (`GOAWAY`):** During rolling upgrades (`preStop` drain per [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) §4), a server emits `0x88` `GoAway` carrying `last_stream_id`. Clients MUST immediately stop assigning new streams to that connection while allowing in-flight streams `<= last_stream_id` to complete within the drain deadline.

### 5. Multiplexed Stream Credit Flow Control

To prevent slow receivers from exhausting memory or stalling control opcodes (`0x39`–`0x56`, `0x87`, `0x88`), ZAP v2 defines explicit credit-based flow control extending [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §2:

| Opcode | Name | `stream_id` | Payload Layout | Semantics |
| :--- | :--- | :--- | :--- | :--- |
| `0x85` | `WindowUpdate` | `0` (conn) or `>0` (stream) | `[be32 credit_bytes]` | Grants `credit_bytes` (`> 0`) of additional send window to peer |
| `0x86` | `StreamReset` | `>0` (stream) | `[be16 err_code][be16 rsv]` | Abruptly cancels a single stream without disturbing sibling streams |
| `0x87` | `PingPong` | `0` (conn) | `[be64 opaque_nonce]` (`flags & 0x01 == ACK`) | Liveness probe and RTT estimation |
| `0x88` | `GoAway` | `0` (conn) | `[be64 last_stream_id][be16 err_code]` | Graceful connection drain and shutdown notice |

Normative flow-control invariants:

1. **Initial Windows:** Every new connection starts with a connection-level receive window of `4 MiB` (`4,194,304 B`) and a per-stream receive window of `512 KiB` (`524,288 B`), tunable during handshake settings within `[64 KiB, 64 MiB]`.
2. **Strict Credit Accounting:** Only payload bytes of `0x82`, `0x83`, and `0x84` frames consume flow-control credit; control frames (`0x85`–`0x88`) NEVER consume credit and MUST bypass data queues via a bounded high-priority control ring so `WindowUpdate`, `StreamReset`, and `PingPong` are never head-of-line blocked.
3. **Zero-Alloc Window Refill:** Receivers SHOULD emit `0x85` `WindowUpdate` once consumed bytes reach `>= 50%` of the active window, coalescing updates to avoid packet amplification. A peer receiving payload bytes exceeding the granted window MUST immediately close the connection with `ERR_FLOW_CONTROL`.
4. **Backpressure Propagation:** When either the per-stream or connection send window reaches `0`, writers MUST suspend stream writes until credit arrives or the caller's context/deadline expires (in which case the sender MUST emit `0x86` `StreamReset` with `ERR_CANCELLED` and release all pooled buffers immediately).

### 6. Companion Standard Alignment (`LP-0225`)

This specification is wire-identical to Lux Network **`LP-0225`** (*Pure-PQ Zero-Alloc ZAP v2 Transport and Handshake Profile*). Services spanning `hanzoai/*`, `luxdao/*`, and `zooai/*` MUST preserve identical frame headers, `0x82`–`0x88` opcodes, `ML-KEM-1024` / `ML-DSA-65` transcript labels, and flow-control error codes so cross-network peers interoperate with zero protocol adapters.

## Rationale

Post-quantum cryptographic primitives carry larger keys and signatures than legacy elliptic curves, making heap-allocation discipline a first-order protocol concern rather than an optional micro-optimization. Requiring pooled 64 KiB slab buffers, `0 B/op` key schedule and ratcheting primitives, fresh `ML-KEM-1024` resumption, and explicit credit-based backpressure ensures Pure-PQ ZAP v2 delivers lower tail latency and tighter memory bounds than legacy HTTP/2 or gRPC meshes while retaining 100% post-quantum security.

## Security Considerations

- **Residual Key Exposure in Pooled Memory:** Reusing `HandshakeScratchPool` and `POOL_STD` buffers creates a side-channel or cross-request leakage risk if buffers are not scrubbed. Mandatory zeroization of all key, transcript, and plaintext scratch regions before pool return eliminates cross-session leakage.
- **Resumption Downgrade & Replay:** Binding `SessionTicket` to a fresh ephemeral `ML-KEM-1024` exchange, enforcing single-use anti-replay windows, capping ticket TTL to `<= 15m` (and never beyond certificate `NotAfter`), and rejecting 0-RTT mutating RPCs prevents ticket-theft forward-secrecy loss and replay attacks.
- **Flow-Control DoS:** Strict initial window bounds, hard `max_frame_size` caps, priority control rings, and immediate `ERR_FLOW_CONTROL` termination prevent malicious or misbehaving peers from triggering OOM or connection-wide deadlocks.
- **No Classical Fallback:** Consistent with [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md), any peer offering classical or hybrid KEMs or non-empty ALPN MUST be rejected fail-closed.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport and gRPC Elimination
- [HIP-0122](./hip-0122-zip-zap-native-application-server.md) — ZIP — ZAP-Native Application Server
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA Post-Quantum PKI and Workload Identity
- [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) — Unified Binary ZAP Transport and Event Bus
- [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md) — Three-Tier Pure-PQ Internal Network PKI and SPIFFE mTLS
- [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Pure Native Binary PQ ZAP and Binary WebSocket Transport
- Companion Lux Standard: `LP-0225` — Pure-PQ Zero-Alloc ZAP v2 Transport and Handshake Profile

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
