---
hip: "0000"
title: Hanzo AI Architecture & Framework
author: Hanzo AI Team
type: Meta
category: Meta
status: Living
created: 2024-12-20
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

## Canonical architecture

HIP-0000 is the living top-level map for **hanzo — Open Intelligence**. It owns
terminology, layer boundaries and dependency direction; it does not replace the
owning HIP for a capability or turn a proposed design into an implementation
claim. `standard.json.architecture` is the machine-readable projection of this
map. Existing HIP numbers remain stable.

| Layer | Canonical responsibility | Owning HIPs |
|---|---|---|
| **hanzo** | Customer-facing intelligence ecosystem and economic architecture | HIP-0000, HIP-1418, HIP-1472, HIP-1473, HIP-1474 |
| **hanzo os** | One runtime environment; PersonalOS and BusinessOS are scoped workspace profiles, not competing operating systems | HIP-1414, HIP-1400, HIP-0528, HIP-0504, HIP-1415 |
| **Application environment** | hanzo app is the interface, hanzo bot the workforce, hanzo team the workplace, and the 97-application catalog is the shared product directory | HIP-1418, HIP-1107, HIP-1048, HIP-1419, HIP-0528 |
| **Economic production** | hanzo dev implements, hanzo science evaluates, hanzo cyber composes authorized security capabilities, and hanzo commerce owns commercial records and entitlements | HIP-1330, HIP-1404, HIP-1403, HIP-0054, HIP-0210, HIP-1146, HIP-1220, HIP-0018 |
| **Knowledge** | hanzo business graph, typed schemas and vocabularies, semantic memory and permissioned context accumulate organizational knowledge without creating application silos; a dedicated ontology owner remains outstanding | HIP-0522, HIP-1198, HIP-1260, HIP-0526, HIP-0026, HIP-0527 |
| **Intelligence** | Jin predicts, Enso routes, Kai returns structured decisions, Zen generates, Sekai plans in simulation, and agents, tools and events execute under policy | HIP-0511, HIP-0003, HIP-0510, HIP-1332, HIP-0039, HIP-0007, HIP-0009, HIP-0010, HIP-0300, HIP-1213, HIP-0132, HIP-1190, HIP-1347 |
| **Execution** | hanzo cloud, inference, compute, storage and sandboxes provide durable and isolated execution | HIP-0117, HIP-1230, HIP-0043, HIP-0121, HIP-1342, HIP-1325, HIP-1104, HIP-1165, HIP-1337, HIP-1146 |
| **Coordination** | hanzo network owns authorized coordination, verification (referencing `LP-5220`) and settlement; `$AI` emission is fixed by HIP-0001 and HIP-1479, and remains subject to its deployment evidence, deployment evidence and legal review | HIP-0024, HIP-0001, HIP-1479, HIP-0096, HIP-0097, HIP-1173 |

### Terminology and ownership

- **hanzo ai** is the customer-facing ecosystem. **hanzo os** is its runtime, not
  a second product catalog.
- **PersonalOS** and **BusinessOS** are workspace profiles of the same environment.
- **hanzo app**, **hanzo bot** and **hanzo team** are the interface, workforce and
  workplace. Launcher and command features belong to the shared application
  environment rather than separate desktop products.
- The **97 applications** are catalog entries. `app-catalog.json` records verified
  live versus beta status; a catalog entry alone is not a release.
- **Jin** predicts, **Enso** selects intelligence, **Kai** decides, **Zen** generates and
  **Sekai** plans in simulation (HIP-0511 owns that order). None of them grants permission,
  changes policy or owns billing.
- **Agents** are runtime principals. **Tasks** owns durable execution, **Flow**
  owns workflow composition, and **Bot** owns the persistent agent application.
- **Hanzo business graph** is permissioned organizational knowledge. Application
  records remain owned by their canonical backend capabilities.
- **hanzo network** coordinates authorized resources. Proposed `$AI` economics
  are not an operational or financial fact without protocol, deployment and
  legal evidence.

### Dependency direction and invariants

Identity, tenancy, authorization, secrets and audit are foundational and apply
at every boundary. Applications compose capabilities; they do not create
parallel identity, catalog, workflow, evidence or billing authorities.
Intelligence may recommend an action but cannot grant itself authority. Durable
execution records outlive interactive sessions. Knowledge is tenant-scoped and
permission-filtered before retrieval. Network participation and reputation never
confer operational privilege, commercial entitlement or governance authority by
themselves.

The architecture MUST preserve one identity boundary, one durable event
architecture, one persistent workforce, one permissioned knowledge layer, one
design system, one infrastructure architecture and one authoritative backend
source of truth. Kubernetes-first deployment does not require Docker. Public
`hanzoai/*` open-source and `hanzo-inc/*` commercial boundaries remain explicit.
Simulations, drafts, catalog entries and passing unit tests MUST NOT be presented
as functioning production systems.

### Maturity, evidence and editorial traceability

HIP-1474 owns the canonical product set and product-status map. Its proposed
`ecosystem-status.json` projection and probe receipts are separate from this layer
map and from `app-catalog.json`; no product is live merely because it appears in
either registry.

HIP status, runtime implementation fields and release evidence answer different
questions. `Final` means the specified thing exists; `implementation-go`,
`implementation-cpp` and `implementation-rust` record assessed runtime progress;
an absent field means unassessed. None of these substitutes for a reproducible
conformance test, signed artifact, supported target or deployment receipt.

