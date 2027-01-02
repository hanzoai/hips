---
hip: 1510
title: Three-Tier Pure-PQ Internal Network PKI & Zero-Wildcard SPIFFE mTLS Standard
author: Hanzo AI
type: Standards Track
category: Security
status: Final
implementation-go: shipped
implementation-rust: partial
created: 2026-12-30
updated: 2026-12-30
requires: HIP-0005, HIP-0120, HIP-0409, HIP-1509, LP-7325, LP-7410, LP-7420, LP-7430
---

# HIP-1510: Three-Tier Pure-PQ Internal Network PKI & Zero-Wildcard SPIFFE mTLS Standard

## Abstract

This proposal formally adopts the canonical Lux **Three-Tier Pure-PQ Internal Network PKI and Zero-Wildcard SPIFFE mTLS** standard (`LP-7430`) for **Hanzo Cloud** and **Hanzo Platform** (`hanzoai/cloud/internal/pqpki`). It replaces static cluster-wide wildcard certificates and raw root CA private keys stored in Kubernetes etcd with an end-to-end **FIPS 204 (`ML-DSA-65`) + FIPS 203 (`ML-KEM-1024`)** certificate hierarchy:

- **Tier 0 (Root CA):** A 10-year `ML-DSA-65` Root CA whose private key lives exclusively inside Cloud KMS / FIPS 140-3 Level 3 HSM (`AWS KMS ML_DSA_65` / `Google Cloud KMS PQ_SIGN_ML_DSA_65`), with zero copies in cluster etcd or pod filesystems.
- **Tier 1 (Cluster Intermediate CA):** A 30–90 day (default 60-day) `ML-DSA-65` Intermediate CA whose private key is AES-256-GCM sealed at rest under a 32-byte HSM KEK (or [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) 3-of-6 quorum), unwrapped strictly in RAM, and zeroized on shutdown.
- **Tier 2 (Per-Workload SPIFFE Leaf Certificates):** Short-lived 24-hour (hard max 72-hour) `ML-DSA-65` workload leaf certificates carrying strict SPIFFE URIs (`spiffe://hanzo.internal/ns/<ns>/sa/<sa>`) and service-scoped DNS SANs, automatically rotated in RAM via lock-free atomic hot reload with zero WAN calls and zero pod restarts.

HIP-1510 also codifies the **zero-wildcard / zero-cross-service SAN invariants** and the **4-phase Safe Dual-CA Zero-Trust (ZT) Overlay Migration Protocol** for upgrading legacy RSA overlay fabrics to Pure-PQ `ML-DSA-65` without ingress blackouts.

## Motivation

Two structural weaknesses afflict conventional internal Kubernetes PKIs:

1. **Cluster-wide wildcard certificates collapse service boundaries.** Issuing a single long-lived (1–5 year) shared leaf certificate containing `*.zt` or dozens of service SANs means that compromising a single edge, explorer, or CI pod grants valid mTLS credentials to impersonate `sql`, `kv`, `datastore`, `cloud`, or `mpc-node`.
2. **Root CA private keys in etcd break control-plane isolation.** Storing an unencrypted or static-key-encrypted Root CA private key in a Kubernetes `Secret` allows any control-plane or etcd snapshot compromise to forge permanent certificates for any service in the fleet.
3. **Hyperscaler Private CA services lag on pure PQC X.509.** Managed private CA offerings (such as Google Cloud CAS `privateca`) do not ship native pure `ML-DSA` X.509 issuance until 2027. Production networks running Pure-PQ binary ZAP ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)) need a native, FIPS 204 `ML-DSA-65` CA hierarchy backed by Cloud KMS/HSM today.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Adoption of Canonical Lux Three-Tier Pure-PQ PKI Standard (`LP-7430`)

Hanzo Cloud (`hanzoai/cloud/internal/pqpki`), Hanzo Ingress/Edge (`hanzoai/ingress`, `hanzoai/edge`), Hanzo ZT (`hanzoai/zt`), and all stateful/stateless Hanzo services (`sql`, `kv`, `datastore`, `s3`, `git`, `mpc`, `o11y`) SHALL adopt the canonical Lux `LP-7430` Three-Tier Pure-PQ PKI architecture (and align cross-ecosystem DeAI/DeSci federation with Zoo `ZIP-0826`):

