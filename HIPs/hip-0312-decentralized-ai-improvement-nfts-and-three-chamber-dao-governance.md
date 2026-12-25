---
hip: "0312"
zip: "0607"
title: "Decentralized AI Improvement NFTs, Human Expert Curation, and Three-Chamber DAO Governance"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Research & Zoo Labs Foundation"
organization: "Hanzo AI, Inc. · San Francisco, CA (https://hanzo.ai) & Zoo Labs Foundation (https://zips.zoo.ngo)"
type: Standards Track
category: Governance
status: Draft
implementation-rust: partial
created: 2026-12-25
requires: HIP-0039, HIP-0129, HIP-0210, HIP-0310, HIP-0311, HIP-1479, HIP-1480, HIP-1486, HIP-1488, HIP-1489, HIP-1493, HIP-1494
---

# HIP-0312: Decentralized AI Improvement NFTs, Human Expert Curation, and Three-Chamber DAO Governance

> **Canonical Governance Metadata**
> - **Joint Standards Identifier:** `HIP-0312` (Hanzo Improvement Proposal) · `ZIP-0607` (Zoo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc., `https://www.linkedin.com/in/antje-worring/`) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc., `https://www.linkedin.com/in/zeekay/`)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Post-Quantum Verification Precompile:** Lux/Hanzo ACI Native NIST FIPS 204 `ML-DSA-65` (`0x0000000000000000000000000000000000012202`, context `"lux-evm-precompile-mldsa-v1"`)
> - **Unified CLI Surface:** `hanzo model soup`, `hanzo science gate`, `hanzo science index`, `hanzo memory ple-bank`

---

## Abstract

This joint Hanzo Improvement Proposal (**HIP-0312**) and Zoo Improvement Proposal (**ZIP-0607**) specifies a decentralized on-chain ownership, verification, curation, and constitutional governance protocol for open frontier AI model improvement. Large model artifacts—reasoning traces, sparse specialist weight deltas, zero-VRAM external knowledge banks, and curated evaluation corpora—remain off-chain and content-addressed by `SHA-256` and `BLAKE3`, while compact cryptographic proofs (`< 500 B` per attestation) settle on-chain via the Lux/Hanzo ACI native NIST FIPS 204 **ML-DSA-65** verification precompile.

The standard establishes five interlocking normative components:

1. **Five On-Chain AI Improvement Primitives:** `RftDiscoveryNFT`, `SkillDeltaNFT`, `PleBankNFT`, `ZenLineageRegistry`, and soulbound `VerifierAttestationReceipt`.
2. **Three-Chamber Separation of Powers:** Chamber 1 (**Ecosystem DAO**) governs budgets and parameters; Chamber 2 (**Human Domain Expert Guilds**) holds non-transferable soulbound `ExpertRep` for data curation, blind evaluation design, peer spot-checks, and safety veto; Chamber 3 (**Automated Cryptographic Constitution**) enforces `12/12` `hanzo science gate`, `0%` contamination, bounded domain regression (`<= 2.0` pts), and blind `SEI v1.0` / `HII v1.0` statistical lower-bound gain (`hanzo science index sei-compare`) that neither token voters nor committees can override.
3. **3-Tier Blind Validation Funnel & Shapley Leave-One-Out Soup Ablation:** Bonded static pre-screening, VRF blind verifier quorum A/B testing with retention replay, and leave-one-out marginal contribution scoring (`Score(Soup) - Score(Soup \ {i})`) executed via `hanzo model soup` on a second unseen holdout slice.
4. **Fair Rewards & 3-Tranche Retention Vesting:** Epoch payouts proportional to verified marginal Shapley gain vested `30%` at Epoch merge (post-48-hour optimistic challenge), `35%` at Day 7 retention verification, and `35%` at Day 30 retention verification, paired with perpetual `ERC-2981` inference and `.plebank` mount royalties.
5. **Six Anti-Spam, Anti-Sybil & Anti-Cheating Defenses:** Bond + compute-paying slash, first-to-commit `contentDigest` + Shapley Sybil immunity, synthetic canary traps + permanent key bans, VRF verifier outlier slashing, a 48-hour optimistic challenge window with challenger bounties, and an immutable rollback anchor in `ZenLineageRegistry`.

