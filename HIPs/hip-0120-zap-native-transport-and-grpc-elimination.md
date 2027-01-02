---
hip: "0120"
title: ZAP-Native Transport & gRPC Elimination
author: Hanzo AI
type: Standards Track
category: Core
status: Final
implementation-rust: shipped
implementation-cpp: partial
implementation-go: shipped
created: 2026-07-07
updated: 2027-01-02
requires: HIP-0106, HIP-0114
---


# HIP-0120: ZAP-Native Transport & gRPC Elimination

## Abstract

Hanzo has exactly one inter-service transport: **ZAP**, the Hanzo-native
binary wire (`zap-proto.io/*`, canonical repositories at
`https://git.hanzo.ai/zap-proto/*`). This HIP makes the corollary a
platform-wide standard:

> **A Hanzo service speaks ZAP, HTTP, or WS. It never speaks gRPC.**

The three permitted protocols are complete for every wire Hanzo needs — ZAP
for inter-service and inter-VM traffic (HIP-0106, HIP-0114), HTTP for the
external request/response edge and HTTP-semantics-over-ZAP internally, and WS
for long-lived bidirectional client streams. gRPC is a fourth transport with
its own HTTP/2 framing, its own code-generated stub layer, and its own
mutable-message data model; admitting it would violate "one and only one way
to do everything" and drag `google.golang.org/grpc` — a large dependency and
attack surface — into the graph.

This HIP specifies: the rule and its RFC 2119 force; the three permitted
protocols for internal Hanzo services; the **sanctioned external-boundary
adaptor** (**`zap-proto.io/protobuf`** and **`zap-proto.io/protobuf/grpcbridge`**,
canonical repo `https://git.hanzo.ai/zap-proto/protobuf`, with
`zap-proto.io/zap2pb` retained as a backward-compatible alias; mirroring Lux
MPC's external classical chain bridges, which isolates both protobuf wire and
`grpcbridge` gRPC↔ZAP adaptors at the external edge so third-party gRPC and
protobuf systems connect natively and migrate incrementally); **OTLP-over-ZAP**
(the shipped exemplar — OpenTelemetry spans ride the ZAP wire to the o11y
collector, standard OTLP protobuf payload, ZAP transport, never OTLP-HTTP
`:4318` or OTLP-gRPC `:4317`); the **`zap-proto.io/pb2zap`** mechanical CLI
conversion tool (`https://git.hanzo.ai/zap-proto/pb2zap`); the
architectural invariant that internal Hanzo services carry **no runtime
gRPC-over-ZAP shim**; and the **canonical conformance gate** — zero first-party
`google.golang.org/grpc` imports in internal services, enforced by grep over
`.go` source, not by `go.mod`.

The standard is already shipped across four repositories — `cloud`,
`gateway`, `visor`, `ai` — in four commits (see Reference Implementation).
First-party gRPC imports across all four are **zero**. What remains is
never-dialed transitive library code, honestly accounted for in
**Residual & Conformance**.

## Motivation

### One transport, not two

HIP-0106 fixed ZAP as the inter-subsystem contract of the unified `cloud`
binary: every subsystem ships a `.zap` schema, `zapc` generates the bindings,
and calls resolve to direct Go method dispatch when co-resident or ZAP RPC
when split. HIP-0114 fixed ZAP as the inter-VM cognitive transport for
Thinking Chains. Both rest on the same premise: **ZAP is the one Hanzo wire.**
A second RPC transport — gRPC — is not a convenience, it is a fork in the road,
and "if there are two ways to do something, one is wrong." gRPC is the wrong one:
Hanzo already has a native, versioned, schema-driven transport that spans
in-process, node-local, and cross-node hops with one set of generated types.

### ZAP is zero-copy; gRPC's message model is not

