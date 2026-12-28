---
hip: 1472
title: Hanzo Software Factory, Decentralized Intelligence Factory & PoSI/PoAI
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-11-28
updated: 2026-12-06
requires: HIP-0000, HIP-0036, HIP-0096, HIP-0097, HIP-1000, HIP-1103, HIP-1122, HIP-1232, HIP-1400, HIP-1401, HIP-1402, HIP-1403, HIP-1414, HIP-1418, LP-5220
---

# HIP-1472: Hanzo Software Factory, Decentralized Intelligence Factory & PoSI/PoAI

## Abstract

This proposal specifies the **Hanzo Software Factory** (`factory.hanzo.ai`, consolidating Git hosting, CI builds, integrated CD deployment, and federated multi-host repository coordination formerly drafted as HIP-1328 and HIP-1478) and the **Proof of Useful Intelligence (PoUI)** protocol for the Hanzo ecosystem. It unifies Hanzo AI and its 97-application catalog ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md)), Hanzo OS ([HIP-1414](./hip-1414-hanzo-os-runtime.md)), Hanzo Network ([HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md), Lux `LP-5220` PoAI verification, Zoo `ZIP-0419` research eligibility), Hanzo Cloud ([HIP-0117](./hip-0117-cloud-in-a-box.md), [HIP-1230](./hip-1230-platform-the-container-plane.md)), Git/CI/CD (`git.hanzo.ai` [HIP-1232](./hip-1232-git-repository-hosting.md), `ci.hanzo.ai` [HIP-0036](./hip-0036-ci-cd-build-system-standard.md), `cd.hanzo.ai` [HIP-1122](./hip-1122-deploy-gitops-plane.md)), Hanzo Dev ([HIP-1330](./hip-1330-dev-the-agent-loop.md), [HIP-1404](./hip-1404-errors-become-fixes.md)), Hanzo Science ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)), Hanzo Cyber, Hanzo Commerce ([HIP-1220](./hip-1220-commerce-the-merchant-half.md)), Author royalties ([HIP-1000](./hip-1000-author-royalty.md)), and Hanzo Business Graph ([HIP-0522](./hip-0522-the-context-graph.md), [HIP-1198](./hip-1198-graph-assertion-plane.md), [HIP-1260](./hip-1260-knowledge.md)) under one verification-first engineering and science model.

**Three ecosystems, distinct mandates:** **Hanzo** creates commercial intelligence and software value (HIPs); **Zoo** advances nonprofit open superintelligence, collective learning, and reproducible scientific commons (ZIPs); **Lux** provides cryptographic (`LP-7130` PQ mesh, `LP-8030` Z-Chain, `LP-2300` Q-Chain, `LP-5220` PoAI verification), consensus, and authorized financial settlement infrastructure (LPs). One normative owner per protocol; all cross-corpus integrations consume by reference.

PoUI defines **eight classes of intelligence mining**: Compute, Software, Model, Scientific, Security, Evaluation, Infrastructure, and Knowledge mining. Its foundational invariant is that **computation alone is not proof of useful intelligence**. Every contribution MUST pass independent verification and emit an immutable, reproducible `PoUIReceipt` anchored in the tamper-evident Evidence ledger ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)) before any non-transferable attribution ([HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md)), Author royalty accrual ([HIP-1000](./hip-1000-author-royalty.md)), or optional settlement ([HIP-0096](./hip-0096-ai-compute-contribution-rewards.md), `LP-5220`) may occur. Reputation is strictly non-transferable and never grants operational or governance authority.

This document is a `Draft` specification defining target protocol contracts and governance boundaries; it is not a claim that all proposed settlement mechanisms or mining classes are live.

## Motivation

Raw resource expenditure does not measure intelligence progress. Hash-puzzle proof systems burn energy without producing reusable artifacts, while activity-based engineering counters (tokens consumed, commits pushed, pull requests opened, GPU-hours reserved) incentivize synthetic noise and gaming. Conversely, closed vertical AI stacks keep capability gains, benchmarks, and safety fixes opaque and non-reproducible.

The Hanzo corpus already specifies modular authorities for execution proofs (Lux `LP-5220`), compute rewards ([HIP-0096](./hip-0096-ai-compute-contribution-rewards.md)), author royalties ([HIP-1000](./hip-1000-author-royalty.md)), Git/CI/CD Factory hosting ([HIP-1232](./hip-1232-git-repository-hosting.md), [HIP-0036](./hip-0036-ci-cd-build-system-standard.md), [HIP-1122](./hip-1122-deploy-gitops-plane.md)), evolutionary search ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md)), verified non-transferable XP ([HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md)), autonomous scientific replication ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)), tamper-evident audit trails ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)), and the 97-application launch catalog ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md)). What is needed is one normative protocol that:

1. Connects all Hanzo planes into a coherent **Decentralized Intelligence Factory** without duplicating identity, catalog, workflow, evidence, or billing authorities.
2. Generalizes verifiable useful work beyond raw compute into **eight distinct classes of intelligence mining**, each bound to an independent verification gate.
3. Enforces strict honesty boundaries separating verified technical receipts, non-transferable reputation, commercial software entitlements, and proposed `$AI` economic incentives.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. System Architecture — The Decentralized Intelligence Factory

The Decentralized Intelligence Factory is a coordination and verification protocol spanning existing Hanzo authorities. It MUST NOT create a second identity provider, application catalog, workflow scheduler, evidence store, or billing ledger.

