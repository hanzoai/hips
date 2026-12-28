---
hip: 1489
title: "Programmable Memory Banks (.hmem) and Decentralized Marketplace"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2026-12-20
requires: HIP-0001, HIP-0005, HIP-0026, HIP-0039, HIP-0043, HIP-0118, HIP-0129, HIP-0200, HIP-0210, HIP-1479, HIP-1480, HIP-1482, HIP-1486, HIP-1488
---

# HIP-1489: Programmable Memory Banks (.hmem) and Decentralized Marketplace

## Abstract

This proposal specifies the canonical binary container format, provenance contract, tenant-isolated MVCC serving runtime, and Hanzo L1 (`chainID 36963`) marketplace settlement protocol for **Hierarchical Memory (HMEM)** **Programmable Memory Banks (`.hmem`)** across `hanzoai/engine` and `hanzoai/contracts`. A `.hmem` bank packages quantized sparse N-gram row deltas, discriminative contextual Mixture-of-Diverse-Experts (`MoDEGate::Contextual`) routing parameters, and optional reversible low-rank value-projection deltas (`ΔW = U V^T`) that compose additively over an immutable pretrained base model table `E_0`. Every bank carries a cryptographic `contentSha256`, a deterministic marketplace identifier `assetId = keccak256(abi.encode(assetKind, contentSha256, baseModelSha256, namespace, creator))` with `assetKind = keccak256("hmem")`, and verifiable training/decontamination provenance capped at `candidate_consistent` until independently verified. Serving nodes enforce fail-closed per-request isolation (`RequestMemoryScope`) and monotone MVCC revision keying (`overlay_rev`) across sparse rows, low-rank projections, KV prefix caches, and device decode graphs. On Hanzo L1 (`36963`, RPC `/v1/chain/hanzo/rpc`), the single canonical **`Market`** contract (`hanzoai/contracts`, `src/Market.sol`) enforces a clean dual-token separation (HIP-1480): **`$AI`** settles 1-of-1 buyouts (with secondary creator royalties), perpetual access licenses, prepaid per-call metering escrow, contributor royalties, and PoAI serving node rewards under post-quantum (`ML-DSA-65`, EIP-2718 `0x50`) execution, while **`$SI`** (`veSI` -> `Governor` -> `Timelock`) governs protocol settlers, treasury (`xSI` / DAO Safe), protocol fee caps, verified curation badges, and emergency freezing of poisoned assets without ever blocking buyer credit refunds.

## Motivation

Adapting foundation models to specialized domains, private codebases, or curated scientific corpora through full-weight fine-tuning creates monolithic checkpoints that cannot be safely composed, dynamically hot-swapped, or metered per tenant. Conversely, ad-hoc adapter sharing without cryptographic model binding, decontamination proofs, tenant-scoped serving isolation, or metered economic settlement introduces four concrete defects:

1. **Unverifiable artifact integrity and silent model mismatch**: weight deltas loaded against an mismatched base model or tokenizer silently corrupt generation without a deterministic digest tying weights, routing parameters, and base checkpoint identity together.
2. **Benchmark contamination and unverified claims**: self-reported training artifacts can smuggle sealed evaluation items into training data or assert verified status without passing independent qualification gates.
3. **Cross-tenant memory leakage at serving time**: sharing mounted overlays, prefix KV caches, or captured CUDA/Metal/ROCm decode graphs across tenants allows one caller's memory bank or hidden-state routing signal to influence another caller's output.
4. **Missing native economic settlement**: domain experts, dataset curators, and PoAI inference nodes lack a trust-minimized, post-quantum-native mechanism on Hanzo L1 (`36963`) to price, license, meter, and split per-call inference usage without trusted intermediaries or reentrancy-prone push payouts.

HIP-1488 establishes the five-level Hanzo Continuous Learning Architecture and `.hmempkg` tenant checkpoint archives. HIP-1489 specifies the standalone, composable, tradable `.hmem` Programmable Memory Bank artifact, its MVCC multi-tenant serving contract in `hanzoai/engine`, and its settlement binding on the canonical unified marketplace contract (`Market`, `src/Market.sol`, `assetKind = keccak256("hmem")`) in `hanzoai/contracts`.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. `.hmem` v1 Binary Format and Manifest Identity

#### 1.1 Wire Framing (`.hmem` v1)

