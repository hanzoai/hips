---
hip: 1511
title: Safe Public RLVR Mining and PoAI Merkle Settlement Protocol
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Infrastructure
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-30
requires: HIP-0001, HIP-0311, HIP-1479, HIP-1482, HIP-1504
---

# HIP-1511: Safe Public RLVR Mining and PoAI Merkle Settlement Protocol

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1511` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Open Research Governance:** Zoo Labs Foundation (`https://zips.zoo.ngo`)
> - **Cross-Boundary Reference Implementations:** `hanzoai/cloud` (`apps/rlvr`), `hanzoai/node` (`hanzod public-rlvr`), `hanzoai/contracts` (`src/poai/PoAIMerkleDistributorV1.sol`)

## Abstract

This specification defines Hanzo's **Safe Public RLVR Mining and Proof-of-AI (PoAI) Merkle Settlement Protocol**, enabling any community contributor to donate idle GPU or CPU compute toward Reinforcement Learning with Verifiable Rewards (RLVR) rollouts on pinned public Zen checkpoints and earn provable, fair-mined `$AI` credits without exposing either the contributor's host or Hanzo's private infrastructure to poisoning, remote code execution, credential exfiltration, or Sybil farming.

The protocol specifies four normative cross-boundary layers:

1. **Zero-Poisoning Architecture (§1):** Strictly pull-only verifiable tasks across four allowlisted domains (`math`, `code`, `tool`, `reasoning`) mounted in an isolated Cloud broker (`/v1/rlvr`) with zero shared authority or storage with private fleet scheduling (`/v1/compute/fleet/*`). Every submission undergoes deterministic server-side verification, per-epoch HMAC-SHA256 logprob spot-check selection, and immutable quarantine (`promotion_state = "quarantined_for_gate"`, `auto_merge_enabled = false`) for offline D+1 16-bit BF16 distillation and independent `12/12` `hanzo-gate` certification ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)).
2. **Canonical Wire Protocol & FIPS 204 `ML-DSA-65` Rollout Receipts (§2):** Exact HTTP/JSON schemas for `/v1/rlvr/tasks/lease` (10-field lease payload, `204 No Content` empty queue), `/v1/rlvr/tasks/submit` (`256 KiB` pre-decode cap), `/v1/rlvr/credits` (server-attested `ML-DSA-65` balances), `/v1/rlvr/epochs`, and `/v1/rlvr/epochs/:id/proof`; the canonical 9-line `hanzo-rlvr-submit-v2` signing preimage; cryptographic `node_id = "node-" + hex(sha256(pk)[:8])` binding; and Trust-On-First-Use (TOFU) `rlvr_node_keys` pinning.
3. **Anti-Sybil, Anti-DoS, and Sandboxed Worker Controls (§3):** Server-side `StakeOracle` (fail-closed `ZeroStakeOracle` default `1.0x`, concave capped `1 + 0.25 * ln(1 + min(stake, 100000))`), per-`(org_id, contributor_id)` concurrency, rate, distinct-node, task-deduplication, and rejected-attempt grinding caps (`2`), strict ASCII decimal numeric verification (`len <= 64`, `exp in [-308, 308]`), and hardened `hanzod public-rlvr` host sandboxing (`O_NOFOLLOW | O_NONBLOCK` FD-verified I/O, full 1952-byte constant-time pubkey policy gate, `share_scope == "network"`, loopback-only local inference, DNS-rebinding-safe resolvers, monotonic `0600` daily budget tracking, and runtime `ResourceGate`).
4. **Dispute-Windowed On-Chain PoAI Merkle Settlement (§4):** `PoAIMerkleDistributorV1.sol` on Hanzo Mainnet (`chainId 36963`), complementing [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) `PoAISettlementV1.sol` with byte-identical 160-byte ABI double-Keccak-256 leaves, OpenZeppelin sorted-pair internal nodes, a 24-hour challenge/dispute window, zero-sweep solvency, strict `900B AI` Fair-Mined Public PoAI Pool enforcement (`450B` Era 0), and Epoch 0 `64,353.8 AI` audited historical public user replay strictly separated from Hanzo Industries, Inc.'s `5%` Company Safe and the `50%` DAO Safe ([HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md)).

### Deployment and Scientific Integrity Status (HIP-0311)

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) scientific honesty rules, this specification explicitly separates shipped software artifacts from pending mainnet deployment and benchmark certification:

| Component | Status | Exact Scope and Caveats |
|---|---|---|
| Zen 8 Genesis public checkpoints (`zenlm/zen8`, `zenlm/zen8-mlx-4bit`) | **Live public Apache-2.0 (`certified=false`)** | Publicly pinned Apache-2.0 checkpoints for community RLVR rollouts; **`certified=false`** pending paired `12/12` `hanzo-gate` certification across `weight_only` and `adaptive_zen8` tracks ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)). |
| Cloud RLVR Broker & Verifier (`hanzoai/cloud`, `apps/rlvr`) | **Shipped in code + tests** | Isolated `/v1/rlvr` broker, `hanzo-rlvr-submit-v2` verifier, TOFU `rlvr_node_keys`, `ZeroStakeOracle`, and Merkle epoch sealer verified in Go unit and adversarial suites (`5cf61ecd`); production epoch sealing fails closed until `RLVR_SETTLEMENT_CONTRACT` points to a deployed mainnet address. |
| Sandboxed Community Worker (`hanzoai/node`, `hanzod public-rlvr`) | **Shipped in code + tests** | Hardened Rust worker (`daemon/src/public_rlvr/mod.rs`) with full v2 wire parity, SSRF/DNS-rebinding guards, FD-verified policy gate, `0600` budget tracker, and `ResourceGate` verified in Rust unit and adversarial suites (`ca79db668`). |
| On-Chain Merkle Distributor (`hanzoai/contracts`, `PoAIMerkleDistributorV1.sol`) | **Shipped in code + Foundry suite; mainnet deploy pending** | Solidity contract, adversarial/fuzz Foundry suite, and dry-run deploy script shipped (`1029f8c6`); **pending live Hanzo Mainnet (`36963`) deployment**, DAO Timelock funding, and Epoch 0 (`64,353.8 AI`) root proposal. |
| On-Chain `StakeOracle` integration | **Pending (`ZeroStakeOracle` active)** | Broker defaults fail-closed to `ZeroStakeOracle` (`multiplier = 1.0x`) until verified on-chain staking snapshots are wired. |

## Motivation

