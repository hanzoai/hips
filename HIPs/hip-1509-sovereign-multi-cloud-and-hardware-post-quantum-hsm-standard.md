---
hip: 1509
title: Sovereign Multi-Cloud & Hardware Post-Quantum HSM Standard for Hanzo Cloud
author: Hanzo AI
type: Standards Track
category: Security
status: Final
implementation-go: shipped
implementation-rust: partial
created: 2026-12-30
updated: 2026-12-30
requires: HIP-0005, HIP-0027, HIP-0120, HIP-0409, HIP-0413, LP-7325, LP-7410, LP-7420
---

# HIP-1509: Sovereign Multi-Cloud & Hardware Post-Quantum HSM Standard for Hanzo Cloud

## Abstract

This proposal formally adopts the canonical Lux Post-Quantum Hardware Security Module (HSM) and M-of-N Multi-Cloud Threshold Quorum standards (`LP-7410`, `LP-7420`, `LP-7325`, `LP-7323`, `LP-4700`, `LP-4790`) across **Hanzo Cloud** (`hanzoai/cloud/apps/kms`), **Hanzo MPC Custody** (`luxdao/mpc/pkg/hsm`), and **Hanzo Operator** (`hanzoai/operator`).

Single-vendor trust is an unacceptable failure mode for sovereign AI and cryptographic infrastructure: anchoring root keys inside one hyperscaler KMS creates single-cloud outage, account-lockout, and single-jurisdiction subpoena risk, while anchoring them inside a single on-premises HSM box creates single-site disaster risk and six-figure CapEx lock-in. HIP-1509 specifies:

1. A unified, **zero-CGo pure-Go HSM abstraction** (`luxdao/mpc/pkg/hsm` and `hanzoai/cloud/apps/kms`) supporting **8 heterogeneous Cloud and Hardware HSM backends** (`gcp`, `aws` with native FIPS 140-3 Level 3 `ML_DSA_65`, `azure`, `vault`, `zymbit`, `tpm2`, `yubihsm`, `pkcs11`);
2. **Zero-secret Workload Identity Federation (WIF)** with SSRF host allowlists and disabled HTTP redirects across all cloud HSM providers;
3. The **Sovereign 3-of-6 / 4-of-6 Multi-Cloud + Local Fast Threshold Quorum** (3 independent hyperscalers + 3 local physical hardware modules) combining 100% offline reboot survival with 100% cloud disaster recovery;
4. Strict **Cold-Path vs. Hot-Path Performance Delegation Rules** ensuring Cloud and USB HSMs never sit on per-request serving hot paths; and
5. **Self-Service BYOK HSMs** and **non-exportable attestation-bound signing (`POST /v1/kms/sign`)** for enterprise and sovereign tenants.

## Motivation

December 2026 marks three simultaneous shifts in production cryptography:

1. **FIPS 140-2 sunsetted in September 2026**, making **FIPS 140-3 Level 3/4** the mandatory baseline for institutional key custody.
2. **NIST PQC standards — FIPS 203 (`ML-KEM`), FIPS 204 (`ML-DSA`), and FIPS 205 (`SLH-DSA`) — reached production**, while native physical silicon support across cloud and on-premises HSMs remains uneven (AWS KMS provides GA physical FIPS 140-3 L3 `ML_DSA_65`, Google Cloud KMS provides GA software `PQ_SIGN_ML_DSA_65` alongside FIPS 140-3 L3 Cloud HSM AES-256 KEKs, and compact USB/TPM hardware modules provide quantum-resistant CNSA 2.0 AES-256 wrapping without native lattice signing silicon).
3. **Adversarial security audits** repeatedly demonstrate that static cloud credentials, unverified KMS responses, missing AAD bindings, permissive fallback modes, and WAN HSM calls on hot paths cause catastrophic production outages or total key compromise.

Hanzo Cloud, Lux Network, and Zoo Labs Foundation share one cryptographic substrate. Formally adopting Lux's canonical PQ HSM and M-of-N threshold quorum specifications in Hanzo HIPs guarantees wire-, policy-, and key-ceremony interoperability across `hanzoai/cloud`, `luxdao/mpc`, `luxdao/kms`, and `zooai/kms` (`ZIP-0014`).

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### 1. Adoption of Canonical Lux HSM & Threshold Standards

