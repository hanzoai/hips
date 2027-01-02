---
hip: 1662
title: "Hanzo Benchmark Standard and Assembly Tax Protocol"
author: "Antje Worring (CEO, Hanzo AI, Inc.), Zach Kelling (Founding CTO, Hanzo AI, Inc.), Hanzo AI Engineering"
type: Standards Track
category: Core
status: Draft
implementation-rust: partial
created: 2027-01-02
requires: HIP-0311, HIP-1105, HIP-1521, HIP-1528, HIP-1656
---

# HIP-1662: Hanzo Benchmark Standard and Assembly Tax Protocol

> **Canonical Governance Metadata**
> - **Standards Identifier:** `HIP-1662` (Hanzo Improvement Proposal)
> - **Executive Leadership:** **Antje Worring** (CEO, Hanzo AI, Inc.) · **Zach Kelling** (Founding CTO, Hanzo AI, Inc.)
> - **Canonical Corporate Entity:** Hanzo AI, Inc. · San Francisco, CA (`https://hanzo.ai`)
> - **Benchmark Harness:** `hanzo-bench` (`hanzoai/bench`, pure Rust)
> - **Live Publication Surface:** `https://hanzo.ai/benchmarks` (generated from `/v1/research` receipts)
> - **Companion Standards:** [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) · [HIP-1105](./hip-1105-benchmark-measurement-arena.md) · [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) · [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) · [HIP-1656](./hip-1656-project-seijaku-os2-browser2-benchmark.md)

## Abstract

This specification defines the **Hanzo Benchmark Standard** — canonical suites organized across six technical axes
rolling up into three canonical indices (**HII**, **RSI**, and **OSI**, with **Stack Bench (`stack-bench`)** under
**OSI**). All canonical suites execute under the pure-Rust `hanzo-bench` binary (`hanzoai/bench`), emit FIPS 180-4
SHA-256 and `ML-DSA-65` receipts to `/v1/research`, and publish live at `https://hanzo.ai/benchmarks`.

It defines two orthogonal evaluation axes (**Time** and **Space**), mandatory statistical rigor (Wilson 95% CI, exact
two-sided McNemar test, latency quantiles), mandatory **Fork-vs-Upstream** head-to-head pairing, the **35% Public /
65% Sealed Holdout** anti-gaming split with the **Official Run Queue (`/v1/bench/submit`)**, and the **Assembly Tax
Protocol (`stack-bench`)** comparing **Hanzo** (`hanzo`) against assembled open-source and closed proprietary stacks.

## Motivation

Evaluating models, agents, engines, runtimes, and infrastructure with disconnected scripts produces incomparable
numbers, hidden regressions, and unverified claims. A single model score hides transport latency, memory contention,
authentication hops, serialization overhead, vendor lock-in, and outage blast radius.

Unifying all canonical benchmark suites under one pure-Rust harness (`hanzo-bench`), one receipt schema
(`hanzo.bench.receipt.v1`), a 35% public / 65% sealed anti-gaming split, and one ledger (`/v1/research`) makes every
subsystem — from weights and kernels to microVMs, consensus, and full stacks — auditable on equal statistical footing.

## Specification

The key words MUST, MUST NOT, SHOULD, and MAY are to be interpreted as in RFC 2119.

### 1. Three Canonical Indices and Benchmark Matrix

All canonical suites run through `hanzo-bench <suite>` (`hanzoai/bench`), emit `hanzo.bench.receipt.v1` to
`~/.hanzo/research` synced to `/v1/research`, and roll up into three canonical indices composing the **Hanzo Benchmark
Standard** scorecard:

| Index | Full Name | Governing HIP | Scope |
| :--- | :--- | :--- | :--- |
| **HII** | Hanzo Intelligence Index | [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) | Models & Intelligence, Memory, Retrieval & Knowledge, and Engine, Training & Routing |
| **RSI** | Recursive Self-Improvement Index | [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) | Agents, Swarms, `Mugen` RSI, Tools, Planning, and GUI execution |
| **OSI** | Operating Systems & Infrastructure Index | [HIP-1656](./hip-1656-project-seijaku-os2-browser2-benchmark.md), `HIP-1662` | OS, Browser, VM, Build, Storage, Network, Consensus, Crypto, Security, Auth, Economy, and **Stack Bench (`stack-bench`)** |

#### 1.1 Axis 1 — Models and Intelligence (`HII`)

| Suite | Governing HIPs | Primary Measurement |
| :--- | :--- | :--- |
| `llm-bench` | [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), [HIP-0004](./hip-0004-llm-gateway-unified-ai-provider-interface.md) | Core reasoning, instruction accuracy, and long-context fidelity |
| `frontier-bench` | [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), [HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md) | Graduate science, formal proof verification, and math synthesis |
| `code-bench` | [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md), [HIP-1330](./hip-1330-dev-the-agent-loop.md) | Multi-file repository patch pass@1 under clean-room test harnesses |
| `vision-bench` | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md), [HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md) | Document OCR, spatial grounding, video, and world-state prediction |
| `audio-bench` | [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md), [HIP-1413](./hip-1413-hanzo-audio.md), [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md) | Speech recognition WER, synthesis MOS, and full-duplex turn latency |
| `safety-bench` | [HIP-0210](./hip-0210-safety-evaluation-framework.md), [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) | Policy refusal calibration, over-refusal rate, and prompt-injection defense |

