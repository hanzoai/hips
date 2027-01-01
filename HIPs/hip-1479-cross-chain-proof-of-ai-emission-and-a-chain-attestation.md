---
hip: 1479
title: Cross-Chain Proof-of-AI Emission and A-Chain Attestation
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-12
updated: 2026-12-28
requires: HIP-0001, HIP-0024, HIP-0096, HIP-0101, HIP-0102
---

# HIP-1479: Cross-Chain Proof-of-AI Emission and A-Chain Attestation

## Abstract

This draft proposes an amendment to the allocation in [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md). It would retain the `2,000,000,000,000 $AI` ceiling and reserve `1,000,000,000,000 $AI` for the Hanzo DAO and `1,000,000,000,000 $AI` for fair mining through Proof of AI (PoAI). All destinations would draw from the same mining allowance.

> **Activation requires a separate decision.** This draft does not change the Final allocation, authorize issuance or establish a live balance. An approved protocol release and independent reconciliation are required before activating either the new schedule or settlement under it.

The A-chain orders claims globally and attests each payout to one destination. The receiving precompile must verify the record, budget and replay controls before crediting it. These requirements govern AI, including AI on another chain. They grant no authority over native LUX or ZOO supply.

## Motivation

The previous precompile returned a reward and credited nothing. Its reward unit (1 `$AI` per compute-minute with a privacy multiplier) contradicted HIP-0001, and the chain id that scoped replay protection was taken from calldata, outside the signed message. A signed claim could therefore be presented again with any other chain id and mint again, on the same chain or another. No chain could see what the others had minted, so the cap was unenforceable. This HIP removes each of those defects by construction: the claim id is chain-independent, the destination is inside the signed record, and a single ledger orders all emission.

## Specification

The key words MUST, MUST NOT and MAY are used as in RFC 2119. Amounts are `uint256` wei of `$AI`. Integers are big-endian.

### Proposed allocation amendment to HIP-0001

The amendment concerns only the AI coin on Hanzo Network. It would keep the DAO principal unchanged and add the 100B AI company allocation in HIP-0001 to the lifetime mining budget. The table compares protocol limits. Actual balances require independent verification.

| Rule | Final HIP-0001 | Draft HIP-1479 |
| --- | ---: | ---: |
| Hanzo DAO | 1T AI | 1T AI |
| Separate creator or company allocation | 100B AI | 0 AI |
| Fair mining, including accepted replay | 900B AI | 1T AI |
| Total ceiling | 2T AI | 2T AI |
| First mining era, included in fair mining | 450B AI | 500B AI |

One AI equals `10^18` wei. In wei, let `D` be DAO principal counted once, including locked principal, `R` accepted historical credits and `P` later mining credits. Enforce `D <= 10^30`, `R + P <= 10^30` and `D + R + P <= 2 * 10^30`. Reserve capacity for outstanding signed claims before authorizing more. Count each reservation once when reconciling its settlement. No other issuance budget exists under this amendment.

Releasing a vested balance, moving funds between custodians, wrapping AI, burning fees or leaving an award unclaimed MUST NOT create new allowance. A payment for a service transfers existing funds. An invoice alone cannot justify mining credit. The same fee unit cannot fund a grant and count toward a required burn.

#### DAO vesting

Under the proposed rules the DAO would control its own treasury through its Governor and Timelock. A vesting release changes the amount available to spend. A grant requires separate authorization. Stewardship under [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) gives no automatic claim on DAO principal.

The proposed `VEST_100Y` schedule uses `Curve.HALVING_4Y_ANNUAL_STEP`. A four-year interval spans `126,230,400` seconds. The first interval releases 500B AI, and each successive interval schedules half the prior interval's amount. Within an interval, the four annual weights in basis points are `3182, 2676, 2250, 1892`, which sum to 10,000. At the 100-year endpoint, the residual principal vests. This final release applies exclusively to the DAO budget.

| Elapsed time from vesting start | Share of DAO principal released | Cumulative AI available to the DAO |
| --- | ---: | ---: |
| 1 year | 15.91% | 159.1B |
| 2 years | 29.29% | 292.9B |
| 3 years | 40.54% | 405.4B |
| 4 years | 50% | 500B |
| 8 years | 75% | 750B |
| 12 years | 87.5% | 875B |
| 100 years | 100% | 1T |

### Roles

- **Work verifier**: A-chain validators verify the work evidence (device attestation, quality score) off the EVM path. Chains never re-verify device evidence; they trust only a record carrying A-chain post-quantum finality.
- **A-chain** (`AttestationVMID`, the `aivm` VM): orders claims, enforces the era cap, and signs records.
- **Destination chain**: any EVM chain that registers the precompile and pins the A-chain's identity in its chain config.

### Claim identity

