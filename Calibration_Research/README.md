# Are the tier odds calibrated? (research, 2026-12-04)

Kyle picked "probability calibration" from a list of techniques beyond the PA/ATPA courses and wanted to learn it before
anything goes live. **Research only: no model, value, grade or site number changed.**

Question: when the site says a player has a 30% chance of an Elite season, do about 30% of such players actually get one?
And if not, does a small "recalibration" layer fix it without hurting anything else?

## Short answer

- **Yes, the odds the site shows are well calibrated.** Pre-draft odds for the full college pool, post-draft and mixed
  odds for drafted rookies, and the veteran next-season odds all sit close to the "said = happened" line. Average
  predicted rates are within 1-2 points of actual rates on the larger tests, and the miscalibration part of the Brier
  score is 0-2% of the know-nothing score (the sorting skill is 7-43%).
- **Three small, real patterns:**
  1. **Elite odds for the very top rookies run a bit high** (post-draft and mixed, calibration slope 0.72-0.80, 95% CI
     below 1). The top tenth of mixed Elite odds averaged 53% and 41% happened (LOCO; strict rolling: 50% vs 44%). Draft
     slot alone does the same, a little less (47% vs 42%). Starter+ and Flex+ are fine.
  2. **The veteran blend is slightly too timid** (slope 1.11-1.20, CI above 1 for Starter+ and Flex+): its high odds
     could be a bit higher and its low odds a bit lower. This is a known side effect of averaging two forecasts (the
     live odds are 50% engine + 50% last-finish table): the recalibrated engine has slope 0.95-1.00 and the table 1.00-1.13,
     and the average of the two lands at 1.11-1.20. Veteran TE Elite odds run high
     (5.4% said, 3.9% happened, 25 events).
  3. **Raw pre-draft odds are about 35% too low for players who end up drafted** (known since 11-12): they include the
     chance of not being drafted. `PreDraft_Model/pd_11_drafted_calibration.R` already applies a Platt map for pick pricing
     and the Value column, which is exactly the textbook fix. The 2027 board's pre-draft odds are pool odds and are
     calibrated for that question.
- **No recalibration layer reliably helps** when fit out of sample. Shift and Platt maps move scores by -1.6% to +2% (all
  CIs cross 0 or point to worse); isotonic and per-position Platt usually hurt (up to +10% worse in the strict rolling
  test) because they chase noise in a few hundred players. The best case (Platt on pre-draft odds for drafted players,
  LOCO) is -1.6% [-3.9%, +0.6%].
- **Recommendation: change nothing live.** Keep watching the top-rookie Elite odds after the 2024 class is scored (R85).

## The ideas in plain English (for explaining to anyone)

- **Calibration** = "when you say 30%, it happens about 30% of the time." A weather forecaster is calibrated if it rains
  on about 3 in 10 of the days she says 30%. It is a different question from **sorting** (are the players with higher
  odds more likely to hit?). A model can sort well and still state the wrong numbers, or state honest numbers and sort badly.
- **Reliability diagram** (`plot_00_concept.png`): put players in 10 equal-size groups by their predicted odds, then plot
  the group's average prediction (x) against how often the group actually hit (y). On the dashed diagonal = calibrated.
  Above it = the model was too low; below it = too high. The ATPA Module 4 **lift chart** uses the same 10 groups but
  compares hits with a random group (sorting); the reliability diagram compares hits with the prediction (honesty).
- **Calibration-in-the-large (intercept)**: is the model right on average? 0 is perfect; above 0 means the odds are too
  low overall.
- **Calibration slope**: fit "actual ~ a + b x model's log-odds". b = 1 is perfect. **b below 1 = too extreme** (high odds
  too high, low odds too low: over-confident). **b above 1 = too timid** (everything squeezed toward the middle).
- **ECE (expected calibration error)**: the average gap, in percentage points, between said and happened across the 10 groups.
  Easy to explain, but noisy with small groups.
- **Brier decomposition** (Murphy): Brier score = *reliability* (miscalibration, lower is better) - *resolution* (sorting
  skill, higher is better) + *uncertainty* (how hard the question is, the same for every model). It tells you whether a
  model's errors come from wrong numbers or from weak sorting.