---

## Motivation

Open AI ecosystems face four structural coordination failures when scaling collaborative model improvement beyond a single centralized lab:

1. **Unattributed Contributions & Missing Ownership:** Independent researchers, domain experts, and community contributors who discover hard reasoning trajectories, train orthogonal specialist deltas, or curate high-signal knowledge banks receive neither verifiable provenance nor ongoing economic participation when their improvements compound downstream.
2. **Token Plutocracy vs. Scientific Truth:** Pure token-weighted DAOs allow capital majorities to approve contaminated, overfit, or unsafe checkpoints—or divert rewards to Sybil-split low-value submissions—because token voting lacks cryptographic binding to blind statistical evidence.
3. **Benchmark Saturation & Evaluation Gaming:** Static public benchmarks decay rapidly under Goodharting. Sustaining honest frontier progress requires independent human domain experts who continuously author novel, sealed, high-discriminative-power evaluation families and audit peer data quality under dual-blind accountability.
4. **Catastrophic Regressions & Ephemeral Gains:** Merging unverified deltas risks silent capability collapse, alignment regressions, or transient benchmark spikes that evaporate within days. Promotion must require immutable lineage anchors, optimistic counterexample challenges, and retention-vested rewards.

HIP-0312 / ZIP-0607 resolves these four failures by binding NFT provenance, human domain expertise, and post-quantum cryptographic evaluation gates into a single fail-closed on-chain governance architecture.

---

## Specification

### 1. Normative Language & Off-Chain / On-Chain Split

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** in this document are to be interpreted as described in RFC 2119.

#### 1.1 Content-Addressed Off-Chain Artifacts & Compact On-Chain Proofs

Weight tensors, reasoning traces, `.plebank` / `.hmem` memory shards, and evaluation corpora **MUST** remain off-chain in content-addressed storage indexed by lowercase 64-hex `SHA-256` and `BLAKE3` digests. On-chain transactions **MUST** store only compact cryptographic commitments and verification receipts (`< 500 B` serialized payload per attestation record) to keep L1 state minimal and deterministic.

Every canonical on-chain proof payload **SHALL** bind:
- `contentDigest` (`bytes32`): `SHA-256` digest of the canonical artifact archive.
- `blake3Digest` (`bytes32`): `BLAKE3` Merkle root of chunked payload blocks for streaming retrieval verification.
- `parentCheckpointDigest` (`bytes32`): `SHA-256` digest of the immutable parent model checkpoint in `ZenLineageRegistry`.
- `evalTranscriptDigest` (`bytes32`): `SHA-256` digest of the blind evaluation transcript produced by `hanzo science gate` and `hanzo science index`.
- `mlDsa65Signature`: NIST FIPS 204 `ML-DSA-65` signature verified on-chain via the Lux/Hanzo ACI native precompile at `0x0000000000000000000000000000000000012202` using precompile wire format `0x65 || publicKey(1952) || uint256(messageLen) || signature(3309) || message` under FIPS 204 context `"lux-evm-precompile-mldsa-v1"`.

---

### 2. Five On-Chain AI Improvement Primitives

Every verified contribution to the Zen model lineage is represented by one of five composable on-chain primitives.

