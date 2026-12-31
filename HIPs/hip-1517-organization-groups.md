---
hip: 1517
title: "Organization Groups: Hierarchical Multi-Org Billing, Identity, and Namespace Governance"
author: "Hanzo AI"
type: Standards Track
category: Governance
status: Draft
created: 2026-12-31
requires: HIP-0026, HIP-0118, HIP-0119, HIP-0519, HIP-0521, HIP-1045, HIP-1232, HIP-1482, HIP-1515
---

# HIP-1517: Organization Groups: Hierarchical Multi-Org Billing, Identity, and Namespace Governance

## Abstract

This specification defines **Organization Groups** as a unified, tenant-agnostic **nested Org tree** (`Group → ... → Org → Project`) extending [HIP-0521](./hip-0521-org-hierarchy.md). Rather than introducing a disconnected parallel entity, a **Group is 1:1 an Org** marked `kind: "group"` with `allows_repos: false` — carrying first-class IAM identity, members, SSO/OIDC configuration, post-quantum SSH CA policy, billing account, payment method, shared credit pool, and consolidated invoicing while remaining strictly a **non-repo coordinate** in Hanzo Factory.

Any Org MAY declare a single `parent_org` (bounded to `max_depth = 8`, strictly acyclic), enabling arbitrary multi-level groupings for holding companies, subsidiaries, departments, research labs, and autonomous agent fleets alongside independent single-org tenants (`parent_org == ""`). Billing accounts, payment methods, and credit pools inherit downward from the nearest configured ancestor; optional `monthly_cap_cents` guardrails apply at any tree level; FIPS 204 `ML-DSA-65` `hanzo.receipt/v1` envelopes continue to meter exact-once at the originating `org_id`; and sibling/descendant orgs preserve strict runtime tenant isolation with dual-authority attachment and zero implicit code-write or secret-read escalation.

## Motivation

Multi-brand holdings, enterprises with multiple subsidiaries or departments, research organizations, and autonomous agent fleets routinely operate dozens of isolated operational orgs that need unified payment, shared credit pools, consolidated invoicing, consistent SSO/OIDC and PQ SSH CA policy, and cross-org activity rollups.

Without an explicit non-repo Group coordinate and typed bounded Org tree:

1. **Billing and Credit Fragmentation:** Operational orgs duplicate payment methods and invoices, or lose per-department and per-agent-effort spend caps when flattened into a single tenant.
2. **Namespace Ambiguity in Hanzo Factory:** Umbrella slugs (such as `hanzo`, `lux`, or `zoo`) risk accidental repository creation or direct pushes instead of routing code exclusively into concrete workspace orgs.
3. **Unilateral Tenancy Capture or Over-Broad Privilege:** Ad-hoc grouping models either allow one-sided org attachment or conflate parent billing/audit visibility with code-write and secret-read authority inside descendant orgs.

Representing every Group 1:1 as a non-repo Org (`kind: "group"`, `allows_repos: false`) inside a bounded, dual-authorized `parent_org` tree solves all three problems with one identity model, zero breaking changes for standalone orgs, and `O(depth)` enforcement.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Unified 1:1 Group ↔ Org Model and Node Kinds

Every Group is a first-class Org record in IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md), [HIP-1045](./hip-1045-orgs.md)) with its own unique `slug`, member roster, SSO/OIDC settings, PQ SSH CA policy, and optional billing account. Nodes are discriminated by `kind` and `allows_repos`:

| `kind` | `allows_repos` | Role & Semantics | Illustrative Slugs |
| :--- | :---: | :--- | :--- |
| **`group`** | `false` | Umbrella, holding, brand, department, or lab coordinate. Unifies billing, payment, shared credit pool, consolidated invoicing, identity/SSH CA policy, and subtree rollups. **MUST NOT** directly host repositories, CI runner pools, or runtime workloads. | `hanzo`, `lux`, `zoo`, `hanzo-research`, customer enterprise roots |
| **`org`** | `true` | Concrete operational tenant and Hanzo Factory namespace. Owns repositories, projects, teams, CI runners, deployments, API keys, and runtime tenant ACLs. | `hanzoai`, `hanzo-inc`, `zenlm`, `luxdao`, `lux-cpp`, `lux-private`, `zooai`, `zen-rlvr-agents` |
| **`mirror`** | `true` (read-only) | Backwards-compatibility read-only mirror org registered under the same Group as its canonical source `org`. Direct writes and pushes MUST be rejected. | `luxfi` (read-only mirror from `luxdao` on Hanzo Factory) |