`claimId = SHA3-256("lux/poai/claim/v1" || deviceId || nonce)`. It contains no chain id. The A-chain MUST accept at most one record per `claimId`, ever, and a record names exactly one `destChain`. A claim cannot be redeemed on a second chain because no second record exists, and cannot be redeemed twice on one chain because the chain keeps a spent set keyed by `claimId`.

### Epochs and the attestation record

Compute the proposed budgets in integer wei. Set `M = 10^30` wei of AI, `EraCap(k) = floor(M / 2^(k+1))` and `EpochBudget = floor(EraCap(k) / EraEpochs)`. The A-chain MUST close the epoch and total its eligible work before signing a payout. Exclude claims with `quality < QualityMin`. Use full-precision intermediates. Zero verified work means zero payout. Unpaid budget expires, including integer division remainders.

`payout = min(EpochBudget * work / epochWork, Ceiling * requests)`, rounded down, where `work = requests * quality`.

A record is 274 bytes, canonical and strict (exact length, version 2, no trailing bytes), signed under the domain `lux/poai/record/v2`, all integers big-endian:

| Field | Bytes | Notes |
| --- | --- | --- |
| `version` | 1 | `0x02` |
| `claimId` | 32 | as above |
| `destChain` | 8 | EVM chain id (equal to the network id) allowed to credit this claim |
| `user` | 20 | receives the user share |
| `provider` | 20 | receives the provider share |
| `quality` | 1 | 0 to 100 |
| `requests` | 4 | at least 1 |
| `era` | 4 | era this emission is charged to |
| `epoch` | 4 | epoch within the era |
| `eraEpochs` | 4 | epochs in this era, fixed when the era began |
| `work` | 8 | `requests * quality` |
| `epochWork` | 8 | total verified work of the epoch |
| `epochBudget` | 32 | `floor(EraCap(era) / eraEpochs)` |
| `gross` | 32 | the payout; equals `user + provider` |
| `fee` | 32 | `$AI` the A-chain burned for this claim's requests; at least `gross` |
| `cumulativeAfter` | 32 | epoch total emitted after this record, on the A-chain |
| `paramsEpoch` | 8 | parameter set the amounts were computed under |
| `seq` | 8 | A-chain emission sequence, gapless from 1 |
| `issued` | 8 | unix seconds |
| `expiry` | 8 | unix seconds; `issued + ClaimTTL` |

The reference codec is the `poai` package of `factory.hanzo.ai/luxdao/precompile`; its test vectors govern. `Check` MUST hold for a record against its named parameters: `paramsEpoch` matches; `quality` is within `QualityMin..100`; `requests` is at least 1; `epoch < eraEpochs` and `eraEpochs` is within 1 to 4096; `work` equals `requests * quality`, is nonzero and at most `epochWork`; `epochBudget` equals the recomputed budget; `gross` equals the payout formula and is nonzero; `gross <= cumulativeAfter <= epochBudget`; `fee >= gross` (`poai.ErrFee`, which `mint` returns under its own name); and `expiry > issued`. The A-chain checks it before signing; every destination chain checks it again before crediting, so a faulty attester set with valid signatures still cannot mint past an epoch budget, the per-request ceiling, or a pro-rata share.

The destination credits `user = floor(gross * UserBps / 10000)` and `provider = gross - user`. The proposed default uses `UserBps = 7000` and `ProviderBps = 3000`. The separate fee burn leaves this split unchanged.

### Attestation of a record

A record is signed only after M distinct attester operators, of N, sign the same tuple. The A-chain refuses a record with fewer than M distinct operators over an identical tuple. The `user`, `provider` and `requests` of a record are derived from the settled task on the A-chain, never taken from the attester payload, so an attester cannot choose a recipient or inflate a request count.

### Chain configuration

The chain config (`aiMiningConfig`) pins the A-chain id, the signer set (1 to 31 distinct ML-DSA-65 keys, with a threshold from `floor(2n/3)+1` to `n`; a duplicate key is refused), a Corona group key, or both, the asset mode, and `genesisStart`. It carries an optional `params`: the 74-byte epoch-1 parameter record in hex, which MUST be epoch 1 and within the bounds, and consistent with the config's `genesisStart`. A chain that mints `$AI` under this HIP MUST carry the full configuration.

### Era epoch counts

An era's epoch count is that of the parameters the chain had applied when the era began, so it is fixed once the era starts and `EpochBudget` is reproducible. A record naming another count for its era is refused (`ErrScheduleViolation`). See the clock rule under `mint`.

### Parameter record

A parameter record is 74 bytes: `version (1) || epoch (8) || ceiling (32) || qualityMin (1) || userBps (2) || providerBps (2) || eraSeconds (8) || eraEpochs (4) || claimTTL (8) || genesisStart (8)`. It carries only the HIP-0001 emission parameters. The fee-burn share and the DAO fee share live in the fee contracts, not here.

