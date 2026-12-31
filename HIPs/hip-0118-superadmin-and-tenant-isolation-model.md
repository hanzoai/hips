---
hip: "0118"
title: SuperAdmin & Tenant Isolation Model
author: Hanzo AI Team
type: Standards Track
category: Security
status: Final
implementation-go: shipped
created: 2026-07-07
updated: 2026-12-30
requires: HIP-0026, HIP-0068, HIP-0111
---


# HIP-0118: SuperAdmin & Tenant Isolation Model

## Abstract

This is the one and only authorization model for the Hanzo platform. It defines a
single primitive — the **Org** (tenant) — and exactly two admin scopes over it,
which MUST NEVER be conflated:

- **Org admin** (`isAdmin`, org-scoped) — a customer administering *their own* org
  on Hanzo IAM. Self-service. Not platform-privileged. The 99% path.
- **SuperAdmin** is a separately provisioned, active person account owned by
  the reserved `admin` org (HIP-0527 §1). It alone can exercise platform scope.

**Implementation status.** Shipped across Hanzo IAM (`hanzo.id`), Gateway (`SanitizeIdentity`), Cloud (`apps/admin`, `apps/deploy`), and `/v1/cd`. All privileged surfaces verify the authenticated person under §3 (`owner == "admin"`, provision-never-promote) and distinguish the subject from the application.

Adding a SuperAdmin is **provision, never promote**: two existing SuperAdmins
authorize a *new named user in the `admin` org*. A tenant user is never moved or promoted into
`admin`. HIP-0026 defines the IAM records. HIP-0111 and HIP-0519 cover
authentication and tenant selection. This HIP governs platform authorization.

## Motivation

The estate is multi-tenant IAM-as-a-service: one IAM (Auth0/WorkOS-class) serves
every brand and every customer. Customers do not fork or run their own IAM; they get
an org and administer it themselves. In that world the dangerous question is not "is
this user an admin?" but "an admin *of what?*". Every serious multi-tenant breach is
a confusion of those two words. This HIP exists to make the answer unambiguous and
mechanical, and it is written against the specific privilege-escalation classes it
prevents:

1. **Flag-for-scope confusion.** A per-org `isAdmin` flag means "admin of my own
   org." If any platform surface gates on `isAdmin` alone, then *any* customer who is
   admin of *their own* org — which every self-service customer is — is admitted to
   the platform's cross-tenant surfaces. This is the highest-severity escalation:
   tenant admin → platform admin, reachable by design rather than by exploit. The
   remedy is to verify the subject's account (§3).

2. **Self-promotion.** If becoming a platform admin is a mutation on an existing
   tenant user (set a bit, add a role, join a group), then whoever can perform that
   mutation — or replay it, or find it under-guarded on one of N subsystems — escalates
   themselves. Provision-not-promote removes the mutation entirely: there is no bit to
   flip; SuperAdmin is a distinct account in a distinct org, created only by an existing
   SuperAdmin.

3. **Ambient dual-membership.** A single human legitimately holds *both* a brand-org
   identity (their day-to-day org-admin account) and, separately, a platform
   SuperAdmin account. If a login silently resolves to whichever org is convenient, a
   routine session can acquire platform scope by accident. The model forces the admin
   org to be *explicitly* selected at authentication time and refuses to mint a
   platform session for any other resolved org.

4. **Silent tenant fallback.** An unresolved tenant must fail closed. Using an
   application's org or a default org can route one customer's data into another.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are to be interpreted as in
RFC 2119.

### 1. The one primitive — the Org