- **Signature Algorithm:** Pure **FIPS 204 `ML-DSA-65`** (ASN.1 OID `2.16.840.1.101.3.4.3.18`) across all three tiers (Tier 0 Root, Tier 1 Intermediate, Tier 2 Leaf). Mixed classical/PQ chains MUST be rejected by Pure-PQ verifiers (`ErrNotPurePQChain`).
- **Key Exchange:** Pure **FIPS 203 `ML-KEM-1024`** over TLS 1.3 (`zap-stream/1`) for all internal mTLS connections ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)).
- **Trust Domain:** Canonical Hanzo internal SPIFFE trust domain `hanzo.internal` (`spiffe://hanzo.internal/ns/<namespace>/sa/<service-account>`).

### 2. Three-Tier Certificate Hierarchy

```text
Tier 0: Root CA (10y, MaxPathLen=1)
  CN=Hanzo Root Pure-PQ ML-DSA-65 CA, O=Hanzo AI, Inc.
  Private key ONLY in Cloud KMS/HSM (AWS KMS ML_DSA_65 / GCP KMS PQ_SIGN_ML_DSA_65)
  Zero copies in Kubernetes etcd, pod filesystems, or operator RAM
        │
        │  Signs once every 30–90 days via Cloud KMS crypto.Signer (GCPRootSigner / AWSWIFProvider)
        ▼
Tier 1: Cluster Intermediate CA (30–90d, default 60d, MaxPathLen=0)
  CN=Hanzo Cluster Pure-PQ Intermediate CA, O=Hanzo AI, Inc.
  ML-DSA-65 keypair sealed at rest with AES-256-GCM under 32-byte HSM KEK (HIP-1509)
  AAD = "hanzo-pqpki-intermediate-v1" || serial_hex || not_after
  Unwrapped strictly in RAM; zeroized immediately on Close()
        │
        │  Local RAM issuance (<1 ms, zero WAN calls); auto-rotated at 16h
        ▼
Tier 2: Per-Workload SPIFFE Leaf Certificate (24h default, 72h hard max, IsCA=false)
  URI SAN: spiffe://hanzo.internal/ns/<ns>/sa/<sa>
  DNS SAN: Strictly scoped to requesting service only (zero wildcards, zero cross-service SANs)
  EKU: ExtKeyUsageServerAuth + ExtKeyUsageClientAuth
```

#### 2.1 Tier 0 — Cloud KMS / HSM Root CA

1. The Tier 0 Root CA private key MUST be generated and retained strictly inside a hardware- or cloud-managed KMS boundary supporting FIPS 204 `ML-DSA-65` (`AWS KMS ML_DSA_65` / `ML_DSA_SHAKE_256` or `Google Cloud KMS PQ_SIGN_ML_DSA_65`).
2. The Root CA private key MUST NEVER be exportable and MUST NEVER exist in Kubernetes `Secret` objects, etcd, disk images, or cluster RAM.
3. The Tier 0 certificate SHALL carry:
   - `Subject.CommonName`: `Hanzo Root Pure-PQ ML-DSA-65 CA`
   - `Subject.Organization`: `Hanzo AI, Inc.`
   - `IsCA`: `true`, `BasicConstraintsValid`: `true`, `MaxPathLen`: `1`
   - `KeyUsage`: `KeyUsageCertSign | KeyUsageCRLSign`
   - Lifetime: `10 years` (`DefaultRootTTL`)
4. Cloud KMS signing clients (`GCPRootSigner`, `AWSWIFProvider`) MUST authenticate via WIF (zero static keys), enforce official HTTPS host allowlists, disable HTTP redirects, verify end-to-end CRC32C / digest integrity, and enforce algorithm equality (`PQ_SIGN_ML_DSA_65` / `ML_DSA_SHAKE_256`, failing closed with `ErrUnsupportedAlgorithm` otherwise).

