---
hip: "0060"
title: Serverless Functions (FaaS) Standard
author: Hanzo AI Team
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
created: 2026-02-23
requires: HIP-1061, HIP-0050, HIP-0139
capability: function
---


# HIP-0060: Serverless Functions (FaaS) Standard

## Abstract

This proposal defines the Serverless Functions standard for the Hanzo ecosystem. **Hanzo Functions** is a Function-as-a-Service platform for event-driven AI workloads. What ships today is a per-org function registry plus sandboxed invocation; the Knative execution plane, GPU pools and snapshotting specified further down are the design for where that execution grows, and each such section says so where it diverges from the code.

Functions are the smallest deployable unit of compute in the Hanzo platform. Where the Inference Engine (HIP-0043) runs persistent model-serving processes and the Edge layer (HIP-0050) runs V8 isolates for lightweight request processing, Functions occupy the middle ground: containerized, stateless units of work that spin up on demand, execute, and disappear. They are the correct abstraction for bursty, event-driven AI workloads that do not justify a long-running service.

The registry accepts six runtimes today — `node`, `python`, `go`, `deno`, `bash` and `container` (BYO image) — the closed set in `apps/functions/functions.go:52-55`, mapped to the sandbox executor's language table. The pre-warmed AI base images this paragraph used to promise (PyTorch/ONNX/Candle pre-installed) are design, not shipped artifacts.

AI-specific triggers connect functions to the broader Hanzo infrastructure: model inference events from the LLM Gateway (HIP-0004), webhook delivery, scheduled retraining cycles, data pipeline stages from Hanzo Stream (HIP-1061), and async task invocation from Hanzo MQ (HIP-0055). Functions can also be deployed to the Edge (HIP-0050) for latency-sensitive invocation without GPU requirements.

**Serving**: `apps/functions` in `hanzoai/cloud`, at `/v1/functions` (`manifest/apps.go:176`) — the registry and invoke endpoint ship inside the cloud binary (`plugin/functions`), not as a standalone service with its own ports, image or `hanzo-fn` binary; the CLI is the generated `hanzo functions` command group (HIP-1030)

## Motivation

### The Bursty Inference Problem

AI workloads are fundamentally bursty. A customer fine-tunes a model once a week. A webhook fires when a document is uploaded and needs embedding. A nightly job recomputes recommendation scores. A Slack bot classifies incoming messages and routes them to the right team.

None of these workloads justify a long-running service. A persistent Kubernetes Deployment with 2 replicas, running 24/7 to handle a webhook that fires 50 times a day, wastes 99.9% of its allocated compute. Multiply this across dozens of AI-adjacent microservices and the waste is substantial -- hundreds of dollars per month in idle GPU and CPU time.

The serverless model eliminates this waste. A function scales to zero when idle and scales up within seconds when triggered. You pay (in cluster resources) only for the milliseconds of actual execution. For the webhook that fires 50 times a day, the cost drops from "always-on Deployment" to "50 cold starts + 50 executions."

### The GPU Cold Start Problem

Generic FaaS platforms (AWS Lambda, Google Cloud Functions, Knative with default configuration) are designed for CPU workloads. Cold start time is typically 100-500ms for a pre-built container, which is acceptable for HTTP request handling.

For an inference request, cold-start time includes guest startup, engine
readiness and model loading. The proposed pool keeps clean microVMs ready
while the host `hanzod` engine caches verified models. Report guest startup
and end-to-end latency separately, with cache hits and misses broken out.
Snapshot acceleration requires a class qualified for that operation under
HIP-1146 §R8.

### The Event-Driven AI Pipeline Problem

Modern AI applications are not monolithic inference endpoints. They are pipelines of discrete steps:

```
Document uploaded
  --> Extract text (CPU, 500ms)
  --> Chunk text (CPU, 50ms)
  --> Generate embeddings (GPU, 200ms per chunk)
  --> Store in vector DB (CPU, 100ms)
  --> Trigger reranking index update (CPU, 2s)
  --> Send notification (CPU, 50ms)
```

Each step has different resource requirements (CPU vs. GPU), different scaling characteristics (embedding generation is the bottleneck), and different failure modes (vector DB write might fail independently of embedding generation). Running this pipeline in a single service means the entire service needs GPU access even though only one step uses the GPU.

Functions let you decompose the pipeline into independent units. The embedding step runs on a GPU function. Every other step runs on a CPU function. The GPU function scales independently based on its queue depth. If the embedding step fails, it retries independently without re-running text extraction.

The glue between steps is Hanzo Stream (HIP-1061) for durable event-driven pipelines and Hanzo MQ (HIP-0055) for async task invocation. Functions subscribe to stream topics or MQ subjects and are triggered automatically when events arrive.

### Why Not Just Use Kubernetes Jobs

Kubernetes Jobs are the simplest way to run one-off compute tasks. They schedule a pod, run a container to completion, and clean up. Why build a FaaS layer on top?

Three reasons: **cold start optimization**, **event binding**, and **developer experience**.

**Cold start** depends on image pulls, runtime initialization and model cache state. The proposed Knative pool can prepare guests in advance. A warm engine can serve successive inference requests across isolated guests.

**Event binding**: Kubernetes Jobs have no built-in trigger mechanism. You need an external system (CronJob for schedules, a webhook receiver for HTTP events, a custom controller for Kafka consumption) to create Jobs in response to events. Hanzo Functions provides a declarative trigger configuration: "run this function when a message arrives on `mq.batch.embeddings`" or "run this function on a cron schedule." The trigger-to-function binding is managed by the platform, not by the developer.

