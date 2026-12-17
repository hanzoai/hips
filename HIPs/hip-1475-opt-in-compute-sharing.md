---
hip: 1475
title: Opt-In Compute Sharing — Voluntary Pools, Confidential TEE Tier, and Multi-Chain AI Capture
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-03
requires: HIP-0026, HIP-0041, HIP-0095, HIP-0096, HIP-0102, HIP-0121, HIP-0130, HIP-0135, HIP-1000, HIP-1146, HIP-1325, HIP-1330, HIP-1350, HIP-1403, HIP-1472, HIP-1473, LP-5220
---

# HIP-1475: Opt-In Compute Sharing — Voluntary Pools, Confidential TEE Tier, and Multi-Chain AI Capture

## Abstract

This proposal specifies **Opt-In Compute Sharing** for the open, permissionless Hanzo Network across the open-source `hanzo` CLI (`hanzoai/cli`), local node daemon `hanzod` (`hanzoai/node`), Hanzo Desktop surfaces, and `hanzoai/cloud`. Any user, developer, or machine owner may explicitly opt in to contribute bounded idle compute to one or more of **four explicit pools** — **Open Research & Public Goods** (`open-research`), **Open-Source Projects** (`open-source`), **Free Network Usage** (`free-network`), and optional paid **Idle Compute Resale** (`idle-resale`) — while keeping local private AI workloads strictly local and isolated.

The specification establishes two hardware-enforced execution tiers: **`public`** for open/public workloads on standard consumer GPUs, Apple Silicon, workstations, and datacenter hosts, and **`confidential-tee-io`** for hardware-attested Confidential Computing nodes — including **NVIDIA Blackwell GPUs (`RTX PRO 6000 Blackwell` and above, `B100`, `B200`, `GB200`, `GB10`) with NVIDIA TEE-I/O**, Hopper `H100`/`H200` Confidential Computing, AMD SEV-SNP, and Intel TDX — which earn a higher payout tier and exclusively receive private/confidential workloads with zero plaintext exposure to the node operator.

Hanzo org's internal compute backing `hanzo.ai`, `hanzo.app`, Zen, Kai, and Enso operates as a **founding core provider and reference operator** inside the open Hanzo Network protocol, not a walled garden. Any contributor may mine useful AI and settle rewards to **any supported chain** via the live MPC/Teleport omnichain bridge ([HIP-0102](./hip-0102-omnichain-bridge.md)). Sharing is **disabled by default** on every install; unified authentication and OIDC discovery resolve through **`https://hanzo.ai`** against the canonical API **`https://api.hanzo.ai`**.

This document is a `Draft` specification. Section 3 separates existing shipped contracts (`/v1/node`, `/v1/sources`, `/v1/clusters`, `/v1/author`, `/v1/sandbox`, `hanzo auth`, `hanzo link`, live MPC/Teleport bridges) from proposed extensions (`/v1/node/share` policy routes, generated CLI commands, `hanzod` TEE flags, and Desktop sharing controls).

## Motivation

Millions of personal workstations, laptops, homelabs, and developer GPU machines sit idle for most of every day, while open scientific research, open-source maintainers, students, and builders face persistent compute bottlenecks — and enterprises require verifiable hardware confidentiality before trusting decentralized infrastructure with private prompts or weights. Prior volunteer compute networks routinely broke user trust through silent background enrollment, opaque resource consumption, weak sandbox isolation, or blurred boundaries between personal credentials and third-party jobs.

The Hanzo corpus already specifies the underlying building blocks: owned-machine sockets ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)), linked desktops and credential boundaries ([HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)), BYO compute fleets ([HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md)), compute contribution rewards ([HIP-0096](./hip-0096-ai-compute-contribution-rewards.md)), omnichain Teleport bridging ([HIP-0102](./hip-0102-omnichain-bridge.md)), isolated sandboxes ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)), repository-bound author royalties ([HIP-1000](./hip-1000-author-royalty.md)), verified execution proofs (`LP-5220`, [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)), and Mesh placement safety ([HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md)). What is needed is one normative user-consent, pool-routing, TEE-tier, isolation, and omnichain-capture contract that:

1. Guarantees **default-off opt-in** with auditable consent, hard resource caps, and one-step pause/resume/revocation on every surface.
2. Separates **four distinct contribution destinations** so a contributor who donates idle cycles to open science or open-source CI never accidentally opts into commercial resale, and vice versa.
3. Enforces a **strict hardware separation** between `confidential-tee-io` attested nodes (eligible for private workloads and higher payout tiers) and `public` nodes (eligible for open/public workloads only).
4. Defines the open, permissionless network model where Hanzo is a founding core operator — not a gatekeeper — and any miner can capture AI rewards on any supported chain.
5. Aligns public OSS local sovereignty (`hanzoai`) with commercial Team, Enterprise, and managed SaaS operations (`hanzo-inc` per [HIP-0130](./hip-0130-open-core-split.md) and [HIP-0135](./hip-0135-what-is-public.md)).

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. Default-Off Opt-In, Consent, Quotas, and Revocation

