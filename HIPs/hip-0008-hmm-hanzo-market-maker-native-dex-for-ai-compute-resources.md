---
hip: "0008"
title: HMM (Hamiltonian Market Maker) - Constant-Product Exchange and Compute Scarcity Pricing
author: Hanzo AI Team
type: Standards Track
category: Core
status: Final
created: 2025-01-09
requires: HIP-0000, HIP-0001
---

# HIP-0008: HMM (Hamiltonian Market Maker) - Constant-Product Exchange and Compute Scarcity Pricing

## Abstract

This proposal specifies the **Hamiltonian Market Maker (HMM)** and the companion **Decentralized Compute Scarcity Potential** across the Lux and Hanzo stack. HMM is a minimal, integer-only, constant-product automated market maker governed by the logarithmic Hamiltonian $H(x, y) = \ln x + \ln y$ ($xy = k$) with symmetric 50/50 two-asset pools at genesis. Compute utilization pricing is strictly decoupled from token exchange and governed by a separate logarithmic scarcity potential $V(u) = -\ln(1 - u)$ in the Compute Market. HMM discovers prices and exchanges assets; it never mints `AI` or `SI`, never sets compute schedules, and never embeds order books, dynamic fees, leverage, or algorithmic price stabilization.

## Motivation

Decentralized AI networks fail when a single contract conflates spot token liquidity, compute scheduling, verification rewards, and discretionary governance overrides. Combining an automated market maker with order books, quality-score fee multipliers, volume rebates, or algorithmic token issuance creates hidden feedback loops, attack surfaces for oracle manipulation, and non-conservation of value.

Separating the economic layer into four orthogonal primitives yields a minimal, auditable, and mathematically sound foundation:

1. **Pure Spot Exchange (HMM)**: A single-invariant constant-product market maker ($xy = k$) providing continuous price discovery and permissionless liquidity in Lux (`luxdao/standard`).
2. **Decentralized Compute Scarcity Pricing (Compute Market)**: A bounded, monotone utilization curve $V(u) = -\ln(1 - u)$ with a hard admission cap ($u_{\max} = 95\%$) and provider minimum price floors.
3. **Verification and Rewards (Proof of AI)**: Cryptographic, optimistic, and TEE-attested work verification and emission settlement, completely isolated from swap pools.
4. **Parameter Governance (DAO)**: Timelocked global parameter governance with zero ad-hoc price overrides.

## Specification

### 1. Four-Primitive Architectural Separation

Every concern in the compute economy belongs to exactly one primitive:

| Primitive | Responsibility | Explicit Boundary |
|---|---|---|
| **HMM** | Constant-product liquidity (`xy = k`), spot swaps, LP accounting, TWAP observation | **NEVER mints `AI` or `SI`**; never enforces compute allocation or quality scores |
| **Compute Market** | Cluster/resource allocation, scarcity pricing $V(u)$, provider price floors, reservation integrals | Never holds or swaps LP reserves; settles in assets priced by HMM |
| **Proof of AI (PoAI)** | Work verification, fraud challenges, slashing, and epoch emission rewards | Sole authorized subsidy path; never reads swap fees or alters pool invariants |
| **DAO** | Timelocked (`48h`) governance of global protocol parameters | Never overrides spot prices, never mints synthetic liquidity, never bypasses timelock |

### 2. Unified Lux + Hanzo Layering

The generic exchange primitive lives in Lux and is consumed natively across the Hanzo stack:

```text
+-------------------------------------------------------------------+
|  DAO Governance (48h timelock; global parameter bounds only)      |
+-------------------------------------------------------------------+
|  Proof of AI (verification, fraud proofs, slashing, emissions)    |
+-------------------------------------------------------------------+
|  Hanzo Tasks (execution)  |  Hanzo Cloud (demand & routing)       |
+-------------------------------------------------------------------+
|  Hanzo Network — Compute Market (allocation + V(u) scarcity)      |
+-------------------------------------------------------------------+
|  Lux Standard — HMM Core (xy = k constant-product exchange)       |
+-------------------------------------------------------------------+
```

