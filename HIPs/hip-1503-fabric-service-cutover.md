---
hip: 1503
title: Service Identity and Fabric Cutover
author: Hanzo AI
type: Standards Track
category: Security
status: Draft
created: 2026-12-18
requires: HIP-0119, HIP-1482, HIP-1486
---

# HIP-1503: Service Identity and Fabric Cutover

## Abstract

Migrate one service dependency at a time from a cross-namespace DNS name to an authenticated fabric route.

## Motivation

A successful dial does not establish the peer’s identity, tenant scope, authorization or ability to survive a replica loss.

## Specification

1. Inventory callers, destinations, protocols, timeouts, tenant boundaries and rollback owners. Capture a baseline before any change.
2. Bind a logical service to authorized workload identities. Deny missing, expired, cross-tenant and wrong-service credentials before dispatch.
3. Compare a read-only canary with the old path. Never shadow writes or charge twice. Reject unauthenticated fallback.
4. Test streaming cancellation, drain, readiness and one unavailable node. Quasar consensus protects committed state. Clients still need healthy endpoint selection and bounded retries.
5. Check immutable asset success responses separately from errors. Require no-store on errors, retain prior hashed assets through rollback and verify login, chat and module loads with Origin.
6. Roll forward only after conformance and latency checks. Restore the prior authenticated route on regression. Retire DNS dependencies only after observing zero remaining callers.

**Evidence record.** The following nine fields MUST accompany a claim. Unavailable measurements
MUST be marked unknown. A missing required check blocks promotion.

`caller`, `service`, `identity_policy`, `protocol`, `baseline`, `canary`, `failover`, `rollback`, `decision`.

This is a migration protocol. No cluster-wide DNS deletion or live failover is asserted.
Record the decision and test traces against the deployment revision.