#### 1.1 Mandatory Default-Off Invariant

1. Compute sharing MUST be **disabled by default** (`enabled: false`) on every fresh installation, upgrade, and linked machine across the `hanzo` CLI, `hanzod`, Hanzo Desktop (`Hanzo.app` / `Hanzo Dev.app`), browser extension, and self-hosted `hanzoai/cloud` deployments.
2. Signing in via `hanzo auth login`, linking a desktop ([HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)), connecting a node socket ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)), or attaching a private BYO cluster ([HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md)) MUST NOT implicitly enable shared-pool execution.
3. No remote control plane, organization admin, or SuperAdmin MAY remotely flip a user-owned machine from `enabled: false` to `enabled: true`. Consent MUST originate locally from the machine owner (or, for org-owned servers, an explicit local daemon configuration applied by the infrastructure operator).

#### 1.2 Bounded Resource Quotas and Local Guards

Every opt-in policy MUST declare explicit, locally enforced upper bounds. The local daemon (`hanzod` or host node agent) is the enforcement authority and MUST refuse any lease exceeding local bounds even if a remote scheduler dispatches one:

| Quota / Guard | Field | Normative Rule |
|---|---|---|
| CPU ceiling | `quotas.max_cpu_cores` | Hard cgroup / worker CPU limit; MUST leave host headroom when configured below total cores |
| Memory ceiling | `quotas.max_ram_mib` | Hard memory cap; shared worker OOM MUST NOT evict host user processes |
| Accelerator ceiling | `quotas.max_gpu_memory_pct` | Percentage of VRAM allocatable to shared jobs (`0` disables GPU sharing) |
| Ephemeral disk ceiling | `quotas.max_disk_gib` | Ephemeral scratch quota wiped on lease completion |
| Network ceiling | `quotas.max_bandwidth_mbps` | Ingress/egress rate cap for shared jobs |
| Idle-only trigger | `triggers.idle_only` | When `true`, shared jobs start only after `triggers.min_idle_seconds` of local inactivity and preempt immediately when the owner resumes active local work |
| Schedule windows | `triggers.schedule_windows` | Optional local-timezone allow windows (e.g., overnight or off-peak hours) |
| Power & thermal guards | `triggers.on_ac_power_only`, `triggers.max_temp_celsius` | Laptops MUST default to `on_ac_power_only: true` and pause cleanly if thermal thresholds are crossed |

#### 1.3 Pause, Resume, and Revocation

Every opt-in surface MUST provide reversible, low-latency controls:

- **Pause**: Immediately stops admitting new shared leases. Active jobs either finish cleanly (`drain`, default) or terminate immediately (`immediate`) based on owner choice.
- **Resume**: Re-enables lease admission under the existing signed policy without requiring re-enrollment.
- **Revoke**: Sets `enabled: false`, wipes local ephemeral pool scratch storage, revokes the machine's pool-eligibility registration on `https://api.hanzo.ai`, and prevents all future shared leases. Revoking compute sharing MUST NOT break the user's private local AI workflows or personal linked-source visibility ([HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)).

#### 1.4 Mobile Platform Compliance

Mobile clients (iOS and Android) MUST obey [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) §3 without exception: zero on-device cryptocurrency mining, zero covert background compute relaying, and no eligibility requirement that depends on background mobile compute.

### 2. Four Explicit Contribution Pools

A machine owner opts into **one or more** pools from the following closed set of canonical pool identifiers. Enabling one pool MUST NOT implicitly enroll the machine in any other pool.

| Pool ID | Display Name | Primary Workloads | Economic / Attribution Model |
|---|---|---|---|
| `open-research` | **Open Research & Public Goods** | Open science replication, scientific models, public benchmarks, community training and inference (e.g., Zoo Labs Foundation 501(c)(3) open science, Hanzo Science [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) | Donated public-goods compute; optional non-transferable PoUI verification receipts ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)); zero platform surcharge |
| `open-source` | **Open-Source Projects** | Sandboxed CI, builds, test suites, evaluations, and inference donated to public open-source repositories | Donated compute paired with Hanzo's **20% open-source revenue share** (**Hanzo Open Source Fund**) and repo-bound royalties under `/v1/author` ([HIP-1000](./hip-1000-author-royalty.md)) |
| `free-network` | **Free Network Usage** | Community inference and sandbox pool powering free-tier usage for students, interns, and independent builders | Donated community capacity; metered transparently with zero hidden fees or egress charges |
| `idle-resale` | **Idle Compute Resale** | Commercial overflow compute and LLM inference workloads routed when the logged-in account or enrolled machine is idle | Optional paid pool: earn **up to 20%** on any resold compute or LLM usage when idle (plus Confidential Compute TEE payout tier multiplier under §5); eligible on **All plans (Free, Go, Pro, Max, Team, Enterprise)**; settled via **Account credit or direct payout** (or omnichain capture under §6) |