#### 1.2 Axis 2 — Agents and Self-Improvement (`RSI`)

| Suite | Governing HIPs | Primary Measurement |
| :--- | :--- | :--- |
| `agent-bench` | [HIP-1330](./hip-1330-dev-the-agent-loop.md), [HIP-1210](./hip-1210-agents-define-run-keep.md) | Single-agent multi-turn task completion, step count, and token efficiency |
| `swarm-bench` | [HIP-0009](./hip-0009-agent-sdk-multi-agent-orchestration-framework.md), [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) | Multi-agent task decomposition, contention overhead, and merge accuracy |
| `rsi-bench` | [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) | Verified `Mugen` self-improvement deltas across recursive optimization cycles |
| `tool-bench` | [HIP-0300](./hip-0300-unified-mcp.md), [HIP-0301](./hip-0301-python-sdk-agent-runtime-protocols.md) | MCP schema adherence, argument accuracy, and error-recovery rate |
| `plan-bench` | [HIP-1347](./hip-1347-event-driven-agent-reliability.md), [HIP-1210](./hip-1210-agents-define-run-keep.md) | Long-horizon dependency ordering, constraint satisfaction, and recovery |
| `gui-bench` | [HIP-0506](./hip-0506-hanzo-studio-agentic-creative-runtime.md), [HIP-1330](./hip-1330-dev-the-agent-loop.md) | Desktop and web UI action accuracy across viewports and DOM states |

#### 1.3 Axis 3 — Memory, Retrieval and Knowledge (`HII`)

| Suite | Governing HIPs | Primary Measurement |
| :--- | :--- | :--- |
| `mem-bench` | [HIP-0526](./hip-0526-semantic-memory.md), [HIP-1260](./hip-1260-knowledge.md), [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) | Cross-session recall, temporal update accuracy, and memory density |
| `rag-bench` | [HIP-1346](./hip-1346-evidence-grounded-retrieval-and-decision-evaluation.md), [HIP-1147](./hip-1147-search-hybrid-retrieval.md) | Grounded answer correctness, citation precision, and faithfulness |
| `search-bench` | [HIP-1132](./hip-1132-index-search.md), [HIP-1147](./hip-1147-search-hybrid-retrieval.md) | Hybrid lexical-vector nDCG@10, recall@k, and query tail latency |
| `graph-bench` | [HIP-0526](./hip-0526-semantic-memory.md), [HIP-1260](./hip-1260-knowledge.md) | Multi-hop relation traversal, entity resolution, and update throughput |
| `embed-bench` | [HIP-0526](./hip-0526-semantic-memory.md), [HIP-1147](./hip-1147-search-hybrid-retrieval.md) | Cross-domain retrieval quality, clustering, and embedding throughput |
| `cache-bench` | [HIP-1345](./hip-1345-agent-aware-model-serving-and-cache-reuse.md), [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) | Prefix KV hit rate, time-to-first-token reduction, and memory overhead |

#### 1.4 Axis 4 — Engine, Training and Routing (`HII`)

| Suite | Governing HIPs | Primary Measurement |
| :--- | :--- | :--- |
| `engine-bench` | [HIP-1345](./hip-1345-agent-aware-model-serving-and-cache-reuse.md), [HIP-1105](./hip-1105-benchmark-measurement-arena.md), [HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md) | Prefill/decode tokens/s, TTFT, ITL, and speculative acceptance rate |
| `ml-bench` | [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) | Training step throughput, MFU, scaling efficiency, and convergence |
| `route-bench` | [HIP-0004](./hip-0004-llm-gateway-unified-ai-provider-interface.md), [HIP-1105](./hip-1105-benchmark-measurement-arena.md) | Routing accuracy, quality-per-dollar Pareto lift, and dispatch latency |
| `quant-bench` | [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) | Logit KL drift, task retention, and VRAM footprint per quantization bit-width |
| `kernel-bench` | [HIP-0002](./hip-0002-hamiltonian-large-language-models-hllms-specification.md), [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) | GEMM, attention, MoE dispatch, and low-bit dequant bandwidth utilization |
| `energy-bench` | [HIP-0250](./hip-0250-sustainability-standards-alignment.md) | Joules per solved task, tokens per watt, and thermal stability |

#### 1.5 Axis 5 — OS, Browser, VM and Systems (`OSI`)

