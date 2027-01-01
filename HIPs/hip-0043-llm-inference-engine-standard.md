---
hip: "0043"
title: Hanzo Engine — LLM Inference Engine Standard
author: Hanzo AI Team
type: Standards Track
category: Core
status: Final
implementation-rust: shipped
implementation-cpp: shipped
created: 2026-02-23
updated: 2026-02-24
requires: HIP-0004, HIP-0019, HIP-0039
---


# HIP-0043: Hanzo Engine — LLM Inference Engine Standard

## Abstract

This proposal defines Hanzo Engine, the high-performance LLM inference runtime for cloud and datacenter GPU deployment. The engine serves Zen models (HIP-0039). Its source has a model module per Zen generation: `zen5`, `zen6` and `zen7` (with `zen7_adapters` and `zen7_loop`).

The engine is a Rust-based inference server forked from mistral.rs ([factory.hanzo.ai/hanzoai/engine](https://factory.hanzo.ai/hanzoai/engine)), extended with Hanzo-specific optimizations for PagedAttention, FlashAttention, in-situ quantization (ISQ), speculative decoding, and continuous batching. It implements one module per model architecture, listed in `hanzo-engine/src/models`, across CUDA, Metal, ROCm, Vulkan and CPU backends. It exposes an OpenAI-compatible HTTP API, a Rust SDK, a Python SDK (via PyO3), and an MCP interface, and serves as the execution backend for the LLM Gateway (HIP-0004) and the Enso router (HIP-0510).

The engine supports GGUF, SafeTensors, AWQ, GPTQ, HQQ, FP8, and AFQ model formats. Quantization options include ISQ (in-situ), GGUF, GPTQ, AWQ, HQQ, FP8, and AFQ. It is designed for deterministic memory management and zero-downtime model swaps.

The engine is built on the Hanzo ML framework (Candle, [factory.hanzo.ai/hanzoai/ml](https://factory.hanzo.ai/hanzoai/ml)) for core tensor operations and GPU kernel dispatch.

It is also a library: `hanzo_engine` for Rust callers and `hanzo_engine_ffi`, the C ABI that HIP-0113 providers load. A device SHOULD run one engine per GPU so a single scheduler can account for all memory allocations. Under [HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R7 the engine MUST run inside `hanzod` on the host.

**Repository**: [factory.hanzo.ai/hanzoai/engine](https://factory.hanzo.ai/hanzoai/engine) (mistral.rs fork, Rust)
**ML Framework**: [factory.hanzo.ai/hanzoai/ml](https://factory.hanzo.ai/hanzoai/ml) (Candle, Rust)
**Port**: 36900 by default
**Binary**: `hanzo-engine`
**Container**: `ghcr.io/hanzoai/engine:<semver>@sha256:<digest>` (immutable digest-pinned release per HIP-0036)
**APIs**: OpenAI-compatible HTTP, Rust SDK, Python SDK (PyO3), MCP

## Motivation

HIP-0039 defines the Zen model family, and HIP-0510 the Enso router that picks a model per request. HIP-0004 defines the LLM Gateway that proxies across 100+ providers. Neither specifies how models are actually loaded into GPU memory, how tokens are generated, or how concurrent requests share hardware resources. That is the domain of the inference engine.

Production model serving has concrete problems that existing tools address incompletely:

1. **OOM kills are unacceptable in production.** Python-based servers (vLLM, TGI) rely on garbage collection for memory reclamation. Under sustained load with variable-length sequences, GC pauses cause memory spikes that exceed GPU capacity. The process is killed by the OOM killer, dropping all in-flight requests. Rust's deterministic memory model eliminates this failure mode.

2. **The Python GIL serializes request scheduling.** vLLM and TGI schedule requests in Python. Under high concurrency, the GIL becomes a bottleneck for the scheduling loop itself -- not the GPU compute, but the CPU-side decision of which requests to batch together. The engine's scheduler is Rust and runs beside the GPU work without that lock. No latency figure is claimed here.

3. **Cold start time matters for autoscaling.** Python inference servers import a framework, load drivers and compile kernels before they serve. The engine is one binary and does none of that at start, which helps autoscaling. No start time is claimed here.

4. **Single-GPU deployments need maximum efficiency.** vLLM is optimized for multi-GPU tensor parallelism. For single-GPU serving (the common case for zen6-nano, zen6 and the 35B-A3B zen7), its abstractions add overhead. No measured comparison is published here.

5. **Edge and on-premises deployments cannot run Python.** Embedded systems, air-gapped environments, and appliance form factors require a single static binary. The engine compiles to a self-contained binary with no runtime dependencies beyond the GPU driver.

6. **Multiple quantization formats serve different deployment targets.** Consumer hardware runs GGUF. Datacenter GPUs run AWQ or GPTQ. Research clusters run full-precision SafeTensors. A single engine must support all formats without separate codebases.

## Design Philosophy

### Why Rust over Python

This decision is not about language preference. It follows from three production constraints:

**Constraint 1: Deterministic memory usage.** A GPU has a fixed amount of VRAM. The engine must know, at compile time and at model load time, the maximum memory it will consume. Rust's ownership model guarantees that every allocation has a single owner with a known lifetime. There is no garbage collector that might defer deallocation, causing temporary memory spikes. When a request completes, its KV cache blocks are freed immediately, not "eventually."

**Constraint 2: No GIL.** The inference pipeline has CPU-bound stages (tokenization, sampling, scheduling) and GPU-bound stages (attention, FFN). These must run concurrently. In Python, CPU-bound work across threads is serialized by the GIL. The standard workaround -- multiprocessing -- duplicates model weights in memory. Rust's `tokio` async runtime and `rayon` data parallelism run all stages concurrently on a single process with zero duplication.

**Constraint 3: Single-binary deployment.** The engine ships as one static binary (`hanzo-engine`) that includes the HTTP server, tokenizer, model loader, CUDA/Metal kernels, and health check endpoints. No virtualenv, no pip, no dynamic library resolution. This simplifies container images (FROM scratch), reduces attack surface, and eliminates "works on my machine" deployment failures.

## Specification

### Architecture Overview

The engine implements a six-stage pipeline for each inference request:

```
Request → Tokenize → Schedule → Prefill → Decode → Sample → Response
            │           │          │         │         │
            ▼           ▼          ▼         ▼         ▼
        Tokenizer    Scheduler   GPU      GPU     Sampler
        (CPU)        (CPU)     Compute  Compute    (CPU)
                        │
                        ▼
                   KV Cache Manager
                   (PagedAttention)
```

**Stage 1: Tokenization.** Input text is converted to token IDs using the model's byte-level BPE tokenizer. The engine uses a Rust-native tokenizer (HuggingFace `tokenizers` crate) that runs at >1M tokens/sec on a single CPU core. Tokenization runs on a dedicated thread pool to avoid blocking the GPU pipeline.

**Stage 2: Scheduling.** The scheduler decides which requests to batch together for the next forward pass. It implements continuous batching: new requests are inserted into the running batch without waiting for existing requests to complete. The scheduler considers GPU memory pressure, request priority, and sequence length when forming batches.

**Stage 3: Prefill.** For new sequences, the engine computes attention over all input tokens in parallel. This is the compute-intensive phase where the model "reads" the prompt. Prefill throughput is measured in tokens/sec and is typically 10-50x higher than decode throughput because it benefits from parallelism.

**Stage 4: Decode.** For ongoing sequences, the engine generates one token at a time using autoregressive decoding. Each decode step runs the full model forward pass for a single token position, attending to all previous tokens via the KV cache.

**Stage 5: Sampling.** The model's output logits are converted to a token selection using the configured sampling strategy (temperature, top-p, top-k, repetition penalty, etc.). Sampling runs on CPU and is negligible in cost relative to the GPU stages.

**Stage 6: Response.** Generated tokens are detokenized and returned to the client. For streaming requests, each token is sent as an SSE event immediately after sampling.

### Model Loading

The engine loads models from three sources:

```yaml
Local Filesystem:
  Path: /models/{model_name}/
  Formats: SafeTensors, GGUF, GPTQ, AWQ
  Discovery: Scan directory for config.json + weight files

Hugging Face Hub:
  Registry: huggingface.co/zenlm/*
  Auth: HF_TOKEN environment variable
  Cache: ~/.cache/hanzo-engine/models/

Hanzo Object Storage (HIP-0405):
  Endpoint: models.hanzo.ai/zen/{model}/{version}/{format}/
  Auth: HANZO_API_KEY
  Cache: /var/cache/hanzo-engine/models/
```

Model loading is staged: first load the configuration and tokenizer (milliseconds), then load weights shard by shard into GPU memory. The health endpoint reports `loading` with a progress percentage during this phase. After weight loading, optional ISQ can quantize FP16 weights to INT8/INT4 in-place before serving begins.

### Supported Model Architectures

The engine implements a model module per architecture, in `hanzo-engine/src/models` and
`vision_models`. The modules for the Zen generations (HIP-0039) are:

| Zen generation | Engine modules | Notes |
|:--|:--|:--|
| Zen 7 | `zen7`, `zen7_adapters`, `zen7_loop` | 35B-A3B Sparse Hybrid MoE, `config.json` declares `Qwen4MoeForConditionalGeneration` |
| Zen 6 | `zen6`, `quantized_zen6`, `quantized_zen6_mtp`, `qwen3_dflash` | dense 27B and the ternary GGUF tiers (HIP-0904); drafters through MTP and DFlash 2 |
| Zen 5 | `zen5`, `quantized_qwen3_5_moe`, `quantized_qwen3_5_mtp`, `qwen3_next`, `gdn` | `Qwen3_5MoeForConditionalGeneration`: hybrid gated-delta-net and mixture of experts |
| other Qwen3 | `qwen3`, `qwen3_moe`, `quantized_qwen3`, `quantized_qwen3_moe` | embedding, guard and the smaller Zen lines |

The same directory holds modules for Llama, Mistral, Mixtral, Gemma, Phi, GLM, DeepSeek, Granite,
MiniMax and others. The module list at the repository head is the list of supported
architectures; this HIP carries no count. A Zen line the engine has no module for is not
served by it, whatever a card says (HIP-0039 §3.5).

New architectures are added by implementing the `ModelPipeline` trait:

```rust
pub trait ModelPipeline: Send + Sync {
    fn forward(
        &self,
        input_ids: &Tensor,
        positions: &Tensor,
        kv_cache: &mut KvCache,
        attention_mask: Option<&Tensor>,
    ) -> Result<Tensor>;

    fn config(&self) -> &ModelConfig;
    fn tokenizer(&self) -> &Tokenizer;
    fn device(&self) -> &Device;
}
```

### KV Cache and PagedAttention

The engine uses PagedAttention for KV cache management, which treats KV cache as virtual memory divided into fixed-size blocks.

```yaml
PagedAttention Configuration:
  Block Size: 16 tokens (default)
  Block Pool: Allocated at startup based on available GPU memory
  Allocation: On-demand per sequence, returned to pool on completion
  Sharing: Copy-on-write for shared prefixes (system prompts)
  Eviction: LRU when pool is exhausted (preempts lowest-priority sequences)

Memory Layout:
  # For a model with 80 layers, 64 KV heads, 128 head_dim (an illustration, not a Zen model)
  Block Memory: 80 layers * 2 (K+V) * 64 heads * 128 dim * 16 tokens * 2 bytes
             = 80 * 2 * 64 * 128 * 16 * 2 = 41,943,040 bytes (~40 MB per block)

  # With 80GB GPU, ~60GB available after model weights:
  Max Blocks: 60 GB / 40 MB = ~1,500 blocks
  Max Tokens: 1,500 * 16 = 24,000 tokens in-flight
```

**Copy-on-Write Prefix Sharing.** When multiple requests use the same system prompt, the engine detects the shared prefix and maps their KV cache blocks to the same physical memory. Only when the sequences diverge (user message) are new blocks allocated. Where every request to a model shares a system prompt, the shared blocks are stored once.

### Sampling and Decoding Strategies

The engine supports configurable sampling with the following parameters:

```yaml
Sampling Parameters:
  temperature: 0.0 - 2.0 (default: 1.0)
  top_p: 0.0 - 1.0 (nucleus sampling, default: 1.0)
  top_k: 0 - vocab_size (default: 0, disabled)
  min_p: 0.0 - 1.0 (minimum probability threshold, default: 0.0)
  repetition_penalty: 1.0 - 2.0 (default: 1.0)
  frequency_penalty: -2.0 - 2.0 (OpenAI-compatible, default: 0.0)
  presence_penalty: -2.0 - 2.0 (OpenAI-compatible, default: 0.0)
  max_tokens: 1 - model_max (default: model_max)
  stop: string[] (stop sequences)
  seed: u64 (deterministic sampling)

Logit Processing Order:
  1. Repetition penalty (multiplicative on seen tokens)
  2. Frequency/presence penalty (additive)
  3. Temperature scaling
  4. Top-k filtering
  5. Top-p (nucleus) filtering
  6. Min-p filtering
  7. Categorical sampling (or argmax if temperature=0)
```

### Speculative Decoding

Speculative decoding accelerates generation by using a small draft model to predict multiple tokens ahead, then verifying them in parallel with the target model.

```yaml
Speculative Decoding:
  Draft Model: A smaller model, or the target's own MTP or DFlash 2 drafter (HIP-0904)
  Speculation Length: 4-8 tokens (configurable)
  Acceptance: Modified rejection sampling to match target distribution
  Speedup: 2-3x on average for greedy/low-temperature generation

  Configuration:
    draft_model: "zenlm/zen6-nano-2b"
    num_speculative_tokens: 5

  Constraints:
    - Draft and target must share the same tokenizer
    - Speedup depends on acceptance rate (task-dependent)
    - Higher temperatures reduce acceptance rate
    - Not beneficial for high-temperature creative generation
```

Typical acceptance rates are 70-85% for code and structured text, 50-65% for creative writing.

### Continuous Batching

The engine forms batches dynamically, inserting new requests into running batches without synchronization barriers.

```yaml
Continuous Batching:
  Max Batch Size: Configurable (default: 256 sequences)
  Batch Formation: Every decode iteration
  Preemption: Lower-priority sequences swapped to CPU when GPU memory is full
  Priority: FIFO by default, configurable per-request

  Iteration Cycle:
    1. Check for new requests in the waiting queue
    2. Allocate KV cache blocks for new requests
    3. If memory insufficient, preempt lowest-priority running sequences
    4. Run prefill for new sequences
    5. Run decode for all active sequences
    6. Sample output tokens
    7. Check stopping conditions (max_tokens, stop sequences, EOS)
    8. Release completed sequences and their KV cache blocks
    9. Return to step 1
```

Unlike static batching, continuous batching achieves near-optimal GPU utilization because short sequences do not hold up long ones.

### API Specification

The engine exposes four API surfaces:

#### 1. OpenAI-Compatible HTTP API (port 36900)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/chat/completions` | POST | Chat completions (messages array, streaming via SSE) |
| `/v1/completions` | POST | Legacy text completions (prompt string) |
| `/v1/embeddings` | POST | Text embeddings (when embedding model is loaded) |
| `/v1/models` | GET | List loaded models |
| `/health` | GET | Engine health, model status, KV cache utilization |
| `/ready` | GET | Readiness probe (returns 200 when models are loaded) |
| `/alive` | GET | Liveness probe (returns 200 when process is healthy) |
| `/metrics` | GET | Prometheus metrics (configurable port, default 9090) |

Request and response formats follow the OpenAI API specification exactly. Streaming responses use Server-Sent Events with `text/event-stream` content type; each token is sent as a `data:` event, terminated by `data: [DONE]`.

#### 2. Rust SDK

The engine exposes a native Rust API via the `hanzo-engine` crate for direct in-process inference without HTTP overhead. This is used by Hanzo Edge (HIP-0050) and embedding pipelines.

```rust
use hanzo_engine::{Engine, EngineConfig, ChatMessage};

let engine = Engine::new(EngineConfig::from_yaml("engine.yaml")?)?;
let response = engine.chat_completion(vec![
    ChatMessage::user("Explain PagedAttention in one sentence."),
]).await?;
```

#### 3. Python SDK (PyO3)

A Python binding via PyO3 enables integration with Python ML pipelines without running a separate HTTP server:

```python
from hanzo_engine import Engine

engine = Engine.from_config("engine.yaml")
response = engine.chat_completion(
    messages=[{"role": "user", "content": "Hello"}],
    temperature=0.7,
)
```

#### 4. MCP Interface

The engine implements the Model Context Protocol (HIP-0010) for tool-augmented inference, allowing MCP clients to invoke engine capabilities as tools.

### Health and Metrics

```yaml
Metrics (all labeled by model):
  Counters:
    hanzo_engine_requests_total{model, status}      # Total inference requests
    hanzo_engine_tokens_generated_total{model}       # Total output tokens
    hanzo_engine_prompt_tokens_total{model}          # Total input tokens

  Histograms:
    hanzo_engine_time_to_first_token_seconds{model}  # TTFT distribution
    hanzo_engine_request_duration_seconds{model}     # End-to-end latency

  Gauges:
    hanzo_engine_tokens_per_second{model}            # Current throughput
    hanzo_engine_gpu_memory_used_bytes{gpu}          # GPU memory usage
    hanzo_engine_kv_cache_utilization{model}         # KV cache block ratio
    hanzo_engine_batch_size{model}                   # Current batch size
    hanzo_engine_queue_depth{model}                  # Waiting requests
```

### Multi-Model Serving

The engine can load multiple models simultaneously, partitioning GPU memory across them:

```yaml
# engine.yaml - Multi-model configuration
models:
  - name: zen6-nano-9b
    source: zenlm/zen6-nano-9b
    format: gguf
    quantization: null
    gpu_memory_fraction: 0.3
    max_batch_size: 128

  - name: zen6
    source: zenlm/zen6
    format: safetensors
    quantization: null
    gpu_memory_fraction: 0.7
    max_batch_size: 32

routing:
  strategy: model_name   # Route by "model" field in request
```

When GPU memory is insufficient for all configured models, the engine supports automatic offloading:

```yaml
Offloading Strategies:
  layer_split:
    # Split model layers across GPU and CPU
    gpu_layers: 60    # First 60 layers on GPU
    cpu_layers: 20    # Remaining 20 layers on CPU

  model_swap:
    # Unload inactive models to CPU, load on demand
    idle_timeout: 300s    # Swap to CPU after 5 minutes idle
    load_timeout: 10s     # Maximum time to swap back to GPU

  expert_offload:
    # MoDE-specific: keep active experts on GPU, inactive on CPU
    gpu_experts: 16       # Top-16 most-used experts on GPU
    cpu_experts: 48       # Remaining experts on CPU/NVMe
    prefetch: true        # Predict and prefetch likely experts
```

### Zen 8 stream accounting

The Zen 8 Neural MoE proposal in [HIP-1491](./hip-1491-zen8-neural-moe.md) defines an unbounded logical stream.
An engine claiming support MUST distinguish the active token window from
cumulative stream position. It MUST report peak working memory, fast-state
bytes and persistent storage separately. A request limit remains finite.
Restoring only fast weights MUST start a fresh window. A complete resume also
requires the authorized window, recurrent state and cursor from the same
checkpoint. A session reset MUST remove all three and its adaptive state.

### GPU Memory Management

The engine manages GPU memory through three regions:

```yaml
Memory Regions:
  Model Weights:
    Description: Static after loading
    Management: Allocated at startup, never freed during serving
    Sizing: Determined by model size and quantization

  KV Cache Pool:
    Description: Dynamic, managed by PagedAttention
    Management: Block-level allocation and deallocation
    Sizing: All remaining GPU memory after weights + scratch

  Scratch Space:
    Description: Temporary buffers for forward pass computation
    Management: Pre-allocated, reused across iterations
    Sizing: Function of max batch size and sequence length

Memory Budget Calculation:
  total_gpu_memory = detect_gpu_memory()
  model_weight_memory = model_size * bytes_per_param(quantization)
  scratch_memory = estimate_scratch(max_batch_size, max_seq_len)
  kv_cache_memory = total_gpu_memory * gpu_memory_utilization - model_weight_memory - scratch_memory
  num_kv_blocks = kv_cache_memory / block_size_bytes
```

The `gpu_memory_utilization` parameter (default: 0.90) controls what fraction of GPU memory the engine may use. Setting this below 1.0 leaves headroom for CUDA kernel allocations and prevents OOM under edge-case memory fragmentation.

### Configuration

The engine is configured via a YAML file and/or environment variables:

```yaml
# /etc/hanzo-engine/engine.yaml

server:
  host: 0.0.0.0
  port: 36900
  workers: 4                    # HTTP worker threads
  max_connections: 4096
  request_timeout: 300s         # Maximum request duration

models:
  - name: zen6
    source: zenlm/zen6          # HF repo or local path
    format: safetensors          # safetensors | gguf | gptq | awq
    quantization: null           # null (native) | isq-int8 | isq-int4
    revision: main               # Git revision / branch
    max_batch_size: 64
    max_seq_len: 131072

    speculative:
      draft_model: zenlm/zen6-nano-2b
      num_tokens: 5

    paged_attention:
      block_size: 16
      enable_prefix_caching: true
      max_prefix_cache_tokens: 4096

gpu:
  memory_utilization: 0.90
  device_ids: [0]               # GPU device IDs
  dtype: bfloat16               # float16 | bfloat16

logging:
  level: info                   # trace | debug | info | warn | error
  format: json                  # json | pretty

metrics:
  enabled: true
  port: 9090                    # Separate metrics port
  path: /metrics

health:
  port: 36900                    # Same as server by default
  path: /health
  readiness_path: /ready
  liveness_path: /alive
```

Environment variable overrides follow the pattern `HANZO_ENGINE_{SECTION}_{KEY}` (e.g., `HANZO_ENGINE_SERVER_PORT=36900`, `HANZO_ENGINE_GPU_DEVICE_IDS=0,1`).

### Streaming and Backpressure

SSE streaming flushes each token immediately with no buffering. If a client cannot consume fast enough, the engine buffers up to 1000 tokens per stream before applying backpressure, pausing decode for that sequence only. Client disconnection is detected within 1 second; disconnected sequences are cancelled and their KV cache freed immediately.

### Integration with LLM Gateway (HIP-0004)

The engine registers as a backend provider with the LLM Gateway:

```yaml
# LLM Gateway provider configuration
providers:
  hanzo-engine:
    type: openai_compatible
    base_url: http://engine:36900/v1
    api_key: internal-engine-key
    models:
      - zen6
      - zen6-nano-9b
    health_check:
      url: http://engine:36900/health
      interval: 10s
    priority: 1                 # Prefer engine over external providers

  hanzo-engine-edge:
    type: openai_compatible
    base_url: http://edge-engine:36900/v1
    models:
      - zen6-nano-2b
      - zen6-nano-4b
    priority: 2
```

The LLM Gateway routes requests for the Zen ids it is configured with to the engine. The Enso router (HIP-0510) may sit between them to handle task-aware routing and failover.

### Deployment on shared nodes

For GPU inference under [HIP-1146](./hip-1146-sandbox-compute-primitive.md) §R7,
the gateway routes requests to the node's `hanzod` inference service. Before
loading an engine or a model, `hanzod` MUST verify the platform signature over
each artifact's digest. Callers may select an approved model and supply inputs.
They MUST NOT supply executable code, kernels, plug-ins, CUDA tests or a path
from which the host loads weights.

Containers, Kubernetes pods and microVMs MUST NOT receive GPU resource claims,
device mounts or passthrough. Tenant GPU code remains unsupported until a
separate HIP authorizes isolated passthrough. Model routing, scaling and
failover MUST preserve these restrictions.

For CPU-only development on a personal machine, the standalone image can
run with this configuration. The shared-node rules above still apply to
any machine accepting tenant workloads.

```dockerfile
FROM ghcr.io/hanzoai/engine:<semver>@sha256:<digest>
COPY engine.yaml /etc/hanzo-engine/engine.yaml
EXPOSE 36900 9090
ENTRYPOINT ["hanzo-engine", "--config", "/etc/hanzo-engine/engine.yaml"]
```

### Local and browser execution profile

The existing Engine repository owns local inference backends. Add a
capability-discovered WebAssembly/WebGPU profile where supported; native
Metal, CPU and GPU paths remain independent. Publish model architecture,
quantization, context, memory, cache and operator support per backend.
A local-only request MUST fail closed when its backend, memory or model
is unavailable rather than switch to a remote provider. Model downloads
are opt-in, pinned and license-checked; offline inference tests MUST deny
external traffic. Use HIP-1414 for browser lifetime and placement rules.
Report time to first token, throughput, peak resident and device memory,
energy where measurable, task accuracy and failure rate on named hardware;
never infer full native parity from a successful small-model demo.

### Evolutionary kernel and inference profile

HIP-1401/1403 permit typed, authorized candidates for kernel selection/code, quantization, batching, cache policies and inference scheduling. Isolate compilation and execution; prove numerical correctness, memory safety, resource limits and differential parity before timing; preserve baseline, hardware, compiler, precision, warmup, workload, seeds and artifact digests. Report quality, p50/p95 latency, throughput, memory and full search cost separately. A faster kernel with a correctness or safety regression is ineligible. Native release gates, canary and tested rollback remain authoritative.


## Performance Benchmarks

No benchmark is part of this standard. A figure carries its harness, revision, hardware and date
(HIP-0039 §3.6); the one receipt in the Zen6 repositories is HIP-0904 §6. Throughput and latency
for a given model on a given device are measured on that device with `hanzo-bench`.

## Security Considerations

### Network Security

The engine listens on port 36900 and should not be exposed directly to the internet. It is designed to sit behind the LLM Gateway or a reverse proxy that handles authentication, rate limiting, and TLS termination.

```yaml
Security Model:
  Authentication: Delegated to LLM Gateway (API keys)
  TLS: Terminated at load balancer or Gateway
  Internal Auth: Optional bearer token for engine-to-engine communication

  HANZO_ENGINE_AUTH_TOKEN: "internal-secret-token"
  # If set, all requests must include: Authorization: Bearer <token>
```

### Input Validation

```yaml
Input Limits:
  max_prompt_tokens: 131072     # Reject prompts exceeding model context
  max_output_tokens: 32768      # Cap generation length
  max_stop_sequences: 16        # Limit stop sequence count
  max_request_size: 10MB        # HTTP body size limit

Sanitization:
  - UTF-8 validation on all string inputs
  - JSON schema validation on request bodies
  - Numeric range checks on all sampling parameters
  - Reject NaN/Inf in temperature, top_p, penalties
```

### Model Isolation

When serving multiple models, each model runs in an isolated memory region. A bug in one model's forward pass cannot corrupt another model's weights or KV cache. This isolation is enforced by Rust's ownership model -- each model owns its tensors, and cross-model references are impossible without explicit sharing primitives.

## Implementation Roadmap

### Phase 4: Optimization (Q4 2026)
- Custom CUDA kernels for Zen-specific attention patterns
- FlashAttention-3 integration for Hopper GPUs (H100/H200)
- FP8 native tensor core utilization on Hopper and Blackwell GPUs
- Disaggregated prefill/decode for latency-sensitive workloads
- Apple Silicon Metal backend for local development
- Benchmark suite and regression testing infrastructure
- Shared model format and quantization pipeline with Hanzo Edge (HIP-0050)

```python
# Before: OpenAI direct
client = OpenAI(api_key="sk-openai-...")

# After: Hanzo Engine
client = OpenAI(
    base_url="http://localhost:36900/v1",
    api_key="hanzo-engine-key"
)
```

Model format compatibility:
- **SafeTensors**: Standard HuggingFace format, no modifications needed.
- **GGUF**: Standard llama.cpp format, readable by any GGUF consumer.
- **GPTQ/AWQ**: Standard quantized formats from AutoGPTQ and AutoAWQ.

The engine does not modify model weights or tokenizers. Outputs from two runtimes can still differ in the last bits, because kernels and quantized formats differ; a deployment that needs equivalence measures it.

## References

1. [HIP-0004: LLM Gateway - Unified AI Provider Interface](./hip-0004-llm-gateway-unified-ai-provider-interface.md)
2. [HIP-0019: Tensor Operations Standard (Candle)](./hip-0019-tensor-operations-standard.md)
3. [HIP-0039: Zen Model Architecture](./hip-0039-zen-model-architecture.md)
4. [mistral.rs: Blazingly fast LLM inference](https://github.com/EricLBuehler/mistral.rs)
5. [Efficient Memory Management for Large Language Model Serving with PagedAttention](https://arxiv.org/abs/2309.06180)
6. [Fast Inference from Transformers via Speculative Decoding](https://arxiv.org/abs/2211.17192)
7. [FlashAttention: Fast and Memory-Efficient Exact Attention](https://arxiv.org/abs/2205.14135)
8. [AWQ: Activation-aware Weight Quantization](https://arxiv.org/abs/2306.00978)
9. [GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers](https://arxiv.org/abs/2210.17323)
10. [GGML/GGUF: Tensor Library for Machine Learning](https://github.com/ggerganov/ggml)
11. [Orca: A Distributed Serving System for Transformer-Based Models](https://www.usenix.org/conference/osdi22/presentation/yu)
12. [Zen LM on Hanzo Factory](https://factory.hanzo.ai/zenlm) and [model documentation](https://docs.hanzo.ai/docs/models/zen)
13. [Hanzo Engine Repository](https://factory.hanzo.ai/hanzoai/engine)
14. [Hanzo ML Framework (Candle)](https://factory.hanzo.ai/hanzoai/ml)
15. [HIP-0050: Edge AI Runtime Standard](./hip-0050-edge-computing-standard.md)
16. [HIP-0068: Ingress Standard](./hip-0068-ingress-standard.md)
- Paper IV — [The Cost of Serving Language Model Streams](https://papers.hanzo.ai/pdfs/llm-stream-serving.pdf) (2026-12-19, Hanzo Research Paper)
- [Adaptive Speculative Decoding, Sub-Millisecond Tokenization, and Hot-Path Inference Systems in Hanzo Engine](https://papers.hanzo.ai/pdfs/hanzo-adaptive-hotpath.pdf) (2026-11-15, Hanzo Research Paper)
- [One Native Stack for Private, Continuously-Learning AI](https://papers.hanzo.ai/pdfs/hanzo-native-stack-thesis.pdf) (2026-06-15, Hanzo Research Paper)
- [Native ROCm Inference on a Consumer RDNA3.5 APU](https://papers.hanzo.ai/pdfs/hanzo-rocm-inference.pdf) (2026-06-15, Hanzo Research Paper)
- [Edge LLM Inference Across Commodity Accelerators](https://papers.hanzo.ai/pdfs/hanzo-cross-backend-inference.pdf) (2026-06-15, Hanzo Research Paper)
- [Native Training in the Hanzo Engine](https://papers.hanzo.ai/pdfs/hanzo-native-training.pdf) (2026-06-15, Hanzo Research Paper)
- [Economical Serving and the hanzo.ai Platform](https://papers.hanzo.ai/pdfs/hanzo-platform-infra-desktop.pdf) (2026-06-15, Hanzo Research Paper)
- [Refutation-Driven Performance Engineering](https://papers.hanzo.ai/pdfs/refutation-driven-perf.pdf) (2026-07-18, Hanzo Research Paper)
- [Evolutionary Schedule Search in a One-Source Kernel DSL](https://papers.hanzo.ai/pdfs/evolutionary-schedule-search.pdf) (2026-07-18, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