Hanzo Cloud and Hanzo MPC custody SHALL conform to and adopt the following canonical Lux standards as normative baselines:

- **Lux `LP-7410` (Post-Quantum HSM and Cloud KMS Abstraction)** — unified zero-secret `PasswordProvider` and hardware/PQC `Signer` contract across Cloud HSMs, on-premises HSMs, USB/embedded modules, TPM 2.0, PKCS#11 v3.2, and KMIP 2.1.
- **Lux `LP-7420` (Sovereign M-of-N Multi-Cloud and Local Threshold HSM Quorum)** — 3-of-6 and 4-of-6 GF(256) Shamir and threshold MPC HSM quorums spanning three hyperscalers and three local hardware modules with hot-path performance delegation.
- **Lux `LP-7325` (KMS Hardware Security Module Integration)** — baseline multi-provider HSM envelope wrapping and hardware signing interface across cloud, PCIe/network, USB, and TPM boundaries.
- **Lux `LP-7323` (LSS-MPC Dynamic Resharing Extension)** — proactive key-share resharing without changing public addresses or custody identities.
- **Lux `LP-4700` & `LP-4790` (Threshold MPC Family Umbrella & Pulsar NIST MPTC)** — threshold post-quantum `ML-DSA-65` (Pulsar), `FROST`, and `CGGMP21` presigned threshold signing protocols.

Where Hanzo Cloud introduces multi-tenant SaaS or API surface extensions (BYOK org binding, `POST /v1/kms/sign`, Kubernetes CRD fields in [HIP-0409](./hip-0409-kms-crd.md) and [HIP-0413](./hip-0413-mpc-crd.md)), those extensions MUST remain strictly additive and backward-compatible with the underlying Lux provider contracts.

### 2. Supported Cloud & Hardware HSM Backends

Every conforming Hanzo KMS and MPC runtime MUST support the following 8 heterogeneous HSM backends via **pure Go stdlib (`net/http`, `crypto/*`, OS device I/O) with zero CGo dependencies** in `luxdao/mpc/pkg/hsm` and `hanzoai/cloud/apps/kms`:

| Provider ID | Category | Auth / Transport | Wrap / Unseal Primitive | Native Signing Support |
|---|---|---|---|---|
| **`gcp`** | Cloud HSM / KMS | WIF OIDC (`sts.googleapis.com`) | FIPS 140-3 L3 Cloud HSM AES-256 KEK + CRC32C | `PQ_SIGN_ML_DSA_65` (FIPS 204), `ECDSA` |
| **`aws`** | Cloud KMS (FIPS 140-3 L3 HSM fleet) | STS `AssumeRoleWithWebIdentity` | KMS Encrypt / Decrypt + EncryptionContext AAD | Native FIPS 140-3 L3 `ML_DSA_65` (`ML_DSA_SHAKE_256`, OID `2.16.840.1.101.3.4.3.18`), `ECDSA_SHA_256`, `ECDSA_SHA_384` |
| **`azure`** | Cloud Key Vault / Managed HSM | Entra Federated Identity (`login.microsoftonline.com`) | `A256KW` (with 40-byte `LUXAAD01` SHA-256 AAD header) / `RSA-OAEP-256` | `ES256`, `ES384`, `ES256K` |
| **`vault`** | Self-Hosted / Enterprise Vault / OpenBao | Kubernetes or OIDC JWT auth | Transit Engine Encrypt / Decrypt + mandatory `context` AAD | Transit `sha2-256` / `sha2-384` / `sha2-512` (`asn1` / `jws`) |
| **`yubihsm`** | Local USB Hardware HSM | Local `yubihsm-connector` (`127.0.0.1:12345`), SCP03 session | `CmdWrapData` (`0x4F`) / `CmdUnwrapData` (`0x4E`) AES-256 | `CmdSignECDSA` (`0x47`), `CmdGetPublicKey` (`0x4A`) |
| **`tpm2`** | Host Motherboard / VM TPM 2.0 | Linux `/dev/tpmrm0` (100% offline, zero WAN) | PCR-bound `TPM2_Unseal` (`sha256:0,2,7`, persistent SRK `0x81000001`) | TPM2 ECDSA signing |
| **`zymbit`** | Embedded / Edge Security Module | Local hardened REST (`127.0.0.1:6789`) | Physical tamper-mesh key wrap + AES-256-GCM AAD | Hardware ECDSA signing |
| **`pkcs11`** | Universal Enterprise PCIe / Network / USB HSM | OASIS PKCS#11 (Thales Luna 7+, Utimaco CSe 10, Entrust nShield 5, Nitrokey HSM 2, AWS CloudHSM) | `CKM_AES_KEY_WRAP_PAD` (RFC 5649, `0x0000210A`) & `CKM_AES_GCM` (`0x00001087`) | `CKM_ECDSA` / `CKM_ECDSA_SHA256` (+ vendor `CKM_ML_DSA` on PKCS#11 v3.2 HSMs) |

