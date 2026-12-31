---
hip: 1524
title: "Clean-Room Hanzo eSign Standard (MIT Native & PQ PDF Sealing)"
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
implementation-go: partial
created: 2026-12-31
requires: HIP-0005, HIP-0026, HIP-0027, HIP-0106, HIP-0119, HIP-0137, HIP-0305, HIP-1103, HIP-1125, HIP-1509, HIP-1515
---

# HIP-1524: Clean-Room Hanzo eSign Standard (MIT Native & PQ PDF Sealing)

## Abstract

This specification defines the **Clean-Room Hanzo eSign Standard** (`sign.hanzo.ai`, `/v1/sign/*` and `/v1/esign/*` compatibility), extending [HIP-1125](./hip-1125-esign-signatures.md) and [HIP-0305](./hip-0305-esign-shared-db-tenancy.md) with a complete, 100% MIT/Apache-2.0 native electronic signature lifecycle and **dual classical PAdES/X.509 + NIST FIPS 204 `ML-DSA-65` post-quantum PDF sealing**.

Conforming implementations specify:

1. **Envelope & Signer Finite State Machine (§1):** Strict fail-closed state transitions (`DRAFT → SENT → PARTIALLY_SIGNED → COMPLETED | DECLINED | VOIDED | EXPIRED`) supporting sequential and parallel signing workflows.
2. **Coordinate-Normalized Field Placement Model (§2):** Deterministic page-relative field placement (`signature`, `initials`, `date`, `text`, `checkbox`, `dropdown`) with signer assignment and server-side completeness validation before sealing.
3. **Hanzo IAM, S3, SQL, and KMS Integration (§3):** Native binding to Hanzo IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md)), Hanzo S3 (`zap://s3.zt`), Hanzo SQL (`zap://sql.zt`) / per-tenant Base, and Hanzo KMS ([HIP-0027](./hip-0027-secrets-management-standard.md), [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md)) so signing keys never leave HSM/KMS custody.
4. **Dual PAdES/X.509 + FIPS 204 `ML-DSA-65` PDF Sealing (§4):** Universal reader compatibility via PAdES-B-LT / CMS (`PKCS#7`) paired with quantum-resistant NIST FIPS 204 `ML-DSA-65` KMS certificate sealing and detached verification receipts.
5. **Signed Webhook NDA Unlock & Verifiable Audit Trail (§5–§6):** Cryptographically signed `sign.envelope.completed` webhooks unlocking gated [HIP-1523](./hip-1523-clean-room-hanzo-dataroom-standard.md) DataRooms, hash-chained audit logs ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)), and strict MIT/Apache-2.0 clean-room licensing with zero copyleft dependencies (§7).

## Motivation

Legally binding agreements — NDAs, investment documents, commercial contracts, and enterprise DPAs — require verifiable signer intent, tamper-evident PDF seals recognizable by standard PDF viewers, and long-term post-quantum integrity spanning decades of retention. Relying on copyleft third-party e-signature codebases violates [HIP-0137](./hip-0137-one-license.md), while classical-only X.509 signatures are vulnerable to future quantum forgery over multi-decade legal archival horizons.

Standardizing Hanzo's clean-room MIT/Apache-2.0 eSign engine under `/v1/sign/*` with dual PAdES/X.509 + FIPS 204 `ML-DSA-65` KMS sealing delivers immediate legal interoperability today and post-quantum non-repudiation for long-term archives.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

All owner and recipient HTTP endpoints MUST mount under `/v1/sign/*` (preserving backwards-compatible aliases under `/v1/esign/*` per [HIP-1125](./hip-1125-esign-signatures.md)) with zero `/api/` prefixes ([HIP-0119](./hip-0119-hanzo-service-conventions.md)). Static signing UIs at `sign.hanzo.ai` MUST be served via `hanzoai/spa` from Hanzo S3 ([HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) §3).

### 1. Envelope and Signer Finite State Machine

#### 1.1 Envelope States and Allowed Transitions

