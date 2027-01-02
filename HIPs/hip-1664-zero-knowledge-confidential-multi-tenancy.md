---
hip: 1664
title: "Zero-Knowledge Confidential Multi-Tenancy (Per-Org Encryption, NVIDIA TEE-I/O, SEV-SNP/TDX & Lux FHE)"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Engineering"
type: Standards Track
category: Security
status: Draft
implementation-go: partial
implementation-rust: partial
created: 2027-01-02
requires: HIP-0005, HIP-0026, HIP-0118, HIP-0413, HIP-1134, HIP-1173, HIP-1340, HIP-1341, HIP-1528, HIP-1662
---

# HIP-1664: Zero-Knowledge Confidential Multi-Tenancy (Per-Org Encryption, NVIDIA TEE-I/O, SEV-SNP/TDX & Lux FHE)

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1664` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Cryptographic Stack:** Pure-PQ `ML-DSA-65/87` + `ML-KEM-1024`, Lux MPC (`corona` / `pulsar` / `magnetar`), Lux FHE (`luxfi/fhe`), ZAP `:9999` + UDS
> - **Verification Suites:** `hanzo-bench sec-bench` (`T1–T5`) · `hanzo-bench crypto-bench` (`hanzoai/bench`)
> - **Companion Standards:** [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) · [HIP-0026](./hip-0026-identity-access-management-standard.md) · [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) · [HIP-0413](./hip-0413-mpc-crd.md) · [HIP-1134](./hip-1134-kms-secret-custody.md) · [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md) · [HIP-1340](./hip-1340-principal-identity-statements-and-clearance.md) · [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) · [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) · [HIP-1662](./hip-1662-hanzo-benchmark-standard.md)

## Abstract

This specification defines **Zero-Knowledge Confidential Multi-Tenancy** across the Hanzo platform: a layered
isolation and cryptographic custody architecture in which every organization operates inside a dedicated bare
namespace (`org == ns`) and progresses monotonically across three cryptographic protection tiers:

1. **Tier 1 — Per-Org Unique Envelope Encryption (`kms-per-org`, mandatory default):** Every org holds a unique Key
   Encryption Key (KEK) at `/orgs/<org>/kek` in Hanzo KMS ([HIP-1134](./hip-1134-kms-secret-custody.md)) backed by Lux
   threshold MPC (`corona` / `pulsar` / `magnetar`, [HIP-0413](./hip-0413-mpc-crd.md)), wrapping distinct per-service
   Data Encryption Keys (DEKs) for SQL, KV, Datastore, S3, and `.plebank`/memory stores, with optional customer-held
   BYOK/HYOK threshold shares and **zero implicit operator decryption**.
2. **Tier 2 — Hardware Confidential Compute and Attested Key Release (`tee-nvcc-sev-tdx`):** CPU workloads execute
   inside **AMD SEV-SNP** or **Intel TDX** enclaves via `hanzo-vm`, GPU and PCIe traffic executes inside **NVIDIA
   Confidential Computing + TEE-I/O** (Hopper and Blackwell encrypted GPU memory and encrypted PCIe DMA bounce
   buffers), and KMS + Lux MPC release org DEKs over Pure-PQ mTLS 1.3 ZAP `:9999` strictly after verifying a fresh
   composite hardware attestation quote.
3. **Tier 3 — Lux FHE Blind Control Service and Core Data (`lux-fhe-blind`):** Sensitive org metadata, PII, billing
   and identity attributes, encrypted secret metadata, policy predicates, vector lookups, and metering run under
   **Lux FHE** (`luxfi/fhe`, TFHE and CKKS) with org-owned evaluation keys and Lux MPC threshold decryption so platform
   control services route, authorize, and meter without observing plaintext.

All isolation invariants (`T1–T5`) and cryptographic overhead measurements bind directly into `hanzo-bench sec-bench`
and `hanzo-bench crypto-bench` ([HIP-1662](./hip-1662-hanzo-benchmark-standard.md)) on daily Factory CI.

## Motivation

Logical multi-tenancy alone protects tenants from each other under normal software execution, but leaves three
structural trust gaps open:

1. **Shared Key Blast Radius:** Encrypting a shared database or object bucket under a single cluster-wide storage key
   allows any host compromise, backup leak, or privileged operator action to expose every org simultaneously.
2. **Host, Hypervisor, and PCIe Bus Exposure:** Standard virtualization leaves model weights, customer prompts,
   activations, KV caches, and plaintext records readable to the host kernel, hypervisor, and unencrypted PCIe DMA
   transfers between CPU and GPU memory.
3. **Control-Service Metadata Visibility:** Even when payloads are encrypted at rest and inside TEEs, plaintext
   routing tables, identity attributes, secret tags, policy predicates, and usage counters expose sensitive customer
   metadata to control services.

Combining bare org namespace isolation (`org == ns`) with per-org MPC-backed KMS envelopes, hardware-attested
CPU+GPU+PCIe TEEs, and Lux FHE blind control evaluation eliminates implicit platform visibility at rest, in transit,
in compute, and during control-service evaluation — without fragmenting the single-cluster data topology defined in
[HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md).

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this
document are to be interpreted as in RFC 2119.

### 1. Bare Org Namespace Isolation (`org == ns`)

#### 1.1 Canonical Namespace Mapping and Labels

Every customer organization MUST execute its workloads in a dedicated bare Kubernetes and `hanzo-vm` namespace whose
name equals the canonical IAM organization slug (`<org>`, for example `dds`). Legacy prefixed namespaces (`tenant-*`)
are retired and MUST NOT be provisioned for new organizations.

Every operator-managed org namespace MUST carry the following immutable labels:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: dds
  labels:
    hanzo.ai/org: dds
    hanzo.ai/managed-by: platform
    pod-security.kubernetes.io/enforce: restricted
```

