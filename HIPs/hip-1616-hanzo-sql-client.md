---
hip: 1616
title: Hanzo SQL Client — Application Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2027-01-01
requires: HIP-1418, HIP-1600
---

# HIP-1616: Hanzo SQL Client — Application Standard

## Abstract

Hanzo SQL Client (`hanzo-apps/sql-client`) is application #42 of the Hanzo 99 Professional Applications suite (Development and publishing). Native SQL browser and query workbench for PostgreSQL, SQLite, ClickHouse, and DataFusion. This draft defines the canonical application standard and candidate upstream foundation; it is not a fork receipt or a claim of production availability.

## Specification

### 1. Product Boundary & Candidate Foundation

- **Canonical Repository:** `git@git.hanzo.zt:hanzo-apps/sql-client.git`
- **Canonical Spec:** `HIP-1616` (Catalog umbrellas: `HIP-1418`, `HIP-1600`)
- **Suite / Category:** Development and publishing
- **Implementation Route:** `F` (`F` = Fork, `E` = Engine integration, `B` = Build on shared components)
- **Candidate Upstream:** [DFox](https://github.com/0xataru/dfox) (`RA`)
- **Scope:** Native SQL browser and query workbench for PostgreSQL, SQLite, ClickHouse, and DataFusion.

### 2. Licensing, Provenance & Isolation

- Original Hanzo code MUST be dual-licensed `Apache-2.0 OR MIT` with catalog/schema versions strictly at `1.0.0` (`<= 1.0`).
- Upstream code, transitive dependencies, fonts, assets, and codecs MUST pass `cargo-deny` / `go-licenses`, `syft`, `osv-scanner`, and trademark replacement review before release.
- Persistent storage MUST be strictly scoped by `orgId + userId`, operate offline-first with open export/import, and report only verified operational state.

### 3. Application, CLI & MCP Contract

- Core operations MUST be exposed through typed, permission-checked, versioned command contracts shared across native GUI, web `@hanzo/app`, CLI, and MCP without requiring mouse-emulation workarounds.
