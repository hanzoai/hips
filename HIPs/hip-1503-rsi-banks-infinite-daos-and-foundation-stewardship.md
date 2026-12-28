---
hip: 1503
title: "RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship"
author: "Hanzo AI, Inc. · San Francisco, CA & Zoo Labs Foundation Inc."
type: Standards Track
category: Governance
status: Draft
created: 2026-12-27
requires: HIP-0001, HIP-0311, HIP-0312, HIP-1479, HIP-1480, HIP-1482, HIP-1488, HIP-1489, HIP-1493, HIP-1494
---

# HIP-1503: RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship

## Abstract

This proposal describes how independent community DAOs can share research through Recursive Self-Improvement Intelligence Banks (RSI Banks). Each DAO governs its own assets. Zoo Labs Foundation Inc. may steward approved public-goods projects. On Hanzo, [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) limit AI issuance to two budgets. Participation creates no additional allocation.

The standard establishes three coupled pillars:

1. **Public-goods stewardship (§1).** Separate the assets, decisions and accounts of the Foundation, community DAOs and operating companies. The AI proposal reserves 1T for the Hanzo DAO and 1T for fair mining. Hanzo Industries, Inc. has no company allocation.
2. **RSI Banks (§2):** Content-addressed, post-quantum attested vaults storing immutable Apache-2.0 base checkpoints alongside composable improvement deltas (`ML-DSA-65`-signed `.plebank` / `.hmem` banks, 1-bit `BitDelta` residuals, orthogonal `LoRA` adapters, and QAT-verified `PTQ1_0` ternary packs) linked by `hanzo-gate` Proof-of-Improvement receipts into an append-only lineage DAG across two tiers: a Foundation-stewarded **Public Commons Vault** and DAO-owned **Sovereign Community Vaults**.
3. **Community licensing and settlement (§3–§4).** The proposed fee rule distributes proceeds among contributors, compute providers and a public-goods reserve. The reserve can spend only funds actually received.

## Motivation

Open AI ecosystems collapse over multi-decade horizons for three recurring reasons:

1. **Nonprofit capture or commercial entanglement:** Without a hard firewall between tax-exempt public-goods stewardship and for-profit operating companies, charitable treasuries either drift into private inurement (jeopardizing 501(c)(3) status under IRC §4958) or ossify under founder control, while independent community DAOs inherit legal liability from centralized entities.
2. **Unverified, uncomposable model forks:** Ad-hoc weight uploads lack cryptographic base-model binding, sealed-holdout regression proofs, and lineage tracking. Downstream builders cannot safely compose specialist deltas or attribute economic credit back to upstream discoverers.
3. **Terminal emission cliffs:** Fixed-supply networks that rely solely on block emission starve public-goods maintenance once halving curves approach zero; conversely, perpetual-inflation models dilute long-term stewards and erode credible scarcity.

The design links verified work, separate treasury authority and a fee-funded reserve. Its funding depends on actual use and approved spending.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Zoo Labs Foundation Inc. (501(c)(3)) Stewardship for Infinite DAOs

#### 1.1 Charitable/Commercial Firewall and Operating-Company Boundary

The following institutional boundaries apply to the proposed AI allocation. Each community must authorize its own spending. Lux and Zoo retain their separate native-asset allocations.

