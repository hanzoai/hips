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
>   - **Production Track (`os1` / `browser1`):** `hanzoai/os` (`e4b55a8f`, Ubuntu Base 24.04.5 + SOTA `tinyconfig` Linux `6.12.19` kernel + Nix) · `hanzoai/browser` (`a4165f5`, `v0.45.5`, Rust CLI/daemon auto-preferring `chrome-headless-shell` + Firefox BiDi + Lightpanda + `browser2`) · `hanzoai/vm` (`1e4b22ae`, native pure-Rust KVM/VZ/WHPX + `--guest os2` + cross-arch `--arch` `qemu`)
>   - **Project Seijaku Track (`os2` / `browser2`):** `hanzoai/os2` (`33a2ee65`, SerenityOS BSD-2-Clause fork, ARM64 Image header + VirtIO 1.2 MMIO v2 + direct `hanzo-vm` boot) · `hanzoai/browser2` (`76e74926e`, BSD-2-Clause independent engine with `-DENABLE_HEADLESS_ONLY=ON`)
>   - **Benchmark Harness (`OSI v1.0`):** `hanzoai/bench` (`659bf7d`, `v0.2.1`, zero-dep pure Rust, 72/72 tests: `os-bench`, `browser-bench`, `vm-bench` `V1`–`V5` alongside `hanzo-bench` HII and `rsi-bench` RSI)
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

### 6. Edition 3 Measured Receipts (Symmetric `dgx` ARM64 × `evo` x86_64, `2027-01-02`)

All 55 raw signed receipts are published in `hanzoai/benchmarks` under `osi/editions/e3-dgx-aarch64/` and `osi/editions/e3-evo-x86_64/` (`hanzoai/bench v0.2.1 @ 659bf7d`):

#### 6.1 VM-Bench `V1` Cold Boot (`n=10`, 2 vCPU, 512 MiB) & `V2`–`V5` (`hanzo-vm`)

| Runtime | Isolation Class | `dgx` (`aarch64`) Median / P95 | `evo` (`x86_64`) Median / P95 |
| :--- | :--- | ---: | ---: |
| `crun` (`1.21`) | `shared_kernel_container` | `5.06 / 21.19 ms` | `5.00 / 14.76 ms` |
| `runc` (`1.1.15`) | `shared_kernel_container` | `31.66 / 142.23 ms` | `32.64 / 40.44 ms` |
| `gvisor` (`runsc`) | `userspace_kernel_sandbox` | `56.99 / 118.76 ms` | `212.41 / 286.90 ms` |
| **`hanzo-vm`** (full ext4 + vsock) | **`hardware_kvm_microvm`** | **`147.39 / 169.80 ms`** (`v2.2.0`) | **`255.01 / 562.77 ms`** (`230.14 ms` w/ OS1) |
| `firecracker` (`v1.19.0`) | `hardware_kvm_microvm` | `157.81 / 177.83 ms` | `216.08 / 227.09 ms` |
| **`qemu_microvm`** (tuned) | `hardware_kvm_microvm` | **`191.27 / 262.42 ms`** (`2.02×` vs stock) | **`154.27 / 218.99 ms`** (`2.84×` vs stock) |
| `cloud-hypervisor` | `hardware_kvm_microvm` | `258.26 / 640.94 ms` | `149.50 / 182.62 ms` |
| `qemu` (stock KVM) | `full_vmm_emulator` | `387.05 / 590.56 ms` | `437.89 / 458.36 ms` |

- **`V2` Storage & `virtiofs` (`hanzo-vm`)**: `dgx` `244,810` 4K rand W IOPS (`0.99 µs` p50), `111,620` 4K rand R IOPS, `virtiofs` `1,244.0 MB/s` seq R (`1e690411...`); `evo` `1,212.5 MB/s` `virtio-blk` seq R, `199,748` 4K rand W IOPS (`0.77 µs`), `virtiofs` `1,343.9 MB/s` seq R (`bda7f940...`).
- **`V3` Net & IPC (`hanzo-vm`)**: guest loopback `4,029.1 MB/s` / `14.66 µs` RTT (`dgx`, `29a6c70d...`) and `3,972.0 MB/s` / `35.60 µs` RTT (`evo`, `e64e9eef...`); `virtio-net` HTTP `128.2 MB/s` (`dgx`) / `194.3 MB/s` (`evo`).
- **`V4` Density (`c=8` parallel VMs, `4,096 MiB` nominal)**: `612.2 ms` wall / `319.3 MiB` RSS (`39.6 MiB`/VM, `12.8×` density) on `dgx` (`3bb96295...`); `740.6 ms` wall / `621.4 MiB` RSS (`79.9 MiB`/VM, `6.6×` density) on `evo` (`1e4f7a47...`).
- **`V5` Checkpoint (`hanzo-vm`)**: ext4 disk `--from` restore `159.06 ms` (`dgx`, `de045087...`) and `290.80 ms` (`evo`, `f5215f1c...`); live memory snapshot creation CLI flag tracked as next `hanzo-vm` optimization.

#### 6.2 Browser-Bench (`S4` Latency `n=10` + `S5` Conformance, `dgx` × `evo`)

