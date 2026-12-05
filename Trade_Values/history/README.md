# Point-in-time value history (2016 to now)

Kyle's ask (2026-11-16): value every player at every past Tuesday **as if the weekly refresh had run that morning**, using
only data that existed then, and track how those values did. This folder rebuilds that history and scores it.

Site page: [prospect-actuary /value-history/](https://kylemschyma.github.io/prospect-actuary/value-history/)

## What one snapshot is

Snapshot `(S, W)` = the redraft and dynasty values the refresh would have published on the Tuesday after week `W` of
season `S` (2016 week 1 through the latest 2026 week: 17 weeks a season before 2021, 18 from 2021).

| Piece | What it may use at `(S, W)` |
|---|---|
| NFL stats | every earlier season, plus weeks 1..W of season S |
| Injury report, roster status | weeks 1..W of season S (the last report before the Tuesday) |
| Depth chart | weeks 1..W of season S (the live refresh uses the newest ESPN chart; the history uses the chart of the week just played) |
| Draft information | players drafted in S or before |
| Credibility constants k1..k4 | fit on week-9 snapshots of seasons max(2009, S-10)..S-1 |
| Draft-capital prior | fit on the 10 seasons before each snapshot season |
| Role layer (injury / depth / starts) | fit on 2012..S-1 (injury and depth data start in 2012) |
| Aging, still-playing, availability models | season ends through S-2 with outcomes through S-1 (same lag as live: 2026 uses 2024) |
| Season length | 16 games before 2021, 17 from 2021; future seasons assumed the same length as season S |

No fitted model sees a single game of season S. Everything else is the live model, unchanged.

## Method: live steadiness method (rebuilt 2026-11-29)

`METHOD` names the method of the files in this folder (`ewma0.7_top10anchor rebuilt 2026-11-29`). The whole history was
rebuilt on the method the live boards use since 2026-11-24 (dv_10), so history and live share one scale:

* **EWMA** on credible PPG, `cppg_t = 0.7 x new_t + 0.3 x published_(t-1)`, no smoothing in week 1 or for a player's first
  appearance; `K1_MULT = 1`. The state (`cppg_state_<S>_<scoring>.csv`, unrounded published credible PPG by week) is kept per
  season in `state/<S>/`, next to `snapshots/`, never in the model folder's `cppg_state/` (hv_01 stops if it would be).
* **100k scale** = `anchor_top()` = ANCHOR_C x the top-10 average raw value (dynasty 1.33, redraft 1.31), so #1 averages
  about 100k but can sit above or below it (before: #1 = 100,000 every week).
* Each snapshot also keeps `$lg`, the per-player pieces needed to revalue under any lineup (page math, dv_13 `league_values`).

Old (no EWMA, #1 = 100k) vs new, mean over seasons 2016-2026 (`research/history_rebuild/history_compare.csv`):

| | top-24 weeks with a 10%+ drop | 20%+ drop | track-record Spearman | top-24 hit rate | median #1 value |
|---|---|---|---|---|---|
| dynasty | 0.276 → **0.157** | 0.098 → 0.036 | 0.678 → 0.678 | 0.461 → 0.464 | 100,000 → 97,769 |
| redraft | 0.323 → **0.216** | 0.146 → 0.078 | 0.643 → 0.642 | 0.433 → 0.433 | 100,000 → 104,794 |

The drop share falls in every season; accuracy is unchanged (within 0.003 Spearman in every season). Week 1 of every season
is identical to the old history. The rebuilt 2026 week 11 smooths 581 players against week 10. The live week-11 boards
were published before the steadiness change, so they still differ from it by the EWMA (median 1 rank in the top 100).

**2026-12-05:** history rebuilt again on the multi-state career chain (`ms_chain.R`, A152/A153), the live dynasty
survival / games model since 2026-12-05; `METHOD` = `ewma0.7_top10anchor_mschain rebuilt 2026-12-05`. Redraft values are unchanged by it.

## How it works

* `hv_common.R`: copies the live scripts (`dv_common`, `dv_10`, `dv_11`, `rl_common`, `rl_dv10`, `rl_dv11_ext`, `ms_chain`) into a
  scratch folder with a fixed list of edits (`HV_EDITS`). Every edit must match the live text exactly once or the run
  stops, so a future change to the live scripts can't be skipped silently. It also wraps `readRDS()` so every data file
  is cut to the as-of date.
* `hv_01_snapshot.R S W OUT [asof|live]`: one snapshot, written to `OUT/hv_S_wWW.rds` (meta, redraft, dynasty, lg), with
  its EWMA state in `OUT/../state/S/`. Run from the dynasty model folder (`Football2_Dynasty`). About 15 seconds of model time.
  Week W needs week W-1 of the same season first (the state).
* `hv_02_track_record.R SNAP OUT`: scores every snapshot against what happened next.
* `hv_03_site_data.R SNAP SCORED SITE`: writes the site files `data/history/index.json` and `values.json`.
* `run_chain.sh DYN OUT S LAST_WEEK`: one season, weeks in order.
* `run_backfill.sh`: the whole thing, seasons in parallel (one `run_chain.sh` each), weeks in order. The 2026-11-29 rebuild
  (186 snapshots, 8 seasons at a time) took 13 minutes.

### Proof it is the live model

`hv_01_snapshot.R 2026 10 OUT live` (no date cut, live depth-chart path) reproduces the live 2026 week-10 boards
(`dv_v4_board.csv`, `dv_ros_2026_board.csv`) exactly: 567 of 567 players, identical value and rank. In the default
as-of mode the 2026 week-10 board differs only through the depth chart / roster week timing above.

## Edits that are not about information

* Replacement pool: the live rule needs 6+ games played, and before week 10 nobody may have 6. The history uses
  min(6, max(1, floor(0.6 x W))) games, which is 6 from week 10 on, so the live board is unchanged.
* The weekly stats cache starts in 2006, so 2016-2018 snapshots were fit on fewer seasons than today's model.

## Known leaks and limits (documented, not fixable)

* **Model design hindsight**: which inputs the model uses was decided in 2026 after seeing these seasons.
* **Stat corrections**: nflverse stats include official corrections made after the games.
* **Team codes** are today's (LV for the 2016 Raiders, LA for the 2016 Rams).
* **Board population**: like the live board, a player is listed only once he has played a game that season, so a
  star who misses week 1 is missing from that week's board.
* **No rookie picks**: we have no mock drafts from those years, so pick values are not in the history.
* **League**: the reference league of the weekly archive (12 teams, superflex, 2 RB / 3 WR / 1 TE, no flex, full PPR).

## Outputs

* `snapshots/hv_S_wWW.rds`: the raw snapshots (the weekly refresh reads them from here and adds one each Tuesday)
* `state/S/cppg_state_S_1_1_4_0-0-0-0.csv`: the EWMA state per season (the next 2026 week smooths against it)
* `METHOD`: the method these files were built with
* `values/values_S.csv`: every snapshot's redraft and dynasty values, one file per season
* `hv_track_record_by_snapshot.csv`, `hv_track_record_summary.csv`: the scores

## Every Tuesday

`weekly_refresh/refresh.sh` step H (after the archive) copies this folder from `origin/main` into `Weekly_Refresh/history`,
builds the new week's as-of snapshot, rescores the track record, rebuilds the CSVs and the site's `data/history`, and pushes
the new snapshot back here. It runs only once the site has `/value-history/`, and a failure there never stops the refresh.