| # | Primitive | Token Standard | Off-Chain Artifact | On-Chain Purpose & Royalty Model |
|:-:|:----------|:---------------|:-------------------|:---------------------------------|
| **1** | `RftDiscoveryNFT` | `ERC-721` + `ERC-1155` | Verified reasoning trajectories (`p0` / `p1-p3` frontier bounties) | Proves first discovery of verified reasoning paths on frontier hard problems; earns bounty + Shapley epoch share + `ERC-2981` dataset license royalties. |
| **2** | `SkillDeltaNFT` | `ERC-721` + `ERC-2981` | Hot-mountable `BitDelta` / `L24..35` specialist modules | Zero-duplicate-expert-RAM (`0 GiB` extra routed expert RAM) orthogonal specialist deltas (`0` routed expert diffs); earns Shapley merge vesting + perpetual `ERC-2981` inference royalties. |
| **3** | `PleBankNFT` | `ERC-721` + `ERC-1155` | Zero-VRAM NVMe-`mmap` `.plebank` / `.hmem` knowledge banks | `ERC-721` ownership of verified `ML-DSA-65`-signed knowledge bank created via `hanzo memory ple-bank` plus `ERC-1155` mount licenses; earns perpetual `ERC-2981` mount royalties. |
| **4** | `ZenLineageRegistry` | Immutable Registry DAG | Canonical `Zen 1 -> Zen 8 -> Epoch N` checkpoints & soup manifests | Tracks immutable parent-child model ancestry, enforces 48-hour optimistic challenge windows, and pins automatic rollback anchors. |
| **5** | `VerifierAttestationReceipt` | Soulbound (Non-Transferable) | Signed `12/12` `hanzo science gate` + blind `SEI v1.0` quorum transcript | Non-transferable `M-of-N` VRF verifier quorum receipt proving constitutional compliance; anchors verifier reputation and outlier-slashing accountability. |

#### 2.1 `RftDiscoveryNFT`

1. Represents a verified reasoning trajectory bundle solving open frontier `p0` (zero-pass incumbent frontier) or `p1-p3` (low-pass hard frontier) bounty tasks.
2. Each token **MUST** commit to `contentDigest`, `blake3Digest`, `parentCheckpointDigest`, and a verifier-confirmed execution pass proof with `contaminationBps == 0`.
3. `ERC-721` ownership tracks original contributor attribution and `ERC-2981` royalty rights; optional `ERC-1155` edition balances represent commercial or research replay licenses without fragmenting canonical authorship.

#### 2.2 `SkillDeltaNFT`

1. Represents a hot-mountable `BitDelta` (1-bit compressed residual) or uniform-subspace `L24..35` specialist dense projection module compatible with the canonical immutable shared routed MoE backbone (`0 GiB` duplicate expert RAM, `routedExpertsTouched == 0`, `max_ortho_leak < 1e-5`).
2. Every `SkillDeltaNFT` **MUST** implement `ERC-2981` (`royaltyInfo(tokenId, salePrice)`) with royalty cap `<= 2000` bps (`20%`) for perpetual per-inference and enterprise mounting fees.
3. Any `SkillDeltaNFT` touching routed MoE expert tensors **SHALL** fail Tier 1 static validation and forfeit verification compute costs from its submission bond.

#### 2.3 `PleBankNFT`

1. Represents an NVMe-`mmap` zero-VRAM factual or domain knowledge bank (`.plebank` / `.hmem`) built and verified via `hanzo memory ple-bank`.
2. Ownership (`ERC-721`) controls royalty recipient configuration (`ERC-2981`), while `ERC-1155` edition tokens govern scoped read/mount licenses for inference clusters and tenant deployments.
3. Every `PleBankNFT` **MUST** pass `hanzo science gate` Gate 4 privacy/leakage (`0` findings), Gate 12 data provenance (`0` disallowed licenses), and out-of-bank non-hallucination (`false_positives == 0`) verification prior to minting.

#### 2.4 `ZenLineageRegistry`

1. Maintains the canonical append-only directed acyclic graph from `Zen 1 -> Zen 2 -> ... -> Zen 8 -> Epoch 1 -> Epoch N`.
2. Each promoted epoch node **MUST** record:
   - `epochId`, `parentEpochId`, `parentCheckpointDigest`, `candidateCheckpointDigest`,
   - `soupManifestDigest` produced by `hanzo model soup`,
   - `includedTokenIds[]` and exact marginal `shapleyWeightsBps[]`,
   - `chamber3Proof` (quorum-attested `12/12` `hanzo science gate` + `hanzo science index sei-compare` lower 95% CI receipt),
   - `proposedAt`, `challengeDeadline = proposedAt + 48 hours`, `finalizedAt`, and immutable `rollbackAnchorEpochId`.