**Developer experience**: A Kubernetes Job requires writing a Dockerfile, a Job YAML manifest, understanding pod scheduling, resource limits, service accounts, and image pull secrets. A Hanzo Function requires writing a function in Python/Go/Rust/TypeScript, pointing the CLI at it, and declaring a trigger. The platform handles containerization, scheduling, scaling, and monitoring.

## Design Philosophy

### Why Knative Over OpenFaaS and AWS Lambda

The three major approaches to serverless on Kubernetes are Knative, OpenFaaS, and Lambda-compatible runtimes (Firecracker/Lambda containers). Each makes different tradeoffs.

**AWS Lambda** is the gold standard for serverless developer experience: write a function, deploy it, never think about infrastructure. But Lambda is a proprietary AWS service. Running Lambda-compatible runtimes on Kubernetes (via Firecracker or Lambda Web Adapter) gives you the API surface but not the operational benefits. You still manage the cluster, the networking, and the scaling. And Lambda's runtime contract (256MB /tmp, 15-minute timeout, no GPU support) is designed for web APIs, not AI workloads. There is no path to GPU-attached Lambda functions on self-hosted infrastructure.

**OpenFaaS** is a lightweight, Kubernetes-native FaaS framework. It is simpler than Knative: fewer CRDs, no Istio dependency, and a straightforward watchdog pattern (HTTP → container → response). However, OpenFaaS has two limitations for AI workloads. First, its autoscaler is basic: it scales based on requests-per-second, not queue depth or GPU utilization. For AI functions where a single request takes 10 seconds of GPU time, request-rate scaling is the wrong signal. Second, OpenFaaS does not support scale-to-zero natively (the "zero-scale" feature requires a separate component and has a 5-10 second wake-up penalty with no warm pool concept).

**Knative Serving** is the most sophisticated option. It provides:

1. **Scale-to-zero with warm pools**: Knative maintains a configurable number of warm instances (the "initial scale" and "min scale" settings). When traffic drops to zero, instances drain gracefully. When traffic returns, warm instances handle requests immediately while new instances spin up.

2. **Concurrency-based autoscaling**: Knative scales based on concurrent requests per instance, not requests per second. This is the correct signal for AI functions: if each instance can handle 1 concurrent GPU inference, and 10 requests arrive, Knative scales to 10 instances. OpenFaaS's rate-based scaling would see "10 requests in 1 second" and might scale differently.

3. **Revision management**: Knative supports traffic splitting between function revisions. Deploy a new version, route 10% of traffic to it, monitor GPU utilization and latency, then promote to 100%. This is essential for AI functions where a new model version might have different memory or latency characteristics.

4. **Kubernetes-native**: Knative uses standard Kubernetes primitives (Deployments, Services, HPAs). No proprietary abstractions. When something breaks, you debug with `kubectl`, not a vendor-specific CLI.

**Trade-off acknowledged**: Knative is more complex than OpenFaaS. It has more CRDs, a heavier control plane, and a steeper learning curve. We accept this because its autoscaling model and revision management are correct for GPU workloads, and its Kubernetes-native design means we are not locked into a framework-specific operational model.

| Factor | AWS Lambda | OpenFaaS | Knative |
|--------|-----------|----------|---------|
| GPU support | No | Manual (no first-class) | Inference requests to `hanzod` only |
| Scale-to-zero | Native | Plugin (slow wake) | Native (warm pool) |
| Autoscaling signal | Concurrency | Request rate | Concurrency |
| Revision/traffic split | Aliases + weights | No | Native |
| K8s integration | External | Lightweight | Deep (CRDs, Services) |
| Operational complexity | None (managed) | Low | Medium |
| Vendor lock-in | AWS only | None | None |
| Cold start (CPU) | 100-500ms | 1-5s | 500ms-2s |
| Cold start (GPU) | N/A | 30s+ | Measure per engine and cache state |

### Why AI Needs Serverless

The dominant pattern for AI model serving is persistent deployments: load a model into GPU memory and keep it there, serving requests indefinitely. This is correct for high-traffic models (zen6 serving thousands of requests per minute). But the AI ecosystem has a long tail of workloads that are poorly served by persistent deployments:

1. **Bursty inference**: A platform-signed model receives 100 requests during business hours and zero requests overnight. A persistent deployment wastes 16 hours of GPU time per day. A function scales to zero overnight and wakes in seconds when the first morning request arrives.

2. **Event-driven pipelines**: Document processing, image annotation, video transcription, and data enrichment are triggered by uploads, not by user requests. They run for seconds or minutes, not hours. Functions are the natural execution model.

3. **Scheduled work** can trigger CPU training, evaluations and dataset refreshes. A schedule grants no permission to execute tenant GPU code.

4. **Webhook handlers**: OAuth callbacks, payment confirmations, CI/CD notifications, and third-party API webhooks need lightweight, stateless request handling. Functions handle these without a dedicated microservice per webhook source.

5. **Prototyping and experimentation**: Researchers need to deploy a model for a demo, test a new preprocessing step, or run a one-off evaluation. Functions let them deploy in seconds without writing Dockerfiles or Kubernetes manifests.

The principle: **persistent deployments for steady-state serving; functions for everything else.**

### Why Not Edge Functions for Everything

