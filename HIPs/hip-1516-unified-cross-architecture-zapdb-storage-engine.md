---
hip: 1516
title: "Unified Cross-Architecture ZapDB Storage Engine — Zero-Raft Pluggable 1x Per-Node Storage Plane for KV, Hanzo SQL (zap_tam), Hanzo Datastore, Quasar Ledger, and Hanzo PubSub/Streams"
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Infrastructure
status: Draft
implementation-go: partial
implementation-rust: partial
implementation-cpp: partial
created: 2026-12-31
updated: 2026-12-31
requires: HIP-0065, HIP-0107, HIP-0120, HIP-0144, HIP-0401, HIP-0402, HIP-0403, HIP-0405, HIP-1482, HIP-1486, HIP-1498, HIP-1501, HIP-1512, HIP-1515
---

# HIP-1516: Unified Cross-Architecture ZapDB Storage Engine — Zero-Raft Pluggable 1x Per-Node Storage Plane for KV, Hanzo SQL (zap_tam), Hanzo Datastore, Quasar Ledger, and Hanzo PubSub/Streams

## Abstract

This specification defines the **Zero-Raft Pluggable 1x Per-Node Unified ZapDB Storage Plane** across `hanzod`, `luxd`, `zood`, `hanzo-kv`, `hanzo-sql`, `hanzo-datastore`, and **Hanzo PubSub / Hanzo Streams**. Rather than running five independent storage or messaging engines with competing write-ahead logs, page caches, auxiliary Raft groups, and replication protocols on every host, each node operates **one canonical ZapDB storage plane** (`lux-rs/zapdb` in Rust, exposed through a pluggable `ZapDbBackend` trait and `libzapdb` C-ABI `zapdb.h` supporting in-process, local `0600` Unix Domain Socket `/run/hanzo/zapdb.sock`, and 100% Pure-PQ mTLS 1.3 binary ZAP `:9182` attachment with `ML-KEM-1024` + `ML-DSA-65/87`, zero plaintext TCP, zero hybrid `X25519MLKEM768`, via opcodes `302`, `304..=308`, and `ZAP1` `310..=315`).

All five vertical data and messaging workloads share **one group-commit NVMe write queue** and **Zero Raft**: **Quasar `HZQ2` in `hanzod`** is the sole consensus and replication stream across five canonical big-endian sort-preserving keyspace namespaces (`0x01` Embedded KV, `0x02` Hanzo SQL MVCC tuples via `contrib/zap_tam`, `0x03` Hanzo Datastore OLAP columnar stripes + S3 cold tier, `0x04` Quasar chain ledger, and `0x05` **Hanzo PubSub / Hanzo Streams** with `StreamMetaKey`, `StreamMsgKey`, `ConsumerAckKey`, and `<1ms` `STREAM_WAIT` broadcast wake on local append and `HZQ2` follower apply) and little-endian portable binary value envelopes (`"ZPT2"`, `"EKV1"`, `"ZTM1"`, stream payloads, and 64-byte `ZoneMapEntry`). Fixed cross-architecture binary layouts make every SST, value log, WAL segment, and S3 manifest byte-for-byte portable between ARM64 (`dgx`) and x86_64 (`evo`, `van`) nodes — eliminating `pg_control` CPU-architecture lock-in, physical WAL timeline splits, auxiliary Raft clusters, competing `fsync` storms, and multi-hour logical dump/restore migrations.

## Motivation

Operating a sovereign cloud data and messaging substrate across heterogeneous ARM64 (`dgx`) and x86_64 (`evo`, `van`) nodes exposes four structural defects when KV, SQL, OLAP Datastore, consensus ledgers, and event streams each maintain separate storage engines:

1. **Competing `fsync` Storms and Cross-Service Lockouts**: When KV, SQL, Datastore, consensus ledgers, and messaging brokers flush independent WALs, memtables, and compaction queues onto the same NVMe namespace, uncoordinated `fdatasync` barriers serialize the device submission queue, inflate tail latency across unrelated tenants, and fragment host RAM across duplicate block caches.
2. **Architecture-Locked Binary Storage (`pg_control`)**: Native heap storage embeds host-endian headers, platform alignment assumptions, and `pg_control` binary signatures that refuse to mount across ARM64 and x86_64 nodes. Moving stateful SQL workloads between architectures requires multi-hour logical dump/restore procedures instead of direct block or object-store attachment.
3. **Fragmented Replication, Auxiliary Raft Groups, and WAL Timeline Splits**: Running separate Raft consensus groups for KV or messaging streams alongside physical SQL WAL streaming, OLAP part replication, and node consensus log sync creates divergent fencing models, multi-protocol split-brain recovery (`pg_rewind`), and non-atomic cross-service crash points.
4. **Local-Disk Lock-In for Cold Analytical Data**: Binding historical OLAP column parts permanently to node-local NVMe prevents stateless Datastore compute pods from scaling horizontally over native Hanzo S3 (`hanzo-s3`) with fast cold starts.

Unifying all five data and messaging planes behind one Zero-Raft, pluggable, cross-architecture, 1x per-node ZapDB engine over 100% Pure-PQ `ML-KEM-1024` ZAP removes all four failure modes with one storage binary, one NVMe commit queue, and one Quasar `HZQ2` consensus and replication stream.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Pluggable 1x Per-Node Unified ZapDB Storage Plane

#### §1.1 Single-Plane Node Topology (`hanzod`, `luxd`, `zood`)

Every stateful cluster node MUST run **at most one authoritative ZapDB storage engine instance** (`1x` per node, canonical implementation `lux-rs/zapdb`) serving all five vertical data and messaging domains:

```text
  hanzo-kv    hanzo-sql / zap_tam    hanzo-datastore    Quasar Ledger    Hanzo PubSub / Streams
   (0x01)           (0x02)               (0x03)            (0x04)                (0x05)
     \                \                    |                 /                     /
      +----------------+-------------------+----------------+---------------------+
                                           |
     Pluggable ZapDbBackend / zapdb_open_endpoint (inproc | 0600 UDS | Pure-PQ mTLS 1.3 :9182)
                                           |
                                           v
              +----------------------------------------------------------------+
              |  1x Per-Node Unified ZapDB Engine (lux-rs/zapdb, ZERO RAFT)    |
              |  - ONE group-commit NVMe write queue (LSN-ordered, 0x01..0x05) |
              |  - ONE shared block cache & compaction scheduler               |
              |  - ONE Quasar Pure-PQ ZAP consensus & replication stream (HZQ2)|
              |  - ONE in-process <1ms STREAM_WAIT broadcast hub (0x05)        |
              +----------------------------------------------------------------+
                            |                                   |
                            v                                   v
                  Local NVMe Hot Tier (L0..L2)        Hanzo S3 Cold Tier (ZTM1)
```