### Genesis emission anchor

Each chain's genesis emission, the replay supply, is fixed on the A-chain before any later mint on that chain is honoured. The anchor is 209 bytes:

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
| `replayEpochs` | 4 |
| `cumulativeEmitted` | 32 |

`claimsRoot` is a keccak256 Merkle root with sorted-pair hashing and leaves `keccak256(abi.encodePacked(bytes32 key, uint256 amount))`. It is the verification root of the replay ledger: it lets anyone check the ledger against the anchor, and no chain credits against it. The A-chain signs `SHA3-256("lux/poai/anchor/v1" || anchor)`.

The two ledger commitments are SHA-256 digests of exact bytes, so anyone holding the published ledger can recompute them:

- `replayLedgerSha256` = `SHA-256` of the replay ledger's `SHA256SUMS` file, byte for byte. That file lists the `SHA-256` of every ledger file (the per-account claims, the per-epoch attestations, the genesis fragment and the summary), so one digest commits the whole ledger.
- `supplyTableHash` = `SHA-256` of the chain's genesis supply table serialized as canonical JSON: object keys sorted, no insignificant whitespace (separators `,` and `:`), UTF-8, every amount a decimal string in wei. The table is the one the genesis builder records for that network: `hardCapWei`, `genesisSupplyWei`, `testOnlyWei`, `replayMintedWei`, `remainingMineableWei`, the era-0 cap and usage, `claimsRoot`, `epochsRoot`, `genesisEmissionRoot`, `replayEpochs`, and the Proof-of-AI configuration it pins.

- An anchor is admissible when `chainId` is nonzero, `replayEpochs` is at most the era's epoch count, and `cumulativeEmitted <= replayEpochs * EpochBudget(eraId)`. The replay is the emission of epochs `0..replayEpochs-1` of `eraId`, back-dated from `GenesisStart`. It consumes those epochs' budgets and is never charged on top of them; replay summed over all chains is bounded by `replayEpochs * EpochBudget(eraId)`. Era accounting is derived from per-epoch totals, each epoch counted once, so the epoch budgets still sum to at most `EraCap` and later epochs stay fully issuable. A chain's later mints extend from its anchor.
- Each of mainnet, testnet and devnet has its own independent A-chain ledger, and operations signed for the A-chain use the network id, which equals the chain id (Hanzo mainnet 36963, testnet 36962). An anchor is valid only on the A-chain of its own network class.
- There is one anchor per `chainId` per A-chain, tracked with a per-`chainId` `generation` counter held in A-chain state, not in the anchor.
- On non-mainnet A-chains, the governed source MAY replace an anchor through `poai.supersedeAnchor`. Superseding re-accounts the era total (subtract the old `cumulativeEmitted`, add the new one, still bounded by the cap), increments `generation`, and voids that chain's earlier records.
- On mainnet, anchors are immutable and `poai.supersedeAnchor` is refused.

The A-chain attests an accepted anchor to the chain with a 124-byte `AnchorAttestation` = `chainId (8) || generation (4) || anchorDigest (32) || seqFloor (8) || era (4) || replayEpochs (4) || claimsRoot (32) || cumulative (32)`, big-endian, fixed width. `seqFloor` is the first record `seq` valid under that generation. A chain MUST reject any record whose `seq` is below its stored `seqFloor`, which is how a superseded generation's records are voided on a destination chain. A chain also refuses `mint` for a record with `era` equal to the attestation's `era` and `epoch < replayEpochs` (`ErrScheduleViolation`), because those epochs are the replay. `applyAnchor` refuses an attestation with a smaller `replayEpochs` within the same era (`ErrVoidedGeneration`). The chain stores the attested era and replay count in the state slots `anchor.era` and `anchor.replay`.

### Hanzo supply invariant and historical work

The A-chain MUST enforce the proposed lifetime, era and epoch ceilings across all destinations. The mining era ceilings start at `500B $AI`, `250B` and `125B`. A corporate custody address confers no allocation. Hanzo Industries, Inc. must meet the same verification and payout rules as independent providers.

**Epoch origin.** `Params.GenesisStart` determines the beginning of era 0. With the proposed `EraSeconds = 126230400` and `EraEpochs = 1461`, epoch `e` begins at `GenesisStart + e * 86400`. Obtain the adopted origin from the signed network configuration.

**Historical claims.** A back-dated claim requires the same evidence as a live claim. The anchor's `cumulativeEmitted` must equal the accepted historical payouts. Apply these rules before crediting a historical balance.

