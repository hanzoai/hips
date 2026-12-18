---
hip: 1494
title: ZAP Streaming at the Gateway Boundary
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-18
requires: HIP-0120, HIP-1127, HIP-1486
---

# HIP-1494: ZAP Streaming at the Gateway Boundary

## Abstract

The gateway authenticates requests and forwards typed operations to an allowlisted ZAP backend. A browser may still send JSON.

## Motivation

Buffering an event stream until EOF hides the first event. Counting middleware calls can also hide a duplicate charge.

## Specification

1. Apply CORS, body limits, forged-header stripping, rate limiting, IAM policy and any billing decision at one boundary. Verify a single charge across retries with an operation ID.
2. Capture the backend wire format for each migrated operation. Require typed request, response and stream frames. Record browser conversion separately.
3. For the pure profile require MLKEM1024 and an ML-DSA certificate chain. Test classical leaf, classical CA and hybrid rejection. Reject downgrade.
4. Send two events with a controlled inter-event delay. The client MUST receive the first before the second is produced. Record first byte and first event separately.
5. Exercise a slow reader, mid-stream cancellation, connection reuse and an upgrade. Bound buffered bytes and verify the next request succeeds.
6. Compare matched load and payload distributions. Record topology, connection reuse and concurrency. Treat combined topology and codec changes as one intervention.

**Evidence record.** The following nine fields MUST accompany a claim. Unavailable measurements
MUST be marked unknown. A missing required check blocks promotion.

`revision`, `topology`, `profile`, `payload_digest`, `concurrency`, `requests_per_second`, `latency_us`, `first_event_us`, `failures`.

The native forge contains `hanzoai/gateway` #70 at `e6bfbd8` (see `edge/edge_test.go`)
and `hanzoai/ingress` #32 at `25dd5599f` (see `pkg/server/service/zap_backend_test.go`).
A reported Go 1.27.1 arm64 comparison measured 5,171 vs 17,265 requests/s, p50 178 vs 52 µs,
p99 500 vs 128 µs and first event 51,256 vs 52 µs. The browser conversion arm reported
18,592 requests/s. Raw samples, workload parity and live route coverage are outstanding.
These figures cannot establish a fleet-wide speedup or a production rollout.