ZAP splits a message into three values with distinct lifetimes: an **Input**
(built once, write-only), a `[]byte` (the transport frame), and a **View**
(read many times, zero-copy over the frame's backing bytes). Protobuf/gRPC
collapses these into a single **mutable message struct** that is built, read,
and mutated in place. The mutable model forces allocation and copy at every
boundary and is precisely the model ZAP rejects. Bolting gRPC onto a ZAP stack
re-imports the cost ZAP was built to remove.

### The edge is JWT→ZAP; gRPC would need a parallel identity path

Per HIP-0112, external traffic terminates at `ingress → gateway`: TLS ends at
ingress, the gateway validates the IAM JWT, strips client-supplied identity
headers, and mints trusted ones. Every hop *after* the gateway rides ZAP with
the minted identity already attached. A gRPC service would need its own HTTP/2
metadata-based auth plumbing and its own interceptor chain kept in lockstep
with the gateway's header contract — a second identity path to drift out of
sync. One transport means one identity path.

### Supply-chain surface

`google.golang.org/grpc` pulls an HTTP/2 framing stack, connection/balancer
machinery, and the protoc-gen-go-grpc stub layer; the OpenTelemetry gRPC
exporters (`otlptracegrpc`, `otlpmetricgrpc`) and `otelgrpc` pull it further
into telemetry. Each import is transitive CVE exposure and dependency weight
for a wire Hanzo does not use. Eliminating first-party gRPC shrinks the graph
to what Hanzo actually dials.

## Specification

The keywords MUST, MUST NOT, SHALL, SHOULD, MAY are used per RFC 2119.

### 1. The rule

- An internal Hanzo service **MUST NOT** import `google.golang.org/grpc`,
  `google.golang.org/protobuf`, or a generated `*_grpc.pb.go` / `*.pb.go` stub
  in first-party source.
- An internal Hanzo service **MUST NOT** expose a gRPC server or dial a gRPC
  client for traffic between Hanzo services.
- An internal Hanzo service **MUST** carry inter-service and inter-VM traffic
  over ZAP, and **MAY** additionally terminate HTTP and WS at the external edge
  (§2).
- **Sanctioned external-boundary adaptor (`zap-proto.io/protobuf`).** Mirroring
  Lux MPC's external classical chain bridges (where core MPC remains pure while
  dedicated edge bridges connect external chains), **`zap-proto.io/protobuf`**
  (canonical repository `https://git.hanzo.ai/zap-proto/protobuf`;
  `zap-proto.io/zap2pb` maintained as a backward-compatible alias) is **the
  single sanctioned external protobuf & gRPC boundary adaptor** in the
  Hanzo/Lux/Zoo stack:
  - Its root package (`zap-proto.io/protobuf`) isolates protobuf wire framing
    (`Marshal`, `Unmarshal`, `Equal`, `AppendMessage`) with zero `grpc`
    dependency (used at wire-only edges such as OTLP-over-ZAP).
  - Its `grpcbridge` subpackage (`zap-proto.io/protobuf/grpcbridge`) provides
    bidirectional external-gRPC↔ZAP adaptors (`Server` for inbound external
    gRPC → pure-ZAP handlers; `Client` for outbound pure-ZAP → external gRPC
    endpoints over TCP or Unix sockets, using a raw-bytes `encoding.Codec` and
    `grpc.UnknownServiceHandler` with zero generated `.pb.go` stubs).
  - External gRPC/protobuf partners and third-party systems **MAY** connect
    natively through `zap-proto.io/protobuf` at an edge gateway or sidecar
    adaptor while migrating incrementally to ZAP. Internal Hanzo services
    behind that edge **MUST** remain 100% pure ZAP and **MUST NOT** use
    `zap-proto.io/protobuf/grpcbridge` for service-to-service traffic inside
    Hanzo.
- Where an external cloud provider exposes a REST/HTTP surface alongside a gRPC
  SDK, services **SHOULD** prefer the REST/HTTP surface (`net/http` client, as
  in the `visor`/`ai` GCP compute adapters); where an external partner or
  protocol requires gRPC or protobuf on the wire, that edge **MUST** be
  confined to `zap-proto.io/protobuf` (or its backward-compatible alias
  `zap-proto.io/zap2pb`) rather than importing `google.golang.org/grpc` or
  `google.golang.org/protobuf` directly inside internal services.

### 2. The three permitted protocols

| Protocol | Where it applies | Canonical implementation |
|----------|------------------|--------------------------|
| **ZAP** | The one internal wire: inter-subsystem (HIP-0106), inter-VM (HIP-0114), service-to-service RPC, storage/consensus, and discovery. Pure Native Binary PQ ZAP (`[be32 len][ZAP\0 v2]`, `0x82` `OpRequest`, `0x83` `OpResponse`, `0x84` `StreamFrame`) over Strict Pure-PQ TLS 1.3 (`ML-KEM-1024` + `ML-DSA-65`, `NextProtos: nil`) per [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md); carries build-once `Input` → `[]byte` → read-many zero-copy `View`. | `zap-proto.io/go` (codec/runtime, `v1.9.8+`), `zap-proto.io/zip` (web framework) |
| **HTTP** | The external request/response edge (JSON in/out, terminated by `ingress → gateway` per HIP-0112). Internally, HTTP semantics are eliminated in favor of direct binary ZAP `0x82`/`0x83`/`0x84` frames (retiring `zap-proto.io/http`). | `zap-proto.io/zip` edge handlers; stdlib `encoding/json`(/v2) at the edge |
| **WS** | Long-lived bidirectional client streams at the browser/client edge via `/v1/ws` carrying RFC 6455 `BinaryMessage` ZAP frames (`0x82`/`0x83`/`0x84`), replacing UTF-8 SSE ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)). | `zap-proto.io/ws`, `zap-proto.io/web`, `/v1/ws` |