Open community compute can substantially accelerate RLVR data generation for open-weight reasoning models, but naive federated training or open compute pooling introduces five severe failure modes:

1. **Model Weight Poisoning:** Accepting contributor-computed gradients or blindly auto-merging untrusted rollouts lets adversaries inject backdoors, identity drift, or safety regressions directly into frontier checkpoints.
2. **Host Compromise of Contributors:** Pushing arbitrary code, container images, shell directives, or internal network addresses to community machines exposes contributors to remote code execution, filesystem exfiltration, and SSRF against local LAN services.
3. **Corporate Control-Plane Blast Radius:** Sharing worker queues, IAM credentials, or scheduling tables between untrusted community contributors and internal production GPU fleets creates lateral-movement risk into private infrastructure.
4. **Sybil Farming and Ground-Truth Grinding:** Keying quotas by caller-supplied node identifiers, trusting self-reported stake balances, or allowing unlimited retries lets a single actor spin up arbitrary virtual nodes, inflate PoAI credit multipliers, or brute-force hidden verifier answers.
5. **On-Chain Settlement Gas Cost and Treasury Commingling:** Settling every individual RLVR rollout on-chain via post-quantum precompile calls does not scale to millions of small community rollouts, while commingling public mining pools with corporate or DAO vaults destroys supply-cap auditability.

HIP-1511 eliminates all five failure modes by combining pull-only verifiable task leases, deterministic server-side verification, strict `quarantined_for_gate` offline distillation, host-side `hanzod` sandboxing, and dispute-windowed Keccak-256 Merkle epoch settlement drawn exclusively from the constitutional `900B AI` Fair-Mined Public PoAI Pool.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as described in RFC 2119.

### 1. Zero-Poisoning Architecture and Isolation Boundary

#### 1.1 Plane Isolation and Pull-Only Task Model

The Public RLVR broker (`apps/rlvr`, mounted under `/v1/rlvr`) MUST remain strictly isolated from private fleet scheduling (`/v1/compute/fleet/*`), cluster control planes, internal `.zt` overlay fabrics, KMS secrets, and private repositories:

- **Dedicated Store and State:** `/v1/rlvr` MUST maintain its own isolated SQL schema (`rlvr_epochs`, `rlvr_node_keys`, `rlvr_leases`, `verified_rollouts`, `rlvr_epoch_credits`, `rlvr_epoch_proofs`) with zero foreign keys or shared write locks against private compute fleet tables.
- **Strictly Pull-Only Declarative Tasks:** Contributors pull declarative natural-language prompts over HTTPS from `POST /v1/rlvr/tasks/lease`. The control plane MUST NEVER push shell commands, executable scripts, container specs, filesystem paths, or tunnel endpoints to a public RLVR worker.
- **Closed Domain Allowlist:** Every public RLVR task MUST belong to one of four verifiable domains: `math`, `code`, `tool`, or `reasoning`. Any task outside this allowlist MUST be rejected by both broker and worker.
- **Server-Held Ground Truth:** `ExpectedAnswer`, numeric tolerances, and `RequiredWitnessKey` policies MUST remain exclusively server-side and MUST NEVER be serialized in any lease response.
- **Pinned Public Checkpoints:** Leases MUST pin an approved public Apache-2.0 checkpoint `(pinned_model_id, pinned_model_sha)`. The initial Genesis checkpoint set consists of:
  - `zenlm/zen8` (`format: "bf16"`, `model_sha: "8a4f2c91d7e0b53a6c19f4d8e2b7a05c3f1d8e9a4b6c2d7e5f0a1b3c4d5e6f70"`, `certified=false`)
  - `zenlm/zen8-mlx-4bit` (`format: "mlx-4bit"`, `model_sha: "3e7b1d4a9c2f8056e1a3b7c9d2f4e6a8b0c1d3e5f7a9b2c4d6e8f0a1b3c5d7e9"`, `certified=false`)

#### 1.2 Deterministic Verification and Per-Epoch HMAC-SHA256 Spot-Checking

Every submitted rollout MUST pass two independent integrity layers before PoAI credit is accrued:

1. **Deterministic Server-Side Verification (Outside Global Mutex):** Before acquiring the transactional write lock, the broker MUST execute `VerifyRollout(task, reasoning_trace, final_answer, verifier_witness)`:
   - `reasoning_trace` (trimmed) MUST satisfy `len >= max(task.MinTraceLen, 8)` bytes and `<= 65,536` bytes.
   - `verifier_witness` MUST be non-empty (`<= 32,768` bytes) and MUST be either a canonical `"sha256:<64-hex>"` commitment or a valid JSON object containing `task.RequiredWitnessKey` with a non-null, non-false, non-empty value.
   - `final_answer` (non-empty, `<= 16,384` bytes) MUST match `task.ExpectedAnswer` under the task's deterministic `VerifierMode`: `numeric` (rational/float within tolerance under strict ASCII decimal bounds, §3.3), `canonical_json` (structural equality with canonicalized bounded numbers), or `exact_text` (case/punctuation/whitespace-normalized exact match after unwrapping optional `\boxed{...}` / `$...$`).
2. **Per-Epoch HMAC-SHA256 Logprob Spot-Check Selection:** To deter contributors from substituting outputs generated by unpinned models or external APIs, each epoch generates a secret server-side `epoch_salt`. For every verified rollout, the broker MUST compute:

```text
mac = HMAC-SHA256(
    key = epoch_salt,
    msg = "hanzo:rlvr:spot-check:v1\x00"
          || lease_id || 0x00
          || task_id  || 0x00
          || node_id  || 0x00
          || receipt_digest
)
spot_check_seed     = hex_lower(mac)
draw                = uint16_be(mac[0:2]) % 10000
spot_check_required = (draw < spot_check_rate_bps)
```

With default `spot_check_rate_bps = 1000` (`10.00%`), selected rollouts are flagged (`spot_check_required = true`, `spot_check_seed = hex_lower(mac)`) for asynchronous logprob re-verification against the pinned checkpoint by trusted verifier nodes.

#### 1.3 Immutable Quarantine and Offline D+1 BF16 Promotion Gate

Verified rollouts MUST NEVER be auto-merged into production model weights:

