---
hip: "0001"
title: AI Coin - Hanzo Network's Native Currency
author: Hanzo AI Team
type: Standards Track
category: Core
status: Final
created: 2024-12-20
updated: 2026-12-12
---


# HIP-0001: AI Coin - Hanzo Network's Native Currency

## Abstract

This proposal defines the `$AI` coin, Hanzo Network's native Layer-1 cryptocurrency that powers the open AI compute economy. `$AI` serves as native gas and settlement currency on Hanzo Network (`Chain ID 36963` mainnet / `36962` testnet), incentivizes compute providers and validators via Proof of AI (PoAI), enables AI service payments, and governs the Hanzo Network protocol.

The canonical native L1 supply is hard-capped at `1,000,000,000,000 $AI` (1T), and 100% of it is fair-mined through Proof of AI. There is no premine, no DAO or treasury allocation at genesis, no ICO, and no auction. This supersedes the earlier 1B L2 ERC-20 draft and the earlier 2T draft that reserved half the supply for a genesis DAO allocation.

## Specification

### Canonical Tokenomics Parameters

| Parameter | Canonical Value |
| --- | --- |
| Symbol | `$AI` |
| Asset type | Native Hanzo Network L1 coin (18 decimals) |
| Maximum protocol supply | `1,000,000,000,000` (1T `$AI`, hard-capped) |
| Premine / DAO allocation / sale | none |
| Emission | 100% by Proof of AI, fair-mined |
| Mainnet network ID = chain ID | `36963` |
| Testnet network ID = chain ID | `36962` |

The network ID equals the chain ID on every Hanzo network. Operations signed for the A-chain use that network ID, so Hanzo mainnet is `36963` and Hanzo testnet is `36962`.

### Fair Launch

There is no genesis sale. The `$AI` Genesis reference-price and daily-supply schedule of earlier drafts is void. The DAO and the treasury own zero `$AI` at genesis and are funded only by their DAO-set share of protocol fees. The genesis Governor and Timelock hold no `$AI` and receive fee flows only.

**Genesis invariant.** Total supply at genesis equals the replay-minted amount `R` only: the balances reproduced from verified earlier mining, and nothing else. For all later time, `R + sum(all future emission) <= 1T`. The A-chain counts `R` against the eras that the replayed work belongs to, so the invariant follows from the era caps below and is enforced by the ledger of [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md).

### Protocol Issuance & Distribution

```yaml
Protocol Supply (Hard Cap: 1,000,000,000,000 $AI):
  Proof of AI emission: 100%
    - Earned strictly via verifiable compute, training, and validator work
    - Halving eras (4-year nominal era length; Era k cap = 1T * 2^-(k+1))
  DAO and treasury: funded only by a DAO-set share of protocol fees
```

### Normative Emission Rules

This section is normative. It governs every `$AI` emitted by Proof of AI on every network; no other HIP, contract, or deployment may define a different pool, rate, split, or era schedule. Mechanism, record formats and cross-chain enforcement are specified by [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md).

**Eras and epochs.** Era `k` (from 0) may emit at most `EraCap(k) = 1T * 2^-(k+1)`, rounded down (era 0 is 500B). Each era is divided into `EraEpochs` epochs. An epoch may emit at most `EpochBudget = EraCap(k) / EraEpochs`, rounded down. Unspent cap never rolls over. Era 0 begins at the network's `GenesisStart`. Each era keeps the `EraSeconds` and `EraEpochs` in force when that era began; a change applies from the next era only. The caps sum to less than 1T.

**Pro-rata payout.** A verified claim covers `requests` requests at quality `q` in `0..100`, and has `work = requests * q`. When an epoch closes, with `epochWork` the sum of verified work in it:

```
payout = min( EpochBudget * work / epochWork , Ceiling * requests )
```

rounded down. A claim with `q` below `QualityMin` earns nothing. Budget not paid out in an epoch is not minted and is not carried: it stays in the pool and is never emitted. The earlier fixed 0.01 `$AI` per request is not the rule.

**Fee rule.** A claim mints only if the fee burned for it covers its gross emission, user and provider together (`fee >= gross`), so emission is a rebate on paid compute and never a subsidy. The burn is recorded on the A-chain task ledger and attested in the record, as HIP-1479 specifies. There is no minimum task fee and no parameter for one.

