---
hip: 1506
title: "Hanzo Factory — Recursive Software Factory"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-27
requires: HIP-0000, HIP-0036, HIP-0118, HIP-1062, HIP-1103, HIP-1122, HIP-1146, HIP-1232, HIP-1401, HIP-1403, HIP-1414, HIP-1452, HIP-1472, HIP-1481, HIP-1482, HIP-1501, HIP-1504
---

# HIP-1506: Hanzo Factory — Recursive Software Factory

## Abstract

This specification defines **Hanzo Factory** — the recursive, constraint-gated, multi-objective **Software Factory** for continuously evolving software, intelligence, and infrastructure across the entire computing stack. Hanzo Factory standardizes:

1. **Canonical Ecosystem Positioning and Naming (§1):** Clear separation of authority and surface naming across **Hanzo Factory** (`hanzo.app/factory`, `/v1/factory`, `hanzo factory`, MCP `factory`, `hanzo.factory`), **Hanzo Zoo** (`hanzo.app/zoo`, `zen-zoo.hanzo.app`, `/v1/zoo`, `hanzo zoo`, MCP `zoo`, `hanzo.zoo`), **Hanzo Science** (single experimental evidence and reproducibility ledger), **Hanzo Cloud** (distributed compute OS), **Hanzo Network** (compute economy), **Zoo Network** (open intelligence research network: `zoo.network`, `zips.zoo.ngo`, `zoo.vote`), and **Lux Network** (interoperable blockchain settlement).
2. **18-Layer Evolution Surface (§2):** Explicit full-stack dependency graph from Hardware, Firmware, Kernel, and OS (`Hanzo Dō`) through Virtualization (`hanzo-vm`), Networking (ZAP/ZT), Consensus (Quasar), Storage, Blockchain, Cloud, AI Infrastructure, Intelligence (`Enso`/`Kai`/`Zen`/`HMEM`), Developer Tools, Agents (`Gen`), Applications, Personal Software, Business Software, and Factory itself.
3. **16 Evolutionary Strategies and Universal 10D Fitness Vector $F(x)$ (§3–§4):** Mandatory 10-gate fail-closed constraint filter followed by non-dominated multi-objective Pareto selection preserving distinct winners across throughput, latency, memory, energy, cost, reliability, edge, enterprise, air-gapped, and distributed targets.
4. **Native Code Builds and Zero-Bloat Verification (§5):** Deterministic native builds and test harnesses (Rust, Go, and native embedded browser execution inside `hanzo-vm`) with zero heavyweight JavaScript test harness bloat.
5. **Persistent Evolution Campaigns and Three Recursive Loops (§6–§7):** Software evolution, intelligence evolution, and Factory self-evolution under strict **separation of authority**, keeping independent evaluation, approval gates ([HIP-1452](./hip-1452-hanzo-approvals.md)), and protected release policies strictly outside any candidate's control.
6. **Personal, Business, and Decentralized Factory (§8–§9):** Strict user and tenant privacy boundaries for Personal and Business Factories, and an opt-in Decentralized Factory over Hanzo Network compute plus Science Ledger independent reproduction that separates compute compensation from accepted engineering improvement rewards.

## Motivation

Conventional software delivery treats builds, tests, and deployments as passive automation over manually authored commits, while ad-hoc agent loops optimize narrow scalar metrics on isolated repositories without cross-layer impact verification, rollback safety, or authority isolation.

The Hanzo corpus already establishes modular authorities for repository hosting ([HIP-1232](./hip-1232-git-repository-hosting.md)), CI ([HIP-0036](./hip-0036-ci-cd-build-system-standard.md)), GitOps deployment ([HIP-1122](./hip-1122-deploy-gitops-plane.md)), durable tasks ([HIP-1062](./hip-1062-tasks-the-durable-run.md)), microVM isolation ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)), tamper-evident audit trails ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)), evolutionary populations ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md)), scientific replication ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)), human approval gates ([HIP-1452](./hip-1452-hanzo-approvals.md)), Proof of Useful Intelligence ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)), Factory queue coordination ([HIP-1481](./hip-1481-factory-coordination-plane.md)), Quasar HA and PoAI compute receipts ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)), and the Autonomous Compute Network and `/v1/zoo` lineage API ([HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)).

This specification composes those authorities into one **Recursive Software Factory** contract without inventing duplicate identity, storage, queue, approval, or ledger authorities.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Canonical Positioning, Naming, and Ecosystem Surfaces

Every implementation, API gateway, CLI, MCP server, SDK, and documentation surface MUST preserve the locked seven-plane positioning and canonical identifiers below:

| System | Canonical Mandate | Canonical Surfaces & Identifiers | Authoritative Companion Specs |
|---|---|---|---|
| **Hanzo Factory** | Self-improving recursive software factory orchestrating Git, CI, CD, evolutionary campaigns, and Pareto promotion | Web `hanzo.app/factory` (with `factory.hanzo.ai`), API `/v1/factory`, CLI `hanzo factory`, MCP `factory`, namespace `hanzo.factory` | This HIP, [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md), [HIP-1481](./hip-1481-factory-coordination-plane.md) |
| **Hanzo Zoo** | Intelligence research OS spanning **Private**, **Federated**, and **Open** modes; manages model families, specimens, lineage DAGs, goals, and derived G1–G12 paired-format release certification (`Zen 8` strictly private research) | Web `hanzo.app/zoo`, `zen-zoo.hanzo.app`, API `/v1/zoo`, CLI `hanzo zoo`, MCP `zoo`, namespace `hanzo.zoo` | [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §6, [HIP-1491](./hip-1491-zen8-neural-moe.md) |
| **Hanzo Science** | Single experimental evidence and reproducibility ledger (pre-registration, runs, clean-room replication, sealed holdouts, derived certification proofs) | API `/v1/research` / Science Ledger (`HIP-1103` + `HIP-1403`) | [HIP-1103](./hip-1103-audit-tamper-evident-trail.md), [HIP-1334](./hip-1334-research-unified-runtime.md), [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) |
| **Hanzo Cloud** | Distributed compute OS: Quasar Pure-PQ ZAP (`:9999` / UDS) single-writer coordination, `hanzo-vm` ONLY microVM isolation, binary ZAP transport, universal `hanzod` 14-role supervision | `/v1/zap`, `/v1/ws`, `/v1/sse`, `/v1/node/capabilities` | [HIP-1146](./hip-1146-sandbox-compute-primitive.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md), [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) |
| **Hanzo Network** | Decentralized compute economy, PoAI execution proofs (`ReceiptEnvelopeV1`), QoS challenges, and `$AI` compute settlement | Chain `eip155:36963` (`hanzo/mainnet`), `hanzo.vote` | [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md), [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) |
| **Zoo Network** | Open intelligence research network and scientific commons governed by Zoo Labs Foundation DAO with open research rewards separate from compute compensation | `zoo.network`, `zips.zoo.ngo`, `zoo.vote`, chain `200200` (`zoo/mainnet`) | [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md), [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §6.4, `ZIP-0410`, `ZIP-0423` |
| **Lux Network** | Interoperable blockchain settlement, post-quantum consensus finality (`Q`/`B`/`M`-`T`/`F`/`Z`/`A` chains), and cryptographic verification infrastructure | `lux.network`, `lux.vote`, chain `96369` (`lux/mainnet`) | [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md), `LP-5220`, `LP-4015` |

Normative surface invariants:

1. **Zero duplicate authorities:** `/v1/factory` orchestrates campaigns, candidates, Pareto archives, and promotion pipelines over existing `/v1/git`, `/v1/ci`, `/v1/deploy`, `/v1/tasks`, `/v1/inbox/approvals`, and Science Ledger authorities. It MUST NOT create a second IAM, queue, approval store, or billing ledger.
2. **Hanzo Zoo vs. Zoo Network boundary:** **Hanzo Zoo** is the intelligence research OS operating in Private, Federated, or Open modes with Science Ledger as its single experimental record; **Zoo Network** is the open intelligence research commons (`zoo.network`, `zips.zoo.ngo`, `zoo.vote`). Private Hanzo Zoo research tracks (including `Zen 8`) MUST NEVER leak onto Zoo Network or public `/v1/models`.
3. **Local, self-hosted, and hosted parity:** `hanzo factory` and `/v1/factory` MUST speak the same native capability contract whether running offline on a single workstation, inside a private organization cluster, or on hosted Hanzo Cloud ([HIP-0119](./hip-0119-hanzo-service-conventions.md)).

### 2. The 18-Layer Evolution Surface

Hanzo Factory models the authorized software and systems estate as an explicit **18-layer dependency graph**. Every managed artifact MUST declare its layer, upstream source digest, license, supported hardware/platform targets, qualification gate, and verified rollback artifact:

| Layer | Name | Canonical Scope & Authorized Mutation Surface |
|---:|---|---|
| **L1** | **Hardware** | HDL/RTL designs, board/BOM specifications, accelerator/interconnect profiles, hardware-in-the-loop (HIL) validation harnesses |
| **L2** | **Firmware** | Open bootloaders, BMC/EC firmware, measured-boot verification chains (strictly respecting vendor secure-boot and anti-rollback fuses) |
| **L3** | **Kernel** | OS kernels, schedulers, memory/IO subsystems, eBPF/LSM policies, open device drivers, and GPU/NPU compute kernels |
| **L4** | **OS (`Hanzo Dō`)** | Sovereign base OS image, init/supervision (`hanzod`), immutable SquashFS/EROFS rootfs, system libraries, and [HIP-1414](./hip-1414-hanzo-os-runtime.md) runtime conformance |
| **L5** | **Virtualization (`hanzo-vm`)** | `hanzo-vm` microVM VMM (`RuntimeClass/vm`), pure-Rust `hanzo-container` CRI, `vm-measure`, `vm-store` crash-safe WAL, and sealed checkpoints ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)) |
| **L6** | **Networking (`ZAP` / `ZT`)** | Binary ZAP framing/transports (`/v1/zap`, `/v1/ws`, `/v1/sse`, [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md)), Pure-PQ TLS 1.3, `hanzozt/zt` dark-service mesh, and `hanzoai/ingress` |
| **L7** | **Consensus (`Quasar`)** | Domain 1 local Quasar HA (`:9999` / UDS), fencing epochs, lease durability, and Domain 2 BFT consensus ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)) |
| **L8** | **Storage (`SQL` / `KV` / `S3` / `Datastore`)** | `hanzoai/sql`, `hanzoai/kv`, `hanzoai/s3`, `hanzoai/datastore` (`LP-0400` Keeper), `hanzoai/disk`, and native `ZapDB` |
| **L9** | **Blockchain (`Lux` / `Hanzo` / `Zoo`)** | Multi-client chain engines (Go/Rust/C++), native `Q`/`B`/`M`-`T`/`F`/`Z`/`A` chains, canonical `0x50` PQ EVM lane, and settlement contracts ([HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md)) |
| **L10** | **Cloud** | `hanzoai/cloud` control plane, fenced authoritative writers (`reservations`, `fleet`, `gpu_queue`, `placement`, `billing`), IAM/KMS, O11y, and Tasks ([HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)) |
| **L11** | **AI Infrastructure** | `hanzo-engine` inference/quantization kernels, distributed SFT/RL training pipelines, batch schedulers, KV-cache engines, and `ReceiptEnvelopeV1` emitters |
| **L12** | **Intelligence (`Enso` / `Kai` / `Zen` / `HMEM`)** | Learned routing (`Enso`), structured decision models (`Kai`), generative checkpoints/adapters (`Zen`), and programmable memory banks (`HMEM`) tracked via Hanzo Zoo |
| **L13** | **Developer Tools** | Compilers, build/package tooling (`pkg.hanzo.ai`, `oci.hanzo.ai`), CLI (`hanzo`), SDKs, LSP/code intelligence, and native verification harnesses |
| **L14** | **Agents (`Gen`)** | Shared `Gen` execution harness, MCP tool servers, sandboxed tool routing, planning loops, and fault-to-fix pipelines ([HIP-1330](./hip-1330-dev-the-agent-loop.md), [HIP-1404](./hip-1404-errors-become-fixes.md)) |
| **L15** | **Applications** | Canonical first-party applications ([HIP-1418](./hip-1418-hanzo-ai-application-catalog.md)), desktop/mobile/web shells, and shared UI primitives |
| **L16** | **Personal Software** | User-owned private apps, local automations, personal knowledge workflows, and sovereign edge agents (§8) |
| **L17** | **Business Software** | Tenant-owned SaaS products, storefronts, internal operations, data pipelines, and guarded business workflows ([HIP-0903](./hip-0903-agentic-company.md), §8) |
| **L18** | **Factory** | Hanzo Factory itself — campaign schedulers, strategy generators, mutation planners, and Pareto archivists (strictly bounded by §7.4 separation of authority) |

