---
hip: 1497
title: "Composable Sovereign Edge Integrator (hanzoai/edge)"
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
created: 2026-12-21
requires: HIP-0005, HIP-0120, HIP-1133, HIP-1486, HIP-1496
---

# HIP-1497: Composable Sovereign Edge Integrator (hanzoai/edge)

## Abstract

This proposal specifies **`hanzoai/edge`**: a thin, cloud-agnostic Go compositor binary that integrates Hanzo's four orthogonal edge and network modules — **`hanzoai/ingress`**, **`hanzoai/status`**, **`hanzoai/egress`**, and **`hanzozt/zt`** — into one sovereign edge runtime. `hanzoai/edge` owns composition, lifecycle wiring, and strict ingress/egress boundary isolation without duplicating routing, health probing, outbound policy, or Zero Trust transport code, and strictly prohibits compiled-in Cloudflare or third-party CDN vendor lock-in.

## Motivation

Edge deployments routinely suffer from two opposite anti-patterns:

1. **Monolithic edge reimplementation**: Copying TLS routing, status probing, outbound proxying, and Zero Trust dialing into a standalone edge repo causes subtle drift from canonical `hanzoai/ingress`, `hanzoai/status`, `hanzoai/egress`, and `hanzozt/zt` releases.
2. **Compiled-in vendor lock-in and egress conflation**: Baking Cloudflare Workers/Tunnel SDKs directly into edge binaries prevents running identical edge nodes across AWS, GCP, Azure, DigitalOcean, or bare-metal PoPs, while sharing one unfiltered network namespace between inbound ingress and outbound egress opens SSRF and lateral-exfiltration paths.

HIP-1497 enforces a thin, zero-duplication compositor architecture with strict egress isolation.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Thin Compositor Rule (Four Orthogonal Imports)

`hanzoai/edge` MUST be implemented as a thin Go compositor importing exactly four orthogonal first-party modules as versioned dependencies:

| Module | Canonical Ownership | Prohibited Duplication in `hanzoai/edge` |
| :--- | :--- | :--- |
| **`hanzoai/ingress`** | Tier 2 TLS 1.3 (`X25519MLKEM768` / `ML-KEM-1024`) termination, HTTP/3/QUIC, route table & Quasar route sync | MUST NOT fork TLS termination, ACME/CA renewal, or HTTP route matching |
| **`hanzoai/status`** | Synthetic health probes, uptime metrics, and status surface | MUST NOT reimplement probe schedulers or status aggregation |
| **`hanzoai/egress`** | Policy-gated outbound proxy, destination allowlists, SSRF & RFC 1918 blocklists | MUST NOT bypass `hanzoai/egress` with raw `http.DefaultTransport` outbound dials |
| **`hanzozt/zt`** | Pure-PQ Zero Trust identity, `zt://` dialing, and overlay membership | MUST NOT embed alternate overlay tunnels or classical fallback dialers |

Each imported module remains independently buildable, testable, and deployable outside `hanzoai/edge`.

### §2 Strict Egress Isolation Invariant

Inbound public traffic handling (`hanzoai/ingress`) and outbound internet/upstream traffic (`hanzoai/egress`) MUST maintain strict isolation inside `hanzoai/edge`:

1. **No direct arbitrary outbound dialing from ingress handlers**: Every outbound request originating from edge webhooks, status probes, or proxy rules MUST traverse `hanzoai/egress` policy evaluation or an authenticated Pure-PQ `hanzozt/zt` (`zt://`) origin service.
2. **RFC 1918 / link-local / metadata blocking**: `hanzoai/egress` MUST block private address ranges, loopback, link-local, and cloud instance metadata endpoints (`169.254.169.254`, `fd00:ec2::254`) fail-closed unless explicitly pinned to a verified `zt://` peer.
3. **Separate connection pools and timeouts**: Ingress-to-origin `zt://` pools and `hanzoai/egress` outbound pools MUST NOT share sockets, TLS session caches, or credentials.

### §3 Zero Compiled-In Vendor Lock-In

1. **Cloud-agnostic binary**: One multi-arch (`linux/amd64`, `linux/arm64`) `hanzoai/edge` image served from `oci.hanzo.ai` MUST run identically on bare metal, AWS, GCP, Azure, DigitalOcean, and sovereign colocation PoPs.
2. **Prohibited vendor SDK compilation**: `hanzoai/edge` MUST NOT compile in Cloudflare proprietary APIs, vendor-locked CDN control planes, or cloud-specific runtime shims. Interoperability with Cloudflare, ngrok, Tailscale, or cloud load balancers operates strictly through standard TLS 1.3, HTTP/2/3, and `hanzoai/dmz` pure-data `CloudPreset`s ([HIP-1496](./hip-1496-pure-pq-dmz-and-composable-tunnel-algebra.md)).

### §4 Lifecycle and Health Coupling

`hanzoai/edge` MUST wire startup and shutdown deterministically:
1. Initialize `hanzozt/zt` Pure-PQ identity and verify trust anchors before opening public ports.
2. Start `hanzoai/egress` and `hanzoai/status` health gates.
3. Bind `hanzoai/ingress` Tier 2 TLS 1.3 listeners only after `zt://` readiness passes.
4. On `SIGTERM`, mark `/readyz` unready, drain in-flight ingress connections cleanly, flush `hanzoai/status`, and close `zt://` sessions.

## Rationale

Keeping `hanzoai/edge` as a thin compositor enforces DRY across the networking estate: bug fixes, PQ TLS upgrades, or egress SSRF hardening landed in `hanzoai/ingress`, `hanzoai/status`, `hanzoai/egress`, or `hanzozt/zt` propagate automatically to every edge PoP on the next version bump with zero copy-paste divergence.

## Security Considerations

- **SSRF via edge probes or misconfigured upstreams**: Routing every outbound fetch through `hanzoai/egress` with default-deny metadata/private-CIDR filters prevents compromised edge routes from probing host metadata or internal networks.
- **Supply-chain minimization**: Excluding third-party CDN/cloud SDKs minimizes transitive dependency surface and prevents credential leakage across cloud providers.
- **Pure-PQ backhaul**: All origin connections from `hanzoai/edge` obey [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1 and [HIP-1496](./hip-1496-pure-pq-dmz-and-composable-tunnel-algebra.md) §1 (`ML-KEM-1024 + ML-DSA-65/87`).

## Backwards Compatibility

`hanzoai/edge` exposes the identical HTTP/HTTPS/QUIC and `/healthz` / `/readyz` / `/metrics` operational contract specified in [HIP-1133](./hip-1133-ingress-embedded-edge.md) and [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) while consolidating four previously separate edge processes into one clean compositor.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0120: ZAP — Native Transport and gRPC Elimination](./hip-0120-zap-native-transport-and-grpc-elimination.md)
- [HIP-1133: Ingress — Embedded Edge](./hip-1133-ingress-embedded-edge.md)
- [HIP-1486: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- [HIP-1496: Unconditional Pure-PQ DMZ and Composable Tunnel Algebra (hanzoai/dmz)](./hip-1496-pure-pq-dmz-and-composable-tunnel-algebra.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