#### 2.2 Tier 1 — HSM-Wrapped Cluster Intermediate CA

1. Each cluster runs an Intermediate CA generated as a fresh `ML-DSA-65` keypair and signed by Tier 0 for a lifetime bounded strictly to `[30d, 90d]` (`MinIntermediateTTL = 30d`, `DefaultIntermediateTTL = 60d`, `MaxIntermediateTTL = 90d`).
2. The Tier 1 certificate SHALL carry:
   - `Subject.CommonName`: `Hanzo Cluster Pure-PQ Intermediate CA`
   - `Subject.Organization`: `Hanzo AI, Inc.`
   - `IsCA`: `true`, `BasicConstraintsValid`: `true`, `MaxPathLen`: `0`, `MaxPathLenZero`: `true` (cannot mint sub-CAs)
3. At rest (`SealedIntermediate`), the Tier 1 private key MUST be encrypted with AES-256-GCM (12-byte CSPRNG nonce) under a 32-byte HSM KEK (single-cloud HSM auto-unseal or [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) 3-of-6 quorum) using authenticated AAD bound to:
   - Domain separator: `hanzo-pqpki-intermediate-v1`
   - Certificate serial number (`serial_hex`)
   - Certificate expiry (`not_after`)
4. Any tampering with envelope metadata (`version`, `serial_hex`, `not_after`, `cert_pem`) or ciphertext MUST fail closed (`ErrIntermediateTampered`).
5. Once unwrapped, the `IntermediateCA` signing key MUST reside strictly in process RAM. Calling `Close()` on shutdown or rotation MUST zeroize key buffers and cause all subsequent signing calls to fail closed (`ErrIntermediateClosed`).

#### 2.3 Tier 2 — Short-Lived Per-Workload SPIFFE Leaf Certificates

1. Every internal workload receives a unique `ML-DSA-65` leaf certificate signed in RAM by Tier 1 (`<1 ms`, zero WAN calls):
   - Default TTL: **`24h`** (`DefaultLeafTTL`)
   - Hard Maximum TTL: **`72h`** (`MaxLeafTTL`); requests exceeding `72h` or with negative TTL MUST be rejected (`ErrLeafTTLOutOfBounds`)
   - Clock skew backdate: `30s` (`NotBefore = now - 30s`)
   - `IsCA`: `false`, `KeyUsage`: `KeyUsageDigitalSignature`, `ExtKeyUsage`: `ServerAuth | ClientAuth`
2. Every leaf certificate MUST embed exactly one canonical SPIFFE URI SAN:
   ```text
   spiffe://hanzo.internal/ns/<namespace>/sa/<service-account>
   ```
   Namespace, service name, and service account MUST pass strict RFC 1123 DNS/SPIFFE validation (`ErrInvalidWorkloadIdentity`).
3. Workloads MUST renew leaf certificates proactively at 2/3 of their TTL (default **`16h`** for a 24h leaf).

### 3. Zero-Wildcard & Zero-Cross-Service SAN Invariants

1. **Zero Wildcard SANs:** The Tier 2 issuer MUST reject any certificate request containing a wildcard (`*`) in any DNS SAN or label (`ErrWildcardSANForbidden`). Shared `*.zt` or `*.hanzo.svc.cluster.local` leaf certificates are strictly prohibited.
2. **Zero Cross-Service SANs:** A workload's DNS SANs MUST be strictly scoped to the requesting service's own canonical identities:
   - `<service>.zt`
   - `<service>.<namespace>.svc.cluster.local`
   - `<service>.<namespace>.svc`
   - Optional pod-ordinal DNS SANs strictly matching `<service>-<ordinal>.<service>-headless.<namespace>.svc.cluster.local`
   Any attempt to request a DNS SAN belonging to another service MUST fail closed (`ErrCrossServiceSANForbidden`).