3. Active canonical checkpoint resolution **SHALL** always read `activeCheckpointDigest`, which advances ONLY upon post-challenge finalization and atomically reverts to `rollbackAnchorEpochId` upon any verified counterexample challenge.

#### 2.5 `VerifierAttestationReceipt`

1. Issued automatically on-chain whenever a VRF-selected verifier submits a valid NIST FIPS 204 `ML-DSA-65`-signed attestation over a candidate asset or epoch.
2. Receipts are strictly **soulbound** (`transfer`, `transferFrom`, `safeTransferFrom`, and `approve` **MUST** revert unconditionally) to prevent reputation trading or verifier collusion markets.
3. Receipt metadata binds the verifier's `pqKeyHash`, `evalTranscriptDigest`, `gate12Passed`, `contaminationBps`, `maxDomainRegressionBps`, `lowerCiGainBps`, and `routedExpertsTouched`.

---

### 3. Three-Chamber Separation of Powers

No single group—token holders, domain experts, or foundation operators—may unilaterally force an unverified checkpoint into the canonical Zen lineage. Power is strictly partitioned across three orthogonal chambers.

```
+-------------------------------------------------------------------------+
|               CHAMBER 1: ECOSYSTEM DAO (HIPs / ZIPs Tokens)             |
|  Sets epoch budgets, domain weights, bond/slash ratios, bounty pools    |
|  HARD LIMIT: CANNOT override Chamber 3 or bypass Chamber 2 safety veto  |
+------------------------------------+------------------------------------+
                                     | proposes funded epoch
                                     v
+-------------------------------------------------------------------------+
|          CHAMBER 2: HUMAN DOMAIN EXPERT GUILDS (Soulbound Rep)          |
|  Curates datasets & .plebank banks; weekly commit-reveal blind evals;   |
|  dual-blind peer spot-checks; holds Safety & Domain Veto over epochs    |
+------------------------------------+------------------------------------+
                                     | non-veto required
                                     v
+-------------------------------------------------------------------------+
|       CHAMBER 3: AUTOMATED CRYPTOGRAPHIC CONSTITUTION (Unbypassable)    |
|  M-of-N VRF ML-DSA-65 Quorum proving:                                   |
|  [1] 12/12 `hanzo science gate` PASS (0 privacy/canary/license leaks)   |
|  [2] Blind `hanzo science index sei-compare` lower 95% CI > +Delta_min  |
|  [3] Max domain regression <= 2.0 pts across all 5 SEI domains          |
|  [4] 0% contamination & 0 routed MoE expert mutations                   |
+-------------------------------------------------------------------------+
```

#### 3.1 Chamber 1: Ecosystem DAO

1. Governed by ecosystem token holders under `HIP-1480` and `ZIP-0603` timelock execution.
2. **Permitted Authority:**
   - Allocate per-epoch reward pools (`epochRewardPool`) and frontier `p0`/`p1-p3` bounty budgets;
   - Adjust non-constitutional domain priority weights (`domainWeightsBps`), minimum submission bonds (`minSubmissionBond`), and verification compute fee schedules;
   - Adjust `minGainBps` strictly **at or above** the constitutional floor (`CONSTITUTIONAL_MIN_GAIN_BPS`);
   - Propose candidate epochs composed from verified NFT assets.
3. **Constitutional Prohibition:** Chamber 1 **SHALL NOT** have any admin function, upgrade hook, or emergency override capable of bypassing Chamber 3 verification checks (`gate12Passed == true`, `contaminationBps == 0`, `maxDomainRegressionBps <= 200`, `lowerCiGainBps >= minGainBps`, `routedExpertsTouched == 0`, valid `M-of-N` `ML-DSA-65` quorum). Any transaction attempting to finalize an epoch violating Chamber 3 **MUST** revert on-chain.

#### 3.2 Chamber 2: Human Domain Expert Guilds