| Suite | Governing HIPs | Primary Measurement |
| :--- | :--- | :--- |
| `os-bench` | [HIP-1656](./hip-1656-project-seijaku-os2-browser2-benchmark.md) | Guest boot time, image footprint, package/ABI support, and memory density |
| `browser-bench` | [HIP-1656](./hip-1656-project-seijaku-os2-browser2-benchmark.md), [HIP-1417](./hip-1417-hanzo-browser.md) | Headless agent loop latency, DOM conformance, auth, and extension support |
| `vm-bench` | [HIP-1656](./hip-1656-project-seijaku-os2-browser2-benchmark.md) | MicroVM cold boot, snapshot restore, density, and VirtIO throughput |
| `build-bench` | [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) | Clean/incremental build time, cache hit rate, and artifact determinism |
| `storage-bench` | [HIP-1324](./hip-1324-kv-buckets-of-versioned-values.md), [HIP-1344](./hip-1344-agent-optimized-storage-and-recovery.md) | SQL, KV, datastore, and S3 IOPS, tail latency, and crash recovery |
| `net-bench` | [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md), [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md), [HIP-1127](./hip-1127-gateway-edge-policy.md) | Pure-PQ ZAP `:9999` / UDS RPC latency, throughput, and overlay jitter |

#### 1.6 Axis 6 — Consensus, Crypto, Security and Stack (`OSI`)

| Suite | Governing HIPs | Primary Measurement |
| :--- | :--- | :--- |
| `consensus-bench` | [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md), [HIP-0902](./hip-0902-proof-of-code.md) | Quasar finality latency, throughput under fault injection, and sync time |
| `crypto-bench` | [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md), [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) | ML-KEM-1024, ML-DSA-65/87, SLH-DSA, and mTLS 1.3 handshake cycles/latency |
| `sec-bench` | [HIP-1047](./hip-1047-security-scanning.md), [HIP-1340](./hip-1340-principal-identity-statements-and-clearance.md) | Sandbox escape resistance, RLS fail-closed checks, and scanner precision |
| `auth-bench` | [HIP-1340](./hip-1340-principal-identity-statements-and-clearance.md), [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) | IAM UDS token issuance/verification latency, revocation, and KMS round-trip |
| `econ-bench` | [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md), [HIP-0025](./hip-0025-bot-agent-wallet-rpc-billing-protocol.md), [HIP-1223](./hip-1223-agentic-commerce-protocols.md) | Metering accuracy, settlement throughput, and unit-cost attribution |
| `stack-bench` | [HIP-0130](./hip-0130-open-core-split.md), [HIP-1474](./hip-1474-canonical-ecosystem-architecture-product-status-map.md), `HIP-1662` | **Stack Bench (Assembly Tax):** Hanzo vs Assembled OSS vs Closed Proprietary |

### 2. Measurement Contract

#### 2.1 Orthogonal Axes: Time and Space

All canonical suites MUST support two orthogonal views over the same signed receipts:

1. **Time (Longitudinal Progression):** Track identical pinned tasks across Git commits, semver releases, and model
   generations on matched hardware and quiet-host load. Time series MUST record `repo_sha`, `engine_build`, and
   `base_model_sha256` so regressions localize to a single commit or checkpoint. Automated daily Factory CI runs
   (`.hanzo/workflows/daily-benchmarks.yml` on `linux-arm64` and `linux-amd64`) emit `--axis time` receipts to
   `/v1/research/runs` for continuous tracking against Hanzo commits and upstream or vendor upgrades.
2. **Space (Pareto Frontier):** Compare arms simultaneously across models, quantization formats (`BF16`, `NVFP4`,
   `Q8_0`, `Q4_0`, `PTQ1_0`, `PQ2_0`, `2-bit MLX`), agent topologies, microVM/browser runtimes, stack classes, and
   hardware targets. Space views MUST plot accuracy or throughput against latency, memory, energy, or dollar cost
   without collapsing multi-objective tradeoffs into opaque scores.

#### 2.2 Statistical Rigor

Every published metric MUST satisfy the following statistical requirements:

1. **Binary and Proportion Outcomes:** Report sample count `n`, passed count `pass`, exact rate `pass / n`, and
   **Wilson 95% confidence interval** (`wilson_ci_low`, `wilson_ci_high`).
2. **Paired Arm Comparisons:** Comparing Candidate arm $B$ against Baseline arm $A$ MUST execute on the exact same
   item set and report the **exact two-sided McNemar test** (`mcnemar_p`, discordant counts
   $b = |A\text{ pass}, B\text{ fail}|$ and $c = |A\text{ fail}, B\text{ pass}|$). Unpaired score diffs MUST NOT be
   presented as statistically verified gains.
3. **Latency and Continuous Outcomes:** Report full distribution quantiles — `min_ms`, `median_ms`, `mean_ms`,
   `p95_ms`, `max_ms` — alongside `n` and the raw `samples_ms` array.

#### 2.3 Mandatory Fork-vs-Upstream Head-to-Head Rule

