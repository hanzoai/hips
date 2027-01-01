---
hip: 1480
title: Hanzo Governance Token Stack - AI, sAI, SI, xSI, veSI and K
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-12
requires: HIP-0001, HIP-1479
---

# HIP-1480: Hanzo Governance Token Stack - AI, sAI, SI, xSI, veSI and K

## Abstract

This HIP instantiates for hanzo.network the governance token stack of Lux LP-3002, as superseded for naming and the rebasing token by the Lux prefix-convention LP that accompanies this HIP, together with the liquid-staking pattern of LP-3062 and LP-3063 and the `luxdao/standard` contracts `Karma`, `LiquidLUX`, `VeVotes`, `Governor`, `Timelock`, `GaugeController` and `Bond`. It restates none of their mechanics. The prefix convention is `w` wrapped native, `s` liquid stake (exchange-rate, not rebasing), `x` ERC-4626 fee-vault share, and `ve` vote-escrow lock. It fixes the Hanzo names, the roles, the collateral list, the voting-power rule, and the wiring from votes to the Proof-of-AI parameters of [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md). HIP-1479 specifies emission and its attestation; this HIP specifies who votes on it. Neither depends on the other's internals.

HIP-1479 proposes amending HIP-0001 to reserve 1T AI for the Hanzo DAO under its vesting schedule and 1T AI for fair mining. Neither a sale nor a separate company allocation is proposed. Governance may also route collected protocol fees to the treasury. Deposits remain the only way to mint `SI`. Vesting AI principal creates no `SI` balance. All numeric defaults below are proposals. Where LP-3002 or a `luxdao/standard` contract supplies a value, this HIP cites it.

## Specification

### Roles and names

| Token | Role | Lux analogue |
| --- | --- | --- |
| `AI` | Native gas and base asset. The proposed `2T` AI cap comprises `1T` for the DAO and `1T` for fair mining, including accepted historical claims under the draft HIP-1479 amendment to HIP-0001. | `LUX` |
| `WAI` | Wrapped native `AI` (ERC-20), 1:1. | `WLUX` |
| `sAI` | Liquid staking for validators and miners. Exchange-rate, not rebasing. Backed by staked `AI` in the miner stake registry. | `sLUX` (LP-3062, LP-3063) plus `MinerStakeRegistry` |
| `SI` | Governance token. A plain fixed-balance, `ERC20Votes`-compatible token, with no rebase and no demurrage. The `DLUX` rebase is retired: nothing in this stack rebases a balance. Minted only on deposit of `AI` or other accepted collateral to the DAO; no premine, no emission. | the retired `DLUX` role |
| `xSI` | Staked `SI`. ERC-4626 fee-vault shares, liquid. Earns the DAO-set staker share of protocol fees. Carries no Governor votes and cannot be locked into `veSI`. | `LiquidLUX` (`xLUX`) |
| `veSI` | `SI` locked up to 4 years. Duration-weighted, snapshotted, delegable votes. The Governor's only votes token. Earns no fees. | `VeVotes` (`veLUX`) |
| `K` | Karma. Soul-bound reputation bound to a DID. One registry shared by Lux, Hanzo and Zoo, attested on the A-chain. | `Karma` |

The full-word expansion of `SI` is for the owner to supply; this HIP uses the symbol only. Network IDs equal chain IDs: Hanzo mainnet `36963`, testnet `36962`.

### Staking flow

`AI` -> deposit -> `SI`. `SI` -> deposit -> `xSI` (fees, liquid) or `SI` -> lock -> `veSI` (votes, locked). `sAI` is a separate lane that secures validators and miners; it is not a governance token and confers no votes.

### xSI and veSI stay separate

`SI` goes to `xSI` for fees and to `veSI` for votes. One position cannot get both without holding `SI` twice.