1. Before the anchor for a `chainId` exists, the A-chain accepts back-dated epoch attestations for epochs of era 0 that closed before genesis. Each epoch is accepted exactly once, in increasing epoch order from epoch 0, with no gaps.
2. Each back-dated epoch obeys the same budget, pro-rata and ceiling rules as a live epoch, and is charged to era 0.
3. Once the anchor exists, back-dated attestation for that `chainId` is rejected.
4. The anchor is refused unless `cumulativeEmitted` equals the sum of the accepted back-dated payouts exactly and `replayEpochs` equals the number of accepted back-dated epochs. The `claimsRoot` commits the replay ledger and `replayLedgerSha256` the ledger of claim ids.
5. The claim ids of back-dated work are spent from genesis: the destination chain records them as claimed, so they are not redeemable through `mint`. Their value enters supply exactly once, credited in genesis state (see Genesis credit of the replay below), and no other path credits it.
6. Back-dated payouts are charged to era 0 once, through the anchor, and not again as live emission.

The first accepted anchor for a chain pins `era`, `replayEpochs`, `claimsRoot` and `cumulative`: a later generation MUST repeat all four and moves only `seqFloor` and the digest (`ErrVoidedGeneration` otherwise), so it cannot widen the replay over epochs already minted live, swap the verification root, or raise the replay total. The first anchor also requires `era` to be at most 63, `replayEpochs` to be at most the era's epoch count, the last replayed epoch to have ended by the clock rule (`poai.ErrAnchor`), and `cumulative` to be at most `ReplayRoom(era, eraEpochs, replayEpochs)` = `replayEpochs * EpochBudget(era)`.

**Residual.** The anchor commits a count (`replayEpochs`) and a total (`cumulative`), not per-epoch cumulatives. A chain bounds the replay total by `replayEpochs * EpochBudget(era)`, but trusts the A-chain that the ledger behind the `claimsRoot` is a true replay.

### A-chain network identity

Every signed emission operation is bound to the A-chain's own network id, which equals its chain id. Anchors carry the sovereign chain id of the chain they anchor. An A-chain whose network id is 36963 (Hanzo mainnet) therefore operates unchanged. An operation signed for one network id MUST be refused by an A-chain with another.

### Implementation notes

1. The anchor `cumulativeEmitted` is the emission of the replayed epochs and is bounded by `replayEpochs * EpochBudget(eraId)`; era totals are derived from per-epoch totals.
2. Replayed epochs use the original era-0 budgets. An anchor consumes those epochs once. For `N` epochs the total available budget is `N * floor(EraCap(0) / N) <= EraCap(0)`. With `r` replayed epochs, at most `(N - r) * EpochBudget(0)` remains for new work. The unused portions of historical epochs cannot be paid later.
3. A supersede (`supersedeAnchor`, non-mainnet only) cannot change genesis supply.
4. The A-chain RPC set is served under `/v1/chain/<A-chain>`:
   - reads under `/poai/`: `getParams`, `getEra`, `getAnchor`, `getRecord`, `getNonce`;
   - writes: `submitAnchor`, `supersedeAnchor`, `updateParams`, `attest`, `issue`, `allowChain`, `setRole`.

### Post-quantum attestation

A record, an anchor attestation and a parameter record are each the payload of a `luxdao/warp` `Message` carried in a warp `Envelope` whose source chain is the A-chain. The signed subject is the keccak256 digest `D` over the message, as warp defines it. The chain config sets the warp profile to strict post-quantum. Under that profile a chain MUST refuse an envelope that has no post-quantum lane, and MUST NOT accept the classical BLS lane alone. The post-quantum lanes warp provides are:

1. the Corona Ringtail Module-LWE threshold signature, an O(1) aggregate over `D`, which alone satisfies strict post-quantum; and
2. the ML-DSA-65 (FIPS 204) per-validator attestation set, an O(n) fallback.

The Pulsar threshold ML-DSA lane is reserved and fail-closed in warp today and MUST NOT be relied on until warp enables it. The chain pins, in its config, the A-chain id and the validator-set root or group key against which the lane is verified; the pin changes only by a chain-config upgrade.

### Precompile interface

Address `0x0300000000000000000000000000000000000000`, one implementation, registered on any luxdao EVM by chain config key `aiMiningConfig`. Selectors are the first four bytes of the input, as 32-bit big-endian values.

| Selector | Method | Input | Output |
| --- | --- | --- | --- |
| `0x01000000` | `verifyMLDSA` | length-prefixed pubkey, message, signature | 32-byte boolean |
| `0x07000000` | `mint` | warp envelope bytes | 64 bytes: `user`, `provider` |
| `0x09000000` | `claimed` | `bytes32 claimId` | 32-byte boolean |
| `0x0a000000` | `params` | `uint64 epoch`, 0 for current | encoded parameter set |
| `0x0b000000` | `applyParams` | warp envelope bytes | empty |
| `0x0c000000` | `applyAnchor` | warp envelope bytes | empty |
| `0x0d000000` | `eraMinted` | `uint32 era` | 32-byte amount minted on this chain in that era |
| `0x0e000000` | `applyAttesters` | warp envelope bytes carrying an `AttesterHandoff` | empty |
| `0x0f000000` | `claimReplay` | any | always reverts with `ErrReplayInGenesis`; credits nothing |

