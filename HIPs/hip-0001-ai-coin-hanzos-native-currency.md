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

This proposal defines the `$AI` coin, Hanzo Network's native Layer-1 cryptocurrency that powers the open AI compute economy. `$AI` serves as native gas and settlement currency on Hanzo Network (`Chain ID 36963` mainnet / `36962` testnet), incentivizes compute providers and validators via Proof of AI (PoAI), enables AI service payments, and governs the Hanzo Network protocol.

The canonical native L1 supply is hard-capped at `2,000,000,000,000 $AI` (`2T`), aligned with the `2T` supply architecture of Lux (`96369`, LP-3050) and Zoo (`200200`, ZIP-0035): `1,000,000,000,000 $AI` (`50%`) locked in a 100-year DAO vesting vault (`LinearVestingVaultV1`, `VEST_100Y`, `Curve.HALVING_4Y_ANNUAL_STEP`), `100,000,000,000 $AI` (`5%`) locked in a 4-year linear operating-company vesting vault (`VEST_4Y`, `Curve.LINEAR`, beneficiary **Hanzo Industries, Inc.** on Hanzo `36963`, **Lux Industries, Inc.** on Lux `96369`, **Zoo Industries, Inc.** on Zoo `200200`), and `900,000,000,000 $AI` (`45%`) reserved for the fair-mined Proof-of-AI pool (`Era 0 = 450B`, 4-year halvings, asymptotic sum = `900B`). Protocol parameters across LUX, ZOO, and HANZO are governed through the canonical `NetworkParamsV1` registry, and vested `$AI` may be claimed in one transaction into a 4-year rolling `veSI` position via `AutoVeLockFactory`.

## Specification

### Canonical Tokenomics Parameters

| Parameter | Canonical Value |
| --- | --- |
| Symbol | `$AI` |
| Asset type | Native Hanzo Network L1 coin (18 decimals) |
| Maximum protocol supply | `2,000,000,000,000` (2T `$AI`, hard-capped) |
| DAO / Ecosystem allocation (50%) | `1,000,000,000,000` (1T `$AI`, `VEST_100Y`, `Curve.HALVING_4Y_ANNUAL_STEP`) |
| Company allocation (5%) | `100,000,000,000` (100B `$AI`, `VEST_4Y`, `Curve.LINEAR` — Hanzo Industries, Inc.) |
| Proof-of-AI fair-mined pool (45%) | `900,000,000,000` (900B `$AI`, Era 0 = `450B`, 4-year halving eras) |
| Exact hard-cap sum | `1T + 100B + 900B = 2,000,000,000,000 $AI` (zero terminal inflation) |
| Mainnet network ID = chain ID | `36963` |
| Testnet network ID = chain ID | `36962` |

The network ID equals the chain ID on every Hanzo network. Operations signed for the A-chain use that network ID, so Hanzo mainnet is `36963` and Hanzo testnet is `36962`.

### Supply Allocation, Vesting Curves, and Two-Safe Custody

Every network in the Lux / Zoo / Hanzo tri-network architecture (`lux.network` `96369`, `zoo.network` `200200`, `hanzo.network` `36963`) shares the `2T` hard supply cap and an identical **two-Safe custody topology**, with both Safes bootstrapped `1-of-1` under `0x9011E888251AB053B7bD1cdB598Db4f9DEd94714`:

1. **DAO Safe (`1/1 0x9011` bootstrap)**: receives the `50%` (`1T`) DAO allocation and rotates/transfers authority to **Zoo Labs Foundation Inc.** / on-chain DAO governance (`Governor` + `Timelock` `0x940fDFaEF5707529f868C777352917850A5F7339` on chain `36963`), governed under the 501(c)(3) UPMIFA stewardship, Mission-Steward Veto, and `1%–3%` Fee-Recycle Endowment rules of [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md).
2. **Company Safe (`1/1 0x9011` bootstrap)**: receives the `5%` (`100B`, `VEST_4Y`) operating-company allocation and rotates/transfers authority to the respective operating company on each network: **Hanzo Industries, Inc.** (`0xf20a4A55C634F793CB69173768Dd948B15A65915` on Hanzo `36963`, `$AI`), **Lux Industries, Inc.** (Lux `96369`, `$LUX`), and **Zoo Industries, Inc.** (Zoo `200200`, `$ZOO`).

