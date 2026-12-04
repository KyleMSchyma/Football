# Conformal prediction: honest ranges for rookie tiers, PPG and value (2026-12-04)

> **UPDATE 2026-12-04: the Proj. PPG likely range is LIVE** (Kyle: "add it to the site for each prospect"). Every
> Proj. PPG on the pre-draft board, post-draft / Adjusted / 2027 mock rows and the Custom Mock shows an 80% range under
> it. `cf_05_site_ranges.py` builds the table (per position x projection third, smoothed between thirds) from the
> out-of-class Proj. PPG history, checks it (`out/cf_site_range_check.csv`: LOCO pre 80.6%, post 81.4%; past-only 83% /
> 81%) and writes the site's `shared/ppg-range.js`. Rerun it if pd_13 / pd_14 change. Tier sets and value ranges stay
> research only.

Kyle asked to learn conformal prediction (item 3 on the learning list, after probability calibration in PR #77 and
hierarchical Bayes in PR #78) before anything goes live. **Nothing on the site or in the weekly refresh changed.**
Everything here is checked out of sample on past draft classes: no player's range was built with his own outcome.

## Short answer

- **Conformal ranges work as promised on every rookie projection we tried.** An "80% range" built this way contained the
  real result 80-82% of the time for the live Proj. PPG column and the live rookie value, in both the leave-one-class-out
  test and the strict "past classes only" test. A plain bell-curve range (projection +/- 1.28 standard deviations) missed:
  78% for PPG and only 45-51% for rookie value, because rookie outcomes are skewed (69% of rookies realize zero value).
- **"80% on average" is not "80% for everyone".** One width for all players covers 95% of low projections but only
  67-70% of the top ones (PPG), and 44-70% of the top two fifths for value. Giving each position and projection band its
  own cut points (a "Mondrian" conformal range) brings every band and every position back to 80-84%. That is the version
  to use if ranges ever go on the site.
- **Tier prediction sets are honest but wide.** For any rookie with a real chance (P(any tier) 15-70%), the 80% set
  holds 3 of the 4 tiers ("Starter to Bench", "Elite to Flex"). Only sure busts get one tier. The site's tier odds
  (already well calibrated, PR #77) say more than a set does, so **sets are not recommended for display.**
- **The simplest set looks perfect and is useless.** It hits 80% overall by saying just "Bench" for 90% of drafted players, and
  covers only 20% of players who actually reached a tier. Asking for coverage **within each actual tier**
  ("label-conditional") fixes that: ~80% of real Elite, Starter and Flex players are covered.
- **Bonus: set size is a fair way to compare models.** At the same guaranteed coverage, the PR #78 Bayesian pre-draft
  model needs 10-40% smaller sets than the live pre-draft model (e.g. 2.2 vs 3.5 tiers at 95%); post-draft they tie in
  LOCO. Same verdict as PR #78's Brier scores, reached a completely different way.
- **Recommendation:** research only. If Kyle wants ranges on the site later: an 80% Proj. PPG range (position x projection
  band) and a "0 to X" value range are ready to build (R87); keep tier odds as they are (A143); add conformal set size
  and coverage to the 2024-class check (R88).

![How it works](cf_plot_how_it_works.png)

## The idea in plain words (for explaining it to anyone)

Every model is wrong by some amount. Conformal prediction doesn't try to guess *how* wrong from theory; it **looks at how
wrong the model actually was** on players it had never seen, and uses that.

1. **Collect past misses.** For 1,011 drafted players (2010-2023), we have the Proj. PPG a model made *without* seeing
   that player's class, and what he actually scored. Actual minus projected = the miss.
2. **Find the cut points.** Line the misses up. 10% of them were worse than -5.8 PPG, and 10% better than +3.7 PPG.
3. **Use the same cut points on new players.** A rookie projected for 10.0 PPG gets 4.2 to 13.7. If the new class is
   like the old ones, 80% of players land inside their range.

That is the whole method. It promises coverage **with no bell curve, no assumption about the model, and only one
assumption about the data: future players are "exchangeable" with past ones** (the next class isn't a different sport).
Its fine print: the promise is *on average over players*, not for each player, and not for each group unless you
calibrate within that group (see "Who gets covered?" below).

Actuarial link: it is the same idea as setting a reserve margin from the empirical distribution of past reserve errors
(run-off triangles), rather than from a normal-distribution formula. Mondrian conformal (cut points per group) is the
same move as rating cells: you don't price a 19-year-old driver with the average driver's loss distribution.

**For tiers** the "miss" is a score of how surprised the model was by the real tier (for example 1 - P(real tier)). Find
the 80% cut point of past surprises, then give a new player every tier that would surprise the model less than that.

## What was tested

**Tier sets** (`cf_01_tier_sets.py`): the out-of-sample tier odds from PR #75 / #78 (same players and folds), live models
and the Bayesian full-pooling model. Post-draft: 1,108 drafted players (LOCO 2010-23) / 558 (rolling 2017-23).
Pre-draft: 6,262 college prospects (LOCO) / 3,260 (rolling). Two designs: **LOCO** (calibrate on every other class) and
**Rolling** (calibrate only on earlier classes' rolling odds: strictly no future information).

| Method | What a set is |
|---|---|
| No conformal (raw) | add tiers, most likely first, until the model's own odds reach 80% |
| Simplest (LAC) | every tier with 1 - P(tier) under the cut point |
| Adaptive (APS) | add tiers from most to least likely until the probability added reaches the cut point |
| Ordinal | same, but the set must be a run of adjacent tiers ("Starter to Bench", never "Elite or Bench") |
| Ordinal, cut per position | Mondrian: a separate cut point for QB, RB, WR, TE |
| Label-conditional | a separate cut point for each *actual* tier, so real Elites are covered ~80% too |

**Ranges** (`cf_02_ranges.py`): (a) the live **Proj. PPG** board column (pd_13, 3-year PPG, mixed version) for 1,011
drafted players 2010-23 with 1+ NFL game, out of class; (b) the live **rookie value** (dv_13 tier method) vs realized
value (discounted points over replacement, seasons to 2025) for 526 drafted players 2016-22 (from the points-projection
research, PR #33), on log(1 + value). Methods: bell curve (not conformal), one width, one width per position, scaled by
projection, scaled + skew-aware, per projection fifth, per position x projection third, conformalized quantile
regression (CQR). Designs: LOCO and past classes only.

## Results: tier sets

![Tier set coverage](cf_plot_tier_coverage.png)

Post-draft, live odds, 80% target (`out/cf_tier_summary.csv`):

| Method | LOCO coverage | Avg tiers in set | Coverage of players who hit a tier | Rolling coverage / size / hits |
|---|---|---|---|---|
| No conformal (raw) | 87% | 1.5 | 47% | 87% / 1.5 / 48% |
| Simplest (LAC) | 80% | 1.0 | 20% | 79% / 1.1 / 23% |
| Adaptive (APS) | 90% | 2.0 | 58% | 90% / 2.3 / 63% |
| Ordinal | 89% | 2.0 | 62% | 89% / 2.3 / 64% |
| Ordinal, cut per position | 90% | 2.0 | 63% | 89% / 2.2 / 64% |
| Label-conditional | 94% | 2.2 | 81% | 95% / 2.7 / 87% |

- Every conformal version keeps the promise (at least 80%) in both designs, including the strict rolling one.
- Adaptive and ordinal sets **over-cover (~90%)**: with only 4 tiers, a set can't hold "part of a tier", so it jumps from
  too small to bigger than needed. (A randomized version would land exactly on 80% by flipping a coin on the last tier;
  fine for theory, wrong for a website.)
- Pre-draft at 95%: simplest sets say "Bench" for everyone (96% of college prospects never hit, coverage of hits 6%);
  label-conditional covers 98% of hits but needs 3.5 tiers on average with the live model.

![Who gets covered](cf_plot_tier_by_actual.png)

**Who gets covered?** Split by the tier players actually reached, only label-conditional sets cover ~80% of real Elite
(81%), Starter (80%) and Flex (81%) players. The ordinal set covers only 35% of real Elites: of the 71 real Elites it missed,
47 had the set "Starter to Bench" and 18 "Flex or Bench" (players the model rated as likely misses). This is the most useful lesson of the tier
part: **a coverage promise is only as good as the group it is made for.**

![Set size by odds](cf_plot_tier_set_size.png)

**Why sets are not worth showing:** set size follows the model's odds. Under 5% any-tier chance: 1 tier (Bench).
15-70%: about 3 tiers. That is the honest width of a rookie's outcome, and the odds bars already show it more precisely.

![Model sharpness](cf_plot_model_sharpness.png)

**Comparing models with conformal sets:** at the same promise, a sharper model needs fewer tiers. Pre-draft Bayesian
full pooling (PR #78): 1.5 / 1.8 / 2.2 tiers at 80 / 90 / 95% (LOCO) vs live 1.7 / 2.8 / 3.5, with the same coverage;
rolling 1.6 / 2.3 / 3.0 vs 2.0 / 3.1 / 3.9. Post-draft LOCO ties (2.3 vs 2.2 at 80%); rolling slightly smaller (2.3 vs
2.7). Independent confirmation of PR #78.

## Results: PPG and value ranges

![Range coverage](cf_plot_range_coverage.png)

80% ranges (`out/cf_range_summary.csv`; "score" = interval score: width + 10 x each miss's distance outside, lower better):

| Method | PPG LOCO: coverage / avg width / score | PPG past only | Value LOCO: coverage / score | Value past only |
|---|---|---|---|---|
| Bell curve (not conformal) | 78% / 9.7 / 14.0 | 78% / 14.1 | **45%** / 280 | **51%** / 286 |
| One width | 81% / 10.1 / 14.0 | 82% / 14.0 | 80% / 560 | 80% / 566 |
| One width per position | 81% / 10.1 / 13.2 | 81% / 13.3 | 80% / 571 | 76% / 556 |
| Scaled by projection | 80% / 10.1 / 13.2 | 80% / 13.3 | 80% / 526 | 76% / 492 |
| Scaled, skew-aware | 80% / 9.2 / 12.8 | 81% / 12.9 | 80% / 172 | 82% / 140 |
| Per projection fifth | 81% / 9.6 / 13.1 | 82% / 13.4 | 82% / **165** | 84% / 153 |
| **Per position x projection third** | 82% / 9.5 / **12.8** | 81% / 13.4 (1% open) | 83% / 211 | 83% / 214 (5% open) |
| Quantile regression (CQR) | 78% / 8.9 / 12.9 | 79% / 13.8 | 82% / 186 | 87% / 179 |

"Open" = too few past players in that cell to promise anything, so conformal honestly returns an unbounded range.

![Coverage by projection band](cf_plot_range_by_band.png)

**Conditional coverage** (by fifth of the projection, LOCO): one width covers 95% of the lowest PPG projections but 67%
and 70% of the top two fifths; the bell curve is worse (63-68%). By position, one width covers QBs only 51% (QB misses are
bigger) and TEs 94%. Per position x projection third: QB 80%, RB 82%, TE 81%, WR 82%; every band 80-84%. For value, the
per-fifth version holds 80-83% in every band; skew-aware scaling holds overall but only 58-61% at the top.

**What a value range looks like** (`out/cf_value_multipliers.csv`): the 80% low end is **0 in every band**, because even
in the top fifth of projected value 24% of rookies realized nothing (55-90% in the lower bands). The high end is about 2.8x
the projection for the top fifth. So the honest one-liner for a rookie pick is "anywhere from 0 to about 3x the price".

![Coverage class by class](cf_plot_coverage_by_class.png)

**Class by class:** the promise holds on average; a single class wanders (PPG 69-93%), mostly inside what luck alone
produces with ~75 players. Kyle should expect a single class to land 70-90% even when the method is right.

## What the 2027 board would look like (illustration only)

![2027 board](cf_plot_2027_board.png)

`out/cf_2027_board.csv`: the 93 mock-drafted 2027 prospects with live odds, the 80% ordinal and label-conditional tier
sets and an 80% Proj. PPG range (calibrated on all 2010-23 drafted players). Examples: Jeremiah Smith (WR, #2) projected
17.2 PPG, range 11.3-22.5, tier set "Elite" (the only single-tier set above Bench). Drew Mestemaker (QB, #3) 15.5,
range 9.6-19.4, "Elite to Flex". Average PPG range width 9.8 PPG. Ordinal sets across the board: 35 Bench, 28 Flex or
Bench, 21 Starter to Bench, 8 Elite to Flex, 1 Elite.

## Caveats

- **Exchangeability** is the one assumption. A rule or era change (new CBA, a passing boom) would break it until new
  classes are in the calibration set; the strict past-only design is the guard and it held.
- **Steps at band edges:** per-band ranges jump at the cut points (QB Chambliss, 12.2 projected, gets 1.5-16.4; QB
  Sellers, 13.1, gets 7.2-17.0 because he crosses into the top QB third). A live build should smooth this (blend the
  neighbouring bands, or use skew-aware scaling within position, which scored almost as well).
- Coverage is marginal (over players), not a per-player probability; small cells (TE top third, past-only design) can
  return open ranges.
- The PPG target counts players with 1+ NFL game (as the live column does); value covers 2016-22 drafted players only.
- Tier odds and the value backtest come from earlier research files (PR #75, #78, #33), not re-fit here; the post-draft
  live odds are the cloud ordinalNet rerun of the live ladder (PR #75), as in PR #77 / #78.
- Many methods were compared on the same data; the 2024 class is the clean confirmation (R88).

## Files

- `cf_common.py`: score functions (LAC, APS, ordinal), conformal quantile, set builders, loaders.
- `cf_01_tier_sets.py`: tier sets, every method x variant x design x level. `out/cf_tier_summary.csv` (+ by position,
  actual tier, class, odds band). The per-player file (`out/cf_tier_players.csv.gz`, 15 MB) is regenerated by the script
  (20 seconds) and is not committed.
- `cf_02_ranges.py`: PPG and value ranges, every method x design x level. `out/cf_range_*.csv`, per player
  `out/cf_range_players.csv.gz`.
- `cf_03_2027.py`: 2027 board illustration and value multipliers. `cf_04_charts.py`: all charts.
- `cf_05_site_ranges.py [site folder]`: LIVE likely-range table + coverage check; writes `<site>/shared/ppg-range.js`.
- `data/rookie_value_backtest.csv`: predicted (dv_13 tier method) and realized rookie value, from PR #33's backtest.
- Python 3.13, pandas, numpy, scipy, statsmodels (quantile regression), matplotlib. Run from this folder:
  `python3 cf_01_tier_sets.py && python3 cf_02_ranges.py && python3 cf_03_2027.py && python3 cf_04_charts.py`.
