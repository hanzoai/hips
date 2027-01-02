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
>   - **Production Track (`os1` / `browser1`):** `hanzoai/os` (`2efcebae`, Ubuntu Base 24.04.5 + `tinyconfig` Linux `6.12.19` kernel + Nix) · `hanzoai/browser` (`5a26528`, `v0.45.4`, Rust CLI/daemon driving Blink/Chromium + Firefox BiDi + Lightpanda + `browser2`) · `hanzoai/vm` (`hanzo-vm v2.2.0`)
>   - **Project Seijaku Track (`os2` / `browser2`):** `hanzoai/os2` (`e50be3e3`, SerenityOS BSD-2-Clause fork, VirtIO microVM kernel + static-PIE `seijaku-init`) · `hanzoai/browser2` (`76e74926e`, BSD-2-Clause independent engine with `-DENABLE_HEADLESS_ONLY=ON`)
>   - **Benchmark Harness (`OSI v1.0`):** `hanzoai/bench` (`914dd83`, `v0.1.3`, zero-dep pure Rust: `os-bench`, `browser-bench`, `vm-bench` alongside `hanzo-bench` HII and `rsi-bench` RSI)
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
- `arm`: `"os1"` | `"os2"` | `"browser1"` | `"browser1_headless_shell"` | `"browser1_firefox"` | `"lightpanda"` | `"webkit"` | `"browser2"` | `"hanzo-vm"` | `"firecracker"` | `"cloud-hypervisor"` | `"qemu"` | `"gvisor"` | `"runc"` | `"crun"`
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

### 6. Edition 2 Measured Receipts (`dgx`, `aarch64`, `2027-01-02`)

All raw signed receipts are published in `hanzoai/benchmarks` under `osi/editions/e2-dgx-aarch64/` and mirrored in `osi/latest.json` (`hanzoai/bench v0.1.3 @ 914dd83`):

#### 6.1 VM-Bench (`V1_cold_boot`, `n=10`, `aarch64`, identical Linux `6.12.17` kernel + initramfs for KVM arms)

| Runtime | Version | Isolation Class | Median (ms) | Min / Mean / P95 (ms) | Receipt SHA-256 |
| :--- | :--- | :--- | ---: | ---: | :--- |
| **`hanzo-vm`** | `v2.2.0` | `hardware_kvm_microvm` | **`147.39`** | `120.99 / 148.21 / 169.80` | `e77db34aa50f473394954db6bea28210684d3eae2adcd10fd6b3f8bf9c1dcbed` |
| `firecracker` | `v1.19.0` | `hardware_kvm_microvm` | `157.81` | `117.90 / 154.45 / 177.83` | `82ad61030f2c27be1e3704895a06ca7dcde96090cfa17d6e841f9fb629a301e2` |
| `cloud-hypervisor` | `v55.0` | `hardware_kvm_microvm` | `258.26` | `167.45 / 320.80 / 640.94` | `27232c5c3bdf0693a75884ec354cd6749d70c805b2bb0ce739b718bc15917398` |
| `qemu` (KVM) | `8.2.2` | `full_vmm_emulator` | `387.05` | `213.01 / 380.66 / 590.56` | `ab52c5a1f46a12fb565a10f12412668d3440bde0c41eb29745e129b8a1e7909f` |
| `gvisor` (`runsc`) | `20261231.0` | `userspace_kernel_sandbox` | `56.99` | `24.79 / 61.39 / 118.76` | `962996185dffb70902dd5d13e25290b5af2f98708663d62a7e248f10a09d9268` |
| `runc` | `1.1.15` | `shared_kernel_container` | `31.66` | `25.17 / 41.84 / 142.23` | `934f2bf6b3c6bb17115761dc02c0159ad249e4b83be7e33f00aca6cd363530b7` |
| `crun` | `1.21` | `shared_kernel_container` | `5.06` | `3.16 / 6.28 / 21.19` | `786070be50d6eab7f9ffe437044e391bfb1552e5afac0a8b1e29a8bfeb460fca` |

#### 6.2 Browser-Bench (`S4` Latency `n=10` + `S5` Conformance, `aarch64`, isolated `ci-bench` microVM)

