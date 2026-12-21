---
hip: 1490
title: "Open Intelligence Standard (OIP) — Private Training, Sanitization, Encryption, Provenance & Resale"
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-20
requires: HIP-0001, HIP-0005, HIP-0026, HIP-0039, HIP-0043, HIP-0118, HIP-0129, HIP-0200, HIP-0210, HIP-1479, HIP-1480, HIP-1482, HIP-1486, HIP-1488
---

# HIP-1490: Open Intelligence Standard (OIP) — Private Training, Sanitization, Encryption, Provenance & Resale

## Abstract

This proposal defines the **Open Intelligence Standard (OIP)**, a vendor-neutral package format, fail-closed local sanitization gate, post-quantum authenticated encryption envelope (`.hmem.enc`), provenance attestation contract, and Hanzo L1 (`chainID 36963`) resale and blind-metering protocol for portable **Hierarchical Memory (HMEM)** artifacts (`.hmem` programmable memory banks, adapters, and curated training bundles). OIP establishes four explicit privacy and commerce tiers — `private`, `org`, `public`, and `metered`/`resell` — so individuals and enterprises can train domain intelligence locally with zero data egress, share sanitized open commons artifacts with verifiable decontamination proofs, or commercialize proprietary intelligence on-chain via `Market.sol` settled in `$AI` and governed by `$SI`. In `metered`/`resell` mode, encrypted `.hmem.enc` payloads decrypt exclusively inside authorized Proof-of-AI (PoAI) serving enclaves bounded by fail-closed `RequestMemoryScope` isolation, allowing buyers to pay per inference call without extracting raw weights.

## Motivation

Private domain adaptation and open model customization suffer from an unresolved tension between data privacy, verifiable provenance, and sustainable creator economics:

1. **Private training leakage**: Users training local memory banks or adapters on proprietary codebases, financial ledgers, or clinical notes risk silently baking PII, credentials, private keys, or verbatim passages into weights before sharing or deploying them.
2. **Unverifiable openness and benchmark contamination**: Shared model weights and memory banks frequently omit cryptographic corpus provenance, decontamination receipts against sealed evaluation suites, and regulatory training-data summaries (such as EU AI Act Article 53(1)(d) GPAI disclosures).
3. **All-or-nothing distribution**: Existing ecosystems force creators to choose between keeping intelligence strictly siloed or giving away raw weights for free with no enforceable resale royalties or weight-protected metered inference.
4. **Classical cryptography debt**: Wrapping commercial or organizational intelligence with classical RSA/ECDH or hybrid classical-PQ schemes leaves long-lived proprietary artifacts exposed to harvest-now-decrypt-later attacks.

HIP-1488 defines the Hanzo Continuous Learning Architecture and `.hmempkg` checkpoint archives, HIP-1480 defines the `$AI` / `$SI` dual-token stack, and HIP-1489 defines the `.hmem` binary memory bank container, MVCC `RequestMemoryScope` serving runtime, and canonical `Market.sol` settlement binding (`hanzoai/contracts`, `src/Market.sol`) on Hanzo L1 (`36963`). HIP-1490 specifies the vendor-neutral **Open Intelligence Standard (OIP)** lifecycle that wraps `.hmem` artifacts end to end: local fail-closed sanitization, `.hmem.enc` strict post-quantum authenticated envelopes (`ML-KEM-1024`), verifiable provenance and compliance manifests, and on-chain `Market.sol` (`KIND_HMEM`, `registerAsset`, `buyAsset`, `purchaseLicense`, `depositCredit`, `settleUsage`) buyout, transferable license resale with secondary royalties, and blind metered PoAI serving.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Vendor-Neutral Open Package Format (OIP Bundle v1)

An OIP bundle is a self-contained, vendor-neutral directory or deterministic archive (`tar`/`zip`) that any conforming trainer, verifier, or inference engine MAY produce and consume without proprietary cloud lock-in.