1. **Single Group-Commit NVMe Write Queue**: All mutations across namespaces `0x01`–`0x05` MUST enter a single strictly LSN-ordered group-commit pipeline that coalesces concurrent callers into batched `io_uring` / `fdatasync` commits. Independent services MUST NOT open competing raw WAL files on the same NVMe device.
2. **Zero Raft — Sole Quasar `HZQ2` Consensus & Replication Stream**: **Zero Raft** consensus instances MUST exist anywhere across the data or messaging plane. Quasar **`HZQ2`** inside `hanzod` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md), §6.3) is the **sole** consensus and replication stream for KV (`0x01`), SQL (`0x02`), Datastore (`0x03`), Ledger (`0x04`), and **Hanzo PubSub / Hanzo Streams** (`0x05`) — guaranteeing one monotonic epoch (`ha.EpochFence`, [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)), one consistent crash-recovery watermark, zero auxiliary Raft election storms, and zero physical WAL timeline divergence.
3. **Unified Memory and Compaction Governance**: Block cache, memtable write buffers, and L0–L2 background compaction threads are budgeted once per node so analytical bulk ingestion or stream spikes cannot starve low-latency SQL or Quasar consensus commits.

#### §1.2 Pluggable `ZapDbBackend` Trait and `zapdb_open_endpoint` C-ABI

`hanzod`, `luxd`, `zood`, `hanzo-kv`, `hanzo-sql` (`contrib/zap_tam`), `hanzo-datastore`, and **Hanzo PubSub / Hanzo Streams** MUST treat the underlying ZapDB engine as a **pluggable backend** rather than hard-coding storage internals:

- **Rust / Go Runtime Contract (`ZapDbBackend`)**: Provides uniform `open_endpoint(uri, opts)`, `begin_tx(mode, snapshot_lsn)`, `get`, `put`, `delete`, `write_batch`, `scan_prefix`, `stream_append`, `stream_read`, `stream_ack`, `stream_trim`, `stream_info`, `stream_wait`, `snapshot_lsn`, `apply_hzq2_chunk`, and `flush_tier_manifest` operations.
- **C-ABI Contract (`libzapdb`, `zapdb.h`)**: Exposes the exact same operations through opaque handles (`zapdb_handle_t`, `zapdb_tx_t`, `zapdb_iter_t`) initialized via `zapdb_open_endpoint(const char *uri, const zapdb_opts_t *opts, zapdb_handle_t **out)`.

Every conformant backend MUST support all three endpoint URI schemes with identical transactional and keyspace semantics:

| Endpoint URI | Attachment Mode | Primary Use Case | Security Boundary |
| :--- | :--- | :--- | :--- |
| `inproc://<data-dir>` | Direct in-process `lux-rs/zapdb` handle | Unified node host (`hanzod`/`luxd`/`zood`), embedded single-node dev, CI conformance harnesses | Process memory boundary + filesystem permissions (`0700`) |
| `zap+unix:///run/hanzo/zapdb.sock` | External same-host 1x ZapDB daemon over mode `0600` Unix Domain Socket (`[be32 len][ZAP\0 v2]` / `ZAP1`, opcodes `302`, `304..=308`, `310..=315`) | Co-located `hanzo-kv`, `hanzo-sql` (`zap_tam`), `hanzo-datastore`, Hanzo PubSub/Streams, and local plugins sharing one NVMe group-commit queue | Mode `0600` socket + kernel `SO_PEERCRED` UID/GID + per-namespace ACL (Security Considerations) |
| `zap://<host>` (default `:9999`) or `zap://<host>:9182` | Networked 100% Pure-PQ mTLS 1.3 binary ZAP (`ML-KEM-1024` + `ML-DSA-65/87`, `NextProtos: nil`, zero plaintext TCP, zero hybrid `X25519MLKEM768`, zero `zap+pq://` scheme soup; opcodes `302`, `304..=308`, `310..=315`) | Stateless `Deployment/cloud`, portless `.zt` service URLs (`zap://kv.zt`, `zap://sql.zt`, `zap://datastore.zt`, `zap://pubsub.zt`), horizontal Datastore query pods, remote SQL read replicas, remote Hanzo PubSub/Streams producers/consumers, cross-node Quasar `HZQ2` replication | Tier 1 Strict Pure-PQ mTLS ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1, [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §1.1) |

Any alternate or next-generation ZapDB implementation (e.g., an NVMe-native `io_uring` or SPDK backend) MAY plug into `ZapDbBackend` / `libzapdb` without modifying KV, SQL, Datastore, Quasar, or Hanzo PubSub/Streams callers provided it satisfies §2–§6.

### §2 Cross-Architecture Keyspace Layout and Portable Binary Formats

#### §2.1 Canonical Big-Endian Sort-Preserving Keyspaces (`0x01`–`0x05`)

Every key stored in ZapDB MUST begin with a 1-byte namespace prefix followed by fixed-width **big-endian** (`be16`, `be32`, `be64`) integer fields so unsigned lexicographical byte comparison (`memcmp`) produces identical sort order across every CPU architecture:

| Namespace | Prefix Byte | Canonical Key Encoding (Big-Endian Fields) | Ordering Guarantee |
| :--- | :--- | :--- | :--- |
| **Embedded KV** | `0x01` | `[0x01][tenant_id: be64][bucket_len: be16][bucket][user_key][inv_ver: be64]` | Tenant-isolated lexicographical scans; newest version first (`inv_ver = u64::MAX ^ ver`) |
| **Hanzo SQL MVCC (`zap_tam`)** | `0x02` | Tuple: `[0x02][db_oid: be32][rel_oid: be32][0x00][row_key: be64][inv_xid: be64]`<br>Index: `[0x02][db_oid: be32][idx_oid: be32][0x01][encoded_idx_key][row_key: be64]` | Table-contiguous range scans; newest committed MVCC version first (`inv_xid = u64::MAX ^ xid`) |
| **Hanzo Datastore OLAP** | `0x03` | `[0x03][db_id: be32][table_id: be32][part_id: be64][stripe_id: be64][kind: u8][col_id: be32]` (`kind`: `0x00` StripeMeta, `0x01` ZoneMap, `0x02` ColumnChunk, `0x03` `ZTM1` S3TierManifest) | Partition- and stripe-ordered scans; zone-map records clustered ahead of column chunks |
| **Quasar Chain & HA Ledger** | `0x04` | `[0x04][chain_id: be32][domain_tag: u8][height_or_epoch: be64][key_bytes]` | Domain-separated by `ChainID` ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §2.1); strictly height/epoch ordered |
| **Hanzo PubSub / Hanzo Streams** | `0x05` | `StreamMetaKey`: `0x05 \|\| 0x00 \|\| stream_id(16B)`<br>`StreamMsgKey`: `0x05 \|\| 0x01 \|\| stream_id(16B) \|\| seq_be64(8B)`<br>`ConsumerAckKey`: `0x05 \|\| 0x02 \|\| stream_id(16B) \|\| consumer_id(16B)` | Stream-contiguous metadata (`0x00`), strictly ascending `seq_be64` message log scans and prefix trims (`0x01`), and O(1) durable per-consumer cursor lookup (`0x02`) |

Prefix byte `0x00` is reserved exclusively for ZapDB internal catalog metadata (LSN watermarks, epoch fences, compaction horizons, and active `ZTM1` tier pointers). Prefix bytes `0x06`–`0xFF` are reserved for future HIP allocation.

#### §2.2 Little-Endian Portable Binary Value Envelopes (`"ZPT2"`, `"EKV1"`, `"ZTM1"`, Stream Payloads)

All persisted value payloads across namespaces `0x01`–`0x05` MUST use explicit **little-endian** (`le16`, `le32`, `le64`), packed fixed-offset headers with explicit format versions, zero compiler-inserted struct padding, zero pointer-width (`usize`) fields, and a trailing `crc32c` (`u32 LE`) checksum over the preceding envelope bytes:

1. **`"ZPT2"` (`0x5A 0x50 0x54 0x32` — ZapDB Portable Tuple v2, namespace `0x02`)**:
   ```text
   [magic: "ZPT2" (4B)][version: u16 LE = 2][flags: u16 LE]
   [xmin: u64 LE][xmax: u64 LE][cid: u32 LE][natts: u16 LE][null_bitmap_len: u16 LE]
   [null_bitmap: null_bitmap_len B]
   [att_offsets: u32 LE * natts]
   [datum_bytes: canonical fixed-LE / length-prefixed payload (optional Zstd when flags & 0x0001)]
   [crc32c: u32 LE]
   ```
   - `flags` bit `0x0001` indicates Zstd-compressed `datum_bytes`; bit `0x0002` marks an MVCC delete tombstone; bit `0x0004` marks an inline large-object value (> 2 KiB) stored directly in ZapDB's value log without TOAST indirection.
2. **`"EKV1"` (`0x45 0x4B 0x56 0x31` — Embedded KV Entry v1, namespace `0x01`)**:
   ```text
   [magic: "EKV1" (4B)][version: u16 LE = 1][flags: u16 LE]
   [revision: u64 LE][lease_expiry_ns: u64 LE][cas_token: u64 LE][val_len: u32 LE]
   [val_bytes: val_len B][crc32c: u32 LE]
   ```
   - Supports atomic `CASDEL`, `CASEXTEND`, `RATELIMIT`, and `PUBLISH` semantics exposed over `ZAP_MSG_KV_BIN = 302` ([HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) §2).
3. **`"ZTM1"` (`0x5A 0x54 0x4D 0x31` — ZapDB Tiered Manifest v1, namespaces `0x00` / `0x03`)**:
   ```text
   [magic: "ZTM1" (4B)][version: u16 LE = 1][flags: u16 LE]
   [min_lsn: u64 LE][max_lsn: u64 LE][byte_len: u64 LE]
   [blake3_digest: 32B]
   [s3_key_len: u16 LE][s3_key: UTF-8 bytes]
   [zonemap_count: u32 LE][zonemap_entries: 64B * zonemap_count]
   [crc32c: u32 LE]
   ```
4. **Hanzo PubSub / Hanzo Streams Envelopes (namespace `0x05`)**:
   - `StreamMetaKey` (`0x05 || 0x00 || stream_id(16B)`), `StreamMsgKey` (`0x05 || 0x01 || stream_id(16B) || seq_be64(8B)`), and `ConsumerAckKey` (`0x05 || 0x02 || stream_id(16B) || consumer_id(16B)`) values MUST use fixed little-endian headers (`u64 LE` sequence/timestamp/retention fields, `u32 LE` payload/header lengths, zero padding) with trailing `crc32c` (`u32 LE`), guaranteeing byte-for-byte cross-architecture portability across ARM64 and x86_64 nodes.

#### §2.3 Cross-Architecture Binary Portability Invariant (ARM64 `dgx` ↔ x86_64 `evo`/`van`)

1. **Zero Architecture Lock-In**: Every SST block, value-log segment, WAL record, `"ZPT2"` tuple, `"EKV1"` entry, `"ZTM1"` manifest, `0x05` stream record, and 64-byte `ZoneMapEntry` MUST be strictly deterministic and bit-identical regardless of whether it was created on `linux/arm64` (`dgx`) or `linux/amd64` (`evo`, `van`).
2. **Direct Mount Without Logical Restore**: Copying a quiescent ZapDB directory or mounting a `"ZTM1"` S3 snapshot produced on ARM64 onto an x86_64 node (or vice versa) MUST succeed directly on first open with identical BLAKE3 digests, identical SQL row visibility, identical Datastore zone-map pruning, and identical Hanzo Streams sequence/consumer-ack state — eliminating `pg_control` CPU/alignment incompatibility and multi-hour logical dump/restore migrations.

### §3 Hanzo SQL Table Access Method (`contrib/zap_tam`, `USING zapdb`)

#### §3.1 `TableAmRoutine` over `libzapdb` (`zapdb.h`)