| Surface | Role in the Factory | Authoritative HIPs |
| :--- | :--- | :--- |
| **Hanzo AI & 97-App Ecosystem** | Customer workspace, canonical directory (`hanzo.app/apps`), progressive beta unlock, and scoped per-app contribution tasks | [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md), [HIP-0528](./hip-0528-mods-the-app-sdk.md), [HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md) |
| **Hanzo OS** | Reproducible native, browser/WASM, edge, and network runtime enforcing `standard.json` conformance | [HIP-1414](./hip-1414-hanzo-os-runtime.md), [HIP-1400](./hip-1400-os-conformance-and-specification-manifest.md) |
| **Hanzo Factory** (`hanzo.app/factory`, `factory.hanzo.ai`) | Recursive Software Factory (`/v1/factory`, `hanzo factory`, MCP `factory`, `hanzo.factory`) orchestrating `git.hanzo.ai` (`/v1/git`), `ci.hanzo.ai` (`/v1/ci`), `cd.hanzo.ai` (`/v1/deploy`), `/v1/author`, and persistent 18-layer evolutionary campaigns without duplicating underlying service authorities | [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md), [HIP-1481](./hip-1481-factory-coordination-plane.md), [HIP-1232](./hip-1232-git-repository-hosting.md), [HIP-0036](./hip-0036-ci-cd-build-system-standard.md), [HIP-1122](./hip-1122-deploy-gitops-plane.md), [HIP-1000](./hip-1000-author-royalty.md) |
| **Hanzo Network** | Post-quantum execution proofs (`LP-5220` PoAI: PoE, PoI, PoT, PoC), decentralized compute routing, QoS challenges, and proposed settlement rails (`LP-7130`, `LP-8030`, `LP-2300`) | [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0095](./hip-0095-qos-challenge-system.md), [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) |
| **Hanzo Cloud** | Managed and local `hanzod` control plane, microVM sandboxes, durable workflows, and authorized fleet leases | [HIP-0117](./hip-0117-cloud-in-a-box.md), [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md), [HIP-1062](./hip-1062-tasks-the-durable-run.md), [HIP-1064](./hip-1064-flow-the-canvas-plane.md), [HIP-1230](./hip-1230-platform-the-container-plane.md), [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md), [HIP-1146](./hip-1146-sandbox-compute-primitive.md) |
| **Hanzo Dev** | Agentic engineering loop, automated fault-to-fix pipelines, and local/linked source routing | [HIP-1330](./hip-1330-dev-the-agent-loop.md), [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md), [HIP-1404](./hip-1404-errors-become-fixes.md) |
| **Hanzo Science** | Falsifiable pre-registration, Pareto evolutionary search, sealed lockbox evaluation, and clean-room replication | [HIP-1334](./hip-1334-research-unified-runtime.md), [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md), [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) |
| **Hanzo Cyber** | Authorized defensive vulnerability discovery, sandbox hardening, safety red-teaming, and verifiable remediation | [HIP-0054](./hip-0054-zero-trust-architecture-standard.md), [HIP-0210](./hip-0210-safety-evaluation-framework.md), [HIP-1146](./hip-1146-sandbox-compute-primitive.md) |
| **Hanzo Commerce** | Merchant billing, usage metering, and named-user software entitlements (separate from governance and incentives) | [HIP-0018](./hip-0018-payment-processing-standard.md), [HIP-1220](./hip-1220-commerce-the-merchant-half.md) |
| **Hanzo Business Graph** | Tenant-scoped context, entity/assertion, and verified knowledge graphs with derivation lineage | [HIP-0522](./hip-0522-the-context-graph.md), [HIP-1198](./hip-1198-graph-assertion-plane.md), [HIP-1260](./hip-1260-knowledge.md), [HIP-0903](./hip-0903-agentic-company.md) |

Every Factory actor — human contributor, organization, autonomous agent, verifier, or compute node — MUST authenticate via existing IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md)) and node identity (`did:hanzo:...`, [HIP-0097](./hip-0097-clean-node-identity-did-hanzo-name.md)) with strict tenant isolation ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)).

### 2. Proof of Useful Intelligence (PoUI) — Core Invariants

#### 2.1 Computation Alone Is Not Proof

Raw compute expenditure (FLOPs, GPU-hours, memory reserved, inference tokens generated) and raw activity volume (commits, pull requests, experiment trials, benchmark submissions) are operational telemetry, NOT proof of useful intelligence. A contribution MUST NOT qualify for PoUI attribution or reward unless:

1. It targets a declared, scoped work unit bound to an owning HIP, repository, dataset, or authorized target manifest.
2. It passes **independent verification** executed with credentials and mutable state isolated from the proposer.
3. Its verification result is reproducible from content-addressed inputs and recorded as an immutable `PoUIReceipt` in the [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) Evidence ledger.

#### 2.2 Separation of Proof, Attribution, Authority, and Settlement

PoUI strictly separates four concerns that MUST NEVER be collapsed:

1. **Verification Proof**: Cryptographic or deterministic evidence that a specific work unit satisfied its pre-declared verification gate (`PoUIReceipt`).
2. **Attribution (`HIP-1402` XP)**: Deterministic, strictly non-transferable reputation projected solely from verified `HIP-1103` Evidence records.
3. **Authority**: Access to merge code, deploy artifacts, hold signing keys, inspect sealed lockboxes, or approve treasury/governance actions. **Reputation is never authority**: accumulated XP or PoUI receipts MUST NOT bypass IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md)), capability checks ([HIP-0139](./hip-0139-capability.md)), or human/policy approval gates.
4. **Settlement (`HIP-0096`, `HIP-1000`, `HIP-1220`, `LP-5220`)**: Optional economic compensation and author royalty accrual (`/v1/author`) governed by explicit program rules, budget limits, and legal/governance approval. Settlement MUST consume verified `PoUIReceipt` digests, MUST record accrual separately from Lux settlement disbursement, and MUST NOT rely on self-reported metrics or non-transferable XP balances.