Every Hanzo fork, storage engine, runtime, or agent harness MUST ship a matched paired arm against its vanilla upstream
on identical hardware, dataset, and workload. Unpaired marketing claims without a pinned upstream baseline receipt are
invalid.

| Hanzo Arm | Mandatory Upstream Baseline | Governing Suite |
| :--- | :--- | :--- |
| `hanzo-datastore` | ClickHouse | `storage-bench` |
| `hanzo-sql` | PostgreSQL | `storage-bench` |
| `hanzo-kv` | Valkey / Redis | `storage-bench` |
| `hanzo-s3` | MinIO | `storage-bench` |
| `hanzo-engine` | `llama.cpp` / `vLLM` | `engine-bench` |
| `hanzo-vm` | Firecracker / QEMU | `vm-bench` |
| `nanobrowser` | Chromium / WebKit | `browser-bench` |
| `hanzo-dev` | Codex / Claude Code | `agent-bench`, `code-bench` |
| `quasar` | CometBFT | `consensus-bench` |

Both arms MUST pin exact version/commit SHA, hardware profile, and quiet-host load state inside the same campaign
receipt set.

#### 2.4 Anti-Gaming 35% Public / 65% Sealed Holdout and Official Verification Queue

To prevent benchmark memorization, prompt stuffing, and silent routing cheats while preserving open reproducibility,
every scored suite MUST partition its item corpus into two disjoint splits:

1. **35% Public Open Split (`public_open_35`):** Published openly in `hanzoai/bench` so any developer or auditor can
   inspect fixtures, verify scoring logic, and run local reproduction checks.
2. **65% Sealed Private Holdout (`sealed_holdout_65`):** Stored strictly private (`trainable: false`) inside Hanzo
   measurement infrastructure. Sealed holdouts enforce:
   - **Rotated Canary Items:** Per-edition canary probes detecting memorized answers or leaked prompts.
   - **Dynamic Procedural Perturbations:** Semantics-preserving variable, schema, and input transformations generated
     deterministically per evaluation edition.
   - **Decontamination Gate:** Every training shard MUST pass 13-gram and embedding decontamination against all sealed
     splits and enforce the active `exclusion-manifest` (including `gpqa-exclusion-manifest-v1`).
   - **Timing and Distribution Anomaly Checks:** Automated detection of abnormal `public_open_35` vs
     `sealed_holdout_65` score gaps, latency bimodality indicative of hidden routing switches, or response-length
     anomalies.
3. **Official Run Queue (`/v1/bench/submit`):**
   - External providers and maintainers enter the **Hanzo Official Queue** by submitting an API endpoint and scoped API
     key (or a pinned OCI image digest / standalone binary SHA-256) to `POST /v1/bench/submit`.
   - Isolated Hanzo measurement runners execute the full **100% suite** (`public_open_35` + `sealed_holdout_65`)
     directly against the submitted target, pinning `checkpoint_sha256` (via `/v1/learning/identity` where supported),
     per-item `request_id`, wall-clock latency quantiles, and metered cost.
   - Completed official runs emit `hanzo.bench.receipt.v1` signed with both FIPS 180-4 SHA-256 (`receipt_sha256`) and
     `ML-DSA-65` (`signature_mldsa65`).
   - `https://hanzo.ai/benchmarks` MUST visually and structurally separate **Official Verified (100%)** rows executed
     by the Official Queue from **Public Open (35%)** self-submitted runs (`verification_tier: "official_100"` vs
     `"public_open_35"`).

#### 2.5 Provenance, Checkpoint Identity, and Receipt Integrity

Every run of any canonical suite MUST emit a deterministic JSON receipt conforming to `hanzo.bench.receipt.v1`:

```json
{
  "schema": "hanzo.bench.receipt.v1",
  "suite": "llm-bench",
  "axis": "models-intelligence",
  "index": "HII",
  "verification_tier": "official_100",
  "split_coverage": {
    "public_open_35": true,
    "sealed_holdout_65": true,
    "canary_clean": true
  },
  "track": "weight_only",
  "arm": "zen7-35b-a3b-bf16",
  "repo_sha": "<40-hex-git-sha>",
  "engine_build": "<semver+commit>",
  "base_model_sha256": "<64-hex-sha256>",
  "no_dflash": true,
  "host_arch": "aarch64",
  "host_kernel": "6.12.x",
  "host_contention": {
    "load_1m": 0.18,
    "quiet_host": true,
    "concurrent_gpu_jobs": 0
  },
  "metrics": {
    "n": 198,
    "pass": 142,
    "rate": 0.7172,
    "wilson_ci_low": 0.6508,
    "wilson_ci_high": 0.7754,
    "mcnemar_p": 0.0124,
    "min_ms": 412.1,
    "median_ms": 884.6,
    "mean_ms": 931.4,
    "p95_ms": 1620.8,
    "max_ms": 2104.3
  },
  "samples": [
    {
      "item_id": "item-0001",
      "split": "public_open_35",
      "request_id": "req-0194...",
      "pass": true,
      "latency_ms": 842.3
    }
  ],
  "trainable": false,
  "receipt_sha256": "<64-hex-fips-180-4-sha256>",
  "signature_mldsa65": "<base64-mldsa65-signature>"
}
```

