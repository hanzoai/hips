---
hip: 1493
title: "HMEM and .mem — Pure-PQ ML-DSA-65 Memory Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0 Interoperability"
author: Hanzo AI
type: Standards Track
category: Core
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-12-21
requires: HIP-0005, HIP-0043, HIP-0106, HIP-0118, HIP-0129, HIP-0519, HIP-0526, HIP-1488, HIP-1489, HIP-1492
---

# HIP-1493: HMEM and .mem — Pure-PQ ML-DSA-65 Memory Provenance, Signed Recall Receipts, Verbatim Quote Gate, and MIF 1.0 Interoperability

## Abstract

This proposal standardizes the cryptographic integrity, anti-poisoning, knowledge-compilation, observability, and cross-ecosystem interoperability protocol for **Hierarchical Memory (`HMEM`)** and **`.mem` episodic commit DAGs** across Hanzo Cloud (`hanzoai/cloud`) and the native Rust agent harness (`hanzoai/gen`). Building on [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) (continuous learning control plane) and [HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md) (`.hmem` binary banks), HIP-1493 specifies four shipped, independently verified primitives:

1. **Pure-PQ `ML-DSA-65` Signed Memory Audit Chains & Signed Recall Receipts**: Per-memory SHA-256 hash chains and canonical recall receipts signed with FIPS 204 `ML-DSA-65` under domain-separated contexts (`hanzo.memory.audit.v1`, `hanzo.memory.recall.v1`), verified fail-closed across O11y (`apps/o11y`), Science (`apps/science`), and Research (`apps/research`) ledgers.
2. **Content-Addressed Anti-Poisoning `.mem` Commit DAG & Session Injection Ledger**: Immutable commits (`commit_hash = SHA256(memory_id | version | content | metadata | ts)` with `parent_hash`), non-destructive signed `revert`, and a `session_memory_injections` forensic index for instant blast-radius tracing.
3. **Hard Verbatim-Span Quote Verification Gate & Query-Time Backlinks**: A deterministic compilation firewall rejecting (`422`) any compiled semantic skill or knowledge record whose claims lack a valid episodic `source_memory_id`, a byte-exact verbatim substring `quote`, matching byte offsets, or secret/policy-injection hygiene — paired with dynamically derived query-time backlinks (`links_to`, `cites`, `supersedes`).
4. **MIF 1.0 JSON-LD Interoperability**: Lossless, schema-valid Memory Interchange Format (`MIF 1.0`, `@context: https://mif-spec.dev/ns/context.jsonld`) export and import using deterministic RFC 4122 UUIDv5 URNs (`urn:mif:<uuid5>`), fail-closed `vault` redaction, and `zoo:bank_namespace` metadata for interoperability with MNEMOS and `zoo.network` memory banks.

## Motivation

Persistent agent memory without cryptographic provenance creates three severe operational failures:

1. **Silent memory poisoning and untraceable blast radius**: If an attacker injects a corrupted instruction or fabricated fact into long-term memory, mutable key-value stores cannot prove which commit introduced it, which agent sessions recalled it, or revert it cleanly without destroying forensic history.
2. **Hallucinated skill compilation**: When an LLM summarizes episodic logs into reusable semantic skills, paraphrasing silently mutates parameters, drops safety caveats, or fabricates citations that pass plausibility checks while failing factual verification.
3. **Spoofable telemetry and ecosystem lock-in**: Self-reported observability flags (`memory_verified=true`) cannot be trusted without cryptographic receipt verification at the span sink, and proprietary JSON dumps lock user memories away from open memory ecosystems such as MNEMOS and `zoo.network`.

HIP-1493 closes all three gaps with deterministic, post-quantum-native verification that is already implemented and benchmarked in `hanzoai/cloud` (PR `#459`) and `hanzoai/gen` (PR `#82`).

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Pure-PQ `ML-DSA-65` Audit Chain and Signed Recall Receipts

#### §1.1 Cryptographic Primitive and Domain Separation