Cross-layer rules:

1. **Transitive impact qualification:** A candidate mutating layer $L_i$ MUST trigger qualification of all declared dependent consumers across layers $L_{j \ge i}$ in its pinned dependency closure before promotion.
2. **Closed external dependencies:** Proprietary firmware, vendor drivers, or external services without owner modification authority MUST be treated as read-only boundaries optimized strictly through supported interfaces.
3. **Hardware-in-the-loop boundary:** Layers `L1`–`L3` MUST start in static verification, emulation, or disposable VMs and require dedicated authorized HIL qualification prior to physical hardware rollout; research executors MUST NEVER flash production hosts.

### 3. The 16 Evolutionary Strategies

Every Factory candidate generation step MUST declare one or more of the **16 canonical evolutionary strategies** below, bound to a pinned baseline revision and bounded mutation budget:

| # | Strategy ID | Evolutionary Transformation Class |
|---:|---|---|
| `1` | `algorithmic_rewrite` | Asymptotic complexity reduction, exact/approximate algorithm substitution, and numeric stability refinement |
| `2` | `memory_layout` | Zero-copy serialization, arena/slab allocation, cache-line packing, and allocation elimination |
| `3` | `concurrency_scheduling` | Lock-free structures, work-stealing queues, async I/O batching, and contention elimination |
| `4` | `kernel_vectorization` | SIMD (`NEON`/`AVX-512`), GPU/Metal/CUDA fused kernels, and quantized tensor layouts |
| `5` | `compiler_abi_tuning` | LTO, PGO, target-CPU specialization, link-order layout, and binary size trimming |
| `6` | `storage_indexing` | WAL compaction, LSM/B-tree/columnar indexing, page caching, and query-plan evolution |
| `7` | `protocol_framing` | Binary ZAP framing, header compression, stream multiplexing, and round-trip reduction |
| `8` | `caching_locality` | Multi-tier memoization, content-addressed build/artifact caching, and NUMA/node locality placement |
| `9` | `architecture_decomposition` | Module boundary refactoring, stateless/stateful separation, and hot-path extraction |
| `10` | `fault_recovery_hardening` | Quasar fencing enforcement, crash-safe WAL barriers, deterministic retry/backoff, and chaos-driven repair |
| `11` | `security_least_privilege` | Sandbox tightening (`hanzo-vm`, `CapEff=0`), PQ cryptography hardening, secret-surface reduction, and vulnerability patching |
| `12` | `native_dependency_pruning` | Removing transitive bloat, replacing interpreted or heavyweight runtime harnesses with native Rust/Go implementations (§5) |
| `13` | `invariant_test_synthesis` | Property-based testing, differential fuzzing, regression corpus expansion, and formal invariant checking |
| `14` | `intelligence_coevolution` | Co-optimizing routing (`Enso`), decision policies (`Kai`), fine-tuned weights/adapters (`Zen`), and memory retrieval (`HMEM`) |
| `15` | `energy_edge_minimization` | Thermal/wattage reduction, idle-sleep optimization, small-RAM/ARM64 edge profiling, and offline footprint reduction |
| `16` | `cross_layer_codesign` | Coordinated multi-layer candidate bundles (e.g., kernel + `hanzo-vm` + ZAP + storage) evaluated and rolled back atomically |

