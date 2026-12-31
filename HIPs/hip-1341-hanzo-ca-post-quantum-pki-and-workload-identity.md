---
hip: 1341
title: Hanzo CA — Post-Quantum PKI and Zero-Trust Workload Identity
author: Hanzo AI Team
type: Standards Track
category: Security
status: Final
implementation-go: shipped
created: 2026-11-01
updated: 2026-12-31
requires: HIP-0005, HIP-0119, HIP-0122, HIP-0134
---

# HIP-1341: Hanzo CA — Post-Quantum PKI and Zero-Trust Workload Identity

## Abstract

**Hanzo CA** (repository: `hanzoai/ca`) specifies the canonical
zero-trust certification authority, mutual TLS (mTLS) infrastructure, and workload
identity engine for the Hanzo and Lux cloud ecosystem. Hanzo CA eliminates legacy
branding and manual certificate bootstrapping, replacing them with a modular,
orthogonal architecture: automated certificate issuance with hardware/KMS key
protection, native Post-Quantum Cryptography (NIST FIPS 204 ML-DSA signatures and
FIPS 203 ML-KEM key exchange), zero-copy ZAP wire and `zip` framework integration
(HIP-0122), and seamless dark-network overlay binding with Hanzo ZT (`hanzozt`).
Kubernetes workload identity is managed orthogonally by **Hanzo KubeCA**
(`hanzoai/kubeca`), which automatically injects and rotates 24-hour ephemeral mTLS
credentials without cluster ingress dependencies.

## Motivation

Modern distributed AI clusters and zero-trust networks require strict mutual
authentication, non-repudiation, and encryption in transit. However, existing PKI
solutions suffer from four architectural defects:

1. **Branding and Fragmentation**: Legacy systems carry disjoint naming and
   fragmented repos, complicating platform
   discoverability and deployment.
2. **Post-Quantum Vulnerability**: Most enterprise CAs are locked into classical
   RSA and ECDSA signatures. Adversaries recording ciphertext today can decrypt
   cluster traffic once cryptanalytically relevant quantum computers emerge
   ("harvest now, decrypt later").
3. **Transport Overhead**: Traditional gRPC and HTTP/JSON certificate issuance
   imposes heavy serialization latency and garbage collection pressure under high
   pod-churn conditions (measured: 80,687 ns/op and 201 allocs/op for HTTP/JSON;
   947 ns/op and 19 allocs/op for gRPC).
4. **Perimeter Exposure**: Traditional CAs require exposed inbound ports and IP
   allowlists, creating a critical target on the public internet.

Hanzo CA resolves these issues by unbundling identity, workload lifecycle, network
fabric, wire transport, and AI observability into strictly orthogonal components.

## Specification

### 1. Orthogonal Architecture & Concerns

The system decomposes into six independent, composable layers:

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                       MODULAR ORTHOGONAL CONCERNS                           │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. Identity & Authority (hanzoai/ca + hanzoai/pki)                          │
│    - Root & Sub-CAs, OCSP responders, CRL generation                        │
│    - FIPS 204 ML-DSA digital signatures & KMS/HSM hardware key backing     │
│                                                                             │
│ 2. Workload Identity Lifecycle (hanzoai/kubeca)                             │
│    - K8s Operator: 24h short-lived mTLS Secrets injected into Pods          │
│    - Automated rolling renewal via internal CRD and CSR controllers         │
│                                                                             │
│ 3. Zero-Trust Dark Network Fabric (hanzozt)                                 │
│    - Application-embedded overlay mesh; no inbound open ports (Dark CA)     │
│    - Identity-based routing via Transwarp & Dilithium streaming UDP         │
│                                                                             │
│ 4. Wire Protocol & Service Server (zap-proto/zap + zap-proto/zip)           │
│    - Zero-copy binary RPC between cloud services                            │
│    - Fiber v3 / fasthttp edge REST + native MCP tool door for AI agents     │
│                                                                             │
│ 5. AI Inference & Observability Gateway (hanzoai/ai)                        │
│    - Unified proxy for model routing (Zen qwen3+), audit logs, and metrics  │
│                                                                             │
│ 6. Execution & Coding Loop (hanzoai/dev in Rust)                            │
│    - Sub-millisecond TUI agent loop with WASM sandboxing (codex-rs)         │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2. Post-Quantum Cryptography (PQC) Standard

Per [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) and [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md), Hanzo CA enforces a strict **Two-Tier Post-Quantum Cryptography Standard** with NIST prime-field curves (`P-256`, `P-384`, `P-521`) and `TLS 1.2` banned across both tiers:

- **Tier 1 — Internal Infrastructure, ZAP, Quasar HA & Mesh mTLS (100% Strict Pure-PQ)**:
  - **Key Encapsulation**: Pure FIPS 203 `ML-KEM-1024` (`MLKEM1024`) over `TLS 1.3` with empty ALPN (`NextProtos: nil`, `zap-proto.io/go@v1.9.7+` `VerifyPurePQTLSState`).
  - **Digital Signatures & Certificates**: Pure FIPS 204 `ML-DSA` (`ML-DSA-87` for per-org Root CAs; `ML-DSA-65` for intermediate issuing CAs, workload mTLS leaf certificates, and CSR signing), with FIPS 205 `SLH-DSA` (SPHINCS+) optionally permitted for offline archive signing and cold roots.
  - **Banned internally**: `P-256`, `P-384`, `P-521`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`, `ECDSA`, `RSA`, `Ed25519`, `X25519`-only, `X25519MLKEM768`, X-Wing, classical-PQ hybrid modes, and `TLS 1.2` or earlier MUST NOT be negotiated or issued for internal PQ ZAP links.
- **Tier 2 — External Public Internet Edge**:
  - **Key Encapsulation & TLS**: `TLS 1.3` minimum with `X25519MLKEM768` or `MLKEM1024` only — zero `P-256` (including `SecP256r1MLKEM768`) and zero `TLS 1.2` fallback; classical browser-compatible certificates remain isolated strictly to public external ingress edges.
- **Hardware Integration**: The provider layer MUST interface with PKCS#11 HSMs,
  Hanzo KMS, 3-of-6 / 4-of-6 sovereign threshold HSM quorums ([HIP-1509](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md)), and Three-Tier Pure-PQ SPIFFE mTLS ([HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)).

### 3. ZAP Wire & zip Integration

Hanzo CA MUST expose its service interface via `zip.App` ([HIP-0122](./hip-0122-zip-zap-native-application-server.md)):
- **Primary Transport**: Pure Native Binary PQ ZAP (`zap://`, `0x82`
  `OpRequest`, `0x83` `OpResponse`, `0x84` `StreamFrame`, `NextProtos: nil`,
  fail-closed `ML-KEM-1024` + `ML-DSA-65`, zero `zap+pq://` scheme soup) over
  default TCP port **`:9999`** (and multiplexed `:9182`) and Unix sockets
  ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)).
- **Edge Transport**: HTTP/JSON via fasthttp on `:8080` and native Binary
  WebSocket at `/v1/ws` when explicitly enabled at the edge.
- **Agent Door**: Native Model Context Protocol (MCP) tool door at `/mcp` and
  socket door, allowing AI agents to issue certificates, query revocation status,
  and inspect trust bundles programmatically.

Measured benchmarks on Apple M1 Max (November 2026):

| Implementation | Latency (ns/op) | Memory (B/op) | Allocs/op | Speedup |
| :--- | :--- | :--- | :--- | :--- |
| Legacy HTTP / JSON | 80,687 ns | 54,641 B | 201 | 1.0x (baseline) |
| Legacy gRPC / Protobuf | 947 ns | 1,288 B | 19 | 85x faster |
| **ZAP Native Wire** | **84.85 ns** | **48 B** | **1** | **950x faster** |

Command used:
```sh
cd server/service/status && go test -bench=BenchmarkStatus .
```

### 4. Hanzo ZT Dark Endpoint Binding

Hanzo CA MUST support binding directly to a Hanzo ZT network identity:
- The CA service binds no public IP and opens no firewall ports.
- Only authorized clients with enrolled Hanzo ZT certificates can reach the
  controller or intermediate issuing endpoints.
- Hanzo ZT controllers bootstrap their own authority certificates from Hanzo CA.

### 5. Per-Org Name-Constrained PQ Root CA Federation

Multi-brand deployments MUST NOT share a single unconstrained Root CA. Hanzo CA
federates trust across sovereign organizations using independent, strictly
name-constrained Post-Quantum Root CAs:

#### 5.1 One `ML-DSA-87` Root CA per Sovereign Brand

Each sovereign brand owns a dedicated offline-backed FIPS 204 **`ML-DSA-87`**
Root CA carrying a `critical` RFC 5280 §4.2.1.10 X.509 `NameConstraints`
extension restricting `permittedSubtrees` to that brand's exact DNS namespaces:

| Sovereign Brand | Root CA Algorithm | Permitted DNS Name Constraints (`permitted;DNS:...`) | Federated Service Zones |
| :--- | :--- | :--- | :--- |
| **Hanzo** | `ML-DSA-87` | `permitted;DNS:.hanzo.zt`, `permitted;DNS:hanzo-pq-zap.internal` | `*.hanzo.zt`, `hanzo-pq-zap.internal` |
| **Lux** | `ML-DSA-87` | `permitted;DNS:.lux.zt`, `permitted;DNS:lux-pq-zap.internal` | `*.lux.zt`, `lux-pq-zap.internal` |
| **Zoo** | `ML-DSA-87` | `permitted;DNS:.zoo.zt`, `permitted;DNS:zoo-pq-zap.internal` | `*.zoo.zt`, `zoo-pq-zap.internal` |

Normative isolation guarantees:

1. **Zero Brand Bleed**: Every intermediate issuing CA inherits its parent Root
   CA's `permitted;DNS:...` constraints. A verifier enforcing RFC 5280 Name
   Constraints mathematically rejects any certificate issued by one brand's CA
   that asserts a DNS SAN outside its permitted subtrees.
2. **Zero Cross-Org Spoofing**: Compromise of an intermediate CA in one brand
   cannot forge certificates for any peer brand's `.zt` or `-pq-zap.internal`
   identities.
3. **Isolated Revocation**: Each sovereign brand maintains independent CRL/OCSP
   endpoints and root rotation lifecycles; revoking or rotating one brand's CA
   has zero blast radius on sibling brands.

#### 5.2 Single Strict Pure-PQ TLS 1.3 Profile

All internal PQ ZAP mTLS handshakes MUST conform to one uniform profile:

- **Key Exchange**: Pure FIPS 203 **`ML-KEM-1024`** only.
- **Certificate Chain**: FIPS 204 **`ML-DSA-65`** leaf certificates signed by
  **`ML-DSA-65`** intermediate CAs chained to the brand's **`ML-DSA-87`** Root
  CA.
- **ALPN**: Empty ALPN (**`NextProtos: nil`**). Protocol negotiation occurs
  solely via the binary ZAP frame header (`[be32 len][ZAP\0 v2]`) immediately
  after handshake completion ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)).
- **Unconditional Classical & Hybrid Ban**: Implementations MUST reject NIST
  P-256, P-384, RSA, ECDSA, Ed25519, X25519, and any hybrid cipher or signature
  construction on internal PQ ZAP listeners and dialers. No downgrade flag or
  per-node classical fallback is permitted.

#### 5.3 Automated 24-Hour Short-Lived Issuance Over Pure Native Binary PQ ZAP

Static pre-provisioned `hanzo-pq-zap-tls` certificate bundles are eliminated in
favor of continuous automated issuance via `hanzoai/ca` (and `hanzoai/kubeca`
for cluster workloads):

- Leaf `ML-DSA-65` certificates MUST be issued with a **24-hour maximum TTL**
  and renewed proactively at or before 16 hours (two-thirds lifetime).
- Certificate signing requests, renewals, and trust-bundle refreshes MUST travel
  exclusively over **Pure Native Binary PQ ZAP** (`0x82` `OpRequest`, `0x83`
  `OpResponse`, `0x84` `StreamFrame` per [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)).
- Nodes hot-swap rotated keypairs and chains atomically in memory without
  terminating active `:9999` or `:9182` multiplexed ZAP connections.

#### 5.4 Permissionless RNS Peer Isolation

External or permissionless nodes participating in the RNS cryptographic
discovery mesh ([HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md))
without an organization CA enrollment operate under a strictly isolated trust
model:

- A permissionless peer is authenticated solely by pinning its 128-bit
  cryptographic destination hash:
  `DestHash = SHA-256(ML-DSA-65 pubkey)[..16]` under `<dest_hash>.rns.zt`.
- Permissionless RNS peers MUST NEVER be chained to, cross-signed by, or granted
  implicit trust from any internal organization Root CA (`*.hanzo.zt`,
  `*.lux.zt`, `*.zoo.zt`).
- Internal control-plane endpoints gated by an organization Root CA MUST reject
  RNS-pinned peers that lack a valid name-constrained organization certificate
  chain.

## Rationale

Unifying all certificate management under **Hanzo CA** (`hanzoai/ca`) and dropping
the legacy "trusty" brand aligns the security infrastructure with the wider Hanzo
product line (`hanzoai/ai`, `hanzoai/dev`, `hanzozt`). 

Using `zip` and zero-copy ZAP rather than gRPC eliminates 95% of serialization
overhead and enables native MCP tool exposure without sidecars. Coupling with
Hanzo ZT guarantees that the Certificate Authority is structurally invisible from
the public internet.

## Security Considerations

1. **Private Key Protection**: Root and issuing CA private keys MUST NOT reside on
   ephemeral cluster storage; they MUST be backed by KMS, HSM, or encrypted vaults.
