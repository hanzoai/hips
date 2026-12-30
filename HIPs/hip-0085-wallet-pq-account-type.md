---
hip: "0085"
title: Wallet PQ Account Type (ML-DSA-65 native, 48-byte AccountID)
type: Standards Track
category: Cryptography
status: Final
implementation-go: shipped
author: Hanzo AI
created: 2026-05-11
requires: HIP-0005, LP-7130, LP-8030, LP-2300, HIP-0084
---


# HIP-0085: Wallet PQ Account Type (ML-DSA-65 native, 48-byte AccountID)

## Abstract

HIP-0085 specifies the **native PQ wallet account type** under the
strict-PQ profile. The primary on-chain identifier is a 48-byte
`AccountID` derived deterministically from an ML-DSA-65 (FIPS 204)
public key. HD derivation follows BIP-32 with the canonical Lux path
`m / 44' / 9000' / nid' / 0 / n`. A 20-byte EVM-compatibility address
is also defined as a `Keccak-256` truncation of the same public key,
but the AccountID is the primary identifier; the 20-byte form is a
compatibility projection. Wallet vendors target this HIP to ship a
single canonical PQ account format across Hanzo, Lux, and Zoo.

## Specification

The canonical reference is `lux.network/consensus/protocol/auth/account_id.go`,
`DeriveAccountID`. Key fields:

```
AccountID    = cSHAKE256(profile_be4 || chain_be4 || u8(scheme) || pubkey,
                         48, "", "LUX_ACCOUNT_ID_V1")   // 48 bytes
              The four inputs are absorbed in one pass, fixed-width first
              and the variable-length pubkey last; the customization tag
              is the domain separator, so no length framing is needed.
EVMAddress   = Keccak-256(mldsa_pubkey)[12:32]         // 20 bytes
DerivationPath  m / 44' / 9000' / nid' / 0 / n         // BIP-32, slip-44 9000
IdentityScheme  0x42 ML_DSA_65                         // FIPS 204
HashSuite       0x01 SHA3_NIST                         // FIPS 202 + SP 800-185
ProfileID       0x05 HanzoStrictPQ (HIPs canonical reservation)
```

`AccountID` is the canonical wire identifier in TxAuthEnvelope
(HIP-0086) and the Z-Chain identity rollup (Lux `LP-8030`). EVMAddress is
emitted only by the EVM-compatibility adapter for read-side RPC and
event log indexing; settlement is keyed by AccountID. The 48-byte
length is chosen to match the `MinHashOutputBits = 384` profile pin
and to make truncation collisions cryptographically negligible at the
profile's NIST PQ Cat 3 floor.

## EIP-2718 `0x50` Golden Test Vector

Post-quantum EVM transactions use EIP-2718 type `0x50` (shared across `HIP-0085`, `LP-4294`, and `ZIP-0813`):

```text
Envelope    = 0x50 || rlp([
                chain_id, nonce, max_priority_fee_per_gas, max_fee_per_gas,
                gas_limit, to, value, data, access_list,
                sig_scheme, public_key, signature
              ])
SigningHash = keccak256(0x50 || rlp([
                chain_id, nonce, max_priority_fee_per_gas, max_fee_per_gas,
                gas_limit, to, value, data, access_list,
                sig_scheme, public_key
              ]))
TxHash      = keccak256(Envelope)
Context     = "evm-pq-tx-v1"
```

| `sig_scheme` | Algorithm | Public key | Signature | Sender projection |
| --- | --- | --- | --- | --- |
| `1` (`0x01`) | ML-DSA-65 (FIPS 204) | 1,952 B | 3,309 B | `keccak256(public_key)[12:32]` |
| `2` (`0x02`) | ML-DSA-87 (FIPS 204) | 2,592 B | 4,627 B | `keccak256(0x02 \|\| public_key)[12:32]` |
| `3` (`0x03`) | SLH-DSA-SHA2-128s (FIPS 205) | 32 B | 7,856 B | `keccak256(0x03 \|\| public_key)[12:32]` |

Canonical vector (`seed = SHA-256(UTF-8(label))`, `(pk, sk) = ML-DSA-65.KeyGen_internal(seed)` per FIPS 204, `signature = ML-DSA-65.Sign(sk, SigningHash, Context)` in deterministic mode `rnd = 0^32` per FIPS 204 §5.3, `raw = Envelope`, `tx_hash = keccak256(raw)`):