#### 2.3 Reversibility and Contamination Control

If subsequent audit, QoS challenge ([HIP-0095](./hip-0095-qos-challenge-system.md)), clean-room replay ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)), or contamination inspection invalidates a verified outcome:

1. A `CounterEvidence` record MUST be appended to [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) referencing the invalidated `receipt_id`.
2. All `HIP-1402` XP derived from that receipt MUST be deterministically reversed on the next projection pass.
3. Unsettled economic claims bound to the receipt MUST be halted, and affected artifacts or evaluation splits MUST be quarantined per [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) §7.

#### 2.4 Canonical `PoUIReceipt` Schema

Every verified contribution across all eight mining classes MUST emit an immutable, content-addressed `PoUIReceipt`:

```json
{
  "receipt_id": "sha256:...",
  "spec_version": "1.0.0",
  "mining_class": "software",
  "principal": "did:hanzo:org:contributor",
  "work_unit_ref": "work://hanzoai/hips/hip-1418/task-001",
  "owning_hip": "HIP-1418",
  "artifact_digest": "sha256:...",
  "verification_method": "isolated_conformance_and_review",
  "verifier_id": "did:hanzo:verifier:ci-runner-01",
  "gate_or_proof_ref": "gate://sha256:...",
  "outcome": "verified",
  "evidence_ref": "audit://...",
  "lineage_weights": [
    { "principal": "did:hanzo:org:contributor", "weight": 1.0 }
  ],
  "created_at": "2026-11-28T00:00:00Z",
  "retracted_by": null,
  "signature": "ml-dsa-65:..."
}
```

- `receipt_id` MUST be the SHA-256 digest of the canonical JSON excluding `receipt_id`, `retracted_by`, and `signature`.
- `mining_class` MUST be one of the eight canonical identifiers defined in §3: `compute`, `software`, `model`, `scientific`, `security`, `evaluation`, `infrastructure`, or `knowledge`.
- `verifier_id` MUST be distinct from `principal` and any principal listed in `lineage_weights`.
- `lineage_weights` MUST sum to `1.0` and MUST prevent duplicate credit across retries, forks, or campaigns ([HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md) §6).
- `signature` MUST be a valid post-quantum signature (`ml-dsa-65` per [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md)) produced by the independent verifier.

### 3. The Eight Classes of Intelligence Mining

PoUI partitions useful intelligence contributions into exactly **eight classes**. Every class shares the `PoUIReceipt` contract (§2.4) while enforcing domain-specific independent verification and anti-gaming invariants.

| # | Class (`mining_class`) | Primary Surfaces | Mandatory Independent Verification Gate | Primary Owning Specs |
|---:| :--- | :--- | :--- | :--- |
| 1 | **Compute Mining** (`compute`) | Hanzo Network, Hanzo Cloud | PoAI Freivalds matmul proofs (PoI/PoE/PoT), QoS challenge, hardware attestation | [HIP-0095](./hip-0095-qos-challenge-system.md), [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md), Lux `LP-5220` |
| 2 | **Software Mining** (`software`) | Hanzo Factory, Hanzo Dev, Hanzo OS, 97-App Catalog | Isolated build, deterministic functional/access-control tests, SBOM/license gate, independent review | [HIP-0074](./hip-0074-software-bill-of-materials-standard.md), [HIP-1330](./hip-1330-dev-the-agent-loop.md), [HIP-1404](./hip-1404-errors-become-fixes.md), [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) |
| 3 | **Model Mining** (`model`) | Hanzo Train, Zen, Enso, Kai | PoC (PoT + frozen holdout proof-of-improvement + DeltaSoup aggregation) and Pareto non-regression | [HIP-0039](./hip-0039-zen-model-architecture.md), [HIP-0510](./hip-0510-enso-learned-router.md), Lux `LP-5220`, [HIP-1333](./hip-1333-train-one-endpoint-for-training.md), [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) |
| 4 | **Scientific Mining** (`scientific`) | Hanzo Science, Hanzo Research | Pre-registered hypothesis, clean-room sandbox replay, sealed lockbox qualification, statistical replication | [HIP-1334](./hip-1334-research-unified-runtime.md), [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) |
| 5 | **Security Mining** (`security`) | Hanzo Cyber, Sandbox, Zero-Trust Plane | Signed authorization manifest, reproducible proof-of-impact in isolated target, verified zero-regression patch | [HIP-0054](./hip-0054-zero-trust-architecture-standard.md), [HIP-0210](./hip-0210-safety-evaluation-framework.md), [HIP-1146](./hip-1146-sandbox-compute-primitive.md) |
| 6 | **Evaluation Mining** (`evaluation`) | Hanzo Eval, Benchmark Arena | Deterministic grader replay, discriminative validity, contamination audit, lockbox custody verification | [HIP-0129](./hip-0129-eval-the-judgment-plane.md), [HIP-1105](./hip-1105-benchmark-measurement-arena.md), [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) |
| 7 | **Infrastructure Mining** (`infrastructure`) | Hanzo Cloud, Node, Visor, Mesh | Conformance suite ([HIP-1400](./hip-1400-os-conformance-and-specification-manifest.md)), fault-injection/recovery verification, SLA/QoS telemetry | [HIP-0117](./hip-0117-cloud-in-a-box.md), [HIP-0123](./hip-0123-visor-fleet-autoscaling.md), [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md), [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) |
| 8 | **Knowledge Mining** (`knowledge`) | Business Graph, Knowledge, HIPs | Schema/lint validation, verifiable source provenance, reproducibility check, tenant-privacy redaction | [HIP-0135](./hip-0135-what-is-public.md), [HIP-0522](./hip-0522-the-context-graph.md), [HIP-1198](./hip-1198-graph-assertion-plane.md), [HIP-1260](./hip-1260-knowledge.md) |

