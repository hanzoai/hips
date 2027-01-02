---
hip: 1656
title: "Operating Systems Index (OSI v1.0) — Project Seijaku Paired OS1/Browser1 vs. OS2/Browser2 Benchmark Standard"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Engineering"
type: Standards Track
category: Infrastructure
status: Draft
created: 2027-01-01
requires: HIP-0311, HIP-1414, HIP-1417, HIP-1521
---

# HIP-1656: Operating Systems Index (OSI v1.0) — Project Seijaku Paired OS1/Browser1 vs. OS2/Browser2 Benchmark Standard

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1656` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Evaluated Repositories:**
>   - **Production Track (`os1` / `browser1`):** `hanzoai/os` (`7b676d6`, Ubuntu Base 24.04.5 + `tinyconfig` Linux kernel + Nix) · `hanzoai/browser` (`0e91ec4`, `v0.45.3`, Rust CLI/daemon driving Blink/Chromium + Firefox BiDi) · `hanzoai/vm` (`hanzo-vm`)
>   - **Project Seijaku Track (`os2` / `browser2`):** `hanzoai/os2` (`25fbba26`, SerenityOS BSD-2-Clause fork) · `hanzoai/browser2` (`c32acf2dc`, BSD-2-Clause independent browser engine)
> - **Companion Standards:** [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) · [HIP-1414](./hip-1414-hanzo-os-runtime.md) · [HIP-1417](./hip-1417-hanzo-browser.md) · [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md)

## Abstract

Project Seijaku evaluates whether a clean-slate, BSD-2-Clause virtualization-first OS and browser stack (`hanzoai/os2` + `hanzoai/browser2`) can outperform Hanzo's production Linux microVM and Blink/Firefox browser stack (`hanzoai/os` + `hanzoai/browser`) on cold boot, memory density, and agentic execution **without sacrificing real-world web, extension, or Hanzo application compatibility**.

Per [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), this specification assumes **zero superiority** for `os2`/`browser2`. Both tracks are developed in parallel and judged strictly by paired, commit-bound, quiet-host benchmarks logged to the Hanzo Science Ledger (`/v1/science/runs`, `/v1/research`).

## Motivation

Hanzo agents run across three surfaces — local CLI (`hanzo-cli`), desktop (`hanzo-desktop`), and hosted cloud (`/v1/sandbox`) — and require:

1. **Fast, portable microVMs** across Linux (KVM), macOS (Apple Virtualization.framework), Windows (WHPX), and web framebuffer streaming (`hanzo.app`).
2. **Minimal footprint** so dozens of isolated agent VMs and browser instances coexist on one node (`dgx`, `evo`, cloud workers).
3. **Full web + extension fidelity** so agents automate authenticated SaaS, password managers, WebMCP tools, and `@hanzo/browser-extension` over Pure-PQ ZAP (local UDS / `*.zt:9999`).

Running `os1` and `os2` side by side prevents premature migration while generating hard empirical data to guide kernel, engine, and runtime investment.

## Specification

The key words MUST, MUST NOT, SHOULD, and MAY are to be interpreted as in RFC 2119.

### 1. Evaluated Arms (Strict Pairing)

All benchmarks MUST execute paired arms on the same host, CPU architecture, hypervisor build, and quiet-host contention state:

| Arm | Repository | Base & License | Init / Engine | Transport |
| :--- | :--- | :--- | :--- | :--- |
| **`os1`** | `hanzoai/os` | `tinyconfig` Linux kernel (no modules) + Ubuntu Base 24.04.5 LTS (`glibc`, `apt`, `dpkg`, `hanzo-kernel-dummy`) + Nix | `HANZO_OS_INIT=minimal` (`hanzo-init`) or `systemd` | VirtIO (`blk`, `net`, `fs`, `vsock`) + ZAP UDS/`:9999` |
| **`os2`** | `hanzoai/os2` | SerenityOS fork (BSD-2-Clause), VirtIO-first guest + cross-compiled Rust Hanzo services | Serenity `SystemServer` + `WindowServer` | VirtIO (`blk`, `net`, `gpu`, `input`, `serial`, `rng`, `vsock` WIP) + ZAP `:9999` |
| **`browser1`** | `hanzoai/browser` | Rust control daemon (`hanzo-browser` / `@hanzo/browser`) driving minimal Blink/Chromium (CDP + WebMCP) and Firefox (W3C BiDi) | `--engine chrome` / `--engine firefox` | Local ZAP UDS / `*.zt:9999`, `<BrowserViewport />` |
| **`browser2`** | `hanzoai/browser2` | BSD-2-Clause independent engine (`LibWeb` + Rust `LibJS` + built-in W3C WebDriver/BiDi `--headless`) | `hanzo-browser --engine browser2` | Local ZAP UDS / `*.zt:9999`, `<BrowserViewport />` |

### 2. Pre-Registered Hypotheses (Falsifiable)

Before promotion, Project Seijaku MUST test four pre-registered hypotheses (`/v1/science/hypotheses`):

- **H1 (VM Boot & Resume Latency):** On identical `hanzo-vm` hardware (`n >= 30` runs), `os2` achieves cold boot `<= 150 ms` (median) and snapshot pause/resume `<= 25 ms`, matching or beating `os1`.
- **H2 (Image & Resident Memory Density):** `os2` achieves `>= 30%` smaller compressed disk footprint and idle resident RAM than `os1` (`29 MB` compressed / `106 MB` uncompressed baseline) while running an active ZAP `:9999` guest agent and WindowServer.
- **H3 (Headless Agentic Browser Speed & RSS):** Across a frozen `n >= 20` local-fixture agentic task suite driven through identical `hanzo-browser` MCP/CLI commands, `browser2` beats `browser1` (Blink headless and Firefox BiDi) on p50/p95 cold start, action latency, and peak RSS.
- **H4 (Real-World Compatibility & Extension Gate — Mandatory Blocker):**
  - `browser2` achieves `>= 95%` paired task completion parity with `browser1` (exact McNemar test, Wilson 95% CI reported) on authenticated SPAs, OAuth/SSO flows, WebMCP discovery, and MV3 WebExtensions (`@hanzo/browser-extension`).
  - `os2` executes core Hanzo services (`hanzod` guest agent, `hanzo-cli`, `hanzo-mcp`, `hanzo-browser`, `browser2`) natively or via ZAP vsock without breaking CI or developer workflows.

### 3. Standardized Benchmark Tracks (`S1`–`S6`)

1. **`S1` — Cold Boot & Snapshot Resume:** Measure wall-clock time from `hanzo-vm run` invocation to guest command exit (`/bin/true` or ZAP ping) and pause-to-resume latency (`n >= 30`; report `min`, `median`, `mean`, `p95`, `max`).
2. **`S2` — Disk & Memory Density:** Measure compressed image size (`MB`), uncompressed rootfs size (`MB`), single-VM idle RSS (`MB`), and aggregate RSS at concurrency `c in {1, 8, 32}` VMs.
3. **`S3` — Package & Application Compatibility:**
   - `os1`: verify `apt-get update`, `.deb` install (`ca-certificates`, CLI/server packages), `hanzo-kernel-dummy` zero-stock-kernel invariant, and native ELF execution of `hanzod`/`hanzo-cli`/`hanzo-browser`/`hanzo-mcp`.
   - `os2`: verify native cross-compilation of core Hanzo Rust crates (`*-unknown-serenity`), `browser2` startup, and host-guest ZAP `:9999` round-trip.
4. **`S4` — Headless Agentic Browser Microbenchmarks:** Driven identically via `hanzo-browser` (`--engine chrome`, `--engine firefox`, `--engine browser2`) against deterministic local HTTP fixtures: launch -> navigate -> accessibility snapshot -> form fill/click -> JS eval -> screenshot -> close.
5. **`S5` — Real-World Web, Auth & Extension Suite:** Fixed `n >= 20` task corpus (SPA routing, OAuth login, Shadow DOM, file upload, WebSocket streaming, MV3 extension injection). Scored binary PASS/FAIL per task; paired comparison via exact McNemar + Wilson 95% CI.
6. **`S6` — Multi-Surface Execution Parity:** Run identical `S1`/`S4` suites from three callers: (a) local `hanzo-cli` agent, (b) `hanzoai/cloud` `/v1/sandbox` + `/v1/research`, and (c) desktop/web `<BrowserViewport />` framebuffer stream.

### 4. Receipt Schema & Scientific Honesty (HIP-0311 / HIP-1521)

Every run MUST emit a deterministic JSON receipt (`hanzo.os_bench.receipt.v1`) written to the Science Ledger (`~/.hanzo/research` -> `/v1/research`) containing:

- `schema`: `"hanzo.os_bench.receipt.v1"`
- `track`: `"S1"`..`"S6"`
- `arm`: `"os1"` | `"os2"` | `"browser1_blink"` | `"browser1_firefox"` | `"browser2_ladybird"`
- `repo_sha`: exact Git commit SHA of the evaluated repo
- `hypervisor`: `hanzo-vm` version and backend (`kvm`, `vz`, `cloud-hypervisor`, `whpx`, `qemu`)
- `arch`, `host_kernel`, `cpus`, `memory_mb`, `host_load_1m`
- `n`, `samples_ms`, `min_ms`, `median_ms`, `mean_ms`, `p95_ms`, `max_ms` (or `pass`, `total`, `wilson_ci_low`, `wilson_ci_high`, `mcnemar_p`)
- `disk_compressed_mb`, `disk_uncompressed_mb`, `peak_rss_mb`
- `receipt_sha256`

Incompatible panels MUST NOT be stitched. Negative results MUST be published identically to positive results.

### 5. Promotion & Decision Matrix

| Outcome | Action |
| :--- | :--- |
| `os2` passes **H1 + H2 + H4** | Promote `os2` to first-class `hanzo-vm` guest option alongside `os1`; evaluate replacing `os1` for agent desktop sandboxes. |
| `os2` passes **H1 + H2**, fails **H4** | Keep `os2` as ultra-dense thin-client / browser-only VM tier; keep `os1` as default for `.deb`/Linux/OCI dev sandboxes. |
| `browser2` passes **H3 + H4** | Promote `browser2` (`--engine browser2`) to default engine for `hanzo-browser` and `hanzoai/os`/`os2`. |
| `browser2` passes **H3**, fails **H4** | Keep `browser2` as fast headless tier (`nanobrowser` / scraping / CI); keep `browser1` (Blink + Firefox) as default for auth/extension workloads. |
| Neither beats `os1`/`browser1` | Archive empirical findings in Science Ledger; stay on `os1` (minimal Ubuntu Base + `tinyconfig` kernel) + `browser1` (minimal Blink + Firefox). |

### 6. Initial Measured Baseline Receipts (`os1` on `dgx`, `aarch64`)

Measured live inside isolated `hanzo-vm` (`v2.2.0`, KVM `aarch64`, host Linux `7.0.0-1027-nvidia`) on 2027-01-01:

| Track | Arm | Commit / Build | Metric | Measured Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `S1` | `os1` (`hanzo-vm v2.2.0`) | `hanzoai/vm@v2.2.0` | Cold boot + `/bin/true` + exit (`n=10`, 2 vCPU, 512 MB) | min `99.77 ms`, median `142.63 ms`, mean `161.82 ms`, p95 `334.05 ms` | Verified baseline |
| `S2` | `os1` minimal rootfs | `hanzoai/os@7b676d6` | Ubuntu Base 24.04.5 `arm64` + `hanzo-kernel-dummy` + `openssl` + `ca-certificates` (112 CAs) + `hanzo-init` | `29 MB` compressed / `106 MB` uncompressed, `0` stock `linux-image-*` | Verified baseline |
| `S3` | `os1` minimal `.deb` | `hanzoai/os@7b676d6` | Chroot `dpkg` + `apt-get update` + `apt-get install ca-certificates` | PASS (`hanzo-kernel-dummy` satisfies `linux-image-*`) | Verified baseline |
| `S1`–`S6` | `os2` / `browser2` | `hanzoai/os2@25fbba26`, `hanzoai/browser2@c32acf2dc` | Paired runs vs `os1` / `browser1` | Pending first CI build artifacts | Candidate (unmeasured) |

## Reference Implementation

- Canonical three-index pure-Rust workspace (`hanzoai/bench`): **HII** (`hanzo-bench`, HIP-0311), **RSI** (`rsi-bench`, HIP-1521), and **OSI** (`os-bench`, HIP-1656); shell runner in `hanzoai/os` -> `bench/os-bench.sh` (pure shell/`awk`/`sha256sum`, zero Python, emits `hanzo.os_bench.receipt.v1` JSON for CLI agents, `hanzo-vm`, Factory CI, and `/v1/research`).
- Minimal `os1` kernel + rootfs builders: `hanzoai/os` -> `minimal/{kernel,equivs,init,build-kernel.sh,build-rootfs.sh}`.
- Browser multi-engine driver (`chrome`, `firefox`, `browser2`, `lightpanda`, `obscura`): `hanzoai/browser` -> `cli/src/native/webdriver/driver.rs`.

## Security Considerations

- All benchmark runs MUST execute inside isolated microVMs (`hanzo-vm`) or Factory CI runners — never on live production bare hosts (`dgx`, `evo`, `van`).
- `S5` authenticated test receipts MUST be stored private (`trainable: false`) and NEVER include credentials, session cookies, or PII.
- Guest-host communication MUST use Pure-PQ mTLS 1.3 ZAP (`:9999` over `*.zt`) or local UDS / `virtio-vsock` with `CONFIG_VSOCKETS_LOOPBACK` disabled.

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
