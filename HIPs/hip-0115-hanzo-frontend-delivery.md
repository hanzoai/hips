---
hip: "0115"
title: Hanzo Frontend Delivery
author: Hanzo AI Team
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-06-25
updated: 2026-12-11
requires: HIP-0036, HIP-0068, HIP-0119, HIP-0504
---


# HIP-0115: Hanzo Frontend Delivery

## Abstract

This specification defines the canonical frontend architecture, native compiler,
development server, immutable release contract, and delivery topology across
Hanzo, Lux, and Zoo. It establishes **`hanzoai/spa`** — a single static Go
binary (`spa build`, `spa dev`, `spa serve`) invoked directly or through
**`hanzoai/cli`** (`hanzo build`, `hanzo dev --serve`) — as the canonical
frontend compiler, bundler, HMR development server, and scratch static SPA
runtime for all web applications, sites, documentation surfaces, dashboards,
and desktop webviews.

It is the frontend peer of [HIP-0119](./hip-0119-hanzo-service-conventions.md).
HIP-0119 governs backend *services* — they serve `/v1/<svc>` and `:9090` to
machines, live in per-service repositories, and are deployed by the operator.
This HIP governs *frontends* — they render `@hanzo/gui` + `@hanzo/ui` + `Zen
Mono` to humans, compile to deterministic content-hashed static bundles with
`hanzoai/spa`, ship as digest-pinned immutable artifacts through Hanzo Factory
(`/v1/build`) and Hanzo CI/CD, and are served via `hanzoai/s3` +
`hanzoai/ingress` or the scratch `ghcr.io/hanzoai/spa` container. Native mobile
compilers and explicitly documented platform toolchains remain bounded
exceptions.

## Motivation

Maintaining divergent JavaScript build toolchains, per-app Node.js runtime
containers, ad-hoc reverse proxies, and duplicated component copies across
dozens of web surfaces creates four recurring operational failures:

1. **Duplicate runtime contexts.** Bundlers that resolve multiple copies of
   `react` or `@hanzogui/core` break hooks, theme inheritance, and portal
   context at runtime.
2. **Slow, non-deterministic builds.** Unpinned Node.js toolchains and mutable
   `:latest` container tags drift across developer machines and CI runners,
   producing irreproducible assets and multi-hundred-megabyte runtime images.
3. **API/SPA boundary leaks.** Ad-hoc dev proxies and misconfigured SPA
   fallbacks introduce non-canonical `/api/*` or `/__local/*` paths or return
   `200 text/html` for missing `/v1/<svc>` API operations.
4. **Unnecessary coupling.** Coupling frontend delivery to a bespoke per-site
   web server or monorepo breaks independent deployment, offline execution, and
   brand portability across Hanzo, Lux, and Zoo.

Converging web compilation, development serving, and production static delivery
into `hanzoai/spa` eliminates runtime Node.js servers, guarantees single-instance
`@hanzo/gui` resolution and deterministic builds, and provides one uniform
contract from local laptop development to sovereign production clusters.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are to be
interpreted as in RFC 2119.

### §1 Canonical frontend stack and repository topology

Every web frontend across Hanzo, Lux, and Zoo MUST converge onto one canonical
stack:

| Layer | Canonical component | Governing HIP |
|---|---|---|
| Compiler, bundler, HMR dev server, static runtime | `hanzoai/spa` (`spa build`, `spa dev`, `spa serve`) | HIP-0115 |
| Developer CLI wrapper | `hanzoai/cli` (`hanzo build`, `hanzo dev --serve`) | [HIP-0041](./hip-0041-cli-standard.md), HIP-0115 |
| Cross-platform UI substrate & components | `@hanzo/gui` + `@hanzo/ui` (brand overlays `@luxfi/ui`, `@zooai/ui`) | [HIP-0504](./hip-0504-unified-design-system.md) |
| Canonical monospace typography | `Zen Mono` (`@hanzo/font`, `@hanzo/font/css`) | [HIP-0504](./hip-0504-unified-design-system.md), HIP-0115 |
| Hosted & local API plane | Hanzo Cloud (`hanzoai/cloud`) and `hanzod` (`hanzoai/node`) over `/v1/<svc>` | [HIP-0106](./hip-0106-hanzo-plugin-contract.md), [HIP-0119](./hip-0119-hanzo-service-conventions.md), [HIP-0128](./hip-0128-resource-surface-standard.md), [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md) |
| Edge routing & static delivery | `hanzoai/ingress` + `hanzoai/s3` static plugin or scratch `ghcr.io/hanzoai/spa` | [HIP-0068](./hip-0068-ingress-standard.md), [HIP-0520](./hip-0520-serving-topology.md) |
| Remote build & CI/CD | Hanzo Factory (`POST /v1/build`) + Hanzo CI/CD (`hanzo.yml`, `hanzoai/ci`) | [HIP-0036](./hip-0036-ci-cd-build-system-standard.md), [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) |