#### 3.1 Compute Mining (`compute`)

Covers verified execution of inference, embedding, training, and isolated sandbox workloads across authorized Hanzo Network and BYO fleet nodes ([HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md)). Every billed or rewarded compute unit MUST bind to a Lux `LP-5220` PoAI execution proof (`PoI`, `PoE`, or `PoT`) or verifiable sandbox execution receipt plus periodic [HIP-0095](./hip-0095-qos-challenge-system.md) QoS challenges. Idle capacity, unchallenged FLOP claims, or fabricated outputs MUST yield zero credit and trigger quality-score penalties under [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md).

#### 3.2 Software Mining (`software`)

Covers verified bug fixes, conformance implementations, performance improvements, and feature delivery across Hanzo OS, Hanzo Dev, shared libraries, and the 97-application catalog ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §7). Qualifying work MUST execute in an isolated branch/worktree, pass deterministic functional and access-control test suites, clear SBOM and license checks ([HIP-0074](./hip-0074-software-bill-of-materials-standard.md), [HIP-0137](./hip-0137-one-license.md)), undergo independent review, and — for automated fault fixes under [HIP-1404](./hip-1404-errors-become-fixes.md) — confirm post-merge fault closure. Raw commits, diffs, or unmerged pull requests MUST NOT generate `PoUIReceipt`s.

#### 3.3 Model Mining (`model`)

Covers verified pre-training checkpoints, fine-tuned adapters, quantized weights, learned routing policies ([HIP-0510](./hip-0510-enso-learned-router.md)), and structured decision models ([HIP-1332](./hip-1332-kai-the-decision-model.md)). Qualifying contributions MUST satisfy Proof of Contribution (`PoC` per `LP-5220`: `PoT` plus proof-of-improvement on a committed holdout plus DeltaSoup Byzantine-robust privacy aggregation) and demonstrate Pareto non-regression across `(Verified Success, Cost Efficiency, Latency, Robustness, Safety)` under [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) §4.

#### 3.4 Scientific Mining (`scientific`)

Covers falsifiable hypotheses, reproducible empirical studies, verified negative results, and meta-optimization of the research process itself (`L_R > 1.0`) under [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md). Qualifying work MUST have a pre-registered `HypothesisRecord` preceding any confirmatory `Run`, pass clean-room replay inside a fresh sandbox ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)), satisfy the predeclared statistical replication criterion on a sealed lockbox, and pass contamination auditing ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) §7). Exploratory search sweeps and unreplicated claims MUST NOT mint confirmatory receipts.

#### 3.5 Security Mining (`security`)

Covers defensive vulnerability discovery, exploit containment proofs, sandbox boundary hardening, model safety red-teaming ([HIP-0210](./hip-0210-safety-evaluation-framework.md)), and verified patch remediation under Hanzo Cyber. Qualifying work MUST satisfy all of:

1. **Explicit Authorization**: A signed target scope manifest and rules of engagement MUST exist prior to testing.
2. **Reproducible Proof-of-Impact**: Verified inside an authorized isolated target environment without harming production availability or exfiltrating private data.
3. **Coordinated Remediation**: Responsible disclosure and, where applicable, an independently verified remediation test with zero regression.

Unauthorized scanning, out-of-scope exploitation, credential theft, or premature public disclosure of unpatched vulnerabilities MUST disqualify the submission and revoke eligibility.

#### 3.6 Evaluation Mining (`evaluation`)

Covers creation and maintenance of high-signal benchmark suites, prospectively frozen evaluation gates, deterministic grading verifiers, adversarial challenge sets, and contamination audits across Hanzo Eval ([HIP-0129](./hip-0129-eval-the-judgment-plane.md)) and Arena ([HIP-1105](./hip-1105-benchmark-measurement-arena.md)). Qualifying work MUST demonstrate deterministic grader reproducibility across clean environments, measurable discriminative power above baseline noise, and verified contamination screening per [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) §7.

#### 3.7 Infrastructure Mining (`infrastructure`)

Covers verified operational reliability, fault-tolerant placement, storage durability, telemetry integrity, zero-trust mesh routing ([HIP-1173](./hip-1173-network-the-zero-trust-overlay.md)), and sovereign runtime deployment across Hanzo Cloud, Node, and Visor. Qualifying work MUST pass [HIP-1400](./hip-1400-os-conformance-and-specification-manifest.md) layer conformance suites, reproducible fault-injection or recovery drills, and signed release/SLA verification receipts.

#### 3.8 Knowledge Mining (`knowledge`)

