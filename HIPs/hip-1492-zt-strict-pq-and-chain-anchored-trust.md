---
hip: 1492
title: ZT — Strict Post-Quantum Fabric and Chain-Anchored Trust Roots
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-21
requires: HIP-1173, HIP-1341
---

# HIP-1492: ZT — Strict Post-Quantum Fabric and Chain-Anchored Trust Roots

## Abstract

Hanzo ZT (HIP-1173) carries cluster and machine traffic. This HIP fixes three
things the existing HIPs leave open or state differently: the ZT fabric is
strict post-quantum with no hybrid and no classical fallback; every ZT identity
is a Hanzo IAM principal holding a short-lived ML-DSA-65 certificate; and the
trust roots an offline verifier needs (the ZT CA key, the revocation set) are
anchored on the Hanzo chain. ZT never sits on the boot path of IAM or cloud.

## Motivation

- HIP-0005 (lines 26-28, 97), HIP-1341 (lines 90-91, 143-145) and HIP-0120
  (line 115) specify hybrid key exchange (X25519 + ML-KEM, X-Wing). The estate
  default is strict PQ with no hybrid and no X-Wing. ZT must follow one rule.
- No HIP says where a ZT verifier gets its trust root or revocation state when
  the controller is unreachable, or how a rotated root is announced.
- On 2026-12-20 and 2026-12-21 cloud read its SQL and KV through ZT while ZT
  authenticated through IAM, which lives in cloud. A version flip took both down.

## Specification

### 1. Transport

1. Every ZT TLS endpoint (controller `:1280` and `:6262`, router edge `:3022`,
   router link `:10080`) negotiates TLS 1.3 with the single group ML-KEM-1024.
   Hybrid groups (X25519MLKEM768, X-Wing) and classical groups are refused.
2. Every ZT dialer offers ML-KEM-1024 only.
3. End-to-end session keys between SDK endpoints use ML-KEM-1024.
4. A peer that offers only classical or hybrid groups fails the handshake; the
   failure is logged with the offered groups.

### 2. Identity

1. Every ZT identity (router, host, dialer) is a Hanzo IAM principal: a user, or
   an IAM application for a machine. Its ZT identity name is the IAM subject.
2. Certificates are ML-DSA-65, issued by the ZT CA after the principal proves
   itself with an IAM token, and live no longer than the IAM token lifetime
   allows (default 24 h, HIP-1341 workload limit).
3. The ZT root and intermediate are ML-DSA-65. A certificate or CSR with any
   other key type is refused at signing and at verification.
4. A host identity holds `<service>-host` roles and no dial grant; a dial
   identity holds dial grants and no host role. One principal never holds both.
5. In handshake verification only the TLS leaf is the peer's identity; other
   presented certificates are untrusted intermediates.

### 3. Chain-anchored trust roots (proposal)

The existing primitives are the Hanzo chain (`hanzo/mainnet`, chain id 36963,
PoAI) and IAM. This section proposes, and does not yet implement, two records:

1. **Root record**: the SHA3-256 of the ZT root CA's ML-DSA-65 public key and
   a monotonically increasing epoch, written when the root is created or rotated.
2. **Revocation record**: the SHA3-256 of each revoked ZT certificate (or IAM
   subject), appended when the controller revokes it.

A verifier that cannot reach the controller accepts a chain only if its root
hash matches the latest root record and no presented certificate is in the
revocation records. Writers are the controller's IAM application only.

Open questions, to be settled before this section leaves Draft:
- Which existing on-chain registry holds these records; no current HIP defines
  one for ZT, and this HIP does not define a new contract.
- Finality the verifier requires before trusting a new root record.
- Whether IAM key rotation (JWKS) is anchored by the same record kind.

### 4. Bootstrap order

IAM and cloud reach their own stores (SQL, KV, datastore, object store) by
cluster addresses, never by `*.zt` names. ZT depends on IAM; IAM never depends
on ZT. Deployment admission refuses a cloud or IAM workload whose declared
store address ends in `.zt`.

### 5. Controller HA

The ZT controller is active on the holder of the hanzod Quasar lease
`/hanzo/ha/zt/controller`. The holder gives the lease up when its controller
stops serving. The lease's committee must tolerate the loss of any two of five
voters (dgx, evo, van, ra, isis).

### 6. Datastore below the fabric

hanzod's Quasar store holds the ZT controller lease and snapshot, so Quasar
never runs over ZT: replication between hosts (`:2380`) is direct ML-KEM-1024
TLS 1.3 with one ML-DSA-65 certificate per host, the subject being the IAM
principal `host/<name>` and the member id taken from the certificate. A host
certificate verifies offline against the cluster CA, so the store forms quorum
with IAM and ZT both down. A k3s guest reaches only its own hanzod, over
vhost-vsock; it has no IP route to `:2379` or `:2380`.

### 7. Git over ZAP

Factory pushes over SSH get a post-quantum key exchange and classical
signatures (Ed25519 user certificates and host key; OpenSSH has no ML-DSA key
type). The fabric path removes SSH from the trust chain:

- `git-upload-pack` and `git-receive-pack` run as a ZAP service hosted by
  gitd on the fabric; the fabric connection is ML-KEM-1024 TLS 1.3.
- The caller presents an IAM ML-DSA-65 access token with audience
  `hanzo-git`; gitd verifies it against IAM's keys and authorizes the
  repository by the token's subject and org, as it does for HTTPS today.
- The client is a git remote helper, `git-remote-hanzo`, so `git push
  hanzo://<org>/<repo>` works unchanged; it dials the service through the
  local ZT identity and streams the pack protocol in ZAP frames.
- SSH stays for plain OpenSSH clients.

## Rationale

One rule per concern: one key-exchange group, one signature algorithm, one
identity source (IAM). Chain anchoring is limited to what an offline verifier
needs; the controller stays the online authority.

## Security Considerations

- Hybrid groups add a classical component; a downgrade to it is a downgrade.
  Refusing all non-ML-KEM-1024 groups removes the negotiation surface.
- Short-lived certificates bound the damage of a stolen key without a
  revocation lookup; the revocation record covers the remaining window.
- Anchoring the root hash on chain makes a silent root substitution visible.

## References

HIP-0005, HIP-0054, HIP-0097, HIP-0120, HIP-1173, HIP-1341.

## Copyright

Copyright and related rights waived via CC0.
