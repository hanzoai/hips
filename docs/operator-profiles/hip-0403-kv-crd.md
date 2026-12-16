# KV operator profile

Hanzo KV uses a persistent, Valkey-compatible store for caches, queues and rate limits. The [Datastore contract, HIP-0401](https://hips.hanzo.ai/docs/hip-0401-datastore-crd/) defines the shared workload fields.

## Resource identity

The [`KV` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1747-L1758) uses `hanzo.ai/v1` in the default installation. Its plural is `kvs` and its short name is `kv`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: kv`.

The [KV controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/kv.rs#L27-L51) unwraps `KVSpec` into `DBSpec` and selects `Engine::Valkey`. The dedicated `KV` watcher and the `kv` App role both reach the Datastore reconciler. The earlier `spec.type: valkey` discriminator is redundant.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: kv
storage:
  size: 5Gi
  retentionPolicy: Retain
credentialsSecret: kv-credentials
serviceAliases: [redis, valkey]
```

## Verification

Check the StatefulSet, claims and [generated Services](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/datastore.rs#L146-L194). The default port is 6379. The two optional aliases share the same backend. Preserve only names in use and verify authenticated access through each one. [HIP-1324](https://hips.hanzo.ai/docs/hip-1324-kv-buckets-of-versioned-values/) describes the application API.

[Earlier HIP-0403 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0403-kv-crd.md)
