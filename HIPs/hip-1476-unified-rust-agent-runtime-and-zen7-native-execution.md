---
hip: 1476
title: Unified Rust Agent Runtime, Shell-First Execution, and Zen 7 Native Weights
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-05
requires: HIP-0015, HIP-0300, HIP-1146, HIP-1414, HIP-1474
---

# HIP-1476: Unified Rust Agent Runtime, Shell-First Execution, and Zen 7 Native Weights

## Abstract

This proposal eliminates the *tabula rasa* agent pattern across the Hanzo ecosystem. Instead of injecting 20,000–30,000 tokens of tool schemas, repository documentation, and policy prompts on every turn, **Zen 7** trains directly on a single, frozen, cross-platform **Rust execution runtime** (`hanzo-runtime` / `hanzo-mcp` crate) so the model experiences one unified computer environment rather than disconnected API wrappers.

The architecture rests on seven normative pillars:

1. **One native Rust execution runtime** across macOS, Windows, Linux, Hanzo Dev, Hanzo Desktop, CLI, and cloud sandboxes — eliminating Python MCP and Node/Playwright sidecars from the internal hot path.
2. **One primary shell interface (`exec`)** for general-purpose agents, backed by persistent PTY sessions and the `hanzo` CLI on `PATH`.
3. **Native computer and browser control** compiled directly into that Rust runtime (native OS input/capture + native Chrome DevTools Protocol over WebSocket and ZAP extension bridge).
4. **MCP as an external interoperability edge only** — internal Hanzo agents invoke the Rust runtime in-process or over ZAP without MCP schema/JSON-RPC overhead; `hanzo mcp` remains the stdio/HTTP adapter for external IDE/agent clients ([HIP-0300](./hip-0300-unified-mcp.md)).
5. **Procedural knowledge trained into Zen 7 weights** — the Hanzo stack, CLI, OS idioms, ZAP, IAM, KMS, browser/GUI control, and verification workflows live in model weights via SFT and RLVR over real Rust-runtime trajectories.
6. **Expandable neural memory** — parametric/LoRA adapters and indexed retrieval (`hanzo-memory`, `hanzo-trigram`) absorb new tools, orgs, and evolving repositories without retraining Zen 7 base weights.
7. **Runtime-enforced permissions** — security, sandboxing, secret redaction/injection, and policy (`allow`/`ask`/`deny`) are enforced by Rust code and the microVM sandbox ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R3), never delegated to model system prompts.

## Motivation

Prompting frontier models as *tabula rasa* generalists creates four compounding failures:

1. **Context tax**: 37+ flat tool JSON schemas plus `LLM.md` manuals burn 15k–30k input tokens before the agent reads a single user file.
2. **Runtime fragmentation**: Maintaining parallel tool implementations in Python (`python-sdk/pkg/hanzo-tools-*`), TypeScript (`mcp/src/tools`), and Rust (`mcp/rust/src/tools`), plus spawning `node` + Playwright and `osascript`/`powershell`/`xdotool`, causes cross-platform drift and latency spikes.
3. **False security**: Telling a model "never leak secrets" or "never run destructive commands" in prose fails under prompt injection and long-horizon drift. Enforcement MUST live below the model in the runtime.
4. **Unnecessary restriction**: Boxing agents into rigid micro-tools slows them down on novel engineering tasks, whereas pure shell-only agents lose structured access to signed-in browser sessions, <5 ms OS GUI control, and secret-isolated cloud calls.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. Single Native Rust Execution Runtime

1. `hanzo-mcp` (Rust workspace in `hanzoai/mcp/rust`, linkable as `libhanzo_mcp` / `hanzo-runtime`) MUST be the single authoritative implementation of local execution, filesystem/trigram search, native computer control, native browser CDP/ZAP control, and cloud forwarding.
2. Python (`hanzoai/python-sdk`) and TypeScript (`@hanzo/mcp`) packages MAY wrap or launch the native Rust binary or forward to `/v1/mcp`, and MUST NOT introduce divergent local tool behavior.
3. All internal Hanzo surfaces (`hanzo` CLI, `hanzo dev`, Hanzo Desktop, Hanzo OS [HIP-1414](./hip-1414-hanzo-os-runtime.md), cloud sandbox workers) MUST embed or connect to this runtime in-process or over the local ZAP router (`zapd`).

### 2. Shell-First Primary Interface

1. General-purpose agents operating against the Rust runtime MUST receive a minimal default tool surface:
   - **`exec`**: Persistent, stateful shell/PTY execution classified by `hanzo-shell` (`allow`/`ask`/`deny`), with `hanzo` CLI and standard OS utilities available.
   - **`browser`** (on demand / multimodal): Native CDP + ZAP browser extension control.
   - **`computer`** (on demand / multimodal): Native OS screen capture, input, and window control.