The rest of the ZAP family (`zap-proto.io/zapd` router, `https://git.hanzo.ai/zap-proto/zap-spec`) are
part of the same ecosystem. **Note the namespace:** the ZAP *transport and
framework* Go modules live under `zap-proto.io/*` (canonical git origin
`https://git.hanzo.ai/zap-proto/*`); this is distinct from
`hanzoai/zap`, the Hanzo SQL/KV/Datastore sidecar, which keeps the `hanzoai`
namespace and is not a transport.

gRPC appears in none of these rows for internal Hanzo services. There is no
fourth internal transport; external gRPC/protobuf interoperability is confined
strictly to the edge boundary module `zap-proto.io/protobuf` (backward-compatible
alias `zap-proto.io/zap2pb`, §1, §4).

### 3. OTLP-over-ZAP (shipped exemplar)

Telemetry is the canonical demonstration that a protocol conventionally bound
to gRPC can ride ZAP with no semantic change. OpenTelemetry ships an
`otlptrace.Client` interface whose default wires are OTLP-over-gRPC (`:4317`)
and OTLP-over-HTTP (`:4318`). Hanzo implements a **third** client whose wire is
ZAP.

`cloud/zaptrace/zaptrace.go` is an `otlptrace.Client` (compile-time asserted:
`var _ otlptrace.Client = (*Client)(nil)`) whose transport is
`zap-proto.io/http`:

- **Payload is unchanged.** Spans are marshaled as standard OTLP protobuf. Only
  the transport differs — the collector receives a byte-identical
  `ExportTraceServiceRequest`.
- **Wire is ZAP.** `UploadTraces` builds a `fasthttp` `POST http://zap/v1/traces`
  with `Content-Type: application/x-protobuf` and sends it through a pooled
  `zaphttp.Transport`. The collector's ZAP receiver (`zapreceiver`) terminates
  the frame at **`:4319`** and writes to `hanzoai/datastore`. Spans travel
  OTLP-over-**ZAP** — **never** OTLP-HTTP `:4318`, **never** OTLP-gRPC `:4317`.
- **The envelope is hand-encoded to stay gRPC-free.** The request is a single
  `repeated ResourceSpans resource_spans = 1`, so `UploadTraces` appends each
  `ResourceSpans` under field 1 with `protowire` directly from the grpc-free
  `go.opentelemetry.io/proto/otlp/trace/v1` messages. This deliberately avoids
  the generated `collector/trace/v1.ExportTraceServiceRequest` type, whose
  sibling `trace_service_grpc.pb.go` (shipped with **no build tag**) would drag
  `google.golang.org/grpc` back into the module graph. The hand-encoding is
  byte-identical to the generated marshaler — proven by
  `zaptrace_test.go`, which stands up a real `zaphttp.Server` and decodes the
  received body with the canonical `collector/trace/v1` type.
- **Selection is by environment; no code branches per deploy.**
  `cloud/cmd/cloud/telemetry.go` installs exactly one tracer provider:
  - `OTEL_EXPORTER_ZAP_ENDPOINT` set (or unset with a ZAP default of
    `localhost:4319`) → spans ride ZAP.
  - Only a legacy `OTEL_EXPORTER_OTLP_*` endpoint set → spans ride OTLP-HTTP
    (the interop/loopback fallback used while the standalone collector is
    folded in). This fallback is HTTP, never gRPC.