A `.hmem` v1 file consists of a 16-byte fixed little-endian header followed by a canonical UTF-8 JSON `MemoryBank` payload:

| Offset | Size (bytes) | Type | Field | Normative Value / Constraint |
|:-------|:-------------|:-----|:------|:-----------------------------|
| `0` | `4` | `[u8; 4]` | `magic` | Exact ASCII `"HMEM"` (`0x48 0x4D 0x45 0x4D`) |
| `4` | `4` | `u32` LE | `version` | `1` |
| `8` | `8` | `u64` LE | `declared_len` | Byte length of JSON payload; MUST be `<= MAX_HMEM_PAYLOAD_BYTES` (`536_870_912`, 512 MiB) |
| `16` | `declared_len` | UTF-8 JSON | `payload` | Serialized `MemoryBank` manifest and sparse weight tensors |

Loaders MUST validate `magic == "HMEM"`, `version == 1`, `declared_len <= MAX_HMEM_PAYLOAD_BYTES`, and `declared_len + 16 <= file_len` BEFORE allocating the payload buffer. After deserialization, loaders MUST validate every row width, payload byte length, float finiteness, gate parameter, and low-rank matrix dimension before exposing the bank to any serving snapshot.

For paged L2 NVMe and L3 object-store shards, companion `.hshard` artifacts use a 48-byte fixed header: 4-byte ASCII magic `"HSHD"`, 4-byte LE `version`, 8-byte LE `payload_len`, and 32-byte raw SHA-256 digest of the shard payload.

#### 1.2 `MemoryBank` Payload Schema

Every `.hmem` v1 payload MUST carry the following fields:

- `bank_id` (`string`): human-readable bank slug unique within its `namespace`.
- `namespace` (`string`): tenant or public isolation namespace (e.g., `"public"`, `"org/<org-id>"`, `"tenant/<tenant-id>"`).
- `version` (`u32`): bank format version (`1`).
- `head_width` (`usize`): width of each sparse N-gram row delta `ΔE_j(k)`.
- `quant` (`RowQuant`): default quantization mode — `F32` (`4 * width` LE bytes), `Int8` (`width` signed `i8` bytes, `val = q * scale`), or `Int4` (`ceil(width / 2)` packed signed 4-bit nibbles `[-7, +7]` biased by `+8`, `val = q * scale`).
- `gate` (`MoDEGate`): either `Constant { gain: f32 }` or `Contextual { router_key: Vec<f32>, temperature: f32, bias: f32, gain: f32 }`. Every float MUST be finite; `Contextual` MUST have non-empty `router_key` and `temperature > 0.0`.
- `provenance` (`BankProvenance`): mandatory training, model, tokenizer, decontamination, and qualification metadata (§2.2).
- `rows` (`Map<u32, QuantizedDeltaRow>`): sparse map from hashed table row index `k` to quantized delta row `ΔE_j(k)`. Every row MUST satisfy `row.width == head_width`, finite `scale`, exact payload length for `row.quant`, and finite IEEE-754 entries when `F32`.
- `symbol_index` (`Map<String, String>`): optional lossless symbol-to-source provenance pointers (e.g., `repo@commit:path#L10-L25`).
- `value_proj_delta` (`Option<LowRankWeightDelta>`): optional reversible EngramEdit low-rank projection delta `ΔW = U V^T` with non-zero `(d_out, d_in, rank)`, exact lengths `u.len() == d_out * rank` and `v.len() == d_in * rank`, and all finite entries.

#### 1.3 Canonical `contentSha256` Commitment

The canonical content digest `contentSha256` (`bytes32`) MUST be computed as `SHA-256` over the domain-separated byte stream `"hanzo.hmem.bank.v1\0"` with length-prefixed (`u64` LE) strings/byte slices, little-endian integers, IEEE-754 `f32::to_bits()` little-endian words, and sparse rows iterated in ascending `row_id` order:

```text
contentSha256 = SHA-256(
    "hanzo.hmem.bank.v1\0"
    || len_bytes(namespace) || len_bytes(bank_id)
    || u32_le(version) || u64_le(head_width) || u8(quant_tag)
    || encode_gate(gate)
    || u64_le(rows.len()) || concat_{row_id asc}(u32_le(row_id) || encode_row(row))
    || encode_opt_low_rank(value_proj_delta)
    || len_bytes(source_repo) || len_bytes(git_commit) || len_bytes(compiler_version)
    || opt_str(model_arch) || opt_str(tokenizer_sha256) || opt_str(tokenizer_mode)
    || opt_str(ple_hash_fingerprint) || opt_str(corpus_sha256)
)
```