Repository topology rules:

- **One project per standalone site.** Every standalone marketing site, docs
  surface, or portal MUST have exactly one repository in its org's apps
  organization (`hanzo-apps`, `lux-apps`, `zoo-apps`), cloned locally under
  `~/work/<org>/apps/<name>`. Multiple implementations of the same site MUST be
  collapsed to one; retired duplicates MUST be archived.
- **Application frontends.** First-party application frontends belonging to a
  registered product (e.g. [HIP-1418](./hip-1418-hanzo-ai-application-catalog.md)
  catalog apps or plugin consoles per [HIP-0106](./hip-0106-hanzo-plugin-contract.md))
  live in their single canonical application repository and MUST NOT fork into
  competing site repositories.
- **Independent deployment.** Standalone sites remain separate repositories so
  each deploys independently. Cross-repo sharing occurs through published
  packages (`@hanzo/ui`, `@hanzo/gui`, `@hanzo/font`, `@hanzo/design`), never
  by copying components or workspace coupling.

### §2 Shared design system and typography

- A frontend MUST consume the shared design system as a dependency — `@hanzo/ui`
  built over `@hanzo/gui` and `@hanzo/design`, themed per brand to `@luxfi/ui`
  or `@zooai/ui` ([HIP-0504](./hip-0504-unified-design-system.md): brand UIs are
  theme values, not component forks).
- A frontend MUST NOT vendor or re-implement shared primitives, chrome, or
  design tokens.
- **`Zen Mono`** (`@hanzo/font`, imported via `@hanzo/font/css`) is the
  canonical monospace font across Hanzo developer, terminal, code, data, and
  application surfaces. `hanzoai/spa` resolves `@hanzo/font/css` natively and
  emits hashed font files with immutable cache headers.

### §3 Native compiler, bundler, and dev server contract (`hanzoai/spa`)

`hanzoai/spa` is a single `CGO_ENABLED=0` static Go binary that combines
compilation, incremental watch/HMR development serving, and scratch static
production serving. `hanzoai/cli` exposes the identical workflow through
`hanzo build` and `hanzo dev --serve`, delegating compilation and dev serving
to `hanzoai/spa` rather than maintaining a second bundler implementation.

#### §3.1 CLI commands and invocation

| Command | Equivalent CLI | Role |
|---|---|---|
| `spa build [flags]` | `hanzo build [flags]` | Production bundle compilation, HTML shell emission (`index.html`, `404.html`), placeholder `config.json`, `build-manifest.json`, and `.gz`/`.br` precompression |
| `spa dev [flags]` | `hanzo dev --serve [flags]` | Incremental watch rebuilds, SSE HMR on `/__gui_hmr`, `/v1/*` and `/zap/*` API proxying (`-api`), custom prefix proxies (`-proxy`), and SPA static serving |
| `spa` / `spa serve [flags]` | — | Zero-config production static SPA server (`PORT`, `ROOT`, `MULTI_APP`, `DEFAULT_APP`, `SPA_*` runtime config templating, per-host overlays, optional `SPA_PROTECT=iam` OIDC gate, optional analytics beacon cooperation, `GET /health`) |
| `spa version` | `hanzo version` | Emit binary version metadata |

Canonical build and dev flags:

- `-root` (default `.`): project root directory.
- `-entry`: explicit entry file; auto-detects from `index.html` module script or
  `src/main.tsx`, `src/index.tsx`, `src/main.ts`, `src/index.ts`.
- `-out` (default `dist`): output directory (MUST refuse unsafe paths that
  overlap `/` or `-root`).
- `-base-path` (default `/`): URL base path prefix (e.g. `/admin`) rewritten
  across assets, HTML shells, `import.meta.env.BASE_URL`, and `config.json`.
- `-title`: HTML document title (defaults to `package.json` `name` or `"Hanzo"`).
- `-public`: static public directory copied verbatim into `-out` (defaults to
  `<root>/public`).
- `-html`: custom HTML template file (defaults to `<root>/index.html`).
- `-alias from=to`: repeatable module alias override (relative targets resolve
  against `-root`).
