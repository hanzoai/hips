---
hip: 1479
title: Cross-Chain Proof-of-AI Emission and A-Chain Attestation
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-12
requires: HIP-0001, HIP-0024, HIP-0096, HIP-0101, HIP-0102
---

# HIP-1479: Cross-Chain Proof-of-AI Emission and A-Chain Attestation

## Abstract

This HIP specifies how `$AI` emitted by Proof of AI under [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) is credited on any EVM chain while one global schedule bounds the total. The Lux A-chain is the single ledger of work and emission: it attests each claim once, to one destination chain, in a post-quantum-signed record. A precompile at `0x0300000000000000000000000000000000000000`, configured per chain and identical on all of them, verifies that record, enforces the era cap and replay protection, and credits balances. Every emission parameter is set by an on-chain DAO vote.

## Motivation

The previous precompile returned a reward and credited nothing. Its reward unit (1 `$AI` per compute-minute with a privacy multiplier) contradicted HIP-0001, and the chain id that scoped replay protection was taken from calldata, outside the signed message. A signed claim could therefore be presented again with any other chain id and mint again, on the same chain or another. No chain could see what the others had minted, so the 2T cap was unenforceable. This HIP removes each of those defects by construction: the claim id is chain-independent, the destination is inside the signed record, and a single ledger orders all emission.

## Specification

The key words MUST, MUST NOT and MAY are used as in RFC 2119. Amounts are `uint256` wei of `$AI`. Integers are big-endian.

### Roles

- **Work verifier**: A-chain validators verify the work evidence (device attestation, quality score) off the EVM path. Chains never re-verify device evidence; they trust only a record carrying A-chain post-quantum finality.
- **A-chain** (`AttestationVMID`, the `aivm` VM): orders claims, enforces the era cap, and signs records.
- **Destination chain**: any EVM chain that registers the precompile and pins the A-chain's identity in its chain config.

### Claim identity

`claimId = SHA3-256("lux/poai/claim/v1" || deviceId || nonce)`. It contains no chain id. The A-chain MUST accept at most one record per `claimId`, ever, and a record names exactly one `destChain`. A claim cannot be redeemed on a second chain because no second record exists, and cannot be redeemed twice on one chain because the chain keeps a spent set keyed by `claimId`.

### Attestation record

A record is 182 bytes, canonical and strict (exact length, version 1, no trailing bytes):

| Field | Bytes | Notes |
| --- | --- | --- |
| `version` | 1 | `0x01` |
| `claimId` | 32 | as above |
| `destChain` | 8 | EVM chain id allowed to credit this claim |
| `user` | 20 | receives the user share |
| `provider` | 20 | receives the provider share |
| `quality` | 1 | 0 to 100 |
| `era` | 4 | era the emission is charged to |
| `gross` | 32 | `Rate * quality / 100`; equals burn + user + provider |
| `cumulativeAfter` | 32 | A-chain era total after this record |
| `paramsEpoch` | 8 | parameter set the amounts were computed under |
| `seq` | 8 | A-chain emission sequence, gapless from 1 |
| `issued` | 8 | unix seconds |
| `expiry` | 8 | unix seconds; `issued + ClaimTTL` |

The reference codec is the `poai` package of `github.com/luxfi/precompile`. `Check` MUST hold for a record against its named parameters: `paramsEpoch` matches, `quality` is within `QualityMin..100`, `gross` equals `Rate * quality / 100` and is nonzero, `gross <= cumulativeAfter <= EraCap(era)`, and `expiry > issued`. The A-chain checks it before signing; every destination chain checks it again before crediting, so a faulty attester set with valid signatures still cannot mint past the schedule.

### Genesis emission anchor

Each chain's genesis emission is fixed on the A-chain before any later mint on that chain is honoured. The anchor is 237 bytes:

| Field | Bytes |
| --- | --- |
| `version` (`0x01`) | 1 |
| `chainId` | 8 |
| `genesisHash` | 32 |
| `stateRoot` | 32 |
| `claimsRoot` | 32 |
| `replayLedgerSha256` | 32 |
| `supplyTableHash` | 32 |
| `eraId` | 4 |
| `cumulativeEmitted` | 32 |

`claimsRoot` is a keccak256 Merkle root with sorted-pair hashing and leaves `keccak256(abi.encodePacked(bytes32 key, uint256 amount))`. The A-chain signs `SHA3-256("lux/poai/anchor/v1" || anchor)`.

- An anchor is admissible when `chainId` is nonzero and `cumulativeEmitted <= EraCap(eraId)`. On acceptance the A-chain adds `cumulativeEmitted` to the global total of `eraId`; the anchor is refused if the sum would exceed the cap. A chain's later mints extend from its anchor.
- Each of mainnet, testnet and devnet has its own independent A-chain ledger. An anchor is valid only on the A-chain of its own network class.
- There is one anchor per `chainId` per A-chain, tracked with a per-`chainId` `generation` counter held in A-chain state, not in the anchor.
- On non-mainnet A-chains, the governed source MAY replace an anchor through `poai.supersedeAnchor`. Superseding re-accounts the era total (subtract the old `cumulativeEmitted`, add the new one, still bounded by the cap), increments `generation`, and voids that chain's earlier records.
- On mainnet, anchors are immutable and `poai.supersedeAnchor` is refused.