| Institutional Domain | Legal Entity | Supply Vault / Funding Source | Permitted Mandate | Prohibited Actions |
| --- | --- | --- | --- | --- |
| Hanzo DAO | Governor and Timelock under DAO control | `1T AI` (50%) under `VEST_100Y` | Approve treasury disbursements, including public-goods grants | Minting an additional AI allocation or spending community DAO assets |
| Public-goods steward | Zoo Labs Foundation Inc. | Approved grants and assigned fee receipts | Open research and shared infrastructure under each grant's terms | Taking ownership of the DAO budget by default or spending community assets unilaterally |
| Hanzo operator | Hanzo Industries, Inc. (`36963`) | Commercial revenue and eligible work under the same rules as every operator | Engineering and compute provision under [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) | Reserved AI issuance, preferential rebates or control of the Foundation board |
| Other operating companies | Lux Industries, Inc. (`96369`) and Zoo Industries, Inc. (`200200`) | Separate 5% (100B) company allocations in LUX and ZOO respectively under `VEST_4Y` linear vesting, plus commercial revenue | Engineering and operations in their respective ecosystems | Claims on Hanzo issuance or control of the Foundation board |
| **Infinite Sovereign Community DAOs** | Independent community entities (DUNA, UNA, Swiss Verein, co-op, or nonprofit) | Sovereign Community RSI Bank revenue, community treasuries, and neutral Foundation RPGF grants | Domain data stewardship, local compilation, specialist model evolution, licensing, and local governance | Binding Zoo Labs Foundation Inc. or operating C-Corps as legal partners, agents, or co-fiduciaries |

Only the Lux and Zoo company allocations use the four-year linear schedule in this comparison. A corporate Safe is an account, not an AI budget. Commercial work paid by a public-goods steward must undergo independent review and use separately recorded terms.

#### 1.2 IRC §4958 Arm's-Length Safeguards and Independent Board Recusal

Every transaction, research grant, infrastructure reimbursement, or service agreement between **Zoo Labs Foundation Inc.** and any disqualified person or operating C-Corp (**Hanzo Industries, Inc.**, **Lux Industries, Inc.**, or **Zoo Industries, Inc.**) MUST satisfy the IRC §4958 rebuttable-presumption protocol:

1. **Disinterested board approval:** Authorized in advance solely by a majority of independent Foundation directors holding zero equity, officer role, or financial conflict in the counterparty.
2. **Mandatory recusal:** Any director or officer affiliated with an operating C-Corp or grant recipient MUST recuse from deliberation, valuation, and voting on the transaction.
3. **Arm's-length comparability:** Compensation or contract pricing MUST be supported by independent market comparability data documented prior to execution.
4. **Contemporaneous public record:** Approval terms, comparability rationale, and recusal rosters MUST be recorded contemporaneously in Foundation minutes and anchored by digest on-chain.

#### 1.3 UPMIFA Perpetual Endowment Spending Discipline

The following proposed spending controls apply only to grants that the DAO has authorized and fees actually assigned to Zoo Labs Foundation Inc. DAO vesting alone gives the Foundation no spending authority. The stewardship policy remains subject to the independent review in §5.

1. **Annual spending cap:** Total charitable disbursements in any fiscal year MUST NOT exceed `4%–5%` of the trailing 12-quarter average net asset value of the endowment (`NAV_endow`), OR MAY draw strictly from realized Fee-Recycle Endowment yield once recurring fee-recycle inflows exceed planned annual public-goods budgets.
2. **Real-principal preservation:** Distributions MUST NOT invade core endowment principal during adverse market cycles; excess fee-recycle inflows above the annual spending ceiling compound automatically inside the endowment.
3. **Dedicated Public Commons reserve:** A governance-ratified floor of annual spend MUST fund open Apache-2.0 base checkpoints, `hanzo-gate` verification harnesses, and Public Commons RSI Bank availability.

#### 1.4 Mission-Steward Veto (Negative Power Only)

To guarantee that Foundation-stewarded assets never diverge from 501(c)(3) charitable purposes without creating centralized spend authority, **Zoo Labs Foundation Inc.** holds an asymmetric, on-chain enforceable **Mission-Steward Veto** over Foundation-stewarded disbursement proposals queued through `Governor` + `Timelock` ([HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md)):

- **Permitted action (block only):** The Foundation board (verified via `ML-DSA-65` multisig through precompile `0x0000000000000000000000000000000000012202`, context `"lux-evm-precompile-mldsa-v1"`) MAY veto a queued disbursement from a Foundation-stewarded vault strictly upon a published written finding that the proposal violates 501(c)(3) charitable purpose, IRC §4958 arm's-length rules, UPMIFA spending bounds, or constitutional safety invariants.
- **Hard negative-power invariant:** The Mission-Steward Veto contract MUST NOT possess `transfer`, `approve`, `propose`, `execute`, or parameter-mutation privileges. **Zoo Labs Foundation Inc.** MUST NEVER unilaterally spend, redirect, or seize any treasury — neither the Foundation DAO vault nor any Sovereign Community DAO vault.
- **No override of Sovereign DAOs:** The Mission-Steward Veto applies ONLY to Foundation-stewarded charitable funds and MUST NOT extend to sovereign community treasuries funded by community sales or private contributions.

