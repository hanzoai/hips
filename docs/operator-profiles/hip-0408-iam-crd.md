# IAM operator profile

The IAM profile runs the identity service used by authenticated applications. [HIP-0026](https://hips.hanzo.ai/docs/hip-0026-identity-access-management-standard/) defines the identity contract. The [Service contract, HIP-0400](https://hips.hanzo.ai/docs/hip-0400-service-crd/) defines the shared workload fields.

## Resource identity

The [`IAM` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1777-L1788) uses `hanzo.ai/v1` in the default installation. Its plural is `iams` and its short name is `iam`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: iam`.

The `iam` role passes `ServiceSpec` to the Service reconciler. The [registered controllers](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/main.rs#L294-L355) include the App watcher and no dedicated IAM watcher. The conventional repository is `ghcr.io/hanzoai/iam`. Multi-tenant hostname routing can be managed separately from the workload.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: iam
image:
  repository: ghcr.io/hanzoai/iam
ports:
  - {name: http, containerPort: 8000, servicePort: 80}
readinessProbe: {path: /healthz, port: 8000}
envFrom:
  - secretRef: {name: iam-secrets}
```

## Verification

Inspect the Deployment and Service for the expected port mapping and probe. Verify each tenant's public hostname against its intended issuer. If registry token issuance is enabled, check the signing key mount and restrict its scope to the issuing workload.

[Earlier HIP-0408 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0408-iam-crd.md)
