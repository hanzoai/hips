#!/usr/bin/env python3
"""Validate (and optionally regenerate) the HIP-1484 / LP-0180 / ZIP-0821
nine-environment supplemental fixtures and multi-client test vectors.

Requires jsonschema with Draft 2020-12 support. No client is executed here.

Usage:
    python3 scripts/validate-multi-client-schemas.py             # strict check
    python3 scripts/validate-multi-client-schemas.py --generate  # write JSONs then check
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import struct
import sys
from typing import Any

REPO = pathlib.Path(__file__).resolve().parent.parent
SCHEMAS = REPO / "schemas"
NETWORKS_SCHEMA = SCHEMAS / "genesis-networks.schema.json"
NETWORKS_DATA = SCHEMAS / "genesis-networks.json"
VECTORS_SCHEMA = SCHEMAS / "multi-client-vectors.schema.json"
VECTORS_DATA = SCHEMAS / "multi-client-vectors.json"


def sha3_256(data: bytes) -> bytes:
    return hashlib.sha3_256(data).digest()


def h(data: bytes) -> str:
    return "0x" + data.hex()


def from_hex(s: str) -> bytes:
    assert s.startswith("0x"), f"missing 0x prefix: {s}"
    return bytes.fromhex(s[2:])


# Fixture sources only. Compare against reviewed LP-0045 bindings independently.
# - luxfi/genesis (configs/{mainnet,testnet,devnet}/{network,cchain}.json)
# - hanzoai/node (chain/genesis/{mainnet,testnet,devnet}.json)
# - zooai/universe (configs/genesis/{mainnet,testnet,devnet}/genesis.json)
CANONICAL_NETWORK_SPECS: list[dict[str, Any]] = [
    {
        "id": "lux-mainnet",
        "family": "lux",
        "environment": "mainnet",
        "topology": "primary-l0",
        "primaryNetworkId": 1,
        "logicalNetworkId": 1,
        "evmChainId": 96369,
        "nativeToken": "LUX",
        "securityProfile": {"id": 1, "name": "LUX_STRICT_PQ"},
        "certProfile": "aurora",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9630, "p2pStaking": 9631, "zapControl": 9632, "metrics": 9633},
        "genesis": {
            "sourceRepo": "luxfi/genesis",
            "artifactPath": "configs/mainnet/cchain.json",
            "primaryNetworkArtifactPath": "configs/mainnet/network.json",
            "primaryNetworkSha256": "0xf58fd1424440edf083871af50ca7df54d9dbbcc11d138f69977e25ce99594cf4",
            "primaryNetworkSha3_256": "0xb319735171bf99e9a406c552da5516f96093ee4e1e7f30826c35ac9b9f52fd84",
            "sha256": "0xb7c239daf72f62cf6b0d50f5fda2e056a91ec3309a35fb5e3f3cc62b89b94f28",
            "sha3_256": "0xf13c90847997939106edac92c80981b1f4ce1e93f22025828c001f09b8b49bdf",
        },
        "publicRpcUrl": "https://api.lux.network/v1/bc/C/rpc",
        "authoritativeSpecs": ["LP-0110", "LP-0117", "LP-0130", "LP-0180", "HIP-1484"],
    },
    {
        "id": "lux-testnet",
        "family": "lux",
        "environment": "testnet",
        "topology": "primary-l0",
        "primaryNetworkId": 2,
        "logicalNetworkId": 2,
        "evmChainId": 96368,
        "nativeToken": "LUX",
        "securityProfile": {"id": 1, "name": "LUX_STRICT_PQ"},
        "certProfile": "aurora",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9640, "p2pStaking": 9641, "zapControl": 9642, "metrics": 9643},
        "genesis": {
            "sourceRepo": "luxfi/genesis",
            "artifactPath": "configs/testnet/cchain.json",
            "primaryNetworkArtifactPath": "configs/testnet/network.json",
            "primaryNetworkSha256": "0xc5322400e49acce0aff316b87649dc2666e3bf590530623c3f6b1d17e7cc78a8",
            "primaryNetworkSha3_256": "0x70a9b2fbfe2916400c05a73f6b025c0cca310100a57d4b3326f0fb2a747d63c4",
            "sha256": "0x5354b763a09a18dad685520837ddb5c65c9d7f37415565250a0b768da9607af8",
            "sha3_256": "0x63fdeddb64f32bb3425c49625a457f328b1e9c8e52c9905a7e3c81f6d9601a8e",
        },
        "publicRpcUrl": "https://api.lux-test.network/v1/bc/C/rpc",
        "authoritativeSpecs": ["LP-0110", "LP-0117", "LP-0130", "LP-0180", "HIP-1484"],
    },
    {
        "id": "lux-devnet",
        "family": "lux",
        "environment": "devnet",
        "topology": "primary-l0",
        "primaryNetworkId": 3,
        "logicalNetworkId": 3,
        "evmChainId": 96367,
        "nativeToken": "LUX",
        "securityProfile": {"id": 1, "name": "LUX_STRICT_PQ"},
        "certProfile": "pulsar",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9650, "p2pStaking": 9651, "zapControl": 9652, "metrics": 9653},
        "genesis": {
            "sourceRepo": "luxfi/genesis",
            "artifactPath": "configs/devnet/cchain.json",
            "primaryNetworkArtifactPath": "configs/devnet/network.json",
            "primaryNetworkSha256": "0x9cc9e8e203221352f6063a031ec325ba3fbe387028dfc88633f6f2deab04f943",
            "primaryNetworkSha3_256": "0x13daeac29e9a791cd60461b00c3cc80cd999f38f14b5b3eb8b610fe026d5efbc",
            "sha256": "0xe3ee496f653323506dde6428b9dd1b3bbb5f216fe0543b61430f85d0a96062d4",
            "sha3_256": "0xd7399195c11e24acb38851da887ad173ffdec24394810ddc8420018794b11e0e",
        },
        "publicRpcUrl": "https://api.lux-dev.network/v1/bc/C/rpc",
        "authoritativeSpecs": ["LP-0110", "LP-0117", "LP-0130", "LP-0180", "HIP-1484"],
    },
    {
        "id": "hanzo-mainnet",
        "family": "hanzo",
        "environment": "mainnet",
        "topology": "sovereign-l1",
        "primaryNetworkId": 1,
        "logicalNetworkId": 36963,
        "evmChainId": 36963,
        "nativeToken": "AI",
        "securityProfile": {"id": 2, "name": "HANZO_STRICT_PQ"},
        "certProfile": "aurora",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9730, "p2pStaking": 9731, "zapControl": 9732, "metrics": 9733},
        "genesis": {
            "sourceRepo": "hanzoai/node",
            "artifactPath": "chain/genesis/mainnet.json",
            "sha256": "0xe36ff09a2d1805f183ab6e059b1a19e31eef2c13d96307edabb8a51147d4c826",
            "sha3_256": "0x430a7c57389335dd9a2aea6e41c8734714e57141a820c736780f694e9fec6f1c",
        },
        "publicRpcUrl": "https://api.hanzo.network/v1/bc/hanzo/rpc",
        "authoritativeSpecs": ["HIP-0001", "HIP-0020", "HIP-0024", "HIP-1479", "HIP-1484", "LP-0180"],
    },
    {
        "id": "hanzo-testnet",
        "family": "hanzo",
        "environment": "testnet",
        "topology": "sovereign-l1",
        "primaryNetworkId": 2,
        "logicalNetworkId": 36962,
        "evmChainId": 36962,
        "nativeToken": "AI",
        "securityProfile": {"id": 2, "name": "HANZO_STRICT_PQ"},
        "certProfile": "aurora",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9740, "p2pStaking": 9741, "zapControl": 9742, "metrics": 9743},
        "genesis": {
            "sourceRepo": "hanzoai/node",
            "artifactPath": "chain/genesis/testnet.json",
            "sha256": "0x9d8dd7a16edcc896251c135f4dcab248f7041389e1a8e8e818a434a77b682cfa",
            "sha3_256": "0x039e2f91f10367aa6a91883face5901ed1fe60273a70bd0b1931c8205187701e",
        },
        "publicRpcUrl": "https://testnet.hanzo.network/v1/bc/hanzotest/rpc",
        "authoritativeSpecs": ["HIP-0001", "HIP-0020", "HIP-0024", "HIP-1479", "HIP-1484", "LP-0180"],
    },
    {
        "id": "hanzo-devnet",
        "family": "hanzo",
        "environment": "devnet",
        "topology": "sovereign-l1",
        "primaryNetworkId": 3,
        "logicalNetworkId": 36964,
        "evmChainId": 36964,
        "nativeToken": "AI",
        "securityProfile": {"id": 2, "name": "HANZO_STRICT_PQ"},
        "certProfile": "pulsar",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9750, "p2pStaking": 9751, "zapControl": 9752, "metrics": 9753},
        "genesis": {
            "sourceRepo": "hanzoai/node",
            "artifactPath": "chain/genesis/devnet.json",
            "sha256": "0x46f94d035fd235d62f636b929700fa2812c352087285e39f4c7a311f31f83ae0",
            "sha3_256": "0xee089dd4da82cb7a799516a1112f3f93d26f90ac96f34a885c05fe95c0f5e297",
        },
        "publicRpcUrl": "https://devnet.hanzo.network/v1/bc/hanzodev/rpc",
        "authoritativeSpecs": ["HIP-0001", "HIP-0020", "HIP-0024", "HIP-1479", "HIP-1484", "LP-0180"],
    },
    {
        "id": "zoo-mainnet",
        "family": "zoo",
        "environment": "mainnet",
        "topology": "anchored-l2",
        "primaryNetworkId": 1,
        "logicalNetworkId": 200200,
        "evmChainId": 200200,
        "nativeToken": "ZOO",
        "securityProfile": {"id": 4, "name": "ZOO_STRICT_PQ"},
        "certProfile": "aurora",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9830, "p2pStaking": 9831, "zapControl": 9832, "metrics": 9833},
        "genesis": {
            "sourceRepo": "zooai/universe",
            "artifactPath": "configs/genesis/mainnet/genesis.json",
            "sha256": "0x320c10d1388307bd4b9b146a8a6d6b1f9be89e8510e6e9c17af4d110a0185f8a",
            "sha3_256": "0xda437997057a3116f0a5e685ba5d58af58329de47357d930e114f0fb478d9f09",
        },
        "publicRpcUrl": "https://api.zoo.network/v1/bc/zoo/rpc",
        "authoritativeSpecs": ["ZIP-0015", "ZIP-0804", "ZIP-0820", "ZIP-0821", "HIP-1484", "LP-0180"],
    },
    {
        "id": "zoo-testnet",
        "family": "zoo",
        "environment": "testnet",
        "topology": "anchored-l2",
        "primaryNetworkId": 2,
        "logicalNetworkId": 200201,
        "evmChainId": 200201,
        "nativeToken": "ZOO",
        "securityProfile": {"id": 4, "name": "ZOO_STRICT_PQ"},
        "certProfile": "aurora",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9840, "p2pStaking": 9841, "zapControl": 9842, "metrics": 9843},
        "genesis": {
            "sourceRepo": "zooai/universe",
            "artifactPath": "configs/genesis/testnet/genesis.json",
            "sha256": "0x7ca40982549f82522e016137808098aa9cb3a840c0c2df146989111632e410de",
            "sha3_256": "0x183ea0332bb4eb8534dc17363eb394b0173e2b90d107b449e5bc9cc916fdb5b1",
        },
        "publicRpcUrl": "https://testnet.zoo.network/v1/bc/zootest/rpc",
        "authoritativeSpecs": ["ZIP-0015", "ZIP-0804", "ZIP-0820", "ZIP-0821", "HIP-1484", "LP-0180"],
    },
    {
        "id": "zoo-devnet",
        "family": "zoo",
        "environment": "devnet",
        "topology": "anchored-l2",
        "primaryNetworkId": 3,
        "logicalNetworkId": 200202,
        "evmChainId": 200202,
        "nativeToken": "ZOO",
        "securityProfile": {"id": 4, "name": "ZOO_STRICT_PQ"},
        "certProfile": "pulsar",
        "consensusEngine": "quasar",
        "ports": {"httpRpc": 9850, "p2pStaking": 9851, "zapControl": 9852, "metrics": 9853},
        "genesis": {
            "sourceRepo": "zooai/universe",
            "artifactPath": "configs/genesis/devnet/genesis.json",
            "sha256": "0x30d46c0f69ef116ab32ddc13155b7373995bf8ffaf380f00a826d7a668cfdf34",
            "sha3_256": "0x9713b5659000643c4cfcf42bf6db5b10d0de5820418726fb68c541975ef7368f",
        },
        "publicRpcUrl": "https://devnet.zoo.network/v1/bc/zoodev/rpc",
        "authoritativeSpecs": ["ZIP-0015", "ZIP-0804", "ZIP-0820", "ZIP-0821", "HIP-1484", "LP-0180"],
    },
]


def derive_chain_id_digest(family: str, env: str, evm_chain_id: int, genesis_sha3: bytes) -> bytes:
    preimage = (
        b"hanzo/chain-id/v1\x00"
        + family.encode("ascii")
        + b"\x00"
        + env.encode("ascii")
        + b"\x00"
        + struct.pack(">Q", evm_chain_id)
        + genesis_sha3
    )
    return sha3_256(preimage)


def derive_domain_preimages(spec: dict[str, Any]) -> dict[str, tuple[bytes, bytes]]:
    fam = spec["family"].encode("ascii")
    env = spec["environment"].encode("ascii")
    p_id = spec["primaryNetworkId"]
    l_id = spec["logicalNetworkId"]
    c_id = spec["evmChainId"]
    g_sha3 = from_hex(spec["genesis"]["sha3_256"])

    p_genesis = (
        b"hanzo/genesis/bind/v1\x00"
        + fam + b"\x00" + env + b"\x00"
        + struct.pack(">IQQ", p_id, l_id, c_id)
        + g_sha3
    )
    p_p2p = (
        b"hanzo/p2p/handshake/v1\x00"
        + fam + b"\x00" + env + b"\x00"
        + struct.pack(">IQ", p_id, l_id)
        + g_sha3
    )
    p_warp = (
        b"lux/warp/v2\x00"
        + struct.pack(">IQQ", p_id, l_id, c_id)
        + g_sha3
    )
    p_poai = (
        b"lux/poai/record/v2\x00"
        + struct.pack(">Q", c_id)
        + g_sha3
    )
    p_migrate = (
        b"hanzo/validator/migrate/v1\x00"
        + fam + b"\x00" + env + b"\x00"
        + struct.pack(">Q", l_id)
        + g_sha3
    )
    p_snapshot = (
        b"hanzo/snapshot/v1\x00"
        + fam + b"\x00" + env + b"\x00"
        + struct.pack(">Q", c_id)
        + g_sha3
    )
    p_vmabi = (
        b"hanzo/vm-abi/v1\x00"
        + fam + b"\x00" + env + b"\x00"
        + struct.pack(">Q", c_id)
        + g_sha3
    )
    return {
        "genesisBinding": (p_genesis, sha3_256(p_genesis)),
        "p2pHandshake": (p_p2p, sha3_256(p_p2p)),
        "warpMessage": (p_warp, sha3_256(p_warp)),
        "poaiRecordBinding": (p_poai, sha3_256(p_poai)),
        "validatorMigration": (p_migrate, sha3_256(p_migrate)),
        "snapshotManifest": (p_snapshot, sha3_256(p_snapshot)),
        "vmAbiEnvelope": (p_vmabi, sha3_256(p_vmabi)),
    }


def build_networks_registry() -> dict[str, Any]:
    entries = []
    for spec in CANONICAL_NETWORK_SPECS:
        g_sha3 = from_hex(spec["genesis"]["sha3_256"])
        chain_digest = derive_chain_id_digest(
            spec["family"], spec["environment"], spec["evmChainId"], g_sha3
        )
        domains = derive_domain_preimages(spec)
        entry = {
            "id": spec["id"],
            "family": spec["family"],
            "environment": spec["environment"],
            "topology": spec["topology"],
            "primaryNetworkId": spec["primaryNetworkId"],
            "logicalNetworkId": spec["logicalNetworkId"],
            "evmChainId": spec["evmChainId"],
            "caip2": f"eip155:{spec['evmChainId']}",
            "nativeToken": spec["nativeToken"],
            "securityProfile": spec["securityProfile"],
            "certProfile": spec["certProfile"],
            "consensusEngine": spec["consensusEngine"],
            "ports": spec["ports"],
            "storageNamespace": f"{spec['family']}/{spec['environment']}",
            "genesis": spec["genesis"],
            "chainIdDigest": h(chain_digest),
            "domainSeparators": {
                "consensusVoteTag": "LUX/chain/vote/v2",
                "genesisBinding": h(domains["genesisBinding"][1]),
                "p2pHandshake": h(domains["p2pHandshake"][1]),
                "warpMessage": h(domains["warpMessage"][1]),
                "poaiClaimTag": "lux/poai/claim/v1",
                "poaiRecordBinding": h(domains["poaiRecordBinding"][1]),
                "validatorMigration": h(domains["validatorMigration"][1]),
                "snapshotManifest": h(domains["snapshotManifest"][1]),
                "vmAbiEnvelope": h(domains["vmAbiEnvelope"][1]),
            },
            "publicRpcUrl": spec["publicRpcUrl"],
            "authoritativeSpecs": spec["authoritativeSpecs"],
        }
        entries.append(entry)

    return {
        "schemaVersion": "1.0.0",
        "spec": {"hip": "HIP-1484", "lp": "LP-0180", "zip": "ZIP-0821"},
        "families": ["lux", "hanzo", "zoo"],
        "environments": ["mainnet", "testnet", "devnet"],
        "networks": entries,
    }


def build_vectors(registry: dict[str, Any]) -> dict[str, Any]:
    by_id = {n["id"]: n for n in registry["networks"]}

    # 1. Domain separation vectors across all 9 environments
    domain_vectors = []
    for spec in CANONICAL_NETWORK_SPECS:
        d = derive_domain_preimages(spec)
        domain_vectors.append({
            "networkIdKey": spec["id"],
            "family": spec["family"],
            "environment": spec["environment"],
            "primaryNetworkId": spec["primaryNetworkId"],
            "logicalNetworkId": spec["logicalNetworkId"],
            "evmChainId": spec["evmChainId"],
            "genesisSha3_256": spec["genesis"]["sha3_256"],
            "genesisBindingPreimageHex": h(d["genesisBinding"][0]),
            "genesisBindingDigest": h(d["genesisBinding"][1]),
            "p2pHandshakePreimageHex": h(d["p2pHandshake"][0]),
            "p2pHandshakeDigest": h(d["p2pHandshake"][1]),
            "warpMessagePreimageHex": h(d["warpMessage"][0]),
            "warpMessageDigest": h(d["warpMessage"][1]),
            "poaiRecordPreimageHex": h(d["poaiRecordBinding"][0]),
            "poaiRecordBindingDigest": h(d["poaiRecordBinding"][1]),
            "validatorMigrationPreimageHex": h(d["validatorMigration"][0]),
            "validatorMigrationDigest": h(d["validatorMigration"][1]),
        })

    # 2. Cross-domain replay rejection vectors
    replay_vectors = [
        {
            "id": "replay-lux-testnet-to-lux-mainnet-vote",
            "sourceNetwork": "lux-testnet",
            "targetNetwork": "lux-mainnet",
            "surface": "consensus-vote",
            "expectedError": "ERR_CHAIN_ID_MISMATCH",
            "reason": "LP-0117 LUX/chain/vote/v2 binds 32-byte chainIdDigest derived from environment and genesisSha3_256; lux-testnet votes MUST fail signature verification on lux-mainnet.",
        },
        {
            "id": "replay-hanzo-mainnet-to-lux-mainnet-p2p",
            "sourceNetwork": "hanzo-mainnet",
            "targetNetwork": "lux-mainnet",
            "surface": "p2p-handshake",
            "expectedError": "ERR_NETWORK_DOMAIN_MISMATCH",
            "reason": "Peers presenting logicalNetworkId=36963 and hanzo-mainnet p2pHandshake digest MUST be disconnected immediately by lux-mainnet listeners.",
        },
        {
            "id": "replay-hanzo-mainnet-to-zoo-mainnet-poai",
            "sourceNetwork": "hanzo-mainnet",
            "targetNetwork": "zoo-mainnet",
            "surface": "poai-record",
            "expectedError": "ERR_DEST_CHAIN_MISMATCH",
            "reason": "HIP-1479 lux/poai/record/v2 binds destChain=36963 inside the signed attestation; presenting the record on zoo-mainnet (200200) MUST revert.",
        },
        {
            "id": "replay-zoo-devnet-to-zoo-mainnet-migration",
            "sourceNetwork": "zoo-devnet",
            "targetNetwork": "zoo-mainnet",
            "surface": "validator-migration",
            "expectedError": "ERR_MIGRATION_DOMAIN_MISMATCH",
            "reason": "Validator migration leases bind validatorMigrationDigest per (family, environment, logicalNetworkId, genesisSha3_256).",
        },
        {
            "id": "replay-lux-devnet-to-hanzo-devnet-warp",
            "sourceNetwork": "lux-devnet",
            "targetNetwork": "hanzo-devnet",
            "surface": "warp-message",
            "expectedError": "ERR_WARP_SOURCE_DOMAIN_INVALID",
            "reason": "Warp domain separator binds primaryNetworkId, logicalNetworkId, evmChainId, and genesisSha3_256 so cross-family devnet messages cannot collide.",
        },
    ]

    # 3. Network ID + EVM chain ID binary & ZAP frame encoding vectors (28 bytes)
    # ZAP frame layout (big-endian):
    #   magic (4 bytes: 0x5A415031 "ZAP1")
    #   version (2 bytes: 0x0001)
    #   flags (2 bytes: 0x0000)
    #   primaryNetworkId (4 bytes: u32be)
    #   logicalNetworkId (8 bytes: u64be)
    #   evmChainId (8 bytes: u64be)
    encoding_vectors = []
    for spec in CANONICAL_NETWORK_SPECS:
        be_tuple = struct.pack(
            ">IQQ",
            spec["primaryNetworkId"],
            spec["logicalNetworkId"],
            spec["evmChainId"],
        )
        zap_frame = struct.pack(
            ">4sHHIQQ",
            b"ZAP1",
            1,
            0,
            spec["primaryNetworkId"],
            spec["logicalNetworkId"],
            spec["evmChainId"],
        )
        encoding_vectors.append({
            "networkIdKey": spec["id"],
            "primaryNetworkId": spec["primaryNetworkId"],
            "logicalNetworkId": spec["logicalNetworkId"],
            "evmChainId": spec["evmChainId"],
            "bigEndianTupleHex": h(be_tuple),
            "zapFrameHex": h(zap_frame),
            "zapFrameSha3_256": h(sha3_256(zap_frame)),
        })

    # 4. LP-0117 LUX/chain/vote/v2 finality vote vectors (exact 226-byte layout)
    # 18 (tag+\0) + 2 (version) + 1 (qc_type) + 32 (chain_id) + 8 (height) + 4 (round)
    # + 32 (canonical_block_id) + 32 (parent_canonical_id) + 32 (execution_state_root)
    # + 32 (payload_root) + 32 (validator_set_root) + 1 (accept) = 226 bytes
    finality_vectors = []
    for net_key, height, rnd in [
        ("lux-mainnet", 1000000, 0),
        ("hanzo-mainnet", 500000, 1),
        ("zoo-mainnet", 250000, 0),
    ]:
        net = by_id[net_key]
        cid_bytes = from_hex(net["chainIdDigest"])
        canon_blk = sha3_256(f"vector/block/{net_key}/{height}".encode("ascii"))
        parent_blk = sha3_256(f"vector/block/{net_key}/{height - 1}".encode("ascii"))
        state_root = sha3_256(f"vector/state/{net_key}/{height}".encode("ascii"))
        payload_root = sha3_256(f"vector/payload/{net_key}/{height}".encode("ascii"))
        valset_root = sha3_256(f"vector/valset/{net_key}/epoch-1".encode("ascii"))
        preimage = (
            b"LUX/chain/vote/v2\x00"
            + struct.pack(">HB", 2, 1)
            + cid_bytes
            + struct.pack(">QI", height, rnd)
            + canon_blk
            + parent_blk
            + state_root
            + payload_root
            + valset_root
            + struct.pack(">B", 1)
        )
        assert len(preimage) == 226
        finality_vectors.append({
            "networkIdKey": net_key,
            "domainTagAscii": "LUX/chain/vote/v2",
            "version": 2,
            "qcType": 1,
            "chainIdDigest": h(cid_bytes),
            "height": height,
            "round": rnd,
            "canonicalBlockId": h(canon_blk),
            "parentCanonicalId": h(parent_blk),
            "executionStateRoot": h(state_root),
            "payloadRoot": h(payload_root),
            "validatorSetRoot": h(valset_root),
            "accept": 1,
            "signedPreimageByteLength": 226,
            "signedPreimageHex": h(preimage),
            "signedPreimageSha3_256": h(sha3_256(preimage)),
        })

    # 5. hanzo_vm_abi_v1 C ABI framing vectors (24-byte fixed header + payload)
    # Header (24 bytes big-endian):
    #   magic (4 bytes: 0x48564D31 "HVM1")
    #   abi_version (2 bytes: 1)
    #   opcode (2 bytes: 1=INIT, 2=VERIFY_BLOCK, 3=BUILD_BLOCK, 4=STATE_ROOT, 5=SNAPSHOT_EXPORT, 6=SNAPSHOT_IMPORT, 7=SHUTDOWN)
    #   flags (4 bytes)
    #   evm_chain_id (8 bytes)
    #   payload_len (4 bytes)
    vm_abi_cases = [
        ("init-lux-mainnet", 1, 0, "lux-mainnet", from_hex(by_id["lux-mainnet"]["domainSeparators"]["vmAbiEnvelope"]), 0),
        ("verify-block-hanzo-mainnet", 2, 1, "hanzo-mainnet", from_hex(finality_vectors[1]["canonicalBlockId"]), 0),
        ("state-root-zoo-mainnet", 4, 0, "zoo-mainnet", b"", 0),
        ("reject-wrong-flags-non-deterministic", 2, 0x80000000, "lux-devnet", b"\xde\xad\xbe\xef", 16),
    ]
    vm_abi_vectors = []
    for name, opcode, flags, net_key, payload, expected_status in vm_abi_cases:
        evm_cid = by_id[net_key]["evmChainId"]
        header = struct.pack(">4sHHIQI", b"HVM1", 1, opcode, flags, evm_cid, len(payload))
        assert len(header) == 24
        envelope = header + payload
        vm_abi_vectors.append({
            "name": name,
            "magic": "0x48564d31",
            "abiVersion": 1,
            "opcode": opcode,
            "flags": flags,
            "networkIdKey": net_key,
            "payloadHex": h(payload),
            "headerHex": h(header),
            "envelopeHex": h(envelope),
            "envelopeSha3_256": h(sha3_256(envelope)),
            "expectedStatusCode": expected_status,
        })

    # 6. Deterministic WASM VM module manifest vector
    wasm_exports = [
        "memory",
        "hanzo_vm_alloc",
        "hanzo_vm_free",
        "hanzo_vm_init",
        "hanzo_vm_verify_block",
        "hanzo_vm_build_block",
        "hanzo_vm_state_root",
        "hanzo_vm_snapshot_export",
        "hanzo_vm_snapshot_import",
    ]
    wasm_forbidden = [
        "threads",
        "shared-memory",
        "relaxed-simd",
        "wasi_clock_time_get",
        "wasi_random_get",
        "wasi_fd_read",
        "wasi_sock_recv",
        "unsealed-nan-float-ops",
    ]
    sample_wasm_digest = sha3_256(b"\x00asm\x01\x00\x00\x00hanzo_vm_wasm_v1_reference")
    max_fuel = 50_000_000
    wasm_manifest_preimage = (
        b"hanzo/vm-wasm-manifest/v1\x00"
        + struct.pack(">Q", max_fuel)
        + sample_wasm_digest
        + b"\x00".join(e.encode("ascii") for e in wasm_exports)
    )
    wasm_manifest_vector = {
        "interfaceVersion": "hanzo_vm_wasm_v1",
        "wasmSpec": "WebAssembly Core 2.0 Deterministic Subset",
        "requiredImportsModule": "hanzo_vm_host_v1",
        "requiredExports": wasm_exports,
        "forbiddenFeatures": wasm_forbidden,
        "maxFuelPerBlock": max_fuel,
        "sampleModuleDigest": h(sample_wasm_digest),
        "manifestPreimageHex": h(wasm_manifest_preimage),
        "manifestSha3_256": h(sha3_256(wasm_manifest_preimage)),
    }

    # 7. Cross-client snapshot parity vectors
    # Portable snapshot header (132 bytes big-endian):
    #   magic (5 bytes: b"SNAP1")
    #   formatVersion (1 byte: 1)
    #   reserved (2 bytes: 0)
    #   evmChainId (8 bytes)
    #   blockHeight (8 bytes)
    #   canonicalBlockId (32 bytes)
    #   executionStateRoot (32 bytes)
    #   chunkCount (4 bytes)
    #   chunkMerkleRoot (32 bytes)
    #   totalBytes (8 bytes)
    snapshot_vectors = []
    for idx, (net_key, src_rt, tgt_rts, height, chunks, total_bytes) in enumerate([
        ("lux-mainnet", "go", ["rust", "cpp"], 1000000, 64, 134_217_728),
        ("hanzo-mainnet", "rust", ["go", "cpp"], 500000, 32, 67_108_864),
        ("zoo-mainnet", "cpp", ["go", "rust"], 250000, 16, 33_554_432),
    ]):
        net = by_id[net_key]
        fv = finality_vectors[idx]
        canon_blk = from_hex(fv["canonicalBlockId"])
        state_root = from_hex(fv["executionStateRoot"])
        chunk_root = sha3_256(f"vector/snapshot-chunks/{net_key}/{height}/{chunks}".encode("ascii"))
        header = (
            struct.pack(">5sBHQQ", b"SNAP1", 1, 0, net["evmChainId"], height)
            + canon_blk
            + state_root
            + struct.pack(">I", chunks)
            + chunk_root
            + struct.pack(">Q", total_bytes)
        )
        assert len(header) == 132
        snapshot_vectors.append({
            "networkIdKey": net_key,
            "sourceRuntime": src_rt,
            "targetRuntimes": tgt_rts,
            "magic": "SNAP1",
            "formatVersion": 1,
            "evmChainId": net["evmChainId"],
            "blockHeight": height,
            "canonicalBlockId": h(canon_blk),
            "executionStateRoot": h(state_root),
            "chunkCount": chunks,
            "chunkMerkleRoot": h(chunk_root),
            "totalBytes": total_bytes,
            "headerHex": h(header),
            "headerSha3_256": h(sha3_256(header)),
        })

    # 8. Anti-equivocation validator migration vectors
    # Handoff preimage:
    #   validatorMigrationDigest (32 bytes)
    #   validatorNodeId (20 bytes)
    #   previousFencingEpoch (8 bytes)
    #   newFencingEpoch (8 bytes)
    #   lastSignedHeight (8 bytes)
    #   lastSignedRound (4 bytes)
    #   lastSignedBlockId (32 bytes)
    #   sourceRuntime (ascii) || 0x00 || targetRuntime (ascii)
    valid_handoffs = []
    for hid, net_key, src_rt, tgt_rt, prev_ep, new_ep, height, rnd in [
        ("migrate-lux-mainnet-go-to-rust", "lux-mainnet", "go", "rust", 41, 42, 1000000, 0),
        ("migrate-hanzo-mainnet-rust-to-cpp", "hanzo-mainnet", "rust", "cpp", 11, 12, 500000, 1),
        ("migrate-zoo-testnet-cpp-to-go", "zoo-testnet", "cpp", "go", 7, 8, 120000, 0),
    ]:
        net = by_id[net_key]
        dom = from_hex(net["domainSeparators"]["validatorMigration"])
        node_id = sha3_256(f"vector/validator/{hid}".encode("ascii"))[:20]
        last_blk = sha3_256(f"vector/block/{net_key}/{height}".encode("ascii"))
        preimage = (
            dom
            + node_id
            + struct.pack(">QQQI", prev_ep, new_ep, height, rnd)
            + last_blk
            + src_rt.encode("ascii") + b"\x00" + tgt_rt.encode("ascii")
        )
        valid_handoffs.append({
            "id": hid,
            "networkIdKey": net_key,
            "sourceRuntime": src_rt,
            "targetRuntime": tgt_rt,
            "validatorNodeIdHex": h(node_id),
            "previousFencingEpoch": prev_ep,
            "newFencingEpoch": new_ep,
            "lastSignedHeight": height,
            "lastSignedRound": rnd,
            "lastSignedBlockId": h(last_blk),
            "handoffPreimageHex": h(preimage),
            "handoffSha3_256": h(sha3_256(preimage)),
        })

    rejected_equivocations = [
        {
            "id": "reject-same-height-same-round-conflicting-block",
            "networkIdKey": "lux-mainnet",
            "hwmHeight": 1000000,
            "hwmRound": 0,
            "hwmFencingEpoch": 42,
            "attemptedHeight": 1000000,
            "attemptedRound": 0,
            "attemptedFencingEpoch": 42,
            "expectedRejectionCode": "ERR_DOUBLE_SIGN_HWM_VIOLATION",
            "reason": "Durable WAL high-water mark forbids signing a second vote at (height, round) <= (hwmHeight, hwmRound) for any distinct canonical_block_id.",
        },
        {
            "id": "reject-stale-fencing-epoch-from-old-runtime",
            "networkIdKey": "hanzo-mainnet",
            "hwmHeight": 500000,
            "hwmRound": 1,
            "hwmFencingEpoch": 12,
            "attemptedHeight": 500001,
            "attemptedRound": 0,
            "attemptedFencingEpoch": 11,
            "expectedRejectionCode": "ERR_STALE_FENCING_EPOCH",
            "reason": "Old runtime holding previous fencingEpoch=11 MUST be fenced out once epoch 12 lease is durably committed per HIP-1482.",
        },
        {
            "id": "reject-height-regression-after-snapshot-restore",
            "networkIdKey": "zoo-mainnet",
            "hwmHeight": 250000,
            "hwmRound": 0,
            "hwmFencingEpoch": 8,
            "attemptedHeight": 249999,
            "attemptedRound": 2,
            "attemptedFencingEpoch": 8,
            "expectedRejectionCode": "ERR_HEIGHT_REGRESSION_BLOCKED",
            "reason": "Target runtime restored from snapshot MUST inherit the exported high-water mark and refuse any vote at height < hwmHeight.",
        },
    ]

    # 9. Mixed-client consensus quorum topologies
    quorum_topologies = [
        {
            "profile": "mixed-bft-4",
            "validators": 4,
            "quorum": 3,
            "byzantineFaultTolerance": 1,
            "runtimeComposition": {"go": 2, "rust": 1, "cpp": 1},
            "requiredFaultDrills": [
                "kill-1-rust-validator-and-verify-quasar-finality-continues",
                "partition-1-cpp-validator-heal-and-verify-state-root-convergence",
                "rolling-upgrade-go-to-rust-with-zero-double-signing",
                "cross-client-snapshot-export-go-restore-rust-and-cpp",
            ],
        },
        {
            "profile": "mixed-bft-7",
            "validators": 7,
            "quorum": 5,
            "byzantineFaultTolerance": 2,
            "runtimeComposition": {"go": 3, "rust": 2, "cpp": 2},
            "requiredFaultDrills": [
                "kill-2-heterogeneous-validators-rust-and-cpp-verify-finality",
                "network-split-5-vs-2-verify-minority-stalls-and-reconverges-without-fork",
                "simultaneous-two-validator-runtime-migration-go-to-cpp-and-cpp-to-rust",
                "epoch-boundary-validator-set-rotation-under-aurora-pq-certs",
            ],
        },
    ]

    # 10. 27-cell conformance matrix ({go, rust, cpp} x {lux, hanzo, zoo} x {mainnet, testnet, devnet})
    # The same binary targets all nine environments. Keep the tuple order and
    # cell IDs stable. Mixed quorum and migration belong to the integration run.
    daemon_map = {"go": "luxd", "rust": "hanzod", "cpp": "zood"}
    required_gates = [
        "genesis-digest-and-block0-state-root",
        "domain-separation-and-cross-network-replay-rejection",
        "deterministic-execution-and-lp0117-vote-parity",
        "vm-abi-v1-and-wasm-determinism-suite",
        "cross-client-snapshot-export-import-parity",
    ]
    cells = []
    idx = 0
    for runtime in ("go", "rust", "cpp"):
        for family in ("lux", "hanzo", "zoo"):
            for env in ("mainnet", "testnet", "devnet"):
                idx += 1
                net_key = f"{family}-{env}"
                daemon = daemon_map[runtime]
                cells.append({
                    "cellId": f"cell-{idx:02d}",
                    "runtime": runtime,
                    "daemonBinary": daemon,
                    "family": family,
                    "environment": env,
                    "networkIdKey": net_key,
                    "evmChainId": by_id[net_key]["evmChainId"],
                    "cliCommand": f"{daemon} run --network {family} --environment {env}",
                    "isolatedDataDir": f"<data-dir>/{family}/{env}",
                    "requiredGates": required_gates,
                })

    return {
        "schemaVersion": "2.0.0",
        "spec": {"hip": "HIP-1484", "lp": "LP-0180", "zip": "ZIP-0821"},
        "hashAlgorithm": "SHA3-256",
        "domainSeparationVectors": domain_vectors,
        "crossDomainReplayRejectionVectors": replay_vectors,
        "networkIdEncodingVectors": encoding_vectors,
        "finalityVoteVectors": finality_vectors,
        "vmAbiV1Vectors": vm_abi_vectors,
        "wasmVmManifestVector": wasm_manifest_vector,
        "snapshotParityVectors": snapshot_vectors,
        "validatorMigrationVectors": {
            "validHandoffs": valid_handoffs,
            "rejectedEquivocations": rejected_equivocations,
        },
        "mixedClientQuorumTopologies": quorum_topologies,
        "requiredIntegrationGates": [
            "mixed-client-quasar-consensus-and-anti-equivocation-migration",
            "simultaneous-nine-environment-isolation",
            "directed-snapshot-transfers"
        ],
        "conformanceMatrix27Cells": cells,
    }


def validate_json_schema(schema_path: pathlib.Path, data: dict[str, Any]) -> None:
    try:
        import jsonschema
    except ImportError as exc:
        raise SystemExit("jsonschema with Draft 2020-12 support is required") from exc
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
    if errors:
        for err in errors:
            loc = ".".join(str(p) for p in err.path) or "<root>"
            print(f"schema error in {schema_path.name} at {loc}: {err.message}", file=sys.stderr)
        raise SystemExit(1)


def check_invariants(networks: dict[str, Any], vectors: dict[str, Any]) -> None:
    expected_networks = build_networks_registry()
    expected_vectors = build_vectors(expected_networks)

    if networks != expected_networks:
        raise SystemExit("genesis-networks.json drifted from canonical deterministic derivation; rerun with --generate")
    if vectors != expected_vectors:
        raise SystemExit("multi-client-vectors.json drifted from canonical deterministic derivation; rerun with --generate")

    # Uniqueness invariants across all 9 environments
    nets = networks["networks"]
    assert len(nets) == 9, "must have exactly 9 environments"
    assert len({n["id"] for n in nets}) == 9, "duplicate network id"
    assert len({n["evmChainId"] for n in nets}) == 9, "duplicate evmChainId"
    assert len({n["storageNamespace"] for n in nets}) == 9, "duplicate storageNamespace"
    assert len({n["chainIdDigest"] for n in nets}) == 9, "duplicate chainIdDigest"
    assert len({n["genesis"]["sha3_256"] for n in nets}) == 9, "duplicate genesis sha3_256"

    # All 36 ports across all 9 environments must be mutually disjoint so `--networks all` has zero collisions
    all_ports: list[int] = []
    for n in nets:
        all_ports.extend(n["ports"].values())
    assert len(all_ports) == 36 and len(set(all_ports)) == 36, "port collision across 9 environments"

    # Domain separator uniqueness across all 9 environments and across surfaces
    for field in (
        "genesisBinding",
        "p2pHandshake",
        "warpMessage",
        "poaiRecordBinding",
        "validatorMigration",
        "snapshotManifest",
        "vmAbiEnvelope",
    ):
        vals = [n["domainSeparators"][field] for n in nets]
        assert len(set(vals)) == 9, f"domain separator collision in {field}"

    # Verify every preimage hashes to its recorded digest independently
    for v in vectors["domainSeparationVectors"]:
        for pre_k, dig_k in (
            ("genesisBindingPreimageHex", "genesisBindingDigest"),
            ("p2pHandshakePreimageHex", "p2pHandshakeDigest"),
            ("warpMessagePreimageHex", "warpMessageDigest"),
            ("poaiRecordPreimageHex", "poaiRecordBindingDigest"),
            ("validatorMigrationPreimageHex", "validatorMigrationDigest"),
        ):
            assert h(sha3_256(from_hex(v[pre_k]))) == v[dig_k], f"digest mismatch {v['networkIdKey']}.{dig_k}"

    for v in vectors["networkIdEncodingVectors"]:
        assert h(sha3_256(from_hex(v["zapFrameHex"]))) == v["zapFrameSha3_256"]

    for v in vectors["finalityVoteVectors"]:
        raw = from_hex(v["signedPreimageHex"])
        assert len(raw) == 226
        assert raw[:18] == b"LUX/chain/vote/v2\x00"
        assert h(sha3_256(raw)) == v["signedPreimageSha3_256"]

    for v in vectors["vmAbiV1Vectors"]:
        raw = from_hex(v["envelopeHex"])
        assert raw[:4] == b"HVM1"
        assert h(sha3_256(raw)) == v["envelopeSha3_256"]

    wm = vectors["wasmVmManifestVector"]
    assert h(sha3_256(from_hex(wm["manifestPreimageHex"]))) == wm["manifestSha3_256"]

    for v in vectors["snapshotParityVectors"]:
        raw = from_hex(v["headerHex"])
        assert len(raw) == 132 and raw[:5] == b"SNAP1"
        assert h(sha3_256(raw)) == v["headerSha3_256"]

    for v in vectors["validatorMigrationVectors"]["validHandoffs"]:
        assert v["newFencingEpoch"] > v["previousFencingEpoch"]
        assert h(sha3_256(from_hex(v["handoffPreimageHex"]))) == v["handoffSha3_256"]

    # 27-cell Cartesian product completeness check
    cells = vectors["conformanceMatrix27Cells"]
    expected = build_vectors(networks)
    assert cells == expected["conformanceMatrix27Cells"], "noncanonical cell binding"
    assert vectors["requiredIntegrationGates"] == expected["requiredIntegrationGates"]
    assert len(cells) == 27
    tuples = {(c["runtime"], c["family"], c["environment"]) for c in cells}
    expected_tuples = {
        (rt, fam, env)
        for rt in ("go", "rust", "cpp")
        for fam in ("lux", "hanzo", "zoo")
        for env in ("mainnet", "testnet", "devnet")
    }
    assert tuples == expected_tuples, "27-cell matrix incomplete"
    assert {c["cellId"] for c in cells} == {f"cell-{i:02d}" for i in range(1, 28)}
    for cell in cells:
        expected_command = (
            f"{cell['daemonBinary']} run --network {cell['family']}"
            f" --environment {cell['environment']}"
        )
        assert cell["cliCommand"] == expected_command, cell["cellId"]
        assert cell["networkIdKey"] == f"{cell['family']}-{cell['environment']}"
        assert cell["isolatedDataDir"] == f"<data-dir>/{cell['family']}/{cell['environment']}"


def main() -> int:
    if not __debug__:
        raise SystemExit("fixture checks require Python assertions enabled")
    if sys.argv[1:] not in ([], ["--generate"]):
        raise SystemExit("usage: validate-multi-client-schemas.py [--generate]")
    if "--generate" in sys.argv:
        networks = build_networks_registry()
        vectors = build_vectors(networks)
        validate_json_schema(NETWORKS_SCHEMA, networks)
        validate_json_schema(VECTORS_SCHEMA, vectors)
        check_invariants(networks, vectors)
        NETWORKS_DATA.write_text(json.dumps(networks, indent=2) + "\n", encoding="utf-8")
        VECTORS_DATA.write_text(json.dumps(vectors, indent=2) + "\n", encoding="utf-8")
        print(f"generated {NETWORKS_DATA.relative_to(REPO)} and {VECTORS_DATA.relative_to(REPO)}")

    networks = json.loads(NETWORKS_DATA.read_text(encoding="utf-8"))
    vectors = json.loads(VECTORS_DATA.read_text(encoding="utf-8"))
    validate_json_schema(NETWORKS_SCHEMA, networks)
    validate_json_schema(VECTORS_SCHEMA, vectors)
    check_invariants(networks, vectors)
    print(
        f"ok — 9 environments (36 disjoint ports, 63 distinct domain digests), "
        f"{len(vectors['finalityVoteVectors'])} LP-0117 finality vectors, "
        f"{len(vectors['vmAbiV1Vectors'])} hanzo_vm_abi_v1 vectors, "
        f"{len(vectors['snapshotParityVectors'])} snapshot parity vectors, "
        f"27 target definitions verified (no runtime qualification)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