#### 1.5 Legally Insulated Sovereign Community DAOs

Any community worldwide MAY instantiate a **Sovereign Community DAO** permissionlessly without Foundation approval:

1. **Jurisdictional choice:** Each community selects its own legal wrapper — including a Wyoming Decentralized Unincorporated Nonprofit Association (DUNA), Unincorporated Nonprofit Association (UNA), Swiss Verein, cooperative, or local nonprofit — with independent bylaws, tax filings, and banking/custody.
2. **Neutral infrastructure and RPGF:** **Zoo Labs Foundation Inc.** provides neutral open-source software, Apache-2.0 base models, open evaluation harnesses, and objective Retroactive Public Goods Funding (RPGF) tied to verified public-commons impact, without taking equity, board seats, or operational control over any community DAO.
3. **Zero agency or joint-venture veil:** Using the protocol, anchoring an RSI Bank DAG entry, or receiving open RPGF grants creates no partnership, joint venture, or fiduciary agency between a Sovereign Community DAO, **Zoo Labs Foundation Inc.**, or any operating C-Corp.

---

### 2. RSI Banks (Recursive Self-Improvement Intelligence Banks)

#### 2.1 Cryptographically Attested Vault Primitives

An **RSI Bank** is a content-addressed, post-quantum attested vault pairing an immutable **Apache-2.0 base checkpoint** (`baseModelSha256`, canonical 16-bit BF16 master lineage) with one or more composable, reversible intelligence deltas verified over `hanzoai/engine`:

| Artifact Class | Format / Container | Memory & Serving Property | Primary Upstream Spec |
| --- | --- | --- | --- |
| **Base Checkpoint** | Immutable Apache-2.0 BF16 master (`baseModelSha256`) | Frozen shared routed MoE backbone (`0 GiB` duplicate expert RAM across deltas) | [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), [HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md) |
| **Knowledge / Memory Bank** | `ML-DSA-65`-signed `.plebank` / `.hmem` (`HMEM` v1) | Zero-VRAM NVMe-`mmap` factual/domain lookup with verbatim quote provenance | [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md), [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) |
| **1-Bit Residual Delta** | Compressed 1-bit `BitDelta` (`{-1, +1}` + scalar) | Hot-mountable orthogonal capability residual (`0` routed expert diffs) | [HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md), [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) |
| **Low-Rank Specialist** | Orthogonal `LoRA` / `L24..35` dense adapter | Bounded-rank reversible domain specialization (`max_ortho_leak < 1e-5`) | [HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md), [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md) |
| **True-Ternary Pack** | `PTQ1_0` GGUF (`W_ij = d_g * t_ij`, `t_ij in {-1, 0, +1}`, 1.75 bpw, GGML type `143`) | Native edge/consumer execution on CUDA, Metal, ROCm, Vulkan, CPU after BF16-teacher QAT recovery | [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) |

Every RSI Bank artifact MUST remain off-chain in content-addressed storage (`hanzoai/s3` / IPFS / mirrored archives) indexed by `SHA-256` and `BLAKE3`, while compact cryptographic commitments (`< 500 B`) anchor on Hanzo L1 (`chainId 36963`).

#### 2.2 Proof-of-Improvement (PoI) Receipts and Immutable Lineage DAG

No candidate delta MAY enter an RSI Bank without an independently verified, `ML-DSA-65`-signed **Proof-of-Improvement (PoI) Receipt** (`RSIBankPoIReceipt`):

