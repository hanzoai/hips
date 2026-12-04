---
hip: 1001
title: Finance — Unified Accounting, Double-Entry Ledger & AI Bookkeeping Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Final
implementation-go: shipped
created: 2026-08-20
updated: 2026-12-04
requires: HIP-0139
capability: finance
---

# HIP-1001: Finance — Unified Accounting, Double-Entry Ledger & AI Bookkeeping Standard

## Abstract

`/v1/finance` (formerly `/v1/books` and `/v1/ledger`, now unified under the `finance` capability) is the canonical accounting, double-entry general ledger, and AI bookkeeping standard across the Hanzo application ecosystem (App #82 in HIP-1418). It provides a chart of accounts, an append-only double-entry general ledger, commerce synchronization, bank feed ingestion and reconciliation, receipt/invoice OCR and voucher drafting, vendor categorization rules, financial statements (Trial Balance, P&L, Balance Sheet, Contribution), and a read-only AI Bookkeeper natural-language inquiry surface.

This HIP defines the API contract, ecosystem boundaries (with Commerce, Treasury, Tax, Admin, Analytics, and Autonomous Agents), and the core invariants that make every figure audit-grade: **Finance records money it never moves, every posting balances in exact integer minor units or is refused, and the AI Bookkeeper may propose vouchers and narrate metrics but may never fabricate a number or post without review.**

## Motivation

Operational money surfaces — Commerce (`HIP-1220`) and Treasury (`HIP-1221`) — move funds, hold customer balances, and manage reserves, while Analytics (`HIP-1405`) projects operational KPIs. None of them is an audit-grade accounting system of record: a chart of accounts, an append-only double-entry general ledger, GAAP/IFRS accrual and revenue recognition (ASC 606), bank reconciliation, vendor expense classification, and period-locked trial balances.

Equally, modern accounting software cannot rely on manual data entry alone. Organizations need an **AI Bookkeeper** embedded directly on top of the Finance APIs — scanning receipts and invoices into balanced draft vouchers, surfacing ambiguous transactions in a clarifying-question queue, learning vendor-to-account rules, and answering natural-language financial questions — without weakening accounting controls or allowing an LLM to hallucinate figures or move money.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as
in RFC 2119.

### 1. Canonical API Surface (`/v1/finance/*`) and Client Naming

Every Finance, Accounting, and AI Bookkeeping endpoint MUST be served under the unified `/v1/finance` prefix (manifest capability `Name: "finance"`, package `books`, `Prefixes: []string{"/v1/finance"}`). Legacy `/v1/books/*` and `/v1/ledger/*` routes are retired (`404`) and MUST NOT be mounted or referenced in new clients; client SDKs and consoles (including `HIP-1320` Admin Console) MUST expose this surface exclusively as `FinanceApi`.

The twenty-one canonical routes span six functional domains:

| Domain | Method & Path | Purpose |
| :--- | :--- | :--- |
| **Statements & GL** | `GET /v1/finance/accounts` | Chart of accounts (Assets, Liabilities, Equity, Revenue, COGS, Expenses) |
| | `GET /v1/finance/gl` | Append-only general ledger entries |
| | `GET /v1/finance/trial` | Trial balance (proves `Σdebit == Σcredit`) |
| | `GET /v1/finance/pnl` | Profit & Loss (Income Statement) |
| | `GET /v1/finance/position` | Balance Sheet (Statement of Financial Position) |
| | `GET /v1/finance/metrics` | Summary financial metrics (revenue, burn, margin, cash, runway) |
| | `GET /v1/finance/contribution` | Contribution margin and unit economics breakdown |
| | `GET /v1/finance/export` | Audit-ready ledger and statement export (CSV/JSON) |
| **Commerce Sync** | `POST /v1/finance/sync` | Idempotent sync of `HIP-1220` Commerce orders, invoices, credits, refunds, and payouts into GL |
| **AI Bookkeeper: Scan & Intake** | `POST /v1/finance/scan` | Raw-byte upload (`openapi.Binary`) of receipt/invoice image or PDF; returns extracted fields + **proposed balanced voucher** (does NOT post) |
| | `POST /v1/finance/scan/book` | Books a human-reviewed (optionally edited) voucher; idempotent on `scanId` |
| | `GET /v1/finance/inbox` | Unsorted document/intake queue |
| | `POST /v1/finance/inbox` | Raw-byte document ingestion into intake queue (`openapi.Binary`) |
| **Bank Feeds & Reconciliation** | `POST /v1/finance/bank/import` | Raw-byte bank statement import (CSV/OFX/PDF via `rsc.io/pdf`, `openapi.Binary`) |
| | `POST /v1/finance/bank/sync` | Read-only bank feed sync (Plaid / Teller via KMS credentials) |
| | `GET /v1/finance/bank/transactions` | Imported bank feed transactions |
| | `GET /v1/finance/bank/unreconciled` | Unmatched bank lines pending reconciliation |
| **Transactions, Vendors & Rules** | `GET /v1/finance/transactions` | Filterable booked ledger feed (`from`, `to`, `category`, `vendor`) |
| | `GET /v1/finance/vendors` | Vendor directory with bill counts, YTD spend, and auto-category rule |
| | `POST /v1/finance/rules` | Create/update deterministic vendor → COA account auto-categorization rule |
| **AI Bookkeeper: Inquiry** | `POST /v1/finance/ask` | Grounded natural-language financial Q&A returning `{answer, figures, followups, sources}` |
| | `GET /v1/finance/questions` | AI Bookkeeper clarifying-question queue for ambiguous expenses or unmapped items |

Twenty operations are JSON-typed in `plugin/books/openapi.json`; the three raw-byte upload operations (`POST /v1/finance/scan`, `POST /v1/finance/inbox`, and `POST /v1/finance/bank/import`) MUST declare `openapi.Binary`, and every served route MUST be accounted for in `apps/books/projection_test.go` so no route can go unlisted.

### 2. Pricing, Metering, and Event Discipline

Every Finance route is **free** (`Price: cloud.Free` in `plugin/books/main.go:21`) — core accounting and bookkeeping MUST NOT be paywalled or metered per query. Finance emits standard request spans for observability and publishes no customer-facing financial mutation webhooks directly (authoritative payment events originate in `HIP-1220` Commerce and `HIP-1221` Treasury).

### 3. Stage & Upstreams

Finance is a first-class business application in the unified Hanzo App Ecosystem (App #82 in `HIP-1418`, `Stage: Beta` in `manifest/apps.go`, `HIP-0139 §8`).

Embedded upstream libraries and connectors:
- `rsc.io/pdf` (BSD-3-Clause): PDF text extraction for bank statement and invoice import (`apps/books/import_pdf.go`).
- Plaid and Teller connectors (`apps/books/plaid.go`, `apps/books/teller.go`): hand-written **read-only** bank feed clients with credentials stored exclusively in Hanzo KMS.

### 4. Core Accounting & Bookkeeping Invariants

#### 4.1 It records money; it never moves money

Three sources post into the ledger: the platform's own Commerce transaction feed (`POST /v1/finance/sync`), a read-only bank feed (`bank/import`, `bank/sync`), and a human-reviewed receipt/invoice capture (`POST /v1/finance/scan/book`). All three MUST land through one choke point, `store.post` (`apps/books/store.go:238`), and NONE of them may mint a deposit, issue a credit, or initiate a payout (`apps/books/books.go:14-19`).

**Invariant: Finance can restate and reconcile money; it can never create or transfer it.** Any future posting source (e.g. payroll, ERP, or DAO expenditure feeds under `HIP-1473`) MUST pass through the same choke point with zero authority to move funds.

#### 4.2 Exact integer minor units & balanced vouchers

Every posting is a set of voucher legs denominated in exact integer minor units (e.g., USD cents). Floating-point arithmetic is FORBIDDEN (`apps/books/gl.go:11-14`).

The posting pipeline is pure and database-free (`apps/books/gl.go:55-65`):
1. Merge legs targeting the same COA account.
2. Reduce each leg to a single non-negative debit or credit side.
3. Absorb at most a bounded round-off allowance (1–2 minor units from upstream splits).
4. Assert `Σdebit == Σcredit`. Any residual exceeding the allowance MUST fail closed and MUST NOT be silently plugged against equity (`apps/books/gl.go:17-21`).

Idempotency is enforced on `(sourceKind, sourceID)` (and `scanId` for scanned vouchers): replaying a sync, bank import, or booking request is a safe no-op rather than a duplicate posting.

#### 4.3 Append-only ledger & GAAP/IFRS period discipline

Posted ledger entries are immutable. Corrections MUST be recorded as balanced reversing or adjusting entries rather than in-place mutations or deletions, preserving a complete audit trail compatible with US GAAP (including ASC 606 revenue recognition), IFRS, and external audit export (`/v1/finance/export`).

#### 4.4 Physical per-org and live/sandbox isolation

Every request resolves the caller's organization from the validated IAM principal (`HIP-0026`), never from an untrusted request parameter (except SuperAdmin cross-org operator scopes under `HIP-1320`). Each organization's ledger is stored in its own isolated database file, with sandbox/test books in a second, separate file (`apps/books/books.go:22-26`, `44-47`). Test-mode activity CANNOT pollute live financial statements, and a query defect CANNOT leak another organization's books.

#### 4.5 AI Bookkeeper controls (grounded read-only Q&A + human-in-the-loop posting)

The AI Bookkeeper operates under two strict safety boundaries:
1. **Grounded inquiry (`POST /v1/finance/ask`)**: Numeric metrics MUST be computed deterministically from the ledger before any LLM invocation. The language model MAY rephrase prose, synthesize narrative explanations, and suggest follow-up questions (`apps/books/ask.go:4-16`), but MUST NEVER fabricate or alter a number. When no model is configured or available, identical deterministic figures MUST still be returned. The inquiry path is strictly read-only and MUST NOT hold write handles to the posting path.
2. **Receipt/invoice drafting (`POST /v1/finance/scan` → `POST /v1/finance/scan/book`)**: Scanning an uploaded receipt, bill, or invoice extracts vendor, date, line items, currency, and tax and proposes a balanced double-entry voucher (using learned `/v1/finance/rules` where present). Scanning MUST NOT post directly to the GL; an authorized human operator (or an explicitly policy-bounded approval workflow under `HIP-1473`) MUST review and commit via `POST /v1/finance/scan/book`. Ambiguous items surface in `GET /v1/finance/questions`.

#### 4.6 Bank credentials live in KMS or the operation fails closed

Third-party bank connector tokens (Plaid/Teller) MUST be stored and retrieved exclusively through Hanzo KMS (`HIP-0018` / `HIP-0136`) and MUST NOT be persisted inside the ledger database. A deployment without KMS configured MUST fail every credentialed bank operation closed (`apps/books/books.go:55-59`).

### 5. Unified App Ecosystem Integration

Finance (`HIP-1001`) serves as the shared accounting backbone across Hanzo's unified app ecosystem:

| Ecosystem Standard | Role | Contract with HIP-1001 Finance |
| :--- | :--- | :--- |
| **HIP-1220 (Commerce)** | Merchant billing, orders, subscriptions, invoices, credits, payouts | Authoritative revenue/payout event producer; synced idempotently via `POST /v1/finance/sync`. |
| **HIP-1221 (Treasury)** | Reserve fund, custody, yield, and multi-rail settlement | Moves and holds reserves; reconciles balances against Finance GL accounts without circular authority. |
| **HIP-1338 (Tax & W-9/1099)** | Informational returns, W-9 collection, 1099-NEC / 1099-K / VAT | Consumes verified vendor YTD spend (`/v1/finance/vendors`), payee ledger totals, and period-end exports. |
| **HIP-1320 (Admin Console)** | Operator console (`admin.hanzo.ai`) | Renders the unified Finance & AI Bookkeeper workspace at `/finance` (`Overview`, `Scan`, `Inbox`, `Transactions`, `Vendors`, `Ask`, `Questions`) backed by `FinanceApi`. |
| **HIP-1405 (Unified Global Analytics)** | ClickHouse operational & executive BI rollups | Projects Finance ledger states (`state_org_books`, `fact_commerce_ledger`, `rollup_mrr_daily`) for real-time dashboards while keeping SQL GL authoritative. |
| **HIP-1418 (99-App Catalog)** | Unified app suite (App #82 *Hanzo Accounting*) | Publishes Finance & AI Bookkeeper as a standalone tenant app and embedded capability across all workspace apps. |
| **HIP-1473 & HIP-1103 (Agents & Audit)** | Bounded autonomous expenditure & tamper-evident audit | Agentic or DAO expenditures bounded by constitution/approval caps record immutable double-entry vouchers in Finance and hash-chained audit logs in Audit. |

### 6. What this standard refuses

- **No unreviewed direct GL mutation.** Postings enter exclusively through the three declared, idempotent sources via `store.post`.
- **No floating-point money.** Amounts are integer minor units or they are rejected.
- **No cross-org leakage.** Tenant isolation is physical, resolved from the validated principal.
- **No model-sourced figures or autonomous unreviewed posting.** The AI Bookkeeper narrates deterministic figures and drafts balanced vouchers for review.

## Rationale

The alternative to a single posting choke point (`store.post`) is letting Commerce sync, bank reconciliation, and receipt scanning write ledger rows independently. Multiple writers inevitably drift on rounding, idempotency, or balance checks — and a single unbalanced entry invalidates the trial balance.

The alternative to unifying Accounting, Ledger, and AI Bookkeeping under `/v1/finance/*` is fragmenting statements, bank feeds, tax preparation, and AI bookkeeping across separate incompatible services (`/v1/books`, `/v1/ledger`, third-party SaaS). Unifying them behind `HIP-1001` ensures every Hanzo application — from Admin Console and Commerce to Tax Compliance and Autonomous Agents — shares one exact, balanced, audit-ready source of truth.

## Security Considerations

An accounting defect can fail in two catastrophic ways: a posting path with authority to move funds turns a bookkeeping bug or prompt injection into minted money, and a tenancy bug exposes a company's complete revenue, vendor, and payroll structure.

- **Separation of recording from settlement**: Finance holds zero mint/transfer capability (`apps/books/books.go:14-19`), neutralizing prompt-injection or OCR-spoofing attempts against the AI Bookkeeper.
- **Physical tenancy isolation**: Per-org and live/sandbox database separation prevents cross-tenant disclosure even under query defects.
- **KMS-isolated bank credentials**: Compromising a ledger backup never yields Plaid or Teller access tokens.
- **Deterministic grounding for AI**: Because `POST /v1/finance/ask` computes figures deterministically and holds read-only access, an adversarial prompt in a receipt memo or user question cannot corrupt ledger state or forge financial statements.

## References

- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity & Access Management (IAM)
- [HIP-0135](./hip-0135-what-is-public.md) — What Is Public
- [HIP-0139](./hip-0139-capability-manifest.md) — Capability Manifest
- [HIP-1103](./hip-1103-audit-tamper-evident-trail.md) — Audit Tamper-Evident Trail
- [HIP-1220](./hip-1220-commerce-the-merchant-half.md) — Commerce — The Merchant Half
- [HIP-1221](./hip-1221-treasury-the-reserve-fund.md) — Treasury — The Reserve Fund
- [HIP-1320](./hip-1320-admin-the-operator-console.md) — Admin — The Operator Console
- [HIP-1338](./hip-1338-tax-informational-returns-and-w9-compliance.md) — Tax Informational Returns & W-9 Compliance
- [HIP-1405](./hip-1405-unified-global-analytics.md) — Unified Global Analytics
- [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md) — Hanzo AI Application Catalog (App #82)
- [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) — Hanzo Mesh Collective Intelligence Civilization

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