Hanzo Edge (HIP-0050) provides V8 isolate-based functions at globally distributed PoPs. Why not use Edge for all serverless workloads?

Because Edge functions run on CPU-only infrastructure. They execute JavaScript/TypeScript in V8 isolates with sub-millisecond cold starts and <128MB memory limits. This is perfect for authentication, routing, caching, and small-model inference (embeddings, classification).

But Edge functions cannot:
- Attach to GPUs for model inference
- Run Python, Go, or Rust code natively
- Use more than 128MB of memory
- Execute for longer than 100ms of CPU time (configurable, but fundamentally limited by the isolate model)

Functions execute in resource-limited microVMs. They can request inference from the host engine. The GPU column below describes direct access to the device.

```
Workload Type          │ Execution Model      │ Cold Start  │ GPU │ Duration
───────────────────────┼──────────────────────┼─────────────┼─────┼──────────
Auth/routing/caching   │ Edge (HIP-0050)      │ <1ms        │ No  │ <100ms
Webhooks/ETL/pipelines │ Functions (HIP-0060) │ 500ms-5s    │ No  │ <15min
Model serving          │ Engine (HIP-0043)    │ 2-30s       │ Yes │ Persistent
Training/fine-tuning   │ ML Toolkit (HIP-0109) │ Minutes     │ No  │ Hours
```

## Specification

### The shipped surface

Every address is under `/v1/functions` — nine paths, published in
`plugin/functions/openapi.json` and documented route-by-route in the package
doc (`apps/functions/functions.go:11-27`):

```
GET    /v1/functions                    list
POST   /v1/functions                    create / redeploy
GET    /v1/functions/metrics            invocation chart + cost (derived from real rows)
GET    /v1/functions/triggers           all triggers (HTTP)
GET    /v1/functions/deployments        current deployments
GET    /v1/functions/secrets            mounted secret NAMES (values live in KMS)
GET    /v1/functions/{name}             detail
DELETE /v1/functions/{name}             delete, with its invocations
GET    /v1/functions/{name}/invocations recent invocations
GET    /v1/functions/{name}/logs        last invocation output
POST   /v1/functions/{name}/invoke      run it
```

**Store.** The per-org function registry: runtime, source (≤256 KiB), resource
limits, and the NAMES of mounted secrets — never a secret value
(`apps/functions/store.go`, `apps/functions/functions.go:4-9`). Invocation
rows live beside it, and every metric shown is derived from them; nothing is
interpolated.

**Execution.** Invoke delegates to a sandbox through `apps/exec` — the binary
NEVER runs org code in-process, and an unconfigured sandbox fails closed with
503 rather than fabricating a result (`apps/functions/functions.go:26-29`,
`apps/functions/invoke.go:20-38`).

**Tenancy.** The org is the validated principal (HIP-0026); the registry's
org column is enforced on every query, and the billing subject is
`principal.Ledger`, never a caller-supplied field.

**Meter.** Functions is **metered** — the plugin declares `Price:
cloud.Metered` (`plugin/functions/main.go:21`), so a write to this surface
requires commercial standing before it runs (`spend.go:302`). Two debits land
on the caller's org ledger through the ONE shared `cloud.ResourceMeter`, and
either is independently free at a zero rate:

- the flat per-invocation fee, `CLOUD_FUNCTION_FEE_CENTS`
  (`apps/functions/functions.go:61-69`), gated BEFORE the sandbox runs — an
  org that cannot cover it gets 402 and no work happens
  (`apps/functions/invoke.go:169-171`);
- the compute fee in GB-seconds — (memory GB) × (wall-clock s), the unit the
  industry bills serverless on — at `CLOUD_FUNCTION_GBSEC_CENTS`, default
  $1.00/GB-s, integer-exact with half-up rounding
  (`apps/functions/gbseconds.go`).

**Events.** None: the capability publishes nothing on the bus, so a
customer's webhooks receive nothing from it.

**Observability.** Nothing beyond the request span every route gets;
`GET /v1/functions/metrics` is a read over the org's own invocation rows,
not a telemetry exporter.

**Stage.** **ga** (HIP-0139 §8): functions is agentic-OS core — the unit of
compute agents deploy to.

**Upstreams.** None: no OSS project is forked, embedded or mirrored in
`apps/functions`; Knative, CRIU and the runtime images named in this document
are referenced designs, not vendored code.

### Architecture

```
                    ┌────────────────────────────────────────────┐
                    │              Hanzo Functions                │
                    │             Control Plane :8060             │
                    │                                            │
                    │  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
                    │  │ Function │  │ Trigger  │  │ Revision │ │
                    │  │ Registry │  │ Manager  │  │ Router   │ │
                    │  └──────────┘  └──────────┘  └──────────┘ │
                    └────────────────────┬───────────────────────┘
                                        │
               ┌────────────────────────┼────────────────────────┐
               │                        │                        │
        ┌──────┴──────┐         ┌───────┴──────┐         ┌──────┴──────┐
        │   Knative   │         │   Knative    │         │   Knative   │
        │  Serving    │         │  Serving     │         │  Serving    │
        │ (CPU Pool)  │         │ (GPU Pool)   │         │ (Edge Sync) │
        │             │         │              │         │             │
        │  Python     │         │  Python     │         │  Sync to    │
        │  Go         │         │  Rust       │         │  HIP-0050   │
        │  Rust       │         │              │         │             │
        │  TypeScript │         │              │         │             │
        └──────┬──────┘         └──────┬───────┘         └─────────────┘
               │                       │
     ┌─────────┴──────────┐    ┌───────┴───────────┐
     │                    │    │                    │
  ┌──┴───┐  ┌──────┐  ┌──┴──┐ │ ┌──────┐  ┌─────┐ │
  │Stream│  │  MQ  │  │HTTP │ │ │Model │  │GPU  │ │
  │HIP-1061│  │HIP-55│  │     │ │ │Cache │  │Pool │ │
  └──────┘  └──────┘  └─────┘ │ └──────┘  └─────┘ │
                               └───────────────────┘
```

