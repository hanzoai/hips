---
hip: 1502
title: "Decentralized ZAP-Native Quasar Cloud — On-Chain Typed zip Ops, Pay-As-You-Go 0x0300…0000 Settlement, Global Observable State, and Light-Validator OSS Pool"
author: Hanzo AI, Inc. (San Francisco, CA)
type: Standards Track
category: Infrastructure
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-26
requires: HIP-0008, HIP-0095, HIP-0096, HIP-0097, HIP-0120, HIP-0122, HIP-0128, HIP-1163, HIP-1473, HIP-1475, HIP-1479, HIP-1482, HIP-1501, LP-0200, LP-0270, LP-0510, LP-1050, LP-5610, LP-5624, LP-5626
---

# HIP-1502: Decentralized ZAP-Native Quasar Cloud — On-Chain Typed zip Ops, Pay-As-You-Go 0x0300…0000 Settlement, Global Observable State, and Light-Validator OSS Pool

## Abstract

As of December 25, 2026, the entire decentralized ZAP-native Quasar Cloud protocol — typed `zip` operations, `0x0300…0000` Proof-of-AI settlement, hardware TEE attestation tiers, global observable state commitments, and open OSS operator and light-verifier pools — is public and open (`Hanzo AI, Inc. · San Francisco, CA`, <https://hanzo.ai>). Hanzo production runs as the first equal-footing operator on the same public protocol and contracts as every independent operator ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.6). Separate continual-learning research (such as Zen 8 continual learning in [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) and [HIP-1491](./hip-1491-zen8-neural-moe.md)) is outside the scope of this infrastructure bridge specification.

The Hanzo and Lux specifications already own the individual layers of this stack — ZAP transport, the `zip` server core, `/v1/<svc>` resources, `x402` payment rails, Quasar HA fencing, canonical `ML-DSA-65` compute receipts, A-chain attestation, `0x0300000000000000000000000000000000000000` settlement, Mesh placement, opt-in compute pools, and Lux Quasar/TEE/light-client primitives. This bridge HIP restates none of them; it normatively closes the **four remaining architectural seams** that connect them into one end-to-end decentralized cloud:

1. **Typed `zip` ZAP Op → On-Chain Execution & Receipt ABI (§2):** Deterministic `SchemaHash [32]byte` on every `zip.Op`, immutable read vs. consensus-mutating op classification, and a single `App.OnResult` `ML-DSA-65` PoAI receipt emission hook.
2. **Pay-As-You-Go Pre-Op Ledger Gate → Live `36963` `0x50` PQ Settlement (§3):** Fail-closed pre-op `Toll` / `sdk/meter` / `AIJob` escrow and ERC-1271 `SafeMLDSASigner` `x402` settlement bridged directly into the live Hanzo L1 (`eip155:36963`) `0x50` post-quantum transaction lane, `0x0300…0000` precompile (`applyAnchor` / `mint`, 4-of-5 `ML-DSA-65` A-chain attesters), `pqOnlyTimestamp: 0` PQ Safe payout rule, finalized-block verification, and `lux/standard` `AISettle` / `MinerStakeRegistry` / `AIVault` contracts over `WAI`.
3. **Global Observable Decentralized Cloud State (§4):** One epoch-anchored `GlobalCloudRoot` Merkle commitment on `36963` unifying verified node identities, `LP-5626` `CompositeAttestation.Root()` and `ConfidentialIOLevel` tiers, active capacity/leases, and epoch receipt commitments — verifiable by any `LP-0510` stateless light client and surfaced with dual timestamps in explorers.
4. **Pi / Phone Light-Verifier & OSS Free Compute Pool (§5):** Bounded-memory ARM SBC (`<= 256 MiB` RAM, `< 50 MB` `luxd --memory-profile=low`) and store-compliant foreground mobile (`hanzod` `Tier0Edge` `ios-metal` via `hanzod_ffi`) light-verifiers validating `QuasarCert` headers and PoAI/QoS challenge samples without full state, earning `Karma` (`Karma.sol`) and `AIVault` public-goods rewards while subsidizing the [HIP-1475](./hip-1475-opt-in-compute-sharing.md) `open-source` and `free-network` compute pools.

## Motivation

Each layer of Hanzo's decentralized cloud already has an authoritative specification, yet four narrow cross-layer seams remained unpinned:

1. **No deterministic ABI binding between `zip` handlers and PoAI receipts:** [HIP-0122](./hip-0122-zip-zap-native-application-server.md) defines typed `zip` handlers and [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) defines canonical `ML-DSA-65` PoAI receipts, but nothing fixed how a `zip.Op`'s typed signature hashes into an on-chain verifiable `SchemaHash`, which ops mutate consensus state, or which single hook emits receipts.
2. **No unified pre-op payment gate into `36963` `0x50` PQ settlement:** `Toll` / `sdk/meter` / `AIJob` escrow, [HIP-1163](./hip-1163-x402-pay-per-request.md) `x402`, [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) `0x0300…0000`, and `lux/standard` settlement contracts (`AISettle`, `MinerStakeRegistry`, `AIVault`) lacked one normative wire contract enforcing `pqOnlyTimestamp: 0` PQ Safe payouts (forbidding bare classical EOAs) and `rewardPerReceipt = 0` non-inflationary settlement over `WAI`.
3. **No single auditable root over cloud state:** Node identity ([HIP-0097](./hip-0097-clean-node-identity-did-hanzo-name.md)), hardware TEE attestation (`LP-5626`), Quasar writer leases ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)), and PoAI epoch commitments existed in separate planes without one canonical Merkle root checkable by stateless light clients (`LP-0510`).
4. **No normative light-verifier role linking constrained hardware to OSS free compute:** Single-board computers and mobile devices need a concrete, store-compliant, stateless verification contract that turns lightweight `QuasarCert` + QoS sampling into `Karma` and `AIVault` subsidies for open-source and free-tier users.