| Field | Value |
| --- | --- |
| `label` | `pq-tx-0x50-mldsa65` |
| `seed` | `0xeed7a771b723b0ca7de1b57a0174647a42188c7a235e31d29e4f82440023413a` |
| `chain_id` | `36963` |
| `nonce` | `0` |
| `max_priority_fee_per_gas` | `1000000000` |
| `max_fee_per_gas` | `25000000000` |
| `gas_limit` | `21000` |
| `to` | `0x0000000000000000000000000000000000000085` |
| `value` | `1000000000000000000` |
| `data` | `0x` |
| `access_list` | `[]` |
| `sig_scheme` | `1` |
| `sender` | `0xdefc61fd77af9248bd423c6c74b24141b423d812` |
| `keccak256(pk)` | `0x633363fce901a72788d81734defc61fd77af9248bd423c6c74b24141b423d812` |
| `signing_hash` | `0x2c013c67d7de8e7892b9abfb8aaccf6450c533713d62f897693d338272ded9c8` |
| `keccak256(sig)` | `0xedb8e0c8df44d89eba76b60691e1a5f94e0dc6b6f49116f558d897200a48da64` |
| `tx_hash` | `0xe214ed1ebd22cc466f724953fa6ae3abc0f26687667c26d2ca1041cd833a244a` |
| `raw_len` | `5322` |
| `sha256(raw)` | `0xa06d0bdcbd69b3e08a18712b7acb798303e7acdd0df2afa0c09e5f96f1a04fc0` |
| `raw[0..64]` | `50f914c682906380843b9aca008505d21dba00825208940000000000000000000000000000000000000085880de0b6b3a764000080c001b907a0a3ff212b964c` |
| `raw[len-32..]` | `2239a9b7d6000000000000000000000000000000000000000000080b13171d22` |

## Backwards compatibility

None. The strict-PQ profile rejects secp256k1-signed transactions at
the consensus boundary; EVM-form addresses without a registered
ML-DSA-65 public key on Z-Chain are not credit-bearing accounts. Hanzo
will run a permissive profile (0x02) for transition operators.

## Reference implementation

- Account derivation and KAT vectors:
  `lux.network/consensus/protocol/auth/account.go`, `lux.network/crypto/mldsa`,
  `lux.network/crypto/mldsa/testdata/account_v1.json`.
- EIP-2718 `0x50` transaction envelope and golden test vector
  (verified byte-identical across all three runtimes):
  - Rust: `hanzoai/node`
  - Go: `luxdao/evm`
  - C++: `lux-cpp/cevm`

## Security considerations

Domain separation: the cSHAKE256 customization tag `LUX_ACCOUNT_ID_V1`
prevents cross-domain reuse of the AccountID hash under SP 800-185, and
binding `profileID` and `chainID` into the preimage is what stops one
AccountID being replayed across security postures or chains. The tag is
the schema identity: bumping it is a hard fork of account derivation,
with no window in which both forms resolve. ML-DSA-65 pubkeys are ~1952 B; the 48-byte AccountID is
a collision-resistant commitment that does not leak the public key
preimage. EVM-form 20-byte addresses provide ~80-bit collision
resistance — sufficient for the compatibility lane but not for
identity binding, hence AccountID is primary. Per HIP-0005, classical
schemes MUST NOT appear in the account-derivation path; ML-DSA-65 is
the single primitive.

## References

- `LP-4294`, `ZIP-0813` — peer Wallet PQ Account Type and EIP-2718 `0x50` specifications.
- `LP-7130`, `LP-8030`, `LP-2300`, `LP-4090`, `LP-9999`, HIP-0084 — strict-PQ stack and precompiles.
- EIP-2718 — Typed Transaction Envelope.
- NIST FIPS 204 — ML-DSA primitive.
- NIST FIPS 205 — SLH-DSA primitive.
- NIST FIPS 202 + SP 800-185 — SHA-3 / cSHAKE / KMAC / TupleHash.
- NIST SP 800-57 — Key Management.
- `lux.network/consensus/config/profiles.go` — canonical profile pin.
- `lux.network/consensus/protocol/auth/` — canonical Go surface.

## Copyright

CC0.