```text
RSIBankNode {
    artifact_id          : bytes32      // keccak256(abi.encode(kind, content_sha256, base_model_sha256, vault_id, creator))
    vault_tier           : uint8        // 0 = PUBLIC_COMMONS, 1 = SOVEREIGN_COMMUNITY
    artifact_kind        : uint8        // 1 = BASE, 2 = PLEBANK, 3 = BITDELTA, 4 = LORA, 5 = PTQ1_0
    content_sha256       : bytes32      // canonical archive SHA-256
    blake3_root          : bytes32      // chunked BLAKE3 streaming root
    base_model_sha256    : bytes32      // immutable Apache-2.0 base checkpoint digest
    parent_ids           : bytes32[]    // immutable DAG ancestors (empty only for root base)
    ancestor_splits_bps  : uint16[]     // deterministic upstream lineage royalty weights
    poi_receipt_sha256   : bytes32      // SHA-256 of signed hanzo-gate + sealed benchmark transcript
    eval_track           : uint8        // 0 = weight_only, 1 = adaptive_zen8 (strictly segregated, HIP-0311)
    gate_passed_mask     : uint16       // MUST equal 0x0FFF (12/12 hanzo-gate PASS)
    sealed_lift_bps      : int32        // paired blind holdout lower-95%-CI gain (MUST be > 0 for evolution promotion)
    safety_regression_bp : uint16       // MUST equal 0 (zero safety, privacy, or holdout regression)
    decontam_sha256      : bytes32      // 13-gram + embedding decontamination proof (0% sealed leakage)
    mldsa65_quorum_sig   : bytes        // NIST FIPS 204 ML-DSA-65 verifier quorum attestation
}
```

Normative DAG invariants:

1. **Mandatory `hanzo-gate` 12/12 clearance:** Every promoted entry MUST clear all 12 independent `hanzo-gate` checks (including safety, neutrality, identity, privacy/PII zero-leakage, decontamination, and paired blind holdout evaluation per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) and [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md)) with zero safety or holdout regression (`safety_regression_bp == 0`).
2. **Track honesty:** `weight_only` (`HMEM=OFF, PLE=OFF, TTT=OFF`) and `adaptive_zen8` (`HMEM=ON + PLE=ON + TTT=ON`) receipts MUST NEVER be blended or compared across mismatched tracks ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)).
3. **Immutable ancestry and rollback:** Once committed to `ZenLineageRegistry` ([HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md)), `parent_ids` and `content_sha256` are immutable; any discovered defect appends a signed revocation/rollback node pointing to the prior verified ancestor without rewriting history.

#### 2.3 Two Vault Tiers: Public Commons Vault and Sovereign Community Vaults

| Vault Tier | Custody & Governance | License Floor | Economic Model |
| --- | --- | --- | --- |
| **Tier 0 — Public Commons Vault** | Stewarded by **Zoo Labs Foundation Inc.** (501(c)(3)) with Chamber 2 Expert Guilds & Chamber 3 `hanzo-gate` ([HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md)) | Apache-2.0 / CC-BY-4.0 / open public goods | Funded by UPMIFA endowment spend + `1%–3%` Fee-Recycle Endowment; freely mountable and forkable by all communities |
| **Tier 1 — Sovereign Community Vaults** | Owned exclusively by an independent **Sovereign Community DAO** (DUNA / UNA / Verein / co-op) | Community-selected open, source-available, or commercial mount license (`ERC-721` / `ERC-1155` / `ERC-2981`) | Community DAO sets inference, mount, and buyout pricing on unified `Market` ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md)); pays automatic DAG royalties + `1%–3%` Fee-Recycle Endowment |

---

### 3. Community Compile, Evolve & Resell Protocol

Every community DAO executes a four-stage closed loop turning sovereign local knowledge into verifiable, monetizable, recursively compounding intelligence:

```text
  [1. Local Data-Sovereign Compile]
      Private/community corpus stays inside community boundary
      -> outputs .plebank / BitDelta / LoRA / PTQ1_0 delta
                    │
                    ▼
  [2. Deterministic Verification & Lineage Registration]
      Independent `hanzo-gate` 12/12 + sealed-holdout lift (0 regression)
      -> ML-DSA-65 PoI receipt anchored in RSI Bank Lineage DAG (chainId 36963)
                    │
                    ▼
  [3. Recursive Evolution & Upstream Lineage Splits]
      Child DAO evolves Parent Delta -> Child Delta commits parent_ids[]
      -> DAG deterministically computes bounded upstream ERC-2981 royalty splits
                    │
                    ▼
  [4. Direct On-Chain & Cloud Settlement]
      Inference / mount / license fees (x402 / ZAP / Market / 0x0300...0000)
      ├──> Community DAO & Upstream Lineage Contributors
      ├──> PoAI Compute Providers (ML-DSA-65 `hanzo-receipt-v1`, HIP-1482)
      └──> 1%–3% Fee-Recycle Endowment -> Perpetual DAO + Public Commons Vault
```

#### 3.1 Data-Sovereign Local Compile

1. **Zero raw-data exfiltration:** A community compiles raw domain corpora into `.plebank`, `BitDelta`, `LoRA`, or QAT-recovered `PTQ1_0` deltas strictly inside its own hardware, VPC, or confidential microVM boundary. Raw source corpora MUST NOT be required by Hanzo Cloud, the A-chain, or the Foundation.
2. **Canonical BF16-first discipline:** Primary specialist `LoRA` / `BitDelta` training MUST target the canonical immutable 16-bit BF16 base checkpoint before downstream `PTQ1_0` QAT recovery, eliminating quantization-noise drift across NVFP4, MLX, and ternary serving formats.
3. **Privacy gate at compile time:** Local `.plebank` compilation MUST enforce the verbatim-quote and secret/PII hygiene firewall ([HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) before emitting a candidate artifact.

#### 3.2 Deterministic Verification and Lineage Registration

1. **External verification boundary:** Candidate deltas undergo blind, air-gapped `hanzo-gate` validation ([HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md)) verifying `12/12` safety/privacy/decontamination invariants and paired held-out lift on the declared track (`weight_only` or `adaptive_zen8`).
2. **Compact L1 registration:** Upon quorum `ML-DSA-65` attestation, the `RSIBankNode` registers atomically in `ZenLineageRegistry` and the unified `Market` (`hanzoai/contracts`, `src/Market.sol`, [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md)) on Hanzo L1 (`chainId 36963`). Registration binds `artifact_id`, `parent_ids[]`, `poi_receipt_sha256`, and `ERC-2981` royalty terms immutably.

#### 3.3 Recursive Evolution and Automated Upstream Lineage Royalty Splits

When a downstream community DAO `D_child` evolves or composes one or more licensed ancestor deltas `{A_1, ..., A_m}` into a new verified delta `A_child`:

1. **Mandatory ancestor declaration:** `A_child` MUST declare every parent delta in `parent_ids[]`. Omitting an ancestor whose weights or `.plebank` shards are provably derived triggers deterministic challenge slashing ([HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md)).
2. **Bounded recursive royalty cascade:** Total cumulative upstream royalty across all ancestors MUST be bounded at `<= 2000 bps` (`20%` of net artifact licensing revenue, aligning with [HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md) §2.2), distributed by deterministic geometric decay or verified Shapley leave-one-out marginal contribution (`Score(Soup) - Score(Soup \ {i})`) recorded at merge time.
3. **Pull-based settlement:** Royalty credits accrue in pull-payment escrows keyed by `artifact_id` and recipient PQ Safe address, preventing reentrancy or unbounded-loop DoS on deep DAGs.

#### 3.4 Direct On-Chain and Cloud Settlement with Fee-Recycle Endowment

Every metered inference call, `.plebank` / `BitDelta` mount license, or artifact buyout executing over Hanzo Cloud (`/v1/zap`, `x402`) or Hanzo L1 (`chainId 36963`, `0x50` PQ transaction lane) settles deterministically into three non-overlapping sinks:

| Settlement Sink | Allocation Rule | Verification / Contract Path |
| --- | --- | --- |
| **1. Community DAO & Upstream Lineage Contributors** | Remainder of net artifact/licensing fee after provider cost and Fee-Recycle Endowment (`>= 77%` of license margin, split per `ERC-2981` + DAG ancestor weights) | `Market.sol` pull-escrow on `chainId 36963` -> Sovereign DAO PQ Safe & ancestor safes |
| **2. PoAI Compute Providers** | Metered compute execution fee + eligible PoAI epoch rebate (`fee >= gross` invariant per [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)) | `ML-DSA-65` `hanzo-receipt-v1` ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)) -> A-chain `lux/poai/record/v2` -> `0x0300…0000` precompile |
| **3. Fee-Recycle Endowment** | `r_endow in [100, 300] bps` (`1%–3%` of gross protocol/marketplace settlement fee, governed via `NetworkParamsV1` within hard bounds) | Routed automatically to the perpetual DAO Endowment & Public Commons RSI Bank Safe; zero new minting |

