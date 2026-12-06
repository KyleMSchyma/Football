# Sophomore preview: PC run notes (2026-12-06)

Run on Kyle's PC in `E:\Claude\Football2_PreDraft_soph` (a copy of `Football2_PreDraft`, with the HS-year override fix), R 4.6.1, cached data only.
Outputs are in `out/` (the `.rds` snapshots `so_snap_hist.rds` and `so_snap_2028.rds` stay off GitHub).

## Run times
| step | time |
|---|---|
| so_01_build.R | ~25 s |
| so_02_backtest.R QB / TE / RB / WR (parallel) | 2.2 / 2.4 / 3.8 / 4.6 min |
| so_03_board.R | ~1 min |
| so_03b_no_transfer.R | ~2.8 min |

## Script fixes
1. **so_01_build.R, coverage table.** Inside `summarize()`, `visible = sum(visible)` and `drafted = sum(drafted == 1)` overwrote the
   per-player columns with their counts before `drafted_visible`, `top_hits_visible` and `any_hits_visible` used them
   (drafted_visible came out 0 and top/any_hits_visible equal to the totals, contradicting the invisible-hits list).
   Fix: helper columns `vis` / `dr`. Output columns unchanged.
2. **so_02_backtest.R, top-K block.** One `)` too many at the end of the `tk <- bind_rows(...)` expression (parse error after CV
   finished). Removed it.

No other changes to the method.

## Addition: so_03b_no_transfer.R (sensitivity check)
In the 2010-2023 sophomore snapshots almost nobody had transferred by year 2 (QB 1 = Justin Fields, RB 1 = Chase Brown,
WR 6 non-hits, TE 0). The re-trained sophomore model reads `transferred = 1` as a near-certain hit, so on the 2028 board
all 14 transferred RBs grade A+ (P(top tier) 0.8-0.999) and QB Braden Atkinson grades A+. This is a portal-era
distribution shift, not a code bug. `so_03b_no_transfer.R` repeats the 2028 board with `transferred` removed (same chosen model,
same recipe, grade scale rebuilt from this model's LOCO scores). Historical LOCO skill is essentially unchanged, and WR is
identical because its glm never used the flag. Output: `out/so_2028_board_no_transfer.csv`, `out/so_03b_log.txt`.

## Checks
- `[PASS] one snapshot row per historical player`
- Bryce Underwood: QB Michigan (found). Dakorien Moore: WR Oregon (found).
- Tavien St. Clair: NOT FOUND, correctly so: he threw 7 passes for Ohio State in 2026, below the 100-attempt floor.