| State | Mutable Fields/Recipients? | Allowed Next States | Normative Invariant |
| :--- | :---: | :--- | :--- |
| **`DRAFT`** | Yes | `SENT`, `VOIDED` | Source PDF uploaded; recipients and fields MAY be added, edited, or removed |
| **`SENT`** | No | `PARTIALLY_SIGNED`, `COMPLETED`, `DECLINED`, `VOIDED`, `EXPIRED` | Source PDF SHA-256 and field placements are frozen; signing tokens minted |
| **`PARTIALLY_SIGNED`** | No | `COMPLETED`, `DECLINED`, `VOIDED`, `EXPIRED` | At least one required signer has signed; remaining signers pending |
| **`COMPLETED`** | No (Terminal) | None | All required signers signed; dual PAdES + `ML-DSA-65` PDF seal applied and stored |
| **`DECLINED`** | No (Terminal) | None | Any required signer explicitly declined; active signing tokens immediately invalidated |
| **`VOIDED`** | No (Terminal) | None | Owner cancelled envelope prior to completion; all active signing tokens revoked |
| **`EXPIRED`** | No (Terminal) | None | Envelope exceeded `expires_at` UTC deadline prior to completion |

Any API mutation attempting an illegal state transition or modifying recipients/fields outside `DRAFT` MUST fail closed with HTTP `409 Conflict`.

#### 1.2 Signer States and Routing Order

Each recipient carries `role` (`signer | approver | cc`), `signing_order` (`uint32 >= 1`), and `status` (`PENDING | NOTIFIED | VIEWED | SIGNED | DECLINED`):

- **Parallel Routing:** Signers sharing the same `signing_order` receive signing tokens simultaneously.
- **Sequential Routing:** Signers with `signing_order = k + 1` MUST NOT receive active signing tokens until every `signer`/`approver` at `signing_order <= k` has transitioned to `SIGNED`.
- **Capability Token Binding:** Each signer token MUST hold `>= 128 bits` of CSPRNG entropy, map via the cross-tenant `token_index` ([HIP-1125](./hip-1125-esign-signatures.md) §1) strictly to `(org_id, envelope_id, recipient_id)`, and expire immediately upon terminal envelope state.

### 2. Field Placement and Validation Model

Fields are positioned using page-normalized floating-point coordinates (`[0.0, 1.0]`) relative to the PDF MediaBox (`origin = top-left`, translated deterministically to PDF user-space bottom-left during stamping):

```json
{
  "field_id": "fld_01J...",
  "recipient_id": "rcp_01J...",
  "kind": "signature",
  "page": 1,
  "x": 0.12,
  "y": 0.78,
  "width": 0.28,
  "height": 0.06,
  "required": true,
  "label": "Authorized Signer",
  "value": null
}
```

1. **Supported Field Kinds:** `signature` (drawn SVG path, typed font glyph, or uploaded PNG), `initials`, `date` (server-stamped UTC or signer locale), `text`, `checkbox`, and `dropdown`.
2. **Pre-Submit Validation:** Before transitioning a recipient to `SIGNED`, the server MUST verify that every field assigned to `recipient_id` with `required == true` carries a non-empty valid payload, that `page` is within `1..page_count`, and that the signer recorded affirmative electronic-signature consent (`consent_accepted_at`, `consent_version`, `ip_hash`, `user_agent`).
3. **Deterministic Visual Stamping:** Field appearances MUST be stamped onto the frozen source PDF using Apache-2.0 `pdfcpu` (or `pdfcraft`) strictly on the server; client-uploaded modified PDFs MUST NEVER be accepted as sealed outputs.

### 3. Hanzo IAM, S3, SQL, and KMS Integration

1. **Owner & Org Auth (Hanzo IAM):** Owner endpoints (`/v1/sign/envelopes/*`, `/v1/sign/templates/*`) MUST authenticate via Hanzo IAM ([HIP-0026](./hip-0026-identity-access-management-standard.md)) and scope every query to the validated `org_id`.
2. **Object Storage (Hanzo S3):** Unsealed source PDFs (`sign/{org_id}/{envelope_id}/source.pdf`), stamped intermediate PDFs, and final sealed PDFs (`sign/{org_id}/{envelope_id}/sealed.pdf`) MUST persist in Hanzo S3 (`zap://s3.zt`) under org-scoped opaque keys with immutable SHA-256 digests recorded in metadata.
3. **Transactional Metadata (Hanzo SQL / Base):** Envelope rows, signer state transitions, field values, and audit events execute inside ACID transactions on Hanzo SQL (`zap://sql.zt`) or per-tenant Hanzo Base ([HIP-0305](./hip-0305-esign-shared-db-tenancy.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) §2).
4. **HSM/KMS Key Custody (Hanzo KMS):** Both X.509 PAdES signing keys and FIPS 204 `ML-DSA-65` sealing keys MUST reside exclusively inside Hanzo KMS ([HIP-0027](./hip-0027-secrets-management-standard.md), [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md)). Application processes request remote sign operations over Pure-PQ ZAP (`zap://kms.zt`) and MUST NEVER extract raw private keys into container memory or disk.

