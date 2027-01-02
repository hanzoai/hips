---
hip: "0403"
title: KV CRD
author: Hanzo Platform Team
type: Standards Track
category: Operator
status: Final
implementation-go: shipped
implementation-rust: shipped
created: 2026-05-19
updated: 2026-12-30
---



# HIP-0403: KV CRD

## Abstract

The `KV` CRD describes the fleet's shared key-value surface (`hanzo-kv`). In the canonical production architecture ([HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md), [HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md), [HIP-1515](./hip-1515-hanzo-cloud-production-architecture.md), [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md)), **separate Valkey / Redis pods are retired**: `hanzo-kv` is served natively by **`hanzod` embedded Quasar-replicated ZapDB KV** (`lux.network/zapdb` / `lux-rs/zapdb`) over unified Pure-PQ binary ZAP at **`zap://kv.zt`** (default `:9999` / local UDS) using opcode **`ZAP_MSG_KV_BIN = 302`** with native atomic **`CASDEL`**, **`CASEXTEND`**, **`RATELIMIT`**, and **`PUBLISH`**, accessed via the canonical Go SDK **`hanzo.ai/kv`** (`hanzo.ai/kv/o11y`, `hanzo.ai/kv/metrics`, `hanzo.ai/kv/cmd`; replacing legacy `github.com/hanzokv/go/v9`). The `KV` CRD binds `spec.type: zapdb-quasar` directly to the 3-node infrastructure Quasar HA plane (`dgx`, `evo`, `van`) with zero standalone cache StatefulSets.

## Specification

### Group + version

`hanzo.ai/v1`, plural `kvs`, shortname `kv`.

### Spec fields

Declares the Quasar ZapDB KV domain (`DomainDataKV = 0x48410004`, `zap://kv.zt` `:9999` / UDS, `ZAP_MSG_KV_BIN = 302`) and optional read-only wire compatibility settings. Separate standalone Valkey/Redis pod fleets MUST NOT be provisioned in production.

### Example CR

```yaml
apiVersion: hanzo.ai/v1
kind: KV
metadata:
  name: hanzo-kv
  namespace: hanzo
spec:
  type: zapdb-quasar
  quasar:
    endpoint: zap://kv.zt
    domain: data.kv
    opcode: 302
    purePQ: true
  atomicOps: [CASDEL, CASEXTEND, RATELIMIT, PUBLISH]
```

### Generated K8s resources

Headless and ClusterIP `Service` endpoints routing to `hanzod` `:9999` (`zap://kv.zt`) Quasar ZapDB KV, `NetworkPolicy` enforcing Pure-PQ mTLS (`ML-KEM-1024` + `ML-DSA-65`), and Prometheus metrics scrape target on `:9090`.

### Related services

- Consumers: Cloud `sdk/cluster`, `/v1/zap` cold-pod replay (`HIP-1501`), LLM gateway response cache, rate limiting (`RATELIMIT`), distributed lease coordination (`CASDEL`/`CASEXTEND`), and pub/sub fanout (`PUBLISH`).

## Status

Implemented in `hanzod` (`hanzoai/node` embedded Quasar ZapDB KV `ZAP_MSG_KV_BIN = 302` on `zap://kv.zt` `:9999` / UDS), `hanzoai/kv` (Go module `hanzo.ai/kv`, sub-modules `hanzo.ai/kv/o11y`, `hanzo.ai/kv/metrics`, `hanzo.ai/kv/cmd`), and `hanzoai/cloud` (`sdk/cluster`); separate Valkey pods retired.