Any single-bit mutation to weights, quantization scales, routing parameters, low-rank factors, namespace, or committed provenance MUST change `contentSha256`.

#### 1.4 Deterministic On-Chain `assetId` (`KIND_HMEM`)

Every `.hmem` bank registered in the canonical Hanzo L1 (`chainID 36963`) `Market` contract has an immutable 256-bit identifier derived from five bound inputs:

```solidity
bytes32 constant KIND_HMEM = keccak256("hmem");

assetId = uint256(
    keccak256(
        abi.encode(KIND_HMEM, contentSha256, baseModelSha256, namespace, creator)
    )
);
```

- `assetKind` (`bytes32`): `KIND_HMEM = keccak256("hmem")` (distinguishing `.hmem` banks cleanly inside the unified `Market` alongside `agent`, `expert`, `dataset`, `skill`, `nft`, and `compute` assets).
- `contentSha256` (`bytes32`): canonical `.hmem` digest (§1.3); MUST be non-zero.
- `parentSha256` (`bytes32`): bound to `baseModelSha256`, the SHA-256 digest of the target base checkpoint weights (reported by `/v1/learning/identity`); MUST be non-zero for `KIND_HMEM`.
- `namespace` (`string`): logical isolation namespace bound at registration.
- `creator` (`address`): initial registering creator address on Hanzo L1 (immutable; receives secondary sale royalties on `buyAsset`).

Once registered, `(assetKind, contentSha256, parentSha256, creator)` MUST remain immutable for the lifetime of `assetId`. Ownership transfer (`transferOwnership`) or 1-of-1 buyout (`buyAsset`) updates `owner` without altering `assetId` or the immutable commitments.

### 2. Training, Compilation, and Provenance Contract

#### 2.1 Tiered Compilation Pipeline

`.hmem` bank compilation follows a four-tier escalation discipline (`MemoryCompilationTier` in `hanzoai/engine`):

| Tier | Artifact Component | Optimization Objective | Reversibility |
|:-----|:-------------------|:-----------------------|:--------------|
| **Tier 0** | Sparse N-gram row deltas `rows` (`ΔE_j(k)`) | Closed-form or ridge-regularized sparse table update over immutable `E_0` | Unmount / MVCC rollback |
| **Tier 1** | Discriminative `MoDEGate::Contextual` (`r_j, τ_j, b_j, α_j`) | First-order router calibration separating in-domain vs out-of-domain hidden states | Unmount / MVCC rollback |
| **Tier 2** | Low-rank `value_proj_delta` (`ΔW = U V^T`) | Bounded-rank EngramEdit projection adjustment | Unmount / MVCC rollback |
| **Tier 3** | Budgeted sparse consolidation | Resource-bounded iterative refinement under strict stop conditions | Unmount / MVCC rollback |

Compilers MUST NOT mutate the base model weights `E_0` when producing a `.hmem` bank.

#### 2.2 Mandatory Provenance Manifest Fields

Every tradable or servable `.hmem` bank manifest (`provenance` plus companion marketplace metadata referenced by `metadataUri`) MUST record:

| Field | Type | Normative Requirement |
|:------|:-----|:----------------------|
| `base_model_sha256` | `bytes32` (64-char lowercase hex) | Exact SHA-256 of the base checkpoint weights; serving engines MUST refuse to mount a bank whose `base_model_sha256` disagrees with the loaded model identity. |
| `dataset_sha256` | `bytes32` (64-char lowercase hex) | Exact SHA-256 commitment over the training/compilation corpus manifest (aliases `corpus_sha256` in v1 payloads). |
| `decontam_proof_sha256` | `bytes32` (64-char lowercase hex) | SHA-256 digest of the decontamination verification receipt proving every training shard passed 13-gram and embedding similarity screening against all sealed evaluation splits and the active exclusion manifest (e.g., `gpqa-exclusion-manifest-v1`). |
| `license_partition` | `enum string` | Closed partition tag declaring legal and economic distribution rights: `open-permissive`, `commercial-metered`, `org-private`, or `restricted-non-trainable`. |
| `qualification_status` | `enum string` | Verification tier of the bank (§2.3): `unverified`, `candidate_consistent`, or `qualified_verified`. |

