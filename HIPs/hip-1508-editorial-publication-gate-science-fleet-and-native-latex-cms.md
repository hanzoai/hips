---
hip: 1508
title: Editorial Publication Gate, Autonomous Science Fleet Attribution, and Native LaTeX/arXiv/CMS Publishing Standard
author: "Hanzo AI, Inc. · San Francisco, CA"
type: Standards Track
category: Platform
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2026-12-28
requires: HIP-0026, HIP-0119, HIP-0311, HIP-1116, HIP-1403, HIP-1504, HIP-1505
---

# HIP-1508: Editorial Publication Gate, Autonomous Science Fleet Attribution, and Native LaTeX/arXiv/CMS Publishing Standard

## Abstract

This specification defines the unified editorial, attribution, and scholarly publishing standard across Hanzo Cloud (`hanzoai/cloud` `apps/zoo`, `apps/content`, `apps/cms`, `apps/post`) and Hanzo Research (`hanzoai/papers`):

1. **`/v1/zoo` Editorial Publication Gate:** A deterministic, fail-closed pre-publication compliance gate enforcing zero privacy/location leaks, zero internal network or lab hostname leaks, canonical corporate and executive attribution, locked model taxonomy conformance, and immutable Hanzo Science Ledger receipt binding before any manuscript, model card, specification, or editorial post can advance to `published`.
2. **`/v1/zoo/fleet` Autonomous Science Fleet Attribution:** Cryptographically signed (`ML-DSA-65`) attribution records linking human authors, autonomous research agents, and `hanzod` compute workers to reproducible Science Ledger runs, git commits, and artifact SHA-256 digests without conflating agent drafts with human editorial sign-off.
3. **`/v1/content` Native LaTeX, arXiv, and CMS Publishing Standard:** A native Go/Rust document publishing pipeline extending [HIP-1116](./hip-1116-content.md) and [HIP-1505](./hip-1505-unified-plugin-sync-flow-and-business-os-architecture.md) to compile deterministic LaTeX PDFs, emit separated Hanzo review-edition PDFs and standalone arXiv source bundles, store structured editorial DocTypes in `/v1/cms` with zero embedded third-party CMS runtimes, and distribute verified artifacts idempotently across `papers.hanzo.ai`, `hips.hanzo.ai`, `docs.hanzo.ai`, and `/v1/post`.

## Motivation

Autonomous research fleets and multi-agent engineering workflows produce technical papers, model cards, benchmarks, and release announcements at high velocity. Three recurring operational failures occur when publication remains ad-hoc:

1. **Privacy, infrastructure, and brand drift leak into public artifacts.** Manual copy-editing misses street addresses, 5-digit postal codes, non-RFC 5737 CIDR blocks, internal cluster hostnames, outdated executive titles, and retired model aliases or quantization labels.
2. **Autonomous agent contributions lack verifiable provenance.** Without signed attribution records binding each claim and figure to a specific Science Ledger run ID, software commit, and principal identity, readers and auditors cannot distinguish empirically reproduced results from unverified synthetic drafts.
3. **Scholarly LaTeX and CMS channels diverge.** Maintaining separate ad-hoc build scripts for PDF papers, arXiv tarballs, documentation pages, and social announcements duplicates metadata, breaks review-cover vs. arXiv-submission separation, and allows unreviewed drafts to publish without a cryptographic gate receipt.

Unifying the Editorial Publication Gate (`/v1/zoo`), Fleet Attribution (`/v1/zoo/fleet`), and Native LaTeX/arXiv/CMS publishing (`/v1/content`) behind one lifecycle and one ledger closes all three gaps.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

