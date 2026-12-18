---
hip: 1497
title: Embedded Capability Memory and RPC Measurement
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-18
requires: HIP-0122, HIP-1105, HIP-1145
---

# HIP-1497: Embedded Capability Memory and RPC Measurement

## Abstract

Measure the incremental memory and invocation cost of embedding a capability in a shared host.

## Motivation

Shared pages, idle connections and different sets of capabilities can dominate a process comparison.

## Specification

1. Pin host, compiler, binary, workload and capability set for both arms. Record the number of processes.
2. Measure proportional set size across all participating processes with one sampling method. Include the shared host exactly once.
3. Capture cold, idle, warm, peak and post-release samples. State the warm-up and reclamation intervals.
4. After draining work, record retained goroutines, idle SQL connections and pending streams. Repeat cycles to check growth.
5. Measure the same operation over socket HTTP and in-process ZAP with identical policy and payload. Include allocations, bytes, percentiles and errors.
6. Report estimates separately. Only compare measured totals over matched arms. Require repeated trials and raw observations before publishing a percentage.

**Evidence record.** The following nine fields MUST accompany a claim. Unavailable measurements
MUST be marked unknown. A missing required check blocks promotion.

`build`, `host`, `capabilities`, `phase`, `pss_mib`, `goroutines`, `idle_sql`, `rpc_samples`, `errors`.

The reported arm64 vmmap series for 27 public capabilities was 41.4, 109.6, 103.6,
139.1 and 122.2 MiB. The five private capabilities had four readings (43.5, 78.5,
80.3 and 71.0 MiB). No missing phase is inferred. The prior 2,117 and 555 MiB
figures were estimates. The reported `pref.own` p50/p99 was 60.54/127.29 µs over
HTTP and 4.75/13.50 µs in process, with 125 vs 23 allocations. These observations
do not establish a measured 96% fleet saving.