2. Structured helpers (`fs`, `code`, `git`, `hanzo`, `memory`, `kai`, `tracker`) MUST remain callable both via the `hanzo` CLI inside `exec` and as direct Rust runtime/MCP calls, without forcing their full JSON schemas into the default system prompt for Zen 7.
3. The default Zen 7 system prompt MUST stay under **1,024 tokens** when running against the native Hanzo runtime.

### 3. Native Computer & Browser Control (Zero Node/Playwright)

#### 3.1 Native Browser Control (`browser_tool`)
1. When a Hanzo browser extension node is registered on the user's ZAP router, `browser` MUST dispatch directly over ZAP (preserving signed-in sessions, `@eN` accessibility refs, and WebMCP).
2. When no extension is connected (or `backend=cdp|headless`), Rust `browser_tool` MUST launch/attach to Chromium/Chrome/Edge directly and speak **Chrome DevTools Protocol (CDP) natively over WebSocket (`tokio-tungstenite`)** in Rust.
3. Spawning `node` or requiring `playwright` MUST NOT be required in the Rust runtime.

#### 3.2 Native Computer Control (`computer_tool`)
1. Every desktop target MUST minimize external subprocesses and converge on native OS APIs:
   - **macOS**: Quartz/CoreGraphics FFI (`CGEvent`, `CGDisplayCreateImage`, `CGWindowListCopyWindowInfo`, Accessibility API) — eliminating `screencapture`/`sips`/`osascript` fallbacks where native APIs succeed.
   - **Windows**: Win32/GDI/DXGI (`BitBlt`/`GetDIBits`, `SendInput`, `EnumWindows`) — eliminating `powershell` screenshot spawning.
   - **Linux**: Native X11 (`XGetImage`, `XTest`) with Wayland portal/EIS (`xdg-desktop-portal` / `grim` / `ydotool`) fallback — no hard dependency on `scrot` or `wmctrl`.
2. Screenshots MUST encode PNG/JPEG natively in-process and return downscaled captures by default to bound multimodal token usage.

### 4. MCP as Interoperability Edge Only

1. **Internal path**: Zen 7 agents inside `hanzo dev`, Hanzo Desktop, and cloud runners MUST execute against the Rust runtime directly (in-process Rust trait or ZAP binary RPC) without serializing full MCP `tools/list` schemas into prompt context.
2. **External path**: `hanzo mcp` MUST continue serving MCP 2025-11-25 over stdio and streamable HTTP ([HIP-0300](./hip-0300-unified-mcp.md)) so external clients (Claude, Cursor, Windsurf, VS Code, third-party agents) interoperate seamlessly.
3. External third-party MCP servers MAY be mounted behind the Rust runtime and exposed lazily through neural memory / progressive discovery rather than bloating the base prompt.

### 5. Zen 7 Procedural Weight Training

1. Zen 7 post-training MUST bake Hanzo procedural knowledge directly into model weights using verified rollouts against the frozen Rust runtime, extending `hanzoai/zen-agentic-dataset`:
   - **OS & shell mastery**: POSIX (`sh`/`zsh`/`bash`), Windows PowerShell, process management, git, build systems (`cargo`, `go`, `uv`, `pnpm`), containers, Kubernetes.
   - **Hanzo stack fluency**: `hanzo` CLI (`auth show/switch/use`, `--as <org>`, `kms`, `up`, `dev`, `mcp`), ZAP transport, `/v1/` API conventions, `@hanzo/ui` / `@hanzo/gui`, Hanzo Base, Lux chains.
   - **Multimodal GUI & browser**: Native CDP DOM snapshots, WebMCP tool calls, OS screenshots and coordinate grounding.
   - **Verification discipline**: Never treat HTTP 200 or exit 0 without output inspection as proof; run tests and report receipts.
2. **Trajectory schema (`zen7.trajectory.v1`)**: Every recorded training episode MUST store:
   - `runtime_version`, `os`, `arch`, `prompt_tokens` (target ≤ 1,024 system tokens)
   - Ordered `turns[]` containing `thought`, `call` (`exec` | `browser` | `computer` | `runtime`), `policy_verdict` (`allow` | `ask` | `deny`), `output_redacted`, `duration_ms`
   - Deterministic `verifier` result (`pass` | `fail`, exit codes, test counts, diff hash) for RLVR reward computation.
3. Secret values MUST be scrubbed at record time before any trajectory is persisted or uploaded.

### 6. Expandable Neural Memory