### 4. Dual PAdES/X.509 and FIPS 204 `ML-DSA-65` PDF Sealing

When the final required signer completes signing, the sealing pipeline atomically produces one cryptographically sealed PDF carrying **both** classical and post-quantum assurance:

1. **Certificate of Completion Appendix:** Append a deterministic Certificate of Completion summary page listing `envelope_id`, `source_pdf_sha256`, every signer's verified email, consent timestamp, `ip_hash`, and chronological audit event hashes.
2. **Layer 1 — PAdES-B-LT / X.509 CMS (`PKCS#7`) Seal:** Embed an ISO 32000-2 / PAdES-compatible `/Sig` dictionary (`SubFilter /ETSI.CAdES.detached`) over the full PDF `ByteRange`, signed via Hanzo KMS X.509 document-signing certificate (with optional RFC 3161 TSA timestamp and embedded OCSP/CRL validation info in `/DSS`) so standard PDF readers verify the document green-check immediately.
3. **Layer 2 — NIST FIPS 204 `ML-DSA-65` PQ Seal:** Compute `sealed_preimage = SHA-256("hanzo-esign-pq-v1\0" || envelope_id || source_pdf_sha256 || pades_pdf_sha256 || audit_root_sha256)` and obtain a **`ML-DSA-65`** signature (3,309 bytes) from Hanzo KMS bound to the org or platform PQ signing certificate.
   - Embed the PQ seal metadata (`pq_sig_alg: "ml-dsa-65"`, `pq_key_id`, `pq_cert_sha256`, `pq_signature_b64`, `audit_root_sha256`) inside a PDF incremental metadata object (`hanzo:pqSeal` XMP / DSS extension) **AND** publish an independently verifiable JSON `SealReceipt` at `GET /v1/sign/envelopes/{id}/seal-receipt`.
4. **Independent Verification Endpoint:** `POST /v1/sign/verify` accepts any sealed PDF (or SHA-256 + `SealReceipt`) and verifies both the PAdES `ByteRange` CMS signature and the FIPS 204 `ML-DSA-65` KMS certificate chain, failing closed if either layer is modified or mismatched.

### 5. Webhook NDA Unlock for `HIP-1523` DataRooms

When an envelope reaches a terminal state (`COMPLETED`, `DECLINED`, `VOIDED`, `EXPIRED`), Hanzo eSign emits a signed webhook event (`sign.envelope.completed`, `sign.envelope.declined`, `sign.envelope.voided`, `sign.envelope.expired`):

```json
{
  "event_id": "evt_01J...",
  "event_type": "sign.envelope.completed",
  "occurred_at": "2026-12-31T21:15:00Z",
  "org_id": "org_01J...",
  "envelope_id": "env_01J...",
  "template_id": "tpl_01J...",
  "source_sha256": "<64-hex>",
  "sealed_sha256": "<64-hex>",
  "pq_seal_receipt_id": "rcpt_01J...",
  "signers": [
    {"email": "reviewer@example.org", "signed_at": "2026-12-31T21:14:58Z"}
  ],
  "context": {
    "dataroom_room_id": "room_01J...",
    "dataroom_link_id": "lnk_01J..."
  }
}
```

1. **Dual Webhook Authentication:** Deliveries MUST include `X-Hanzo-Sign-Timestamp` (Unix seconds), `X-Hanzo-Sign-Event-Id` (idempotency key), `X-Hanzo-Sign-Signature` (`HMAC-SHA256` per-endpoint KMS secret), and `X-Hanzo-Sign-PQ-Signature` (`ML-DSA-65` signature over `timestamp || "." || raw_body`).
2. **DataRoom Unlock Contract:** [HIP-1523](./hip-1523-clean-room-hanzo-dataroom-standard.md) DataRoom consumers MUST verify timestamp skew (`<= 300s`), check `X-Hanzo-Sign-Event-Id` idempotency, validate the signature, and unlock access strictly for the matching `(org_id, dataroom_room_id, signer_email)`.
3. **At-Least-Once Retries:** Failed deliveries (`non-2xx` or timeout `> 10s`) MUST retry with bounded exponential backoff (up to 24 hours) with dead-letter inspection via `/v1/sign/webhooks/{id}/deliveries`.