- `-compress` (default `true` on `build`): emit `.gz` and `.br` sidecar files.
- `-host` (default `127.0.0.1`), `-port` (default `PORT` or `3000`), `-api`
  (default `HANZO_API_ORIGIN` or `https://api.hanzo.ai`), and repeatable
  `-proxy` rules on `dev`.

#### §3.2 Explicit compiler contract

A conforming `hanzoai/spa` compiler implementation MUST satisfy all eighteen
capabilities below:

1. **TypeScript and JSX.** Compile `.ts`, `.tsx`, `.js`, and `.jsx` natively to
   ES2022 ES Modules (`format: esm`) using the automatic JSX runtime
   (`react/jsx-runtime` / `react/jsx-dev-runtime`) without requiring a Node.js
   runtime during compilation.
2. **React Native Web and `.web.*` platform resolution.** Resolve modules in
   strict web-first extension order (`.web.tsx`, `.web.ts`, `.web.jsx`,
   `.web.js`, `.tsx`, `.ts`, `.jsx`, `.js`, `.json`) with `browser`, `module`,
   `import`, and `default` export conditions. Define
   `process.env.GUI_TARGET="web"` and `process.env.TAMAGUI_TARGET="web"`. Map
   `react-native` and `react-native-web` to `@hanzogui/react-native-web-lite`
   (falling back to `react-native-web`), `react-native-svg` to
   `@hanzogui/react-native-svg`, and `@react-native/assets-registry/registry` to
   the web `AssetRegistry` module when installed.
3. **Single-instance `@hanzo/gui` and `react` deduping.** Walk `node_modules`
   from project root (supporting monorepos and workspace hoisting) and pin one
   canonical module instance for `react`, `react/jsx-runtime`,
   `react/jsx-dev-runtime`, `react-dom`, `react-dom/client`, `@hanzo/gui`,
   `@hanzo/ui`, `@hanzogui/core`, `@hanzogui/web`, `@hanzogui/portal`, and
   `@hanzogui/toast`, plus `~/` → `<root>/src/` and user-supplied `-alias`
   overrides. Packages not installed in the project MUST be skipped cleanly so
   plain React/TypeScript SPAs compile without modification.
4. **Route-level code splitting.** Support ESM dynamic `import()` splitting so
   route modules and heavy domain views emit lazy content-hashed chunks under
   `assets/chunks/[name]-[hash].js`, keeping initial shell transfer within the
   [HIP-1414](./hip-1414-hanzo-os-runtime.md) budget.
5. **CSS and semantic design tokens.** Bundle imported `.css` files, resolve
   `@hanzo/font/css` (`Zen Mono`) and `@hanzo/design` CSS custom property tokens
   natively, and inject emitted stylesheet links into the generated HTML shell
   without requiring external PostCSS or utility-CSS Node daemons.
6. **Tree shaking and minification.** Perform ESM dead-code elimination plus
   whitespace, identifier, and syntax minification on production builds while
   preserving readable unminified output during `spa dev`.
7. **Content-addressed build caching.** Support a content-addressed build cache
   keyed on the compiler binary digest, normalized build options, resolved
   dependency versions, and input source/asset content digests so unchanged
   builds and subgraphs reuse verified outputs across local workstations and
   Hanzo Factory (`/v1/build`) runners.
8. **Incremental builds.** Maintain a persistent module graph during `spa dev`
   watch execution so file edits invalidate and recompile only affected modules
   and emit updated HTML shells atomically.
9. **SSE HMR.** Expose a built-in Server-Sent Events stream at `/__gui_hmr` in
   `spa dev`, inject a lightweight dev reload client into dev HTML shells, and
   broadcast `data: reload\n\n` upon every successful incremental rebuild.
10. **Source maps.** Emit inline source maps in `spa dev` and support
    configurable external or disabled source maps in `spa build` (defaulting to
    none in public production bundles so internal workspace paths are not
    exposed).
11. **WebAssembly (`.wasm`) and Web Workers.** Treat `.wasm` modules as
    content-hashed assets served with `Content-Type: application/wasm` and
    bundle ESM Web Workers cleanly so compute, creative, and guest-runtime
    workloads execute off the main thread per
    [HIP-1414](./hip-1414-hanzo-os-runtime.md).
12. **SVG and font assets.** Load and hash `.svg`, `.woff`, `.woff2`, `.ttf`,
    `.otf`, `.png`, `.jpg`, `.jpeg`, `.webp`, `.avif`, `.gif`, and `.ico` under
    `assets/media/[name]-[hash]` for 1-year immutable caching.
