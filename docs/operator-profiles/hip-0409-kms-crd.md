# KMS operator profile

The KMS profile runs the secrets service. [HIP-0027](https://hips.hanzo.ai/docs/hip-0027-secrets-management-standard/) covers bootstrap and [HIP-1134](https://hips.hanzo.ai/docs/hip-1134-kms-secret-custody/) covers custody. The [Service contract, HIP-0400](https://hips.hanzo.ai/docs/hip-0400-service-crd/) defines the shared workload fields.

## Resource identity

The [`KMS` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1790-L1801) uses `hanzo.ai/v1` in the default installation. Its plural is `kmsapps` and its short name is `kms`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: kms`.

The `kms` App role uses `ServiceSpec`. The [separate KMSSecret projector](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/main.rs#L363-L376) watches `KMSSecret` resources when enabled for IAM transport. Registering the `KMS` workload schema alone provides no evidence that a secret has been projected.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: kms
image:
  repository: ghcr.io/luxfi/kms
ports:
  - {name: http, containerPort: 8080, servicePort: 80}
readinessProbe: {path: /healthz, port: 8080}
envFrom:
  - secretRef: {name: kms-secrets}
```

## Verification

Check the Deployment, Service and at-rest encryption key mount against the selected release. Keep bootstrap material outside the manifest. Verify that each consuming service receives only its intended secret references. The historical example used a separate metrics port on 9000. Check that port against the running image before configuring a collector.

[Earlier HIP-0409 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0409-kms-crd.md)