- **Lux (`luxdao/standard`)**: Implements the canonical constant-product AMM (`AMMV2Factory`, `AMMV2Pair`, `AMMV2Router`, `HMMMath`) and checked compute scarcity math (`ComputeScarcityPricing`).
- **Hanzo Network**: Runs the Compute Market using `ComputeScarcityPricing` over real-time cluster utilization and settles payments against HMM-quoted assets.
- **Hanzo Cloud**: Routes user inference and training demand to available clusters using scarcity quotes and provider floors.
- **Hanzo Tasks**: Executes metered compute jobs and emits verifiable receipts.
- **Proof of AI**: Verifies execution receipts and distributes protocol rewards independently of HMM pools.
- **DAO**: Governs protocol-wide parameters behind a 48-hour timelock.

### 3. Pure Hamiltonian Market Maker (HMM)

#### 3.1 Logarithmic Hamiltonian Invariant

A two-asset HMM pool holding reserves $(x, y) \in \mathbb{Z}_{>0}^2$ conserves the logarithmic Hamiltonian:

$$H(x, y) = \ln x + \ln y = \text{const} \iff x \cdot y = k$$

The marginal spot price of asset $X$ denominated in asset $Y$ is the ratio of partial derivatives:

$$P = \frac{\partial H / \partial x}{\partial H / \partial y} = \frac{1/x}{1/y} = \frac{y}{x}$$

At genesis, every pool is strictly a symmetric 50/50 two-asset pool.

*Post-genesis generalization (explicitly excluded from genesis)*: The invariant generalizes to $n$-asset weighted pools via $H(\mathbf{x}) = \sum_{i=1}^{n} w_i \ln x_i = \text{const} \iff \prod_{i=1}^{n} x_i^{w_i} = k$ with $\sum_i w_i = 1$. Genesis deploys only symmetric two-asset pools ($w_1 = w_2 = \tfrac{1}{2}$).

#### 3.2 Integer-Only On-Chain Swap Execution

All on-chain HMM calculations use checked wide-integer arithmetic (`uint256` / 512-bit `mulDiv`) with zero floating-point operations and conservative rounding (favoring the pool invariant on every transition):

Given swap fee $f$ in basis points ($0 \le f < 10{,}000$, genesis $f = 30$), input amount $\Delta x > 0$, and reserves $(x, y)$:

$$\Delta x_{\text{net}} = \Delta x \cdot (10{,}000 - f)$$

$$\Delta y = \left\lfloor \frac{\Delta x_{\text{net}} \cdot y}{x \cdot 10{,}000 + \Delta x_{\text{net}}} \right\rfloor$$

For exact-output quotes ($\Delta y < y$), required input rounds up:

$$\Delta x = \left\lceil \frac{x \cdot \Delta y \cdot 10{,}000}{(y - \Delta y) \cdot (10{,}000 - f)} \right\rceil$$

Every state transition MUST enforce:

1. **Non-zero positive reserves and input**: $x > 0$, $y > 0$, $\Delta x > 0$, $0 < \Delta y < y$.
2. **Slippage bound**: $\Delta y \ge \text{minAmountOut}$ (for exact-in) or $\Delta x \le \text{maxAmountIn}$ (for exact-out).
3. **Invariant conservation**:
   $$\bigl((x + \Delta x) \cdot 10{,}000 - \Delta x \cdot f\bigr) \cdot (y - \Delta y) \ge x \cdot y \cdot 10{,}000$$
   which implies the full post-swap reserve product strictly satisfies $x' \cdot y' \ge x \cdot y$, with retained fees accruing directly to LP reserves.
4. **Zero token minting**: The pool only transfers pre-existing ERC-20 reserves and mints/burns its own LP share token against deposited reserves. It MUST NEVER hold mint authority over `AI`, `SI`, or any quote asset.

#### 3.3 Reference Swap Calculation