`hanzoai/sql` (`contrib/zap_tam`) implements a native PostgreSQL `TableAmRoutine` registered as access method **`zapdb`** (`CREATE TABLE ... USING zapdb;`) linked against `libzapdb` (`zapdb.h`):

```c
/* Minimal normative C-ABI surface in zapdb.h */
int zapdb_open_endpoint(const char *uri, const zapdb_opts_t *opts, zapdb_handle_t **out);
int zapdb_close(zapdb_handle_t *db);
int zapdb_tx_begin(zapdb_handle_t *db, uint64_t snapshot_lsn, uint32_t flags, zapdb_tx_t **out);
int zapdb_tx_get(zapdb_tx_t *tx, const uint8_t *k, size_t klen, zapdb_buf_t *val_out);
int zapdb_tx_put(zapdb_tx_t *tx, const uint8_t *k, size_t klen, const uint8_t *v, size_t vlen);
int zapdb_tx_delete(zapdb_tx_t *tx, const uint8_t *k, size_t klen);
int zapdb_tx_commit(zapdb_tx_t *tx, uint64_t *commit_lsn_out);
int zapdb_tx_abort(zapdb_tx_t *tx);
int zapdb_iter_seek(zapdb_tx_t *tx, const uint8_t *prefix, size_t plen, zapdb_iter_t **out);
int zapdb_iter_next(zapdb_iter_t *it, zapdb_slice_t *k_out, zapdb_slice_t *v_out);
void zapdb_iter_close(zapdb_iter_t *it);
```

- In production multi-service deployments, `zap_tam` opens `zap+unix:///run/hanzo/zapdb.sock` (mode `0600`) so all SQL backends share the node's single 1x ZapDB group-commit NVMe queue with `hanzo-kv`, `hanzo-datastore`, Hanzo PubSub/Streams, and `hanzod`.
- In single-process tests or standalone SQL nodes, `zap_tam` opens `inproc://<data-dir>` through the identical C-ABI.

#### §3.2 Zero TOAST Tables (`relation_needs_toast_table = false`)

1. `zap_tam`'s `TableAmRoutine.relation_needs_toast_table` callback MUST unconditionally return `false`.
2. Oversized attributes (`TEXT`, `BYTEA`, `JSONB`, vector embeddings) MUST be serialized inline inside `"ZPT2"` with optional Zstd compression (`flags & 0x0001`) and persisted natively via ZapDB's value-log separation (`flags & 0x0004`).
3. Eliminating auxiliary `pg_toast_*` tables removes TOAST OID wraparound contention, secondary chunk index seeks, and dual-relation write amplification.

#### §3.3 MVCC `inv_xid` Ordering and Compaction Horizon Reclamation

1. **Newest-First Seek**: Because namespace `0x02` appends `inv_xid = UINT64_MAX ^ xid` in big-endian order, seeking `[0x02][db_oid][rel_oid][0x00][row_key]` positions the iterator directly on the newest tuple version first. Snapshot visibility checks evaluate `xmin`/`xmax` in `"ZPT2"` against the SQL transaction snapshot without traversing backward heap chains.
2. **Compaction-Driven Garbage Collection**: The cluster's global `oldest_xmin` horizon is published via Quasar (`DomainDataSQL = 0x48410003`) to ZapDB's LSM compaction filter, which automatically drops superseded MVCC versions (`xmax < oldest_xmin`) during background SST compaction — eliminating `VACUUM FULL` table rewrites and heap bloat stalls.

#### §3.4 Quasar ZAP Replication Replacing Physical WAL Timeline Splits

1. `zap_tam` relations replicate strictly via ZapDB's Zero-Raft Quasar-certified **`HZQ2`** stream (§6.3) under `DomainDataSQL = 0x48410003` ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §2.1).
2. Writer promotion advances a monotonic `ha.EpochFence` token; any demoted primary rejects new commits synchronously (`ERR_STALE_EPOCH`), eliminating PostgreSQL physical WAL timeline divergence and `pg_rewind` rebuilds.
3. Cross-architecture SQL HA pairs (e.g., an ARM64 primary on `dgx` and x86_64 standby on `evo` or `van`) replicate `"ZPT2"` tuples directly over `HZQ2` with zero architecture translation.

### §4 Hanzo Datastore OLAP Columnar Stripes and S3 Cold Tier

#### §4.1 Fixed 64-Byte Portable Binary `ZoneMapEntry`

Every OLAP columnar stripe under namespace `0x03` MUST maintain a packed array of fixed **64-byte** little-endian `ZoneMapEntry` structs (zero padding, exact byte offsets) enabling vectorized predicate pushdown before decompressing any column payload:

| Byte Offset | Size | Field | Encoding / Semantics |
| :--- | ---: | :--- | :--- |
| `0..4` | 4 B | `col_id` | `u32 LE` — canonical column identifier within `table_id` |
| `4..5` | 1 B | `type_tag` | `u8` — `0x01` `i64`, `0x02` `u64`, `0x03` `f64`, `0x04` `timestamp_ns`, `0x05` `utf8_prefix16`, `0x06` `decimal128` |
| `5..6` | 1 B | `codec_tag` | `u8` — `0x00` plain, `0x01` zstd, `0x02` delta+zstd, `0x03` dict+zstd, `0x04` rle+zstd |
| `6..8` | 2 B | `flags` | `u16 LE` — bit `0`: `has_nulls`, bit `1`: `all_null`, bit `2`: `sorted_asc`, bit `3`: `s3_tiered` |
| `8..16` | 8 B | `row_count` | `u64 LE` — total rows in stripe column chunk |
| `16..24` | 8 B | `null_count` | `u64 LE` — null values in stripe column chunk |
| `24..40` | 16 B | `min_val` | Fixed 16 B little-endian scalar (zero-extended) or 16-byte unsigned lexicographical prefix for strings |
| `40..56` | 16 B | `max_val` | Fixed 16 B little-endian scalar (zero-extended) or 16-byte unsigned lexicographical prefix for strings |
| `56..60` | 4 B | `compressed_bytes` | `u32 LE` — compressed column chunk byte length |
| `60..64` | 4 B | `crc32c` | `u32 LE` — Castagnoli CRC32C over bytes `0..60` |