3. **Controlled Edge Transition SAN:** During staged cutover from legacy SNI overrides (`INGRESS_ZAP_TLS_SERVER_NAME`), the sole permitted temporary transition DNS SAN is `hanzo-pq-zap.internal` (`TransitionSANHanzoPQZAP`), explicitly opt-in per migration window and scheduled for removal once all origins serve per-service SPIFFE SANs.

### 4. Lock-Free Zero-Downtime Rotation (`HotReloadSource`)

1. All Pure-PQ TLS servers and clients MUST load active Tier 2 certificates via a lock-free atomic holder (`HotReloadSource` backed by `atomic.Pointer[tls.Certificate]`) wired into `tls.Config.GetCertificate` and `tls.Config.GetClientCertificate`.
2. Certificate renewal swaps the atomic pointer in place with zero lock contention, zero dropped connections, and zero pod restarts.
3. Calling `HotReloadSource` before a valid certificate is loaded MUST fail closed (`ErrNoCertificateLoaded`).
4. Because Tier 1 operates strictly in RAM for 30–90 days, a complete WAN outage to Cloud KMS/HSM does NOT interrupt 24-hour leaf renewals or internal mTLS handshakes.

### 5. Safe Dual-CA Zero-Trust (ZT) Overlay Migration Protocol

Production environments running a legacy classical RSA/ECDSA overlay CA (such as an existing `hanzoai/zt` control plane) MUST NEVER perform a flag-day CA swap, which causes immediate ingress and router blackouts. Migration to Pure-PQ `ML-DSA-65` MUST follow four reversible phases:

| Phase | Action | Verification Gate Before Advancing |
|---|---|---|
| **Phase 1: Dual-CA Trust Bundle** | Append the Tier 0 `Hanzo Root Pure-PQ ML-DSA-65 CA` certificate to every router, ingress, and workload trust bundle alongside the existing legacy CA | 100% of routers, ingress pods, and workloads accept chains signed by BOTH legacy CA and Tier 0 Pure-PQ CA; zero handshake errors |
| **Phase 2: Canary Pure-PQ Enrollment** | Enroll canary ZT edge routers and non-critical internal services onto Tier 2 24h SPIFFE `ML-DSA-65` leaf certs via `HotReloadSource` | Canary traffic verified 100% Pure-PQ (`ML-KEM-1024` + `ML-DSA-65`); latency & error budgets green for >=24h across at least one automatic 16h leaf rotation |
| **Phase 3: Fleet-Wide Pure-PQ Cutover** | Roll Tier 2 24h SPIFFE `ML-DSA-65` leaf certs across all core services (`cloud`, `kms`, `mpc`, `sql`, `kv`, `datastore`, `s3`, `git`, `o11y`, `ingress`) and enable strict `VerifyChain` (`ErrNotPurePQChain`) + SPIFFE peer allowlists | Zero classical handshakes observed in telemetry; every service passes SPIFFE authorization & Pure-PQ chain assertions |
| **Phase 4: Legacy CA Retirement** | Remove legacy RSA/ECDSA root and wildcard leaf certs from trust bundles and purge legacy private keys from etcd / secret stores | Zero references to legacy wildcard certs; full cluster survives rolling restart under Pure-PQ-only trust bundle |

### 6. Pure-PQ mTLS 1.3 Cipher & Peer Verification Profile

Every internal `zap-stream/1` server and client MUST enforce:

1. **TLS Version:** TLS 1.3 minimum and maximum (`MinVersion: tls.VersionTLS13`).
2. **Key Exchange:** Pure `ML-KEM-1024` (or `ML-KEM-768+` where explicitly permitted during interoperability gates per [HIP-0413](./hip-0413-mpc-crd.md); zero classical-only downgrade).
3. **Pure-PQ Chain Verification:** Custom `VerifyPeerCertificate` callback (`pqpki.VerifyChain`) asserting that EVERY certificate in the verified chain (leaf, Tier 1 Intermediate, Tier 0 Root) uses `ML-DSA-65` (OID `2.16.840.1.101.3.4.3.18`), failing closed with `ErrNotPurePQChain` otherwise.
4. **SPIFFE Peer Authorization:** Sensitive endpoints (notably MPC `:9999` KMS unseal on `zap://mpc.zt` and `:9801` internal Safe/Vault ZAP) MUST validate the peer certificate's SPIFFE URI SAN against an explicit allowlist (e.g., `spiffe://hanzo.internal/ns/hanzo/sa/cloud`), rejecting valid Pure-PQ certificates belonging to unauthorized workloads.