| Bucket | Share | Amount (`$AI`) | Contract & Curve | Duration Preset | Beneficiary / Rotation Path |
| --- | --- | --- | --- | --- | --- |
| DAO / Ecosystem Vault | `50%` | `1,000,000,000,000` (1T) | `LinearVestingVaultV1` (`Curve.HALVING_4Y_ANNUAL_STEP`) | `VEST_100Y` (`3,155,760,000s`, 25 × 4y eras) | DAO Safe (`1/1 0x9011`) -> Zoo Labs Foundation Inc. / DAO (`Governor` + `Timelock`) |
| Operating Company Vault | `5%` | `100,000,000,000` (100B) | `LinearVestingVaultV1` (`Curve.LINEAR`) | `VEST_4Y` (`126,230,400s`, 1,461 days) | Company Safe (`0xf20a4A55C634F793CB69173768Dd948B15A65915`, `1/1 0x9011`) -> Hanzo Industries, Inc. (`36963`) / Lux Industries, Inc. (`96369`) / Zoo Industries, Inc. (`200200`) |
| Fair-Mined PoAI Pool | `45%` | `900,000,000,000` (900B) | A-chain PoAI precompile (`0x0300...0000`) | 4-year halving eras (`Era 0 = 450B`) | Compute users (`70%`) & providers (`30%`), governance-adjustable |
| **Total Hard Cap** | **`100%`** | **`2,000,000,000,000` (2T)** | Non-upgradeable invariants | Hard-capped | Zero minting above `2T` |

**Vesting Curves and Duration Presets.** `LinearVestingVaultV1` supports four pure-integer curves and three canonical duration presets (`VEST_4Y = 126,230,400s`, `VEST_10Y = 315,576,000s`, `VEST_100Y = 3,155,760,000s`):