- `xSI` earns fees and has no Governor votes.
- `veSI` locks `SI`, carries votes, and earns no fees. No fee distributor sits over `veSI`.
- `xSI` cannot be locked into `veSI`. There is no path from fee shares to votes except redeeming the `xSI` to `SI` first.

### Collateral list and weights

`SI` is minted only on deposit of `AI` or other accepted collateral to the DAO. These deposits provide liquidity. There is no separate `SI` allocation for the DAO. No reward, grant, airdrop, fee or emission path mints `SI`. The accepted list and each asset’s weight are DAO parameters.

- `AI` is first and is accepted at weight 1.0. It cannot be removed by vote.
- Other assets are added, re-weighted or removed only by a vote, with the oracle conditions below.
- Proposal: no non-`AI` weight may exceed 1.0, so no other collateral can outweigh `AI`. Proposal for the owner.
- `AI` is deposited through `GovMinter`: it stays there and the depositor takes it back by burning the `SI`.
- Other collateral goes through `Bond` (`contracts/treasury`): the asset goes to the DAO treasury and the buyer claims vested `SI`. There is no redemption. The DAO sets the price of each offering.

### Voting power

```
votes(account, t) = veSI_power(account, t) * sqrt(K(account, t) / 100)
```

- `veSI_power` is the `VeVotes` (`veLUX`) value: linear in the lock amount and in the remaining lock time, maximum at a 4-year lock, snapshotted and delegable. For votes and the proposal threshold it is the warmed power; for rewards, gauges and the quorum base it is the raw power (see Vote warmup). The lock multiplier is therefore already inside `veSI_power`.
- `sqrt(K/100)` is the LP-3002 karma scaling function.
- LP-3002's separate `1 + 0.1 * lock_months` multiplier (maximum 4x at 30 months) is **not** applied on top, because it would count lock duration twice. Which of the two lock weightings governs is an **owner decision**; this HIP adopts the `VeVotes` weighting because it is the audited contract.
- `K` is read at the proposal snapshot, never live. A proposal's power cannot change after its snapshot.

### Governance

```
 AI --deposit--> SI --lock--> veSI
                \--deposit--> xSI (fees only, no votes)
                                              |  (votes: veSI_power * sqrt(K/100))
                                              v
                                          Governor ---> Timelock --+--> AIParams  (HIP-0001 emission parameters)
                                              ^                     +--> SI setters (collateral list/weights,
                                              |                     |      mint cap, unbonding,
                                       K registry (A-chain)         |      supply cap, fee share, slashing)
                                                                    +--> GaugeController (gauge weights)
```

- The `Governor` is the sole proposer-of-record to the `Timelock`. The `Timelock` is the sole writer of the HIP-0001 parameters in `AIParams` and of every `SI` parameter setter. No parameter has an owner key, multisig bypass, or operator override.
- `AIParams` holds the HIP-0001 parameter set (`Ceiling`, `QualityMin`, `UserBps`, `ProviderBps`, `EraSeconds`, `EraEpochs`, `ClaimTTL`) with an `epoch`, and rejects any set outside the bounds of HIP-0001. Under the proposed amendment, the `2T` AI ceiling, both `1T` budgets, the DAO vesting schedule and the mining era formula remain outside the write authority of `AIParams`.
- The `AIParams` of `luxdao/standard` today decides a value by the median of operator-model proposals. That path MUST NOT be able to write any HIP-0001 parameter. A change to a HIP-0001 parameter is a Governor proposal executed through the Timelock only.
- After the timelock, the new `AIParams` epoch reaches the A-chain through the governance bridge and is attested to every chain as a parameter record, as HIP-1479 specifies.
- `GaugeController` allocates gauge weights by `veSI` votes, as in LP-3002.

Proposal thresholds, quorum, voting period and timelock follow LP-3002 and are proposals for the owner, with the LP-3002 `VLUX` figure read as `votes` above, under the `veLUX` naming:

| Item | Proposal (from LP-3002) |
| --- | --- |
| Create proposal | 100,000 votes (LP-3002 proposed 10,000; the `luxdao/standard` v1.16.3 default is 100,000) |
| Fast-track | 100,000 votes |
| Quorum, parameter change | 4% of circulating votes |
| Quorum, treasury | 10% |
| Quorum, protocol upgrade | 20% |
| Voting period / timelock, standard | 7 days / 2 days |
| Voting period / timelock, fast-track | 3 days / 1 day |

**Quorum** (`luxdao/standard` v1.16.11, `c364f2a9`, `contracts/governance/Governor.sol`). With `R` the raw total `veSI` power at the proposal snapshot, `VeVotes.getPastTotalSupply`, decayed but not warmed (see Vote warmup), the floor is `floor(R) = min(quorumFloorCap, floorShareBps * R / 10000)` and `quorum = max(floor(R), 4% of R)`. At genesis `quorumFloorCap` is 100,000 `veSI` and `floorShareBps` is 2000 (20%). So the floor is 20% of `R` while `R` is below 500,000, is 100,000 from 500,000, and the 4% rule overtakes at 2,500,000. Locks that have not aged raise the effective quorum, because votes are warmed and `R` is not. The cap, the share and the numerator are each checkpointed by the token clock, and `quorum(t)` reads the values in force at `t`, so a raise applies only to proposals whose snapshot is at or after it and never changes a proposal already snapshotted. All three are raise-only and a raise cannot be undone: governance can raise the cap to at most `MAX_FLOOR_CAP` (1,000,000 `veSI`), the share to at most `MAX_FLOOR_SHARE_BPS` (3000, 30%; a higher value reverts `QuorumFloorOutOfRange`) and the numerator to at most `MAX_QUORUM_NUMERATOR` (20, against the genesis 4; a higher value reverts `QuorumNumeratorTooHigh`), and a lower value reverts (`RaiseOnly`). The quorum parameters therefore never fall. A raise applies to every proposal whose snapshot is at or after it, including a proposal created earlier that is still in its voting delay. Because all three are bounded, quorum has a ceiling. With every parameter at its ceiling (cap 1,000,000 `veSI`, share 30%, numerator 20%), `quorum = max(min(1,000,000, 30% of R), 20% of R)`: 30% of `R` for every `R` up to 3,333,333, a flat 1,000,000 until `R` = 5,000,000, and 20% of `R` above that. Quorum therefore never exceeds 30% of the raw total, and the genesis values are unchanged. It is not guaranteed to be reachable: `R` counts undelegated and decaying power that cannot vote, and a 25% delegated for-vote does not carry at small `R` at the ceilings. This HIP does not claim that governance can always reach quorum. The constructor refuses a zero cap or one above `MAX_FLOOR_CAP` (`QuorumFloorOutOfRange`). The Governor does not check the floor against the proposal threshold; the proposal threshold is a separate setting, 100,000 warmed votes at genesis, and the deploy script defaults the cap and the threshold to 100,000 `veSI` each. This Governor has one quorum; the treasury and protocol-upgrade tiers of the table above are not implemented by it.

**Vote warmup** (`VeVotes`, owner decision). The power that `getVotes` and `getPastVotes` report counts a lock only after it has aged, so the proposal threshold and every vote use warmed power. Each tranche of locked weight ramps from zero to full over `WARMUP` in `n = ceil(WARMUP / WEEK)` equal weekly steps (5 steps at the genesis 30 days), step `k` landing at the week boundary at or after `start + k * WARMUP / n`. A tranche is therefore never worth more than the exact linear ramp, is zero at its own start, and is full between 30 and 37 days after it. A top-up is a new tranche that warms from its own start, and older tranches keep their age; top-ups within one calendar week share a tranche that restarts at the later start, which is conservative. Extending only the end of a lock changes no start, and re-locking after expiry starts every tranche afresh. The warmup does not touch `balanceOf`, `totalSupply`, `getPastTotalSupply`, the locks or the withdrawal rules, so reward and gauge weights are unchanged. `WARMUP` is 30 days at genesis. `setWarmup` is callable only by the Timelock, can only raise it, to at most `MAX_WARMUP` of 180 days, and applies only to tranches created afterwards. As in `ERC20Votes`, a fresh lock has no votes until its owner delegates.