| Arm | Engine / Version | S4 Median (ms) | S4 Min / P95 (ms) | S5 Conformance (Wilson 95% CI) | S4 Receipt SHA-256 |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **`lightpanda`** | Lightpanda `1.0.12` (`hanzo-browser` CDP) | **`142.61`** | `136.72 / 183.29` | **`8/8`** `[0.6756, 1.0000]` | `b48f5a2e886b8ce3e20b4b978550bc1f3fbaf5210f34e6a66a37d2cef193dcf3` |
| **`browser1_headless_shell`** | Chromium Headless Shell `156.0.8078.79` (`hanzo-browser` CDP) | **`235.96`** | `171.50 / 1101.42` | **`8/8`** `[0.6756, 1.0000]` | `5ef6dad4e5e05900f78e57c628fd32a0db4aef221b23278a3a0149a00dcac84d` |
| `webkit` | WebKitGTK `2.52.6` (pure-Rust W3C `WebKitWebDriver`) | `407.84` | `371.37 / 2610.08` | **`8/8`** `[0.6756, 1.0000]` | `ce269fdd6ad190dec66302b1aaabe6d86b331630956e69352882861ec595fc4e` |
| `browser1` | Chromium `156.0.8078.79` (`hanzo-browser` CDP, `5a26528`) | `427.28` | `360.13 / 517.62` | **`8/8`** `[0.6756, 1.0000]` | `7821063f8fe7e81ce901770b769e9ac48fc816733cfb1580ae63caad1c580371` |
| `browser1_firefox` | Firefox ESR `153.5.1esr` (`hanzo-browser` BiDi, `5a26528`) | `2005.77` | `1770.53 / 2195.15` | **`8/8`** `[0.6756, 1.0000]` | `4c01489d16f50e5854c95d40302d021ee27ee92eb35afb09acf10bf455a44c08` |
| `browser2` | `hanzoai/browser2@76e74926e` (`-DENABLE_HEADLESS_ONLY=ON`) | *build target ready* | — | pending full vcpkg cold compile | `—` |

#### 6.3 OS1 vs OS2 (`S1`–`S3`, `aarch64`)

| Track | Arm | Commit / Build | Measured Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| `S1` + `S2` + `S3` | **OS1** (`hanzoai/os`) | `2efcebae` (`tinyconfig` Linux `6.12.19`) | `Image.gz` `2.63 MiB` / `Image` `5.98 MiB` (`-35.42%` vs stock); `177.45 ms` median (`n=15` KVM, `109.38 ms` kernel-to-init; stock `6.12.17`: `142.80 ms`); Ubuntu Base 24.04.5 `minimal` `27.13 MiB` gz / `96.28 MiB` raw (`systemd` `33.33 / 118.31 MiB`); `apt-get install jq curl` PASS; `0` stock `linux-image-*` | Verified |
| `S1` + `S2` | **OS2** (`hanzoai/os2`) | `e50be3e3` (Clang 19 + LLD `aarch64` Kernel + `8.8 KiB` `seijaku-init`) | QEMU `tcg` `865.62 ms` median (`n=10`, `819.75 ms` to `SEIJAKU_READY`, `10/10` `rc=0`, receipt `9a8882c3...`); `28.15 MiB` boot payload (`26.15 MiB` `Kernel.bin` + `2.00 MiB` ext2); `45.31 MiB` guest physical RAM (`1.23 MiB` `kmalloc`) | Verified (`tcg` accel; KVM pending) |

## Reference Implementation

- Canonical three-index pure-Rust workspace (`hanzoai/bench` `v0.1.3 @ 914dd83`): **HII** (`hanzo-bench`, HIP-0311), **RSI** (`rsi-bench`, HIP-1521), and **OSI** (`os-bench` + `browser-bench` + `vm-bench`, HIP-1656); shell runner in `hanzoai/os` -> `bench/os-bench.sh` (pure shell/`awk`/`sha256sum`, zero Python).
- Minimal `os1` kernel + rootfs builders: `hanzoai/os` -> `minimal/{kernel,equivs,init,build-kernel.sh,build-rootfs.sh}`.
- Browser multi-engine driver (`chrome`, `firefox`, `browser2`, `lightpanda`, `obscura`): `hanzoai/browser` -> `cli/src/native/webdriver/driver.rs`.

## Security Considerations

- All benchmark runs MUST execute inside isolated microVMs (`hanzo-vm`) or Factory CI runners — never on live production bare hosts (`dgx`, `evo`, `van`).
- `S5` authenticated test receipts MUST be stored private (`trainable: false`) and NEVER include credentials, session cookies, or PII.
- Guest-host communication MUST use Pure-PQ mTLS 1.3 ZAP (`:9999` over `*.zt`) or local UDS / `virtio-vsock` with `CONFIG_VSOCKETS_LOOPBACK` disabled.

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
