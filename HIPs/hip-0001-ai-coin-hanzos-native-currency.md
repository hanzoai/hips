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

The canonical native L1 supply is hard-capped at `2,000,000,000,000 $AI` (`1T` fixed genesis DAO allocation + `1T` Proof of AI mining and validator pool), superseding the earlier 1B L2 ERC-20 draft.

## Specification

### Canonical Tokenomics Parameters

| Parameter | Canonical Value |
| --- | --- |
| Symbol | `$AI` |
| Asset type | Native Hanzo Network L1 coin (18 decimals) |
| Maximum protocol supply | `2,000,000,000,000` (2T `$AI`, hard-capped) |
| DAO allocation | `1,000,000,000,000` (1T `$AI`, fixed at genesis; never mined) |
| Proof of AI mining & validator allocation | `1,000,000,000,000` (1T `$AI`, earned strictly by proved work) |
| Mainnet Chain ID | `36963` |
| Testnet Chain ID | `36962` |

### Genesis Reference-Price & Daily Supply Schedule (`$AI Genesis`)

The public-sale pool is drawn from the `1,000,000,000,000 $AI` (`1T`) DAO allocation (distinct from the protocol's `2T` hard supply cap). Unsold daily supply never rolls over into subsequent windows.

| Parameter | Canonical Value |
| --- | --- |
| Public-sale pool ceiling | `1,000,000,000,000 $AI` (`1T` DAO allocation) |
| Initial reference price (Day 0) | `$0.00001` per `$AI` (`1e13` USD18) |
| Initial allocation per USD | `100,000 $AI` |
| Initial implied FDV (arithmetic) | `$20M` |
| Daily price increment | `+$0.0000001` (`+1%` of initial reference price per day, simple) |
| Pricing windows | `369` (Day `0` through Day `368`) |
| Final reference price (Day 368) | `$0.0000468` per `$AI` (`468e11` USD18) |
| Final implied FDV (arithmetic) | `$93.6M` |
| Day 0 supply cap | `10%` of sale pool (`100B $AI`; `$1,000,000` USD cap at Day 0 price) |
| Days 1–368 supply curve | Remaining `90%` (`900B $AI`) via inverse-price taper (`~5.79B` on Day 1 → `~1.25B` on Day 368; steady `~$58,465/day` USD cap; zero rollover) |
| Resale restriction / lockup | Fixed `182` days (`26` weeks) per independent delivery tranche; locked `$AI` may be spent directly on allowlisted Hanzo compute billing contracts while peer transfers remain blocked |

*Note: Implied FDV figures are arithmetic products of the scheduled reference price and the 2T hard supply cap; they are not independently established market valuations or projected returns. Secondary markets trade independently in parallel.*

### Protocol Issuance & Distribution

```yaml
Protocol Supply (Hard Cap: 2,000,000,000,000 $AI):
  DAO Allocation: 50% (1,000,000,000,000 $AI)
    - Fixed at genesis; can never be mined
    - Funds public genesis distribution (sub-allocation ceiling distinct from 2T max supply),
      ecosystem grants, liquidity, and protocol treasury under Hanzo DAO governance

  Proof of AI Mining & Validator Pool: 50% (1,000,000,000,000 $AI)
    - Earned strictly via verifiable compute, training, and validator work
    - Halving eras (4-year nominal era length; Era k cap = POOL * 2^-(k+1))
```

### Normative Emission Rules

This section is normative. It governs every `$AI` emitted by Proof of AI on every network; no other HIP, contract, or deployment may define a different pool, rate, split, burn, or era schedule. Mechanism, record formats and cross-chain enforcement are specified by [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md).

**Reward.** A verified request with quality `q` in `0..100` earns `gross = Rate * q / 100`, rounded down, with `Rate` = 0.01 `$AI` by default. A claim with `q` below `QualityMin` earns nothing.

**Split.** `burn = gross * BurnBps / 10000` is taken first, rounded down. `net = gross - burn`. `user = net * UserBps / 10000`, rounded down. `provider = net - user`, so `burn + user + provider = gross` exactly. Defaults: `BurnBps` 1000, `UserBps` 7000, `ProviderBps` 3000. The burned amount is never credited to anyone, and it counts against the era cap as emission.

**Eras.** Era `k` (from 0) may emit at most `POOL * 2^-(k+1)` where `POOL` = 1T `$AI`, rounded down. Unspent cap never rolls over. Era 0 begins at the network's `GenesisStart`. Each era's length is the `EraSeconds` in force when that era began; a change applies from the next era only. The sum of all era caps is below `POOL`, so total supply never exceeds 2T.

**Parameters.**

| Parameter | Default | Class | Bounds |
| --- | --- | --- | --- |
| Maximum supply | 2T `$AI` | Constitutional | none; changes only by a new HIP and release |
| DAO allocation | 1T `$AI`, fixed at genesis, never mined | Constitutional | none |
| Proof-of-AI pool | 1T `$AI` | Constitutional | none |
| Era cap formula | `POOL * 2^-(k+1)` | Constitutional | none |
| `Rate` | 0.01 `$AI` | Governed | 0.001 to 1 `$AI` |
| `QualityMin` | 0 | Governed | 0 to 100 |
| `UserBps` / `ProviderBps` | 7000 / 3000 | Governed | sum is exactly 10000 |
| `BurnBps` | 1000 | Governed | 0 to 5000 |
| `EraSeconds` | 126,230,400 (4 years) | Governed, forward-only | 1 to 8 years |
| `ClaimTTL` | 7 days | Governed | 1 hour to 30 days |

Every governed parameter MUST be changed only by an on-chain DAO vote, as HIP-1479 specifies. An implementation MUST reject a parameter set outside the bounds above, even when the vote passed.

**Supersession.** HIP-0096's emission schedule, 1,000,000 `$AI` per day pool, inflation caps, and 70/20/10 split are void. Any 1B-supply, per-receipt, or per-compute-minute reward schedule in a contract or document is void.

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

Training and inference rewards follow the Normative Emission Rules above. The reference computation is:

```solidity
// Illustrative; the canonical implementation is the Proof-of-AI precompile (HIP-1479).
uint256 gross = rate * qualityScore / 100;      // rate = 0.01 ether by default
uint256 burn  = gross * burnBps / 10000;        // 10%, taken first, counts against the era cap
uint256 net   = gross - burn;
uint256 user  = net * userBps / 10000;          // 70% of net to the user providing data
uint256 prov  = net - user;                     // remainder (30% of net) to the compute provider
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
POAI_MINING_POOL = 1_000_000_000_000  # 1T $AI hard-capped mining & validator pool
ERA_YEARS = 4

def calculate_era_and_annual_emission(era: int) -> tuple[float, float]:
    """
    4-year halving eras bounded strictly by the 1T $AI PoAI pool:
    Era k cap = POOL * 2^-(k+1); zero terminal inflation beyond the 2T hard cap.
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

```solidity
contract AIBurn {
    uint256 public totalBurned;
    
    // Automatic burns
    uint256 constant TRAINING_BURN_RATE = 10; // 10% of training rewards
    uint256 constant COMPUTE_BURN_RATE = 5;   // 5% of compute payments
    uint256 constant GOVERNANCE_BURN_RATE = 100; // 100% of failed proposals
    
    function burnFromTraining(uint256 amount) internal {
        uint256 burnAmount = amount * TRAINING_BURN_RATE / 100;
        AI.burn(burnAmount);
        totalBurned += burnAmount;
    }
    
    function burnFromCompute(uint256 amount) internal {
        uint256 burnAmount = amount * COMPUTE_BURN_RATE / 100;
        AI.burn(burnAmount);
        totalBurned += burnAmount;
    }
}
```

### Staking Rewards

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
- Fixed maximum supply
- Deflationary emission schedule
- Multiple burn mechanisms
- Staking locks supply
- Vesting schedules

### Price Stability Mechanisms

1. **HMM DEX**: Native liquidity pools
2. **Treasury Reserves**: DAO can provide liquidity
3. **Dynamic Fees**: Adjust based on network usage
4. **Burn Rate**: Increases with usage

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).