---
hip: "0024"
title: Hanzo Sovereign L1 Chain Architecture
author: Hanzo AI
type: Standards Track
category: Core
status: Final
created: 2025-12-27
updated: 2026-12-15
requires: LP-0011
---


# HIP-0024: Hanzo Sovereign L1 Chain Architecture

## Abstract

> **Consensus & Conformance Update (2026-12-15):** The legacy `nova` consensus
> engine configuration and `/ext/bc/hanzo/rpc` paths below are **superseded**
> by **Quasar consensus** (`LP-0100`/`LP-0110`), **`lux-rs/node` + ZAP**
> (`LP-10600..10603`, [HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)),
> canonical `/v1/chain/<slug>/rpc` endpoints (`LP-0280`), and the 9-environment
> registry (`LP-1030`, [HIP-1483](./hip-1483-joint-multi-client-conformance.md)).
> Canonical Hanzo EVM Chain IDs are **`36963` (mainnet), `36962` (testnet),
> `36964` (devnet)** with `ProfileID = 0x05` (`HANZO_STRICT_PQ`).

Hanzo operates as a sovereign L1 chain on the Lux Network, meaning it maintains its own independent validator set rather than relying on primary network validation. This architecture provides Hanzo with full sovereignty over consensus parameters, validator economics, and network governance - essential for AI compute workloads requiring specialized infrastructure.

## Specification

### Chain Configuration

```yaml
chain:
  name: Hanzo
  type: L1
  chainId: 36963
  profileId: "0x05" # HANZO_STRICT_PQ (LP-1030 / HIP-1483)
  ticker: AI
  
validation:
  type: independent
  minValidators: 4
  stakingToken: AI
  
consensus:
  engine: quasar # supersedes legacy nova (LP-0100 / LP-0110 / LP-10600..10603 / HIP-1482)
  transport: zap # NODE_PQ_HANDSHAKE_V1 (LP-10602)
  finalityThreshold: "2/3-stake"
```

### Genesis Configuration

Authoritative Hanzo genesis files live in `hanzoai/node/chain/genesis/{mainnet,testnet,devnet}.json`
and are pinned via `hanzoai/universe` per `LP-1030` and `registries/networks.v1.json`:

```json
{
  "config": {
    "chainId": 36963,
    "chainType": "L1",
    "validatorSet": {
      "type": "independent",
      "minValidators": 4,
      "stakingToken": "AI",
      "minStake": "2000000000000000000000"
    },
    "consensus": {
      "engine": "quasar",
      "profileId": "0x05"
    }
  },
  "timestamp": "0x0",
  "gasLimit": "0xe4e1c0",
  "alloc": {}
}
```

### Network Endpoints

Canonical endpoints follow `LP-0280` (`/v1/chain/<slug>/rpc`) and `LP-1030`
(`registries/networks.v1.json`); legacy `/ext/bc/hanzo/rpc` paths are
superseded compatibility adapters only:

| Network | Lux `networkID` | EVM Chain ID | Canonical RPC Endpoint |
|---------|---:|---:|---|
| Mainnet | 1 | 36963 | `https://api.hanzo.network/v1/chain/hanzo/rpc` |
| Testnet | 2 | 36962 | `https://testnet.hanzo.network/v1/chain/hanzo-testnet/rpc` |
| Devnet  | 3 | 36964 | `https://devnet.hanzo.network/v1/chain/hanzo-devnet/rpc` |

### Validator Requirements

Hanzo validators have specialized requirements beyond standard Lux validators:

```yaml
validator:
  hardware:
    cpu: 32+ cores
    ram: 128GB+
    gpu: NVIDIA A100/H100 (for AI attestation)
    storage: 2TB+ NVMe
    
  software:
    tee: SGX/TDX enabled
    attestation: NVTrust compatible
    
  staking:
    minStake: 2000 AI
    lockPeriod: 14 days
    
  capabilities:
    - AI model inference
    - TEE attestation
    - FHE key share management
```

### Validation Model

As an L1, Hanzo transactions are validated by its own validator set:

```
User Transaction → Hanzo Chain → Hanzo Validators → Consensus → Finality
```

**Benefits:**
- Full control over validator requirements
- Custom consensus tuning for AI workloads
- Independent upgrade schedule
- Specialized validator economics

**Tradeoffs:**
- Must bootstrap and maintain validator set
- Higher operational complexity
- Independent security (not inherited)
- Validator coordination for upgrades

