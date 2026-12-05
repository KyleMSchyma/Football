# WR breakouts and declines, step 2: six models

**Research only (Kyle, 2026-12-05). Nothing live changes.** Uses the definition Kyle approved after step 1 (A157:
1 SD past expectation, 8+ games, both halves, a real 2+ PPG move). Step 3 (SHAP / PDP / ICE and a buy / sell list) waits
for Kyle's OK.

## Bottom line

1. **Breakouts:** the **elastic net** is the only model that beats the baseline on both ranking and calibration
   (AUC .648 vs .559, Brier better, top-10% list holds 28 of 132 breakouts = 2.1x the base rate vs 0.8x for the baseline).
   **But most of that edge is availability:** WRs who played lots of games and saw lots of targets this season are far
   more likely to play the 8+ games a breakout needs next season (79% vs 24%). Among WRs who did play 8+ games, no model
   clearly beats the baseline (best GLM +.055, range -.010 to +.120). What survives as real breakout signal is weak:
   rising second-half target share, more vacated targets, and **no round 1-2 WR drafted** by his team.
2. **Declines:** the **random forest** ranks declines best (AUC .695 vs .629, gain +.067, range +.017 to +.110) and,
   unlike breakouts, **keeps its edge among WRs who play 8+ games** (.641 vs .540, +.101, range +.050 to +.156) and on the
   two-season check (+.054). Its Brier is better but the range just touches zero (-2.0 to +0.2 per 1000), so it misses
   the strict "clearly beats" bar by a hair. Strongest decline signals: steady weekly scoring (low volatility) with a
   big target load but a lower target share, and a team change.
3. **Six-model ranking:** elastic net for breakouts, random forest for declines; GLM and hierarchical Bayes tie each other
   (the Bayes pooling across experience and role adds nothing over the plain GLM); XGBoost trails the forest on this small
   sample. All gains are modest: the best AUCs are .65-.70, so this is a lean, not a crystal ball.

**Recommendation for step 3:** interpret the **random forest decline model** (the one real, availability-proof
signal), and show the **elastic net breakout model** with a clear label that it mostly finds durable, high-volume WRs.

## How it was run

- **Population:** WR seasons 2012-2024 where the player is on an NFL week-1 roster the next season (2,459 rows; 178
  breakouts, 177 declines). That is knowable when the next season starts.
- **Backtest:** test seasons 2015-2024 (outcome years 2016-2025, 2,059 rows, 132 breakouts / 126 declines), each
  predicted by models trained only on earlier seasons whose outcomes were known (two-season labels train two years back).
  Medians, clipping and scaling are fit on training rows only.
- **Inputs (26):** baseline = credible PPG, age, age squared. Signals = target share, air yards share, red-zone share,
  end-zone targets / game, aDOT, yards / target, catch rate and YAC over expected, TDs over expected, second-half target
  share trend, weekly volatility, vacated targets, target leader left, week-1 QB change, head coach change, team change,
  team drafted a round 1-2 WR, team targets / game, season targets (log), games played, years in league, draft pick.
  WOPR is left out because it is exactly 1.5 x target share + 0.7 x air share (it broke the GLM).
- **Models:** (1) baseline logistic; (2) GLM logistic with all inputs; (3) elastic net logistic, mix and strength picked
  each year by season-blocked inner CV; (4) hierarchical Bayes logistic (statsmodels variational Bayes; normal prior on
  every signal, pooled random intercepts for years-in-league band and target-depth role; Stan is not in the cloud
  container); (5) random forest (500 trees, leaves of 15); (6) XGBoost (300 shallow trees, fixed conservative settings,
  no tuning).
- **Scores:** AUC (ranking), Brier and Brier skill vs the training base rate (calibration), top-10% lift (the list you
  would use). 1,000 bootstrap resamples by player for the gain over baseline. "Clearly beats" = AUC gain range above
  zero AND Brier change range below zero.

![scores](plots/wb_11_model_scores.png)

### Breakouts (approved definition)