**Quantum-Safety of Symmetric Wrapping:** AES-256 provides 128-bit post-quantum security against Grover's algorithm, satisfying NSA CNSA 2.0. Wrapping `ML-DSA-65` and `ML-KEM-1024` private keys or MPC ZapDB master keys under a hardware-protected AES-256 KEK inside `yubihsm`, `tpm2`, `zymbit`, or `pkcs11` is cryptographically quantum-safe at rest while enabling native-speed lattice operations in RAM.

### 3. Zero-Secret Workload Identity Federation (WIF) & SSRF Hardening

1. **Zero Static Cloud Keys:** Production deployments MUST NOT store static AWS IAM access keys, GCP service-account private key JSON files, or Azure client secrets in Kubernetes `Secret` objects, environment variables, or container images. Cloud HSM authentication MUST use short-lived projected Kubernetes / OIDC service-account tokens exchanged via WIF.
2. **Strict Host Allowlisting:** Credential configs MUST NEVER pass arbitrary `token_url`, `token_uri`, or `service_account_impersonation_url` values directly to an HTTP client. Implementations MUST enforce `https://` and reject any host outside the canonical provider allowlist:
   - GCP: `cloudkms.googleapis.com`, `sts.googleapis.com`, `iamcredentials.googleapis.com`, `oauth2.googleapis.com`
   - AWS: `sts.<region>.amazonaws.com`, `kms.<region>.amazonaws.com` (strict regex-validated AWS region and ARN formats)
   - Azure: `login.microsoftonline.com`, `^[a-z0-9][a-z0-9-]{1,22}[a-z0-9]\.(vault|managedhsm)\.azure\.net$`
3. **Prohibition of HTTP Redirects:** Every HSM and STS HTTP client MUST configure `CheckRedirect` to return `http.ErrUseLastResponse` (or an explicit rejection error) so bearer tokens and OIDC assertions can never be leaked across a `301`/`302`/`307` redirect.
4. **Bounded Response Bodies:** Every HSM HTTP response read MUST be capped (default `1 MiB`) and timed out (`10 s` default) to prevent memory exhaustion or slowloris hangs during boot unseal.

### 4. Canonical 5-Part AAD, End-to-End Integrity, and Key-Derivation Safety

#### 4.1 Canonical 5-Part AAD Schema

Every KEK wrap and unwrap operation across Hanzo Cloud KMS and MPC nodes MUST bind a canonical 5-segment Additional Authenticated Data (AAD) string:

```text
hanzo:<env>:<namespace>:<workload>:<purpose>
```

Examples:
- `hanzo:prod:hanzo:cloud-kms:master-key`
- `hanzo:prod:hanzo-mpc:mpc-node-0:zapdb`
- `hanzo:prod:hanzo:pqpki:intermediate-ca`

A ciphertext unwrapped under a mismatched environment, namespace, workload, or purpose MUST fail closed inside the HSM (or via the verified `LUXAAD01` 40-byte AAD binding header on Azure `A256KW`). Disk snapshots or stolen PVCs from one pod (`mpc-node-0`) are therefore cryptographically unusable on any sibling pod (`mpc-node-1`, `mpc-node-2`).

#### 4.2 End-to-End Checksums & Protection Level Assertions

