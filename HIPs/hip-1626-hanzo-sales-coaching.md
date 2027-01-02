---
hip: 1626
title: Hanzo Sales Coaching — Application Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2027-01-01
requires: HIP-1418, HIP-1600
---

# HIP-1626: Hanzo Sales Coaching — Application Standard

## Abstract

Hanzo Sales Coaching (`hanzo-apps/sales-coaching`) is application #61 of the Hanzo 99 Professional Applications suite (Clients and operations). Consented call review, local transcript analysis, scorecards, and playbook feedback. This draft defines the canonical application standard and candidate upstream foundation; it is not a fork receipt or a claim of production availability.

## Specification

### 1. Product Boundary & Candidate Foundation

- **Canonical Repository:** `git@git.hanzo.zt:hanzo-apps/sales-coaching.git`
- **Canonical Spec:** `HIP-1626` (Catalog umbrellas: `HIP-1418`, `HIP-1600`)
- **Suite / Category:** Clients and operations
- **Implementation Route:** `B` (`F` = Fork, `E` = Engine integration, `B` = Build on shared components)
- **Candidate Upstream:** [LiveKit + Candle](https://github.com/livekit/livekit) (`GA/RD`)
- **Scope:** Consented call review, local transcript analysis, scorecards, and playbook feedback.

### 2. Licensing, Provenance & Isolation

- Original Hanzo code MUST be dual-licensed `Apache-2.0 OR MIT` with catalog/schema versions strictly at `1.0.0` (`<= 1.0`).
- Upstream code, transitive dependencies, fonts, assets, and codecs MUST pass `cargo-deny` / `go-licenses`, `syft`, `osv-scanner`, and trademark replacement review before release.
- Persistent storage MUST be strictly scoped by `orgId + userId`, operate offline-first with open export/import, and report only verified operational state.

### 3. Application, CLI & MCP Contract

- Core operations MUST be exposed through typed, permission-checked, versioned command contracts shared across native GUI, web `@hanzo/app`, CLI, and MCP without requiring mouse-emulation workarounds.