The platform operator MUST reject any reconciliation request whose namespace name disagrees with `hanzo.ai/org` or
lacks `hanzo.ai/managed-by=platform`.

#### 1.2 Reserved-Namespace Denylist

IAM organization creation, gateway org resolution, and the Kubernetes/`hanzo-vm` namespace reconciler MUST enforce an
explicit reserved-namespace denylist. No customer organization MAY claim a slug matching any entry below:

| Reserved Pattern | Purpose |
| :--- | :--- |
| `hanzo` | Core platform system namespace |
| `hanzo-*` | Platform infrastructure, build, storage, and operator namespaces |
| `lux-*` | Lux blockchain, MPC, and consensus namespaces |
| `zoo-*` | Zoo research and foundation namespaces |
| `kube-*` | Kubernetes control and system namespaces |
| `default` | Unscoped cluster default namespace (workloads prohibited) |
| `admin` | Reserved SuperAdmin IAM organization ([HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)) |
| `system` | Internal host and bootstrap services |
| `team` | Reserved organizational routing slug |
| `tenant-*` | Retired legacy namespace prefix; rejected to block dual-namespace confusion |

Valid org slugs MUST match `^[a-z][a-z0-9-]{1,47}[a-z0-9]$` and MUST fail closed if matched against the denylist
above.

#### 1.3 Operator-Reconciled Fail-Closed Network Policies

Before scheduling any pod or `hanzo-vm` instance inside `<org>`, the platform operator MUST reconcile two fail-closed
network policies in that namespace:

1. **`org-isolation-ingress`:** Default-denies all ingress from other namespaces. Permits ingress strictly from:
   - pods in the same `<org>` namespace, and
   - verified platform ingress/gateway endpoints authenticated via Pure-PQ mTLS 1.3 ([HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)).
2. **`org-zt-only-egress`:** Default-denies all outbound traffic, including broad `0.0.0.0/0` internet access and
   cluster-wide RFC1918 CIDR ranges. Permits egress strictly to:
   - same-namespace `<org>` peers over ZAP `:9999`,
   - local node UDS endpoints where explicitly mounted for IAM/KMS/ZAP,
   - the org's Zero Trust overlay edge-routers on Pure-PQ ZAP `:9999`, and
   - cluster DNS (`UDP/TCP 53`) scoped to service discovery.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: org-isolation-ingress
  namespace: dds
