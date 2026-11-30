---
hip: "0000"
title: Hanzo AI Architecture & Framework
author: Hanzo AI Team
type: Meta
status: Living
created: 2024-12-20
updated: 2026-11-29
---

# HIP-0000: Hanzo AI Architecture & Framework

## Abstract

Hanzo is an open intelligence operating environment for people, organizations,
and autonomous workloads. This living map explains how its pieces fit together
and how to learn the standards. It is not a second normative specification or
a statement that all proposed features are deployed. Each capability and
product has an owning HIP; the machine-readable conformance manifest is
[HIP-1400](./hip-1400-os-conformance-and-specification-manifest.md). The implementation and release evidence for each component is
separate from its design.

## The mental model

Start with a person or organization that owns a workspace. The workspace
contains editable applications, records, files and authorized agents. Agents
use the same tools and permissions as people, while durable execution can
continue on an authorized host after an interactive session ends. Intelligence
is selected for the job; policy determines what it is allowed to do. The system
can run on a local machine, in a browser, on a managed host, or across authorized
network compute. Those are placement options, not independent products or
identity systems.

```text
People and organizations
  Personal OS / Business OS — one shell, distinct scoped workspaces
    Apps / generated views / Mods / CLI / SDK
      Agents / tools / model routing / decisions
        Flow graphs / Tasks runs / Auto triggers / messaging
          Records / files / memory / evidence / authorization
            Native / web / isolated workers / authorized compute fleet
```

The layers are contracts, not a mandatory synchronous call stack. Interactive
editing and real-time audio stay local; durable workflows and managed jobs use
the execution plane. Policies and identity apply at every boundary.

## Learning order

