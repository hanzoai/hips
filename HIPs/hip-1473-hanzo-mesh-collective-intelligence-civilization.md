---
hip: 1473
title: Hanzo Mesh — Collective Intelligence Civilization, Universal Decentralized Deployment & DAO Operating Architecture
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-11-29
requires: HIP-0014, HIP-0142, HIP-0903, HIP-1146, HIP-1173, HIP-1312, HIP-1325, HIP-1401, HIP-1403, HIP-1418, HIP-1471, HIP-1472, LP-7130
---

# HIP-1473: Hanzo Mesh — Collective Intelligence Civilization, Universal Decentralized Deployment & DAO Operating Architecture

## Abstract

*Intelligence belongs to everyone. Co-imagine. Co-create. Co-evolve.*

This proposal specifies **Hanzo Mesh** — the decentralized placement, replication, connectivity, and collective operating architecture that connects personal devices, community infrastructure, and managed or self-hosted **Hanzo Cloud** environments into a unified, permissioned collective intelligence civilization. It defines:

1. The unified 8-surface Hanzo brand architecture and the normative boundary between **Hanzo Cloud** (computing environment) and **Hanzo Mesh** (decentralized placement and connectivity fabric).
2. Eight heterogeneous participant classes and six execution runtimes, together with strict mobile app-store and background-execution compliance guardrails.
3. **Publish with Hanzo** — a universal 5-mode deployment policy defaulting to `local-only`, failure-independent replication (`3`, `5`, `9`), and a strictly orthogonal 4-permission data safety boundary.
4. The normative `MeshApplicationManifest` YAML schema governing application metadata, specification bindings, deployment, execution, 3-tier data classification (`public_artifacts`, `private_records: authorized-nodes-only`, `credentials: never-replicate`), intelligence (`enso`, `zen`, `kai`), governance, and opt-in contributions.
5. The 10-layer Collective Infrastructure Stack and an explicitly non-forecast illustrative capacity model.
6. The **Hanzo DAO Operating Architecture**, mapping all 11 organizational functions across the 97-application catalog ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md)) under strict constitutional and delegated-authority bounds.
7. The 4-stage **Co-Imagination → Co-Creation → Co-Operation → Co-Evolution** lifecycle, the 5-scope permissioned federated **Collective Intelligence Graph**, and P0–P2 implementation priorities with a concrete First Proof acceptance target.

This document is a `Draft` architectural and protocol specification; it records normative requirements and staged milestones, not a claim that all P0–P2 capabilities are currently deployed in production.

## Motivation

Centralized cloud stacks concentrate compute, state, distribution, and governance behind single operators, while ad-hoc peer-to-peer networks routinely collapse on data safety, mobile platform policy, sandbox isolation, and accountability. A civilization-scale intelligence network requires a single coherent contract that:

- Lets any individual or organization start strictly `local-only` and opt into private, community, public, or hybrid-cloud placement without rewriting application code or leaking private state.
- Enforces hard boundaries between public reachability, public source, public data, and public execution so publishing an application never exposes private databases, regulated records, or credentials.
- Integrates heterogeneous devices — from smartphones to workstations, community servers, and GPU clusters — alongside human stewards without violating mobile operating-system or store policies.
- Grounds autonomous organizational and DAO operations in guarded state machines ([HIP-1312](./hip-1312-company-the-formation-machine.md), [HIP-0903](./hip-0903-agentic-company.md)), reproducible scientific and evolutionary qualification ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md), [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)), and auditable treasury constraints so autonomous agents never acquire unbounded authority.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. Unified Brand Architecture & Cloud-Mesh Boundary

Hanzo's collective intelligence architecture is organized around one mission — **Intelligence belongs to everyone. Co-imagine. Co-create. Co-evolve.** — exposed through eight distinct, non-overlapping brand surfaces:

| Surface | Normative Role | Canonical Anchor |
|---|---|---|
| **Hanzo AI** | Customer-facing brand for the unified adaptive intelligence and 97-application ecosystem | [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) |
| **Hanzo OS** | Adaptive native, desktop, mobile, and web application runtime across local and remote targets | [HIP-1414](./hip-1414-hanzo-os-runtime.md) |
| **Hanzo Network** | Zero-trust encrypted overlay, post-quantum identity, peer discovery, and settlement substrate | [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md), Lux `LP-7130` |
| **Hanzo Mesh** | Decentralized placement, content-addressed replication, health-aware routing, and collective compute/storage fabric | This HIP |
| **Hanzo Science** | Pre-registered, sandboxed, independently replicated autonomous scientific discovery | [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) |
| **Hanzo Dev** | Isolated, verifiable autonomous software engineering, review, and co-creation runtime | [HIP-1330](./hip-1330-dev-the-agent-loop.md) |
| **Hanzo Company** | Guarded state machine for legal entity formation, governance, and autonomous organizational execution | [HIP-1312](./hip-1312-company-the-formation-machine.md), [HIP-0903](./hip-0903-agentic-company.md) |
| **Hanzo.app** | Unified member workspace, application launcher, community participation, and DAO operating surface | [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) |

#### 1.1 Hanzo Cloud vs. Hanzo Mesh

Specifications, APIs, UI surfaces, and operational runbooks MUST maintain the following distinction:

- **Hanzo Cloud** ([HIP-1230](./hip-1230-platform-the-container-plane.md), [HIP-0014](./hip-0014-application-deployment-standard.md)) is a **computing environment** — managed or self-hosted server infrastructure providing durable control planes, container scheduling, object storage, and elastic compute pools.
- **Hanzo Mesh** (this HIP) is a **decentralized placement and connectivity fabric** — the peer-authenticated routing, replication, and scheduling protocol that binds personal devices, community operators, enterprise nodes, and Hanzo Cloud regions under one manifest and policy model.

Hanzo Mesh MUST NOT fork Hanzo Cloud's application contracts, IAM tenancy model ([HIP-0026](./hip-0026-identity-access-management-standard.md)), or single-control-plane guarantees ([HIP-0139](./hip-0139-capability.md)). Workloads targeting Hanzo Cloud MAY place replicas or burst tasks onto authorized Mesh pools, and Mesh-deployed applications MAY bind private state or ingress to Hanzo Cloud under explicit `hybrid-cloud` policy (§4).

#### 1.2 Composition With Canonical Authorities (Zero Duplicate Contracts)

