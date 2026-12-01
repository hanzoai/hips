---
hip: 1418
title: Hanzo AI — Application Catalog and Launch Contract
author: Hanzo AI
type: Standards Track
category: Application
status: Draft
created: 2026-11-28
requires: HIP-0139, HIP-0106, HIP-0026
---

# HIP-1418: Hanzo AI — Application Catalog and Launch Contract

## Abstract

Hanzo AI is the customer-facing brand for one adaptive application environment. Hanzo OS is the runtime (HIP-1414), not a competing product. Personal and Business are scoped workspace profiles; Cloud is infrastructure. This proposal defines the launch catalog and evidence contract, not an implementation claim.

## Motivation

A numbered, stable catalog prevents duplicate concepts, incompatible application runtimes, and misleading availability claims. One canonical HIP owns each app; a shared engine never creates a second authority.

## Specification

### 1. Catalog

Exactly 97 initial applications in eleven suites (ten of nine; Business Operations of seven, after the 2026-11-30 retirement of #78 and #80 — see the retirement note below the table). IDs remain stable; application source foundations may change without changing the ID. Each entry carries a canonical slug route `/<id>`, public product address `https://hanzo.ai/products/<id>` (legacy `https://hanzo.ai/<id>` redirects or aliases during migration), application launch address `https://hanzo.app/<id>`, tier (`free` or `founders`), status (`live` or `beta`), and release verification metadata in `app-catalog.json` at the repository root. Only applications backed by verified live routes on `hanzo.app` or `hanzo.team` are marked `live` (currently 10 live: `chat`, `bot`, `studio`, `design`, `dev`, `terminal`, `flow`, `team`, `research`, `science`); the remaining 87 entries are marked `beta` and enrolled in the controlled `/beta` progressive unlock program.

| # | App | Canonical HIP | Source foundation | License evidence |
|---:|---|---|---|---|
| 1 | Hanzo Chat | [HIP-1419](./hip-1419-hanzo-chat.md) | hanzoai/chat; hanzoai/engine | MIT; MIT |
| 2 | Hanzo Bot | [HIP-1107](./hip-1107-bot-runs-on-a-surface.md) | hanzoai/bot | Apache-2.0 |
| 3 | Hanzo Agents | [HIP-1210](./hip-1210-agents-define-run-keep.md) | hanzoai/gen | MIT |
| 4 | Hanzo Models | [HIP-1211](./hip-1211-ai-the-model-api.md) | hanzoai/engine; huggingface/candle | MIT; Apache-2.0 |
| 5 | Hanzo Memory | [HIP-0526](./hip-0526-semantic-memory.md) | hanzoai/semantic; loro-dev/loro | MIT; MIT |
| 6 | Hanzo Search | [HIP-1147](./hip-1147-search-hybrid-retrieval.md) | quickwit-oss/tantivy | MIT |
| 7 | Hanzo Knowledge | [HIP-1260](./hip-1260-knowledge.md) | loro-dev/loro; hanzoai/base | MIT; MIT |
| 8 | Hanzo Voice | [HIP-1420](./hip-1420-hanzo-voice.md) | hanzoai/engine; RustAudio/cpal | MIT; Apache-2.0 |
| 9 | Hanzo Translate | [HIP-0516](./hip-0516-translate.md) | hanzoai/engine; google/madlad400-3b-mt | MIT; Apache-2.0 |
| 10 | Hanzo Docs | [HIP-1421](./hip-1421-hanzo-docs.md) | openooxml/betteroffice | Apache-2.0 |
| 11 | Hanzo Sheets | [HIP-1422](./hip-1422-hanzo-sheets.md) | openooxml/betteroffice; ironcalc/IronCalc | Apache-2.0 |
| 12 | Hanzo Slides | [HIP-1423](./hip-1423-hanzo-slides.md) | openooxml/betteroffice | Apache-2.0 |
| 13 | Hanzo PDF | [HIP-1424](./hip-1424-hanzo-pdf.md) | storytold/pdfcraft; LaurenzV/hayro | Apache-2.0 |
| 14 | Hanzo Notes | [HIP-1425](./hip-1425-hanzo-notes.md) | loro-dev/loro | MIT |
| 15 | Hanzo Whiteboard | [HIP-1426](./hip-1426-hanzo-whiteboard.md) | GraphiteEditor/Graphite; linebender/vello | Apache-2.0 |
| 16 | Hanzo Forms | [HIP-1427](./hip-1427-hanzo-forms.md) | hanzoai/app; hanzoai/ui | Apache-2.0; MIT |
| 17 | Hanzo Publish | [HIP-1428](./hip-1428-hanzo-publish.md) | typst/typst; storytold/designcraft | Apache-2.0 |
| 18 | Hanzo Reader | [HIP-1429](./hip-1429-hanzo-reader.md) | LaurenzV/hayro; storytold/pdfcraft | Apache-2.0 |
| 19 | Hanzo Mail | [HIP-1430](./hip-1430-hanzo-mail.md) | hanzoai/mail | MIT |
| 20 | Hanzo Calendar | [HIP-1431](./hip-1431-hanzo-calendar.md) | hanzoai/calendar | MIT |
| 21 | Hanzo Contacts | [HIP-1432](./hip-1432-hanzo-contacts.md) | hanzoai/base; hanzoai/ui | MIT; MIT |
| 22 | Hanzo Tasks | [HIP-1160](./hip-1160-todo-work-item-board.md) | hanzoai/tasks; hanzoai/base | MIT; MIT |
| 23 | Hanzo Drive | [HIP-1337](./hip-1337-space-workspaces-drives-and-files.md) | hanzoai/vfs; hanzoai/s3 | Apache-2.0; Apache-2.0 |
| 24 | Hanzo Browser | [HIP-1417](./hip-1417-hanzo-browser.md) | hanzoai/app; bytecodealliance/wasmtime | Apache-2.0; Apache-2.0 |
| 25 | Hanzo Passwords | [HIP-1433](./hip-1433-hanzo-passwords.md) | hanzoai/kms; hanzoai/app | MIT; Apache-2.0 |
| 26 | Hanzo Journal | [HIP-1434](./hip-1434-hanzo-journal.md) | loro-dev/loro | MIT |
| 27 | Hanzo Budget | [HIP-1435](./hip-1435-hanzo-budget.md) | ironcalc/IronCalc; pola-rs/polars | Apache-2.0; MIT |
| 28 | Hanzo Studio | [HIP-0506](./hip-0506-hanzo-studio-agentic-creative-runtime.md) | hanzoai/flow; storytold/designcraft | MIT; Apache-2.0 |
| 29 | Hanzo Design | [HIP-1416](./hip-1416-hanzo-design.md) | storytold/designcraft; GraphiteEditor/Graphite | Apache-2.0 |
| 30 | Hanzo Image | [HIP-1407](./hip-1407-hanzo-image.md) | storytold/photocraft | Apache-2.0 |
| 31 | Hanzo Photo | [HIP-1436](./hip-1436-hanzo-photo.md) | storytold/lightcraft | Apache-2.0 |
| 32 | Hanzo Vector | [HIP-1437](./hip-1437-hanzo-vector.md) | storytold/vectorcraft; GraphiteEditor/Graphite | Apache-2.0 |
| 33 | Hanzo Draw | [HIP-1438](./hip-1438-hanzo-draw.md) | linebender/vello; image-rs/image | Apache-2.0 |
| 34 | Hanzo Brand | [HIP-1439](./hip-1439-hanzo-brand.md) | storytold/designcraft; storytold/vectorcraft | Apache-2.0 |
| 35 | Hanzo Fonts | [HIP-1440](./hip-1440-hanzo-fonts.md) | harfbuzz/ttf-parser; linebender/kurbo | Apache-2.0 |
| 36 | Hanzo Assets | [HIP-1441](./hip-1441-hanzo-assets.md) | hanzoai/s3; quickwit-oss/tantivy | Apache-2.0; MIT |
| 37 | Hanzo Film | [HIP-1408](./hip-1408-hanzo-film.md) | storytold/filmcraft | Apache-2.0 |
| 38 | Hanzo Effects | [HIP-1409](./hip-1409-hanzo-effects.md) | storytold/effectcraft | Apache-2.0 |
| 39 | Hanzo Clips | [HIP-1410](./hip-1410-hanzo-clips.md) | 1mrnewton/cutlass | Apache-2.0 |
| 40 | Hanzo Sound | [HIP-1411](./hip-1411-hanzo-sound.md) | storytold/soundcraft | Apache-2.0 |
| 41 | Hanzo DJ | [HIP-1412](./hip-1412-hanzo-dj.md) | storytold/soundcraft; RustAudio/cpal | Apache-2.0 |
| 42 | Hanzo Animate | [HIP-1442](./hip-1442-hanzo-animate.md) | storytold/effectcraft; bevyengine/bevy | Apache-2.0 |
| 43 | Hanzo Podcast | [HIP-1443](./hip-1443-hanzo-podcast.md) | storytold/soundcraft; storytold/filmcraft | Apache-2.0 |
| 44 | Hanzo Stream | [HIP-1444](./hip-1444-hanzo-stream.md) | storytold/filmcraft; storytold/soundcraft; gfx-rs/wgpu | Apache-2.0 |
| 45 | Hanzo Transcribe | [HIP-1445](./hip-1445-hanzo-transcribe.md) | hanzoai/engine; huggingface/candle; openai/whisper-large-v3 | MIT; Apache-2.0; Apache-2.0 |
| 46 | Hanzo Dev | [HIP-1330](./hip-1330-dev-the-agent-loop.md) | hanzoai/dev | MIT |
| 47 | Hanzo Editor | [HIP-1446](./hip-1446-hanzo-editor.md) | lapce/lapce | Apache-2.0 |
| 48 | Hanzo Terminal | [HIP-1447](./hip-1447-hanzo-terminal.md) | alacritty/alacritty; nushell/nushell | Apache-2.0; MIT |
| 49 | Hanzo Git | [HIP-1232](./hip-1232-git-repository-hosting.md) | GitoxideLabs/gitoxide; hanzoai/git | Apache-2.0; MIT |
| 50 | Hanzo API | [HIP-1448](./hip-1448-hanzo-api.md) | hanzoai/app | Apache-2.0 |
| 51 | Hanzo Database | [HIP-1449](./hip-1449-hanzo-database.md) | apache/datafusion; hanzoai/base | Apache-2.0; MIT |
| 52 | Hanzo Notebook | [HIP-1450](./hip-1450-hanzo-notebook.md) | pola-rs/polars; apache/arrow-rs | MIT; Apache-2.0 |
| 53 | Hanzo Deploy | [HIP-1122](./hip-1122-deploy-gitops-plane.md) | hanzoai/visor; kubernetes/client-go | Apache-2.0; Apache-2.0 |
| 54 | Hanzo Cloud | [HIP-1230](./hip-1230-platform-the-container-plane.md) | hanzoai/cloud | Apache-2.0 |
| 55 | Hanzo Flow | [HIP-1064](./hip-1064-flow-the-canvas-plane.md) | hanzoai/flow | MIT |
| 56 | Hanzo Auto | [HIP-1063](./hip-1063-auto-flows-that-run-themselves.md) | hanzoai/auto; hanzoai/tasks | MIT; MIT |
| 57 | Hanzo Jobs | [HIP-1062](./hip-1062-tasks-the-durable-run.md) | hanzoai/tasks | MIT |
| 58 | Hanzo Integrations | [HIP-1250](./hip-1250-integrations-the-connection-registry.md) | hanzoai/integrations | Apache-2.0 |
| 59 | Hanzo Mods | [HIP-0528](./hip-0528-mods-the-app-sdk.md) | hanzoai/app; bytecodealliance/wasmtime | Apache-2.0 |
| 60 | Hanzo Builder | [HIP-1451](./hip-1451-hanzo-builder.md) | hanzoai/dev; hanzoai/gui | MIT |
| 61 | Hanzo Monitor | [HIP-1240](./hip-1240-o11y-the-observability-plane.md) | hanzoai/o11y; hanzoai/visor | MIT; Apache-2.0 |
| 62 | Hanzo Approvals | [HIP-1452](./hip-1452-hanzo-approvals.md) | hanzoai/tasks; hanzoai/engine | MIT; MIT |
| 63 | Hanzo Scheduler | [HIP-1453](./hip-1453-hanzo-scheduler.md) | hanzoai/tasks; hanzoai/calendar | MIT |
| 64 | Hanzo CRM | [HIP-1120](./hip-1120-crm-sales-pipeline.md) | hanzoai/base; hanzoai/tasks | MIT; MIT |
| 65 | Hanzo Commerce | [HIP-1220](./hip-1220-commerce-the-merchant-half.md) | hanzoai/commerce | MIT |
| 66 | Hanzo POS | [HIP-1454](./hip-1454-hanzo-pos.md) | hanzoai/commerce; hanzoai/app | MIT; Apache-2.0 |
| 67 | Hanzo Marketing | [HIP-1136](./hip-1136-marketing-lifecycle-email.md) | hanzoai/tasks; hanzoai/flow | MIT; MIT |
| 68 | Hanzo Campaigns | [HIP-1110](./hip-1110-campaign.md) | hanzoai/flow; hanzoai/tasks | MIT |
| 69 | Hanzo Social | [HIP-1153](./hip-1153-social-transport-publishing.md) | hanzoai/integrations; hanzoai/tasks | Apache-2.0; MIT |
| 70 | Hanzo Support | [HIP-1131](./hip-1131-help-support-desk.md) | hanzoai/bot; hanzoai/team | Apache-2.0 |
| 71 | Hanzo Booking | [HIP-1455](./hip-1455-hanzo-booking.md) | hanzoai/calendar; hanzoai/commerce | MIT; MIT |
| 72 | Hanzo Sales | [HIP-1456](./hip-1456-hanzo-sales.md) | hanzoai/bot; hanzoai/base | Apache-2.0; MIT |
| 73 | Hanzo Team | [HIP-1048](./hip-1048-team.md) | hanzoai/team | Apache-2.0 |
| 74 | Hanzo Projects | [HIP-1457](./hip-1457-hanzo-projects.md) | hanzoai/tasks; hanzoai/base | MIT; MIT |
| 75 | Hanzo HR | [HIP-1458](./hip-1458-hanzo-hr.md) | hanzoai/base; hanzoai/app | MIT; Apache-2.0 |
| 76 | Hanzo Recruit | [HIP-1459](./hip-1459-hanzo-recruit.md) | hanzoai/base; hanzoai/flow | MIT; MIT |
| 77 | Hanzo Legal | [HIP-1135](./hip-1135-legal-documents.md) | typst/typst; openooxml/betteroffice | Apache-2.0 |
| 79 | Hanzo Company | [HIP-1312](./hip-1312-company-the-formation-machine.md) | hanzoai/tasks; hanzoai/base | MIT; MIT |
| 81 | Hanzo Fundraise | [HIP-1460](./hip-1460-hanzo-fundraise.md) | hanzoai/app; hanzoai/ledger; hanzoai/s3 | Apache-2.0; MIT; Apache-2.0 |
| 82 | Hanzo Accounting | [HIP-1001](./hip-1001-ledger-double-entry-ledger.md) | pola-rs/polars; hanzoai/ledger | MIT; MIT |
| 83 | Hanzo Finance | [HIP-1461](./hip-1461-hanzo-finance.md) | ironcalc/IronCalc; pola-rs/polars | Apache-2.0; MIT |
| 84 | Hanzo Billing | [HIP-1462](./hip-1462-hanzo-billing.md) | hanzoai/commerce; hanzoai/tasks | MIT; MIT |
| 85 | Hanzo Payments | [HIP-0018](./hip-0018-payment-processing-standard.md) | hanzoai/commerce | MIT |
| 86 | Hanzo Treasury | [HIP-1221](./hip-1221-treasury-the-reserve-fund.md) | hanzoai/app; hanzoai/ledger | Apache-2.0; MIT |
| 87 | Hanzo Insights | [HIP-1405](./hip-1405-unified-global-analytics.md) | hanzoai/o11y; apache/datafusion | MIT; Apache-2.0 |
| 88 | Hanzo ERP | [HIP-1463](./hip-1463-hanzo-erp.md) | hanzoai/base; hanzoai/commerce; hanzoai/tasks | MIT; MIT; MIT |
| 89 | Hanzo Supply | [HIP-1464](./hip-1464-hanzo-supply.md) | hanzoai/commerce; pola-rs/polars | MIT; MIT |
| 90 | Hanzo Data | [HIP-1465](./hip-1465-hanzo-data.md) | pola-rs/polars; apache/datafusion; apache/arrow-rs | MIT; Apache-2.0 |
| 91 | Hanzo Research | [HIP-1334](./hip-1334-research-unified-runtime.md) | hanzoai/research; hanzoai/gen | MIT; MIT |
| 92 | Hanzo Science | [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) | hanzoai/eval; hanzoai/visor | MIT; Apache-2.0 |
| 93 | Hanzo Train | [HIP-1333](./hip-1333-train-one-endpoint-for-training.md) | hanzoai/ml; huggingface/candle | MIT; Apache-2.0 |
| 94 | Hanzo Eval | [HIP-0129](./hip-0129-eval-the-judgment-plane.md) | hanzoai/eval | MIT |
| 95 | Hanzo 3D | [HIP-1466](./hip-1466-hanzo-3d.md) | bevyengine/bevy; gfx-rs/wgpu | Apache-2.0 |
| 96 | Hanzo CAD | [HIP-1467](./hip-1467-hanzo-cad.md) | ricosjp/truck | Apache-2.0 |
| 97 | Hanzo Games | [HIP-1468](./hip-1468-hanzo-games.md) | bevyengine/bevy; dimforge/rapier | Apache-2.0 |
| 98 | Hanzo Simulate | [HIP-1469](./hip-1469-hanzo-simulate.md) | dimforge/rapier; bevyengine/bevy | Apache-2.0 |
| 99 | Hanzo Maps | [HIP-1470](./hip-1470-hanzo-maps.md) | maplibre/maplibre-rs | Apache-2.0 |

**Retired numbers (2026-11-30):** #78 Hanzo Sign (HIP-1125) and #80 Hanzo CapTable (HIP-1111) were removed from the catalog. Their foundations `hanzoai/esign-v2` and `hanzoai/captable-v1` are AGPL-3.0 and were quarantined (renamed, made private, archived 2026-11-30) under §3. Replacements forked: `hanzoai/opensign` (MIT, upstream `Rafail-Vasilakis/opensign`) and `hanzoai/opencap` (Apache-2.0, upstream `Open-Cap-Stack/opencap`); each needs its fitness review before any build. Retired numbers are never reused.

#### 1.1 Canonical application ownership

`app-catalog.json.ownership` is the machine-readable authority for mapping upstream ecosystems onto Hanzo products. Tasks is the sole durable execution plane. Flow owns workflow composition and automation. Bot is the application; agents are runtime primitives. Library replaces Assets. CRM incorporates Sales and Fundraise. Commerce includes ecommerce, POS and billing. HR incorporates recruitment. eSign replaces Sign while preserving compatibility.

| Legacy concept | Canonical application | Treatment |
|---|---|---|
| Agents | Bot | Runtime primitive, not a second application |
| Jobs | Tasks | Durable execution plane |
| Auto | Flow | Workflow composition and automation |
| Scheduler | Flow | Scheduled workflow composition |
| Assets | Library | Canonical rename |
| Sign | eSign | Canonical rename with compatibility |
| POS | Commerce | Capability |
| ecommerce | Commerce | Capability |
| Billing | Commerce | Capability |
| Campaigns | Marketing | Product consolidation |
| Recruit | HR | Product consolidation |
| Sales | CRM | Product consolidation |
| Fundraise | CRM | Product consolidation |

This mapping overlay does not renumber or reroute catalog entries. The initial 99 entries were reduced to 97 by the separately reviewed 2026-11-30 removal of #78 and #80 (see the retirement note in §1); no other removal is authorized by this HIP alone. Legacy IDs and routes remain compatibility surfaces until a separately reviewed catalog migration. New upstream mappings, campaigns, and product projections MUST use canonical IDs and MUST NOT duplicate a canonical owner. `library` and `esign` identify canonical product concepts; their use in an ecosystem mapping is not an availability claim.

### 2. Shared contracts

Every app MUST use HIP-0528 manifests, HIP-0504 components and HIP-1415 declarative UI, [HIP-0115](./hip-0115-hanzo-frontend-delivery.md) (`hanzoai/spa`) native frontend compilation and digest-pinned static delivery for web and desktop-webview surfaces, HIP-1337 workspace/files, HIP-0118 tenant isolation, HIP-0300 typed MCP, HIP-1064 Flow and HIP-1062 durable workflow execution where applicable. Browser execution MUST prefer portable native WASM with WebGPU capability detection; native-only features MUST be labeled and optionally delegated to authorized execution. No mandatory VM for direct web apps. Apps MUST reuse canonical backend records, enforce authorization on commands, preserve import/export and support versioned modifications and rollback. Personal and organization data MUST be isolated on scope changes. The app shell is not a second operating system distribution.

### 3. Release and license gates

A catalog entry MUST NOT be marked available without a real launch target, executable artifact digest, supported target matrix, versioned command schema, reproducible acceptance tests, access-control tests, license/SBOM review under HIP-0074 and HIP-0137, and user-facing documentation. Beta and preview require functioning scoped experiences and documented limitations; planned means not yet usable. A private source or unrecognized license is not permissive OSS. AGPL foundations are NOT admitted to this catalog: a source, service or transitive dependency under AGPL-3.0 or any AGPL variant disqualifies an entry until it is independently replaced under Apache-2.0 or MIT. Every admitted foundation MUST be Apache-2.0 or MIT; retain attribution and review transitive dependencies, codecs, models and assets. Independently implement restricted integrations or obtain legal approval; do not imply relicensing. Source mappings are candidate foundations, not dependency locks. Catalog license evidence uses only the exact tokens `Apache-2.0` and `MIT`, one per source in the same order; qualifiers such as "review", "internal" or "model review" are findings, and a named non-Apache/MIT license is an error.

### 4. Founders launch and progressive beta unlock

Founders Edition (`status: active`): USD 99 one-time for a named user's perpetual first-party application software access, personal and commercial use, updates and future first-party applications as released. Hosted inference, GPUs, storage, third-party fees and additional organization seats are separately priced. HIP-1202 owns entitlement projection, HIP-1222 pricing and HIP-1220 commerce. Unshipped applications in the initial 97 are admitted through the `/beta` progressive unlock program (`initial_picks: 3`, `daily_unlock_rate: 1`, `controlled_admission: true`), keyed by per-principal feature flags (`beta.<id>`). Do not advertise 97 live apps until all 97 qualify; the catalog and checkout MUST surface the verified live vs. beta count from `app-catalog.json` (`10 live / 87 beta`) and clearly label remaining applications as beta / as released.

### 5. Acquisition and conformance

One homepage (Open Intelligence), contextual personal/business/cloud and application landing pages, preserved acquisition intent, signup-to-first-value routes and measurable activation through HIP-1405. Every public announcement MUST cite release evidence and label research aspirations separately. Never imply access to unlimited metered services. A product page, launcher tile, or library alone is not a release. Each app MUST pass an end-to-end task using real durable records. Catalog CI MUST reject non-97 initial counts, duplicate IDs or canonical HIP assignments, missing HIP links and availability without receipts. Changes to the initial catalog require review; future applications receive additional IDs and are not counted in the initial 97.

#### 5.1 Open-source ecosystem acquisition

`oss-ecosystem-targets.json` qualifies upstream opportunities; it is not the Hanzo product catalog and does not establish an integration, deployment, partnership, user community, or revenue. `ecosystem-campaigns.json` links each campaign to a pinned upstream revision, repository license boundary, canonical Hanzo products, existing integration evidence, required Tasks work, maintainer and community engagement, acquisition channels, demonstration, installation and migration paths, Commerce-backed landing page, compatibility monitoring, and activation, retention, and conversion events. The relationship between upstream projects and Hanzo products is many-to-many.

Repository SPDX or license-file evidence does not qualify transitive dependencies, assets, or model weights. Open-core packages and paths require explicit exclusion and package-level review. Archived upstreams remain historical references and MUST NOT become active engineering dependencies. Commercial-gap statements remain research hypotheses until substantiated. Stars and forks are aggregate upstream activity signals, not unique users or transferable customers.

A campaign MUST label unverified support, missing demonstrations, planned pages, and uninstrumented events honestly. Promotion requires reproducible integration tests, a working user-facing demonstration, installation and migration documentation, operational acceptance where hosting is offered, and receipts for the exact revision. Installation, activation, retention, and paid conversion are separate measured events; no campaign may infer them from repository activity.

### 6. Application directory, presentation and personal rail

The canonical public application directory MUST be hanzo.app/apps; it is a read-only projection of this repository's app-catalog.json, not a second manually maintained list. Each app has a stable icon identifier, initial glyph direction, tagline, description, category-reference alternatives, and candidate Cloud subsystem mappings. These are proposed presentation and placement targets, not evidence of implementation or parity. The canonical HIP page SHOULD render the same presentation by joining on HIP number. Cloud, local hanzod, web, desktop and marketing clients MUST consume a versioned, digest-pinned projection of this catalog. The existing cross-org project/repository catalog remains a separate concern.

Authenticated users MAY add, remove and reorder eligible applications in the shared app rail. Persist user UI preferences under the existing per-user /v1/pref authority (proposed app_rail key, ordered app IDs); validate IDs and bound length. Rail preferences do not grant commercial entitlement, beta admission, data access or native artifact installation. Server-side IAM, flags and entitlement checks remain authoritative. Native install requires platform qualification, signed artifact and explicit user intent. Removing a rail shortcut does not delete data, uninstall software or revoke entitlements. Local hanzod MUST use the same backend contracts as managed Cloud; unsupported capabilities remain explicit, and external dependencies are never silently called.

### 7. Co-development and local intelligence

Every catalog application SHOULD expose its HIP, scoped contribution tasks, local development instructions, reproducible tests and evidence lineage. Users may explicitly authorize their own agents and compute to improve the app, shared core or local Cloud developer experience under HIP-1401/1402/1403. Local private AI and authorized provider accounts are routed under HIP-1350: subscription credentials stay local, provider policy governs permitted use, no subscription pooling, resale, token relay or quota circumvention. API keys stay in approved secret custody. Default contribution is off; distinguish user-private work from public contribution and commissioned jobs. The contribution flow is scoped proposal, isolated branch/worktree, tests, reviewed PR, independent qualification, attribution and applicable approved compensation. No automatic production write authority, private data disclosure or guaranteed rewards.

### 8. Messaging boundary

Hanzo Chat (HIP-1419; proposed public surface hanzo.chat) targets human-to-human, human-to-agent and group/community messaging for individuals and small organizations. The existing multi-model assistant experience remains supported; it does not establish that group/community messaging has shipped. Team owns the richer organization collaboration surface, Bot owns persistent agent runs, and shared conversation identities and storage MUST NOT fork by client.

### 9. Autonomous Intelligence Factory

The Autonomous Intelligence Factory coordinates application production and continuous improvement across Dev (HIP-1330), Science (HIP-1403), security engineering, and Cloud (HIP-0117). It is a campaign over existing authorities, not a new execution engine, identity system, product catalog or scientific evaluator. The initial campaign is tracked by the canonical `hanzo.app` application release epic (aligning `hanzoai/app` and `app-catalog.json`), reusing the existing per-application catalog issues without duplicating them.

Each application MUST retain a durable, resumable qualification history: specified → source qualified → adopted → integrated → verified → deployed → admitted beta → live. Advancement requires evidence for the exact revision and target; failed or revoked gates block promotion and create a remediation task. Continuous improvement is an ongoing campaign, not an availability state. Existing beta labels in the catalog are admission candidates, not proof of functional beta deployments. Migration MUST separately project planned, qualified beta and live counts from actual evidence, preserving existing identifiers and clients until consumers support the versioned schema. No user may be admitted solely on the basis of a legacy beta label.

Each run MUST resolve the owning HIP, pinned upstream and license, source and dependency lineage, isolated build, signed artifact, functional and access-control tests, target-specific verification, documentation, and publication receipts. Upstream updates, failures, security findings and feedback create bounded, idempotent work under HIP-1062–1064; Dev implements, Science evaluates against frozen gates, and authorized security capabilities qualify and remediate. Resource budgets, evaluator custody, repository policy, authorization and release approval remain outside the optimization space. Preserve negative results and support cancellation, recovery, rollback and deduplication.

### 10. Product projections and agent discovery

The versioned application registry MUST be the common identity and release projection for the application directory, workspace-scoped app rail, marketing pages, Commerce, documentation and Business Graph. HIPs own normative design, signed release evidence owns qualification, and Commerce owns products, offers and commercial entitlement state. No independent competing catalog.

Each published application MUST provide a unique canonical icon, scoped installation and pinning, typed MCP capability manifest, launch URL, product URL, versioned documentation, and Commerce-linked content and offers. Marketing pages at `hanzo.ai/products/<id>` MUST distinguish available capabilities from planned work; old public URLs MUST remain compatible. CMS content MUST support revisions, previews and rollback. Publication MUST reconcile all projections to an identified release/content revision and verify targets before enabling admission. Entitlements do not grant execution or data authority.

The Business Graph MUST link application IDs to versioned HIP requirements, capabilities, repositories and source symbols, dependencies, issues, tests, evidence, releases, documentation, commercial products and experiments. Authorized MCP discovery MUST support layered context resolution with provenance and access controls. Private implementation or customer data MUST NOT leak into public product projections.

Community contributors MAY bring permitted local or remote model integrations and propose private mods, code, experiments or standards amendments. Contribution attribution follows HIP-1402; reputation does not grant operational privileges. Contributions MUST pass applicable license, isolation, evaluation and release gates.

### 11. Catalog membership proposal: Hanzo Cyber

Hanzo Science remains #92. Hanzo Cyber is a proposed first-class product for authorized defensive security engineering, with reusable capabilities across the fleet. Its owning HIP and stable ID MUST be established through the catalog review process. Consolidating Transcribe into shared Voice/Sound/Podcast capabilities is a candidate way to retain 97 initial active applications; preserve Transcribe's existing HIP, identifier and compatibility routes. No membership or numbering change is authorized by this draft alone.

### 12. Mission, capability composition and public language (proposed)

Public campaigns and audience-specific navigation MAY group existing capabilities by user outcomes. Campaign names, slogans and presentation groupings are non-normative and MUST NOT introduce service names, API namespaces, application identities, entitlement tiers or protocol authorities. The canonical catalog and owning HIPs remain authoritative.

A business journey can compose the following existing capabilities:

- **Build:** Company formation (HIP-1312), software production (HIP-1472), agentic operations (HIP-0903), creative applications, product design and merchant storefronts (HIP-1220).
- **Finance:** payments (HIP-0018), double-entry accounting (HIP-1001), Treasury (HIP-1221), CapTable (HIP-1111), Fundraise (HIP-1460), Finance (HIP-1461), and authorized agentic commerce (HIP-1223).
- **Grow:** CRM (HIP-1120), paid advertising (HIP-1100), campaigns (HIP-1110), content (HIP-1116), lifecycle marketing (HIP-1136), commerce (HIP-1220), marketplace listings (HIP-1137) and existing analytics.

These are illustrative business outcomes, not a new taxonomy or a required marketing slogan. Personal, creative, research and developer journeys continue to use the same catalog and contracts.

Digital product offerings, licenses, subscriptions and metered access use existing Commerce, billing, licensing and marketplace authorities. Fundraising, securities or other regulated offerings MUST remain separate from ordinary commerce; permitted issuance, transfer, custody, investor eligibility, disclosure, jurisdiction, compliance and settlement MUST be determined by the relevant authorized provider and owning protocol. Hanzo's compute-resource DEX (HIP-0008) does not authorize arbitrary securities trading. Lux settlement and exchange integrations consume their owning LPs by reference. No public listing, trade, liquidity, reward or financial return is implied by a catalog entry or contribution receipt. Agents propose actions; authorized guarded state machines accept them.

Public product reveals and documentation SHOULD explain how applications compose with Enso routing, Kai decisions, Zen open-weight models and local or hosted execution. API, MCP and SDK examples MUST use existing canonical contracts and scoped credentials. Product pages MUST derive availability from release evidence and distinguish catalog entries, previews and live workflows.

The Software Factory (HIP-1472) builds, tests and deploys software. Physical AI datacenters and compute infrastructure are distinct capabilities. Private deployment claims MUST specify the actual tested environment and external dependencies.

The mission is to enable people and authorized agents to co-create and improve intelligence through verifiable contributions. Co-ownership and superintelligence are long-term open-network ambitions, not attained capabilities, guaranteed rewards or equity rights. Publication and remix MUST respect authorization, asset licenses, attribution, privacy and moderation. Existing contribution, settlement and entitlement authorities remain distinct.

Technical references and reproducible examples belong in docs.hanzo.ai; editorial and educational material can use hanzo.blog and hanzo.university. Tutorials SHOULD identify prerequisites, documented operations, expected outputs, verification and cleanup; release claims MUST be supported by receipts for the exact revision and environment.

### 13. Decentralized useful-work coordination (proposed)

Proof of Useful Intelligence (PoUI) is an umbrella for category-specific qualification, not a new proof system, consensus, currency or ledger. Lux `LP-5220` owns native AI execution proof verification, HIP-0902 proof-of-code/ref policy, HIP-1401/1403 evolutionary and scientific evaluation, HIP-1402 non-transferable XP, HIP-0096 compute reward policy, and HIP-1472 the Hanzo Software Factory, Decentralized Intelligence Factory and PoUI protocol. HIP-1137 tool listings remain distinct from contribution opportunities. Reuse existing Tasks, Research, Audit, Base/Graph, Compute and Commerce authorities.

A versioned opportunity MUST bind its sponsor, authorized scope, category (compute, software, model, science, security, evaluation, infrastructure, knowledge), objective, baseline, artifact requirements, immutable acceptance-policy digest, evaluator custody, permitted execution and egress, resource and verification budgets, expiry and funding state. Unfunded opportunities MUST be labeled. A claim MUST bind opportunity/version, principal, agent and execution identities, source/artifact digests, lineage, measured resources, evidence and attribution weights. Submissions are immutable; retries are idempotent.

Lifecycle: proposed → authorized → available → leased → submitted → evaluating → qualified or rejected → integrated where applicable → attributed. Expiry, cancellation, dispute and retraction are durable transitions. Qualification receipts bind inputs, outputs, policy, evaluator identities, outcome, limitations and evidence class (cryptographic statement, measurement, reproducible test or reviewed judgment). A matrix-product proof alone does not prove complete inference or economic utility; green CI alone does not establish originality or security. Enforce independent evaluation as required by owning HIPs, duplicate detection and replay protection.

XP MUST remain deterministic, reversible and non-transferable under HIP-1402. Metered credits and commercial obligations are separate. Transferable settlement remains disabled pending token supply reconciliation, canonical admission/finality and nullifier controls, verifier qualification, economic review and applicable legal approval. This amendment authorizes no mint, issuance change or mainnet activation. Off-chain artifacts remain access-controlled.

### 14. Opt-in nodes and member control (proposed)

Reuse hanzod, Hanzo Link, IAM, Compute, Engine and Visor for eligible node enrollment. Devices are private by default; sharing requires explicit, revocable consent, workload and provider permissions, resource/time/energy budgets and isolation. Public application deployment requires qualified placement, durable state, availability and egress controls. Mobile/edge capacity is capability-specific, not assumed equivalent to a production server. Connected agent accounts retain native authorization and provider restrictions; mobile agent and device session control MUST align with the canonical `hanzo.app` mobile control contract and HIP-1350.

### 15. DAO member experience and public transparency (proposed)

hanzo.ai is the public discovery and accountability surface: applications, Factory mission, public roadmap, contribution opportunities, governance proposals and outcomes, treasury reports where authorized, qualified releases and network transparency. Provide a coherent public community/DAO hub, reuse existing /apps, /os, /network and /founders, and link to canonical authenticated actions in hanzo.app and protocol evidence in hanzo.network. Route selection MUST preserve existing canonical URL/redirect policy.

The member workspace in hanzo.app MUST project the actual authorized identity, membership and governance eligibility, selected communities, open opportunities, own agents/devices, submissions, verification, attribution, approved proposals and pending actions. Founders software entitlement MUST NOT imply governance rights, equity, tokens or rewards. Voting, delegation, treasury expenditure and execution require the actual governing authority, eligibility, proposal version, quorum/threshold, authorization and authoritative receipts; no simulated voting or balances. Proposal lifecycle and execution state MUST be separate. Publish read-only snapshots only from authoritative sources with provenance, timestamps, redaction and explicit unavailable states. No private account, personal data, secret, security finding or customer record becomes public by default.

The public experience MUST allow a visitor to Use, Build, Govern, Power and Discover, with available vs proposed capabilities labeled. Governance actions remain disabled when governance mechanisms or eligibility are unverified. Existing Team, Tasks, Approvals, Commerce, Books and Network governance authorities own execution and accounting; the website is a projection, not a parallel DAO or treasury ledger.

Launch acceptance: demonstrate a real public opportunity → authorized isolated contribution → independent qualification → reviewed integration → attribution, with source/test/run receipts. Separately verify member identity and a read-only governance projection from genuine records before enabling governance actions. Public copy MUST distinguish the Factory for Decentralized Intelligence vision from available capabilities and keep the $99 named-user software offer separate from financial participation.

### 16. Frontend build convergence status (HIP-0115)

All 99 applications in `app-catalog.json` (currently **28 live** and **71 beta** verified in `app-catalog.json`) and adjacent platform web surfaces converge onto `hanzoai/spa` per [HIP-0115](./hip-0115-hanzo-frontend-delivery.md). Status classifications below reflect direct repository inspection rather than aspirational targets; beta entries MUST adopt `hanzoai/spa` before graduating from beta to live.

#### 16.1 Active workspace surface convergence

| Category | Surfaces / repositories | Count | Audited state |
|---|---|---:|---|
| **Migrated to `hanzoai/spa`** | `spa`, `markets` (`web`), `studio` (#28), `commerce/admin` (#65), `token` (`apps/token`), `app/desktop`, `bot/www` | 7 | `spa` ships the canonical Go compiler and runtime (multi-arch OCI digest `ghcr.io/hanzoai/spa:sha-957ce25@sha256:ab55798661b204872b84f679ffe6ef85d2840b4bf04151fa121b87f33de0aec9`). `markets`, `studio`, `commerce/admin`, `token`, and `app/desktop` compile with `spa build` / `spa dev` and pin the immutable `hanzoai/spa` digest; `bot/www` targets static `hanzoai/spa` delivery (transitional local Astro scripts queued for cleanup). |
| **In-progress / partial convergence** | `commerce/site`, `commerce/store`, `bot/web`, `build`, `app/web` | 5 | All five already consume `@hanzo/gui`; `build` and `app/web` already serve behind `ghcr.io/hanzoai/spa` in production while their build scripts (Vite / custom esbuild) cut over to `spa build`. `commerce/site`, `commerce/store` (Next.js), and `bot/web` (Vite) are queued for `spa build` migration. |
| **Native-mobile & desktop-shell exceptions (HIP-0115 §6)** | `app/mobile` (plus `bot/mobile`, `dev/mobile`); native Tauri wrappers on `app/desktop`, `studio`, `bot/desktop`, `dev/desktop` | — | Authorized platform-tooling exceptions: Expo / React Native Metro / Xcode / Gradle for iOS and Android binaries, and Cargo / Tauri for native desktop shells. Shared UI stays on `@hanzo/gui` + `@hanzo/ui` with `.native.*` / `.web.*` resolution. |

#### 16.2 99-application catalog convergence accounting (`app-catalog.json`)

Every entry in the 99-application catalog falls into one disjoint bucket:

| Catalog bucket | Count | Catalog entries and audited frontend status |
|---|---:|---|
| **Live — migrated to `spa build`** | 2 | `studio` (#28, standalone Studio webview/site migrated to `spa build` + pinned digest) and `commerce` (#65, `commerce/admin` migrated to `spa build -base-path /admin` + pinned digest). |
| **Live — served by `ghcr.io/hanzoai/spa` runtime, build converging** | 11 | 9 remaining `hanzo.app` / `hanzo.team` shell routes (`chat` #1, `bot` #2, `design` #29, `dev` #46, `terminal` #48, `flow` #55, `team` #73, `research` #91, `science` #92 — served via `ghcr.io/hanzoai/spa` on `app/web` and `spa build` on `app/desktop`), plus 2 dedicated `@hanzo/gui` apps already served by `ghcr.io/hanzoai/spa` with Vite compilation pending cutover (`marketing` #67, `campaigns` #68). |
| **Live — legacy Vite / Next.js / platform console pending `spa build`** | 15 | 6 `console.hanzo.ai` routes (`models` #4, `search` #6, `deploy` #53, `auto` #56, `crm` #64, `company` #79), `api` (#50), `cloud` (#54), and 7 dedicated surfaces (`passwords` #25 `kms` Vite, `editor` #47 `ide` Vite, `git` #49 Vite, `database` #51 `base` Vite + `@hanzo/gui`, `monitor` #61 `o11y` Vite + `@hanzo/gui`, `support` #70 `help` Next.js + `@hanzo/gui`, `billing` #84 `pay` Vite + `@hanzo/gui`). |
| **Beta — first-party `hanzoai/*` foundations (pre-launch)** | 38 | Catalog beta entries referencing `hanzoai/*` foundations (`base`, `tasks`, `commerce`, `app`, `ledger`, `engine`, `s3`, `vfs`, `calendar`, `integrations`, `mail`, `ml`, `semantic`, `gui`, `ui`, `gen`, `flow`, `o11y`, `visor`, `bot`) without a dedicated shipped `spa` frontend yet. MUST adopt `spa build` upon graduation. |
| **Beta — upstream-only Apache-2.0 / MIT foundations (pre-launch)** | 33 | Catalog beta entries referencing upstream-only foundations (Office, Creative/Design/Film/Music, 3D/CAD/Games/Simulate/Maps) not yet built as first-party web surfaces. MUST ship web/WASM bundles through `hanzoai/spa` (with Rust/Cargo WASM engines per HIP-0115 §6) upon adoption. |
| **Total initial catalog** | **99** | **28 live** (`2 + 11 + 15`) + **71 beta** (`38 + 33`) = **99** distinct canonical HIPs. |

## Security Considerations

Entitlements never grant data access, payment authority, arbitrary code execution or cross-tenant access. AI-proposed modifications require scoped capabilities and reversible audit records. Use existing authority and billing paths, not a new app-specific account system.

## References

[HIP-0115](./hip-0115-hanzo-frontend-delivery.md), HIP-1414, HIP-1415, HIP-0528, HIP-0504, HIP-1202, HIP-1222, HIP-1400, HIP-1405, HIP-0137, HIP-0074.

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