Optional contributor attribution records (`contributors[]` carrying payout address and basis-point weight) MAY accompany `metadataUri` and be mirrored on-chain in `Market` (§4.2).

#### 2.3 Qualification Status Cap and Promotion Rule

Local compilers, offline trainers, and untrusted uploaders MUST cap `qualification_status` at `candidate_consistent`. Any `.hmem` artifact claiming `qualified_verified` without a verifiable server-side qualification signature or A-Chain PoAI attestation MUST be downgraded to `candidate_consistent` or rejected on ingest.

Promotion from `candidate_consistent` to `qualified_verified` MUST occur exclusively through one of two authoritative paths:

1. **Server-Side Qualification Gate**: independent execution of the four-gate Eval and Safety harness (HIP-0129, HIP-0210, HIP-1488 §4.2) verifying digest integrity, decontamination receipts, bounded norm/latency budgets, non-regression on sealed safety/capability suites, and canary shadow health.
2. **A-Chain Quorum Attestation**: post-quantum ML-DSA-65 finalized attestation on the PoAI A-Chain (HIP-1479, HIP-1482) referencing `(bankId, contentSha256, baseModelSha256, decontam_proof_sha256)`.

Marketplace listings MUST display `qualification_status` verbatim and MUST NOT present `candidate_consistent` banks as verified.

### 3. Serving Isolation and MVCC Runtime Semantics

#### 3.1 Additive Composition Over Immutable Base Weights

At inference time, `hanzoai/engine` preserves the pretrained base table `E_0` read-only in device memory and composes authorized mounted banks additively:

```text
E_effective(k) = E_0(k) + sum_{j=1..M} g_j(h, k) * DeltaE_j(k)
```

where `j` ranges strictly over banks authorized by the active request's `RequestMemoryScope` and selected by the pinned `OverlaySelection`.

#### 3.2 `MoDEGate::Contextual` Routing Semantics

For each authorized bank `j`, the runtime evaluates its gate gain `g_j(h)` from the request's pooled hidden state `h` of dimension `d`:

- `MoDEGate::Constant { gain }`: returns `gain` directly with zero hidden-state reduction cost.
- `MoDEGate::Contextual { router_key, temperature, bias, gain }`:
  - If hidden state `h` is absent (or `d == 0`), returns `gain * sigmoid(bias)`.
  - Otherwise computes `rms = sqrt((1 / d) * sum_i h_i^2 + 1e-6)`, `dot = sum_i h_i * router_key_i`, `logit = (dot / (rms * sqrt(d))) / max(temperature, 1e-4) + bias`, and returns `gain * sigmoid(logit)`.

The identical `OverlaySelection` (bank set and evaluated gains `g_j`) MUST drive both sparse-row overlay accumulation and any attached `value_proj_delta` (`gain * U (V^T x)`), preventing partial or mismatched edits across layers.

#### 3.3 Fail-Closed `RequestMemoryScope`

Multi-tenant serving MUST enforce `RequestMemoryScope` fail-closed:

| Constructor | Visibility | Allowed Usage |
|:------------|:-----------|:--------------|
| `RequestMemoryScope::none()` (`Default`) | Zero banks visible | Default when authorization is absent or fails |
| `RequestMemoryScope::public_only()` | Only `"public"` namespace | Unauthenticated or public-tier requests |
| `RequestMemoryScope::namespaces(S)` | Exact set `S` of authorized namespaces | Standard multi-tenant serving |
| `RequestMemoryScope::all()` | All mounted namespaces | Dedicated single-tenant hosts or isolated unit tests only |

For metered or licensed banks, the serving gateway MUST construct `RequestMemoryScope` exclusively from: (1) the verified Hanzo IAM principal (`hanzo.id`, HIP-0026, HIP-0118), never from unverified client headers or JSON fields; and (2) verified on-chain entitlement on Hanzo L1 (`Market.hasAccess(assetId, caller) == true`, covering owner, open free assets, `hasLicense[assetId][caller]`, or `creditBalance[assetId][caller] >= pricePerCallWei`, and failing closed on `isAssetFrozen[assetId]`). Unauthorized banks MUST NOT be evaluated by `MoDEGate`, MUST NOT contribute sparse rows or low-rank projections, and MUST NOT leak timing or existence signals across tenants.