**Project / Repo / Team:** Sub-resources inside each `kind: "org"` node remain unchanged ([HIP-1045](./hip-1045-orgs.md), [HIP-1232](./hip-1232-git-repository-hosting.md)).

Canonical node metadata fields:

```text
OrgNode {
    org_id            : string    // immutable slug (unique across all kinds)
    kind              : "group" | "org" | "mirror"
    allows_repos      : bool      // MUST be false iff kind == "group"
    parent_org        : string    // optional parent org_id; "" = independent root
    mirror_source_org : string    // REQUIRED iff kind == "mirror"; MUST share root group
    billing_policy    : BillingPolicy?
    monthly_cap_cents : uint64?   // optional spend guardrail at this node
}
```

### §2 Bounded Nested Tree Invariants (`parent_org`)

Any Org MAY reference at most one parent via `parent_org` (`""` denotes an independent root org, preserving 100% backwards compatibility for standalone self-billed tenants). Arbitrary multi-level groupings are supported for enterprises, departments, research labs, and autonomous agent fleets:

```text
hanzo (kind: group, root, depth: 0)
├── hanzoai (kind: org, depth: 1)
├── hanzo-inc (kind: org, depth: 1)
└── hanzo-research (kind: group, department, depth: 1)
    └── zenlm (kind: org, depth: 2)
        └── zen-rlvr-agents (kind: org, agent effort sub-org, depth: 3)

lux (kind: group, root, depth: 0)
├── luxdao (kind: org, depth: 1)
├── lux-cpp (kind: org, depth: 1)
├── lux-private (kind: org, depth: 1)
└── luxfi (kind: mirror, read-only mirror from luxdao, depth: 1)
```

Implementations MUST enforce four strict tree invariants on every write and read walk:

1. **Single Parent (`<= 1`):** Each Org has at most one `parent_org`.
2. **Reserved Root (`admin`):** The reserved `admin` org ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)) MUST remain a root (`parent_org == ""`) and MUST NOT confer `SuperAdmin` privilege through ancestry ([HIP-0521](./hip-0521-org-hierarchy.md)).
3. **Strict Acyclicity:** Mutations MUST reject self-parenting (`org_id == parent_org`) and any reparenting where `org_id` appears in `ancestors(parent_org)`, returning `409 Conflict`.
4. **Bounded Nesting Depth (`max_depth = 8`):** Root nodes sit at `depth = 0`; valid nodes MUST satisfy `0 <= depth <= 8` (counting the maximum subtree depth of any moved subtree on reparent). Any mutation exceeding `max_depth = 8` MUST fail closed with `409 Conflict`, keeping all ancestor walks, payer lookups, spend-cap checks, and authorization checks strictly `O(depth)` and DoS-safe.

### §3 Security, Authority, and Factory Namespace Invariants

1. **Dual-Authority Attachment and Reparenting:** Attaching an existing Org `child` under `parent`, reparenting `child` to a new `parent`, or detaching `child` MUST require explicit authorization on **both** sides:
   - `group_owner` on the target `parent` (and source `parent` on reparent) **AND** org owner on `child`, **OR**
   - `SuperAdmin` ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)).
   Unilateral attachment by either side alone MUST be refused (`403 Forbidden`). Every attach, reparent, and detach operation MUST run atomically with cycle and `max_depth = 8` validation and emit an immutable audit record.
2. **Scoped Group Roles:** A `kind: "group"` Org defines three canonical governance roles:
   - **`group_owner`**: manages Group membership, sub-group creation, dual-authorized org attachment/detachment, SSO/OIDC and PQ SSH CA policy, and billing policy.
   - **`group_billing_admin`**: manages billing account bindings, payment methods, credit pools, `monthly_cap_cents` caps, invoices, and subtree billing summaries.
   - **`group_security_admin`**: manages Group-wide SSO/OIDC, PQ SSH CA policy constraints, audit log views, and subtree activity inspection.
