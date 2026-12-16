---
hip: "0401"
title: Datastore CRD
author: Hanzo Platform Team
type: Standards Track
category: Operator
status: Final
implementation-rust: shipped
created: 2026-05-19
---



# HIP-0401: Datastore CRD

## Abstract

The `Datastore` CRD models a stateful workload with persistent storage. It is the canonical primitive backing Hanzo Datastore (`hanzoai/datastore`). The resource kind or App role selects the engine. Each stateful profile reuses the same storage and reconciliation contract. The operator materializes a `StatefulSet`, headless and ClusterIP `Service`s, `PersistentVolumeClaim` templates, and `KMSSecret` references.

## Specification

### Group + version

`hanzo.ai/v1` (group configurable).

### Spec fields

| Field | Type | Description |
|---|---|---|
| `image` | ImageSpec | repository, tag, pullPolicy |
| `replicas` | int | StatefulSet replica count |
| `storage` | StorageSpec | storageClassName, size, retentionPolicy |
| `resources` | ResourceRequirements | requests/limits |
| `env`, `envFrom` | []EnvVar / []EnvFromSource | environment |
| `volumes`, `volumeMounts` | array | extra volumes beyond `storage` |
| `credentialsSecret` | string | secret holding root creds |
| `kmsSecrets` | []KMSSecretRef | KMS-managed secrets |
| `backup` | BackupSpec | schedule, s3 target, retention |
| `serviceAliases` | []string | extra DNS aliases for ClusterIP |
| `ports` | []ServicePort | exposed ports |
| `networkPolicy` | NetworkPolicySpec | optional |
| `serviceMonitor` | ServiceMonitorSpec | optional Prometheus scrape |
| `command`, `args` | []string | container entrypoint |

### Example CR

```yaml
apiVersion: hanzo.ai/v1
kind: Datastore
metadata:
  name: datastore
  namespace: hanzo
spec:
  image:
    repository: ghcr.io/hanzoai/datastore
    tag: "26"
  replicas: 1
  storage:
    storageClassName: do-block-storage
    size: 50Gi
    retentionPolicy: Retain
  credentialsSecret: datastore-credentials
```

### Generated K8s resources

- `StatefulSet` (one Pod per replica, stable hostnames)
- Headless `Service` (for replica discovery)
- ClusterIP `Service` (for client traffic; aliases via `serviceAliases`)
- `PersistentVolumeClaim` per replica (from `volumeClaimTemplates`)
- `NetworkPolicy` (if requested)
- `KMSSecret` references (if `kmsSecrets`)

### Operator reconciler

- Rust: `~/work/hanzo/operator/src/controllers/datastore.rs`

### Related services

Select the relevant profile for its engine, resource identity and verification steps. The SQL and KV controllers also handle their standalone kinds.

- [SQL profile](https://hips.hanzo.ai/docs/hip-0402-sql-crd/)
- [KV profile](https://hips.hanzo.ai/docs/hip-0403-kv-crd/)
- [DocDB profile](https://hips.hanzo.ai/docs/hip-0404-docdb-crd/)
- [S3 profile](https://hips.hanzo.ai/docs/hip-0405-s3-crd/)

## Status

Implemented in `hanzoai/operator` v0.3.0+. Backs all stateful workloads in `do-sfo3-hanzo-k8s`.