Cloud memory provenance MUST use NIST FIPS 204 **`ML-DSA-65`** (implemented in Go 1.27.1 stdlib `crypto/mldsa` in `hanzoai/cloud/sdk/memproof`, zero external dependencies) with mandatory domain-separated signing contexts:

| Context String | Bound Payload |
| :--- | :--- |
| `hanzo.memory.audit.v1` | Per-memory audit chain entry digest |
| `hanzo.memory.recall.v1` | Canonical recall receipt digest |

Offline local CLI runtimes (`hanzoai/gen`) MAY additionally emit Ed25519 offline recall receipts (`ring::signature`) with domain-separated canonical JSON and per-receipt salts when operating without a cloud KMS/ML-DSA signer; cloud ingestion and Science/O11y verification MUST record the signature algorithm explicitly and enforce `ML-DSA-65` for cloud-attested provenance.

#### §1.2 Per-Memory Hash Chain

Every mutation to a memory object (`create`, `update`, `delete`, `revert`, `compile`) MUST append an audit entry chained to the prior entry:

```text
entry_hash = SHA-256(prev_entry_hash || "\n" || canonical_payload)
sig        = ML-DSA-65.Sign(sk, ctx="hanzo.memory.audit.v1", msg=entry_hash)
```

When `audit_required=true` (the normative default), the memory write and audit append MUST execute inside a single transactional boundary; any signing or append failure MUST roll back the memory write fail-closed.

Canonical endpoints:
- `GET /v1/memory/audit/:id` — retrieves the ordered signed audit chain for memory `:id`.
- `POST /v1/memory/audit/:id/verify` — independently recomputes hash links and verifies every `ML-DSA-65` signature from genesis to head.

#### §1.3 Signed Recall Receipts

Every retrieval response from `POST /v1/memory/search` and `POST /v1/knowledge/search` MUST attach a `RecallReceipt` committing to:

```text
receipt_digest = SHA-256(canonical_json({
  query_hash,
  hits: [(memory_id, commit_hash, rank, score), ...],
  timestamp,
  tenant,
  session_id
}))
sig = ML-DSA-65.Sign(sk, ctx="hanzo.memory.recall.v1", msg=receipt_digest)
```

Canonical endpoints:
- `POST /v1/memory/receipts/verify` — verifies canonical digest and `ML-DSA-65` signature, returning typed failure reason codes on tamper.
- `GET /v1/memory/receipts` and `GET /v1/memory/receipts/:id` — retrieves stored recall receipts within tenant scope.

#### §1.4 Fail-Closed O11y, Science, and Research Ledger Projection

1. **O11y Span Sink (`apps/o11y`)**: When a memory recall event (`gen_ai.system = "hanzo.memory"`) arrives at the O11y span sink, the sink MUST strip any client-supplied verification flags and independently verify the embedded `ML-DSA-65` recall receipt fail-closed before stamping `gen_ai.hanzo.memory.verified = "true"` and ordered `gen_ai.hanzo.memory.commits` onto the span.
2. **Science Operations (`apps/science`)**: `POST /v1/science/operations` MUST validate attached `memoryReceipts` fail-closed (returning `422 Unprocessable Entity` on any tampered or unknown receipt); `GET /v1/science/runs/:run_id` MUST expose aggregated `memoryReceiptIds` and ordered `memoryCommits`.
3. **Research Input Verification (`apps/research`)**: `POST /v1/research/verify-input` MUST independently verify embedded `memory_receipts` on filed run receipts and emit cryptographic `memory_provenance` proof records.

### §2 Content-Addressed Anti-Poisoning `.mem` Commit DAG

#### §2.1 Immutable Commit Model

Every episodic `.mem` record stores an append-only directed acyclic graph (DAG) of content-addressed commits:

```text
commit_hash = SHA-256(memory_id || "|" || version || "|" || content || "|" || canonical_metadata || "|" || timestamp)
```

