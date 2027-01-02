---
hip: "0122"
title: zip — The ZAP-Native Application Server Core
author: Hanzo AI Team
type: Standards Track
category: Infrastructure
status: Final
implementation-go: shipped
created: 2026-07-07
updated: 2027-01-02
requires: HIP-0026, HIP-0105, HIP-0114, HIP-0120
---


# HIP-0122: zip — The ZAP-Native Application Server Core

## Abstract

**zip** is the one Hanzo application server core: a high-performance
Go framework (Fiber v3 / fasthttp derived) whose primary transport is
**ZAP** (HIP-0114, HIP-1512) and whose secondary transport is HTTP, selected as
a *value* on one verb — `app.Listen(":9999", "http://:8080")`. Every
Hanzo Go service is a thin composition over a `zip.App`; the unified
`cloud` binary (HIP-0106) is itself the proof: its core is a measured
**977 lines** (`serve.go` 260 + `subsystems/subsystems.go` 312 +
`build.go` 405) hosting **74,561 lines** of mounted plugins under
`clients/` — a **76:1 plugin-to-core ratio**. The server is not where
the product lives; the server is what the product mounts on.

This HIP specifies the zip contract — `App`, `Ctx`, transport-as-value
`Listen`, `Mount`, `Module`, typed handlers, identity accessors, and
shutdown lifecycle — so that HIP-0106 (the host binary), HIP-0106 (the
plugin/VM shapes), and every `hanzoai/<repo>` service compose on one
substrate instead of each re-deciding a framework.

## Specification

### One verb, transport as a value

zip serves ONE fiber/fasthttp handler tree on any number of addresses.
The transport is selected by the address **scheme**, never by a method
name (`transport.go`):

```go
app.Listen(":9999")                  // ZAP — bare address = ZAP (the primary, default port :9999)
app.Listen(":9999", "http://:8080")  // ZAP primary + HTTP secondary, one call
app.Listen("http://:8080")           // HTTP only (edge/interop shape)
```

- `DefaultScheme = "zap"` and `DefaultPort = 9999`: the path of least
  resistance is ZAP-native. `zap://` defaults unconditionally to Pure Native
  Binary PQ ZAP (`0x82`/`0x83`/`0x84`, `NextProtos: nil`) over Strict Pure-PQ
  TLS 1.3 (`ML-KEM-1024` + FIPS 204 `ML-DSA-65`, fail-closed, zero plaintext,
  zero classical fallback, zero `zap+pq://` / `zap+purepq://` /
  `zap+native+pq://` scheme soup; per HIP-0120 and
  [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md)); HTTP is
  the interop/edge secondary.
- `RegisterTransport(scheme, fn)` is the ONLY extension point: a
  `TransportFunc` builds a `Server{ListenAndServe, Close}` for an
  address. New protocols never change the `Listen` API — this mirrors
  `net.Listen(network, addr)`: the network is a value, not a
  `ListenTCP`/`ListenUDP` method explosion.
- Same handler tree, same middleware, same auth, same error handling
  over every transport. Routes ARE the surface; there is no
  per-transport wiring. Streaming responses ride Pure Native Binary PQ ZAP
  (`0x82` `OpRequest`, `0x83` `OpResponse`, `0x84` `StreamFrame`) internally
  and `/v1/ws` (`BinaryMessage`) at the browser/client edge, replacing legacy
  `zap-proto.io/http`, `zap-stream/1`, and UTF-8 SSE.

### The app surface — routes, groups, mounts, modules

| Entry point | Contract | Used by |
|---|---|---|
| `app.Get/Post/...(path, fn)` | Sinatra/Express idiom; the primary API | all native Hanzo handlers |
| `zip.Get[In, Out](app, path, fn)` | typed handlers → OpenAPI 3.1 at `/docs` AND a free MCP tool projection at `/mcp` (JSON-RPC 2.0) | typed public surfaces |
| `app.Group(prefix)` | route grouping | `/v1/...` service prefixes |
| `app.Mount(prefix, h http.Handler)` | registers `prefix+"/*"` via `AdaptNetHTTP`; the handler receives the **full original path** (nothing stripped) | migration of chi/gin/beego/net-http code (HIP-0106 adapters); subsystem mounts that own their canonical prefix |
| `app.Module(method+path, runtime, path)` | mounts a HIP-0105 extension (wasm/goja/pyvm/starlark/native) as a route — one mount API for every guest language | user-supplied and multi-language handlers |

