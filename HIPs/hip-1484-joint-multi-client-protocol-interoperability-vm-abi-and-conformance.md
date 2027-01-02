---
hip: 1484
title: Joint Multi-Client Protocol Interoperability, VM ABI, and Conformance
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-go: partial
implementation-rust: partial
implementation-cpp: partial
created: 2026-12-15
requires: HIP-0001, HIP-0020, HIP-0024, HIP-0085, HIP-0114, HIP-0119, HIP-0120, HIP-0125, HIP-1020, HIP-1189, HIP-1479, HIP-1482
---

# HIP-1484: Joint Multi-Client Protocol Interoperability, VM ABI, and Conformance

## Abstract

This specification defines the joint multi-client interoperability contract shared across the Lux (LP), Hanzo (HIP), and Zoo (ZIP) standards corpora, paired with Lux [LP-0180](https://lps.lux.network/docs/lp-0180) and Zoo [ZIP-0821](https://zips.zoo.ngo/docs/zip-0821). It establishes six normative surfaces so that independent Go, Rust, and C++ node implementations execute identically, reach Quasar finality in mixed-client validator sets, restore snapshots across runtimes, and migrate validators across runtimes without double-signing:

1. A shared three-estate protocol namespace separating consensus/network primitives (LPs), compute/AI/PoAI/economic primitives (HIPs), and DeAI/DeSci/governance profiles (ZIPs) without duplication.
2. A machine-readable 9-environment genesis network registry ([schemas/genesis-networks.schema.json](../schemas/genesis-networks.schema.json) and [schemas/genesis-networks.json](../schemas/genesis-networks.json)) pinning distinct primary network IDs, logical network IDs, EIP-155 EVM chain IDs, canonical genesis artifact digests, disjoint port blocks, storage namespaces, and cryptographic domain separators across `{lux, hanzo, zoo} x {mainnet, testnet, devnet}`.
3. A versioned, language-neutral VM C ABI (`hanzo_vm_abi_v1`), a deterministic WebAssembly VM module interface (`hanzo_vm_wasm_v1`), and consensus determinism rules across Go, Rust, and C++.
4. A unified multi-network daemon CLI contract (`<daemon> run --networks all` and `<daemon> run --network <family> --environment <env>`) with strict storage, networking, and signing-domain isolation.
5. A 27-cell cross-client conformance and mixed-client consensus qualification contract covering `{go, rust, cpp} x {lux, hanzo, zoo} x {mainnet, testnet, devnet}`, cross-client portable snapshot restore, and anti-equivocation validator migration.
6. Deterministic byte-level normative test vectors ([schemas/multi-client-vectors.schema.json](../schemas/multi-client-vectors.schema.json) and [schemas/multi-client-vectors.json](../schemas/multi-client-vectors.json)) verified by [scripts/validate-multi-client-schemas.py](../scripts/validate-multi-client-schemas.py).

## Motivation

Operating three sovereign ecosystems (Lux, Hanzo, and Zoo) across three environments (mainnet, testnet, devnet) with three independent node runtimes (Go, Rust, and C++) eliminates single-implementation correlated consensus failures. Without a single joint wire, ABI, domain-separation, and conformance specification, however, multi-client diversity introduces four concrete hazards:

1. **Cross-network and cross-environment replay**: If domain separators omit family, environment, logical network ID, EVM chain ID, or genesis digest, a peer handshake, consensus vote, Warp message, PoAI attestation record, or validator migration lease from testnet or devnet can collide with mainnet or cross family boundaries.
2. **State-root divergence across runtimes**: Floating-point arithmetic, hash-map iteration order, database-internal key layouts, or language-specific serializers (`gob`, `bincode`, unaligned C++ structs) cause Go, Rust, and C++ nodes executing the same block to compute different state roots and fork.
3. **VM plugin lock-in**: Coupling virtual machines to one host language runtime forces every VM to be rewritten three times rather than loading identically across Go, Rust, and C++ hosts through a single C ABI or deterministic WASM boundary.
4. **Double-signing during runtime migration**: Moving an active validator key from Go to Rust or C++ without a fenced, durable high-water mark and quiescent handoff lease risks slashable equivocation.

This HIP resolves all four hazards under one machine-verifiable joint standard.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119. All fixed-width integers on normative wire and preimage surfaces are big-endian unless stated otherwise. All digests use SHA3-256 (`FIPS 202`) unless SHA-256 (`FIPS 180-4`) is explicitly named alongside it.

### 1. Shared Protocol Namespace (LP / HIP / ZIP)

The three standards corpora partition normative authority cleanly without duplicating wire definitions:

| Corpus | Authority Scope | Canonical Anchors Reused | Joint Interop Anchor |
|---|---|---|---|
| **LPs (`luxdao/lps`)** | L0 consensus (Quasar), finality votes, ten-chain topology, ZAP wire format, PQ cryptography and cert profiles, primary network primitives | LP-0100, LP-0110, LP-0117, LP-0118, LP-0120, LP-0121, LP-0122, LP-0130, LP-0210, LP-0230, LP-0260, LP-4450, LP-4900, LP-4910 | LP-0180 |
| **HIPs (`hanzoai/hips`)** | Sovereign L1 compute/AI chain, PoAI work receipts and cross-chain `$AI` emission, governance token stack, HA fencing, ZAP cognitive transport, canonical `/v1/<svc>` APIs, multi-client schemas and vectors | [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0020](./hip-0020-blockchain-node-standard.md), [HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md), [HIP-0119](./hip-0119-hanzo-service-conventions.md), [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md), [HIP-1020](./hip-1020-chain-registry.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) | HIP-1484 (this document) |
| **ZIPs (`zooai/zips`)** | Zoo anchored L2 chain (with L1 graduation path), DeAI/DeSci protocols, Zoo DAO governance, `ZOO_STRICT_PQ` profile bindings | ZIP-0012, ZIP-0015, ZIP-0017, ZIP-0804, ZIP-0811, ZIP-0820 | ZIP-0821 |

Implementations MUST treat **chain** as the polymorphic unit across L0, L1, and L2; level qualifiers (`L0`, `L1`, `L2`) apply only when specifying validator-set ownership or settlement anchoring. Cross-estate mirrors (LP-0180, ZIP-0821) pin family-specific constants and normatively reference the machine-readable schemas and test vectors in this repository.

### 2. Canonical 9-Environment Genesis Network Registry

The closed product `{lux, hanzo, zoo} x {mainnet, testnet, devnet}` defines nine canonical environments. The machine-readable authority is [schemas/genesis-networks.json](../schemas/genesis-networks.json), validated against Draft 2020-12 schema [schemas/genesis-networks.schema.json](../schemas/genesis-networks.schema.json).

#### 2.1 Network Identifiers, Topology, and Unified Transport

Every conforming runtime MUST pin the exact identifiers, genesis artifact digests, and canonical transport bindings below. Per [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md), all P2P consensus, Quasar, and control-plane traffic across every network multiplexes over **ONE unified Pure-PQ mTLS 1.3 ZAP port (`:9999`, `zap://<host>.zt`)** or local UDS with strict cryptographic domain separation (§2.2) — zero HTTP for consensus/P2P/state-sync and zero legacy `:9631` / `:9182` / `:2380` / `:19653` ports. Optional external HTTP JSON-RPC listeners are strictly bounded to `:9630` (`luxd`), `127.0.0.1:3690` (`hanzod` loopback), and `:2000` (`zood`):

| ID | Family | Env | Topology | Primary Net ID | Logical Net ID | EVM Chain ID (`CAIP-2`) | Native Token | Canonical Transport (ZAP P2P / Optional JSON-RPC) | Genesis `SHA3-256` (prefix) |
|---|---|---|---|---:|---:|---:|---|---|---|
| `lux-mainnet` | `lux` | `mainnet` | `primary-l0` | `1` | `1` | `96369` (`eip155:96369`) | `LUX` | `zap://chain.zt` (`:9999` / UDS) / `:9630` | `0xf13c908479979391...` |
| `lux-testnet` | `lux` | `testnet` | `primary-l0` | `2` | `2` | `96368` (`eip155:96368`) | `LUX` | `zap://chain.zt` (`:9999` / UDS) / `:9630` | `0x63fdeddb64f32bb3...` |
| `lux-devnet` | `lux` | `devnet` | `primary-l0` | `3` | `3` | `96367` (`eip155:96367`) | `LUX` | `zap://chain.zt` (`:9999` / UDS) / `:9630` | `0xd7399195c11e24ac...` |
| `hanzo-mainnet` | `hanzo` | `mainnet` | `sovereign-l1` | `1` | `36963` | `36963` (`eip155:36963`) | `AI` | `zap://chain.zt` (`:9999` / UDS) / `127.0.0.1:3690` | `0x430a7c57389335dd...` |
| `hanzo-testnet` | `hanzo` | `testnet` | `sovereign-l1` | `2` | `36962` | `36962` (`eip155:36962`) | `AI` | `zap://chain.zt` (`:9999` / UDS) / `127.0.0.1:3690` | `0x039e2f91f10367aa...` |
| `hanzo-devnet` | `hanzo` | `devnet` | `sovereign-l1` | `3` | `36964` | `36964` (`eip155:36964`) | `AI` | `zap://chain.zt` (`:9999` / UDS) / `127.0.0.1:3690` | `0xee089dd4da82cb7a...` |
| `zoo-mainnet` | `zoo` | `mainnet` | `anchored-l2` | `1` | `200200` | `200200` (`eip155:200200`) | `ZOO` | `zap://chain.zt` (`:9999` / UDS) / `:2000` | `0xda437997057a3116...` |
| `zoo-testnet` | `zoo` | `testnet` | `anchored-l2` | `2` | `200201` | `200201` (`eip155:200201`) | `ZOO` | `zap://chain.zt` (`:9999` / UDS) / `:2000` | `0x183ea0332bb4eb85...` |
| `zoo-devnet` | `zoo` | `devnet` | `anchored-l2` | `3` | `200202` | `200202` (`eip155:200202`) | `ZOO` | `zap://chain.zt` (`:9999` / UDS) / `:2000` | `0x9713b5659000643c...` |

Full 32-byte `sha256` and `sha3_256` genesis artifact digests, primary network artifact digests (`luxdao/genesis/configs/{mainnet,testnet,devnet}/network.json`), and security/certificate profiles (`LUX_STRICT_PQ`, `HANZO_STRICT_PQ`, `ZOO_STRICT_PQ`; `aurora` for mainnet/testnet, `pulsar` for devnet) are pinned in [schemas/genesis-networks.json](../schemas/genesis-networks.json).

All nine environments multiplex cleanly over the single unified `:9999` Pure-PQ ZAP socket (or local UDS) using `(family, environment, logicalNetworkId)` domain separation (§2.2) so a single multi-network supervisor hosts all nine engines concurrently with zero per-network port sprawl.

#### 2.2 Cryptographic Domain Separation Formulas

Every signing and framing surface MUST bind `(family, environment, primaryNetworkId, logicalNetworkId, evmChainId, genesisSha3_256)` via null-delimited SHA3-256 domain separators:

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

Consensus finality votes MUST reuse the exact 226-byte LP-0117 `LUX/chain/vote/v2` layout (`"LUX/chain/vote/v2\0"` || `u16be(2)` || `u8(1)` || `chainIdDigest[32]` || `u64be(height)` || `u32be(round)` || `canonicalBlockId[32]` || `parentCanonicalId[32]` || `executionStateRoot[32]` || `payloadRoot[32]` || `validatorSetRoot[32]` || `u8(accept)`). PoAI claim identities MUST reuse `"lux/poai/claim/v1"` and the 274-byte `lux/poai/record/v2` attestation record per [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md).

A node MUST reject and drop any peer handshake, vote, Warp message, PoAI record, snapshot, or migration lease whose domain digest does not match its active environment.

#### 2.3 Canonical Network and Chain ID ZAP Frame

Inter-process and cross-language network identification frames MUST use the 28-byte big-endian ZAP frame:

```text
Offset  Size  Field
0       4     magic             = 0x5A415031 ("ZAP1")
4       2     version           = 0x0001
6       2     flags             = 0x0000
8       4     primaryNetworkId  (u32be)
12      8     logicalNetworkId  (u64be)
20      8     evmChainId        (u64be)
```

#### 2.4 Native Multi-Chain Suite (`Q`, `B`, `M`/`T`, `F`, `Z`, `A`) and Discovery (`GET /v1/chains`)

Alongside the EVM execution chains in §2.1, every conforming multi-client network exposes six live native protocol chains with distinct protocol identifiers, cryptographic profiles, and strict PQ verification boundaries:

| Chain | Protocol Identifier | Domain & Consensus Function | Normative Cryptographic & Verification Rules |
|---|---|---|---|
| **`Q`** | `qchain/lp-4015-v1` | Quantum / Post-Quantum finality & anchor chain (`LP-4015`) | Strict-PQ finality certificates (`ML-DSA-65` / Quasar BFT) anchoring cross-chain roots |
| **`B`** | `bchain/warp-v1` | Bridge / Cross-chain Warp messaging & asset custody | Strict-PQ Warp message verification ([HIP-0103](./hip-0103-bridge-pq-only-profile.md)); zero classical ECDSA/secp256k1 custody overrides |
| **`M` / `T`** | `mchain/threshold-v1` | MPC / Threshold signing & custody (`M`-Chain / `T`-Chain alias) | Post-quantum threshold signature protocol (`Pulsar` / `ML-DSA-65`, [HIP-0084](./hip-0084-pulsar-m-dkg.md), [HIP-1487](./hip-1487-post-quantum-native-bitcoin-bip360-custody.md)) |
| **`F`** | `fchain/fhe-v1` | Fully Homomorphic Encryption compute chain | Ciphertext evaluation, threshold FHE key management, and verifiable encrypted execution commitments |
| **`Z`** | `zchain/stark-pq-v1` | Post-Quantum Zero-Knowledge STARK proof chain | **MUST accept hash-based post-quantum STARK proofs ONLY and MUST unconditionally reject classical pairing-based Groth16 proofs** ([HIP-0104](./hip-0104-contract-auth-via-zchain-proof.md)) |
| **`A`** | `achain/poai-v1` | Proof-of-AI attestation & emission chain | **FIPS 204 `ML-DSA-65`** verified `hanzo-receipt-v1` / `ReceiptEnvelopeV1` aggregation and 274-byte `lux/poai/record/v2` emission records ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)) |

