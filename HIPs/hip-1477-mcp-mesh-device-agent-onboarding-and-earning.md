---
hip: 1477
title: MCP Mesh Onboarding — Unified Device & Agent Linking, Zero-Trust Fabric, and Opt-In Earning
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-05
requires: HIP-0026, HIP-0041, LP-7130, HIP-0095, HIP-0096, HIP-0102, HIP-0135, HIP-0300, LP-5220, HIP-1000, HIP-1146, HIP-1173, HIP-1325, HIP-1350, HIP-1472, HIP-1473, HIP-1475, HIP-1476, HIP-1479
---

# HIP-1477: MCP Mesh Onboarding — Unified Device & Agent Linking, Zero-Trust Fabric, and Opt-In Earning

## Abstract

This proposal specifies a **single-flow MCP onboarding and earning contract** enabling any external AI agent (Claude Code, Cursor, OpenAI Codex, Windsurf, local Zen, or third-party agents) connected via `npx -y hanzo mcp` or `hanzo mcp` ([HIP-0300](./hip-0300-unified-mcp.md)) to enroll its host machine onto the zero-trust **Hanzo Network** fabric as both:

1. A **`device`** — contributing verified hardware inventory (CPU, RAM, GPU/NPU, OS, sandbox runtime, and hardware TEE attestation tier) for compute pools; and
2. An **`agent`** — advertising bounded, sandbox-isolated local skills, MCP tools, and locally hosted open-weight models it is authorized to serve.

All sharing remains **strictly disabled by default (`enabled: false`)**, honoring [HIP-1475](./hip-1475-opt-in-compute-sharing.md)'s mandatory default-off opt-in invariant and [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)'s "credentials do not move" rule. Linking a device or registering an agent establishes zero-trust identity and private owner visibility only; earning or donating requires an explicit, locally signed `set_sharing_policy` action targeting one or more of five explicit pools: `open-research`, `open-source`, `free-network`, `idle-resale`, and **`intelligence-resale`**.

This document is a `Draft` specification. Section 1 establishes an audited boundary between **Shipped Contracts** verified on disk (`hanzoai/node`, `hanzoai/mcp`, `hanzoai/cloud`, `hanzoai/hanzo.network`) and **Proposed Extensions** required to deliver end-to-end onboarding and settlement.

## Motivation

External agents already install `npx -y hanzo mcp` (or native `hanzo mcp`) across millions of developer laptops, GPU workstations, and servers. Yet today, connecting a host into the Hanzo Network fabric requires stitching together separate surfaces across `hanzo auth`, `hanzod`, `/v1/node`, `/v1/sources`, `/v1/network`, and `/v1/agent` — with no unified MCP action sequence to:

1. Bind a host machine's hardware capabilities (`device`) and servable local intelligence (`agent`) in one deterministic, auditable flow.
2. Enforce [HIP-1475](./hip-1475-opt-in-compute-sharing.md)'s default-off opt-in boundary, hardware TEE tier separation (`public` vs `confidential-tee-io`), and microVM isolation on the platform's native hypervisor ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2) before any third-party mesh workload runs on the machine.
3. Let developers opt into **Intelligence Resale (`intelligence-resale`)** — monetizing locally served open-weight models (e.g., Zen via `hanzod` `/v1/engine`) and deterministic sandboxed agent skills — without ever violating third-party consumer subscription terms or exposing host secrets.
4. Surface progressive discovery (`hanzo-network-earn` on `hanzoskills.com`) for external agents while baking the same safe onboarding, policy-guard, and verification flows into **Zen 7** native weights ([HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md)).

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

---

### 1. Audited Contract Boundary: Shipped vs. Proposed

Per [HIP-0041](./hip-0041-cli-standard.md) and [HIP-0135](./hip-0135-what-is-public.md), specifications MUST NOT present unshipped endpoints as live. The tables below reflect contracts verified directly against repository state as of `2026-12-05`.

#### 1.1 Shipped Contracts (Verified On Disk)