#### 1.1 Bundle File Layout

| File | Requirement | Purpose |
|:-----|:------------|:--------|
| `oip_manifest.json` | REQUIRED | Canonical OIP v1 manifest binding visibility, digests, lineage, compliance summary, and optional `Market.sol` registration parameters. |
| `<name>.hmem` or `<name>.hmem.enc` | REQUIRED (exactly one) | Plaintext `.hmem` memory bank (`public` or local unencrypted `private`) or authenticated encrypted `.hmem.enc` v1 envelope (`private`, `org`, `metered`, `resell`). |
| `sanitization_report.json` | REQUIRED for `public`, `metered`, `resell`; OPTIONAL for `private`, `org` | Fail-closed sanitization audit certificate containing ONLY aggregate counts, categories, canary verdict, and SHA-256 digests (zero raw PII or source text). |
| `decontam_certificate.json` | REQUIRED for `public`, `metered`, `resell`; RECOMMENDED for `private`, `org` | Dual decontamination proof committing to 13-gram and embedding similarity checks against sealed evaluation splits and active exclusion manifests. |
| `market_register_asset.json` | REQUIRED for `metered`, `resell`; OPTIONAL otherwise | Ready-to-submit `Market.sol::registerAsset` JSON parameter payload for Hanzo L1 (`36963`). |

#### 1.2 Canonical `oip_manifest.json` Schema

`oip_manifest.json` MUST be UTF-8 JSON containing the following normative fields:

| Field | Type | Normative Requirement |
|:------|:-----|:----------------------|
| `schema_version` | `string` | MUST be `"oip.manifest.v1"`. |
| `standard` | `string` | MUST be `"HIP-1490"`. |
| `asset_kind` | `string` | Closed artifact kind (e.g., `"hmem-bank"`, `"adapter"`, `"skill-pack"`, `"dataset-pack"`). |
| `visibility` | `enum string` | One of `"private"`, `"org"`, `"public"`, `"metered"`, `"resell"` (§2). |
| `payload_file` | `string` | Relative basename of the packaged `.hmem` or `.hmem.enc` payload file. |
| `encrypted` | `boolean` | MUST be `true` whenever `payload_file` ends in `.hmem.enc`; MUST be `true` for `org`, `metered`, and `resell`. |
| `content_sha256` | `string` (64-hex) | Exact lowercase SHA-256 digest of the plaintext `.hmem` payload bytes. |
| `artifact_sha256` | `string` (64-hex) | Exact lowercase SHA-256 digest of `payload_file` as stored in the bundle. |
| `parent_sha256` | `string` (`0x` + 64-hex) | Lineage commitment to the parent asset's `content_sha256` (`0x00...00` for root assets). |
| `base_model_sha256` | `string` (`0x` + 64-hex) | Exact SHA-256 of the base checkpoint weights reported by `/v1/learning/identity`. |
| `sanitization_sha256` | `string \| null` (64-hex) | Exact SHA-256 of canonical `sanitization_report.json`; MUST be non-null for `public`, `metered`, and `resell`. |
| `decontam_proof_sha256` | `string \| null` (64-hex) | Exact SHA-256 of `decontam_certificate.json`; MUST be non-null for `public`, `metered`, and `resell`. |
| `license_spdx` | `string` | SPDX identifier (e.g., `"Apache-2.0"`, `"CC-BY-4.0"`) or `"LicenseRef-..."`. |
| `license_partition` | `enum string` | One of `"open-permissive"`, `"commercial-metered"`, `"org-private"`, `"restricted-non-trainable"`. |
| `qualification_status` | `enum string` | Capped at `"candidate_consistent"` on local packaging; promotion to `"qualified_verified"` requires independent Eval/Safety gate (HIP-0129, HIP-0210) or A-Chain PoAI quorum attestation (HIP-1479). |
| `market_registration` | `object \| null` | Canonical `Market.sol::registerAsset` parameters (§5.2); REQUIRED for `metered` and `resell`. |
| `eu_ai_act_gpai_summary` | `object` | Structured EU AI Act Article 53(1)(d) GPAI training-data summary (§1.3). |