**Canonical Chain Discovery (`GET /v1/chains`):**
Node gateways and Cloud chain access ([HIP-1020](./hip-1020-chain-registry.md), [HIP-1189](./hip-1189-web3-chain-access.md)) MUST expose all configured EVM chains and live native protocol chains (`Q`, `B`, `M`/`T`, `F`, `Z`, `A`) through `GET /v1/chains` (returning sorted `{id, name, chainId, protocol, alias}` metadata for declared chains only, never leaking credential-bearing upstream URLs and never fabricating unconfigured entries) and per-chain health/height via `GET /v1/chains/{chain}`.

#### 2.5 Canonical Cross-Client Post-Quantum EVM Transaction Envelope (`0x50`) and Convergence Gate

All Go, Rust, and C++ EVM execution clients targeting strict-PQ networks (`LP-1050`, `pqOnlyTimestamp: 0`) MUST converge on one canonical typed post-quantum EVM transaction envelope:

| Field / Parameter | Canonical Target Standard |
|---|---|
| **EIP-2718 Typed Transaction Byte** | **`0x50`** (`LP-1050`) |
| **Signing Preimage Digest** | **`keccak256`** over canonical RLP transaction payload |
| **FIPS 204 `ML-DSA-65` Signing Context** | **`"lux-evm-pq-tx-v1"`** (exact 16-byte ASCII domain context) |
| **Sender Address Derivation** | **[HIP-0085](./hip-0085-wallet-pq-account-type.md)** (`EVMAddress = Keccak-256(mldsa_pubkey)[12:32]`, bound to the canonical 48-byte `AccountID` under `ProfileID = 0x05`) |

