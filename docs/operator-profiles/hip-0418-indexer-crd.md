# Indexer operator profile

The Indexer profile reads EVM blocks and builds queryable tables in Hanzo SQL. The [Explorer profile](https://hips.hanzo.ai/docs/hip-0419-explorer-crd/) consumes the indexed data. The [Service contract, HIP-0400](https://hips.hanzo.ai/docs/hip-0400-service-crd/) defines the shared workload fields.

## Resource identity

The [`Indexer` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1866-L1877) uses `bootno.de/v1` in the default installation. Its plural is `indexers` and its short name is `idx`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: indexer`.

The [installer](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/install.rs#L271-L303) assigns the standalone `Indexer` kind to the blockchain group. The `indexer` role on an `App` uses the configured application group and delegates to the Service reconciler. The [registered controllers](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/main.rs#L294-L355) include no dedicated Indexer watcher.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: indexer
image:
  repository: ghcr.io/luxfi/indexer
env:
  - name: RPC_URL
    valueFrom: {configMapKeyRef: {name: chain, key: rpc-url}}
  - name: CHAIN_ID
    valueFrom: {configMapKeyRef: {name: chain, key: evm-chain-id}}
  - name: DATABASE_URL
    valueFrom: {secretKeyRef: {name: indexer-db, key: url}}
```

## Verification

Check the Deployment and Service against the selected [network](https://hips.hanzo.ai/docs/hip-0414-network-crd/). Compare the endpoint's EVM chain ID and genesis block with the approved registry entry. Keep the EVM chain ID separate from the Lux network ID. Verify that the indexer writes the expected finalized block to the correct database.

[Earlier HIP-0418 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0418-indexer-crd.md)