The A-chain attests an accepted anchor to the chain with a 52-byte `AnchorAttestation` = `chainId (8) || generation (4) || anchorDigest (32) || seqFloor (8)`. `seqFloor` is the first record `seq` valid under that generation. A chain MUST reject any record whose `seq` is below its stored `seqFloor`, which is how a superseded generation's records are voided on a destination chain.

### Post-quantum attestation

A record, an anchor attestation and a parameter record are each the payload of a `luxfi/warp` `Message` carried in a warp `Envelope` whose source chain is the A-chain. The signed subject is the keccak256 digest `D` over the message, as warp defines it. The chain config sets the warp profile to strict post-quantum. Under that profile a chain MUST refuse an envelope that has no post-quantum lane, and MUST NOT accept the classical BLS lane alone. The post-quantum lanes warp provides are:

1. the Corona Ringtail Module-LWE threshold signature, an O(1) aggregate over `D`, which alone satisfies strict post-quantum; and
2. the ML-DSA-65 (FIPS 204) per-validator attestation set, an O(n) fallback.

The Pulsar threshold ML-DSA lane is reserved and fail-closed in warp today and MUST NOT be relied on until warp enables it. The chain pins, in its config, the A-chain id and the validator-set root or group key against which the lane is verified; the pin changes only by a chain-config upgrade.

### Precompile interface

Address `0x0300000000000000000000000000000000000000`, one implementation, registered on any luxfi EVM by chain config key `aiMiningConfig`. Selectors are the first four bytes of the input, as 32-bit big-endian values.

| Selector | Method | Input | Output |
| --- | --- | --- | --- |
| `0x01000000` | `verifyMLDSA` | length-prefixed pubkey, message, signature | 32-byte boolean |
| `0x07000000` | `mint` | warp envelope bytes | 96 bytes: `burn`, `user`, `provider` |
| `0x09000000` | `claimed` | `bytes32 claimId` | 32-byte boolean |
| `0x0a000000` | `params` | `uint64 epoch`, 0 for current | encoded parameter set |
| `0x0b000000` | `applyParams` | warp envelope bytes | empty |
| `0x0c000000` | `applyAnchor` | warp envelope bytes | empty |
| `0x0d000000` | `eraMinted` | `uint32 era` | 32-byte amount minted on this chain |

`0x02000000` (`calculateReward`), `0x03000000` (`verifyTEE`), `0x04000000` (`isSpent`), `0x05000000` (`markSpent`), `0x06000000` (`computeWorkId`) and `0x08000000` (`verifyAndMintData`) are removed. There is no externally callable mutator of the spent set. No amount, chain id, key, or signature other than the envelope appears in calldata.

`mint` MUST, in this order and all-or-nothing:

1. refuse when called read-only or when the chain's `aiMiningConfig` is disabled or its A-chain pin is unset;
2. verify the envelope under the strict post-quantum profile against the pinned A-chain;
3. decode the payload as a record (strict) and require `destChain` to equal the executing chain id;
4. require `block.timestamp <= expiry`, `seq >= seqFloor`, and that this chain holds an accepted anchor;
5. load the parameters of `paramsEpoch` (stored by `applyParams`) and require `Check` to pass;
6. require `claimId` unspent, then mark it spent;
7. compute `burn`, `user`, `provider` with `Split`, credit the user and provider as the asset mode requires, and add `burn` to the burn counter and `gross` to `eraMinted(era)`.

Errors are distinct and revert the call: `ErrReadOnly`, `ErrNotConfigured`, `ErrBadEnvelope`, `ErrNotStrictPQ`, `ErrWrongChain`, `ErrExpired`, `ErrVoidedGeneration`, `ErrNoAnchor`, `ErrUnknownParams`, `ErrScheduleViolation`, `ErrAlreadyClaimed`.

### Asset modes

The chain config selects one mode and the precompile never mints a host chain's native coin by mistake.

- **`native`**: `$AI` is the chain's native currency (Hanzo, chain 36963). The precompile credits the user and provider with `AddBalance`. This mode MUST NOT be configured on a chain whose native currency is not `$AI`.
- **`erc20`**: the config names the canonical `$AI` ERC-20 on that chain, and the precompile address is its sole minter. The precompile mints the user and provider amounts to that token. It MUST NOT alter native balances.

On chains where `$AI` also arrives by the bridge of [HIP-0101](./hip-0101-hanzo-lux-bridge-protocol-integration.md), emission minted here is counted as emission against the era cap and is excluded from the bridge's locked-versus-minted invariant.

### Global cap and double-mint prevention

The A-chain keeps, per era, `cumulative(era)` and a gapless `seq`. It signs a record only when `cumulative(era) + gross <= EraCap(era)`, and then sets `cumulativeAfter = cumulative(era) + gross`. Anchors add to the same total. Therefore the sum of every `gross` across every chain and every era is bounded by the sum of the era caps, which is below 1T, and total supply is below 2T.