## Rationale

- **Why Three Tiers instead of Two (Root -> Leaf directly in Cloud KMS)?** Signing 24-hour leaves across hundreds of pods directly via Cloud KMS would put WAN latency (30–80 ms), API quotas, and internet availability on the critical path of pod startup and rotation. Inserting a 30–90 day HSM-wrapped Tier 1 Intermediate CA in RAM decouples daily leaf issuance (<1 ms, 100% offline-capable) from Root CA custody (1 Cloud KMS call per 30–90 days).
- **Why SPIFFE URIs over CN/DNS-only identity?** Kubernetes Pod IPs and transient hostnames are recycled, while a SPIFFE URI (`spiffe://hanzo.internal/ns/<ns>/sa/<sa>`) cryptographically binds the Kubernetes namespace and ServiceAccount directly into the signed X.509 URI SAN, making lateral movement across namespaces cryptographically verifiable at the TLS layer.

## Security Considerations

- **Compromise of a single workload pod** yields only a 24-hour leaf certificate scoped to that single service's SPIFFE identity; it cannot mint certificates (`IsCA: false`), cannot impersonate sibling services (`ErrCrossServiceSANForbidden`), and expires automatically within 24 hours.
- **Compromise of cluster etcd** yields at most a `SealedIntermediate` ciphertext wrapped under an external HSM KEK / 3-of-6 quorum ([HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md)) and zero copy of the Tier 0 Root CA private key.
- **Compromise of an in-RAM Tier 1 Intermediate CA** is bounded to its 30–90 day lifetime and revocable by rotating Tier 1 under Tier 0 without changing the Tier 0 Root CA trust anchor deployed across the fleet.
- **Metadata tampering** on a `SealedIntermediate` blob (e.g., extending `not_after` or swapping `serial_hex`) invalidates the AES-256-GCM AAD tag and fails closed at unwrap (`ErrIntermediateTampered`).

## References

- Lux `LP-7430` — Three-Tier Pure-PQ Internal Network PKI and Zero-Wildcard SPIFFE mTLS (`luxdao/lps`)
- Lux `LP-7410` — Post-Quantum HSM and Cloud KMS Abstraction (`luxdao/lps`)
- Lux `LP-7420` — Sovereign M-of-N Multi-Cloud and Local Threshold HSM Quorum (`luxdao/lps`)
- Lux `LP-7325` — Lux KMS Hardware Security Module Integration (`luxdao/lps`)
- Zoo `ZIP-0826` — Three-Tier Pure-PQ Internal Network PKI for DeAI & DeSci (`zooai/ZIPs`)
- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport & gRPC Elimination
- [HIP-0409](./hip-0409-kms-crd.md) — KMS CRD
- [HIP-0413](./hip-0413-mpc-crd.md) — MPC CRD
- [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) — Sovereign Multi-Cloud & Hardware Post-Quantum HSM Standard for Hanzo Cloud
- NIST FIPS 203 (`ML-KEM`) & NIST FIPS 204 (`ML-DSA`)
- SPIFFE X.509-SVID Specification (`spiffe.io`)
- Hanzo White Papers — *Beyond Single-Vendor Trust: Cloud HSMs vs. Hardware HSMs in the Post-Quantum Era (2026)* (`cloud-vs-hardware-hsm-2026.md`) & *Pure-PQ ZAP: Eliminating Plaintext HTTP, gRPC, and ttrpc Across a Production AI Cloud (2026)* (`pure-pq-zap-zero-plaintext-cloud-2026.md`)
- Reference Implementation — `hanzoai/cloud/internal/pqpki` (`gcp_root_signer.go`, `intermediate.go`, `issuer.go`, `pqpki_test.go`)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