**Most of each epoch's budget goes unminted, by design.** `Ceiling` is at most 1 `$AI` per request and cannot be zero. At the current request volume, `Ceiling * requests` is far below `EpochBudget`, so the payout is the ceiling term for nearly every claim and most of each epoch's budget is never minted. Unpaid budget is not minted and is not carried. Supply grows only with verified work, never with the schedule.

**Split.** `user = payout * UserBps / 10000`, rounded down. `provider = payout - user`, so `user + provider = payout` exactly. Default proposal: 70% user, 30% provider.

**No emission burn.** Emission is never burned. Protocol fees are burned: a DAO-set share of protocol fees is burned, and a DAO-set share funds the DAO and treasury. Both shares are bounded and held in the fee contracts, not in the emission mechanism.

**Parameters.** Defaults marked proposal are proposals for the owner.

| Parameter | Default | Class | Bounds |
| --- | --- | --- | --- |
| Maximum supply | 1T `$AI` | Constitutional | none; changes only by a new HIP and release |
| Premine, DAO allocation, sale | none | Constitutional | none |
| Era cap formula | `1T * 2^-(k+1)` | Constitutional | none |
| `Ceiling` (per request, per epoch) | 1 `$AI` (the upper bound; proposal) | Governed | 0.001 to 1 `$AI`; zero is not allowed |
| `QualityMin` | 0 | Governed | 0 to 100 |
| `UserBps` / `ProviderBps` | 7000 / 3000 | Governed | sum is exactly 10000 |
| `EraSeconds` | 126,230,400 (4 years) | Governed, forward-only | 1 to 8 years |
| `EraEpochs` | 1461 (daily epochs; proposal) | Governed, forward-only | 1 to 4096 |
| `ClaimTTL` | 7 days | Governed | 1 hour to 30 days |
| Fee-burn share | owner to set | Governed, in the fee contracts | bounded by those contracts |
| DAO fee share | owner to set | Governed, in the fee contracts | bounded by those contracts |

Every governed parameter MUST be changed only by an on-chain DAO vote, as HIP-1479 specifies. An implementation MUST reject a parameter set outside the bounds above, even when the vote passed.

**Supersession.** [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) is superseded. Its idea of a fixed pool divided pro-rata among contributors by verified weight is the basis of the epoch-budget mechanism here, and is credited to it. Its emission schedule, 1,000,000 `$AI` per day pool, inflation caps and 70/20/10 split are void. Any 1B-supply, 2T-supply, per-receipt, or per-compute-minute reward schedule in a contract or document is void, as is any DAO allocation, vesting or stream of `$AI`.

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
POAI_MINING_POOL = 1_000_000_000_000  # 1T $AI hard cap; all of it is mined
ERA_YEARS = 4

def calculate_era_and_annual_emission(era: int) -> tuple[float, float]:
    """
    4-year halving eras bounded strictly by the 1T $AI PoAI pool:
    Era k cap = POOL * 2^-(k+1); zero terminal inflation beyond the 1T hard cap.
    """
    era_cap = POAI_MINING_POOL * (2 ** -(era + 1))
    return era_cap, era_cap / ERA_YEARS

# Era 0 (Years 1-4):   500B $AI era cap  (~125B $AI/year)
# Era 1 (Years 5-8):   250B $AI era cap  (~62.5B $AI/year)
# Era 2 (Years 9-12):  125B $AI era cap  (~31.25B $AI/year)
# Era 3 (Years 13-16): 62.5B $AI era cap (~15.625B $AI/year)
# Era 4 (Years 17-20): 31.25B $AI era cap (~7.8125B $AI/year)
# Asymptotic sum across all eras = 1,000,000,000,000 $AI (no terminal tail emission)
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
- Fixed maximum supply (1T, fair-mined)
- Halving emission schedule
- A DAO-set share of protocol fees is burned
- Staking locks supply

### Price Stability Mechanisms

1. **HMM DEX**: Native liquidity pools
2. **Treasury**: funded only by the DAO fee share; owns no `$AI` at genesis
3. **Dynamic Fees**: Adjust based on network usage
4. **Fee Burn**: scales with fee volume

## References

- [Hanzo AI Chain (AIVM)](https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf) (2026-08-18, Hanzo Research Paper)
- [Hanzo Network Whitepaper](https://papers.hanzo.ai/network-whitepaper) (2024-10-20, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).