13. **Native MDX.** Compile `.mdx` documentation and content modules directly to
    JSX components within the `hanzoai/spa` pipeline without requiring an
    external Node framework build chain.
14. **Subpath deployments (`-base-path`).** Normalize `-base-path` (e.g.
    `/admin` → `/admin/`), rewrite `publicPath`, `import.meta.env.BASE_URL`,
    emitted HTML script/link paths, and `/config.json` references consistently,
    and strip the base path in `spa dev` so local subpath testing matches
    production routing byte-for-byte.
15. **Dev API proxying (`-api`, `-proxy`).** Forward `/v1/*` and `/zap/*`
    requests to `-api` (`HANZO_API_ORIGIN`, defaulting to `https://api.hanzo.ai`
    or a local `hanzod` daemon) and support repeatable custom proxy rules:
    `-proxy /prefix=https://target` (preserve prefix) and
    `-proxy /prefix=>https://target` (strip prefix). Proxied API errors MUST
    pass through as structured API responses, never SPA HTML fallbacks.
16. **Deterministic output.** Serialize `config.json` and `build-manifest.json`
    with sorted keys and emit deterministic content hashes so identical source
    trees, lockfiles, and pinned `hanzoai/spa` digests produce reproducible
    artifacts across machines and architectures.
17. **Precompression (`.gz` and `.br`).** Automatically emit gzip (`.gz`) and
    brotli (`.br`) sidecar files for compressible production assets when
    `-compress=true`, explicitly excluding `config.json` so runtime `SPA_*`
    templating at container startup is never shadowed by stale compressed
    sidecars.
18. **Offline and air-gapped builds.** Execute `spa build` with zero outbound
    network access once project dependencies are installed or vendored locally.
    The `hanzoai/spa` binary MUST NOT download compilers, plugins, or telemetry
    scripts at build time.

### §4 Build targets, Factory, and immutable release contract

#### §4.1 Delivery targets and remote builds

Every frontend declares exactly one delivery target built through Hanzo Factory
(`POST /v1/build`) or Hanzo CI/CD (`hanzo.yml` + `hanzoai/ci`,
[HIP-0036](./hip-0036-ci-cd-build-system-standard.md)):

- **`static`** *(default)* — `spa build` produces a deterministic static bundle
  (`dist/` with `index.html`, `404.html`, `config.json`, `build-manifest.json`,
  and hashed `assets/`). Deployed either to `hanzoai/s3` (served by
  `hanzoai/ingress` + the static plugin) or packaged into a scratch
  `ghcr.io/hanzoai/spa` image (`COPY --from=build /app/dist /public`).
- **`container`** — permitted ONLY when request-time server execution is
  genuinely required (e.g., server-side session handshakes or dynamic edge
  rendering that cannot be served statically or via `/v1/<svc>` APIs). Runs as a
  managed service behind `hanzoai/ingress` per
  [HIP-0068](./hip-0068-ingress-standard.md).

Apps MUST NOT deploy via hand-run scripts, ad-hoc per-repo SSH workflows, or a
second PaaS.

#### §4.2 Immutable release contract

1. **Multi-arch OCI index digest pinning.** Production Dockerfiles, `hanzo.yml`
   pipelines, Factory build specifications, and `hanzoai/universe` manifests
   MUST pin `hanzoai/spa` by immutable multi-architecture OCI index digest:

   ```dockerfile
   FROM ghcr.io/hanzoai/spa:sha-<short>@sha256:<digest> AS spa
   ```

   Semver-tagged releases published to `oci.hanzo.ai/hanzoai/spa:vX.Y.Z@sha256:<digest>`
   follow the identical digest-pinning rule.
2. **Zero floating tags.** Floating tags (`:latest`, `:main`, unpinned branch
   names) MUST NOT appear in production Dockerfiles, CI workflows, or cluster
   manifests.
3. **Multi-arch, SBOM, and provenance.** Every published `hanzoai/spa` release
   MUST ship a multi-arch OCI manifest index covering `linux/amd64` and
   `linux/arm64`, accompanied by a machine-readable SBOM
   ([HIP-0074](./hip-0074-software-bill-of-materials-standard.md)) and signed
   build provenance attestation linking the exact git commit SHA to the OCI
   digest.
4. **Build manifest receipt.** Every `spa build` execution emits
   `build-manifest.json` recording `entryJs`, `css`, `assets`, `assetCount`,
   `totalBytes`, `precompressed`, and `durationMs` for CI verification and
   release evidence.

### §5 Serving — S3 + Ingress and scratch SPA runtime