Consider an `AI / USD` pool with reserves $x = 1{,}000{,}000\text{ AI}$, $y = 10{,}000\text{ USD}$ (spot price $\$0.01/\text{AI}$), and genesis swap fee $f = 30\text{ bps}$ ($0.30\%$). A trader swaps $\Delta x = 10{,}000\text{ AI}$:

- Effective net input: $\Delta x_{\text{net}} = 10{,}000 \times 0.997 = 9{,}970\text{ AI}$
- Output:
  $$\Delta y = \frac{9{,}970 \times 10{,}000}{1{,}000{,}000 + 9{,}970} = \frac{99{,}700{,}000}{1{,}009{,}970} = 98.715803\ldots\text{ USD} \approx \$98.72$$
- Post-swap reserves: $x' = 1{,}010{,}000\text{ AI}$, $y' = 9{,}901.284197\text{ USD}$
- Invariant check: $x' y' \approx 10{,}000{,}297{,}039 > x y = 10{,}000{,}000{,}000$ (strictly conserved).

#### 3.4 Liquidity Provision and TWAP Oracle

- **Initial deposit**: Mints $\lfloor\sqrt{x_0 y_0}\rfloor - \text{MINIMUM\_LIQUIDITY}$ LP shares, permanently stranding $\text{MINIMUM\_LIQUIDITY} = 1000$ shares at a dead address to prevent empty-pool price re-initialization.
- **Subsequent deposits**: Mints $\min\bigl(\lfloor \Delta x \cdot S / x \rfloor, \lfloor \Delta y \cdot S / y \rfloor\bigr)$ LP shares for total supply $S$.
- **Withdrawals**: Burns $L$ LP shares and transfers $(\lfloor L \cdot x / S \rfloor, \lfloor L \cdot y / S \rfloor)$ to the recipient.
- **TWAP Oracle**: Consumers requiring on-chain reference prices read a time-weighted average price over a **30-minute (`1800 s`) window** rather than single-block spot reserves.

### 4. Decentralized Compute Scarcity Potential

Compute capacity is non-fungible across time and exhibits nonlinear queueing congestion as utilization approaches saturation. Compute pricing therefore uses a dedicated **scarcity potential** in the Compute Market rather than modifying the HMM exchange invariant.

#### 4.1 Potential and Marginal Price

For cluster utilization $u \in [0, u_{\max}]$ with target utilization $u_* = 80\%$ and maximum admission utilization $u_{\max} = 95\%$, define the logarithmic scarcity potential:

$$V(u) = -\ln(1 - u)$$

Its derivative $V'(u) = \frac{1}{1 - u}$ normalized to unity at $u = u_*$ gives the marginal compute price relative to base rate $P_0$:

$$P(u) = P_0 \cdot \frac{1 - u_*}{1 - u}$$

With $u_* = 80\%$ ($1 - u_* = 0.20$) and $u_{\max} = 95\%$:

| Utilization $u$ | $1 - u$ | Multiplier $\frac{1 - u_*}{1 - u}$ | Status |
|---|---|---|---|
| `0%` (`0 bps`) | `1.00` | `0.20x` | Idle discount (subject to $P_{\min}$) |
| `50%` (`5000 bps`) | `0.50` | `0.40x` | Below target |
| `75%` (`7500 bps`) | `0.25` | `0.80x` | Approaching target |
| `80%` (`8000 bps`) | `0.20` | `1.00x` | Target utilization ($u_*$) |
| `90%` (`9000 bps`) | `0.10` | `2.00x` | High demand |
| `95%` (`9500 bps`) | `0.05` | `4.00x` | Admission ceiling ($u_{\max}$) |
| `> 95%` | `< 0.05` | **Rejected** | Admission refused |

#### 4.2 Admission Ceiling and Provider Price Floor

1. **Hard Admission Ceiling**: Any reservation whose resulting utilization exceeds $u_{\max} = 95\%$ MUST be rejected. Reserving a 5% headroom buffer prevents runaway queueing latency and preserves capacity for critical system tasks.
2. **Provider Minimum Acceptable Price Floor**: Each compute provider declares a minimum acceptable unit price $P_{\min} \ge 0$. The effective marginal rate is:
   $$P_{\text{eff}}(u) = \max\bigl(P(u), P_{\min}\bigr)$$
   Providers are never forced to execute jobs below their operating cost when cluster utilization is low.

