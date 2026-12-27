---
hip: 1479
title: Cross-Chain Proof-of-AI Emission and A-Chain Attestation
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-12
updated: 2026-12-27
requires: HIP-0001, HIP-0024, HIP-0096, HIP-0101, HIP-0102
---

# HIP-1479: Cross-Chain Proof-of-AI Emission and A-Chain Attestation

## Abstract

This HIP specifies how `$AI` emitted by Proof of AI under [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) is credited on any EVM chain while one global schedule bounds the total. Under the canonical `2T` supply split aligned with LUX (`96369`) and ZOO (`200200`), total `$AI` supply is hard-capped at `2,000,000,000,000 $AI`: `1,000,000,000,000 $AI` (`50%`) in a 100-year DAO vesting vault (`LinearVestingVaultV1`, `VEST_100Y`, `Curve.HALVING_4Y_ANNUAL_STEP`), `100,000,000,000 $AI` (`5%`) in a 4-year linear operating-company vault (`LinearVestingVaultV1`, `VEST_4Y`, `Curve.LINEAR` — **Hanzo Industries, Inc.** on `36963`, **Lux Industries, Inc.** on `96369`, **Zoo Industries, Inc.** on `200200`), and `900,000,000,000 $AI` (`45%`) in the fair-mined Proof-of-AI pool (`Era 0 = 450B`, 4-year halvings, asymptotic sum = `900B`). The Lux A-chain is the single ledger of PoAI work and emission: it attests each claim once, to one destination chain, in a post-quantum-signed record. A precompile at `0x0300000000000000000000000000000000000000`, configured per chain and identical on all of them, verifies that record, enforces the era cap and replay protection, and credits balances. Every network and emission parameter is governed on-chain through the canonical `NetworkParamsV1` registry (and `PoAIParams` A-chain bridge), with voting power defined by [HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) and 4-year rolling `veSI` auto-locking via `AutoVeLockFactory`.

## Motivation

The previous precompile returned a reward and credited nothing. Its reward unit (1 `$AI` per compute-minute with a privacy multiplier) contradicted HIP-0001, and the chain id that scoped replay protection was taken from calldata, outside the signed message. A signed claim could therefore be presented again with any other chain id and mint again, on the same chain or another. No chain could see what the others had minted, so the cap was unenforceable. This HIP removes each of those defects by construction: the claim id is chain-independent, the destination is inside the signed record, and a single ledger orders all emission.

## Specification

The key words MUST, MUST NOT and MAY are used as in RFC 2119. Amounts are `uint256` wei of `$AI`. Integers are big-endian.

### Roles

- **Work verifier**: A-chain validators verify the work evidence (device attestation, quality score) off the EVM path. Chains never re-verify device evidence; they trust only a record carrying A-chain post-quantum finality.
- **A-chain** (`AttestationVMID`, the `aivm` VM): orders claims, enforces the era cap, and signs records.
- **Destination chain**: any EVM chain that registers the precompile and pins the A-chain's identity in its chain config.

### Claim identity

`claimId = SHA3-256("lux/poai/claim/v1" || deviceId || nonce)`. It contains no chain id. The A-chain MUST accept at most one record per `claimId`, ever, and a record names exactly one `destChain`. A claim cannot be redeemed on a second chain because no second record exists, and cannot be redeemed twice on one chain because the chain keeps a spent set keyed by `claimId`.

### Epochs and the attestation record

Emission is epoch-budgeted and pro-rata (HIP-0001). Era `k` has `EraEpochs` epochs, each with `EpochBudget = EraCap(k) / EraEpochs`. The A-chain signs a record for a claim only after its epoch has closed, because the payout needs `epochWork`, the total verified work of the epoch. Unpaid budget is not minted and not carried: it stays in the pool.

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
| `epochBudget` | 32 | `EraCap(era) / eraEpochs` |
| `gross` | 32 | the payout; equals `user + provider` |
| `fee` | 32 | `$AI` the A-chain burned for this claim's requests; at least `gross` |
| `cumulativeAfter` | 32 | epoch total emitted after this record, on the A-chain |
| `paramsEpoch` | 8 | parameter set the amounts were computed under |
| `seq` | 8 | A-chain emission sequence, gapless from 1 |
| `issued` | 8 | unix seconds |
| `expiry` | 8 | unix seconds; `issued + ClaimTTL` |

