---
hip: 1430
title: Hanzo Mail — Application Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2026-11-28
requires: HIP-1418
---

# HIP-1430: Hanzo Mail — Application Standard

## Abstract

Hanzo Mail is the Hanzo AI application for Unified mailbox, threads, drafts, attachments and provider synchronization. This draft defines the application experience, not a second backend capability or a claim of production availability.

## Motivation

Users and agents need a durable, typed, portable way to perform this workload rather than a disconnected website or a simulated demo.

## Specification

### 1. Product boundary

The app MUST support Unified mailbox, threads, drafts, attachments and provider synchronization. Its candidate source foundations are [hanzoai/mail](https://factory.hanzo.ai/hanzoai/mail). Repository-level license indications: MIT. The implementation MUST pin reviewed source revisions and audit dependencies, assets and model licenses; unknown or nonpermissive components MUST NOT be silently incorporated. Source mappings are proposed, not a fork receipt.

### 2. Application and command contract

The application MUST expose typed, permission-checked, versioned operations for sync mailbox; save draft; send approved message. Operations are conceptual command names, not new REST paths. Reuse existing capability APIs and data ownership under HIP-0139; record durable object identifiers and revisions, validate inputs and provide typed errors. Mutations MUST be idempotent where retried and preserve audit evidence; support undo where reversible. GUI, CLI, MCP and agents invoke the same operation semantics. Long-running work uses Tasks (HIP-1062) and composable Flow (HIP-1064) with cancellation and progress. Never require an agent to emulate mouse input for a supported command.

### 3. Execution and data

Use the universal shell and Mods (HIP-0528), design system (HIP-0504), generative UI (HIP-1415), and runtime profiles (HIP-1414). Use existing Base/Space and VFS for authoritative records and files, and IAM for user/org/project scope. Prefer portable Rust/WASM engines where useful; use existing Go/TypeScript services for business authority. Browser, native, mobile and headless support MUST be individually demonstrated; unsupported features are explicit. Local/offline features MUST make synchronization conflicts visible and never silently discard data. Shared creative/audio engines (HIP-1406 and HIP-1413) apply only where relevant. External calls, spending, publishing and sensitive actions require the existing policy and consent gates.

### 4. Acceptance gates

- Retry cannot send the same message twice; account revocation stops access.
- A user completes the primary workflow from a real launch target, then reopens persisted state after restart.
- An authorized agent completes the same workflow through typed operations; a foreign-tenant or insufficient-scope caller is denied.
- Errors, cancellation and retry are exercised with durable evidence, not simulated success.
- Release receipt records source commit, artifact digest, dependency and license audit, target support, test results, and user-facing limitations per HIP-1418.

### 5. Implementation alignment

- **Canonical `/v1/mail/*` namespace:** First-party mail operations mount under `/v1/mail/*` per HIP-0119 and HIP-0128 (accounts, mailboxes, agent addresses, threads, drafts, idempotent message send, attachments, and HMAC-SHA256 verified Mox webhooks). Commercial relay fallback domains (default `send.hanzo.ai`) MUST remain distinct from sovereign `mail.hanzo.ai` MX/DKIM/SPF records.
- **Single authoritative approval store (`apps/auto`):** Policy-gated outbound mail (`outbound_policy = require_approval`, including finance agent presets) MUST NOT maintain a second approval database. It MUST emit a scoped `decision` card to the single authoritative approval store in `apps/auto` (`automations_approvals`, `automations_inbox_cards`, `automations_task_continuations`) served at `/v1/auto/inbox` and projected via `/v1/inbox/*` (HIP-1452), using the explicit non-wildcard scope `mail.send`, `policy_version`, and canonical `params_digest`.
- **Edit-creates-new-revision invariant:** Editing an approval-gated draft or message payload MUST create a new immutable revision with a new canonical `params_digest` and invalidate pending approvals on the superseded revision. A signed `mail.send` approval receipt authorizes only the exact approved revision digest and MUST NOT authorize mutated recipients, body, or attachments.
- **Credentials, revocation, and idempotency:** Per-org mail storage (`mail.db`) MUST persist KMS path references (`credential_kms_ref`) only, never raw secrets. Account revocation (`DELETE /v1/mail/accounts/{id}`) MUST record `revoked_at` and fail closed (`403`) on all subsequent reads and sends. Outbound sends MUST enforce `Idempotency-Key` replay safety and RFC 3834 loop-prevention headers (`Auto-Submitted`, `X-Hanzo-Agent-Ref`).

## Security Considerations

Enforce tenant scope server-side, least-privilege grants and explicit approval for irreversible actions; do not expose secrets in agent context, exports or logs. Generated UI and plugins must not bypass authorization.

## References

HIP-1418, HIP-1452, HIP-0528, HIP-0504, HIP-1414, HIP-1415, HIP-1062, HIP-1064, HIP-1337, HIP-0139, HIP-0119, HIP-0128.

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