### 4. Universal 10-Dimensional Fitness Vector $F(x)$ and Constraint-Gated Pareto Selection

Candidate evaluation executes strictly in two ordered phases: **Mandatory Constraint Gate (§4.1)** followed by **Multi-Objective Pareto Selection (§4.2)**.

#### 4.1 Mandatory 10-Constraint Hard Gate (Fail-Closed First)

Before any candidate $x$ is scored on $F(x)$ or considered for Pareto admission, an independent verifier MUST confirm $C(x) = \bigwedge_{k=1}^{10} c_k(x) = \text{true}$ across all **10 non-negotiable hard constraints**:

| # | Hard Constraint | Fail-Closed Gate Requirement |
|---:|---|---|
| `1` | **Functional correctness** | 100% pass on deterministic unit, integration, and conformance suites with zero regressions |
| `2` | **Security** | Passes static/dynamic security scans, Pure-PQ crypto rules, least-privilege capabilities, and zero newly introduced vulnerabilities |
| `3` | **Privacy** | Zero unauthorized PII, secret, LAN-IP, or private-track leakage across artifacts, logs, telemetry, or public outputs |
| `4` | **Tenant isolation** | 100% pass on cross-tenant access, `hanzo-vm` boundary, and `HIP-0118` scope-enforcement checks |
| `5` | **Data integrity** | Zero silent corruption, fencing-epoch violation, torn WAL state, or unverified schema drift |
| `6` | **Protocol compatibility** | Byte-exact wire and ABI compatibility with declared ZAP, API, chain, or storage versions unless explicitly version-bumped |
| `7` | **Licensing** | Clean SBOM ([HIP-0074](./hip-0074-software-bill-of-materials-standard.md)), verified provenance, and strict compliance with [HIP-0137](./hip-0137-one-license.md) and upstream license obligations |
| `8` | **Reproducibility** | Content-addressed build inputs and deterministic clean-room replay match within declared statistical tolerances ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) |
| `9` | **Resource limits** | Execution, peak memory, storage, egress, and cost remain strictly within declared campaign and target ceilings |
| `10` | **Rollback** | Verified staged rollback artifact and exercised restore procedure exist before promotion is admissible |

