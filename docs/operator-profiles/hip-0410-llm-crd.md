# LLM operator profile

The LLM profile runs the [model gateway](https://hips.hanzo.ai/docs/hip-0004-llm-gateway-unified-ai-provider-interface/). It routes model requests and relies on the shared stores described in [HIP-0144](https://hips.hanzo.ai/docs/hip-0144-where-state-lives/). The [Service contract, HIP-0400](https://hips.hanzo.ai/docs/hip-0400-service-crd/) defines the shared workload fields.

## Resource identity

The [`LLM` resource](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L1803-L1814) uses `hanzo.ai/v1` in the default installation. Its plural is `llms` and its short name is `llm`. The [App controller](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/controllers/app.rs#L110-L125) selects this profile with `spec.role: llm`.

The `llm` App role uses `ServiceSpec`. The [registered controllers](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/main.rs#L294-L355) include the App watcher and no dedicated LLM watcher. The gateway receives only its machine identity through [KMS references](https://github.com/hanzoai/operator/blob/fad73c7a56cf8d20fcd1e080a7d01697f113a74e/src/crd.rs#L250-L259). [Egress](https://hips.hanzo.ai/docs/hip-0143-egress-outbound-trust-boundary/) holds provider credentials and makes the upstream call.

## Example

This fragment illustrates fields inside an `App` specification. It omits deployment settings and image versions.

```yaml
role: llm
image:
  repository: oci.hanzo.ai/hanzoai/gateway
ports:
  - {name: http, containerPort: 4000, servicePort: 80}
resources:
  requests: {cpu: 500m, memory: 1Gi}
  limits: {cpu: "2", memory: 4Gi}
```

## Verification

Check the Deployment, Service and any configured autoscaler. Confirm that the workload receives only `IAM_CLIENT_ID` and `IAM_CLIENT_SECRET` for its [machine identity](https://hips.hanzo.ai/docs/hip-0136-one-secret-one-path/). Keep upstream provider keys out of its environment and mounts. Validate `kmsSecrets` against the installed schema before using any historical example.

[Earlier HIP-0410 and its historical example](https://github.com/hanzoai/hips/blob/24e756133339cae5aa538610025cdc97f426d925/HIPs/hip-0410-llm-crd.md)