- **Composition-root ownership.** After installing the ZAP provider, `cloud`
  unsets `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` / `OTEL_EXPORTER_OTLP_ENDPOINT`
  so an embedded subsystem (notably `hanzoai/ai`'s `object.InitTelemetry`)
  cannot install a second, competing OTLP provider that would strand later
  spans on `:4318`. Exactly one provider, one wire, deterministically.

Scope note (honest): **traces** ride ZAP today. A ZAP-native metrics/logs
exporter is roadmap (§Residual & Conformance); the OTLP metrics/logs exporters
are the current transitive-grpc source, never a dialed gRPC channel.

### 4. Incremental migration: `zap-proto.io/protobuf` edge adaptor + `zap-proto.io/pb2zap` CLI conversion tool

Migrating an ecosystem off protobuf and gRPC is a two-step strangler process
that keeps internal services 100% pure ZAP from day one without breaking
external gRPC/protobuf callers:

1. **Bridge external gRPC/protobuf edges with `zap-proto.io/protobuf` (`https://git.hanzo.ai/zap-proto/protobuf`).**
   Deploy `zap-proto.io/protobuf/grpcbridge` at the external boundary (edge
   gateway or sidecar) so stock external gRPC clients (Go, Rust/tonic, Python,
   Java, Envoy) invoke internal ZAP handlers natively and boundary services can
   dial external gRPC endpoints without pulling `google.golang.org/grpc` into
   core services. Wire-only protobuf payloads (such as OTLP) use the grpc-free
   root `zap-proto.io/protobuf` package (`zap-proto.io/zap2pb` remains
   supported as a backward-compatible alias). As external callers adopt native
   ZAP over time, retire their bridge routes.
2. **Convert schemas and internal call sites mechanically with `zap-proto.io/pb2zap` (`https://git.hanzo.ai/zap-proto/pb2zap`).**
   `zap-proto.io/pb2zap` is strictly a **mechanical CLI conversion tool**
   (one-time `.proto` → `.zap` schema and `go/ast` source conversion, **not**
   a runtime library or in-service shim). For each Go construction site it:

   - Rewrites protobuf construction `&x_pb.Req{F: v}` into the ZAP build-once
     form `xwire.NewReq(xwire.ReqInput{F: v})`.
   - Adds the generated `xwire` import and drops the now-unused `x_pb` import.
   - **Reports — never guesses —** the read and mutate selectors it cannot
     mechanically transform (a field *read* becomes a `View` accessor; an
     in-place *mutate* has no ZAP equivalent and must be restructured by hand).

pb2zap moves the mechanical 80%; the reported read/mutate sites are finished by
hand against the ZAP `View`/`Input` types. There is no automatic path for a
mutate-in-place site because ZAP has no mutable message (§Motivation).

### 5. Conformance gate

The **canonical, CI-enforceable gate** for every internal Hanzo service repo
(and for `zap-proto.io/go` itself) is: **zero first-party
`google.golang.org/grpc` imports.** The sole sanctioned external adaptor
permitted to import `google.golang.org/protobuf` and `google.golang.org/grpc`
is **`zap-proto.io/protobuf`** (`zap-proto.io/protobuf` and
`zap-proto.io/protobuf/grpcbridge`, canonical repo
`https://git.hanzo.ai/zap-proto/protobuf`, with `zap-proto.io/zap2pb` as a
backward-compatible alias).

```sh
# MUST return no rows for every conforming internal service repo:
grep -rl '"google.golang.org/grpc' --include='*.go' . | grep -v /vendor/
```

Verified empty for `cloud`, `gateway`, `visor`, `ai`, and `zap-proto.io/go`.

The gate is deliberately **not** `grep google.golang.org/grpc go.mod`. That
command is non-empty and **cannot** be driven to zero while Hanzo depends on
the upstream OpenTelemetry OTLP-HTTP exporter and the Gemini SDK, both of which
list gRPC as an indirect requirement they never dial (§Residual & Conformance).
A go.mod gate would be permanently red for reasons unrelated to whether any
Hanzo code speaks gRPC. The import gate measures the real invariant: **does
first-party Hanzo code dial or serve gRPC? No.**

The conformance gate is a grep over source, suitable for CI. A regression — a
new dependency that imports `google.golang.org/grpc` first-party, or a
"convenient" gRPC client added to a service — fails the gate deterministically,
where a human reviewer might miss it in a large diff.

### 6. Same machine is a unix socket, not a network hop

Cloud is one binary running plugins. When two of them sit on the same machine — which is
the normal case, not the exception — a TCP hop to localhost is pure overhead: a syscall
path, a checksum, a port, and a loopback round trip to reach a process sharing the same
kernel.

**ZAP over a unix socket is the PREFERRED transport for any plugin-to-plugin call inside
cloud.** Network ZAP remains correct where the peer is genuinely on another machine.

The rule, in order:

1. **Same process** — a direct call. No transport at all.
2. **Same machine** (plugin↔plugin, sidecar↔host) — **ZAP over UDS**.
3. **Different machine** — ZAP over the network.

A socket path is also an authorization boundary: filesystem permissions gate who may
connect, with no port to scan and no interface to accidentally bind. A service reachable
only through a socket in its own namespace cannot be reached from another pod at all.

**Shipped:** `cloud/rpc.go` — the internal plane over `net.Listen("unix", path)` with a
200ms dial probe to detect a live peer before binding, and `dial.go`/`serve.go` moving
callers onto it (branch `feat/zap-uds-internal-plane`).

**What UDS cannot do, so it is not claimed:** a per-node DaemonSet reading
`/var/log/pods` does not share a filesystem namespace with a central service. That path
stays network ZAP unless the reader becomes co-located with its consumer. UDS is chosen
because processes are co-located; it never makes them so.

### 7. Final Wire Convergence: Pure Native Binary PQ ZAP and Binary WS

Wire elimination extends beyond `google.golang.org/grpc` to every residual RPC,
coordination, shim, and text-streaming transport across the entire Hanzo stack.

**Eliminated transports (zero permitted occurrences across the stack):**

- `gRPC` (HTTP/2 + protobuf RPC)
- `ttrpc` (container/runtime RPC shim)
- `kine.sock` (gRPC/protobuf storage adapter for `k3s`)
- External third-party coordination and consensus RPC stacks
- HTTP for consensus, P2P, bootstrap, or state-sync
- Legacy dedicated internal ports (`:9182`, `:2380`, `:9631`, `:19653`)
- `zap-proto.io/http` (transitional HTTP-over-ZAP envelope)
- `zap-stream/1` (legacy ALPN stream negotiation)
- `nats://`, `nats-route://`, and plaintext `:8222` (replaced by Native PubSub over Pure-PQ ZAP at `zap://pubsub.zt`)
- `zap+pq://`, `zap+purepq://`, `zap+native+pq://` scheme soup (replaced by the single fail-closed `zap://` scheme defaulting to `:9999`)
- UTF-8 Server-Sent Events (`text/event-stream` SSE) at the browser/client edge

**Converged stack scope (25 subsystems):**

`node`, `vm`, `k3s`, `datastore`, `sql`, `orm`, `kv`, `s3`, `pubsub`, `dds`,
`mpc`, `chain`, `cloud`, `ai`, `engine`, `git`, `ingress`, `dmz`, `gateway`,
`base`, `iam`, `tasks`, `cli`, `mcp`, `zip`, and `dns`.

**Single canonical wire contract ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)):**