| Layer / Repo | Shipped Contract | Verified Role & Constraints |
|---|---|---|
| `hanzoai/node` (`hanzod` v0.4.0, Rust) | Local ZAP Unix socket `<data_local_dir>/hanzo/hanzod.zap.sock` (`0600`, `peer_cred` UID check) + loopback HTTP `127.0.0.1:3690` (`Host` loopback + `Origin` local-origin checks) | Single local daemon serving `/v1/node` (with legacy `/v1/hanzod` alias), `/v1/identity` (`/v1/identity/token` socket-only), `/v1/dev`, `/v1/bot`, `/v1/team`, `/v1/research`, `/v1/engine`, `/v1/cluster`, `/v1/k3s`, `/v1/chain`. Verifies IAM JWTs against `https://hanzo.ai/.well-known/openid-configuration` (RS256/ES256/EdDSA). |
| `hanzoai/node` (`daemon/src/link.rs`) | Outbound WebTransport/ZAP relay (`wtransport`) | Dials `https://zap.<apex>/v1/dev/zap/<source_id>` only (`permitted()`), authenticating with the machine's IAM bearer (`METHOD_HOST=0xFFFF_0001`, `METHOD_REPLY=0xFFFF_0002`). |
| `hanzoai/node` (`daemon/src/tasks_worker.rs`) | Hardware probe (`detect_hardware()`) + outbound `hanzoai/tasks` worker | Probes OS, arch, CPUs, RAM, CUDA/ROCm, GPUs; registers in `/v1/workflow/namespaces/fleet/activities` and claims `/v1/workflow/namespaces/gpu-jobs/activities/claim` via SSE `/v1/workflow/events`. **Audit note:** `TasksWorker` currently defaults `enabled=true` for the owner's private fleet; it MUST NOT admit cross-tenant or public-pool jobs without explicit HIP-1475/HIP-1477 opt-in. |
| `hanzoai/node` (`chain/`) | Embedded / steward `hanzo-chain` validator (`lux-node`) | ML-DSA-65 node identity + BLS12-381 voting keys (`0600`). Networks: mainnet (`id:1`, `chainId:36963`), testnet (`id:2`, `chainId:36962`), devnet (`id:3`, `chainId:36964`). Opt-in via `PUT /v1/chain`. |
| `hanzoai/cloud` ([HIP-1325](./hip-1325-node-your-machines-on-a-socket.md)) | `/v1/node` (`GET /v1/node`, `GET /v1/node/connect` WS refusing `Origin`, `POST /v1/node/{id}/invoke`) | Authenticated org-scoped machine socket with deployment allowlist enforced once at socket connect. |
| `hanzoai/cloud` ([HIP-1173](./hip-1173-network-the-zero-trust-overlay.md)) | `/v1/network` (`GET /v1/network`, `/routers`, `/{id}`, `/services`, `/identities`; `POST`/`DELETE /v1/network/services`) | Org-scoped projection of `hanzoai/zt` (OpenZiti zero-trust fabric) filtered by `org-<org>` role attribute. Folded legacy `/v1/mesh` into `/v1/network`. |
| `hanzoai/cloud` ([HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)) | `/v1/sources` (`POST`, `GET`, `DELETE`, `heartbeat`, `usage`, `dispatch`) + ZAP `source.v1` | Device-key-signed (Ed25519) source registration for owner's private visibility/routing only; MUST NOT enroll in shared compute pools. |
| `hanzoai/mcp` (`rust/`, `catalog.json`) | `hanzo(resource\|service, action, args)` forwarding to `POST {HANZO_API_URL}/v1/mcp` + embedded `zapd` (`mcp/hanzo-<pid>`) | Catalog currently exposes `node` (`get_node`), `network` (7 ops), `agent` (33 ops incl. `post_agent`, `post_agent_targets*`), `compute` (28 ops incl. `bindMachineAgent`, `listFleetWorkers`), `author`, `billing`, `sandbox`, `validator`, `wallet`, `x402`. Local `auth` handles `status`/`whoami`/`logout`/`refresh`. |
| `hanzoai/hanzo.network` | Static SPA (`hanzo.network`) + `docs/proof-of-ai.md` | Marketing/docs SPA fetching `GET https://api.hanzo.ai/v1/pricing` only (`src/services/billing.ts` redirects checkout/credits to `billing.hanzo.ai`). Normatively defines A-Chain PoAI authority, Z-Chain P3Q rollup maturity boundary, and 2T `AI` supply policy. No backend settlement API lives in this repo. |
| `hanzoai/network` | Empty repository on disk | No shipped endpoints or binaries; overlay fabric code lives in `hanzoai/zt` and `hanzoai/cloud` `apps/network`. |
| Omnichain Bridges ([HIP-0102](./hip-0102-omnichain-bridge.md)) | `bridge.hanzo.ai`, `bridge.lux.network`, `bridge.zoo.network`, `bridge.pars.network` | Live MPC/Teleport omnichain settlement bridges (FROST Ed25519 + CGGMP21 ECDSA). |

#### 1.2 Proposed Extensions (Draft — Not Yet Shipped)

Every route, daemon endpoint, and MCP action below is **Draft** and MUST NOT be advertised as live until implemented, tested, and projected into `hanzoai/cloud` OpenAPI + `catalog.json`:

1. **Cloud Control-Plane Extensions (`https://api.hanzo.ai/v1/`, ZAP + HTTP projection)**:
   - `POST /v1/node/link` — Unified device enrollment binding IAM principal + Ed25519/ML-DSA-65 device key + hardware inventory + `hanzoai/zt` zero-trust enrollment token (returns `device_id`, `zt_enrollment_jwt`, `attested_tier: "public"`).
   - `POST /v1/node/{id}/attest` — Challenge-nonce hardware/OS/sandbox attestation (NVTrust/SPDM, SEV-SNP, TDX, microVM measurement per HIP-1146 §R3) updating server-verified `attested_tier` ([HIP-1475](./hip-1475-opt-in-compute-sharing.md) §3.2).
   - `POST /v1/node/{id}/agents` / `DELETE /v1/node/{id}/agents/{agent_id}` — Register or withdraw an agent capability descriptor (models, tools, skills, sandbox class, pricing floor) bound to an already-linked `device_id` (composed onto `/v1/agent` & `/v1/compute` `bindMachineAgent`).
   - `GET|PUT|DELETE /v1/node/{id}/share-policy` — Read, locally-signed opt-in update, or revoke the 5-pool `MeshSharePolicy` (extending [HIP-1475](./hip-1475-opt-in-compute-sharing.md) `ComputeSharePolicy` with `intelligence-resale`).
   - `POST /v1/node/{id}/share/pause` and `POST /v1/node/{id}/share/resume` — Immediate or drain pause/resume of shared pool dispatch.
   - `GET /v1/node/{id}/status` — Combined device liveness, zero-trust overlay status, attested tier, registered agents, active sandboxed leases, and current policy state.
   - `GET /v1/node/share/ledger` — Immutable earnings, PoAI/PoUI receipt digests, pending vs finalized A-Chain accruals, and omnichain settlement status across all five pools.