The guided reading-path catalog in the repository is an editorial projection of
the HIP corpus. Follow the conceptual order on the [standards overview](https://hips.hanzo.ai/docs),
then follow each HIP's declared prerequisites as needed. Numbers are stable
addresses, not a curriculum or release sequence.

| Layer | Start here | What you learn |
|---|---|---|
| Foundations | [HIP-0139](./hip-0139-capability.md) · [HIP-0106](./hip-0106-hanzo-plugin-contract.md) · [HIP-0026](./hip-0026-identity-access-management-standard.md) · [HIP-0527](./hip-0527-tenancy.md) · [HIP-0128](./hip-0128-resource-surface-standard.md) | One capability, one contract; identity, tenancy and composition. |
| Intelligence | [HIP-0511](./hip-0511-model-families.md) · [HIP-0039](./hip-0039-zen-model-architecture.md) · [HIP-0510](./hip-0510-enso-learned-router.md) · [HIP-1332](./hip-1332-kai-the-decision-model.md) · [HIP-0043](./hip-0043-llm-inference-engine-standard.md) · [HIP-0526](./hip-0526-semantic-memory.md) | Zen generates, Enso routes, Kai decides; Engine executes models and memory holds scoped context. |
| Execution | [HIP-1210](./hip-1210-agents-define-run-keep.md) · [HIP-1213](./hip-1213-tools-the-tool-plane.md) · [HIP-1062](./hip-1062-tasks-the-durable-run.md) · [HIP-1064](./hip-1064-flow-the-canvas-plane.md) · [HIP-1063](./hip-1063-auto-flows-that-run-themselves.md) | Agents invoke tools, Flow authors graphs, Tasks owns runs, Auto owns triggers. |
| Application environment | [HIP-1414](./hip-1414-hanzo-os-runtime.md) · [HIP-0528](./hip-0528-mods-the-app-sdk.md) · [HIP-0504](./hip-0504-unified-design-system.md) · [HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md) | Native/web runtimes, workspace shell, extensions, components and generated views. |
| Creative applications | [HIP-1406](./hip-1406-hanzo-creative-standard-library.md) · [HIP-0506](./hip-0506-hanzo-studio-agentic-creative-runtime.md) · [HIP-1416](./hip-1416-hanzo-design.md) · [HIP-1413](./hip-1413-hanzo-audio.md) | Shared editable resources, catalog, design and real-time processing; editor HIPs own their semantics. |
| Business applications | [HIP-1048](./hip-1048-team.md) · [HIP-1107](./hip-1107-bot-runs-on-a-surface.md) · [HIP-1120](./hip-1120-crm-sales-pipeline.md) · [HIP-1220](./hip-1220-commerce-the-merchant-half.md) · [HIP-0903](./hip-0903-agentic-company.md) | Collaboration, durable agents, customer records, commerce and autonomous company policy. |
| Infrastructure | [HIP-0117](./hip-0117-cloud-in-a-box.md) · [HIP-1104](./hip-1104-base-hosted-backend.md) · [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md) · [HIP-1343](./hip-1343-visor-the-sandbox-runtime.md) · [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md) · [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) | Cloud, records, files, isolated execution and authorized fleet. |
| Research and proof | [HIP-1333](./hip-1333-train-one-endpoint-for-training.md) · [HIP-1334](./hip-1334-research-unified-runtime.md) · [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) · [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) · [HIP-0901](./hip-0901-proof-of-ai-native-execution-proofs.md) · [HIP-1105](./hip-1105-benchmark-measurement-arena.md) | Training, reproducible experiments, evolution, scoped proof and measured performance. |

## Canonical layers

The following layers constitute the §16.1 canonical architecture of the Hanzo
ecosystem. Each layer is named as a literal term and mapped to its owning HIP
(or to HIP-1474's canonical product set where that HIP already owns the
mapping). HIP-1474 is the normative reference for the product set, status
taxonomy, evidence contract, probe rule, and `ecosystem-status.json` schema;
this section references it rather than duplicating its content.

| Canonical Layer | Literal Term | Owning Reference | Notes |
|---|---|---|---|
| PersonalOS | `PersonalOS` | HIP-1414 (hanzo-os), HIP-0527 (tenancy) | Scoped workspace profile; "Personal OS" in mental-model diagram |
| BusinessOS | `BusinessOS` | HIP-1414 (hanzo-os), HIP-0527 (tenancy) | Scoped workspace profile; "Business OS" in mental-model diagram |
| hanzo app | `hanzo app` | HIP-1418 (application catalog) | Brand entry point; HIP-1418 §1 lists 99 apps |
| hanzo bot | `hanzo bot` | HIP-1107 | Durable agents on a surface; HIP-1474: `hanzo-bot` live |
| hanzo team | `hanzo team` | HIP-1048 | Collaboration; HIP-1474: `hanzo-team` live |
| hanzo dev | `hanzo dev` | HIP-1330 (Draft) | Agent loop; HIP-1474: `hanzo-dev` live |
| hanzo cyber | `hanzo cyber` | HIP-1418 §11 (proposed) | Proposed in app catalog; no dedicated owning HIP yet |
| hanzo commerce | `hanzo commerce` | HIP-1220 | Merchant half; HIP-1474: `hanzo-commerce` beta |
| business graph | `business graph` | HIP-1198 (graph capability) | Assertion plane; HIP-1474: `hanzo-business-graph` in_development |
| ontology | `ontology` | HIP-1198 (graph), HIP-0526 (semantic memory) | No dedicated ontology HIP; schema lives in graph assertions |
| hanzo cloud | `hanzo cloud` | HIP-1230 | Container plane; HIP-1474: `hanzo-cloud` beta |
| hanzo network | `hanzo network` | HIP-1173 (Final), HIP-0054 (Draft) | Zero Trust overlay; HIP-1474: `network` live |
| $AI | `$AI` | HIP-0001 (Final) | Native currency; chain/token params pending (issue #70) |
| storage | `storage` | HIP-1342 (disk), HIP-1337 (space/files), HIP-1348 (Draft) | Object, file, and verifiable storage economics |
| verification | `verification` | HIP-1348 (Draft), HIP-0901 (proofs), HIP-1103 (audit) | Tamper-evident trails, proof-of-AI, verifiable infrastructure |

> **Note:** HIP-0026, HIP-0054, HIP-1332, HIP-1403, HIP-1414, HIP-1330, HIP-1348 are **Draft**. Their normative content is not settled; references here point to the current draft text. HIP-1474 is also Draft.

## §16.1 Normative content by reference

HIP-0000 remains a living map, not a second normative specification. The
following §16.1 required elements are satisfied **by reference only** to their
owning HIPs. Each entry is one or two sentences plus the owning-HIP link.
Where an owning HIP is Draft, that is stated explicitly.

### Terminology

The canonical vocabulary for status (`live`, `beta`, `in_development`,
`proposed`, `unverified`), product identifiers (`hanzo-ai`, `hanzo-bot`, …,
`dollar-ai`), and layer names (`PersonalOS`, `BusinessOS`, …,
`verification`) is defined in [HIP-1474](./hip-1474-canonical-ecosystem-architecture-product-status-map.md) (Draft).
Capability-level terminology (e.g., `iam`, `graph`, `dev`, `network`) is
defined in [HIP-0139](./hip-0139-capability.md) and the `standard.json` manifest
([HIP-1400](./hip-1400-os-conformance-and-specification-manifest.md), Draft).

### Interfaces

Public wire interfaces are declared per capability in the owning HIPs and
collected in the `standard.json` layer map ([HIP-1400](./hip-1400-os-conformance-and-specification-manifest.md), Draft).
Key examples: `/v1/graph` (HIP-1198), `/v1/network` (HIP-1173), `/v1/dev`
(HIP-1330, Draft), `/v1/tasks` (HIP-1062), `/v1/flow` (HIP-1064), `/v1/auto`
(HIP-1063), model API (HIP-1211), IAM/OIDC (HIP-0026, Draft; HIP-0111).
No interface is normatively specified in this HIP.

### Ownership boundaries

Ownership follows the decomplection table in this HIP and the capability
registry ([HIP-0139](./hip-0139-capability.md)). Each capability has exactly one
owning HIP; no capability has a second authority. Product-level ownership
(which HIP owns `hanzo-bot`, `hanzo-team`, etc.) is defined in
[HIP-1474](./hip-1474-canonical-ecosystem-architecture-product-status-map.md)
(Draft) §1 Canonical Product Set. HIP-1418 owns the application catalog brand
(`hanzo-ai`); it does not own the runtime (HIP-1414) or infrastructure.

### Dependency direction

Dependencies flow **up** the mental-model diagram: applications depend on the
application environment (HIP-1414, Draft; HIP-0528, HIP-0504, HIP-1415);
the application environment depends on execution (HIP-1210, HIP-1213, HIP-1062,
HIP-1064, HIP-1063); execution depends on intelligence (HIP-0511, HIP-0039,
HIP-0510, HIP-1332 Draft, HIP-0043, HIP-0526); intelligence depends on
foundations (HIP-0139, HIP-0106, HIP-0026 Draft, HIP-0527, HIP-0128).
Infrastructure (HIP-0117, HIP-1104, HIP-1342, HIP-1343, HIP-0121, HIP-1325)
and research (HIP-1333, HIP-1334, HIP-1403 Draft, HIP-1401, HIP-0901,
HIP-1105) are orthogonal planes called by the layers above. Circular
dependencies between layers are prohibited; cross-layer calls go through
capability interfaces declared in `standard.json`.

### Security invariants

Zero Trust is mandatory at every boundary: service-to-service uses mTLS with
SPIFFE identities ([HIP-0054](./hip-0054-zero-trust-architecture-standard.md), Draft;
[HIP-1173](./hip-1173-network-the-zero-trust-overlay.md), Final); agent-to-service
uses short-lived IAM-issued JWTs ([HIP-0026](./hip-0026-identity-access-management-standard.md),
Draft; [HIP-0111](./hip-0111-iam-authentication-standard.md)); human operators use
BeyondCorp-style proxy, never VPN. All allow/deny decisions are logged to an
immutable audit trail ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)).
Verifiable infrastructure invariants (budget enforcement, provenance,
syscall boundaries) are specified in [HIP-1348](./hip-1348-reliable-economical-and-verifiable-ai-infrastructure.md) (Draft).
Proof-of-AI execution proofs are defined in [HIP-0901](./hip-0901-proof-of-ai-native-execution-proofs.md).