Covers normative specifications (`hanzoai/hips`), curated open datasets with verified provenance, reproducible documentation, and structured graph assertions across Hanzo Business Graph and Knowledge ([HIP-0522](./hip-0522-the-context-graph.md), [HIP-1198](./hip-1198-graph-assertion-plane.md), [HIP-1260](./hip-1260-knowledge.md)). Qualifying work MUST pass automated schema, lint, and citation/provenance verification, obey public/private boundaries ([HIP-0135](./hip-0135-what-is-public.md)), and strip all unauthorized tenant or personal data before any public indexing.

### 4. Factory Lifecycle and 97-Application Reconciliation

Every Factory contribution — including co-development across the 97 applications in [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) — MUST follow a deterministic five-stage pipeline over existing durable runs ([HIP-1062](./hip-1062-tasks-the-durable-run.md)):

1. **Scoped Opportunity**: A public or tenant-authorized work unit binds owning HIP, mining class, frozen verification gate, license policy, and resource budget.
2. **Opt-In Isolated Execution**: A principal explicitly opts in (`default: disabled` per [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §7) and executes work in an isolated worktree or sandbox ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)) using authorized local or linked compute ([HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)).
3. **Independent Verification**: A distinct verifier executes the class-specific proof or gate (§3) and appends a signed `PoUIReceipt` (§2.4) to [HIP-1103](./hip-1103-audit-tamper-evident-trail.md).
4. **Reviewed Integration and Rollback**: Production promotion remains an explicit authorized transition with a staged, verified rollback artifact ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) §5).
5. **Attribution and Optional Settlement**: [HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md) projects non-transferable XP from the receipt; optional settlement of `$AI` under [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) or approved bounty/commerce programs ([HIP-1220](./hip-1220-commerce-the-merchant-half.md)) executes only when explicitly configured and authorized.