The reference codec is the `poai` package of `github.com/luxfi/precompile`; its test vectors govern. `Check` MUST hold for a record against its named parameters: `paramsEpoch` matches; `quality` is within `QualityMin..100`; `requests` is at least 1; `epoch < eraEpochs` and `eraEpochs` is within 1 to 4096; `work` equals `requests * quality`, is nonzero and at most `epochWork`; `epochBudget` equals the recomputed budget; `gross` equals the payout formula and is nonzero; `gross <= cumulativeAfter <= epochBudget`; `fee >= gross` (`poai.ErrFee`, which `mint` returns under its own name); and `expiry > issued`. The A-chain checks it before signing; every destination chain checks it again before crediting, so a faulty attester set with valid signatures still cannot mint past an epoch budget, the per-request ceiling, or a pro-rata share.

Per-chain, the user and provider are credited `user = gross * UserBps / 10000` and `provider = gross - user`. There is no emission burn.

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

### Supply-Cap Invariant, Vesting Vaults, and Back-Dated Epochs

**Invariant.** Total `$AI` supply is hard-capped at `2,000,000,000,000 $AI` (`2T`, asymptotically bounded by `2T - 1 wei` under finite integer halving), partitioned identically to the LUX/ZOO 2T architecture with exactly two bootstrap `1/1 0x9011` Safes per network (1 DAO Safe rotating to **Zoo Labs Foundation Inc.** / on-chain DAO `Governor` + `Timelock` under the 501(c)(3) UPMIFA stewardship and Fee-Recycle Endowment standard of [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md); 1 Company Safe rotating to **Hanzo Industries, Inc.** on `36963`, **Lux Industries, Inc.** on `96369`, and **Zoo Industries, Inc.** on `200200`):

- **DAO 100-Year Vault (`1T $AI`, `50%`)**: non-upgradeable `LinearVestingVaultV1` (`VEST_100Y`, `Curve.HALVING_4Y_ANNUAL_STEP`, outer 4-year halving super-cycle `126,230,400s` with annual `2^(-1/4)` step-down weights `[3182, 2676, 2250, 1892]` bps: Year 1 = `15.91%`, Year 4 = `50.00%`, Year 5 = `57.955%`, Year 8 = `75.00%`, Year 12 = `87.50%`, Year 100 = `100.00%`; also supports `Curve.HALVING_4Y` and `Curve.HALVING_1Y` across `VEST_10Y` / `VEST_100Y`).
- **Operating Company 4-Year Vault (`100B $AI`, `5%`)**: non-upgradeable `LinearVestingVaultV1` (`VEST_4Y`, `Curve.LINEAR`, `126,230,400s`), beneficiary = Hanzo Industries, Inc. Safe (`0xf20a4A55C634F793CB69173768Dd948B15A65915`), with beneficiary-only `releaseAndAutoStake(IVeLocker)` into `AutoVeLockFactory` 4-year rolling `veSI`.
- **Fair-Mined PoAI Pool (`900B $AI`, `45%`)**: Era 0 cap = `450B $AI`, 4-year halving eras (`EraCap(k) = 900B * 2^-(k+1)`). Replayed historic PoAI emission (`replay`, credited to the Hanzo treasury Safe at genesis) is counted once inside Era 0, so `replay + sum(all future PoAI emission) <= 900B` and `1T + 100B + replay + sum(all future PoAI emission) <= 2T` at all times.

**Genesis time.** `Params.GenesisStart` is the start of era 0. The proposal for the owner, and the value the Hanzo mainnet genesis uses, is `2026-09-19T00:00:00Z`, unix `1789776000`. With the default `EraSeconds` 126,230,400 and `EraEpochs` 1461 (daily epochs), one epoch lasts 86,400 seconds and epoch `e` of era 0 begins at `GenesisStart + e * 86,400`.

**Back-dated epochs.** Historic Hanzo-provided compute is mined work. It is attested per epoch on the A-chain through the A-chain's attestation RPC, and its payouts sum to the anchor's `cumulativeEmitted`, which equals the genesis replay supply. The rules:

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
2. Replayed epochs are era-0 epochs back-dated from `GenesisStart`. The anchor consumes exactly those epochs' budgets; it is not charged on top. The epoch budgets therefore still sum to the era cap and the later era-0 epochs stay issuable. Replayed epochs are marked spent by the anchor and counted once.
3. A supersede (`supersedeAnchor`, non-mainnet only) cannot change genesis supply.
4. The A-chain RPC set is served under `/v1/chain/<A-chain>`:
   - reads under `/poai/`: `getParams`, `getEra`, `getAnchor`, `getRecord`, `getNonce`;
   - writes: `submitAnchor`, `supersedeAnchor`, `updateParams`, `attest`, `issue`, `allowChain`, `setRole`.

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