### Economic relationships

$AI is the native settlement currency ([HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md),
Final; chain/token parameters pending issue #70 — the 2T/$0.00001 vs deployed
100M/$0.01 conflict is undecided and not resolved here). Compute metering and
billing are defined in [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md)
and the cloud platform spec [HIP-1230](./hip-1230-platform-the-container-plane.md).
Commerce (merchant half) is [HIP-1220](./hip-1220-commerce-the-merchant-half.md).
Contributor XP and verified contribution projections are [HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md).
Research yield ($Y_R$) and Successor Research Lift ($L_R$) are [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) (Draft).
No economic parameter is normatively set in this HIP.

### Compatibility

Public interface compatibility is governed by [HIP-0135](./hip-0135-what-is-public.md) and
the capability contract [HIP-0139](./hip-0139-capability.md). A published HIP
number stays bound to its concept; the corpus removes obsolete text and retires
redundant proposals only when the successor preserves required semantics,
dependencies, and references. The generated index and repository process are
the authority for status and retirement. The `ecosystem-status.json` schema
([HIP-1474](./hip-1474-canonical-ecosystem-architecture-product-status-map.md), Draft)
is versioned (`schema_version: "1.0.0"`) and MUST remain backward-compatible
within a major version.

### Maturity

Maturity is expressed **only** through the status taxonomy in
[HIP-1474](./hip-1474-canonical-ecosystem-architecture-product-status-map.md)
(Draft): `live` (3 consecutive daily probe passes), `beta`, `in_development`,
`proposed`, `unverified`. HIP front-matter `status` (Living, Draft, Final) and
`implementation-*` fields convey specification maturity, not product release
status. HIP-0000's own status remains **Living**; it is a map, not a
specification that can be Final. Draft owning HIPs (HIP-0026, HIP-0054,
HIP-1332, HIP-1403, HIP-1414, HIP-1330, HIP-1348, HIP-1474) have unsettled
normative content; references to them do not imply stability.