#### 2.1 Alignment with Canonical Pricing Policy

Economic terms in this specification MUST match the canonical platform pricing policy (`pricing-policy.json`):

1. **Idle Compute Resale (`idle-resale`)**: Contributors earn **up to 20%** on any resold compute or LLM usage when their logged-in account is idle. Eligibility spans **All plans (Free, Go, Pro, Max, Team, Enterprise)**, with settlement via **Account credit or direct payout** (and optional omnichain bridge capture per §6).
2. **Open-Source Revenue Sharing (`open-source`)**: **20% of all revenue** goes directly to open-source developers whose work powers Hanzo infrastructure through the **Hanzo Open Source Fund**, distributed **proportional to usage of OSS dependencies across the platform**, alongside repository-verified deploy royalties in `/v1/author` ([HIP-1000](./hip-1000-author-royalty.md)).
3. **Transparent Pricing Principles**: No hidden fees, no egress charges, no surprise bills, and transparent cost and earnings breakdowns on every invoice or ledger statement.
4. **Pool Separation Invariant**: Donating to `open-research`, `open-source`, or `free-network` MUST NEVER silently enroll a node in `idle-resale`. A contributor who opts into multiple pools MUST declare explicit priority or percentage weights (`pool_allocations` summing to `100`), and schedulers MUST honor pool tags strictly.

### 3. Enrollment Surfaces, Existing Contracts, and Proposed Extensions

Per [HIP-0041](./hip-0041-cli-standard.md), the `hanzo` CLI command tree is projected from the served OpenAPI specification; specifications MUST NOT represent unshipped routes or flags as live commands. The tables below separate existing shipped contracts from proposed Draft extensions.

#### 3.1 Existing Shipped Contracts (Composed By This HIP)

| Surface / Contract | Status | Authoritative Spec | Role in Compute Sharing |
|---|---|---|---|
| `https://hanzo.ai/login` & `https://hanzo.ai/.well-known/openid-configuration` | Shipped | [HIP-0026](./hip-0026-identity-access-management-standard.md), [HIP-0111](./hip-0111-iam-authentication-standard.md), [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) | Unified issuer and OIDC login for all CLI, desktop, and node enrollments |
| `https://api.hanzo.ai` | Shipped | [HIP-0119](./hip-0119-hanzo-service-conventions.md) | Canonical `/v1/` API authority |
| `hanzo auth login` / `show` / `logout` | Shipped | [HIP-0041](./hip-0041-cli-standard.md) §12 | Authenticate CLI and store credentials in OS keyring |
| `npm i -g hanzo` / `curl -fsSL https://hanzo.sh \| sh` | Shipped | [HIP-0041](./hip-0041-cli-standard.md) §13.1 | Single OSS install for `hanzo` CLI and on-demand companions (`hanzo link`, `hanzo-engine`, `hanzo-vm`, `hanzod`) |
| `/v1/node` (`GET /v1/node`, `GET /v1/node/connect`, `POST /v1/node/{id}/invoke`) | Shipped | [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) | Authenticated machine socket and allowlisted control plane |
| `/v1/sources` (`POST /v1/sources`, `heartbeat`, `DELETE`) | Shipped | [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) | Device-key-signed desktop/browser registration and status heartbeats |
| `/v1/clusters` | Shipped | [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md) | KMS-sealed BYO Kubernetes and GPU fleet attachment |
| `/v1/sandbox` | Shipped / Partial | [HIP-1146](./hip-1146-sandbox-compute-primitive.md) | microVM sandbox boundary for untrusted shared execution |
| `/v1/author` | Shipped | [HIP-1000](./hip-1000-author-royalty.md) | Repository-verified OSS author royalty ledger |
| `bridge.hanzo.ai`, `bridge.lux.network`, `bridge.zoo.network`, `bridge.pars.network` | Shipped | [HIP-0102](./hip-0102-omnichain-bridge.md) | Live MPC/Teleport omnichain bridge for cross-chain AI settlement |

#### 3.2 Proposed Normative Extensions (Draft — Not Yet Shipped)

The following API routes, CLI projections, local daemon flags/config blocks, and UI controls are **proposed** by this Draft HIP and MUST land in the served OpenAPI contract before being projected into `hanzoai/cli`:

1. **Proposed API Routes under `/v1/node` (ZAP `node.v1` + HTTP projection)**:
   - `GET /v1/node/{id}/share-policy` — Read the active `ComputeSharePolicy` and verified hardware tier (`public` or `confidential-tee-io`) for a node owned by the authenticated principal.
   - `PUT /v1/node/{id}/share-policy` — Submit a device-key-signed opt-in or updated `ComputeSharePolicy`. Refuses requests lacking both a valid IAM bearer token and a valid Ed25519 device signature over the canonical JSON body.
   - `POST /v1/node/{id}/attest` — Submit fresh NVTrust / SPDM / SEV-SNP / TDX remote attestation evidence to establish or renew `confidential-tee-io` eligibility (§5).
   - `POST /v1/node/{id}/share/pause` and `POST /v1/node/{id}/share/resume` — Pause (with `mode: "drain" | "immediate"`) or resume shared lease admission.
   - `DELETE /v1/node/{id}/share-policy` — Revoke opt-in consent and remove the machine from all shared pools.
   - `GET /v1/node/share/ledger` — Read verified contribution summaries across all four pools, attested tier status, and immutable accrual/payout rows (account credit, direct payout, or omnichain bridge settlement).
2. **Proposed CLI Commands & TEE Controls (projected from `/v1/node/share*` per [HIP-0041](./hip-0041-cli-standard.md))**:
   - `hanzo node share enable --pool <open-research|open-source|free-network|idle-resale>` (with `--max-cpu`, `--max-ram-mib`, `--max-gpu-pct`, `--idle-only`, `--confidential`)
   - `hanzo node share status` (displays attested tier `public` vs `confidential-tee-io`, NVTrust/TEE status, active leases, and ledger balance)
   - `hanzo node share pause [--immediate]` / `hanzo node share resume`
   - `hanzo node share revoke`
   - Environment & daemon mode control: `HANZO_TEE_MODE=auto|required` (or `--confidential` on `hanzod` / `hanzo node`) governing automatic TEE-I/O detection vs fail-closed confidential-only admission (§5.3).
   - `hanzo link` continues to establish the encrypted overlay/tunnel (`zt`) when a node behind NAT opts into remote pool dispatch.
3. **Proposed Local `hanzod` Configuration (`~/.config/hanzo/config.toml`)**:
   - Local `[compute_share]` section owned by `hanzod` ([HIP-1330](./hip-1330-dev-the-agent-loop.md) amendment). If the local file declares `enabled = false`, `hanzod` MUST reject any remote pool dispatch regardless of remote state.
4. **Proposed Desktop UI (`Hanzo.app` / `Hanzo Dev.app`)**:
   - **Settings → Compute Sharing**: master toggle (default off), individual checkboxes for the four pools, optional percentage split when multiple pools are enabled, attested tier badge (`public` vs `confidential-tee-io`), resource ceiling sliders, idle/AC-power switches, live view of currently running sandboxed jobs (count, pool, resource usage — never another user's private payload), and one-click **Pause** and **Revoke** actions.

#### 3.3 Proposed `ComputeSharePolicy` Schema (Draft)

```json
{
  "schema_version": "1.0.0",
  "node_id": "node_...",
  "enabled": false,
  "state": "disabled",
  "pools": ["open-research", "open-source"],
  "pool_allocations": {
    "open-research": 50,
    "open-source": 50
  },
  "attestation": {
    "tee_mode": "auto",
    "attested_tier": "public"
  },
  "quotas": {
    "max_cpu_cores": 4,
    "max_ram_mib": 8192,
    "max_gpu_memory_pct": 50,
    "max_disk_gib": 20,
    "max_bandwidth_mbps": 100
  },
  "triggers": {
    "idle_only": true,
    "min_idle_seconds": 300,
    "on_ac_power_only": true,
    "max_temp_celsius": 80,
    "schedule_windows": []
  },
  "settlement": {
    "mode": "account_credit",
    "destination_chain": "eip155:36963",
    "destination_address": null
  },
  "consent_signed_at": "2026-12-03T00:00:00Z",
  "device_signature": "ed25519:..."
}
```

- `pools` MUST be a non-empty subset of `["open-research", "open-source", "free-network", "idle-resale"]` whenever `enabled` is `true`, and empty when `enabled` is `false`.
- `pool_allocations` weights MUST be positive integers summing to `100` across the enabled `pools`.
- `attestation.tee_mode` MUST be `"auto"` or `"required"`. `attestation.attested_tier` is server-verified (`"public"` or `"confidential-tee-io"`), never client-asserted without passing verification (§5.3).
- `settlement.mode` (`"account_credit"` | `"direct_payout"` | `"omnichain_bridge"`) applies when `"idle-resale"` or eligible AI mining rewards are enabled.

### 4. Security, Privacy, and Sandbox Isolation

#### 4.1 Unified Identity and Canonical API Authority

1. All login, OIDC discovery, and token issuance flows MUST resolve against **`https://hanzo.ai`** (`https://hanzo.ai/login` and `https://hanzo.ai/.well-known/openid-configuration`). Implementations MUST NOT hardcode legacy or alternate identity hostnames.
2. All control-plane API calls MUST target **`https://api.hanzo.ai`** under `/v1/`.
3. Every node enrollment and policy change MUST carry both an IAM-validated principal (tenant and subject read exclusively from the validated bearer token, never from request fields, per [HIP-0026](./hip-0026-identity-access-management-standard.md)) and an Ed25519 device signature from the machine's local key ([HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)).
4. Connect requests carrying a browser `Origin` header MUST be refused outright ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) §4) so a web page cannot enroll a signed-in user's machine.