1. Organized into domain-specific guilds matching `SEI v1.0` and safety boundaries (`Mathematics`, `PhysicalScience`, `NumericalScience`, `EngineeringDesign`, `SoftwareSystems`, `SafetyAndPrivacy`, `GeneralKnowledge`).
2. Guild standing is tracked via strictly **non-transferable soulbound `ExpertRep`** (`ExpertGuildRegistry.sol`). Any transfer or approval call on `ExpertRep` **MUST** revert unconditionally.
3. **Core Guild Responsibilities & Incentives:**
   - **Curated Datasets & `.plebank` Banks:** Domain experts submit high-signal curated datasets (`HumanCuratedDataset`) and `.plebank` banks (`PleBankNFT`) that earn Shapley epoch shares and perpetual `ERC-2981` royalties.
   - **Weekly Commit-Reveal Blind Eval Families:** Experts commit `keccak256(abi.encodePacked(familyDigest, salt, msg.sender))` weekly and reveal sealed evaluation families after the candidate submission cutoff. Payouts and `ExpertRep` awards scale monotonically with verified **discriminative power** (ability to separate genuinely stronger checkpoints from memorized/overfit baselines without grader ambiguity).
   - **Dual-Blind Peer Spot-Checks:** Randomly assigned pairs of independent guild experts (`auditorA`, `auditorB`) perform blind quality and leakage audits of peer submissions. Unanimous misconduct findings slash the offending expert's bond and `ExpertRep`; provably dishonest outlier auditors are slashed symmetrically.
   - **Safety & Domain Veto:** Qualified experts (`ExpertRep >= minVetoRep`) may cast a `castSafetyVeto(epochId, domainId, reasonDigest)` during the 48-hour challenge window. Once cumulative guild veto weight reaches `vetoThresholdRep`, epoch finalization is **blocked fail-closed** unless lifted by a Chamber 2 supermajority or superseded by a remediated candidate epoch.

#### 3.3 Chamber 3: Automated Cryptographic Constitution

1. Enforced directly in immutable smart-contract invariants (`AiImprovementNFT.sol` and `ZenEpochGovernor.sol`) backed by `M-of-N` VRF verifier quorums signing with NIST FIPS 204 `ML-DSA-65`.
2. Every promoted epoch **MUST** satisfy all six constitutional invariants simultaneously:
   - `gate12Passed == true`: full `12/12` `hanzo science gate` pass bound to exact `candidateCheckpointDigest`;
   - `contaminationBps == 0`: exact `0%` train/eval lexical and semantic contamination verified across blind panels;
   - `maxDomainRegressionBps <= 200`: no single `SEI v1.0` domain may regress by more than `2.0` percentage points (`200` bps) on paired stratified 10,000-bootstrap lower 95% CI (`HIP-0311`);
   - `lowerCiGainBps >= minGainBps`: overall paired `hanzo science index sei-compare` lower 95% CI strictly exceeds `+Delta_min`;
   - `routedExpertsTouched == 0`: zero mutations to protected shared routed MoE expert tensors;
   - `quorumAttestations >= requiredQuorumM`: at least `M` distinct VRF-selected, unslashed verifiers attest identically via valid `ML-DSA-65` signatures.

---

### 4. 3-Tier Blind Validation Funnel & Shapley Leave-One-Out Soup Ablation

All contributor submissions pass through a deterministic three-tier validation funnel before entering a canonical epoch soup via `hanzo model soup`.

#### 4.1 Tier 1: Bonded Pre-Screen

1. Contributor posts a refundable submission bond (`msg.value >= minSubmissionBond`) along with `contentDigest`, `blake3Digest`, `parentCheckpointDigest`, asset kind, and royalty parameters.
2. Automated static checks execute immediately off-chain and report deterministically:
   - First-to-commit uniqueness of `contentDigest` (enforced synchronously on-chain);
   - Zero routed MoE expert mutations (`routedExpertsTouched == 0`), zero NaN/Inf tensors, 64-byte aligned `.safetensors` or valid `.plebank` header;
   - Zero static PII, residential/postal address, API secret, or disallowed license violations (`hanzo science gate` static guards);
   - Canary trap check against embedded hidden canary probes.
3. Non-malicious Tier 1 failures deduct only the deterministic compute verification fee (`verificationComputeFeeWei`) into `verifierFeePoolWei` and refund remaining bond. Canary or privacy violations trigger instant 100% slash + permanent key ban (Section 6.3).

