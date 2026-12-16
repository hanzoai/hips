---
hip: 1400
title: Hanzo OS Conformance & Specification Manifest
author: Hanzo AI Team
type: Standards Track
category: Core
status: Draft
created: 2026-11-19
requires: HIP-0000, HIP-0119, HIP-0135, HIP-0139
---

# HIP-1400: Hanzo OS Conformance & Specification Manifest

## Abstract

This HIP defines the **Hanzo OS Conformance Protocol** and the machine-readable specification manifest (`standard.json`) hosted in `hanzoai/hips`. It establishes how the Hanzo OS specification layer declares its normative HIP set, how each runtime component (Harness, Agent Engine, Sandbox, Model Router, Evidence) advertises its implemented interfaces and versions, and how automated conformance suites gate promotion across layers.

## Motivation

Hanzo OS spans multiple decoupled repositories—Harness (`hanzoai/kata`), Agent Engine (`hanzoai/gen`), Coding Agent (`hanzoai/dev`), Sandbox (`hanzoai/visor`), Model Router (`hanzoai/enso`), and Evidence/Research (`hanzoai/audit`, `hanzoai/research`). Without a machine-readable specification manifest and enforceable conformance contract:

- Components drift silently on schema versions, wire formats, and capability semantics.
- Automated evolutionary pipelines (HIP-1401) cannot verify whether a mutated candidate still satisfies cross-layer invariants before running expensive evaluations.
- Operators lack a single deterministic artifact that maps a Hanzo OS release version to the exact set of normative HIPs and conformance suites governing it.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. Root Specification Manifest (`standard.json`)

The `hanzoai/hips` repository MUST maintain a machine-readable manifest at its repository root named `standard.json`.

#### 1.1 Required Fields

`standard.json` MUST be a valid UTF-8 JSON object containing the following top-level fields:

```json
{
  "schema_version": "2.0.0",
  "name": "Hanzo OS Specification",
  "version": "1.3.0",
  "hips": ["0000", "1400", "1401", "1402", "1403"],
  "layers": {
    "specification": {
      "repository": "hanzoai/hips",
      "hips": ["0000", "1400"]
    },
    "harness": {
      "repository": "hanzoai/kata",
      "hips": ["1400", "1401"]
    },
    "engine": {
      "repository": "hanzoai/gen",
      "hips": ["1330", "1400"]
    },
    "sandbox": {
      "repository": "hanzoai/visor",
      "hips": ["0053", "0123", "1172"]
    },
    "evidence": {
      "repository": "hanzoai/audit",
      "hips": ["1103", "1334", "1402"]
    },
    "research": {
      "repository": "hanzoai/research",
      "hips": ["1145", "1334", "1401", "1403"]
    }
  },
  "architecture": {
    "master_hip": "0000",
    "status": "living-map",
    "layers": [
      {"id": "hanzo", "name": "hanzo — Open Intelligence", "owns": "Customer-facing intelligence ecosystem and economic architecture", "hips": ["0000", "1418", "1472", "1473", "1474"]},
      {"id": "hanzo-os", "name": "hanzo os", "owns": "One runtime environment with PersonalOS and BusinessOS profiles", "hips": ["1414", "1400", "0528", "0504", "1415"]},
      {"id": "application-environment", "name": "Application environment", "owns": "hanzo app, hanzo bot, hanzo team and the 97-application catalog", "hips": ["1418", "1107", "1048", "1419", "0528"]},
      {"id": "economic-production", "name": "Economic production", "owns": "hanzo dev, hanzo science, hanzo cyber and hanzo commerce", "hips": ["1330", "1404", "1403", "0054", "0210", "1343", "1220", "0018"]},
      {"id": "knowledge", "name": "Knowledge", "owns": "hanzo business graph, typed schemas, memory and permissioned context", "hips": ["0522", "1198", "1260", "0526", "0026", "0527"]},
      {"id": "intelligence", "name": "Intelligence", "owns": "Jin, Enso, Kai, Zen, Sekai, agents, tools and events", "hips": ["0511", "0003", "0510", "1332", "0039", "0007", "0009", "0010", "0300", "1213", "0132", "1190", "1347"]},
      {"id": "execution", "name": "Execution", "owns": "hanzo cloud, inference, compute, storage and sandboxes", "hips": ["0117", "1230", "0043", "0121", "1342", "1343", "1325", "1104", "1165", "1337", "1146"]},
      {"id": "coordination", "name": "Coordination", "owns": "hanzo network, verification and proposed settlement", "hips": ["0024", "0001", "0096", "1472", "0097", "1173"]}
    ],
    "dependency_direction": ["Identity, tenancy, authorization, secrets and audit apply at every boundary."],
    "maturity_rule": "HIP status, runtime implementation fields, conformance tests, release artifacts and deployment receipts are separate evidence classes."
  }
}
```