1. Procedural knowledge that changes slowly (OS, shell, core Hanzo stack, Rust runtime idioms) belongs in **Zen 7 base weights**.
2. Fast-moving knowledge (new org APIs, third-party MCP servers, private repos, newly deployed services, user preferences) MUST live in **expandable neural memory**:
   - **Fast lexical/semantic layer**: `hanzo-trigram` + `hanzo-memory` graph/vector retrieval injected selectively at inference time.
   - **Parametric adapter layer**: Hot-swappable per-org / per-workspace LoRA or memory-bank adapters trained asynchronously from verified user trajectories without mutating base Zen 7 weights.

Zen 7 remains the frozen reference in adaptation comparisons. For Zen 8,
[HIP-1491](./hip-1491-zen8-neural-moe.md) distinguishes session fast weights from authorized Hierarchical Memory (HMEM) entries and
independently reviewed neural edits. A tool call MUST observe the same
permissions before and after any update.

### 7. Runtime-Enforced Permissions

Security MUST NOT rely on system-prompt instructions. Every execution call through the Rust runtime MUST pass a four-layer deterministic gate:

1. **Command & Action Classifier (`hanzo-shell` / `verdict`)**: Pure-Rust AST parsing classifies every shell command and tool call into `allow`, `ask`, or `deny` before execution, scoped to workspace roots.
2. **OS & Sandbox Isolation**: Untrusted or elevated runs execute inside a microVM ([HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R2) with filesystem, network, and syscall boundaries enforced by the guest kernel and the hypervisor.
3. **Secret Isolation & Output Scrubbing**:
   - Secrets fetched from Hanzo KMS are injected into child process environment or signed headers by the runtime; the model receives handles/paths, never raw secret values.
   - All `exec`, `fs`, `browser`, and `computer` outputs MUST pass through the runtime **SecretScrubber** before returning to the model or trajectory logger (redacting `hk_`, `sk_`, `pk_`, JWTs, PEM private keys, AWS/GCP/GitHub tokens, and registered KMS values).
4. **IAM/Kai Policy & Audit**: Privileged operations require live IAM capability tokens (`hanzo auth` / `--as <org>`), pass Kai policy enforcement (`enforcing: true`), and emit tamper-evident audit records.

## Implementation Status (Measured 2026-12-05; Zen 7 row 2026-12-16)

| Component | Repo / File | Status |
|---|---|---|
| Rust MCP core + `zapd` + `hanzo-trigram` + `hanzo-shell` | `hanzoai/mcp/rust` (`v1.1.37`) | Shipped |
| Native ZAP browser extension bridge | `mcp/rust/src/tools/browser_tool.rs`, `cdp_tool.rs` | Shipped |
| Native Rust headless CDP (replacing Node/Playwright) | `mcp/rust/src/tools/browser_tool.rs` | In progress (this HIP) |
| Native macOS/Windows/Linux in-process capture | `mcp/rust/src/tools/computer_tool/` | Partial → upgrading |
| Runtime SecretRedactor & policy gate on `exec` | `mcp/rust/src/tools/exec_tool.rs`, `redact.rs` | In progress (this HIP) |
| Zen 7 trajectory schema & RLVR harness | `hanzoai/zen-agentic-dataset` | In progress (this HIP) |
| Expandable parametric neural memory adapters | `hanzoai/zen`, `hanzo-memory` | Proposed |
| Zen 7 base weights | `zenlm/zen7-35b-a3b` (Apache-2.0); `zen7`, `zen7_adapters` and `zen7_loop` modules in `hanzoai/engine` | Published 2026-12-08 (HIP-0039 §4.1). Its card does not say the post-training used `zen7.trajectory.v1` rollouts, so §5 is a requirement on the next release, not a description of this one |

## Backwards Compatibility

- External MCP clients (`npx -y hanzo mcp`, `hanzo mcp`, IDE plugins) remain fully compatible with [HIP-0300](./hip-0300-unified-mcp.md).
- Existing `hanzo` CLI commands and `hanzo auth` session storage remain unchanged.
- Deprecation of Python-only local MCP servers (`hanzoai/python-sdk/pkg/hanzo-mcp`) proceeds only after native Rust parity reaches 100% on macOS, Windows, and Linux.

## Security Considerations

- Moving permissions from prompt text into Rust (`hanzo-shell`, `SecretScrubber`, microVM sandbox, KMS injection) eliminates prompt-injection privilege escalation as a single point of failure.
- Native CDP binds strictly to loopback (`127.0.0.1`) with an ephemeral debugging port and isolated temporary user-data directory unless an explicit authenticated endpoint is supplied.
- Trajectory recording MUST enforce redaction before writing to disk so training datasets never ingest credentials or PII.

## References

- [Zen 7: Open-Weight 35B-A3B Mixture-of-Experts with Configurable Recurrent Depth, Ternary/NVFP4 Quantization, and Dense-Only Alignment](https://papers.hanzo.ai/pdfs/zen7.pdf) (2026-12-15, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