**Early-window consequence.** The cap equals the 100,000 proposal threshold, so the quorum is at or below the threshold for every `R` up to 2,500,000 `veSI`, where 4% of `R` reaches 100,000. Whoever holds the threshold in warmed votes therefore carries quorum alone anywhere in that range, not only below 500,000: at `R` = 2,329,000 the quorum is 93,160 and 100,000 votes meet it. A proposal still needs more votes for than against. The red review showed a proposal reaching Succeeded at that total, and the same held under v1.16.7. One account that mints the daily cap of 10,000 `SI` for 11 days holds about 110,000 `SI`. Locked at the longest term and delegated, that is above the threshold only once the lock is fully warmed: it cannot propose at day 0, day 15 or day 29 after locking, and can propose from day 37 at the latest (day 42 is safe). The warmup delays the attack by about five weeks and still blocks a whale from proposing before day 30; it does not remove the attack, and the Guardian remains the backstop in that window.

**Bootstrap guardian** (`contracts/governance/Guardian.sol`). The Guardian is a precondition of a mainnet launch: no mainnet genesis fragment ships without it, and the genesis tooling refuses a mainnet fragment that lacks the five key hashes. The v1.16.11 deploy script refuses a zero `GUARDIAN` on chain ids 1, 96369, 36963 and 200200. Its `requireGuardian` binds the five key hashes (`GUARDIAN_KEY_HASHES`) and the Guardian's runtime code, masking only the positions of the Guardian's own `SUNSET`, and requires that `SUNSET` to lie between `now + GUARDIAN_MIN_REMAINING` (358 days by default, never below a floor of 180 days) and `now + 365 days`. Every deploy script binds the vote-weight `Timelock` (`bindTimelock`) so that only it can raise the warmup. On mainnet it also runs a precompile self-test as a direct `eth_call` to `0x…12202` (the good vector returns 1, the tampered vector 0). Interim testnet and devnet fragments carry no Guardian and are labelled so. The guardian is a contract of five ML-DSA-65 public-key hashes with a threshold of three distinct signers, verified by a raw `staticcall` to the ML-DSA precompile at `0x0000000000000000000000000000000000012202`, with input `0x65 || publicKey || uint256 messageLen || signature || message`, the signed message being a 32-byte digest, under the FIPS 204 context string `lux-evm-precompile-mldsa-v1`. v1.16.0 called a wrong address with a wrong encoding, and v1.16.1 and later correct both. The host lane has run the Guardian from `luxdao/standard` v1.16.2 (later tags change the deploy tooling and `VeVotes`, not this path) against the real ML-DSA precompile (`luxdao/evm` v1.104.66): the threshold, a duplicate signer, a wrong chain id and a replayed nonce all behave as specified. A bad slot spends its signer's single attempt. Each verify is given 120,000 gas, and a 3-of-5 `authorize` costs about 350,000. The digest, the signature format and the `Sig` encoding are specified once, in the NatSpec of `Guardian.sol`; this HIP does not restate them. Its sunset is `TERM` = 365 days after deployment, a constant with no setter and no key rotation, and after it every function reverts. The owner decision was 12 months; the code is 365 days, and this HIP states the code. The guardian has no `Timelock` role and cannot propose, vote, queue, execute or change a setting. It has two powers, each needing three signatures bound to the target and a nonce:
- `Governor.veto`, which cancels a proposal between Pending and Queued until `guardianUntil`, a term of at most `MAX_GUARDIAN_TERM` (365 days) fixed at construction; `guardian` is zero if and only if the term is zero.
- `GovMinter.guardianPause`, which stops new `SI` minting for 7 days, after which it lapses by itself. The DAO may lift it early with `unpause`. After a pause begins the guardian cannot pause again until its 7 days plus `GUARDIAN_PAUSE_COOLDOWN` (1 day) have passed, whether it lapsed or the DAO lifted it. Withdrawals and burns are never paused.