- Every row inserted into `verified_rollouts` MUST carry immutable `promotion_state = "quarantined_for_gate"`.
- `GET /v1/rlvr/status` MUST advertise `verifier_policy.promotion_state == "quarantined_for_gate"` and `verifier_policy.auto_merge_enabled == false`.
- Offline model improvement occurs strictly in **D+1 batch distillation** on canonical 16-bit BF16 masters (`zenlm/zen8` lineage), after independent logprob audit, decontamination screening, and full `12/12` `hanzo-gate` verification under [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) (covering neutrality, identity, privacy, retention, and paired `weight_only` vs. `adaptive_zen8` evaluation).

### 2. Canonical Wire Protocol (`/v1/rlvr`)

#### 2.1 Endpoint Surface and Access Control

| Method & Path | Access Control | Pre-Decode Body Cap | Semantics |
|---|---|---|---|
| `GET /v1/rlvr/health` | Public | — | Liveness check (`{ok, subsystem: "rlvr", status: "ok"}`). |
| `GET /v1/rlvr/status` | Public | — | Publishes `active_epoch_id`, `pinned_checkpoints`, `verifier_policy`, and aggregate counts. |
| `POST /v1/rlvr/tasks/lease` | Authenticated contributor (`org_id`, `contributor_id`) | `256 KiB` (`262,144` B) | Issues one time-bounded 10-field `LeaseTaskOut`, or `204 No Content` when no eligible task remains for the contributor in the active epoch. |
| `POST /v1/rlvr/tasks/submit` | Authenticated contributor (`org_id`, `contributor_id`) | `256 KiB` (`262,144` B) | Verifies ML-DSA-65 `hanzo-rlvr-submit-v2` signature, TOFU key binding, lease validity, and deterministic answer; quarantines rollout and accrues PoAI credit. |
| `GET /v1/rlvr/credits` | Authenticated contributor (`org_id`, `contributor_id`) | — | Returns pending/finalized PoAI credit breakdown signed by the broker's `ML-DSA-65` ledger key (`hanzo:rlvr:credit-balance:v1`). |
| `GET /v1/rlvr/epochs` | Public | — | Lists open and sealed epochs with `chain_id`, `merkle_root`, `leaf_count`, `total_credit_wei`, and timestamps. |
| `GET /v1/rlvr/epochs/:id/proof` | Public (`?recipient=0x...`) or authenticated contributor | — | Returns `EpochProofOut` (`epoch_id`, `chain_id`, `recipient_address`, `amount_wei`, `leaf_index`, `leaf`, `proof[]`, `root`) for a sealed epoch. |
| `POST /v1/rlvr/epochs/seal` | Operator SuperAdmin | — | Transactionally seals the active open epoch into a sorted-pair Keccak-256 Merkle tree and opens `epoch_id + 1`; fails closed (`412`) if `RLVR_SETTLEMENT_CONTRACT` is still the placeholder address. |

#### 2.2 Exact 10-Field Lease Schema (`POST /v1/rlvr/tasks/lease`)

Request body (`LeaseTaskIn`):

```json
{
  "node_id": "node-0123456789abcdef",
  "domain": "math",
  "preferred_model_id": "zenlm/zen8",
  "wallet_address": "0x1111111111111111111111111111111111111111"
}
```

`domain`, `preferred_model_id`, and `wallet_address` are OPTIONAL. When provided, `wallet_address` MUST be a non-zero 20-byte `0x`-prefixed EVM address (`0x0000000000000000000000000000000000000000` is rejected with `400 Bad Request`).

When no eligible task exists in the active epoch for `(org_id, contributor_id)` (after excluding already-verified tasks, active leases, and exhausted tasks), the broker MUST return **`204 No Content`** with an empty body.

Otherwise, the broker MUST return `200 OK` containing the exact 10-field `LeaseTaskOut` JSON object:

| # | Field | Type | Normative Constraint |
|---|---|---|---|
| 1 | `lease_id` | `string` | Unique lease ID (`rlvr_lease_<32-hex>`, `1..=64` chars). |
| 2 | `task_id` | `string` | Curated task identifier (`1..=128` chars). |
| 3 | `domain` | `string` | Closed allowlist: `"math" \| "code" \| "tool" \| "reasoning"`. |
| 4 | `prompt` | `string` | Declarative task prompt (`1..=65,536` UTF-8 bytes; zero ground truth). |
| 5 | `pinned_model_id` | `string` | Approved checkpoint ID (e.g. `"zenlm/zen8"`). |
| 6 | `pinned_model_sha` | `string` | Lowercase 64-hex SHA-256 checkpoint digest. |
| 7 | `epoch_id` | `uint64` | Active PoAI accounting epoch identifier. |
| 8 | `issued_at` | `string` | RFC 3339 UTC lease issuance timestamp. |
| 9 | `expires_at` | `string` | RFC 3339 UTC lease expiry timestamp (default `issued_at + 900s`). |
| 10 | `signing_domain` | `string` | MUST equal `"hanzo-rlvr-submit-v2"`. |

Conforming workers MUST reject any lease response containing unknown JSON fields, a `signing_domain` other than `"hanzo-rlvr-submit-v2"`, a non-allowlisted `domain`, an already-expired `expires_at`, or a `pinned_model_sha` that does not match the locally pinned checkpoint digest.

#### 2.3 Canonical 9-Line `hanzo-rlvr-submit-v2` FIPS 204 `ML-DSA-65` Preimage

Every submission to `POST /v1/rlvr/tasks/submit` MUST be signed with **NIST FIPS 204 `ML-DSA-65`** (`signature_alg = "ML-DSA-65"`, raw 1,952-byte public key in standard padded Base64 `public_key_b64`, raw 3,309-byte signature in standard padded Base64 `signature_b64`, empty FIPS 204 context `ctx = ""`). Classical signature algorithms (`Ed25519`, `ECDSA`, `RSA`) MUST be rejected.

Both Go (`apps/rlvr`) and Rust (`hanzod public-rlvr`) MUST construct the exact 9-line UTF-8 signing preimage separated by single LF bytes (`0x0a`, with no trailing newline):

```text
hanzo-rlvr-submit-v2
<lease_id>
<task_id>
<node_id>
<model_sha>
<sha256_hex(final_answer)>
<sha256_hex(reasoning_trace)>
<sha256_hex(verifier_witness)>
<normalized_lowercase_0x_wallet_or_empty>
```

Normative preimage rules:

1. `lease_id`, `task_id`, `node_id`, `model_sha`, and `verifier_witness` MUST be non-empty and MUST NOT contain `\n`, `\r`, or NUL (`\0`).
2. `model_sha` MUST be normalized to lowercase 64-hex and MUST equal the lease's `pinned_model_sha` (mismatch returns `422 Unprocessable Entity`).
3. `sha256_hex(...)` denotes lowercase 64-hex SHA-256 over the exact UTF-8 bytes of `final_answer`, `reasoning_trace`, and `verifier_witness`.
4. `normalized_lowercase_0x_wallet_or_empty` MUST be the lowercase `0x`-prefixed 40-hex recipient address when `wallet_address` is present (and MUST match any wallet bound at lease time), or the empty string `""` when omitted.
5. Canonical worker `verifier_witness` generation computes:

```text
verifier_witness = "sha256:" || sha256_hex(
    "hanzo-rlvr-witness-v2\n"
    || lease_id || "\n"
    || task_id  || "\n"
    || model_sha || "\n"
    || sha256_hex(final_answer) || "\n"
    || sha256_hex(reasoning_trace)
)
```

Pre-decode field bounds enforced prior to cryptographic verification:

| Field | Bound |
|---|---|
| Raw HTTP request body | `<= 256 KiB` (`262,144` bytes; HTTP `413`) |
| `lease_id` | `1..=64` bytes |
| `node_id` | `1..=128` bytes |
| `public_key_b64` | `1..=2,624` Base64 chars (decodes to exact `1,952` bytes) |
| `signature_b64` | `1..=4,432` Base64 chars (decodes to exact `3,309` bytes) |
| `reasoning_trace` | `8..=65,536` bytes |
| `final_answer` | `1..=16,384` bytes |
| `verifier_witness` | `1..=32,768` bytes |

#### 2.4 Cryptographic `node_id` Binding and TOFU `rlvr_node_keys` Pinning

1. **Deterministic Node ID Derivation:** Every worker's `node_id` MUST equal:

```text
node_id = "node-" || hex_lower(SHA-256(public_key_raw)[0:8])
```

The broker MUST recompute `DeriveNodeID(public_key_raw)` and compare it in constant time (`subtle.ConstantTimeCompare`) against the submitted `node_id`. Mismatches MUST fail closed (`401 Unauthorized`).

2. **TOFU Key Pinning (`rlvr_node_keys`):** On the first verified submission for `(org_id, contributor_id, node_id)`, the broker MUST pin `(org_id, contributor_id, node_id, public_key_sha256, first_seen_at)` in `rlvr_node_keys`. Any subsequent submission claiming the same `(org_id, contributor_id, node_id)` with a different 256-bit `public_key_sha256` MUST be rejected fail-closed, eliminating 64-bit `node_id` prefix-collision and key-substitution attacks.

3. **Recipient Address Resolution:** If `wallet_address` is omitted, the broker derives a deterministic non-zero EVM recipient address from the pinned ML-DSA-65 public key: `recipient_address = "0x" || hex_lower(Keccak256(public_key_raw)[12:32])` (iteratively re-hashing if the trailing 20 bytes equal zero).

#### 2.5 Server-Attested Credit Responses (`GET /v1/rlvr/credits`)

`GET /v1/rlvr/credits` MUST sign its `CreditsOut` payload with the broker's persistent `ML-DSA-65` ledger key using FIPS 204 context `"hanzo:rlvr:credit-balance:v1"` over the length-prefixed binary `CanonicalCreditPayload` covering `contributor_id`, `org_id`, lowercase `recipient_address`, `total_credit_wei`, `pending_credit_wei`, `finalized_credit_wei`, `verified_rollout_count`, `spot_checked_count`, `signed_at`, and each per-epoch breakdown entry.

#### 2.6 Deterministic HTTP Status Code Mapping

| HTTP Status | Condition |
|---|---|
| `200 OK` | Lease issued, rollout verified & quarantined, credits/epochs/proof returned, or epoch sealed. |
| `204 No Content` | No eligible unverified/unexhausted tasks remain for `(org_id, contributor_id)` in the active epoch. |
| `400 Bad Request` | Malformed JSON, invalid address (including zero address), out-of-range field length, or invalid domain. |
| `401 Unauthorized` | Missing/invalid contributor credentials, `ML-DSA-65` verification failure, or `node_id` key-binding mismatch. |
| `403 Forbidden` | Cross-contributor lease access, non-SuperAdmin seal call, or TOFU `rlvr_node_keys` mismatch. |
| `404 Not Found` | Unknown `lease_id`, unknown `epoch_id`, or recipient absent from sealed epoch Merkle tree. |
| `409 Conflict` | Lease already consumed, duplicate verified task in epoch, rejected-attempt grinding cap reached (`2`), open epoch proof request, or empty epoch seal. |
| `410 Gone` | Lease TTL (`15m`) expired prior to submission. |
| `412 Precondition Failed` | `POST /v1/rlvr/epochs/seal` attempted while `RLVR_SETTLEMENT_CONTRACT` is still the placeholder address. |
| `413 Payload Too Large` | Request body exceeds `256 KiB` pre-decode limit. |
| `422 Unprocessable Entity` | `model_sha` mismatch against lease `pinned_model_sha`, or deterministic answer/witness verification failed. |
| `429 Too Many Requests` | Per-`(org_id, contributor_id)` rate limit (`30/min`), concurrent lease cap (`4`), or distinct node cap (`16`) exceeded. |

### 3. Anti-Sybil, Anti-DoS, and Sandboxed Worker Guarantees

#### 3.1 Server-Side `StakeOracle` and Concave Stake-for-SI Multiplier

Contributors MUST NOT be able to self-report stake balances to inflate PoAI rewards:

- Any caller-supplied `stake_amount` field in `SubmitRolloutIn` MUST be ignored for credit calculation.
- The broker MUST query a server-side `StakeOracle.EffectiveStake(ctx, contributor_id, org_id, recipient_address)`.
- The fail-safe default implementation MUST be `ZeroStakeOracle`, returning `0.0` (`multiplier = 1.0x`) until wired to verified on-chain staking snapshots.
- Effective stake is clamped to `[0, MAX_STAKE]` where `MAX_STAKE = 100,000.0` (treating `NaN`, `±Inf`, and negative values as `0.0`).
- The concave Stake-for-SI reward multiplier is:

```text
multiplier = 1.0 + 0.25 * ln(1 + min(stake, 100000))
```

