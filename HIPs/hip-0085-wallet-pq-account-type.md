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

The canonical reference is `luxfi/consensus/protocol/auth/account_id.go`,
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

## EIP-2718 `0x50` EVM Transaction Envelope & Golden Test Vectors

For EVM-compatible execution lanes across Hanzo (`36963`), Lux (`96369`),
and Zoo (`200200`), post-quantum transactions use EIP-2718 transaction type
`0x50` (ASCII `'P'`), carrying EIP-1559 fee parameters alongside an explicit
signature scheme, public key, and signature.

### Wire format and signing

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
Context     = "lux-evm-pq-tx-v1"   // 16-byte ASCII, FIPS 204 §5.3 / FIPS 205 §10.2
```

Signatures are produced deterministically over the 32-byte `SigningHash`
with domain context `"lux-evm-pq-tx-v1"` (FIPS 204 §5.3 deterministic mode,
`rnd = 0^32`; FIPS 205 §10.2 deterministic mode). Including `sig_scheme` and
`public_key` inside the RLP preimage binds the signing identity to the
transaction hash without signature-recovery ambiguity.

| `sig_scheme` | Algorithm | Public key | Signature | EVM sender projection |
| --- | --- | --- | --- | --- |
| `1` (`0x01`) | ML-DSA-65 (FIPS 204) | 1,952 B | 3,309 B | `keccak256(public_key)[12:32]` |
| `2` (`0x02`) | ML-DSA-87 (FIPS 204) | 2,592 B | 4,627 B | `keccak256(0x02 \|\| public_key)[12:32]` |
| `3` (`0x03`) | SLH-DSA-SHA2-128s (FIPS 205) | 32 B | 7,856 B | `keccak256(0x03 \|\| public_key)[12:32]` |

Scheme `1` (ML-DSA-65) projects directly via `keccak256(public_key)[12:32]`
as defined in the specification above. Schemes `2` and `3` prepend their
one-byte `sig_scheme` identifier before hashing so addresses from distinct
parameter sets remain domain-separated.

### Reproduction from first principles

Every vector below is reproducible from a human-readable UTF-8 seed phrase
with no trailing newline:

1. Compute the 32-byte keygen seed: `xi = SHA-256(UTF-8(seed_phrase))`
   (equivalently `printf '%s' "<seed_phrase>" | sha256sum`).
2. Derive `(public_key, secret_key)` with FIPS 204 `ML-DSA.KeyGen_internal(xi)`
   for the vector's parameter set.
3. Encode the unsigned payload, compute `signing_hash`, and sign
   deterministically with FIPS 204 §5.3 using context `"lux-evm-pq-tx-v1"`.
4. Encode `raw = Envelope` and verify `sender`, `keccak256(public_key)`,
   `signing_hash`, `keccak256(signature)`, `tx_hash = keccak256(raw)`,
   `len(raw)`, `sha256(raw)`, `raw[0..64]`, and `raw[len-32..]`.

### Vector 1 — Hanzo Mainnet (`36963`), ML-DSA-65 (`0x01`), Canonical Transfer

- **Seed phrase:** `HIP-0085: Hanzo x Lux x Zoo Post-Quantum EVM Transaction (0x50)`
- **Seed (`xi`, 32 B):** `0xcd59fb536496333281f52bc7e06aae5e4d1332d8fde7ec0b0a2c563f019d0864`
- **Fields:**
  - `chain_id`: `36963` (Hanzo Mainnet)
  - `nonce`: `0`
  - `max_priority_fee_per_gas`: `1000000000` (1 gwei)
  - `max_fee_per_gas`: `25000000000` (25 gwei)
  - `gas_limit`: `21480` (`21000 + 30 * 16` exact intrinsic gas for 30 nonzero calldata bytes)
  - `to`: `0x0000000000000000000000000000000000000085`
  - `value`: `1000000000000000000` (1.0 AI)
  - `data`: `"HIP-0085: Quantum-Safe Forever"` (30 B UTF-8)
  - `access_list`: `[]`
  - `sig_scheme`: `1` (ML-DSA-65)
- **Expected outputs:**
  - `sender`: `0x1a5b9a5372bbeab5b4eacd35e2373c91986653e6`
  - `keccak256(pk)`: `0xa7e7076a5edb70a7ffcd2a8b1a5b9a5372bbeab5b4eacd35e2373c91986653e6`
  - `signing_hash`: `0xbd0fc58ce8926474141dc36385764b83d584d29dbc9320c450de467621a27e31`
  - `keccak256(sig)`: `0xec5c3e1e8b802d1d6f50d390cb796d0a2e2ef8bee93c53df1741b76b5930c2ac`
  - `tx_hash`: `0x21bfdd5129454e8fa2005bf4dad273f008234c34ef66eed329869c621e8bb5de`
  - `raw_len`: `5352` bytes
  - `sha256(raw)`: `0x1f233d216aff67e09590f5d8f513fbe9fa2439ee5be64adf3e1a51cf71a5ec6d`
  - `raw[0..64]`: `50f914e482906380843b9aca008505d21dba008253e8940000000000000000000000000000000000000085880de0b6b3a76400009e4849502d303038353a2051`
  - `raw[len-32..]`: `275fa9b7d3000000000000000000000000000000000000000000040912161d22`

### Vector 2 — Lux Mainnet (`96369`), ML-DSA-65 (`0x01`), Contract Creation + LP-4090 Access List

- **Seed phrase:** `HIP-0085: Hanzo x Lux x Zoo Post-Quantum Contract Creation (0x50)`
- **Seed (`xi`, 32 B):** `0x28f5a39d27dfd33504f8e65025ffe3d7c98c988f9ff90ec478f46d1fbfabfde7`
- **Fields:**
  - `chain_id`: `96369` (Lux Mainnet)
  - `nonce`: `0`
  - `max_priority_fee_per_gas`: `1000000000` (1 gwei)
  - `max_fee_per_gas`: `25000000000` (25 gwei)
  - `gas_limit`: `100000` (LP-4090 `MLDSA65_GAS`)
  - `to`: empty (`""`, contract creation)
  - `value`: `0`
  - `data`: `0x605060005500` (`PUSH1 0x50 PUSH1 0x00 SSTORE STOP`)
  - `access_list`: `[(0x0200000000000000000000000000000000000006, [0x0000000000000000000000000000000000000000000000000000000000000050, 0x0000000000000000000000000000000000000000000000000000000000000085])]` (LP-4090 `MLDSA_PRECOMPILE`)
  - `sig_scheme`: `1` (ML-DSA-65)
- **Expected outputs:**
  - `sender`: `0xb49a4f58d6bff3c2479065f4ea2aacb79d3312c6`
  - `keccak256(pk)`: `0xc3326d232d69781cb0be8d71b49a4f58d6bff3c2479065f4ea2aacb79d3312c6`
  - `signing_hash`: `0xfd055aa6841b69ba62b7028a218e3364c393094cd1b274d2d4766f19a18ba5af`
  - `keccak256(sig)`: `0x6c03e2d2cfbc747ba9d4de61db6e770573ce9b1aec506d93fe3324b918afec0e`
  - `tx_hash`: `0xe7a9d98599afcbd1bdbbdf07badc16f98745dd8c866f23225c9d458a28f5f6bc`
  - `raw_len`: `5394` bytes
  - `sha256(raw)`: `0xec28cab2db64b0c4b8a4dcf4021893257688b2228eb29678cb1593c59a3b0f67`
  - `raw[0..64]`: `50f9150e8301787180843b9aca008505d21dba00830186a0808086605060005500f85bf859940200000000000000000000000000000000000006f842a0000000`
  - `raw[len-32..]`: `3e71759da6bff40000000000000000000000000000000000000004050a141c24`

### Vector 3 — Zoo Mainnet (`200200`), ML-DSA-87 (`0x02`), NIST Level 5 Transfer

- **Seed phrase:** `HIP-0085: Hanzo x Lux x Zoo ML-DSA-87 Transaction (0x50)`
- **Seed (`xi`, 32 B):** `0xb2fbc021c9f9758893096ec28f1c7aa2e0f38337e8c4921e66ec8100b05eb588`
- **Fields:**
  - `chain_id`: `200200` (Zoo Mainnet)
  - `nonce`: `0`
  - `max_priority_fee_per_gas`: `1000000000` (1 gwei)
  - `max_fee_per_gas`: `25000000000` (25 gwei)
  - `gas_limit`: `21496` (`21000 + 31 * 16` exact intrinsic gas for 31 nonzero calldata bytes)
  - `to`: `0x0000000000000000000000000000000000009999` (LP-9999 settlement precompile)
  - `value`: `1000000000000000000` (1.0 ZOO)
  - `data`: `"HIP-0085: Zoo Open Intelligence"` (31 B UTF-8)
  - `access_list`: `[]`
  - `sig_scheme`: `2` (ML-DSA-87)
- **Expected outputs:**
  - `sender`: `0x26e85146893b755f3715f314aef579859461398a`
  - `keccak256(pk)`: `0x412324c7c1f0ead83b70615471ace48fa89688968a362279e618ea89d0bc0406`
  - `signing_hash`: `0xdbf4d7abbcd247aa5d20a668713116fef22e353b23269588b3b2e29411ba1ef9`
  - `keccak256(sig)`: `0xfeea8ed52fa2471a5c9a8dc77afccc87193f88f51aef4ce9d8d8f7f16e3bc20b`
  - `tx_hash`: `0x3159bc86dba0b31090e4b78d574798d23679c569e6668b2130185a3295e26a69`
  - `raw_len`: `7312` bytes
  - `sha256(raw)`: `0x120e0496cb65f25d5620deb7086f99c987b26a8398b5cb0bb4d788a411d926ff`
  - `raw[0..64]`: `50f91c8c83030e0880843b9aca008505d21dba008253f8940000000000000000000000000000000000009999880de0b6b3a76400009f4849502d303038353a20`
  - `raw[len-32..]`: `d01819283b7cff0000000000000000000000000000000000050f1821262a343a`

## Backwards compatibility

None. The strict-PQ profile rejects secp256k1-signed transactions at
the consensus boundary; EVM-form addresses without a registered
ML-DSA-65 public key on Z-Chain are not credit-bearing accounts. Hanzo
will run a permissive profile (0x02) for transition operators.

## Reference implementation

- Account derivation and KAT vectors:
  `luxfi/consensus/protocol/auth/account.go`, `luxfi/crypto/mldsa`,
  `luxfi/crypto/mldsa/testdata/account_v1.json`.
- EIP-2718 `0x50` transaction envelope and golden vector suites
  (verified byte-identical across all three runtimes):
  - Rust: `hanzoai/node`
  - Go: `luxfi/evm`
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

- `LP-7130`, `LP-8030`, `LP-2300`, `LP-4090`, `LP-4294`, `LP-9999`, HIP-0084 — strict-PQ stack and precompiles.
- EIP-2718 — Typed Transaction Envelope.
- NIST FIPS 204 — ML-DSA primitive.
- NIST FIPS 205 — SLH-DSA primitive.
- NIST FIPS 202 + SP 800-185 — SHA-3 / cSHAKE / KMAC / TupleHash.
- NIST SP 800-57 — Key Management.
- `luxfi/consensus/config/profiles.go` — canonical profile pin.
- `luxfi/consensus/protocol/auth/` — canonical Go surface.

## Copyright

CC0.