- Every Google Cloud KMS encrypt, decrypt, and asymmetric sign call MUST transmit a CRC32C digest of the request payload, assert `verifiedCiphertextCrc32c == true` / `verifiedDataCrc32c == true`, and verify the returned `plaintextCrc32c` / `signatureCrc32c` before accepting the response.
- Every hardware KEK unwrap MUST assert `protectionLevel == "HSM"`. Software protection level (`protectionLevel == "SOFTWARE"`) MAY be accepted explicitly and exclusively for Cloud KMS PQC asymmetric signing keys (such as `PQ_SIGN_ML_DSA_65`) where hyperscaler physical HSM silicon is still rolling out.

#### 4.3 Safe Key-Derivation Migration

Upgrading an encrypted store's KDF (e.g., migrating legacy MPC ZapDB password derivation to HKDF-SHA256) MUST NEVER silently switch derivations without a tested legacy-open and re-wrap migration path, and KDF helpers MUST reject empty/zero-length secrets rather than deriving an all-zero key.

### 5. Sovereign M-of-N Multi-Cloud + Local Fast Threshold Quorum

To eliminate both single-cloud lock-in/subpoena risk and single-site physical loss, Hanzo Cloud standardizes a **6-share Sovereign Quorum** combining **3 independent hyperscaler HSM shares** with **3 local physical hardware HSM shares** via GF(256) Shamir Secret Sharing (for KEK unseal) and Threshold MPC (`Pulsar ML-DSA-65` / `FROST` / `CGGMP21` for active custody):

- **Cloud Shares (3 independent providers, WIF zero-secret):**
  - Share #1: Google Cloud HSM (FIPS 140-3 L3 + `PQ_SIGN_ML_DSA_65`)
  - Share #2: AWS KMS (FIPS 140-3 L3 native `ML_DSA_65`)
  - Share #3: Azure Key Vault / Managed HSM (FIPS 140-3 L3)
- **Local Fast Hardware Shares (3 physical bare-metal hosts, offline-capable):**
  - Share #4: Node 0 (`dgx`) — YubiHSM 2 FIPS / TPM 2.0
  - Share #5: Node 1 (`evo`) — YubiHSM 2 FIPS / TPM 2.0
  - Share #6: Node 2 (`van`) — YubiHSM 2 FIPS / Zymbit / TPM 2.0

#### Quorum Threshold Profiles

| Security Profile | Threshold | Use Case | Threat & Availability Guarantees |
|---|---|---|---|
| **Hot Operational Quorum** | **3-of-6** | KMS master KEK auto-unseal, MPC ZapDB unseal, Tier-1 Intermediate CA unwrap | **0 bits leaked** if any 1 or 2 clouds are compromised or subpoenaed; **100% online reboot survival** during total WAN outage (3 local HSMs resolve via parallel race in ~5–15 ms); **100% cloud DR** if all 3 physical hosts are lost |
| **Root & Cold Custody Quorum** | **4-of-6** | Tier-0 Root CA ceremonies, cold treasury re-keying, emergency quorum rotation | **0 bits leaked** even if **all 3 hyperscalers collude simultaneously** (`3 < 4`: requires >=1 physical local HSM) OR if **all 3 physical servers are stolen** (`3 < 4`: requires >=1 cloud HSM) |

Parallel quorum unseal MUST race all configured shares concurrently and complete as soon as `M` cryptographically verified shares arrive, minimizing boot latency without sacrificing threshold security.

### 6. Performance Delegation & Hot-Path vs. Cold-Path Invariants

HSMs are hardware trust anchors, not per-request signing proxies. Every Hanzo service MUST obey the **Envelope & Short-Lived Delegation Rule**:

| Layer | Typical Latency | Sustained Rate | Normative Role |
|---|---|---|---|
| **Native CPU SIMD (`ML-DSA-65`, Go 1.27 / Rust)** | `0.08–0.15 ms` | `10,000–50,000+ ops/s` | **Hot Path:** ZAP mTLS handshakes, IAM JWT signing, 24h Tier-2 leaf cert issuance |
| **Confidential Enclave (SEV-SNP / Blackwell CC)** | `0.10–0.25 ms` | `50,000+ ops/s` | **Hot Path:** Hardware-isolated high-throughput PQC signing with TEE attestation |
| **Presigned Local Threshold MPC (LAN Pure-PQ ZAP)** | `2–5 ms` online | `500–2,000+ ops/s` | **Hot Custody:** Bridge and wallet signing (asynchronous presign tuples) |
| **On-Prem PCIe HSM (Thales Luna / Utimaco CSe)** | `0.3–1.5 ms` | `2,000–15,000 ops/s` | **Regulated Boundary:** Per-transaction hardware custody where mandated |
| **USB HSM (`yubihsm` / `zymbit` / `nitrokey`)** | `6–20 ms` | `50–150 ops/s` | **Cold Path ONLY:** Boot KEK unseal, quorum share release, policy co-signing |
| **Cloud HSM / KMS (`gcp` / `aws` / `azure`)** | `30–80 ms` | `500–3,000 ops/s` | **Cold Path ONLY:** Tier-0 Root CA (once per 30–90d), boot KEK unseal, `POST /v1/kms/sign` release signing |

1. Services **MUST NOT** route per-request TLS handshakes, API authentication tokens, or high-frequency data-plane traffic directly through a WAN Cloud HSM or a USB HSM.
2. Short-lived delegated signing keys (24h leaf certs, 7–30d IAM keys, presigned MPC tuples) MUST reside strictly in process RAM, MUST NEVER be serialized in plaintext to disk or Kubernetes etcd, and MUST be zeroized in memory immediately upon `Close()` or rotation.

### 7. Self-Service BYOK HSMs & Non-Exportable Attestation-Bound Signing

#### 7.1 Self-Service Bring-Your-Own-Key (BYOK) HSMs

Hanzo Cloud KMS (`apps/kms`) SHALL allow enterprise and sovereign organizations to bind their own external HSM KEK (`gcp`, `aws`, `azure`, `vault`, or `pkcs11`) as the wrapping authority for their per-org encrypted secret store (`HIP-0027`, `HIP-0409`):

- Each tenant BYOK binding MUST authenticate via tenant-scoped WIF / federated OIDC trust (zero static tenant cloud secrets stored in Hanzo KMS) and MUST bind tenant-unique AAD (`hanzo:<env>:org-<org_id>:byok:<key_id>`).
- Revoking Hanzo's WIF access at the customer's Cloud HSM immediately renders the organization's wrapped secrets cryptographically unreadable on Hanzo Cloud ("cryptographic kill-switch").

#### 7.2 Non-Exportable `POST /v1/kms/sign`

- Keys flagged `non_exportable: true` MUST never return private key bytes over any API, CLI, or export route (`403 Forbidden: "key is non-exportable; use POST /v1/kms/sign"`).
- Every `POST /v1/kms/sign` invocation MUST enforce:
  1. Caller authentication + explicit `sign` grant or key-level signing policy;
  2. Attestation verification binding repository, commit SHA, and artifact digest; and
  3. Tamper-evident audit logging of signer identity, key version, digest, and attestation claims.

### 8. Red-Team Security Invariants & Fail-Closed Controls

All implementations of HIP-1509 MUST enforce the following seven non-negotiable controls:

1. **SSRF & Redirect Lockout:** HTTPS-only + strict provider host allowlist + disabled redirects on every STS/KMS/Vault HTTP transport.
2. **Integrity & Protection-Level Verification:** Mandatory CRC32C / `LUXAAD01` AAD verification and `protectionLevel == "HSM"` enforcement.
3. **Zero Silent Fallbacks:** Missing or invalid HSM config, missing grant policy files, or failed unseals MUST fail closed; never fall back to `env` plaintext, in-memory `LocalSigner`, or `measure` allow-all mode.
4. **No Permanent-503 Latch:** Transient boot-time unseal errors MUST retry with bounded backoff rather than latching permanent failure behind `sync.Once`.
5. **NetworkPolicy & SPIFFE Isolation:** Unseal ports (`:9999`, `zap://mpc.zt`) and internal MPC APIs (`:9801`) MUST be unreachable from ingress/edge proxies; all internal unseal links MUST run Pure-PQ mTLS 1.3 (`ML-KEM-1024` + `ML-DSA-65`).
6. **Zero `system:masters` in Workloads & Etcd Hygiene:** Internet-facing or application workloads MUST NOT hold `system:masters` kubeconfigs; plaintext secret backups MUST be purged from etcd.
7. **Memory & Log Hygiene:** Raw KEKs, unwrapped passwords, PKCS#11 PINs, and private keys MUST be stored in mutable `[]byte` buffers (never immutable Go `string` values), zeroized immediately after use, and MUST NEVER appear in logs, metrics, or error strings.