`0x02000000` (`calculateReward`), `0x03000000` (`verifyTEE`), `0x04000000` (`isSpent`), `0x05000000` (`markSpent`), `0x06000000` (`computeWorkId`) and `0x08000000` (`verifyAndMintData`) are removed. There is no externally callable mutator of the spent set. No amount, chain id, key, or signature other than the envelope appears in calldata.

`mint` MUST, in this order and all-or-nothing:

1. refuse when called read-only or when the chain's `aiMiningConfig` is disabled or its A-chain pin is unset (`Config.Verify` refuses a configuration that disables the module once enabled);
2. verify the envelope under the strict post-quantum profile against the pinned A-chain;
3. decode the payload as a record (strict) and require `destChain` to equal the executing chain id;
4. require `block.timestamp <= expiry`, `block.timestamp >= EarliestEpochEnd(era, epoch)`, `seq >= seqFloor`, and that this chain holds an accepted anchor. `EarliestEpochEnd` is a lower bound on when the epoch can have closed. The chain keeps each applied parameter set with the block time it applied it. Era 0 starts at `GenesisStart`; era `j+1` starts when era `j` ends; era `j` runs the `eraSeconds` and `eraEpochs` of the set in force at its start. A set applied later takes effect from the next era to begin, and cannot reach back into a running era. An epoch `e` of an era of length `L` and `n` epochs ends no earlier than `start + (e+1) * L / n`, and a record naming another `n` is refused. A mint for an era above 63 is refused. The rule is only a lower bound, and does not prove the epoch closed;
5. load the parameters of `paramsEpoch` (stored by `applyParams`) and require `Check` to pass;
6. require `claimId` unspent, then mark it spent;
7. compute `user` and `provider` with `Split`, credit them as the asset mode requires, and add `gross` to `eraMinted(era)`.

The fee clause is the destination's whole fee rule: the chain checks only the signed `fee`, never a burn. The burn itself is an A-chain task-ledger entry keyed by `claimId`.

Errors are distinct and revert the call: `ErrReadOnly`, `ErrNotConfigured`, `ErrBadEnvelope`, `ErrNotStrictPQ`, `ErrWrongChain`, `ErrExpired`, `ErrVoidedGeneration`, `ErrNoAnchor`, `ErrUnknownParams`, `ErrScheduleViolation`, `ErrAlreadyClaimed`, `ErrGeneration`, `ErrHandoff`.

### Attester handoff

The module cannot be disabled: `Config.Verify` refuses `upgrade.disable`, because disabling wipes the replay state (spent set, anchor and era slots) and would let every unexpired record be minted again. The A-chain signer set is rotated by handoff instead.

`applyAttesters(envelope)` installs the next ML-DSA-65 signer set. The envelope is signed by the current generation `g`'s set and carries an `AttesterHandoff`, big-endian:

`version (1) = 1 || chainId (8) || generation (8) = g+1 || threshold (4) || keyEra (8) || n (2) || coronaLen (4) || n x ML-DSA-65 key (1952) || coronaKey (coronaLen)`

Total length is `35 + 1952 n + coronaLen`, at least 1024 bytes, so a handoff never shares a length with a fixed-size payload. Rules: `1 <= n <= 31`; keys distinct and each 1952 bytes; `floor(2n/3)+1 <= threshold <= n`; `coronaLen` is 0 (the Corona group key is never rotated by handoff, and the field is reserved on the wire); `generation` is exactly the current one plus one; `chainId` equals the chain's. Errors: `ErrGeneration` (wrong generation), `ErrHandoff` (malformed or invalid). Gas is 4,000,000. A rotation can neither skip a generation nor be replayed.

### Asset modes

The chain config selects one mode and the precompile never mints a host chain's native coin by mistake.

- **`native`**: `$AI` is the chain's native currency (Hanzo, chain 36963). The precompile credits the user and provider with `AddBalance`. This mode MUST NOT be configured on a chain whose native currency is not `$AI`.
- **`erc20`**: the config names the canonical `$AI` ERC-20 on that chain, and the precompile address is its sole minter. The precompile mints the user and provider amounts to that token. It MUST NOT alter native balances. `balanceSlot` MUST differ from `supplySlot`, and each credit emits `Transfer(0x0, to, amount)` from the token so indexers see the mint.

On chains where `$AI` also arrives by the bridge of [HIP-0101](./hip-0101-hanzo-lux-bridge-protocol-integration.md), emission minted here is counted as emission against the era cap and is excluded from the bridge's locked-versus-minted invariant.

### Global cap and double-mint prevention

