---
hip: 1513
title: RNS Cryptographic Discovery and Federated Zero-Trust DNS
author: Hanzo AI Team
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-12-30
updated: 2026-12-31
requires: HIP-0005, HIP-0049, HIP-0120, HIP-0134, HIP-1341, HIP-1512
---

# HIP-1513: RNS Cryptographic Discovery and Federated Zero-Trust DNS

## Abstract

This specification defines **RNS Cryptographic Discovery** and **Federated
Zero-Trust DNS** across `hanzoai/node`, `hanzoai/dns`, `hanzoai/ca`,
`hanzoai/dmz`, and `hanzoai/cli`. Every node derives a 128-bit cryptographic
destination hash — `DestHash = SHA-256(ML-DSA-65 pubkey)[..16]` — directly from
its Hanzo CA FIPS 204 `ML-DSA-65` identity keypair, eliminating secondary
discovery keypairs. Nodes advertise reachability via signed `RnsAnnounce`
envelopes (`ML-DSA-65` signature over an immutable origin payload paired with a
mutable relay hop counter bounded at `hops <= 16`) across four composable
transports: LAN multicast (`224.0.0.252:9185`), mDNS (`_hanzo-zap._tcp.local`),
Pure-PQ ZAP `:9999` gossip (`0x55`), and `hanzo-dns` `plugin/rnszt` resolution
queries (`0x56`).

`hanzo-dns` (`plugin/rnszt`, reachable at **`zap://dns.zt`**) projects verified
route state into four federated Zero-Trust zones — `*.hanzo.zt`, `*.lux.zt`,
`*.zoo.zt`, and permissionless `<dest_hash>.rns.zt` — with global `.zt`
Zero-Trust split-DNS (`~zt` → `hanzo-dns` / `zap://dns.zt`, zero public DNS
leakage), stale-while-revalidate caching, and strict organization CA isolation.
Because the single canonical **`zap://`** scheme defaults unconditionally to
Pure Native Binary PQ ZAP (`0x82`/`0x83`/`0x84`, `NextProtos: nil`, TLS 1.3
`ML-KEM-1024` + FIPS 204 `ML-DSA-65`) on default port **`:9999`**
([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)), all
internal service URLs carry **zero port numbers** and resolve locally over
`.zt` with zero public DNS or CDN hairpinning: `zap://cloud.zt`, `zap://s3.zt`,
`zap://sql.zt`, `zap://kv.zt`, `zap://datastore.zt`, `zap://pubsub.zt`,
`zap://dns.zt`, `zap://git.zt`, `zap://dds.zt`, `zap://mpc.zt`,
`zap://chain.zt`, and `zap://iam.zt`.

## Motivation

Conventional cluster discovery and internal DNS fail under sovereign, multi-org,
and partitioned-network deployments for four structural reasons:

1. **Static IP & Inventory Drift**: Hardcoded host tables and manual DNS zone
   files break whenever nodes move, change addresses, or join transiently.
2. **Public DNS & CDN Hairpinning**: Routing internal container pulls, CLI SSH
   certificate issuance, or DMZ bootstrap through public DNS resolvers and
   external edge proxies turns any upstream internet outage or proxy policy
   change into a total internal cluster outage.
3. **Keypair Proliferation**: Maintaining one keypair for TLS/PKI and a second
   keypair for overlay mesh discovery duplicates rotation machinery and creates
   identity split-brain between transport authentication and service discovery.
4. **Cross-Org Naming Collisions**: Flat internal DNS namespaces without
   cryptographic name constraints allow a compromised node in one brand or an
   untrusted external peer to hijack internal hostnames belonging to another
   sovereign organization.

Binding cryptographic destination hashes directly to each node's Hanzo CA
`ML-DSA-65` identity and projecting verified multi-hop announces into
`hanzo-dns` eliminates static IP registries, removes public-edge bootstrap
dependencies, and enforces cryptographic brand isolation at every hop.

## Specification

The key words MUST, MUST NOT, SHALL, SHOULD, SHOULD NOT and MAY are to be
interpreted as in RFC 2119.

### 1. Single Cryptographic Identity and 128-Bit `DestHash`

Every conformant node derives its cryptographic destination address directly
from its Hanzo CA FIPS 204 `ML-DSA-65` identity public key
([HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)):

```text
DestHash = SHA-256(raw_mldsa65_pubkey)[0..16]
```

Normative identity rules:

1. **One Identity, Zero Second Keypair**: A node MUST derive `DestHash` from the
   exact raw FIPS 204 encoded `ML-DSA-65` public key (`1,952` bytes) used for
   its Strict Pure-PQ TLS 1.3 ZAP identity
   ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)). Nodes
   MUST NOT generate a separate secondary discovery keypair (such as Ed25519 or
   X25519) for RNS announces.
2. **Canonical Encoding**: `DestHash` is 16 bytes (128 bits), represented in
   DNS labels and logs as 32 lowercase hexadecimal characters (`[0-9a-f]{32}`).
3. **Permissionless vs. Organization-Backed Identities**:
   - **Organization-enrolled nodes** possess a valid short-lived `ML-DSA-65`
     certificate chained to their sovereign brand's name-constrained
     `ML-DSA-87` Root CA (`*.hanzo.zt`, `*.lux.zt`, or `*.zoo.zt` per
     [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) §5)
     and are addressable by both their verified org FQDN and
     `<dest_hash>.rns.zt`.
   - **Permissionless peers** possess only a self-generated `ML-DSA-65` keypair
     and are addressable strictly under `<dest_hash>.rns.zt`. They MUST NEVER be
     granted internal org CA trust or allowed to claim names in `*.hanzo.zt`,
     `*.lux.zt`, or `*.zoo.zt`.

### 2. Signed `RnsAnnounce` Envelope and Multi-Hop Gossip

Reachability state propagates through self-authenticating `RnsAnnounce`
envelopes split into a mutable relay header and an immutable origin-signed
payload:

```text
RnsAnnounce {
  // --- Mutable Relay Header (NOT covered by origin signature) ---
  hops:            u8              // 0 at origin; incremented by 1 per relay; drop if > 16
  relay_flags:     u8              // transport provenance flags (LAN, mDNS, ZAP)

  // --- Immutable Origin Payload (covered by ML-DSA-65 signature) ---
  version:         u8              // 0x01
  dest_hash:       [16]u8          // MUST equal SHA-256(pubkey)[0..16]
  pubkey:          [1952]u8        // raw FIPS 204 ML-DSA-65 public key
  org_zone:        string          // "", "hanzo.zt", "lux.zt", or "zoo.zt"
  hostname:        string          // DNS label (e.g. "git", "iam", "cloud", node label)
  endpoints:       []Endpoint      // reachable IPv4/IPv6 + port + transport capability bits
  seq:             u64             // strictly monotonic per-origin sequence number
  timestamp:       u64             // origin Unix timestamp (seconds)
  ttl_seconds:     u32             // announce validity window (default 300s, max 3600s)
  nonce:           [16]u8          // per-announce cryptographic randomness
  org_cert_chain:  []bytes         // DER ML-DSA-65/87 cert chain (REQUIRED if org_zone != "")

  // --- Origin Signature ---
  signature:       [3309]u8        // FIPS 204 ML-DSA-65 over ("HANZO-RNS-ANNOUNCE-V1" || immutable_payload)
}
```

#### 2.1 Verification and Forwarding Rules

Before inserting an `RnsAnnounce` into the local `RnsRouteTable` or forwarding
it to peers, every receiving node MUST execute the following checks in order:

1. **Hop Limit**: Reject and drop immediately if `hops > 16`.
2. **Hash Binding**: Compute `SHA-256(pubkey)[0..16]` and verify exact equality
   with `dest_hash`. Drop on mismatch.
3. **Freshness & Anti-Replay**: Reject if `timestamp + ttl_seconds` has expired
   (allowing bounded clock skew of ±60s), if `(dest_hash, seq, nonce)` was
   already processed, or if `seq` is lower than the highest verified `seq`
   already cached for `dest_hash`.
4. **Origin Signature Verification**: Verify the FIPS 204 `ML-DSA-65`
   `signature` using `pubkey` over the domain-separated immutable origin payload
   (`"HANZO-RNS-ANNOUNCE-V1" || immutable_payload`). Drop on failure.
5. **Org-Zone Authorization**:
   - If `org_zone` is non-empty (`hanzo.zt`, `lux.zt`, or `zoo.zt`), verify that
     `org_cert_chain` chains to the matching brand's name-constrained
     `ML-DSA-87` Root CA
     ([HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) §5.1),
     that the leaf certificate's public key equals `pubkey`, and that the leaf
     SAN matches `<hostname>.<org_zone>`.
   - If `org_cert_chain` is absent or invalid, the node MUST NOT bind the
     announce to `<hostname>.<org_zone>` and MAY index it only under
     `<dest_hash>.rns.zt` if policy permits permissionless peers.