#### 4.2 Hard Isolation Between Local Private AI and Shared Workloads

Local private AI workloads MUST remain strictly local and structurally unreachable from shared pool jobs:

| Boundary | Normative Requirement |
|---|---|
| **Runtime isolation (Linux / servers / GPU hosts)** | Shared workloads MUST run in a microVM on KVM (`kata-fc`, or `kata-clh` where a host-served directory is needed; [HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2), with no privileged host syscalls and no `runc`. |
| **GPU access** | A shared workload reaches a GPU only through a `hanzod` engine on the host ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R7): no GPU resource claim, device node or passthrough enters the microVM. Device passthrough into a microVM is unspecified and unbuilt. `quotas.max_gpu_memory_pct` caps the engine's VRAM share. |
| **Runtime isolation (macOS / Windows desktops)** | Shared workloads MUST run in a dedicated `hanzo-vm` microVM on the native hypervisor (Virtualization.framework on macOS), with zero host filesystem mounts. A platform with no conformant class runs no shared workload ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2): `hanzo-vm` has no shim and has not passed the contract test on macOS, and Windows has no `hanzo-vm` backend, so neither runs one until it does. |
| **Host filesystem & personal state** | Shared sandboxes MUST NOT mount `$HOME`, `~/.hanzo`, `~/.config/hanzo`, local SQLite databases, personal chat histories, repositories, or browser profiles. |
| **Secrets & KMS** | Shared sandboxes MUST receive zero host credentials, zero KMS keys, zero SSH/GPG agent sockets, and zero local `hanzod` admin sockets. Per [HIP-1146](./hip-1146-sandbox-compute-primitive.md), any lease-scoped token is short-lived, unprivileged, and carries no refresh token. |
| **Credentials do not move** | Consumer subscription logins and personal browser sessions MUST remain strictly local per [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) and MUST NEVER be pooled, relayed, or resold through `idle-resale` or any other shared pool. |
| **Ephemeral scratch & cleanup** | Every shared workload runs against an ephemeral scratch volume/directory that is unmounted and wiped immediately upon job completion, pause, or revocation. |
| **Network egress** | Shared sandboxes default to deny-all LAN/loopback egress (RFC 1918, link-local, `127.0.0.0/8`, `::1`, and metadata IPs blocked) so a shared job cannot probe local services or the owner's LAN. |

### 5. Confidential Compute (TEE) Mining Tier and Private vs. Public Workload Separation

#### 5.1 Attested Hardware Tiers and Confidential Compute Payout Multiplier

Hardware-attested Confidential Computing nodes provide cryptographic confidentiality against even the host operating system and machine operator. Nodes that pass remote hardware attestation qualify for the **`confidential-tee-io`** tier and earn a **higher payout tier / Confidential Compute multiplier** (aligning with hardware trust weighting in [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md)):

| Attested Tier | Qualifying Hardware & Attestation | Trust Boundary | Payout Tier |
|---|---|---|---|
| **`confidential-tee-io`** (Tier 1 — Full TEE-I/O) | **NVIDIA Blackwell GPUs (`RTX PRO 6000 Blackwell` and above, `B100`, `B200`, `GB200`, `GB10`) with NVIDIA TEE-I/O** paired with **AMD SEV-SNP** or **Intel TDX** host CVM | Hardware-encrypted PCIe + HBM + CVM memory; eliminates host-CPU trust boundary; zero plaintext exposure to node operator | Highest payout tier / Confidential Compute multiplier |
| **`confidential-tee-io`** (Tier 2 — GPU CC + CVM) | **NVIDIA Hopper `H100` / `H200` Confidential Computing (CC)** paired with **AMD SEV-SNP** or **Intel TDX** | Encrypted GPU HBM + bounce-buffered PCIe inside hardware CVM; zero plaintext exposure to node operator | Confidential Compute multiplier tier |
| **`public`** (Standard Sandboxed) | Consumer GPUs (e.g., RTX 4090/5090), Apple Silicon, workstations, and non-TEE datacenter GPUs/CPUs | Software sandbox isolation (§4.2); operator controls host kernel/hardware | Base pool / standard idle-resale tier |

