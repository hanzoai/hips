---
hip: "0409"
title: KMS CRD
author: Hanzo Platform Team
type: Standards Track
category: Operator
status: Final
implementation-go: shipped
implementation-rust: partial
created: 2026-05-19
updated: 2026-12-30
---



# HIP-0409: KMS CRD

## Abstract

The `KMS` CRD is the facade Kind for the Hanzo secrets manager (`luxdao/kms`; `hanzoai/kms` is archived). It is a Service facade with a thicker reconciler: it also produces `KMSSecret` cross-references and Universal-Auth credentials. See HIP-027 for the KMS design.

## Specification

### Group + version

`hanzo.ai/v1`, plural `kmsapps`, shortname `kms`.

### Spec fields

Same shape as `Service` (HIP-400). Conventionally:

- `image.repository`: `ghcr.io/luxdao/kms`
- `ports`: `containerPort: 8080` (HTTP), `containerPort: 9000` (metrics)
- mounts `kms-encryption-key` for at-rest encryption — the bootstrap set, and
  deliberately not a database connection string: the store keeps per-org
  encrypted files (HIP-1134), so there is no separate database to bootstrap
  (HIP-0027 §KMS's Own Secrets, HIP-0144)

### Example CR

```yaml
apiVersion: hanzo.ai/v1
kind: KMS
metadata:
  name: kms
  namespace: hanzo
spec:
  image:
    repository: ghcr.io/luxdao/kms
    tag: v2.4.1
  replicas: 2
  ports:
    - name: http
      containerPort: 8080
      servicePort: 80
  envFrom:
    - secretRef:
        name: kms-secrets
  readinessProbe:
    path: /healthz
    port: 8080
```

### Generated K8s resources

Deployment, Service. KMS itself exposes a CRD (`KMSSecret`) that any other Service can reference via `spec.kmsSecrets`.

### Operator reconciler

`~/work/hanzo/operator/src/controllers/service.rs` (via `KMS` facade).

### Related services

- [HIP-0027](./hip-0027-secrets-management-standard.md) (KMS standard)
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) (ZAP-native Pure-PQ transport)
- [HIP-0413](./hip-0413-mpc-crd.md) (MPC CRD & `mpcrek` unseal)
- [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) (Sovereign Multi-Cloud & Hardware Post-Quantum HSM Standard)
- [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md) (Three-Tier Pure-PQ Internal Network PKI & SPIFFE mTLS)
- Lux `LP-7410` (Post-Quantum HSM and Cloud KMS Abstraction), `LP-7420` (Sovereign M-of-N Multi-Cloud and Local Threshold HSM Quorum), `LP-7430` (Three-Tier Pure-PQ Internal Network PKI and Zero-Wildcard SPIFFE mTLS), and `LP-7325` (KMS Hardware Security Module Integration)
- Zoo `ZIP-0014` (Zoo KMS Integration via Lux KMS), `ZIP-0825` (Sovereign Multi-Cloud & Local PQ HSM Custody), and `ZIP-0826` (Three-Tier Pure-PQ Internal Network PKI)
- All services depend on KMS for secret resolution.

## 2026-12 Production Implementation & Security Invariants

Production Hanzo KMS (`hanzoai/cloud/apps/kms` and `luxdao/kms`) enforces four mandatory security invariants beyond the baseline CRD schema:

### 1. Cloud HSM Auto-Unseal (`CLOUD_KMS_GCP_HSM_KEY` + `CLOUD_KMS_MASTER_KEY_CIPHERTEXT`)

- Production KMS instances MUST NOT mount raw plaintext master keys directly from Kubernetes `Secret` objects or environment variables when HSM auto-unseal is enabled.
- Boot-time master key unseal is configured via `CLOUD_KMS_GCP_HSM_KEY` (validated Cloud KMS HSM `CryptoKey` resource name) and `CLOUD_KMS_MASTER_KEY_CIPHERTEXT` (HSM-wrapped ciphertext of `cloud-master-key`).
- Authentication to Cloud KMS MUST use zero-secret Workload Identity Federation (WIF — short-lived projected Kubernetes OIDC tokens exchanged over `https://sts.googleapis.com` with strict host allowlisting and disabled HTTP redirects), never static service-account JSON key files.
- Every unwrap call MUST bind canonical 5-part AAD (`hanzo:<env>:<namespace>:<workload>:<purpose>`), verify end-to-end CRC32C checksums (`verifiedCiphertextCrc32c` and `plaintextCrc32c`), assert `protectionLevel == "HSM"`, keep the unwrapped master KEK strictly in RAM, and zeroize the buffer on shutdown.

### 2. Fail-Closed KMS Grant Policy Enforcement

- KMS MUST fail closed whenever production HSM configuration is malformed, an HSM unwrap or integrity check fails, or a required KMS grant policy file is missing or unreadable.
- KMS MUST NOT silently downgrade to plaintext `env` master keys, ephemeral in-memory `LocalSigner` keys, or permissive `measure` / allow-all policy modes in production.
- Transient boot-time unreachability of upstream HSM or MPC (`zap://mpc.zt`, default `:9999`) unseal backends MUST be handled via bounded exponential retry loops rather than a one-shot `sync.Once` failure latch that leaves pods permanently returning `503 Service Unavailable`.

### 3. Non-Exportable `POST /v1/kms/sign` Attestation-Bound Signing

- High-value signing keys (release signing, build attestation, organizational authority keys) MUST be provisioned as **non-exportable**. Any attempt to read or export private key material via secret retrieval routes MUST fail closed with `403 Forbidden` (`"key is non-exportable; use POST /v1/kms/sign"`).
- Remote signing is exposed exclusively through `POST /v1/kms/sign`, which requires:
  1. Authenticated caller identity (IAM JWT or SPIFFE mTLS identity);
  2. Explicit authorization via a scoped `sign` grant, per-key signing policy, or SuperAdmin authority; and
  3. Attestation-bound request parameters (validating repository, commit digest, and artifact binding claims before producing a signature).

### 4. Multi-Cloud M-of-N Threshold KEK Unseal

- In accordance with [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md), root KEK custody scales from single-cloud HSM auto-unseal to a **3-of-6** (auto-unseal & hot KMS/MPC) and **4-of-6** (Tier-0 Root CA & cold DR) GF(256) Shamir / threshold quorum spanning three independent hyperscaler HSMs (Google Cloud HSM, AWS KMS `ML_DSA_65`, Azure Key Vault / Managed HSM) and three local physical hardware HSMs (`dgx`, `evo`, `van`).
- All internal KMS traffic between `cloud`, `kms`, and `mpc` (`zap://mpc.zt`, default `:9999`) rides Pure-PQ mTLS 1.3 binary ZAP (`ML-KEM-1024` + `ML-DSA-65`) with 24h SPIFFE workload leaf certificates ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)).

## Status

Implemented in `hanzoai/operator` v0.3.0+ and `hanzoai/cloud/apps/kms` (December 2026 Cloud HSM auto-unseal, fail-closed grant policy, and `POST /v1/kms/sign` shipped). CR `kms` active in cluster.