The five signers' keys are not yet generated. Their Hanzo KMS paths are `/hanzo-dao/guardian-1` to `/hanzo-dao/guardian-5`, recorded here as paths only and not yet created; no key value ever appears in a HIP. Locking `SI` into `veSI` earns no fees. Safe ML-DSA signers deployed before v1.16.2 used the wrong precompile address and encoding, and MUST be redeployed.

**Chain configuration.** The chain config MUST carry `"mldsaConfig":{"blockTimestamp":0}`. Without it the precompile at `0x0000000000000000000000000000000000012202` is absent and every verify reads invalid, so the Guardian could never act. Genesis for chains 36962, 36963 and 36964 MUST carry it.

**Daily mint cap** (`GovMinter`). New `SI` per UTC day is at most `max(minDailyMint, mintCapBps * supply / 10000)`, with the supply read at the day's first mint. The defaults are 5% and 10,000 `SI`. `setMintCap(capBps, minDaily)` is callable only by `GOVERNOR_ROLE`, the Timelock, with `capBps` from 1% to 20% and `minDaily` from 1,000 to 1,000,000 `SI`; anything outside reverts (`CapOutOfBounds`). Every `GovMinter` mint counts against the cap, so splitting a deposit changes nothing (`MintCapExceeded`). `Bond` claims are outside this cap and outside the guardian pause. A burn frees its own room the same day, so the cap bounds net issuance, and collateral cannot be withdrawn until `MIN_COLLATERAL_HOLD` (1 day) after the account's last deposit.

**Collateral withdrawal burns.** At `luxdao/standard` v1.16.11 `GovToken` has a fixed balance, and `GovMinter.withdrawCollateral` burns the caller's `SI` (`burnFrom`, after approval) before returning the proportional collateral. Nothing rebases a balance.

Emergency action under LP-3002 bypasses the timelock. For `AIParams` and for the `SI` setters, emergency action MAY only pause (stop new claims or new `SI` mints) and MUST NOT change a value.

### Parameters

| Parameter | Governed by | Proposal default | Bound |
| --- | --- | --- | --- |
| Accepted collateral and weights | vote | `AI` at 1.0 | `AI` fixed; others at most 1.0 (proposal) |
| Unbonding period | vote | none given; owner to set | owner to set |
| `SI` to `xSI` conversion | contract, not governed | ERC-4626 exchange rate | not governed |
| Staker share of protocol fees (`xSI` only) | vote, in the fee contracts | owner to set | bounded by the fee contracts |
| DAO and treasury fee share | vote, in the fee contracts | owner to set | bounded by the fee contracts |
| Fee-burn share | vote, in the fee contracts | owner to set | bounded by the fee contracts |
| Slashing | vote | `K` slash of 25% (LP-3002); stake slashing as in `CanonicalParams` (`STAKE_SLASH_AMOUNT`, 7-day `STAKE_COOLDOWN`) | owner to confirm |
| `SI` supply cap | vote | none beyond collateral backing; no premine | owner to decide |
| Max lock | not governed | 4 years (`VeVotes.MAX_LOCK`) | constant |
| `K` scaling | not governed | `sqrt(K/100)` | constant |
| HIP-0001 emission parameters | vote through `AIParams` | HIP-0001 defaults | HIP-0001 bounds |

### Oracle risk for non-AI collateral