The `confidential-tee-io` rows describe a GPU inside an attested CVM, with the node operator outside the trust boundary. That is device passthrough into a guest, which is unspecified and unbuilt ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R7). A node's GPU is served by its `hanzod` engine on the host, whose operator is inside the trust boundary, so no node qualifies for `confidential-tee-io` until a passthrough HIP exists. Until then `hanzod` registers `public` on every node, whatever its attestation evidence reports, and no private or confidential workload is dispatched (§5.2).

#### 5.2 Strict Private vs. Public Workload Routing Contract

Schedulers MUST enforce a hard, fail-closed separation between private/confidential workloads and public/open workloads:

1. **Private / Confidential Workloads MUST Route ONLY to Attested TEE Nodes**:
   - Enterprise workloads, regulated or sensitive inference/training, private user prompts, and proprietary or customer-owned model weights MUST ONLY be dispatched to nodes currently holding a valid, unexpired **`confidential-tee-io`** attestation quote (Blackwell `RTX PRO 6000`+ TEE-I/O, `B100`/`B200`/`GB200`/`GB10`, Hopper `H100`/`H200` CC, AMD SEV-SNP, Intel TDX).
   - Workload payloads and session keys MUST be encrypted end-to-end to the enclave's attested public key so the node operator has **zero plaintext exposure** to prompts, completions, activations, or weights.
   - If attestation expires, fails verification, or cannot be validated against vendor root certificates (NVTrust / AMD / Intel), the node MUST immediately lose `confidential-tee-io` eligibility and MUST NOT receive private workloads.
2. **Public / Open Workloads MAY Route to Standard (`public`) Nodes**:
   - Open research (`open-research`), public goods, public open-source CI/builds/evals (`open-source`), open-weight public inference, and public-tier free network usage (`free-network`) MAY run on standard consumer, Apple Silicon, workstation, or datacenter GPUs in the `public` tier without hardware TEE, subject to the sandbox isolation rules in §4.2.
   - A `confidential-tee-io` node MAY also serve public workloads when idle if its owner opted into those pools, while remaining prioritized for higher-value confidential workloads.

#### 5.3 Detection, Enablement, and Tier Reporting in `hanzod` / `hanzo node`

1. **Automatic & Required Modes**:
   - `HANZO_TEE_MODE=auto` (default when sharing is enabled): `hanzod` probes local GPU/CPU confidential-computing capabilities (NVIDIA Blackwell TEE-I/O, Hopper CC, AMD SEV-SNP, Intel TDX), executes the **NVTrust** / SPDM and CPU CVM attestation check, and registers the verified tier (`confidential-tee-io` if attestation succeeds, `public` otherwise).
   - `HANZO_TEE_MODE=required` (or proposed CLI flag `--confidential` on `hanzo node` / `hanzod`): fails closed if hardware Confidential Computing or NVTrust attestation is unavailable or invalid, refusing to fall back silently to `public` mode.
2. **Continuous Re-Attestation**:
   - `hanzod` MUST re-attest periodically (at least every 24 hours per [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) and upon any firmware/driver/boot change).
3. **Explicit Tier Visibility**:
   - `hanzo node share status` (proposed) and `/v1/node` status responses MUST display the node's current server-verified tier explicitly as either `public` or `confidential-tee-io` alongside the last verified attestation timestamp and hardware evidence digest.

### 6. Open Permissionless Protocol and Multi-Chain AI Capture

#### 6.1 Founding Core Provider, Not a Walled Garden

1. **Hanzo org's internal compute and infrastructure** — backing `hanzo.ai`, `hanzo.app`, Zen, Kai, and Enso — operates as a **founding core provider and reference operator** inside the open Hanzo Network protocol, NOT a closed or exclusive walled garden.
2. **Permissionless Hardware Participation**: Any individual, lab, organization, or datacenter operator can participate and mine useful AI using their own hardware — consumer GPUs, Apple Silicon, NVIDIA Blackwell `RTX PRO 6000`+ TEE-I/O workstations, or multi-node GPU clusters — under the same open protocol, verification gates (Lux `LP-5220`, [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)), and transparent metering rules as Hanzo's own fleet.

#### 6.2 Multi-Chain AI Capture and Omnichain Settlement

Contributors MUST NOT be locked into a single chain to capture value from verified AI compute. Through the live MPC/Teleport omnichain bridge ([HIP-0102](./hip-0102-omnichain-bridge.md), secured by FROST Ed25519 and CGGMP21 ECDSA threshold signatures), contributors can capture and settle their mined AI and rewards to **any supported destination chain**:

| Ecosystem / Family | Supported Destination Chains |
|---|---|
| **Hanzo & Native L1 Ecosystem** | **Hanzo L1** (`36963`), **Lux** (`96369`), **Zoo** (`200200`), **Pars** (`18071`), **Osage** (`36911`) |
| **External EVM Networks** | **Ethereum**, **Base**, **Arbitrum**, **Optimism**, **Polygon**, **BSC**, **Avalanche** |
| **External Non-EVM Networks** | **Solana**, **Bitcoin**, **TON**, **XRP** |