Hanzo Mesh composes strictly onto existing canonical HIPs and MUST NOT introduce a competing manifest format, deployment pipeline, node daemon, workspace policy engine, or useful-work proof system:

- **Build & Application Deployment** ([HIP-0142](./hip-0142-one-manifest-five-kinds.md), [HIP-0014](./hip-0014-application-deployment-standard.md)): `hanzo.yml` (`HIP-0142`) remains the single repository build-fabric manifest and `hanzoai/platform` (`HIP-0014`) remains the canonical build, deploy, health-check, and rollback pipeline. `MeshApplicationManifest` (§5) binds to signed artifacts produced by those contracts for decentralized placement.
- **Owned-Machine Enrollment & PQ Overlay** ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md), Lux `LP-7130`, [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md)): Personal laptops, home computers, and workstations attach through `/v1/node` (`HIP-1325`, `hanzod`) over post-quantum peer identities and gossip (`LP-7130`) projected into `/v1/network` (`HIP-1173`).
- **Workspace & Deployment Policy** ([HIP-1471](./hip-1471-workspace-blueprint.md)): `HIP-1471` owns the versioned `WorkspaceBlueprint` contract, its four workspace deployment modes (`local`, `hybrid`, `sovereign`, `cloud`), monotonic policy-layer narrowing, and `WB006` credential-shape rejection. **Publish with Hanzo** (§4) and `MeshApplicationManifest` (§5) project an admitted `WorkspaceBlueprint` onto Mesh placement and MUST NEVER widen egress, data visibility, or credential rules beyond `HIP-1471`.
- **Decentralized Intelligence Factory & PoUI** ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md), [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §9–§15): `HIP-1472` owns the eight classes of intelligence mining, `PoUIReceipt` schemas, independent verification gates, and gated `$AI` settlement policy. `HIP-1473` supplies the Mesh placement substrate and autonomous DAO operating runtime ([HIP-1312](./hip-1312-company-the-formation-machine.md), [HIP-0903](./hip-0903-agentic-company.md)) over which Factory contributions execute.

### 2. Heterogeneous Participant Classes & Execution Runtimes

A collective intelligence network spans heterogeneous hardware, connectivity, and human agency. Admission and scheduling MUST classify every participant by both **participant tier** and **execution class**; schedulers MUST NOT treat heterogeneous nodes as interchangeable.

#### 2.1 Eight Participant Tiers

| # | Participant Tier | Typical Availability | Primary Roles | Trust & Isolation Posture |
|---|---|---|---|---|
| 1 | **Smartphones** | Intermittent, battery/thermal-constrained | Human interface, local personal inference, review/approval, foreground sync | Platform-restricted sandbox; strict store compliance (§3) |
| 2 | **Laptops** | Session-bound, mobile | Interactive apps, local WASM/native dev, personal inference, opt-in co-creation | User-owned local runtime; OS sandbox / `hanzod` ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)) |
| 3 | **Home computers** | Periodic / always-on residential | Personal & family private-mesh hosting, encrypted backup replicas, local agents | User-owned `/v1/node` ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)); NAT-traversed encrypted overlay |
| 4 | **Workstations** | High duty cycle, multi-core/local GPU | Heavy compilation, local model serving, CAD/3D/simulation, isolated `Dev` runs | User/org-owned `/v1/node` ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)); isolated worker / microVM sandbox ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)) |
| 5 | **GPU clusters** | High availability, high interconnect | Model training, batch inference, large-scale `Science` experiments, simulation | Dedicated accelerator scheduler; attested execution |
| 6 | **Community servers** | Always-on, operator-run | Public-decentralized & community-mesh app hosting, content-addressed replicas, relays | Untrusted for private data; microVM isolated |
| 7 | **Enterprise infrastructure** | SLA-governed, audited | Regulated workloads, private-mesh & hybrid-cloud anchors, KMS custody, compliance | Hardware-attested, dedicated org tenancy, audited |
| 8 | **Humans** | Asynchronous, judgment-bearing | Co-imagination, specification, code/science review, governance quorum, ethical stewardship | First-class principals authenticated via IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md)) |

#### 2.2 Six Execution Classes

Every workload manifest (§5) MUST declare its permitted execution classes from the following closed set:

1. **`browser-wasm-webgpu`** — Portable native WebAssembly with runtime WebGPU capability detection; zero-install, origin-isolated, no mandatory local VM ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §2).
2. **`mobile-restricted-native`** — OS-sandboxed mobile native execution and on-device local inference (e.g., neural-engine / GPU delegate) strictly constrained by foreground/OS-authorized execution policies (§3).
3. **`desktop-native-wasm-isolated`** — Local native binaries and Wasmtime modules ([HIP-0528](./hip-0528-mods-the-app-sdk.md)) of the machine owner's own work, coordinated by local `hanzod` over `/v1/node` ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)) with explicit user consent. Work leased from another party runs in a microVM ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2), never in these processes.
4. **`server-k3s-microvm`** — Linux server nodes running `k3s`, `containerd`, and the microVM runtime classes ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2) with Disk mounts ([HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md)) and no mandatory Docker daemon.
5. **`gpu-cluster`** — Multi-accelerator server pools scheduled for training ([HIP-1333](./hip-1333-train-one-endpoint-for-training.md)), high-throughput inference, and isolated `Science` evaluations ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) inside sandboxed containers.
6. **`trusted-enterprise`** — Hardware-attested, org-dedicated execution environments backed by KMS custody ([HIP-1134](./hip-1134-kms-secret-custody.md)), strict egress controls, and tamper-evident audit logging ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)).

Schedulers MUST reject any placement where a node's verified execution class does not match the manifest's `execution.allowed_classes` and data classification constraints (§4, §5).

### 3. Mobile Store & Background Execution Compliance

Mobile devices (iOS and Android) operate under binding platform OS constraints and app-store distribution policies — specifically Apple App Store Review Guidelines prohibiting on-device cryptocurrency mining and unapproved background compute, iOS `BGTaskScheduler` and thermal/battery budgets, and Google Play Developer Program Policies prohibiting on-device cryptocurrency mining alongside Android Doze, App Standby, and Foreground Service limits.

All mobile Hanzo clients and Mesh protocols MUST obey the following normative guardrails:

1. **Zero On-Device Mining**: Mobile clients MUST NOT perform on-device cryptocurrency mining, proof-of-work hashing, or undisclosed third-party compute harvesting under any deployment mode or feature flag.
2. **Foreground & OS-Authorized Execution Only**: Mobile participation MUST be explicitly opt-in, user-interruptible at any moment, and restricted to active foreground sessions or strictly OS-authorized maintenance windows (charging, unmetered Wi-Fi, nominal thermal state) for user-benefiting local tasks such as personal model inference, encrypted personal sync, or caching.
3. **No Covert Background Relaying**: Mobile devices MUST NOT act as always-on public mesh relays, public ingress gateways, or background multi-tenant compute workers.
4. **No Dependency on Mobile Background Compute**: Protocol liveness, replication availability (`3`/`5`/`9`), governance participation, and contribution eligibility MUST NEVER require or incentivize token-mined or background mobile compute. On mobile, participants contribute primarily through human judgment, approvals, review, local personal intelligence, and explicitly authorized lightweight sync.
5. **Thermal & Battery Circuit Breakers**: Local mobile inference and sync workers MUST enforce configurable battery floor, thermal throttling, and cellular-data opt-out guards, pausing cleanly and preserving checkpointed state on OS suspension.

### 4. Publish with Hanzo — Universal Deployment Policy & 4-Permission Data Safety Boundary

Every Hanzo application and user-built artifact supports **Publish with Hanzo** under one uniform deployment policy.

#### 4.1 Five Deployment Modes

| Mode | Reachability | Node Pool | Default? |
|---|---|---|---|
| `local-only` | Localhost / local device only | Current user device only | **Yes (mandatory default)** |
| `private-mesh` | Authenticated org/user overlay only ([HIP-1173](./hip-1173-network-the-zero-trust-overlay.md)) | Explicitly enrolled user or org nodes | No |
| `community-mesh` | Community / DAO members with signed grant | Community-authorized operator pool | No |
| `public-decentralized` | Public internet / content-addressed gateways | Failure-independent qualified mesh nodes | No |
| `hybrid-cloud` | Policy-routed across Mesh and Hanzo Cloud | Authorized Mesh nodes + Hanzo Cloud regions | No |

All new applications, drafts, notebooks, workspaces, and agent runs MUST initialize in `local-only` mode. Transitioning out of `local-only` MUST require an explicit, signed user or governance authorization naming the target mode and explicit grants for the four permissions below.

**Monotonic Composition With [HIP-1471](./hip-1471-workspace-blueprint.md) Workspace Deployment Modes:** When an application executes inside a workspace governed by a `WorkspaceBlueprint` ([HIP-1471](./hip-1471-workspace-blueprint.md)), the resolved `HIP-1471` deployment mode (`local`, `sovereign`, `hybrid`, or `cloud`) acts as an outer policy ceiling that Mesh placement MUST only narrow:

- `HIP-1471` `local` permits only `local-only` (no outbound mesh placement).
- `HIP-1471` `sovereign` permits `local-only` or org-bounded `private-mesh` (never `community-mesh`, `public-decentralized`, or external cloud fallback).
- `HIP-1471` `hybrid` permits `local-only`, `private-mesh`, or policy-narrowed `hybrid-cloud`.
- `HIP-1471` `cloud` MAY project across any explicitly authorized mode subject to the four orthogonal permissions (§4.3) and `HIP-1471` layer narrowing precedence.

#### 4.2 Failure-Independent Replication

For `private-mesh`, `community-mesh`, `public-decentralized`, and `hybrid-cloud` modes, manifests MUST select a replication factor from the normative tier set:

- **`3`** — Baseline resilience across 3 failure-independent nodes (distinct physical hosts and, where available, distinct network/operator fault domains).
- **`5`** — High-availability resilience tolerating up to 2 simultaneous node or operator faults.
- **`9`** — Mission-critical / public-commons resilience across geographically and operator-diverse fault domains.

Placement engines MUST enforce anti-affinity across distinct operator identities, hardware hosts, and network prefixes where pool diversity permits, verify content digests (`sha256`) on every replica fetch, and record degraded-replication telemetry when the active healthy replica count falls below the target factor rather than silently downgrading durability claims.

#### 4.3 Four-Permission Data Safety Boundary

Visibility and execution rights MUST be decomposed into **four strictly orthogonal, independently granted, default-deny permissions**:

| Permission | Controls | Default |
|---|---|---|
| `public_accessibility` | Whether the application's public endpoint or UI is reachable by unauthenticated callers | `false` |
| `public_source` | Whether source code, HIP specifications, and build recipes are published publicly | `false` |
| `public_data` | Whether explicitly tagged `public_artifacts` are publicly readable and replicable | `false` |
| `public_execution` | Whether non-org / community nodes are authorized to execute application compute | `false` |

**Normative Data Safety Invariants:**

1. Granting `public_accessibility: true` MUST NOT implicitly enable `public_source`, `public_data`, or `public_execution`.
2. Publishing an application in ANY mode — including `public-decentralized` — MUST NEVER replicate private user databases, tenant operational stores, regulated records (PII, PHI, financial, legal), or secrets/credentials to unauthorized or public nodes.
3. Private records MUST be encrypted with tenant-scoped keys and constrained to `authorized-nodes-only` carrying valid IAM membership ([HIP-0026](./hip-0026-identity-access-management-standard.md)).
4. Credentials, signing keys, API tokens, and KMS key material MUST be classified `never-replicate`, custodied strictly via KMS ([HIP-1134](./hip-1134-kms-secret-custody.md)) or local OS secure enclaves, rejected on admission under [HIP-1471](./hip-1471-workspace-blueprint.md) `WB006` credential-shape scanning, and MUST NEVER be serialized into application bundles, snapshots, or mesh state shards.

### 5. Universal Decentralized Application Manifest Schema

Every deployable application, mod, or agentic service targeting Hanzo Mesh MUST ship a signed `MeshApplicationManifest` binding to the build artifact produced under [HIP-0142](./hip-0142-one-manifest-five-kinds.md) (`hanzo.yml`) and [HIP-0014](./hip-0014-application-deployment-standard.md), conforming to the following normative YAML schema:

```yaml
apiVersion: mesh.hanzo.ai/v1
kind: MeshApplicationManifest

application:
  id: "chat"                           # Stable catalog ID (HIP-1418) or scoped custom slug
  name: "Hanzo Chat"
  version: "1.0.0"
  hip: "HIP-1419"                      # Canonical specification identifier
  artifact_digest: "sha256:..."        # Immutable signed bundle digest
  sbom_digest: "sha256:..."            # HIP-0074 SBOM digest
  license: "Apache-2.0"                # Verified license expression (HIP-0137)

specification:
  contract_version: "1.0.0"
  build_manifest_kind: "service"       # Canonical HIP-0142 hanzo.yml kind
  workspace_blueprint_digest: "sha256:..." # Optional HIP-1471 WorkspaceBlueprint ceiling
  openapi_digest: "sha256:..."         # Typed API / MCP contract digest (HIP-0300)
  acceptance_gate_ref: "gate://..."    # Prospectively frozen test gate (HIP-1403)
  reproducible_build: true

deployment:
  mode: "local-only"                   # local-only | private-mesh | community-mesh | public-decentralized | hybrid-cloud
  replication_factor: 3                # 3 | 5 | 9 (ignored when mode == local-only)
  fault_domain_separation: "operator"  # host | operator | region
  permissions:
    public_accessibility: false
    public_source: false
    public_data: false
    public_execution: false
  health_probe:
    path: "/v1/health"
    interval_seconds: 15
    failure_threshold: 3

execution:
  allowed_classes:
    - "browser-wasm-webgpu"
    - "desktop-native-wasm-isolated"
    - "server-k3s-microvm"
  sandbox_runtime: "microvm"           # microvm | mobile-restricted | attested-enterprise
  mobile_background_compute: false     # MUST remain false (Section 3)
  egress_policy: "deny-by-default"
  resources:
    cpu_millicores: 1000
    memory_mib: 1024
    gpu_required: false

data:
  public_artifacts:
    enabled: false
    content_addressed: true
    replication_scope: "none"          # none | community-mesh | public-decentralized
    retraction_notice_ack: false       # MUST be true when replication_scope == public-decentralized
  private_records: "authorized-nodes-only"
  private_encryption: "tenant-kms-envelope"
  credentials: "never-replicate"       # MUST equal "never-replicate"

intelligence:
  enso:
    routing_policy: "local-first-private"  # HIP-0510 learned cascade policy
    allow_external_egress: false
  zen:
    model_family: "zen-open"           # HIP-0039 / HIP-0904 model policy
    local_weights_preferred: true
  kai:
    decision_policy_ref: "policy://..."    # HIP-1332 structured decision & guard rules
    structured_verdicts_only: true

governance:
  owner_org: "did:hanzo:org:..."
  constitution_ref: "constitution://..."
  upgrade_quorum: "2-of-3-maintainers"
  rollback_authority: "owner-or-safety-guardian"
  treasury_spend_limit_usd: 0          # Explicit zero-default; bounded by DAO constitution

contributions:
  opt_in: false                        # Mandatory default off (HIP-1418 Section 7)
  allowed_mutation_surfaces: []        # Subset of HIP-1401 Section 2 surfaces
  evaluation_gate_ref: "gate://..."    # Frozen HIP-1403 qualification gate
  xp_attribution: "hip-1402"           # Non-transferable XP only; no implicit settlement

signature:
  signer: "did:hanzo:principal:..."
  algorithm: "ml-dsa-65"               # Post-quantum signature (HIP-0005 / LP-7130)
  value: "ml-dsa-65:..."
```

#### 5.1 Normative Manifest Validation Rules

Admission controllers and local `hanzod` agents MUST reject any manifest violating these invariants:

1. `data.credentials` MUST equal `"never-replicate"`. Any other value or omission is a fatal validation error.
2. `data.private_records` MUST equal `"authorized-nodes-only"`.
3. `execution.mobile_background_compute` MUST be `false`.
4. When `deployment.mode` is `"local-only"`, all four `deployment.permissions.*` flags MUST be `false`.
5. When `deployment.mode` is `"public-decentralized"` and `data.public_artifacts.enabled` is `true`, `data.public_artifacts.retraction_notice_ack` MUST be `true` (acknowledging §9.2 P2P persistence limits) and `deployment.permissions.public_data` MUST be explicitly `true`.
6. Every admitted manifest MUST carry a valid cryptographic signature (`ml-dsa-65`) matching an IAM-authorized publisher for `governance.owner_org`.
7. Every admitted manifest MUST pass [HIP-1471](./hip-1471-workspace-blueprint.md) `WB006` credential-shape rejection and, when `specification.workspace_blueprint_digest` is bound, MUST monotonically satisfy the referenced `WorkspaceBlueprint` policy ceiling (§4.1).

### 6. Ten-Layer Collective Infrastructure Stack

Hanzo Mesh composes ten orthogonal layers without duplicating authority across layers:

| Layer | Component | Canonical Specs | Responsibility |
|---:|---|---|---|
| 10 | **Kai** | [HIP-1332](./hip-1332-kai-the-decision-model.md) | Structured policy decisions, command guards, anomaly triage, admission verdicts (never prose) |
| 9 | **Enso** | [HIP-0510](./hip-0510-enso-learned-router.md) | Learned multi-model & compute routing across local, mesh, and cloud cascades |
| 8 | **Engine** | [HIP-1211](./hip-1211-ai-the-model-api.md), [HIP-0039](./hip-0039-zen-model-architecture.md) | Local and distributed model inference execution (Zen open-weight models, WebGPU/Candle/GPU) |
| 7 | **Tasks** | [HIP-1062](./hip-1062-tasks-the-durable-run.md), [HIP-1063](./hip-1063-auto-flows-that-run-themselves.md), [HIP-1064](./hip-1064-flow-the-canvas-plane.md), [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) | Durable resumable runs, leases, idempotency, bounded retries, Flow & Auto DAGs, PoUI useful-work qualification |
| 6 | **IAM** | [HIP-0026](./hip-0026-identity-access-management-standard.md), [HIP-1134](./hip-1134-kms-secret-custody.md) | Identity, org/tenant scoping, delegated short-lived capability tokens, KMS secret custody |
| 5 | **VFS / S3** | [HIP-1337](./hip-1337-space-workspaces-drives-and-files.md), [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md), [HIP-1165](./hip-1165-s3-buckets-and-objects.md) | Distributed virtual filesystem, Disks, content-addressed object stores, encrypted shard persistence |
| 4 | **Sandbox** | [HIP-1146](./hip-1146-sandbox-compute-primitive.md) | microVM isolation on the native hypervisor, Disk mounts, pause/resume and snapshot/restore |
| 3 | **Cloud** | [HIP-1230](./hip-1230-platform-the-container-plane.md), [HIP-1122](./hip-1122-deploy-gitops-plane.md), [HIP-0014](./hip-0014-application-deployment-standard.md), [HIP-0142](./hip-0142-one-manifest-five-kinds.md) | Managed and self-hosted server computing environment, `hanzo.yml` build fabric, GitOps releases, hybrid burst pools |
| 2 | **Mesh** | This HIP, [HIP-1471](./hip-1471-workspace-blueprint.md), [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) | Signed service manifests, workspace deployment policy narrowing, `/v1/node` owned-machine attachment, failure-independent placement, health-aware routing, capability gossip, metering |
| 1 | **Network** | [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md), [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) (`LP-7130`) | Post-quantum encrypted peer links, zero-trust overlay, NAT traversal, relays, peer discovery |

