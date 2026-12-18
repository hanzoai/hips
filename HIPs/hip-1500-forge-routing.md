---
hip: 1500
title: Native Forge Routing and Migration Checks
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-18
requires: HIP-0135, HIP-1232, HIP-1486
---

# HIP-1500: Native Forge Routing and Migration Checks

## Abstract

Use the Hanzo forge for verified repository paths. Registry selection and Go module privacy are separate decisions.

## Motivation

An organization inventory can contain empty mirrors. Global rewrites can hide a missing branch or override a contributor’s existing credentials.

## Specification

1. List namespaces with `python3 scripts/forge-route.py` from the HIP repository. This reads `hanzo git activity -o json` and rejects incomplete inventories.
2. For each approved owner/repository, compare the expected commit and required tags with the native forge. A readable HEAD proves reachability only.
3. Generate an isolated include with `python3 scripts/forge-route.py hanzoai/gen hanzoai/hips > "$tmp/routes"` in a fresh temporary directory. A failed probe MUST abort use.
4. Check the effective URL with `git -c include.path="$tmp/routes" ls-remote --get-url https://github.com/hanzoai/gen.git`. Expect `git@ssh.hanzo.ai:hanzoai/gen.git`. Use the same include for the operation.
5. The three source forms are HTTPS, scp-style SSH and ssh://git@github.com/ with a .git suffix. Git rewrites prefixes. Use explicit native URLs for ambiguous names or suffixless URLs. Remove the include to revert.
6. Preserve existing Git and GOPRIVATE settings. Use approved private module prefixes only. Verify native CI, signed OCI digests at oci.hanzo.ai and rollback artifacts before retiring a mirror.

**Evidence record.** The following nine fields MUST accompany a claim. Unavailable measurements
MUST be marked unknown. A missing required check blocks promotion.

`owner`, `repository`, `source_ref`, `expected_oid`, `observed_oid`, `transport`, `ci_receipt`, `image_digest`, `rollback_ref`.

Run `python3 scripts/test-forge-route.py` offline. The script never writes global config.
The 2026-12-18 activity response listed 127 organizations. Eleven reported at least
one empty repository. Inventory membership alone cannot certify a redirect. SSH host
aliases can resolve differently inside and outside the fleet.