3. **Strict Runtime Tenant Isolation (No Implicit Code-Write or Secret-Read):** Sibling and descendant orgs MUST retain strict runtime isolation across storage, KMS secrets, API keys, CI runners, and workloads ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md), [HIP-0521](./hip-0521-org-hierarchy.md)). Holding `group_owner`, `group_billing_admin`, or `group_security_admin` on an ancestor Group **MUST NOT** implicitly grant code-write, repository push, deployment mutation, or KMS secret-read inside sibling or descendant orgs without explicit org-level RBAC grants.
4. **Fail-Closed Non-Repo Coordinates in Hanzo Factory:** Bare `kind: "group"` slugs (`allows_repos: false`) are reserved non-repo coordinates in Hanzo Factory (`factory.Org` / `factory.Namespaces`, [HIP-1232](./hip-1232-git-repository-hosting.md)). Repository creation, smart-HTTP or SSH git pushes, package publication, and CI runner pool registration directly under `<group>/<repo>` (such as bare `hanzo/<repo>`, `lux/<repo>`, or `zoo/<repo>`) MUST fail closed (`403 Forbidden` on HTTP; pre-receive / `/v1/ssh/authorize` rejection on SSH). `kind: "mirror"` orgs MUST reject direct write/push operations and accept updates exclusively from their configured replication pipeline.

### §4 Recursive Billing, Spend Caps, and Receipt Settlement Contract

1. **Payer and Credit-Pool Inheritance:** To resolve the effective payer for an originating Org `R`, the billing engine walks upward along `R → R.parent_org → ...` (at most `max_depth = 8` hops) and selects the nearest node with an active `billing_policy` (`payer_account_id`, payment method, and shared credit pool). A child Org MAY override payer inheritance locally when permitted by its parent's `billing_policy` (`allow_child_override: true`). An independent root org (`parent_org == ""`) settles against its own billing account with zero breaking changes. The resolved payer MUST be stamped server-side from signed identity state ([HIP-0519](./hip-0519-one-identity-boundary.md)).
2. **Exact-Once Receipt Metering (`hanzo.receipt/v1`):** Metered usage and FIPS 204 `ML-DSA-65` signed `hanzo.receipt/v1` envelopes ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)) MUST continue to meter exact-once at the originating `org_id`. Each envelope carries attribution metadata (`org_id`, `parent_org`, and resolved `group_id` of the billing ancestor) so per-org settlement remains idempotent while consolidated invoices and credit-pool debits aggregate cleanly to the resolved Group payer.
3. **Hierarchical Spend Caps (`monthly_cap_cents`):** Optional `monthly_cap_cents` MAY be set on any node in the tree (root group, department group, leaf org, or autonomous agent sub-org). Before admitting billable work for `R`, enforcement checks accrued monthly spend against `monthly_cap_cents` at `R` and at every ancestor up to the root (`<= 8` hops). Exceeding any cap along the chain fails closed (`402 Payment Required`), containing runaway departments or agent fleets without exhausting sibling or parent credit pools.
4. **Recursive Subtree Rollup:** `GET /v1/billing/groups/{group}/summary` aggregates spend, credit usage, and invoices across the entire descendant subtree rooted at `{group}` and returns both the consolidated Group total and a per-node breakdown containing `org_id`, `kind`, `parent_org`, `depth`, `monthly_cap_cents`, and accrued spend.

### §5 Canonical API Surface

All endpoints MUST live exclusively under `/v1/...` on `api.hanzo.ai` ([HIP-0119](./hip-0119-hanzo-service-conventions.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)), with zero `/api/` prefixes:

| Method & Path | Authority Required | Semantics |
| :--- | :--- | :--- |
| `POST /v1/iam/groups` | Authenticated caller (or `group_owner` of `parent_org` if nested) | Create a `kind: "group"` (`allows_repos: false`) Org at root or under `parent_org`; enforces slug policy ([HIP-1045](./hip-1045-orgs.md)) and `max_depth = 8`. |
| `GET /v1/iam/groups` | Authenticated caller | List Groups visible to the caller (optional `?parent={org}` and `?tree=true` filters). |
| `GET /v1/iam/groups/{group}` | Group member (`group_owner`, `group_billing_admin`, `group_security_admin`) or `SuperAdmin` | Return Group metadata (`kind`, `allows_repos`, `parent_org`, `depth`), policies, and bounded descendant tree. |
| `POST /v1/iam/groups/{group}/orgs` | Dual authority (`group_owner` of `{group}` + org owner of target `org`) or `SuperAdmin` | Attach or reparent an existing Org (`group`, `org`, or `mirror`) under `{group}`; atomically enforces acyclicity and `max_depth = 8` (`409 Conflict` on violation). |
| `DELETE /v1/iam/groups/{group}/orgs/{org}` | Dual authority (`group_owner` of `{group}` + org owner of `{org}`) or `SuperAdmin` | Detach `{org}` from `{group}` (audited); `{org}` reverts to an independent root org or an explicitly authorized fallback parent. |
| `PUT /v1/iam/groups/{group}/billing-policy` | `group_owner` or `group_billing_admin` | Configure inheritance mode (`inherit_payer`, `allow_child_override`), shared credit pool allocation, consolidated invoicing, and policy bindings. |
| `PUT /v1/billing/groups/{group}` | `group_owner` or `group_billing_admin` | Bind or update the Group's canonical billing account, payment method, and optional `monthly_cap_cents`. |
| `GET /v1/billing/groups/{group}/summary` | `group_owner` or `group_billing_admin` | Return recursive descendant-subtree billing rollup with per-node `org_id`, `kind`, `parent_org`, `depth`, `monthly_cap_cents`, spend, and consolidated totals. |
| `GET /v1/git/activity?group={group}` | `group_owner` or `group_security_admin` | Return aggregated Hanzo Factory git/CI activity across `{group}`'s descendant subtree, filtered to caller-authorized metadata without exposing private repo contents or secrets. |

## Rationale

Making every Group 1:1 an Org (`kind: "group"`, `allows_repos: false`) inside a bounded `parent_org` tree avoids duplicating IAM principals, SSO/OIDC providers, PQ SSH CA policies, and billing accounts across two parallel object models. Enforcing `max_depth = 8` and strict acyclicity guarantees bounded `O(depth)` walks for payer inheritance, hierarchical `monthly_cap_cents` checks, and authorization without unbounded recursive fan-out. Requiring dual-authority approval for attachment and refusing implicit code-write or secret-read inheritance lets finance and security teams govern multi-org estates safely while preserving hard tenant isolation across sibling orgs and autonomous agent sub-orgs.

## Security Considerations

- **No Unilateral Org Capture:** Requiring dual-side authorization (`group_owner` of target parent AND org owner of child, or `SuperAdmin`) plus immutable audit logs prevents a malicious Group from claiming an unrelated org or diverting its billing and policy scope.
- **No Privilege Escalation via Hierarchy:** Group billing and security roles grant governance visibility and policy enforcement only; they MUST NOT bypass org-level RBAC for repository writes, deployments, or KMS secret reads. Descent from `admin` NEVER confers `SuperAdmin`.
- **DoS-Safe Tree Traversal:** Enforcing acyclicity and `max_depth = 8` on every mutation — and failing closed if any stored walk detects a cycle or depth overflow — bounds every billing, cap, and authorization check to at most 8 hops.
- **Fail-Closed Non-Repo Coordinates:** Rejecting repository creation, pushes, and runner registration on `kind: "group"` (`allows_repos: false`) and rejecting direct writes on `kind: "mirror"` closes namespace confusion and prevents accidental code placement under umbrella slugs.
- **Tamper-Evident Metered Attribution:** Retaining exact-once `ML-DSA-65` `hanzo.receipt/v1` signing at the originating `org_id` while annotating `parent_org` and `group_id` prevents cross-org billing spoofing and preserves verifiable per-org settlement audits.

## References

- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) — SuperAdmin & Tenant Isolation Model
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0519](./hip-0519-one-identity-boundary.md) — One Identity Boundary
- [HIP-0521](./hip-0521-org-hierarchy.md) — Org Hierarchy
- [HIP-1045](./hip-1045-orgs.md) — Orgs
- [HIP-1232](./hip-1232-git-repository-hosting.md) — Git — Repository Hosting
- [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) — Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts
- [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) — Hanzo Cloud Production Architecture

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
