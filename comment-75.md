## Source found — the factory findings are real, and the P1 audit was reading a rewritten catalog

The source artifact is **`factory-01-registry-reconciliation.md` §4 + Appendices A/B** (Nov 28–29 factory batch), and the values reproduce exactly from the catalog **as it stood before Nov 29 19:07 UTC**. The P1 audit could not reproduce them because it read the catalog *after* two rewrite commits. Timeline, all verified live via the public GitHub API in this run:

### The 2 AGPL + 33 "review" — from `app-catalog.json`, pre-rewrite

| Catalog version | `review` apps | AGPL apps |
|---|---|---|
| `ae28330e`, Nov 29 02:15 UTC (the version the factory drafts read) | **33** | **2** |
| `be572301`, Nov 29 19:02 UTC ("pin 16 provisioned hanzoai/* forks and verified permissive licenses") | 8 | 2 |
| `b8af6f09`, Nov 29 19:07 UTC ("chore(license): admit only Apache-2.0/MIT foundations") | **0** | **0** |
| Current main | 0 | 0 — license tokens are only MIT (78) + Apache-2.0 (73) |

At `ae28330e`: Sign #78 = `AGPL-3.0; Apache-2.0`, sources `hanzoai/esign`, `storytold/pdfcraft`; CapTable #80 = `AGPL-3.0`, source `hanzoai/captable` — exactly as factory-01 §4 reports. Commit `b8af6f09` rewrote both the license strings **and** the claimed sources: Sign #78 is now `Apache-2.0; Apache-2.0; Apache-2.0` from `apache/pdfbox`, `storytold/pdfcraft`, `hanzoai/app`; CapTable #80 is now `MIT; Apache-2.0` from `hanzoai/ledger`, `hanzoai/app`. The factory drafts (written Nov 29 ~03:25–03:35 PT / 11:25–11:35 UTC) predate the rewrite; the P1 audit (23:10 UTC) postdates it. That is the whole discrepancy.

### The 15 NOASSERTION — from GitHub repo-level license detection, not the catalog

Factory-01 §4 is explicit about method: "License data is GitHub's reported `license.spdx_id` per repo (authenticated API); NOASSERTION means GitHub detects no license file." The 15 are the upstream source repos in Appendix B: 6 public NOASSERTION (`hanzoai/base`, `hanzoai/cloud`, `hanzoai/commerce`, `hanzoai/ml`, `hanzoai/research`, `hanzoai/vfs`), 6 private NOASSERTION (`hanzoai/auto`, `hanzoai/crm`, `hanzoai/integrations`, `hanzoai/marketing`, `hanzoai/memory`, `hanzoai/platform`), and 3 with an empty license field (`hanzoai/chat`, `hanzoai/kai`, `hanzoai/voice`). That is why neither the catalog's `license` field nor HIP-1418 contains them — they were never catalog strings.

### Corroborated live today (public API, this run)

The underlying repos have **not** changed license: `hanzoai/esign` and `hanzoai/captable` still report **AGPL-3.0**; `hanzoai/base`, `hanzoai/cloud`, `hanzoai/commerce` still report **NOASSERTION**. So the rewrite changed what the catalog *claims as sources*, not the upstream licenses.

### Do not conflate with the later licence-audit (same count, different set)

Commit `ebc2b638` (Nov 29 23:48 UTC, after the P1 audit) added `scripts/licence-audit.py` + `docs/audit/licence-audit.md`, which also reports **15 NOASSERTION of 17 repos** — but over the hanzoai *runtime* repos (`base, chat, cli, cloud, enso, gateway, iam, kai, kms, ml, node, os, router, vfs, zen`, with `engine`/`mcp` MIT). Same total, different measurement; only 4 repos overlap the factory's 15. It corroborates that NOASSERTION is real at repo level, but it is not the source of the factory's 15.

### What is still open (not asserted here)

Whether the `b8af6f09` re-sourcing is real (forks/reimplementation that genuinely remove the AGPL dependencies) or a relabel: the catalog now claims Sign is built on `apache/pdfbox` + `hanzoai/app` instead of `hanzoai/esign`, and CapTable on `hanzoai/ledger` + `hanzoai/app` instead of `hanzoai/captable`. That needs verification against the actual code — the AGPL repos still exist, still AGPL. Until that is checked, neither "the fleet is license-clean" nor "Sign/CapTable are AGPL" should be asserted from the catalog alone. Suggested next step: a verification pass on the two re-sourced apps (do their claimed sources actually provide the functionality, and is any AGPL code still in the dependency chain), plus adjudication of the 33 formerly-"review" entries against whatever the rewrite decided for each.