**Catalog Reconciliation ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md))**: Continuous Factory campaigns against the 97-app catalog MUST NOT inflate application availability claims. An application transitions from `beta` to `live` exclusively upon satisfying [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §3–§5 release and license gates with a verified release receipt in `app-catalog.json`.

### 5. Governance, Economics, and Honesty Boundary

#### 5.1 Non-Promissory Token and Incentive Boundary

The proposed [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) amendment reserves `1T` AI for the Hanzo DAO and `1T` for fair mining under a combined `2T` AI ceiling. [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) specifies cross-chain accounting, including historical claims. [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) covers compute contribution scoring. Issuance on any network remains subject to technical qualification, DAO governance, and applicable legal and regulatory compliance. Nothing in this HIP constitutes an offer, solicitation, investment contract, or guarantee of token issuance, market liquidity, yield, or financial return.

#### 5.2 Strict Separation of Commercial Entitlement, Reputation, and Governance

- Named-user software purchases — including Founders Edition under [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §4 — are commercial software entitlements managed by Hanzo Commerce ([HIP-1220](./hip-1220-commerce-the-merchant-half.md)) and MUST NOT imply governance voting rights, equity, token allocations, or guaranteed mining rewards.
- `HIP-1402` XP is strictly non-transferable, non-financial, and NEVER confers administrative, merge, deployment, secret-custody, or governance authority.
- Governance proposals, voting, and treasury disbursements MUST execute exclusively through verified governing authorities with explicit quorum, timelock, and audit receipts; UI surfaces MUST NOT simulate balances or governance execution.

#### 5.3 Opt-In Participation and Provider Policy Compliance

Community and local-node participation in any intelligence mining class MUST be strictly opt-in (`default: disabled`). User-private workspaces and Business Graph records MUST remain isolated from public mining tasks by default. Third-party provider accounts linked under [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) remain governed by their respective provider policies; credential pooling, resale, token relay, and quota circumvention are strictly prohibited ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §7).

#### 5.4 Evidence Discipline

Public announcements, dashboards, and documentation referencing the Decentralized Intelligence Factory or PoUI MUST cite verifiable `HIP-1103` receipts for any claimed capability or metric and MUST clearly distinguish live verified functionality from `Draft` protocol targets.

### 6. Customer-facing software production and reproducible examples

The Software Factory is the integrated software production system: repository context, authorized agent work, isolated builds, tests, review, deployment and continuous improvement. Its public identity is `factory.hanzo.ai`; physical datacenter construction and compute supply are separate infrastructure capabilities. CI and CD are integrated stages, not separate customer-facing product requirements.

A tutorial or product reveal SHOULD show one inspectable artifact moving through the existing lifecycle: a small game, shader, application or agent workflow. It MUST distinguish local preview from public deployment, validate inputs and permissions, require approval for sensitive writes, and identify actual test and deployment evidence before claiming success. Share or remix requires authorized publication, source and asset licensing, and provenance; opt-in compute sharing and PoUI attribution remain independently gated under their owning HIPs. No example implies automatic reward, equity or public access.

Model selection follows documented Enso, Kai and Zen contracts; research experiments such as weight-space learning are not released capability claims. Benchmark comparisons MUST use comparable tasks, quality gates, hardware, cost scope and reproducible receipts. The relevant outcome metrics are accepted changes, successful tasks, cost per verified outcome, cycle time and human review effort.

### 7. Evolutionary infrastructure and autonomous organization profile (proposed)

Factory (factory.hanzo.ai) is the engineering and science experience for every
organization and project, including a fully local installation. It composes
WorkspaceBlueprint (HIP-1471), platform projects (HIP-1230), GitOps (HIP-1122),
guarded company operations (HIP-0903), Tasks (HIP-1062), evidence (HIP-1103),
evolutionary candidates (HIP-1401) and scientific qualification (HIP-1403).
It adds no second scheduler, resource controller, business ledger, identity
authority or agent loop. Git is source authority; the service owners execute
their own state transitions. Factory presents the resulting desired state,
drift, plans, candidates, receipts, approvals, releases and recovery state.

Two loops MUST remain distinct: reconciliation restores approved desired state;
evolution proposes a new desired state, tests it against a frozen baseline,
qualifies it independently and promotes it only under authorized policy.
Continuous operation requires durable Tasks/Flow supervision, event deduplication,
bounded retries, concurrency and spending limits, leases, checkpoints, pause and
kill controls. An agent may run autonomously within preapproved bounded policies;
security, custody, evaluation and release authority are outside the agent's control.

#### 7.1 Native local Factory execution

The local OS profile uses hanzod to supervise the native Cloud composition,
including embedded Base, native inference (Engine) and the shared Gen harness.
A pinned, supported Zen 7 checkpoint MAY be selected directly for generation
through the local registered /v1/ai service. No Enso routing service, hosted
model, external API key, remote Factory login, blockchain, or mandatory
Node.js/Python backend is required for the qualified local execution profile.
Gen consumes native capabilities and an independently enforced microVM sandbox (HIP-1146 §R3). Existing policy and IAM enforce authority even
when only one local model is present; Kai or Enso may be used when configured,
but neither is a prerequisite for offline engineering or research. No cloud
fallback on failure. Unsupported models, tool protocols or isolation profiles
fail explicitly. The local UI and hosted factory.hanzo.ai consume the same
registered REST/ZAP operations, with placement and authority explicit; a
disconnected local installation operates without the public hostname.

Repositories, artifacts, build cache, model weights, dependency packages,
research records and qualification fixtures needed for offline execution MUST
be pre-staged and digest-verified. Local Git, CI and deployment use the same
capability contracts or explicitly report unavailable operations. Synchronizing
a local branch or research result to a hosted Factory requires an explicit
grant; private code, logs, datasets and credentials never synchronize by default.
A reconnect MUST NOT silently switch executor or export historical records.

#### 7.2 Organization and sovereign infrastructure

A workspace binds versioned project manifests, service dependencies,
data owners, workload identities, placement constraints, SLOs, budgets,
recovery objectives and business workflows to its approved revision.
The organization authorizes objectives and admissible mutation surfaces.
The runtime derives tenant identity from the validated principal.
Factory supports websites, applications, SaaS and stores as compositions of
existing capabilities, not special backends.

Sovereign migration inventories data, credentials, DNS, dependencies, contractual
constraints and recovery behavior. Evaluate only allowed jurisdiction, custody,
egress and provider placements. Verify encrypted export/import, restore,
replication, data integrity, independent failure domains, fencing/single-writer
semantics, traffic cutover, measured RPO/RTO and rollback. Do not release the
old environment or irreversibly delete data until authorized and the recovery
window closes. Two replicas on one failure domain do not prove redundancy.
Third-party dependencies that cannot be migrated remain explicit blockers.

Trials run against isolated synthetic or authorized replayed workloads.
Security checks require scope and authorization. Production credentials,
personal data, live payments and customer communications are not experimental
inputs by default. External publication or contribution settlement is opt-in.
Retain failed experiments and negative results. Reuse HIP-1403 research objects
and HIP-1401 candidate lineage; do not invent Factory-specific claim stores.

#### 7.3 Promotion and measurable completion

Promotion binds the exact base revision, candidate artifact, frozen gate,
approved plan, execution authorization and rollback artifact. Revalidate
policy, budget, lease and current state before apply. Respect HIP-1122's
existing deployment authorization; an agent MUST NOT be given SuperAdmin to
work around it. Low-risk changes may promote under preauthorized guarded
transitions only after all required checks pass. High-risk changes including
custody, payment, irreversible data deletion, jurisdiction changes and material
security policy changes require the governing owner's explicit approval.
Pause or roll back on adverse SLOs or invalidated evidence.

Release qualification MUST demonstrate on a clean offline local installation:
a pinned Zen 7 model, native Gen execution with actual multi-turn tool use,
an isolated code change, test, independent review and local deployment; an
experiment with pre-registration, candidate evaluation and independent clean
replication; a failed candidate refused promotion; a crash/restart with
durable recovery; verified rollback; denied cross-tenant/unauthorized effects;
and no required remote service or interpreted backend daemon. Measure
Level 1 Product Fitness and Level 2 Evolutionary Fitness independently.
A local test does not establish hosted or cross-platform conformance. This
section is a target profile, not a claim of shipped end-to-end autonomy.

#### 7.4 Full-stack evolutionary engineering — firmware to applications

Factory MUST represent the complete authorized software dependency graph as
an engineering and research estate, not only application repositories.
Each component is mapped to its upstream source, license, version/digest,
maintainer, owning repository, supported hardware/platforms, build inputs,
dependents, qualification gates and recovery procedure. Reuse existing
platform, repository, SBOM, Evidence, Research and catalog authorities;
a component inventory is a projection over those records, not a second
source of truth. The scope includes:

- Open firmware, bootloaders and hardware initialization where source,
  device authorization and recovery tooling are available.
- Open-source device drivers, kernel modules, GPU compute kernels and
  supported vendor interfaces.
- Operating system kernels, schedulers, memory, filesystems, networking
  and system libraries.
- Toolchains, package/build systems, virtualization, containers and
  independently enforced sandbox runtimes.
- Native OS services, hanzod, Cloud, Base, storage, networking, IAM, KMS
  and distributed infrastructure.
- Engine, ML, Enso, Kai, Zen, Gen, training, inference and scientific tooling.
- Every application in the canonical HIP-1418 catalog (97 applications),
  shared frontend/SDK components and authorized customer projects.

Continuously discover upstream changes, regressions, vulnerabilities,
performance opportunities and compatibility drift. Generate bounded
candidates, reproduce defects, build and test in isolated environments,
evaluate cross-layer impact, qualify independently, and promote through
the owner's existing release process. Track upstream contributions and
rebase/retire downstream patches when accepted; preserve license notices,
provenance and maintainer disclosure policies. Closed firmware, proprietary
drivers and operating system components are external dependencies unless
their owners authorize changes; optimize through supported interfaces.
No permission to modify a third-party repository or device is implied.

The dependency graph drives impact analysis: changes to a shared runtime,
kernel, ABI or library MUST trigger qualification of affected consumers,
rather than testing only the originating repository. Pin a known-good
stack revision and record a complete build and dependency closure.
Cross-layer candidates use the same immutable candidate and evidence
contracts; coordinated release bundles bind compatible artifact versions,
order, qualification and rollback. The application catalog remains the
single owner of application identity and declared readiness. Report actual
coverage per component and target, including unsupported and untested
states; do not infer 97-app conformance from one smoke test.

#### 7.5 Independent trust, recovery and self-hosting

The operating Factory may develop candidate versions of itself, including
Gen, Engine, hanzod, Cloud, toolchains and authorized system components,
but MUST NOT let the candidate rewrite the running evaluator, sandbox
enforcement, credentials, boot trust, release policy or recovery mechanism
that judges it. Candidate changes to those components are evaluated in a
separate trust domain and require independent owner authorization under
the applicable policy. Preserve a pinned known-good evaluator, artifact
store and recovery path outside candidate control; enforce least privilege,
resource budgets, stop controls and signed, digest-bound release provenance.

For kernel/driver/firmware work, start with static/build tests, emulation
or disposable VMs; require authorized dedicated hardware-in-the-loop
qualification for hardware-specific behavior. No production host flashing,
kernel replacement or trust-root change from a research executor.
Promotion to hardware requires owner-authorized maintenance, verified
platform compatibility, signed artifacts, independently exercised recovery
and rollback (or an explicit non-promotable state where safe recovery is
unavailable). Respect vendor anti-rollback and secure-boot requirements;
do not weaken them to enable experimentation. Staged rollout and fault
testing precede broad deployment. A sole offline machine may propose and
test candidates where isolation is adequate, but cannot certify missing
hardware or independent failure domains.

Qualification covers firmware boot/recovery, driver conformance and device
stability, kernel ABI and resource/safety regression, native service and
offline operation, model/tool correctness, application journeys and
end-to-end interoperability. Measure task success, cost, performance,
energy, reliability and security under matched conditions. Track research
yield and successor research lift across layers without equating activity,
test volume or benchmark optimization with useful improvement.

A full-stack release claim requires evidence for every declared supported
component/target and all affected dependency paths. A local Zen 7 + Gen
installation may drive discovery, builds and experiments across the entire
estate using pre-staged authorized source and tools; insufficient memory,
compute, hardware or permissions MUST be recorded as blocked, not silently
routed to the network. Optional distributed workers receive narrowly
scoped jobs and artifacts under explicit placement and contribution grants.

## Rationale

Defining one verification-first receipt contract (`PoUIReceipt`) across all eight mining classes achieves three design goals:

1. **Zero Duplicate Authorities**: Rather than inventing parallel identity, reward, or audit silos per vertical, PoUI binds directly to `did:hanzo`, `HIP-1103` Evidence, `LP-5220` PoAI verification, `HIP-1000` Author attribution, `HIP-1401–1403` evolutionary/research verification, and `HIP-1418` catalog gates.
2. **Sybil-Resistant Signal**: Requiring independent verification and frozen gates eliminates the perverse incentives of raw FLOP or commit counting while preserving non-transferable XP as an honest signal of demonstrated technical mastery.
3. **Clear Risk Containment**: Explicitly separating software entitlements, non-transferable reputation, authorized security scope, and non-promissory `$AI` settlement prevents regulatory ambiguity and prevents reputation scores from becoming an attack vector against operational security.

## Security Considerations

- **Sybil and Collusion Attacks**: Because `verifier_id` MUST be isolated from `principal` and all `lineage_weights` contributors, self-attested claims cannot mint `PoUIReceipt`s. Compute mining additionally requires hardware attestation and `HIP-0095` QoS challenges; Model mining requires DeltaSoup Byzantine-robust aggregation (`LP-5220`).
- **Verifier and Lockbox Compromise**: Sealed evaluation splits and private grading code MUST remain under independent qualification custody with atomic access logging ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) §7). Any split exposure triggers mandatory quarantine and replacement.
- **Unauthorized Security Testing**: Security mining (`security`) enforces pre-signed scope manifests, isolated sandbox execution ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)), and coordinated disclosure so defensive testing cannot become unauthorized intrusion or zero-day leakage.
- **Tenant Data Leakage**: Knowledge (`knowledge`) and Model (`model`) mining MUST enforce [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) tenancy isolation; private Business Graph assertions ([HIP-1198](./hip-1198-graph-assertion-plane.md)) MUST NEVER enter shared training or public mining pipelines without explicit tenant consent and verified redaction.
- **Double Credit and Micro-Delta Farming**: Content-addressed deduplication over `(work_unit_ref, artifact_digest)` and minimum statistically significant effect thresholds ([HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md) §6) prevent replay farming and noise-level delta spam.