Normative integrity rules:

1. **Ledger Sync and Digest:** Every receipt MUST carry a FIPS 180-4 SHA-256 digest (`receipt_sha256`) computed over
   canonical JSON (excluding `receipt_sha256` and `signature_mldsa65`), append to the local WAL at `~/.hanzo/research`,
   and sync to `/v1/research`. Official Queue runs MUST additionally carry `signature_mldsa65`.
2. **Direct Engine Identity Verification:** Model benchmarks MUST NOT run through a fallback routing alias. Before
   sampling starts, `hanzo-bench` MUST query `/v1/learning/identity` on the target serving engine, verify
   `base_model_sha256` against the declared arm, and record `base_model_sha256`, `engine_build`, `host_contention`,
   and per-sample `request_id`. If identity verification fails or drifts mid-run, the run MUST abort and refuse
   receipt emission.
3. **Drafting Control (`no_dflash`):** Paired model and engine comparisons MUST set `no_dflash: true` or hold drafting
   configuration strictly identical across both arms.
4. **Track Isolation (`weight_only` vs `adaptive_zen8`):** Receipts MUST declare `track: "weight_only"`
   (`HMEM=OFF, PLE=OFF, TTT=OFF`) or `track: "adaptive_zen8"` (`HMEM=ON, PLE=ON, TTT=ON`). Dashboards and tables MUST
   NOT stitch `weight_only` and `adaptive_zen8` measurements onto the same comparison row.
5. **Sealed Test Privacy and Aggregate-Only Disclosure:** Any receipt retaining `sealed_holdout_65` item payloads
   MUST remain private and carry `"trainable": false`. Public disclosure of `sealed_holdout_65` MUST be strictly
   limited to aggregate statistics (pass rate, Wilson 95% CI, exact McNemar `p`, latency/cost quantiles,
   `canary_clean`, and signed `receipt_sha256` / `signature_mldsa65`) — NEVER item-level commentary, traces, prompts,
   or hints.

#### 2.6 Pure-Rust Implementation Mandate

All canonical benchmark suites in `hanzoai/bench` MUST be implemented in pure Rust (`hanzo-bench`), compiled with
`#![deny(warnings)]`, and produce zero-Python standalone binaries. Python benchmark harnesses, wrapper scripts, or
post-processing evaluators MUST NOT be used in `hanzoai/bench` or release qualification pipelines.

### 3. Stack Bench — Assembly Tax Protocol (`stack-bench`)

#### 3.1 Definition of Assembly Tax

Modern AI and cloud deployments pay a measurable **Assembly Tax** whenever separate services or external SaaS vendors
are glued together at runtime:

$$\text{AssemblyTax}(S, W) = \text{Cost}(S, W) - \text{Cost}(\text{hanzo}, W)$$

measured across latency (`ms`), memory (`rss_total_mb`), serialization hops, TLS/authentication boundary crossings,
external WAN round-trips, configuration surface (`config_files`), secret-sprawl (`secret_stores`), cold-start time,
fault-recovery time, and sovereignty constraints.

**Stack Bench (`stack-bench`, under `OSI`)** measures **Hanzo** (`hanzo`) across all three stack classes: unified,
assembled open-source, and closed proprietary.

#### 3.2 Evaluated Stack Classes and Profiles

Every `stack-bench` campaign MUST tag each arm with one of three canonical `stack_class` values:

| `stack_class` | `stack_profile` | Reference Topology | Primary Tax Vectors |
| :--- | :--- | :--- | :--- |
| `unified` | `hanzo` | Single daemon (`hanzod`), Pure-PQ ZAP `:9999`, UDS IAM/KMS, 1 DB per service (`hanzo-sql`, `hanzo-kv`, `hanzo-datastore`, Hanzo S3), `hanzo-engine`, `Gen`/`Mugen`, `hanzo-vm`, Factory CI | Baseline (`vendor_count = 1`, `external_wan_hops = 0`, `sovereign_weights = true`, `sovereign_data = true`) |
| `oss-assembled` | `oss-ai-stack` | 7–10 OSS services: standalone LLM proxy + inference server + OIDC provider + secrets vault + Postgres + Redis + vector DB + reverse proxy + observability collector | HTTP/JSON hop inflation, per-process RAM floor, repeated TLS/JWT checks, config & secret sprawl |
| `oss-assembled` | `oss-cloud-stack` | 8–10 OSS services: container orchestrator + ingress controller + external IAM + KMS + multi-instance DBs + object store + log/metrics stack | Control-loop overhead, sidecar memory tax, cross-service schema/policy drift |
| `oss-assembled` | `oss-dev-stack` | 7–9 OSS services: Git server + CI runner + artifact registry + container sandbox + code agent + MCP bridge + local proxy | Cold build/sandbox setup, auth token bridging, duplicate caches and networks |
| `proprietary-closed` | `prop-hyperscaler-stack` | Managed closed LLM API (Bedrock/OpenAI) + Cognito/Auth0 + Secrets Manager + RDS + ElastiCache + Datadog + GitHub Enterprise | External WAN RTT, multi-vendor egress & token markups, per-seat + per-token double metering, zero weight sovereignty, non-reproducible checkpoints, cross-vendor blast radius |
| `proprietary-closed` | `prop-saas-ai-stack` | Closed Frontier API + Clerk + Pinecone + Supabase + LangSmith + Vercel + GitHub | Multi-hop public internet RTT, vendor egress & metering sprawl, opaque silent model drift, zero weight/data sovereignty, cascading third-party outages |

