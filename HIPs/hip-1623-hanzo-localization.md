---
hip: 1623
title: Hanzo Localization — Application Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2027-01-01
requires: HIP-1418, HIP-1600
---

# HIP-1623: Hanzo Localization — Application Standard

## Abstract

Hanzo Localization (`hanzo-apps/localization`) is application #53 of the Hanzo 99 Professional Applications suite (Development and publishing). Translation memory, string catalogs, review states, and CI bundle exports. This draft defines the canonical application standard and candidate upstream foundation; it is not a fork receipt or a claim of production availability.

## Specification

### 1. Product Boundary & Candidate Foundation

- **Canonical Repository:** `git@git.hanzo.zt:hanzo-apps/localization.git`
- **Canonical Spec:** `HIP-1623` (Catalog umbrellas: `HIP-1418`, `HIP-1600`)
- **Suite / Category:** Development and publishing
- **Implementation Route:** `E` (`F` = Fork, `E` = Engine integration, `B` = Build on shared components)
- **Candidate Upstream:** [Go i18n](https://github.com/nicksnyder/go-i18n) (`GM`)
- **Scope:** Translation memory, string catalogs, review states, and CI bundle exports.

### 2. Licensing, Provenance & Isolation

- Original Hanzo code MUST be dual-licensed `Apache-2.0 OR MIT` with catalog/schema versions strictly at `1.0.0` (`<= 1.0`).
- Upstream code, transitive dependencies, fonts, assets, and codecs MUST pass `cargo-deny` / `go-licenses`, `syft`, `osv-scanner`, and trademark replacement review before release.
- Persistent storage MUST be strictly scoped by `orgId + userId`, operate offline-first with open export/import, and report only verified operational state.

### 3. Application, CLI & MCP Contract

- Core operations MUST be exposed through typed, permission-checked, versioned command contracts shared across native GUI, web `@hanzo/app`, CLI, and MCP without requiring mouse-emulation workarounds.
