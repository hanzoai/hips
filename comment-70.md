## Decision-prep: re-verified live, Nov 29 (evening PT)

Repo is at main `f99bf836` (HIP-1474 landed Nov 29 23:58 UTC — the repo now has **373** HIP files, not the 372 in the Nov 29 P1 audit). Nothing below changes the values; this re-checks both sides as they stand now.

### Side A — repo + live site: 2T / $0.00001 (verified live this run)

- `HIPs/hip-0001-ai-coin-hanzos-native-currency.md` on main: hard cap `2,000,000,000,000 $AI` (1T DAO + 1T PoAI), Day 0 `$0.00001`, implied FDV `$20M`, Day 368 `$0.0000468`, final FDV `$93.6M`, 369 pricing windows (Day 0–368), +1%/day simple, zero rollover, 182-day lockup per tranche. Reconciliation commit `356e1a5d`, Nov 29 01:36 UTC.
- Live site `https://hips.hanzo.ai/docs/hip-0001-ai-coin-hanzos-native-currency/` — HTTP 200, matches the repo on every figure above.
- Frontmatter still says `updated: 2026-11-27` — stale (see ready-to-apply note at the end).

### Side B — deployed AISale: 100M / $0.01 (re-queried live this run, not just Nov 27)

Read-only `eth_call`s against the documented testnet RPC `https://rpc.hanzo-test.network/v1/chain/hanzo` (from `apps/token/lib/config/network.ts`), chain ID `0x9062` = 36962, contract `0x4dEE37F8979e9F6448b31552Dd7FCD7Ea1f89d62` (bytecode present):

| Getter | Live value |
|---|---|
| `maxSupply()` | **100,000,000 $AI** |
| `basePriceUsd18()` | **$0.01** |
| `dailyIncrementBps()` | 100 (= +1%/day) |
| `durationDays()` | 369 (Day 0–368) |
| Final price, Day 368 | $0.0468 (arithmetic: $0.01 x (1 + 0.01 x 368)) |
| `lockupDuration()` | 182 days |
| `startTime()` / `endTime()` | 2026-11-27T06:25:34Z → 2027-12-01T06:25:34Z |
| `totalAllocated()` / `totalLocked()` | 12,000 $AI (unchanged since Nov 27) |
| `totalReleased()` | 0 |

Note the shape: the deployed schedule is the spec schedule x1,000 on price ($0.01 vs $0.00001; $0.0468 vs $0.0000468), with the same 369-day / +1%-per-day / 182-day-lockup shape. The FDV gap is 20x ($1M vs $20M initial; $4.68M vs $93.6M final) because supply differs 20,000x. All six parameters are `immutable` in `AISale.sol` — they cannot be patched; only a redeploy changes them.

### Path 1 — Redeploy the contract to match the spec (2T / $0.00001)

- New deployment (testnet 36962; the sale deployment on record is testnet-only — mainnet 36963 has no sale deployment on record), new contract address. Everything pointed at the old address must move: `BridgeSaleRouter`, `luxfi/bridge` (`hanzo_sale.go:18` hardcodes $0.01), the token backend (`/v1/auction` limits in `lib/limits/policy.ts`, quote flow), and the sale frontend.
- Migration: 12,000 $AI currently allocated/locked, 0 released. Small testnet state, but those 12,000 sit in 182-day lockup tranches — decide whether to re-issue/migrate them into the new contract or let the old contract vest them out while the new sale runs (two live sale contracts would confuse the frontend; pick one).
- Rollover must be settled in the new deployment: `AISale.sol` documents "non-reverting cross-day overflow rollover" and the chain emits `DailyCapOverflowRolled`, while HIP-0001 promises zero rollover. A redeploy is the moment to fix that or explicitly bless it — don't carry the contradiction into a new contract.
- Cost/effort: testnet gas is negligible; the work is reconfiguration + re-verification + re-pointing, not the deploy itself.
- Preserves: reconciliation commit `356e1a5d`, the 2T / $20M FDV narrative, and consistency with HIP-0001, the live site, and the AIVM paper / site `/economics` (which also say 2T, per the Nov 27 audit).

### Path 2 — Change the spec to match the deployed contract (100M / $0.01)

- Edit HIP-0001 + live site (site deploys from the repo): max supply 2T → 100M; the 1T DAO + 1T PoAI split collapses and must be redefined; Day 0 $0.00001 → $0.01; Day 368 $0.0000468 → $0.0468; FDV $20M → **$1M** initial, $93.6M → **$4.68M** final; the Day 0 cap (100B $AI / $1M USD) and the 900B taper schedule must be rescaled to a 100M pool; the 1T sale-pool ceiling must be redefined.
- Supersedes reconciliation commit `356e1a5d` (Nov 29 01:36 UTC) — a day old, so the churn is small, but the narrative reversal is large: the $20M FDV story told for the Cyber Monday launch becomes $1M.
- The AIVM paper and site `/economics` (2T, per the Nov 27 audit) need matching edits — or an explicit "sale tranche ≠ protocol supply" distinction, which the current HIP-0001 text does not draw. Note 100M matches neither the old 1B L2 draft nor the 2T spec; choosing it means owning it as canonical.
- Aligns the spec with what is already live: the sale frontend already runs on the deployed $0.01, and the bridge already hardcodes $0.01 — no code changes needed on that side. The rollover contradiction still needs a decision (spec says zero rollover; chain rolls over).

### Ready-to-apply note (not committed)

HIP-0001 frontmatter: `updated: 2026-11-27` → `2026-11-29` (or the decision date). One line; apply it with whichever path is chosen. No values in HIP-0001 were edited in this run, and no contract interaction was made (read-only calls only).

**Needs Zach's decision:** which path — redeploy or spec change — plus the rollover call, which rides along with either one. No recommendation made here by design.