#### 4.3 Integral Pricing for Large Reservations

A reservation that shifts utilization continuously from $u_1$ to $u_2$ ($0 \le u_1 < u_2 \le u_{\max}$) over a cluster of total capacity $C$ (consuming $\Delta c = C(u_2 - u_1)$ units) cannot be priced at the starting spot rate $P(u_1)$ without enabling split-order arbitrage. Instead, the exact scarcity cost integrates $P_{\text{eff}}(u)$ across the interval $[u_1, u_2]$:

$$\text{Cost}(u_1 \to u_2) = C \int_{u_1}^{u_2} \max\bigl(P(u), P_{\min}\bigr)\,du$$

When $P(u) \ge P_{\min}$ across $[u_1, u_2]$, the integral has a closed form:

$$\text{Cost}(u_1 \to u_2) = C \cdot P_0 (1 - u_*) \ln\!\left(\frac{1 - u_1}{1 - u_2}\right)$$

When $P_{\min}$ binds on $[u_1, u_f]$ where $P(u_f) = P_{\min}$ (i.e., $1 - u_f = (1 - u_*) P_0 / P_{\min}$):

- If $u_f \ge u_2$: $\text{Cost}(u_1 \to u_2) = C (u_2 - u_1) P_{\min}$.
- If $u_1 < u_f < u_2$: $\text{Cost}(u_1 \to u_2) = C (u_f - u_1) P_{\min} + C \cdot P_0 (1 - u_*) \ln\!\left(\frac{1 - u_f}{1 - u_2}\right)$.

On-chain implementations evaluate $\ln\bigl(\frac{1 - u_1}{1 - u_2}\bigr)$ deterministically using checked fixed-point integer arithmetic (e.g., WAD $10^{18}$ Taylor/Padé/binary-logarithm series) rounding up so splitting a large reservation into smaller sequential reservations is never cheaper than submitting it atomically.

### 5. Minimal Genesis Parameter Table

| Parameter | Genesis Value | Governed By |
|---|---|---|
| HMM Invariant | Constant product ($xy = k$) | Immutable at genesis |
| Pool Asset Weights | Symmetric `50/50` (two-asset pools only) | Immutable at genesis |
| Swap Fee ($f$) | `30 bps` (`0.30%`) | DAO (48h timelock) |
| Fee Split (Protocol / LP) | `0 bps` protocol / `30 bps` LP | DAO (48h timelock) |
| Target Utilization ($u_*$) | `80%` (`8000 bps`) | DAO (48h timelock) |
| Max Admission Utilization ($u_{\max}$) | `95%` (`9500 bps`) | DAO (48h timelock) |
| DAO Governance Timelock | `48 hours` (`172,800 s`) | DAO constitutional floor |
| TWAP Oracle Window | `30 minutes` (`1,800 s`) | DAO (48h timelock) |
| Leverage / Margin | `None` (disabled) | Excluded from genesis |
| Virtual / Synthetic Liquidity | `None` (disabled) | Excluded from genesis |
| Algorithmic Token Issuance / Stabilization | `None` (disabled) | Permanently forbidden in HMM |

### 6. Explicit Genesis Exclusions

The following mechanisms are explicitly **excluded** from HIP-0008 genesis:

- **Order-book integration**: No on-chain central limit order book or hybrid matching engine inside HMM.
- **Volume fee discounts**: No tiered trader rebates or staked fee-discount schedules.
- **Arbitrary quality pricing bonuses**: No subjective oracle multipliers applied to swap prices or LP fees (execution quality and slashing belong strictly to Proof of AI).
- **Concentrated liquidity**: No tick-range position management in the genesis HMM primitive.
- **Dynamic swap fees**: Swap fee is a fixed governance-bounded parameter (`30 bps` at genesis), never adjusted per block by volatility heuristics.
- **Artificial token price stabilization**: No algorithmic pegging, protocol-minted buybacks, or bonding-curve floors inside HMM.
- **Admin price overrides**: No privileged key may set, clamp, or override pool prices or scarcity quotes.
- **Virtual or synthetic liquidity**: Every unit of liquidity in an HMM pool is backed 1:1 by real deposited token reserves.

