---
hip: 1452
title: Hanzo Approvals — Application Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2026-11-28
requires: HIP-1418
---

# HIP-1452: Hanzo Approvals — Application Standard

## Abstract

Hanzo Approvals is the Hanzo AI application for Human approval inbox, policy evidence, expiration and idempotent decision receipts; authority stays in Policy. This draft defines the application experience, not a second backend capability or a claim of production availability.

## Motivation

Users and agents need a durable, typed, portable way to perform this workload rather than a disconnected website or a simulated demo.

## Specification

### 1. Product boundary

The app MUST support Human approval inbox, policy evidence, expiration and idempotent decision receipts; authority stays in Policy. Its candidate source foundations are [hanzoai/tasks](https://factory.hanzo.ai/hanzoai/tasks), [hanzoai/engine](https://factory.hanzo.ai/hanzoai/engine). Repository-level license indications: MIT; MIT. The implementation MUST pin reviewed source revisions and audit dependencies, assets and model licenses; unknown or nonpermissive components MUST NOT be silently incorporated. Source mappings are proposed, not a fork receipt.

### 2. Application and command contract

The application MUST expose typed, permission-checked, versioned operations for request approval; resolve approval; expire request. Operations are conceptual command names, not new REST paths. Reuse existing capability APIs and data ownership under HIP-0139; record durable object identifiers and revisions, validate inputs and provide typed errors. Mutations MUST be idempotent where retried and preserve audit evidence; support undo where reversible. GUI, CLI, MCP and agents invoke the same operation semantics. Long-running work uses Tasks (HIP-1062) and composable Flow (HIP-1064) with cancellation and progress. Never require an agent to emulate mouse input for a supported command.

### 3. Execution and data

Use the universal shell and Mods (HIP-0528), design system (HIP-0504), generative UI (HIP-1415), and runtime profiles (HIP-1414). Use existing Base/Space and VFS for authoritative records and files, and IAM for user/org/project scope. Prefer portable Rust/WASM engines where useful; use existing Go/TypeScript services for business authority. Browser, native, mobile and headless support MUST be individually demonstrated; unsupported features are explicit. Local/offline features MUST make synchronization conflicts visible and never silently discard data. Shared creative/audio engines (HIP-1406 and HIP-1413) apply only where relevant. External calls, spending, publishing and sensitive actions require the existing policy and consent gates.

### 4. Acceptance gates

- Retry cannot double-approve; approver cannot exceed underlying authority.
- A user completes the primary workflow from a real launch target, then reopens persisted state after restart.
- An authorized agent completes the same workflow through typed operations; a foreign-tenant or insufficient-scope caller is denied.
- Errors, cancellation and retry are exercised with durable evidence, not simulated success.
- Release receipt records source commit, artifact digest, dependency and license audit, target support, test results, and user-facing limitations per HIP-1418.

### 5. Implementation alignment

- **Single authoritative approval store (`apps/auto`):** All approval records, Unified Inbox cards, and durable post-decision continuations MUST persist in one authoritative store in `apps/auto` across `automations_approvals`, `automations_inbox_cards`, and `automations_task_continuations`. Domain services MUST NOT introduce parallel approval tables or shadow decision stores.
- **Canonical `/v1/auto/inbox` and `/v1/inbox/*` projection:** `/v1/auto/inbox` is the canonical write/read contract for typed `read`, `todo`, and `decision` cards with deterministic `Idempotency-Key` deduplication. `/v1/inbox/*` provides the unified triage projection (filters, unread/pending counts, snooze, resolve, and idempotent decision delegation) over the same authoritative `apps/auto` store per HIP-0119 and HIP-0128.
- **Scoped non-wildcard decision allowlist:** Every `decision` card MUST carry an explicit, non-wildcard `scope` from a closed allowlist, a `policy_version`, and a canonical SHA-256 `params_digest` binding exact target parameters and ACL-checked recipients/workspaces:
  - `factory.build.sandbox` — scoped sandbox Factory builds (invokes the Factory build executor only for this scope).
  - `mail.send` — policy-gated outbound email delivery from `/v1/mail/*` (HIP-1430).
  - `markets.packet.publish_external` — scoped external distribution of immutable research packets from `/v1/markets/*`.
  For non-Factory scopes (`mail.send`, `markets.packet.publish_external`), approval records the signed receipt `read` card and marks the durable continuation `dispatched` so the owning service executes once-only against the signed receipt without invoking the Factory build executor.
- **Edit-creates-new-revision invariant:** Editing an approval-gated payload MUST produce a new immutable revision with a new canonical `params_digest` and invalidate prior pending approvals. Decisions against a superseded or expired revision MUST fail closed (`409 Conflict`), and downstream execution MUST verify byte-for-byte digest agreement between the signed receipt and the immutable artifact revision.
- **Financial surface namespace boundary:** Institutional financial intelligence, deterministic valuations, and immutable research packets live exclusively under `/v1/markets/*` (emitting internal `read` + verification `todo` cards via transactional outbox and external `markets.packet.publish_external` `decision` cards to `/v1/auto/inbox`), strictly separate from `/v1/market` (on-chain read plane) and the root `finance` platform ledger (`/v1/finance`, HIP-1461).

## Security Considerations

Enforce tenant scope server-side, least-privilege grants and explicit approval for irreversible actions; do not expose secrets in agent context, exports or logs. Generated UI and plugins must not bypass authorization.

## References

HIP-1418, HIP-1430, HIP-1461, HIP-0528, HIP-0504, HIP-1414, HIP-1415, HIP-1062, HIP-1064, HIP-1337, HIP-0139, HIP-0119, HIP-0128.

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