Live MPC/Teleport bridge entry points serving cross-chain AI capture and settlement include:

- `https://bridge.hanzo.ai`
- `https://bridge.lux.network`
- `https://bridge.zoo.network`
- `https://bridge.pars.network`

Settlement receipts MUST bind the verified execution proof digest (`LP-5220` / [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)), the contributor's chosen payout mode (`account_credit`, `direct_payout`, or `omnichain_bridge`), and the destination chain identifier before bridge release.

### 7. Open-Core & Sovereign Edition Boundary

Consistent with [HIP-0130](./hip-0130-open-core-split.md) and [HIP-0135](./hip-0135-what-is-public.md), opt-in compute sharing preserves a strict structural boundary between the open-source sovereign stack and Hanzo's commercial multi-tenant cloud:

| Layer | Organization / Tier | License | Scope |
|---|---|---|---|
| **OSS Node & Local Sovereign Edition** | `hanzoai` (public org) | Apache-2.0 (and inherited upstream OSS licenses on forks) | `hanzo` CLI, `hanzod` local daemon, local single-tenant `hanzoai/cloud` host, NVTrust/TEE attestation client, local quota/idle enforcement, and opt-in pool client. Fully inspectable and runnable locally or on sovereign self-hosted infrastructure with sharing off by default. |
| **Team, Enterprise & Managed SaaS Cloud** | `hanzo-inc` (private org) & `ee/` multi-tenant tier | Commercial / proprietary | Multi-tenant cross-org job scheduling, HA fleet orchestration, commercial rate cards, `idle-resale` payout and credit settlement, enterprise SLAs, compliance controls, and operator consoles. |

No OSS binary in `hanzoai` may require commercial cloud connectivity to run private local AI. Opting into shared pools on `https://api.hanzo.ai` or mining on the open Hanzo Network is strictly voluntary.

### 8. Verification, Honest Capacity Reporting, and Settlement

1. **Verified Useful Work Only**: Contribution metrics, PoUI attribution ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)), Confidential Compute multipliers, and `idle-resale` credits MUST bind to independently verified execution — PoAI proofs (`PoI`, `PoE`, `PoT` per Lux `LP-5220`), periodic QoS challenges ([HIP-0095](./hip-0095-qos-challenge-system.md)), remote TEE attestation quotes (§5), or deterministic sandbox completion receipts — never to self-reported idle uptime or unverified hardware claims.
2. **Honest Capacity Reporting**: Consistent with [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) and [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md), pool telemetry MUST report registered, online, eligible (`public` vs `confidential-tee-io`), leased, and actively executing worker counts separately from total installed clients. Testnet participation MUST NOT imply mainnet or fiat settlement.
3. **Immutable Latch Ledger for `idle-resale` and Mining Settlement**: Following [HIP-1000](./hip-1000-author-royalty.md), every accrued earning MUST be recorded as an immutable ledger latch (`share_bps` up to `2000` bps / 20% base idle-resale share plus applicable attested TEE tier multiplier, metered basis, accrued amount) separately from disbursement (`account_credit`, `direct_payout`, or `omnichain_bridge`). Self-dealing (an org routing paid workloads to its own enrolled node to extract resale margin) MUST be excluded from resale accrual.

## Rationale

- **Why default-off instead of opt-out**: Silent compute sharing destroys user trust, violates mobile and enterprise policies, and creates immediate security and billing surprises. Explicit local consent with hard caps makes participation durable and auditable.
- **Why four explicit pools instead of one blended pool**: Contributors have distinct motivations and legal constraints. An academic lab or developer may happily donate idle GPU hours to `open-research` (e.g., 501(c)(3) Zoo Labs science) or `open-source` CI while being prohibited by employment or tax rules from commercial `idle-resale`. Separate explicit pools make intent unambiguous.
- **Why hardware-enforced TEE-I/O separation for private workloads**: Software sandboxes protect the host from untrusted workloads, whereas hardware Confidential Computing (Blackwell `RTX PRO 6000`+ TEE-I/O, `B100`/`B200`/`GB200`/`GB10`, Hopper CC, SEV-SNP/TDX) protects the workload's prompts and weights from a curious or compromised host operator. Separating `confidential-tee-io` from `public` prevents private data from ever landing on unattested consumer hardware while rewarding operators who invest in attested TEE silicon.
- **Why open permissionless participation with omnichain capture**: Treating Hanzo's own fleet as a founding core operator rather than a closed monopoly keeps the network credible and resilient, while letting miners settle via live MPC/Teleport bridges to any supported chain removes single-chain friction and brings AI to every ecosystem.
- **Why project CLI commands from OpenAPI rather than hand-coding flags**: Per [HIP-0041](./hip-0041-cli-standard.md), hand-written CLI flags drift from the API and create phantom commands. Keeping the proposed `/v1/node/share*` surface clearly marked Draft until shipped preserves CLI/API honesty.