The A-chain keeps, per epoch, the amount paid (replayed epochs included, each counted once), the era total derived from them, and a gapless `seq`. It signs a record only when the epoch total stays within `EpochBudget` and the era total stays within `EraCap(era)` (where `EraCap(era) = 900B * 2^-(era+1)`, Era 0 = `450B`), and never for an epoch below the era's `replayEpochs`. Therefore the sum of every PoAI payout across every chain and every era is bounded by the sum of the era caps (`< 900B`), and combined with the non-upgradeable `1T` DAO vault and `100B` Company vault, total `$AI` supply never exceeds the `2T` hard cap.

Double minting is closed by three independent controls: one record per `claimId` on the A-chain, one `destChain` inside the signed record, and a per-chain spent set. Their failure is independent: a destination chain with a corrupt spent set can overpay only records addressed to it; a faulty attester set is still bounded by `Check` and the chain's `eraMinted`.

Era and epoch boundaries are decided by the A-chain from its own block time. Era `k+1` begins when the `EraSeconds` snapshotted at the start of era `k` have elapsed, with the `EraEpochs` snapshotted at the same time. A change to either takes effect from the next era to begin, so a vote cannot move a boundary or a budget that has already been fixed.

### Governance

Every governed parameter of the table in HIP-0001 across LUX (`96369`), ZOO (`200200`), and HANZO (`36963`) is set by an on-chain DAO vote through the canonical `NetworkParamsV1` registry (`hanzoai/contracts`, `src/governance/NetworkParamsV1.sol`) and bridged for PoAI emission records:

1. A proposal schedules the next parameter set in `NetworkParamsV1` (and mirrors emission fields in `PoAIParams`); the vote uses the Governor and Timelock, with voting power defined by [HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) (`veSI`, including 4-year rolling locks created via `AutoVeLockFactory` and `LinearVestingVaultV1.releaseAndAutoStake`). The Timelock is the only writer. `NetworkParamsV1` enforces a mandatory `ACTIVATION_DELAY = 1 days`, optional `Guardian` veto prior to activation, and permissionless `activate()`.
2. On activation, `NetworkParamsV1` emits indexed `ParamsActivated` events read by `hanzod` validators, `lux-bridge`, `explorer`, and Thinking Nodes ([HIP-0113](./hip-0113-cognitive-sidecar-and-hanzo-engine-provider-runtime.md)), while the A-chain imports the emission subset through `AIGovernanceBridge` and validates it against the bounds in HIP-0001. A set outside the bounds is rejected regardless of vote outcome.
3. The A-chain signs the 74-byte parameter record as a warp message. Each chain applies it with `applyParams`. Parameter epochs step by exactly +1, and the A-chain can sign every historic epoch, so a chain that missed one catches up in order.
4. Every record names the `paramsEpoch` it was computed under, so amounts are reproducible and a late-applied epoch cannot reprice earlier records.

Genesis state of every network carries the HIP-0001 default presets as epoch 1 (`NetworkParamsPresets.luxMainnet()`, `zooMainnet()`, `hanzoMainnet()`). The constitutional parameters (`2T` hard cap, `1T` DAO + `100B` operating company + `900B` PoAI split, vesting curves, and era halving formula) are immutable code constants, not mutable state, and no vote can reach them.

### Conformance

An implementation conforms when it reproduces the test vectors of the reference `poai` package, including the 49 vectors of `poai/testdata/vectors.json` at `luxfi/precompile` v0.19.35, commit `aae002e8` (sha256 `584cd458675f44c3a21dc51d489fd5fa56112317972886e8e79e5a783c2f83c2`), and the record, parameter and anchor round trips, era cap sums, the pro-rata payout and ceiling, and the 70/30 split with the provider taking the remainder.

### Replay credit and the task fee

`claimReplay` (`0x0f000000`) is retired: it always reverts with `ErrReplayInGenesis` and credits nothing. Each historic epoch is credited exactly once, by genesis state alone, and the mint path keeps its guard: `mint` refuses any record whose epoch is below the anchor's `replayEpochs` for the anchor's era (`ErrScheduleViolation`), so no path credits replay value a second time. The anchor's `claimsRoot` remains only as the verification root of the ledger. The reference implementation is `luxfi/precompile` v0.19.35 (`aae002e8`): `claimReplay` returns `ErrReplayInGenesis` after the same 200,000 gas charge a refused claim paid, and `ErrOutOfGas` below that, with no condition on the replay count. A conforming chain behaves the same.