spec:
  podSelector: {}
  policyTypes: [Ingress]
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              hanzo.ai/org: dds
    - from:
        - namespaceSelector:
            matchLabels:
              hanzo.ai/role: edge-gateway
          podSelector:
            matchLabels:
              app.kubernetes.io/name: hanzo-gateway
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: org-zt-only-egress
  namespace: dds
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              hanzo.ai/org: dds
      ports:
        - protocol: TCP
          port: 9999
    - to:
        - namespaceSelector:
            matchLabels:
              hanzo.ai/role: zt-router
      ports:
        - protocol: TCP
          port: 9999
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
```

#### 1.4 Org-Scoped Zero Trust Overlay, IAM RBAC, and Shared Store Isolation

Namespace isolation composes with four orthogonal boundaries:

1. **Zero Trust ServicePolicy (`@org-<org>`, [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md)):** Every
   workload identity issued by Hanzo CA ([HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md))
   carries role attribute `@org-<org>`. The ZT controller enforces bind and dial `ServicePolicy` rules matching
   `@org-<org>` exclusively; cross-org service dials fail closed at the overlay router.
2. **Native IAM RBAC ([HIP-0026](./hip-0026-identity-access-management-standard.md), [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md)):**
   Org admins (`isAdmin == true`) administer solely their own org's roles, workloads, and keys. SuperAdmin
   (`owner == "admin"`) is strictly separated from org admin and carries zero implicit access to org plaintext (§2.3).
3. **1 DB per Service + Fail-Closed PostgreSQL RLS ([HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md)):**
   Relational services maintain 1:1 parity (`<service>.db` local SQLite, `<service>` PostgreSQL DB on `hanzo-sql`),
   isolating every tenant table via `org_id` with `ENABLE` + `FORCE ROW LEVEL SECURITY` bound to `SET LOCAL app.org_id`.
   Per-tenant `s_<52>` schemas remain strictly forbidden.
4. **Native Store Partitioning:** `hanzo-kv` enforces mandatory `<org>/` key-prefix ACLs on every RPC; `hanzo-datastore`
   enforces `org_id` row policies and per-org partition encryption keys; `hanzo-s3` enforces org-scoped bucket/prefix
   ownership with per-org KMS wrapping; `hanzo-kms` isolates every org under `/orgs/<org>/` ([HIP-1134](./hip-1134-kms-secret-custody.md)).

### 2. Tier 1 — Per-Org Unique Envelope Encryption (`kms-per-org`, Mandatory Default)

Tier 1 (`kms-per-org`) is the unconditional baseline for every organization on the platform. No org MAY operate without
a unique per-org KEK and per-service DEK hierarchy.

#### 2.1 Per-Org KEK Hierarchy and Lux Threshold MPC Custody

Each organization MUST be provisioned a unique 256-bit root Key Encryption Key (KEK) addressed at `/orgs/<org>/kek`
in Hanzo KMS ([HIP-1134](./hip-1134-kms-secret-custody.md)).

1. **Threshold MPC Backing ([HIP-0413](./hip-0413-mpc-crd.md)):** Org KEKs MUST NOT exist in plaintext on any single
   KMS node or disk volume. KEK generation, rotation, and DEK wrap/unwrap operations MUST execute across the Lux
   threshold MPC cluster (`corona` / `pulsar` / `magnetar`, $t$-of-$n$ distributed custody over Pure-PQ mTLS 1.3 ZAP
   `:9999`). Legacy classical or deprecated threshold protocols are strictly forbidden.
2. **Optional Customer BYOK / HYOK Threshold Share:** An org MAY register a customer-hosted MPC participant holding an
   independent threshold share (Hold Your Own Key, HYOK) or import a customer-wrapped KEK seed over `ML-KEM-1024`
   (Bring Your Own Key, BYOK). In HYOK mode, the threshold $t$ MUST require the customer share so that revoking or
   disconnecting the customer endpoint immediately halts all new DEK unwraps across the platform.
3. **Key Rotation:** KEKs MUST support versioned non-disruptive rotation (`/orgs/<org>/kek/v{N}`) using atomic
   DEK re-wrapping without rewriting underlying bulk ciphertexts.

#### 2.2 Per-Service DEKs and Context-Bound AEAD

From `/orgs/<org>/kek`, KMS derives or wraps distinct 256-bit Data Encryption Keys (DEKs) per storage service and
rotation epoch:

| Storage Surface | DEK Scope | Encrypted Payload | Mandatory AAD Binding |
| :--- | :--- | :--- | :--- |
| `hanzo-sql` | `/orgs/<org>/dek/sql/v{N}` | Tenant-sensitive columns, row payloads, and WAL archive blocks | `org_id \|\| "sql" \|\| db \|\| table \|\| row_id \|\| key_ver` |
| `hanzo-kv` | `/orgs/<org>/dek/kv/v{N}` | Bucket entry values and versioned snapshots | `org_id \|\| "kv" \|\| bucket \|\| key \|\| rev \|\| key_ver` |
| `hanzo-datastore` | `/orgs/<org>/dek/datastore/v{N}` | Org-scoped columnar data parts and index blocks | `org_id \|\| "datastore" \|\| table \|\| part_id \|\| key_ver` |
| `hanzo-s3` | `/orgs/<org>/dek/s3/v{N}` | Object payloads, multipart chunks, and custom object metadata | `org_id \|\| "s3" \|\| bucket \|\| object_key \|\| etag \|\| key_ver` |
| `.plebank` & Memory | `/orgs/<org>/dek/memory/v{N}` | Org-private `.plebank` parameter banks, `BitDelta` adapters, and semantic memory shards | `org_id \|\| "memory" \|\| bank_id \|\| shard_id \|\| key_ver` |

All Tier-1 envelopes MUST use authenticated encryption (`AES-256-GCM` or `XChaCha20-Poly1305`) with 96-bit/192-bit
unique nonces and explicit Associated Authenticated Data (AAD) binding `(org_id, service_id, resource_id, key_ver)`.
Ciphertext transplanted between orgs, services, tables, or objects MUST fail tag verification and abort read execution.

#### 2.3 Zero Operator Decryption by Default and Consent-Gated Support Access

Platform operators holding SuperAdmin identity (`owner == "admin"`, [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md))
MUST hold **zero implicit decrypt capability** over any organization's KEK or DEKs. SuperAdmin credentials authorize
lifecycle, billing, quota, and namespace operations, never silent plaintext inspection.

When an org explicitly requests time-limited platform support requiring decryption of specific records, access MUST
follow a three-step cryptographic consent protocol:

1. **Org-Signed Consent Capability ([HIP-1340](./hip-1340-principal-identity-statements-and-clearance.md)):** An
   authenticated org admin (`isAdmin == true` in `<org>`) signs a scoped `PrincipalStatement` with `ML-DSA-65`
   naming:
   - `grant_id`: unique grant identifier,
   - `org_id`: target organization slug,
   - `grantee_did`: specific named SuperAdmin DID (`did:hanzo:admin:<user>`),
   - `scope`: exact service and resource prefix (for example `s3:logs/incident-42/*`),
   - `not_before` and `expires_at`: mandatory bounded TTL (maximum 24 hours; non-renewable without fresh signature),
   - `justification_sha256`: digest of the support ticket reference.
2. **KMS + MPC Enforcement:** KMS and Lux MPC MUST verify the org admin's `ML-DSA-65` signature, active IAM membership,
   non-revocation status, and TTL bounds before issuing a time-bound decrypt session bound strictly to `scope`.
3. **Immutable Audit Trail:** Grant issuance, every decrypt invocation, and early revocation MUST be written synchronously
   and immutably to `hanzo-datastore` (`audit_log`), visible immediately to the org's own administrators. Revoking
   `grant_id` invalidates the decrypt session immediately.

### 3. Tier 2 — Hardware Confidential Compute and Attested Key Release (`tee-nvcc-sev-tdx`)

Tier 2 (`tee-nvcc-sev-tdx`) extends Tier-1 custody from storage into active compute memory and device interconnects,
eliminating the host OS, hypervisor, and physical PCIe bus from the org's Trusted Computing Base (TCB).

#### 3.1 CPU Enclaves (`AMD SEV-SNP` and `Intel TDX`)

Confidential org workloads MUST launch inside hardware-isolated `hanzo-vm` guests backed by:

- **AMD SEV-SNP** (Secure Encrypted Virtualization – Secure Nested Paging): AES-XTS hardware memory encryption per
  ASID, Reverse Map Table (RMP) page-ownership integrity, `DEBUG == 0`, and hardware-signed attestation reports rooted
  in AMD VCEK/ARK certificates.
- **Intel TDX** (Trust Domain Extensions): Hardware-encrypted Trust Domain private memory via MKTME, TDX Module
  enforced isolation from the VMM, `DEBUG == 0`, and DCAP quotes rooted in Intel PCK/Root CA certificates.

The `hanzo-vm` launcher MUST enforce measured boot of the guest kernel, initramfs, and rootfs digest, disable guest
memory dumps, disable unencrypted virtio console logging of payloads, and refuse launch if the host lacks verified
SEV-SNP or TDX hardware capability.

#### 3.2 GPU and I/O Enclaves (`NVIDIA Confidential Computing + TEE-I/O`)

GPU-accelerated inference, training, and vector workloads for Tier-2 orgs MUST execute on **NVIDIA Hopper or Blackwell**
GPUs running with both **NVIDIA Confidential Computing (CC-On)** and **TEE-I/O** enabled:

1. **Encrypted GPU Memory:** Model weights, KV caches, prompts, intermediate activations, and fine-tuning gradients
   remain encrypted in GPU HBM/VRAM outside the GPU die boundary.
2. **Encrypted PCIe DMA Bounce Buffers (TEE-I/O):** All host-to-GPU and GPU-to-host DMA transfers between the CPU
   SEV-SNP/TDX enclave and the GPU pass through hardware-authenticated, encrypted PCIe TEE-I/O channels (IDE / SPDM
   session keys negotiated directly between CPU TEE and GPU hardware). **Zero plaintext** MAY traverse the PCIe bus or
   host staging memory.
3. **Device Attestation:** Each assigned GPU MUST produce a signed NVIDIA Remote Attestation Service (NRAS) token or
   offline-verified Reference Integrity Manifest (RIM) evidence bundle proving CC-On, TEE-I/O active, non-debug signed
   GPU firmware, and matched driver measurement.

#### 3.3 Attested Key Release (AKR) Protocol

For Tier-2 orgs, KMS and Lux MPC MUST NOT release plaintext DEKs over standard bearer authentication alone. Key
release MUST execute the **Attested Key Release (AKR)** handshake over Pure-PQ mTLS 1.3 ZAP `:9999`:

```text
Enclave (hanzo-vm SEV-SNP/TDX + NVIDIA CC/TEE-I/O)        KMS + Lux MPC (ZAP :9999)
  |                                                                   |
  | 1. AKRChallengeReq(org_id, service_id, enclave_kem_pk) ---------> |
  |                                  (ML-KEM-1024 ephemeral pubkey)   |
  | <----------- 2. AKRChallengeResp(nonce_256, issued_at, ttl=30s) - |
  |                                                                   |
  | [Bind H(nonce_256 || enclave_kem_pk || org_id) into report_data]  |
  | [Collect CPU Quote (SEV-SNP/TDX) + GPU Report (NRAS/RIM/TEE-I/O)] |
  |                                                                   |
  | 3. AKRReleaseReq(cpu_quote, gpu_report, oci_digest, nonce_256) -> |
  |                                                                   |
  |                                 [Verify Pure-PQ mTLS + @org-<org>]|
  |                                 [Verify nonce freshness <= 30s]   |
  |                                 [Verify CPU Quote & TCB >= min]   |
  |                                 [Verify GPU NRAS/RIM + TEE-I/O]   |
  |                                 [Verify pinned OCI/VM digest]     |
  |                                 [MPC unwrap DEK; wrap to kem_pk]  |
  |                                                                   |
  | <----------- 4. AKRReleaseResp(mlkem_ct, wrapped_dek, lease_ttl)- |
  |                                                                   |
  | [Decapsulate inside TEE RAM only; zeroize on lease expiry/exit]   |
```

Normative AKR requirements:

1. **Cryptographic Nonce and Key Binding:** The attestation `report_data` field in both the CPU quote and GPU evidence
   MUST bind `SHA-256(nonce_256 || enclave_kem_pk || org_id)` to prevent quote replay and relay attacks.
2. **Pinned Measurement Allowlist:** KMS MUST verify that the measured `hanzo-vm` guest kernel/rootfs hash and the
   `hanzo-engine` (or workload) OCI digest match the org's signed release allowlist. Unsigned or floating image tags
   MUST be rejected.
3. **Fail-Closed Verification:** Any expired nonce (`> 30s`), debug-flag violation (`DEBUG != 0`), outdated CPU/GPU
   TCB firmware, missing TEE-I/O PCIe encryption claim, or digest mismatch MUST fail closed with zero key release and
   emit a high-severity security event to `hanzo-datastore`.
4. **Enclave-Sealed Delivery:** The unwrapped DEK MUST be encapsulated to `enclave_kem_pk` using `ML-KEM-1024` +
   AES-256-GCM inside the Lux MPC threshold boundary so that neither KMS transport proxies nor host memory ever
   observe the unwrapped DEK. Enclave memory holding DEKs MUST be zeroized on lease expiry or workload termination.

### 4. Tier 3 — Lux FHE Blind Control Service and Core Data (`lux-fhe-blind`)

Tier 3 (`lux-fhe-blind`) removes plaintext visibility from platform control services themselves by evaluating core
org metadata, policy predicates, search/vector scoring, and metering homomorphically under **Lux FHE** (`luxfi/fhe`).

#### 4.1 Cryptographic Schemes and Key Custody

Tier-3 deployments use two complementary lattice schemes from `luxfi/fhe` with $\ge 128$-bit post-quantum security
parameters:

| Scheme | Domain | Primary Platform Operations |
| :--- | :--- | :--- |
| **TFHE** | Boolean and low-precision integer arithmetic (`u8`–`u64`) with programmable bootstrapping | Exact equality/range SQL predicates, IAM policy/RBAC bit evaluation, secret metadata filtering, quota threshold checks |
| **CKKS** | Leveled fixed-point approximate arithmetic (SIMD packed slots) | Private semantic vector inner-product/cosine scoring, encrypted telemetry/metering aggregation, private routing score evaluation |

Key lifecycle invariants:

1. **Threshold FHE Secret Key:** Each Tier-3 org's FHE secret key $sk_{\text{FHE}}$ MUST be generated via Lux MPC
   distributed key generation (`corona` / `pulsar` / `magnetar`, [HIP-0413](./hip-0413-mpc-crd.md)) with optional
   customer HYOK share. $sk_{\text{FHE}}$ MUST NEVER assemble on any control-service host.
2. **Public Evaluation Keys:** The org publishes public encryption key $pk_{\text{FHE}}$ and evaluation keys
   (`evk`: bootstrapping, key-switching, relinearization, and Galois rotation keys) to the platform control service.
   Evaluation keys enable arbitrary homomorphic computation without granting decryption capability.
3. **Bounded Threshold Decryption:** Only the final minimal result ciphertext (for example, a 1-bit `allow/deny`
   decision, a top-$k$ index mask, or an end-of-period invoice total) is threshold-decrypted — either directly inside
   an attested Tier-2 enclave (§3.3) or via customer-consented Lux MPC decryption.

#### 4.2 Blind Control Service and Core Data Surfaces

For Tier-3 organizations, the following control-service records and operations MUST execute over Lux FHE ciphertexts:

1. **Org PII, Identity, and Billing Attributes:** Legal names, tax identifiers, contact details, jurisdiction flags,
   and billing tier attributes are stored encrypted under $pk_{\text{FHE}}$. Compliance and eligibility checks evaluate
   as TFHE circuits and emit signed clearance results ([HIP-1340](./hip-1340-principal-identity-statements-and-clearance.md))
   without exposing raw PII to control services.
2. **Encrypted Secret Metadata:** Beyond Tier-1 encryption of secret values, Tier-3 encrypts secret tags, labels,
   rotation windows, and environment selectors under TFHE so KMS listings and expiration sweeps operate blindly.
3. **Blind SQL, Vector, and Policy Predicates:** Control-service filters over encrypted `hanzo-sql` columns evaluate
   TFHE comparison circuits; encrypted semantic retrieval evaluates CKKS dot products over packed vectors; access
   policies evaluate encrypted attribute predicates into a ciphertext decision bit.
4. **Private Routing and Metering:** Token counts, GPU-seconds, and storage byte deltas accumulate homomorphically
   into per-org encrypted counters (CKKS / TFHE adders). Quota enforcement compares encrypted running usage against
   encrypted org limits via TFHE comparison, releasing only a boolean `within_quota` bit to the router.

### 5. Org Confidentiality Profile and Non-Downgrade Contract

Every organization declares its active confidentiality tier in its operator-reconciled `OrgSecurityProfile` resource
(and mirrored in IAM org metadata):

```yaml
apiVersion: hanzo.ai/v1
kind: OrgSecurityProfile
metadata:
  name: dds
  namespace: dds
spec:
  org: dds
  tier: tee-nvcc-sev-tdx # kms-per-org | tee-nvcc-sev-tdx | lux-fhe-blind
  kms:
    kekPath: /orgs/dds/kek
    mpcCluster: hanzo-mpc
    mpcProtocol: pulsar # corona | pulsar | magnetar
    customerHyokShare: true
    operatorDecryptDefault: deny
  tee:
    cpuEnclave: [sev-snp, tdx]
    gpuEnclave: nvidia-cc-tee-io
    akrMaxNonceAgeSeconds: 30
    requirePinnedOciDigest: true
  fhe:
    enabled: false
    schemes: [tfhe, ckks]
    securityBits: 128
  downgradePolicy:
    allowSilentDowngrade: false
    requireQuorumConsent: true
```

Normative tier transition rules:

1. **Mandatory Baseline:** Every org defaults to `tier: kms-per-org` with `operatorDecryptDefault: deny`.
2. **Monotonic Upgrades:** An org admin MAY upgrade `kms-per-org -> tee-nvcc-sev-tdx -> lux-fhe-blind` self-service.
3. **No Silent Downgrade:** Platform automation, scheduler fallback, or hardware unavailability MUST NEVER silently
   downgrade a `tee-nvcc-sev-tdx` or `lux-fhe-blind` workload onto non-confidential nodes or plaintext control paths.
   If qualifying TEE hardware or FHE evaluation capacity is unavailable, scheduling MUST fail closed. Explicit
   downgrade requires a dual-signed org-admin `HIP-1340` statement logged immutably to `hanzo-datastore`.

### 6. Continuous Verification (`HIP-1662` / `sec-bench` and `crypto-bench`)

All isolation boundaries and cryptographic overhead budgets MUST be verified continuously under the pure-Rust
`hanzo-bench` harness ([HIP-1662](./hip-1662-hanzo-benchmark-standard.md)) on automated daily Factory CI
(`.hanzo/workflows/daily-benchmarks.yml`), emitting signed `hanzo.bench.receipt.v1` receipts (`receipt_sha256` +
`signature_mldsa65`) to `/v1/research`.

#### 6.1 `sec-bench` Conformance Probes (`T1–T5`)

`hanzo-bench sec-bench` MUST execute five deterministic multi-tenant security verification suites on every release
candidate and daily CI run:

| Probe | Target Boundary | Mandatory Pass Condition |
| :--- | :--- | :--- |
| **`T1`** | Bare Org Namespace & Store Isolation (§1) | Reserved denylist blocks all 10 reserved patterns; cross-org ingress/egress outside `:9999` and `@org-<org>` ZT policy drops 100% of probes; `hanzo-sql` RLS, `hanzo-kv`, `hanzo-datastore`, and `hanzo-s3` return `0` cross-org rows/objects |
| **`T2`** | Tier-1 Per-Org Envelope & Zero Operator Decrypt (§2) | Distinct per-org KEKs and per-service DEKs verified; cross-org/cross-service AAD ciphertext transplant fails 100%; BYOK/HYOK share withdrawal halts new unwraps immediately; SuperAdmin (`owner == "admin"`) decrypt attempt fails closed without a valid `ML-DSA-65` `HIP-1340` org consent grant |
| **`T3`** | Tier-2 Hardware TEE & AKR Enforcement (§3) | Valid SEV-SNP/TDX + NVIDIA NRAS/RIM + TEE-I/O quote unlocks DEK over ZAP `:9999`; stale nonce (`> 30s`), `DEBUG == 1`, unencrypted PCIe claim, or mismatched OCI digest produces `0` key releases |
| **`T4`** | Tier-3 Lux FHE Blind Control Service (§4) | TFHE predicates, CKKS vector scores, and homomorphic metering match reference outputs within defined CKKS precision bounds while process memory/log/trace scanners confirm `0` plaintext org metadata occurrences |
| **`T5`** | Downgrade Resistance & Immutable Audit (§5) | Scheduling onto non-TEE host fails closed for Tier-2/3 orgs; every KEK unwrap, AKR decision, and `HIP-1340` support grant produces a verifiable hash-chained `hanzo-datastore` audit record |

Any `T1–T5` failure blocks release promotion unconditionally ([HIP-1662](./hip-1662-hanzo-benchmark-standard.md) §4).

#### 6.2 `crypto-bench` Overhead and Latency Profiling

`hanzo-bench crypto-bench` MUST pair confidential arms against matched baseline arms on identical hardware and
quiet-host state, reporting `n`, Wilson 95% CI, exact two-sided McNemar `p` (for binary security checks), and full
latency quantiles (`min_ms`, `median_ms`, `mean_ms`, `p95_ms`, `max_ms`):

1. **Tier-1 Overhead:** Per-org AES-256-GCM / XChaCha20-Poly1305 envelope latency across SQL/KV/Datastore/S3 and Lux
   MPC (`corona` / `pulsar` / `magnetar`) $t$-of-$n$ unwrap latency over ZAP `:9999`.
2. **Tier-2 Overhead:** End-to-end AKR handshake latency (quote generation, verification, `ML-KEM-1024` DEK delivery),
   SEV-SNP/TDX guest boot overhead, and NVIDIA CC + TEE-I/O inference TTFT, decode tok/s, and PCIe DMA delta relative
   to non-CC baseline.
3. **Tier-3 Overhead:** Lux FHE TFHE gate/comparison latency, CKKS SIMD vector-dot and homomorphic metering throughput,
   ciphertext expansion factor, and Lux MPC threshold decryption latency.

## Security Considerations

1. **Post-Quantum Harvest-Now-Decrypt-Later Defense:** All network transport uses Pure-PQ mTLS 1.3 (`ML-KEM-1024` +
   `ML-DSA-65/87`) on ZAP `:9999`; AKR DEK sealing uses ephemeral `ML-KEM-1024`; Tier-3 uses lattice-based Lux FHE
   ($\ge 128$-bit PQ security). Classical-only key exchange and deprecated MPC protocols MUST NOT be used.
2. **Side-Channel and Microarchitectural Hygiene:** Tier-2 hosts MUST maintain current AMD SEV-SNP / Intel TDX TCB
   firmware and NVIDIA CC/TEE-I/O signed microcode; KMS AKR MUST reject stale TCB levels automatically. Tier-3
   deployments SHOULD apply constant-shape request padding or batching where traffic-volume metadata is sensitive.
3. **Key Compromise and Crypto-Shredding:** Destroying an org's `/orgs/<org>/kek` shares across Lux MPC (or revoking
   the org's HYOK share) renders all SQL, KV, Datastore, S3, and `.plebank` ciphertexts cryptographically unrecoverable
   across live clusters and historical backups without requiring synchronous block-level erasure.
4. **No Plaintext Fallback on Failure:** Every subsystem specified in this document — namespace admission, network
   policies, RLS, KMS, MPC, AKR, and FHE control evaluation — MUST fail closed on missing credentials, unreachable
   peers, expired nonces, or unverified hardware quotes.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0026](./hip-0026-identity-access-management-standard.md) — Identity and Access Management Standard
- [HIP-0084](./hip-0084-pulsar-m-dkg.md) — Pulsar M-DKG
- [HIP-0118](./hip-0118-superadmin-and-tenant-isolation-model.md) — SuperAdmin and Tenant Isolation Model
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport and gRPC Elimination
- [HIP-0409](./hip-0409-kms-crd.md) — KMS CRD
- [HIP-0413](./hip-0413-mpc-crd.md) — MPC CRD
- [HIP-1047](./hip-1047-security-scanning.md) — Security Scanning
- [HIP-1134](./hip-1134-kms-secret-custody.md) — KMS Secret Custody
- [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md) — Network: An Org-Scoped Overlay
- [HIP-1340](./hip-1340-principal-identity-statements-and-clearance.md) — Principal Identity Statements and Clearance
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA Post-Quantum PKI and Workload Identity
- [HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) — Sovereign Multi-Cloud and Hardware Post-Quantum HSM Standard
- [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) — Canonical Naming, One-DB-Per-Service RLS, and Unified Pure-PQ ZAP Transport
- [HIP-1662](./hip-1662-hanzo-benchmark-standard.md) — Hanzo Benchmark Standard and Assembly Tax Protocol

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