`Mount` preserving the full path is load-bearing: a subsystem mounted
at `/v1/iam` still sees `/v1/iam/...` — its routes are identical
standalone, embedded, or as a plugin VM (HIP-0106's "one service,
three shapes" depends on this).

Adapters (`adapt.go`: `AdaptNetHTTP`, `AdaptNetHTTPFunc`,
`AdaptNetHTTPMiddleware`) are migration tools costing ~5% versus
native dispatch, per HIP-0106: new code is written natively against
zip; adapted routes are replaced when feasible.

### Identity and request context

`zip.Ctx` (`ctx.go`) carries the gateway-minted identity of HIP-0026 /
HIP-0134 as first-class accessors — services never parse headers:

```go
c.Org()        // X-Org-Id      (gateway-minted from the JWT owner claim)
c.User()       // X-User-Id
c.UserEmail()  // X-User-Email
c.IsAdmin()    // X-User-IsAdmin == "true" (org-scoped; see HIP-0118)
c.RequestID()  // X-Request-Id
```

Plus the one JSON entry point: `c.Bind` / `c.JSON` route through zip's
internal `jsonenc` — stdlib `encoding/json/v2` under
`GOEXPERIMENT=jsonv2`, stdlib v1 otherwise. No third-party JSON
library exists in the stack (HIP-0106 invariant; the measured json/v2
wins and the per-connection budget — 8.02 KiB and 1.00 goroutine per
connection, 100k conns per 1 GiB replica — are documented in HIP-0106
"Per-replica capacity budget" and are not restated here).

Logging is `luxdao/log` via `c.Log()` — never `slog`, never `uber/zap`.

### Lifecycle

`closers.go`: `Module()` and any resource-owning mount register
closers on the App; `Shutdown()` runs them once, first-error-wins.
This is the same lifecycle the `cloud` host drives through
`RegisterWithShutdown` (below) — one teardown discipline from the
framework up.

### The host shape — cloud as the reference composition

The realized `cloud` binary demonstrates what "thin composition over
zip" means, with measured numbers (non-test Go, `hanzoai/cloud` at
v1.786.x, 2026-07):

| Layer | Files | LOC |
|---|---|---:|
| Core (serve + registry + subsystem table) | `serve.go`, `subsystems/subsystems.go`, `build.go` | **977** |
| Plugins (mounted subsystems) | `clients/*` | **74,561** |

**76:1.** The core does exactly four things: build deps, mount
registered subsystems in order onto one `zip.App`, serve the
transports, and tear down in reverse order. Everything else — IAM,
KMS, commerce, ML, fleet, console BFF, sixty-plus packages — is a
plugin registered through the one registry API (`build.go:351`):

```go
cloud.Register(name string, order int, mount MountFunc)
cloud.RegisterWithShutdown(name string, order int, mount MountFunc, shutdown ShutdownFunc)
```

A subsystem's `init()` calls `Register`; a blank import in `cmd/cloud`
activates it; `MountAll` mounts onto the shared `zip.App`. This is the
substrate HIP-0106's plugin VMs generalize: an embedded plugin is a
mount in-process, a plugin VM is the same mount behind a ZAP hop — the
`zip.App` surface is identical.

**Requirement:** every Hanzo Go service exposes its business surface
as a mount against a `zip.App` (the HIP-0106 `Mount(app, deps)`
contract). A service that spins up its own parallel framework — or
adds a second server core — is nonconformant.

### Final wire convergence: Pure Native Binary PQ ZAP and `/v1/ws`

`zip.App` terminates the single converged binary wire specified in
[HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) and
[HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md),
completing the stack-wide elimination of `gRPC`, `ttrpc`, `kine.sock`,
external coordination/consensus RPC stacks, `zap-proto.io/http`, and
`zap-stream/1` across `node`, `vm`, `k3s`, `datastore`, `sql`, `orm`, `kv`,
`s3`, `cloud`, `ai`, `engine`, `git`, `ingress`, `dmz`, `gateway`, `base`,
`iam`, `tasks`, `cli`, `mcp`, `zip`, and `dns`:

- **Canonical binary RPC wire**: Every `zip.App` ZAP listener (default
  `:9999` for portless `zap://<svc>.zt` over the network, or ZAP over UDS
  locally) speaks `[be32 len][ZAP\0 v2]` using **`0x82` (`OpRequest`)**,
  **`0x83` (`OpResponse`)**, and **`0x84` (`StreamFrame`)** with compact binary
  `[u16]` KV headers over Strict Pure-PQ mTLS 1.3 (`ML-KEM-1024 + ML-DSA-65/87`)
  and empty ALPN (**`NextProtos: nil`**). Transitional `zap-proto.io/http`
  envelopes, `zap-stream/1` ALPN negotiation, HTTP for consensus/P2P/bootstrap/
  state-sync, legacy internal ports (`:9182`, `:2380`, `:9631`, `:19653`), and
  `zap+pq://` scheme variants are retired. Optional HTTP JSON-RPC listeners are
  bounded strictly to `127.0.0.1:3690` (`hanzod` loopback), `:9630` (`luxd`),
  and `:2000` (`zood`).