| Model | AUC | AUC gain (95% range) | Brier skill | Brier change (95% range, lower = better) | Top-10% lift | Top-10% hits | AUC, 8+ games only (gain, range) | Verdict |
|---|---:|---|---:|---|---:|---:|---|---|
| Baseline (credible PPG + age) | 0.559 | | 0.002 | | 0.83x | 11 of 132 | 0.530 | reference |
| GLM | 0.651 | +0.093 (+0.032 to +0.151) | -0.000 | +0.15 (-1.47 to +1.92) x1/1000 | 1.82x | 24 of 132 | 0.586 (+0.055, -0.010 to +0.120) | better ranking, Brier tie |
| Elastic net | 0.648 | +0.089 (+0.037 to +0.143) | 0.022 | -1.16 (-2.00 to -0.36) x1/1000 | 2.12x | 28 of 132 | 0.573 (+0.042, -0.018 to +0.098) | **beats baseline** |
| Hier. Bayes | 0.649 | +0.091 (+0.023 to +0.152) | 0.005 | -0.17 (-1.87 to +1.65) x1/1000 | 1.59x | 21 of 132 | 0.581 (+0.050, -0.017 to +0.118) | better ranking, Brier tie |
| Random forest | 0.617 | +0.059 (-0.000 to +0.115) | 0.006 | -0.20 (-1.13 to +0.81) x1/1000 | 1.67x | 22 of 132 | 0.551 (+0.020, -0.042 to +0.081) | ties |
| XGBoost | 0.614 | +0.055 (-0.014 to +0.119) | -0.003 | +0.35 (-1.26 to +1.98) x1/1000 | 1.74x | 23 of 132 | 0.553 (+0.023, -0.045 to +0.091) | ties |

### Declines (approved definition)

| Model | AUC | AUC gain (95% range) | Brier skill | Brier change (95% range, lower = better) | Top-10% lift | Top-10% hits | AUC, 8+ games only (gain, range) | Verdict |
|---|---:|---|---:|---|---:|---:|---|---|
| Baseline (credible PPG + age) | 0.629 | | 0.013 | | 1.03x | 13 of 126 | 0.540 | reference |
| GLM | 0.659 | +0.031 (-0.011 to +0.073) | 0.003 | +0.60 (-0.64 to +1.74) x1/1000 | 1.67x | 21 of 126 | 0.601 (+0.060, +0.014 to +0.106) | ties |
| Elastic net | 0.617 | -0.012 (-0.048 to +0.028) | 0.018 | -0.28 (-1.10 to +0.42) x1/1000 | 1.82x | 23 of 126 | 0.563 (+0.021, -0.021 to +0.060) | ties |
| Hier. Bayes | 0.657 | +0.028 (-0.015 to +0.073) | 0.010 | +0.21 (-1.06 to +1.41) x1/1000 | 1.90x | 24 of 126 | 0.595 (+0.055, +0.007 to +0.101) | ties |
| Random forest | 0.695 | +0.067 (+0.017 to +0.110) | 0.029 | -0.91 (-1.94 to +0.21) x1/1000 | 1.51x | 19 of 126 | 0.641 (+0.101, +0.050 to +0.156) | better ranking, Brier tie |
| XGBoost | 0.674 | +0.045 (-0.005 to +0.089) | 0.000 | +0.76 (-0.59 to +2.14) x1/1000 | 1.67x | 21 of 126 | 0.610 (+0.070, +0.016 to +0.126) | ties |

### Two-season check (the move also held the next season)

| Model | AUC | AUC gain (95% range) | Brier skill | Brier change (95% range, lower = better) | Top-10% lift | Top-10% hits | AUC, 8+ games only (gain, range) | Verdict |
|---|---:|---|---:|---|---:|---:|---|---|
| Baseline (credible PPG + age) | 0.519 | | -0.006 | | 0.79x | 6 of 76 | 0.516 | reference |
| GLM | 0.628 | +0.108 (+0.012 to +0.207) | -0.027 | +0.77 (-0.74 to +2.10) x1/1000 | 1.97x | 15 of 76 | 0.560 (+0.046, -0.048 to +0.146) | better ranking, Brier tie |
| Elastic net | 0.657 | +0.137 (+0.058 to +0.224) | 0.008 | -0.48 (-1.11 to +0.11) x1/1000 | 1.97x | 15 of 76 | 0.594 (+0.080, -0.001 to +0.169) | better ranking, Brier tie |
| Hier. Bayes | 0.637 | +0.117 (+0.016 to +0.216) | -0.017 | +0.41 (-0.61 to +1.40) x1/1000 | 1.45x | 11 of 76 | 0.565 (+0.052, -0.040 to +0.149) | better ranking, Brier tie |
| Random forest | 0.619 | +0.098 (+0.013 to +0.179) | -0.001 | -0.13 (-0.71 to +0.46) x1/1000 | 1.58x | 12 of 76 | 0.567 (+0.053, -0.028 to +0.136) | better ranking, Brier tie |
| XGBoost | 0.614 | +0.093 (-0.000 to +0.185) | -0.011 | +0.21 (-0.48 to +0.84) x1/1000 | 1.05x | 8 of 76 | 0.551 (+0.038, -0.055 to +0.132) | ties |