**Cross-Client Convergence Requirement (Open Qualification Gate):**
Current Go EVM client implementations (`luxdao/geth` / `coreth`) emit typed transaction byte **`0x42`** (distinct from the [HIP-0085](./hip-0085-wallet-pq-account-type.md) / [HIP-0086](./hip-0086-tx-auth-envelope.md) `identity_scheme_id = 0x42` for `ML_DSA_65`), and the C++ execution runtime (`luxcpp/cevm`) is aligning its envelope parser and signer. Go (`0x42` → `0x50`), Rust (`hanzoai/node` / `luxdao/node-rs`), and C++ (`luxcpp/cevm`) MUST all converge on the single canonical **`0x50`** (`keccak256`, FIPS 204 context `"lux-evm-pq-tx-v1"`, [HIP-0085](./hip-0085-wallet-pq-account-type.md) sender derivation) wire envelope and pass byte-exact cross-client signing/verification vectors before mixed-client PQ EVM conformance (§5.1) may be marked `Final`.

### 3. Language-Neutral VM Interfaces and Determinism Parity

#### 3.1 Versioned VM C ABI (`hanzo_vm_abi_v1`)

Native shared-library VM plugins (`.so`, `.dylib`, `.dll`) loaded by Go, Rust, or C++ node hosts MUST export a single C99 ABI symbol `hanzo_vm_abi_v1_entry` with explicit caller-owned input buffers, callee-allocated output buffers freed via `free_buf`, and zero unwinding across FFI boundaries:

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