#### 1.3 EU AI Act GPAI Training-Data Summary (`eu_ai_act_gpai_summary`)

Every OIP manifest MUST include an `eu_ai_act_gpai_summary` object documenting:

- `template_version`: `"eu-ai-act-art53-1d-v1"`
- `provider`: declaring organization or individual identifier
- `data_modalities`: list of modalities (e.g., `["text", "code"]`)
- `data_sources_summary`: high-level provenance categories without exposing private source content
- `copyright_opt_out_respected`: boolean attestation
- `pii_sanitization_applied`: boolean (MUST equal `true` when `sanitization_sha256` is non-null)
- `sanitization_sha256` and `decontam_proof_sha256`: bound digests matching the top-level manifest

### 2. Four Privacy and Commerce Tiers

OIP defines four mutually exclusive visibility and commerce tiers (with `metered` and `resell` sharing the commercial on-chain settlement tier):

| Tier | `visibility` Value | Encryption & Key Management | Sanitization Gate | Network / Serving Contract |
|:-----|:-------------------|:----------------------------|:------------------|:---------------------------|
| **Tier 1 — Private** | `"private"` | Local-only AEAD + `ML-KEM-1024` key-wrap or local passphrase KDF (`scrypt` / `PBKDF2-HMAC-SHA256`) | RECOMMENDED locally; not required while strictly private | Zero network egress, zero telemetry, local single-tenant mount only |
| **Tier 2 — Organization** | `"org"` | Mandatory `.hmem.enc` multi-recipient `ML-KEM-1024` key-wrap to org/team public keys + Hanzo IAM ACL | RECOMMENDED (policy-enforced by org admin) | Mounted strictly within IAM-verified `org/<org-id>` `RequestMemoryScope` |
| **Tier 3 — Public Commons** | `"public"` | Plaintext `.hmem` (`Apache-2.0` / `CC-BY-4.0`) | **MANDATORY FAIL-CLOSED** (`share_safe == true`) | Open distribution with verified `content_sha256`, `sanitization_sha256`, and `decontam_proof_sha256`; mountable under `RequestMemoryScope::public_only()` |
| **Tier 4 — Metered / Resale** | `"metered"` or `"resell"` | Mandatory `.hmem.enc` wrapped to authorized PoAI serving enclave `ML-KEM-1024` public keys (or buyer `ML-KEM-1024` key upon buyout/license transfer) | **MANDATORY FAIL-CLOSED** (`share_safe == true`) | On-chain `Market.sol` on Hanzo L1 (`36963`) settled in `$AI`, governed by `$SI`; supports 1-of-1 buyout, transferable licenses with `royaltyBps`, and blind metered PoAI serving |

#### 2.1 Fail-Closed Tier Enforcement

Packagers, registries, and serving runtimes MUST enforce tier invariants fail-closed:

1. Packaging any artifact with `visibility in {"public", "metered", "resell"}` MUST be rejected (`SanitizationRequiredError`) unless a valid `sanitization_report.json` with `share_safe == true`, `canary_audit.passed == true`, and `decontam.passed == true` is present and matches `sanitization_sha256`.
2. Packaging any artifact with `visibility in {"org", "metered", "resell"}` MUST refuse plaintext `.hmem` output and require `.hmem.enc` authenticated encryption.
3. Private-tier local tooling MUST perform zero outbound network calls during sanitization, encryption, packaging, verification, or local inference.

### 3. Mandatory Fail-Closed Sanitization Gate

Before any corpus or `.hmem` artifact may cross from `private` into `public`, `metered`, or `resell`, it MUST pass a deterministic, fail-closed local sanitization pipeline.

#### 3.1 Required Detection and Redaction Classes