### 6. Verifiable Tamper-Evident Audit Trail

Every envelope action (`created`, `sent`, `token_issued`, `viewed`, `consent_accepted`, `field_completed`, `signed`, `declined`, `voided`, `sealed`, `downloaded`) MUST append an immutable `AuditEvent` row ([HIP-1103](./hip-1103-audit-tamper-evident-trail.md)) containing:

- `seq` (strictly monotonic per envelope), `event_type`, `actor_kind` (`owner | recipient | system`), `actor_id`, `ip_hash`, `user_agent_hash`, `utc_timestamp`, `payload_sha256`, and `chain_hash = SHA-256(prev_chain_hash || canonical_event_json)`.
- The final `chain_hash` (`audit_root_sha256`) is sealed directly into the Layer 2 `ML-DSA-65` signature (§4.3), making post-hoc insertion, deletion, or reordering of any audit row cryptographically detectable.

### 7. Clean-Room MIT/Apache-2.0 Licensing Boundary

Consistent with [HIP-0137](./hip-0137-one-license.md) and [HIP-1125](./hip-1125-esign-signatures.md) §7:

- All Hanzo eSign server, sealing, webhook, and frontend code MUST be implemented clean-room under MIT or Apache-2.0 in public repositories (`hanzoai/*`).
- Retained PDF/UI libraries MUST be strictly permissive (`pdfcpu` Apache-2.0, `pdfcraft` Apache-2.0, `pdfjs-dist` Apache-2.0, Go standard library `crypto/*`, and Hanzo pure-PQ FIPS 204 `ML-DSA-65` packages).
- Copyleft dependencies (AGPL, GPL, LGPL) are strictly **FORBIDDEN**.

## Rationale

Combining PAdES-B-LT/X.509 CMS sealing with NIST FIPS 204 `ML-DSA-65` KMS sealing bridges practical legal interoperability with long-horizon post-quantum non-repudiation. Isolating signing private keys inside Hanzo KMS and enforcing a strict server-side state machine prevents client tampering, while signed `sign.envelope.completed` webhooks enable composable zero-trust NDA gates for [HIP-1523](./hip-1523-clean-room-hanzo-dataroom-standard.md) DataRooms without coupling their databases.

## Security Considerations

- **Key Exfiltration & Forgery:** Because KMS signs digests over Pure-PQ ZAP without exporting private key material, a compromised application worker cannot clone signing certificates or fabricate offline seals.
- **Shadow Attacks on PDFs:** Sealing over the full PDF `ByteRange` plus verifying `source_pdf_sha256` and `pades_pdf_sha256` inside the `ML-DSA-65` preimage defeats PDF incremental-update and shadow-annotation attacks.
- **Token Hijacking:** Signer capability tokens require `>= 128-bit` CSPRNG entropy, single-envelope scope, optional email OTP step-up verification, and immediate revocation on terminal state.
- **Webhook Spoofing & Replay:** Enforcing signature validation, `<= 300s` timestamp windows, and `event_id` deduplication prevents spoofed or replayed NDA unlock callbacks.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management Standard
- [HIP-0027](./hip-0027-secrets-management-standard.md) — Secrets Management Standard
- [HIP-0106](./hip-0106-hanzo-plugin-contract.md) — The Hanzo Plugin Contract
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0137](./hip-0137-one-license.md) — One License
- [HIP-0305](./hip-0305-esign-shared-db-tenancy.md) — eSign Shared DB Tenancy
- [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) — Audit Tamper-Evident Trail
- [HIP-1125](./hip-1125-esign-signatures.md) — Esign — Documents Out for Signature
- [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) — Sovereign Multi-Cloud and Hardware Post-Quantum HSM Standard
- [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md) — Hanzo Cloud Production Architecture
- [HIP-1523](./hip-1523-clean-room-hanzo-dataroom-standard.md) — Clean-Room Hanzo DataRoom Standard (MIT/Apache-2.0 Native)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