The A-chain keeps a single epoch ledger across destinations, including accepted replay once, and a gapless `seq`. It MUST refuse any record that would exceed the epoch budget, era cap or mining budget, or consume an epoch already covered by the replay anchor. A local destination counter alone cannot establish the global limit. All destination receipts must reconcile to unique finalized ledger records.

Double minting is closed by three independent controls: one record per `claimId` on the A-chain, one `destChain` inside the signed record, and a per-chain spent set. Their failure is independent: a destination chain with a corrupt spent set can overpay only records addressed to it; a faulty attester set is still bounded by `Check` and the chain's `eraMinted`.

Era and epoch boundaries are decided by the A-chain from its own block time. Era `k+1` begins when the `EraSeconds` snapshotted at the start of era `k` have elapsed, with the `EraEpochs` snapshotted at the same time. A change to either takes effect from the next era to begin, so a vote cannot move a boundary or a budget that has already been fixed.

### Governance

The Hanzo DAO governs adjustable AI parameters through `NetworkParamsV1` and bridges the approved values for PoAI emission records.

1. A proposal schedules the next parameter set in `NetworkParamsV1` (and mirrors emission fields in `PoAIParams`); the vote uses the Governor and Timelock, with voting power defined by [HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) (`veSI`, including 4-year rolling locks created via `AutoVeLockFactory` and `LinearVestingVaultV1.releaseAndAutoStake`). The Timelock is the only writer. `NetworkParamsV1` enforces a mandatory `ACTIVATION_DELAY = 1 days`, optional `Guardian` veto prior to activation, and permissionless `activate()`.
2. On activation, `NetworkParamsV1` emits indexed `ParamsActivated` events read by `hanzod` validators, `lux-bridge`, `explorer`, and Thinking Nodes ([HIP-0113](./hip-0113-cognitive-sidecar-and-hanzo-engine-provider-runtime.md)), while the A-chain imports the emission subset through `AIGovernanceBridge` and validates it against the bounds in HIP-0001. A set outside the bounds is rejected regardless of vote outcome.
3. The A-chain signs the 74-byte parameter record as a warp message. Each chain applies it with `applyParams`. Parameter epochs step by exactly +1, and the A-chain can sign every historic epoch, so a chain that missed one catches up in order.
4. Every record names the `paramsEpoch` it was computed under, so amounts are reproducible and a late-applied epoch cannot reprice earlier records.

An ordinary parameter vote cannot move value between the two Hanzo budgets, create another allocation or change the halving formula. Before adoption, reconcile the Hanzo preset, precompile, ledger, existing balances, reservations and all outstanding signed credits. Hold issuance on any unresolved mismatch. Lux and Zoo govern their own native assets separately.

### Reference calculation

The following Rust example computes the mining ceilings only. It uses the same units as the A-chain. An implementation must additionally check receipts, cumulative spends and finality before awarding any credit.

```rust
const WEI_PER_AI: u128 = 1_000_000_000_000_000_000;
const DAO: u128 = 1_000_000_000_000 * WEI_PER_AI;
const MINING: u128 = 1_000_000_000_000 * WEI_PER_AI;
const CAP: u128 = 2_000_000_000_000 * WEI_PER_AI;
const _: () = assert!(DAO + MINING == CAP);

fn budgets(era: u32, epochs: u32) -> Option<(u128, u128)> {
    if !(1..=4096).contains(&epochs) {
        return None;
    }
    let cap = (MINING / 2).checked_shr(era).unwrap_or(0);
    Some((cap, cap / u128::from(epochs)))
}
```

An implementation MUST reproduce the following values. The last two rows illustrate the difference between a positive era cap and a spendable per-epoch budget.

| Era | Cap in wei | Per-epoch ceiling in wei with 1,461 epochs |
| ---: | ---: | ---: |
| 0 | `500000000000000000000000000000` | `342231348391512662559890485` |
| 1 | `250000000000000000000000000000` | `171115674195756331279945242` |
| 88 | `1615` | `1` |
| 89 | `807` | `0` |

The sum of the integer era caps is `10^30 - 37` wei. For any nonnegative integer `M`, each set bit of value `2^j` contributes `2^j - 1` to the sum of its positive right shifts. Here `10^30` has 37 set bits. With a constant 1,461 epochs per era, the sum of the spendable epoch budgets is lower still, at `10^30 - 67,114` wei. This is a ceiling before work and fee checks. No terminal mining payout releases the difference.

### Conformance

For record compatibility, the reference suite is the set of 49 vectors in `poai/testdata/vectors.json` at `luxdao/precompile` v0.19.35, commit `aae002e8` (SHA-256 `584cd458675f44c3a21dc51d489fd5fa56112317972886e8e79e5a783c2f83c2`). Historical vectors alone cannot establish the supply change. Implementations MUST also reproduce the proposed era and epoch budgets above, refuse stale parameter sets and duplicates, reconcile replay against the same budget, and check the pro-rata ceiling and the default 70/30 split with the provider taking the remainder.

