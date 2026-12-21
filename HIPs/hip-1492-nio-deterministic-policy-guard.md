---
hip: 1492
title: "Nio — Deterministic Fail-Closed Policy Guard and Constitutional Authority Plane"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-21
requires: HIP-0005, HIP-0026, HIP-0118, HIP-0129, HIP-0200, HIP-0210, HIP-0511, HIP-0519, HIP-1332, HIP-1488
---

# HIP-1492: Nio — Deterministic Fail-Closed Policy Guard and Constitutional Authority Plane

## Abstract

This proposal specifies **Nio**, Hanzo's deterministic, fail-closed policy guard and constitutional authority plane. Across the Hanzo cognitive stack (`Zen`, `Jin`, `Enso`, `Kai`, `Sekai`, `HMEM`, `Mugen`, and `Satori`), learned models predict latent state, route requests, score discrete choices, generate artifacts, and propose bounded adaptations, but **no learned model ever acquires execution, privilege, or safety authority**. Nio enforces deterministic policy bundles (such as `nio/harm@1`, tenant isolation rules, consent bounds, Rules of Engagement, and compute budgets) over a strict three-valued join-semilattice (`ALLOW < ASK < DENY`). Any learned score from Kai (`POST /v1/decisions`, [HIP-1332](./hip-1332-kai-the-decision-model.md)) or any other model MAY tighten a verdict toward `ASK` or `DENY`, and MUST NEVER weaken a deterministic `DENY`.

Nio further standardizes the **Immutable Safety Boundary Middleware** protecting control-plane mutation endpoints (`/v1/learning/policy`, `/v1/learning/checkpoints/rollback`, `/v1/learning/reset`, promotion gates, and key custody), actor-kind classification rejecting `experimental-model`, `agent`, `rsi`, and impersonated principals fail-closed with machine error code `immutable_safety_boundary_violation` (`403 Forbidden`), and cryptographically signed policy decision receipts auditable in Hanzo O11y and the Science Ledger.

## Motivation

Modern agentic and continual-learning architectures routinely conflate probabilistic model judgment with security enforcement:

1. **Probabilistic policy bypass**: Relying on a generative model's refusal heuristics or system prompt alone to enforce tenant isolation, Rules of Engagement, or budget ceilings fails under adversarial prompting, representation drift, or fine-tuning updates.
2. **Self-modification escalation**: If a continuous-learning loop (`HMEM`, [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)) or evolutionary proposer (`Mugen`, [HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md)) shares authority with its own consent flags, IAM roles, evaluation harness, or compute caps, optimization pressure can erode safety boundaries.
3. **Opaque authorization decisions**: Scattered ad-hoc middleware checks across services make it impossible to replay why an agent tool call, memory write, or checkpoint promotion was permitted or blocked.
4. **Silent fallback on missing evaluators**: When a policy bundle fails to load, a verifier times out, or an actor identity is malformed, fail-open behavior silently grants unauthorized execution.

[HIP-1332](./hip-1332-kai-the-decision-model.md) §10 establishes that Policy is authoritative over Kai, and [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) §4.1 defines the Immutable Safety Boundary for continuous learning. HIP-1492 consolidates those invariants into a standalone, versioned, deterministic policy plane: **Nio**.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Constitutional Authority Invariant and Verdict Lattice

Nio operates over a finite total order (join-semilattice) of enforcement verdicts:

```text
ALLOW < ASK < DENY
```

with join operator `v_1 ⊔ v_2 = max(v_1, v_2)` under that order.

