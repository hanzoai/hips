---
hip: 1499
title: "Unprivileged Native Rust hanzo-o11y Telemetry over Pure-PQ ZAP"
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Final
implementation-rust: shipped
created: 2026-12-21
requires: HIP-0005, HIP-0120, HIP-0132, HIP-1240, HIP-1486, HIP-1498
---

# HIP-1499: Unprivileged Native Rust hanzo-o11y Telemetry over Pure-PQ ZAP

## Abstract

This proposal specifies **`hanzo-o11y`**, the unprivileged native Rust node-telemetry crate embedded directly inside **`hanzod`** and **`luxd`**. Replacing root-privileged observability DaemonSets and host filesystem log scrapers, `hanzo-o11y` reads node and process metrics directly from unprivileged `/proc` interfaces, streams pod logs strictly via the authenticated Kubernetes API `pods/log` endpoint under node-scoped least-privilege RBAC, and ships all metrics, logs, and traces over **native Pure-PQ ZAP (`TLS 1.3 + ML-KEM-1024 + ML-DSA-65`)** with **zero root `/var/log/pods` mounts**, **zero privileged containers**, and **zero sidecar collectors**.

## Motivation

Standard Kubernetes observability stacks (such as Fluent Bit, Promtail, or OpenTelemetry Collector DaemonSets) require mounting `/var/log/pods` and `/var/lib/docker` or `/var/lib/containerd` from the host filesystem as `root` (`uid=0`) — often with `privileged: true` or `CAP_DAC_READ_SEARCH`. That pattern creates three concrete operational and security defects:

1. **Root host-filesystem exposure**: Any parser vulnerability or container breakout inside a log-scraping DaemonSet immediately grants host-wide read access across every tenant's container logs and runtime sockets.
2. **Sidecar and DaemonSet resource overhead**: Running separate Go/C++/JVM log and metric agents on every cluster node consumes hundreds of megabytes of RAM per host and duplicates TLS/PKI lifecycle management.
3. **Unencrypted or classical gRPC/HTTP telemetry transport**: Legacy OTLP/gRPC collectors transmit telemetry over classical TLS or plaintext cluster-internal sockets, violating [HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md) and [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1.

HIP-1499 embeds lightweight, memory-safe Rust telemetry directly into `hanzod` and `luxd` over Pure-PQ ZAP with zero root host mounts.

## Specification

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, and OPTIONAL in this document are to be interpreted as in RFC 2119.

### §1 Embedded Unprivileged Execution Model

1. **Direct embedding in `hanzod` and `luxd`**: Node observability MUST execute via the native Rust `hanzo-o11y` crate linked directly into `hanzod` (cloud/compute nodes) and `luxd` (chain validator nodes). Deploying separate per-node log-scraping DaemonSets or telemetry sidecars is **PROHIBITED** for first-party node telemetry.
2. **Unprivileged OS runtime**: `hanzo-o11y` MUST execute under the unprivileged daemon user with zero elevated Linux capabilities (`CAP_SYS_ADMIN`, `CAP_DAC_READ_SEARCH`, `CAP_SYS_PTRACE` MUST NOT be granted) and `allowPrivilegeEscalation: false`.
3. **Banned host filesystem mounts**: Mounting `/var/log/pods`, `/var/log/containers`, `/var/lib/containerd`, or `/run/containerd/containerd.sock` for log scraping is **FORBIDDEN**.

### §2 Metric and Log Collection Surfaces

| Signal | Permitted Collection Source | Prohibited Source |
| :--- | :--- | :--- |
| **Host & Node Metrics** | Unprivileged read-only `/proc` interfaces (`/proc/stat`, `/proc/meminfo`, `/proc/loadavg`, `/proc/net/dev`, `/proc/diskstats`) and cgroup v2 stat files | Privileged host kernel modules or root scraping agents |
| **Pod / Container Logs** | Authenticated Kubernetes API `GET /api/v1/namespaces/{ns}/pods/{name}/log?follow=true` scoped strictly to `spec.nodeName` | Root `/var/log/pods` or `/var/lib/containerd` hostPath mounts |
| **Process & Inference Spans** | In-process structured ring buffers and local UDS / ZAP telemetry from supervised `hanzo-engine` ([HIP-1498](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)) | Unauthenticated plaintext UDP/HTTP loopback listeners |

### §3 Pure-PQ ZAP Telemetry Transport

1. **Mandatory Tier 1 Pure-PQ ZAP**: All telemetry batches emitted by `hanzo-o11y` MUST be encoded as native ZAP frames and transmitted over Tier 1 Pure-PQ mutual TLS 1.3 (**`ML-KEM-1024`** key exchange + **`ML-DSA-65`** workload certificates, [HIP-1486](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md) §1.1).
2. **Zero gRPC/protobuf dependency**: `hanzo-o11y` MUST NOT link gRPC or classical OTLP/protobuf transport libraries on internal cluster links ([HIP-0120](./hip-0120-zap-native-transport-and-grpc-elimination.md)).
3. **Bounded memory & backpressure**: `hanzo-o11y` MUST enforce hard ring-buffer caps (drop-oldest on sustained collector outage with explicit dropped-record counters) so collector unavailability can NEVER cause OOM pressure or stall `hanzod` / `luxd` consensus paths.

### §4 Node-Scoped Kubernetes RBAC

The service identity used by `hanzo-o11y` for `pods/log` collection MUST be restricted to:
- `verbs: ["get", "list", "watch"]` on `pods` and `pods/log` filtered to the local node (`fieldSelector: spec.nodeName=<this-node>`);
- Zero permissions on `secrets`, `configmaps`, `pods/exec`, `pods/attach`, or mutating cluster verbs.

## Rationale

Embedding `hanzo-o11y` as a small, unprivileged Rust crate inside `hanzod`/`luxd` eliminates an entire fleet of root-privileged DaemonSets, removes `/var/log/pods` hostPath mounts, shares the node's existing Pure-PQ workload certificate lifecycle, and guarantees every metric and log frame travels over FIPS 203/204 encrypted ZAP links.

## Security Considerations

- **Log-injection and tenant attribution**: Streaming logs via the Kubernetes API binds every log stream cryptographically to `(namespace, pod, container, uid)` authenticated by the API server, preventing container symlink-traversal attacks common in `/var/log/pods` scrapers.
- **Telemetry spoofing**: Collector sinks (`apps/o11y`) MUST verify the peer `ML-DSA-65` workload certificate's node identity and strip any untrusted client provenance attributes per [HIP-1493](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md) §1.4.
- **Consensus non-interference**: `hanzo-o11y` runs on dedicated bounded async tasks isolated from `hanzod` Quasar consensus threads; backpressure drops telemetry frames rather than blocking consensus.

## Backwards Compatibility

Downstream O11y dashboards, Datastore schemas, and alert queries ([HIP-0132](./hip-0132-one-telemetry-plane.md), [HIP-1240](./hip-1240-o11y-the-observability-plane.md)) consume the identical canonical metric, log, and trace schemas with zero query breakage while retiring legacy privileged log-collector DaemonSets.

## References

- [HIP-0005: Post-Quantum Security for AI Infrastructure](./hip-0005-post-quantum-security-for-ai-infrastructure.md)
- [HIP-0120: ZAP — Native Transport and gRPC Elimination](./hip-0120-zap-native-transport-and-grpc-elimination.md)
- [HIP-0132: One Telemetry Plane](./hip-0132-one-telemetry-plane.md)
- [HIP-1240: O11y — The Observability Plane](./hip-1240-o11y-the-observability-plane.md)
- [HIP-1486: Post-Quantum Transport, Quasar HA, ZapDB Storage, and Workload Security Standard](./hip-1486-post-quantum-infrastructure-quasar-ha-zapdb-and-workload-standard.md)
- [HIP-1493: HMEM and .mem — Pure-PQ ML-DSA-65 Provenance](./hip-1493-hmem-pq-provenance-quote-gate-and-mif.md)
- [HIP-1498: Zero-Raft Native hanzod Quasar HA and Hot-Swappable Bare-Metal hanzo-engine Supervision](./hip-1498-native-hanzod-quasar-ha-and-child-engine-supervision.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