This specification closes those four seams with zero duplication of upstream specs.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Public Open Scope & Normative Dependency Map

Effective December 25, 2026, all four seams below and the full decentralized ZAP-native Quasar Cloud protocol are **public and open**. Implementations MUST compose the authoritative upstream specs below verbatim and MUST NOT fork or restate them:

| Authoritative Spec | Owned Responsibility (Referenced, Not Restated) |
|---|---|
| [HIP-0008](./hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md) | HMM native DEX and compute resource pricing |
| [HIP-0095](./hip-0095-qos-challenge-system.md) | Deterministic QoS challenge generation and cryptographic failure proof |
| [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) | Compute contribution reward principles (emission schedule governed by [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) / [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) |
| [HIP-0097](./hip-0097-clean-node-identity-did-hanzo-name.md) | Clean node identity (`did:hanzo` and `.hanzo` names) |
| [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) | Native binary ZAP transport, zero internal gRPC, `/v1/zap` + `/v1/ws` + `/v1/sse` + `/v1/graphql` + `/v1/mcp`, shared `ZapClient`, HA event bus |
| [HIP-0122](./hip-0122-zip-zap-native-application-server.md), [HIP-0128](./hip-0128-resource-surface-standard.md) | `zip.App` server core, typed handlers, canonical `/v1/<svc>` resource surface |
| [HIP-1163](./hip-1163-x402-pay-per-request.md) | `x402` v2 pay-per-request wire format and settle-once store |
| [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md), [HIP-1475](./hip-1475-opt-in-compute-sharing.md) | Hanzo Mesh placement, mobile app-store compliance, default-off compute sharing, and the 4 explicit pools (`open-research`, `open-source`, `free-network`, `idle-resale`) |
| [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) | A-chain attestation (`lux/poai/record/v2`), strict-PQ warp envelopes, and `0x0300000000000000000000000000000000000000` precompile |
| [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) | Two consensus domains (Local Quasar HA `:9999` / UDS vs. Hanzo L1 `36963`), monotonic fencing epochs, canonical `FIPS 204 ML-DSA-65` receipt (`hanzo-receipt-v1`), durable binary outbox, sign-off invariants, equal-footing operator rule |
| Lux `LP-0200` / `LP-0270` (<https://git.hanzo.ai/luxdao/lps>) | Quasar BFT consensus and post-quantum `QuasarCert` finality |
| Lux `LP-0510` (<https://git.hanzo.ai/luxdao/lps>) | Stateless light client header chain and Merkle proof verification |
| Lux `LP-1050` (<https://git.hanzo.ai/luxdao/lps>) | Post-quantum EVM `0x50` transaction lane and `pqOnlyTimestamp` enforcement |
| Lux `LP-5610`, `LP-5624`, `LP-5626` (<https://git.hanzo.ai/luxdao/lps>) | Confidential compute baseline, hardware attestation verification, `CompositeAttestation.Root()`, and `ConfidentialIOLevel` |

### 2. Seam 1: Typed `zip` ZAP Op → On-Chain Execution & Receipt ABI

Every typed operation registered on `zip.App` ([HIP-0122](./hip-0122-zip-zap-native-application-server.md)) exposes one deterministic ABI binding that links ZAP wire execution to on-chain receipt verification and state transitions.

#### 2.1 Deterministic `SchemaHash [32]byte` on `zip.Op`

At registration time, `zip.Op` MUST compute and freeze an immutable 32-byte schema digest:

```text
SchemaHash = SHA-256(
    "zip/op-schema/v1\x00"
    || u16_le(len(Method))      || UTF8(Method)
    || u16_le(len(Path))        || UTF8(Path)
    || u16_le(len(OperationID)) || UTF8(OperationID)
    || u32_le(len(Layout(In)))  || Layout(In)
    || u32_le(len(Layout(Out))) || Layout(Out)
)
```

Normative encoding rules:

1. **Domain prefix**: Exact 17-byte literal `"zip/op-schema/v1\x00"` (ASCII followed by one `0x00` byte).
2. **`Method`, `Path`, `OperationID`**: `Method` MUST be uppercase ASCII (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `ZAP`); `Path` MUST be the canonical `/v1/<svc>/...` route template ([HIP-0128](./hip-0128-resource-surface-standard.md)) with normalized parameter slots (`{id}`); `OperationID` MUST be unique within the mounted `zip.App`.
3. **`Layout(In)` and `Layout(Out)`**: Deterministic canonical binary descriptors of the input and output type trees (ordered field index, UTF-8 field name, canonical ZAP wire type tag per [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) §3, and nested/fixed-width sizes), independent of host language struct memory padding, JSON key ordering, or reflection map iteration order.
4. **Cross-runtime identity**: Go (`hanzoai/cloud`), Rust (`hanzoai/node`), and TypeScript codecs generated from the same `zip.Op` / `.zap` schema MUST yield byte-identical `SchemaHash` values; any mismatch MUST fail startup registration.

#### 2.2 Read vs. Consensus-Mutating Op Classification

Every `zip.Op` MUST declare exactly one immutable `ExecutionClass`:

| `ExecutionClass` | Permitted Semantics | Pre-Op Gate (§3) | Consensus / Fencing | Receipt Emission (§2.3) |
|---|---|---|---|---|
| `OpRead` | Pure read or snapshot query (no durable state mutation, no escrow debit beyond optional metered read toll) | Optional `Toll` / `x402` read toll; fail-closed if priced | Reads local verified state or `LP-0510` proof; zero consensus write | None unless explicitly marked billable compute |
| `OpConsensusMutating` | Any durable write, workload/inference dispatch, job lease, state transition, or settlement-eligible compute | **Mandatory** fail-closed pre-op ledger gate (§3.1) | Executes under active Quasar fencing epoch ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §1.4) | **Mandatory** single `App.OnResult` PoAI receipt (§2.3) |

A handler declared `OpRead` MUST NOT mutate fenced storage or emit settlement claims; a handler declared `OpConsensusMutating` MUST NOT bypass the pre-op gate or execute when the host lacks a valid Quasar fencing epoch.

#### 2.3 Single `App.OnResult` `ML-DSA-65` PoAI Receipt Emission

`zip.App` MUST provide exactly **one** post-execution receipt hook, `App.OnResult(ctx, op, outcome)`, invoked atomically after every completed `OpConsensusMutating` (or billable inference/compute) call:

1. **Canonical receipt wire format**: `App.OnResult` MUST emit one NIST FIPS 204 `ML-DSA-65` signed PoAI compute receipt conforming byte-for-byte to [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.1 (`version = 1`, `sig_alg = "ml-dsa-65"`, signing domain `"hanzo-receipt-v1:" + payload_sha256`, `ctx = empty`). *(Historical interim `hanzo-receipt-v2:` drafts were consolidated into `hanzo-receipt-v1:` by [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) so Cloud, O11y, `hanzod`, and A-chain enforce one canonical v1 wire format; non-v1 and classical `Ed25519`/`ECDSA` receipts MUST be rejected.)*
2. **Deterministic op binding**: `App.OnResult` MUST bind the receipt's `workload_id` to `op.SchemaHash` and execution telemetry via:
   ```text
   workload_id = "op-" + hex(SHA-256(op.SchemaHash || request_id || op_nonce)[:16])
   ```
   and MUST bind `model_hash` to the executed weight/artifact digest (or `op.SchemaHash` for non-LLM deterministic compute ops).
3. **Single transport & durable outbox**: `App.OnResult` MUST dispatch receipts strictly through the process's single shared `ZapClient` (`MethodNetworkReceiptSubmit = 0x0203`, [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) §3–§4) backed by the `fsync` durable binary outbox ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.5.3). Individual route handlers MUST NOT construct or submit ad-hoc receipts outside `App.OnResult`.

### 3. Seam 2: Pay-As-You-Go Pre-Op Ledger Gate → Live `36963` `0x50` PQ Settlement

#### 3.1 Pre-Op Ledger Gate (`Toll` / `sdk/meter` / `AIJob` Escrow + `x402` PQ Safe)

Before invoking any priced `zip.Op`, the host `zip.App` middleware MUST enforce one fail-closed pre-op payment gate:

1. **Authenticated account / escrow path**: `Toll` and `sdk/meter` reserve a bounded maximum charge (or bind a funded `AIJob` escrow covering `Ceiling * requests` so `fee >= gross` holds unconditionally per [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) against the caller's ledger principal before handler dispatch; unused escrow refunds deterministically in `App.OnResult`.
2. **Pay-per-request `x402` path with PQ Safe support**: Unauthenticated or agent callers MAY satisfy the gate via [HIP-1163](./hip-1163-x402-pay-per-request.md) `x402` v2 on `eip155:36963`. In addition to standard `x402` verification, the `x402` verifier MUST support **ERC-1271 smart-account authorizations validated through `SafeMLDSASigner`** (verifying FIPS 204 `ML-DSA-65` Safe owner signatures via the `0x0000000000000000000000000000000000012202` ML-DSA precompile configured by `"mldsaConfig":{"blockTimestamp":0}`, [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)). Every authorization MUST commit to the `x402` settle-once store before the op runs.
3. **Fail-closed invariant**: Unreachable ledger, insufficient balance/escrow, missing pricing rule, or invalid ERC-1271 / `SafeMLDSASigner` proof MUST return `402 Payment Required` or `503 Service Unavailable` and MUST NEVER execute the op free.

#### 3.2 Direct Bridge to Live Hanzo L1 (`36963`) `0x50` PQ Settlement

Closed epochs from O11y (`EpochCommitment`, [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.3) and A-chain attestations ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) settle directly on Hanzo Network L1 (`eip155:36963` Mainnet / `eip155:36962` Testnet) under four binding rules:

1. **`0x50` PQ transaction lane (`LP-1050`, [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) §2.5)**: All settlement relayers and anchor dispatchers target the canonical cross-client typed **`0x50` post-quantum EVM transaction envelope** (`keccak256` signing digest, FIPS 204 `ML-DSA-65` context `"lux-evm-pq-tx-v1"`, [HIP-0085](./hip-0085-wallet-pq-account-type.md) sender derivation) for `applyAnchor` (`0x0c000000`) and `mint` (`0x07000000`) calls to `0x0300000000000000000000000000000000000000`. *(Open convergence gate: current Go EVM client code emits `0x42`; Go and C++ clients MUST converge onto canonical `0x50` per [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) §2.5 prior to Final multi-client settlement sign-off.)*
2. **4-of-5 `ML-DSA-65` A-chain attestation quorum**: Envelopes submitted to `0x0300…0000` MUST satisfy the strict post-quantum warp profile attested by **at least 4 of 5** (`threshold = 4`, `n = 5`, satisfying $\lfloor 2n/3 \rfloor + 1 \le 4 \le n$) distinct `ML-DSA-65` A-chain attesters pinned in `aiMiningConfig` (or rotated via `applyAttesters` `0x0e000000`, [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)).
3. **`pqOnlyTimestamp: 0` PQ Safe payout rule**: Because `36963` enforces `pqOnlyTimestamp: 0` from genesis (`LP-1050`), every protocol payout recipient (`user`, `provider`, operator settlement vault, and treasury sweep target) MUST be a post-quantum Safe (`SafeMLDSASigner` / `0x50`-authorized smart account) or PQ-native contract. **Bare classical ECDSA EOAs are FORBIDDEN** as settlement payout recipients, attester handoff signers, or vault controllers; admission and settlement contracts MUST reject classical EOA payout targets.
4. **Finalized-block confirmation**: No anchor or `mint` settlement transitions to `confirmed` upon tx-hash broadcast alone; confirmation MUST verify BOTH `receipt.status == 0x1` AND `receipt.blockNumber <= finalizedBlockNumber` on `36963` ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.5.2).

#### 3.3 `lux/standard` Settlement, Staking, and Public-Goods Vault Contracts (`WAI`)

On-chain commercial clearing, operator bonding, and OSS public-goods funding execute through three canonical `lux/standard` (<https://git.hanzo.ai/luxdao/standard>) contracts denominated in **`WAI`** (Wrapped `$AI`):

| Contract | Normative Role & Invariant |
|---|---|
| **`AISettle`** | Clears pay-as-you-go `WAI` `AIJob` / `x402` escrows against verified `EpochCommitment` roots, routes `fee >= gross` burns and provider revenue splits to PQ Safe recipients, and MUST be deployed with **`rewardPerReceipt = 0`** so zero emission occurs outside the `0x0300…0000` epoch-budgeted precompile ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)). |
| **`MinerStakeRegistry`** | Custodies operator `WAI` stake bound to `did:hanzo` ([HIP-0097](./hip-0097-clean-node-identity-did-hanzo-name.md)) and `ML-DSA-65` keys. Enforces **cryptographic fault-proof-only slashing** (conflicting signed v1 receipts/votes, invalid signed Merkle root, or attested [HIP-0095](./hip-0095-qos-challenge-system.md) QoS challenge failure); WAN partitions or transient timeouts MUST NEVER slash ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.5.4). |
| **`AIVault`** | Public-goods OSS treasury pool over `WAI` funded by protocol fee share and the [HIP-1475](./hip-1475-opt-in-compute-sharing.md) 20% OSS allocation; pays PQ-Safe-bound rewards to light-verifiers (§5), repository authors ([HIP-1000](./hip-1000-author-royalty.md)), and subsidized `open-source` / `free-network` compute pools. |

### 4. Seam 3: Global Observable Decentralized Cloud State

#### 4.1 Canonical `GlobalCloudRoot` Anchored on `36963`

At every epoch boundary, the Quasar state aggregator MUST commit one deterministic **Global Cloud State Merkle Root** (`GlobalCloudRoot`) on Hanzo Network L1 (`36963`) via `0x50` PQ transaction, certified by Quasar finality (`LP-0200` / `LP-0270`):

```text
GlobalCloudRoot = SHA3-256(
    "hanzo/cloud-state/v1\x00"
    || u64_be(epoch)
    || NodeRegistryRoot
    || AttestationRoot
    || CapacityLeaseRoot
    || EpochReceiptsRoot
)
```

Each subtree is a canonical sorted-key binary `SHA3-256` Merkle tree (leaf prefix `0x00`, sorted-pair internal prefix `0x01`, odd-leaf promotion matching [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.3):

1. **`NodeRegistryRoot`**: Maps each active `node_id` (`did:hanzo`, [HIP-0097](./hip-0097-clean-node-identity-did-hanzo-name.md)) to `(ml_dsa_65_pubkey_sha256, pq_safe_payout_addr, stake_wei, active_pools_bitmask, status)`.
2. **`AttestationRoot`**: Maps each `node_id` to `(composite_attestation_root, confidential_io_level, quote_issued_unix, quote_expiry_unix)`, where `composite_attestation_root` is the verbatim `LP-5626` `CompositeAttestation.Root()` verified under `LP-5610` / `LP-5624`.
3. **`CapacityLeaseRoot`**: Maps each active node/domain to `(advertised_capacity_digest, pool_allocations_digest, quasar_writer_epoch, lease_expiry_unix)` spanning [HIP-1475](./hip-1475-opt-in-compute-sharing.md) pool capacity and [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §1.3 fenced `WriterLease` epochs.
4. **`EpochReceiptsRoot`**: Commits to `(EpochCommitment.merkle_root, EpochCommitment.records_root, archive_s3_sha256, receipt_count, total_work)` ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.3).

#### 4.2 Hardware Attestation Levels (`LP-5626` `ConfidentialIOLevel`)

`AttestationRoot` MUST classify every node into one of four strictly ordered `ConfidentialIOLevel` tiers (`LP-5626`):

| Ordinal | `ConfidentialIOLevel` | Hardware Root of Trust | Permitted Workload Classes |
|---:|---|---|---|
| `3` | `confidential-tee-io` | Blackwell-class GPU TEE-I/O (encrypted PCIe/DMA) + CPU TEE (`LP-5626`) | Private tenant prompts, sealed weights, regulated multi-tenant workloads, and all lower tiers |
| `2` | `confidential-cc` | Hopper-class Confidential Computing GPU + CPU TEE (`LP-5624`) | Attested confidential GPU inference/compute and all lower tiers |
| `1` | `confidential-cpu` | CPU TEE (Intel TDX / AMD SEV-SNP) without GPU TEE | Confidential CPU control planes, KMS/IAM/agent sandboxes, and `public` workloads |
| `0` | `public` | **`hanzo-vm` ONLY** microVM (`RuntimeClass/vm` -> `handler: hanzo-vm`, pure-Rust `hanzo-container` CRI, [HIP-1146](./hip-1146-sandbox-compute-primitive.md)) or standard host | Public, `open-research`, `open-source`, and `free-network` workloads only |

Schedulers MUST enforce level-monotonic admission: a workload requiring level $L$ MUST reject any node whose anchored `AttestationRoot` leaf has `level < L` or `now > quote_expiry_unix`. Expired quotes automatically downgrade effective eligibility to `public` (`0`) without slashing stake.

#### 4.3 `LP-0510` Stateless Light-Client & Explorer Dual-Timestamp Auditability

1. **Stateless proofs (`LP-0510`)**: Any `LP-0510` stateless light client holding only `QuasarCert` headers (`LP-0270`) MUST be able to verify any node's `ConfidentialIOLevel`, active `WriterLease` epoch, or `hanzo-receipt-v1` inclusion against `GlobalCloudRoot` in $O(\log N)$ hashes with zero full-state storage.
2. **Explorer dual timestamps**: Explorers (`hanzoai/explorer`, `/v1/explorer`) MUST index and display **dual timestamps** on every anchored epoch and settlement record:
   - `execution_time_unix`: UTC execution / epoch-close timestamp committed in the receipt or `EpochCommitment`, and
   - `finalized_l1_time_unix`: UTC block timestamp of the finalized Hanzo Network L1 (`36963`) block containing the confirmed `0x50` anchor or `mint` receipt.

### 5. Seam 4: Pi / Phone Light-Verifier & OSS Free Compute Pool

#### 5.1 Constrained-Device Light-Verifier Profiles

Open, permissionless cloud auditing MUST run on commodity edge hardware without holding full chain or O11y state. Two normative light-verifier profiles are defined:

| Profile | Target Hardware & Runtime | Memory & Execution Envelope | Platform / Store Guardrail |
|---|---|---|---|
| **ARM SBC Light-Verifier** | Raspberry Pi / ARM64 or RISC-V SBC running `luxd --memory-profile=low` (`< 50 MB` light consensus footprint) + `hanzod` light-verifier | **`<= 256 MiB` total RSS** hard ceiling; zero full EVM/O11y state disk requirement | Always-on optional over `/v1/zap` (QUIC WebTransport) or `/v1/ws` ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)) |
| **Foreground Mobile Light-Verifier** | iOS / Android running `hanzod` `Tier0Edge` (`ios-metal` / native mobile) via **`hanzod_ffi`** C/Swift/Kotlin ABI | Bounded foreground heap (`<= 128 MiB` verifier working set); thermal & battery circuit breakers | **Strict [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) §3 & [HIP-1475](./hip-1475-opt-in-compute-sharing.md) §1.4 compliance**: user-initiated foreground or OS-authorized charging/unmetered maintenance only; zero crypto mining, zero covert background relaying |

#### 5.2 Stateless Verification Duties

Light-verifiers connect over a single shared `ZapClient` ([HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)) and perform three stateless checks per sampled epoch:

1. **`QuasarCert` & `GlobalCloudRoot` header check**: Verify the `LP-0270` `QuasarCert` `ML-DSA-65` finality certificate over `GlobalCloudRoot` (`LP-0510`).
2. **PoAI receipt & `SchemaHash` spot-check**: Pull a deterministic VRF/epoch-seeded random sample of `hanzo-receipt-v1` leaves and Merkle inclusion proofs from the S3 epoch archive ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.3); verify each receipt's `ML-DSA-65` signature, `SchemaHash`-bound `workload_id` (§2.3), and inclusion under `EpochReceiptsRoot`.
3. **QoS challenge verification**: Verify deterministic [HIP-0095](./hip-0095-qos-challenge-system.md) challenge responses and `AttestationRoot` quote freshness. On an objective cryptographic mismatch (forged signature, conflicting `(node_id, nonce)`, invalid Merkle proof, or verified QoS failure), the light-verifier submits a signed cryptographic fault proof to `MinerStakeRegistry` (§3.3). Transient network timeouts MUST NEVER emit a fault proof.

#### 5.3 `Karma`, `AIVault` Rewards, and OSS Free Compute Pool Subsidy

1. **Non-transferable `Karma` (`Karma.sol`)**: Every accepted light-verifier attestation and valid fault-proof submission mints non-transferable reputation in `Karma.sol` bound to the verifier's `did:hanzo` ([HIP-0097](./hip-0097-clean-node-identity-did-hanzo-name.md)) and PQ Safe, gating challenge-committee weighting without allowing Sybil vote buying.
2. **`AIVault` public-goods `WAI` rewards**: At epoch close, `AIVault` (§3.3) distributes a governance-bounded share of public-goods `WAI` pro-rata across verified light-verifier attestations directly to each verifier's PQ Safe (never a bare classical EOA).
3. **Direct subsidy of `open-source` and `free-network` pools**: `AIVault` public-goods inflows — combined with voluntary operator contributions under [HIP-1475](./hip-1475-opt-in-compute-sharing.md) — fund metered `AIJob` vouchers redeemable exclusively in the **`open-source`** and **`free-network`** pools, guaranteeing verifiable, zero-surcharge decentralized compute for open-source maintainers, public researchers, and students on equal footing with paid tiers.

## Rationale

- **Bridge HIP, zero duplication:** Each underlying subsystem already has a dedicated, actively tested HIP or LP. Specifying only the four cross-layer seams prevents specification drift and keeps one source of truth per contract.
- **Canonical `SchemaHash` + single `App.OnResult`:** Binding `zip.Op` schemas deterministically at registration and funneling all receipt emission through one hook eliminates per-handler drift, accidental unsigned routes, and Go/Rust/TS wire divergence.
- **`rewardPerReceipt = 0` on `AISettle`** keeps commercial `WAI` clearing separate from mining. [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) proposes amending [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) to divide the `2T` AI cap equally between the Hanzo DAO and fair mining. Any accepted historical credit consumes its original epoch allowance once. Under the proposal the precompile must check `fee >= gross` and the A-chain must enforce the shared limits across destinations.
- **`pqOnlyTimestamp: 0` PQ Safe rule:** Forbidding bare classical EOAs from genesis eliminates harvest-now-decrypt-later and quantum key-recovery risk on protocol treasury, provider, and light-verifier payouts.
- **Stateless `<= 256 MiB` and foreground mobile verifiers:** Anchoring one `GlobalCloudRoot` lets commodity Raspberry Pi boards and store-compliant mobile apps audit cloud honesty and TEE claims in $O(\log N)$ hashes while funding free OSS compute through `AIVault`.

## Security Considerations

- **Schema substitution & receipt spoofing:** Closed by domain-separated `SchemaHash` binding into `workload_id`, mandatory `FIPS 204 ML-DSA-65` `hanzo-receipt-v1` verification in `App.OnResult` and O11y, and rejection of classical or non-v1 receipts ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.5.1).
- **Free-rider / payment bypass on `zip` ops:** Closed by fail-closed pre-op gating (`Toll` / `sdk/meter` / `AIJob` / `x402` ERC-1271 `SafeMLDSASigner`), returning `402` or `503` on any ledger or verification error.
- **Classical key downgrade on `36963`:** Closed by `0x50` PQ transaction enforcement (`LP-1050`), 4-of-5 `ML-DSA-65` A-chain attesters, and `pqOnlyTimestamp: 0` rejecting bare classical EOAs as payout recipients.
- **False TEE claims & silent downgrade:** Closed by committing `LP-5626` `CompositeAttestation.Root()` and `quote_expiry_unix` into `AttestationRoot`, enforcing level-monotonic scheduling, and expiring stale quotes back to `public` (`0`).
- **False slashing under partition:** Closed by `MinerStakeRegistry` accepting only objective cryptographic fault proofs (equivocation, invalid Merkle proof, or verified [HIP-0095](./hip-0095-qos-challenge-system.md) QoS failure) and never slashing on WAN outage or timeout.
- **Mobile store & user safety:** Closed by enforcing [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) §3 foreground/OS-authorized execution, thermal/battery breakers, and zero on-device cryptocurrency mining on `hanzod_ffi` mobile clients.
- **Production payout gate:** Per [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §4.5, live mainnet `$AI` emission payouts and automatic slashing activate only after all end-to-end conformance gates pass.

## Conformance

An implementation conforms to HIP-1502 when it passes all six deterministic gates:

1. **`SchemaHash` cross-runtime parity:** Go, Rust, and TypeScript registries compute byte-identical `SchemaHash [32]byte` for identical `zip.Op` definitions; mutating any field name, type tag, `Method`, `Path`, or `OperationID` changes `SchemaHash`.
2. **Single `App.OnResult` & `hanzo-receipt-v1` enforcement:** Every `OpConsensusMutating` call emits exactly one `FIPS 204 ML-DSA-65` `hanzo-receipt-v1` receipt whose `workload_id` binds `SchemaHash`; classical or unsigned receipts and `OpRead` state mutations are rejected.
3. **Fail-closed pre-op gate & `0x50` PQ Safe settlement:** Unfunded `Toll`/`AIJob` calls and invalid `x402` ERC-1271 `SafeMLDSASigner` proofs fail closed (`402`/`503`); live `36963` settlement submits over `0x50` with 4-of-5 `ML-DSA-65` A-chain attestation, rejects classical EOA payout addresses (`pqOnlyTimestamp: 0`), deploys `AISettle` with `rewardPerReceipt = 0`, and marks settlement `confirmed` only after `status == 0x1` at `blockNumber <= finalizedBlockNumber`.
4. **Global state root & TEE tier monotonicity:** Two independent aggregators produce byte-identical `GlobalCloudRoot`; `LP-0510` light clients verify node `CompositeAttestation.Root()`, `ConfidentialIOLevel`, and receipt inclusion proofs in $O(\log N)$ hashes; schedulers refuse placing a `confidential-tee-io` workload on a `confidential-cc`, `confidential-cpu`, `public`, or expired-quote node; explorer APIs emit both `execution_time_unix` and `finalized_l1_time_unix`.
5. **Constrained light-verifier bounds:** ARM SBC verifier (`luxd --memory-profile=low` + `hanzod`) sustains epoch `QuasarCert` + sampled PoAI/QoS verification under `<= 256 MiB` RSS; mobile `hanzod_ffi` (`Tier0Edge` `ios-metal`) runs strictly foreground/OS-authorized with zero mining and zero covert background relay.
6. **Fault-proof-only slashing & OSS pool subsidy:** `MinerStakeRegistry` slashes strictly on verified cryptographic fault proofs (zero slash on simulated WAN partition); verified light-verifier attestations accrue `Karma` (`Karma.sol`) and route `AIVault` `WAI` payouts to PQ Safes while funding `open-source` and `free-network` compute vouchers.

## Backwards Compatibility

- Purely additive over [HIP-0122](./hip-0122-zip-zap-native-application-server.md), [HIP-1163](./hip-1163-x402-pay-per-request.md), [HIP-1475](./hip-1475-opt-in-compute-sharing.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), and [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md); introduces no new transport endpoints, no competing receipt schema, and no changes to existing `/v1/<svc>` routes.
- Existing classical EOA addresses on non-PQ test environments MUST migrate to `SafeMLDSASigner` PQ Safes before settling on `pqOnlyTimestamp: 0` networks (`eip155:36963`).

## References

- [HIP-0001: AI Coin — Hanzo Network's Native Currency](./hip-0001-ai-coin-hanzos-native-currency.md)
- [HIP-0008: HMM — Hanzo Market Maker Native DEX for AI Compute Resources](./hip-0008-hmm-hanzo-market-maker-native-dex-for-ai-compute-resources.md)
- [HIP-0095: QoS Challenge System](./hip-0095-qos-challenge-system.md)
- [HIP-0096: AI Compute Contribution Rewards](./hip-0096-ai-compute-contribution-rewards.md)
- [HIP-0097: Clean Node Identity (`did:hanzo` / `.hanzo`)](./hip-0097-clean-node-identity-did-hanzo-name.md)
- [HIP-0120: ZAP Native Transport and gRPC Elimination](./hip-0120-zap-native-transport-and-grpc-elimination.md)
- [HIP-0122: `zip` — The ZAP-Native Application Server Core](./hip-0122-zip-zap-native-application-server.md)
- [HIP-0128: Resource Surface Standard](./hip-0128-resource-surface-standard.md)
- [HIP-1000: Author Royalty](./hip-1000-author-royalty.md)
- [HIP-1146: Sandbox — A Lease on Isolated Compute](./hip-1146-sandbox-compute-primitive.md)
- [HIP-1163: `x402` — Pay Per Request](./hip-1163-x402-pay-per-request.md)
- [HIP-1473: Hanzo Mesh — Collective Intelligence Civilization, Universal Decentralized Deployment & DAO Operating Architecture](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md)
- [HIP-1475: Opt-In Compute Sharing — Voluntary Pools, Confidential TEE Tier, and Multi-Chain AI Capture](./hip-1475-opt-in-compute-sharing.md)
- [HIP-1479: Cross-Chain Proof-of-AI Emission and A-Chain Attestation](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)
- [HIP-1482: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)
- [HIP-1484: Joint Multi-Client Protocol Interoperability, VM ABI, and Conformance](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md)
- [HIP-1488: Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)
- [HIP-1491: Zen 8 Neural MoE](./hip-1491-zen8-neural-moe.md)
- [HIP-1501: Unified Binary ZAP Engine with `/v1/zap`, `/v1/ws`, `/v1/sse`, `/v1/graphql`, and `/v1/mcp` Adapters](./hip-1501-unified-binary-zap-transport-and-event-bus.md)
- [HIP-1504: Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified `ReceiptEnvelopeV1`, Universal `hanzod` Roles, and Qualification Matrix](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)
- Lux Proposals (<https://git.hanzo.ai/luxdao/lps>): `LP-0200`, `LP-0270`, `LP-0510`, `LP-1050`, `LP-5610`, `LP-5624`, `LP-5626`
- Lux Standard Contracts (<https://git.hanzo.ai/luxdao/standard>): `AISettle`, `MinerStakeRegistry`, `AIVault`, `Karma.sol`, `SafeMLDSASigner`, `WAI`
- Hanzo Cloud (<https://git.hanzo.ai/hanzoai/cloud>), Hanzo Node (`hanzod` / `hanzod_ffi`, <https://git.hanzo.ai/hanzoai/node>), Hanzo Explorer (<https://git.hanzo.ai/hanzoai/explorer>)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
