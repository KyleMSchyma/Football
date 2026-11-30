# Predictor selection for the pre-draft models (research, 2026-11-30)

Kyle: "Instead of having it be a 5-input log GLM, why can't we have more or fewer inputs depending on predictability?
Basically predictor selection." Research only: models, grades and the site are unchanged.

## Set-up
- Same pool, targets, preprocessing and folds as `PreDraft_Model/pd_02_models.R`: every draft-eligible college QB/RB/WR/TE
  2010-2023; targets top tier / top two / any tier in NFL years 1-3. The rerun reproduces the live models' scores exactly
  (e.g. WR GLM 0.1278, QB elastic net 0.2612 rolling Brier skill), so the comparison is like for like.
- **Selection always happens inside the training fold.** For test class Y the method only sees classes <= Y - 3 (strict
  rolling, 2016-2023, the test the live choice is based on) or all other classes (LOCO, 2010-2023, a check). Picking inputs
  on all the data first and testing afterwards would leak and flatter the result.
- Methods (PA/ATPA toolkit): forward stepwise logistic with AIC and with BIC (`MASS::stepAIC`); lasso at the best CV
  penalty and at the stricter 1-SE penalty; relaxed lasso (lasso picks, plain GLM refit); and two "transform" versions
  where each continuous input also competes as log1p and as a 3-df natural spline (lasso 1-SE, stepwise BIC).
- Score: Brier skill vs the base rate, averaged over the three targets (the live selection rule), plus AUC and log loss
  (`ps_scores.csv`); 1,000-draw class bootstrap of each method minus the live model (`ps_bootstrap_vs_live.csv`).

## Result (strict rolling, mean Brier skill; live model in bold)

| Method | QB | RB | WR | TE | Avg inputs kept (QB/RB/WR/TE) |
|---|---|---|---|---|---|
| 5-input GLM | 0.167 | 0.185 | **0.128** | -0.065 | 5 |
| Elastic net | **0.261** | **0.235** | 0.124 | 0.078 | 13 / 18 / 15 / 12 |
| Ensemble (enet + RF + XGB) | 0.229 | 0.212 | 0.118 | **0.091** | all |
| Lasso, best CV | 0.250 | 0.237 | 0.121 | 0.058 | 9 / 13 / 13 / 9 |
| Lasso, 1-SE | 0.089 | 0.117 | 0.098 | 0.051 | 2 / 6 / 6 / 3 |
| Relaxed lasso -> GLM | 0.136 | 0.219 | 0.100 | -0.061 | 2 / 6 / 6 / 3 |
| Forward stepwise AIC | -0.244 | 0.197 | 0.016 | -0.099 | 8 / 9 / 9 / 6 |
| Forward stepwise BIC | 0.025 | 0.173 | 0.101 | -0.038 | 3 / 4 / 4 / 3 |
| Lasso 1-SE + transforms | 0.124 | 0.119 | 0.088 | 0.035 | 2 / 8 / 7 / 2 |
| Stepwise BIC + transforms | -0.041 | 0.189 | 0.093 | -0.022 | 3 / 5 / 5 / 3 |

**No selection method beats the live model at any position.** The best is lasso at the best-CV penalty, which ties the
elastic net (QB -0.011, significantly worse; RB +0.002, CI -0.007 to +0.012). Stepwise selection is clearly worse,
especially AIC (QB -0.51), because with 13-95 hits per target it keeps inputs that fit the training classes by chance.
Stricter rules (BIC, 1-SE) keep only 2-4 inputs and throw away real signal. Letting log and spline shapes compete did
not help either (consistent with the 11-20 curvature study).

**WR specifically:** the hand-picked 5-input GLM (0.128) ties the elastic net (0.124) and lasso (0.121) in the strict
test (all CIs span 0). In LOCO the elastic net (+0.034, CI +0.000 to +0.076) and relaxed lasso (+0.029) are a little
better. So WR's 5 inputs are not obviously wrong, but "more inputs via elastic net" is at least as good and would be the
natural switch if the 2024 class (R67) tips it. Stepwise picks for WR are interesting: yards per team pass attempt
(`p_ypta`) is kept 88% of the time, breakout years and Power 5 71%, while dominator, which the 5-input GLM uses, is
rarely kept once ypta is in (they carry the same information).

**Stability** (`plot_pick_frequency.png`, `ps_pick_frequency.csv`): only a few inputs are kept in most folds (QB best
AYA and pass share; RB rushing yards and receiving yards; WR ypta, breakout years, Power 5; TE years since high school
and receiving yards). Everything else flips in and out year to year, which is why hard selection loses to shrinkage.

## Plain-English takeaway
The elastic net already *is* predictor selection: it keeps every input but turns the weak ones down, and that beats
switching inputs fully on or off. Stepwise selection is the textbook method, but with this few hits it chases noise.
Recommendation: keep the live models. Revisit WR (GLM vs elastic net) when the 2024 class completes.

## Files
`ps_01_selection.R` (R; `Rscript ps_01_selection.R WR`, run from this folder; needs glmnet, MASS, splines, dplyr, pROC),
`ps_02_results.py` (summary + charts), `ps_<POS>_oof.csv`, `ps_<POS>_selected.csv`, `ps_selected_all.csv`, `ps_scores.csv`,
`ps_bootstrap_vs_live.csv`, `ps_n_inputs.csv`, `ps_pick_frequency.csv`, `plot_scores.png`, `plot_inputs_vs_skill.png`,
`plot_pick_frequency.png`.
