---
hip: "0405"
title: S3 CRD
author: Hanzo Platform Team
type: Standards Track
category: Operator
status: Draft
implementation-rust: partial
created: 2026-05-19
---



# HIP-0405: S3 CRD

## Abstract

The namespaced `hanzo.ai/v1` Kind `S3` describes a Hanzo S3 workload.
This revision separates Kubernetes workload scaling from native object
replication and writer authority.

## Specification

### Group and version

The plural is `s3s` and the short name is `s3`. At
`hanzoai/operator@fa43b99`, `src/crd.rs` defines `S3Spec(DBSpec)`
and `DatastoreStatus`. The Kind selects the engine. Omit `spec.type`.
The S3 path in `src/controllers/datastore.rs` uses `ghcr.io/hanzoai/s3`,
port 9000 and the data mount `/data`.

### Schema example

This is a minimal schema example. It provides no production authorization,
replication configuration or credentials. Pin a verified build and qualify
placement before deploying.

```yaml
apiVersion: hanzo.ai/v1
kind: S3
metadata:
  name: s3
  namespace: hanzo
spec:
  replicas: 1
  storage:
    storageClassName: example-storage
    size: 100Gi
    retentionPolicy: Retain
```

### HA and lifecycle

- `spec.replicas` counts workload instances. It cannot elect a writer,
  specify the number of object copies or prove cross-node recovery.
- HIP-1482 §3.4 defines the authoritative versioned placement policy,
  fencing and migration procedure. Only verified failure domains count.
  Refuse unachievable durability. Do not infer safety from slot totals.
- VM checkpoint consumers require conditional writes (HIP-1165 A1),
  the Disk barrier (HIP-1342 §8.1) and the restore checks in HIP-1146 §R3.1.
- Class selection, persistent volumes and host exceptions must satisfy
  HIP-1146. A storage daemon gains no host access from its Kind.

## Status

The schema and S3 engine selection exist in the cited operator source.
Offline replay, throughput, and BFT-4 `ML-DSA-65` Quasar master qualification
receipts (`hanzoai/s3#76`, `#77`, `#78`, `#79`) are recorded in
[HIP-1482](./hip-1482-quasar-infrastructure-ha-fencing-and-poai-compute-receipts.md) §6.
Live production S3 Quasar cutover on `010` replication remains **held** pending
backup verification and cross-node replica reconciliation. Native operator
reconciliation enforcement requires runtime evidence. No live resource is
asserted here.

## References

- Paper V — [Resource Efficiency in Integrated Cloud Data Services](https://papers.hanzo.ai/pdfs/cloud-data-services.pdf) (2026-12-20, Hanzo Research Paper)
