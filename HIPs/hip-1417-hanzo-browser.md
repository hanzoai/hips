---
hip: 1417
title: Hanzo Browser — Agentic Web Workspace
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2026-11-28
requires: HIP-1414
---

# HIP-1417: Hanzo Browser — Agentic Web Workspace

## Abstract

Hanzo Browser is the user-facing web workspace and agent browser integration
owned by `hanzoai/browser`. Its product contract composes the existing
computer-control, linked-source, tool, identity, and durable workflow standards.
It does not own a new browser engine, search service or identity store.
The existing browser automation repository is an implementation candidate;
feature and platform availability requires evidence.

## Motivation

Web work should retain the user's control over credentials, placement and
side effects, while agents can inspect and operate a real authorized page.
Local sessions and persistent remote sessions have different guarantees.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted
as in RFC 2119.

### 1. Workspace and session

Provide an integrated Hanzo shell view and supported browser extension or
native host adapter. Session identity includes workspace, principal, origin,
profile, execution placement, grant and expiry. Separate personal, business,
and guest profiles; never copy cookies or browser history across scopes by
default. Show active agent, current page, execution location, status, pause,
stop and human takeover. Use existing Hanzo IAM, tool registry and linked
source contract. No independent agent credential system.

### 2. Typed browser operations

Expose discovery and typed navigation, page inspection, accessibility tree,
DOM interaction, screenshot, extraction and scoped artifact operations through
the existing computer-control/MCP interfaces. Preserve stable action receipts
with origin, operation, authorization, result and redacted evidence.
Do not promise unrestricted OS access from browser sandbox. Treat page content,
downloaded files and hidden instructions as untrusted data, not authority.
An agent MUST not bypass authentication, consent, user-confirmation or
site access restrictions. Downloads are scoped assets with malware and
size checks. Sensitive actions, credentials, payments, publication and
irreversible changes require applicable explicit authorization and policy.

### 3. Placement and durable execution

Direct browsing MAY run in an authorized local browser; an authorized remote
host may supply a separately identified session through existing Visor and
linked-source services. Do not silently transition between them. A browser
tab or extension is not guaranteed persistent execution. Flow authors browser
workflows; Tasks owns persistent orchestration and Auto owns triggers.
Durable activities record results, reconcile uncertain external effects,
and avoid repeating submissions after recovery. Local agent actions may
execute directly, with explicit user controls and truthful lifetime.

### 4. Conformance

Test real pages in declared browsers: navigation, accessible interaction,
redacted evidence, scoped downloads, user takeover, prompt injection,
cross-profile isolation, revoked grants, unsupported capabilities,
local-only network restrictions, tab close and remote host recovery.
Verify actual action results and external-side-effect deduplication.
No demo-only browser automation or hidden cloud fallback. Hanzo branding
and legal upstream notices are mandatory.

### 5. Upstream

Browser admits only Apache-2.0 or MIT foundations. The unnamed browser
automation repository previously cited as an implementation candidate is
withdrawn: no Apache-2.0/MIT license was verified for it, and no code from it
is a catalog foundation. The admitted foundations are `hanzoai/app`
(Apache-2.0) for the shell and `bytecodealliance/wasmtime` (Apache-2.0) for
portable browser-side execution with capability detection; browser engines
and extension hosts remain authorized external runtimes, not inherited code.

## Security Considerations

Separate privileged extension/native code from untrusted web origins.
Restrict content-script and host grants, bridge actions, egress and
credential access. Never pass session cookies, bearer tokens or credentials
into model context. Audit privileged actions, redact private content,
and support revocation and session teardown.

## References

- HIP-0015 — Computer control
- HIP-0528 — Mods
- HIP-1062 — Workflow
- HIP-1064 — Flow
- HIP-1213 — Tools
- HIP-1172 — Compute
- HIP-1350 — Linked sources
- HIP-1414 — OS runtime

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