- `schema_version` (string): SemVer version of the manifest schema itself.
- `name` (string): Canonical specification name (`"Hanzo OS Specification"`).
- `version` (string): SemVer version of the Hanzo OS specification release.
- `hips` (array of strings): Zero-padded 4-digit HIP identifiers belonging to this specification release. Every entry MUST resolve to an existing file in `HIPs/`.
- `layers` (object): Map of canonical Hanzo OS architectural layers to their public repository (`hanzoai/*` per HIP-0135) and governing HIP identifiers.

#### 1.2 Master architecture and reconciliation projections

`standard.json.architecture` MUST identify HIP-0000 as the living master map and
MUST preserve the eight canonical layers: hanzo, hanzo os, application
environment, economic production, knowledge, intelligence, execution and
coordination. The existing `layers` object remains the OS component-conformance
map; the architecture projection does not claim that every layer is implemented.

`hip-reconciliation.json` MUST inventory every HIP, its recorded runtime status,
architecture assignment and outstanding applicability-aware review issue.
`traceability-catalog.json` MUST link invariants to owning HIPs, implementations,
contracts, tests, releases, documentation, publications and measurement. These
inventories are specification-health projections, not conformance receipts.
Promotion still requires the component manifests and structured evidence defined
below.

### 2. Component Conformance Manifest

Every Hanzo OS runtime component conforming to this specification MUST expose a component manifest (`hanzo-standard.json` at its repository root and/or served at `/.well-known/hanzo-standard.json` for networked services) containing:

- `spec_version`: The target `standard.json` SemVer version.
- `component`: Canonical layer and component name (e.g., `harness/kata`, `engine/gen`, `sandbox/visor`).
- `version`: Component SemVer release version.
- `implemented_hips`: Array of `{ "hip": "NNNN", "version": "X.Y.Z", "status": "conformant" | "partial" }` entries.
- `capabilities`: Optional list of capability identifiers registered under HIP-0139.

### 3. Semantic Versioning & Compatibility

All Hanzo OS interfaces and manifests MUST follow Semantic Versioning 2.0.0:

- **MAJOR** increments indicate breaking changes to wire formats, required fields, or normative invariants.
- **MINOR** increments indicate backward-compatible additions (new optional fields, new endpoints, new conformance checks).
- **PATCH** increments indicate clarifications or bug fixes that do not alter normative behavior.

A component claiming conformance to specification version `MAJOR.MINOR.PATCH` MUST pass all normative conformance tests defined for `MAJOR.MINOR.*`.

### 4. Conformance Verification & Promotion Gates

1. Conformance suites MUST be deterministic, reproducible, and executable inside an isolated Sandbox (`hanzoai/visor`) without external network access.
2. Any candidate artifact (human-authored or produced by an evolutionary loop under HIP-1401) MUST pass its layer's normative conformance suite before entering qualification or production promotion.
3. Conformance results MUST be emitted as structured Evidence records (HIP-1103) referencing the exact commit digest of `standard.json`, the component artifact digest, and the test suite digest.

### 5. Runtime profiles and scoped conformance