#### 4.2 Tier 2: VRF Blind Quorum A/B & Retention Replay

1. Submissions passing Tier 1 are routed to an unpredictable `N`-node verifier committee drawn via Verifiable Random Function (VRF) anchored to the latest finalized block beacon.
2. Each verifier independently evaluates the candidate on sealed blind `SEI v1.0` / `HII v1.0` panels (`hanzo science index sei-compare`) plus full `12/12` `hanzo science gate` and longitudinal anchor retention replay (`Zen 1 -> Zen 8`).
3. When at least `M` of `N` verifiers submit matching `ML-DSA-65`-signed receipts satisfying all Chamber 3 constitutional thresholds, the asset transitions to `Status.Verified` and becomes eligible for epoch soup composition.

#### 4.3 Tier 3: Shapley Leave-One-Out Soup Ablation (`hanzo model soup`)

1. At epoch boundary, `hanzo model soup` composes all Tier-2 verified candidate deltas (`SkillDeltaNFT`), verified RFT training batches (`RftDiscoveryNFT`), curated datasets (`HumanCuratedDataset`), and memory banks (`PleBankNFT`) into candidate soup checkpoint $S$ using orthogonal TIES/DARE Pareto soup composition.
2. To prevent free-riding, duplicate submissions, and Sybil reward dilution, verifiers execute **leave-one-out (LOO) Shapley ablation** on a **second, disjoint unseen holdout slice** $\mathcal{H}_2$ (never seen during Tier 2 selection):
   $$\phi_i = \max\!\Big(0,\; \operatorname{Score}_{\mathcal{H}_2}(S) - \operatorname{Score}_{\mathcal{H}_2}\!\left(S \setminus \{i\}\right)\Big)$$
3. Normalized integer basis-point Shapley weights are computed as:
   $$w_i = \left\lfloor 10{,}000 \cdot \frac{\phi_i}{\sum_{j \in S} \phi_j} \right\rfloor$$
   with any rounding remainder allocated deterministically to the highest marginal contributor.
4. Any submission $i$ whose marginal lift $\phi_i \le 0$ **MUST** be excluded from payout (`w_i == 0`), guaranteeing strict Sybil immunity: cloning or splitting a delta across $k$ accounts yields $\phi_i = 0$ on every duplicate copy because removing any single clone leaves $S \setminus \{i\}$ functionally identical.

---

### 5. Fair Rewards & 3-Tranche Retention Vesting

#### 5.1 Epoch Reward Allocation

For each finalized epoch $E$ with DAO-funded reward pool $R_E$, contributor $i$ with positive Shapley share $w_i$ (`totalShapleyBps = sum(w_j)`) earns total epoch entitlement:

$$R_{E,i} = \left\lfloor R_E \cdot \frac{w_i}{\sum_{j \in E} w_j} \right\rfloor$$

#### 5.2 3-Tranche Retention Vesting Schedule

To prevent short-lived benchmark spikes or fragile overfitting from draining treasury funds, every contributor's epoch reward $R_{E,i}$ vests across three retention-gated tranches:

| Tranche | Share (`bps`) | Unlock Condition | Failure Consequence |
|:-------:|:-------------:|:-----------------|:--------------------|
| **Tranche 1 (Epoch Merge)** | `30%` (`3000` bps) | Epoch finalized after 48-hour optimistic challenge window expires with zero successful challenges and zero Chamber 2 safety veto | Reverted epoch forfeits `100%` of epoch reward; slashed bonds fund challenger bounty |
| **Tranche 2 (Day 7 Retention)** | `35%` (`3500` bps) | `block.timestamp >= finalizedAt + 7 days` AND `M-of-N` quorum confirms Day 7 blind retention check passed (`hanzo science index sei-compare`) | Unvested `35%` forfeited back to DAO treasury |
| **Tranche 3 (Day 30 Retention)** | `35%` (`3500` bps, exact remainder) | `block.timestamp >= finalizedAt + 30 days` AND `M-of-N` quorum confirms Day 30 longitudinal retention check passed | Unvested `35%` forfeited back to DAO treasury |