6. **Unstoppable Multi-Hop Re-Broadcast**: Upon accepting a novel valid
   announce with `hops < 16`, the node increments `hops = hops + 1` in the
   mutable relay header without altering the immutable payload or signature and
   forwards the announce across its other active discovery transports (excluding
   the ingress peer) subject to per-peer rate limits.

### 3. Multi-Transport Discovery Fabric

Four orthogonal transports populate and synchronize each node's `RnsRouteTable`:

| Transport | Address / Identifier | Role & Scope |
| :--- | :--- | :--- |
| **LAN Multicast** | `224.0.0.252:9185` (UDP) | Zero-configuration L2 segment discovery. Nodes periodically broadcast signed announce digests or full announces; when a datagram exceeds path MTU, peers fetch the full `RnsAnnounce` over `:9999` (`0x55`). |
| **mDNS / DNS-SD** | `_hanzo-zap._tcp.local` | Local network workstation, desktop, and appliance advertisement carrying TXT records (`dest=<hex32>`, `zone=<org_zone>`, `port=9999`). Triggers signed `RnsAnnounce` verification over `:9999` before trusting routes. |
| **Pure-PQ ZAP Gossip** | TCP `:9999`, opcode **`0x55`** ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §3) | Authenticated L3 / WAN / cross-VLAN multi-hop `RnsAnnounce` synchronization (`hops <= 16`) over persistent Pure-PQ TLS 1.3 links. |
| **DNS Resolution RPC** | TCP `:9999` / UDS, opcode **`0x56`** ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §3) | Low-latency lookup interface queried by `hanzo-dns` `plugin/rnszt` to resolve FQDN and `DestHash` records from `RnsRouteTable`. |

Route selection order when multiple paths exist for one `DestHash`:

1. Lowest `hops` count (direct local peers at `hops == 0` always win over
   relayed paths).
2. Highest verified `seq` number.
3. Lowest measured probe RTT among equal-hop healthy endpoints.

### 4. Federated Zero-Trust DNS (`hanzo-dns` `plugin/rnszt`)

`hanzo-dns` (`hanzoai/dns`, extending [HIP-0049](./hip-0049-dns-service-standard.md))
embeds **`plugin/rnszt`** to serve cryptographically verified internal and
federated names directly from `RnsRouteTable` over Pure-PQ ZAP opcode `0x56`:

#### 4.1 Authoritative Cryptographic Zones

| Zone | Authority & Verification Rule | Record Types Served |
| :--- | :--- | :--- |
| **`*.hanzo.zt`** | Verified against Hanzo `ML-DSA-87` Root CA (`permitted;DNS:.hanzo.zt`) | `A`, `AAAA`, `SRV`, `TXT` (`dest=<hex32>`) |
| **`*.lux.zt`** | Verified against Lux `ML-DSA-87` Root CA (`permitted;DNS:.lux.zt`) | `A`, `AAAA`, `SRV`, `TXT` (`dest=<hex32>`) |
| **`*.zoo.zt`** | Verified against Zoo `ML-DSA-87` Root CA (`permitted;DNS:.zoo.zt`) | `A`, `AAAA`, `SRV`, `TXT` (`dest=<hex32>`) |
| **`<dest_hash>.rns.zt`** | Verified strictly by `DestHash == SHA-256(ML-DSA-65 pubkey)[..16]` (zero org CA trust) | `A`, `AAAA`, `SRV`, `TXT` (`dest=<hex32>`) |

Short alias resolution (e.g., `cloud.zt`, `s3.zt`, `sql.zt`, `kv.zt`,
`datastore.zt`, `pubsub.zt`, `dns.zt`, `git.zt`, `dds.zt`, `mpc.zt`,
`chain.zt`, `iam.zt`) maps deterministically within the local node's configured
home organization zone (e.g., `hanzo.zt`) without ever crossing brand
boundaries.

#### 4.2 Global `.zt` Zero-Trust Split-DNS (`~zt` → `hanzo-dns` / `zap://dns.zt`)

Every cluster node, microVM, container namespace, and enrolled workstation MUST
enforce global `.zt` split-DNS so `.zt` queries route exclusively to
`hanzo-dns` (`zap://dns.zt`) and NEVER leak to public recursive resolvers:

1. **Routing Domain `~zt`**: OS and container stub resolvers (e.g.,
   `systemd-resolved` `Domains=~zt`, macOS `/etc/resolver/zt`, Kubernetes
   CoreDNS/NodeLocalDNS `zt` server block) MUST pin the `~zt` routing-only
   domain strictly to `hanzo-dns` (local stub or `zap://dns.zt` over Pure-PQ
   ZAP `:9999` / UDS `0x56`).
2. **Zero Public DNS Leakage**: Resolvers MUST fail closed (`NXDOMAIN` /
   `SERVFAIL`) if `hanzo-dns` cannot answer a `.zt` query; forwarding any
   `*.zt` query to public DNS upstreams (`1.1.1.1`, `8.8.8.8`, ISP resolvers,
   or public DoH/DoT endpoints) is **MUST NOT / FORBIDDEN**.
3. **Portless `zap://<svc>.zt` Resolution**: Combined with
   [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) §1.1
   (default port `:9999`, single scheme `zap://`), every service resolves cleanly
   without embedded port numbers (`zap://cloud.zt`, `zap://s3.zt`,
   `zap://sql.zt`, `zap://kv.zt`, `zap://datastore.zt`, `zap://pubsub.zt`,
   `zap://dns.zt`, `zap://git.zt`, `zap://dds.zt`, `zap://mpc.zt`,
   `zap://chain.zt`).

#### 4.3 Stale-While-Revalidate (SWR) Caching

To guarantee sub-millisecond local DNS resolution and resilience during
transient peer churn, `plugin/rnszt` MUST implement stale-while-revalidate
caching:

1. **Fresh Hit (`age <= soft_ttl`, default `30s`)**: Return cached records
   immediately without issuing a `0x56` upstream query.
2. **Stale Hit (`soft_ttl < age <= hard_ttl`, default `300s`)**: Return the
   cached records immediately to the caller while triggering one coalesced
   asynchronous background refresh over `:9999` / UDS (`0x56`). Single-flight
   deduplication prevents concurrent thundering herds for the same FQDN.
3. **Hard Expiry (`age > hard_ttl`) or Explicit Revocation**: Perform a
   synchronous `0x56` lookup; return `NXDOMAIN` or `SERVFAIL` if no valid
   signed announce exists.

### 5. Zero-Cloudflare Internal Bootstrap

Internal cluster infrastructure, developer CLIs, and DMZ nodes MUST bootstrap
and operate autonomously using `.zt` cryptographic discovery without ever
hairpinning through public DNS resolvers, external CDNs, or Cloudflare proxies.

Canonical internal `.zt` bootstrap and core services (resolved via `hanzo-dns`
`~zt` split-DNS / `zap://dns.zt` and dialed over portless `zap://` Pure-PQ ZAP
`0x82`/`0x83`/`0x84`, default port `:9999`, `NextProtos: nil`, `ML-KEM-1024` +
`ML-DSA-65`, zero `zap+pq://` scheme soup):

| Bootstrap / Core Function | Canonical Portless URL | Org-Qualified Equivalent | Normative Requirement |
| :--- | :--- | :--- | :--- |
| **Internal OCI & Git Pulls** | **`zap://git.zt`** | `zap://git.<org>.zt` | Cluster runtimes, `k3s` image pulls, and BuildKit runners pull OCI layers and Git repositories directly over `.zt` Pure-PQ ZAP (`:9999`) without traversing public internet edges. |
| **CLI IAM SSH Certificates** | **`zap://iam.zt`** | `zap://iam.<org>.zt` | `hanzo` CLI mints short-lived IAM SSH certificates and workload tokens directly over `.zt` Pure-PQ ZAP (`:9999`) with zero public proxy dependency. |
| **DMZ & Node Bootstrap** | **`zap://cloud.zt`** | `zap://cloud.<org>.zt` | DMZ relays and joining cluster nodes fetch bootstrap manifests, policy bundles, and CA endpoints directly over `.zt` Pure-PQ ZAP (`:9999`). |
| **Data, PubSub, DNS, MPC & Chain Plane** | **`zap://{s3,sql,kv,datastore,pubsub,dns,dds,mpc,chain}.zt`** | `zap://<svc>.<org>.zt` | All storage, native PubSub (zero `nats://`/`nats-route://`/`:8222`), split-DNS (`~zt` → `zap://dns.zt`), DDS, MPC, and Chain RPC endpoints resolve over `.zt` with zero port numbers and zero public DNS leakage. |