Double minting is closed by three independent controls: one record per `claimId` on the A-chain, one `destChain` inside the signed record, and a per-chain spent set. Their failure is independent: a destination chain with a corrupt spent set can overpay only records addressed to it; a faulty attester set is still bounded by `Check` and the chain's `eraMinted`.

Era boundaries are decided by the A-chain from its own block time. Era `k+1` begins when the `EraSeconds` snapshotted at the start of era `k` have elapsed. A change to `EraSeconds` takes effect from the next era to begin, so a vote cannot move an era boundary that has already been fixed.

### Governance

Every parameter of the table in HIP-0001 other than the constitutional ones is set by an on-chain DAO vote:

1. A proposal changes the parameter set in the governance parameters contract; the vote uses the Lux or Hanzo governor with a timelock. No parameter has an owner key or an operator override.
2. After the timelock, the contract emits the new set with the next `epoch`. The A-chain imports it through the governance bridge (`AIGovernanceBridge`) and validates it against the bounds in HIP-0001. A set outside the bounds is ignored, whatever the vote result.
3. The A-chain signs a parameter record `epoch || rate || qualityMin || userBps || providerBps || burnBps || eraSeconds || claimTTL || genesisStart` as a warp message. Each chain applies it with `applyParams`; epochs MUST strictly increase.
4. Every record names the `paramsEpoch` it was computed under, so amounts are reproducible and a late-applied epoch cannot reprice earlier records.

Genesis state of every network carries the HIP-0001 defaults as epoch 1. The constitutional parameters (2T supply, 1T pool, era formula) are code constants, not state, and no vote can reach them.

### Conformance

An implementation conforms when it reproduces the test vectors of the reference `poai` package, including record and anchor round trips, era cap sums, and the split of 0.01 `$AI` at quality 100 into burn 0.001, user 0.0063 and provider 0.0027.

## Rationale

Binding the destination chain inside the signed record, rather than passing it in calldata, is the repair for the replay defect. A single A-chain ledger is chosen over per-chain budgets because a per-chain split of the era cap would strand emission on idle chains and would still need a coordinator to rebalance. Chains verify only the finalized record and never device evidence, so heavy work verification happens once, not on every chain.

## Security Considerations

**Threat model.** The adversary may submit arbitrary calldata on every chain, replay any observed envelope, control a minority of A-chain validators, control a governance voting majority for a bounded period, and run many identities.

**Double mint.** Closed as above. Residual: a bug in the A-chain's one-record-per-claim index re-opens it up to the era cap, which still holds because `cumulative` is a single counter updated in the same transaction as the index.

**Replay.** Envelopes are not bound to a transaction, so replay of the same `mint` is stopped by the spent set, and replay on another chain by `destChain`. Parameter and anchor envelopes are idempotent or refused by their strictly increasing `epoch` and `generation`.

**Forged attestation.** Requires forging the Corona threshold or a quorum of ML-DSA-65 signatures, or compromising a pinned validator-set root. Strict post-quantum refuses classical-only forgery. Residual: if the A-chain's validator threshold is captured, the attacker can mint anything `Check` allows, bounded by the era cap and by `eraMinted`, but cannot exceed the cap. A destination chain should additionally rate-limit per-block mint in its config; this HIP does not mandate it.

**Governance capture.** Bounds make the damaging moves inexpressible: `Rate` at most 1 `$AI` and at least 0.001, burn at most 50%, era length 1 to 8 years and forward-only, claim lifetime 1 hour to 30 days, split summing to 100%. A captured vote can still raise `Rate` a thousandfold within an era or lower `QualityMin` to 0, which drains the era cap faster, and can set `Rate` low to starve providers. The timelock is the defence; the supply cap holds regardless. Residual risk is faster early emission, not over-emission.

**Quality-score gaming.** `quality` is chosen by the work verifiers, so a colluding user and provider can farm a high score. Controls: the A-chain validates evidence, `QualityMin`, a fixed `Rate` per request, and the cap. They do not prevent wash requests between colluding identities that pay for compute they run themselves; the cost of inference is the only economic barrier. This is the principal residual risk and is not eliminated by this HIP.

**Era-edge.** A claim is charged to the era in its record. Redemption after the era ends is valid until `expiry`, and does not change `cumulativeAfter`, so late redemption cannot overrun a later era.

**Unrecoverable states.** Superseding anchors is refused on mainnet. A wrong mainnet anchor cannot be corrected except by a new HIP and a coordinated upgrade.

## Backwards Compatibility

None. The selectors and reward unit of the earlier precompile are removed and nothing else is accepted in their place. The stated emission in HIP-0096 is superseded by HIP-0001.

## Reference Implementation

`github.com/luxfi/precompile`: package `poai` (values and codecs), package `ai` (the precompile). `github.com/luxfi/chains/aivm`: the A-chain ledger. `github.com/luxfi/warp`: envelope and verification.

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