Each commit records `parent_hash` and `change_type ∈ {create, update, delete, revert, compile}`. History MUST NEVER be rewritten in place: reverting a poisoned commit appends a new signed `revert` commit whose content restores the target ancestor while preserving the poisoned commit for forensic audit.

Canonical HTTP surface (`hanzoai/cloud`):
- `POST /v1/memory/commits`
- `GET /v1/memory/commits/:id/log`
- `GET /v1/memory/commits/:id/diff`
- `GET /v1/memory/commits/:id/checkout/:hash`
- `POST /v1/memory/commits/:id/revert`

Canonical Rust CLI surface (`hanzoai/gen`):
- `gen memory status | commit | log | diff | checkout | revert | verify-dag | injections | compile-skill | recall | verify-receipt | export-mif | import-mif`

#### §2.2 Session Injection Forensic Ledger

Whenever a memory commit is injected into an agent prompt or context window, the runtime MUST record `(session_id, memory_id, commit_hash, receipt_id, timestamp)` in `session_memory_injections` (cloud SQLite/OrgStore via `POST /v1/memory/injections`, `GET /v1/memory/injections?session_id=&memory_id=&commit_hash=&receipt_id=`; local JSONL `session_memory_injections.jsonl` in `hanzoai/gen`). Querying by a poisoned `memory_id` or `commit_hash` MUST return the complete `affected_sessions` list for deterministic blast-radius containment.

### §3 Four-Tier Local/Cloud Hierarchy (`hanzoai/gen` + `hanzoai/engine`)

Local and cloud runtimes compose `.mem` provenance across four operational tiers aligned with [HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md) and [HIP-1491](./hip-1491-zen8-neural-moe.md):

| Tier | Runtime Surface | Integrity Mechanism |
| :--- | :--- | :--- |
| **Tier 0** | Token Window (`--qsa-unlimited-window`, `--qsa-prefill-chunk` power of 2 in `256..=131072`) | Bounded active memory (`24.97 GiB` flat `8K -> 131K` tokens measured on `hanzoai/engine`); omitted from default JSON payloads so baseline calls stay byte-identical |
| **Tier 1** | Fast-State Boundary (`--zen8-overlay` / `HMEM` header verification) | Fail-closed binary `HMEM` magic/version/namespace or `.safetensors` framing verification before attaching scoped headers |
| **Tier 2** | Episodic `.mem` Commit DAG (`EpisodicDagStore` / `apps/knowledge`) | Content-addressed `commit_hash` chain, secret/policy-mutation guard, `session_memory_injections` ledger |
| **Tier 3** | Compiled Semantic Skills & Knowledge Records | Mandatory verbatim-span quote gate (§4) + signed recall receipts (§1.3) + MIF 1.0 interop (§5) |

### §4 Verbatim-Span Quote Verification Gate and Query-Time Backlinks

Compiled semantic skills and knowledge records follow a strict lifecycle: `draft -> verified -> published`, guarded by optimistic `content_hash` locking (`409 Conflict` on stale hash). Any manual edit to a `verified` or `published` record MUST unconditionally demote its status back to `draft`.

Before any draft MAY transition to `verified` or enter active retrieval, the deterministic **Verbatim-Span Quote Gate** (`memproof.ValidateCompiledDrafts` in Go; `verify_compiled_skill` in Rust) MUST verify every claim:

1. The compiled record contains at least one claim (empty claim lists fail closed with `422`).
2. Every claim names an existing, non-tombstoned `source_memory_id` within the caller's tenant scope.
3. Every claim's `quote` is a **byte-exact contiguous substring** of the referenced episodic source commit's content, with exact matching `(byte_start, byte_end)` offsets when provided. Paraphrased, hallucinated, or altered quotes MUST be rejected (`422`).
4. Neither the compiled body nor any quote contains leaked secrets or untrusted policy-mutation prompt-injection patterns ([HIP-1492](./hip-1492-nio-deterministic-policy-guard.md)).