#### 6.1 Required Mesh Substrate Primitives

Layer 1 (`Network`) and Layer 2 (`Mesh`) together MUST provide six core operational primitives:

1. **Encrypted Peer Links**: Mutual authentication bound to post-quantum node identities (`ML-DSA-65`, [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) / `LP-7130`) over authenticated encrypted transport; cleartext peer links MUST be rejected.
2. **NAT Traversal & Relays**: Direct peer-to-peer hole-punching (ICE/QUIC/ZAP) with automatic fallback to authenticated encrypted relay nodes (`community-mesh` or `Hanzo Cloud` relays) that cannot inspect end-to-end encrypted payloads.
3. **Signed Service Manifests**: Every advertised service endpoint, replica, and capability descriptor MUST be signed by its publishing principal and verified against its `MeshApplicationManifest` digest before routing traffic.
4. **Health-Aware Routing**: Routers MUST continuously track liveness, latency (p50/p95), error rates, thermal/quota backpressure, and replica digest freshness, draining unhealthy peers automatically without breaking active durable leases ([HIP-1062](./hip-1062-tasks-the-durable-run.md)).
5. **Verifiable Metering**: Nodes MUST emit signed, idempotent usage and availability receipts (compute class, CPU/GPU time, bytes transferred, storage duration) to the telemetry/audit plane ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md), [HIP-1405](./hip-1405-unified-global-analytics.md)) for transparent capacity accounting and future gated settlement (§10).
6. **Single Authority Preservation**: Mesh read/control surfaces MUST project through existing `/v1/network` ([HIP-1173](./hip-1173-network-the-zero-trust-overlay.md)), `/v1/node` ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)), and `/v1/tasks` ([HIP-1062](./hip-1062-tasks-the-durable-run.md)) contracts rather than spawning an unmanaged parallel control plane.

### 7. Collective Infrastructure Capacity Model (Illustrative Only)

> **Non-Forecast Disclaimer (Normative):** The equations and sample calculations in this section are an **illustrative sizing simulator only**. They are NOT adoption forecasts, current network telemetry, revenue projections, or SLA commitments. Real-world usable capacity is strictly lower than raw aggregate figures after replication, node churn, protocol overhead, network latency, and hardware qualification. **Device-hours MUST NOT be equated to GPU-hours.**

#### 7.1 Simulator Equations

For a homogeneous slice of participant class `c` with `users` total accounts, voluntary `opt_in_rate` in `[0, 1]`, allocated `storage_per_node` (in GiB), and active `hours_per_day` in `[0, 24]`:

```text
participating_nodes  = users * opt_in_rate
raw_storage          = participating_nodes * storage_per_node
device_hours_per_day = participating_nodes * hours_per_day
avg_concurrent       = device_hours_per_day / 24
```

To estimate conservative **usable** capacity for class `c`, planners MUST apply explicit derating factors:

```text
usable_storage       = (raw_storage * qualification_ratio * (1 - overhead_ratio)) / replication_factor
effective_concurrent = avg_concurrent * availability_ratio * qualification_ratio
```

Where:

- `replication_factor` is `3`, `5`, or `9` (§4.2), immediately dividing usable logical storage by at least `3x` to `9x` before metadata and erasure overhead.
- `overhead_ratio` accounts for encryption envelopes, content-addressed indexes, gossip state, re-replication churn buffers, and filesystem reserve.
- `qualification_ratio` is the fraction of opted-in nodes passing sandbox, bandwidth, integrity, and compatibility checks for the target execution class (§2.2).
- `availability_ratio` accounts for diurnal correlation, residential uplink contention, and unexpected disconnects.

#### 7.2 Illustrative Sensitivity Example (Hypothetical Inputs Only)

The table below illustrates how raw vs. derated usable figures diverge for a hypothetical pool of desktop/home-computer nodes (`storage_per_node = 100 GiB`, `hours_per_day = 8`, `replication_factor = 3`, illustrative `qualification_ratio = 0.70`, `overhead_ratio = 0.20`, `availability_ratio = 0.80`):

| Hypothetical Users | Opt-In | Participating Nodes | Raw Storage | Illustrative Usable Storage (`R=3`) | Device-Hours / Day | Avg Concurrent | Illustrative Effective Concurrent |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | 10% | 1,000 | 100 TiB | ~18.7 TiB | 8,000 | 333 | ~187 |
| 100,000 | 10% | 10,000 | 1.0 PiB | ~186.7 TiB | 80,000 | 3,333 | ~1,867 |
| 1,000,000 | 10% | 100,000 | 10.0 PiB | ~1.87 PiB | 800,000 | 33,333 | ~18,667 |

Capacity planning for AI inference or training MUST calculate each execution class (§2.2) independently and MUST report consumer CPU/WASM device-hours separately from verified `gpu-cluster` accelerator-hours.

### 8. Hanzo DAO Operating Architecture

Hanzo DAO combines human constitutional stewardship with verifiable autonomous execution on top of [HIP-1312](./hip-1312-company-the-formation-machine.md) (Company guarded state machine) and [HIP-0903](./hip-0903-agentic-company.md) (Agentic Company):

```text
Community Constitution + Governance + Treasury + Intelligence
                            │
                            ▼  (Guarded State Transitions & Delegated Scopes)
  Autonomous Organizational Execution: Team · Bot · Dev · Science · Flow · Auto
```

#### 8.1 Core Execution Engines