The architecture has three layers:

1. **Control Plane** (port 8060): Manages function definitions, trigger bindings, revision history, and deployment orchestration. Talks to the Knative API server to create/update Knative Services.

2. **Execution Plane**: Knative Serving manages the lifecycle of function instances. Every function pod requires a qualified microVM class (HIP-1146 §R2). Functions may request inference from a `hanzod` engine on the node (HIP-1146 §R7). Edge-compatible functions are synced to the Edge control plane (HIP-0050) for deployment as V8 isolates.

3. **Event Plane**: Trigger sources (Stream, MQ, HTTP, Cron) are connected to functions via the Trigger Manager. When an event arrives, the Trigger Manager invokes the function through the Knative invocation proxy (port 8061).

### Function Definition

A function is defined by a manifest file (`function.yaml`) and source code:

```yaml
# function.yaml
name: embed-document
runtime: python
version: 1.0.0
entry: handler.embed
description: Generate embeddings for uploaded documents

resources:
  cpu: "500m"
  memory: "1Gi"
  gpu: "1"                    # Optional inference capacity at the hanzod engine
  timeout: 300s                # Maximum execution time
  concurrency: 4               # Max concurrent requests per instance

scaling:
  min_instances: 0             # Scale to zero when idle
  max_instances: 20            # Hard ceiling
  target_concurrency: 1        # Scale up when concurrency exceeds this
  scale_down_delay: 300s       # Wait 5 min before scaling down

triggers:
  - type: mq
    source: mq.batch.embeddings
    consumer_group: fn-embed-document

  - type: http
    path: /v1/functions/embed-document
    methods: [POST]

  - type: cron
    schedule: "0 2 * * *"      # Daily at 02:00 UTC
    payload: '{"mode": "reindex"}'

environment:
  MODEL_NAME: bge-large-en-v1.5
  BATCH_SIZE: "32"

secrets:
  - name: hanzo-api-key
    env: HANZO_API_KEY
```

#### Manifest Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | yes | Function name. Lowercase, alphanumeric + hyphens. Globally unique within the org. |
| `runtime` | enum | yes | `python`, `go`, `rust`, `typescript` |
| `version` | semver | yes | Function version. New versions create new Knative revisions. |
| `entry` | string | yes | Entrypoint. Format depends on runtime (see Runtime Specification). |
| `description` | string | no | Human-readable description. |
| `resources.cpu` | string | no | CPU request (Kubernetes format). Default: `250m`. |
| `resources.memory` | string | no | Memory request. Default: `256Mi`. |
| `resources.gpu` | string | no | Capacity hint for inference via `hanzod` (HIP-1146 §R7). MUST NOT produce a device allocation or pod resource claim. Omit for CPU-only functions. |
| `resources.timeout` | duration | no | Max execution time. Default: `60s`. Max: `900s` (15 minutes). |
| `resources.concurrency` | int | no | Max concurrent requests per instance. Default: `1` for GPU, `10` for CPU. |
| `scaling.min_instances` | int | no | Minimum instances. `0` enables scale-to-zero. Default: `0`. |
| `scaling.max_instances` | int | no | Maximum instances. Default: `10`. |
| `scaling.target_concurrency` | int | no | Target concurrency for autoscaling. Default: `1`. |
| `scaling.scale_down_delay` | duration | no | Grace period before scaling down. Default: `300s`. |
| `triggers` | list | yes | One or more trigger definitions (see Trigger Specification). |
| `environment` | map | no | Environment variables injected into the function container. |
| `secrets` | list | no | KMS secrets (HIP-0027) injected as environment variables. |

### Runtime Specification

Each runtime provides a base container image with pre-installed dependencies and a standard invocation contract.

#### Python Runtime

Base image: `ghcr.io/hanzoai/fn-python:3.12`

Pre-installed: `torch`, `transformers`, `onnxruntime`, `numpy`, `httpx`, `pydantic`

```python
# handler.py
from hanzo.functions import Context, Response

def embed(ctx: Context) -> Response:
    """Generate embeddings for a document."""
    doc_id = ctx.data["document_id"]
    text = fetch_document(doc_id)

    model = ctx.model("bge-large-en-v1.5")  # Handle to approved inference service
    embeddings = model.encode(text, batch_size=32)

    store_embeddings(doc_id, embeddings)

    return Response(
        status=200,
        body={"document_id": doc_id, "dimensions": len(embeddings[0])}
    )
```

The `Context` object provides:

| Attribute | Type | Description |
|-----------|------|-------------|
| `ctx.data` | dict | Parsed trigger payload (JSON body, MQ message data, Stream event data) |
| `ctx.headers` | dict | HTTP headers (for HTTP triggers) or message headers |
| `ctx.trigger` | TriggerInfo | Trigger metadata (type, source, timestamp) |
| `ctx.model(name)` | Model | Return an inference client for an approved model |
| `ctx.kv` | KVClient | KV client (HIP-1164) |
| `ctx.storage` | StorageClient | Object storage client (HIP-0405) |
| `ctx.publish(subject, data)` | None | Publish to MQ (HIP-0055) or Stream (HIP-1061) |
| `ctx.log` | Logger | Structured logger with request correlation ID |

