---
hip: 1483
title: Hanzo Network Bindings for Multi-Client Nodes
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
implementation-go: partial
implementation-rust: partial
implementation-cpp: partial
created: 2026-12-15
adopts: LP-0045, LP-3602, LP-0280, LP-1030
requires: HIP-0020, HIP-0024, HIP-1479, HIP-1482
---

# HIP-1483: Hanzo Network Bindings for Multi-Client Nodes

## Abstract

This proposal is a thin adoption pointer binding the Hanzo Sovereign L1 network
(`36963` mainnet, `36962` testnet, `36964` devnet) to the single normative
joint multi-client conformance specifications maintained in `luxfi/LPs`:

- **LP-0045** (Joint Multi-Client Conformance Standard — 27-target matrix across Go `luxd`, Rust `hanzod`, and C++ `zood`, mixed-client BFT quorum qualification, and unified CLI target contract)
- **LP-3602** (Canonical VM Plugin ABI and Deterministic WASM Execution)
- **LP-0280** (Canonical Node RPC Conformance Standard — `/v1/chain/<slug>/rpc`)
- **LP-1030** (Genesis Canonical Shape & `registries/networks.v1.json`)

No protocol wire prose is duplicated here; `luxfi/LPs` is the single normative
source of truth for wire, plugin ABI, RPC, and multi-client conformance.

## Motivation

Maintaining one normative specification in `luxfi/LPs` prevents wire, chain-ID,
and RPC drift across `LPs`, `HIPs`, and `ZIPs` while letting Hanzo pin its
ecosystem-specific bindings: canonical EVM chain IDs (`36963/36962/36964`),
brand genesis homes (`hanzoai/node` and `hanzoai/universe`), strict-PQ profile
byte `0x05`, [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)
Plane A/B isolation, and the [HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)
Proof-of-AI precompile.

## Specification

The key words MUST, MUST NOT, REQUIRED, and SHOULD are interpreted per RFC 2119.

### 1. Adopted Normative Specifications

Every Hanzo node binary (`luxd`, `hanzod`, `zood`) claiming Hanzo conformance
MUST satisfy the normative requirements of `LP-0045`, `LP-3602`, `LP-0280`,
`LP-1030`, `LP-10600`, `LP-10602`, and `LP-10603` as published in `luxfi/LPs`.

### 2. Hanzo Environment Bindings (`registries/networks.v1.json`)

| Environment | Lux `networkID` | EVM `chainId` | Profile ID | Validator Signing Domain | Authoritative Genesis Home | Canonical RPC Path |
|---|---:|---:|---|---|---|---|
| `mainnet` | `1` | `36963` (`0x9063`) | `0x05` (`HANZO_STRICT_PQ`, locked) | `hanzo/mainnet/validator/v1` | `hanzoai/node` (`chain/genesis/mainnet.json`) & `hanzoai/universe` | `/v1/chain/hanzo/rpc` |
| `testnet` | `2` | `36962` (`0x9062`) | `0x05` (permissive override `0x02`) | `hanzo/testnet/validator/v1` | `hanzoai/node` (`chain/genesis/testnet.json`) & `hanzoai/universe` | `/v1/chain/hanzo-testnet/rpc` |
| `devnet` | `3` | `36964` (`0x9064`) | `0x05` (permissive override `0x02`) | `hanzo/devnet/validator/v1` | `hanzoai/node` (`chain/genesis/devnet.json`) & `hanzoai/universe` | `/v1/chain/hanzo-devnet/rpc` |

Hanzo mainnet MUST enforce `ProfileID = 0x05` (`HANZO_STRICT_PQ`) and reject
permissive (`0x02`) or classical fallback configurations at startup.

### 3. Hanzo-Specific Pins

1. **Plane A / Plane B Isolation ([HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md))**:
   `hanzod` Plane A infrastructure HA (`hanzoai/ha`, CFT majority quorum
   $Q = \lfloor N/2 \rfloor + 1$, writer leases, fencing epochs, `hanzoai/kine`)
   MUST remain strictly isolated from Plane B validator BFT consensus
   ($n = 3f + 1 \ge 4$ independent failure domains, $Q_{\text{BFT}} = \lfloor 2n/3 \rfloor + 1$)
   with zero shared WAL, consensus group, or signing keys.
2. **Proof-of-AI Precompile ([HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md))**:
   All three clients (`luxd`, `hanzod`, `zood`) executing Hanzo EVM blocks MUST
   pin identical activation and execution semantics for the PoAI emission
   precompile (`aiMiningConfig`) at `0x0300000000000000000000000000000000000000`
   over the 274-byte `lux/poai/record/v2` attestation record.
3. **Unified CLI Target Contract (`LP-0045`)**:
   All three clients MUST support `run --network hanzo --environment <mainnet|testnet|devnet>`
   and `run --networks all --environment <mainnet|testnet|devnet>`, resolving the
   table above identically from `registries/networks.v1.json`. The latter
   selects three families in one environment. All nine engines require
   explicit `run --networks all --environment all`. Bare `--networks all`
   MUST fail closed. Selection alone grants no signing authority.

### 4. Shared release inputs and qualification

For a candidate release, pin one revision and content digest of the LP-0045
registry in `luxfi/LPs` (`registries/networks.v1.json`). Use its client,
family, environment, Lux network ID, EVM chain ID, profile and RPC bindings.
[HIP-1484](./hip-1484-joint-multi-client-protocol-interoperability-vm-abi-and-conformance.md)
provides supplemental fixtures with LP-0180 and ZIP-0821. ZIP-0043 adopts
the shared conformance requirements for Zoo. LP-3602 defines the base VM ABI.
Any HVM1 adapter requires its own version and explicit selection.

If the registry, a fixture, a signed genesis release or a client disagrees,
record the differing fields and block qualification of the affected scope
until a reviewed, versioned binding resolves them. An existing chain keeps
its activated rules. A draft revision cannot change those rules.

The 27 targets are the Cartesian product of three binaries and nine
environments. Each runtime keeps the same binary across all families. Report
each binary's nine simultaneous engines separately from its nine individual
runs. Record mixed validator sets, snapshot transfers and signing handoffs
separately too. Passing fixtures alone cannot qualify any running client.

## References

- [LP-0045: Joint Multi-Client Conformance Standard](https://lps.lux.network/lp-0045)
- [LP-0280: Canonical Node RPC Conformance Standard](https://lps.lux.network/lp-0280)
- [LP-1030: Genesis Canonical Shape](https://lps.lux.network/lp-1030)
- [LP-3602: Canonical VM Plugin ABI and Deterministic WASM Execution](https://lps.lux.network/lp-3602)
- [HIP-1479: Cross-Chain Proof-of-AI Emission and A-Chain Attestation](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)
- [HIP-1482: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