- **Team** ([HIP-1048](./hip-1048-team.md)) — Human and agent organizational collaboration, channels, reviews, and operational visibility.
- **Bot** ([HIP-1107](./hip-1107-bot-runs-on-a-surface.md)) — Persistent scoped agent workers bound to surfaces and delegated IAM roles.
- **Dev** ([HIP-1330](./hip-1330-dev-the-agent-loop.md)) — Isolated branch/worktree implementation, testing, PR submission, and release verification.
- **Science** ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) — Pre-registered experiments, frozen evaluation gates, and independent replication.
- **Flow** ([HIP-1064](./hip-1064-flow-the-canvas-plane.md)) & **Auto** ([HIP-1063](./hip-1063-auto-flows-that-run-themselves.md)) — Durable, inspectable DAG orchestration and event-driven automation over [HIP-1062](./hip-1062-tasks-the-durable-run.md) leases.

#### 8.2 Mapping All 11 Organizational Functions Across the 97-App Catalog

Every organizational function of a Hanzo DAO maps cleanly onto one of the 11 canonical suites of 9 applications defined in [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) (`app-catalog.json`):

| # | Organizational Function | HIP-1418 Suite | Mapped Applications (9 per Suite) |
|---:|---|---|---|
| 1 | **Collective Intelligence & Knowledge** | Intelligence | `chat`, `bot`, `agents`, `models`, `memory`, `search`, `knowledge`, `voice`, `translate` |
| 2 | **Documentation & Publication** | Office | `docs`, `sheets`, `slides`, `pdf`, `notes`, `whiteboard`, `forms`, `publish`, `reader` |
| 3 | **Member Productivity & Custody** | Personal | `mail`, `calendar`, `contacts`, `tasks`, `drive`, `browser`, `passwords`, `journal`, `budget` |
| 4 | **Brand, Identity & Visual Systems** | Design & Photography | `studio`, `design`, `image`, `photo`, `vector`, `draw`, `brand`, `fonts`, `assets` |
| 5 | **Media, Broadcast & Communications** | Film & Music | `film`, `effects`, `clips`, `sound`, `dj`, `animate`, `podcast`, `stream`, `transcribe` |
| 6 | **Software Engineering & Infrastructure** | Development | `dev`, `editor`, `terminal`, `git`, `api`, `database`, `notebook`, `deploy`, `cloud` |
| 7 | **Autonomous Operations & Approvals** | Automation | `flow`, `auto`, `jobs`, `integrations`, `mods`, `builder`, `monitor`, `approvals`, `scheduler` |
| 8 | **Growth, Distribution & Community Support** | Sales & Commerce | `crm`, `commerce`, `pos`, `marketing`, `campaigns`, `social`, `support`, `booking`, `sales` |
| 9 | **Governance, Legal & People Operations** | Business Operations | `team`, `projects`, `hr`, `recruit`, `legal`, `sign`, `company`, `captable`, `fundraise` |
| 10 | **Treasury, Accounting & Supply Operations** | Finance & Analytics | `accounting`, `finance`, `billing`, `payments`, `treasury`, `insights`, `erp`, `supply`, `data` |
| 11 | **R&D, Scientific Discovery & Simulation** | Science & Engineering | `research`, `science`, `train`, `eval`, `3d`, `cad`, `games`, `simulate`, `maps` |

Note: Mapping a catalog application to an organizational function defines architectural placement; operational readiness remains governed by `app-catalog.json` release verification receipts ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §3).

#### 8.3 Constitutional & Delegated-Authority Bounds

All DAO automation MUST enforce the following non-negotiable invariants:

1. **Guarded State Machines**: Sensitive transitions (entity changes, legal filings, treasury transfers, production releases, governance upgrades) MUST execute through closed guarded state tables ([HIP-1312](./hip-1312-company-the-formation-machine.md)) where unauthorized transitions are unrepresentable.
2. **Bounded Treasury Authority**: Autonomous agents MUST NEVER acquire unlimited treasury access. Every agent-initiated expenditure MUST be bounded by per-transaction, rolling-period, and category caps approved in the DAO constitution, require multi-party or governance quorum above threshold via `approvals`, and record immutable double-entry entries in `accounting` ([HIP-1001](./hip-1001-ledger-double-entry-ledger.md)), `treasury` ([HIP-1221](./hip-1221-treasury-the-reserve-fund.md)), and `audit` ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)).
3. **Immutable Constitutional Constraints**: Autonomous agents MUST NEVER self-modify the DAO constitution, governance voting quorums, emergency pause/rollback keys ([HIP-0098](./hip-0098-governance-upgrade-keys.md)), KMS signing policies ([HIP-1134](./hip-1134-kms-secret-custody.md)), or frozen evaluation gates ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) §2). Constitutional amendments MUST require explicit human governance ratification and time-locked review.
4. **Separation of Software Access, Reputation, and Governance**: Commercial software entitlements (such as Founders Edition under [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §4) and non-transferable contribution XP ([HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md)) are strictly distinct from DAO voting rights, equity ownership, or financial settlement. Reputation signals inform review priority; reputation MUST NOT silently confer write or treasury authority.

### 9. Co-Imagination → Co-Creation → Co-Operation → Co-Evolution & Collective Intelligence Graph

#### 9.1 Four-Stage Civilization Loop

Work across Hanzo Mesh progresses through four closed, evidence-backed stages:

1. **Co-Imagination**: Humans and agents formulate problems, specifications (HIPs), scoped work items, and falsifiable `HypothesisRecord` proposals ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) §1).
2. **Co-Creation**: Opt-in contributors and isolated `Dev` / `Science` / `Mods` runners produce immutable, content-addressed `EvolutionCandidate` artifacts ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) §1) inside microVM sandboxes, accompanied by SBOMs and reproducible test runs.
3. **Co-Operation**: Qualified releases are deployed via **Publish with Hanzo** (§4), operated across authorized Mesh and Cloud nodes under health-aware routing (§6), and stewarded by constitutional DAO operations (§8).
4. **Co-Evolution**: Operational telemetry, independent clean-room replication ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) §3), multi-objective Pareto selection ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) §4), and counter-evidence retractions ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) §4) continuously feed verified improvements back into Co-Imagination.

#### 9.2 Five-Scope Collective Intelligence Graph

Knowledge, artifacts, dependency graphs, experiments, and operational receipts are organized into five nested visibility scopes:

| Scope | Visibility Boundary | Examples |
|---|---|---|
| **1. Personal** | Single authenticated principal | Personal memory, notes, private files, local agent context |
| **2. Organizational** | Tenant / org IAM boundary ([HIP-0026](./hip-0026-identity-access-management-standard.md)) | Internal repos, customer records, private operational telemetry, audits |
| **3. Community** | Authorized DAO / community membership | Scoped bounties, governance proposals, shared benchmarks, contribution lineage |
| **4. Public** | Unauthenticated public read | Published HIPs, verified open-source releases, public datasets, replicated claims |
| **5. Network** | Cross-community protocol federation | Signed service manifests, capability registries, interoperability and health graphs |

**Normative Federation & Privacy Requirements:**

1. **Permissioned Federated Views Only**: The Collective Intelligence Graph MUST be realized as **permissioned federated views** over tenant-isolated stores, enforcing IAM ACLs, cryptographic provenance, and version pins at query time. Implementations MUST NEVER aggregate `Personal`, `Organizational`, and `Public` scopes into one universally readable database.
2. **Explicit Promotion Across Scopes**: Data MUST NEVER cross from a narrower scope (e.g., `Personal` or `Organizational`) to a broader scope (`Community`, `Public`, or `Network`) without an explicit, audited redaction and publishing action signed by an authorized principal.
3. **Public P2P Persistence & Retraction Limit Warning**: Artifacts published into `Public` or `public-decentralized` P2P scopes MUST be treated as effectively permanent once replicated to external peers. Conforming indexers and clients MUST honor signed retraction and supersession records ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) §4) by de-listing or marking retracted items, but **cryptographic retraction CANNOT guarantee physical deletion on independent third-party nodes**. Clients MUST display an explicit pre-publish warning and require `retraction_notice_ack: true` (§5) before admitting any `public-decentralized` data publication, and sensitive, personal, or regulated data MUST NEVER be published to public P2P scopes.

### 10. P0–P2 Implementation Priorities & First Proof

Implementation proceeds in three gated priority phases covering 11 workstreams:

#### 10.1 P0 — Core Foundation (Must Ship First)

1. **`P0.1` Unified Mesh Node Protocol**: End-to-end PQ-authenticated peer links (`LP-7130` / [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md)), `/v1/node` owned-machine enrollment ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)), zero-trust overlay projection ([HIP-1173](./hip-1173-network-the-zero-trust-overlay.md)), NAT traversal with encrypted relay fallback, signed `MeshApplicationManifest` validation, and health-aware routing.
2. **`P0.2` Public Application Deployment (`Publish with Hanzo`)**: Uniform CLI/UI workflow over [HIP-0142](./hip-0142-one-manifest-five-kinds.md) / [HIP-0014](./hip-0014-application-deployment-standard.md) build artifacts enforcing `local-only` default, all 5 deployment modes monotonically narrowed against [HIP-1471](./hip-1471-workspace-blueprint.md), the 4 orthogonal permissions, and `3`/`5`/`9` failure-independent placement.
3. **`P0.3` Distributed State & Recovery**: Content-addressed public artifact replication, encrypted `authorized-nodes-only` private state sync, microVM snapshot/restore to object storage ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R3), and automated re-replication on node loss.
4. **`P0.4` Workload Authorization & Isolation**: Short-lived IAM delegated capability tokens, microVM sandbox enforcement, mandatory `credentials: never-replicate` and [HIP-1471](./hip-1471-workspace-blueprint.md) `WB006` credential-shape admission gates, and negative cross-tenant and secret-exfiltration test suites.

#### 10.2 P1 — Collective Scale & Autonomous Organization

5. **`P1.1` Collective Resource Scheduling**: Heterogeneous 6-execution-class placement engine integrated with `Enso` ([HIP-0510](./hip-0510-enso-learned-router.md)) and `Kai` ([HIP-1332](./hip-1332-kai-the-decision-model.md)), enforcing thermal, quota, and fault-domain constraints.
6. **`P1.2` Mobile Participation**: Store-compliant iOS and Android clients supporting local personal inference, human review/approval workflows, and foreground/OS-authorized lightweight sync — verified compliant with §3 (zero mining, zero background relaying).
7. **`P1.3` Contribution Marketplace**: Opt-in scoped contribution tasks across the 97-app catalog ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) §9–§15), isolated `Dev`/`Science` runs, independent clean-room PoUI qualification and `PoUIReceipt` emission ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)), and non-transferable XP attribution ([HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md)).
8. **`P1.4` Collective Intelligence Graph**: 5-scope permissioned federated query views with strict IAM tenant ACLs, cryptographic provenance, version pins, and signed retraction propagation.
9. **`P1.5` Autonomous DAO Runtime**: Constitutional state machine binding `Company` ([HIP-1312](./hip-1312-company-the-formation-machine.md), [HIP-0903](./hip-0903-agentic-company.md)), `Approvals`, `Treasury` ([HIP-1221](./hip-1221-treasury-the-reserve-fund.md)), and `Team`/`Bot`/`Dev`/`Science`/`Flow`/`Auto` under hard spending caps and immutable constitutional guards.

#### 10.3 P2 — Civilization-Scale Co-Evolution & Gated Settlement

10. **`P2.1` Network-Wide Co-Evolution**: Cross-community `EvolutionCandidate` exchange ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md)), multi-operator independent replication ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)), and meta-optimization gated on sustained Successor Research Lift (`L_R > 1.0`) with zero replication regression.
11. **`P2.2` Economic Settlement (Gated)**: Optional metered peer settlement for qualified compute, storage, and verified PoUI contributions ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)). **Normative Gate:** Production activation of economic settlement is strictly blocked until all three prerequisites are independently signed off:
    - Canonical `$AI` tokenomics reconciliation under [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md),
    - Independent security qualification covering metering forgery, Sybil resistance, and replay attacks, and
    - Jurisdictional legal and regulatory review.

#### 10.4 First Proof (End-to-End Vertical Slice Acceptance)

Before declaring P0 complete, the implementation MUST pass one reproducible, end-to-end **First Proof** vertical slice on real infrastructure:

1. Select one existing catalog application from [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) and package it with a signed `MeshApplicationManifest` (§5) defaulting to `local-only`.
2. Verify local execution with real durable records and zero outbound mesh publication in `local-only` mode.
3. Explicitly authorize promotion to `private-mesh` across 3 failure-independent nodes (`replication_factor: 3`) over PQ-authenticated links ([HIP-1173](./hip-1173-network-the-zero-trust-overlay.md), [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) / `LP-7130`), verifying authenticated access and negative rejection of unauthenticated peers.
4. Explicitly authorize `public-decentralized` publication with `public_accessibility: true` and `public_data: false`, and execute an automated negative security test proving that:
   - Private tenant records remain strictly on `authorized-nodes-only`,
   - KMS credentials are never serialized or replicated (`credentials: never-replicate`), and
   - Submitting a manifest with `credentials != "never-replicate"` or `mobile_background_compute: true` is rejected by admission.
5. Terminate one of the 3 serving nodes mid-workflow and verify health-aware rerouting, automatic replica recovery, durable task resumption ([HIP-1062](./hip-1062-tasks-the-durable-run.md)), and verifiable signed receipts in the audit log ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)).

## Security Considerations

1. **Blast Radius of Public Publication**: The 4-permission separation (§4.3) and mandatory `local-only` default prevent accidental publication of private databases, source trees, or compute surfaces. Admission controllers MUST fail closed on missing or ambiguous data classifications.
2. **Credential Isolation**: Classifying credentials as `never-replicate` ensures that compromise of a community or public replica node cannot expose tenant KMS keys, OAuth tokens, or upstream provider credentials ([HIP-1134](./hip-1134-kms-secret-custody.md)).
3. **Untrusted Execution Isolation**: Community and public compute workloads MUST execute inside a microVM ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2) with `deny-by-default` egress and deterministic resource ceilings; host kernel syscalls and host filesystem traversal MUST be blocked.
4. **Autonomous Agent Governance Capture**: Closed guarded state machines ([HIP-1312](./hip-1312-company-the-formation-machine.md)), hard constitutional treasury caps (§8.3), and immutable evaluation gates ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) §2) prevent prompt injection, compromised agents, or colluding proposers from draining funds or rewriting constitutional limits.
5. **Sybil & Metering Integrity**: Capacity telemetry and metered usage receipts (§6.1) MUST be cryptographically signed and cross-verified by independent challengers before influencing placement trust or future P2.2 settlement; mobile devices are explicitly excluded from background compute incentives (§3).
6. **Public P2P Irreversibility**: Because P2P replication cannot guarantee physical erasure after publication (§9.2), sensitive, personal, or regulated data MUST be prevented from entering public scopes through pre-publish classification checks and explicit human confirmation.

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin: Hanzo's Native Currency
- [HIP-0014](./hip-0014-application-deployment-standard.md) — Application Deployment Standard
- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0039](./hip-0039-zen-model-architecture.md) — Zen Model Architecture
- [HIP-0074](./hip-0074-software-bill-of-materials-standard.md) — Software Bill of Materials Standard
- Lux `LP-7130` — Mesh Identity, Gossip & Payments (PQ)
- [HIP-0098](./hip-0098-governance-upgrade-keys.md) — Governance Upgrade Keys
- [HIP-0137](./hip-0137-one-license.md) — One License
- [HIP-0139](./hip-0139-capability.md) — Capability
- [HIP-0142](./hip-0142-one-manifest-five-kinds.md) — One Manifest, Five Kinds
- [HIP-0300](./hip-0300-unified-mcp.md) — Unified MCP
- [HIP-0510](./hip-0510-enso-learned-router.md) — Enso Learned Router
- [HIP-0528](./hip-0528-mods-the-app-sdk.md) — Mods: The App SDK
- [HIP-0903](./hip-0903-agentic-company.md) — The Agentic Company
- [HIP-0904](./hip-0904-zen6.md) — Zen6
- [HIP-1001](./hip-1001-ledger-double-entry-ledger.md) — Ledger: Double-Entry Ledger
- [HIP-1048](./hip-1048-team.md) — Team
- [HIP-1062](./hip-1062-tasks-the-durable-run.md) — Tasks: The Durable Run
- [HIP-1063](./hip-1063-auto-flows-that-run-themselves.md) — Auto: Flows That Run Themselves
- [HIP-1064](./hip-1064-flow-the-canvas-plane.md) — Flow: The Canvas Plane
- [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) — Audit: Tamper-Evident Trail
- [HIP-1107](./hip-1107-bot-runs-on-a-surface.md) — Bot: Runs on a Surface
- [HIP-1122](./hip-1122-deploy-gitops-plane.md) — Deploy: GitOps Plane
- [HIP-1134](./hip-1134-kms-secret-custody.md) — KMS: Secret Custody
- [HIP-1165](./hip-1165-s3-buckets-and-objects.md) — S3: Buckets and Objects
- [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md) — Network: An Org-Scoped Overlay
- [HIP-1211](./hip-1211-ai-the-model-api.md) — AI: The Model API
- [HIP-1221](./hip-1221-treasury-the-reserve-fund.md) — Treasury: The Reserve Fund
- [HIP-1230](./hip-1230-platform-the-container-plane.md) — Platform: The Container Plane
- [HIP-1312](./hip-1312-company-the-formation-machine.md) — Company: The Formation Machine
- [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) — Node — A Machine an Org Owns
- [HIP-1330](./hip-1330-dev-the-agent-loop.md) — Dev: The Agent Loop
- [HIP-1332](./hip-1332-kai-the-decision-model.md) — Kai: The Decision Model
- [HIP-1333](./hip-1333-train-one-endpoint-for-training.md) — Train: One Endpoint for Training
- [HIP-1337](./hip-1337-space-workspaces-drives-and-files.md) — Space: Workspaces, Drives and Files
- [HIP-1342](./hip-1342-disk-a-filesystem-on-an-object-store.md) — Disk: A Filesystem on an Object Store
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) — Evolutionary Candidate & Population Protocol
- [HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md) — Hanzo XP: Verified Contribution Protocol
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1405](./hip-1405-unified-global-analytics.md) — Hanzo Unified Global Analytics
- [HIP-1414](./hip-1414-hanzo-os-runtime.md) — Hanzo OS Runtime
- [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) — Hanzo AI — Application Catalog and Launch Contract
- [HIP-1471](./hip-1471-workspace-blueprint.md) — Workspace Blueprint — The Versioned Sovereign Workspace Contract
- [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) — Decentralized Intelligence Factory and Proof of Useful Intelligence (PoUI)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
