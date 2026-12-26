# How accurate is dynasty future value? (research only, 2026-12-20)

Kyle: "Can we backtest the future value of players and how accurate the predictive ability of it is?" and, if it
doesn't do well, "create a predictive model that predicts future scoring similar to that of the rookie model".

Nothing live changed. See RESEARCH_HANDOFF.md (2026-12-20 entries, A178-A180, R116-R119, issue 81).

## Run (from the Football repo root)

    Rscript Trade_Values/research/future_value_backtest/fv_01_backtest.R     # live values vs what happened (~20 s)
    Rscript Trade_Values/research/future_value_backtest/fv_02_challenger.R   # rookie-style challenger (~30 s)
    Rscript Trade_Values/research/future_value_backtest/fv_03_hybrid.R       # hybrid + three-way comparison (~20 s)
    Rscript Trade_Values/research/future_value_backtest/fv_04_cv_cutoff.R    # cross-validated years cutoff
    Rscript Trade_Values/research/future_value_backtest/fv_05_cv_inputs.R    # cross-validated inputs, then years (~1-3 min)

`fv_features.R` (season table and inputs) is shared by fv_02 and fv_03.

Inputs: `Trade_Values/history/values/*.csv` and `snapshots/*.rds` (point-in-time values, every Tuesday 2016-2026).
Weekly points: the PC cache `../Football2/cache/nfl_weekly_raw.rds` if present, otherwise nflverse release CSVs
downloaded to `cache/` (not committed), plus the nflverse players file (age, draft pick) for the challenger.

## Target

Same as the published track record (hv_02) and dv_11: rest of season + next 5 seasons of
max(PPG - replacement, 0) x games, discounted 15% a year, full PPR, reference league. Complete windows = snapshot
seasons 2016-2020; single future seasons are scored wherever the season is over (2016-2024).
"Offseason" = the final-week snapshot of each season; "week 9" = mid-season. Naive = this season's PPG over
replacement x games share, no aging, no survival.

## Headline results

| | Live | Rookie-style challenger | Naive |
|---|---|---|---|
| 5-season Spearman, offseason, all players | .619 | .617 | .622 |
| 5-season Spearman, players who scored or naive > 0 | .480 | .502 | .315 |
| 5-season Spearman, top 100 | .586 | .623 | .477 |
| 5-season Spearman, week 9 | .690 | - | .619 |
| Predicted / actual, offseason | .98 | 1.07 | - |

* Calibrated by decile, tier (except ranks 25-48: ~.80), age band and future season.
* Full-board Spearman is misleading here: ~80% of naive and actual values are exactly 0 (c7, c8, chart 4).
* Within 10% in value = 51% chance the higher one scores more; 2x gap = 74% (q6).
* Challenger: ties overall, better at the top (top 100 in 5 of 5 seasons), over-values deep players and years 4-5.

## Files (out/)

q1-q9 = live backtest tables, c1-c8 = challenger tables, fv_charts_1-4.png = charts. `*.rds` player-level files are
rebuilt by the scripts and not committed.

## Hybrid and three-way comparison (fv_03, Kyle "Do the hybrid then let's compare all 3")

Hybrid = dv_11's formula with a direct PPG regression (adds games share, prior-season PPG / games, opportunity share,
pick x early career) and live chain games. "Hybrid yrs 1-2" uses the new inputs (PPG and games) for future seasons 1-2
and live for 3-5. 5-season Spearman, 2016-2020 offseason:

| | producing | top 100 | all | pred/actual |
|---|---|---|---|---|
| live | .480 | .587 | .619 | .96 |
| rookie-style challenger | .502 | .624 | .617 | 1.05 |
| hybrid | .499 | .626 | .620 | 1.03 |
| hybrid yrs 1-2 | .509 | .640 | .626 | 1.00 |

Hybrid yrs 1-2 vs live: top 100 +.053 (CI .031-.075), producing +.029 (CI .013-.043), 5 of 5 seasons; 3-season windows
2016-2022 better in 7 of 7 (h8). The years split was chosen after seeing h4: confirm as more windows complete.

## Cross-validated cutoff (fv_04, 2026-12-25)

The "yrs 1-2" split was picked after seeing h4. Here the cutoff k (hybrid + games for future seasons 1..k, live after)
is chosen by nested leave-one-season-out: picked on four snapshot seasons, scored on the fifth.

| 5-season Spearman | k=0 (live) | 1 | 2 | 3 | 4 | 5 | nested CV |
|---|---|---|---|---|---|---|---|
| top 100 | .587 | .623 | .640 | .645 | .647 | .643 | .645 |
| producing | .480 | .502 | .509 | .510 | .510 | .506 | .507 |

* Chosen k: top 100 = 4 in four folds, 3 in one; producing = 4 in three folds, 3 and 2 in one each.
* Nested CV vs live: top 100 +.058 (CI .026-.090), producing +.027 (CI .005-.049).
* Nested CV vs k=2: +.005 and -.002, both CIs include 0. The data support using the hybrid for early seasons, but do
  not separate k=2 from k=3 or 4.
* Pred/actual by k=0..5: .96 / .97 / 1.00 / 1.02 / 1.05 / 1.07 (k=2 best calibrated).
* Walk-forward (3-season window, only finished windows): k = 2, 2, 3 for 2020-2022; beat live in 3 of 3.
* Limits: five overlapping outcome windows; CIs resample players, not seasons; the hybrid's inputs were also chosen
  after seeing results on these seasons, which this does not correct. Tables: out/cv1-cv3.

## Cross-validated inputs, then years (fv_05, 2026-12-25)

128 input sets; on four seasons pick the inputs (at k=5) then the years, score the fifth.

| 5-season Spearman | live | all inputs, k=2 | inputs then years (CV) | both at once (CV) |
|---|---|---|---|---|
| top 100 | .587 | .640 | .649 | .654 |
| producing | .480 | .509 | .512 | .510 |

* All folds, both boards: drop PPG two seasons ago; keep games share, last season, opportunity, age, experience, draft.
* With those inputs, k=0..5 top 100: .587 / .622 / .644 / .650 / .651 / .648. Final CV pick k=4 (top 100), 3 (producing).
* Pred/actual by k: all .96 / .97 / .99 / 1.01 / 1.03 / 1.05; top 12 1.05 / 1.04 / 1.05 / 1.08 / 1.11 / 1.15.
  Ranks 25-48 stay under-valued (.80-.84, issue 81). RMSE is lowest at k=4 (50.0 vs 50.3 at k=3).
* Approved by Kyle 12-25, not yet built (A181, necessary to-do in the handoff section 9): the new inputs with k=3. A judgement made after seeing these tables (rank score within .001 of
  k=4, better total and top-12 calibration), not the strict CV pick.
* Limits: the seven candidate inputs came from the earlier look at these seasons; five overlapping outcome windows;
  the gain over the old inputs (~.01) was not significance-tested. Tables: out/cv4-cv6.
