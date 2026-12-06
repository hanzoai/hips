---
hip: 1478
title: Hanzo Software Factory — Open Engineering and Science
author: Hanzo AI
type: Meta
status: Draft
created: 2026-12-06
requires: HIP-0119, HIP-0128, HIP-1000, HIP-1122, HIP-1232, HIP-1328, HIP-1402, HIP-1403, HIP-1414, HIP-1418, HIP-1472, HIP-1473, HIP-1474, HIP-1475
---

# HIP-1478: Hanzo Software Factory — Open Engineering and Science

## Abstract

Your own software factory. Factory is the workspace for people and agents to build, test, ship and improve software and conduct reproducible research. It is the engineering system beneath Hanzo OS, its applications and its platform, powered by consenting customers, friends, developers, researchers and open-source contributors. The intended public address is https://factory.hanzo.ai, replacing the Forge product name without replacing its Git infrastructure. This Meta HIP defines the product composition and ecosystem ownership policy; it does not define another implementation of existing protocols.

## 1. Three distinct mandates, one composable stack

| Corpus | Owns | Consumes by reference |
| --- | --- | --- |
| [HIPs](https://hips.hanzo.ai) — Hanzo | Commercial AI operating company; personal and business AI, SaaS, OS, applications, agent execution, customer value creation, capital workflows, billing and author attribution | Zoo research/contribution policies; Lux cryptographic, chain and settlement primitives |
| [ZIPs](https://zips.zoo.ngo) — Zoo | Nonprofit open-intelligence network; public research, open model and data commons, collective learning, scientific replication, community contribution and network eligibility/governance | Hanzo execution integrations and Lux proof/settlement primitives |
| [LPs](https://lps.lux.network) — Lux | Cryptography including PQ, proof systems, consensus, chain security, asset custody and transfer, monetary issuance and settlement infrastructure for AI and other markets | Authorized application and research claims, not customer SaaS or research policy |

These are distinct responsibilities, not a claim about legal ownership or regulatory authorization. Lux provides banking and settlement infrastructure for authorized institutions; the product vision is not a representation that Lux is a licensed bank. Zoo's nonprofit assets and governance remain distinct from Hanzo's commercial revenues and intellectual property. Shared contracts require one normative owner, one wire format, one implementation contract and explicit versioned references. Cross-corpus profiles define only their local parameter choices, policy, admission and deployment bindings; they MUST NOT restate the underlying algorithm or duplicate its authority. Existing independent ecosystem governance must ratify any ownership transfer.

## 2. Factory product composition

Factory composes existing Git hosting (HIP-1232), connected repository federation (HIP-1328), GitOps (HIP-1122), OS (HIP-1414), app catalog (HIP-1418), governed engineering and contribution (HIP-1472), and research (HIP-1403). Each app/site has one canonical repository and deploy target; archived repos never serve production. Factory MUST NOT become a second Git host, scheduler, IAM, KMS, agent runtime, evidence ledger, or treasury. All first-party API operations retain their registered /v1/<svc> namespaces under HIP-0119 and HIP-0128; branding alone does not register /v1/factory. Keep current repo IDs, Git remotes, OAuth identifiers and external protocol compatibility until a tested migration.

A project starts with an authorized goal, repository or hypothesis. Agents plan, implement, test, benchmark and submit reviewable candidates; immutable evidence links inputs, artifacts, independent evaluations, approvals and promotion or rollback. Science records hypotheses, baselines, negative results and independent replication. AI/ML, cryptography and security research aims to advance the state of the art; claim measured advances only when reproducible comparative evidence exists. Private and air-gapped execution stays private; open contribution is voluntary (HIP-1475).

## 3. Open-source economics

Our goal is that open-source authors benefit when their code creates value on the open network. Reuse the existing Author royalty capability (HIP-1000, /v1/author). Today its documented scope is enrolled, verified repositories deployed into metered organizations, with accrual recorded separately from disbursement. Repository control is not proof of legal authorship or payment entitlement. Do not claim universal dependency-level royalties or automatic payouts.

Extend through a funded, explicit program: identify eligible artifacts by immutable revision and package provenance, preserve license obligations, verify claimant and payout rights, define attribution and split rules, exclude self-dealing, deduplicate usage and account for reversals. Hanzo owns commercial metering and author obligations; Zoo owns community eligibility and open-research contribution policy; Lux owns authorized settlement and cryptographic receipts. No attribution, token reward or proof creates mint authority. No change to open-source license terms and no compulsory royalty for off-platform use. Payouts must have funding, verified payee eligibility, required compliance and treasury reconciliation; no token appreciation promises.

## 4. Proposal convergence audit

Start from the actual owning contracts, not names alone. Candidate boundaries for joint review:

- LP-7130 owns shared PQ mesh wire and payment primitive; HIP-0077 owns Hanzo device/runtime integration; ZIP-0809 owns Zoo profile. Today ZIP-0809 points to HIP-0077 for the heavy protocol, so reconcile the normative owner before changing reference directions.
- LP-8030 owns shared Z-chain identity rollup; HIP-0078 and ZIP-0810 define respective ecosystem bindings.
- LP-5220 owns chain proof verification and canonical contract; ZIP-0419 owns Zoo useful-work eligibility and research incentives; HIP-0901 owns Hanzo execution/prover integration. Verify mathematical and numerical semantics across implementations; no whole-model correctness claim from a matrix-product check.
- HIP-1472 owns Hanzo operational contribution workflow and evidence integration; Zoo's open-science policy belongs to ZIPs; settlement belongs to LPs. HIP-1402 XP remains nontransferable and cannot confer authority or a payout.
- HIP-1000 owns commercial author accrual, not chain settlement; ZIP-0801 owns Zoo integration, not a second commercial ledger or settlement protocol.
- HIP-0119 and HIP-0128 own shared service conventions and resource grammar adopted by the other corpora by reference.

Every review records current and target owner, precise conflicting clauses, dependency directions, runtime consumers, public identifiers, implementation evidence and compatibility tests. Never silently delete an established contract or recycle its number. Keep a durable reference or migration record for superseded material, preserve existing licenses, and use independent review and corpus-specific status/index rules. Do not mark a draft protocol shipped merely by moving text.

## 5. Discovery and release

Publish Factory at factory.hanzo.ai using the existing Forge deployment owner; validate DNS/TLS, repository browse, signed-in flows, Git HTTP/SSH clone and push, OAuth callbacks, webhooks, package/OCI access, build and deploy, and existing origin compatibility. Retain forge.hanzo.ai as a compatibility host for existing clients, with browser redirect only when safe. Expose Factory in the homepage, OS/app catalog and platform navigation, with links to source, HIPs, LPs, ZIPs and Science. Preserve the 99-app catalog IDs and regenerate downstream projections. Public documentation must distinguish verified functionality from planned capability. Report actual release and end-to-end receipts on Primary and Standby. Existing live Git service is not proof of complete autonomous engineering, open-science or author disbursement.

## Security and economic boundaries

Scoped credentials, tenant isolation, consent, reproducibility and independent verification are mandatory. Untrusted code runs in confined execution; signing and fund movement remain authorized separately from proposals or verification. Private work must not become public by default. Cross-chain and institutional monetary settlement require separate governed implementations and legal approval.

## References

- HIP-1000 — Author royalty
- HIP-1232 — Git repository hosting
- HIP-1328 — Federated code host
- HIP-1472 — Decentralized intelligence factory and PoUI
- [Lux Proposals](https://github.com/luxfi/LPs)
- [Zoo Improvement Proposals](https://github.com/zoo-apps/ZIPs)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