At `stake = 0`, `multiplier = 1.000000x`. At `stake >= 100,000`, `multiplier` saturates at `1 + 0.25 * ln(100,001) ≈ 3.878232x`, ensuring whale holdings cannot dominate fair-mined issuance. To prevent floating-point drift across wei totals, `multiplier` MUST be quantized to `1e-6` precision (`mult_micro = round(multiplier * 1_000_000)`) and applied via arbitrary-precision integer arithmetic (`reward_wei = floor(base_wei * mult_micro / 1_000_000)`), with default `base_wei = 1,000,000 micro-AI = 1e18 wei` (`1.0 AI`).

#### 3.2 Per-`(org_id, contributor_id)` Anti-Sybil and Grinding Caps

All quotas and deduplication constraints MUST be keyed by authenticated `(org_id, contributor_id)` — NEVER by caller-supplied `node_id` — so spinning up new ML-DSA-65 keypairs yields zero additional quota:

| Control | Default Bound | Enforcement Key |
|---|---|---|
| Concurrent active leases | `4` (`DefaultMaxConcurrentLeasesPerContributor`) | `(org_id, contributor_id)` |
| Sliding lease rate limit | `30` requests / `60s` (`maxRateBuckets = 65,536`) | `(org_id, contributor_id)` |
| Distinct registered/active nodes | `16` (`DefaultMaxNodesPerContributor`) | `(org_id, contributor_id)` across `rlvr_node_keys UNION active rlvr_leases` |
| Lease TTL | `15 minutes` (`900s`) | `lease_id` |
| Verified rollouts per task per epoch | `1` (`UNIQUE(epoch_id, task_id, contributor_id, org_id)`) | `(epoch_id, task_id, org_id, contributor_id)` |
| Rejected attempts per task per epoch | `2` (`DefaultMaxRejectedAttemptsPerTask`) | `(epoch_id, task_id, org_id, contributor_id)` |

Once a contributor accumulates `2` rejected submissions on `(epoch_id, task_id)`, further leases and submissions for that task in that epoch MUST fail closed (`409 Conflict` / excluded from lease selection), neutralizing ground-truth brute-force grinding.

#### 3.3 Strict ASCII Decimal Numeric Verifier and JSON DoS Bounds

To prevent CPU and memory exhaustion attacks via giant rational exponents (e.g., `1e100000000` or Go `big.Rat` binary-exponent literals `0x1p100000000`), `isSafeNumericLiteral(s)` MUST run before any call to `big.Rat.SetString` or `ParseFloat`:

1. `1 <= len(s) <= 64` (`maxNumericLiteralLen = 64`).
2. Every byte MUST belong strictly to the ASCII decimal set `[0-9+\-./eE]`. Hexadecimal prefixes (`0x`/`0X`), binary exponent markers (`p`/`P`), whitespace, and non-ASCII characters MUST be rejected.
3. At most one `/` fraction separator is allowed; if present, numerator and denominator MUST each be `1..=32` bytes and MUST NOT contain `e` or `E`.
4. If `e` or `E` is present, the exponent substring MUST be `1..=5` bytes and parse as a base-10 integer strictly within `[-308, 308]` (`maxScientificExp = 308`).
5. For `canonical_json` tasks, JSON parsing MUST reject trailing tokens, enforce `maxJSONDepth = 32` and `maxJSONNodes = 4096`, and validate every `json.Number` with `isSafeNumericLiteral`.

#### 3.4 Sandboxed Community Worker Guarantees (`hanzod public-rlvr`)

The community worker (`hanzoai/node`, `daemon/src/public_rlvr/mod.rs`, invoked as `hanzod public-rlvr`) MUST enforce six defense-in-depth host invariants on startup and before every lease cycle:

1. **Symlink-Safe FD-Verified Bounded I/O:** Policy (`~/.hanzo/contribute/policy.json`, cap `256 KiB`) and ML-DSA-65 seed files (cap `256 B`) MUST be opened with `O_NOFOLLOW | O_NONBLOCK` and verified via file-descriptor `fstat` to be regular files before reading any bytes or touching key material, defeating symlink and FIFO blocking attacks.
2. **Hard ML-DSA-65 Policy Gate:** Before every lease, the worker MUST re-verify that:
   - `policy.enabled == true`,
   - `policy.consent_granted == Some(true)`,
   - `policy.share_scope == "network"` (case-insensitive trimmed),
   - the FIPS 204 `ML-DSA-65` policy signature verifies unconditionally,
   - `policy.public_key_b64` decodes to `1,952` bytes and matches the local keypair's public key using **full 1952-byte constant-time equality** (`subtle::ConstantTimeEq`), and `policy.node_id == keypair.node_id()`,
   - resource bounds are valid (`max_gpu_percent in 1..=100` defaulting to `5`, `max_cpu_cores >= 1`, `max_memory_gb >= 1`, `hours_per_day in (0, 24]`), and
   - `execution_classes` contains zero forbidden classes (`shell`, `exec`, `command`, `cmd`, `bash`, `sh`, `host`, `root`, `zt`, `zt_tunnel`, `ssh`, `docker`, `privileged`, `blind_holdout`).
3. **Strict Lease and Prompt Sanitization:** The worker MUST reject any lease carrying shell/exec, filesystem-path, or ZT/tunnel/callback directive keys, prompts `> 64 KiB`, or forbidden URI markers (`file://`, `zt://`, `zap://`, `ssh://`, `.hanzo.zt`).
4. **Loopback-Only Local Inference & DNS-Rebinding SSRF Guards:**
   - Control-plane HTTP calls (`api_base`, default `https://api.hanzo.ai`) MUST require HTTPS, reject non-empty path prefixes, `%`-encoding, `.local`/`.zt` suffixes, disable HTTP `3xx` redirects, cap responses to `256 KiB`, and resolve addresses through a custom DNS-rebinding-safe `ureq::Resolver` rejecting loopback, RFC 1918, link-local, CGNAT (`100.64.0.0/10`), ULA, and all non-publicly-routable IPs at socket connect time.
   - Local inference calls (`engine_url`) MUST target ONLY a loopback `hanzo-engine` `/v1/chat/completions` endpoint enforced by a loopback-only custom `ureq::Resolver`, forward ZERO cloud bearer tokens (`HANZO_RLVR_TOKEN` / `HANZO_API_KEY`), clamp `max_tokens` to `1..=16,384` (default `4,096`), bound responses to `1 MiB`, and clamp timeout (`120s` default, `600s` ceiling) to remaining daily budget.