Query planners evaluate range, equality, and `IS NULL` / `IS NOT NULL` predicates directly over the 64-byte `ZoneMapEntry` array and skip non-matching stripes without issuing NVMe or S3 reads.

#### §4.2 Columnar Compression Codecs (`Zstd`, `Delta`, `Dict`, `RLE`)

Column chunks (`kind = 0x02` under namespace `0x03`) encode typed column vectors using deterministic codec tags recorded in `ZoneMapEntry.codec_tag`:

- **Delta-of-Delta + Zstd (`0x02`)**: Default for monotonic `timestamp_ns`, sequence IDs, and monotonically increasing counters.
- **Dictionary + Bitpack + Zstd (`0x03`)**: Default for low-cardinality UTF-8 labels, service names, tenant IDs, and enum columns.
- **RLE + Zstd (`0x04`)**: Default for sorted partition keys and low-entropy boolean/flag columns.
- **Raw Zstd (`0x01`)**: Default for high-entropy blobs, traces, and unstructured payloads.

#### §4.3 `ZTM1` S3-Tiered Immutable Cold SST Manifests and Stateless Scaling

1. **Hot NVMe Working Set (`L0..L2`)**: Active ingestion memtables and hot `L0..L2` LSM levels reside on local NVMe inside the node's 1x ZapDB instance for sub-millisecond ingestion and recent-window queries.
2. **Immutable Cold Tiering to `hanzo-s3`**: Compaction promotes immutable cold SSTs and aged OLAP stripes (`L3+`) to native Hanzo S3 ([HIP-0405](./hip-0405-s3-crd.md), [HIP-0107](./hip-0107-streaming-replication-over-vfs.md)) under content-addressed object keys and atomically commits a `"ZTM1"` manifest (§2.2) containing the S3 key, byte length, 32-byte BLAKE3 digest, and embedded `ZoneMapEntry[64B]` array.
3. **Stateless Fast-Booting Compute Pods**: Horizontal Datastore query pods attach to the Quasar-replicated `"ZTM1"` catalog via `zap://datastore.zt` (default `:9999`) or node multiplexer `zap://<host>:9182` (opcode `307`), prune stripes via 64-byte zone maps, cache hot `L0..L2` blocks on local ephemeral NVMe scratch, and range-fetch only matching cold stripes from `hanzo-s3` (`zap://s3.zt`) with mandatory BLAKE3 verification before decompression.

### §5 Workload `0x05`: Hanzo PubSub and Hanzo Streams

#### §5.1 Canonical Key Layout (`StreamMetaKey`, `StreamMsgKey`, `ConsumerAckKey`)

Namespace **`0x05`** natively implements durable ordered event logs (**Hanzo Streams**) and low-latency topic fanout (**Hanzo PubSub**) directly inside the 1x per-node ZapDB engine with zero separate messaging broker daemon:

| Key Kind | Sub-Prefix | Exact Byte Layout | Semantics |
| :--- | :---: | :--- | :--- |
| **`StreamMetaKey`** | `0x00` | `0x05 \|\| 0x00 \|\| stream_id(16B)` | Authoritative stream state (`first_seq`, `last_seq`, `msg_count`, `byte_count`, retention bounds, and `epoch`), updated atomically with every append or trim |
| **`StreamMsgKey`** | `0x01` | `0x05 \|\| 0x01 \|\| stream_id(16B) \|\| seq_be64(8B)` | Immutable ordered stream message keyed by 16-byte `stream_id` and 8-byte big-endian monotonic `seq_be64` (`1, 2, ...`) enabling contiguous `memcmp` range scans and prefix trims |
| **`ConsumerAckKey`** | `0x02` | `0x05 \|\| 0x02 \|\| stream_id(16B) \|\| consumer_id(16B)` | Durable per-consumer acknowledged cursor (`acked_seq`, `updated_ns`, consumer flags) updated atomically by `STREAM_ACK` |

1. **Fixed 16-Byte Identifiers**: Both `stream_id(16B)` and `consumer_id(16B)` are canonical 16-byte binary identifiers (e.g., BLAKE3-128 subject/stream digest or UUIDv7 bytes), eliminating variable-length delimiter ambiguity in composite keys.
2. **Atomic Append & Sequence Assignment**: `STREAM_APPEND` (`310`) assigns `next_seq = last_seq + 1` under the stream's epoch fence and writes `StreamMsgKey` + updated `StreamMetaKey` inside one atomic ZapDB group-commit write batch.

#### §5.2 `<1ms` `STREAM_WAIT` Broadcast Wake on Local Append and `HZQ2` Follower Apply

1. **Zero Polling Loops**: `STREAM_WAIT` (`315`) registers a waiter on `(stream_id, after_seq)` against ZapDB's in-process broadcast hub. If `last_seq > after_seq` already holds locally, `STREAM_WAIT` returns immediately without blocking.
2. **Dual Wake Triggers (`< 1 ms` Latency)**: The in-process broadcast channel for `stream_id` MUST fire immediately upon **both**:
   - **Local `STREAM_APPEND` commit** on the primary node (after the group-commit batch becomes visible), and
   - **Quasar `HZQ2` follower apply** (§6.3) on every replica node as soon as an applied `HZQ2` batch contains any `0x05 || 0x01 || stream_id(16B) || seq_be64(8B)` key.
3. **Unified PubSub & Durable Stream Semantics**: Ephemeral subscribers (`Hanzo PubSub`, canonical endpoint `zap://pubsub.zt`, default `:9999`) and durable consumer groups (`Hanzo Streams` with `ConsumerAckKey`) share the exact same `0x05` keyspace, `ZAP1` opcodes `310..=315`, and `<1ms` broadcast wake path over Pure-PQ ZAP — eliminating `nats://`, `nats-route://`, and plaintext `:8222` monitoring ports.

#### §5.3 Zero-Raft Consensus Across All Five Workloads

1. **Zero Raft Anywhere**: Neither Hanzo PubSub nor Hanzo Streams (nor KV, SQL, Datastore, or Ledger) MAY spawn a Raft consensus group, Raft WAL, or separate broker cluster.
2. **Single Quasar `HZQ2` Stream**: Every `0x05` append, ack, and trim replicates exclusively through `hanzod`'s Quasar `HZQ2` stream (§6.3), inheriting `ML-DSA-65` quorum certificates, monotonic `ha.EpochFence` failover, and single-queue NVMe durability automatically.