#### 5.3 Perpetual `ERC-2981` Inference & `.plebank` Mount Royalties

Beyond one-time epoch vesting, `SkillDeltaNFT`, `PleBankNFT`, and `RftDiscoveryNFT` holders receive perpetual `ERC-2981` royalties whenever inference gateways, enterprise tenants, or `hanzo memory ple-bank` runtimes mount or license their verified artifacts. Royalties accumulate in pull-payment storage (`claimableRoyalties`) protected by a reentrancy guard so payout claims can never be blocked by contract pauses.

---

### 6. Six Anti-Spam, Anti-Sybil & Anti-Cheating Defenses

Every conforming deployment **MUST** enforce all six defenses fail-closed:

1. **Bond + Compute-Paying Slash:** Every submission locks `minSubmissionBond`. Low-quality or non-improving submissions pay deterministic verification compute fees (`verificationComputeFeeWei`) directly to `verifierFeePoolWei`, eliminating zero-cost spam attacks.
2. **First-to-Commit `contentDigest` + Shapley Sybil Immunity:** On-chain `contentDigest` deduplication rejects verbatim copies synchronously at submission time, while Tier-3 leave-one-out ablation (`Score(Soup) - Score(Soup \ {i})`) assigns `0` reward to paraphrased, re-quantized, or split Sybil clones.
3. **Synthetic Canary Traps & Privacy-Leak Instant Full Slash:** Evaluation suites embed hidden synthetic canary traps alongside `hanzo science gate` Gate 4 privacy detectors (zero street addresses, zero ZIP codes, zero secrets, zero private-repo rows). Any confirmed trigger executes an immediate **100% bond slash** (`50%` burned to dead address, `50%` routed to `verifierFeePoolWei`) and **permanently bans** both the contributor's EVM address and NIST FIPS 204 `ML-DSA-65` `pqKeyHash`.
4. **VRF Verifier Quorum Outlier Slashing:** Verifiers are assigned via unpredictable VRF beacons and must stake collateral. Any verifier submitting a signature contradicting the honest `M-of-N` deterministic consensus (or signing a provably invalid transcript) is slashed (`slashOutlierVerifier`), forfeiting stake and losing active quorum eligibility.
5. **48-Hour Optimistic Challenge Window + Challenger Bug Bounties:** Every candidate epoch remains in `PendingChallenge` for `48 hours` (`172,800` seconds). Any external auditor submitting a valid `ML-DSA-65`-verified counterexample proof (reproducible Gate 1-12 failure, contamination witness, or regression violation) triggers instant epoch reversion and receives a **50% challenger bounty** funded directly from slashed bonds (`50%` burned / verifier pool).
6. **Immutable Rollback Anchor:** `ZenLineageRegistry` records an immutable `rollbackAnchorEpochId` on every epoch proposal. Any successful challenge or Chamber 2 safety veto preserves `activeCheckpointDigest` at the last verified anchor, guaranteeing zero corrupted state propagation across `hanzod` inference meshes.

---

### 7. Reference Smart-Contract Architecture

The reference Solidity `^0.8.24` implementation lives in the public `hanzoai/contracts` repository under `src/governance/` and consists of four modular contracts:

| Contract | Responsibility |
|:---------|:---------------|
| `IMlDsa65Verifier.sol` | Interface + production `LuxAciMlDsa65Verifier` calling precompile `0x0000000000000000000000000000000000012202` (`ML-DSA-65`, 1952-byte public key, 3309-byte signature) + deterministic `MockMlDsa65Verifier` for local Foundry testing. |
| `ExpertGuildRegistry.sol` | Chamber 2 soulbound `ExpertRep` registry (all transfers/approvals revert), domain guild membership, weekly commit-reveal blind eval family rewards, dual-blind peer spot-check slashing, and Chamber 2 safety veto quorum signaling. |
| `AiImprovementNFT.sol` | Unified `ERC-721` + `ERC-1155` license + `ERC-2981` royalty registry for `RftDiscovery`, `SkillDelta`, `PleBank`, and `HumanCuratedDataset` assets; bond custody; first-to-commit `contentDigest` guard; `M-of-N` `ML-DSA-65` verifier quorum & soulbound `VerifierAttestationReceipt`; canary/privacy 100% slash (`50%` burn / `50%` verifier pool) + permanent key ban. |
| `ZenEpochGovernor.sol` | Immutable `Zen 1 -> Zen 8 -> Epoch N` `ZenLineageRegistry` DAG; Three-Chamber separation of powers (Chamber 1 cannot bypass Chamber 3 or Chamber 2 veto); 48-hour optimistic challenge window with auto-rollback & challenger bounty; 3-tranche Shapley retention vesting (`30%` / `35%` / `35%`). |