- Static bundles published to **`hanzoai/s3`** MUST be served by
  **`hanzoai/ingress`** and its static plugin
  ([HIP-0068](./hip-0068-ingress-standard.md),
  [HIP-0520](./hip-0520-serving-topology.md)).
- Containerized SPAs MUST use the scratch **`ghcr.io/hanzoai/spa`** runtime
  behind `hanzoai/ingress`. Third-party static web servers (`nginx`, `caddy`)
  and per-site Node.js static servers MUST NOT be deployed.
- **Caching and security headers.** Hashed assets under `assets/` receive
  `Cache-Control: public, max-age=31536000, immutable`; `index.html`, `404.html`,
  and `config.json` receive `no-cache`. Security headers (`Strict-Transport-Security`,
  `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy`,
  and `X-Frame-Options` unless `ALLOW_FRAMING=true`) are enabled by default.
- **Runtime configuration (`/config.json`).** At startup, `spa serve` templates
  `SPA_*` environment variables into `/public/config.json` (camelCase keys with
  schema `"v": 1`) so one immutable bundle runs across local, testnet, staging,
  and production without rebuilding. Server-side secrets (e.g.
  `PROTECT_CLIENT_SECRET`, `PROTECT_COOKIE_SECRET`) MUST NOT use the `SPA_`
  prefix, and `spa` refuses to write any `SPA_*` key containing `SECRET`,
  `PASSWORD`, or `PRIVATE`.
- **Per-host overlays and multi-app routing.** `spa serve` supports per-host
  shell overlays at `/public/_host/<hostname>/` (unreachable directly via
  `/_host/*`, which returns `404`) and `MULTI_APP=true` hostname-prefix routing.
- **Optional IAM gate and ingress analytics cooperation.** `SPA_PROTECT=iam`
  enables a fail-closed Hanzo IAM OIDC Authorization-Code + PKCE gate over any
  static site. When `hanzoai/ingress` stamps `X-Hanzo-Analytics-Ingress: 1`,
  `spa` skips duplicate server-side initial pageviews and records only client
  history route transitions at `/_/beacon`.
- **API error preservation.** Unknown `/v1/*` paths MUST reach the API layer and
  return structured JSON errors (per [HIP-0119](./hip-0119-hanzo-service-conventions.md)
  and [HIP-0128](./hip-0128-resource-surface-standard.md)), never a `200
  text/html` SPA fallback.

### §6 Platform-tooling exceptions

Standardizing web delivery on `hanzoai/spa` eliminates bundler fragmentation
without disabling native platform capabilities. The following exceptions are
explicitly permitted:

1. **Native mobile compilers.** iOS and Android native targets (such as
   `app/mobile`, `bot/mobile`, and `dev/mobile`) remain built with native mobile
   toolchains (Expo, React Native Metro, Xcode, and Android Gradle). Shared
   application code MUST still use `@hanzo/gui` and `@hanzo/ui` with `.native.*`
   / `.web.*` platform resolution so the web target compiles via `hanzoai/spa`
   without duplicating UI code.
2. **Native desktop shells and compiled Rust/WASM engines.** Native desktop
   packaging (Cargo/Tauri) and compiled Rust/C++ WebAssembly engines
   (`cargo`/`wasm-pack` per [HIP-1414](./hip-1414-hanzo-os-runtime.md)) remain
   authorized for their native targets. Their embedded webviews MUST compile
   their browser bundles with `hanzoai/spa`.
3. **Explicitly justified third-party tooling.** Domain-specialized compilers
   (e.g., IDE extension hosts, CAD/shader pipelines, or transitional legacy
   frameworks during an active migration window) MAY be retained temporarily
   ONLY when explicitly documented in the repository's `LLM.md` with either a
   tracked migration issue or an approved permanent platform rationale.

### §7 One uniform shape across Hanzo, Lux, and Zoo

`hanzo-apps`, `lux-apps`, and `zoo-apps` share this exact specification. Only
values differ — the org segment (`<org>-apps`), brand domain, theme package
(`@hanzo/ui`, `@luxfi/ui`, `@zooai/ui`), and runtime `SPA_*` host variables.
LPs and ZIPs adopt HIP-0115 by reference and MUST NOT restate or fork it.

### §8 Public Architecture Matrix

All ten subsystems of the public Hanzo delivery and execution stack compose
through explicit, non-overlapping boundaries:

| # | Subsystem | Public repository | Governing HIP(s) | Responsibility |
|---:|---|---|---|---|
| 1 | **SPA** | `hanzoai/spa` | HIP-0115 | Native Go frontend compiler (`spa build`), incremental SSE HMR dev server (`spa dev`), and scratch static SPA runtime (`spa serve`) |
| 2 | **GUI/UI** | `hanzoai/gui`, `hanzoai/ui` | [HIP-0504](./hip-0504-unified-design-system.md) | Cross-platform UI substrate (`@hanzo/gui`), component library (`@hanzo/ui`), semantic tokens (`@hanzo/design`), `Zen Mono` (`@hanzo/font`), and brand themes |
| 3 | **zip** | `zap-proto/zip` | [HIP-0122](./hip-0122-zip-zap-native-application-server.md), [HIP-0106](./hip-0106-hanzo-plugin-contract.md) | Typed Go application server core, router, OpenAPI/MCP/CLI projection, tenant guard, and opt-in language adaptors |
| 4 | **ZAP** | `zap-proto/zap` | [HIP-0114](./hip-0114-zap-inter-vm-cognitive-transport.md) | Typed binary inter-process and cognitive call transport over Unix sockets and edge bridges |
| 5 | **Ingress** | `hanzoai/ingress` | [HIP-0068](./hip-0068-ingress-standard.md), [HIP-0520](./hip-0520-serving-topology.md) | Edge TLS termination, host/path routing, S3 static serving plugin, and first-party analytics header cooperation |
| 6 | **Cloud** | `hanzoai/cloud` | [HIP-0106](./hip-0106-hanzo-plugin-contract.md), [HIP-0117](./hip-0117-cloud-in-a-box.md), [HIP-0119](./hip-0119-hanzo-service-conventions.md) | Reference plugin host serving canonical `/v1/<svc>` APIs with unified IAM, KMS, billing, and plugin lifecycle |
| 7 | **hanzod** | `hanzoai/node` | [HIP-1325](./hip-1325-node-your-machines-on-a-socket.md), [HIP-0119](./hip-0119-hanzo-service-conventions.md) | Local machine daemon exposing the identical `/v1/<svc>` contract locally and offline for desktop, CLI, and `spa dev` |
| 8 | **Factory** | `hanzoai/build` (`/v1/build`) | [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md), [HIP-0036](./hip-0036-ci-cd-build-system-standard.md) | Remote BuildKit/OCI image and frontend artifact build plane emitting digest-pinned releases, SBOMs, and provenance |
| 9 | **Universe** | `hanzoai/universe` | [HIP-0400](./hip-0400-service-crd.md) | Declarative cluster state pinning immutable OCI digests and operator Custom Resources (`Service`, `Ingress`, `LLM`) |
| 10 | **HA** | `hanzoai/ha` | [HIP-0125](./hip-0125-consensus-plugin-placement-platform.md) | Quasar consensus-backed leader election, writer fencing, and placement preferences for stateful services |

End-to-end delivery flow:

```text
Developer (hanzo dev --serve / spa dev)
   │  @hanzo/gui + @hanzo/ui + Zen Mono  ──►  local /v1/<svc> (hanzod or api.hanzo.ai)
   ▼
Build (spa build / hanzo build / Factory POST /v1/build)
   │  deterministic dist/ + .gz/.br + build-manifest.json + SBOM
   ▼
Immutable Artifact (hanzoai/s3 or ghcr.io/hanzoai/spa:sha-<short>@sha256:<digest>)
   │  pinned in hanzoai/universe (operator CRs)
   ▼
Edge & Runtime (hanzoai/ingress ──► static plugin or scratch spa ──► Browser)
   │  Browser calls /v1/<svc> ──► hanzoai/cloud (zip + ZAP + hanzoai/ha)
```

### §9 Standalone Developer Tutorial

Any independent developer can build, run, and ship a `@hanzo/gui` + `@hanzo/ui`
+ `Zen Mono` web application with `hanzoai/spa` and `hanzoai/cli` using only
public repositories and zero private production infrastructure.

#### §9.1 Prerequisites

- Node.js 22+ and `pnpm` (or `npm`) solely for installing npm dependencies from
  the public registry.
- `spa` installed either from source (`go install github.com/hanzoai/spa@latest`
  or `git clone https://github.com/hanzoai/spa && go build -o spa .`) or via
  `hanzoai/cli` (`npm i -g hanzo`, which exposes `hanzo build` and
  `hanzo dev --serve`).
- No private registry credentials, cluster access, KMS account, or external
  build service is required.

#### §9.2 Scaffold a `@hanzo/gui` + `Zen Mono` application