### Replay credit and the task fee

`claimReplay` (`0x0f000000`) is retired: it always reverts with `ErrReplayInGenesis` and credits nothing. Each historic epoch is credited exactly once, by genesis state alone, and the mint path keeps its guard: `mint` refuses any record whose epoch is below the anchor's `replayEpochs` for the anchor's era (`ErrScheduleViolation`), so no path credits replay value a second time. The anchor's `claimsRoot` remains only as the verification root of the ledger. The reference implementation is `luxdao/precompile` v0.19.35 (`aae002e8`): `claimReplay` returns `ErrReplayInGenesis` after the same 200,000 gas charge a refused claim paid, and `ErrOutOfGas` below that, with no condition on the replay count. A conforming chain behaves the same.

**Fee rule.** A claim mints only if the fee burned for it covers its gross emission, user and provider together: `fee >= gross`. A requester that is also its own provider therefore gets back at most what it burned, and emission is a rebate on paid compute, never a subsidy. The burn is an entry of the A-chain task ledger keyed by `claimId`; the destination enforces only the signed `fee` in the record, and the precompile has no fee selector. There is no minimum task fee and no parameter for one.

Recommended payment flow: the requester escrows `Ceiling * requests`, and at epoch close the ledger burns `fee` in `[gross, escrow]` and refunds the rest. A flow that meets `fee >= gross` for every claim conforms.

### Genesis credit of the replay

The historical proposal at `hanzoai/emission-replay` commit `cc283e8`, `ledger/summary.json`, scenario `start_proposed`, illustrates the accounting. Its stated 85 epochs include six with no work. The user and provider entries sum to `64,353.8 + 16,960.2 = 81,314 $AI`, or `0.0000081314%` of the proposed 1T mining budget. This calculation does not establish an approved or paid balance.

Before accepting a replay, independently recompute every epoch under the approved rules and match the signed anchor, ledger root, counts, totals and destinations. Identify user claims separately from provider earnings and DAO principal. The same value cannot be attributed as a corporate reserve. Keep individual claim mappings private and make each allocation auditable by its beneficiary.

A historical credit is consumed once. The remaining era-0 allowance follows from the count of unused epochs, even if the historical amount was smaller than the maximum allowed for those epochs.

**Chain configuration.** The chain config MUST carry `"mldsaConfig":{"blockTimestamp":0}` so the ML-DSA precompile at `0x0000000000000000000000000000000000012202` exists for the Guardian of HIP-1480; without it every Guardian verify reads invalid. The Rust chain (`hanzo-chain`) needs `lux-rs/node` at v0.2.11 or later (tag `v0.2.11`, commit `5235c751`) on `lux-rs/evm` at v0.1.12 or later (tag `v0.1.12`, commit `aa212a37`), because the node needed a code change to accept `mldsaConfig` in an `upgrade.json`. A chain that is already running MUST activate it by an `upgrade.json` entry at a future timestamp; putting it at 0 in genesis changes the genesis hash, which is acceptable only for a new genesis such as the Hanzo re-genesis. `hanzo-chain` also depends on the `luxdao/hanzod-node` mirror, whose tags stop at v0.2.9, so that dependency MUST be repointed at `lux-rs/node` or the mirror MUST be updated.

### Residual risks of attestation

- The fee condition depends on the attesters. A false fee report could misallocate rewards. Independent reconciliation must compare actual fee burns, verified work and finalized credits against the global mining ledger.

- M colluding attester operators can attest a false settled task. The epoch budget, the per-request `Ceiling`, `Check` and the era cap bound the damage; they do not detect it.
- Derivation from the settled task moves trust to the integrity of task settlement on the A-chain; a defect there is a defect here.
- `EarliestEpochEnd` is a lower bound only. A chain cannot prove that an epoch closed, so it trusts the A-chain not to sign for an open epoch. The bound is as tight as the applied parameter history: an era's length and epoch count are those of the set the chain had applied when the era began, so a captured quorum cannot choose among voted values, and a vote applied after an era began does not reach into it. The A-chain accepts a vote that changes `eraSeconds` or `eraEpochs` only at least 30 days (`ParamsEraLead`, `luxdao/chains` v1.7.58) before the next era boundary, on the governance assumption that every destination chain applies the vote within those 30 days; a destination that applies it later derives a different schedule and refuses the records the A-chain signs. It can never exceed the era caps, the epoch budgets or the `1T` PoAI pool cap.
- The vectors cited under Conformance are those of v0.19.35; a later tag that changes them supersedes the citation.

## Rationale