## Ownership and decomplection

| Concern | Owner | It does not own |
|---|---|---|
| Identity and scope | [HIP-0026](./hip-0026-identity-access-management-standard.md), [HIP-0519](./hip-0519-one-identity-boundary.md), [HIP-0527](./hip-0527-tenancy.md) | A second login or tenant directory per app |
| Model generation | [HIP-0039](./hip-0039-zen-model-architecture.md) | Routing, decision authority or billing |
| Model selection | [HIP-0510](./hip-0510-enso-learned-router.md) | Permission to violate locality or policy |
| Structured decisions | [HIP-1332](./hip-1332-kai-the-decision-model.md) | Generative text or permission escalation |
| Durable runs | [HIP-1062](./hip-1062-tasks-the-durable-run.md) | Graph editing, triggers or UI session state |
| Workflow graphs | [HIP-1064](./hip-1064-flow-the-canvas-plane.md) | A second authoritative run store |
| Triggers | [HIP-1063](./hip-1063-auto-flows-that-run-themselves.md) | A second workflow engine |
| Application shell | [HIP-0528](./hip-0528-mods-the-app-sdk.md) | A second identity system or rendering protocol |
| UI substrate | [HIP-0504](./hip-0504-unified-design-system.md) | Application permissions or persistent mods |
| Generative UI | [HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md) | Arbitrary executable code or authority |
| Creative types and commands | [HIP-1406](./hip-1406-hanzo-creative-standard-library.md) | Editor-specific semantics or a second catalog |
| Studio | [HIP-0506](./hip-0506-hanzo-studio-agentic-creative-runtime.md) | A second graph engine or product specification |
| Native and web distribution | [HIP-1414](./hip-1414-hanzo-os-runtime.md) | A second app ecosystem or model gateway |
| Research and evidence | [HIP-1334](./hip-1334-research-unified-runtime.md), [HIP-1103](./hip-1103-audit-tamper-evident-trail.md), [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) | Unverified release claims or autonomous promotion |

For public interface ownership and compatibility, read [HIP-0135](./hip-0135-what-is-public.md) and
[HIP-0139](./hip-0139-capability.md). A published HIP number stays bound to its concept; the corpus
can remove obsolete text and retire redundant proposals only when the
successor preserves required semantics, dependencies and references.
The repository's process and generated index are the authority for status
and retirement, not an older lifecycle copied into this overview.

## Expansion order

This is a dependency-aware implementation sequence, not a release calendar.
Each increment must have an independently verifiable working vertical slice.

1. **Foundations:** establish identity, scope, capability and conformance
   manifests, isolated execution, records, files and verified recovery.
2. **Intelligence and tools:** qualify Zen/Enso/Kai and local/remote placement,
   typed tools, memory and authorization. Measure real supported hardware.
3. **Durable work:** qualify an agent run, graph, trigger, approval, retry,
   cancellation and recovery against the same authoritative history.
4. **Application environment:** qualify the common shell, personal/business
   scopes, generated views and mod lifecycle. Add browser-native execution
   first, optional Linux guest compatibility and native boot independently.
5. **Products:** implement editable creative applications and live audio;
   prove the CRM, commerce and Team/Bot vertical slices against real state.
6. **Sovereign scale:** qualify fleet enrollment, placement, metering,
   proof coverage, distributed training, privacy and verified capacity.
