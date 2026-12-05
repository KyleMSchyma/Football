# Week-by-week credibility with a Kalman filter (research only, 2026-12-04)

Kyle's learning item 6: state-space models / Kalman filters, i.e. credibility that updates week by week as games come
in (a "dynamic Bühlmann"). Can a Kalman filter replace or improve the live credible PPG that feeds redraft and dynasty
values?

**Nothing live changed.** Verdict: **keep the live blend.** The live method already *is* a Kalman filter (the special
case where talent never changes during a season). Letting talent drift helps a little late in the season but makes
values jumpier and next-season projections no better; fitting the filter the textbook way (maximum likelihood) puts
too much weight on the current season and is clearly worse for next season. The one useful by-product is an honest
80% range for rest-of-season PPG.

## The method in plain English

Think of every player as having a **true talent level** (points per game he "should" score) that we can't see. Each
game is a noisy look at it: a 20-PPG receiver can score 8 or 35.

A Kalman filter keeps two numbers for each player and updates them every week:

1. **Best guess** of true talent (the credible PPG).
2. **How unsure we are** about that guess (a variance).

Each week it does two steps:

- **Predict:** talent may have moved a little since last week (new role, injury, scheme), so uncertainty grows by a
  fixed amount **q** ("drift").
- **Update:** a new game arrives. The guess moves toward that game's score by a fraction
  **K = uncertainty / (uncertainty + game noise r)**, then uncertainty shrinks. If we're unsure (early season,
  rookie), K is big and one game moves the guess a lot; once we've seen many games, K is small.

Formally (local-level model):

```
true talent   mu_t = mu_(t-1) + eta_t      eta_t ~ N(0, q)      (drift; q = 0 means talent is fixed all season)
weekly points y_t  = mu_t + eps_t          eps_t ~ N(0, r)      (game-to-game noise)
season start  mu_0 ~ N(history PPG, P0)                         (prior = live 3-season + draft-prior history)
update        K = P_pred / (P_pred + r);   m = m_pred + K (y - m_pred);   P = (1 - K) P_pred
```

**The link to what we already do.** The live blend is credible PPG = Z x 2026 PPG + (1 - Z) x history,
Z = n / (n + k1). That is exactly the Kalman filter with **q = 0** and **P0 = r / k1**: the history is worth k1 games.
`kf_01_filter.py` checks this on every player-week since 2016: the two agree to 0.003 PPG (rounding). So the question
is not "Kalman or Bühlmann" but **"should talent be allowed to drift during the season, and how should q, r, P0 be
chosen?"**

What drift changes: with q = 0 every 2026 game counts the same. With q > 0 old games fade, recent games count more:

![weights](charts/kf_c1_game_weights.png)

## What was tested

