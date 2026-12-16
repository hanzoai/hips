---
hip: 1484
title: Cross-Client Conformance Fixtures
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-go: partial
implementation-rust: partial
implementation-cpp: partial
created: 2026-12-15
requires: HIP-0001, HIP-0020, HIP-0024, HIP-0114, HIP-0119, HIP-0120, HIP-0125, HIP-1020, HIP-1479, HIP-1482, HIP-1483
---

# HIP-1484: Cross-Client Conformance Fixtures

## Abstract

This draft supplements [HIP-1483](./hip-1483-joint-multi-client-conformance.md), Lux LP-0045 and Zoo ZIP-0043 with fixtures shared by Lux [LP-0180](https://lps.lux.network/docs/lp-0180) and Zoo [ZIP-0821](https://zips.zoo.ngo/docs/zip-0821). It describes the following six test surfaces.

1. A shared three-estate protocol namespace separating consensus/network primitives (LPs), compute/AI/PoAI/economic primitives (HIPs), and DeAI/DeSci/governance profiles (ZIPs) without duplication.
2. A supplemental nine-environment genesis fixture set ([schemas/genesis-networks.schema.json](../schemas/genesis-networks.schema.json) and [schemas/genesis-networks.json](../schemas/genesis-networks.json)) recording shared primary network IDs, logical network IDs, EIP-155 EVM chain IDs, candidate genesis artifact digests, disjoint port blocks, storage namespaces, and cryptographic domain separators across `{lux, hanzo, zoo} x {mainnet, testnet, devnet}`.
3. An optional, versioned C adapter (`hanzo_vm_abi_v1`), its WebAssembly adapter profile (`hanzo_vm_wasm_v1`), and consensus determinism rules across Go, Rust, and C++.
4. A target multi-network daemon CLI (`<daemon> run --networks all --environment all` and `<daemon> run --network <family> --environment <env>`) with strict storage, networking, and signing-domain isolation.
5. A 27-cell cross-client conformance and mixed-client consensus qualification contract covering `{go, rust, cpp} x {lux, hanzo, zoo} x {mainnet, testnet, devnet}`, cross-client portable snapshot restore, and anti-equivocation validator migration.
6. Deterministic byte-level test vectors ([schemas/multi-client-vectors.schema.json](../schemas/multi-client-vectors.schema.json) and [schemas/multi-client-vectors.json](../schemas/multi-client-vectors.json)) verified by [scripts/validate-multi-client-schemas.py](../scripts/validate-multi-client-schemas.py).

## Motivation

Operating three sovereign ecosystems (Lux, Hanzo, and Zoo) across three environments (mainnet, testnet, devnet) with three independent node runtimes (Go, Rust, and C++) can reduce exposure to correlated client failures. Without a single joint wire, ABI, domain-separation, and conformance specification, however, multi-client diversity introduces four concrete hazards:

1. **Cross-network and cross-environment replay**: If domain separators omit family, environment, logical network ID, EVM chain ID, or genesis digest, a peer handshake, consensus vote, Warp message, PoAI attestation record, or validator migration lease from testnet or devnet can collide with mainnet or cross family boundaries.
2. **State-root divergence across runtimes**: Floating-point arithmetic, hash-map iteration order, database-internal key layouts, or language-specific serializers (`gob`, `bincode`, unaligned C++ structs) cause Go, Rust, and C++ nodes executing the same block to compute different state roots and fork.
3. **VM plugin lock-in**: Coupling virtual machines to one host language runtime forces every VM to be rewritten three times rather than loading identically across Go, Rust, and C++ hosts through a single C ABI or deterministic WASM boundary.
4. **Double-signing during runtime migration**: Moving an active validator key from Go to Rust or C++ without a fenced, durable high-water mark and quiescent handoff lease risks slashable equivocation.

These fixtures let implementers check individual invariants before testing the daemons together.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119. For the supplemental formats below, all fixed-width integers on normative wire and preimage surfaces are big-endian unless stated otherwise. Fixture digests use SHA3-256 (`FIPS 202`) unless SHA-256 (`FIPS 180-4`) is explicitly named alongside it.

### 1. Shared Protocol Namespace (LP / HIP / ZIP)

[HIP-1483](./hip-1483-joint-multi-client-conformance.md) adopts the shared LP standards. Pin a reviewed revision of `luxfi/LPs/registries/networks.v1.json` under LP-0045 for client identities, network selection, security profiles and LP-0280 RPC paths. LP-1030 governs genesis shape and LP-3602 governs the base VM interface. The fixtures below describe candidate extensions and expected test inputs. Their requirements apply only to the specified test profile.

Compare each candidate against the registry, released genesis artifacts, activated protocol rules and actual client output. Any unresolved conflict blocks qualification of the affected scope until a reviewed, versioned binding resolves it. Record both values and their source revisions. No generator, adapter or client may resolve drift by silently changing a wire field, security profile, chain role or activation height.

| Corpus | Authority Scope | Canonical Anchors Reused | Joint Interop Anchor |
|---|---|---|---|
| **LPs (`luxfi/lps`)** | L0 consensus (Quasar), finality votes, ten-chain topology, ZAP wire format, PQ cryptography and cert profiles, primary network primitives | LP-0100, LP-0110, LP-0117, LP-0118, LP-0120, LP-0121, LP-0122, LP-0130, LP-0210, LP-0230, LP-0260, LP-4450, LP-4900, LP-4910 | LP-0045, LP-0180 |
| **HIPs (`hanzoai/hips`)** | Sovereign L1 compute/AI chain, PoAI work receipts and cross-chain `$AI` emission, governance token stack, HA fencing, ZAP cognitive transport, canonical `/v1/<svc>` APIs, multi-client schemas and vectors | [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0020](./hip-0020-blockchain-node-standard.md), [HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md), [HIP-0119](./hip-0119-hanzo-service-conventions.md), [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md), [HIP-1020](./hip-1020-chain-registry.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) | HIP-1483, HIP-1484 |
| **ZIPs (`zooai/zips`)** | Zoo chain profile, DeAI/DeSci protocols, Zoo DAO governance, `ZOO_STRICT_PQ` profile bindings | ZIP-0012, ZIP-0015, ZIP-0017, ZIP-0804, ZIP-0811, ZIP-0820 | ZIP-0043, ZIP-0821 |

Use the target registry for shared identities. LP-0180 and ZIP-0821 reference this repository for supplemental fixtures. A chain role describes validator ownership and settlement, independent of which client runs it.

### 2. Supplemental nine-environment fixtures

The product `{lux, hanzo, zoo} × {mainnet, testnet, devnet}` defines nine environments. [schemas/genesis-networks.json](../schemas/genesis-networks.json) and its [Draft 2020-12 schema](../schemas/genesis-networks.schema.json) record inputs for reproducing the fixture digests. A Lux network ID can appear in multiple families. It is distinct from an EVM chain ID, the consensus chain identifier and a genesis file hash.

#### 2.1 Network Identifiers, Topology, and Disjoint Port Allocation

The table reflects the checked-in fixture data. For each qualifying run, pin the actual genesis source revision, hash the source bytes, recompute the block-zero state root and verify the chain identity independently. Keep test ports disjoint on each host. Test port assignments confer no authority to change running listeners.

| ID | Family | Env | Fixture topology | Primary Net ID | Logical Net ID | EVM Chain ID (`CAIP-2`) | Native Token | Ports (RPC / P2P / ZAP / Metrics) | Genesis `SHA3-256` (prefix) |
|---|---|---|---|---:|---:|---:|---|---|---|
| `lux-mainnet` | `lux` | `mainnet` | `primary-l0` | `1` | `1` | `96369` (`eip155:96369`) | `LUX` | `9630 / 9631 / 9632 / 9633` | `0xf13c908479979391...` |
| `lux-testnet` | `lux` | `testnet` | `primary-l0` | `2` | `2` | `96368` (`eip155:96368`) | `LUX` | `9640 / 9641 / 9642 / 9643` | `0x63fdeddb64f32bb3...` |
| `lux-devnet` | `lux` | `devnet` | `primary-l0` | `3` | `3` | `96367` (`eip155:96367`) | `LUX` | `9650 / 9651 / 9652 / 9653` | `0xd7399195c11e24ac...` |
| `hanzo-mainnet` | `hanzo` | `mainnet` | `sovereign-l1` | `1` | `36963` | `36963` (`eip155:36963`) | `AI` | `9730 / 9731 / 9732 / 9733` | `0x430a7c57389335dd...` |
| `hanzo-testnet` | `hanzo` | `testnet` | `sovereign-l1` | `2` | `36962` | `36962` (`eip155:36962`) | `AI` | `9740 / 9741 / 9742 / 9743` | `0x039e2f91f10367aa...` |
| `hanzo-devnet` | `hanzo` | `devnet` | `sovereign-l1` | `3` | `36964` | `36964` (`eip155:36964`) | `AI` | `9750 / 9751 / 9752 / 9753` | `0xee089dd4da82cb7a...` |
| `zoo-mainnet` | `zoo` | `mainnet` | `anchored-l2` | `1` | `200200` | `200200` (`eip155:200200`) | `ZOO` | `9830 / 9831 / 9832 / 9833` | `0xda437997057a3116...` |
| `zoo-testnet` | `zoo` | `testnet` | `anchored-l2` | `2` | `200201` | `200201` (`eip155:200201`) | `ZOO` | `9840 / 9841 / 9842 / 9843` | `0x183ea0332bb4eb85...` |
| `zoo-devnet` | `zoo` | `devnet` | `anchored-l2` | `3` | `200202` | `200202` (`eip155:200202`) | `ZOO` | `9850 / 9851 / 9852 / 9853` | `0x9713b5659000643c...` |

Verify both `sha256` and `sha3_256` from the original artifacts. The fixture's `securityProfile`, `topology`, `certProfile` and `publicRpcUrl` cannot be used to configure a signer or select a live endpoint. Compare the profile ID and name, chain role, and RPC path against LP-0045 and LP-0280 before qualification. In particular, HIP-1483 binds Hanzo mainnet to strict profile `0x05` and forbids permissive `0x02` regardless of the fixture label. Check the following known differences before any use outside offline fixture tests. These differences were observed against `registries/networks.v1.json` version `v1.0.0`.

| Scope | Fixture value | LP-0045 reference | Qualification action |
|---|---|---|---|
| Hanzo, all environments | `0x02` labelled strict | `0x05` strict | Refuse conflicting ID and name bindings. |
| Lux devnet | `0x01` strict | `0x02` permissive | Require an explicit reviewed profile. Never downgrade automatically. |
| Zoo, all environments | `anchored-l2` | `sovereign-l1` | Confirm the released validator and settlement model with ZIP-0043. |
| All nine RPC paths | `/v1/bc/…` | `/v1/chain/<slug>/rpc` | Verify the exact LP-0280 path and chain identity at the selected endpoint. |

All 36 default TCP/UDP ports across the nine environments MUST remain mutually disjoint so a single multi-network supervisor can host all nine engines concurrently without port conflict.

#### 2.2 Cryptographic Domain Separation Formulas

These formulas produce domain-specific **fixture** digests. Each includes only the fields shown. Verify the complete environment binding independently before invoking a signer. Never substitute the fixture `chainIdDigest` for an issued blockchain ID or an LP-10603 proof-of-possession scope. If any binding differs from the activated profile, retain the fixture for offline comparison and withhold that qualification.

```text
chainIdDigest = SHA3-256(
    "hanzo/chain-id/v1\0" || ascii(family) || "\0" || ascii(environment) || "\0"
    || u64be(evmChainId) || genesisSha3_256
)

genesisBinding = SHA3-256(
    "hanzo/genesis/bind/v1\0" || ascii(family) || "\0" || ascii(environment) || "\0"
    || u32be(primaryNetworkId) || u64be(logicalNetworkId) || u64be(evmChainId)
    || genesisSha3_256
)

p2pHandshake = SHA3-256(
    "hanzo/p2p/handshake/v1\0" || ascii(family) || "\0" || ascii(environment) || "\0"
    || u32be(primaryNetworkId) || u64be(logicalNetworkId) || genesisSha3_256
)

warpMessage = SHA3-256(
    "lux/warp/v2\0" || u32be(primaryNetworkId) || u64be(logicalNetworkId)
    || u64be(evmChainId) || genesisSha3_256
)

poaiRecordBinding = SHA3-256(
    "lux/poai/record/v2\0" || u64be(evmChainId) || genesisSha3_256
)

validatorMigration = SHA3-256(
    "hanzo/validator/migrate/v1\0" || ascii(family) || "\0" || ascii(environment) || "\0"
    || u64be(logicalNetworkId) || genesisSha3_256
)

snapshotManifest = SHA3-256(
    "hanzo/snapshot/v1\0" || ascii(family) || "\0" || ascii(environment) || "\0"
    || u64be(evmChainId) || genesisSha3_256
)

vmAbiEnvelope = SHA3-256(
    "hanzo/vm-abi/v1\0" || ascii(family) || "\0" || ascii(environment) || "\0"
    || u64be(evmChainId) || genesisSha3_256
)
```

The vote fixtures exercise the 226-byte LP-0117 `LUX/chain/vote/v2` layout (`"LUX/chain/vote/v2\0"` || `u16be(2)` || `u8(1)` || `chainIdDigest[32]` || `u64be(height)` || `u32be(round)` || `canonicalBlockId[32]` || `parentCanonicalId[32]` || `executionStateRoot[32]` || `payloadRoot[32]` || `validatorSetRoot[32]` || `u8(accept)`). PoAI claim fixtures reuse `"lux/poai/claim/v1"` and the 274-byte `lux/poai/record/v2` attestation record per [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md).

A node MUST reject and drop any peer handshake, vote, Warp message, PoAI record, snapshot, or migration lease whose domain digest does not match its active environment. Compare actual signed bytes and quorum certificate verification across clients at heights immediately before, at and after a scheduled vote-binding activation. Compare the computed execution root independently even when the active transport profile carries a zero root. Reject wrong domains and unexpected vote modes.

#### 2.3 Network and chain ID ZAP fixture

The network identification fixture uses the 28-byte big-endian ZAP frame:

```text
Offset  Size  Field
0       4     magic             = 0x5A415031 ("ZAP1")
4       2     version           = 0x0001
6       2     flags             = 0x0000
8       4     primaryNetworkId  (u32be)
12      8     logicalNetworkId  (u64be)
20      8     evmChainId        (u64be)
```

### 3. Language-Neutral VM Interfaces and Determinism Parity

LP-3602 is the base VM ABI. HVM1 and `hanzo_vm_wasm_v1` are optional, separately versioned adapters. A host MUST select an adapter explicitly, check its exact interface version and artifact digest before initialization, and reject unknown or incompatible interfaces without mutating state. Test each supported adapter against the corresponding base execution result, including errors, rollback, fuel accounting and snapshots. Record adapter coverage separately from base VM conformance.

#### 3.1 Versioned VM C ABI (`hanzo_vm_abi_v1`)

Native HVM1 adapters (`.so`, `.dylib`, `.dll`) loaded by Go, Rust, or C++ node hosts MUST export a single C99 ABI symbol `hanzo_vm_abi_v1_entry` with explicit caller-owned input buffers, callee-allocated output buffers freed via `free_buf`, and zero unwinding across FFI boundaries:

```c
#define HANZO_VM_ABI_MAGIC   0x48564D31u /* "HVM1" */
#define HANZO_VM_ABI_VERSION 1u

typedef enum hanzo_vm_opcode_v1 {
    HANZO_VM_OP_INIT            = 1,
    HANZO_VM_OP_VERIFY_BLOCK    = 2,
    HANZO_VM_OP_BUILD_BLOCK     = 3,
    HANZO_VM_OP_STATE_ROOT      = 4,
    HANZO_VM_OP_SNAPSHOT_EXPORT = 5,
    HANZO_VM_OP_SNAPSHOT_IMPORT = 6,
    HANZO_VM_OP_SHUTDOWN        = 7
} hanzo_vm_opcode_v1_t;

typedef enum hanzo_vm_status_v1 {
    HANZO_VM_OK                   = 0,
    HANZO_VM_ERR_INVALID_MAGIC    = 1,
    HANZO_VM_ERR_UNSUPPORTED_VER  = 2,
    HANZO_VM_ERR_INVALID_OPCODE   = 3,
    HANZO_VM_ERR_BAD_FRAME        = 4,
    HANZO_VM_ERR_DOMAIN_MISMATCH  = 5,
    HANZO_VM_ERR_STATE_DIVERGENCE = 6,
    HANZO_VM_ERR_VERIFY_FAILED    = 7,
    HANZO_VM_ERR_OUT_OF_FUEL      = 8,
    HANZO_VM_ERR_SNAPSHOT_CORRUPT = 9,
    HANZO_VM_ERR_NON_DETERMINISTIC = 16
} hanzo_vm_status_v1_t;

typedef struct hanzo_vm_buf_v1 {
    const uint8_t *ptr;
    uint32_t       len;
} hanzo_vm_buf_v1_t;

typedef struct hanzo_vm_host_v1 {
    uint32_t abi_version;
    void    *ctx;
    int32_t (*kv_get)(void *ctx, hanzo_vm_buf_v1_t key, hanzo_vm_buf_v1_t *out);
    int32_t (*kv_put)(void *ctx, hanzo_vm_buf_v1_t key, hanzo_vm_buf_v1_t val);
    int32_t (*kv_del)(void *ctx, hanzo_vm_buf_v1_t key);
    int32_t (*emit_warp)(void *ctx, hanzo_vm_buf_v1_t payload);
    void    (*free_host_buf)(void *ctx, hanzo_vm_buf_v1_t buf);
} hanzo_vm_host_v1_t;

typedef struct hanzo_vm_vtable_v1 {
    uint32_t magic;
    uint32_t abi_version;
    int32_t (*call)(void *vm_ctx, const hanzo_vm_host_v1_t *host,
                    hanzo_vm_buf_v1_t req_envelope,
                    hanzo_vm_buf_v1_t *resp_envelope);
    void    (*free_buf)(void *vm_ctx, hanzo_vm_buf_v1_t buf);
    void    (*destroy)(void *vm_ctx);
} hanzo_vm_vtable_v1_t;

/* Canonical exported C99 symbol */
int32_t hanzo_vm_abi_v1_entry(const hanzo_vm_host_v1_t *host,
                              hanzo_vm_buf_v1_t init_envelope,
                              void **out_vm_ctx,
                              const hanzo_vm_vtable_v1_t **out_vtable);
```

Every request and response envelope passed to `call` MUST begin with the 24-byte big-endian fixed header:

```text
Offset  Size  Field
0       4     magic       = 0x48564D31 ("HVM1")
4       2     abiVersion  = 0x0001
6       2     opcode      (u16be, hanzo_vm_opcode_v1)
8       4     flags       (u32be; bit 31 reserved for deterministic-only guard)
12      8     evmChainId  (u64be)
20      4     payloadLen  (u32be)
24      N     payload     (ZAP or canonical big-endian bytes per LP-0260)
```

Flags bit 31 (`0x80000000`) or any unknown flag bit MUST cause the VM to return `HANZO_VM_ERR_NON_DETERMINISTIC` (`16`) without mutating state.

#### 3.2 Deterministic WASM VM Module Interface (`hanzo_vm_wasm_v1`)

Modules implementing this adapter MUST target the **WebAssembly Core 2.0 Deterministic Subset**:

- **Required host import module**: `"hanzo_vm_host_v1"` exporting `kv_get`, `kv_put`, `kv_del`, `sha3_256`, `verify_mldsa65`, and `emit_warp`.
- **Required module exports**: `memory`, `hanzo_vm_alloc`, `hanzo_vm_free`, `hanzo_vm_init`, `hanzo_vm_verify_block`, `hanzo_vm_build_block`, `hanzo_vm_state_root`, `hanzo_vm_snapshot_export`, and `hanzo_vm_snapshot_import`.
- **Forbidden features (hard load-time rejection)**: `threads`, `shared-memory`, `relaxed-simd`, ambient WASI wall-clock (`wasi_clock_time_get`), ambient RNG (`wasi_random_get`), direct filesystem (`wasi_fd_read`), direct sockets (`wasi_sock_recv`), and unsealed non-canonical NaN floating-point instructions.
- **Fuel metering**: Every host MUST enforce identical instruction fuel accounting with default `maxFuelPerBlock = 50,000,000`; exhausting fuel MUST revert the block transition and return `HANZO_VM_ERR_OUT_OF_FUEL` (`8`).
- **Manifest commitment**: Every WASM VM artifact MUST be pinned by `SHA3-256("hanzo/vm-wasm-manifest/v1\0" || u64be(maxFuelPerBlock) || moduleSha3_256 || join("\0", requiredExports))`.

#### 3.3 Native Go, Rust, and C++ Consensus Determinism Rules

For the deterministic fixture profile, implementations MUST satisfy the following invariants. Existing chains retain their activated encoding, tree, hash and signature rules.

1. **Zero IEEE-754 floating point in consensus**: Block validation, fee calculation, gas accounting, staking weights, PoAI pro-rata payouts, and state transitions MUST use exact fixed-width or arbitrary-precision integers with explicit floor division.
2. **Zero database-internal leakage**: State roots MUST be computed solely over canonical logical `(key, value)` pairs sorted in unsigned lexicographic byte order (`0x00..0xFF`). Storage engine metadata, compaction order, RocksDB/Pebble/Badger/SQLite/LMDB internal prefixes, or write-batch sequence numbers MUST NOT enter any consensus hash.
3. **Zero language-native serialization**: Go `encoding/gob`, Go unordered `map` JSON encoding, Rust `bincode` or `HashMap` iteration order, and C++ raw struct memory casts are FORBIDDEN on consensus, wire, snapshot, and signing surfaces. Only canonical ZAP frames (LP-0210/LP-0260), fixed big-endian structs, or RFC 8785 JCS canonical JSON (where explicitly mandated) are permitted.
4. **Canonical byte-order collections**: All validator sets, UTXO sets, state diffs, and receipt Merkle leaves MUST be sorted lexicographically by canonical key before hashing or commitment.
5. **Pinned cryptography**: Hash functions (`SHA3-256` per FIPS 202, `BLAKE3` where specified) and post-quantum signature verification (`ML-DSA-65` FIPS 204, `SLH-DSA` FIPS 205, Pulsar LP-4450, Aurora LP-4900) MUST reject non-canonical encodings and trailing bytes.

### 4. Unified Multi-Network CLI Contract

Go `luxd`, Rust `hanzod` and C++ `zood` each target the same nine environments. The daemon name is fixed by the runtime. The examples show the proposed interface. Record the actual binary version, entry point and resolved engines for each run. An unavailable entry point remains unimplemented.

```text
# Run a single isolated family + environment engine
<daemon> run --network <lux|hanzo|zoo> --environment <mainnet|testnet|devnet> [options]

# Run all three families for one explicitly selected environment
<daemon> run --networks all --environment <mainnet|testnet|devnet> [options]

# Explicitly opt in to all nine engines
<daemon> run --networks all --environment all [options]

# Run an explicit comma-separated subset of environments
<daemon> run --networks lux:devnet,hanzo:devnet [options]
```

The single-environment selector limits `--networks all` to three engines. Only `--networks all --environment all` selects nine. Bare `--networks all` MUST fail closed before opening listeners, state or keys. Reject ambiguous, duplicate or unsupported selections before opening any signing handle. Require a separate authorization per signing domain.

#### 4.1 Mandatory Isolation Invariants

For every selected network, the supervisor MUST enforce these four boundaries.

1. **Isolated storage roots**: Each environment writes exclusively under `<data-dir>/<family>/<environment>/{chaindata,state,snapshots,keys,logs}`. Sharing a database handle, WAL, or state directory across two environments MUST cause immediate startup refusal.
2. **Isolated network listeners and peer tables**: Each environment binds its own P2P, ZAP, RPC, and metrics endpoints (defaulting to the disjoint port table in Section 2.1) and maintains a separate peer table. A peer whose `p2pHandshake` digest disagrees MUST be disconnected immediately.
3. **Isolated signing domains**: Every validator key handle MUST be cryptographically scoped to `(family, environment, logicalNetworkId, evmChainId, genesisSha3_256)` at unlock time. Calling `Sign()` with a preimage whose domain tag or `chainIdDigest` belongs to any other environment MUST fail closed before invoking the signer primitive.
4. **Canonical `/v1/<svc>` RPC surface**: HTTP/JSON-RPC and management listeners MUST expose canonical `/v1/<svc>` routes per [HIP-0119](./hip-0119-hanzo-service-conventions.md) and [HIP-0128](./hip-0128-resource-surface-standard.md), with operational `/healthz`, `/readyz`, and `/metrics` endpoints scoped per engine.

### 5. 27-Cell Cross-Client Conformance and Mixed-Client Qualification

#### 5.1 The 27-Cell Conformance Matrix

Use the stable `cell-01` through `cell-27` identifiers in [schemas/multi-client-vectors.json](../schemas/multi-client-vectors.json). Each cell covers one runtime, family and environment. Each cell requires observed execution of the following client checks against the reviewed profile.

1. `genesis-digest-and-block0-state-root` requires the released genesis file to match the reviewed SHA-256 and SHA3-256 pins and the client to reproduce the independent block-zero execution root.
2. `domain-separation-and-cross-network-replay-rejection` requires a matching positive case for the target environment and negative replay cases on every applicable surface. Record the exact rejected inputs and error results.
3. `deterministic-execution-and-lp0117-vote-parity` requires replay of the same blocks and transactions, comparison of `canonicalBlockId`, `executionStateRoot` and `payloadRoot`, and byte-exact LP-0117 vote verification for the activated profile.
4. `vm-abi-v1-and-wasm-determinism-suite` requires LP-3602 base VM compatibility and deterministic execution of the selected profile. For HVM1 or WASM adapters, separately prove rejection of disallowed flags and rollback at exact fuel exhaustion.
5. `cross-client-snapshot-export-import-parity` requires this client's export and import against a pinned portable snapshot and independent expected root. Separately record all six directed transfers between unlike runtimes.

Record `mixed-client-quasar-consensus-and-anti-equivocation-migration` as a separate integration result per profile and family. Do not copy its result into the client matrix. The top-level `requiredIntegrationGates` lists that result, `simultaneous-nine-environment-isolation` for each daemon and `directed-snapshot-transfers` for all six directions per environment. A full interoperability claim requires all 27 client results, all directed transfers, both mixed profiles and the three concurrent runs on the same pinned release inputs. Claims must identify the tested scopes. Schema checks, embedded libraries and unit tests alone cannot qualify a client.

#### 5.2 Mixed-Client Consensus Qualification Topologies

Run both profiles for each family in an isolated test deployment with dedicated identities. Track results by profile and family, independently of the 27 cells. For each profile, require a proposal from each implementation, matching finality and execution roots, independent certificate verification, crash recovery and a fenced handoff. Record validator placement. Co-located processes can test protocol behavior but cannot establish independent physical failure domains.

| Profile | Validators ($N$) | Quorum ($Q$) | BFT Tolerance ($f$) | Runtime Composition | Mandatory Fault Drills |
|---|---:|---:|---:|---|---|
| `mixed-bft-4` | 4 | 3 | 1 | `2 Go + 1 Rust + 1 C++` | Kill 1 Rust validator (finality continues); partition 1 C++ validator and heal (reconverges); rolling Go-to-Rust migration (zero double-sign); Go snapshot restore into Rust and C++ |
| `mixed-bft-7` | 7 | 5 | 2 | `3 Go + 2 Rust + 2 C++` | Kill 1 Rust + 1 C++ simultaneously (finality continues); 5-vs-2 split (minority stalls, zero fork on heal); concurrent Go-to-C++ and C++-to-Rust migration; epoch-boundary validator rotation under Aurora PQ certs |

#### 5.3 Cross-Client Portable Snapshot Format (`SNAP1`)

Snapshots using the supplemental SNAP1 profile MUST use a storage-engine-agnostic stream of lexicographically sorted canonical state chunks committed by a 132-byte big-endian `SNAP1` header:

```text
Offset  Size  Field
0       5     magic               = "SNAP1"
5       1     formatVersion       = 0x01
6       2     reserved            = 0x0000
8       8     evmChainId          (u64be)
16      8     blockHeight         (u64be)
24      32    canonicalBlockId    (bytes32)
56      32    executionStateRoot  (bytes32)
88      4     chunkCount          (u32be)
92      32    chunkMerkleRoot     (SHA3-256 binary Merkle root over chunk SHA3-256 digests)
124     8     totalBytes          (u64be)
```

An importing runtime MUST verify: (a) `evmChainId` matches its active environment, (b) every chunk digest verifies against `chunkMerkleRoot`, (c) `totalBytes` equals the exact sum of chunk lengths, and (d) the reconstructed state trie root equals `executionStateRoot` byte-for-byte before accepting the snapshot.

#### 5.4 Anti-Equivocation Validator Migration Protocol

A validator migration between runtimes requires durable, exclusive signing authority per validator and chain. The independent validator safety journal and signer must survive process and host restarts. An infrastructure HA lease alone never authorizes a validator signature. Plane A and Plane B keep separate consensus groups, keys and logs under [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md).

1. **Durable High-Water Mark (HWM) Persistence**: Every validator MUST durably `fsync` `(chainIdDigest, fencingEpoch, lastSignedHeight, lastSignedRound, lastSignedBlockId)` to its write-ahead log BEFORE emitting any `LUX/chain/vote/v2` signature.
2. **Quiesce and Fence Source**: The source runtime stops signing, `fsync`s its final HWM, revokes the old validator signing authority and verifies the fence independently. The signed handoff bundle commits to `validatorMigration || validatorNodeId || u64be(previousFencingEpoch) || u64be(newFencingEpoch) || u64be(lastSignedHeight) || u32be(lastSignedRound) || lastSignedBlockId || ascii(sourceRuntime) || "\0" || ascii(targetRuntime)` with `newFencingEpoch > previousFencingEpoch`.
3. **Target HWM Import and Epoch Activation**: The target runtime verifies the handoff bundle and `SNAP1` state snapshot, persists `(newFencingEpoch, lastSignedHeight, lastSignedRound, lastSignedBlockId)` to its own WAL via `fsync`, and activates only after the new fencing epoch is committed and the old signer is demonstrably unable to sign.
4. **Hard Equivocation Refusal**: Both runtimes MUST refuse unconditionally to sign any vote when:
   - `attemptedFencingEpoch < hwmFencingEpoch` (`ERR_STALE_FENCING_EPOCH`),
   - `attemptedHeight < hwmHeight` (`ERR_HEIGHT_REGRESSION_BLOCKED`), or
   - `(attemptedHeight == hwmHeight && attemptedRound <= hwmRound)` for any distinct `canonicalBlockId` (`ERR_DOUBLE_SIGN_HWM_VIOLATION`).

   Persist the complete signing decision before signature release. For an already signed position, reject any differing signing preimage even if the block ID matches. When authority is uncertain, keep signing disabled. Test stale-source restart, interrupted handoff and attempted replay with isolated keys.

### 6. Normative Test Vectors and Automated Verification

Run `python3 scripts/validate-multi-client-schemas.py` with Python assertions enabled and Draft 2020-12 support from `jsonschema`. This checks fixture consistency. Qualification also requires evidence from each independently built daemon.

- [schemas/genesis-networks.schema.json](../schemas/genesis-networks.schema.json) — Draft 2020-12 JSON Schema for the 9-environment registry.
- [schemas/genesis-networks.json](../schemas/genesis-networks.json) — Supplemental nine-environment fixture with reference genesis digests, ports, and domain separators.
- [schemas/multi-client-vectors.schema.json](../schemas/multi-client-vectors.schema.json) — Draft 2020-12 JSON Schema for normative test vectors.
- [schemas/multi-client-vectors.json](../schemas/multi-client-vectors.json) — Byte-exact vectors for domain separation, cross-domain replay rejection, network/chain ID encoding, 226-byte LP-0117 finality votes, `hanzo_vm_abi_v1`, `hanzo_vm_wasm_v1`, `SNAP1` snapshots, anti-equivocation handoffs, mixed-client quorum topologies, and all 27 conformance cells.
- [scripts/validate-multi-client-schemas.py](../scripts/validate-multi-client-schemas.py) — Deterministic generator and validator verifying JSON Schema conformance, independent SHA3-256 recomputation of every preimage, 36-port disjointness, domain uniqueness, and 27-cell completeness.

## Security Considerations

1. **Cross-Network Replay** — Check activated domain rules and the complete context including `family`, `environment`, `primaryNetworkId`, `logicalNetworkId`, `evmChainId`, and `genesisSha3_256` to prevent signature reuse across mainnet, testnet, devnet, and across Lux, Hanzo, and Zoo families.
2. **Multi-Network Co-Tenancy** — Running `--networks all --environment all` in one supervisor process concentrates host privileges. Strict per-environment storage directories, separate peer tables, disjoint port blocks, and key-handle domain scoping prevent cross-environment state corruption or key misuse.
3. **FFI and WASM Sandboxing**: `hanzo_vm_abi_v1` requires explicit length-checked buffers and zero unwinding across C ABI boundaries; `hanzo_vm_wasm_v1` removes ambient WASI authority, threads, and non-canonical floating-point behavior and enforces deterministic fuel bounds.
4. **Slashing Prevention During Runtime Swaps** — Prove the old runtime cannot sign after the handoff, even after a partition or restart. A local high-water mark alone cannot fence a second signer.

## Backwards Compatibility

The vector document uses `schemaVersion` 2.0.0. Reject unknown versions. The genesis fixture keeps version 1.0.0. Consumers of the previous six-item `requiredGates` list must track mixed qualification in the release report before accepting the new five-item list. Pin the fixture revision in every receipt. It preserves cell identities and cryptographic test bytes. It grants no activation, compatibility or deployment approval. Changes to live wire versions, genesis bytes, signing rules, ABI bindings and existing node behavior require separate review and activation under the relevant network's upgrade process.

## Reference Implementation

- **Validator & Vector Generator**: [scripts/validate-multi-client-schemas.py](../scripts/validate-multi-client-schemas.py)
- **Go Runtime**: `github.com/luxfi/node`, `github.com/luxfi/genesis`, `github.com/luxfi/chains`
- **Rust Runtime**: `github.com/hanzoai/node`, `hanzoai/node/vendor/lux-node`
- **C++ Runtime**: `github.com/zooai/node`, `github.com/lux-cpp/node`, `github.com/luxcpp/cevm`
- **Cross-Estate Alignment Specs**: Lux `LP-0180` (`github.com/luxfi/lps`), Zoo `ZIP-0821` (`github.com/zooai/zips`)

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin: Hanzo's Native Currency
- [HIP-0020](./hip-0020-blockchain-node-standard.md) — Blockchain Node Standard
- [HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md) — Hanzo Sovereign L1 Chain Architecture
- [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md) — ZAP Inter-VM Cognitive Transport
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP Native Transport and gRPC Elimination
- [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md) — Consensus Plugin Placement Platform
- [HIP-1020](./hip-1020-chain-registry.md) — Chain Registry
- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, and PoAI Compute Receipts
- Lux `LP-0110` (Quasar Consensus), `LP-0117` (Consensus Finality Signed Message), `LP-0130` (Chain Topology), `LP-0180` (Multi-Client Interoperability), `LP-0260` (Chain VM Wire Format), `LP-4450` (Pulsar), `LP-4900` (Aurora)
- Zoo `ZIP-0015` (Zoo L2 Chain Architecture), `ZIP-0804` (Zoo L1 Graduation), `ZIP-0820` (Contract Auth via Z-Chain Proof), `ZIP-0821` (Multi-Client Interoperability — Zoo mirror)
