---
hip: 1487
title: Post-Quantum Native Bitcoin Custody and BIP-360 P2QRH Bridge Profile
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-17
requires: HIP-0005, HIP-0101, HIP-0102, HIP-0103
---

# HIP-1487: Post-Quantum Native Bitcoin Custody and BIP-360 P2QRH Bridge Profile

## Abstract

HIP-1487 specifies Hanzo's **Post-Quantum Native Bitcoin (PQ-BTC)** custody,
signing, and bridge profile, maintaining full wire and cryptographic parity with
Lux **LP-4975** and Zoo **ZIP-0824**. It standardizes **BIP-360
Pay-to-Quantum-Resistant-Hash (P2QRH)** Bech32m witness version 3 addresses
(`bc1r...` / `tb1r...` / `bcrt1r...`), key-pathless Merkle spend trees,
deterministic BIP-341-style PQ sighashes, and threshold/standalone signing over
**Pulsar** (NIST FIPS 204 ML-DSA-65 / ML-DSA-87) and **Magnetar** (NIST FIPS
205 SLH-DSA-SHAKE-192s / 192f / 256s).

Classical secp256k1 / Schnorr key-path spends (Taproot P2TR), SegWit v0
(P2WPKH/P2WSH), legacy Base58 scripts, and hybrid combiners containing classical
elliptic-curve components (X-Wing / X25519) are strictly forbidden as the
unconditional default across Hanzo, Lux, and Zoo.

## Motivation

Hanzo Bridge and Hanzo MPC custody settle native wrapped Bitcoin (`qBTC`,
`LBTC`, `ZBTC`) across Hanzo, Lux, and Zoo networks. While HIP-0103 establishes
strict-PQ finality verification between EVM/Q-Chain counterparties, Bitcoin
custody requires a matching quantum-resistant output format and witness
verification contract:

1. Taproot (BIP-341) exposes an x-only secp256k1 key on-chain that is vulnerable
   to a cryptographically relevant quantum computer (CRQC).
2. BIP-360 P2QRH removes the classical key-path entirely, committing witness v3
   outputs strictly to a 32-byte Merkle root of post-quantum spend leaves.
3. Pairing Pulsar (FIPS 204 ML-DSA-65/87, NIST MPTC Class N1 threshold
   interchangeable) with Magnetar (FIPS 205 SLH-DSA, pure hash-based recovery)
   delivers immediate 100% PQ custody for Hanzo/Lux/Zoo native `qBTC`/`LBTC`/
   `ZBTC` while remaining wire-ready for Bitcoin L1 BIP-360 softfork activation.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted
as in RFC 2119.

### 1. Unconditional Strict-PQ Default and Explicit Opt-In External L1 Adapter

Strict PQ is the unconditional default across devnet, testnet, and mainnet —
there is no "chain profile" or downgrade switch:

- **Native PQ-BTC Default:** All Hanzo/Lux/Zoo native PQ-BTC (`qBTC`, `LBTC`,
  `ZBTC`) deposit, mint, burn, and BIP-360-activated Bitcoin transactions
  unconditionally enforce BIP-360 witness v3 P2QRH + Pulsar/Magnetar and MUST
  refuse classical scripts, classical key-path witnesses, and X-Wing.
- **Explicit Opt-In External Bitcoin L1 Ingress Adapter:** Until external
  Bitcoin L1 activates BIP-360, classical Taproot/SegWit MPC custody (via
  `mpcd` CGGMP21/FROST) is preserved strictly at the external Bitcoin L1 edge
  so external Bitcoin L1 users can swap BTC in. External L1 swap-ins enter only
  via the explicit opt-in `ExternalL1IngressSettlement` adapter and settle
  immediately into 100% PQ native `qBTC` / `LBTC` / `ZBTC` attested exclusively
  by Pulsar ML-DSA-65/87 or Magnetar SLH-DSA.

### 2. BIP-360 P2QRH Address, ScriptPubKey, and Merkle Commitment

- **Bech32m Witness v3:** Mainnet `bc1r...`, Testnet/Signet `tb1r...`, Regtest
  `bcrt1r...` (BIP-350 checksum constant `0x2bc830a3`).
- **ScriptPubKey (34 bytes):** `OP_3 (0x53) || OP_DATA_32 (0x20) || program[32]`.
- **Leaf hash:**
  `TaggedHash("BIP360/P2QRHLeaf", 0xC4 || scheme_id || CompactSize(len(pk)) || pk)`.
- **Control block:** `[0xC4 || sibling_0(32B) || ...]` (no classical internal
  pubkey).

### 3. Approved PQ Schemes and High-Value Cap

- Standard custody: `SchemePulsarMLDSA65 (0x42)` (threshold FIPS 204 ML-DSA-65)
  or `SchemeMagnetarSLHDSA192s (0x61)` / `SchemeMagnetarSLHDSA192f (0x62)`.
- High-value transfers exceeding `1_000_000_000` sat (10 BTC default): MUST use
  Category 5 `SchemePulsarMLDSA87 (0x53)` or `SchemeMagnetarSLHDSA256s (0x63)`,
  mirroring HIP-0103 governance-grade signing.
- FIPS 204/205 context binding: `LUX-PQBTC-BIP360-V1:<hrp>`.

### 4. Deterministic PQ Sighash and 4-Item Witness Stack

- Sighash tag: `"BIP360/PQSigHash"`, committing to epoch (`0x00`), hash type
  (`SigHashDefault=0x00` or `SigHashAll=0x01` only), `nVersion`, `nLockTime`,
  all prevouts, all prevout amounts, all prevout scriptPubKeys, all sequences,
  all outputs, `spend_type=0x02` (P2QRH script-commitment only), `input_index`,
  `leaf_hash`, `key_version=0x00`, and `codesep_pos=0xFFFFFFFF`.
- Witness stack (4 items, empty `scriptSig`):
  `[sig(+hashType?), pubkey, [0xC4, scheme_id], control_block]`.

## Reference Implementation

Canonical Go implementation in `luxdao/bridge`:
- `internal/pqbtc` (`types.go`, `address.go`, `sighash.go`, `crypto.go`, `witness.go`, `bridge_policy.go`)
- `internal/mchain/btc_pq_address.go`
- `internal/txassembler/btc_pq.go`

## Security Considerations

- Zero classical key-path exposure: Taproot `OP_1` scripts and 64/65-byte
  Schnorr key-path witnesses are hard-rejected.
- Zero hybrid leakage: X-Wing / X25519 are refused in strict-PQ protocol checks.
- Committee key pinning prevents silent custody key substitution across mint
  attestations.

## References

- Lux LP-4975 (Post-Quantum Native Bitcoin Support — BIP-360 P2QRH)
- Zoo ZIP-0824 (Post-Quantum Native Bitcoin Support for ZBTC / qBTC)
- HIP-0103 (Bridge PQ-Only Profile), LP-4970 (Bridge Strict-PQ Profile)
- NIST FIPS 204 (ML-DSA), NIST FIPS 205 (SLH-DSA), BIP-360, BIP-350

## Copyright

CC0.
