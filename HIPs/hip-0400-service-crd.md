---
hip: "0400"
title: Service CRD
author: Hanzo Platform Team
type: Standards Track
category: Operator
status: Final
implementation-rust: shipped
created: 2026-05-19
---



# HIP-0400: Service CRD

## Abstract

The `Service` CRD models a generic stateless workload backed by a container image. It is the default abstraction for any HTTP/gRPC service that does not need persistent storage. The operator materializes a `Service` CR into a `Deployment`, a `Service`, and optionally an `Ingress`, `HorizontalPodAutoscaler`, `PodDisruptionBudget`, `NetworkPolicy`, and `KMSSecret`. The `Service` Kind is the canonical replacement for the legacy `HanzoService` (v1alpha1) alias.

## Specification

### Group + version

`hanzo.ai/v1` (also `lux.cloud/v1`, `zoo.cloud/v1`, `osage.cloud/v1` when the operator is installed with `--api-group`).

### Spec fields

| Field | Type | Description |
|---|---|---|
| `image` | ImageSpec | repository, tag, pullPolicy |
| `replicas` | int | desired Pod count |
| `ports` | []ServicePort | name, containerPort, servicePort |
| `env` | []EnvVar | environment variables (load-bearing — must be honored) |
| `envFrom` | []EnvFromSource | secret/configmap-derived envs |
| `volumes` | []Volume | Pod volumes (load-bearing) |
| `volumeMounts` | []VolumeMount | container mounts (load-bearing) |
| `resources` | ResourceRequirements | requests/limits |
| `livenessProbe` | ProbeSpec | liveness probe |
| `readinessProbe` | ProbeSpec | readiness probe |
| `ingress` | IngressSpec | optional Ingress |
| `autoscaling` | AutoscalingSpec | optional HPA |
| `pdb` | PodDisruptionBudgetSpec | optional PDB |
| `networkPolicy` | NetworkPolicySpec | optional NetworkPolicy |
| `serviceMonitor` | ServiceMonitorSpec | optional Prometheus scrape |
| `kmsSecrets` | []KMSSecretRef | KMS-sourced secret mounts |
| `sidecars` | []Container | sidecar containers |
| `initContainers` | []Container | init containers |
| `imagePullSecrets` | []LocalObjectReference | registry creds |
| `serviceAccountName` | string | SA name |
| `strategy` | string | RollingUpdate / Recreate |
| `command`, `args` | []string | entrypoint overrides |

### Example CR

```yaml
apiVersion: hanzo.ai/v1
kind: Service
metadata:
  name: example
  namespace: hanzo
spec:
  image:
    repository: ghcr.io/hanzoai/example
    tag: v1.2.3
  replicas: 2
  ports:
    - name: http
      containerPort: 8080
      servicePort: 80
  env:
    - name: LOG_LEVEL
      value: info
  resources:
    requests: { cpu: 100m, memory: 256Mi }
    limits:   { cpu: 1,    memory: 1Gi }
```

### Generated K8s resources

- `Deployment`
- `Service` (ClusterIP)
- `Ingress` (if `spec.ingress`)
- `HorizontalPodAutoscaler` (if `spec.autoscaling`)
- `PodDisruptionBudget` (if `spec.pdb`)
- `NetworkPolicy` (if `spec.networkPolicy`)
- `KMSSecret` cross-references (if `spec.kmsSecrets`)
- `ServiceMonitor` (if `spec.serviceMonitor`)

### Operator reconciler

- Rust: `~/work/hanzo/operator/src/controllers/service.rs`
- Go parity: deprecated, see `legacy/go-impl-before-rust-port`.

Invariant: `env`, `envFrom`, `volumes`, `volumeMounts` must round-trip from CR to Pod template. Asserted by `controllers::service::tests`.

### Related services

The operator reuses `ServiceSpec` for these workload profiles. The resource kind or App role identifies the workload. Check the installed controller before relying on a standalone watcher.

- [IAM profile](https://hips.hanzo.ai/docs/hip-0408-iam-crd/)
- [KMS profile](https://hips.hanzo.ai/docs/hip-0409-kms-crd/)
- [LLM profile](https://hips.hanzo.ai/docs/hip-0410-llm-crd/)
- [Indexer profile](https://hips.hanzo.ai/docs/hip-0418-indexer-crd/)
- [Explorer profile](https://hips.hanzo.ai/docs/hip-0419-explorer-crd/)

## Status

Implemented in `hanzoai/operator` v0.3.0+ (originally deployed on the now-retired `do-sfo3-hanzo-k8s` DOKS cluster). Per [HIP-0125](hip-0125-consensus-plugin-placement-platform.md), **Universe** (`hanzoai/universe`, via `charts/app`, `inventory/services.yaml`, `profiles/`, and `releases/lockfile.yaml`) declares desired state and **Operator** (`hanzoai/operator` / Hanzo CD) reconciles workload lifecycle across sovereign and distributed clusters.