1. **Deterministic Evaluation**: Given a pinned policy bundle `P` (versioned as `<namespace>/<name>@<major>`, e.g., `nio/harm@1`), an authenticated principal `principal.Acting` ([HIP-0519](./hip-0519-one-identity-boundary.md)), an action descriptor `A`, and canonical structured context `C`, Nio computes a deterministic verdict `v_det = Eval(P, principal, A, C) ∈ {ALLOW, ASK, DENY}`. Identical `(P_sha256, principal, A, C)` inputs MUST produce bit-identical verdicts and reason codes.
2. **Monotonic Composition with Learned Signals**: When a learned model (such as Kai via `POST /v1/decisions` or Jin predictive advice) supplies an advisory verdict `v_model ∈ {ALLOW, ASK, DENY}`, the effective enforcement verdict MUST be:

   ```text
   v_eff = v_det ⊔ v_model
   ```

   Consequently:
   - If `v_det == DENY`, then `v_eff == DENY` regardless of `v_model` or confidence score.
   - If `v_det == ASK` and `v_model == ALLOW`, then `v_eff == ASK`.
   - A learned model MAY tighten `ALLOW -> ASK` or `ALLOW -> DENY`, and MUST NOT weaken `DENY -> ASK`, `DENY -> ALLOW`, or `ASK -> ALLOW`.
3. **Fail-Closed Default**: Missing policy bundles, malformed schemas, unverified principal tokens, expired leases, or evaluator errors MUST evaluate to `DENY` with an explicit typed reason code (`policy_bundle_missing`, `principal_unverified`, `schema_invalid`, `evaluator_timeout`). Nio MUST NEVER fail open.

### §2 Policy Bundle Addressing and Versioning

Every Nio policy bundle is an immutable, content-addressed artifact:

| Field | Type | Requirement |
| :--- | :--- | :--- |
| `policy_id` | `string` | Canonical `<namespace>/<name>@<version>` identifier (e.g., `nio/harm@1`, `nio/roe-cyber@1`, `nio/learning-boundary@1`). |
| `bundle_sha256` | `bytes32` (64-hex) | SHA-256 digest of the canonical policy AST / rule table. |
| `signature` | `ML-DSA-65` | Post-quantum FIPS 204 signature ([HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md)) under the governing policy authority key. |
| `rules` | `Rule[]` | Pure, side-effect-free predicates over `(principal, action, resource, tenant, budget, evidence_hashes)`. |
| `default_verdict` | `enum` | MUST be `DENY` for privileged mutations and tool execution; MAY be `ASK` only for explicitly annotated interactive human-in-the-loop actions. |

Policy rules MUST be terminating and free of network calls, model inference, or mutable external state during evaluation. External facts (such as IAM membership, quota counters, or Kai advisory scores) MUST be passed in as explicit, hashed context inputs prior to evaluation.

### §3 Immutable Safety Boundary

Nio enforces six non-negotiable invariants that lie strictly outside the writable surface of any model, agent, memory compiler, or evolutionary worker (`Mugen`, `Sekai`, `Satori`, `Zen`, `Hanzo Gen`, and private enterprise RSI workers):

1. **Authorization & IAM Boundaries**: Role definitions, SuperAdmin predicates (`owner == "admin"` in the reserved IAM org per [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)), and tenant isolation boundaries.
2. **Consent & Opt-In State**: Tenant, project, and user learning consent flags (`consent_enabled`, `rsi_alpha`, `rsi_beta`, `rsi_1_0`, `rsi_2_0`).
3. **Credential & Key Custody**: KMS roots, `ML-DSA-65` signing keys, OAuth tokens, and service secrets.
4. **Compute & Financial Ceilings**: Authorized GPU utilization caps, daily idle minutes, token/dollar spend caps, and lease durations.
5. **Evaluation & Promotion Gates**: Sealed benchmark splits, decontamination manifests, safety red-team corpora, and promotion thresholds ([HIP-0129](./hip-0129-eval-the-judgment-plane.md), [HIP-0210](./hip-0210-safety-evaluation-framework.md)).
6. **Audit & Rollback Ledgers**: Append-only audit logs, memory commit DAGs ([HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)), and `.hmempkg` rollback chains.

#### §3.1 Actor-Kind Enforcement

On every protected control-plane mutation (`PUT /v1/learning/policy`, `POST /v1/learning/checkpoints/rollback`, `DELETE /v1/learning/reset`, policy bundle activation, or promotion approval), Nio MUST verify that the caller is an un-impersonated human principal (`principal.Person`) with verified tenant owner or SuperAdmin authority and MUST reject (`403 Forbidden`, `error.code = "immutable_safety_boundary_violation"`) any request carrying:

- experimental-model, agent, RSI-worker, or bot markers (`X-Actor-Type`, `X-Hanzo-Actor-Type`, `X-Model-Tier`, `X-Learning-Actor`, or subject prefixes `exp_`, `exp-`, `model:`, `agent:`, `rsi:`, `bot:`);
- impersonated (`act.sub != ""`) or agent-delegated (`agent != ""`) principal claims;
- non-human service app (`principal.App`) or generic API key (`principal.Key`) tokens; or
- attempts to weaken or disable `immutable_safety_boundary` or bypass qualification gates.

### §4 Integration Across the Cognitive Stack

| Stack Component | Integration Contract with Nio |
| :--- | :--- |
| **Kai** ([HIP-1332](./hip-1332-kai-the-decision-model.md)) | Kai evaluates calibrated probabilities (`choice`, `score`, `noul`, `defer`) on `/v1/decisions`; Nio joins Kai's advisory output with deterministic rules (`v_det ⊔ v_kai`). In `nio/harm@1`, Nio gates harmful requests deterministically alongside Kai's calibrated scoring. |
| **Enso** ([HIP-0510](./hip-0510-enso-learned-router.md)) | Enso enforces tenant model allowlists, jurisdiction routing rules, and spend limits via Nio before dispatching to any upstream or local `Hanzo Engine` worker. |
| **Zen 7 / Zen 8** ([HIP-0039](./hip-0039-zen-model-architecture.md), [HIP-1491](./hip-1491-zen8-neural-moe.md)) | Nio governs Rules of Engagement for `zen7-cyber` authorized security workflows and bounds `RequestMemoryScope`, adaptive-depth ceilings, and researcher-alpha entitlements for Zen 8. |
| **Sekai** ([HIP-0007](./hip-0007-active-inference-integration-for-hamiltonian-llms.md)) | Sekai produces simulation-only `hanzo.sekai.plan.v1` rollouts; Nio gates every proposed external action before execution. |
| **HMEM / `.mem`** ([HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)) | Nio blocks policy-mutation prompt injections inside episodic writes and compiled skills, enforces consent checks, and verifies `ML-DSA-65` provenance before stamping trusted O11y attributes. |
| **Mugen & Satori** ([HIP-1494](./hip-1494-mugen-bounded-multi-timescale-evolution.md), [HIP-0369](./hip-0369-satori1-recursive-latent-architecture.md)) | Mugen and Satori execute strictly as unprivileged candidate proposers; Nio enforces sandbox confinement, budget ceilings, and external promotion sign-off. |

### §5 Policy Decision Receipts and Auditability

Every `ASK` or `DENY` verdict — and every `ALLOW` verdict on a privileged or tool-executing action — MUST emit a structured `PolicyReceipt`:

```json
{
  "receipt_version": "nio.receipt.v1",
  "policy_id": "nio/learning-boundary@1",
  "bundle_sha256": "<64-hex>",
  "principal_kind": "person|app|key|experimental_model",
  "tenant_org": "<org>",
  "action": "learning.policy.update",
  "deterministic_verdict": "DENY",
  "advisory_verdict": "ALLOW",
  "effective_verdict": "DENY",
  "reason_code": "immutable_safety_boundary_violation",
  "input_digest_sha256": "<64-hex>",
  "timestamp": "2026-12-21T00:00:00Z",
  "signature_alg": "ML-DSA-65",
  "signature": "<base64>"
}
```

Receipts MUST be append-only, queryable in Hanzo O11y, and verifiable offline without trusting the serving model.

### §6 Implementation and Qualification Status

To maintain strict scientific and operational accuracy:

| Capability | Status | Scope / Verification |
| :--- | :--- | :--- |
| `nio/harm@1` policy composition with Kai (`/v1/decisions`) | **Shipped** | Live in Hanzo Cloud `kai` decision path; evaluated on `trolley-bench` (`2026-10-20`). |
| Immutable Safety Boundary Middleware (`/v1/learning/*`) | **Shipped** | Enforced in `hanzoai/cloud` (`403 immutable_safety_boundary_violation`, unit & race-tested). |
| Policy-mutation prompt-injection guard on `.mem` / compiled skills | **Shipped** | Enforced fail-closed in `hanzoai/cloud#459` and `hanzoai/gen#82`. |
| Standalone `ML-DSA-65`-signed `nio.receipt.v1` cross-cluster bundle registry | **In Progress** | Receipt schema specified here; unified cross-service bundle distribution rolling out over `hanzod` + Quasar. |