### AI Compute Integration

Hanzo validators perform AI-specific operations:

```go
// AI Mining precompile (0x0300)
type AIMiningConfig struct {
    // ML-DSA signatures for quantum-safe attestation
    SignatureScheme string `json:"signatureScheme"` // "ML-DSA-65"
    
    // NVTrust verification for GPU compute
    AttestationType string `json:"attestationType"` // "NVTrust"
    
    // Reward calculation
    PrivacyLevels   []int  `json:"privacyLevels"`   // [1, 2, 3]
}

// Validator performs AI inference with attestation
func (v *Validator) ProcessAIRequest(req *AIRequest) (*AIResponse, error) {
    // 1. Verify TEE attestation
    if err := v.verifyTEE(req.Attestation); err != nil {
        return nil, err
    }
    
    // 2. Execute AI inference in enclave
    result := v.executeInEnclave(req.Model, req.Input)
    
    // 3. Sign with ML-DSA (post-quantum)
    signature := v.signMLDSA(result)
    
    return &AIResponse{Result: result, Signature: signature}, nil
}
```

### Cross-Chain Communication

Hanzo uses Warp messaging for cross-chain operations:

```solidity
// Send AI attestation to Zoo (L2)
IWarpMessenger(WARP_ADDRESS).sendMessage(
    ZOO_CHAIN_ID,
    abi.encode(modelHash, attestation)
);

// Receive compute request from C-Chain
function receiveComputeRequest(bytes calldata message) external {
    require(msg.sender == WARP_ADDRESS);
    // Queue AI compute job
}
```

### Staking Economics

Hanzo has independent staking economics:

```yaml
staking:
  token: AI
  minValidatorStake: 2000 AI
  minDelegatorStake: 25 AI
  rewardRate: 8% APY (base)
  aiMiningBonus: +2-5% (based on compute contribution)
  
slashing:
  downtime: 0.1% per hour (after 4 hour grace)
  doubleSigning: 5%
  invalidAttestation: 10%
```

- Slashing for malicious behavior

### AI-Specific Security

- Model integrity verification via attestation
- Encrypted inference in TEE
- Post-quantum signatures (ML-DSA)

## Implementation

### Deployment

```bash
# Create Hanzo chain (L1 mode)
lux chain create hanzo --type l1 --validators 5 --vm evm

# Configure validator requirements
lux chain config hanzo --validator-requirements gpu,tee

# Deploy to mainnet
lux chain deploy hanzo --mainnet
```

### Validator Onboarding

```bash
# Register as Hanzo validator
lux validator join hanzo \
  --stake 2000 \
  --node-id NodeID-xxx \
  --tee-attestation attestation.json \
  --gpu-proof nvtrust.json
```

### Integration with LP-0011

Hanzo follows the L1 specification defined in LP-0011:
- Independent validator set
- Custom genesis configuration
- Sovereign consensus parameters
- Cross-chain Warp messaging

## References

- [LP-0011: Chain Types Specification](https://lps.lux.network/lp-0011)
- [LP-0045: Joint Multi-Client Conformance Standard](https://lps.lux.network/lp-0045)
- [LP-0110: Quasar Unified Consensus Protocol](https://lps.lux.network/lp-0110)
- [LP-0280: Canonical Node RPC Conformance Standard](https://lps.lux.network/lp-0280)
- [LP-1030: Genesis Canonical Shape](https://lps.lux.network/lp-1030)
- [HIP-0000: Hanzo AI Architecture](./hip-0000-hanzo-ai-architecture-framework.md)
- [HIP-1479: Cross-Chain Proof-of-AI Emission and A-Chain Attestation](./hip-1479-cross-chain-proof-of-ai-emission-and-a-chain-attestation.md)
- [HIP-1482: Quasar Infrastructure HA, Fencing, Dataservice Contracts, and O11y-to-PoAI Compute Receipts](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md)
- [HIP-1483: Joint Multi-Client Conformance](./hip-1483-joint-multi-client-conformance.md)
- [ZIP-0015: Zoo Chain Architecture (Sovereign L1)](https://zips.zoo.ngo/zip-0015)
- [Hanzo AI Chain (AIVM)](https://papers.hanzo.ai/pdfs/hanzo-ai-chain.pdf) (2026-08-18, Hanzo Research Paper)
- [Hanzo Network Whitepaper](https://papers.hanzo.ai/network-whitepaper) (2024-10-20, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
