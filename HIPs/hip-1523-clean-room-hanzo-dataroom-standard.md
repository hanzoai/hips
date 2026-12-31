---
hip: 1523
title: "Clean-Room Hanzo DataRoom Standard (MIT/Apache-2.0 Native)"
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
implementation-go: partial
created: 2026-12-31
requires: HIP-0005, HIP-0026, HIP-0106, HIP-0119, HIP-0137, HIP-1103, HIP-1121, HIP-1515, HIP-1516, HIP-1524
---

# HIP-1523: Clean-Room Hanzo DataRoom Standard (MIT/Apache-2.0 Native)

## Abstract

This specification defines the **Clean-Room Hanzo DataRoom Standard** (`dataroom.hanzo.ai`, `/v1/dataroom/*`, `hanzoai/dataroom`), extending the tenant-isolation and folded-service baseline of [HIP-1121](./hip-1121-dataroom-shared-documents.md) with an enterprise-grade, 100% MIT/Apache-2.0 native secure document room architecture.

Conforming implementations provide:

1. **Hierarchical Room & Versioned Asset Model (§1):** Deterministic `Org → DataRoom → Folder → Document → AssetVersion → ShareLink` hierarchy with org-scoped opaque object keys on Hanzo S3 (`zap://s3.zt`).
2. **Dynamic Watermarked Streaming via `pdfjs-dist` & Presigned Range Reads (§2):** Short-lived S3 presigned HTTP `Range` reads paired with viewer-bound dynamic watermarks (viewer email, session hash, and UTC timestamp) rendered via `pdfjs-dist` (Apache-2.0) without exposing raw storage credentials.
3. **IAM Magic-Link, Passcode, and Domain ACL Gates (§3):** Cryptographically random capability links, Hanzo IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md)) magic-link/OTP verification, Argon2id/bcrypt passcode verification, and allow/deny email-domain policies.
4. **Optional `HIP-1524` eSign NDA Gate (§4):** Fail-closed pre-view NDA gate integrated with [HIP-1524](./hip-1524-clean-room-hanzo-esign-standard.md) so protected documents unlock strictly upon receipt of a verified signed envelope webhook and sealed PDF digest.
5. **Per-Page Dwell Telemetry & `ML-DSA-65` Tamper-Evident Audit Receipts (§5–§6):** Structured per-page reading analytics persisted in Hanzo SQL (`zap://sql.zt`) / ZapDB ([HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md)), cryptographic `ML-DSA-65` audit receipts ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)), and strict MIT/Apache-2.0 clean-room licensing with zero copyleft dependencies (§7).

## Motivation

Fundraising, M&A diligence, investor reporting, legal discovery, and confidential research sharing require granular access controls, forensic viewer watermarking, NDA gating, and page-level engagement telemetry. Earlier standalone document-room stacks relied on heavy multi-container web frameworks or copyleft-licensed third-party codebases incompatible with [HIP-0137](./hip-0137-one-license.md) and stateless Hanzo Cloud ([HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)).

Defining a clean-room first-party specification in `hanzoai/dataroom` (MIT/Apache-2.0) running natively under `/v1/dataroom/*` on Hanzo Cloud gives every organization a single verifiable standard for confidential document distribution with post-quantum auditability and zero licensing contamination.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

All administrative and viewer HTTP routes MUST mount exclusively under `/v1/dataroom/*` ([HIP-0119](./hip-0119-hanzo-service-conventions.md)), with static viewer bundles served via `hanzoai/spa` from Hanzo S3 at `dataroom.hanzo.ai` ([HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) §3).

### 1. Room Hierarchy and Storage Layout

Every DataRoom resource is strictly scoped to one owning `org_id` resolved from the authenticated IAM principal ([HIP-0026](./hip-0026-identity-access-management-standard.md)) or via the system-namespace `link_index` routing table ([HIP-1121](./hip-1121-dataroom-shared-documents.md) §1):