2. **Short-Lived Workloads**: Workload certificates issued by Hanzo KubeCA MUST
   default to a maximum 24-hour validity period, eliminating the need for complex
   online revocation checks for compromised ephemeral pods.
3. **Strict Pure-PQ Enforcement & Isolation**: Internal cluster mTLS, PQ ZAP
   links, and Quasar HA voters MUST enforce `ML-KEM-1024` +
   `ML-DSA-65`/`ML-DSA-87` with `NextProtos: nil` and MUST fail closed
   (`ErrPurePQRequired`) on any non-`MLKEM1024`, classical (`P-256`, `ECDSA`,
   `RSA`, `Ed25519`, `TLS 1.2`), or hybrid handshake per
   [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
   and [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md).
   `X25519MLKEM768` over `TLS 1.3` is confined strictly to the external public
   internet edge. Name-constrained per-org Root CAs prevent cross-brand
   impersonation, while permissionless `<dest_hash>.rns.zt` peers remain
   strictly excluded from internal cluster CA trust stores.

## Acknowledgements & Upstream Inspiration

Hanzo CA builds upon the foundational PKI and cloud security architecture created
by Denis Issoupov ([@dissoupov](https://github.com/dissoupov)) and the
[Effective Security](https://github.com/effective-security) organization
([`effective-security/trustyca`](https://github.com/effective-security/trustyca),
[`effective-security/xpki`](https://github.com/effective-security/xpki),
[`effective-security/kubeca`](https://github.com/effective-security/kubeca),
and [`effective-security/porto`](https://github.com/effective-security/porto)).
Hanzo AI cites and forks these repositories into `hanzoai/*` as the baseline
for the Hanzo Zero-Trust Post-Quantum cloud stack.

## Roadmap

```text
Phase 1: Rebranding & ZAP-Native Port (Q4 2026)
├── Rebrand legacy trustyca -> Hanzo CA (hanzoai/ca, ghcr.io/hanzoai/ca)
├── Rebrand kubeca -> Hanzo KubeCA (hanzoai/kubeca)
├── Rebrand xpki -> Hanzo PKI (hanzoai/pki)
├── Land ZAP wire framing and zip adapter (PR #24, PR #625)
└── Standardize compose.yml for "hanzo up" local orchestration

Phase 2: Strict Pure-PQ Federation, Hardware Roots & Automated 24h Rotation (Q1 2027)
├── Upstream ML-DSA FIPS 204 parameters in Hanzo PKI (PR #568)
├── Enforce ML-DSA-87 per-org Name-Constrained Root CAs (hanzo.zt, lux.zt, zoo.zt)
├── Enforce Strict Pure-PQ TLS 1.3 (ML-KEM-1024 + ML-DSA-65, NextProtos: nil) internally and X25519MLKEM768/MLKEM1024 at external edge (HIP-1486, HIP-1512)
├── Replace static hanzo-pq-zap-tls bundles with 24h automated ZAP (0x82/0x83/0x84) issuance
└── Integrate Lux Quantum Core / Lux Key hardware attestation

Phase 3: Hanzo ZT Dark Mesh Integration (Q2 2027)
├── Bind Hanzo CA endpoints exclusively to Hanzo ZT overlay fabric
├── Automate Hanzo ZT controller bootstrapping via Hanzo CA APIs
└── Enable zero-open-port deployment across production Kubernetes

Phase 4: Autonomous Agent Security & MCP Tooling (Q3 2027)
├── Expose Hanzo CA management over ZAP-native MCP tools
├── Connect Hanzo Dev coding loop for automated policy verification
└── Enforce cryptographic audit trails via DPoP proofs (RFC 9449)
```

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md) — ZAP Protocol Specification
- [HIP-0119](./hip-0119-hanzo-service-conventions.md) — Hanzo Service Conventions
- [HIP-0122](./hip-0122-zip-zap-native-application-server.md) — zip: The ZAP-Native Application Server Core
- [HIP-0134](./hip-0134-one-process-one-socket-one-identity.md) — One Process, One Socket, One Identity
- [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Pure Native Binary PQ ZAP and Binary WebSocket Transport
- [HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md) — RNS Cryptographic Discovery and Federated Zero-Trust DNS
- [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) — Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard
- NIST FIPS 203 — Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM)
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (ML-DSA)
- RFC 5280 §4.2.1.10 — X.509 Name Constraints
- Paper III — [Credential Isolation in Multi-Tenant AI Systems](https://papers.hanzo.ai/pdfs/credential-isolation.pdf) (2026-12-19, Hanzo Research Paper)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