The Fee-Recycle Endowment share `r_endow` MUST remain bounded strictly within `[100, 300] bps` (`1%–3%`) inside `NetworkParamsV1` ([HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md)) and changes only through timelocked `veSI` DAO governance ([HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md)).

---

### 4. Hanzo supply and public-goods funding

#### 4.1 Separate budgets

The proposed ceiling for AI on Hanzo (`eip155:36963`) is `2,000,000,000,000 AI`. Each of the two lifetime budgets is `1,000,000,000,000 AI` or `10^30` wei. The DAO budget vests over 100 years under `HALVING_4Y_ANNUAL_STEP`. The mining budget pays only for eligible work. A participant can earn a payment without receiving an ownership interest in either budget.

Let `D` be DAO principal counted once, `R` accepted historical work and `P` later PoAI issuance, all in wei. Require `D <= 10^30`, `R + P <= 10^30` and `D + R + P <= 2 * 10^30`. A grant, fee payment, transfer or unlock moves existing AI. None creates additional issuance capacity.

The first mining era permits at most 500B AI including replay. For era `k`, the maximum before epoch rounding is `floor(10^30 / 2^(k+1))` wei. Unused capacity expires. The DAO's final vesting release at 100 years does not release unearned mining funds.

#### 4.2 Network boundaries

| Network | Native asset | DAO budget | Operating company | Public work | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| Hanzo | AI | 1T | 0 | 1T fair mining | 2T |
| Lux | LUX | 1T | 100B | 900B | 2T |
| Zoo | ZOO | 1T | 100B | 900B | 2T |

The Lux and Zoo rows retain their own 50% DAO, 5% operating company and 45% public-work allocations. Each row uses only its native unit. A cross-network transfer of AI consumes no LUX or ZOO issuance.

#### 4.3 Funding beyond issuance

For an eligible fee of `F` wei, a proposed rate of `r` basis points credits `floor(F * r / 10000)` wei from the collected amount. Count only the portion actually available after prior obligations. A burned fee cannot also fund a grant. At zero eligible fee volume the reserve receives zero from this source. The DAO must compare available balances with approved commitments before making a disbursement.

---

### 5. Legal-Counsel Review Requirement

> **Normative Governance Gate (Legal-Counsel Review Required):** Before activating mainnet 501(c)(3) Foundation custody rotation, Mission-Steward Veto keys, or public-goods grant disbursements from **Zoo Labs Foundation Inc.**, qualified independent nonprofit and tax legal counsel MUST review and sign off on: (1) final **Zoo Labs Foundation Inc.** articles of incorporation and 501(c)(3) bylaws, (2) written IRC §4958 conflict-of-interest, recusal, and comparability procedures governing any interaction with **Hanzo Industries, Inc.**, **Lux Industries, Inc.**, and **Zoo Industries, Inc.**, (3) the formal UPMIFA endowment investment and `<= 4%–5%/yr` spending policy resolution, (4) the legal scope and fiduciary limits of the negative-only Mission-Steward Veto charter, and (5) standard non-agency RPGF grant agreements for Sovereign Community DAOs (DUNA, UNA, Swiss Verein, and cooperative wrappers). No normative protocol constant in this HIP constitutes legal or tax advice.