## References

- [HIP-0000](./hip-0000-hanzo-ai-architecture-framework.md) — Hanzo AI Architecture & Framework
- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin - Hanzo Network's Native Currency
- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0018](./hip-0018-payment-processing-standard.md) — Payment Processing Standard
- [HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md) — Hanzo Sovereign L1 Chain Architecture
- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0039](./hip-0039-zen-model-architecture.md) — Zen — The Open-Weight Generative Family
- [HIP-0054](./hip-0054-zero-trust-architecture-standard.md) — Zero Trust Architecture Standard
- [HIP-0074](./hip-0074-software-bill-of-materials-standard.md) — Software Bill of Materials & Git Stamp Standard
- [HIP-0095](./hip-0095-qos-challenge-system.md) — QoS Challenge System
- [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) — AI Compute Contribution Rewards
- [HIP-0097](./hip-0097-clean-node-identity-did-hanzo-name.md) — Node Identity and the `did:hanzo:` DID Method
- [HIP-0117](./hip-0117-cloud-in-a-box.md) — Cloud-in-a-Box — One Binary, Three Modes
- [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) — SuperAdmin & Tenant Isolation Model
- [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md) — BYO Compute Fleet & Metered Billing
- [HIP-0123](./hip-0123-visor-fleet-autoscaling.md) — Visor — Fleet & Fabric Autoscaling Across Any Provider
- [HIP-0129](./hip-0129-eval-the-judgment-plane.md) — Eval — A Score Over Model Output
- [HIP-0135](./hip-0135-what-is-public.md) — What Is Public
- [HIP-0137](./hip-0137-one-license.md) — One License
- [HIP-0139](./hip-0139-capability.md) — Capability
- [HIP-0210](./hip-0210-safety-evaluation-framework.md) — Safety Evaluation Framework
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso Learned Router
- [HIP-0522](./hip-0522-the-context-graph.md) — The Context Graph — Edges, Decisions and Derivation as One Noun
- [HIP-0528](./hip-0528-mods-the-app-sdk.md) — Mods — The App SDK
- [HIP-0036](./hip-0036-ci-cd-build-system-standard.md) — CI/CD Build System Standard
- [HIP-1000](./hip-1000-author-royalty.md) — Author — A Royalty Bound to a Repository
- [HIP-1122](./hip-1122-deploy-gitops-plane.md) — Deploy — The GitOps Plane
- [HIP-1232](./hip-1232-git-repository-hosting.md) — Git — Repository Hosting
- Lux `LP-5220` (PoAI Verification), `LP-7130` (PQ Mesh), `LP-8030` (Z-Chain Rollup), `LP-2300` (Q-Chain Finality); Zoo `ZIP-0419` (Research Eligibility)
- (Consolidated from draft proposals HIP-1328, HIP-1478, and Hanzo PoAI execution notes)
- [HIP-0903](./hip-0903-agentic-company.md) — The Agentic Company — Autonomous Firms on Hanzo
- [HIP-1062](./hip-1062-tasks-the-durable-run.md) — Tasks — The Durable Run
- [HIP-1064](./hip-1064-flow-the-canvas-plane.md) — Flow — The Canvas Plane
- [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) — Audit — Tamper-Evident Trail
- [HIP-1105](./hip-1105-benchmark-measurement-arena.md) — Benchmark Measurement Arena
- [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md) — Network — The Zero-Trust Overlay
- [HIP-1198](./hip-1198-graph-assertion-plane.md) — Graph — The Assertion Plane
- [HIP-1220](./hip-1220-commerce-the-merchant-half.md) — Commerce — The Merchant Half
- [HIP-1230](./hip-1230-platform-the-container-plane.md) — Platform — The Container Plane
- [HIP-1260](./hip-1260-knowledge.md) — Knowledge — Wiki and Agent Memory
- [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) — Node — Your Machines on a Socket
- [HIP-1330](./hip-1330-dev-the-agent-loop.md) — Dev — The Agent Loop
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai — The Decision Model
- [HIP-1333](./hip-1333-train-one-endpoint-for-training.md) — Train — One Endpoint for Training
- [HIP-1334](./hip-1334-research-unified-runtime.md) — Research — The Unified Research Runtime
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) — Linked Sources — Desktops and Browsers, Provider Accounts, Usage and Routing for Hanzo Dev
- [HIP-1400](./hip-1400-os-conformance-and-specification-manifest.md) — Hanzo OS Conformance & Specification Manifest
- [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) — Evolutionary Candidate & Population Protocol
- [HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md) — Hanzo XP — Verified Contribution Protocol
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1404](./hip-1404-errors-become-fixes.md) — Errors Become Fixes
- [HIP-1414](./hip-1414-hanzo-os-runtime.md) — Hanzo OS — Reproducible Native and Web Runtime
- [HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md) — Generative UI (A2UI) Protocol
- [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) — Hanzo AI — Application Catalog and Launch Contract
- [HIP-1481](./hip-1481-factory-coordination-plane.md) — Factory Coordination Plane
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) — Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified `ReceiptEnvelopeV1`, Universal `hanzod` Roles, and Qualification Matrix
- [HIP-1506](./hip-1506-hanzo-factory-recursive-software-factory.md) — Hanzo Factory — Recursive Software Factory

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
