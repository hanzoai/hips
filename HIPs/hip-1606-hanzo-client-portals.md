---
hip: 1606
title: Hanzo Client Portals — Application Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2027-01-01
requires: HIP-1418, HIP-1600
---

# HIP-1606: Hanzo Client Portals — Application Standard

## Abstract

Hanzo Client Portals (`hanzo-apps/client-portals`) is application #18 of the Hanzo 99 Professional Applications suite (Workspace and collaboration). Org-isolated external client workspaces sharing deliverables, approvals, and status. This draft defines the canonical application standard and candidate upstream foundation; it is not a fork receipt or a claim of production availability.

## Specification

### 1. Product Boundary & Candidate Foundation

- **Canonical Repository:** `git@git.hanzo.zt:hanzo-apps/client-portals.git`
- **Canonical Spec:** `HIP-1606` (Catalog umbrellas: `HIP-1418`, `HIP-1600`)
- **Suite / Category:** Workspace and collaboration
- **Implementation Route:** `B` (`F` = Fork, `E` = Engine integration, `B` = Build on shared components)
- **Candidate Upstream:** [Ent](https://github.com/ent/ent) (`GA`)
- **Scope:** Org-isolated external client workspaces sharing deliverables, approvals, and status.

### 2. Licensing, Provenance & Isolation

- Original Hanzo code MUST be dual-licensed `Apache-2.0 OR MIT` with catalog/schema versions strictly at `1.0.0` (`<= 1.0`).
- Upstream code, transitive dependencies, fonts, assets, and codecs MUST pass `cargo-deny` / `go-licenses`, `syft`, `osv-scanner`, and trademark replacement review before release.
- Persistent storage MUST be strictly scoped by `orgId + userId`, operate offline-first with open export/import, and report only verified operational state.

### 3. Application, CLI & MCP Contract

- Core operations MUST be exposed through typed, permission-checked, versioned command contracts shared across native GUI, web `@hanzo/app`, CLI, and MCP without requiring mouse-emulation workarounds.