## Rationale

1. **Negative-only Mission-Steward Veto over full Foundation custody:** Giving a 501(c)(3) board unilateral spending power over community DAOs creates centralization risk and fiduciary entanglement; giving a token majority unchecked power over charitable funds destroys 501(c)(3) compliance. Restricting the Foundation check to a transparent, negative-only veto over Foundation-stewarded charitable disbursements satisfies both U.S. charitable law and decentralized neutrality.
2. **Composable deltas over monolithic forks:** Storing immutable Apache-2.0 base checkpoints once and evolving through `.plebank`, `BitDelta`, `LoRA`, and `PTQ1_0` packs keeps shared routed MoE expert RAM at `0 GiB` duplication, enables sub-second tenant isolation, and allows clean DAG-based lineage royalties without weight-merging conflicts.
3. **Public-goods funding.** Recycling eligible fees ties the reserve to collected revenue. It does not raise the issuance ceiling or guarantee funding for a future period.

## Security Considerations

- **Foundation capture or self-dealing:** Mitigated by the charitable/commercial firewall (§1.1), IRC §4958 disinterested board recusal (§1.2), negative-only Mission-Steward Veto (§1.4), and `NetworkParamsV1` timelock bounds (`r_endow in [100, 300] bps`). Residual risk: board governance lapse in off-chain compliance; mitigated by mandatory independent legal-counsel review (§5) and public on-chain comparability digests.
- **Poisoned or contaminated RSI Bank deltas:** Mitigated by air-gapped `12/12` `hanzo-gate` verification, mandatory `decontam_sha256` proofs, strict `weight_only` vs `adaptive_zen8` track separation, `ML-DSA-65` verifier quorum signatures, 48-hour optimistic challenge windows ([HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md)), and deterministic DAG rollback.
- **Lineage plagiarism and royalty evasion:** Attempting to strip `parent_ids[]` when compiling a derived delta is detectable via weight-subspace fingerprinting and `.plebank` provenance hashes, triggering bond slashing and vault delisting under [HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md).
- **Wash trading to farm PoAI rebates or RPGF:** Closed by the `fee >= gross` A-chain invariant ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)), per-request `Ceiling`, canonical `ML-DSA-65` `hanzo-receipt-v1` verification ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)), and objective sealed-holdout impact scoring for RPGF.
- **Privacy leakage during community compilation:** Raw community datasets never leave local custody (§3.1); `hanzo-gate` Gate 4 zero-PII checks and [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) verbatim quote hygiene block credential or personal-data leakage before registration.

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin - Hanzo Network's Native Currency (`1T` DAO and `1T` fair mining)
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and Recursive Self-Improvement Index (`RSI-I v1.0`)
- [HIP-0312](./hip-0312-decentralized-ai-improvement-nfts-and-three-chamber-dao-governance.md) — Decentralized AI Improvement NFTs, Human Expert Curation, and Three-Chamber DAO Governance
- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation (`lux/poai/record/v2`, `0x0300…0000`)
- [HIP-1480](./hip-1480-hanzo-governance-token-stack-ai-sai-si-xsi-vesi-and-k.md) — Hanzo Governance Token Stack (`AI`, `sAI`, `SI`, `xSI`, `veSI`, `K`)
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts (`hanzo-receipt-v1`)
- [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) — Hanzo Continuous Learning Architecture
- [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) — Programmable Memory Banks (`.hmem`) and Decentralized Marketplace (`Market.sol`)
- [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) — `HMEM` and `.mem` Pure-PQ `ML-DSA-65` Memory Provenance, Verbatim Quote Gate, and MIF 1.0
- [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md) — Mugen Bounded Multi-Timescale Evolution, External Stage-Gate Verification, and Deterministic Rollback
- Internal Revenue Code §501(c)(3) and §4958 (Excess Benefit Transactions); Uniform Prudent Management of Institutional Funds Act (UPMIFA)
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (`ML-DSA-65`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