#### Go Runtime

Base image: `ghcr.io/hanzoai/fn-go:1.22`

Pre-installed: ONNX Runtime C bindings, Hanzo SDK

```go
// handler.go
package main

import (
    "github.com/hanzoai/functions/sdk"
)

func Classify(ctx *sdk.Context) *sdk.Response {
    text := ctx.Data["text"].(string)

    model, err := ctx.Model("distilbert-intent")
    if err != nil {
        return sdk.Error(500, err)
    }

    result, err := model.Predict(text)
    if err != nil {
        return sdk.Error(500, err)
    }

    return sdk.OK(map[string]interface{}{
        "label":      result.Label,
        "confidence": result.Score,
    })
}
```

#### Rust Runtime

Base image: `ghcr.io/hanzoai/fn-rust:1.77`

Pre-installed: Candle (HIP-0019), `tokio`, `serde`, `reqwest`

```rust
// src/handler.rs
use hanzo_functions::{Context, Response, Result};

pub async fn transcribe(ctx: Context) -> Result<Response> {
    let audio_url: String = ctx.data().get("audio_url")?;
    let audio = ctx.storage().get(&audio_url).await?;

    let model = ctx.model("whisper-small").await?;
    let transcript = model.transcribe(&audio).await?;

    ctx.publish("mq.pipeline.transcription.complete", &serde_json::json!({
        "audio_url": audio_url,
        "transcript": transcript,
    })).await?;

    Ok(Response::ok(serde_json::json!({
        "transcript": transcript,
    })))
}
```

#### TypeScript Runtime

Base image: `ghcr.io/hanzoai/fn-typescript:22`

Pre-installed: `@xenova/transformers`, `onnxruntime-node`, Hanzo SDK

```typescript
// handler.ts
import { Context, Response } from '@hanzo/functions'

export async function webhook(ctx: Context): Promise<Response> {
  const event = ctx.data as WebhookPayload

  // Classify the incoming webhook
  const intent = await ctx.model('distilbert-intent').predict(event.text)

  // Route based on classification
  if (intent.label === 'support') {
    await ctx.publish('mq.notify.support', {
      channel: 'slack',
      message: event.text,
      metadata: { confidence: intent.score },
    })
  }

  return Response.ok({ routed: true, intent: intent.label })
}
```

### Trigger Specification

Triggers connect external events to function invocations. A function can have multiple triggers of different types.

#### HTTP Trigger

Exposes the function as an HTTP endpoint on the invocation proxy (port 8061).

```yaml
triggers:
  - type: http
    path: /v1/functions/my-function
    methods: [GET, POST]
    auth: required          # "required" (default), "optional", "none"
    rate_limit: 100/min     # Per-API-key rate limit
```

HTTP triggers create a Knative Route that maps the path to the function's Knative Service. Authentication is handled by the invocation proxy using IAM (HIP-0026) JWT validation.

#### MQ Trigger

Invokes the function when a message arrives on a NATS JetStream subject.

```yaml
triggers:
  - type: mq
    source: mq.batch.embeddings
    consumer_group: fn-embed-document
    batch_size: 1            # Messages per invocation (default: 1)
    max_batch_wait: 5s       # Max wait to fill batch
```

The Trigger Manager runs a NATS consumer in the specified consumer group. When a message arrives, it invokes the function via HTTP and acknowledges the message only after the function returns successfully. If the function fails, the message is nacked and redelivered per the MQ queue's retry policy.

#### Stream Trigger (HIP-1061)

Invokes the function when an event is published to a Kafka topic.

```yaml
triggers:
  - type: stream
    topic: llm_usage
    consumer_group: fn-usage-aggregator
    batch_size: 100          # Events per invocation
    max_batch_wait: 10s
    start_offset: latest     # "latest" or "earliest"
```

The Trigger Manager runs a Kafka consumer. Events are batched and delivered to the function as an array in `ctx.data`. The consumer commits offsets only after successful function execution.

#### Cron Trigger

Invokes the function on a schedule.

```yaml
triggers:
  - type: cron
    schedule: "0 */6 * * *"  # Every 6 hours (standard cron syntax)
    timezone: UTC
    payload: '{"type": "full_reconcile"}'
```

The Trigger Manager uses an internal scheduler (backed by SQL, not Kubernetes CronJobs) to fire cron triggers. This avoids the Kubernetes CronJob limitation of 1-minute granularity and provides better observability through the management API.

#### Inference Event Trigger

Invokes the function in response to LLM Gateway (HIP-0004) inference events. This is a convenience trigger built on top of the Stream trigger that filters `llm_usage` events.

```yaml
triggers:
  - type: inference
    models: [zen6-nano-9b, zen6]        # Filter by model
    event_types: [completed, failed]  # Filter by outcome
    min_tokens: 1000                  # Filter by token count
```

### GPU Function Execution

A GPU function is a client of the `hanzod` inference service. The node
MUST verify platform signatures on the engine and model before loading them.
The function runs inside a microVM without GPU claims, mounts or passthrough.
Reject tenant kernels, CUDA tests, plug-ins and other tenant GPU code until a
separate passthrough HIP is approved and implemented (HIP-1146 §R7).

