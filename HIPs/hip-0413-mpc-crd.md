---
hip: "0413"
title: MPC CRD
author: Hanzo Platform Team
type: Standards Track
category: Operator
status: Final
implementation-go: shipped
implementation-rust: partial
created: 2026-05-19
updated: 2026-12-30
---



# HIP-0413: MPC CRD

## Abstract

The `MPC` CRD describes a Multi-Party Computation cluster (`luxdao/mpc`). It runs an n-of-m threshold signing network for cross-chain wallets and operator-controlled keys. The reconciler emits a StatefulSet of `replicas` peers and a headless Service for peer discovery; optionally adds a dashboard Deployment and a cache Deployment.

## Specification

### Group + version

`hanzo.ai/v1`, plural `mpcs`, shortname `hmpc`.

### Spec fields

| Field | Type | Description |
|---|---|---|
| `image` | ImageSpec | `luxdao/mpc` (or hanzo-vendored equivalent) |
| `replicas` | int | total peers (n) |
| `threshold` | int | signing threshold (m, where m ≤ n) |
| `p2pPort` | int | peer-to-peer port |
| `apiPort` | int | API port |
| `resources` | ResourceRequirements | requests/limits |
| `dashboard` | MPCDashboardSpec | optional dashboard Deployment |
| `cache` | MPCCacheSpec | optional cache Deployment |
| `ingress` | IngressSpec | optional Ingress |

### Example CR

```yaml
apiVersion: hanzo.ai/v1
kind: MPC
metadata:
  name: hanzo-mpc
  namespace: hanzo
spec:
  image:
    repository: ghcr.io/hanzoai/mpc
    tag: 1.2.9
  replicas: 5
  threshold: 3
  p2pPort: 7000
  apiPort: 8080
  dashboard:
    enabled: true
    image: ghcr.io/luxdao/mpc-dashboard:1.1.3
```

### Generated K8s resources

- StatefulSet (peer cluster)
- Headless Service (peer discovery)
- ClusterIP Service (API)
- Optional Dashboard Deployment + Service
- Optional Cache Deployment + Service

### Operator reconciler

`~/work/hanzo/operator/src/controllers/mpc.rs`.

### Related services

- [HIP-0084](./hip-0084-pulsar-m-dkg.md) (Pulsar M-DKG)
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) (ZAP-native Pure-PQ transport)
- [HIP-0409](./hip-0409-kms-crd.md) (KMS CRD & Cloud HSM auto-unseal)
- [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) (Sovereign Multi-Cloud & Hardware Post-Quantum HSM Standard)
- [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md) (Three-Tier Pure-PQ Internal Network PKI & SPIFFE mTLS)
- Lux `LP-7410` (Post-Quantum HSM and Cloud KMS Abstraction), `LP-7420` (Sovereign M-of-N Multi-Cloud and Local Threshold HSM Quorum), `LP-7430` (Three-Tier Pure-PQ Internal Network PKI and Zero-Wildcard SPIFFE mTLS), `LP-7325` (KMS Hardware Security Module Integration), and `LP-7323` (LSS-MPC Dynamic Resharing)
- Zoo `ZIP-0825` (Sovereign Multi-Cloud & Local PQ HSM Custody) and `ZIP-0826` (Three-Tier Pure-PQ Internal Network PKI)

## 2026-12 Production Implementation & Security Invariants

Production `MPC` deployments (`luxdao/mpc` across 3-node / 5-node StatefulSets) enforce strict transport isolation, fail-closed post-quantum cryptography, and per-node heterogeneous HSM backing:

### 1. Pure-PQ Multi-Port Topology & ZAP-HTTP (`:9802`)

Legacy plaintext HTTP/gRPC ports are retired in production. Each `mpc-node` pod exposes three strictly segregated Pure-PQ listeners:

| Port | Wire Protocol | Purpose | Allowed Callers |
|---|---|---|---|
| **`:9999`** (`zap://mpc.zt`) | Pure-PQ Binary ZAP (`ML-KEM-1024` + `ML-DSA-65`) | KMS root-encryption-key unseal (`mpcrek`) | SPIFFE-authenticated `cloud` / `kms` workloads ONLY |
| **`:9801`** | Pure-PQ Binary ZAP (`ML-KEM-1024` + `ML-DSA-65`) | Safe / Vault / Wallet internal binary ZAP API & Quasar HA coordinator election | Internal MPC peers & authorized internal control-plane services ONLY |
| **`:9802`** | Pure-PQ mTLS 1.3 ZAP-HTTP (`zap-stream/1`) | MPC Dashboard UI and external HTTP API surface | Edge / Ingress proxy ONLY |

### 2. Hardened Kubernetes NetworkPolicy

- Every production `MPC` namespace MUST enforce a default-deny ingress `NetworkPolicy` that **strictly restricts `hanzo-ingress` / edge proxies to TCP `:9802` ONLY**.
- Edge / ingress pods MUST be explicitly blocked at Layer 3/4 from reaching `:9999` (KMS unseal) and `:9801` (internal Safe/Vault binary ZAP), preventing any compromised edge proxy from invoking root unseal or internal custody RPCs.
- Peer-to-peer threshold signing traffic is restricted strictly to `mpc-node` StatefulSet members bearing valid 24h SPIFFE `ML-DSA-65` leaf certificates (`spiffe://hanzo.internal/ns/hanzo-mpc/sa/mpc-node`).

### 3. Per-Node Heterogeneous Cloud & Hardware HSM Backing (`luxdao/mpc/pkg/hsm`)

- Each MPC node binds its local ZapDB share database to an independent hardware or cloud HSM KEK via pure Go stdlib (zero CGo) providers in `luxdao/mpc/pkg/hsm`:
  - **Cloud HSM / KMS (WIF, zero static keys):** `gcp` (Google Cloud HSM / KMS + CRC32C), `aws` (AWS STS WIF + native FIPS 140-3 Level 3 `ML_DSA_65` / `ML_DSA_SHAKE_256` & ECDSA), `azure` (Azure Key Vault / Managed HSM Entra WIF + `A256KW`/`LUXAAD01` AAD), and `vault` (HashiCorp Vault / OpenBao Transit K8s/OIDC JWT + mandatory context AAD).
  - **Local Physical Hardware HSMs (offline-capable):** `zymbit` (Zymbit SCM / HSM6 local REST + AES-GCM AAD), `tpm2` (Linux `/dev/tpmrm0` PCR-bound `sha256:0,2,7`, persistent SRK `0x81000001`), `yubihsm` (YubiHSM 2 binary wire over `yubihsm-connector` SCP03), and `pkcs11` (universal RFC 5649 `CKM_AES_KEY_WRAP_PAD` + `CKM_AES_GCM` for Nitrokey HSM 2, Thales Luna, Utimaco, Entrust nShield, and AWS CloudHSM).
- Each node MUST bind its ZapDB KEK unwrap to a distinct canonical 5-part AAD (`hanzo:<env>:<namespace>:<workload>:<purpose>`, e.g., `hanzo:prod:hanzo-mpc:mpc-node-0:zapdb`) so a stolen disk image or volume snapshot from one node is cryptographically useless on any other node.
- Nodes operating under a sovereign **3-of-6 / 4-of-6** quorum combine 3 hyperscaler HSM shares with 3 local hardware shares per [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md).

### 4. Fail-Closed Post-Quantum Handshakes (`ML-KEM-768+`)

- Production `MPC` pods MUST set `HANZO_ZAP_REQUIRE_PQ=true`.
- Every ZAP, ZAP-HTTP (`:9802`), and inter-node threshold link MUST enforce post-quantum key encapsulation at **`ML-KEM-768` or higher** (defaulting to **`ML-KEM-1024`**) paired with **`ML-DSA-65`** peer authentication.
- Classical-only TLS handshakes, non-PQ certificate chains, or missing HSM configurations MUST fail closed immediately rather than falling back to classical ciphers or unsealed plaintext storage.

## Status

Implemented in `hanzoai/operator` v0.3.0+ and `luxdao/mpc` (Pure-PQ `:9999`/`:9801`/`:9802`, hardened NetworkPolicy, 8 zero-CGo HSM providers, and fail-closed `ML-KEM-768+` shipped). CR `hanzo-mpc` active in cluster.