Binding the destination chain inside the signed record, rather than passing it in calldata, is the repair for the replay defect. A single A-chain ledger is chosen over per-chain budgets because a per-chain split of the era cap would strand emission on idle chains and would still need a coordinator to rebalance. Chains verify only the finalized record and never device evidence, so heavy work verification happens once, not on every chain.

## Security Considerations

**Threat model.** The adversary may submit arbitrary calldata on every chain, replay any observed envelope, control a minority of A-chain validators, control a governance voting majority for a bounded period, and run many identities.

**Double mint.** Closed as above. Residual: a bug in the A-chain's one-record-per-claim index re-opens it up to the epoch budget, which still holds because the epoch and era counters are updated in the same transaction as the index.

**Replay.** Envelopes are not bound to a transaction, so replay of the same `mint` is stopped by the spent set, and replay on another chain by `destChain`. Parameter and anchor envelopes are idempotent or refused by their strictly increasing `epoch` and `generation`.

**Forged attestation.** Requires forging the Corona threshold or a quorum of ML-DSA-65 signatures, or compromising a pinned validator-set root. Strict post-quantum refuses classical-only forgery. Residual: if the A-chain's validator threshold is captured, the attacker can mint anything `Check` allows, bounded by the epoch budget, the era cap and `eraMinted`, but cannot exceed the epoch budget or the era cap. A destination chain should additionally rate-limit per-block mint in its config; this HIP does not mandate it.

**Governance capture.** Bounds make the damaging moves inexpressible: `Ceiling` from 0.001 to 1 `$AI`, era length 1 to 8 years and epoch count 1 to 4096 and both forward-only, claim lifetime 1 hour to 30 days, split summing to 100%, fee burn at most 50%, and `NetworkParamsV1` 1-day activation delay with optional `Guardian` veto. Because payout is pro-rata inside a fixed epoch budget, a captured vote cannot raise total emission above the schedule: raising `Ceiling` only lets fewer claimants take the same budget, and lowering `QualityMin` only widens who shares it. The timelock is the defence against skewing who is paid; the `1T` PoAI pool and `2T` hard cap hold regardless. Residual risk is misallocation within the budget, not over-emission.

**Quality-score gaming.** `quality` is chosen by the work verifiers, so a colluding user and provider can farm a high score, and pro-rata sharing lets a farmer dilute honest claimants by inflating `requests * quality`. Controls: the A-chain validates evidence, `QualityMin`, the per-request `Ceiling` (which bounds what any farmed request earns), and the epoch budget (which bounds the total). They do not prevent wash requests between colluding identities that pay for compute they run themselves; the cost of inference is the only economic barrier, and a low ceiling is the lever. This is the principal residual risk and is not eliminated by this HIP.

**Era-edge.** A claim is charged to the era and epoch in its record. Redemption after they end is valid until `expiry`, and does not change `cumulativeAfter`, so late redemption cannot overrun a later epoch or era.

**Back-dated epochs.** Replay attestation is a trusted-history path: whoever controls the attested epoch inputs controls the genesis supply. The controls are single acceptance per epoch, in order, closure when the anchor exists, the exact-sum rule, and the era 0 budget bounds, so the replay cannot exceed era 0's cap. The inputs themselves (the historic work evidence) are only as honest as the Hanzo attestation; this is a residual risk that no on-chain check removes.

**Unrecoverable states.** Superseding anchors is refused on mainnet. A wrong mainnet anchor cannot be corrected except by a new HIP and a coordinated upgrade.

## Backwards Compatibility

Until adoption, HIP-0001 remains the settled specification. The amendment would replace its allocation and mining principal while retaining the overall ceiling, DAO vesting curve and bounds on adjustable emission parameters. [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) describes contribution scoring. Its flat daily schedule does not apply to this amendment.

An approved release MUST identify one activation boundary across destinations and reconcile the adopted genesis, all existing principal, accepted work, pending claims and fee burns. If any existing allocation cannot be reconciled to the two proposed budgets, activation MUST stop. A change to this document cannot move funds. Preserve spent identifiers and epoch counters. Reject records that conflict with the schedule in force for the claim. Switching schedules MUST NOT reopen an epoch or authorize another credit for the same work.

## Reference Implementation

The following components are implementation references. Their presence does not demonstrate conformance with the proposed allocation or finalized settlement.

`factory.hanzo.ai/luxdao/precompile`: package `poai` (values and codecs), package `ai` (the precompile). `factory.hanzo.ai/luxdao/chains/aivm`: the A-chain ledger. `factory.hanzo.ai/luxdao/warp`: envelope and verification. `hanzoai/contracts`: `src/governance/NetworkParamsV1.sol` and `src/governance/LinearVestingVaultV1.sol`.

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin - Hanzo Network's Native Currency
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) — RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship
- [Hanzo AI Chain (AIVM)](https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf) (2026-08-18, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
