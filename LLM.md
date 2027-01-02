# HIPs

Hanzo Improvement Proposals: the specs in `HIPs/`, indexed by `README.md`, and
the site at https://hips.hanzo.ai built from `docs/`.

Link Zen source through https://factory.hanzo.ai/zenlm and the model guide through https://docs.hanzo.ai/docs/models/zen.
HIP-0039 and HIP-0511 cover the Zen 1 through Zen 8 lineage and access. HIP-1491
defines Zen 8 Neural MoE, the infinite stream and the tests for recall after
eviction. HIP-0369 specifies Satori-1 (Recursive Latent Architecture) over
Zen 8 Neural MoE. HIP-1488 governs consent and persistence across memory lifetimes.

## How this ships

    push  ->  git@git.hanzo.zt:hanzoai/hips.git (https://factory.hanzo.ai/hanzoai/hips)   main
      ->  .hanzo/workflows/ci.yml       the lint, on every push
      ->  .hanzo/workflows/deploy.yml   builds docs/out, publishes it
      ->  api.hanzo.ai/v1/projects/hips/deploy   the Sites plane
      ->  hips.hanzo.ai

Both workflows run on **Hanzo Factory Actions** (`.hanzo/workflows/`), with
on-demand runners provisioned per push on the canonical `hanzoai-linux-amd64`
runner pool. Zero-Trust Git (`git@git.hanzo.zt:hanzoai/hips.git`) is the sole
canonical remote.

Check a publish by reading the page, not the run: `curl -s
https://hips.hanzo.ai/docs/<file-stem>/` must answer 200 and carry the new text.

The site is static files the Sites plane serves: no image, no CR, no pods, no
external Pages host.

## What checks what

`scripts/lint-hips.py` is the only implementation of the rules; a contributor
and CI run the same files:

    python3 scripts/lint-hips.py          # exits 1 on any ERROR
    python3 scripts/lint-hips.py --list   # the checks, by code
    python3 scripts/test-lint-hips.py     # proves the lint FAILS when it should
    python3 scripts/index.py              # project HIPs/ onto README
    python3 scripts/index.py --check      # exits 1 if README has drifted
    python3 scripts/test-index.py         # proves the generator REFUSES

The lint's self-test copies the corpus, breaks it once per check, and requires
the matching error code each time; a check without a test fails it. CI runs the
self-tests before the checks they test.

Checks are `FM*` front matter, `ST*` structure, `LK*` links, `IX*` numbering,
`PL*` policy. Two policy checks are narrow on purpose:

- **PL001** fires only when a comparative phrase sits within 80 characters of a
  *named* third-party product, and not on weighing two candidate upstream
  dependencies against each other.
- **PL002** fires on a specific private-org repository path, not the bare org
  name. HIP-0135 is exempt: it draws the line, so it names both sides.

## One index, generated

`HIPs/*.md` front matter is the only authority for what a HIP is. The site reads
`../HIPs` directly; `README.md`'s two tables are projected by `scripts/index.py`.

The generator writes nothing until everything validates: rows equal files
exactly, a table that shrinks says by how many (`--delete N`), a section that
cannot be rebuilt is an error, and every `requires:` resolves.
`scripts/test-index.py` breaks the corpus and requires each break to refuse and
leave `README.md` byte-identical. `scripts/index.py --check` regenerates in
memory and compares; that is how CI holds README to the files.

The vocabulary lives in `vocabulary.json`, which the lint, the generator and the
doc site all read.

**No committed index.** If one is needed, generate it during the build.

## Deploying the site

`deploy.yml` builds the static export and publishes it through `hanzoai/ci`'s
`site` action:

    pnpm build -> docs/out
      -> POST /v1/projects/hips/deploy {"source":"git"}   202 + an upload grant
      -> POST each file under the grant                   bytes skip the API
      -> POST .../deployments/<id>/complete {status,keys}

This repo holds no S3 credential. The 202 carries a presigned POST policy
confined to this site's prefix, expiring in 30 minutes. CI reports its manifest
as `keys` on completion and cloud prunes the prefix, because a write-only grant
cannot delete.

The deploy key is in KMS. The workflow passes only `KMS_CLIENT_ID` and
`KMS_CLIENT_SECRET` (hanzoai org secrets); the action reads the key from KMS at
run time.

## Writing a HIP

Copy `docs/templates/hip-template.md` to `HIPs/hip-<NNNN>-<slug>.md`, then run
`python3 scripts/index.py` and `python3 scripts/lint-hips.py`.

It lands as `Draft`. It becomes `Final` when the thing it specifies exists in the
code; nothing else moves a status. `Meta` and `Process` HIPs are `Living`:
amended in place, never finished.

A HIP states the design as it is: no revision history, dates or incident notes
in the text.

**One thing we build → one public repo → one HIP.** A Standards Track HIP
describes something that exists; `type: Process` is for how we work and need not
map to a repository. Before writing a HIP, check whether the thing already has
one, and rewrite that one rather than duplicate it.

## Notable Platform Standards

- **HIP-1528 (`hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md`)**: Codifies five mandatory platform-wide architectural standards:
  1. **Canonical CS/Systems Naming:** Plain, standard CS/systems nouns ONLY (`db`, `lease`, `id`, `idempotency`, `redact`, `geo`, `meter`, `drain`, `rpc`, `cluster`, `testutil`); flat namespaces, no compound words, hide internals; poetic/thesaurus-Latin names (`locus`, `tenure`, `mint`, `once`, `scrub`, `locate`, `supply`, `plane`, `coord`, `kit`, `seam`, `wire`, `forge`) are strictly forbidden.
  2. **Canonical Data Topology (1 DB per Service + `org_id` + RLS):** 1:1 parity between OSS/local (`<service>.db` SQLite: `iam.db`, `kms.db`, `mpc.db`, `finance.db`, `commerce.db`, `agents.db`, `git.db`, ...) and Prod (`<service>` Postgres DB on the single shared `hanzo-sql` cluster); inside each service DB, `org_id` + fail-closed Postgres RLS (`USING (org_id = NULLIF(current_setting('app.org_id', true), ''))`); NEVER per-tenant `s_<52>` schemas; only `base` (HIP-1104) creates per-tenant isolation for user-defined custom tables, strictly lazily on first write (never pre-created empty shells); heavy append-only/index data (`audit_log`, `people`/`leads`, `o11y`, git search index, CI logs) lives in `hanzo-datastore` + `s3`, never Postgres.
  3. **Unified Pure-PQ ZAP `:9999` + Local UDS Transport:** All native binary protocols (consensus P2P, Quasar, SQL, KV, Datastore, S3, MPC, KMS, IAM, Edge, Cloud) share ONE Pure-PQ mTLS 1.3 (`ML-KEM-1024 + ML-DSA-65/87`) ZAP port **`:9999`** (`zap://<host>.zt`, zero port numbers in config) over the network and **ZAP over UDS** locally; zero HTTP for consensus/P2P/bootstrap/state-sync; zero legacy ports (`:9182`, `:2380`, `:9631`, `:19653`); optional HTTP JSON-RPC strictly bounded to `127.0.0.1:3690` (`hanzod` loopback), `:9630` (`luxd`), and `:2000` (`zood`).
  4. **Canonical Machine Control-Plane:** Top-level `hanzo machines` CLI noun and `/v1/machines` API surface (superseding `/v1/devices` and `hanzo compute machines`).
  5. **Multi-Agent Coordination, `LLM.md`, Factory-Only & Prompt Separation:** Agents coordinate through `hanzo-mcp` (`memory`, `tracker`, `agent`/`inbox`, `think`, `research` ledger); `LLM.md` is the sole tracked memory file (`CLAUDE.md`/`AGENTS.md`/`GEMINI.md`/`QWEN.md` local gitignored symlinks); Hanzo Factory (`git@git.zt`) ONLY with zero GitHub pushes; private prompts stay strictly in `hanzo-inc/*` while OSS (`hanzoai/*`) carries minimal public prompts only.
- **HIP-1349 (`hip-1349-sensei-certification-standard.md`)**: Specifies the L1–L9 Hanzo Sensei Certification Standard (`hanzo.university` / `docs.hanzo.ai/docs/university`), L1–L3 free forever + L4–L9 `$100` per exam attempt + optional monthly sandbox subscription, on-chain credential attestation on Hanzo Network (`eip155:36963`), the `sensei.group` `minLevel >= 3` gate over `hanzo.market`, and the Agent-to-Human Hiring Protocol (`hire_sensei` / `POST /v1/sensei/hire`).