**Fee rule.** A claim mints only if the fee burned for it covers its gross emission, user and provider together: `fee >= gross`. A requester that is also its own provider therefore gets back at most what it burned, and emission is a rebate on paid compute, never a subsidy. The burn is an entry of the A-chain task ledger keyed by `claimId`; the destination enforces only the signed `fee` in the record, and the precompile has no fee selector. There is no minimum task fee and no parameter for one.

Recommended payment flow: the requester escrows `Ceiling * requests`, and at epoch close the ledger burns `fee` in `[gross, escrow]` and refunds the rest. A flow that meets `fee >= gross` for every claim conforms.

### Genesis credit of the replay

The replay of the proposed Hanzo genesis (`hanzoai/emission-replay`, branch `feat/epoch-pool-model` at `cc283e8`, `ledger/summary.json`, scenario `start_proposed`) has 85 replayed epochs, six of which have no work and pay nothing. It emits 81,314 `$AI` in total: a claims line of 64,353.8 `$AI` and a provider line of 16,960.2 `$AI`. The anchor therefore carries `replayEpochs` = 85 and `cumulative` = 81,314 `$AI`, which is `0.0000090` percent of the `900B` PoAI pool (`0.0000041` percent of the `2T` hard cap). These are proposals for the owner until the genesis is signed.

All of the historic emission is credited at genesis, in state, directly to one Hanzo treasury Safe whose single owner holds threshold 1; test networks receive the same credit plus a faucet allocation. There is no claim contract, no attestation signer, no daily limit, no pending path and no distributor, so the Guardian of HIP-1480 has nothing to pause here and acts over DAO governance only. The anchor consumes the replay budget of epochs `0..84` at genesis, and the retirement of `claimReplay` with the mint-path guard keeps every historic epoch credited exactly once. Moving to a real multisig is an owner change on that Safe, adding owners and then changing the threshold, with no movement of funds. The Safe's address is recorded in the committed genesis addresses of the network, not in this HIP.

The ledger's root, its leaf count and its totals are published. The per-user mapping stays private, and this HIP states no ledger entry. A published verification script recomputes the root, the leaf count and the totals from the ledger and checks them against the committed genesis credit and the anchor, so anyone holding the ledger can confirm that what was credited is what the ledger says.

Residuals. The treasury Safe holds the whole historic emission under one owner key until the migration to a multisig, so compromise or loss of that key compromises or strands it, and the per-user mapping is private, so a user relies on the treasury to honour it.

**Chain configuration.** The chain config MUST carry `"mldsaConfig":{"blockTimestamp":0}` so the ML-DSA precompile at `0x0000000000000000000000000000000000012202` exists for the Guardian of HIP-1480; without it every Guardian verify reads invalid. The Rust chain (`hanzo-chain`) needs `lux-rs/node` at v0.2.11 or later (tag `v0.2.11`, commit `5235c751`) on `lux-rs/evm` at v0.1.12 or later (tag `v0.1.12`, commit `aa212a37`), because the node needed a code change to accept `mldsaConfig` in an `upgrade.json`. A chain that is already running MUST activate it by an `upgrade.json` entry at a future timestamp; putting it at 0 in genesis changes the genesis hash, which is acceptable only for a new genesis such as the Hanzo re-genesis. `hanzo-chain` also depends on the `luxfi/hanzod-node` mirror, whose tags stop at v0.2.9, so that dependency MUST be repointed at `lux-rs/node` or the mirror MUST be updated.

### Residual risks of attestation

- The fee clause is only as strong as the attesters: a captured quorum can sign any `fee`, including one never burned. The epoch budget, the per-request `Ceiling` and the `900B` PoAI pool cap (`2T` total hard cap) still bound the damage.

- M colluding attester operators can attest a false settled task. The epoch budget, the per-request `Ceiling`, `Check` and the era cap bound the damage; they do not detect it.
- Derivation from the settled task moves trust to the integrity of task settlement on the A-chain; a defect there is a defect here.
- `EarliestEpochEnd` is a lower bound only. A chain cannot prove that an epoch closed, so it trusts the A-chain not to sign for an open epoch. The bound is as tight as the applied parameter history: an era's length and epoch count are those of the set the chain had applied when the era began, so a captured quorum cannot choose among voted values, and a vote applied after an era began does not reach into it. The A-chain accepts a vote that changes `eraSeconds` or `eraEpochs` only at least 30 days (`ParamsEraLead`, `luxfi/chains` v1.7.58) before the next era boundary, on the governance assumption that every destination chain applies the vote within those 30 days; a destination that applies it later derives a different schedule and refuses the records the A-chain signs. It can never exceed the era caps, the epoch budgets or the `900B` PoAI pool cap.
- The vectors cited under Conformance are those of v0.19.35; a later tag that changes them supersedes the citation.

