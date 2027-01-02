---
hip: "0402"
title: SQL CRD
author: Hanzo Platform Team
type: Standards Track
category: Operator
status: Final
implementation-rust: shipped
created: 2026-05-19
---



# HIP-0402: SQL CRD

## Abstract

The `SQL` CRD is the facade Kind for SQL workloads (`hanzoai/sql`). It is structurally identical to `Datastore` with `type: postgresql` and exists to give SQL a first-class API surface — `kubectl get sql` instead of `kubectl get datastore`. The reconciler delegates to the `Datastore` controller. The CR's spec is `DatastoreSpec` verbatim.

## Specification

### Group + version

`hanzo.ai/v1`, plural `sqls`, shortname `sql`.

### Spec fields

Same shape as `Datastore` (HIP-401). Implicitly `type: postgresql`.

### Example CR

```yaml
apiVersion: hanzo.ai/v1
kind: SQL
metadata:
  name: sql
  namespace: hanzo
spec:
  type: postgresql
  image:
    repository: ghcr.io/hanzoai/sql
    tag: "18"
  replicas: 1
  storage:
    storageClassName: do-block-storage
    size: 20Gi
    retentionPolicy: Retain
  env:
    - name: SQL_USER
      value: hanzo
    - name: SQL_DB
      value: hanzo
    - name: SQL_PASSWORD
      valueFrom:
        secretKeyRef:
          name: postgres-credentials
          key: password
  credentialsSecret: postgres-credentials
  serviceAliases: [postgres, hanzo-sql]
```

### Generated K8s resources

Same as `Datastore`: StatefulSet, headless + ClusterIP Services, PVCs.

### Operator reconciler

`~/work/hanzo/operator/src/controllers/datastore.rs` (via `SQL` facade in `crd.rs`).

### Canonical data topology and transport (HIP-1528)

All services backed by `hanzo-sql` MUST follow [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md):

1. **One shared cluster:** Exactly ONE `hanzo-sql` PostgreSQL cluster serves
   the estate — never per-application PostgreSQL instances.
2. **1:1 service database parity:** Each stateful service maps 1:1 between
   OSS/local (`<service>.db` SQLite: `iam.db`, `kms.db`, `mpc.db`,
   `finance.db`, `commerce.db`, `agents.db`, `git.db`, ...) and production
   (`<service>` database inside the shared `hanzo-sql` cluster).
3. **`org_id` + fail-closed RLS (zero per-tenant schemas):** Multi-tenancy
   inside every service database uses an `org_id` column with forced,
   fail-closed PostgreSQL Row-Level Security
   (`USING (org_id = NULLIF(current_setting('app.org_id', true), ''))`).
   Per-tenant schemas (including `s_<52>`) are strictly **FORBIDDEN**. Only
   `base` ([HIP-1104](./hip-1104-base-hosted-backend.md)) creates per-tenant
   isolation for user-defined custom tables, strictly lazily on first write.
4. **Heavy append-only/index offload:** `audit_log`, `people`/`leads`,
   observability telemetry (`o11y`), git search indices, and CI logs live in
   `hanzo-datastore` + `s3`, NEVER PostgreSQL.
5. **Unified Pure-PQ ZAP transport:** Networked connections ride Pure-PQ mTLS
   1.3 (`ML-KEM-1024 + ML-DSA-65/87`) ZAP on `:9999` (`zap://sql.zt`, zero port
   numbers in config); co-located services use ZAP over UDS.

### Related services

- Used as the single shared relational store (`<service>` DB per service) by
  IAM, KMS, MPC, Finance, Commerce, Agents, Git, Cloud, Platform, and Console.

## Status

Implemented in `hanzoai/operator` v0.3.0+. One CR `sql` active in cluster.

## References

- [HIP-1104: Base — The Hosted Backend](./hip-1104-base-hosted-backend.md)
- [HIP-1528: Canonical Naming, One-DB-Per-Service RLS, and Unified Pure-PQ ZAP Transport](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md)