```text
Org (org_id)
└── DataRoom (room_id, slug, default_policy, nda_template_id?)
    ├── Folder (folder_id, parent_folder_id?, sort_order, acl_override?)
    │   └── Document (doc_id, title, mime_type, active_version_id, downloadable)
    │       └── AssetVersion (version_id, sha256, byte_size, page_count, s3_opaque_key)
    └── ShareLink (link_id, target_kind: "room"|"folder"|"document", target_id, policy)
```

1. **Opaque Object Storage Keys:** Document bytes MUST persist exclusively in Hanzo S3 (`zap://s3.zt`) under org-scoped opaque keys (`dataroom/{org_id}/{doc_id}/{version_id}.bin`) with server-side encryption enabled. Metadata rows MUST store only the opaque key and SHA-256 content digest, never inline document blobs.
2. **Immutable Versions:** Uploading a revised document MUST create a new `AssetVersion` with a distinct `version_id` and `sha256`; prior versions referenced by historical audit receipts MUST remain immutable until explicit retention purge.
3. **Bounded Folder Depth:** Folder nesting inside a DataRoom MUST be strictly acyclic and bounded to `max_depth = 16` (`409 Conflict` on violation).

### 2. Dynamic Watermarked Streaming and Short-Lived S3 Range Reads

#### 2.1 Short-Lived Presigned Range Reads

When a viewer session is authorized to read a document (`downloadable == false` or `true`), the server MUST issue a short-lived, single-document read capability:

- **TTL Bound:** Presigned Hanzo S3 range-read URLs or proxied `/v1/dataroom/view/{link_id}/assets/{version_id}/range` grants MUST expire in `<= 120 seconds` and MUST be restricted to HTTP `GET` / `HEAD` with `Range` headers (`206 Partial Content`) so large decks and PDFs stream page-by-page without full-file buffering.
- **No Bucket Credential Leakage:** Clients MUST NEVER receive long-lived S3 credentials, bucket listings, or predictable cross-tenant object keys.

#### 2.2 Dynamic Viewer Watermarking (`pdfjs-dist`, Apache-2.0)

For all links where `watermark.enabled == true` (the default for confidential rooms):

1. **Client-Side Canvas Rendering (`pdfjs-dist`):** The `dataroom.hanzo.ai` viewer MUST render PDF pages through Apache-2.0 **`pdfjs-dist`** onto protected canvas layers with dynamic watermark metadata supplied by the signed viewer session token:
   - `viewer_email` (verified email or anonymous session alias),
   - `session_hash` (truncated SHA-256 of `link_id || session_id || viewer_ip`),
   - `viewed_at_utc` (RFC 3339 UTC timestamp), and
   - optional org-configured custom notice text (e.g., `"CONFIDENTIAL — DO NOT DISTRIBUTE"`).
2. **Server-Stamped Download Protection:** If `downloadable == true` AND `watermark.enabled == true`, download requests MUST stream a server-stamped PDF (via Apache-2.0 `pdfcpu` in Go) burning the exact viewer email, session hash, and UTC timestamp into every page content stream before delivery, and logging the stamped output SHA-256 in the audit trail.
3. **Fail-Closed Non-Downloadable Mode:** If `downloadable == false`, the server MUST omit `Content-Disposition: attachment`, serve chunks strictly through authenticated range endpoints with `Cache-Control: no-store, private`, and disable raw PDF download routes (`403 Forbidden`).

### 3. Access Control Lists, Magic Links, and Passcode Gates

Every `ShareLink` carries a declarative `AccessPolicy` evaluated fail-closed before any folder metadata, page count, or asset byte is returned:

```json
{
  "require_email": true,
  "require_email_verification": true,
  "allowed_domains": ["example.org"],
  "denied_domains": [],
  "allowed_emails": [],
  "passcode_required": true,
  "expires_at": "2027-01-31T00:00:00Z",
  "max_views": 100,
  "watermark_enabled": true,
  "downloadable": false,
  "require_nda": true,
  "nda_template_id": "tpl_01J..."
}
```