Portable sandboxed VMs MUST target the **WebAssembly Core 2.0 Deterministic Subset**:

- **Required host import module**: `"hanzo_vm_host_v1"` exporting `kv_get`, `kv_put`, `kv_del`, `sha3_256`, `verify_mldsa65`, and `emit_warp`.
- **Required module exports**: `memory`, `hanzo_vm_alloc`, `hanzo_vm_free`, `hanzo_vm_init`, `hanzo_vm_verify_block`, `hanzo_vm_build_block`, `hanzo_vm_state_root`, `hanzo_vm_snapshot_export`, and `hanzo_vm_snapshot_import`.
- **Forbidden features (hard load-time rejection)**: `threads`, `shared-memory`, `relaxed-simd`, ambient WASI wall-clock (`wasi_clock_time_get`), ambient RNG (`wasi_random_get`), direct filesystem (`wasi_fd_read`), direct sockets (`wasi_sock_recv`), and unsealed non-canonical NaN floating-point instructions.
- **Fuel metering**: Every host MUST enforce identical instruction fuel accounting with default `maxFuelPerBlock = 50,000,000`; exhausting fuel MUST revert the block transition and return `HANZO_VM_ERR_OUT_OF_FUEL` (`8`).
- **Manifest commitment**: Every WASM VM artifact MUST be pinned by `SHA3-256("hanzo/vm-wasm-manifest/v1\0" || u64be(maxFuelPerBlock) || moduleSha3_256 || join("\0", requiredExports))`.