7. **Recursive improvement:** retain hypotheses, frozen gates, artifacts,
   negative results and replication evidence; promote only through the
   conformance and evolutionary standards.

Parallel implementation is encouraged where contracts are pinned. A component
is not shipped because an adjacent component or its specification is ready.

## Research and network context

The decentralized compute and settlement architecture is defined by
[HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md), [HIP-0901](./hip-0901-proof-of-ai-native-execution-proofs.md) and [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md). The current chain or token
parameters and settlement status belong in their owning standards and actual
release evidence, not this map. Registered devices are not equivalent to
usable accelerator capacity. Research progression and evolutionary fitness
are defined in [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) and [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md); contributor XP is defined in
[HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md). Model size and research targets are not measured intelligence or
proof of a release.

Hanzo Science has three bounded evolutionary levels: Level I improves models and algorithms; Level II improves discovery strategies; Level III improves allocation and coordination of research campaigns. HIP-1401 owns genomes, populations and operators; HIP-1403 owns scientific protocol, sealed qualification, meta-evolution and durable campaign lifecycle; HIP-1334 owns research records, HIP-1062 owns workflow execution, HIP-1105 owns comparative benchmark publication and HIP-1402 owns verified contribution projections. The shared Python/Rust SDK is a binding to these contracts, not another research backend. hanzod supervises execution independently of agent sessions. Safety, evaluator custody, authority and budgets remain outside the evolutionary search space.

## Learning-order extensions (pointers to canonical layers)

The canonical layers from §16.1 are also reachable via the learning order:

| Layer | Start here | What you learn |
|---|---|---|
| PersonalOS / BusinessOS | [HIP-1414](./hip-1414-hanzo-os-runtime.md) (Draft) · [HIP-0527](./hip-0527-tenancy.md) | Scoped workspace profiles; tenancy model |
| hanzo app | [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) (Draft) | 99-app catalog, launch contract, status evidence |
| hanzo bot | [HIP-1107](./hip-1107-bot-runs-on-a-surface.md) | Durable agents on a surface |
| hanzo team | [HIP-1048](./hip-1048-team.md) | Collaboration, shared workspaces |
| hanzo dev | [HIP-1330](./hip-1330-dev-the-agent-loop.md) (Draft) | Agent loop capability |
| hanzo cyber | [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §11 (proposed) | Proposed; no dedicated HIP yet |
| hanzo commerce | [HIP-1220](./hip-1220-commerce-the-merchant-half.md) | Merchant-facing commerce |
| business graph | [HIP-1198](./hip-1198-graph-assertion-plane.md) | Assertion plane, graph capability |
| ontology | [HIP-1198](./hip-1198-graph-assertion-plane.md) · [HIP-0526](./hip-0526-semantic-memory.md) | Graph assertions + semantic memory |
| hanzo cloud | [HIP-1230](./hip-1230-platform-the-container-plane.md) | Container plane, fleet enrollment |
| hanzo network | [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md) · [HIP-0054](./hip-0054-zero-trust-architecture-standard.md) (Draft) | Zero Trust overlay, ZT standard |
| $AI | [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) | Native currency, tokenomics (params pending #70) |
| storage | [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md) · [HIP-1337](./hip-1337-space-workspaces-drives-and-files.md) · [HIP-1348](./hip-1348-reliable-economical-and-verifiable-ai-infrastructure.md) (Draft) | Object, file, verifiable storage |
| verification | [HIP-1348](./hip-1348-reliable-economical-and-verifiable-ai-infrastructure.md) (Draft) · [HIP-0901](./hip-0901-proof-of-ai-native-execution-proofs.md) · [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) | Verifiable infra, proofs, audit |

## How to contribute

Read the owning HIP and its prerequisites, identify the exact implementation
repository and supported target, and provide a reproducible test and evidence.
If a concept already has a HIP, extend the owning standard or propose a
compatible amendment instead of creating another owner. Keep the numerical
index, reading paths, status vocabulary and capability registry consistent.
For implementation and publication requirements use [HIP-0036](./hip-0036-ci-cd-build-system-standard.md), [HIP-1105](./hip-1105-benchmark-measurement-arena.md)
and [HIP-1400](./hip-1400-os-conformance-and-specification-manifest.md).

## References

- [Hanzo documentation](https://docs.hanzo.ai)
- [Hanzo standards](https://hips.hanzo.ai)
- [HIP repository and contribution process](https://github.com/hanzoai/hips)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