#### 3.4 MVCC `OverlaySnapshot` and Decode-Graph Keying

All mounted banks reside in an immutable `OverlaySnapshot` managed via atomic swap with a strictly monotone `overlay_rev: u32` (`0` = pure base model with zero overlays). Mounting, hot-swapping, unmounting, changing `top_k_banks`, or rolling back a bank atomically publishes a new snapshot with `overlay_rev + 1` while retaining up to `DEFAULT_MAX_HISTORY_SNAPSHOTS` (`16`) prior snapshots for instant rollback.

Every in-flight inference request MUST pin one `OverlaySnapshot` at admission and hold it unchanged until completion. To guarantee zero cross-tenant leakage and zero stale-kernel execution:

1. **Device Decode-Graph Keying**: CUDA, Metal, and ROCm decode-graph caches MUST include `(overlay_rev, scope_fingerprint)` in the graph lookup key alongside model shape, batch size, and quantization mode. A graph captured under `(rev_a, scope_a)` MUST NEVER replay for `(rev_b, scope_b)`.
2. **Prefix KV Cache Partitioning**: Prefix KV cache keys MUST include `(overlay_rev, scope_fingerprint)` so cached key-value blocks computed with tenant A's memory bank are never reused by tenant B or across bank revisions.
3. **Zero Cross-Tenant Leakage Invariant**: For any two requests `R_A` and `R_B` with disjoint authorized bank sets, `R_B`'s logits under identical prompt and seed MUST be bit-identical whether tenant A's `.hmem` bank is mounted or unmounted.

#### 3.5 Live HTTP Memory Control Plane

Serving instances expose the live MVCC control plane under `/v1/memory/banks`:

- `GET /v1/memory/banks` (`?model=<optional>`): returns active `overlay_rev`, mounted bank manifests, `contentSha256`, and memory footprint.
- `POST /v1/memory/banks/mount`: validates `.hmem` extension, canonical path containment under `HANZO_MEMORY_BANK_DIR`, `base_model_sha256` match, and payload integrity before atomically advancing `overlay_rev`.
- `POST /v1/memory/banks/unmount`: removes a bank by `(bank_id, namespace)` and advances `overlay_rev`.
- `POST /v1/memory/banks/rollback`: atomically restores any retained historical revision (`target_rev = 0` restores pure base model).

All mutating endpoints MUST fail closed behind Hanzo IAM (`hanzo.id`) JWKS JWT verification requiring SuperAdmin (`owner == "admin"`, HIP-0118) or an allowlisted IAM service app (`ENGINE_ADMIN_APPS`).

### 4. Web3 Native Trading and Per-Call Metering on Hanzo L1

#### 4.1 Hanzo L1 Network and Post-Quantum Profile

All on-chain registration, licensing, prepaid metering escrow, and PoAI usage settlement execute natively on **Hanzo L1**:

| Parameter | Normative Value |
|:----------|:----------------|
| Mainnet `chainID` / `networkID` | `36963` (`36962` testnet, `36964` devnet) |
| Settlement Currency (`$AI`) | Native `$AI` pays for licensing, prepaid metering escrow, creator and contributor compensation, PoAI rewards and protocol fees. The proposed HIP-0001 amendment reserves `1T` AI for the Hanzo DAO and `1T` for fair mining under HIP-1479. Marketplace payments create no additional issuance. |
| Protocol Governance (`$SI`) | `$SI` governance token (`veSI` vote-escrow -> `Governor` -> `Timelock`, `xSI` fee vault per HIP-1480; 0-premine) — governs `Market` settlers, treasury, protocol fee cap, curation badges, and emergency asset freeze |
| Canonical JSON-RPC Endpoint | `https://api.hanzo.ai/v1/chain/hanzo/rpc` (path MUST be `/v1/chain/hanzo/rpc`; legacy `/ext/` or `/ext/bc/` paths MUST NOT be used) |
| Consensus & Finality | Quasar v4 finality with strict post-quantum ML-DSA-65 (FIPS 204) and Pulsar-65 Q-Chain (`QUASAR-Q-BLOCK-V1`) per HIP-0005 and HIP-1486 |
| Transaction Signing | Native EIP-2718 type `0x50` ML-DSA-65 / SLH-DSA EVM transactions; protocol logic MUST NOT depend on classical-only (`ECDSA`/`Ed25519`) signatures or `ecrecover` |