#### 3.3 Native Go, Rust, and C++ Consensus Determinism Rules

Native in-process Go, Rust, and C++ implementations MUST satisfy all five parity invariants:

1. **Zero IEEE-754 floating point in consensus**: Block validation, fee calculation, gas accounting, staking weights, PoAI pro-rata payouts, and state transitions MUST use exact fixed-width or arbitrary-precision integers with explicit floor division.
2. **Zero database-internal leakage**: State roots MUST be computed solely over canonical logical `(key, value)` pairs sorted in unsigned lexicographic byte order (`0x00..0xFF`). Storage engine metadata, compaction order, RocksDB/Pebble/Badger/SQLite/LMDB internal prefixes, or write-batch sequence numbers MUST NOT enter any consensus hash.
3. **Zero language-native serialization**: Go `encoding/gob`, Go unordered `map` JSON encoding, Rust `bincode` or `HashMap` iteration order, and C++ raw struct memory casts are FORBIDDEN on consensus, wire, snapshot, and signing surfaces. Only canonical ZAP frames (LP-0210/LP-0260), fixed big-endian structs, or RFC 8785 JCS canonical JSON (where explicitly mandated) are permitted.
4. **Canonical byte-order collections**: All validator sets, UTXO sets, state diffs, and receipt Merkle leaves MUST be sorted lexicographically by canonical key before hashing or commitment.
5. **Pinned cryptography**: Hash functions (`SHA3-256` per FIPS 202, `BLAKE3` where specified) and post-quantum signature verification (`ML-DSA-65` FIPS 204, `SLH-DSA` FIPS 205, Pulsar LP-4450, Aurora LP-4900) MUST reject non-canonical encodings and trailing bytes.

### 4. Unified Multi-Network CLI Contract

Every conforming daemon binary across Go (`luxd`, `hanzod-go`, `zood`), Rust (`luxd-rs`, `hanzod`, `zood-rs`), and C++ (`luxd-cpp`, `hanzod-cpp`, `zood-cpp`) MUST implement the same command-line contract:

```text
# Run a single isolated family + environment engine
<daemon> run --network <lux|hanzo|zoo> --environment <mainnet|testnet|devnet> [options]

# Run all nine canonical environments concurrently in one isolated supervisor process
<daemon> run --networks all [options]

# Run an explicit comma-separated subset of environments
<daemon> run --networks lux:mainnet,hanzo:mainnet,zoo:mainnet [options]
```

#### 4.1 Mandatory Isolation Invariants

When hosting one or multiple networks under `--networks all` or `--networks <list>`, the supervisor MUST enforce four hard isolation boundaries:

1. **Isolated storage roots**: Each environment writes exclusively under `<data-dir>/<family>/<environment>/{chaindata,state,snapshots,keys,logs}`. Sharing a database handle, WAL, or state directory across two environments MUST cause immediate startup refusal.
2. **Isolated network listeners and peer tables**: Each environment binds its own P2P, ZAP, RPC, and metrics endpoints (defaulting to the disjoint port table in Section 2.1) and maintains a separate peer table. A peer whose `p2pHandshake` digest disagrees MUST be disconnected immediately.
3. **Isolated signing domains**: Every validator key handle MUST be cryptographically scoped to `(family, environment, logicalNetworkId, evmChainId, genesisSha3_256)` at unlock time. Calling `Sign()` with a preimage whose domain tag or `chainIdDigest` belongs to any other environment MUST fail closed before invoking the signer primitive.
4. **Canonical `/v1/<svc>` RPC surface**: HTTP/JSON-RPC and management listeners MUST expose canonical `/v1/<svc>` routes per [HIP-0119](./hip-0119-hanzo-service-conventions.md) and [HIP-0128](./hip-0128-resource-surface-standard.md), with operational `/healthz`, `/readyz`, and `/metrics` endpoints scoped per engine.

### 5. 27-Cell Cross-Client Conformance and Mixed-Client Qualification

#### 5.1 The 27-Cell Conformance Matrix

A release achieves multi-client qualification only when all **27 cells** (`{go, rust, cpp} x {lux, hanzo, zoo} x {mainnet, testnet, devnet}`, enumerated as `cell-01` through `cell-27` in [schemas/multi-client-vectors.json](../schemas/multi-client-vectors.json)) pass all six required gates:

1. **`genesis-digest-and-block0-state-root`**: Embedded or loaded genesis matches the pinned `sha256` and `sha3_256` in `schemas/genesis-networks.json`, and block 0 produces the byte-identical `executionStateRoot` across Go, Rust, and C++.
2. **`domain-separation-and-cross-network-replay-rejection`**: All 9 domain separators and all 5 negative cross-domain replay vectors in `schemas/multi-client-vectors.json` match byte-for-byte.
3. **`deterministic-execution-and-lp0117-vote-parity`**: Replaying the canonical block/tx corpus produces identical `canonicalBlockId`, `executionStateRoot`, `payloadRoot`, and 226-byte LP-0117 `LUX/chain/vote/v2` preimages across all three runtimes.
4. **`vm-abi-v1-and-wasm-determinism-suite`**: `hanzo_vm_abi_v1` C ABI envelopes and `hanzo_vm_wasm_v1` deterministic WASM modules execute identically across Go, Rust, and C++ hosts, returning `HANZO_VM_ERR_NON_DETERMINISTIC` (`16`) on disallowed flags and `HANZO_VM_ERR_OUT_OF_FUEL` (`8`) at exact fuel exhaustion.
5. **`cross-client-snapshot-export-import-parity`**: Portable `SNAP1` snapshot export/import succeeds across every ordered pair of runtimes `(go -> rust, go -> cpp, rust -> go, rust -> cpp, cpp -> go, cpp -> rust)`.
6. **`mixed-client-quasar-consensus-and-anti-equivocation-migration`**: Mixed-client validator clusters finalize blocks across epochs and fault drills, and live validator runtime migrations complete with zero double-signing.

#### 5.2 Mixed-Client Consensus Qualification Topologies

Every family (`lux`, `hanzo`, `zoo`) MUST pass mixed-client Quasar consensus qualification under both heterogeneous validator profiles:

| Profile | Validators ($N$) | Quorum ($Q$) | BFT Tolerance ($f$) | Runtime Composition | Mandatory Fault Drills |
|---|---:|---:|---:|---|---|
| `mixed-bft-4` | 4 | 3 | 1 | `2 Go + 1 Rust + 1 C++` | Kill 1 Rust validator (finality continues); partition 1 C++ validator and heal (reconverges); rolling Go-to-Rust migration (zero double-sign); Go snapshot restore into Rust and C++ |
| `mixed-bft-7` | 7 | 5 | 2 | `3 Go + 2 Rust + 2 C++` | Kill 1 Rust + 1 C++ simultaneously (finality continues); 5-vs-2 split (minority stalls, zero fork on heal); concurrent Go-to-C++ and C++-to-Rust migration; epoch-boundary validator rotation under Aurora PQ certs |

#### 5.3 Cross-Client Portable Snapshot Format (`SNAP1`)

Snapshots exported by any runtime MUST use a storage-engine-agnostic stream of lexicographically sorted canonical state chunks committed by a 132-byte big-endian `SNAP1` header:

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

Migrating a validator identity (`validatorNodeId`, 20 bytes) from `sourceRuntime` to `targetRuntime` (for example Go to Rust, or Rust to C++) MUST obey a strict four-phase fenced handoff aligned with [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md):

1. **Durable High-Water Mark (HWM) Persistence**: Every validator MUST durably `fsync` `(chainIdDigest, fencingEpoch, lastSignedHeight, lastSignedRound, lastSignedBlockId)` to its write-ahead log BEFORE emitting any `LUX/chain/vote/v2` signature.
2. **Quiesce and Fence Source**: The source runtime stops signing, `fsync`s its final HWM, relinquishes its Quasar HA lease, and emits a signed handoff bundle committing to `validatorMigration || validatorNodeId || u64be(previousFencingEpoch) || u64be(newFencingEpoch) || u64be(lastSignedHeight) || u32be(lastSignedRound) || lastSignedBlockId || ascii(sourceRuntime) || "\0" || ascii(targetRuntime)` with `newFencingEpoch > previousFencingEpoch`.
3. **Target HWM Import and Epoch Activation**: The target runtime verifies the handoff bundle and `SNAP1` state snapshot, persists `(newFencingEpoch, lastSignedHeight, lastSignedRound, lastSignedBlockId)` to its own WAL via `fsync`, and activates only after the new fencing epoch is committed.
4. **Hard Equivocation Refusal**: Both runtimes MUST refuse unconditionally to sign any vote when:
   - `attemptedFencingEpoch < hwmFencingEpoch` (`ERR_STALE_FENCING_EPOCH`),
   - `attemptedHeight < hwmHeight` (`ERR_HEIGHT_REGRESSION_BLOCKED`), or
   - `(attemptedHeight == hwmHeight && attemptedRound <= hwmRound)` for any distinct `canonicalBlockId` (`ERR_DOUBLE_SIGN_HWM_VIOLATION`).

### 6. Normative Test Vectors and Automated Verification

All machine-readable schemas and byte-exact test vectors live in this repository and MUST pass CI verification before any protocol or runtime release:

- [schemas/genesis-networks.schema.json](../schemas/genesis-networks.schema.json) — Draft 2020-12 JSON Schema for the 9-environment registry.
- [schemas/genesis-networks.json](../schemas/genesis-networks.json) — Canonical 9-environment registry with verified genesis digests, ports, and domain separators.
- [schemas/multi-client-vectors.schema.json](../schemas/multi-client-vectors.schema.json) — Draft 2020-12 JSON Schema for normative test vectors.
- [schemas/multi-client-vectors.json](../schemas/multi-client-vectors.json) — Byte-exact vectors for domain separation, cross-domain replay rejection, network/chain ID encoding, 226-byte LP-0117 finality votes, `hanzo_vm_abi_v1`, `hanzo_vm_wasm_v1`, `SNAP1` snapshots, anti-equivocation handoffs, mixed-client quorum topologies, and all 27 conformance cells.
- [scripts/validate-multi-client-schemas.py](../scripts/validate-multi-client-schemas.py) — Deterministic generator and validator verifying JSON Schema conformance, independent SHA3-256 recomputation of every preimage, 36-port disjointness, domain uniqueness, and 27-cell completeness.

## Security Considerations