1. **Crypto-Random Link Identifiers:** `link_id` MUST contain at least `128 bits` of CSPRNG entropy (URL-safe base64url or hex) so links are unguessable.
2. **IAM Magic-Link / OTP Verification:** When `require_email_verification == true`, the viewer receives a short-lived (`<= 15 min`), single-use signed magic link or 6-digit OTP issued via Hanzo IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md)). Exchange mints an `HttpOnly`, `SameSite=Lax`, `Secure` viewer session cookie scoped strictly to `(org_id, link_id, viewer_email)`.
3. **Passcode Verification:** Passcodes MUST be stored strictly as Argon2id or bcrypt (`cost >= 12`) hashes and verified in constant time with per-IP and per-link exponential rate limiting.
4. **Domain & Email ACLs:** Domain matching MUST normalize emails to lowercase ASCII/Punycode and evaluate `denied_domains` before `allowed_domains` and `allowed_emails` (deny-overrides-allow). Expired, revoked, or view-capped links MUST return `410 Gone` or `403 Forbidden` without leaking document titles.

### 4. Optional `HIP-1524` eSign NDA Gate

A DataRoom or `ShareLink` MAY require execution of a non-disclosure agreement (`require_nda: true`) bound to a [HIP-1524](./hip-1524-clean-room-hanzo-esign-standard.md) eSign template (`nda_template_id`):

1. **Fail-Closed Pre-NDA State:** Until an NDA grant record exists for `(org_id, room_id, viewer_email, nda_template_version)`, viewer endpoints MUST return `451 Unavailable For Legal Reasons` (or `403` with `{"code":"NDA_REQUIRED","envelope_url":"..."}`) and MUST NOT serve room listings or document bytes.
2. **Envelope Creation & Webhook Unlock:** Requesting NDA execution calls `POST /v1/sign/envelopes` ([HIP-1524](./hip-1524-clean-room-hanzo-esign-standard.md) §2) with callback metadata `(org_id, room_id, link_id, viewer_email)`. Upon completion, Hanzo eSign delivers a signed `sign.envelope.completed` webhook ([HIP-1524](./hip-1524-clean-room-hanzo-esign-standard.md) §5). DataRoom MUST verify the webhook signature, confirm `envelope_status == "COMPLETED"`, persist the sealed PDF `sealed_sha256` and `envelope_id`, and atomically unlock the viewer session.
3. **NDA Template Versioning:** Updating a room's `nda_template_version` MAY either grandfather prior signed viewers or require re-execution according to the room's `nda_reverify_on_update` flag.

### 5. Per-Page Dwell Telemetry (Hanzo SQL / ZapDB)

The viewer client periodically flushes batched telemetry beacons (`POST /v1/dataroom/view/{link_id}/events`) recording per-page engagement without requiring external third-party analytics trackers:

```json
{
  "session_id": "vses_01J...",
  "doc_id": "doc_01J...",
  "version_id": "ver_01J...",
  "events": [
    {
      "page_index": 1,
      "entered_at": "2026-12-31T20:00:00Z",
      "visible_ms": 18400,
      "max_scroll_pct": 100
    }
  ]
}
```

1. **Storage Plane:** Dwell events MUST be written to the tenant's Hanzo SQL (`zap://sql.zt`) or ZapDB ([HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md)) store indexed by `(org_id, room_id, doc_id, viewer_email, recorded_at)`.
2. **Server-Side Sanity Bounds:** Servers MUST clamp single-beacon `visible_ms` values (e.g., `0 <= visible_ms <= 600000`), deduplicate by `(session_id, doc_id, page_index, entered_at)`, and reject telemetry beacons for unauthorized or expired sessions.
3. **Aggregation Endpoint:** `GET /v1/dataroom/rooms/{room_id}/analytics` returns per-viewer and per-page completion rates, total dwell time, download counts, and NDA status strictly to authenticated org members.

