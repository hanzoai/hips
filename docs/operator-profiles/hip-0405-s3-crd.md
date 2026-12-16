# S3 operator profile

Hanzo S3 uses the stateful workload profile for object storage. The bucket and object API is defined in [HIP-1165](https://hips.hanzo.ai/docs/hip-1165-s3-buckets-and-objects/). The [Datastore contract, HIP-0401](https://hips.hanzo.ai/docs/hip-0401-datastore-crd/) defines the shared workload fields.

## Resource identity

The [`S3` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1816-L1827) uses `hanzo.ai/v1` in the default installation. Its plural is `s3s` and its short name is `s3`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: s3`.

The `s3` App role selects [`Engine::S3`](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L768-L810). The [registered controllers](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/main.rs#L294-L355) include the App watcher and no dedicated S3 watcher. The legacy `spec.type: minio`, console port and image-specific credential variables belong to the historical example.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: s3
enableServiceLinks: false
storage:
  size: 100Gi
  retentionPolicy: Retain
credentialsSecret: s3-credentials
```

## Verification

Check that the StatefulSet carries [`enableServiceLinks: false`](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L880-L888) to keep Kubernetes service variables out of the object store's flag parser. Verify the data volume, the client and headless Services, and authenticated object readback. The [engine defaults](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/datastore.rs#L365-L385) use port 9000 and the `/data` mount.

[Earlier HIP-0405 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0405-s3-crd.md)