Any single constraint failure ($c_k(x) = \text{false}$) MUST immediately disqualify $x$ from promotion regardless of performance gains. Disqualified candidates MUST still be archived as negative evidence in the Science Ledger to prevent redundant exploration.

#### 4.2 Universal 10D Fitness Vector $F(x)$ and Non-Dominated Pareto Archive

Every constraint-passing candidate $x$ is evaluated under matched hardware, workload, and budget conditions across the **Universal 10-Dimensional Fitness Vector**:

$$F(x) = \big(f_{\text{throughput}},\; f_{\text{latency}},\; f_{\text{memory}},\; f_{\text{energy}},\; f_{\text{cost}},\; f_{\text{reliability}},\; f_{\text{edge}},\; f_{\text{enterprise}},\; f_{\text{airgapped}},\; f_{\text{distributed}}\big)$$

| Dimension | Measured Objective / Target Profile |
|---|---|
| `1. throughput` | Verified sustained operations, tokens, requests, or transactions per second under load |
| `2. latency` | Tail latency (`p95`/`p99`), cold-start time, and time-to-first-result |
| `3. memory` | Peak resident memory (`RSS`/VRAM), allocator overhead, and binary/image footprint |
| `4. energy` | Measured joules per verified work unit and thermal/power efficiency |
| `5. cost` | Total verified compute, storage, and egress cost per successful outcome |
| `6. reliability` | Fault-injection survival (`HIP-1504` `FR-01..FR-25`), MTTR, error rate, and deterministic recovery |
| `7. edge` | Small-footprint, ARM64/Apple Silicon, intermittent-connectivity, and constrained-device performance |
| `8. enterprise` | Multi-tenant scale, auditability, compliance posture, and zero-downtime upgrade behavior |
| `9. airgapped` | Full offline sovereignty with zero external network, hosted key, or cloud fallback dependencies |
| `10. distributed` | Multi-node horizontal scaling, WAN resilience, and cross-domain coordination efficiency |

Normative Pareto selection rules:

1. **No destructive scalar collapse:** Factory MUST NOT collapse $F(x)$ into a single weighted scalar that discards domain-optimal winners. A candidate $a$ dominates $b$ ($a \succ b$) if and only if $a$ is no worse than $b$ on all active target dimensions and strictly better on at least one (with statistical significance verified in Science Ledger).
2. **Distinct profile winners preserved:** The campaign population ([HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md)) MUST preserve distinct non-dominated Pareto winners across throughput, latency, memory, energy, cost, reliability, edge, enterprise, air-gapped, and distributed deployment targets.
3. **Target-profile promotion:** A deployment policy selects a specific Pareto frontier point matching its declared target profile; promoting an edge winner MUST NOT overwrite an enterprise or high-throughput winner.

### 5. Native Code Builds, Verification Harnesses, and Zero-Bloat Testing

To maximize verification determinism, security, and execution density inside ephemeral `hanzo-vm` microVMs ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)), Factory build and verification pipelines MUST adhere to the native-first engineering discipline:

1. **Native builds and test runners:** Systems, infrastructure, node, cloud, engine, and CLI repositories MUST build and verify using **native toolchains and native test runners** — Rust (`cargo build` / `cargo test`), Go (`go build` / `go test`), and C/C++ native harnesses — producing static or minimal digest-pinned binaries.
2. **Native embedded browser verification:** End-to-end UI, DOM, accessibility, and visual regression verification MUST run on the **native embedded browser runtime** (`@hanzo/browser` / native CDP inside `hanzo-vm`), sharing one deterministic verification pipeline with agent browser workloads (`browser_computer`, [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §2.2).
3. **Zero heavyweight JS test harness bloat:** Factory repositories and verification gates MUST NOT introduce **Jest**, **Playwright**, **Puppeteer**, or redundant Node.js test-runner stacks for core platform, backend, or browser verification. Lightweight native harnesses eliminate cold-start tax, nondeterministic browser downloads, and third-party dependency bloat from the critical evaluation path.

### 6. Persistent Evolution Campaigns

Factory executes continuous improvement through durable, bounded **Evolution Campaigns** managed via `/v1/factory/campaigns` over `HIP-1062` Tasks and `HIP-1481` single-queue scheduling:

```json
{
  "campaign_id": "camp-...",
  "tenant_scope": "org:hanzo",
  "mode": "business",
  "target_layers": ["L10", "L11"],
  "strategies": ["memory_layout", "protocol_framing", "fault_recovery_hardening"],
  "baseline_ref": "git://hanzoai/cloud@<commit-sha>",
  "admissible_paths": ["pkg/zap/**", "apps/zoo/**"],
  "target_profiles": ["throughput", "latency", "enterprise"],
  "budget": {
    "max_compute_seconds": 14400,
    "max_trials": 200,
    "max_concurrent_runs": 8
  },
  "evaluator_pin": "oci.hanzo.ai/hanzo/eval-harness@sha256:...",
  "approval_policy": "hip-1452:org_admin",
  "state": "active"
}
```

Normative campaign invariants:

1. **Durable lifecycle:** Campaigns MUST support idempotent creation, checkpointed resumption across crashes, event deduplication, bounded retries, explicit compute/cost/concurrency budgets, and immediate `pause`, `resume`, and `kill` controls.
2. **Immutable Science Ledger recording:** Every campaign trial — baseline measurement, candidate diff, build digest, 10-constraint result, $F(x)$ measurements, clean-room replication status, and rejection/promotion verdict — MUST be persisted in **Hanzo Science** ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) as the single experimental record.
3. **Supersession and queue discipline:** Campaign evaluation jobs run on the [HIP-1481](./hip-1481-factory-coordination-plane.md) priority queue (`Class 3` by default so release and default-branch builds are never starved) and emit `ReceiptEnvelopeV1` ([HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §2) and `hanzo.verification-receipt/1` artifacts.

### 7. The Three Recursive Loops and Mandatory Separation of Authority

Hanzo Factory coordinates three coupled — yet authority-isolated — recursive improvement loops:

#### 7.1 Loop 1 — Software Evolution (Layers 1–17)

Continuously evolves source code, configurations, kernels, runtimes, protocols, developer tools, applications, and personal/business software across layers `L1`–`L17` via bounded candidates, native `hanzo-vm` builds/tests (§5), 10-constraint gates (§4.1), Pareto archiving (§4.2), and reviewed GitOps promotion ([HIP-1122](./hip-1122-deploy-gitops-plane.md)).

#### 7.2 Loop 2 — Intelligence Evolution (Hanzo Zoo and Science Ledger)

Continuously evolves `L12` (`Enso`, `Kai`, `Zen`, `HMEM`) and `L14` (`Gen` agent harnesses) through **Hanzo Zoo** (`/v1/zoo`, [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §6) backed by **Hanzo Science Ledger**:

- Operates explicitly in **Private**, **Federated**, or **Open** research modes with fail-closed redaction on public reads (`Zen 8` strictly private research).
- Release certification across **G1–G12 paired formats** MUST be **strictly derived** from immutable Science Ledger verification receipts; no API writer or agent candidate may directly assert `certified: true`.
- Improved intelligence artifacts feed back into Loop 1 and Loop 3 only after independent qualification and authorized route cutover (`platform.model.cutover`, [HIP-1481](./hip-1481-factory-coordination-plane.md) §3.3).

#### 7.3 Loop 3 — Factory Self-Evolution (Layer 18)

Factory MAY run persistent campaigns targeting Layer 18 itself — improving strategy selection, mutation planning, build caching, dependency impact analysis, and candidate generation throughput — by treating the successor Factory build as an untrusted candidate evaluated against a **pinned, immutable predecessor evaluator** on frozen historical and held-out software-evolution benchmarks.

#### 7.4 Mandatory Separation of Authority

Across all three loops, the following trust boundary is **absolute and non-negotiable**:

1. **Candidate isolation from judgment:** No candidate (code patch, model checkpoint, agent prompt, or successor Factory binary) MAY execute with write access to the **independent evaluator**, **sealed holdout lockbox**, **Science Ledger history**, **sandbox enforcement (`hanzo-vm`)**, **signing/KMS keys**, **approval store (`/v1/auto` / `/v1/inbox`, [HIP-1452](./hip-1452-hanzo-approvals.md))**, or **protected release and rollback policies**.
2. **External trust domain for evaluator/policy changes:** Any proposed modification to an evaluator, gate threshold, approval policy, or release verifier MUST be evaluated in a separate trust domain against a pinned known-good verifier and promoted ONLY via explicit attested human owner approval ([HIP-1452](./hip-1452-hanzo-approvals.md)).
3. **Reconciliation vs. evolution separation:** GitOps reconciliation ([HIP-1122](./hip-1122-deploy-gitops-plane.md)) restores approved desired state; evolution proposes candidate desired state. An evolutionary loop MUST NEVER bypass deployment approvals, obtain SuperAdmin privileges, or disable rollback verification.

### 8. Personal Factory and Business Factory

Factory enforces strict privacy and tenancy boundaries across private operating modes:

- **Personal Factory (`mode: "personal"`):** Executes locally on the user's workstation or in a user-private sovereign enclave (`hanzod` + `hanzo-vm`) to evolve `L16` personal software, local tools, and workflows. Zero telemetry, source code, prompts, memory banks, or research traces leave the user's boundary by default (`sync: disabled` until explicitly granted per artifact).
- **Business Factory (`mode: "business"`):** Executes under strict [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) tenant isolation using per-organization encryption (`OrgStore` / KMS) to evolve `L17` business software, SaaS applications, storefronts, and internal infrastructure. Trials MUST execute against isolated synthetic or explicitly authorized replayed fixtures — NEVER raw production customer PII, live payment credentials, or unredacted secrets by default. Promotion of high-risk changes (custody, billing, data deletion, jurisdiction, security policy) requires explicit attested org-admin or governing-owner approval ([HIP-1452](./hip-1452-hanzo-approvals.md)).

### 9. Decentralized Factory, Independent Reproduction, and Reward Separation

When an organization or open-source maintainer explicitly opts a campaign into **Decentralized Factory** (`mode: "decentralized"`, `default: disabled`):

1. **Distributed Compute Execution (Hanzo Network):** Scoped build, benchmark, training, and verification jobs dispatch across equal-footing Hanzo Network nodes running `hanzo-vm` ([HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) `AC-14`), emitting FIPS 204 `ML-DSA-65` signed `ReceiptEnvelopeV1` records anchored to `eip155:36963`.
2. **Independent Science Ledger Reproduction:** Before any community-submitted candidate is accepted onto a public Pareto frontier or promoted, distinct verifiers isolated from the proposer MUST reproduce the 10-constraint pass (§4.1) and $F(x)$ improvement (§4.2) in clean-room sandboxes and append signed verification receipts to **Hanzo Science** ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md), [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)).
3. **Strict Economic Separation (Three Distinct Compensation Lanes):**
   - **Compute Compensation (Hanzo Network):** Compensates verified compute execution (`ReceiptEnvelopeV1` / PoAI, [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md), [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md), [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)) for running authorized builds, evaluations, and replications — independent of whether a candidate wins Pareto selection.
   - **Accepted Engineering Improvement Rewards (Hanzo Factory / PoUI / Author):** Accrues strictly for independently reproduced, constraint-passing, Pareto-improving engineering changes that are accepted and merged under authorized repository policy ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md), [HIP-1000](./hip-1000-author-royalty.md), [HIP-1220](./hip-1220-commerce-the-merchant-half.md)) — NEVER paid for unverified diffs, rejected candidates, or raw commit volume.
   - **Open Intelligence Research Rewards (Zoo Network):** Governed independently by **Zoo Network** and Zoo Labs Foundation DAO (`zoo.network`, `zips.zoo.ngo`, `zoo.vote`, [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md)) for open scientific and open-model commons breakthroughs — strictly separate from commercial Factory bounties and Hanzo Network compute payments.