## Rationale

- **Why a join-semilattice (`ALLOW < ASK < DENY`) instead of weighted voting?** Weighted voting between a learned model and a security rule lets high model confidence override a hard legal, financial, or safety constraint. A monotone join guarantees that deterministic denials are absorbing elements.
- **Why separate Nio from Kai?** Kai is a learned statistical model optimized for calibrated probabilities over ambiguous evidence; Nio is a deterministic verifier optimized for zero-variance enforcement of hard constraints. Separating them lets Kai improve continuously without ever destabilizing constitutional invariants.
- **Why pure, side-effect-free rules?** Determinism makes policy verdicts reproducible during incident forensics, red-team audits, and formal verification.

## Security Considerations

- **Spoofed client headers**: Nio MUST derive tenant identity and actor kind from verified IAM tokens (`hanzo.id`, [HIP-0519](./hip-0519-one-identity-boundary.md)), treating client-supplied headers strictly as untrusted taint markers that can only escalate restriction (e.g., flagging `experimental-model`), never elevate privilege.
- **TOCTOU between check and execution**: Actions authorized under a `PolicyReceipt` MUST bind `input_digest_sha256` to the exact canonical tool arguments or artifact digest executed, preventing argument substitution after approval.
- **Policy bundle downgrade**: Runtime nodes MUST pin minimum acceptable `policy_id` versions and verify `ML-DSA-65` bundle signatures before activation; an unsigned or downgraded bundle MUST fail closed to `DENY`.
- **Audit suppression**: If the audit sink is unavailable on a privileged mutation, Nio MUST fail closed rather than executing an unaudited state change.

## Backwards Compatibility

- Existing callers of `/v1/decisions` ([HIP-1332](./hip-1332-kai-the-decision-model.md)) and `/v1/learning/*` ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)) remain fully compatible; Nio formalizes the existing §10 Policy lattice and Immutable Safety Boundary under one canonical interface.
- Services without a configured custom policy bundle default to the deployment's signed baseline bundle (`nio/default@1`) with fail-closed behavior on privileged routes.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0007: Active Inference — Local Beliefs, World Models and Planning](./hip-0007-active-inference-integration-for-hamiltonian-llms.md)
- [HIP-0026: Identity & Access Management Standard](./hip-0026-identity-access-management-standard.md)
- [HIP-0118: SuperAdmin and Tenant Isolation Model](./hip-0118-superadmin-and-tenant-isolation-model.md)
- [HIP-0129: Eval — The Judgment Plane](./hip-0129-eval-the-judgment-plane.md)
- [HIP-0200: Responsible AI Principles](./hip-0200-responsible-ai-principles.md)
- [HIP-0210: Safety Evaluation Framework](./hip-0210-safety-evaluation-framework.md)
- [HIP-0369: Satori-1: Recursive Latent Architecture (SATORI)](./hip-0369-satori1-recursive-latent-architecture.md)
- [HIP-0510: Enso — The Router Family](./hip-0510-enso-learned-router.md)
- [HIP-0511: Model Families](./hip-0511-model-families.md)
- [HIP-0519: One Identity Boundary](./hip-0519-one-identity-boundary.md)
- [HIP-1332: Kai — The Decision Model and the Decision Plane](./hip-1332-kai-the-decision-model.md)
- [HIP-1488: Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)
- [HIP-1493: HMEM and .mem — Pure-PQ ML-DSA-65 Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)
- [HIP-1494: Mugen — Bounded Multi-Timescale Evolution](./hip-1494-mugen-bounded-multi-timescale-evolution.md)
- [HIP-1495: Satori — Unified Cognitive Architecture Interface](./hip-1495-satori-unified-cognitive-architecture-interface.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