HIP-1414 owns the distribution and runtime profiles (native, web, Linux
compatibility, desktop, edge and network) of `hanzoai/os`. Add the runtime
layer to the manifest as a separately conforming component. An additive
profile does not require unrelated components to implement a guest kernel.
A component manifest claiming the OS runtime MUST state its supported
profile identifiers, platform and browser/device matrix, artifact digests
and conformance evidence. A partially implemented profile MUST report
partial support and MUST NOT inherit another profile's status.

The app shell and personalization contract remains HIP-0528, the rendering
contract HIP-0504, the web frontend compiler and static delivery contract
[HIP-0115](./hip-0115-hanzo-frontend-delivery.md) (`hanzoai/spa` deterministic
builds and digest-pinned release artifacts), and each product owns its own HIP.
Profile-specific acceptance includes local-only execution, recovery, security,
reproducible build and truthful placement; an unsupported profile never becomes
conformant by falling back to another profile without consent. Native mobile
and OS-image toolchains remain documented exceptions under HIP-0115 §6.

### 6. Evolutionary scientific research conformance profile

A component claiming Phase II conformance MUST pin HIP-1401/1403 and HIP-1334 revisions and report test evidence for its specific role: shared SDK parity and canonical genomes; controller recovery and fencing; dataset custody and sealed evaluation; resource accounting; native runtime qualification; typed executable sandbox; or Science evidence projection. Report partial support explicitly. A complete campaign conformance receipt binds all roles, versioned artifacts, test results, and the applicable release gate. The existence of a HIP, manifest entry, pilot result or passing unit tests alone MUST NOT be interpreted as deployed end-to-end conformance. No candidate or meta-controller may rewrite this profile or the verification authority.


### 7. Native backend conformance profile

A first-party release claiming native backend conformance (HIP-1414)
MUST provide evidence for its actual installed artifact and supported
platform: clean-machine start without Node.js or Python installed; process
tree and executable identities proving no mandatory Node/Python backend
or standalone Base server; hanzod lifecycle and embedded Cloud/Base
functional persistence; registered REST/ZAP parity; local-only no-egress
execution; denied cross-tenant, filesystem, network and credential access;
worker crash recovery, upgrade and rollback. For Bot, also prove native
channel and run lifecycle parity (HIP-1107). Exercise both permitted and
denied effects from shell-first and structured agent tool profiles; a model
benchmark cannot substitute for isolation testing.

Report profile-level partial or unavailable states and any transitional
legacy workers explicitly. A migration build that still requires such a
worker cannot claim native backend conformance. Link evidence to artifact,
configuration, platform and test digests. No unsupported profile inherits
another profile's passing result.

## Rationale

Centralizing the specification manifest as `standard.json` in `hanzoai/hips` preserves the single-source-of-truth invariant established across the HIP corpus (`vocabulary.json`, `HIPs/*.md`) while giving automated Harness, Engine, and Evolution tooling a stable, parseable contract. Separating the root specification manifest from per-component conformance manifests avoids coupling the specification repository to individual component release cadences.

## Security Considerations

- **Manifest Integrity**: Tooling consuming `standard.json` or component manifests SHOULD verify cryptographic commit signatures or content digests so an attacker cannot silently downgrade conformance requirements or disable mandatory checks.
- **Public Boundary**: All schemas and conformance suites referenced by `standard.json` MUST be public (HIP-0135). Private holdout evaluation datasets used for Level 1/Level 2 fitness scoring (HIP-1401) are kept separate from public interface conformance suites to prevent overfitting or benchmark contamination.

## References

- HIP-0000 — Hanzo AI Architecture & Framework
- [HIP-0115](./hip-0115-hanzo-frontend-delivery.md) — Hanzo Frontend Delivery
- HIP-0119 — Hanzo Service Conventions
- HIP-0135 — What Is Public
- HIP-0139 — Capability
- HIP-1103 — Audit Tamper-Evident Trail
- HIP-1401 — Evolutionary Candidate & Population Protocol

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