The **Org** (tenant) is the only isolation primitive. Every user, application,
credential, and datum belongs to exactly one Org, named by the IAM `owner` field
(HIP-0026 schema: `organization`, `user`, `application` are all keyed on
`owner + name`). Customer hierarchies (a customer's own sub-customers, B2B2C) are
modeled as **Orgs owned by Orgs**, not as a second privilege axis. There is no tenant
concept above or beside the Org. A record's owner and a request's tenant
are different facts. Resolve the active tenant under HIP-0519 from authorized
membership or an explicitly scoped workload grant. Reject unresolved scope.

### 2. The two scopes — never conflated

| Scope | Predicate | Means | Surface | Who |
|-------|-----------|-------|---------|-----|
| **Org admin** | `isAdmin == true` (per-user, in that user's own org) | "admin OF YOUR OWN org" — manage your org's users, apps, and sub-orgs | `platform.hanzo.ai` (self-service) | Every self-service customer. The 99% path. |
| **SuperAdmin** | Verified active person account owned by the reserved org (§3) | Hanzo **platform** sudo — the only cross-tenant scope | `admin.hanzo.ai` + every raw admin surface | A small, named, separately-provisioned set. |

The two are **orthogonal**, and conflating them is a defect:

- Org admin is **not** a subset-or-superset of SuperAdmin; it is a *different axis*.
  A person can administer `acme` and hold no platform scope. A SuperAdmin
  needs a separate account owned by `admin` and no `isAdmin` bit.
- `isAdmin` MUST be used **only** for decisions *within a single org* (can this user
  edit their org's users/apps). It MUST NOT be read by any platform-level or
  cross-tenant gate.
- Applications and service identities receive only explicitly scoped grants.

### 3. The one predicate — one source of truth

At the trusted identity boundary verify issuer, signature, key and algorithm,
audience, client, token use, time bounds and revocation. Resolve the stable
`(issuer, subject)` to its current authoritative IAM account. Bind a privileged
session to that authenticated human and to its intended surface. Require all
of the following for a platform action.

```
verifiedInteractiveSession(subject, surface)
AND account(subject).kind == person
AND account(subject).owner == AdminOrg
AND account(subject).active AND NOT account(subject).dismissed
```

The owner here is the **person account's** owner in IAM. A token's `owner` or
`organization` can identify its application. Neither that claim nor an org
membership, client name, forwarded tenant header, role, group, email or
`isAdmin` grants platform scope. A missing type or a test for inequality with
`application` cannot prove a human. Reject delegated, exchanged, machine,
ambiguous, stale and unverifiable identities. Fail closed if the account
binding cannot be checked. Do not cache past revocation.

The edge strips caller-supplied assertions. It conveys the decision only on
authenticated internal transports bound to this subject, request and audience.
The console displays that decision. Each server enforces it independently of
the UI. Tenant queries still require their own authorized tenant scope.

### 4. The reserved `admin` org

The reserved slug is fixed per network (`IAM_ADMIN_ORG`, default `admin`).
Use exact comparisons. Periodically review the active, individually provisioned
person accounts owned by that org. Membership alone never adds an account.

### 5. Provision, not promote

Adding platform privilege is a *creation*, never a *mutation*:

- **SuperAdmin** — require two distinct existing SuperAdmins to authorize each
  new named person account in the reserved org. Record both decisions in
  IAM and audit for any missing second approval before activation. A brand-org user is **never** moved, copied, or promoted into `admin`;
  doing so duplicates an identity across orgs and destroys separation of duties.
- **Org admin** — the org's *own* admin sets `isAdmin` on a member of *their* org.
  This never crosses the org boundary and never touches platform scope.

A human who needs both scopes holds **two accounts by design**: their brand-org
identity (e.g. the seeded `z@hanzo.ai`, an org admin) and a separate SuperAdmin account
in `admin`. This dual identity is a feature — routine work carries only tenant scope;
platform scope is a deliberate, separate login.

### 6. Surfaces — `admin.hanzo.ai` vs `platform.hanzo.ai`

Two surfaces, one predicate deciding between them:

- **`admin.hanzo.ai` and every raw admin surface** — the platform-operator surfaces:
  studio, commerce-admin, the raw KMS admin UI, the IAM management
  UI. These are admitted to **SuperAdmin only**, gated by the admin-guard ForwardAuth
  middleware (§7) in front of `hanzoai/ingress` (HIP-0068). No raw admin surface is
  ever exposed without the gate.
- **`platform.hanzo.ai`** — the unified canonical cloud console for *everyone*: org admins and
  ordinary members alike, each scoped to their own org. This is where self-service
  lives (retired `console.hanzo.ai` redirects 301 here).

The routing rule is total and dead-end-free: an authenticated identity that is **not**
a SuperAdmin is sent to `platform.hanzo.ai`, never shown a `403` wall on a raw admin
surface (browser clients). Only a non-browser API caller receives a status code
(`403`/`401`) instead of a redirect, so automation gets a clean signal. An anonymous
browser is sent to interactive IAM PKCE login (HIP-0111), not to a dead end.

### 7. Authentication into the admin scope

Entry to the SuperAdmin scope is standard OAuth2 Authorization-Code + PKCE `S256`
against IAM (HIP-0111), with the reserved admin org **pinned** on the authorization
request (`organization=admin`). Pinning is mandatory and load-bearing: a human who is a
member of *both* a tenant org and `admin` MUST resolve to their `admin` identity for the
platform login, otherwise the login defaults to their home org and is correctly denied.
The callback MUST verify §3 before minting a platform session. Pinning
the login org only selects the intended account. Every transport must enforce
the same check and deny platform actions after revocation.

### 8. Host access approval

A workload runs in a microVM (HIP-1146 §R2). Host access (a `hostPath`,
`hostNetwork`, `hostPID`, `hostIPC`, `hostPort`, `privileged`, added
capabilities, a host device, or the `runc` runtime) is permitted only in a
namespace that a SuperAdmin has approved, and only for what the approval names
(HIP-1146 §R4, §R5). Two things are never approvable: a GPU or other accelerator
(HIP-1146 §R7; GPU access is a `hanzod` engine) and a container runtime socket.

This section defines the enforcement target. A register entry alone has no effect.

1. An approver is a §3 SuperAdmin distinct from the requester. For Kubernetes
   require an access token from the exactly pinned issuer (Hanzo target
   `https://hanzo.id`, verified against deployment and discovery), for the
   configured API audience and authorized client `admin-k8s`. Check the client
   independently of the audience. Only a verified §3 decision may produce
   `hanzo:superadmin`. Pass through no token groups, reject reserved `system:`
   names. Test a tenant human,
   an admin-owned client-credentials token, missing subject type, an ID token,
   a wrong issuer, client or audience, and a dismissed account. Deny them all.
   Until the authenticator can prove these properties, **disable IAM mapping**.
   Only the existing audited `system:masters` emergency path may write approvals
   during bootstrap. Require a named operator, independent review and the same
   permit checks. Never map an IAM principal into that group.
   Grant no `impersonate` rights over users, groups, ServiceAccounts, UIDs
   or extras. Reject impersonated requests at the trusted API boundary.
   Audit direct and inherited grants, including wildcard permissions and
   escalation paths. Test impersonation of the privileged group itself.

   Only the authenticated SuperAdmin policy writer may change admission
   policies, bindings, parameters, webhook configuration or implementation,
   authentication mappings, RuntimeClasses, allowlists and the RBAC or
   identities protecting them. Audit and compare each change with the
   reviewed deployment repository. The operator has no such authority.
2. Store the host-access record on the namespace with the following keys.

   | Key | Value |
   |---|---|
   | label `hanzo.ai/host-runtime` | `approved` |
   | annotation `hanzo.ai/host-runtime-permits` | what the approval allows: the runtime class names, the features, the ServiceAccounts and exact `hostPath` paths, item 5 |
   | annotation `hanzo.ai/host-runtime-images` | exact image references pinned as `name@sha256:<digest>` |
   | annotation `hanzo.ai/host-runtime-approved-at` | trusted RFC 3339 grant time bound to the original decision |
   | annotation `hanzo.ai/host-runtime-reason` | why the workload cannot run in a microVM |
   | annotation `hanzo.ai/host-runtime-approver` | authenticated approver ID bound to the request |
   | annotation `hanzo.ai/host-runtime-expires` | an RFC 3339 time, at most 30 days after the approval is written |

   A node-root request additionally requires the same fields with the
   prefix `hanzo.ai/host-runtime-root` and a `-nodes` annotation binding
   the exact dedicated node identities. Its SuperAdmin approver must differ
   from the host-access approver and requester. Require both records for
   root access. Neither grants the other's features. A partial pair grants
   no root access. Never promote a host permit implicitly.

3. Protect create, update, patch, replacement and removal of every approval
   field on both `namespaces` and `namespaces/status`. Compare old and new
   values, require the authorized writer in item 1 and bind the namespace UID,
   authenticated writer's IAM subject as approver and complete permit to
   the reviewed request. Reject partial and
   self-approved records. A controller may report drift or request cleanup.
   It cannot edit approvals, the allowlist, admission settings or RuntimeClasses.

   Before approval, inventory and remove unreviewed writers and workloads.
   Only a §3 SuperAdmin or the explicitly bound operator may submit, replace,
   patch or delete workloads and controller templates in the namespace.
   Enforce this in both RBAC and admission, including custom controllers,
   scale, subresources and generated jobs. Only the pinned built-in
   deployment, replica set, stateful set, daemon set, job and cronjob
   controller identities may materialize their exact derived ReplicaSets,
   Pods or Jobs from an authorized template. Verify
   the controller identity, live parent UID, reviewed template and resulting
   Pod after mutation. Owner references supplied by a caller are insufficient.
   Reject any unverifiable derivation. Reserve changes to ServiceAccounts,
   their token grants, RBAC, Secrets and ConfigMaps to the policy writer.
   Protect the operator's own namespace, deployment and credentials with
   this same restriction. It can reconcile only reviewed workloads.
4. Every approval is an entry in the approvals register in the deployment
   repository, with the same fields. An entry is merged with a SuperAdmin's
   approval, and that SuperAdmin then writes the namespace's label and
   annotations under the authenticated identity allowed in item 1.
   The live audit reports an approved namespace that is not in the register, and
   a register entry whose namespace is not labelled.
5. A permit is per runtime class, per feature, per ServiceAccount, per image
   and per exact `hostPath` directory.
   - **Classes.** `runc` is the only class an approval can name besides the
     allowlist; an empty `runtimeClassName` stays rejected.
   - **Features.** The host record permits only `hostNetwork`, `hostPort`
     and `hostPath`. The root record covers `privileged`, `hostPID`, `hostIPC`,
     `hostDevice`, `allowPrivilegeEscalation` and added `capabilities`.
     Bind exact values. Apply the node and accelerator exclusions of HIP-1146
     §R4. No record permits a runtime socket or accelerator.
   - **ServiceAccounts and images.** Require a named non-default account UID.
     Bind the approved controller and immutable template to every container
     image by digest, including init containers and injected sidecars. Reject
     tags alone, unpinned images, command or argument changes and unreviewed
     mounts or executable inputs, even on requests by an authorized writer.
     Template changes require fresh review.
   - **Host paths.** Apply HIP-1146 §R4 item 3 at admission and mount time.
     Deny host CSI node plugins and the entire kubelet pods tree. A future
     isolated integration must still pin its driver and image digest.
   - **Subresources.** In an approved namespace admission rejects `pods/exec`,
     `pods/attach`, `pods/portforward` and ephemeral containers for every
     subject.
6. **Expiry.** A ValidatingAdmissionPolicy checks structure and authorized
   writers. It has no clock. Use the `hanzo-host-approval` validating webhook
   with trusted UTC and `failurePolicy: Fail` for each new or renewed
   approval and each workload admission relying on either record. Match
   both old and new state, including label transitions. Keep this guard
   independent of general Warn/Audit policy. Check both records separately.

   Require `approved_at <= now < expires <= approved_at + 30 days`. Bind
   the original time to the server-side decision. Refuse missing, malformed,
   expired, backdated or future grants and fail closed if time, identity,
   record validation or the webhook is unavailable. Renewal requires new
   independent review. Allow an authenticated removal-only revocation through
   the structural guard during webhook failure. It cannot add or change a
   grant. Restrict matching so unrelated namespaces remain available.
   Block new work at expiry or withdrawal and alert even when a label
   disappears. Evict affected Pods. For expiry only, an essential service
   designated `system` in the reviewed register may keep existing network
   or node functions alive during recovery. Block new starts, changes and
   replacements until independent renewal. Explicit revocation fences the
   service. Cleanup cannot extend access.

   Serve `hanzo-host-approval` independently of the workloads it gates
   (HIP-1146 §R5). A missing guard must deny new grants and use of existing
   permits. For emergency recovery, audit any interval of absence and
   restore the reviewed configuration within 15 minutes under the policy
   writer's authority. The operator may signal drift but cannot authorize
   or change policy.
7. Every approval, denial and expiry is an audit event with the approver's IAM
   subject and org, the namespace, the permits and the reason.
8. Show the HIP-1146 §R5 warning before approving `runc` or any root
   feature. Record the acknowledgement with the exact reviewed scope.

## Security Considerations

These are proposed control mappings for review against NIST SP 800-53 Rev. 5.

| Control | Requirement | How this HIP satisfies it |
|---------|-------------|---------------------------|
| **AC-6(5)** | Privileged accounts restricted to designated personnel | Only named, active person accounts verified under §3 qualify. |
| **AC-5** | Separation of duties | Provision-not-promote (§5): platform identity and tenant identity are separate accounts. No single account holds both scopes; the two admin scopes are orthogonal and never conflated (§2). |
| **AC-2 / IA-2** | Account management; unique identification & authentication (incl. MFA) | SuperAdmins are individually named users created in `admin` (§5), each attributable; authentication is OIDC + PKCE with WebAuthn/MFA available per HIP-0026. No shared or anonymous platform account. |
| **AC-6(2) / AC-6** | Least privilege; non-privileged access for non-security functions; JIT / break-glass | Dual identity (§5) means routine work uses the org-admin account (tenant scope only); the SuperAdmin account is used only to operate the platform — least privilege by default, break-glass by deliberate separate login. |
| **AU-2 / AU-12** | Auditable events; audit record generation | Record subject, active tenant, decision, action and reason for each privileged request. |
| **AC-2(3)** | Disable / review accounts | Review §4 accounts. Disablement revokes access. |
| **SC-2 / AC-4** | Application partitioning; information-flow enforcement | Enforce authorized tenant scope on every query (§1). Deny unresolved scope. |

Additional considerations:

- **Fail closed on the boundary.** Any consumer that cannot resolve the tenant MUST reject
  the request. Falling back to a `"default"`, `"personal"`, or empty org silently merges
  tenants and is a reportable isolation defect (SC-2/AC-4).
- **API vs browser asymmetry is intentional.** Non-browser callers fail closed with a
  status code; browsers are redirected to the correct surface. Neither path ever widens
  scope; the asymmetry is only in *how* denial is delivered.
- **The reserved slug is public.** Access requires the verified subject in §3.
- **Tenant isolation includes runtime isolation.** A tenant's workloads run in
  microVMs, never on the host kernel (HIP-1146 §R2). Approving host access — a
  `hostPath`, `hostNetwork`, `privileged`, or a shared-kernel runtime such as
  `runc` — is a SuperAdmin-only act under the §3 predicate (§8). An org admin cannot
  approve it, and cannot approve it for their own org.
- **No customer runs IAM.** Customers are tenants of one multi-tenant IAM; they cannot
  mint their own `admin`-org membership because they do not operate the issuer.

## Reference Implementation

`hanzoai/gateway/cmd/admin-guard` fronts raw admin surfaces. Audit
`decide()`, callbacks, JWTs, SSO and existing sessions against §3 before
enabling host approvals. Require a positive test with the intended account and
negative tests for every rejection in §8 through each supported transport.

## References

1. [HIP-0026: Identity & Access Management Standard](./hip-0026-identity-access-management-standard.md) — the IAM server: the Org primitive, the `owner` field, the `isAdmin` flag.
2. [HIP-0111: Hanzo IAM Authentication Standard](./hip-0111-iam-authentication-standard.md) — how a client obtains and reads the `owner` claim; the fail-closed tenant rule (§5).
3. [HIP-0519: One Identity Boundary](./hip-0519-one-identity-boundary.md) — JWT validation and `X-Org-Id` propagation to subsystems.
4. [HIP-0068: Ingress Standard](./hip-0068-ingress-standard.md) — the ForwardAuth mechanism the admin-guard plugs into.
5. [HIP-0027: Secrets Management Standard](./hip-0027-secrets-management-standard.md) — KMS-managed secrets for privileged surfaces.
6. `~/work/hanzo/gateway/cmd/admin-guard/main.go` — the existing gate subject to the §3 review.
7. [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) — AC-2, AC-4, AC-5, AC-6, IA-2, SC-2, AU-2, AU-12 (the control families mapped above).
8. [FedRAMP](https://www.fedramp.gov/) and SOC 2 — the compliance regimes the NIST mapping serves.
9. [HIP-1146: Sandbox — A Lease on Isolated Compute](./hip-1146-sandbox-compute-primitive.md) — the microVM runtime rule (§R1 to §R10); host access is approved only by a SuperAdmin (§8).
- Paper III — [Credential Isolation in Multi-Tenant AI Systems](https://papers.hanzo.ai/pdfs/credential-isolation.pdf) (2026-12-19, Hanzo Research Paper)
- [The Unified Sovereign-Tenant Cloud](https://papers.hanzo.ai/pdfs/hanzo-unified-tenant-cloud.pdf) (2026-07-08, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
