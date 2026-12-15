---
hip: 1483
title: Proof-of-AI Compute Receipts, Verification and Epoch Commitments
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-14
requires: HIP-0001, HIP-1240, HIP-1479
---

# HIP-1483: Proof-of-AI Compute Receipts, Verification and Epoch Commitments

## Abstract

[HIP-1479](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md) says what a chain accepts: a record attested by the A-chain. This HIP says how paid Hanzo compute becomes the claims behind such a record: two signed statements per workload, an independent verifier that joins them, an epoch commitment anyone can recompute, and settlement that cannot repeat. It adds no emission rule. Eras, epochs, budgets, the ceiling, the split, the fee rule and every governed parameter stay exactly as [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) and HIP-1479 define them.

## Motivation

A receipt signed only by the node proves a node said something. Whatever else a submitter supplies beside it (who paid, who is paid, how much was paid, how many requests) is outside the signature, so a node can mint for itself. Receipts that name nothing but a node and a timestamp also let one workload be claimed again with a fresh nonce. Emission is a rebate on paid compute, so the evidence has to come from the party that was paid, and the claim has to be the workload, not the message.

## Specification

The key words MUST, MUST NOT and MAY are used as in RFC 2119. Integers are big-endian. Encodings are fixed-width: no delimiter, no optional field.

### Two statements, one workload

A workload is one request. Its id is `sha256("hanzo/workload/v2" || len32(org) || org || len32(request) || request)`, where `request` is the id the gateway gave it.

**Compute** (153 bytes), signed by the serving node:

`version (1) = 2 || network (4) || workload (32) || node (32) || model (32) || inputTokens (8) || outputTokens (8) || computeMs (8) || epoch (4) || issuedAt (8) || nonce (16)`

**Usage** (169 bytes), signed by the cloud that metered and billed the workload:

`version (1) = 2 || network (4) || workload (32) || node (32) || model (32) || inputTokens (8) || outputTokens (8) || epoch (4) || user (20) || provider (20) || paidMicroUSD (8) || issuedAt (8)`

`network` is the network id (36963 mainnet, 36962 testnet, 36964 devnet). `node` is `sha256("hanzo/receipt/node/v2" || ed25519PublicKey)`. `model` is the SHA-256 of the model's weights manifest as the engine loaded it. Signatures are Ed25519 over `sha256(domain || 0x00 || body)`, domains `hanzo/receipt/compute/v2` and `hanzo/receipt/usage/v2`. The compute statement travels with its public key and MUST be refused if `node` is not the hash of that key.

### Verification

A verifier trusts four things and nothing a submitter supplies: its network, one pinned usage issuer key, a registry of operators (node id to the address its provider share is paid to), and the HIP-1479 parameters. Given a pair it MUST refuse unless all hold:

1. both signatures verify, and both bodies are exact-length, version 2;
2. both name the verifier's network;
3. workload, node, model, input tokens, output tokens and epoch are equal in both;
4. the node is a registered operator and `provider` equals its registered address;
5. `model` is nonzero and, where the verifier keeps an approved set, in it;
6. `computeMs`, the token total and `paidMicroUSD` are nonzero;
7. neither statement is from the future or older than the verifier's window;
8. `epoch` is the HIP-1479 epoch containing `issuedAt`.

The verified claim is `claimId = SHA3-256("lux/poai/claim/v1" || node || workload)`: it is the HIP-1479 claim id with the node as device and the workload as nonce, so one node claims one workload once whatever nonce it signs, and a second node claiming the same workload is refused as `workload_claimed`. A claim covers exactly one request. Quality is 100 for a pair that verifies; no scoring is implied.

`user` and `provider` are the user and provider of the HIP-1479 record. The fee of the record is `paidMicroUSD` at the DAO-set conversion rate. A claim whose fee does not cover its gross emission earns nothing (HIP-0001 fee rule); it stays in the epoch's evidence and commitment.

### Replay and duplicates

A verifier MUST refuse, with distinct reasons: the same pair again (`duplicate`), the same workload under another nonce or another node (`duplicate`, `workload_claimed`), and any claim for an epoch at or behind the last closed one (`epoch_closed`). Evidence is stored before it is acknowledged; if it cannot be stored it is refused (`store`).

### Epoch commitment

Epochs close in order and once, when the chain's clock passes the epoch's end. The commitment of a closed epoch is

`Commitment = network (4) || epoch (4) || count (4) || requests (8) || work (8) || inputTokens (8) || outputTokens (8) || computeMs (8) || paidMicroUSD (8) || root (32) || prev (32)`

and its digest is `sha256("hanzo/poai/commitment/v2" || 0x00 || Commitment)`. `root` is the Merkle root, under sorted-pair sha256, of the leaves `sha256("hanzo/receipt/leaf/v2" || claimId || computeBody || usageBody)` of every verified claim. `prev` is the digest of the previous commitment, zero for the first. A commitment is durable before any record of its epoch is settled. Anyone holding the signed statements recomputes every digest; changing one claim changes its epoch's digest and every digest after it. A claim's inclusion is proved by its Merkle path.

### Settlement

Settlement submits the HIP-1479 record to the chain's PoAI precompile. It is idempotent: before any send, and after any failed send, the settler asks the chain whether the claim is spent (`claimed`) and records a spent claim as settled instead of sending it. A replayed or repeated transaction therefore changes nothing, and a settler that lost its own records cannot mint twice, because the precompile's spent set is the memory of record.

Off mainnet, a pinned attester set stands in for the A-chain and says so. Mainnet settlement is the A-chain's only; an attestor refuses to run for network 36963.

### Audit

An audit reads stored evidence, commitments and settlements, shares no memory with the service, and re-derives everything: every statement is re-verified, duplicates and replays are looked for, each commitment is recomputed and its chain checked, and each settlement is matched to a verified claim in a committed epoch and to the payout the rules give it. With a chain endpoint it also confirms each settled claim is spent on chain.

### Storage and observation

Evidence, commitments and settlements are kept in Datastore tables `poai_receipt`, `poai_epoch` and `poai_mint` (ReplacingMergeTree, keyed by network, epoch and claim, so a repeated write leaves one row). Acceptances, refusals by reason, settlements and queue depths are exported as `hanzo_poai_*` metrics for [HIP-1240](./hip-1240-o11y-the-observability-plane.md).

## Security Considerations

Compute without payment and payment without compute both fail verification, so neither party alone can mint. The usage issuer key is the weakest link: whoever holds it can state any payment for a registered operator. It is held in KMS, pinned by the verifier, and rotated by changing the pin. A registered operator colluding with the issuer can still claim work that was not done; the defence is the fee rule (the work was paid for, burning real fees) and the per-request ceiling, not the receipt. The per-epoch commitment is tamper-evident, not tamper-proof: it is anchored by being published and re-derivable, and an on-chain anchor of the commitment digest is not specified here.

## Copyright

Copyright and related rights waived via CC0.