To eliminate stale materialized edge tables, incoming graph references (`links_to`, `cites`, `supersedes`) MUST be derived dynamically at query time (`GET /v1/memory/compiled/:id/backlinks`).

### §5 MIF 1.0 JSON-LD Interoperability

To prevent memory vendor lock-in and enable direct interoperability with NCZ MNEMOS and `zoo.network` memory banks, HMEM runtimes MUST implement **MIF 1.0** (`GET /v1/memory/mif/export`, `POST /v1/memory/mif/import`; `gen memory export-mif`, `gen memory import-mif`):

- `@context`: `"https://mif-spec.dev/ns/context.jsonld"`
- `@type`: `"Concept"`
- Deterministic RFC 4122 UUIDv5 URN: `urn:mif:<uuid5>` (byte-compatible with MNEMOS CHARON).
- Namespace preservation via `zoo:bank_namespace` metadata.
- **Fail-closed vault redaction**: records tagged `vault` or containing secret markers MUST be redacted before export; import MUST re-run the commit DAG integrity and secret/policy guards.

### §6 Measured Verification Receipts

#### §6.1 Hanzo Cloud (`hanzoai/cloud#459`, Go 1.27.1 `crypto/mldsa`, `darwin/arm64` Apple M1 Max)

| Benchmark (`go test -run=^$ -bench=. -benchmem -benchtime=1s`) | Iterations | Latency | Throughput | Alloc / op | Result |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `BenchmarkMLDSA65AuditChainAppend-10` | 2,614 | 4,399.09 us/op | 227.3 ops/s | 14,102 B (13 allocs) | Pure-PQ ML-DSA-65 chain hash + sign |
| `BenchmarkSQLiteCommitAndMLDSA65AuditAppend-10` | 680 | 3,114.95 us/op | 321.0 ops/s | 19,145 B (132 allocs) | SQLite WAL tx commit + ML-DSA-65 audit append |
| `BenchmarkMLDSA65RecallReceiptSign-10` | 242 | 7,561.77 us/op | 132.2 ops/s | 14,421 B (16 allocs) | 5-hit canonical digest + ML-DSA-65 sign |
| `BenchmarkMLDSA65RecallReceiptVerify-10` | 8,275 | 600.94 us/op | 1,664.1 ops/s | 8,789 B (16 allocs) | 5-hit canonical digest + ML-DSA-65 verify |
| `BenchmarkValidateCompiledDraftsValid-10` | 3,087,571 | 0.494 us/op | 2,023,472 ops/s | 0 B (0 allocs) | 3-claim verbatim byte-substring check |
| `BenchmarkValidateCompiledDraftsAdversarialReject-10` | 2,107,267 | 0.708 us/op | 1,411,831 ops/s | 264 B (5 allocs) | 100% rejection (2,107,267/2,107,267) across paraphrase, unknown ID, prompt injection, empty claims |
| `BenchmarkMIF10RoundTrip-10` | 6,697 | 491.03 us/op | 2,036.5 ops/s | 37,451 B (40 allocs) | Full MIF 1.0 JSON-LD export + import + hash + quote gate + ML-DSA-65 verify |

#### §6.2 Hanzo Gen (`hanzoai/gen#82`, Rust)

- End-to-end 4-tier `.mem` DAG + verbatim-span firewall + MIF 1.0 workflow verified at **827 ops/s**, with **719 unit tests + 37 integration tests across 12 suites PASS (0 failed)** and `cargo clippy --all-targets -- -D warnings` clean.
- Cross-system MIF 1.0 round-trip validated against MNEMOS 8.0.3 official `mif.schema.json`: **24/24 concepts schema-valid, 24/24 byte-identical `urn:mif:<uuid5>`, 24/24 lossless content, 1/1 vault redacted**.

## Rationale

