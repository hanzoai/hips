# SQL operator profile

Hanzo SQL uses the shared stateful workload machinery to provision relational storage. The [Datastore contract, HIP-0401](https://hips.hanzo.ai/docs/hip-0401-datastore-crd/) defines the shared workload fields.

## Resource identity

The [`SQL` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1733-L1745) uses `hanzo.ai/v1` in the default installation. Its plural is `sqls` and its short name is `sql`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: sql`.

The [SQL controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/sql.rs#L27-L52) unwraps `SQLSpec` into `DBSpec` and selects `Engine::Postgres`. The dedicated `SQL` watcher and the `sql` App role both reach the Datastore reconciler. The resource kind or role supplies the engine. Older examples used `spec.type: postgresql`.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: sql
storage:
  size: 20Gi
  retentionPolicy: Retain
credentialsSecret: sql-credentials
serviceAliases: [hanzo-sql]
```

## Verification

Check the StatefulSet, its claims, the headless Service and the client Service. The default SQL port is 5432. When adopting an existing StatefulSet, preserve its [volume claim template name](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L284-L299) in `storage.volumeName`. Validate the secret reference and any compatibility aliases before switching clients.

[Earlier HIP-0402 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0402-sql-crd.md)