### §6 Pure-PQ Binary ZAP Wire and Zero-Raft `HZQ2` Replication Protocol

#### §6.1 Transport and Framing Invariant

1. **100% Pure-PQ mTLS 1.3 on `:9182`**: Every networked storage-plane connection (`:9182`) MUST enforce Tier 1 Strict Pure-PQ mTLS 1.3 (**`ML-KEM-1024`** + **`ML-DSA-65/87`**, `NextProtos: nil`) per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1 and [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §1. **Plaintext TCP is strictly forbidden** and **hybrid KEMs including `X25519MLKEM768` MUST be rejected** during handshake verification.
2. **Local `0600` UDS `/run/hanzo/zapdb.sock`**: Every same-host connection attaches to `/run/hanzo/zapdb.sock` (filesystem permissions `0600`, kernel `SO_PEERCRED` verified) using the exact same pure binary `ZAP1` / `[be32 len][ZAP\0 v2]` framing without JSON or base64 re-serialization.

#### §6.2 Unified Storage-Plane Binary Opcodes (`302`, `304..=308`, `310..=315`)

Building on `ZAP_MSG_KV_BIN = 302` ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §3, [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) §2), this specification allocates contiguous binary opcodes **`304..=308`** and pure binary `ZAP1` stream opcodes **`310..=315`** on mode `0600` UDS `/run/hanzo/zapdb.sock` and Pure-PQ mTLS 1.3 `:9182`:

| Opcode | Name | Scope | Binary Payload Operations |
| :--- | :--- | :--- | :--- |
| **`302`** | `ZAP_MSG_KV_BIN` | Namespace `0x01` (Existing) | Linearizable `GET`, `SET`, `DEL`, atomic `CASDEL`, `CASEXTEND`, `RATELIMIT`, `PUBLISH` over `"EKV1"` (`hanzoai/kv` SDK) |
| **`304`** | `ZAP_MSG_ZAPDB_TX_BIN` | Namespaces `0x01`–`0x05` | Fenced transactional `BEGIN`, `GET`, `PUT`, `DEL`, `BATCH_COMMIT`, `ABORT`, `SNAPSHOT_LSN` |
| **`305`** | `ZAP_MSG_ZAPDB_SCAN_BIN` | Namespaces `0x01`–`0x05` | Flow-controlled prefix/range iterator (`SEEK`, `NEXT_BATCH`, `CLOSE`) returning packed `[klen: u32 LE][k][vlen: u32 LE][v]` chunks |
| **`306`** | `ZAP_MSG_SQL_TAM_BIN` | Namespace `0x02` (`zap_tam`) | Batched SQL tuple `INSERT`, `UPDATE_MVCC`, `DELETE`, `SCAN_SNAPSHOT`, `INDEX_LOOKUP` over raw `"ZPT2"` envelopes |
| **`307`** | `ZAP_MSG_DATASTORE_STRIPE_BIN` | Namespace `0x03` (Datastore) | OLAP `STRIPE_APPEND`, `ZONEMAP_PRUNE`, `STRIPE_READ_COLS`, `TIER_MANIFEST_GET`, `TIER_MANIFEST_PUT` over `ZoneMapEntry[64B]` & `"ZTM1"` |
| **`308`** | `ZAP_MSG_ZAPDB_REPL_HZQ2` | All namespaces (`0x00`–`0x05`) | Zero-Raft Quasar-fenced `HZQ2` Zstd chunked replication (`SYNC_HELLO`, `CHUNK_FRAME`, `COMMIT_CERT`, `SNAPSHOT_MANIFEST`) |
| **`310`** | `STREAM_APPEND` (`ZAP1`) | Namespace `0x05` (PubSub/Streams) | Atomic monotonic `seq_be64` append (`StreamMsgKey` + `StreamMetaKey` update) with `<1ms` local broadcast wake |
| **`311`** | `STREAM_READ` (`ZAP1`) | Namespace `0x05` (PubSub/Streams) | Ordered contiguous range read over `StreamMsgKey` (`0x05 \|\| 0x01 \|\| stream_id(16B) \|\| seq_be64(8B)`) from `start_seq` with `max_msgs` / `max_bytes` bounds |
| **`312`** | `STREAM_ACK` (`ZAP1`) | Namespace `0x05` (PubSub/Streams) | Atomic durable consumer cursor update on `ConsumerAckKey` (`0x05 \|\| 0x02 \|\| stream_id(16B) \|\| consumer_id(16B)`) |
| **`313`** | `STREAM_TRIM` (`ZAP1`) | Namespace `0x05` (PubSub/Streams) | Retention trim deleting `StreamMsgKey` entries below cutoff sequence/age and advancing `StreamMetaKey.first_seq` |
| **`314`** | `STREAM_INFO` (`ZAP1`) | Namespace `0x05` (PubSub/Streams) | Inspect `StreamMetaKey` bounds (`first_seq`, `last_seq`, message/byte totals) and optional `ConsumerAckKey` lag |
| **`315`** | `STREAM_WAIT` (`ZAP1`) | Namespace `0x05` (PubSub/Streams) | Sub-millisecond (`<1ms`) blocking/streaming wait on `stream_id` woken immediately by local `STREAM_APPEND` commit or Quasar `HZQ2` follower apply |

#### §6.3 Zero-Raft `HZQ2` Quasar-Fenced Zstd Chunked Replication Frame

Quasar `HZQ2` inside `hanzod` is the **sole** consensus and replication stream for KV (`0x01`), SQL (`0x02`), Datastore (`0x03`), Ledger (`0x04`), and Hanzo PubSub / Hanzo Streams (`0x05`) (**Zero Raft** across the entire data plane). Replication chunks transmitted under opcode `308` (`ZAP_MSG_ZAPDB_REPL_HZQ2`) MUST use the canonical **`HZQ2`** binary envelope:

```text
[magic: "HZQ2" (4B)][version: u16 LE = 2][flags: u16 LE]
[epoch: u64 LE][start_lsn: u64 LE][end_lsn: u64 LE]
[raw_len: u32 LE][zstd_len: u32 LE][blake3_raw: 32B]
[zstd_payload: zstd_len B]
[quorum_cert_len: u32 LE][quorum_cert_bytes: ML-DSA-65 WeightedQuorumCert]
```