## Rationale

Binding the destination chain inside the signed record, rather than passing it in calldata, is the repair for the replay defect. A single A-chain ledger is chosen over per-chain budgets because a per-chain split of the era cap would strand emission on idle chains and would still need a coordinator to rebalance. Chains verify only the finalized record and never device evidence, so heavy work verification happens once, not on every chain.

## Security Considerations

**Threat model.** The adversary may submit arbitrary calldata on every chain, replay any observed envelope, control a minority of A-chain validators, control a governance voting majority for a bounded period, and run many identities.

**Double mint.** Closed as above. Residual: a bug in the A-chain's one-record-per-claim index re-opens it up to the epoch budget, which still holds because the epoch and era counters are updated in the same transaction as the index.

**Replay.** Envelopes are not bound to a transaction, so replay of the same `mint` is stopped by the spent set, and replay on another chain by `destChain`. Parameter and anchor envelopes are idempotent or refused by their strictly increasing `epoch` and `generation`.

**Forged attestation.** Requires forging the Corona threshold or a quorum of ML-DSA-65 signatures, or compromising a pinned validator-set root. Strict post-quantum refuses classical-only forgery. Residual: if the A-chain's validator threshold is captured, the attacker can mint anything `Check` allows, bounded by the epoch budget, the era cap and `eraMinted`, but cannot exceed the epoch budget or the era cap. A destination chain should additionally rate-limit per-block mint in its config; this HIP does not mandate it.

**Governance capture.** Bounds make the damaging moves inexpressible: `Ceiling` from 0.001 to 1 `$AI`, era length 1 to 8 years and epoch count 1 to 4096 and both forward-only, claim lifetime 1 hour to 30 days, split summing to 100%, fee burn at most 50%, and `NetworkParamsV1` 1-day activation delay with optional `Guardian` veto. Because payout is pro-rata inside a fixed epoch budget, a captured vote cannot raise total emission above the schedule: raising `Ceiling` only lets fewer claimants take the same budget, and lowering `QualityMin` only widens who shares it. The timelock is the defence against skewing who is paid; the `900B` PoAI pool and `2T` hard cap hold regardless. Residual risk is misallocation within the budget, not over-emission.

**Quality-score gaming.** `quality` is chosen by the work verifiers, so a colluding user and provider can farm a high score, and pro-rata sharing lets a farmer dilute honest claimants by inflating `requests * quality`. Controls: the A-chain validates evidence, `QualityMin`, the per-request `Ceiling` (which bounds what any farmed request earns), and the epoch budget (which bounds the total). They do not prevent wash requests between colluding identities that pay for compute they run themselves; the cost of inference is the only economic barrier, and a low ceiling is the lever. This is the principal residual risk and is not eliminated by this HIP.

**Era-edge.** A claim is charged to the era and epoch in its record. Redemption after they end is valid until `expiry`, and does not change `cumulativeAfter`, so late redemption cannot overrun a later epoch or era.

**Back-dated epochs.** Replay attestation is a trusted-history path: whoever controls the attested epoch inputs controls the genesis supply. The controls are single acceptance per epoch, in order, closure when the anchor exists, the exact-sum rule, and the era 0 budget bounds, so the replay cannot exceed era 0's cap. The inputs themselves (the historic work evidence) are only as honest as the Hanzo attestation; this is a residual risk that no on-chain check removes.

**Unrecoverable states.** Superseding anchors is refused on mainnet. A wrong mainnet anchor cannot be corrected except by a new HIP and a coordinated upgrade.

## Backwards Compatibility

None. The selectors and reward unit of the earlier precompile are removed and nothing else is accepted in their place. HIP-0096 is superseded by HIP-0001, and the interim 1T-only supply draft is reconciled with the canonical `2T` split (`1T` DAO `VEST_100Y` halving + `100B` Hanzo Industries, Inc. `VEST_4Y` linear + `900B` PoAI pool).

## Reference Implementation

`github.com/luxfi/precompile`: package `poai` (values and codecs), package `ai` (the precompile). `github.com/luxfi/chains/aivm`: the A-chain ledger. `github.com/luxfi/warp`: envelope and verification. `hanzoai/contracts`: `src/governance/NetworkParamsV1.sol` and `src/governance/LinearVestingVaultV1.sol`.

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin - Hanzo Network's Native Currency
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) — RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship
- [Hanzo AI Chain (AIVM)](https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf) (2026-08-18, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