- **Why Pure-PQ `ML-DSA-65` in stdlib Go rather than classical ECDSA?** Agent memory audit chains and Science Ledger receipts are archival provenance records subject to harvest-now-decrypt-later / forge-later quantum threats. Native FIPS 204 `crypto/mldsa` eliminates third-party CGo dependencies while achieving 1,664.1 verifications/sec per benchmark run.
- **Why byte-exact verbatim quotes instead of LLM-as-judge grounding?** LLM judges are slow, non-deterministic, and vulnerable to semantic drift and prompt injection. A deterministic byte-substring check runs at 2.02M ops/s with 0 B/op allocation on valid drafts and achieves 100% rejection on ungrounded paraphrases.
- **Why query-time derived backlinks?** Materialized backlink tables silently drift on partial failures or reverts; deriving edges at query time from immutable commits guarantees graph consistency.

## Security Considerations

- **Key compromise & domain confusion**: Reusing one signing key across audit chains and recall receipts without domain separation could allow cross-protocol signature replay. Explicit FIPS 204 contexts (`hanzo.memory.audit.v1`, `hanzo.memory.recall.v1`) prevent cross-domain replay.
- **O11y telemetry spoofing**: Clients can attach arbitrary JSON attributes to trace spans. Span sinks MUST strip untrusted `gen_ai.hanzo.memory.verified` tags before cryptographic verification and stamp them only after signature and digest checks succeed.
- **Indirect prompt injection via imported MIF bundles**: Importing external MIF 1.0 graphs from third-party memory banks is an untrusted input boundary. Importers MUST run secret redaction, Nio policy-mutation screening, and verbatim-span verification before admitting any imported record as a verified skill.
- **Tenant isolation**: Every commit hash, recall receipt, audit chain, and injection record is physically isolated inside per-org storage (`OrgStore`, [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)); cross-tenant `source_memory_id` lookups MUST fail closed.

## Backwards Compatibility

- Existing `.hmem` v1 binary weight banks ([HIP-1489](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md)) and `.hmempkg` v2 checkpoints ([HIP-1488](./hip-1488-hanzo-continuous-learning-architecture.md)) remain completely unchanged; HIP-1493 layers cryptographic provenance, `.mem` commit DAGs, quote firewalls, and MIF 1.0 interchange on top of the existing tenant `OrgStore` and `hanzoai/gen` CLI.
- Baseline inference requests without `--qsa-unlimited-window` or `--zen8-overlay` remain byte-identical.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0043: LLM Inference Engine Standard](./hip-0043-llm-inference-engine-standard.md)
- [HIP-0106: Cloud — Unified Hanzo Plugin Contract](./hip-0106-hanzo-plugin-contract.md)
- [HIP-0118: SuperAdmin and Tenant Isolation Model](./hip-0118-superadmin-and-tenant-isolation-model.md)
- [HIP-0129: Eval — The Judgment Plane](./hip-0129-eval-the-judgment-plane.md)
- [HIP-0519: One Identity Boundary](./hip-0519-one-identity-boundary.md)
- [HIP-0526: Semantic Memory](./hip-0526-semantic-memory.md)
- [HIP-1488: Hanzo Continuous Learning Architecture](./hip-1488-hanzo-continuous-learning-architecture.md)
- [HIP-1489: Programmable Memory Banks (.hmem) and Decentralized Marketplace](./hip-1489-programmable-memory-banks-hmem-and-marketplace.md)
- [HIP-1491: Zen 8: Neural Mixture of Experts (Neural MoE) Architecture](./hip-1491-zen8-neural-moe.md)
- [HIP-1492: Nio — Deterministic Fail-Closed Policy Guard](./hip-1492-nio-deterministic-policy-guard.md)
- `hanzoai/cloud#459` (Pure-PQ `ML-DSA-65` memory audit chain, signed recall receipts, anti-poisoning DAG, verbatim quote gate & MIF 1.0)
- `hanzoai/gen#82` (Native Rust 4-tier hierarchical memory, `.mem` commit DAG, verbatim quote gate, Ed25519 recall receipts & MIF 1.0)
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (`ML-DSA`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
