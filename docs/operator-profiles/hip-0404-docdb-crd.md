# DocDB operator profile

Hanzo DocDB exposes a document database wire protocol over Hanzo SQL. The Rust type wraps `SQLSpec`, which wraps `DBSpec`. The [Datastore contract, HIP-0401](https://hips.hanzo.ai/docs/hip-0401-datastore-crd/) defines the shared workload fields.

## Resource identity

The [`DocDB` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1760-L1775) uses `hanzo.ai/v1` in the default installation. Its plural is `docdbs` and its short name is `docdb`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: docdb`.

The `docdb` App role selects `Engine::Docdb`. The [registered controllers](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/main.rs#L294-L355) include the App watcher and no dedicated DocDB watcher. Check the active controller before relying on a standalone `DocDB` object. The pinned implementation describes an embedded SQL backend. Earlier examples assumed a separately configured SQL connection.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: docdb
storage:
  size: 1Gi
credentialsSecret: docdb-credentials
```

## Verification

Check that the StatefulSet mounts the intended persistent volume and that the image can write its data directory. The [engine defaults](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/datastore.rs#L365-L385) use port 27017 and the `/state` mount. Verify that a test document survives a restart in an isolated environment before adopting the image.

[Earlier HIP-0404 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0404-docdb-crd.md)