## Security Considerations

1. **Host escape from untrusted shared workloads**: A malicious prompt, container, or build job dispatched to an opted-in machine could attempt host kernel exploitation, credential theft, or LAN pivoting. Mitigated by mandatory microVM isolation (§4.2), zero host filesystem mounts, zero host credentials, and default-deny LAN/loopback egress.
2. **Operator inspection of private workloads**: On a non-TEE machine, a host with root access can inspect GPU memory, PCIe transfers, or system RAM. Mitigated by §5.2: private/confidential workloads MUST ONLY dispatch to hardware-attested `confidential-tee-io` nodes (e.g., Blackwell TEE-I/O with encrypted PCIe + HBM, Hopper CC, SEV-SNP/TDX) with end-to-end payload encryption to the enclave key and fail-closed rejection on attestation failure.
3. **Spoofed TEE attestation or replay attacks**: An operator could replay an old NVTrust or SEV-SNP quote or claim `confidential-tee-io` without valid silicon. Mitigated by challenge-nonce binding on every attestation quote, verification against vendor root certificates, 24-hour re-attestation windows, and server-derived `attested_tier` (§5.3).
4. **Drive-by browser enrollment**: A compromised web page could attempt to connect a node or flip a share policy using a signed-in user's session. Mitigated by refusing WebSocket connects with an `Origin` header ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) §4) and requiring an Ed25519 signature from the local device key plus local daemon consent (§1.1, §4.1).
5. **Provider-credential leakage or terms violation**: Pooling a user's personal third-party AI subscription or browser session would leak private credentials and violate provider terms. Mitigated by enforcing [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)'s invariant that consumer logins stay strictly local and are excluded from all shared pools.
6. **Capacity spoofing, self-dealing, and bridge replay**: An attacker could fabricate GPU inventory, loop workloads through their own account to farm resale margin, or replay bridge settlement claims. Mitigated by PoAI/QoS execution verification (§8.1), excluding self-dealing orgs from resale accrual (§8.3), and MPC threshold signing with nonce/receipt binding across Teleport bridges ([HIP-0102](./hip-0102-omnichain-bridge.md)).
7. **Physical hardware wear and battery drain**: Unbounded background jobs on laptops or consumer workstations risk thermal throttling or battery exhaustion. Mitigated by mandatory local `idle_only`, `on_ac_power_only`, and `max_temp_celsius` guards (§1.2) and mobile background prohibitions (§1.4).

## References

- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity and Access Management Standard
- [HIP-0041](./hip-0041-cli-standard.md) — The Hanzo CLI — a Projection of the Served API
- [HIP-0095](./hip-0095-qos-challenge-system.md) — QoS Challenge System
- [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) — AI Compute Contribution Rewards
- [HIP-0102](./hip-0102-omnichain-bridge.md) — Omnichain Bridge Integration (MPC / Teleport)
- [HIP-0111](./hip-0111-iam-authentication-standard.md) — IAM Authentication Standard
- [HIP-0121](./hip-0121-byo-compute-fleet-and-metered-billing.md) — BYO Compute Fleet & Metered Billing
- [HIP-0130](./hip-0130-open-core-split.md) — Open-Core Split — the Tenancy Line, the Composition Root, and Lazy Subsystems
- [HIP-0135](./hip-0135-what-is-public.md) — What Is Public
- Lux `LP-5220` — Proof of AI: Native Execution Proofs
- [HIP-1000](./hip-1000-author-royalty.md) — Author — A Royalty Bound to a Repository
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) — Node — A Machine an Org Owns
- [HIP-1330](./hip-1330-dev-the-agent-loop.md) — Dev — The Agent Loop (`hanzod` daemon architecture)
- [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) — Linked Sources — Desktops and Browsers, Provider Accounts, Usage and Routing for Hanzo Dev
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) — Decentralized Intelligence Factory and Proof of Useful Intelligence (PoUI)
- [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) — Hanzo Mesh — Collective Intelligence Civilization, Universal Decentralized Deployment & DAO Operating Architecture
- Canonical pricing policy (`hanzoai/plans`, `pricing-policy.json`) — 20% idle resource resale share and 20% Hanzo Open Source Fund

## Extended by HIP-1478

[HIP-1478](./hip-1478-federated-leaderless-model-evolution.md) adds a locally authorized public peer mode for open research that does not require a live `api.hanzo.ai` request. It is separate from the IAM-managed commercial enrollment specified here, which is unchanged. Consent, quotas, pause and revocation in this HIP apply to both modes.


## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