- **`Curve.HALVING_4Y_ANNUAL_STEP`** (default for `VEST_100Y` DAO vault): outer 4-year halving super-cycle (`VEST_4Y = 126,230,400s`, Era `k` = `allocation / 2^(k+1)`) nested with 4 annual `2^(-1/4)` step-down sub-cycles (`YEAR_SECONDS = 31,557,600s`) using exact integer basis-point weights `[3182, 2676, 2250, 1892]` (sum = `10,000` bps exact): Year 1 = `15.91%`, Year 2 = `13.38%` (cum `29.29%`), Year 3 = `11.25%` (cum `40.54%`), Year 4 = `9.46%` (cum exact `50.00%`), Year 5 = `7.955%` (exact `0.5x` Year 1, cum `57.955%`), Year 8 = `75.00%`, Year 12 = `87.50%`, with residual dust (`1/2^25`) released cleanly at `START + DURATION` (`100.00%`).
- **`Curve.HALVING_4Y`**: pure 4-year halving (`allocation / 2^(k+1)` per 4-year era, linear within each era, dust released cleanly at `START + DURATION`).
- **`Curve.HALVING_1Y`**: annual halving (`0.5x` every `YEAR_SECONDS = 31,557,600s`: Year 1 = `50.00%`, Year 2 = `75.00%`, Year 3 = `87.50%`, Year 4 = `93.75%`, Year 7 = `99.21875%`, with residual dust released cleanly at `START + DURATION` — e.g. `1/1024 = 0.0977%` at `VEST_10Y` or `1/2^100` at `VEST_100Y`, including LUX's `2020-01-01T00:00:00Z` anchor `1577836800`).
- **`Curve.LINEAR`**: straight-line linear vesting over `DURATION` (used for the `5%` / `VEST_4Y` operating-company vault: Hanzo Industries, Inc. / Lux Industries, Inc. / Zoo Industries, Inc.).

| Curve / Preset | Duration | Year 1 | Year 2 | Year 3 | Year 4 | Year 7 | Completion (`START + DURATION`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `HALVING_4Y_ANNUAL_STEP` (100y DAO) | `VEST_100Y` (`3,155,760,000s`) | `15.91%` | `29.29%` | `40.54%` | `50.00%` | `70.27%` | `100.00%` (Year 100 dust released) |
| `HALVING_1Y` (10y / 100y) | `VEST_10Y` (`315,576,000s`) / `VEST_100Y` | `50.00%` | `75.00%` | `87.50%` | `93.75%` | `99.21875%` | `100.00%` (final `1/1024` dust at `VEST_10Y`) |
| `HALVING_4Y` (pure 4y halving) | `VEST_100Y` (`25 × 4y` eras) | `12.50%` | `25.00%` | `37.50%` | `50.00%` | `68.75%` | `100.00%` (Year 100 dust released) |
| `LINEAR` (4y Operating Company) | `VEST_4Y` (`126,230,400s`) | `25.00%` | `50.00%` | `75.00%` | `100.00%` | `100.00%` | `100.00%` at Year 4 |

All vaults are non-upgradeable with no admin override, support beneficiary-only `transferBeneficiary` for Safe rotation, and expose beneficiary-only `releaseAndAutoStake(IVeLocker)` for 1-click claiming directly into an `AutoVeLockFactory` per-account `VeLocker.sweep()` (`AI -> WAI -> SI -> 4-year rolling veSI`).

**Genesis replay invariant.** Replayed historic Proof-of-AI mining balances (`R`) count strictly against Era 0 of the `900B` PoAI pool, so `R + sum(all future PoAI emission) <= 900B` and `DAO (1T) + Company (100B) + PoAI (<= 900B) <= 2T` at all times, enforced jointly by the vesting vaults and the A-chain ledger of [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md).

### Protocol Issuance & Distribution

```yaml
Protocol Supply (Hard Cap: 2,000,000,000,000 $AI):
  DAO / Ecosystem Vault: 50% (1,000,000,000,000 $AI)
    - Non-upgradeable VEST_100Y LinearVestingVaultV1 (Curve.HALVING_4Y_ANNUAL_STEP)
    - Beneficiary: DAO Safe (1/1 0x9011 bootstrap -> Zoo Labs Foundation Inc. / DAO Timelock; HIP-1503)
  Operating Company Vault: 5% (100,000,000,000 $AI)
    - Non-upgradeable VEST_4Y LinearVestingVaultV1 (Curve.LINEAR)
    - Beneficiary: Company Safe (0xf20a4A55C634F793CB69173768Dd948B15A65915, 1/1 0x9011 -> Hanzo Industries, Inc.)
  Proof-of-AI Fair-Mined Pool: 45% (900,000,000,000 $AI)
    - Earned strictly via verifiable compute, training, and validator work
    - 4-year halving eras (Era k cap = 900B * 2^-(k+1); Era 0 = 450B; asymptotic sum = 900B)
```

### Normative Emission Rules

This section is normative. It governs every `$AI` emitted by Proof of AI on every network; no other HIP, contract, or deployment may define a different pool, rate, split, or era schedule. Mechanism, record formats and cross-chain enforcement are specified by [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md).

**Eras and epochs.** Era `k` (from 0) may emit at most `EraCap(k) = 900B * 2^-(k+1)`, rounded down (Era 0 is `450B $AI`). Each era is divided into `EraEpochs` epochs. An epoch may emit at most `EpochBudget = EraCap(k) / EraEpochs`, rounded down. Unspent cap never rolls over. Era 0 begins at the network's `GenesisStart`. Each era keeps the `EraSeconds` and `EraEpochs` in force when that era began; a change applies from the next era only. The caps sum asymptotically to `900B $AI` (strictly below `900B` in finite eras), keeping total protocol supply at or below `2T $AI`.

**Pro-rata payout.** A verified claim covers `requests` requests at quality `q` in `0..100`, and has `work = requests * q`. When an epoch closes, with `epochWork` the sum of verified work in it:

```
payout = min( EpochBudget * work / epochWork , Ceiling * requests )
```

rounded down. A claim with `q` below `QualityMin` earns nothing. Budget not paid out in an epoch is not minted and is not carried: it stays in the pool and is never emitted. The earlier fixed 0.01 `$AI` per request is not the rule.

**Fee rule.** A claim mints only if the fee burned for it covers its gross emission, user and provider together (`fee >= gross`), so emission is a rebate on paid compute and never a subsidy. The burn is recorded on the A-chain task ledger and attested in the record, as HIP-1479 specifies. There is no minimum task fee and no parameter for one.

**Most of each epoch's budget goes unminted, by design.** `Ceiling` is at most 1 `$AI` per request and cannot be zero. At the current request volume, `Ceiling * requests` is far below `EpochBudget`, so the payout is the ceiling term for nearly every claim and most of each epoch's budget is never minted. Unpaid budget is not minted and is not carried. Supply grows only with verified work, never with the schedule.

**Split.** `user = payout * UserBps / 10000`, rounded down. `provider = payout - user`, so `user + provider = payout` exactly. Default proposal: 70% user, 30% provider.

**No emission burn.** Emission is never burned. Protocol fees are burned: a DAO-set share of protocol fees is burned, and a DAO-set share funds the DAO and treasury. Both shares are bounded and held in the fee contracts, not in the emission mechanism.

**Parameters.** Every network-wide governance-adjustable parameter across LUX (`96369`), ZOO (`200200`), and HANZO (`36963`) lives in the canonical `NetworkParamsV1` registry (`hanzoai/contracts`, `src/governance/NetworkParamsV1.sol`), updated solely by the DAO `Timelock` with a mandatory `ACTIVATION_DELAY = 1 days`, permissionless `activate()`, and optional `Guardian` veto prior to activation.

| Parameter | Default (Hanzo 36963) | Class | Bounds |
| --- | --- | --- | --- |
| Maximum supply | `2T $AI` (`1T` DAO + `100B` Hanzo Industries, Inc. + `900B` PoAI) | Constitutional | none; changes only by a new HIP and release |
| Vesting schedules | `1T` `VEST_100Y` `HALVING_4Y_ANNUAL_STEP`; `100B` `VEST_4Y` `LINEAR` | Constitutional | immutable in `LinearVestingVaultV1` |
| Era cap formula | `900B * 2^-(k+1)` (`Era 0 = 450B`) | Constitutional | `era0Cap <= 500B` in `NetworkParamsV1` |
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

Every governed parameter MUST be changed only by an on-chain DAO vote routed through the `Timelock`, as [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) specifies. `NetworkParamsV1` emits indexed `ParamsScheduled`, `ParamsActivated`, and `ParamsVetoed` events so `hanzod` validators, `lux-bridge`, `explorer`, and Thinking Nodes ([HIP-0113](./hip-0113-cognitive-sidecar-and-hanzo-engine-provider-runtime.md)) read live governance-approved parameters from one canonical contract across LUX, ZOO, and HANZO. An implementation MUST reject any parameter set outside the hard bounds above, even when a vote passed.

**Supersession.** [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) is superseded. Its idea of a fixed pool divided pro-rata among contributors by verified weight is the basis of the epoch-budget mechanism here, and is credited to it. Its emission schedule, 1,000,000 `$AI` per day pool, inflation caps and 70/20/10 split are void. Any 1B-supply, interim 1T-only draft, per-receipt, or per-compute-minute reward schedule in a contract or document is superseded by the canonical `2T` split (`1T` DAO `VEST_100Y` halving + `100B` Hanzo Industries, Inc. `VEST_4Y` linear + `900B` PoAI pool).

### Token Utility

#### 1. Compute Payments

```solidity
contract ComputePayments {
    uint256 constant BASE_RATE = 0.001 ether; // 0.001 $AI per GPU-second
    
    function payForCompute(
        address provider,
        uint256 computeUnits,
        uint8 qualityTier
    ) external {
        uint256 cost = BASE_RATE * computeUnits * qualityTier;
        require(AI.transferFrom(msg.sender, provider, cost));
        
        emit ComputePurchased(msg.sender, provider, computeUnits, cost);
    }
}
```

#### 2. Training Rewards

Training and inference rewards follow the Normative Emission Rules above: they are paid when an epoch closes, pro-rata by verified work, capped per request. The reference computation is:

```solidity
// Illustrative; the canonical implementation is the Proof-of-AI precompile (HIP-1479).
uint256 payout   = min(epochBudget * work / epochWork, ceiling * requests);
uint256 toUser   = payout * userBps / 10000;    // 70% by default proposal
uint256 toProv   = payout - toUser;             // remainder to the compute provider
```

#### 3. Model Access Fees

```yaml
Inference Pricing (per 1K tokens):
  Small Models (7B): 0.001 $AI
  Medium Models (32B): 0.01 $AI
  Large Models (175B): 0.1 $AI
  
Training Costs:
  Fine-tuning: 0.1 $AI per epoch
  Custom training: 10 $AI per run
  Embeddings: 0.0001 AI per vector
```

#### 4. Governance Rights

```solidity
contract AIGovernance {
    mapping(address => uint256) public stakedAI;
    mapping(address => uint256) public votingPower;
    
    function stake(uint256 amount) external {
        AI.transferFrom(msg.sender, address(this), amount);
        stakedAI[msg.sender] += amount;
        
        // Voting power = sqrt(staked AI) for quadratic voting
        votingPower[msg.sender] = sqrt(stakedAI[msg.sender]);
    }
    
    function propose(ProposalType pType, bytes calldata data) external {
        require(votingPower[msg.sender] >= 1000, "Insufficient voting power");
        // Create proposal logic
    }
}
```

### Proof of Compute Mining

```python
class ProofOfCompute:
    """
    Mining mechanism where providers earn AI for compute contributions
    """
    def mine_block(self, provider, compute_proof):
        # Verify compute was performed
        if self.verify_compute(compute_proof):
            # Calculate reward based on difficulty
            reward = self.calculate_reward(
                compute_proof.operations,
                compute_proof.quality,
                self.current_difficulty
            )
            
            # Mint AI tokens to provider
            self.mint_tokens(provider, reward)
            
            # Adjust difficulty for next epoch
            self.adjust_difficulty()
```

### Emission Schedule

```python
HARD_CAP = 2_000_000_000_000          # 2T $AI exact hard cap (aligned with LUX & ZOO)
DAO_ALLOCATION = 1_000_000_000_000    # 1T $AI (50%): VEST_100Y HALVING_4Y_ANNUAL_STEP
COMPANY_ALLOCATION = 100_000_000_000  # 100B $AI (5%): VEST_4Y LINEAR (Hanzo Industries, Inc.)
POAI_MINING_POOL = 900_000_000_000    # 900B $AI (45%): fair-mined PoAI pool
ERA_YEARS = 4

assert DAO_ALLOCATION + COMPANY_ALLOCATION + POAI_MINING_POOL == HARD_CAP

def calculate_era_and_annual_emission(era: int) -> tuple[float, float]:
    """
    4-year halving eras bounded strictly by the 900B $AI PoAI pool:
    Era k cap = POAI_MINING_POOL * 2^-(k+1); zero terminal inflation beyond the 2T hard cap.
    """
    era_cap = POAI_MINING_POOL * (2 ** -(era + 1))
    return era_cap, era_cap / ERA_YEARS

# Era 0 (Years 1-4):   450B $AI era cap   (~112.5B $AI/year)
# Era 1 (Years 5-8):   225B $AI era cap   (~56.25B $AI/year)
# Era 2 (Years 9-12):  112.5B $AI era cap (~28.125B $AI/year)
# Era 3 (Years 13-16): 56.25B $AI era cap (~14.0625B $AI/year)
# Era 4 (Years 17-20): 28.125B $AI era cap (~7.03125B $AI/year)
# Asymptotic sum across all eras = 900,000,000,000 $AI (1T + 100B + 900B == 2T exact)
```

### Burn Mechanisms

Emission is never burned. A DAO-set share of protocol fees is burned, held and applied in the fee contracts. The share is bounded and changes only by an on-chain DAO vote. Failed governance proposals burn their deposit, as the governor specifies.

### Staking Rewards

Staking rewards are paid only from the DAO-set fee share, never from emission. The tier figures below are illustrative and non-normative.

```yaml
Staking Tiers:
  Bronze (100 $AI):
    - APY: 5%
    - Compute discount: 5%
    - Governance weight: 1x
    
  Silver (1,000 $AI):
    - APY: 10%
    - Compute discount: 10%
    - Governance weight: 1.5x
    
  Gold (10,000 $AI):
    - APY: 15%
    - Compute discount: 15%
    - Governance weight: 2x
    
  Platinum (100,000 $AI):
    - APY: 20%
    - Compute discount: 20%
    - Governance weight: 3x
```

## Economic Model

### Supply and Demand

**Demand Drivers:**
- Compute purchases for AI inference/training
- Model access fees
- Governance participation
- Staking for rewards
- Speculation and investment

**Supply Controls:**
- Fixed maximum supply (`2T $AI` hard cap: `1T` DAO `VEST_100Y` halving + `100B` Hanzo Industries, Inc. `VEST_4Y` linear + `900B` PoAI pool)
- 4-year halving emission schedule and annual-stepped DAO halving
- A DAO-set share of protocol fees is burned (`NetworkParamsV1`, capped at `50%`)
- 1-click rolling 4-year `veSI` staking via `AutoVeLockFactory` (`LinearVestingVaultV1.releaseAndAutoStake`)

### Price Stability Mechanisms

1. **HMM DEX**: Native liquidity pools
2. **DAO & Operating Company Vaults**: Non-upgradeable `LinearVestingVaultV1` vaults plus DAO fee share
3. **Dynamic Fees**: Governance-adjustable `NetworkParamsV1` fee/gas bounds across LUX, ZOO, and HANZO
4. **Fee Burn**: Scales with protocol fee volume

## References

- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) — RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship
- [Hanzo AI Chain (AIVM)](https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf) (2026-08-18, Hanzo Research Paper)
- [Hanzo Network Whitepaper](https://papers.hanzo.ai/network-whitepaper) (2024-10-20, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).