Same footing as the value stability study (`../value_stability/`, F#43): point-in-time history 2016 week 1 to 2026
week 10 (pre-R32 raw credible PPG, so the history part backs out exactly), weekly points from the snapshot-to-snapshot
change in points, redraft value rebuilt exactly, dynasty value by the F#43 surrogate. **Rolling origin:** every
parameter for season S is fit on seasons before S only. Scored 2018-2025 (rest of season) and 2018-2024 (next season).
Every variant gets the live top-10 anchor; each is shown with and without the live EWMA 0.7 smoothing.

| Variant | What it does |
|---|---|
| Live now | k1 blend + EWMA 0.7 + top-10 anchor (shipped 11-24, A91) |
| Kalman, no drift, MLE | q = 0, r and P0 fitted by maximum likelihood (the "textbook" way: best one-week-ahead fit) |
| Kalman + drift, MLE (same noise) | q, r, P0 fitted by maximum likelihood per position |
| Kalman + drift, MLE (noise grows with level) | same, but game noise r scales with the player's level (a 20-PPG player is noisier than a 6-PPG player) |
| Kalman + drift tuned to ROS | keeps the live prior weight (P0 = r / k1), picks the drift ratio q / r that best predicts rest-of-season PPG |
| Career Kalman | one filter across a whole career: next season starts from last season's end estimate plus an off-season drift; replaces the 3-season history (newcomers start from live history) |

Fitted settings (2026, per position): `kf_params.csv`, `kf_tuned_drift.csv`, `kf_career_params.csv`.

![parameters](charts/kf_c5_parameters.png)

Likelihood fits say the history is worth only **2.2-4.5 games** without drift (live k1: QB 5.9, RB 3.8, WR 3.8,
TE 4.4), and talent drifts **0.45-0.8 PPG per week** (sd). The forecast-tuned drift is much smaller: q / r = 0 for QBs,
0.01 for RBs, 0.0025-0.005 for WR/TE (with r = 60: about 0.8 PPG a week for RBs, 0.4-0.55 for WR/TE, zero for QBs).

## Results (`kf_results.csv`, `kf_bootstrap.csv`)

Lower RMSE is better, higher Spearman is better, fewer drops is steadier. The last two columns are the change in
mean squared error vs live now with a 95% bootstrap interval (by player-season); below 0 = better.

| Variant | ROS RMSE | ROS RMSE wk 13-18 | Next RMSE | Next RMSE top 50 | Redraft Spearman | Dynasty Spearman | Dyn 10%+ drops | Dyn 20%+ drops | ROS MSE vs live now | Next MSE vs live now |
|---|---|---|---|---|---|---|---|---|---|---|
| Live before 11-24 (no EWMA, #1 = 100k) | 3.462 | 4.097 | 3.495 | 3.620 | 0.645 | 0.655 | 25.6% | 9.5% | -0.070 (-0.09 to -0.05) | -0.017 (-0.03 to -0.00) |
| **Live now (k1 + EWMA 0.7 + top-10 anchor)** | 3.472 | 4.117 | **3.497** | **3.622** | 0.644 | **0.654** | **16.8%** | **3.9%** | 0 | 0 |
| Kalman, no drift, MLE | 3.482 | 4.113 | 3.522 | 3.663 | 0.645 | 0.648 | 22.7% | 8.0% | +0.068 (-0.03 to +0.17) | +0.173 (+0.08 to +0.28) |
| Kalman, no drift, MLE + EWMA | 3.489 | 4.135 | 3.522 | 3.662 | 0.644 | 0.647 | 17.9% | 4.5% | +0.114 (+0.02 to +0.21) | +0.179 (+0.09 to +0.28) |
| Kalman + drift, MLE, same noise | 3.470 | 4.083 | 3.527 | 3.670 | 0.649 | 0.646 | 29.2% | 11.5% | -0.015 (-0.11 to +0.08) | +0.209 (+0.09 to +0.33) |
| Kalman + drift, MLE, same noise + EWMA | 3.474 | 4.097 | 3.519 | 3.655 | 0.648 | 0.647 | 23.4% | 6.0% | +0.009 (-0.08 to +0.09) | +0.158 (+0.04 to +0.28) |
| Kalman + drift, MLE, noise grows with level | 3.474 | 4.082 | 3.536 | 3.682 | 0.648 | 0.645 | 28.3% | 11.0% | +0.011 (-0.08 to +0.11) | +0.274 (+0.15 to +0.42) |
| Kalman + drift, MLE, noise grows + EWMA | 3.475 | 4.097 | 3.527 | 3.668 | 0.647 | 0.646 | 22.8% | 5.8% | +0.018 (-0.07 to +0.10) | +0.210 (+0.09 to +0.34) |
| Kalman + drift tuned to ROS | **3.461** | **4.079** | 3.503 | 3.640 | 0.648 | 0.652 | 25.5% | 8.8% | -0.076 (-0.12 to -0.03) | +0.040 (-0.02 to +0.10) |
| Kalman + drift tuned to ROS + EWMA | 3.468 | 4.097 | 3.500 | 3.635 | 0.647 | 0.653 | 19.8% | 4.9% | -0.032 (-0.06 to -0.00) | +0.023 (-0.02 to +0.07) |
| Career Kalman | 3.485 | 4.096 | 3.510 | 3.669 | **0.650** | 0.646 | 25.5% | 7.9% | +0.087 (-0.17 to +0.37) | +0.093 (-0.14 to +0.35) |
| Career Kalman + EWMA | 3.492 | 4.114 | 3.505 | 3.655 | 0.649 | 0.647 | 19.9% | 3.7% | +0.137 (-0.16 to +0.39) | +0.058 (-0.20 to +0.32) |

![accuracy vs stability](charts/kf_c3_accuracy_vs_stability.png)

![by week](charts/kf_c4_ros_by_week.png)

### What it means

1. **The live method is already the right kind of Kalman filter.** No-drift Kalman with the live prior weight
   reproduces live credible PPG to within 0.003 PPG.
2. **Drift is real but small.** The forecast-tuned drift ties the old live method on rest-of-season error overall
   (3.461 vs 3.462) and helps most late in the season (weeks 13-18: 4.079 vs 4.097, about 0.02-0.04 PPG). It costs a
   little next-season accuracy (3.503 vs 3.495, n.s.) and makes values jumpier (top-24 10%+ drops 19.8% vs 16.8% with
   EWMA). Not worth the switch.
3. **The textbook fit (maximum likelihood) is the wrong target for us.** It chooses settings that best predict *next
   week's* game, which trusts the current season more (history worth 2-4 games vs live 4-6). That is significantly
   worse for next season (+0.16 to +0.27 MSE, every interval above 0) and for dynasty rank accuracy (0.645-0.648 vs
   0.654). Same lesson as the textbook Bühlmann-Straub k in F#43: fit the credibility weight to the horizon you
   price, not to one-step fit.
4. **A career-long filter does not beat the 3-season history + draft prior.** It has the best redraft Spearman
   (0.650) but worse PPG errors and dynasty ranks; it has no aging or regression to the draft prior, which the live
   history and dv_11 aging handle.
5. **The live EWMA 0.7 is still the cheapest steadiness.** Every Kalman variant with EWMA is at least as jumpy as live
   now, so drift and smoothing pull in opposite directions (drift = react faster, EWMA = react slower).

## Example: one player week by week

The player with the biggest gap between live and the likelihood-fit Kalman among 2025 top-40 dynasty values:

![example](charts/kf_c2_player_example.png)

Chase Brown's history (~9 PPG) was far below his 2025 level. With drift, the filter forgets weeks 1-6 faster and
reaches ~19 PPG by week 17; live reaches ~15. This is the case drift is built for, but across all players these wins
are offset by players whose hot stretches faded.

## A useful by-product: honest ranges (`kf_coverage.csv`)

The filter's uncertainty gives an 80% range for rest-of-season PPG (talent uncertainty + future drift + game noise over
the games left):

![coverage](charts/kf_c6_range_coverage.png)

The level-scaled-noise version keeps its promise for everyone (82%) and the top 50 (80.5%), median half-width 4.3 PPG.
Same-noise-for-all ranges are too narrow for the top 50 (71%): stars are noisier per game. If Kyle ever wants a
veteran "rest-of-season PPG range" on profiles, this is a ready, checked formula (R93); conformal ranges (A142) are
the alternative.

**Veterans in detail** (`kf_04_range_detail.py`, `kf_range_detail.csv`, 2018-2025 out of sample):

| Group | Inside 80% range | Above it | Below it | Median width (PPG) |
|---|---|---|---|---|
| All veterans | 82.6% | 9.5% | 7.9% | 8.7 |
| Veteran QB / RB / WR / TE | 82.0 / 83.9 / 81.3 / 83.7% | | | 11.9 / 9.4 / 8.7 / 6.5 |
| Veterans, weeks 1-4 / 5-8 / 9-12 / 13-18 | 83.0 / 82.6 / 82.5 / 81.9% | | | 8.5-9.8 |
| Veterans ranked top 24 | 79.0% | 6.5% | 14.5% | 11.4 |
| Veterans ranked 101-200 | 76.7% | 10.3% | 12.9% | 9.4 |
| Rookies | 80.4% | 15.2% | 4.4% | 8.2 |

Stars miss low more than high (injury-shortened games, regression); rookies miss high (they improve in-season).

## Files

| File | What |
|---|---|
| `kf_00_prep.py` | Panel from the point-in-time history (copied from `../value_stability/vs_00_prep.py`; reads the pre-R32 history `git show d57dbb3:Trade_Values/history/values/values_YYYY.csv`, because the R32 rebuild stores EWMA-smoothed credible PPG and the history part no longer backs out exactly) |
| `kf_01_filter.py` | Kalman filter (vectorised), exactness check vs live, rolling MLE fits, forecast-tuned drift, career filter |
| `kf_02_evaluate.py` | Values, accuracy, stability, bootstrap, range coverage |
| `kf_03_charts.py` | Charts in `charts/` |
| `kf_results.csv`, `kf_bootstrap.csv`, `kf_coverage.csv`, `kf_params.csv`, `kf_tuned_drift.csv`, `kf_career_params.csv` | Outputs |

Run: `python3 kf_00_prep.py <history dir> && python3 kf_01_filter.py && python3 kf_02_evaluate.py && python3 kf_03_charts.py`
(needs pandas, numpy, scipy, matplotlib, rdata; ~1.5 minutes). The `.pkl` intermediates are not committed.

## Limits

- Weekly points come from snapshot differences in the reference scoring (12-team SF full PPR); points in a week with
  no snapshot are folded into the next one (rare).
- Drift happens per calendar week, including byes and missed games; a per-game clock is an alternative not tried.
- Dynasty values use the F#43 surrogate, not a full dv_11 rerun; next-season scoring stops at 2024.
- Normal noise is a simplification (weekly points are skewed); the level-scaled variant is the partial fix.