### 6. Tamper-Evident `ML-DSA-65` Audit Receipts

Every security-significant event (`link.created`, `link.revoked`, `viewer.authenticated`, `nda.verified`, `document.viewed`, `document.downloaded`) MUST append an immutable audit record ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)) chained by SHA-256 `prev_hash` and signed with NIST FIPS 204 **`ML-DSA-65`** ([HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md)):

- Each receipt binds `org_id`, `room_id`, `link_id`, `doc_id`, `version_sha256`, `viewer_email_sha256` (or clear email inside tenant-scoped export), `action`, `utc_timestamp`, `nda_envelope_id` (if applicable), `prev_receipt_sha256`, and `sig_alg: "ml-dsa-65"`.
- Org admins MAY export verifiable JSON/PDF audit bundles via `GET /v1/dataroom/rooms/{room_id}/audit-receipts` for legal diligence and compliance verification.

### 7. Clean-Room MIT/Apache-2.0 Licensing Boundary

Consistent with [HIP-0137](./hip-0137-one-license.md) and [HIP-1121](./hip-1121-dataroom-shared-documents.md) §6:

- `hanzoai/dataroom` and its embedded `hanzoai/cloud` plugin MUST be authored 100% clean-room under MIT or Apache-2.0.
- All runtime and frontend dependencies MUST carry permissive OSI licenses (MIT, Apache-2.0, BSD-2/3-Clause, ISC), including `pdfjs-dist` (Apache-2.0), `pdfcpu` (Apache-2.0), `hanzoai/s3` (Apache-2.0), and `hanzoai/base` (MIT/Apache-2.0).
- Copyleft dependencies (AGPL, GPL, LGPL) are strictly **FORBIDDEN** in `hanzoai/dataroom`, its build graph, and its viewer bundles.

## Rationale

Separating the unauthenticated capability routing surface (`link_index`) from tenant-isolated SQL/ZapDB metadata and org-scoped opaque Hanzo S3 storage keeps cross-tenant blast radius minimal while supporting enterprise diligence features — dynamic watermarking, short-lived range streaming, NDA gating via [HIP-1524](./hip-1524-clean-room-hanzo-esign-standard.md), per-page analytics, and post-quantum audit receipts — inside one permissive MIT/Apache-2.0 codebase.

## Security Considerations

- **Link Leakage & Enumeration:** Enforcing `>= 128-bit` CSPRNG link IDs, email OTP verification, domain ACLs, and view/expiry caps bounds exposure even if a share URL is forwarded externally.
- **Screenshot & Download Exfiltration:** Dynamic viewer watermarks (email + session hash + UTC timestamp) on every rendered canvas and server-stamped downloads deter unauthorized redistribution and establish forensic attribution.
- **Cross-Tenant Isolation:** `link_index` returns only the owning `org_id` and never document rows; S3 range reads are bound strictly to `(org_id, doc_id, version_id)` with `<= 120s` TTL.
- **NDA Bypass Prevention:** NDA verification relies solely on cryptographically signed [HIP-1524](./hip-1524-clean-room-hanzo-esign-standard.md) webhook receipts persisted server-side; client-supplied NDA flags MUST be ignored.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0106](./hip-0106-hanzo-plugin-contract.md) — The Hanzo Plugin Contract
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0137](./hip-0137-one-license.md) — One License
- [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) — Audit Tamper-Evident Trail
- [HIP-1121](./hip-1121-dataroom-shared-documents.md) — Dataroom — Documents Shared by Link
- [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) — Hanzo Cloud Production Architecture
- [HIP-1516](./hip-1516-unified-cross-architecture-zapdb-storage-engine.md) — Unified Cross-Architecture ZapDB Storage Engine
- [HIP-1524](./hip-1524-clean-room-hanzo-esign-standard.md) — Clean-Room Hanzo eSign Standard (MIT Native & PQ PDF Sealing)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