4. **Non-transferable reputation:** [HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md) XP derived from verified Factory receipts remains strictly non-transferable and NEVER grants operational, evaluator, merge, or governance authority.

## Rationale

- **Constraint-first Pareto search prevents metric gaming:** Hard-gating all 10 correctness, security, privacy, isolation, integrity, compatibility, licensing, reproducibility, budget, and rollback checks before comparing $F(x)$ ensures no candidate can trade away safety or correctness for throughput. Preserving a 10D Pareto frontier prevents edge, air-gapped, and low-energy winners from being erased by datacenter throughput averages.
- **Native builds and tests eliminate verification drag:** Enforcing native Rust/Go builds and native embedded browser verification inside `hanzo-vm` removes multi-second JS runner overhead and nondeterministic dependency trees from recursive evolution loops.
- **Authority separation makes self-evolution safe:** Allowing Factory to evolve Layer 18 only as an untrusted candidate judged by a pinned external evaluator and attested human approval prevents reward hacking and recursive trust-root erosion.
- **Separating compute, engineering, and research rewards aligns incentives:** Paying nodes for verified compute execution while reserving improvement rewards strictly for independently reproduced accepted merges prevents both uncompensated verification work and spam-candidate farming.

## Security Considerations

- **Self-modification and evaluator capture:** Mitigated by §7.4 — evaluators, sealed lockboxes, signing keys, `hanzo-vm` isolation, and [HIP-1452](./hip-1452-hanzo-approvals.md) release policies reside outside candidate write/execution authority and require independent human approval to change.
- **Supply-chain and cross-layer regression:** Mitigated by §2 transitive dependency closure qualification, §4.1 SBOM/license/reproducibility hard gates, and mandatory staged rollback verification.
- **Cross-tenant and private-research leakage:** Mitigated by §1 and §8 — Personal Factory, Business Factory, and private Hanzo Zoo tracks (including `Zen 8`) enforce strict `HIP-0118` tenant isolation, per-org encryption, synthetic test inputs, and default-disabled external sync.
- **Forged certification or reward farming:** Mitigated by derived G1–G12 Science Ledger certification (zero writer-asserted `certified: true`), independent clean-room verifier isolation (`verifier_id != principal`), and separation of compute compensation from accepted improvement rewards (§9).

