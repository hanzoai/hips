---
hip: 1500
title: "Native Pure-PQ SCRAM-SHA-256-PLUS Channel Binding for ML-DSA Certificates"
author: Hanzo AI
type: Standards Track
category: Cryptography
status: Final
implementation-go: shipped
created: 2026-12-21
requires: HIP-0005, HIP-1341, HIP-1486
---

# HIP-1500: Native Pure-PQ SCRAM-SHA-256-PLUS Channel Binding for ML-DSA Certificates

## Abstract

This proposal specifies the deterministic `tls-server-end-point` channel-binding hash rule enabling native **`SCRAM-SHA-256-PLUS`** PostgreSQL authentication over Pure-PQ TLS 1.3 (`ML-KEM-1024` + FIPS 204 `ML-DSA-{44,65,87}`). Across both the PostgreSQL server/`libpq` implementation (**`hanzoai/sql`**, mapping `OBJ_find_sigid_algs` `NID_undef -> EVP_sha256()`) and the canonical Go client (**`factory.hanzo.ai/hanzoai/pgx/v5`**), single-pass / hashless certificate signature algorithms (**`ML-DSA-44`**, **`ML-DSA-65`**, **`ML-DSA-87`**, and **`PureEd25519`**) deterministically compute `tls-server-end-point` channel binding using **`SHA-256`**. Setting `channel_binding=disable` to work around post-quantum certificates is strictly **FORBIDDEN**.

## Motivation

RFC 7677 (`SCRAM-SHA-256-PLUS`) binds SASL password authentication cryptographically to the underlying TLS server leaf certificate via RFC 5929 `tls-server-end-point` channel binding, preventing credential-relay and man-in-the-middle attacks. Under RFC 5929 §4.1, both client and server derive the certificate hash algorithm from the digest algorithm embedded in the server certificate's signature algorithm OID (defaulting MD5 and SHA-1 to SHA-256).

However, single-pass modern signature algorithms — specifically NIST FIPS 204 **`ML-DSA-44`**, **`ML-DSA-65`**, **`ML-DSA-87`**, and **`PureEd25519`** — do not decompose into an outer hash-plus-signature OID pair. In OpenSSL, `OBJ_find_sigid_algs()` returns `NID_undef` for their digest NID. Stock PostgreSQL, `libpq`, and `pgx` fail channel-binding negotiation on `ML-DSA` certificates, pressuring operators into disabling channel binding (`channel_binding=disable`) and silently stripping MITM protection on Pure-PQ database connections.

HIP-1500 standardizes the exact deterministic `SHA-256` mapping across server, `libpq`, and Go `pgx/v5` so `SCRAM-SHA-256-PLUS` works natively and unconditionally on Pure-PQ TLS 1.3.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Deterministic `tls-server-end-point` Hash Selection

Given a DER-encoded X.509 server leaf certificate `cert_der` presented during a Tier 1 Pure-PQ TLS 1.3 handshake ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1), both server and client MUST select the RFC 5929 `tls-server-end-point` hash function `H` according to the following closed table:

| Certificate Signature Algorithm | OpenSSL Digest Lookup (`OBJ_find_sigid_algs`) | Required Channel-Binding Hash `H(cert_der)` |
| :--- | :--- | :--- |
| **FIPS 204 `ML-DSA-44`** (`2.16.840.1.101.3.4.3.17`) | `NID_undef` (single-pass) | **`SHA-256`** (32 bytes) |
| **FIPS 204 `ML-DSA-65`** (`2.16.840.1.101.3.4.3.18`) | `NID_undef` (single-pass) | **`SHA-256`** (32 bytes) |
| **FIPS 204 `ML-DSA-87`** (`2.16.840.1.101.3.4.3.19`) | `NID_undef` (single-pass) | **`SHA-256`** (32 bytes) |
| **`PureEd25519`** (`1.3.101.112`) | `NID_undef` (single-pass) | **`SHA-256`** (32 bytes) |
| Classical `SHA-256` / `SHA-384` / `SHA-512` (legacy interop only) | `NID_sha256` / `NID_sha384` / `NID_sha512` | RFC 5929 §4.1 matching hash |
| Legacy `MD5` / `SHA-1` | `NID_md5` / `NID_sha1` | `SHA-256` (RFC 5929 §4.1) |

### §2 Server and `libpq` Normative Behavior (`hanzoai/sql`)