- **Recalibration** = a tiny second model that maps the model's odds to corrected odds without changing the order of
  players. **Platt scaling** = 2 numbers (logistic regression on the model's log-odds: fixes both average and spread).
  **Isotonic regression** = any staircase that only goes up (fixes any shape, but needs lots of data and overfits small
  samples). A map must always be fit on different data than it is judged on, or it looks perfect by construction.

## Set-up

- **Predictions** (all already in the repo, all out-of-sample):
  - Pre-draft: `PreDraft_Model/pd_<POS>_oof.csv`, the live model per position (QB/RB enet, WR 5-input GLM, TE ensemble),
    scored on every draft-eligible college player ("pool") and on drafted players only.
  - Draft slot only, post-draft, mixed (site default): `PostDraft_Model/exp_top_n_vs_slot/tn_rolling_player_odds.csv`
    (strict rolling) and `tn_player_odds.csv` (LOCO).
  - Veterans: `Trade_Values/research/vet_tier_odds/vt_preds.csv`; the live blend is rebuilt exactly as `dv_16a` does
    (engine recalibrated on earlier seasons, 50/50 with the last-finish table), seasons 2021-2025.
- **Tests**: *Strict rolling* (rookie class Y predicted by a model trained on classes <= Y-3; 2016-2023, 615-635 drafted,
  3,703 pool) is the honest headline. *LOCO* (leave one class out, 2010-2023; 1,049-1,108 drafted, 6,262 pool) has
  more data but uses later classes. Veterans: each season predicted from earlier seasons only (3,069 player-seasons).
- **Events** (cumulative): Elite = QB8/RB8/WR12/TE6, Starter+ = top 16/16/24/12, Flex+ = top 24/24/36/18. Rookies: best
  season in NFL years 1-3; veterans: next season.
- **Uncertainty**: 1,000-draw (assessment) and 2,000-draw (recalibration) cluster bootstraps over draft classes (rookies)
  or players (veterans, only 5 seasons).
- Scripts: `cal_common.py` (loaders, maths), `cal_01_assess.py`, `cal_02_recalibrate.py`, `cal_03_gain_chart.py`.
  Run in this folder with Python 3 (numpy, pandas, matplotlib, scikit-learn).

## Step 1: how calibrated are the odds? (`cal_metrics.csv`, `cal_metrics_by_position.csv`, `cal_bins.csv`)

| Model (test) | Event | n | Said | Happened | Intercept [95%] | Slope [95%] | ECE | Brier skill |
|---|---|---|---|---|---|---|---|---|
| Pre-draft, pool (LOCO) | Elite | 6,262 | 1.7% | 1.7% | +0.01 [-0.29, +0.27] | 0.94 [0.84, 1.07] | 0.2 pts | .137 |
| | Flex+ | 6,262 | 4.3% | 4.3% | -0.02 [-0.12, +0.08] | 1.00 [0.92, 1.08] | 0.2 pts | .246 |
| Pre-draft, pool (rolling) | Elite | 3,703 | 1.5% | 1.9% | +0.31 [+0.04, +0.57] | 0.91 [0.70, 1.22] | 0.6 pts | .124 |
| | Flex+ | 3,703 | 4.2% | 4.4% | +0.05 [-0.07, +0.16] | 0.98 [0.85, 1.11] | 0.4 pts | .236 |
| Pre-draft, drafted only (LOCO) | Elite | 1,049 | 6.6% | 10.2% | +0.59 [+0.23, +0.92] | 0.52 [0.37, 0.72] | 3.6 pts | .084 |
| | Flex+ | 1,049 | 16.3% | 24.5% | +0.71 [+0.56, +0.85] | 0.54 [0.43, 0.64] | 8.2 pts | .108 |
| Draft slot (LOCO) | Elite | 1,108 | 10.0% | 9.9% | -0.00 [-0.28, +0.26] | 0.93 [0.80, 1.10] | 2.1 pts | .193 |
| | Flex+ | 1,108 | 23.9% | 23.8% | -0.00 [-0.16, +0.15] | 0.95 [0.86, 1.06] | 3.4 pts | .292 |
| Post-draft (LOCO) | Elite | 1,108 | 9.7% | 9.9% | +0.03 [-0.29, +0.30] | 0.78 [0.67, 0.91] | 2.6 pts | .180 |
| | Flex+ | 1,108 | 23.3% | 23.8% | +0.04 [-0.11, +0.20] | 1.06 [0.97, 1.18] | 3.3 pts | .305 |
| Mixed (LOCO) | Elite | 1,108 | 10.6% | 9.9% | -0.10 [-0.42, +0.18] | 0.80 [0.70, 0.93] | 3.0 pts | .189 |
| | Starter+ | 1,108 | 17.4% | 17.2% | -0.02 [-0.15, +0.13] | 0.95 [0.85, 1.06] | 2.7 pts | .267 |
| | Flex+ | 1,108 | 24.4% | 23.8% | -0.05 [-0.19, +0.09] | 1.06 [0.98, 1.15] | 3.2 pts | .313 |
| Mixed (strict rolling) | Elite | 635 | 9.4% | 11.2% | +0.28 [-0.01, +0.54] | 0.73 [0.58, 0.95] | 3.4 pts | .194 |
| | Starter+ | 635 | 16.2% | 18.4% | +0.22 [+0.03, +0.40] | 0.90 [0.78, 1.07] | 3.0 pts | .262 |
| | Flex+ | 635 | 23.4% | 24.9% | +0.12 [-0.05, +0.30] | 1.05 [0.97, 1.15] | 2.8 pts | .317 |
| Veteran engine, raw | Flex+ | 3,069 | 12.0% | 15.0% | +0.38 [+0.24, +0.52] | 1.21 [1.10, 1.32] | 3.4 pts | .380 |
| Veteran live blend | Elite | 3,069 | 5.7% | 5.1% | -0.15 [-0.37, +0.04] | 1.11 [0.96, 1.27] | 0.9 pts | .228 |
| | Starter+ | 3,069 | 10.3% | 10.0% | -0.04 [-0.19, +0.09] | 1.17 [1.06, 1.28] | 0.9 pts | .356 |
| | Flex+ | 3,069 | 15.4% | 15.0% | -0.06 [-0.18, +0.07] | 1.20 [1.10, 1.31] | 1.9 pts | .448 |

Full table (every model x test x event, with reliability / resolution / uncertainty): `cal_metrics.csv`.

![concept](plot_00_concept.png)
![pre-draft](plot_01_reliability_predraft.png)
![rookies rolling](plot_02_reliability_rookies_rolling.png)
![rookies LOCO](plot_03_reliability_rookies_loco.png)
![veterans](plot_04_reliability_veterans.png)
![slope and intercept](plot_05_slope_intercept.png)
![Brier decomposition](plot_06_brier_decomposition.png)
![by position](plot_07_by_position.png)

What the charts show:

- **Pre-draft pool** (plot 01 left): on the line at every level. The model was built to answer "will this college player
  ever become a fantasy starter?" and it answers that honestly.
- **Pre-draft, drafted only** (plot 01 right): the curve sits above the line, most at the bottom: drafted players with
  weak college numbers had 0-3% odds but hit Flex+ 9-15% of the time, because being drafted is itself good news the
  pre-draft model can't see. This is why pd_11 exists.
- **Rookies after the draft** (plots 02-03): Flex+ and Starter+ hug the line. Elite bends under it at the top: the top
  tenth of mixed Elite odds said 53%, 41% happened (LOCO); 50% vs 44% (rolling). One-tenth of 1,108 is ~111 players, so
  this is about a dozen fewer Elite seasons than promised. In the strict rolling test the whole curve sits a little above
  the line (odds ~10-20% low overall), because the newest classes hit slightly more often than the older classes the
  models trained on; LOCO, which sees all eras, is centered.
- **Veterans** (plot 04): the raw engine was too low (said 12%, 15% happened for Flex+), which is why the live model already
  recalibrates it (a Platt map, refit each year in dv_16a). The live blend is centered; its slope above 1 shows up as the
  top bins landing a little above the line (Flex+ said 71%, 73% happened; 41% vs 46%).
- **Brier decomposition** (plot 06): miscalibration is a sliver everywhere except pre-draft-on-drafted (reliability
  0.044 of uncertainty vs resolution 0.14). For the site's odds, almost all of the remaining error is sorting, not honesty.
- **By position** (plot 07): pre-draft pool is centered at every position. Mixed LOCO is within ~10% at every position;
  the strict rolling view has RB and WR odds 15-30% low and TE 6-20% high (small samples: 8-58 events per cell). Veteran
  TE odds run high (Elite ratio 1.39, Starter+ 1.18). Most per-position slope CIs include 1.

## Step 2: does a recalibration map help? (`cal_recal_scores.csv`, `cal_recal_bootstrap.csv`, `cal_recal_maps.csv`)

Ranked probability score (RPS = average of the three Brier scores; lower is better), each map fit out of sample:

| Model (test) | As is | Shift | Platt | Platt per position | Isotonic |
|---|---|---|---|---|---|
| Pre-draft pool (rolling, 2019-23) | .0233 | -0.7% [-1.9, +0.2] | +2.0% | +3.0% * | +3.1% * |
| Pre-draft pool (LOCO) | .0230 | +0.1% | +0.2% | +1.4% * | +2.2% * |
| Pre-draft drafted (rolling, 2019-23) | .1296 | +2.6% | +42% * (unstable) | +87% * | +0.7% |
| Pre-draft drafted (LOCO) | .1270 | +0.3% | **-1.6% [-3.9, +0.6]** | -0.3% | -1.5% [-3.4, +0.7] |
| Draft slot (rolling) | .1018 | +0.5% | +1.0% | +12% * | +7.6% * |
| Post-draft (rolling) | .1031 | +1.2% | +2.0% * | +9.9% * | +8.7% * |
| Post-draft (LOCO) | .1017 | +0.2% | -0.1% | +2.1% * | +0.2% |
| Mixed (rolling) | .1022 | +1.2% | +2.1% * | +9.6% * | +9.5% * |
| Mixed (LOCO) | .1006 | +0.1% | -0.0% | +2.2% * | +1.4% |
| Veteran blend (2022-25) | .0553 | +0.7% * | +0.5% | +0.7% | +2.5% * |

\* 95% CI excludes 0. Negative = better. Full CIs in `cal_recal_bootstrap.csv` and plot 08.

![gain](plot_08_recal_gain.png)
![before and after](plot_09_recal_before_after.png)
![maps](plot_10_maps.png)

What this shows:

- **Fixing the shape is not the same as fixing the score.** Platt does straighten the Elite curve (mixed LOCO Elite ECE
  3.0 -> 1.6 pts, slope 0.80 -> 0.98; veteran blend slope 1.18 -> 0.93) but RPS barely moves, because miscalibration was
  only a sliver of the error to begin with.
- **Small data punishes flexible maps.** Isotonic and per-position Platt are fit on a few hundred rookies (rolling: as few as
  one older class), so they learn noise; they lose by 8-12% in the strict rolling test. In the rolling pre-draft-on-drafted
  test the first Platt fit had only the 2016 class (~80 drafted players, ~20 hits) and produced wild maps (+42%): the
  classic warning that a 2-number map still needs enough data.
- **Where a map earns its keep** is when the model answers a different question from the one being asked: pre-draft pool
  odds used for drafted players (pd_11). That is the only place it was close to helping here, and it is already in use.
- **Rolling rookies: the shift map also loses**, even though the rolling odds ran ~10-20% low. The level gap moves from
  class to class (later classes hit more), so a correction learned from older classes doesn't carry forward.

## Possible problems, solutions and recommendations

- **Elite odds for the top rookies are over-stated by ~5-12 points.** Effect on users: small (the top tier is still the
  most likely to hit Elite; grades and order are unchanged). A fix (Platt on Elite only, or shrinking Elite odds above
  ~40%) does not show a reliable score gain yet. *Recommendation R85*: after the 2024 class is scored (Jan 2027, with
  R69/R70/R83), re-run `cal_01`/`cal_02` and adopt an Elite-only Platt map for post-draft and mixed only if it then wins
  in both rolling and LOCO.
- **The veteran blend is a little timid** and veteran TE Elite odds run high. A Platt map on the blend (2 numbers per event)
  straightens it but does not lower RPS (+0.5%, n.s.). Revisit with the 2026 season in the annual dv_16a refit (R85).
- **Rolling vs LOCO disagree on the average level** for rookies (rolling 10-20% low). That is era drift, not a model bug;
  the live models are refit on all classes, so the site's 2027 odds are on the LOCO footing.
- **Small samples.** Per-position cells have 8-60 events; per-position conclusions are leads, not findings.
- **Bootstrap CIs for calibration slopes** drop the rare resample where a tiny class set separates perfectly (noted in
  `cal_01`), which can slightly narrow CIs in the strict rolling drafted pre-draft cells.
- **Nothing in this folder feeds the site or the weekly refresh.** No PC copy needed.