#### 3.3 Matched Workload Scenarios (`AT1..AT4`)

All arms in a paired `stack-bench` run MUST execute the same four deterministic scenarios on matched local hardware
(and documented WAN region for `proprietary-closed` profiles):

1. **`AT1` — End-to-End Authenticated Agent Request:** Client submits an authenticated request; stack verifies user
   and org identity, resolves a scoped secret, executes a bounded model inference call with deterministic seed/prompt,
   enforces tenant isolation, and writes an immutable audit entry.
2. **`AT2` — Multi-Agent Task with Memory, Tool Call, and Sandboxed Test:** A lead agent delegates a coding task to two
   workers that query semantic memory, invoke an MCP tool, edit a fixture repository, execute a unit test inside an
   isolated sandbox (`hanzo-vm` vs reference runtime), and return a verified result.
3. **`AT3` — Cold Stack Startup:** Measure elapsed time from stopped services (cold process tables) to first verified
   authenticated request returning valid payload, plus total resident memory (`rss_total_mb`), open file descriptors,
   configuration file count (`config_files`), and distinct secret stores (`secret_stores`).
4. **`AT4` — Failure Recovery and Blast Radius:** Inject a deterministic single-component fault (restart or network
   partition of auth, cache, or worker backend); measure time to healthy authenticated serving (`recovery_ms`), failed
   request count during failover, and whether an external vendor outage halts unrelated local workflows.

#### 3.4 `stack-bench` Receipt Extension Schema

Every `stack-bench` receipt extends `hanzo.bench.receipt.v1` with a normative `stack` object:

```json
{
  "schema": "hanzo.bench.receipt.v1",
  "suite": "stack-bench",
  "axis": "consensus-crypto-security-stack",
  "index": "OSI",
  "scenario": "AT1",
  "stack": {
    "stack_class": "unified",
    "stack_profile": "hanzo",
    "vendor_count": 1,
    "service_count": 1,
    "external_wan_hops": 0,
    "sovereign_weights": true,
    "sovereign_data": true,
    "reproducible_checkpoint": true,
    "auth_tls_crossings": 1,
    "serialization_hops": 1,
    "config_files": 1,
    "secret_stores": 1,
    "rss_total_mb": 412.5,
    "cold_start_ms": 620.4,
    "recovery_ms": 185.0,
    "assembly_tax_ms": 0.0,
    "assembly_tax_ratio": 1.0
  }
}
```

Mandatory fields for `stack-bench` receipts:

- `stack_class`: `"unified"` | `"oss-assembled"` | `"proprietary-closed"`
- `stack_profile`: canonical profile ID from §3.2
- `vendor_count`: count of independent vendor or control-authority boundaries crossed in the request path
- `service_count`: count of separately deployed processes or managed services required to complete the scenario
- `external_wan_hops`: count of public-internet or external-cloud network hops per scenario execution (`0` for local
  sovereign execution)
- `sovereign_weights`: boolean indicating whether model weights are locally inspectable, SHA-256 verifiable, and
  executable without external vendor control
- `sovereign_data`: boolean indicating whether prompts, memory, secrets, and audit logs remain inside operator-owned
  storage without third-party retention
- `reproducible_checkpoint`: boolean indicating whether `/v1/learning/identity` (`base_model_sha256`) or equivalent
  cryptographic weight identity is verifiable by the operator
- `auth_tls_crossings`, `serialization_hops`, `config_files`, `secret_stores`: integer counts of runtime and
  operational tax points
- `rss_total_mb`, `cold_start_ms`, `recovery_ms`: measured resource and resilience costs
- `assembly_tax_ms`: `arm_median_ms - hanzo_median_ms` on the matched scenario
- `assembly_tax_ratio`: `arm_median_ms / hanzo_median_ms`

### 4. Release Gate and Publication Contract

1. **Candidate to Release Promotion:** Every release candidate MUST produce quiet-host, commit-bound
   `hanzo.bench.receipt.v1` artifacts for all applicable suites across the Hanzo Benchmark Standard matrix, including matched
   Fork-vs-Upstream pairs (§2.3).
