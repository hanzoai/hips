# Explorer operator profile

The Explorer profile serves a block explorer UI and API for blocks, transactions, accounts and contracts. It reads data from the [Indexer profile](https://hips.hanzo.ai/docs/hip-0418-indexer-crd/). The [Service contract, HIP-0400](https://hips.hanzo.ai/docs/hip-0400-service-crd/) defines the shared workload fields.

## Resource identity

The [`Explorer` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1879-L1890) uses `bootno.de/v1` in the default installation. Its plural is `explorers` and its short name is `exp`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: explorer`.

The [installer](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/install.rs#L271-L303) assigns the standalone `Explorer` kind to the blockchain group. The `explorer` role on an `App` uses the configured application group and delegates to the Service reconciler. The [registered controllers](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/main.rs#L294-L355) include no dedicated Explorer watcher.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: explorer
image:
  repository: ghcr.io/luxfi/explorer
env:
  - name: INDEXER_URL
    valueFrom: {configMapKeyRef: {name: chain, key: indexer-url}}
  - name: RPC_URL
    valueFrom: {configMapKeyRef: {name: chain, key: rpc-url}}
```

## Verification

Verify the Deployment and Service, plus the Ingress when enabled. The UI and API may share one image or use separate containers. Confirm that both endpoints serve the same [network](https://hips.hanzo.ai/docs/hip-0414-network-crd/) and compare a finalized block hash across the UI, indexer and RPC endpoint.

[Earlier HIP-0419 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0419-explorer-crd.md)