Because `Market` authenticates callers through native `msg.sender` (derived by Hanzo L1 from the verified EIP-2718 `0x50` ML-DSA-65/SLH-DSA transaction envelope) and settles usage via authorized PoAI settler accounts or A-Chain precompile attestations rather than `ecrecover`, every marketplace operation is unconditionally strict-PQ compatible.

#### 4.2 Unified `Market` Contract Interface (`hanzoai/contracts`, `src/Market.sol`)

Rather than deploying separate per-asset marketplace contracts, Hanzo L1 operates ONE canonical **`Market`** contract (`src/Market.sol` in `hanzoai/contracts`, Solidity `^0.8.24`, zero external dependencies, CEI + reentrancy lock, pull-payment accounting) supporting every asset kind (`KIND_HMEM = keccak256("hmem")`, `KIND_AGENT`, `KIND_EXPERT`, `KIND_DATASET`, `KIND_SKILL`, `KIND_NFT`, `KIND_COMPUTE`) across all three commerce modes:

- **Registration (`registerAsset`)**:
  - `registerAsset(bytes32 assetKind, bytes32 contentSha256, bytes32 parentSha256, string calldata namespace, string calldata metadataUri, uint256 pricePerCallWei, uint256 licensePriceWei, uint256 salePriceWei, uint16 nodeShareBps, uint16 protocolFeeBps, uint16 royaltyBps) -> uint256 assetId`.
  - Computes deterministic `assetId = uint256(keccak256(abi.encode(assetKind, contentSha256, parentSha256, namespace, msg.sender)))` and appends `assetId` to the on-chain enumeration list.
  - Enforces non-zero `assetKind`, non-zero `contentSha256`, non-zero `parentSha256` (`baseModelSha256`) for `KIND_HMEM`, `protocolFeeBps <= maxProtocolFeeBps`, `nodeShareBps + protocolFeeBps <= 10_000`, `royaltyBps + protocolFeeBps <= 10_000`, and uniqueness.
  - Binds immutable `(assetKind, contentSha256, parentSha256, creator)` and emits `AssetRegistered`.
- **Mode 1 — 1-of-1 Sale & Secondary Creator Royalties**:
  - `setSalePrice(uint256 assetId, uint256 salePriceWei)` (owner-only; `0` delists) and `transferOwnership(uint256 assetId, address to)` (owner-only; clears active `salePriceWei` without altering immutable commitments).
  - `buyAsset(uint256 assetId)` (`payable`): transfers `owner` to `msg.sender`, delists `salePriceWei = 0`, credits `claimable[treasury]` (`protocolFeeBps`), `claimable[creator]` (`royaltyBps` on secondary sales when `seller != creator`), and `claimable[seller]` (exact remainder), and emits `AssetPurchased` + `AssetOwnershipTransferred`.
- **Mode 2 — Perpetual / Transferable Licensing & Access Passes**:
  - `updatePricing(uint256 assetId, uint256 pricePerCallWei, uint256 licensePriceWei)` and `setContributors(uint256 assetId, address[] calldata contributors, uint16[] calldata shareBps)` (owner-only, max 16 contributors, `sum(shareBps) + nodeShareBps + protocolFeeBps <= 10_000`).
  - `purchaseLicense(uint256 assetId)` (`payable`): splits exact `licensePriceWei` via pull-payment `claimable` across `treasury`, configured data contributors, and `owner`; sets `hasLicense[assetId][msg.sender] = true`; emits `LicensePurchased`.
  - `transferLicense(uint256 assetId, address to)`: moves an active access pass cleanly and emits `LicenseTransferred`.