5. **Monotonic `0600` Daily Budget Tracker:** Elapsed compute time MUST be persisted atomically per UTC day with mode `0600`. Leasing MUST halt whenever remaining daily budget drops below `5.0s` (`MIN_VIABLE_BUDGET_SECS`).
6. **Runtime `ResourceGate` (`HostResourceGate`):** Sampled before every lease; inspects non-blocking exclusive `flock(LOCK_EX | LOCK_NB)` on `~/.hanzo/research/controller/gpu.lock` and live GPU utilization (`nvidia-smi`), backing off whenever the host is non-idle, a local GPU lock is held, or GPU utilization exceeds `policy.max_gpu_percent` (default `5%`). Empty queues (`204 No Content`) and transient errors use jittered exponential backoff (`2s` base -> `60s` max).

### 4. On-Chain PoAI Merkle Settlement (`PoAIMerkleDistributorV1.sol`)

#### 4.1 Complementary Role Alongside HIP-1482 `PoAISettlementV1.sol`

Hanzo Mainnet (`chainId 36963`) uses two non-overlapping, complementary PoAI settlement contracts sharing the constitutional `900B AI` Fair-Mined Public PoAI Pool ([HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)):

- **`PoAISettlementV1.sol` ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)):** Settles per-receipt compute and inference provider claims directly via native precompiles (`0x0300...0000` `AIMiningPrecompile` ML-DSA-65/TEE verification and `0x0700...0010` `AnchorPrecompile`) with `FaultProofSlasherV1`.
- **`PoAIMerkleDistributorV1.sol` (this HIP, `hanzoai/contracts/src/poai/PoAIMerkleDistributorV1.sol`):** Settles epoch-aggregated public RLVR contributor credits and audited historical public user replays via $O(\log N)$ Keccak-256 Merkle proofs with a mandatory dispute window, zero per-rollout EVM signature overhead, and zero arbitrary admin sweep.

#### 4.2 Exact 160-Byte ABI Double-Keccak-256 Leaf Formula and Sorted-Pair Tree

Both Go (`apps/rlvr/crypto.go` `HashPoAIMerkleLeaf`) and Solidity (`PoAIMerkleDistributorV1.computeLeaf`) MUST compute every leaf identically:

```solidity
bytes32 leaf = keccak256(
    bytes.concat(
        keccak256(abi.encode(block.chainid, address(this), epochId, recipient, amountWei))
    )
);
```

Exact 160-byte inner ABI preimage layout (five 32-byte big-endian words):

| Byte Offset | Width | Field | Value / Encoding |
|---|---|---|---|
| `0..32` | 32 B | `uint256(block.chainid)` | Big-endian chain ID (`36963` on Hanzo Mainnet) |
| `32..64` | 32 B | `address(this)` | `12` zero bytes `\|\|` `20`-byte `PoAIMerkleDistributorV1` address |
| `64..96` | 32 B | `uint256(epochId)` | Big-endian epoch identifier (`0` for historical user replay, `>= 1` for RLVR epochs) |
| `96..128` | 32 B | `address(recipient)` | `12` zero bytes `\|\|` `20`-byte non-zero recipient EVM address |
| `128..160` | 32 B | `uint256(amountWei)` | Big-endian positive reward amount in wei (`18` decimals) |

Normative tree construction rules:

1. **Double-Hash Second-Preimage Protection:** Because `h1 = keccak256(preimage160)` is `32` bytes and `leaf = keccak256(h1)` hashes `32` bytes, leaf preimages are length-disjoint from 64-byte internal node preimages, defeating second-preimage forgery.
2. **Deterministic Leaf Ordering:** Unique non-zero recipients with `amountWei > 0` MUST be aggregated per recipient and sorted strictly ascending by lowercase `0x` address before hashing. Duplicate recipient addresses in one epoch MUST be rejected.
3. **OpenZeppelin Sorted-Pair Internal Nodes:** Every internal node MUST hash sorted children: `node = (a < b) ? keccak256(a || b) : keccak256(b || a)`, matching `MerkleProof.verifyCalldata(proof, merkleRoot, leaf)`.
4. **Odd-Node Promotion:** Any trailing unpaired node at an odd level MUST be promoted unchanged to the parent level (zero duplicate-leaf tail padding).

#### 4.3 Epoch Lifecycle, 24-Hour Dispute Window, and Zero-Sweep Solvency

`PoAIMerkleDistributorV1` enforces the following immutable and governance-bounded invariants:

1. **Distinct Role Separation:** Deployment enforces `governance != proposer`, `proposer != guardian`, and `governance != guardian`, with zero addresses forbidden:
   - `governance`: Hanzo DAO Timelock (2-step transfer via `proposeGovernance` / `acceptGovernance`; sole authority allowed to call `unpause()`, `setDisputeWindow`, `setMaxEpochEmission`, `setProposer`, and `setGuardian`).
   - `proposer`: Authorized verifier quorum / relayer (`proposeEpoch(epochId, merkleRoot, totalAmount, scienceLedgerHash)`).
   - `guardian`: Emergency responder (`pause()` and `challengeEpoch(epochId, reason)`; CANNOT `unpause()`).
2. **Monotonic Epochs with Anti-Bricking Gap Cap:** `proposeEpoch` requires strictly increasing `epochId` (with `epochId == 0` allowed as the initial epoch), `epochId <= latestEpochId + MAX_EPOCH_GAP` (`MAX_EPOCH_GAP = 1000`, preventing `uint256.max` bricking DoS), non-zero `merkleRoot`, non-zero `scienceLedgerHash`, `0 < totalAmount <= maxEpochEmission`, and `totalAllocated + totalAmount <= TOTAL_POOL_CAP`.
3. **Mandatory Dispute Window (`24h` Default):** Every proposed epoch sets `finalizeAt = proposedAt + disputeWindow`, where `disputeWindow` defaults to `24 hours` (`86,400s`) and is governance-bounded to `[1 hours, 7 days]`.
   - Before `block.timestamp >= finalizeAt`, `claim()` reverts with `EpochNotFinalized`.
   - Before `finalizeAt`, `guardian` or `governance` MAY call `challengeEpoch(epochId, reason)` (intentionally callable even while paused) to permanently tombstone `epochId` as `EpochStatus.CANCELLED` and release `totalAmount` back to `TOTAL_POOL_CAP - totalAllocated`.
