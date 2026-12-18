---
hip: "0400"
title: Operator Resources and Service CRD
author: Hanzo Platform Team
type: Standards Track
category: Operator
status: Final
implementation-rust: shipped
created: 2026-05-19
---



# HIP-0400: Operator Resources and Service CRD

## Abstract

The `Service` CRD models a generic stateless workload backed by a container image. It is the default abstraction for any HTTP/gRPC service that does not need persistent storage. The operator materializes a `Service` CR into a `Deployment`, a `Service`, and optionally an `Ingress`, `HorizontalPodAutoscaler`, `PodDisruptionBudget`, `NetworkPolicy`, and `KMSSecret`. The `Service` Kind is the canonical replacement for the legacy `HanzoService` (v1alpha1) alias.

## Motivation

All operator resources share the same API lifecycle. Start with Service for
stateless workloads and Datastore for persistent storage. Select a resource
profile for its schema, reconciler behavior and examples.

## Specification

### Resource profiles

The following normative appendices retain their original identifiers and URLs.
New dependencies name HIP-0400 and link the profile they consume.

- [HIP-0401 · Datastore CRD](./operator/hip-0401-datastore-crd.md)
- [HIP-0402 · SQL CRD](./operator/hip-0402-sql-crd.md)
- [HIP-0403 · KV CRD](./operator/hip-0403-kv-crd.md)
- [HIP-0404 · DocDB CRD](./operator/hip-0404-docdb-crd.md)
- [HIP-0405 · S3 CRD](./operator/hip-0405-s3-crd.md)
- [HIP-0406 · DNS CRD](./operator/hip-0406-dns-crd.md)
- [HIP-0407 · Base CRD](./operator/hip-0407-base-crd.md)
- [HIP-0408 · IAM CRD](./operator/hip-0408-iam-crd.md)
- [HIP-0409 · KMS CRD](./operator/hip-0409-kms-crd.md)
- [HIP-0410 · LLM CRD](./operator/hip-0410-llm-crd.md)
- [HIP-0411 · Ingress CRD](./operator/hip-0411-ingress-crd.md)
- [HIP-0412 · Gateway CRD](./operator/hip-0412-gateway-crd.md)
- [HIP-0413 · MPC CRD](./operator/hip-0413-mpc-crd.md)
- [HIP-0414 · Network CRD](./operator/hip-0414-network-crd.md)
- [HIP-0418 · Indexer CRD](./operator/hip-0418-indexer-crd.md)
- [HIP-0419 · Explorer CRD](./operator/hip-0419-explorer-crd.md)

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

Every facade Kind (`IAM`, `KMS`, `LLM`, `Indexer`, `Explorer`) delegates to the `Service` reconciler. The vast majority of CRs in `~/work/hanzo/universe/infra/k8s/hanzo-operator/crs/` are `Service`-shaped.

## Status

Implemented in `hanzoai/operator` v0.3.0+ (originally deployed on the now-retired `do-sfo3-hanzo-k8s` DOKS cluster). Per [HIP-0125](hip-0125-consensus-plugin-placement-platform.md), **Universe** (`hanzoai/universe`, via `charts/app`, `inventory/services.yaml`, `profiles/`, and `releases/lockfile.yaml`) declares desired state and **Operator** (`hanzoai/operator` / Hanzo CD) reconciles workload lifecycle across sovereign and distributed clusters.