Follower apply rules:

1. Verify `quorum_cert_bytes` (`ML-DSA-65` threshold signature binding `epoch`, `start_lsn`, `end_lsn`, and `blake3_raw`) and confirm `epoch >= local_epoch`.
2. Enforce hard pre-allocation bounds on `zstd_len` and `raw_len` (default max `64 MiB` per decompressed chunk) before decompressing.
3. Decompress `zstd_payload`, verify `BLAKE3(raw_payload) == blake3_raw`, commit all decoded namespace `0x00`–`0x05` mutations atomically in one local ZapDB write batch, and immediately trigger the in-process **`<1ms` `STREAM_WAIT` broadcast wake** for every `stream_id(16B)` appended under namespace `0x05`.

### §7 Staged Migration and Qualification Gates

Rollout proceeds strictly through three gated stages — all builds and tests executed in Hanzo Factory CI (`hanzo build --cloud`, `hanzo test --cloud`), verified on non-live canary copies, and promoted one node at a time via `cd.hanzo.ai` with zero live host hand-edits:

| Stage | Scope | Mandatory Qualification Gates |
| :--- | :--- | :--- |
| **Stage 1: `libzapdb`, `zap_tam`, and `0x05` Stream CI Conformance** | `lux-rs/zapdb` (`libzapdb`, `zapdb.h`, `ZapDbBackend` trait), `hanzo-sql` (`contrib/zap_tam`), and Workload `0x05` (`ZAP1` `310..=315`) | 100% unit + fuzz parity for `"ZPT2"`, `"EKV1"`, `"ZTM1"`, `0x05` stream envelopes, and 64-byte `ZoneMapEntry`; `inproc://`, mode `0600` `zap+unix:///run/hanzo/zapdb.sock`, and Pure-PQ `zap://<host>` (`:9999`) / `zap://<host>:9182` equivalence; SQL regression pass for `USING zapdb`, `relation_needs_toast_table = false`, `inv_xid` MVCC isolation, and compaction horizon GC; `<1ms` `STREAM_WAIT` wake verification on local `STREAM_APPEND`. |
| **Stage 2: Cross-Arch Byte-Swap, Zero-Raft Failover, Crash Proof & Canary** | Heterogeneous ARM64 (`dgx`) ↔ x86_64 (`evo`/`van`) data portability + failure injection | Automated CI cross-arch test generates raw `0x01`–`0x05` SST/WAL/`"ZTM1"` bytes on `linux/arm64`, mounts them unmodified on `linux/amd64` (and reverse), and proves 100% BLAKE3 + SQL + ZoneMap + Stream + Quasar parity; `SIGKILL` crash-injection suite proves zero torn commits across the single group-commit queue; `HZQ2` failover test proves monotonic `EpochFence` demotion and `<1ms` follower `STREAM_WAIT` wake; non-live canary passes real workload replay. |
| **Stage 3: Online Cutover & Legacy Engine Retirement** | Production `hanzo-sql` tables, `hanzo-datastore` cold tier, Hanzo PubSub/Streams `0x05`, and 1x per-node `hanzod`/`luxd`/`zood` convergence | Zero-downtime online `hanzo-sql` cutover (`USING heap` → `USING zapdb`) via shadow copy + BLAKE3 row-digest verification + atomic catalog swap under `cd.hanzo.ai`; `hanzo-datastore` migrates part/zone-map catalogs onto namespace `0x03` (`"ZTM1"`) for stateless S3-backed query pods; Hanzo PubSub/Streams cuts over to ZapDB `0x05`; all legacy per-service embedded stores, standalone messaging brokers, auxiliary Raft groups, and physical WAL timelines retire cleanly. |

## Rationale

- **Why 1x per-node unified ZapDB over five per-service engines**: Funneling KV, SQL, Datastore, Quasar ledger, and Hanzo PubSub/Streams writes into one NVMe group-commit queue amortizes `fdatasync` latency across all active services, shares one RAM block cache without inter-process memory fights, and lets one Quasar `HZQ2` stream replicate a globally consistent crash point with Zero Raft.
- **Why Workload `0x05` inside ZapDB with `ZAP1` `310..=315`**: Expressing Hanzo PubSub and Hanzo Streams as three big-endian key prefixes (`StreamMetaKey`, `StreamMsgKey`, `ConsumerAckKey`) plus an in-process `<1ms` `STREAM_WAIT` broadcast hub triggered on both local append and `HZQ2` follower apply delivers sub-millisecond pub/sub fanout and durable stream replay without operating a separate broker fleet or secondary Raft consensus ring.
- **Why a pluggable `ZapDbBackend` trait and `zapdb_open_endpoint` C-ABI**: Decoupling upper engines (`hanzod`, `luxd`, `zood`, `hanzo-kv`, `zap_tam`, `hanzo-datastore`, Hanzo PubSub/Streams) from a single static library linkage allows one build to run embedded (`inproc://`), consolidated per-node (`zap+unix:///run/hanzo/zapdb.sock`), or disaggregated over 100% Pure-PQ mTLS 1.3 ZAP (`zap://<host>`, default `:9999`, or `zap://<host>:9182`), while permitting future storage-engine upgrades without changing upper-layer contracts.
- **Why big-endian keys with little-endian fixed values**: Big-endian keys guarantee identical lexicographical LSM ordering across every CPU architecture via raw `memcmp`, while little-endian fixed headers decode with zero byte-swapping on both ARM64 and x86_64 hosts and eliminate `pg_control` struct-alignment lock-in.
- **Why `relation_needs_toast_table = false` and `inv_xid` ordering**: Storing large attributes inline in `"ZPT2"` backed by ZapDB value-log separation removes TOAST catalog bloat and extra index lookups, while `inv_xid` ordering turns newest-version MVCC lookup into a single LSM seek and lets background compaction reclaim old versions automatically.
- **Why 64-byte `ZoneMapEntry` + `"ZTM1"` S3 manifests**: Keeping stripe min/max statistics in fixed 64-byte cache-line-aligned records enables SIMD-friendly predicate pushdown before any I/O, and anchoring immutable cold SSTs in `"ZTM1"` manifests lets stateless Datastore query pods scale horizontally against `hanzo-s3`.