1. **Single scheme `zap://`, single network port `:9999`, and local UDS**:
   Every networked native binary protocol across the estate — **consensus P2P,
   Quasar, SQL, KV, Datastore, S3, MPC, KMS, IAM, Edge, and Cloud** — shares
   ONE Pure-PQ mTLS 1.3 (`ML-KEM-1024 + ML-DSA-65/87`, `NextProtos: nil`) ZAP
   port **`:9999`** (`[be32 len][ZAP\0 v2]`, **`0x82` `OpRequest`**,
   **`0x83` `OpResponse`**, **`0x84` `StreamFrame`** with compact binary
   `[u16]` KV headers) over the network and **ZAP over UDS** when local
   ([HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md),
   [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md)).
   Fail-closed: zero plaintext, zero classical fallback, zero HTTP for
   consensus/P2P/bootstrap/state-sync, zero legacy ports (`:9182`, `:2380`,
   `:9631`, `:19653`), zero `zap+pq://` / `zap+purepq://` /
   `zap+native+pq://` scheme soup, zero `zap-proto.io/http` wrapper, and zero
   `zap-stream/1` ALPN. Service URLs over global `.zt` split-DNS (`~zt` →
   `hanzo-dns` / `zap://dns.zt`, zero public DNS leakage;
   [HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md))
   carry **zero port numbers**: `zap://cloud.zt`, `zap://s3.zt`,
   `zap://sql.zt`, `zap://kv.zt`, `zap://datastore.zt`, `zap://pubsub.zt`,
   `zap://dns.zt`, `zap://git.zt`, `zap://dds.zt`, `zap://mpc.zt`,
   `zap://kms.zt`, `zap://iam.zt`, `zap://edge.zt`, `zap://chain.zt`.
   Optional HTTP JSON-RPC compatibility listeners are strictly bounded to
   `127.0.0.1:3690` (`hanzod` loopback), `:9630` (`luxd`), and `:2000`
   (`zood`).
2. **Browser and client streaming edge**: **`/v1/ws`** carrying RFC 6455
   **`BinaryMessage`** frames wrapping raw ZAP frames directly, replacing UTF-8
   SSE re-serialization end-to-end.

## Residual & Conformance

**Enforceable gate: PASS.** First-party `google.golang.org/grpc` imports across
`cloud`, `gateway`, `visor`, `ai` = **zero** (verified by the §5 grep). No
Hanzo first-party code serves or dials gRPC.

**Residual go.mod grpc is never-dialed transitive/indirect,** and is *not* a
conformance signal. Per repo:

| Repo | `grpc` in go.mod | Source (never dialed by first-party code) |
|------|------------------|-------------------------------------------|
| `cloud` | `v1.81.1 // indirect` (+ `otelgrpc v0.67.0 // indirect`) | Embedded siblings: `hanzoai/ai`, `hanzoai/o11y` (intrinsically an OTLP/gRPC *collector*, so its gRPC is definitional to the receiver, not a Hanzo client dial), `hanzoai/base` (GCS gRPC transport). `zaptrace` itself is grpc-free. |
| `gateway` | `v1.80.0 // indirect` (+ `otelgrpc v0.67.0 // indirect`) | `krakend-pubsub`'s hardcoded `gocloud.dev/pubsub/gcppubsub` blank import (a GCP Pub/Sub driver Hanzo does not use), legacy build only. |
| `visor` | `v1.80.0 // indirect` | OTLP-HTTP telemetry exporter: `telemetry → otlpmetrichttp → internal/oconf → grpc`. HTTP transport; no channel dialed. |
| `ai` | `v1.81.1 // indirect` | OTLP-HTTP exporter (`object → otlptracehttp → internal/otlpconfig → grpc`) and the Gemini SDK `google.golang.org/genai` (a *direct* dep at `v1.10.0` whose HTTP backend transitively requires grpc). Neither dials a gRPC channel. |

**Gate blind spot, stated honestly.** The import grep catches direct first-party
gRPC use; it does **not** catch a first-party import of a *third-party* SDK that
internally dials gRPC to an **external** provider. The mandate governs Hanzo's
own inter-service wire — a third-party cloud provider's control-plane SDK is
interop, not a Hanzo transport. The governing rule: where a REST/HTTP surface
exists, the gRPC SDK MUST be replaced (done for GCP compute in `visor`/`ai`);
where none exists, the dependency is a documented exception that never targets a
Hanzo service. No such exception exists in-tree today (verified: `visor` carries
no external gRPC-dialing SDK).

**Path to literal-zero go.mod (future work).** Reaching an empty
`grep grpc go.mod` requires eliminating the *upstream* transitive pulls, none of
which is a Hanzo gRPC conversation:

1. **ZAP-native metrics/logs exporter.** Extend the `zaptrace` pattern
   (protowire hand-encode over `zap-proto.io/http`) to a metrics and logs
   exporter, retiring `otlpmetrichttp`/`otlptracehttp` — the OTLP-HTTP internal
   config that carries the indirect grpc in `visor` and `ai`.
2. **Raw-HTTP Gemini client (`ai`).** Replace `google.golang.org/genai` with a
   `net/http` client against the `generativelanguage` REST surface, removing the
   last direct dependency that transitively requires grpc.
3. **Embedded O11y/GCS (`cloud`).** The `o11y` collector is an OTLP/gRPC
   *receiver* by definition; its grpc is not a client dial and is out of scope
   for the client-side mandate. `hanzoai/base` GCS transport is a separate GCS-
   over-REST question tracked with the compute work.

Until then, the standard's conformance is measured where it is real and
enforceable: **zero first-party gRPC imports.**

## 2026-12 Production Implementation & Security Invariants

As of December 2026, Hanzo Cloud and its entire stateful and stateless control/data plane have completed the cutover to **100% Pure-PQ Binary ZAP (`ML-KEM-1024` + `ML-DSA-65`)** with **zero plaintext internal ports** and **zero gRPC or `ttrpc` inter-service wires**.

### Production Cutover Invariants

1. **`CLOUD_ZAP_ONLY=true` & Canonical `zap://` Default (`:9999`):** Production
   `hanzoai/cloud` deployments MUST set `CLOUD_ZAP_ONLY=true`. In ZAP-only mode,
   `cloud` refuses to bind legacy plaintext internal HTTP listeners and serves
   all internal traffic exclusively over Pure Native Binary PQ ZAP
   (`0x82`/`0x83`/`0x84`, `NextProtos: nil`, default port **`:9999`**,
   canonical URL **`zap://cloud.zt`**; legacy `:9653` and `zap-stream/1` ALPN
   are retired).
2. **Pure-PQ mTLS 1.3 (`ML-KEM-1024` + `ML-DSA-65`) Across All Services:** All
   inter-service and edge-to-origin connections MUST negotiate TLS 1.3 with pure
   post-quantum key exchange (`ML-KEM-1024`, FIPS 203; classical-only, hybrid,
   and downgrade handshakes MUST fail closed) and pure `ML-DSA-65` (FIPS 204)
   mutual certificate authentication backed by the 3-Tier Pure-PQ Internal
   Network PKI ([HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)).
   Because `zap://` is unconditionally fail-closed Pure-PQ, scheme variants
   (`zap+pq://`, `zap+purepq://`, `zap+native+pq://`) MUST NOT be used.