- **Mode 3 — Prepaid Metered Escrow & Batch PoAI Usage Settlement**:
  - `depositCredit(uint256 assetId)` (`payable`) and `withdrawUnusedCredit(uint256 assetId, uint256 amount)` (CEI + `nonReentrant`, ALWAYS permitted even if the asset is frozen) manage prepaid `$AI` escrow in `creditBalance[assetId][caller]`.
  - `settleUsage(uint256 assetId, address caller, address servingNode, uint64 units, bytes32 receiptRoot)` (`onlySettler`, backed by A-Chain ML-DSA-65 attested compute receipts per HIP-1479 and HIP-1482): enforces replay protection via `usedReceiptRoots[receiptRoot]`, debits `gross = uint256(units) * pricePerCallWei` from `creditBalance[assetId][caller]`, and credits `claimable` deterministically with zero external calls:
    1. `nodeShare = (gross * nodeShareBps) / 10_000` -> `claimable[servingNode]`
    2. `protocolFee = (gross * protocolFeeBps) / 10_000` -> `claimable[treasury]`
    3. For each configured data contributor `i`: `contribShare_i = (gross * shareBps_i) / 10_000` -> `claimable[contributor_i]`
    4. `ownerShare = gross - nodeShare - protocolFee - sum(contribShare_i)` -> `claimable[owner]`
  - `withdraw()` (CEI + `nonReentrant`): pull-payment disbursement of `claimable[msg.sender]`, ALWAYS permitted even if an asset is frozen.
- **On-Chain Enumeration and Access Gate View Helpers** (enabling `hanzo.network` and S3/engine download gates to query chain state directly over `/v1/chain/hanzo/rpc` with zero off-chain ledger):
  - `assetCount() -> uint256`, `assetIdAt(uint256 index) -> uint256`, `getAsset(uint256 assetId) -> Asset`, `getContributors(uint256 assetId) -> Contributor[]`.
  - `hasAccess(uint256 assetId, address user) -> bool`: returns `false` if unregistered or `isAssetFrozen[assetId]`; else returns `true` iff `user == asset.owner`, or `(licensePriceWei == 0 && pricePerCallWei == 0 && salePriceWei == 0)`, or `hasLicense[assetId][user]`, or `(pricePerCallWei > 0 && creditBalance[assetId][user] >= pricePerCallWei)`.
- **`$SI` Protocol Governance Controls (`onlyGovernor`, wired to Hanzo `$SI` `Timelock` / `Governor` with immutable `siToken` reference per HIP-1480)**:
  - `setSettler(address settler, bool allowed)`: manages authorized PoAI A-Chain settlement relays.
  - `setTreasury(address newTreasury)`: directs protocol fees (e.g., to the DAO Safe or `xSI` fee vault).
  - `setMaxProtocolFeeBps(uint16 newMaxProtocolFeeBps)`: adjusts the protocol fee ceiling (`DEFAULT_MAX_PROTOCOL_FEE_BPS = 2000`, 20%) enforced on registration.
  - `setAssetCurated(uint256 assetId, bool curated)`: grants or revokes the on-chain `$SI`-governed verified/curated badge (`isAssetCurated[assetId]`).
  - `freezeAsset(uint256 assetId, bool frozen, string calldata reason)`: freezes poisoned or fraudulent assets (`isAssetFrozen[assetId]`, `assetFreezeReason[assetId]`), immediately blocking `hasAccess`, `buyAsset`, `purchaseLicense`, `transferLicense`, `depositCredit`, and `settleUsage` while unconditionally preserving buyers' right to withdraw unused `$AI` escrow via `withdrawUnusedCredit` and already-settled balances via `withdraw`.
  - `transferGovernor(address newGovernor)`: transfers governance execution authority to an upgraded `$SI` `Timelock`.

#### 4.3 PoAI Receipt Root Construction

Batch metering settlements submitted to `settleUsage` commit to a Merkle root `receiptRoot` over canonical ML-DSA-65-signed inference telemetry records (HIP-1482 §4). Each leaf commits `(chainId = 36963, assetId, assetKind, contentSha256, parentSha256, caller, servingNode, requestId, overlayRev, promptTokens, completionTokens, timestampNs)` signed by the serving node's PQ workload identity (HIP-1486) and countersigned or aggregated by the A-Chain PoAI verifier before on-chain submission.

## Rationale