| Model | AUC | AUC gain (95% range) | Brier skill | Brier change (95% range, lower = better) | Top-10% lift | Top-10% hits | AUC, 8+ games only (gain, range) | Verdict |
|---|---:|---|---:|---|---:|---:|---|---|
| Baseline (credible PPG + age) | 0.610 | | 0.008 | | 1.35x | 14 of 104 | 0.527 | reference |
| GLM | 0.623 | +0.014 (-0.035 to +0.063) | -0.049 | +2.80 (+1.38 to +4.34) x1/1000 | 1.44x | 15 of 104 | 0.570 (+0.042, -0.010 to +0.100) | worse Brier |
| Elastic net | 0.566 | -0.044 (-0.088 to -0.004) | -0.001 | +0.46 (-0.32 to +1.26) x1/1000 | 1.54x | 16 of 104 | 0.517 (-0.010, -0.056 to +0.037) | mixed |
| Hier. Bayes | 0.620 | +0.011 (-0.039 to +0.062) | -0.024 | +1.57 (+0.39 to +2.81) x1/1000 | 1.54x | 16 of 104 | 0.562 (+0.035, -0.022 to +0.090) | worse Brier |
| Random forest | 0.664 | +0.054 (+0.002 to +0.103) | 0.020 | -0.60 (-1.49 to +0.29) x1/1000 | 1.73x | 18 of 104 | 0.612 (+0.084, +0.028 to +0.143) | better ranking, Brier tie |
| XGBoost | 0.656 | +0.047 (-0.008 to +0.095) | 0.002 | +0.27 (-0.86 to +1.36) x1/1000 | 1.63x | 17 of 104 | 0.601 (+0.073, +0.012 to +0.133) | ties |

Why the baseline is near 0.5 for breakouts: the tag is already "beat the credible PPG + age expectation", so credible
PPG and age should not predict it. That is by design: whatever a model adds is signal *beyond* age and credibility.

![by season](plots/wb_12_auc_by_season.png)

Single seasons swing a lot (6-18 events a year), which is why only the pooled ten-year numbers and their ranges count.

![calibration](plots/wb_14_calibration.png)

## Which signals carry the weight

One signal at a time, added to the baseline, same backtest (`out/wb_single_signal.csv`):

![single](plots/wb_13_single_signal.png)

- **Breakouts:** games played (+.104 AUC) and season targets (+.098) are the big ones, then target share (+.042) and
  "team drafted a round 1-2 WR" (+.032, it lowers the odds: 0.77 per SD). Games and targets are mostly the availability
  channel above. Second-half share trend (+.023) and vacated targets (+.018) lean the right way but their ranges cross zero.
- **Declines:** no single signal clears zero on its own (team change +.024 is closest). The forest's edge comes from
  combinations, which is exactly what step 3's SHAP / PDP / ICE would show.

![enet](plots/wb_15_enet_kept.png)

All-seasons GLM odds ratios per 1 SD (`out/wb_glm_full.csv`), strongest first: declines: lower weekly volatility 0.54,
more season targets 3.39 (with target share 0.50, so: lots of targets but a smaller share), team change 1.39;
breakouts: team drafted round 1-2 WR 0.74, rising target share 1.20, vacated targets 1.23, season targets 1.79,
games 1.42. TD luck, catch rate / YAC over expected, aDOT, QB change and head-coach change show nothing once the
others are in.

## Possible problems and fixes

1. **Availability leaks into breakouts through the 8-game stick rule.** Fix options for step 3: (a) model "breakout given
   he plays 8+ games" and multiply by a separate availability chance (the multi-state chain already estimates games), or
   (b) keep the overall model but label the list "healthy volume WRs". I recommend (a).
2. **Small samples:** 132 / 126 test events. Ranges are wide; a model that "ties" may still be slightly better or worse.
3. **Hierarchical Bayes** is a variational approximation (statsmodels), not full Stan sampling; with the GLM and Bayes
   tying, a Stan rerun on the PC is unlikely to change the ranking.
4. **No routes / YPRR / OC data** (same as step 1); TD over expected uses a simple field-position x depth table.
5. Brier skill is near zero for every model because breakouts and declines are rare (6-7%): the models move
   probabilities from about 6% to about 13-18% at the top, not to 50%.

## Run

```
python3 wb_05_models.py         # backtest, scores, bootstrap, single-signal check (~2 min)
python3 wb_06_model_charts.py   # plots/wb_11..wb_15
python3 wb_07_conditional.py    # re-score within WRs who played 8+ games next season
```
Python 3 with pandas, numpy, scikit-learn, xgboost, statsmodels, matplotlib.
