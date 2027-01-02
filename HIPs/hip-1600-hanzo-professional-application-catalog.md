---
hip: 1600
title: Hanzo Professional Application Catalog & Native Rust/Go Foundation Standard
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2027-01-01
requires: HIP-1418
---

# HIP-1600: Hanzo Professional Application Catalog & Native Rust/Go Foundation Standard

## Abstract

HIP-1600 binds the 99 Hanzo professional applications under `hanzo-apps/*` to their canonical HIP identifiers (44 existing HIPs plus `HIP-1601`–`HIP-1655`), establishing shared native Rust client/engine and Go service standards, strict `Apache-2.0 OR MIT` licensing, and `1.0.0` catalog schemas.

## Specification

1. **Canonical Namespaces:** Shared OS/launcher/runtime/SDK repositories live under `hanzoai/*` (`hanzoai/launcher`, `hanzoai/app-sdk`, `hanzoai/app-runtime`, `hanzoai/app-registry`). Each professional application owns one dedicated repository under `hanzo-apps/<slug>` (and storefront metadata in `hanzo-apps/store`).
2. **Non-Destructive Continuity:** Existing repositories in `hanzo-apps/*` are preserved and compared side-by-side before any upstream replacement.
3. **Licensing & Provenance:** Every upstream candidate MUST pass `cargo-deny`, `go-licenses`, `syft`, `osv-scanner`, branding/trademark stripping, and native build verification before adoption.
4. **MCP, CLI & Offline Parity:** Every application MUST expose typed, permission-checked operations across GUI, CLI, and MCP, scope state by `orgId + userId`, and never display simulated operational badges.