- **Additive sparse overlays over immutable `E_0`**: Modifying pretrained base weights per customer forces separate model instances per tenant, multiplying GPU VRAM cost. Composing sparse N-gram row deltas and optional low-rank projection deltas over shared immutable `E_0` allows dozens of tenant and marketplace memory banks to co-reside in one engine process with zero base-weight duplication.
- **Pull-payment settlement (`claimable` + `withdraw()`)**: Directly pushing native `$AI` inside `purchaseLicense` or `settleUsage` allows a malicious contract recipient (creator, contributor, or node) to revert or exhaust gas and permanently grief batch settlement. Accounting into `claimable[addr]` with zero external calls during settlement makes batch PoAI clearing O(1) per recipient and immune to recipient DoS.
- **Exact remainder to creator**: Computing `nodeShare`, `protocolFee`, and `contributorShare_i` via integer floor division and assigning `gross - nodeShare - protocolFee - contributorTotal` to `creator` guarantees strict conservation of funds (`sum(payouts) == gross`) with zero trapped rounding dust.
- **No `ecrecover` in contract logic**: Hanzo L1 mandates strict post-quantum cryptography (`ML-DSA-65` / EIP-2718 `0x50`). Relying on native `msg.sender` and authorized A-Chain/PoAI settler principals avoids hardcoding deprecated classical `secp256k1` verification into the marketplace contract.
- **Qualification cap at `candidate_consistent`**: Self-attested training claims cannot be trusted in an open marketplace. Separating candidate submission from independent Eval/Safety or A-Chain verification prevents fraudulent quality claims and benchmark contamination from reaching production traffic.

## Security Considerations

- **Allocation DoS via malformed `.hmem` files**: A crafted header claiming a multi-gigabyte payload could OOM a serving node. Loaders MUST enforce `declared_len <= MAX_HMEM_PAYLOAD_BYTES` and `declared_len + 16 <= file_len` before allocating any buffer, and reject non-finite floats or malformed dimensions prior to snapshot publication.
- **Cross-tenant inference and cache leakage**: Mounting multiple tenants' `.hmem` banks in one process risks bleed-through via shared decode graphs, prefix KV caches, or unscoped routing. Enforcing fail-closed `RequestMemoryScope::none()` by default, IAM-derived scope construction, and `(overlay_rev, scope_fingerprint)` keying on both KV prefix caches and device decode graphs eliminates cross-tenant interference.
- **Receipt replay and double-charging**: A compromised or duplicated settler relay attempting to replay a valid usage batch MUST be blocked by `usedReceiptRoots[receiptRoot]`. Settlers MUST be rotated via governance/admin controls (`setSettler`) and backed by A-Chain ML-DSA-65 quorum finality.
- **Price front-running during settlement**: If a bank owner raises `pricePerCallWei` immediately before a pending batch settles, a caller's metering balance could be charged at the new higher rate. Serving gateways SHOULD enforce bounded settlement cadence and per-caller metering budgets; future protocol revisions MAY bind `maxPricePerCallWei` inside the signed receipt batch.
- **Reentrancy on credit refund and withdrawal**: Both `withdraw()` and `withdrawUnusedCredit()` perform external value transfers. Both functions MUST execute strict Checks-Effects-Interactions ordering (zeroing/decrementing state before `.call{value: ...}("")`) AND enforce a storage reentrancy lock (`1`/`2` sentinel).
- **Path traversal on `/v1/memory/banks/mount`**: Mount endpoints MUST canonicalize paths, require `.hmem` extension, verify containment within `HANZO_MEMORY_BANK_DIR` when configured, and require SuperAdmin or allowlisted IAM service authentication.

## References

- [HIP-0001 — AI Coin: Hanzo's Native Currency](./hip-0001-ai-coin-hanzos-native-currency.md)
- [HIP-0005 — Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0026 — Identity & Access Management Standard](./hip-0026-identity-access-management-standard.md)
- [HIP-0039 — Zen Model Architecture](./hip-0039-zen-model-architecture.md)
- [HIP-0043 — LLM Inference Engine Standard](./hip-0043-llm-inference-engine-standard.md)
- [HIP-0118 — SuperAdmin and Tenant Isolation Model](./hip-0118-superadmin-and-tenant-isolation-model.md)
- [HIP-0129 — Eval: The Judgment Plane](./hip-0129-eval-the-judgment-plane.md)
- [HIP-0200 — Responsible AI Principles](./hip-0200-responsible-ai-principles.md)
- [HIP-0210 — Safety Evaluation Framework](./hip-0210-safety-evaluation-framework.md)
- [HIP-1479 — Cross-Chain Proof-of-AI Emission and A-Chain Attestation](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)
- [HIP-1480 — Hanzo Governance Token Stack - AI, sAI, SI, xSI, veSI and K](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md)
- [HIP-1482 — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)
- [HIP-1486 — Post-Quantum Infrastructure, Quasar HA, ZapDB, and Workload Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- [HIP-1488 — Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