#### Pre-Warmed GPU Pool

The proposal uses a pool of fresh function microVMs that are pre-initialized with the base function container, scheduled on nodes that run a `hanzod` engine. The engine keeps its CUDA context and preloaded models resident, so the pool's pods are idle but warm: the base container is running and the engine is ready.

When a GPU function is invoked:
1. The scheduler gives a clean guest to one lease.
2. The platform loads the function and its dependencies inside that guest.
3. The function calls the engine by approved model ID.
4. At lease end the platform destroys the guest and replenishes the pool with a clean one.

Pool sizing:

```yaml
gpu_pool:
  size: 4                    # Clean inference clients
  gpu_type: nvidia-a10g      # GPU type of the engines the pool calls
  idle_timeout: 600s         # Retire unused guests after 10 min
  max_model_cache: 8Gi       # Per-engine model cache size
  preload_models:            # Models loaded at pool startup
    - bge-large-en-v1.5
    - whisper-small
    - distilbert-intent
```

#### Optional snapshots

A qualified runtime class may restore a clean, pre-initialized guest image
before a lease begins. It MUST exclude prior tenant data, credentials and
host GPU state. Verify artifact digests and compatibility before restore.
Use a fresh guest identity and lease credentials. A class without this
capability starts a fresh guest. A request that specifically requires
restore MUST fail if no class supports it.

Portable suspension of an active lease requires the separate durable
recovery profile in HIP-1146 §R3 and the committed storage cut in HIP-1342.
An image cached in S3 (HIP-0405) alone cannot resume a lease.

#### Model Cache

GPU functions frequently load the same models. The model cache is a node-local LRU cache backed by NVMe SSD that stores model weights in a ready-to-load format.

```
Model requested by function
  --> Check node-local cache (NVMe SSD)
      --> Hit: mmap into GPU memory (50-200ms)
      --> Miss: Download from Object Storage (HIP-0405) (1-10s)
              --> Cache locally
              --> mmap into GPU memory
```

The cache is held by the node's `hanzod` engine, at the node level, not the pod level. Multiple function pods on the same node share it. Cache eviction uses LRU with a configurable size limit (default: 50GB per node).

Cache metrics:

```
hanzo_fn_model_cache_hits_total{node, model}
hanzo_fn_model_cache_misses_total{node, model}
hanzo_fn_model_cache_size_bytes{node}
hanzo_fn_model_cache_evictions_total{node}
hanzo_fn_model_load_duration_seconds{model}
```

### Control Plane API

The management surface this section used to table — ports 8060/8061,
revisions, traffic splits, async invocation, a GPU-pool read — is design the
shipped registry does not serve. The served control surface is exactly the
eleven operations of "The shipped surface" above, and the served document
(HIP-1030) is its enumeration; an operation absent there is not callable and
MUST NOT be assumed by a client. Revision management and traffic splitting
arrive, if they arrive, with the Knative execution plane.

### Invocation Protocol

Functions are invoked via HTTP POST to the function's Knative Service endpoint. The invocation proxy (port 8061) handles routing, authentication, and trigger-specific payload transformation.

#### Request Format

```json
POST /v1/functions/embed-document/invoke
Content-Type: application/json
Authorization: Bearer <jwt>
X-Function-Trigger: mq
X-Function-Trigger-Source: mq.batch.embeddings
X-Request-ID: req_01HQ3X7K8M2N4P5R6S7T8U9V0W

{
  "document_id": "doc_abc123",
  "options": { "model": "bge-large-en-v1.5" }
}
```

#### Response Format

```json
HTTP/1.1 200 OK
Content-Type: application/json
X-Function-Name: embed-document
X-Function-Revision: embed-document-00003
X-Function-Duration-Ms: 1250
X-Function-Instance: fn-embed-document-00003-deployment-abc12-xyz

{
  "document_id": "doc_abc123",
  "dimensions": 1024,
  "chunks_processed": 42
}
```

### Traffic Splitting

Functions support gradual rollouts via traffic splitting between revisions:

```bash
# Deploy new version (creates revision 4)
hanzo-fn deploy --name embed-document --source ./src

# Route 10% of traffic to the new revision
hanzo-fn traffic embed-document --revision 4 --percent 10

# Monitor metrics, then promote
hanzo-fn traffic embed-document --revision 4 --percent 100
```

Traffic splitting is implemented via Knative's traffic configuration:

```yaml
traffic:
  - revisionName: embed-document-00003
    percent: 90
  - revisionName: embed-document-00004
    percent: 10
```

### Metrics

There is no `hanzo_fn_*` Prometheus family: the shipped metrics surface is
`GET /v1/functions/metrics`, a windowed series of REAL invocation counts,
statuses and cost derived from the org's own invocation rows
(`apps/functions/metrics.go`) — nothing interpolated, nothing invented. A
node-level exporter for pools, caches and snapshot restore times belongs to
the execution plane that would own those mechanisms.

## Implementation

### CLI

There is no `hanzo-fn` binary: the developer interface is the generated
`hanzo functions` command group, projected from the served document like
every other capability's CLI (HIP-1030). The verbs below are the intended
ergonomics for that group; the deployment and compose manifests that follow
describe the standalone service this HIP no longer ships and are retained
only as the execution-plane design.