### 7. Canonical On-Chain Interface (`luxdao/standard`)

The reference Solidity primitives live in `luxdao/standard`:

- **`contracts/amm/AMMV2Pair.sol` / `AMMV2Factory.sol` / `AMMV2Router.sol`**: Canonical symmetric 50/50 constant-product two-asset pool (`xy = k`, `30 bps` LP fee, `MINIMUM_LIQUIDITY = 1000`, zero token minting).
- **`contracts/amm/libraries/HMMMath.sol`**: Checked wide-integer (`Math.mulDiv`) swap quotes (`amountOut`, `amountIn`, `spotPrice`, `checkInvariant`) supporting parameterized `feeBps` and enforcing conservative rounding and `minAmountOut`.
- **`contracts/ai/compute/ComputeScarcityPricing.sol`**: Checked integer implementation of $V(u) = -\ln(1 - u)$ providing `multiplierBps`, `spotPrice`, `effectivePrice` (with provider floor $P_{\min}$), hard rejection above `u_max = 95%`, and `reservationCost` exact integral pricing over $[u_1, u_2]$.

## Security Considerations

### Invariant and Arithmetic Safety

- All multiplication-division operations MUST use checked wide arithmetic (e.g., 512-bit `mulDiv`) to prevent intermediate overflow on large 18-decimal token reserves.
- Swap output rounds down (`floor`) and required input rounds up (`ceil`), guaranteeing $(x + \Delta x_{\text{net}})(y - \Delta y) \ge xy$ across all valid inputs.
- Swaps MUST enforce caller-supplied `minAmountOut` (or `maxAmountIn`) and transaction `deadline`.

### Minting Isolation and Solvency

- HMM pools hold zero minting roles over `AI`, `SI`, or any reserve asset. Even a compromised router or pool integration cannot inflate token supply.
- Stranding `MINIMUM_LIQUIDITY` shares on first deposit prevents inflation/donation attacks that manipulate initial share pricing.

### Oracle and Congestion Resistance

- Downstream pricing consumers MUST use the 30-minute TWAP window rather than instantaneous spot reserves, preventing single-block flash-loan price manipulation.
- Enforcing `u_max = 95%` prevents unbounded price divergence near the pole $u \to 1$ and reserves capacity headroom against congestion denial-of-service.
- Integral pricing over $[u_1, u_2]$ makes reservation cost additive under partitioning ($\text{Cost}(u_1 \to u_m) + \text{Cost}(u_m \to u_2) = \text{Cost}(u_1 \to u_2)$ up to 1-wei upward rounding), eliminating split-order arbitrage.

### Governance Safety

- All governable parameters (swap fee, protocol fee split, $u_*$, $u_{\max}$, TWAP window) sit behind a mandatory 48-hour DAO timelock so LPs and compute providers can inspect changes and exit before activation.

## References

1. [HIP-0000: Hanzo AI Architecture Framework](./hip-0000-hanzo-ai-architecture-framework.md)
2. [HIP-0001: AI Coin - Hanzo's Native Currency](./hip-0001-ai-coin-hanzos-native-currency.md)
3. [HIP-0020: Blockchain Node Standard](./hip-0020-blockchain-node-standard.md)
4. Lux Standard Smart Contracts (`luxdao/standard`): `contracts/amm/AMMV2Pair.sol`, `contracts/amm/libraries/HMMMath.sol`, `contracts/ai/compute/ComputeScarcityPricing.sol`
- [Hanzo Network Whitepaper](https://papers.hanzo.ai/network-whitepaper) (2024-10-20, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
