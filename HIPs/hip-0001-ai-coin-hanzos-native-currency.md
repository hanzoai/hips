---
hip: "0001"
title: AI Coin - Hanzo Network's Native Currency
author: Hanzo AI Team
type: Standards Track
category: Core
status: Final
created: 2024-12-20
updated: 2026-12-27
---


# HIP-0001: AI Coin - Hanzo Network's Native Currency

## Abstract

Hanzo Network uses `$AI` for transaction fees and compute settlement. This proposal divides the maximum native supply of `2,000,000,000,000 $AI` equally between the Hanzo DAO and fair mining through Proof of AI (PoAI). Each has its own budget and accounting rules. Neither a founder nor an operating company receives a separate allocation.

> **Allocation amendment for review.** The figures below specify the proposed Hanzo rules. Adoption requires an approved protocol release and a reconciliation of existing balances and work receipts. This text does not certify a deployed supply or authorize a transfer.

## Motivation

A supply audit must be able to answer two separate questions. How much treasury principal can the DAO spend, and how much AI have verified work claims consumed? Treating custody or a change of operator as a new allocation would count the same value twice. Separate budgets let independent reviewers check both totals against a common cap.

## Specification

### Canonical Tokenomics Parameters

| Parameter | Canonical Value |
| --- | --- |
| Symbol | `$AI` |
| Asset type | Native Hanzo Network L1 coin (18 decimals) |
| Maximum protocol supply | `2,000,000,000,000` (2T `$AI`, hard-capped) |
| Hanzo DAO (50%) | `1,000,000,000,000 $AI` (1T), subject to the DAO vesting schedule |
| Fair mining (50%) | `1,000,000,000,000 $AI` (1T), including any accepted replay |
| First mining era | At most `500,000,000,000 $AI` (500B), including replayed work |
| Budget identity | `1T + 1T = 2T $AI` |
| Mainnet network ID = chain ID | `36963` |
| Testnet network ID = chain ID | `36962` |

The network ID equals the chain ID on every Hanzo network. Operations signed for the A-chain use that network ID, so Hanzo mainnet is `36963` and Hanzo testnet is `36962`.

### Allocation and custody

The two budgets apply only to Hanzo's native asset. They do not change the allocation of LUX or ZOO. A network that credits AI under [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) draws on the same global mining budget. A bridge transfer of an existing balance consumes no additional budget.

#### DAO treasury

The DAO controls `1T $AI` through a dedicated treasury under its Governor and Timelock. A vesting release changes the amount the DAO may spend. The accounting system MUST count the principal once, including any amount already credited to a vault. Moving it to the DAO Safe MUST NOT mint it again.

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

A community DAO governs its own treasury. Support for public research under [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) requires a separate authorized disbursement. A stewardship role does not convey ownership of the Hanzo DAO budget.

#### Fair mining

The remaining `1T $AI` is the lifetime PoAI budget. Eligible work from Hanzo Industries, Inc. follows the same verification and payout rules as work from independent operators. A corporate wallet, operator registration or provider role confers no entitlement to an initial balance.

For accepted historical credits `R` and subsequent mining payouts `P`, require `R + P <= 1T $AI`. Every historical credit must consume its original epoch budget within era 0. A custody transfer, burn or unclaimed balance MUST NOT replenish an issuance budget.

### Normative Emission Rules

[HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) specifies how the A-chain accounts for the following limits across all destinations. Every amount in the calculation is an integer number of wei. One AI has `10^18` wei, so the mining budget `M` equals `10^30` wei.

For era `k >= 0`, set `EraCap(k) = floor(M / 2^(k+1))` and `EpochBudget(k) = floor(EraCap(k) / EraEpochs(k))`. The era caps start at 500B, 250B, 125B and 62.5B AI. Rounding remainders and unused allowances expire. Neither the unspent pool nor the DAO balance is the base for the next halving.

Era 0 starts at `GenesisStart`. Each era snapshots `EraSeconds` and `EraEpochs` when it starts. A change applies only to a future era. The default is 1,461 daily epochs per four-year era.

A verified claim has `work = requests * q`, where the quality score `q` lies between 0 and 100. Exclude claims below `QualityMin`. At epoch close, sum eligible work into `epochWork`. An empty or zero-work epoch pays nothing. Otherwise, for each eligible claim compute

```text
payout = min(floor(EpochBudget * work / epochWork), Ceiling * requests)
```

Use full-precision intermediates to prevent overflow. A failed verification cannot move funds. The sum of payouts MUST stay within the epoch budget.

The verified fee burned for a claim must cover its gross payout to user and provider together (`fee >= gross`). The A-chain records the burn against the task and attests to it as HIP-1479 specifies.