**Partition Survival & Unified `hanzo link` SOCKS5 Mux Invariant**: Severing all public internet uplinks, public DNS root servers, and external CDN/proxy providers MUST NOT disrupt internal OCI image pulls (`zap://git.zt`), CLI SSH certificate issuance (`zap://iam.zt`), DMZ bootstrap (`zap://cloud.zt`), or `.zt` split-DNS resolution (`~zt` → `hanzo-dns` / `zap://dns.zt`) across connected LAN or mesh segments. Operator and developer workstations reach `.zt` services (`git@git.hanzo.zt`, internal `zap://<svc>.zt` RPCs, and mesh hosts) through the **unified single-tunnel `hanzo link` ZT SOCKS5 mux** ([HIP-0054](./hip-0054-zero-trust-architecture-standard.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md)) rather than per-service port forwards or legacy VPNs.

## Rationale

- **Why derive `DestHash` from the existing `ML-DSA-65` CA key**: Eliminating a
  second discovery keypair removes a whole class of identity-binding bugs where
  a node's discovery address and TLS certificate belong to different keys. One
  keypair means one rotation cycle and cryptographic self-consistency between
  DNS (`<dest_hash>.rns.zt`) and TLS peer verification.
- **Why keep `hops` outside the `ML-DSA-65` origin signature**: Leaving the
  origin payload immutable while mutating only `hops <= 16` in the relay header
  allows arbitrary untrusted intermediate relays to propagate announces across
  segmented networks without weakening end-to-end cryptographic provenance.
- **Why combine LAN multicast, mDNS, and `:9999` ZAP gossip**: LAN multicast
  (`224.0.0.252:9185`) and mDNS (`_hanzo-zap._tcp.local`) provide zero-config
  cold-start discovery on local segments where no seed peers are configured,
  while `:9999` (`0x55`) extends convergence seamlessly across L3 routed links
  and overlay tunnels where multicast is blocked.
- **Why stale-while-revalidate in `plugin/rnszt`**: Serving warm cached records
  during asynchronous `0x56` revalidation keeps DNS latency predictable under
  load and prevents brief network jitter from cascading into failed service
  dials.

## Security Considerations

1. **Multicast & mDNS Spoofing**: Unauthenticated UDP multicast
   (`224.0.0.252:9185`) and mDNS (`_hanzo-zap._tcp.local`) packets are treated
   strictly as untrusted hints. No route enters `RnsRouteTable` or `hanzo-dns`
   until `DestHash`, `ML-DSA-65` signature, `seq` monotonicity, and (for org
   zones) name-constrained org CA chain verification succeed.
2. **Org-Zone Hijacking Prevention**: Because `plugin/rnszt` requires a valid
   name-constrained `ML-DSA-87` Root CA chain for `*.hanzo.zt`, `*.lux.zt`, and
   `*.zoo.zt`, neither a permissionless `<dest_hash>.rns.zt` peer nor a node
   from another sovereign brand can inject or overwrite records in an
   organization zone.
3. **Announce Flooding & Amplification DoS**: Hard enforcement of `hops <= 16`,
   `(dest_hash, seq, nonce)` deduplication, and per-interface token-bucket rate
   limits prevents routing loops and multicast amplification attacks.
4. **DNS Cache Poisoning**: `plugin/rnszt` queries local or authenticated peer
   `RnsRouteTable` instances exclusively over UDS or Strict Pure-PQ mTLS
   (`:9999` / UDS opcode `0x56`), preventing on-path DNS tampering.
5. **Public Spec Hygiene**: Endpoints in `RnsAnnounce` are learned dynamically
   at runtime; public specifications and default configurations MUST NOT embed
   private cluster LAN IP addresses or secret paths.

## References

- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0049](./hip-0049-dns-service-standard.md) — DNS Service Standard
- [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) — ZAP-Native Transport & gRPC Elimination
- [HIP-0134](./hip-0134-one-process-one-socket-one-identity.md) — One Process, One Socket, One Identity
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA — Post-Quantum PKI and Zero-Trust Workload Identity
- [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Pure Native Binary PQ ZAP and Binary WebSocket Transport
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (ML-DSA)
- RFC 5280 §4.2.1.10 — X.509 Name Constraints
- RFC 6762 — Multicast DNS (mDNS)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
