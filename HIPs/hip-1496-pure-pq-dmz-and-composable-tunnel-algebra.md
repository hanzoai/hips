---
hip: 1496
title: "Unconditional Pure-PQ DMZ and Composable Tunnel Algebra (hanzoai/dmz)"
author: Hanzo AI
type: Standards Track
category: Security
status: Final
implementation-go: shipped
created: 2026-12-21
requires: HIP-0005, HIP-0120, HIP-1341, HIP-1486
---

# HIP-1496: Unconditional Pure-PQ DMZ and Composable Tunnel Algebra (hanzoai/dmz)

## Abstract

This proposal specifies the canonical architecture for **`hanzoai/dmz`**: an unconditional Pure-PQ Zero Trust (`hanzozt` / `zt://`) + ZAP DMZ gateway built from one minimal, composable Go algebra. `hanzoai/dmz` speaks Pure-PQ `zt://` (`TLS 1.3 + ML-KEM-1024 + ML-DSA-65/87`) and native ZAP unconditionally by default, exposing **zero** `--zt-only` CLI flags, **zero** environment-variable downgrade toggles, and **zero** raw-LAN direct-dial escape hatches. All external listeners, proxy-header validation, admission policies, and cloud/tunnel integrations compose from four orthogonal primitives: `Listener`, `WithProxyProtocolV2`, `Gate` combinators, and pure-data `CloudPreset` definitions covering **AWS**, **GCP**, **Azure**, **DigitalOcean**, and **generic VPC**, plus **Cloudflare**, **ngrok**, and **Tailscale** edge connectors.

## Motivation

Conventional DMZ reverse proxies accumulate conditional security modes (`--zt-only`, `ALLOW_LAN_FALLBACK=1`, per-cloud SDK adapters) that introduce three recurring production failures:

1. **Silent Zero-Trust bypass**: Conditional flags meant for local debugging routinely leak into staging or production manifests, allowing raw-LAN traffic to bypass post-quantum mutual authentication and identity auditing.
2. **Cloud-provider SDK bloat and lock-in**: Embedding AWS, GCP, Azure, or Cloudflare SDKs inside the DMZ binary entangles TLS termination with proprietary control-plane dependencies and breaks sovereign portability across clouds.
3. **Ad-hoc middleware sprawl**: Hardcoding PROXY protocol parsing, CIDR allowlists, rate limiters, and mTLS checks per route duplicates security-critical code and makes fail-closed behavior difficult to verify.

HIP-1496 eliminates conditional security toggles and replaces provider-specific shims with a single composable DMZ algebra over unconditional Pure-PQ `zt://` + ZAP.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Unconditional Pure-PQ `zt://` + ZAP Transport Invariant

1. **Always-on `zt://` + ZAP**: Every origin-bound dial from `hanzoai/dmz` MUST traverse Pure-PQ `hanzozt` (`zt://`) and native ZAP ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md), [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1) with `TLS 1.3`, `ML-KEM-1024`, and `ML-DSA-65/87` peer verification.
2. **Banned downgrade flags and escape hatches**: `hanzoai/dmz` MUST NOT expose `--zt-only`, `--allow-raw-lan`, environment variables, or config keys that disable `zt://` dialing or fall back to plaintext/classical LAN sockets.
3. **Fail-closed startup**: If a `hanzozt` identity certificate, peer trust anchor, or `zt://` service address is missing, expired, or fails Pure-PQ verification, `hanzoai/dmz` MUST refuse to bind external listeners and exit non-zero.

### §2 Composable DMZ Algebra

Every `hanzoai/dmz` deployment composes strictly from four orthogonal building blocks:

| Primitive | Type / Role | Normative Invariant |
| :--- | :--- | :--- |
| **`Listener`** | Edge socket / tunnel acceptor | Accepts inbound client connections (TCP/TLS/QUIC or tunnel stream) without embedding cloud-provider SDKs or routing logic. |
| **`WithProxyProtocolV2`** | `Listener` decorator | Wraps a `Listener` to parse HAProxy PROXY protocol v2 headers strictly from trusted `CloudPreset` proxy CIDRs or authenticated tunnel peers; rejects spoofed or malformed headers fail-closed. |
| **`Gate`** | Composable admission combinator | Pure, fail-closed connection/request predicate (`Gate(ctx, meta) -> error`) supporting algebraic composition (`All`, `Any`, `RateLimit`, `AllowCIDR`, `RequireTLS13PQ`, `RequireIAM`, `CircuitBreak`). Any single `Gate` rejection short-circuits before upstream `zt://` dialing. |
| **`CloudPreset`** | Pure-data table | Declarative, side-effect-free struct carrying trusted proxy CIDRs, PROXYv2 toggle, health-probe paths, keepalive/idle timeouts, and MTU defaults with zero external SDK imports. |

### §3 Canonical Pure-Data `CloudPreset` Catalog

`hanzoai/dmz` ships pure-data `CloudPreset` definitions for two classes of deployment environments:

1. **Cloud & VPC Infrastructure Presets**:
   - **AWS** (NLB/ALB PROXYv2 and VPC metadata conventions)
   - **GCP** (External Passthrough / Proxy NLB conventions)
   - **Azure** (Standard Load Balancer / Private Link conventions)
   - **DigitalOcean** (DO Load Balancer PROXYv2 conventions)
   - **Generic VPC** (bare-metal, on-premises, and sovereign multi-cloud VPCs)
2. **Tunnel & Overlay Edge Presets**:
   - **Cloudflare** (Tunnel / Spectrum edge headers — strictly via pure-data preset and standard HTTP/PROXYv2, zero compiled-in Cloudflare SDK)
   - **ngrok** (authenticated tunnel edge listener preset)
   - **Tailscale** (tailnet listener preset feeding unconditionally into `zt://` origin backhaul)

Every `CloudPreset` MUST be expressible as immutable static data (Go struct / JSON / YAML) with zero runtime cloud API calls during packet admission.

### §4 End-to-End Composition Flow

```text
External Client (Tier 2 TLS 1.3: X25519MLKEM768 / ML-KEM-1024)
   │
   ▼
Listener(CloudPreset) -> WithProxyProtocolV2(trustedCIDRs) -> Gate Combinators (fail-closed)
   │
   ▼ (Unconditional Pure-PQ zt:// + ZAP: TLS 1.3 + ML-KEM-1024 + ML-DSA-65/87)
Private Origin Service (zero public IP, zero raw-LAN listener)
```

## Rationale

Removing `--zt-only` and raw-LAN fallback paths turns Zero Trust from an optional deployment setting into an unbreakable structural property. Modeling all cloud and tunnel differences as pure-data `CloudPreset` values keeps the DMZ core small, testable with deterministic unit tests, and portable across every public cloud and bare-metal cluster.

## Security Considerations

- **PROXY protocol v2 header spoofing**: Accepting PROXYv2 from untrusted internet peers enables source-IP forgery and rate-limit evasion. `WithProxyProtocolV2` MUST validate the immediate TCP peer address against the active `CloudPreset`'s trusted proxy CIDR list and drop unverified PROXYv2 frames fail-closed.
- **Origin isolation**: Private origin workloads behind `hanzoai/dmz` SHOULD listen solely on `hanzozt` (`zt://`) identities, eliminating host-firewall drift and lateral LAN exposure.
- **No classical TLS fallback**: External listeners MUST enforce [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.2 (TLS 1.3 minimum, zero NIST P-curves); origin dials MUST enforce §1.1 (Pure-PQ `ML-KEM-1024 + ML-DSA-65/87`).

## Backwards Compatibility

Existing external HTTPS/HTTP3 clients and cloud load balancers (AWS, GCP, Azure, DigitalOcean, Cloudflare, ngrok, Tailscale) require zero protocol changes. Legacy DMZ configs passing `--zt-only` or raw-LAN origin URLs fail cleanly at startup with an explicit migration error pointing to `zt://`.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0120: ZAP — Native Transport and gRPC Elimination](./hip-0120-zap-native-transport-and-grpc-elimination.md)
- [HIP-1341: Hanzo CA — Post-Quantum PKI and Workload Identity](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md)
- [HIP-1486: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- [HIP-1497: Composable Sovereign Edge Integrator (hanzoai/edge)](./hip-1497-composable-sovereign-edge-integrator.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