Create a minimal project directory:

```bash
mkdir my-hanzo-app && cd my-hanzo-app
```

Create `package.json`:

```json
{
  "name": "my-hanzo-app",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "spa dev -port 3000 -root . -entry src/main.tsx -api https://api.hanzo.ai",
    "build": "spa build -root . -entry src/main.tsx -out dist -title \"My Hanzo App\"",
    "serve": "spa serve -port 3000 -root dist"
  },
  "dependencies": {
    "@hanzo/font": "latest",
    "@hanzo/gui": "latest",
    "@hanzo/ui": "latest",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  },
  "devDependencies": {
    "@types/react": "^19.0.0",
    "@types/react-dom": "^19.0.0",
    "typescript": "^5.7.0"
  }
}
```

Install public packages:

```bash
pnpm install
```

Create `src/app.css`:

```css
:root {
  color-scheme: dark;
  font-family: "Zen Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  background: #09090b;
  color: #fafafa;
}

body {
  margin: 0;
  min-height: 100vh;
}
```

Create `src/main.tsx`:

```tsx
import "@hanzo/font/css";
import "./app.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

function App() {
  return (
    <main style={{ maxWidth: 720, margin: "4rem auto", padding: "0 1.5rem" }}>
      <h1>My Hanzo App</h1>
      <p>Compiled natively with hanzoai/spa and rendered with Zen Mono.</p>
    </main>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>
);
```

#### §9.3 Local development with live SSE HMR

Start the native Go dev server (either via `spa` directly or via `hanzoai/cli`):

```bash
# Direct spa binary
pnpm dev

# Or via Hanzo CLI
hanzo dev --serve --port 3000
```

Open `http://127.0.0.1:3000`. Editing `src/main.tsx` or `src/app.css` triggers an
incremental rebuild and live browser reload over SSE `/__gui_hmr`. Requests to
`/v1/*` proxy to `-api` (point `-api http://127.0.0.1:8080` at a local `hanzod`
instance for 100% offline development).

#### §9.4 Deterministic production build

Run a production build (works completely offline once dependencies are
installed):

```bash
# Direct spa binary
pnpm build

# Or via Hanzo CLI
hanzo build --root . --entry src/main.tsx --out dist --title "My Hanzo App"
```

Verify the emitted artifacts:

```bash
ls -la dist dist/assets
cat dist/build-manifest.json
```

Expected outputs:
- `dist/index.html` and `dist/404.html` referencing hashed `assets/main-<hash>.js` and CSS bundles
- `dist/config.json` (uncompressed placeholder, schema `"v": 1`)
- `dist/build-manifest.json` (deterministic asset and byte inventory)
- `.gz` and `.br` precompressed sidecars beside JS, CSS, HTML, and SVG assets

#### §9.5 Serve locally or package as a digest-pinned OCI container

Serve the production bundle locally with runtime environment templating:

```bash
SPA_ENV=local SPA_API_HOST=http://127.0.0.1:8080 pnpm serve
curl -s http://127.0.0.1:3000/health
curl -s http://127.0.0.1:3000/config.json
```

Package as a minimal scratch production container with a pinned multi-arch OCI
index digest (replace `<short>` and `<digest>` with the verified release digest
from `ghcr.io/hanzoai/spa`):

```dockerfile
ARG SPA_IMAGE=ghcr.io/hanzoai/spa:sha-<short>@sha256:<digest>

FROM node:22-alpine AS deps
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN corepack enable && pnpm install --frozen-lockfile

FROM ${SPA_IMAGE} AS spa-bin

FROM deps AS build
COPY --from=spa-bin /spa /usr/local/bin/spa
COPY . .
RUN spa build -root . -entry src/main.tsx -out dist -title "My Hanzo App"

FROM ${SPA_IMAGE}
COPY --from=build /app/dist /public
```

### §10 Forbidden

- A standalone site implemented in more than one repository or living in the
  backend service org.
- A frontend that vendors or forks `@hanzo/gui`, `@hanzo/ui`, or `@hanzo/design`
  instead of consuming published packages.
- Unapproved web bundler proliferation outside the documented §6 exceptions.
- Floating tags (`:latest`, `:main`) on `ghcr.io/hanzoai/spa` in production
  Dockerfiles, CI workflows, or Universe manifests.
- Third-party static web servers (`nginx`, `caddy`) or per-site Node.js static
  servers in production.
- Bespoke deploy pipelines or a second PaaS outside Hanzo Factory / Hanzo CI/CD.
- Placing secrets in `SPA_*` environment variables (which template into public
  `/config.json`).