Conforming sanitizers MUST detect and replace every occurrence of the following classes with typed redaction tokens (`[REDACTED:<CATEGORY>]`) prior to training or packaging:

1. **Personal & Regulated Identifiers (PII / HIPAA)**:
   - U.S. Social Security Numbers (`SSN`), excluding invalid area/group/serial blocks.
   - Payment card numbers verified via the Luhn check digit (`CREDIT_CARD`), preventing false redaction of ordinary numeric identifiers.
   - Email addresses (`EMAIL`) and North American / international telephone numbers (`PHONE`).
   - IPv4 (`IPV4`) and validated IPv6 (`IPV6`) network addresses.
   - HIPAA Medical Record Numbers (`HIPAA_MRN`) and Dates of Birth (`HIPAA_DOB`).
2. **Secrets and Credentials**:
   - Multiline PEM private key blocks (`-----BEGIN ... PRIVATE KEY-----` through `-----END ... PRIVATE KEY-----`, `PEM_PRIVATE_KEY`).
   - JSON Web Tokens (`JWT`).
   - Prefixed API keys and service tokens (`sk-`, `ghp_`, `gho_`, `ghu_`, `ghs_`, `github_pat_`, `AKIA`, `hf_`, `hnz_`, `AIza`, `API_KEY`).
   - High-entropy secret tokens identified by Shannon entropy thresholds and secret assignment context (`HIGH_ENTROPY_SECRET`).
3. **Caller-Supplied Organizational Terms**:
   - Custom entity lists (`--redact-terms`: company names, client names, codenames, patient names, internal hostnames) matched case-insensitively longest-first (`CUSTOM_TERM`).

#### 3.2 Anti-Regurgitation Deduplication

To prevent verbatim memorization and training-data extraction attacks from `.hmem` sparse N-gram rows or low-rank deltas, the sanitizer MUST perform two-stage passage deduplication:

- **Exact deduplication**: whitespace-normalized, case-folded SHA-256 passage hashing drops all exact duplicate passages.
- **Near-duplicate deduplication**: word 5-gram shingle Jaccard similarity (with character n-gram fallback for short passages) drops passages exceeding the configured threshold (default `0.85`).

#### 3.3 Dual Benchmark Decontamination

Every training corpus bound to a shareable OIP bundle MUST pass dual decontamination against all sealed evaluation splits and the active exclusion manifest (e.g., `gpqa-exclusion-manifest-v1`):

1. **13-gram overlap check**: normalized word 13-grams from every passage are hashed (SHA-256) and intersected against sealed benchmark 13-gram hashes. Any single match MUST fail closed (`decontam.passed = false`, `share_safe = false`).
2. **Embedding similarity check**: semantic nearest-neighbor screening against sealed benchmark embeddings flags paraphrased benchmark leakage prior to promotion.

The resulting `decontam_certificate.json` commits `decontam_proof_sha256` without embedding any benchmark text or matched n-grams.

#### 3.4 Extraction Canary Self-Check (`audit_no_secrets_remain`)

After redaction and deduplication complete, the sanitizer MUST execute an independent post-sanitization verification scan (`audit_no_secrets_remain`) across the entire output corpus verifying that `0` unredacted secret, PII, HIPAA, PEM, JWT, Luhn card, high-entropy token, or custom-term patterns remain. Only when `remaining_findings == 0` AND `decontam.passed == true` MAY the sanitizer emit `"share_safe": true`.

#### 3.5 Zero-Leakage Audit Certificates

`sanitization_report.json` and `decontam_certificate.json` MUST NEVER contain raw PII, raw secret substrings, raw custom redaction terms, raw source passages, or raw sealed benchmark text. Reports MUST record ONLY:

- aggregate document/passage counts (`records_in`, `records_out`, `exact_duplicates_removed`, `near_duplicates_removed`),
- per-category redaction integer counters (`redaction_counts`),
- count and SHA-256 digest of custom redaction terms (`custom_terms_count`, `custom_terms_sha256`),
- canary audit pass/fail verdict and remaining category counts,
- decontamination pass/fail verdict, match count, n-gram width, and `decontam_proof_sha256`,
- corpus digests (`input_corpus_sha256`, `sanitized_corpus_sha256`), and
- boolean `share_safe`.

### 4. Post-Quantum Authenticated Envelope Format (`.hmem.enc` v1)

All encrypted OIP artifacts (`private` encrypted, `org`, `metered`, `resell`) MUST use the `.hmem.enc` v1 authenticated binary envelope (`OIP1`).

#### 4.1 Binary Wire Layout (`OIP1`)

All multi-byte integer fields in the `OIP1` envelope header are **big-endian**:

| Offset | Size (bytes) | Type | Field | Normative Value / Constraint |
|:-------|:-------------|:-----|:------|:-----------------------------|
| `0` | `4` | `[u8; 4]` | `magic` | Exact ASCII `"OIP1"` (`0x4F 0x49 0x50 0x31`) |
| `4` | `2` | `u16` BE | `version` | `1` |
| `6` | `1` | `u8` | `visibility` | `0=private`, `1=org`, `2=public`, `3=metered`, `4=resell` |
| `7` | `1` | `u8` | `cipher_id` | `1=AES-256-GCM`, `2=HMAC-SHA256-CTR` (Encrypt-then-MAC) |
| `8` | `1` | `u8` | `key_wrap_id` | `1=ML-KEM-1024-HKDF-SHA256`, `2=SCRYPT-SHA256`, `3=PBKDF2-HMAC-SHA256` |
| `9` | `1` | `u8` | `flags` | Reserved (`0`); decoders MUST reject unknown non-zero flags |
| `10` | `4` | `u32` BE | `aad_len` | Byte length of UTF-8 JSON authenticated header; MUST be `<= 1_048_576` (1 MiB) |
| `14` | `2` | `u16` BE | `nonce_len` | `12` for `AES-256-GCM`; `16` for `HMAC-SHA256-CTR` |
| `16` | `2` | `u16` BE | `tag_len` | `16` for `AES-256-GCM`; `32` for `HMAC-SHA256-CTR` |
| `18` | `8` | `u64` BE | `ciphertext_len` | Byte length of ciphertext; MUST be `<= 536_870_912` (512 MiB) |
| `26` | `aad_len` | UTF-8 JSON | `aad` | Canonical JSON envelope metadata & recipient key-wrap slots |
| `26 + aad_len` | `nonce_len` | bytes | `nonce` | Fresh CSPRNG nonce per encryption |
| `...` | `ciphertext_len` | bytes | `ciphertext` | Encrypted `.hmem` payload |
| `...` | `tag_len` | bytes | `tag` | Authentication tag covering fixed 26-byte prefix + `aad` + `nonce` + `ciphertext` |

Decoders MUST validate exact total file length (`26 + aad_len + nonce_len + ciphertext_len + tag_len == file_len`) before allocating payload buffers.

#### 4.2 Strict Post-Quantum Key Wrapping (`ML-KEM-1024`)

Per HIP-0005 and HIP-1486, OIP enforces **strict post-quantum cryptography** with zero classical asymmetric fallback:

- **`org`, `metered`, and `resell` envelopes (`key_wrap_id = 1`)**: A fresh 256-bit Data Encryption Key (`DEK`) encrypts the payload. For each authorized recipient (org team key, buyer key, or measured PoAI enclave key), the packager performs FIPS 203 **`ML-KEM-1024`** encapsulation (`1568`-byte public key, `1568`-byte KEM ciphertext, `32`-byte shared secret), derives a 256-bit key-encryption key (`KEK = HKDF-SHA256(shared_secret, salt=recipient_pk_sha256, info="oip.mlkem1024.wrap.v1")`), and wraps `DEK` under AEAD into a recipient entry inside `aad.key_slots[]`. Hybrid classical-PQ schemes (such as X-Wing) and classical RSA/ECDH key wraps MUST NOT be used.
- **Local-only `private` envelopes (`key_wrap_id = 2` or `3`)**: MAY derive the 256-bit `DEK` directly from a local passphrase using `scrypt` (`N >= 2^15, r = 8, p = 1`) or `PBKDF2-HMAC-SHA256` (`>= 200_000` iterations) with a fresh 16-byte random salt stored in `aad.kdf`. Symmetric 256-bit ciphers (`AES-256-GCM`, `HMAC-SHA256-CTR`) provide 128-bit post-quantum security against Grover's algorithm.

#### 4.3 Authenticated Cipher Suites and Tamper Fail-Closed Rule

Two authenticated symmetric cipher suites are standardized:

1. **`AES-256-GCM` (`cipher_id = 1`)**: AEAD over `ciphertext` with associated data `fixed_prefix_26B || aad`.
2. **`HMAC-SHA256-CTR` (`cipher_id = 2`, Encrypt-then-MAC)**: Pure-stdlib interoperable fallback requiring zero native crypto dependencies. `enc_key` (32 B) and `mac_key` (32 B) are derived via HKDF-SHA256 from `DEK` and `nonce`; keystream blocks are `SHA-256(enc_key || nonce || u64_be(block_index))`; authentication tag is `HMAC-SHA256(mac_key, "OIP1-MAC\0" || fixed_prefix_26B || aad || nonce || ciphertext)`. Decoders MUST verify the MAC in constant time before decrypting any byte.

Any 1-bit modification to the fixed prefix, `aad`, `nonce`, `ciphertext`, or `tag` MUST fail closed immediately and emit zero plaintext bytes.

### 5. On-Chain Commerce, Resale Royalties, and Blind Metered PoAI Serving

#### 5.1 Dual-Token Economic Architecture (`$AI` Settlement, `$SI` Governance)

Commercial OIP assets (`visibility in {"metered", "resell"}`) settle on **Hanzo L1 (`chainID 36963`, RPC `/v1/chain/hanzo/rpc`)** under strict post-quantum transaction execution (`ML-DSA-65`, EIP-2718 type `0x50`, zero `ecrecover`) following HIP-0001 and HIP-1480:

- **`$AI`** settles all commercial flows: 1-of-1 buyouts, transferable license purchases and secondary resales, secondary creator royalties, prepaid per-call metering escrow, and PoAI serving-node compute payouts. All disbursements MUST use pull-payment accounting (`claimable[addr]` + `withdraw()`) to prevent reentrancy and push-payout griefing.
- **`$SI`** (`veSI` -> `Governor` -> `Timelock`) governs protocol parameters: authorized PoAI receipt settlers, maximum protocol fee caps, treasury routing, verified curation badges, and emergency freezing of poisoned or contaminated assets without ever blocking buyer metering escrow refunds.

#### 5.2 Canonical `Market.sol` Interface (`hanzoai/contracts`, `src/Market.sol`)

Commercial OIP bundles target the single canonical **`Market`** contract (`src/Market.sol` in `hanzoai/contracts`, specified alongside HIP-1489 and HIP-1480) using `KIND_HMEM = keccak256("hmem")` (or `KIND_AGENT`, `KIND_EXPERT`, `KIND_DATASET`, `KIND_SKILL`, `KIND_NFT`, `KIND_COMPUTE`). Every commercial OIP bundle includes a deterministic `registerAsset` parameter object in `oip_manifest.json` and `market_register_asset.json`:

```solidity
bytes32 constant KIND_HMEM = keccak256("hmem");

function registerAsset(
    bytes32 assetKind,          // KIND_HMEM = keccak256("hmem")
    bytes32 contentSha256,      // plaintext .hmem SHA-256 commitment (non-zero)
    bytes32 parentSha256,       // baseModelSha256 for KIND_HMEM (non-zero) or parent lineage digest
    string calldata namespace,  // logical isolation namespace
    string calldata metadataUri,// URI to canonical oip_manifest.json (carrying sanitizationSha256 & decontamProofSha256)
    uint256 pricePerCallWei,    // blind metered per-call price in $AI wei (0 = disabled)
    uint256 licensePriceWei,    // transferable license price in $AI wei (0 = disabled)
    uint256 salePriceWei,       // 1-of-1 full ownership buyout price in $AI wei (0 = not for sale)
    uint16 nodeShareBps,        // PoAI serving node share in basis points
    uint16 protocolFeeBps,      // protocol treasury fee in basis points (<= maxProtocolFeeBps)
    uint16 royaltyBps           // secondary creator resale royalty in basis points (0..10000)
) external returns (uint256 assetId);
```

`Market.sol` derives an immutable `assetId = uint256(keccak256(abi.encode(assetKind, contentSha256, parentSha256, namespace, msg.sender)))` and enforces three commerce modes:

1. **1-of-1 Ownership Buyout (`buyAsset`)**: When `salePriceWei > 0`, `buyAsset(assetId)` transfers full on-chain `owner` and future primary revenue rights to `msg.sender`, delists `salePriceWei = 0`, and credits `claimable[treasury]` (`protocolFeeBps`), `claimable[creator]` (`royaltyBps` on secondary sales when `seller != creator`), and `claimable[seller]` (exact remainder) while preserving immutable `(assetKind, contentSha256, parentSha256, creator)`.
2. **Transferable Licenses & Access Passes (`purchaseLicense` / `transferLicense`)**: When `licensePriceWei > 0`, `purchaseLicense(assetId)` splits exact `licensePriceWei` via pull-payment `claimable` across `treasury`, configured data contributors, and `owner`, granting `hasLicense[assetId][msg.sender] = true`. License holders MAY transfer their entitlement cleanly via `transferLicense(assetId, to)`.
3. **Blind Metered PoAI Serving (`depositCredit` / `settleUsage`)**: When `pricePerCallWei > 0`, buyers deposit prepaid `$AI` escrow via `depositCredit(assetId)` (with unconditional refundability via `withdrawUnusedCredit`, even if an asset is frozen by `$SI` governance), serving gateways gate execution via `hasAccess(assetId, caller)`, and authorized PoAI settlers clear batched usage via `settleUsage(assetId, caller, servingNode, units, receiptRoot)` without exposing plaintext weights (§5.3).

#### 5.3 Blind Metered PoAI Serving Protocol

To enable weight-protected pay-per-call inference over proprietary `.hmem` banks:

1. **Enclave Key Binding**: The creator encrypts `.hmem` into `.hmem.enc` wrapping the `DEK` to the `ML-KEM-1024` public key of an attested PoAI serving enclave (HIP-1486 measured workload identity) or Hanzo KMS key release policy bound to enclave attestation measurements.
2. **Scoped Decryption and Mounting**: Upon receiving an authenticated request, the serving gateway verifies the caller's Hanzo IAM identity (`hanzo.id`, HIP-0026, HIP-0118) and on-chain `Market.hasAccess(assetId, caller)` / prepaid `$AI` metering balance (`depositCredit`) on Hanzo L1 (`36963`). Only inside the attested enclave does the runtime unwrap `DEK`, verify `content_sha256`, and mount the decrypted `.hmem` into volatile enclave memory strictly scoped to that request's `RequestMemoryScope` (HIP-1489).
3. **Zero Weight Extraction & Cross-Tenant Isolation**: Plaintext `.hmem` bytes MUST NEVER be written to disk, returned over any API endpoint, shared across different tenants' `RequestMemoryScope`, or reused across unkeyed KV prefix caches or captured device decode graphs (`(overlay_rev, scope_fingerprint)` keying per HIP-1489).
4. **PoAI Receipt Settlement**: Each metered call emits an `ML-DSA-65`-signed PoAI compute receipt (HIP-1479, HIP-1482) committing `(chainId = 36963, assetId, assetKind, contentSha256, parentSha256, caller, servingNode, requestId, overlayRev, promptTokens, completionTokens, timestampNs)`. Batched Merkle `receiptRoot` proofs settle on `Market.sol::settleUsage` with replay protection (`usedReceiptRoots[receiptRoot]`), splitting gross `$AI` deterministically across serving node (`nodeShareBps`), protocol treasury (`protocolFeeBps`), optional data contributors, and asset owner (`claimable` + `withdraw()`).