1. In `hanzoai/sql` (`be-secure-openssl.c` and `fe-secure-openssl.c`), when `OBJ_find_sigid_algs(X509_get_signature_nid(cert), &algo_nid, NULL)` succeeds with `algo_nid == NID_undef` (including `ML-DSA-44`, `ML-DSA-65`, `ML-DSA-87`, and `Ed25519`) or encounters `NID_md5` / `NID_sha1`, the implementation MUST map `algo_nid` to `EVP_sha256()` and compute the 32-byte `SHA-256` digest over `cert_der`.
2. `hanzoai/sql` servers configured for Tier 1 Pure-PQ TLS MUST advertise `SCRAM-SHA-256-PLUS` in `AuthenticationSASL` whenever TLS is active and MUST validate the client's `c=` GS2 channel-binding payload against the exact `SHA-256(cert_der)` bytes.

### §3 Go Client Normative Behavior (`factory.hanzo.ai/hanzoai/pgx/v5`)

1. `factory.hanzo.ai/hanzoai/pgx/v5` MUST recognize Go `x509` signature algorithms for `ML-DSA-44`, `ML-DSA-65`, `ML-DSA-87`, and `PureEd25519` and compute `sha256.Sum256(peerCert.Raw)` as the `tls-server-end-point` channel-binding data.
2. When TLS is active and the server advertises `SCRAM-SHA-256-PLUS`, `factory.hanzo.ai/hanzoai/pgx/v5` MUST select `SCRAM-SHA-256-PLUS` and MUST NOT silently downgrade to bare `SCRAM-SHA-256`.

### §4 Prohibition on `channel_binding=disable`

1. First-party services, connection pools, Kubernetes Secrets/DSN templates, and CLI tools connecting to `hanzoai/sql` over TLS MUST enforce `channel_binding=require` (or `prefer` only for non-TLS Unix domain sockets where channel binding is inapplicable).
2. Setting `channel_binding=disable` on any TLS-enabled PostgreSQL connection string in production code, manifests, or configuration is **FORBIDDEN**.
3. Any mismatch between client-supplied and server-computed `tls-server-end-point` digests MUST fail authentication immediately and emit an audit warning.

## Rationale

`SHA-256` is universally available in OpenSSL (`EVP_sha256()`), Go stdlib (`crypto/sha256`), and Rust, offers 128-bit post-quantum collision resistance against Grover-accelerated preimage/collision bounds appropriate for ephemeral TLS channel binding, and matches the RFC 5929 §4.1 default fallback used for MD5/SHA-1 certificates. Mapping `NID_undef -> EVP_sha256()` symmetrically in `hanzoai/sql` and `factory.hanzo.ai/hanzoai/pgx/v5` restores full `SCRAM-SHA-256-PLUS` protection on Pure-PQ connections with zero wire-format breakage.

## Security Considerations

- **MITM / credential-relay prevention**: Requiring `SCRAM-SHA-256-PLUS` prevents an active MITM terminating a separate TLS session from replaying a client's SCRAM proof to the real `hanzoai/sql` server.
- **Mechanism-stripping defense**: Clients enforcing `channel_binding=require` reject any server greeting that strips `SCRAM-SHA-256-PLUS` from the offered SASL mechanisms list, preventing active downgrade attacks.
- **Pair with Pure-PQ mTLS**: On internal Tier 1 links ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1), `SCRAM-SHA-256-PLUS` composes with `TLS 1.3 + ML-KEM-1024 + ML-DSA-65/87` for defense-in-depth at both transport and database authentication layers.

## Backwards Compatibility

- Connections using classical SHA-256/384/512 certificates follow RFC 5929 §4.1 identically.
- `hanzoai/sql` and `factory.hanzo.ai/hanzoai/pgx/v5` interoperate byte-for-byte on `ML-DSA-44`, `ML-DSA-65`, `ML-DSA-87`, and `PureEd25519` certificates with zero schema or protocol version changes.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-1341: Hanzo CA — Post-Quantum PKI and Workload Identity](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)
- [HIP-1486: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- RFC 5929 — Channel Bindings for TLS (`tls-server-end-point`)
- RFC 7677 — SCRAM-SHA-256 and SCRAM-SHA-256-PLUS SASL Mechanisms
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (`ML-DSA-44`, `ML-DSA-65`, `ML-DSA-87`)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