A non-`AI` asset MAY be accepted only if its price is read from a named oracle with: a maximum staleness, a deviation circuit breaker against a second source, and a pause that stops new bonding of that asset when either trips. A price outage or manipulation MUST NOT mint `SI` and MUST NOT block redemption of existing `SI`. Redemption uses the collateral, not a price. The oracle address, staleness bound and breaker threshold are per-asset parameters set by the same vote that lists the asset. Oracle failure on one asset affects only that asset's bonding.

### Multi-chain attestation on the A-chain

- `SI` and `xSI` are issued only on their home chain against collateral held there. Another chain holds them only as a bridged claim under the lock-and-mint rules of HIP-0101.
- The A-chain records, per chain, the `SI` supply as a warp-envelope-attested value, under the strict post-quantum profile of HIP-1479. The invariant is that the sum of supply on other chains does not exceed `SI` locked on the home chain.
- The `K` registry is attested the same way: the A-chain attests `(did, K, nonce)`, so one DID has one `K` on every chain. A chain reads `K` only from a record that carries A-chain post-quantum finality.
- The wire formats of the supply and `K` records are not defined here. They are reserved for a follow-up, to be specified with the same strict decoding and the same warp envelope rules as the HIP-1479 record.

### Conformance

A deployment conforms when: the Timelock is the only account able to write `AIParams` and the `SI` setters; a vote-passed `AIParams` set outside the HIP-0001 bounds is rejected; votes at a snapshot match `veSI_power * sqrt(K/100)` at that snapshot; and no HIP-0001 constitutional value is reachable by any proposal.

## Rationale

Reuse of LP-3002 and its contracts avoids a second governance design and a second audit surface. Separating `AI` emission (HIP-1479) from governance (this HIP) means a change to the token stack cannot alter how a claim is credited, and a change to emission needs only the `AIParams` write path. `xSI` is the fee-accruing form and `veSI` the voting form so that earning a yield and holding votes are distinct choices, as `LiquidLUX` and `VeVotes` already separate them.

## Security Considerations

**Vote capture.** A majority of `veSI` power can adjust HIP-0001 parameters only within their bounds. Under the proposed amendment, a parameter vote cannot change the lifetime ceiling, redirect one allocation to the other, alter the DAO vesting curve or change the mining era formula. Locking to four years, the snapshot rule and the timelock make short-lived capture expensive and visible. A long-lived majority could still favor recipients within a fixed budget through `Ceiling`, `QualityMin` or the split, or collect fees through `xSI`.

**Flash voting.** `getPastVotes` is read at a snapshot strictly in the past, and delegated power created after it does not count. Flash-loaned `AI` cannot gain votes in the same snapshot.

**Sybil and karma farming.** `K` is DID-bound and soul-bound, so splitting stake across accounts gains nothing unless each holds a verified DID. Residual risk is the integrity of the attestation providers that mint `K`; compromise of one inflates `K` for chosen DIDs, bounded by the 1000 K soft cap and the square-root scaling.

**Collateral and oracle.** A mis-weighted or manipulable asset can mint `SI` below its true value. Controls: weight at most 1.0 (proposal), oracle breaker, per-asset pause, redemption by collateral. Residual: a captured vote can list a bad asset; the timelock gives holders time to exit.

**Parameter write path.** The operator-median path of `AIParams` is the main structural risk: if it can write a HIP-0001 parameter, the DAO vote is bypassed. This HIP forbids it and the conformance test checks it.

**Cross-chain supply and `K`.** A forged supply or `K` record requires forging the A-chain post-quantum attestation, the same assumption as HIP-1479. Replay is closed by the envelope's strictly increasing sequence on each record type once those formats are defined.

## Backwards Compatibility

None. HIP-1479 named a generic governance parameters contract; this HIP names it `AIParams` and requires the Governor and Timelock as its only writers.

## Reference Implementation

`factory.hanzo.ai/luxdao/standard` (`contracts/governance`, `contracts/staking`, `contracts/liquid`, `contracts/treasury`, `contracts/ai/governance`, `contracts/ai/mining`). Lux LP-3002, LP-3062 and LP-3063.

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