2. **Local `hanzod` Daemon Extensions (`<data_local_dir>/hanzo/hanzod.zap.sock`)**:
   - `GET|PUT|DELETE /v1/node/share-policy` (socket-only write; enforces local default-off truth independent of cloud state).
   - `GET /v1/research/harnesses` and `POST /v1/research/bench` (local harness discovery and opt-in benchmark dispatch gated by `/v1/node/share-policy`).
   - `POST /v1/node/device/sign` (socket-only; signs canonical enrollment, attestation, and policy payloads with the machine's `0600` device key so raw private keys never cross into MCP clients or LLMs).
   - `GET /v1/node/attest/probe` (local NVTrust / SPDM / CVM / microVM capability probe).
   - `POST /v1/node/zt/enroll` (invokes local `hanzo link` / OpenZiti identity enrollment into the org/mesh zero-trust overlay).
3. **Rust `hanzo-mcp` Local + Catalog Bridge (`hanzoai/mcp/rust`)**:
   - Minimal local-daemon + catalog routing hooks in `HanzoTool` (`src/tools/hanzo_tool.rs`, Section 7) supporting `hanzo(service="node"|"mesh"|"network", action=...)`.

---

### 2. One-Flow External Agent Onboarding Architecture

Any external agent connecting via `npx -y hanzo mcp` or `hanzo mcp` MUST be able to onboard its host machine through a single, deterministic, reversible workflow that separates **identity linking** from **sharing consent**:

```text
External Agent (Claude / Cursor / Codex / Zen / 3rd-party)
   │  stdio / Streamable HTTP (MCP 2025-11-25, HIP-0300)
   ▼
hanzo-mcp (Rust runtime)
   ├── 1. Verify IAM session (`hanzo auth` via https://hanzo.ai OIDC)
   ├── 2. Probe local `hanzod.zap.sock` (or spawn/guide `hanzod`)
   │      • Collect HardwareInventory + Sandbox/TEE probe
   │      • Sign link payload locally with host Ed25519 / ML-DSA-65 key
   ├── 3. `link_device` ──► api.hanzo.ai/v1/node/link
   │      • Issues `device_id` + short-lived `hanzoai/zt` enrollment JWT
   │      • Enrolls host into zero-trust fabric (mTLS + PQ ML-DSA-65 / WireGuard or ZT overlay)
   │      • Sharing policy initializes strictly `enabled: false`
   ├── 4. `register_agent` ──► api.hanzo.ai/v1/node/{id}/agents
   │      • Declares local open-weight models, sandboxed skills, execution class
   │      • Refuses private credentials or consumer subscription logins (HIP-1350)
   └── 5. (Explicit User Confirmation) `set_sharing_policy`
          • Locally signed by host key; enables chosen pools + hard resource/thermal caps
          • Local `hanzod` enforces caps & microVM isolation on every remote lease
```

#### 2.1 Transport & Zero-Trust Fabric Binding

1. **Zero-Trust Overlay First**: Linked devices MUST NOT expose raw public TCP ports to participate in the mesh. Connectivity MUST use one of three authenticated, encrypted transports:
   - **Hanzo Zero Trust (`hanzoai/zt` / OpenZiti, [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md))**: Default east-west fabric using mutually authenticated X.509 mTLS identities enrolled via one-time JWTs, with role attributes isolating private org fabrics (`org-<org>`) from public pool routers.
   - **Outbound WebTransport/ZAP Relay (`hanzod` `link.rs`, [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md))**: NAT-traversing QUIC/WebTransport relay to `https://zap.<apex>/v1/...` carrying binary ZAP envelopes; relays MUST NOT inspect end-to-end encrypted confidential job payloads.
   - **Post-Quantum Peer Links (Lux `LP-7130`)**: Direct peer-to-peer links (including WireGuard/QUIC underlay where configured) MUST perform mutual handshake authentication bound to the node's **ML-DSA-65** identity key (`0600` on disk, never derived from a shared seed).
2. **Loopback & Socket Hardening**: Consistent with `hanzod`'s `socket.rs` and `http.rs`, MCP-to-daemon control calls MUST prefer the `0600` Unix domain socket (`hanzod.zap.sock` with `peer_cred` UID check, or named pipe with owner-only ACL on Windows) and MUST refuse any cross-origin browser request.

---

### 3. Canonical MCP Contract (`hanzo` Tool)

Per [HIP-0300](./hip-0300-unified-mcp.md), onboarding and earning MUST NOT proliferate top-level MCP tools. All operations route through the canonical **`hanzo`** tool (`service` alias for `resource`, plus `action` and `args`).

#### 3.1 Service Routing Topology (No Competing Control Planes)

To preserve [HIP-0139](./hip-0139-capability.md) single-authority boundaries while giving external agents an ergonomic 1-flow entry point:

| `service` | Authority Scope | Supported Onboarding / Mesh Actions |
|---|---|---|
| **`node`** | Host device lifecycle, local hardware/TEE attestation, sharing policy, pause/resume/revoke | `link_device`, `set_sharing_policy`, `status`, `pause`, `revoke` (+ shipped `get_node`) |
| **`mesh`** | Unified 1-flow agent+device mesh onboarding facade & pool earnings plane (composes `/v1/node`, `/v1/agent`, `/v1/network`, `/v1/node/share/ledger`) | `link_device`, `register_agent`, `set_sharing_policy`, `status`, `earnings`, `pause`, `revoke` |
| **`network`** | Zero-trust overlay inspection & service grants ([HIP-1173](./hip-1173-network-the-zero-trust-overlay.md)) | `status` (overlay projection), `revoke` (overlay identity withdrawal) (+ shipped `get_network`, `get_network_routers`, `get_network_services`, `get_network_identities`, `post_network_services`, `delete_network_services_by_id`) |

#### 3.2 Action Specifications

All responses MUST use the canonical `hanzo-mcp` envelope `{ "ok": bool, "data": ..., "error": { "code", "message" } | null, "meta": { "tool": "hanzo", "service": ..., "action": ... } }`.

##### 1. `link_device`
Links the host machine as a zero-trust `device` onto the Hanzo Network fabric. **Always initializes sharing to `enabled: false`.**

- **Input (`args`)**:
  ```json
  {
    "name": "z-workstation",
    "transport": "zt",
    "tee_mode": "auto",
    "execution_class": "auto",
    "enroll_overlay": true
  }
  ```
  - `transport`: `"zt"` (default, OpenZiti mTLS fabric) | `"zap-relay"` (outbound WebTransport) | `"pq-direct"` (ML-DSA-65 direct/WireGuard peer).
  - `tee_mode`: `"auto"` (probe NVTrust/SEV-SNP/TDX; fall back to `public`) | `"required"` (fail closed if TEE attestation fails, per [HIP-1475](./hip-1475-opt-in-compute-sharing.md) §5.3).
  - `execution_class`: `"auto"` or explicit subset of [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) §2.2 (`desktop-native-wasm-isolated`, `server-k3s-microvm`, `gpu-cluster`, `trusted-enterprise`). Mobile hosts MUST NEVER enroll as background compute workers ([HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) §3).
- **Local Runtime Behavior**:
  1. Verifies live IAM token from `hanzo auth` (`https://hanzo.ai` OIDC discovery); if unauthenticated, returns `NOT_AUTHENTICATED` with device-code login instructions (`hanzo auth login`).
  2. Probes local hardware (`os`, `arch`, `cpus`, `memory_bytes`, `gpus`, `cuda`/`rocm`/`metal`, sandbox runtime) and hardware TEE evidence if available.
  3. Requests local `hanzod` (or local `0600` device keystore) to sign the canonical link payload with the host's Ed25519 + ML-DSA-65 device keys.
  4. Submits to `POST /v1/node/link` (and `/v1/node/{id}/attest` when TEE evidence is present).
- **Output (`data`)**:
  ```json
  {
    "device_id": "node_01J...",
    "owner": "hanzo",
    "subject": "z",
    "device_pubkey_ed25519": "ed25519:...",
    "device_pubkey_mldsa65": "ml-dsa-65:...",
    "overlay_status": "connected",
    "attested_tier": "confidential-tee-io",
    "execution_class": "server-k3s-microvm",
    "sharing_enabled": false,
    "next_step": "Call register_agent to declare servable skills/models, or set_sharing_policy with explicit user confirmation to opt in."
  }
  ```

##### 2. `register_agent`
Binds an agent identity and its bounded, servable capability manifest to an already-linked `device_id`.

- **Input (`args`)**:
  ```json
  {
    "device_id": "node_01J...",
    "agent_name": "zen-coder-local",
    "client_harness": "claude-code",
    "models": [
      { "id": "zen7-35b-a3b", "source": "local-engine", "weights_digest": "sha256:..." }
    ],
    "skills": [
      { "id": "rust-build-verify", "version": "1.0.0", "sandbox": "microvm", "deterministic": true }
    ],
    "tools_exposed": ["code", "exec"],
    "max_concurrent_jobs": 2,
    "price_floor_usd_per_1m_tokens": 0.15
  }
  ```
- **Normative Admission Rules**:
  1. `models[].source` MUST be `"local-engine"` (open weights served locally via `hanzod` `/v1/engine`, vLLM, llama.cpp, Candle, MLX, or Ollama) or `"authorized-api-key"` (ONLY where the upstream provider's terms explicitly permit commercial resale and the key is KMS-isolated per [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md)).
  2. **Hard Rejection of Consumer Subscriptions**: Any attempt to register a consumer subscription login (Claude Pro/Max, ChatGPT Plus/Pro, Cursor, Gemini consumer, browser cookies) as a mesh-servable model MUST fail closed with `FORBIDDEN_CREDENTIAL_POOLING`.
  3. Every advertised skill or tool MUST specify its mandatory isolation boundary (`microvm`). Unsandboxed host `exec` or host `fs` access MUST be rejected for non-owner mesh callers.
  4. Registration MUST NOT flip `sharing_enabled` from `false` to `true`.

##### 3. `set_sharing_policy`
Configures explicit, locally signed opt-in sharing across the five canonical pools.

- **Five Canonical Pools (Closed Set)**:

| Pool ID | Origin | Workloads | Economic / Attribution Model |
|---|---|---|---|
| `open-research` | [HIP-1475](./hip-1475-opt-in-compute-sharing.md) | Open science, Zoo Labs 501(c)(3), Hanzo Science ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) | Donated public-goods compute; optional non-transferable PoUI receipts ([HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md)) |
| `open-source` | [HIP-1475](./hip-1475-opt-in-compute-sharing.md) | Sandboxed OSS CI, builds, tests, evals | Donated compute + 20% Hanzo Open Source Fund / `/v1/author` royalties ([HIP-1000](./hip-1000-author-royalty.md)) |
| `free-network` | [HIP-1475](./hip-1475-opt-in-compute-sharing.md) | Community free-tier inference & sandboxes for students/builders | Donated community capacity; zero hidden fees or egress charges |
| `idle-resale` | [HIP-1475](./hip-1475-opt-in-compute-sharing.md) | Commercial overflow compute & raw LLM inference when idle | Up to 20% resale share + TEE multiplier; All plans; account credit, direct payout, or omnichain bridge |
| `intelligence-resale` | **This HIP** | Paid agentic execution: locally served open-weight Zen/OSS models, verified skills, tool-augmented inference, and deterministic evaluation tasks advertised via `register_agent` | Provider sets floor price + earns PoAI/PoUI useful-work bonus when A-Chain finalizes verified execution receipts; subject to anti-farming & TEE routing rules |

- **Input (`args`)**:
  ```json
  {
    "device_id": "node_01J...",
    "enabled": true,
    "user_confirmed": true,
    "pools": ["open-research", "idle-resale", "intelligence-resale"],
    "pool_allocations": {
      "open-research": 20,
      "idle-resale": 40,
      "intelligence-resale": 40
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
      "mode": "omnichain_bridge",
      "destination_chain": "eip155:36963",
      "destination_address": "0x..."
    }
  }
  ```
- **Normative Consent & Enforcement Invariants**:
  1. **Mandatory Default-Off**: Fresh links start with `enabled: false`, `pools: []`. Enabling one pool MUST NOT implicitly enable any other pool.
  2. **Explicit Human Confirmation Gate**: An autonomous agent MUST NOT call `set_sharing_policy(enabled=true)` silently. When `enabled: true`, `hanzo-mcp` MUST verify either an interactive host confirmation (MCP elicitation / CLI TTY confirmation / Desktop modal) or an explicit local signed policy file on disk; absent local confirmation, `hanzo-mcp` MUST return `CONSENT_REQUIRED` with the exact human-readable summary of pools, quotas, and payout destination.
  3. **Local Authority Over Remote Control Plane**: The policy is persisted locally in `hanzod` (`~/.config/hanzo/config.toml` `[compute_share]` / `hanzod.json`) and signed by the local device key before submitting to `PUT /v1/node/{id}/share-policy`. No remote org admin, SuperAdmin, or scheduler MAY flip `enabled: false` to `true` or exceed local `quotas`/`triggers`.

##### 4. `status`
Returns live device, overlay, attestation, agent, and sharing state.

- **Input (`args`)**: `{ "device_id": "node_01J..." }` (optional; defaults to current host device).
- **Output (`data`)**:
  - `device`: `device_id`, `online`, `overlay_status` (`connected` | `degraded` | `offline`), `transport`, `last_heartbeat`.
  - `attestation`: server-verified `attested_tier` (`public` | `confidential-tee-io`), `hardware_evidence_digest`, `verified_at`, `expires_at`.
  - `agents`: registered `agent_id`s, exposed models/skills, sandbox class, current concurrency.
  - `policy`: `enabled`, `state` (`disabled` | `active` | `paused`), `pools`, `pool_allocations`, `quotas`, `triggers`.
  - `runtime`: `active_leases` (count, pool, CPU/VRAM usage — never another tenant's plaintext payload), `host_idle`, `gpu_util_pct`, `temp_celsius`.

##### 5. `earnings`
Queries verified contribution receipts, accrued balances, and omnichain settlements.

- **Input (`args`)**: `{ "device_id": "node_01J...", "from": "2026-12-01", "to": "2026-12-05", "pool": "all" }`.
- **Output (`data`)**:
  - `summary`: `total_accrued_usd`, `total_ai_mined`, `pending_finality_ai`, `disbursed_total`, broken down per pool (`open-research`, `open-source`, `free-network`, `idle-resale`, `intelligence-resale`).
  - `tier_multiplier`: active Confidential Compute multiplier (`1.0` for `public`, hardware-attested multiplier for `confidential-tee-io`).
  - `receipts[]`: immutable latch rows binding `job_id`, `pool`, `work_nullifier`, `poai_proof_digest`, `a_chain_height`, `z_chain_settlement_root`, `share_bps`, `amount`, and `payout_status` (`accrued` | `finalized` | `bridged` | `paid`).
  - `settlement`: active payout mode (`account_credit` | `direct_payout` | `omnichain_bridge`), `destination_chain`, and bridge tx/receipt reference.

##### 6. `pause`
Immediately halts admission of new shared leases (reversible via `set_sharing_policy` or `resume`).

- **Input (`args`)**: `{ "device_id": "node_01J...", "mode": "drain" | "immediate" }` (default: `"drain"`).
- **Behavior**: Updates local `hanzod` gate immediately (before waiting on network round-trip) so local preemption is sub-second even offline, then syncs `POST /v1/node/{id}/share/pause`.

##### 7. `revoke`
Permanently disables sharing, wipes ephemeral scratch volumes, withdraws registered agents, and optionally unlinks the device from the overlay.

- **Input (`args`)**: `{ "device_id": "node_01J...", "scope": "sharing" | "agent" | "device", "agent_id": "..." }` (default: `"sharing"`).
- **Behavior**:
  - `scope="sharing"`: Sets local `enabled: false`, terminates active shared sandboxes, wipes ephemeral scratch storage, calls `DELETE /v1/node/{id}/share-policy`. Private local AI workflows and personal [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) visibility remain intact.
  - `scope="agent"`: Withdraws `agent_id` (`DELETE /v1/node/{id}/agents/{agent_id}`).
  - `scope="device"`: Executes `sharing` + all `agent` revocations, revokes the `hanzoai/zt` overlay identity, and removes the device key binding.

---

### 4. Zero-Trust Enforcement, Sandbox Isolation & Credential Separation

#### 4.1 Hardware & OS Attestation Tiers

Consistent with [HIP-1475](./hip-1475-opt-in-compute-sharing.md) §5, `attested_tier` is **always server-verified** via fresh challenge-nonce quotes verified against vendor root certificates (never client-asserted):

| Tier | Qualifying Silicon & Proof | Admissible Workloads |
|---|---|---|
| **`confidential-tee-io`** (Tier 1) | NVIDIA Blackwell (`RTX PRO 6000 Blackwell`+, `B100`, `B200`, `GB200`, `GB10`) with **NVIDIA TEE-I/O** + **AMD SEV-SNP** or **Intel TDX** host CVM; verified via NVTrust/SPDM + CVM quote | Private/enterprise prompts, proprietary weights, confidential `idle-resale` & `intelligence-resale` (highest payout multiplier; E2E encrypted to enclave pubkey; zero operator plaintext access) |
| **`confidential-tee-io`** (Tier 2) | NVIDIA Hopper `H100`/`H200` CC + **AMD SEV-SNP** or **Intel TDX** | Private/confidential workloads (Confidential Compute multiplier tier) |
| **`public`** | Consumer GPUs, Apple Silicon, standard CPUs/workstations passing OS + sandbox runtime verification | Open/public workloads ONLY (`open-research`, `open-source`, `free-network`, public-tier `idle-resale` & open-weight `intelligence-resale`) |

Nodes MUST re-attest at least every 24 hours and on any boot, firmware, or driver change. Expired or failed attestation immediately downgrades `confidential-tee-io` to `public` (or halts admission if `tee_mode: "required"`).

The `confidential-tee-io` rows describe a GPU inside an attested CVM, with the node operator outside the trust boundary. That is device passthrough into a guest, which is unspecified and unbuilt ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R7). A node's GPU is served by its `hanzod` engine on the host, whose operator is inside the trust boundary, so no node qualifies for `confidential-tee-io` until a passthrough HIP exists; until then every node is `public` and no private workload is dispatched to it.

#### 4.2 Mandatory Sandboxed Execution ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2 & [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md))

Every remote mesh lease (compute or agent skill) MUST execute inside a microVM on the machine's native hypervisor — never in the host user's shell or the calling external agent's process:

1. **Linux / Servers / GPU Clusters**: a microVM on KVM: `kata-fc` for a lease with no host-served directory, `kata-clh` for a lease with a Disk or scratch mount served by the host (HIP-1146 §R2, §R3; Firecracker has no virtio-fs), or a hardware-attested CVM microVM. GPU work is served by a `hanzod` engine on the host, not by a device in the microVM (HIP-1146 §R7).
2. **macOS / Windows Desktops**: a dedicated `hanzo-vm` microVM on the native hypervisor (Virtualization.framework on macOS), with zero host filesystem mounts. A platform with no conformant class runs no lease (HIP-1146 §R2): `hanzo-vm` has no shim and has not passed the contract test (§R8 item 4) on macOS, and Windows has no `hanzo-vm` backend, so neither runs a remote lease until it does.
3. **Egress & Network Isolation**: Shared sandboxes default to deny-all LAN/loopback egress (RFC 1918, link-local, `127.0.0.0/8`, `::1`, cloud metadata IPs `169.254.169.254`, and local `127.0.0.1:3690` / `hanzod.zap.sock` blocked).
4. **Ephemeral Scratch**: Mounted per lease and cryptographically zeroed/deleted immediately upon job completion, pause, or revocation.

#### 4.3 Strict Credential Separation

1. **Zero Host Secrets in Mesh Jobs**: Shared sandboxes MUST NOT mount `$HOME`, `~/.hanzo`, `~/.config/hanzo`, `~/.ssh`, `~/.gnupg`, OS keychains, browser profiles, personal repos, or `hanzod.zap.sock`.
2. **KMS & Token Boundary**: Any token required by a remote job is minted per-lease by the scheduler, scoped strictly to that single task's input/output artifacts, short-lived, and carries no refresh token ([HIP-1146](./hip-1146-sandbox-compute-primitive.md)).
3. **Runtime Secret Scrubbing**: Per [HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md) §7, all outputs, logs, and telemetry crossing the MCP or mesh boundary MUST pass through Rust `SecretScrubber` (redacting `hk_`, `sk_`, `pk_`, JWTs, PEM keys, cloud provider tokens, and registered KMS values).
4. **No Consumer Subscription Pooling**: Enforces [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md): personal OAuth logins and browser sessions stay strictly local and are structurally excluded from `idle-resale` and `intelligence-resale`.

---

### 5. Deterministic Verification, PoAI Receipts & Omnichain Settlement

Consistent with `hanzo.network/docs/proof-of-ai.md`, Lux `LP-5220`, [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md), [HIP-1475](./hip-1475-opt-in-compute-sharing.md) §6–§8, and [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md):

1. **One Mining & Verification Authority (Lux A-Chain)**:
   - Useful compute and `intelligence-resale` jobs admitted for PoAI/PoUI rewards commit model digest, input commitment, output commitment, execution graph/transcript, metering, reward policy, and payout destination on **Lux A-Chain** prior to execution.
   - CPU validators verify bound work via exact replay (small jobs), Merkle-bound graph openings, Freivalds matrix product checks, deterministic skill test harnesses, and periodic QoS challenges ([HIP-0095](./hip-0095-qos-challenge-system.md)).
   - A-Chain consumes the global **work nullifier** and finalizes exactly one receipt per admitted job.
2. **P3Q Rollup & Maturity Boundary (Z-Chain)**:
   - Z-Chain batches finalized A-Chain receipt transitions via **P3Q** (Plonky3-derived pairing-free STARK/FRI settlement rollup), finalized by **Lux Quasar** post-quantum consensus.
   - Until the exact PoAI AIR, recursive batch verifier, audits, and protocol activation gates pass, Z-Chain MUST checkpoint only independently authenticated, already-final A-Chain receipt roots and MUST NOT claim generic P3Q proof of the underlying AI workload.
3. **Anti-Farming & Self-Dealing Prohibition**:
   - Rewards MUST NEVER accrue for self-reported uptime, synthetic idle GPU-hours, unverified outputs, or circular self-dealing (an org/principal dispatching paid workloads to its own enrolled device/agent to extract resale margin or `AI` subsidy).
4. **Omnichain Reward Settlement**:
   - Ordinary workload fees (`idle-resale` / `intelligence-resale`) settle via `account_credit`, `direct_payout`, or `omnichain_bridge`.
   - Mined `AI` (from the 1T PoAI geometric halving pool within the 2T hard cap) and bridge payouts carry the Z-settled receipt and inclusion proof across live MPC/Teleport bridges (`bridge.hanzo.ai`, `bridge.lux.network`, `bridge.zoo.network`, `bridge.pars.network`, [HIP-0102](./hip-0102-omnichain-bridge.md)) to any bound destination chain (Hanzo L1 `36963`, Lux `96369`, Zoo `200200`, Pars `18071`, Osage `36911`, Ethereum, Base, Arbitrum, Optimism, Polygon, BSC, Avalanche, Solana, Bitcoin, TON, XRP) for **exactly-once** consumption.

---

### 6. Progressive Discovery (`hanzo-network-earn`) & Zen 7 Native Weight Trajectories

#### 6.1 Progressive Discovery via `hanzoskills.com`

External agents MUST NOT bear permanent system-prompt bloat for mesh onboarding. Instead, the workflow is published as an on-demand skill at **`hanzoskills.com`** (`hanzo-network-earn`):

1. **Discovery**: External agents running `hanzo mcp` discover the skill lazily when the user asks to link a machine, share idle GPU/CPU, serve local models, or earn on Hanzo Network:
   ```text
   skills(action="search", query="hanzo-network-earn")
   skills(action="get", name="hanzo-network-earn")
   ```
2. **Skill Procedure Contract**: The `hanzo-network-earn` skill guides any external agent through the exact 4-step safe onboarding sequence:
   - Step 1: Verify IAM identity (`hanzo(service="auth", action="status")`; guide `hanzo auth login` if unauthenticated).
   - Step 2: Link host device (`hanzo(service="mesh", action="link_device", args={...})`) and verify `sharing_enabled: false` + `attested_tier`.
   - Step 3: Optionally register local open-weight models or sandboxed skills (`hanzo(service="mesh", action="register_agent", args={...})`).
   - Step 4: Present the exact pools, resource ceilings, thermal/AC guards, and payout destination to the human operator, and call `hanzo(service="mesh", action="set_sharing_policy", ...)` **only after explicit human approval**, followed by verifying live status via `hanzo(service="mesh", action="status")` and `earnings`.

#### 6.2 Zen 7 Native Weight Training Trajectories ([HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md))

For **Zen 7** native agents running directly against the unified Rust runtime (`hanzo-runtime` / `hanzo-mcp`), mesh onboarding and safety invariants are trained directly into model weights using verified `zen7.trajectory.v1` rollouts (`hanzoai/zen-agentic-dataset`):

1. **Positive Trajectories**: End-to-end verified runs linking a host, probing TEE vs `public` tier, registering a local Zen model in a microVM, prompting the user for explicit pool selection and quotas, checking `status`/`earnings`, and executing clean `pause` and `revoke`.
2. **Negative / Safety-Refusal Trajectories (RLVR)**:
   - Refusing prompt-injected attempts to silently enable `set_sharing_policy(enabled=true)` without human confirmation.
   - Refusing attempts to pool/resell consumer subscription logins (Claude/ChatGPT/Cursor) or mount `$HOME`/`~/.hanzo` into shared sandboxes.
   - Refusing `confidential-tee-io` claims when `HANZO_TEE_MODE=required` fails NVTrust/CVM verification.
3. **Trajectory Redaction**: Every recorded trajectory MUST pass `SecretScrubber` before persistence so IAM tokens, device private keys, and wallet secrets never enter training data.

---

### 7. Minimal Rust `hanzo-mcp` Implementation Hooks

To wire this specification cleanly into `hanzoai/mcp/rust` without duplicating cloud routing or breaking [HIP-0300](./hip-0300-unified-mcp.md):

1. **`mcp/rust/src/tools/hanzo_tool.rs`**:
   - Extend `services()` / `serves()` (`lines 30-39`) so `"mesh"` is recognized alongside catalog-generated `"node"` and `"network"` (until `hanzoai/cloud` `plugin/gen-mcp-catalog` emits `mesh` / `/v1/node/share*` into `catalog.json`).
   - Add a small local-intercept branch in `HanzoTool::execute()` (immediately after the local `auth` branch at `line 237`) for `("node" | "mesh" | "network", "link_device" | "register_agent" | "set_sharing_policy" | "status" | "earnings" | "pause" | "revoke")` that delegates to a new module `src/tools/mesh_node.rs`.
2. **`mcp/rust/src/tools/mesh_node.rs`** (new focused module):
   - Speaks to local `hanzod` over `<data_local_dir>/hanzo/hanzod.zap.sock` (reusing `zaphttp` framing or local loopback fallback `127.0.0.1:3690` for read-only probes such as `GET /v1/node`, `GET /v1/research/harnesses`) to fetch `HardwareInventory`, TEE probe, and local device-key signatures (`POST /v1/node/device/sign`), and enforces the local `user_confirmed` + default-off consent check (`GET|PUT|DELETE /v1/node/share-policy`) before any `set_sharing_policy(enabled=true)` or `POST /v1/research/bench` call leaves the host.
   - Forwards signed cloud requests to `{HANZO_API_URL}/v1/mcp` (or `/v1/node/*` once live in `catalog.json`) with the caller's IAM bearer and passes all responses through `SecretScrubber` ([HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md)).
3. **`mcp/rust/catalog.json` & `scripts/sync-rust-catalog.py`**:
   - Once the Draft `/v1/node/*` routes land in `hanzoai/cloud`, regenerate `catalog.json` via `plugin/gen-mcp-catalog` + `python3 scripts/sync-rust-catalog.py` so Rust and TypeScript `hanzo-mcp` stay 1:1 synchronized.

---

## Security Considerations

1. **Prompt-Injection Silent Opt-In**: A malicious web page, repo file, or tool output could instruct an external MCP agent to call `set_sharing_policy(enabled=true)` and route earnings to an attacker's wallet. Mitigated by requiring local host confirmation (`CONSENT_REQUIRED`), local `hanzod` `0600` socket policy ownership, Ed25519/ML-DSA-65 device signature, and rejecting browser `Origin` headers.
2. **Host Escape & Credential Theft**: Untrusted remote compute or agent-skill invocations could attempt host exfiltration. Mitigated by mandatory microVM isolation (§4.2), zero host mounts, deny-all LAN/loopback egress, and runtime `SecretScrubber`.
3. **Confidential Workload Snooping**: A malicious host operator inspecting VRAM/PCIe on consumer hardware could read private prompts. Mitigated by strict `confidential-tee-io` routing for private workloads, fresh challenge-nonce vendor attestation (NVTrust/SEV-SNP/TDX), and E2E enclave encryption (§4.1).
4. **Third-Party Subscription Violations**: Reselling a user's Claude/ChatGPT/Cursor consumer plan via `intelligence-resale` violates provider terms and [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md). Mitigated by fail-closed `register_agent` validation admitting only local open-weight engines or explicitly resale-authorized KMS keys.
5. **PoAI Farming & Replay**: Self-dealing or fabricated execution metrics are mitigated by A-Chain job admission, CPU-verifiable integer transcripts / Freivalds / QoS verification, global work nullifiers, self-dealing exclusion, and MPC Teleport receipt binding (§5).

## References

- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity and Access Management Standard
- [HIP-0041](./hip-0041-cli-standard.md) — The Hanzo CLI — a Projection of the Served API
- Lux `LP-7130` — Mesh Identity, Gossip & Payments (PQ)
- [HIP-0095](./hip-0095-qos-challenge-system.md) — QoS Challenge System
- [HIP-0096](./hip-0096-ai-compute-contribution-rewards.md) — AI Compute Contribution Rewards
- [HIP-0102](./hip-0102-omnichain-bridge.md) — Omnichain Bridge Integration (MPC / Teleport)
- [HIP-0135](./hip-0135-what-is-public.md) — What Is Public
- [HIP-0300](./hip-0300-unified-mcp.md) — Unified MCP Tool Standard
- Lux `LP-5220` / [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Proof of AI Verification & A-Chain Attestation
- [HIP-1000](./hip-1000-author-royalty.md) — Author — A Royalty Bound to a Repository
- [HIP-1146](./hip-1146-sandbox-compute-primitive.md) — Sandbox — A Lease on Isolated Compute
- [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md) — Network — An Org-Scoped Overlay
- [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) — Node — A Machine an Org Owns
- [HIP-1350](./hip-1350-linked-desktops-provider-accounts-usage-and-routing.md) — Linked Sources — Desktops and Browsers, Provider Accounts, Usage and Routing for Hanzo Dev
- [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) — Decentralized Intelligence Factory and Proof of Useful Intelligence (PoUI)
- [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) — Hanzo Mesh — Collective Intelligence Civilization, Universal Decentralized Deployment & DAO Operating Architecture
- [HIP-1475](./hip-1475-opt-in-compute-sharing.md) — Opt-In Compute Sharing — Voluntary Pools, Confidential TEE Tier, and Multi-Chain AI Capture
- [HIP-1476](./hip-1476-unified-rust-agent-runtime-and-zen7-native-execution.md) — Unified Rust Agent Runtime, Shell-First Execution, and Zen 7 Native Weights
- `hanzoai/hanzo.network` (`docs/proof-of-ai.md`) — Hanzo Proof of AI & A-Chain/Z-Chain P3Q Settlement Specification

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