## Security Considerations

1. **100% Pure-PQ mTLS 1.3 Network Links (Zero Plaintext TCP, Zero Hybrid `X25519MLKEM768`)**: All `:9182` ZapDB client and `HZQ2` replication streams MUST enforce `ML-KEM-1024` + `ML-DSA-65/87` and reject plaintext TCP, classical TLS, hybrid KEMs (`X25519MLKEM768`), and non-`ML-DSA` certificates via `VerifyPurePQTLSState` ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1), preventing classical downgrade and harvest-now-decrypt-later attacks.
2. **Mode `0600` UDS & Namespace Isolation on `/run/hanzo/zapdb.sock`**: Because multiple local services attach to the 1x per-node UDS socket, `/run/hanzo/zapdb.sock` MUST be created with mode `0600`, authenticate callers via kernel `SO_PEERCRED` (UID/GID/PID), and enforce a strict per-service namespace ACL table (e.g., `hanzo-kv` restricted to `0x01`, `hanzo-sql` to `0x02`, `hanzo-datastore` to `0x03`, `0x04` restricted exclusively to the consensus daemon, and Hanzo PubSub/Streams clients scoped to authorized `stream_id` prefixes under `0x05`). Cross-namespace reads or writes MUST fail closed.
3. **End-to-End Integrity and Replay Fencing**: Every `"ZPT2"`, `"EKV1"`, `"ZTM1"`, `0x05` stream record, and `ZoneMapEntry` validates its CRC32C checksum on read; every cold S3 SST fetched via `"ZTM1"` MUST match its 32-byte BLAKE3 digest before entering local cache; every `HZQ2` chunk MUST carry a valid `ML-DSA-65` `WeightedQuorumCert` and monotonic `ha.EpochFence` to block rogue-primary replay.
4. **Pre-Allocation Bounds on Binary & Zstd Frames**: Receivers handling opcodes `302`, `304..=308`, and `310..=315` MUST enforce hard upper bounds on `frame_len`, `zstd_len`, and `raw_len` before memory allocation or Zstd decompression to neutralize decompression-bomb and memory-exhaustion attacks.

## Conformance

An implementation conforms to HIP-1516 if and only if all seven automated qualification gates pass in Hanzo Factory CI:

1. **Pluggable Backend Equivalence**: Identical conformance test suite passes against `inproc://`, mode `0600` `zap+unix:///run/hanzo/zapdb.sock`, and Pure-PQ `zap://<host>` (`:9999`) / `zap://<host>:9182` through both `ZapDbBackend` and `libzapdb` (`zapdb.h`).
2. **Cross-Architecture Byte Portability**: Raw ZapDB directories and `"ZTM1"` S3 manifests written on `linux/arm64` open cleanly on `linux/amd64` (and reverse) with 100% BLAKE3 digest, SQL tuple, ZoneMap, `0x05` stream, and Quasar ledger parity.
3. **Hanzo SQL `zap_tam` Invariants**: `CREATE TABLE ... USING zapdb` verifies `relation_needs_toast_table = false`, inline Zstd large-value round-trip, `inv_xid` MVCC visibility across concurrent transactions, and crash-safe rollback.
4. **Datastore OLAP & S3 Cold-Tier Verification**: 64-byte `ZoneMapEntry` static size/offset assertions pass on both ARM64 and x86_64; predicate pushdown prunes non-matching stripes with zero S3 fetches; corrupted S3 bytes fail closed on BLAKE3 verification.
5. **Hanzo PubSub / Hanzo Streams (`0x05`) & `ZAP1` `310..=315` Verification**: Conformance tests verify `StreamMetaKey` (`0x05 || 0x00 || stream_id(16B)`), `StreamMsgKey` (`0x05 || 0x01 || stream_id(16B) || seq_be64(8B)`), and `ConsumerAckKey` (`0x05 || 0x02 || stream_id(16B) || consumer_id(16B)`), all six `ZAP1` opcodes (`310..=315`), and `<1ms` `STREAM_WAIT` broadcast wake on both local `STREAM_APPEND` commit and Quasar `HZQ2` follower apply.
6. **100% Pure-PQ Wire & Zero-Raft `HZQ2` Fencing**: Opcodes `302`, `304..=308`, and `310..=315` reject plaintext TCP, hybrid `X25519MLKEM768`, non-PQ TLS handshakes, non-zero reserved bits, oversized frames, and stale-epoch `HZQ2` chunks (`ERR_STALE_EPOCH`); UDS `0600` + `SO_PEERCRED` rejects cross-namespace access; static audit confirms Zero Raft consensus engines across the entire data plane.
7. **Zero Banned Storage Engines**: Static dependency scan confirms zero `bbolt`, `pebble`, `leveldb`, or `rocksdb` runtime imports per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §3.2.

## References

- [HIP-0065](./hip-0065-backup-disaster-recovery-standard.md) — Backup & Disaster Recovery Standard
- [HIP-0107](./hip-0107-streaming-replication-over-vfs.md) — Streaming Replication over VFS
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport & gRPC Elimination
- [HIP-0144](./hip-0144-where-state-lives.md) — Where State Lives
- [HIP-0401](./hip-0401-datastore-crd.md) — Datastore CRD
- [HIP-0402](./hip-0402-sql-crd.md) — SQL CRD
- [HIP-0403](./hip-0403-kv-crd.md) — KV CRD
- [HIP-0405](./hip-0405-s3-crd.md) — S3 CRD
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) — Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard
- [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md) — Zero-Raft Native hanzod Quasar HA and Hot-Swappable Bare-Metal hanzo-engine Supervision
- [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) — Unified Binary ZAP Engine with /v1/zap, /v1/ws, /v1/sse, /v1/graphql, and /v1/mcp Adapters
- [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Pure Native Binary PQ ZAP and Binary WebSocket Transport
- [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) — Hanzo Cloud Production Architecture — 100% Stateless Deployment/cloud, Zero-Raft 5-Workload Quasar ZapDB, and Four-Profile Ephemeral hanzo-vm Isolation
- NIST FIPS 203 — Module-Lattice-Based Key-Encapsulation Mechanism Standard (`ML-KEM`)
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (`ML-DSA`)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