1. **Cross-Network Replay**: Null-delimited domain separators binding `family`, `environment`, `primaryNetworkId`, `logicalNetworkId`, `evmChainId`, and `genesisSha3_256` prevent signature reuse across mainnet, testnet, devnet, and across Lux, Hanzo, and Zoo families.
2. **Multi-Network Co-Tenancy**: Running `--networks all` in one supervisor process concentrates host privileges; strict per-environment storage directories, separate peer tables, disjoint port blocks, and key-handle domain scoping prevent cross-environment state corruption or key misuse.
3. **FFI and WASM Sandboxing**: `hanzo_vm_abi_v1` requires explicit length-checked buffers and zero unwinding across C ABI boundaries; `hanzo_vm_wasm_v1` removes ambient WASI authority, threads, and non-canonical floating-point behavior and enforces deterministic fuel bounds.
4. **Slashing Prevention During Runtime Swaps**: Requiring `fsync`-persisted HWM transfer and strictly monotonic fencing epochs guarantees that a stalled or restarted old runtime cannot double-sign even if network partitions delay shutdown signals.

## Backwards Compatibility

This specification introduces new normative multi-client schemas (`schemas/genesis-networks.json`, `schemas/multi-client-vectors.json`), versioned VM interfaces (`hanzo_vm_abi_v1`, `hanzo_vm_wasm_v1`), and the portable `SNAP1` snapshot format. All nine network IDs, EIP-155 EVM chain IDs, genesis artifact hashes, LP-0117 `LUX/chain/vote/v2` layouts, and HIP-1479 `lux/poai/record/v2` records preserve full compatibility with existing Lux, Hanzo, and Zoo genesis configurations.

## Reference Implementation

- **Validator & Vector Generator**: [scripts/validate-multi-client-schemas.py](../scripts/validate-multi-client-schemas.py)
- **Go Runtime**: `factory.hanzo.ai/luxdao/node`, `factory.hanzo.ai/luxdao/genesis`, `factory.hanzo.ai/luxdao/chains`
- **Rust Runtime**: `factory.hanzo.ai/hanzoai/node`, `factory.hanzo.ai/luxdao/node-rs`
- **C++ Runtime**: `factory.hanzo.ai/lux-cpp/node`, `factory.hanzo.ai/lux-cpp/cevm`
- **Cross-Estate Alignment Specs**: Lux `LP-0180` (`factory.hanzo.ai/luxdao/lps`), Zoo `ZIP-0821` (`factory.hanzo.ai/zooai/zips`)

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin: Hanzo's Native Currency
- [HIP-0020](./hip-0020-blockchain-node-standard.md) — Blockchain Node Standard
- [HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md) — Hanzo Sovereign L1 Chain Architecture
- [HIP-0084](./hip-0084-pulsar-m-dkg.md) — Pulsar M-DKG Threshold Signing
- [HIP-0085](./hip-0085-wallet-pq-account-type.md) — Wallet PQ Account Type (`ML-DSA-65`, 48-byte `AccountID`, `Keccak-256(mldsa_pubkey)[12:32]` sender derivation)
- [HIP-0086](./hip-0086-tx-auth-envelope.md) — Transaction Auth Envelope
- [HIP-0103](./hip-0103-bridge-pq-only-profile.md) — Bridge PQ-Only Profile
- [HIP-0104](./hip-0104-contract-auth-via-zchain-proof.md) — Contract Auth via Z-Chain Proof
- [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md) — ZAP Inter-VM Cognitive Transport
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP Native Transport and gRPC Elimination
- [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md) — Consensus Plugin Placement Platform
- [HIP-1020](./hip-1020-chain-registry.md) — Chain Registry
- [HIP-1189](./hip-1189-web3-chain-access.md) — Web3 — Chain Access (`GET /v1/chains`)
- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, and PoAI Compute Receipts
- [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) — Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified `ReceiptEnvelopeV1`, Universal `hanzod` Roles, and Qualification Matrix
- Lux `LP-0110` (Quasar Consensus), `LP-0117` (Consensus Finality Signed Message), `LP-0130` (Chain Topology), `LP-0180` (Multi-Client Interoperability), `LP-0260` (Chain VM Wire Format), `LP-4450` (Pulsar), `LP-4900` (Aurora)
- Zoo `ZIP-0015` (Zoo L2 Chain Architecture), `ZIP-0804` (Zoo L1 Graduation), `ZIP-0820` (Contract Auth via Z-Chain Proof), `ZIP-0821` (Multi-Client Interoperability — Zoo mirror)