4. **Zero-Sweep Solvency and Permissionless Pull Claims:**
   - `PoAIMerkleDistributorV1` MUST NOT expose any `sweep()` or administrative withdrawal function. Once funded with native `$AI` (`REWARD_TOKEN == address(0)`, canonical for Hanzo Mainnet `36963`) or an immutable non-fee-on-transfer ERC-20 (`WAI`), funds exit exclusively through valid `claim(epochId, recipient, amount, proof)` calls.
   - `claim()` is permissionless (callable by `recipient` or any relayer, always paying strictly to `recipient`), enforces `ReentrancyGuard`, `whenNotPaused`, strict Checks-Effects-Interactions (CEI), single-claim bitmap `claimed[epochId][recipient]`, per-epoch ceiling `epochClaimed[epochId] <= ep.totalAmount`, and live pool balance solvency.

#### 4.4 Constitutional Pool Cap and Epoch 0 Historical Public User Replay

`PoAIMerkleDistributorV1` hard-codes constitutional supply constants aligned with [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md):

| Constant / Allocation | Exact Value | Pool Separation Rule |
|---|---|---|
| `POAI_POOL_CAP` | `900,000,000,000 AI` (`45%` of `2T`) | Hard ceiling on `TOTAL_POOL_CAP`; strictly Fair-Mined Public PoAI Pool only. |
| `ERA0_HALVING_CAP` | `450,000,000,000 AI` (`50%` of `900B`) | Era 0 4-year halving budget ceiling (`TOTAL_POOL_CAP` MAY be deployed at `450B` for Era 0 isolation). |
| `HISTORICAL_USER_REPLAY_WEI` (Epoch 0) | `64,353.8 AI` (`64_353_800_000_000_000_000_000` wei) | Audited historical public user PoAI replay allocation; cleanly separated from Hanzo Industries, Inc.'s `16,960.2 AI` mined provider share. |
| Hanzo Industries, Inc. Company Safe | `100,000,000,000 AI` (`5%`, `VEST_4Y`) | Separate vesting vault (`LinearVestingVaultV1`); ZERO commingling with `PoAIMerkleDistributorV1`. |
| Hanzo DAO Safe (Zoo Labs Foundation Inc. / Timelock) | `1,000,000,000,000 AI` (`50%`, `VEST_100Y`) | Separate vesting vault (`LinearVestingVaultV1`); ZERO commingling with `PoAIMerkleDistributorV1`. |

### 5. Quickstart Operator and Contributor Flow

Contributors onboard and mine verifiable RLVR rollouts in five auditable steps:

```bash
# 1. Install unified Hanzo CLI and hanzod
curl -fsSL https://hanzo.sh | sh

# 2. Authenticate contributor identity with Hanzo IAM
hanzo login

# 3. Sign and sync explicit ML-DSA-65 opt-in contribution policy (share_scope = "network")
hanzo contribute enable --zen8-beta --consent --sync

# 4. Run sandboxed public RLVR worker against pinned local loopback Zen 8 checkpoint
#    (requires HANZO_RLVR_TOKEN or HANZO_API_KEY in environment)
hanzod public-rlvr \
  --model-sha 8a4f2c91d7e0b53a6c19f4d8e2b7a05c3f1d8e9a4b6c2d7e5f0a1b3c4d5e6f70 \
  --wallet 0x<recipient_evm_address>
# Equivalent CLI entrypoint:
hanzo contribute mine

# 5. Inspect ML-DSA-65 attested PoAI credit balance and sealed epoch Merkle proof
hanzo contribute credits --proof
```

Operational notes:

- `hanzod public-rlvr` supports `--once`, `--domain <math|code|tool|reasoning>`, `--model-id <id>`, `--wallet <0x...>`, `--api-base <https://...>`, `--engine-url <http://127.0.0.1:...>`, `--policy <path>`, `--key <path>`, and `--max-tokens <1..=16384>`.
- Once an epoch is sealed via `POST /v1/rlvr/epochs/seal`, proposed on Hanzo Mainnet (`36963`) via `PoAIMerkleDistributorV1.proposeEpoch(...)`, and passes its 24-hour dispute window without challenge, any contributor (or relayer) submits the proof returned by `GET /v1/rlvr/epochs/:id/proof` to `PoAIMerkleDistributorV1.claim(epochId, recipient, amountWei, proof)`.

### 6. Conformance and Verification Matrix

An implementation is conformant with HIP-1511 when all six cross-boundary verification gates pass:

1. **Wire Parity (`apps/rlvr` <-> `hanzod public-rlvr`):** Go and Rust produce byte-identical `hanzo-rlvr-submit-v2` 9-line preimages, `verifier_witness` SHA-256 commitments, `node_id` derivations, and `ML-DSA-65` signatures verified reciprocally across implementations.
2. **Merkle Parity (`apps/rlvr` <-> `PoAIMerkleDistributorV1.sol`):** Go `BuildMerkleTree` leaf hashes, sorted-pair internal nodes, odd-node promotions, and inclusion proofs verify with zero discrepancies against `PoAIMerkleDistributorV1.computeLeaf` and `claim()` in Foundry tests.
3. **Zero-Poisoning Invariant:** Every accepted rollout persists `promotion_state = "quarantined_for_gate"`, `auto_merge_enabled = false`, and deterministic HMAC-SHA256 `spot_check_seed`; no endpoint mutates model weights.
4. **Anti-Sybil & Anti-DoS Suite:** Adversarial tests verify per-`(org_id, contributor_id)` caps (`4` concurrent, `30/min`, `16` nodes, `2` rejected attempts/task), `ZeroStakeOracle` ignoring self-reported `stake_amount`, TOFU `rlvr_node_keys` rejection on key swap, `256 KiB` pre-decode rejection, and `isSafeNumericLiteral` blocking `1e100000000` and `0x1p100000000` exponent bombs.
5. **Host Sandbox Suite (`hanzod public-rlvr`):** Adversarial tests verify symlink/`O_NOFOLLOW` rejection, `1952`-byte constant-time pubkey mismatch rejection, `share_scope != "network"` rejection, DNS-rebinding/RFC1918/redirect SSRF rejection, loopback-only engine enforcement with zero credential forwarding, `0600` daily budget exhaustion, and `ResourceGate` pause on GPU lock or utilization above `max_gpu_percent`.
6. **Settlement Solvency & Dispute Suite (`PoAIMerkleDistributorV1.t.sol`):** Foundry unit and fuzz tests verify Epoch 0 (`64,353.8 AI`) replay, 24h dispute window enforcement, `challengeEpoch` cancellation + cap release while paused, `MAX_EPOCH_GAP` anti-bricking, zero-sweep absence, single-claim bitmap, and `POAI_POOL_CAP = 900B AI` / `ERA0_HALVING_CAP = 450B AI` ceilings.