3. **Zero Plaintext Internal Ports & Native PubSub over Pure-PQ ZAP:** No
   production pod inside the cluster network MAY expose unencrypted HTTP, raw
   Redis/RESP, unencrypted PostgreSQL wire, raw ClickHouse HTTP, plaintext S3,
   plaintext Git RPC, `nats://`, `nats-route://`, plaintext `:8222`, gRPC, or
   `ttrpc` on cluster-reachable interfaces. External HTTPS/WSS/WebTransport
   terminates strictly at `hanzoai/ingress` / `hanzoai/edge` and traverses
   internal hops exclusively over portless `zap://<svc>.zt` Pure-PQ ZAP
   (`0x82`/`0x83`/`0x84`, `NextProtos: nil`, default `:9999`).

### Canonical Production Pure-PQ ZAP Service Matrix (Default Port `:9999`, Zero Port Numbers in URLs)

| Service / Subsystem | Canonical Repo | Canonical Portless URL | Wire Profile & Security Invariants |
|---|---|---|---|
| **Cloud Core** | `hanzoai/cloud` | **`zap://cloud.zt`** | Default `:9999`; `CLOUD_ZAP_ONLY=true`; Pure-PQ mTLS 1.3 (`ML-KEM-1024` + `ML-DSA-65`, `NextProtos: nil`, `0x82`–`0x84`); UDS for co-resident plugins (§6) |
| **S3 Object Storage** | `hanzoai/s3` | **`zap://s3.zt`** | Default `:9999`; binary ZAP object plane with zero plaintext internal HTTP S3 listener |
| **SQL** | `hanzoai/sql` | **`zap://sql.zt`** | Default `:9999` (or UDS locally); native binary SQL ZAP opcodes & `zap_fdw`; OpenSSL 3.5+ strict Pure-PQ `ML-KEM-1024 + ML-DSA-65/87` only (zero classical or hybrid fallback) |
| **KV** | `hanzoai/kv` | **`zap://kv.zt`** | Default `:9999` (or UDS locally; `ZAP_MSG_KV_BIN = 302`); native Pure-PQ mTLS 1.3 pure-binary ZAP, atomic `CASDEL`/`CASEXTEND`/`RATELIMIT`/`PUBLISH` |
| **Datastore** | `hanzoai/datastore` | **`zap://datastore.zt`** | Default `:9999` (or UDS locally); native Pure-PQ binary ZAP `ZapServer` (binary Native format default, preserved `DB::Exception` codes, mTLS CN session re-auth) |
| **Native PubSub & Streams** | `hanzoai/pubsub` / `hanzod` | **`zap://pubsub.zt`** | Default `:9999` (or UDS locally; ZapDB `0x05` `ZAP1` `310..=315` over Pure-PQ ZAP); zero `nats://`, zero `nats-route://`, zero plaintext `:8222` |
| **Federated `.zt` DNS** | `hanzoai/dns` | **`zap://dns.zt`** | Default `:9999` (or UDS locally; `0x56` `plugin/rnszt` + global `~zt` split-DNS; zero public DNS leakage; [HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md)) |
| **Git / Factory** | `hanzoai/git` | **`zap://git.zt`** | Default `:9999`; 100% Pure-PQ binary ZAP upstreams across SQL, KV, S3, and ingress |
| **Distributed Data Service** | `hanzoai/dds` | **`zap://dds.zt`** | Default `:9999`; Pure-PQ binary ZAP (`0x82`–`0x84`, `NextProtos: nil`) |
| **MPC Custody & KMS Unseal** | `luxdao/mpc` | **`zap://mpc.zt`** | Default `:9999` (or UDS locally); Safe/Vault/Wallet & KMS unseal Pure-PQ binary ZAP + Quasar HA (`ML-KEM-1024 + ML-DSA-65/87`); strict SPIFFE allowlist & NetworkPolicy isolation |
| **IAM & KMS** | `hanzoai/iam` / `hanzoai/kms` | **`zap://iam.zt`** / **`zap://kms.zt`** | Default `:9999` over network; native ZAP over UDS when local (never an HTTP auth sidecar) |
| **Chain P2P, Quasar & RPC** | `hanzoai/node` (`hanzod`) | **`zap://chain.zt`** | Unified `:9999` for consensus P2P, Quasar, RNS, ZapDB, and Chain RPC (`0x82`–`0x84`) + UDS locally; zero HTTP for consensus/bootstrap/state-sync; zero legacy ports (`:9182`, `:2380`, `:9631`, `:19653`); optional HTTP JSON-RPC only on `127.0.0.1:3690` (`hanzod` loopback), `:9630` (`luxd`), `:2000` (`zood`) |
| **Observability** | `hanzoai/o11y` | **`zap://o11y.zt`** | Default `:9999` (with `:4319` OTLP-over-ZAP compatibility alias); plaintext `:4317`/`:4318` retired internally |
| **Rootless MicroVM Runtime** | `hanzoai/vm` | Pure-PQ ZAP / UDS | Least-privilege rootless `userns` workloads inside KVM microVMs; legacy `ttrpc` / containerd shims eliminated |

