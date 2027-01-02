---
hip: 1651
title: Hanzo Test Plans — Application Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2027-01-01
requires: HIP-1418, HIP-1600
---

# HIP-1651: Hanzo Test Plans — Application Standard

## Abstract

Hanzo Test Plans (`hanzo-apps/test-plans`) is application #95 of the Hanzo 99 Professional Applications suite (Professional tools). Executable BDD test plans, release sign-off matrices, and defect traceability. This draft defines the canonical application standard and candidate upstream foundation; it is not a fork receipt or a claim of production availability.

## Specification

### 1. Product Boundary & Candidate Foundation

- **Canonical Repository:** `git@git.hanzo.zt:hanzo-apps/test-plans.git`
- **Canonical Spec:** `HIP-1651` (Catalog umbrellas: `HIP-1418`, `HIP-1600`)
- **Suite / Category:** Professional tools
- **Implementation Route:** `E` (`F` = Fork, `E` = Engine integration, `B` = Build on shared components)
- **Candidate Upstream:** [Godog](https://github.com/cucumber/godog) (`GM`)
- **Scope:** Executable BDD test plans, release sign-off matrices, and defect traceability.

### 2. Licensing, Provenance & Isolation

- Original Hanzo code MUST be dual-licensed `Apache-2.0 OR MIT` with catalog/schema versions strictly at `1.0.0` (`<= 1.0`).
- Upstream code, transitive dependencies, fonts, assets, and codecs MUST pass `cargo-deny` / `go-licenses`, `syft`, `osv-scanner`, and trademark replacement review before release.
- Persistent storage MUST be strictly scoped by `orgId + userId`, operate offline-first with open export/import, and report only verified operational state.

### 3. Application, CLI & MCP Contract

- Core operations MUST be exposed through typed, permission-checked, versioned command contracts shared across native GUI, web `@hanzo/app`, CLI, and MCP without requiring mouse-emulation workarounds.