The ceiling limits each eligible request to at most one AI. Scheduled capacity can therefore exceed actual payouts, including in an epoch with verified work.

The proposed default divides an earned payout between user (70%) and provider (30%). Compute `user = floor(payout * UserBps / 10000)` and `provider = payout - user`. Their sum equals the gross payout. This calculation affects only eligible claims within the mining budget.

Governance assigns distinct shares of protocol fees to burns and treasury funding. The same unit of AI cannot both satisfy a burn requirement and fund a treasury transfer.

Hanzo uses `NetworkParamsV1` as the proposed registry for adjustable parameters. Changes require a DAO vote through the Timelock. The proposed activation delay is one day, with an optional Guardian veto before permissionless activation.

| Parameter | Default (Hanzo 36963) | Class | Bounds |
| --- | --- | --- | --- |
| Maximum supply | `2T $AI` (`1T` DAO + `1T` fair mining) | Constitutional | Requires a new HIP and protocol release to change |
| Vesting schedule | DAO only, `VEST_100Y` with `HALVING_4Y_ANNUAL_STEP` | Constitutional | Limited to the DAO budget |
| Era cap formula | `floor(10^30 / 2^(k+1))` wei | Constitutional | First era cap of 500B AI |
| `Ceiling` (per request, per epoch) | `1 $AI` | Governed (`NetworkParamsV1` / `PoAIParams`) | `0.001` to `1 $AI`; zero rejected |
| `QualityMin` | `0` | Governed (`NetworkParamsV1` / `PoAIParams`) | `0` to `100` |
| `UserBps` / `ProviderBps` | `7000` / `3000` | Governed (`NetworkParamsV1` / `PoAIParams`) | sum is exactly `10000` |
| `EraSeconds` | `126,230,400` (4 years) | Governed, forward-only | `1` to `8` years |
| `EraEpochs` | `1461` (daily epochs) | Governed, forward-only | `1` to `4096` |
| `ClaimTTL` | `7 days` | Governed (`NetworkParamsV1` / `PoAIParams`) | `1 hour` to `30 days` |
| `teeBonusBps` / `availability24hBps` / `availability48hBps` | `1500` / `500` / `1500` | Governed (`NetworkParamsV1`) | `tee <= 5000`; `avail <= 10000` |
| Fee & Gas (`minBaseFee`, `targetGasPer10s`, `gasLimit`, `baseFeeChangeDenominator`, block gas cost) | `25 gwei`, `500M`, `30M`, `36`, `0..1M / 200K` | Governed (`NetworkParamsV1`) | `minBaseFee > 0`, hard safety bounds |
| Validator & Staking (`minValidatorStake`, `minDelegatorStake`, `unbondCooldown`, `maxValidators`, `uptimeThresholdBps`) | `1M $AI`, `1K $AI`, `7d`, `2000`, `8000` | Governed (`NetworkParamsV1`) | `unbond 1d..90d`, `uptime 5000..10000` |
| Protocol Fee & Gov (`protocolFeeBps`, `xSIFeeShareBps`, `feeBurnBps`, `minDailyMintSI`, `mintCapBps`, `veWarmupSeconds`) | `300`, `5000`, `2500`, `10K SI`, `500`, `30d` | Governed (`NetworkParamsV1`) | `feeBurn <= 5000`, `xSI + burn <= 10000` |

Validators and settlement clients MUST reject parameter sets outside these bounds, including any attempt to enlarge or transfer an issuance budget by an ordinary fee vote. A deployment MUST reconcile its active presets against the approved supply schedule before enabling settlement.

[HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) motivates the pro-rata allocation of a bounded pool. Its flat daily issuance and reward split do not apply here.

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

## Economic Model

Compute payments, service fees and staking distributions transfer existing AI. Staking distributions may draw only from the DAO-approved fee share. Fee sinks and public-goods funding are accounted for separately from both initial allocation and mining. No activity level or payout rate is assumed.

Model access and training use the parties' agreed service prices. A service invoice alone cannot authorize a mining reward. Wrapping, vote escrow and collateralized governance positions under [HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) do not enlarge either AI budget.

An audit must distinguish reserved principal, vested treasury balances, consumed mining budgets, unspent allowances, outstanding claims, finalized transfers and burns. To reconcile custody, identify the backing of every wrapped balance and the owner of every unsettled liability. Do not add a wrapped balance to its backing or a paid claim to the issuance that funded it.

## References

- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) — RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship
- [Hanzo AI Chain (AIVM)](https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf) (2026-08-18, Hanzo Research Paper)
- [Hanzo Network Whitepaper](https://papers.hanzo.ai/network-whitepaper) (2024-10-20, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