## References

- [HIP-0106: The Hanzo Plugin Contract](./hip-0106-hanzo-plugin-contract.md) — ZAP as the inter-subsystem contract; the canonical Hanzo Go stack; the "no `.capnp` in Hanzo-authored source" policy.
- HIP-0112: Cloud Topology — `ingress → gateway → services`; the external edge where HTTP/WS terminate and identity headers are minted.
- [HIP-0114: ZAP — Inter-VM Cognitive Transport for Thinking Chains](./hip-0114-zap-inter-vm-cognitive-transport.md) — ZAP as the inter-VM transport; "ZAP transports; proofs commit; receipts settle; VMs execute."
- [HIP-0409: KMS CRD](./hip-0409-kms-crd.md) — Cloud HSM auto-unseal and fail-closed KMS grant enforcement over Pure-PQ ZAP.
- [HIP-0413: MPC CRD](./hip-0413-mpc-crd.md) — Pure-PQ ZAP (`zap://mpc.zt`, `:9999`), NetworkPolicy isolation, and per-node HSM backing.
- [HIP-1341: Hanzo CA — Post-Quantum PKI and Zero-Trust Workload Identity](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) — Per-org `ML-DSA-87` Name-Constrained Root CAs and Strict Pure-PQ TLS 1.3 profile.
- [HIP-1512: Pure Native Binary PQ ZAP and Binary WebSocket Transport](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Normative wire layout (`0x82`/`0x83`/`0x84`, `NextProtos: nil`), unified `:9999` + UDS transport, in-process `k3s` `storage.Interface` + `WatchHub`, and `/v1/ws` Binary WebSocket.
- [HIP-1513: RNS Cryptographic Discovery and Federated Zero-Trust DNS](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md) — Multi-transport cryptographic discovery and `.zt` DNS resolution over unified `:9999` + UDS (`0x55`/`0x56`).
- [HIP-1528: Canonical Naming, One-DB-Per-Service RLS, and Unified Pure-PQ ZAP Transport](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) — Canonical CS naming, 1-DB-per-service + RLS data topology, and unified Pure-PQ ZAP `:9999` + UDS transport mandate.
- [HIP-1509: Sovereign Multi-Cloud & Hardware Post-Quantum HSM Standard for Hanzo Cloud](./hip-1509-sovereign-multi-cloud-and-hardware-post-quantum-hsm-standard.md) — Multi-cloud + local M-of-N HSM custody and delegation rules (adopts Lux `LP-7410` & `LP-7420`; aligned with Zoo `ZIP-0825`).
- [HIP-1510: Three-Tier Pure-PQ Internal Network PKI & Zero-Wildcard SPIFFE mTLS Standard](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md) — 3-Tier `ML-DSA-65` PKI and 24h SPIFFE workload certificates for Pure-PQ ZAP (adopts Lux `LP-7430`; aligned with Zoo `ZIP-0826`).
- `zap-proto.io/{go,zip,ws,web,zapd}` (`https://git.hanzo.ai/zap-proto/*`, including `zap-spec`) — the ZAP transport and framework ecosystem.
- `zap-proto.io/protobuf` & `zap-proto.io/protobuf/grpcbridge` (`https://git.hanzo.ai/zap-proto/protobuf`; backward-compatible alias `zap-proto.io/zap2pb`) — the single sanctioned external protobuf wire and bidirectional gRPC↔ZAP boundary adaptor.
- `zap-proto.io/pb2zap` (`https://git.hanzo.ai/zap-proto/pb2zap`) — the mechanical CLI conversion tool for `.proto`/Go AST protobuf→ZAP migration.
- OpenTelemetry OTLP specification — the span payload format ZAP carries unchanged (transport-substituted, not payload-modified).
- Engineering Report — [Hanzo Vertical Agentic Cloud](https://papers.hanzo.ai/pdfs/hanzo-vertical-agentic-cloud.pdf) (2026-12-19, Hanzo Research Paper)
- Paper II — [ZAP: A Binary Transport for Secure, Low-Overhead RPC](https://papers.hanzo.ai/pdfs/zap-binary-transport.pdf) (2026-12-19, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