2. **Automatic Regression Blocking:** Promotion from Candidate to Release MUST be blocked if any gated suite exhibits:
   - a binary accuracy drop outside the Baseline Wilson 95% confidence interval with paired exact McNemar `p < 0.05`,
   - a latency `p95_ms` or `rss_total_mb` regression exceeding the suite's pre-registered tolerance on a quiet host,
   - a checkpoint identity mismatch (`/v1/learning/identity`) or anti-gaming split anomaly (§2.4), or
   - a missing or invalid `receipt_sha256` / `signature_mldsa65` digest.
3. **Live Publication (`https://hanzo.ai/benchmarks`):** The public benchmark dashboard MUST render directly from
   signed `/v1/research` receipts, displaying `verification_tier` (`Official Verified (100%)` vs `Public Open (35%)`),
   `receipt_sha256`, `repo_sha`, `base_model_sha256`, `track`, `n`, Wilson 95% CI, McNemar `p`, and full latency
   quantiles. Negative and null results MUST be published alongside positive gains without selective omission.

### 5. Evidence-Bound Reviews (`https://hanzo.ai/reviews`)

Every written engineering review or comparison published at `https://hanzo.ai/reviews` covering a model, engine,
fork, upstream project, assembled OSS stack, or closed proprietary system MUST bind 1:1 to measured receipts:

1. **Comment ONLY on the 35% Public Open Benchmarks:** Written reviews and qualitative error or behavior commentary on
   `https://hanzo.ai/reviews` MUST strictly reference ONLY the **35% Public Open Split (`public_open_35`)** and
   objective architecture/license facts. For the **65% Sealed Holdout (`sealed_holdout_65`)**, Hanzo MUST publish ONLY
   aggregate numbers (pass rate, Wilson 95% CI, exact McNemar `p`, latency/cost quantiles, `canary_clean`, and signed
   `hanzo.bench.receipt.v1` SHA-256 digest) — NEVER item-level commentary, traces, prompts, or hints — preventing
   leakage or gaming of the sealed 65% split.
2. **Receipt Digest Binding:** Every quantitative claim MUST link directly to its `hanzo.bench.receipt.v1`
   `receipt_sha256` (and `signature_mldsa65` for Official Queue runs) in `/v1/research`. Unsupported claims or
   unverified vendor numbers MUST NOT appear as factual measurements.
3. **Index and Verification Badge:** Each review header MUST declare its exact index placement (`HII`, `RSI`, `OSI`,
   or `stack-bench` under `OSI`) and display its verification tier badge (`Official Verified (100%)` vs
   `Public Open (35%)`).
4. **Exact Reproduction Command:** Every review MUST publish the exact `hanzo-bench <suite> ...` command, pinned
   `repo_sha` / OCI digest / binary SHA-256, hardware specification, and `track` (`weight_only` vs `adaptive_zen8`)
   needed to reproduce the public split.
5. **Objective License and Feature Matrix:** Every review MUST include a factual license, deployment model,
   `sovereign_weights`, `sovereign_data`, and feature matrix so readers evaluate architecture and measured numbers
   impartially.

## Security Considerations

1. **Isolated Execution of Evaluated Code:** Suites executing untrusted code, browser sessions, external OCI images,
   or adversarial inputs (`code-bench`, `agent-bench`, `browser-bench`, `sec-bench`, `stack-bench`, and Official Queue
   submissions) MUST run inside unprivileged ephemeral microVMs (`hanzo-vm`) with strict CPU, memory, network, and
   wall-clock limits.
2. **Tamper-Evident Receipts:** Receipts carry FIPS 180-4 SHA-256 digests, `ML-DSA-65` Official Queue signatures, and
   commit/checkpoint hashes so post-hoc editing or silent model substitution is detectable automatically by
   `/v1/research`.
3. **Sealed Test Protection:** The 65% sealed holdout (`sealed_holdout_65`), decontamination gates
   (`exclusion-manifest`, `gpqa-exclusion-manifest-v1`), and `"trainable": false` receipt enforcement prevent
   benchmark leakage into training pipelines and public exports.
4. **No Plaintext Credentials:** `stack-bench`, `auth-bench`, and `/v1/bench/submit` runs MUST resolve scoped API keys
   and test credentials through ephemeral KMS bindings and MUST NOT persist secrets in receipts or logs.

## References