All routes conform to [HIP-0119](./hip-0119-hanzo-service-conventions.md) (`/v1/<svc>`), resolve tenant scope strictly from verified IAM principals ([HIP-0026](./hip-0026-identity-access-management-standard.md)), and integrate with the Hanzo Science Ledger ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md)) and Hanzo Zoo Intelligence Research OS ([HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §6).

### 1. Editorial Publication Gate (`/v1/zoo/editorial`)

Every public-facing research paper, HIP, model card, benchmark report, release note, or CMS article MUST clear the `/v1/zoo/editorial` gate prior to external distribution.

#### 1.1 Gate Endpoints

| Endpoint | Authorization | Contract |
|---|---|---|
| `POST /v1/zoo/editorial/check` | Authenticated org member | Executes all deterministic §1.2 checks over a submitted document bundle (Markdown, LaTeX, JSON metadata, or `/v1/content` DocType reference) and returns a structured `EditorialGateReport` (`passed: bool`, `findings[]`, `content_sha256`, `checked_at`). |
| `POST /v1/zoo/editorial/{id}/approve` | Authorized editorial reviewer / org admin | Verifies `passed == true` for the exact `content_sha256`, records reviewer identity, mints an immutable `ML-DSA-65`-signed `EditorialGateReceipt`, and transitions the linked `/v1/content` item from `in_review` to `approved`. |
| `GET /v1/zoo/editorial/{id}/receipt` | Authenticated org member (or public for published artifacts) | Returns the signed `EditorialGateReceipt` (`receipt_id`, `content_sha256`, `gate_version`, `science_run_ids[]`, `attribution_ids[]`, `approver_id`, `sig_alg: "ml-dsa-65"`, `signature`). |

Writers MUST NEVER supply or override `gate_passed: true`, `certified: true`, or `editorial_gate_receipt_id` directly on any write endpoint. Any client-supplied gate override MUST be rejected fail-closed with HTTP `422 Unprocessable Entity`.

#### 1.2 Mandatory Fail-Closed Gate Checks

`POST /v1/zoo/editorial/check` MUST evaluate every string field, Markdown body, LaTeX source, bibliography entry, and embedded metadata table against five deterministic rule groups. Any error-severity finding MUST set `passed = false` and block promotion:

1. **Privacy & Location Sanitization:** Reject street addresses, suite numbers, PO boxes, and 5-digit US postal/ZIP codes. Canonical corporate attribution is strictly `Hanzo AI, Inc. · San Francisco, CA` (`https://hanzo.ai`).
2. **Infrastructure & Network Hygiene:** Reject internal cluster or lab node hostnames, real or private LAN IP ranges outside RFC 5737 documentation blocks (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`), and secret/credential patterns (API keys, bearer tokens, private key headers).
3. **Executive & Entity Attribution:** Reject inaccurate or downgraded executive titles (e.g., co-CEO misattributions). Canonical leadership attribution is **Antje Worring** (CEO, Hanzo AI, Inc.) and **Zach Kelling** (Founding CTO, Hanzo AI, Inc.), with strict entity separation across Hanzo AI, Inc., Zoo Labs Foundation Inc. (501(c)(3)), and Lux Network.
4. **Locked Model Taxonomy Conformance:** Reject retired Flash aliases and retired 2-bit ternary pretenders in active display copy; enforce canonical `zenlm/*` Hugging Face ownership for public Zen weights and strict [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) separation of `weight_only` vs. `adaptive_zen8` evaluation tracks.
5. **Science Ledger Evidence Binding:** Every quantitative benchmark table, training claim, or release-gate assertion MUST cite an immutable Hanzo Science Ledger run ID and artifact digest ([HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md), [HIP-1504](./hip-1504-autonomous-compute-network-architecture-and-qualification.md) §6.2). Uncited numeric claims or private `Zen 8` internal artifacts fail closed on `visibility == "public"`.

### 2. Autonomous Science Fleet Attribution (`/v1/zoo/fleet`)

Autonomous research agents, evaluation runners, and human researchers operating across Hanzo Zoo MUST record verifiable attribution for every contribution entering an experiment, dataset, model card, or manuscript.

#### 2.1 Fleet Attribution Endpoints

| Endpoint | Authorization | Contract |
|---|---|---|
| `GET /v1/zoo/fleet/agents` | Org member (`include_private=true` requires org/SuperAdmin; `403` otherwise) | Lists registered autonomous science agents and verified worker capabilities with public-safe hardware class descriptors. |
| `POST /v1/zoo/fleet/register` | Org admin or enrolled `hanzod` node identity | Registers or refreshes a science fleet agent identity bound to an `ML-DSA-65` public key and scoped organization role. |
| `GET /v1/zoo/fleet/attributions` | Org member (public redacted view for published artifacts) | Queries chronological `FleetAttributionRecord` entries filtered by `content_id`, `science_run_id`, `family_id`, `principal_type`, or `role`. |
| `POST /v1/zoo/fleet/attributions` | Registered principal (`human`, `agent`, or `daemon`) | Appends an immutable, `ML-DSA-65`-signed `FleetAttributionRecord` linking a contribution digest to its Science Ledger run and git commit. |
| `GET /v1/zoo/fleet/runs/{run_id}` | Org member (`404` if unknown or redacted on public read) | Returns the complete attribution graph (all contributing agents, verifiers, and human reviewers) for a Science Ledger run. |

#### 2.2 Canonical `FleetAttributionRecord` Schema

```json
{
  "schema_version": "hanzo-zoo-fleet-attribution/v1",
  "attribution_id": "attr_01J...",
  "org_id": "hanzo",
  "visibility": "public",
  "principal_type": "agent",
  "principal_id": "agent:science-verifier-01",
  "role": "verifier",
  "model_id": "zen7",
  "software_git_sha": "0123456789abcdef0123456789abcdef01234567",
  "science_run_id": "run_01J...",
  "artifact_sha256": "<64-hex>",
  "hardware_class": "linux/arm64/cuda",
  "sig_alg": "ml-dsa-65",
  "signature": "<base64url>",
  "created_at": "2026-12-28T00:00:00Z"
}
```

#### 2.3 Attribution Invariants

1. **No Private Hostname Leakage:** `hardware_class` MUST encode generic platform/accelerator class (e.g., `linux/arm64/cuda`, `linux/amd64/rocm`, `darwin/arm64/metal`) and MUST NOT expose internal lab or cluster hostnames.
2. **Human Editorial Authority:** An `agent` or `daemon` principal MAY hold roles `author`, `reviewer`, `verifier`, or `curator`, but final transition to `approved` for external arXiv submissions, legal/licensing disclosures, and flagship model releases MUST carry a `human` principal `EditorialGateReceipt` (§1.1).
3. **Fail-Closed Private Isolation:** Attribution records attached to private `Zen 8` research or internal uncertified checkpoints MUST be excluded from public queries (`visibility == "public"`) and MUST return `403 Forbidden` when an unauthorized caller requests `include_private=true`.

### 3. Native LaTeX, arXiv, and CMS Publishing Standard (`/v1/content`)

This section extends [HIP-1116](./hip-1116-content.md) (`/v1/content`) and [HIP-1505](./hip-1505-unified-plugin-sync-flow-and-business-os-architecture.md) (`/v1/cms`) to treat scholarly LaTeX manuscripts, arXiv source tarballs, and structured CMS articles as first-class native artifacts.

#### 3.1 Native CMS DocTypes

Core editorial DocTypes live exclusively in Hanzo Cloud's native Go/SQL document engine (`apps/cms` + `apps/content`) with zero embedded third-party CMS runtimes:

| DocType | Primary Artifacts | Mandatory Server-Owned Fields |
|---|---|---|
| `ResearchPaper` | `.tex` source tree, review-edition PDF, arXiv `.tar.gz`, BibTeX | `source_sha256`, `pdf_sha256`, `arxiv_tarball_sha256`, `editorial_gate_receipt_id`, `fleet_attribution_ids`, `external_ids`, `published_at` |
| `TechnicalReport` | `.tex` or Markdown source, review-edition PDF | `source_sha256`, `pdf_sha256`, `editorial_gate_receipt_id`, `fleet_attribution_ids`, `external_ids`, `published_at` |
| `ModelCard` | Markdown card, `SHA256SUMS`, `hanzo-gate` receipt ref | `source_sha256`, `editorial_gate_receipt_id`, `science_run_ids`, `external_ids`, `published_at` |
| `ReleaseNote` / `EditorialPost` | Structured Markdown + media assets | `source_sha256`, `editorial_gate_receipt_id`, `external_ids`, `published_at` |

Storage-boundary `before_save` hooks (HIP-1116 §2) MUST enforce the single lifecycle (`draft` → `in_review` → `approved` → `queued` → `published` | `archived`) and reject any direct client mutation of server-owned fields or transition to `queued`/`published` lacking a verified `EditorialGateReceipt` matching the current `source_sha256`.

#### 3.2 Native LaTeX Compilation & Dual-Edition Separation

| Endpoint | Contract |
|---|---|
| `POST /v1/content/latex/compile` | Compiles a pinned `.tex` tree inside an isolated, network-disabled, rootless sandbox (`hanzo-vm`, pinned TeX Live image digest, deterministic `SOURCE_DATE_EPOCH`) and stores both PDF and build log by SHA-256. |
| `POST /v1/content/arxiv/package` | Emits a clean standalone arXiv `.tar.gz` bundle verified for self-contained compilation, returning `arxiv_tarball_sha256` and bundle audit manifest. |
| `POST /v1/content/publish` | Verifies the signed `EditorialGateReceipt` for the exact `source_sha256`, executes idempotent distribution to target channels (`papers.hanzo.ai`, `hips.hanzo.ai`, `docs.hanzo.ai`, `/v1/post`), and writes server-owned `external_ids` and `published_at` only after confirmed external delivery. |

Every `ResearchPaper` MUST maintain strict **dual-edition separation**:

1. **Review / Reading Edition (default public PDF):** Leads with the canonical black Hanzo cover (`shared/hanzocover.sty` in `hanzoai/papers`) followed by a one-page white-on-black cover letter, serving as the default reading copy on `papers.hanzo.ai`.
2. **Standalone arXiv / Agency Submission Bundle:** Excludes the Hanzo cover wrapper and correspondence letter, preserves target journal or agency templates and page limits, strips private notes, symlinks, `.git` directories, and absolute filesystem paths, and passes `POST /v1/zoo/editorial/check` independently before upload.

### 4. Conformance Criteria

An implementation conforms to HIP-1508 if and only if:

1. Submitting any document containing a street address, 5-digit ZIP code, non-RFC 5737 LAN CIDR, internal lab hostname, co-CEO misattribution, or retired active-copy model alias to `POST /v1/zoo/editorial/check` returns `passed: false` and blocks `POST /v1/content/publish` with HTTP `422`.
2. Attempting to write `editorial_gate_receipt_id`, `gate_passed: true`, `external_ids`, or `published_at` directly through `/v1/content` or `/v1/cms` fails closed with HTTP `422`.
3. Every `EditorialGateReceipt` and `FleetAttributionRecord` verifies under NIST FIPS 204 `ML-DSA-65` over its canonical digest, and re-packaging the same pinned LaTeX tree with identical `SOURCE_DATE_EPOCH` reproduces identical `arxiv_tarball_sha256`.
4. Unauthenticated or cross-org calls with `include_private=true` on `/v1/zoo/editorial/*` or `/v1/zoo/fleet/*` fail closed with HTTP `403 Forbidden`, and private `Zen 8` records never appear in public responses.

## Rationale

- **Reusing HIP-1116 lifecycle and HIP-1504 ledger instead of building a parallel CMS:** Extending `/v1/content` and `/v1/zoo` preserves a single storage-boundary state machine, single IAM tenancy plane, and single experimental record while eliminating third-party CMS dependencies.
- **Cryptographic gate receipts over advisory linters:** Advisory CI checks can be bypassed by manual uploads or automated bots. Requiring a server-verified `ML-DSA-65` `EditorialGateReceipt` bound to `source_sha256` at the publish boundary guarantees that every externally distributed paper, model card, and post passed identical compliance checks.
- **Explicit dual-edition packaging:** Separating the Hanzo review-edition PDF from the standalone arXiv tarball prevents cover-page collisions with academic submission parsers while keeping brand presentation consistent on `papers.hanzo.ai`.

## Security Considerations

- **LaTeX sandbox escape & shell-escape abuse:** `POST /v1/content/latex/compile` MUST disable `\write18` (`--no-shell-escape`), run unprivileged inside a network-isolated `hanzo-vm` sandbox with read-only toolchain mounts and strict CPU/memory/wall-clock ceilings, and reject symlinks or parent-directory traversal (`..`) in uploaded source archives.
- **Receipt replay & post-approval tampering:** `EditorialGateReceipt` binds directly to `source_sha256`; any edit after approval invalidates the receipt and forces a fresh gate pass and approval before distribution.
- **Agent impersonation & provenance spoofing:** `POST /v1/zoo/fleet/attributions` MUST verify the caller's IAM identity and `ML-DSA-65` signature against the key registered via `/v1/zoo/fleet/register`, preventing unprivileged actors from forging reviewer or human sign-off attributions.
- **Private research exfiltration:** Fail-closed redaction on `visibility == "public"` and `403 Forbidden` enforcement on unauthorized `include_private=true` prevent internal `Zen 8` checkpoints, uncertified drafts, or operator metadata from leaking through CMS or fleet feeds.

## References

- [HIP-0026: Identity and Access Management Standard](./hip-0026-identity-access-management-standard.md)
- [HIP-0119: Hanzo Service Conventions](./hip-0119-hanzo-service-conventions.md)
- [HIP-0311: Hanzo Intelligence Index and RSI Benchmark Standard](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md)
- [HIP-1116: Content — The Marketing Loop](./hip-1116-content.md)
- [HIP-1403: Autonomous Scientific Research Protocol](./hip-1403-autonomous-scientific-research-protocol.md)
- [HIP-1504: Autonomous Compute Network Architecture and Qualification](./hip-1504-autonomous-compute-network-architecture-and-qualification.md)
- [HIP-1505: Unified Plugin, Zero-Polling Sync, Flow, and Agentic Business OS Architecture](./hip-1505-unified-plugin-sync-flow-and-business-os-architecture.md)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