| Arm | `dgx` (`aarch64`) S4 Median | `evo` (`x86_64`) S4 Median | S5 (Wilson 95% CI) |
| :--- | ---: | ---: | :--- |
| **`lightpanda`** | **`142.61 ms`** | **`274.37 ms`** | **`8/8`** `[0.6756, 1.0000]` |
| **`browser1_headless_shell`** | **`235.96 ms`** | **`584.85 ms`** | **`8/8`** `[0.6756, 1.0000]` |
| **`browser1` (`v0.45.5` SOTA default)** | **`272.53 ms`** (**`2.79×`** vs `v0.45.4` `761.37 ms` paired, `edd757ea...`) | `647.53 ms` (`v0.45.4` baseline) | **`8/8`** `[0.6756, 1.0000]` |
| `webkit` (`WebKitGTK 2.52.6`) | `407.84 ms` | `1048.29 ms` | **`8/8`** `[0.6756, 1.0000]` |
| `browser1_firefox` (`153.5.1esr`) | `2005.77 ms` | `3097.96 ms` | **`8/8`** `[0.6756, 1.0000]` |
| `browser2` (`hanzoai/browser2@76e74926e`) | *`-DENABLE_HEADLESS_ONLY=ON` wired* | — | pending cold vcpkg compile |

#### 6.3 OS1 vs OS2 (`S1`–`S3`, Native `hanzo-vm` KVM vs QEMU KVM)

| Arm | Host / VMM | Commit | Measured Result | Receipt SHA-256 |
| :--- | :--- | :--- | :--- | :--- |
| **OS1** | `dgx` `aarch64` `hanzo-vm` KVM | `hanzoai/os@e4b55a8f` | **`19.43 ms`** kernel-to-init (`4.90×` vs stock); **`103.56 ms`** median (`73.22 ms` min; `120.80 ms` vs `212.16 ms` stock under load = `-43.1%`); `5.92 MiB` `Image` / `2.58 MiB` `Image.gz`; Ubuntu 24.04.5 `minimal` `27.13 / 96.28 MiB`; `apt-get install jq curl` PASS | `db7ee0f6b26718f1efc4e62218d82a993d87f9bbf80a6adc0cfc049d5b882924` |
| **OS1** | `evo` `x86_64` `hanzo-vm` KVM | `hanzoai/os@2efcebae` | `2.67 MiB` `bzImage` / `17.75 MiB` `vmlinux.stripped`; **`230.14 ms`** median (`n=15`, beats stock `235.18 ms`); Ubuntu 24.04.5 `amd64` `minimal` `27.91 / 74.69 MiB` | `b93ebbd9629b5cf32033dcefc5776a75a79886c01378c82b78dfcc47b512bf37` |
| **OS2** | **`dgx` `aarch64` native `hanzo-vm` KVM (zero QEMU)** | `hanzoai/os2@33a2ee65` + `hanzoai/vm@1e4b22ae` | **`116.32 ms`** median to PID 1 (`82.82 ms` min), **`154.80 ms`** full boot->Ext2->PSCI exit (**`5.59×`** faster than QEMU `865.62 ms`), **`44.83 MiB`** RAM (`0.93 MiB` `kmalloc`), VirtIO 1.2 MMIO v2 | `273a11c45be4d75321a5c58dcd7e55b8f3001be402898c2b7aabbfa534248ad1` |
| **OS2** | `evo` `x86_64` QEMU `10.2.1` KVM | `hanzoai/os2@653093bc` | `760.60 ms` to PID 1 / `852.37 ms` full cycle (`10/10` `KVMKVMKVM`); `18.38 MiB` payload; `45.23 MiB` RAM (`0.93 MiB` `kmalloc`) | `80403a2369220da5e758c14100b0c5f68b4ef87ca7282e693f77f77db9a4fa71` |

## Reference Implementation

- Canonical three-index pure-Rust workspace (`hanzoai/bench` `v0.2.1 @ 659bf7d`, 72/72 tests PASS): **HII** (`hanzo-bench`, HIP-0311), **RSI** (`rsi-bench`, HIP-1521), and **OSI** (`os-bench` + `browser-bench` + `vm-bench` `V1`–`V5`, HIP-1656); shell runner in `hanzoai/os` -> `bench/os-bench.sh` (pure shell/`awk`/`sha256sum`, zero Python).
- Minimal `os1` kernel + rootfs builders: `hanzoai/os` -> `minimal/{kernel,equivs,init,build-kernel.sh,build-rootfs.sh}`.
- Browser multi-engine driver (`chrome`, `firefox`, `browser2`, `lightpanda`, `obscura`): `hanzoai/browser` -> `cli/src/native/webdriver/driver.rs`.

## Security Considerations

- All benchmark runs MUST execute inside isolated microVMs (`hanzo-vm`) or Factory CI runners — never on live production bare hosts (`dgx`, `evo`, `van`).
- `S5` authenticated test receipts MUST be stored private (`trainable: false`) and NEVER include credentials, session cookies, or PII.
- Guest-host communication MUST use Pure-PQ mTLS 1.3 ZAP (`:9999` over `*.zt`) or local UDS / `virtio-vsock` with `CONFIG_VSOCKETS_LOOPBACK` disabled.

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