`hip-reconciliation.json` records the corpus inventory and outstanding review
work. `evidence-catalog.json` records benchmark, test, release and inventory
evidence. `claims-catalog.json` records dated public claims and approval state.
`editorial-catalog.json` preserves canonical article identity, while
`traceability-catalog.json` links architecture invariants through owning HIPs,
implementations, contracts, tests, releases, documentation, publications and
measurement. `migration-catalog.json` records retired terms and redirects.
These are projections of the same specification system, not independent product
databases. Public claims require evidence and leadership approval; historical
content retains its original meaning and receives explicit correction or
supersession guidance.

## Learning order

The guided reading-path catalog in the repository is an editorial projection of
the HIP corpus. Follow the conceptual order on the [standards overview](https://hips.hanzo.ai/docs),
then follow each HIP's declared prerequisites as needed. Numbers are stable
addresses, not a curriculum or release sequence.

| Layer | Start here | What you learn |
|---|---|---|
| Foundations | [HIP-0139](./hip-0139-capability.md) · [HIP-0106](./hip-0106-hanzo-plugin-contract.md) · [HIP-0026](./hip-0026-identity-access-management-standard.md) · [HIP-0527](./hip-0527-tenancy.md) · [HIP-0128](./hip-0128-resource-surface-standard.md) | One capability, one contract; identity, tenancy and composition. |
| Intelligence | [HIP-0511](./hip-0511-model-families.md) · [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) · [HIP-0510](./hip-0510-enso-learned-router.md) · [HIP-1332](./hip-1332-kai-the-decision-model.md) · [HIP-0039](./hip-0039-zen-model-architecture.md) · [HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md) · [HIP-0043](./hip-0043-llm-inference-engine-standard.md) · [HIP-0526](./hip-0526-semantic-memory.md) | Jin predicts, Enso routes, Kai decides, Zen generates, Sekai plans; Engine executes models and memory holds scoped context. |
| Execution | [HIP-1210](./hip-1210-agents-define-run-keep.md) · [HIP-1213](./hip-1213-tools-the-tool-plane.md) · [HIP-1062](./hip-1062-tasks-the-durable-run.md) · [HIP-1064](./hip-1064-flow-the-canvas-plane.md) · [HIP-1063](./hip-1063-auto-flows-that-run-themselves.md) | Agents invoke tools, Flow authors graphs, Tasks owns runs, Auto owns triggers. |
| Application environment | [HIP-1414](./hip-1414-hanzo-os-runtime.md) · [HIP-0528](./hip-0528-mods-the-app-sdk.md) · [HIP-0504](./hip-0504-unified-design-system.md) · [HIP-1415](./hip-1415-generative-ui-a2ui-protocol.md) | Native/web runtimes, workspace shell, extensions, components and generated views. |
| Creative applications | [HIP-1406](./hip-1406-hanzo-creative-standard-library.md) · [HIP-0506](./hip-0506-hanzo-studio-agentic-creative-runtime.md) · [HIP-1416](./hip-1416-hanzo-design.md) · [HIP-1413](./hip-1413-hanzo-audio.md) | Shared editable resources, catalog, design and real-time processing; editor HIPs own their semantics. |
| Business applications | [HIP-1048](./hip-1048-team.md) · [HIP-1107](./hip-1107-bot-runs-on-a-surface.md) · [HIP-1120](./hip-1120-crm-sales-pipeline.md) · [HIP-1220](./hip-1220-commerce-the-merchant-half.md) · [HIP-0903](./hip-0903-agentic-company.md) | Collaboration, durable agents, customer records, commerce and autonomous company policy. |
| Infrastructure | [HIP-0117](./hip-0117-cloud-in-a-box.md) · [HIP-1104](./hip-1104-base-hosted-backend.md) · [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md) · [HIP-1146](./hip-1146-sandbox-compute-primitive.md) · [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md) · [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) | Cloud, records, files, isolated execution and authorized fleet. |
| Research and proof | [HIP-1333](./hip-1333-train-one-endpoint-for-training.md) · [HIP-1334](./hip-1334-research-unified-runtime.md) · [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) · [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) · [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) · [HIP-1105](./hip-1105-benchmark-measurement-arena.md) | Training, reproducible experiments, evolution, scoped proof and measured performance. |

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
2. **Intelligence and tools:** qualify Jin/Enso/Kai/Zen and local/remote placement,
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
[HIP-0024](./hip-0024-hanzo-sovereign-l1-chain-architecture.md), [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md), [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) (`LP-5220`) and [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md). The current chain or token
parameters and settlement status belong in their owning standards and actual
release evidence, not this map. Registered devices are not equivalent to
usable accelerator capacity. Research progression and evolutionary fitness
are defined in [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) and [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md); contributor XP is defined in
[HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md). Model size and research targets are not measured intelligence or
proof of a release.

Hanzo Science has three bounded evolutionary levels: Level I improves models and algorithms; Level II improves discovery strategies; Level III improves allocation and coordination of research campaigns. HIP-1401 owns genomes, populations and operators; HIP-1403 owns scientific protocol, sealed qualification, meta-evolution and durable campaign lifecycle; HIP-1334 owns research records, HIP-1062 owns workflow execution, HIP-1105 owns comparative benchmark publication and HIP-1402 owns verified contribution projections. The shared Python/Rust SDK is a binding to these contracts, not another research backend. hanzod supervises execution independently of agent sessions. Safety, evaluator custody, authority and budgets remain outside the evolutionary search space.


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
- [HIP repository and contribution process](https://factory.hanzo.ai/hanzoai/hips)
- Engineering Report — [Hanzo Vertical Agentic Cloud](https://papers.hanzo.ai/pdfs/hanzo-vertical-agentic-cloud.pdf) (2026-12-19, Hanzo Research Paper)
- [Cloud Economics of a Sovereign OSS Stack](https://papers.hanzo.ai/pdfs/hanzo-cloud-economics.pdf) (2026-06-15, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