## Rationale

- **Dedicated Companion HIP (`HIP-1511`) over Expanding `HIP-1482`:** [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) specifies Quasar infrastructure HA, dataservice failover contracts, O11y inference compute receipts (`hanzo-receipt-v1`), and precompile-backed `PoAISettlementV1.sol`. Public RLVR mining introduces an independent zero-trust task broker (`/v1/rlvr`), a sandboxed community daemon mode (`hanzod public-rlvr`), a distinct `hanzo-rlvr-submit-v2` rollout signature format, and a dispute-windowed Merkle distributor (`PoAIMerkleDistributorV1.sol`). Isolating these contracts in `HIP-1511` keeps both specifications cohesive and independently auditable.
- **Double-Keccak-256 Leaves over Single-Hash Packed Leaves:** Wrapping `abi.encode(...)` in two Keccak-256 rounds guarantees 32-byte leaf preimages can never collide with 64-byte sorted-pair internal nodes while binding `block.chainid` and `address(this)` to eliminate cross-chain and cross-deployment replay.
- **Fail-Closed `ZeroStakeOracle` Default:** Returning `1.0x` until on-chain stake snapshots are cryptographically verified prevents early Sybil amplification without blocking safe public rollout of RLVR mining.

## Security Considerations

| Threat Vector | Normative Mitigation |
|---|---|
| Model backdoor / poisoning via untrusted rollouts | Pull-only verifiable tasks, deterministic server grading, 10% HMAC-SHA256 logprob spot-checks, immutable `quarantined_for_gate` storage, zero auto-merge, offline D+1 BF16 distillation + independent `12/12` `hanzo-gate` ([HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)). |
| Arbitrary command execution on contributor host | Pull-only JSON prompt schema rejecting unknown fields and shell/path/ZT directive keys; loopback-only `/v1/chat/completions` inference; `O_NOFOLLOW \| O_NONBLOCK` FD-verified policy reads. |
| SSRF / DNS rebinding from malicious API endpoint | HTTPS-only `api_base`, disabled `3xx` redirects, custom connect-time `ureq::Resolver` blocking private/loopback/link-local/CGNAT/ULA ranges; separate loopback-only resolver for local engine. |
| Sybil farming & ground-truth grinding | Quotas keyed strictly by `(org_id, contributor_id)` (`4` concurrent, `30/min`, `16` nodes, `1` verified/task/epoch, `2` rejected/task/epoch); server-side `StakeOracle` ignoring caller `stake_amount`; concave multiplier cap `<= 3.88x`. |
| 64-bit `node_id` prefix collision / key swap | Full `1952`-byte constant-time pubkey check in worker policy gate + 256-bit `public_key_sha256` TOFU pinning in Cloud `rlvr_node_keys`. |
| Numeric parser CPU/OOM DoS | `256 KiB` pre-decode body cap + `isSafeNumericLiteral` (`len <= 64`, strict ASCII decimal `[0-9+\-./eE]`, `exp in [-308, 308]`, rejecting `p`/`P` hex floats) + JSON depth (`32`) and node (`4096`) caps. |
| Fraudulent Merkle epoch root or admin rug-pull | 24-hour dispute window (`[1h, 7d]`) with `guardian`/`governance` `challengeEpoch()` even while paused, distinct `governance`/`proposer`/`guardian` roles, `MAX_EPOCH_GAP = 1000`, and zero `sweep()` function. |
| Cross-chain / cross-contract Merkle replay | 160-byte ABI leaf preimage binds `block.chainid` (`36963`) and `address(this)` inside double-Keccak-256 hash; permanent per-`(epochId, recipient)` claim bitmap. |

## Backwards Compatibility

HIP-1511 is strictly additive:

- It introduces an isolated `/v1/rlvr` API namespace in `hanzoai/cloud`, a new `hanzod public-rlvr` worker mode in `hanzoai/node`, and a companion `PoAIMerkleDistributorV1.sol` settlement contract in `hanzoai/contracts`.
- Existing [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) `hanzo-receipt-v1` inference receipts and `PoAISettlementV1.sol` precompile settlement remain unchanged.
- All fair-mined emissions across both `PoAISettlementV1.sol` and `PoAIMerkleDistributorV1.sol` share the single constitutional `900B AI` Fair-Mined Public PoAI Pool (`450B` Era 0) defined in [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md).

## Reference Implementation

- **Cloud RLVR Broker & Verifier (Go):** `git@git.zt:hanzoai/cloud` (`apps/rlvr/rlvr.go`, `apps/rlvr/types.go`, `apps/rlvr/crypto.go`, `apps/rlvr/verifier.go`, `apps/rlvr/store.go`, `apps/rlvr/rlvr_test.go`; commit `5cf61ecd`)
- **Sandboxed Community Worker (Rust):** `git@git.zt:hanzoai/node` (`daemon/src/public_rlvr/mod.rs`, `daemon/src/public_rlvr/tests.rs`; commit `ca79db668`)
- **On-Chain Merkle Distributor (Solidity / Foundry):** `git@git.zt:hanzoai/contracts` (`src/poai/PoAIMerkleDistributorV1.sol`, `script/DeployPoAIMerkleDistributorV1.s.sol`, `test/PoAIMerkleDistributorV1.t.sol`; commit `1029f8c6`)

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin - Hanzo Network's Native Currency (`2T` cap, `900B` PoAI pool, `450B` Era 0, two-Safe custody)
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`), Science & Engineering Index (`SEI v1.0`), and `hanzo-gate` Scientific Integrity Standard
- [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) — Cross-Chain Proof-of-AI Emission and A-Chain Attestation
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts (`PoAISettlementV1.sol`)
- [HIP-1503](./hip-1503-rsi-banks-infinite-daos-and-foundation-stewardship.md) — RSI Banks, Infinite Community DAOs, and Zoo Labs Foundation Inc. Perpetual Public-Goods Stewardship
- [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) — Autonomous Compute Network Architecture and Qualification Matrix
- [HIP-1508](./hip-1508-editorial-publication-gate-science-fleet-and-native-latex-cms.md) — Editorial Publication Gate, Autonomous Science Fleet Attribution, and Native LaTeX/arXiv/CMS Publishing Standard

## Copyright

Copyright and related rights waived via CC0 1.0 Universal (CC0 1.0).