```bash
# Initialize a new function project
hanzo-fn init --runtime python --name my-function

# Local development (runs function locally with hot reload)
hanzo-fn dev --port 8080

# Deploy to cluster
hanzo-fn deploy --name my-function --source ./src

# Invoke a deployed function
hanzo-fn invoke my-function --data '{"key": "value"}'

# View logs
hanzo-fn logs my-function --follow

# View metrics
hanzo-fn metrics my-function

# List all functions
hanzo-fn list

# Delete a function
hanzo-fn delete my-function
```

### Kubernetes Deployment

#### Control Plane

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hanzo-functions
  namespace: hanzo
spec:
  replicas: 2
  selector:
    matchLabels:
      app: hanzo-functions
  template:
    metadata:
      labels:
        app: hanzo-functions
    spec:
      runtimeClassName: vm
      automountServiceAccountToken: false
      containers:
      - name: control-plane
        image: ghcr.io/hanzoai/functions:<semver>@sha256:<digest>
        args: ["serve", "--config", "/etc/functions/config.yaml"]
        ports:
        - containerPort: 8060
          name: api
        - containerPort: 8061
          name: invoke
        - containerPort: 9060
          name: metrics
        resources:
          requests: { cpu: "500m", memory: "512Mi" }
          limits: { cpu: "2000m", memory: "2Gi" }
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: hanzo-functions-db
              key: url
        - name: NATS_URL
          value: nats://localhost:4222
        - name: KAFKA_BROKERS
          value: localhost:9092
        volumeMounts:
        - name: config
          mountPath: /etc/functions
      volumes:
      - name: config
        configMap:
          name: functions-config
```

#### GPU Pool Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hanzo-fn-gpu-pool
  namespace: hanzo-functions
spec:
  replicas: 4
  selector:
    matchLabels:
      app: hanzo-fn-gpu-pool
  template:
    metadata:
      labels:
        app: hanzo-fn-gpu-pool
        app.kubernetes.io/managed-by: hanzo-functions
    spec:
      runtimeClassName: vm
      automountServiceAccountToken: false
      containers:
      - name: gpu-warm
        image: ghcr.io/hanzoai/fn-python:<semver>@sha256:<digest>
        command: ["hanzo-fn-agent", "--mode=pool"]
        resources:
          requests:
            cpu: "1000m"
            memory: "4Gi"
          limits:
            cpu: "4000m"
            memory: "16Gi"
```

The example uses the sole canonical **`hanzo-vm` ONLY** microVM class
(`RuntimeClass/vm` -> `handler: hanzo-vm`, backed exclusively by `hanzo-vm`
`v2.2.15` and pure-Rust `hanzo-container` CRI replacing `containerd`/`runc` over
native `ZAP1` per HIP-1146 §R2.1; zero Kata/`kata-clh`/`kata-fc`/`cloud-hypervisor`/`vm-ch`/`virtiofsd`/`runsc`;
deprecated `kvm` alias strictly during live node cutover). The pod mounts no host
path and requests no GPU. The model cache and the snapshots are the engine's and
the object store's, not host directories of the pod (HIP-1146 §R4).

### Docker Development

Run this example only inside an attested single-owner development guest
under HIP-1146 §R1. It grants no host runtime exception.

```yaml
# compose.yml
services:
  functions:
    image: ghcr.io/hanzoai/functions:<semver>@sha256:<digest>
    ports:
      - "8060:8060"
      - "8061:8061"
      - "9060:9060"
    environment:
      # No per-app database. State follows HIP-0144: per-tenant by default,
      # the column store for events, the ONE shared sql only if a server is
      # genuinely required.
      STORE: tenant
      NATS_URL: nats://nats:4222
      KAFKA_BROKERS: kafka:9092
      OBJECT_STORAGE_URL: http://minio:9000
      GPU_POOL_ENABLED: "false"  # No GPU in dev
    volumes:
      - ./config.yaml:/etc/functions/config.yaml

  # Local function runner (no Knative needed for dev)
  function-runner:
    image: ghcr.io/hanzoai/fn-python:3.12
    ports:
      - "8080:8080"
    volumes:
      - ./my-function:/app
    command: ["hanzo-fn-agent", "--mode=dev", "--source=/app"]
```

### Configuration

```yaml
# config.yaml
server:
  api_port: 8060
  invoke_port: 8061
  metrics_port: 9060

database:
  url: ${DATABASE_URL}
  max_connections: 20

knative:
  namespace: hanzo-functions
  domain: fn.hanzo.ai

triggers:
  nats:
    url: ${NATS_URL}
    credentials:
      user: functions-trigger
      password: ${NATS_PASSWORD}
  kafka:
    brokers: ${KAFKA_BROKERS}
    group_prefix: fn-
  cron:
    store: database       # Cron state in SQL

gpu_pool:
  enabled: true
  size: 4
  gpu_type: nvidia-a10g
  idle_timeout: 600s
  max_model_cache: 50Gi
  preload_models:
    - bge-large-en-v1.5
    - whisper-small

snapshots:
  enabled: false             # Opt in only on a qualified class
  storage: s3://hanzo-functions/snapshots/
  max_age: 7d

runtimes:
  python:
    image: ghcr.io/hanzoai/fn-python:3.12
    default_timeout: 60s
    max_timeout: 900s
  go:
    image: ghcr.io/hanzoai/fn-go:1.22
    default_timeout: 30s
    max_timeout: 300s
  rust:
    image: ghcr.io/hanzoai/fn-rust:1.77
    default_timeout: 60s
    max_timeout: 900s
  typescript:
    image: ghcr.io/hanzoai/fn-typescript:22
    default_timeout: 30s
    max_timeout: 300s

observability:
  log_level: info
  trace_sampling: 0.1
  metrics_namespace: hanzo_fn
```