## Rationale

- **Why Multi-Cloud + Local 3-of-6 instead of Dedicated CloudHSM-Only?** Dedicated CloudHSM clusters (`aws cloudhsm` + `azure managed hsm`) cost >$50,000/year, remain vulnerable to WAN outages during pod reboot, and tie custody to cloud providers. Combining per-key AWS KMS (~$1/key/mo native FIPS 140-3 L3 `ML_DSA_65`) + Google Cloud HSM (~$1/key/mo FIPS 140-3 L3 AES-256) + Azure Key Vault with 3 local hardware HSMs (`tpm2` at $0 or 3x YubiHSM 2 FIPS at ~$2,400 CapEx) delivers stronger collusion resistance (`3-of-6` / `4-of-6`), sub-15 ms local unseal, and 100% offline reboot survival for <$30/month OpEx.
- **Why Pure Go Stdlib with Zero CGo?** CGo bindings to vendor C/PKCS#11 SDKs break static `FROM scratch` cross-compilation (`linux/amd64`, `linux/arm64`), expand CVE surface, and complicate rootless immutable builds. Pure Go stdlib HTTP/binary clients for WIF cloud APIs, `yubihsm-connector`, Linux `/dev/tpmrm0`, Zymbit REST, and clean PKCS#11 contracts keep binaries statically linked, auditable, and deterministic.

## Security Considerations

- **Compromise of a single HSM provider** yields 1 share (`1 < 3` and `1 < 4`), leaking information-theoretically zero bits of the root KEK or custody key.
- **Compromise of a single pod's disk or snapshot** fails closed due to per-node canonical 5-part AAD mismatch inside the HSM.
- **Misconfiguration during rollout** is contained by fail-closed startup assertions and bounded retry loops, preventing both silent plaintext degradation and wedged pods.
- **Harvest-now, decrypt-later quantum adversaries** are defeated end-to-end: data at rest is wrapped under CNSA 2.0 quantum-resistant AES-256 KEKs, signing anchors use FIPS 204 `ML-DSA-65`, and all internal unseal links traverse Pure-PQ `ML-KEM-1024` + `ML-DSA-65` ZAP mTLS ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)).

## References

- Lux `LP-7410` — Post-Quantum HSM and Cloud KMS Abstraction (`luxdao/lps`)
- Lux `LP-7420` — Sovereign M-of-N Multi-Cloud and Local Threshold HSM Quorum (`luxdao/lps`)
- Lux `LP-7430` — Three-Tier Pure-PQ Internal Network PKI and Zero-Wildcard SPIFFE mTLS (`luxdao/lps`)
- Lux `LP-7325` — Lux KMS Hardware Security Module Integration (`luxdao/lps`)
- Lux `LP-7323` — LSS-MPC Dynamic Resharing Extension (`luxdao/lps`)
- Lux `LP-4700` & `LP-4790` — Threshold MPC Family Umbrella & Pulsar NIST MPTC (`luxdao/lps`)
- Zoo `ZIP-0014` — Zoo KMS Integration via Lux KMS (`zooai/ZIPs`)
- Zoo `ZIP-0825` — Sovereign Multi-Cloud & Local PQ HSM Custody for DeAI/DeSci (`zooai/ZIPs`)
- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0027](./hip-0027-secrets-management-standard.md) — Secrets Management Standard
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport & gRPC Elimination
- [HIP-0409](./hip-0409-kms-crd.md) — KMS CRD
- [HIP-0413](./hip-0413-mpc-crd.md) — MPC CRD
- [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md) — Three-Tier Pure-PQ Internal Network PKI & Zero-Wildcard SPIFFE mTLS Standard
- Hanzo White Paper — *Beyond Single-Vendor Trust: Cloud HSMs vs. Hardware HSMs in the Post-Quantum Era (2026)* (`hanzoai/papers/cloud-vs-hardware-hsm-2026.md`)
- Reference Implementations — `luxdao/mpc/pkg/hsm` and `hanzoai/cloud/apps/kms`

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