- SPA HTML fallback swallowing unknown `/v1/*` API paths instead of returning
  structured API errors.

## Conformance checklist

1. Standalone sites live in one repository in `<org>-apps`; application
   frontends live in their single owning repository with zero duplicates.
2. UI consumes `@hanzo/ui` (or brand overlay `@luxfi/ui` / `@zooai/ui`) over
   `@hanzo/gui` + `@hanzo/design` and `Zen Mono` (`@hanzo/font/css`).
3. Web compilation uses `hanzoai/spa` (`spa build` / `hanzo build`) and
   `spa dev` / `hanzo dev --serve` (unless covered by a documented §6 exception).
4. Production builds emit `build-manifest.json`, hashed assets, `.gz`/`.br`
   sidecars (excluding `config.json`), and succeed offline.
5. All production `ghcr.io/hanzoai/spa` references pin immutable multi-arch OCI
   index digests (`sha-<short>@sha256:<digest>`) with SBOM and provenance.
6. Static bundles serve from `hanzoai/s3` + `hanzoai/ingress` or scratch
   `ghcr.io/hanzoai/spa`; `/v1/*` API routes return structured errors, never
   HTML fallback.
7. Nothing from §10 is present.

## Security Considerations

- **Supply-chain integrity.** Pinning `ghcr.io/hanzoai/spa` by multi-arch OCI
  index digest plus SBOM ([HIP-0074](./hip-0074-software-bill-of-materials-standard.md))
  and signed build provenance prevents silent tag substitution in CI and
  production clusters.
- **Public config vs. server secrets.** `/config.json` is publicly served to
  browsers; secrets MUST NOT use the `SPA_` prefix, and `spa` enforces a
  defense-in-depth block on `SPA_*` keys containing `SECRET`, `PASSWORD`, or
  `PRIVATE`.
- **Fail-closed IAM protection.** When `SPA_PROTECT=iam` is enabled, `spa`
  withholds all HTML and asset bytes until Hanzo IAM OIDC Authorization-Code +
  PKCE authentication succeeds against an explicit allowlist.
- **Minimal runtime attack surface.** Serving static assets from a scratch
  `CGO_ENABLED=0` binary eliminates Node.js runtime vulnerabilities, shell
  binaries, and package managers from production pods.

## References

- [HIP-0036 — CI/CD Build System Standard](./hip-0036-ci-cd-build-system-standard.md)
- [HIP-0041 — CLI Standard](./hip-0041-cli-standard.md)
- [HIP-0068 — Ingress Standard](./hip-0068-ingress-standard.md)
- [HIP-0074 — Software Bill of Materials Standard](./hip-0074-software-bill-of-materials-standard.md)
- [HIP-0106 — The Hanzo Plugin Contract](./hip-0106-hanzo-plugin-contract.md)
- [HIP-0114 — ZAP Inter-VM Cognitive Transport](./hip-0114-zap-inter-vm-cognitive-transport.md)
- [HIP-0117 — Cloud-in-a-Box](./hip-0117-cloud-in-a-box.md)
- [HIP-0119 — Hanzo Service Conventions](./hip-0119-hanzo-service-conventions.md)
- [HIP-0122 — zip: ZAP-Native Application Server](./hip-0122-zip-zap-native-application-server.md)
- [HIP-0125 — Consensus Plugin Placement Platform](./hip-0125-consensus-plugin-placement-platform.md)
- [HIP-0128 — Resource Surface Standard](./hip-0128-resource-surface-standard.md)
- [HIP-0400 — Service CRD](./hip-0400-service-crd.md)
- [HIP-0504 — Unified Cross-Platform Design System](./hip-0504-unified-design-system.md)
- [HIP-0520 — Serving Topology](./hip-0520-serving-topology.md)
- [HIP-1325 — Node: Your Machines on a Socket](./hip-1325-node-your-machines-on-a-socket.md)
- [HIP-1400 — Hanzo OS Conformance & Specification Manifest](./hip-1400-os-conformance-and-specification-manifest.md)
- [HIP-1414 — Hanzo OS — Reproducible Native and Web Runtime](./hip-1414-hanzo-os-runtime.md)
- [HIP-1418 — Hanzo AI — Application Catalog and Launch Contract](./hip-1418-hanzo-ai-application-catalog.md)
- [HIP-1472 — Decentralized Intelligence Factory and PoUI](./hip-1472-decentralized-intelligence-factory-and-poui.md)

## Copyright

Copyright and related rights waived via [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