## Security Considerations

What an attacker gets from the wrong implementation: an invoke path that runs
org code in-process is arbitrary code execution inside the binary that holds
every tenant's stores — which is why execution is delegated to the sandbox
and fails closed when the sandbox is absent; a registry that stored secret
VALUES would turn a function listing into credential disclosure — it stores
names, and values stay in KMS; and an invoke gated after the work instead of
before it is free compute for an unfunded org — the gate runs first and 402s
(`apps/functions/invoke.go:169-171`).

### Authentication and Authorization

- **Function deployment**: Requires IAM authentication with `functions:deploy` permission scoped to the organization.
- **HTTP trigger invocation**: Requires IAM JWT or API key. Configurable per trigger (`auth: required`, `optional`, or `none`).
- **MQ/Stream triggers**: Authenticated via NATS/Kafka credentials managed by the control plane. Individual functions do not handle message bus authentication.
- **Control plane API**: All endpoints require IAM authentication with appropriate `functions:*` permissions.

### Network Policies

Start with deny-all egress. This example grants inference clients access
only to a selected gateway on the example TLS port. Require authenticated
lease-scoped requests, authorized model IDs and independent host-side
enforcement. Protect selector labels. Permit service discovery, other
internal services or external destinations only by separate scoped grants.
Never grant direct access to the host GPU or raw storage endpoints.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: hanzo-functions-egress
  namespace: hanzo-functions
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/managed-by: hanzo-functions
      app: hanzo-fn-gpu-pool
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: hanzo
      podSelector:
        matchLabels:
          app.kubernetes.io/name: inference-gateway
    ports:
    - protocol: TCP
      port: 443
  policyTypes:
  - Egress
```

### Execution Time Limits

Functions have a hard timeout (default 60s, max 900s). The invocation proxy terminates functions that exceed their timeout and returns a 504 Gateway Timeout to the caller. For MQ/Stream triggers, the message is nacked and redelivered.

On timeout the platform cancels outstanding inference requests and releases their engine quota. The host retains ownership of the GPU throughout.

### Supply Chain Security

Function container images are built from Hanzo-maintained base images. These base images are:
- Built from minimal base images (distroless for Go/Rust, slim for Python/TypeScript)
- Scanned for CVEs on every build via Trivy
- Signed with cosign and verified at deployment time
- Pinned to specific digests in the function manifest (not mutable tags)

User function code is injected into these base images at deployment time. The control plane validates that the source archive does not contain executable binaries, symlinks outside the function directory, or files larger than 100MB.

## Relationship to Other HIPs

| HIP | Relationship |
|-----|-------------|
| **HIP-4** (LLM Gateway) | Inference event trigger source. Functions process LLM usage events. |
| **HIP-19** (Tensor Operations) | Candle library used in Rust GPU runtime for tensor operations. |
| **HIP-26** (IAM) | Authentication for function deployment and HTTP trigger invocation. |
| **HIP-27** (KMS) | Secret injection into function environments. |
| **HIP-1164** (KV Store) | Functions access KV via `ctx.kv` for caching and state. |
| **HIP-1061** (Event Streaming) | Stream trigger consumes Kafka topics. Functions publish to Stream. |
| **HIP-132** (Telemetry) | Prometheus metrics and structured logging. |
| **HIP-405** (Object Storage) | Model cache storage. Storage for verified snapshot artifacts. Function access via `ctx.storage`. |
| **HIP-106** (Cloud) | Functions are a deployment target within the Cloud platform. |
| **HIP-43** (Inference Engine) | Persistent serving complement. Engine for steady-state; Functions for bursty. |
| **HIP-50** (Edge Computing) | TypeScript functions sync to Edge for latency-sensitive CPU workloads. |
| **HIP-57** (ML Pipeline) | Pipeline stages can be implemented as functions. Retraining triggers. |
| **HIP-105** (In-Process Extension Runtime) | Complementary, different workload class. HIP-60 runs full containerized functions in Knative pods (microVMs with an inference client). HIP-105 runs in-process wasm/JS/Go extensions inside a host service (cold start in microseconds, no pod). Rule of thumb: if the work justifies a fresh pod, HIP-60; if it's a hot-path validator or per-record hook, HIP-105. |

## References

1. [Knative Serving Documentation](https://knative.dev/docs/serving/)
2. [Knative Autoscaling](https://knative.dev/docs/serving/autoscaling/)
3. [CRIU: Checkpoint/Restore in Userspace](https://criu.org/Main_Page)
4. [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/)
5. [HIP-4: LLM Gateway](./hip-0004-llm-gateway-unified-ai-provider-interface.md)
6. [HIP-1061: MQ — Queues and Streams](./hip-1061-mq-queues-and-streams.md)
7. [HIP-43: LLM Inference Engine Standard](./hip-0043-llm-inference-engine-standard.md)
8. [HIP-50: Edge Computing Standard](./hip-0050-edge-computing-standard.md)
9. HIP-57: ML Pipeline & Training Standard
11. [AWS Lambda Execution Environment](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html)
12. [Hanzo Functions Repository](https://github.com/hanzoai/functions)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