## Rationale

- **Vendor-neutral plain JSON + binary envelope**: Keeping `oip_manifest.json`, `sanitization_report.json`, and `decontam_certificate.json` as plain UTF-8 JSON alongside a compact big-endian `OIP1` binary envelope ensures any language runtime (Python, Rust, Go, C++) can audit, verify, and unpack bundles without proprietary SDK lock-in.
- **Fail-closed sanitization by default**: Requiring `share_safe == true` as a hard precondition for `public`, `metered`, and `resell` packaging eliminates accidental credential or PII publication while leaving `private` local experimentation friction-free.
- **Zero raw text in audit certificates**: Recording leaked snippets inside a redaction report turns the audit log itself into a PII/secret leak vector. Restricting certificates to counts, categories, and SHA-256 digests makes reports safe to publish on-chain and in public registries.
- **Dual symmetric cipher support (`AES-256-GCM` + `HMAC-SHA256-CTR`)**: Native `AES-256-GCM` provides hardware-accelerated AEAD where available, while `HMAC-SHA256-CTR` guarantees zero-dependency stdlib verifiability and constant-time tamper detection across minimal environments.
- **Blind metered PoAI serving**: Enclave-only decryption combined with `RequestMemoryScope` isolation solves the classic ML marketplace failure mode where a single low-priced download leaks a high-value proprietary memory bank indefinitely.

## Security Considerations

- **Sanitization bypass and incomplete redaction**: Regex-only redaction can miss obfuscated or domain-specific secrets. OIP mitigates this through layered detection (structural patterns, Luhn checksum validation, high-entropy token scoring, caller-supplied `--redact-terms`), anti-regurgitation deduplication, and the mandatory post-redaction `audit_no_secrets_remain` canary pass.
- **Ciphertext and header malleability**: Both `AES-256-GCM` and `HMAC-SHA256-CTR` authenticate the complete 26-byte wire prefix and canonical JSON `aad` (including visibility tier, key-wrap parameters, and bound digests). Any bit-flip in header, AAD, nonce, ciphertext, or tag fails closed before decryption or plaintext output.
- **Allocation DoS**: Enforcing `aad_len <= 1 MiB`, `ciphertext_len <= 512 MiB`, and exact file-length checks prior to allocation prevents crafted `.hmem.enc` files from exhausting serving-node memory.
- **Qualification spoofing**: Local packagers MUST cap `qualification_status` at `candidate_consistent`. Marketplaces and serving runtimes MUST reject or downgrade any unverified bundle claiming `qualified_verified`.
- **Enclave side channels and model extraction**: While blind metered PoAI serving prevents direct `.hmem` file extraction, high-volume black-box querying can still approximate specialized knowledge. Serving nodes SHOULD enforce per-caller rate limits, budget caps, and anomaly monitoring alongside `RequestMemoryScope` isolation.

## Backwards Compatibility

HIP-1490 is strictly additive. Unencrypted `.hmem` v1 memory banks remain valid as the inner payload of OIP bundles without modifying existing `.hmem` binary framing. Existing Hanzo IAM principals (HIP-0026, HIP-0118), `$AI`/`$SI` token contracts (HIP-1480), and PoAI A-Chain receipt pipelines (HIP-1479, HIP-1482) require no breaking changes.

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