- [HIP-0001](./hip-0001-ai-coin-hanzos-native-currency.md) — AI Coin: Hanzo's Native Currency
- [HIP-0002](./hip-0002-hamiltonian-large-language-models-hllms-specification.md) — Hamiltonian Large Language Models
- [HIP-0003](./hip-0003-jin-multimodal-ai-architecture.md) — Jin Multimodal AI Architecture
- [HIP-0004](./hip-0004-llm-gateway-unified-ai-provider-interface.md) — LLM Gateway Unified AI Provider Interface
- [HIP-0005](./hip-0005-post-quantum-security-for-ai-infrastructure.md) — Post-Quantum Security for AI Infrastructure
- [HIP-0009](./hip-0009-agent-sdk-multi-agent-orchestration-framework.md) — Agent SDK Multi-Agent Orchestration
- [HIP-0025](./hip-0025-bot-agent-wallet-rpc-billing-protocol.md) — Bot Agent Wallet RPC Billing Protocol
- [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md) — ZAP Inter-VM Cognitive Transport
- [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md) — Consensus Plugin Placement Platform
- [HIP-0130](./hip-0130-open-core-split.md) — Open Core Split
- [HIP-0210](./hip-0210-safety-evaluation-framework.md) — Safety Evaluation Framework
- [HIP-0250](./hip-0250-sustainability-standards-alignment.md) — Sustainability Standards Alignment
- [HIP-0300](./hip-0300-unified-mcp.md) — Unified MCP
- [HIP-0301](./hip-0301-python-sdk-agent-runtime-protocols.md) — Agent Runtime Protocols
- [HIP-0311](./hip-0311-hanzo-intelligence-index-and-rsi-benchmark-standard.md) — Hanzo Intelligence Index (`HII v1.0`)
- [HIP-0506](./hip-0506-hanzo-studio-agentic-creative-runtime.md) — Hanzo Studio Agentic Creative Runtime
- [HIP-0526](./hip-0526-semantic-memory.md) — Semantic Memory
- [HIP-0902](./hip-0902-proof-of-code.md) — Proof of Code
- [HIP-1047](./hip-1047-security-scanning.md) — Security Scanning
- [HIP-1105](./hip-1105-benchmark-measurement-arena.md) — Benchmark Measurement Arena
- [HIP-1127](./hip-1127-gateway-edge-policy.md) — Gateway Edge Policy
- [HIP-1132](./hip-1132-index-search.md) — Index Search
- [HIP-1147](./hip-1147-search-hybrid-retrieval.md) — Search Hybrid Retrieval
- [HIP-1173](./hip-1173-network-the-zero-trust-overlay.md) — Network Zero-Trust Overlay
- [HIP-1210](./hip-1210-agents-define-run-keep.md) — Agents: Define, Run, Keep
- [HIP-1223](./hip-1223-agentic-commerce-protocols.md) — Agentic Commerce Protocols
- [HIP-1260](./hip-1260-knowledge.md) — Knowledge
- [HIP-1324](./hip-1324-kv-buckets-of-versioned-values.md) — KV Buckets of Versioned Values
- [HIP-1330](./hip-1330-dev-the-agent-loop.md) — Dev: The Agent Loop
- [HIP-1340](./hip-1340-principal-identity-statements-and-clearance.md) — Principal Identity and Clearance
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Hanzo CA Post-Quantum PKI
- [HIP-1344](./hip-1344-agent-optimized-storage-and-recovery.md) — Agent-Optimized Storage and Recovery
- [HIP-1345](./hip-1345-agent-aware-model-serving-and-cache-reuse.md) — Agent-Aware Model Serving and Cache Reuse
- [HIP-1346](./hip-1346-evidence-grounded-retrieval-and-decision-evaluation.md) — Evidence-Grounded Retrieval Evaluation
- [HIP-1347](./hip-1347-event-driven-agent-reliability.md) — Event-Driven Agent Reliability
- [HIP-1413](./hip-1413-hanzo-audio.md) — Hanzo Audio
- [HIP-1417](./hip-1417-hanzo-browser.md) — Hanzo Browser
- [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) — Decentralized Intelligence Factory and PoUI
- [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) — Hanzo Mesh Collective Intelligence
- [HIP-1474](./hip-1474-canonical-ecosystem-architecture-product-status-map.md) — Canonical Ecosystem Architecture Map
- [HIP-1521](./hip-1521-hanzo-bench-verification-suites.md) — Hanzo Bench Verification Suites and Science Ledger Receipts
- [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) — Canonical Naming and Pure-PQ ZAP
- [HIP-1656](./hip-1656-project-seijaku-os2-browser2-benchmark.md) — Operating Systems Index (`OSI v1.0`)
- [HIP-1657](./hip-1657-koku-shared-global-kv-and-memory-infrastructure.md) — Koku Shared Global KV Infrastructure
- [HIP-1658](./hip-1658-koan-block-diffusion-drafting-and-verification.md) — Koan Block-Diffusion Drafting
- [HIP-1659](./hip-1659-hannya-scientific-and-mathematical-intelligence.md) — Hannya Scientific Intelligence
- [HIP-1660](./hip-1660-sho-full-duplex-multimodal-perception-for-jin.md) — Sho Full-Duplex Multimodal Perception
- [HIP-1661](./hip-1661-sekai-predictive-and-generative-world-models.md) — Sekai Predictive and Generative World Models

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