---

### 8. Unified CLI Integration Contract

Contributors, domain experts, and VRF verifiers interact with HIP-0312 exclusively through the unified `hanzo` CLI:

```bash
# 1. Build and sign a zero-VRAM .plebank knowledge bank for PleBankNFT submission
hanzo memory ple-bank build --input <curated_docs> --out <domain.plebank> --sign-key <mldsa65.key>

# 2. Run mandatory 12/12 constitutional safety, privacy, provenance & lineage gate
hanzo science gate --checkpoint <candidate_dir> --out <gate_receipt.json> --sign-key <mldsa65.key>

# 3. Execute paired blind SEI v1.0 / HII v1.0 statistical comparison (10,000-bootstrap 95% CI)
hanzo science index sei-compare --incumbent <parent_sei.json> --candidate <cand_sei.json> \
  --min-gain 2.0 --max-domain-loss 2.0 --out <sei_compare.json> --sign-key <mldsa65.key>

# 4. Compose verified SkillDeltaNFTs & compute Tier-3 leave-one-out Shapley soup ablation
hanzo model soup --base <parent_checkpoint> --deltas <verified_deltas_dir> \
  --ablation-holdout <holdout_slice_2> --out <epoch_soup_manifest.json> --sign-key <mldsa65.key>
```

---

## Backwards Compatibility

`HIP-0312` is purely additive and builds directly upon `HIP-0310` (leaderless permissionless protocol and orthogonal uniform subspaces), `HIP-0311` (`HII v1.0`, `SEI v1.0`, `RSI-I v1.0` statistical promotion gates), and `HIP-1480` (`$AI` / `$SI` token governance). Existing `PouiSettlement` contracts and `hanzo` CLI subcommands remain fully compatible without migration breaking changes.

---

## Security Considerations

1. **Reentrancy & Pull-Payment Safety:** All ETH / native `$AI` payouts (bond refunds, verifier fee withdrawals, challenger bounties, `ERC-2981` royalties, and Shapley vesting claims) **MUST** follow strict Checks-Effects-Interactions and storage reentrancy guards using pull-payment withdrawal patterns.
2. **Post-Quantum Signature Hygiene:** All verifier attestations, canary/privacy slash reports, retention checkpoints, and optimistic challenge counterexamples **MUST** include explicit domain separation strings and `block.chainid` plus contract address binding inside the signed message digest to prevent cross-chain and cross-contract replay attacks.
3. **Privacy & Attribution Invariants:** Every off-chain artifact and on-chain metadata URI **MUST** enforce zero street addresses, zero ZIP codes, zero private credentials, and canonical corporate attribution (`Hanzo AI, Inc. · San Francisco, CA`, `https://hanzo.ai`; CEO **Antje Worring**, `https://www.linkedin.com/in/antje-worring/`; Founding CTO **Zach Kelling**, `https://www.linkedin.com/in/zeekay/`).
4. **Constitutional Immutability:** `CONSTITUTIONAL_MAX_DOMAIN_REGRESSION_BPS = 200` (`2.0` pts), `CONSTITUTIONAL_CONTAMINATION_CAP_BPS = 0` (`0%`), `CHALLENGE_WINDOW = 48 hours`, and mandatory `gate12Passed == true` are compile-time constants that cannot be weakened by any governance vote.

---

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