## Conformance

An implementation conforms to HIP-1506 if and only if:

1. Canonical surfaces (`/v1/factory`, `hanzo factory`, MCP `factory`, `/v1/zoo`, `hanzo zoo`, MCP `zoo`) preserve §1 naming and ecosystem boundaries without duplicating IAM, queue, approval, or Science Ledger authorities.
2. Evolution campaigns enforce all 10 fail-closed hard constraints (§4.1) before 10D Pareto admission (§4.2) and preserve distinct non-dominated winners across target profiles.
3. Core verification pipelines execute native Rust/Go builds and native embedded browser tests inside `hanzo-vm` with zero Jest/Playwright/Puppeteer harness dependencies (§5).
4. All three recursive loops uphold §7.4 separation of authority with independently verified rollback and [HIP-1452](./hip-1452-hanzo-approvals.md) human gates on evaluator, policy, and high-risk promotions.
5. Decentralized campaigns independently reproduce winning candidates in Hanzo Science Ledger and keep Hanzo Network compute compensation, accepted Factory engineering rewards, and Zoo Network research rewards strictly separated (§9).

## References

- [HIP-0000](./hip-0000-hanzo-ai-architecture-framework.md) — Hanzo AI Architecture & Framework
- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin — Hanzo Network's Native Currency
- [HIP-0036](./hip-0036-ci-cd-build-system-standard.md) — CI/CD Build System Standard
- [HIP-0074](./hip-0074-software-bill-of-materials-standard.md) — Software Bill of Materials & Git Stamp Standard
- [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) — AI Compute Contribution Rewards
- [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) — SuperAdmin & Tenant Isolation Model
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0137](./hip-0137-one-license.md) — One License
- [HIP-0903](./hip-0903-agentic-company.md) — The Agentic Company
- [HIP-1000](./hip-1000-author-royalty.md) — Author — A Royalty Bound to a Repository
- [HIP-1062](./hip-1062-tasks-the-durable-run.md) — Tasks — The Durable Run
- [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) — Audit — Tamper-Evident Trail
- [HIP-1122](./hip-1122-deploy-gitops-plane.md) — Deploy — The GitOps Plane
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1220](./hip-1220-commerce-the-merchant-half.md) — Commerce — The Merchant Half
- [HIP-1232](./hip-1232-git-repository-hosting.md) — Git — Repository Hosting
- [HIP-1330](./hip-1330-dev-the-agent-loop.md) — Dev — The Agent Loop
- [HIP-1334](./hip-1334-research-unified-runtime.md) — Research — The Unified Research Runtime
- [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) — Evolutionary Candidate & Population Protocol
- [HIP-1402](./hip-1402-hanzo-xp-verified-contribution-protocol.md) — Hanzo XP — Verified Contribution Protocol
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1404](./hip-1404-errors-become-fixes.md) — Errors Become Fixes
- [HIP-1414](./hip-1414-hanzo-os-runtime.md) — Hanzo OS — Reproducible Native and Web Runtime
- [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) — Hanzo AI — Application Catalog and Launch Contract
- [HIP-1452](./hip-1452-hanzo-approvals.md) — Approvals — One Human Gate
- [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) — Hanzo Software Factory, Decentralized Intelligence Factory & PoSI/PoAI
- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation
- [HIP-1481](./hip-1481-factory-coordination-plane.md) — Factory Coordination Plane
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md) — Joint Multi-Client Protocol Interoperability, VM ABI, and Conformance
- [HIP-1491](./hip-1491-zen8-neural-moe.md) — Zen 8 Neural MoE
- [HIP-1501](./hip-1501-unified-binary-zap-transport-and-event-bus.md) — Unified Binary ZAP Engine
- [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) — RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship
- [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) — Autonomous Compute Network Architecture — Quasar Authoritative Writers, Unified `ReceiptEnvelopeV1`, Universal `hanzod` Roles, and Qualification Matrix

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