- **Canonical browser and client streaming edge (`/v1/ws`)**: Long-lived
  streams exposed to browsers, CLIs, and external clients ride **`/v1/ws`**
  using RFC 6455 **`BinaryMessage`** carrying raw ZAP frames (`0x82`/`0x83`/
  `0x84`) directly, replacing UTF-8 SSE (`text/event-stream`) re-serialization
  at the edge.

## Rationale

**Why a framework HIP at all.** Because the 76:1 measurement is the
architecture. When the server core is one small, shared, boring layer,
every product decision becomes a plugin decision — independently
mountable, testable, and (per HIP-0106) independently packageable.
The alternative — each service owning its own server — is how the
pre-HIP-0106 estate accumulated N frameworks and N half-consistent
identity parsers.

**Why ZAP-primary rather than HTTP-primary with ZAP bolted on.**
Hanzo's internal traffic is ZAP (HIP-0106, HIP-0114, HIP-0120); HTTP
exists for the external edge and interop. A server core whose default
is the internal wire makes the correct thing the effortless thing —
`app.Listen(":9999")` is conformant by default. The reverse default
would make every service opt in to its own platform's transport.

**Why transport-as-value.** Decomplecting "what the handler does" from
"how bytes arrive" is the same move HIP-0106 makes for packaging
("what the service does" vs "what process it lives in"). Values, not
method explosions: one `Listen`, schemes as data, `RegisterTransport`
as the single extension point.

**Why no escape hatches.** zip deliberately has no `.Fast()` raw-mode
bypass and no per-runtime mount APIs (`app.ModuleWasm` does not
exist). Escape hatches are how second ways in; the profiled hot path
(HIP-0106's measured budget) shows the framework does not need one.

**Orthogonality.** One HIP per layer:

- HIP-0114 / HIP-0120 — the **wire**: ZAP envelope, framing, the
  three-protocol rule. zip terminates these; it does not define them.
- **HIP-0122 (this)** — the **server core**: App, Ctx, Listen, Mount,
  Module, lifecycle.
- HIP-0106 — the **host binary**: deps wiring, subsystem registry
  policy, fail-closed embeds (its registry rides this HIP's App).
- HIP-0106 — the **packaging shapes** mounted on this core.
- HIP-0105 — the **guest runtimes** behind `Module`.

## Decided vs shipped

Everything specified here is **shipped**: zip v1.2.1
(`zap-proto.io/zip`), one-verb `Listen` with ZAP default,
streaming-over-ZAP, `Mount`/`Module`/typed handlers/MCP projection,
and the 977-line `cloud` host consuming it in production. The one
naming residue is transitional: `hanzoai/zip v0.2.0` still appears as
an indirect dependency in older go.mod graphs (e.g. `gateway`) until
those repos rebase onto `zap-proto/zip` — same code lineage, one
module path forward.

## References

- HIP-0026 — Identity & Access Management Standard (the minted
  identity `Ctx` exposes)
- HIP-0105 — In-Process Extension Runtime Standard (the runtimes
  behind `Module`)
- HIP-0106 — Cloud — Unified Hanzo Binary (the reference host; stack
  table, adapters, measured capacity budget)
- HIP-0134 — One Process, One Socket, One Identity (who owns the principal)
- HIP-0114 — ZAP — Inter-VM Cognitive Transport (the primary wire)
- HIP-0106 — Hanzo Plugin & VM Model (the shapes mounted on this core)
- HIP-0120 — ZAP-Native Transport & gRPC Elimination (the permitted
  protocol set)
- [HIP-1341](./hip-1341-hanzo-ca-post-quantum-pki-and-workload-identity.md) —
  Hanzo CA: Per-Org Name-Constrained PQ Root CA Federation & Strict Pure-PQ TLS
  1.3
- [HIP-1512](./hip-1512-pure-native-binary-pq-zap-and-binary-ws.md) — Pure
  Native Binary PQ ZAP and Binary WebSocket Transport (`0x82`/`0x83`/`0x84`,
  `NextProtos: nil`, `/v1/ws`)
- [HIP-1513](./hip-1513-rns-cryptographic-discovery-and-federated-zt-dns.md) —
  RNS Cryptographic Discovery and Federated Zero-Trust DNS
- [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md) —
  Canonical Naming, One-DB-Per-Service RLS, and Unified Pure-PQ ZAP Transport
- `~/work/zap/zip` — reference implementation (`transport.go`,
  `adapt.go`, `ctx.go`, `closers.go`, `mcp.go`, `typed.go`)
- `hanzoai/cloud` — `serve.go`, `subsystems/subsystems.go`,
  `build.go` (the 977-line host; `Register` at build.go:351)
- Paper II — [ZAP: A Binary Transport for Secure, Low-Overhead RPC](https://papers.hanzo.ai/pdfs/zap-binary-transport.pdf) (2026-12-19, Hanzo Research Paper)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
