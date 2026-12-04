# GAMs: smooth curves instead of straight lines (2026-12-04, RESEARCH ONLY)

Kyle's learning item 4 (after calibration F#77, hierarchical Bayes F#78 and conformal F#79): generalized additive models,
which let each input bend into a smooth fitted curve (for age, draft pick, college production...) instead of the straight
lines, logs and squared terms the live models use, while staying as explainable as a GLM. Nothing live changed.

## Short answer

- **Curves do not help any prospect model.** Every GAM was compared with its exact twin that uses straight lines (same
  inputs, same fitting engine, same penalties; the only difference is whether lines may bend). Curves made the Brier
  score worse or tied in every comparison: pre-draft +1 to +4% (significant in both tests for curves on every input),
  post-draft +3 to +24% per position; with all four positions pooled, post-draft curves tie (+1.1% / -0.2%). Bending only the inputs Kyle's question names (age, draft pick, production share, recruit rating) was the
  least bad (pre-draft a tie, +0.5 to +0.9%; post-draft worse, +4 to +5%).
- **The GAM itself mostly says "straight".** Left free, the fitting method (REML) chose a straight line or shrank the input
  to nothing for about 95% of inputs: across all backtest fits, the median input got 0 "bends" (dropped) and only 4%
  (pre) / 7% (post) bent more than a little (edf > 1.5).
- **Curves you can see with one input mostly disappear once the other inputs are in.** Alone, a few inputs do curve in
  sample (QB age at draft peaks near 22, WR and TE log pick have a shelf, WR recruit rating is flat until ~0.88). In the
  full model the other inputs already explain that shape, and on new classes the extra bend is noise.
- **None beats the live models or the PR #78 Bayesian pooled model.** Best GAM pre-draft (key curves) .169 rolling / .203
  LOCO Brier skill vs live .180 / .194 and Bayes full pooling .221 / .224.
- **A useful by-product:** the same software with straight lines and all four positions pooled (`pool_lin_ord`, a REML
  ridge ordinal model) scored .214 rolling / .219 LOCO pre-draft: it beats live significantly in both tests and ties the
  Bayesian full pooling model (+0.5 to +0.7% Brier, not significant), in about a minute instead of hours of MCMC. It is a
  cheap stand-in for the PR #78 model if that ever goes live (R89).
- **Recommendation:** keep log(pick), straight lines and the live models. Do not add GAM curves (A144). Re-check only if
  far more classes exist (curves need data; the drafted pool is ~1,100 players with ~80 top-tier hits).

![Curve effect](ga_plot_curve_effect.png)

## The idea in plain words (for explaining it to anyone)

A regular model (GLM, logistic regression) says "each extra unit of this input moves the odds by the same amount".
A straight line on the log-odds scale. That is already an S-curve on the probability scale, which is why the blue
lines below bend.

A GAM says "let the data draw the line". Each input gets a flexible curve made of a few joined pieces (a spline). To stop
it from chasing noise, every curve pays a penalty for wiggling, and the fitting method (REML, restricted maximum
likelihood) picks how much wiggle the data can afford. The result for each input is one number, the **effective degrees
of freedom (edf)**: about 1 means straight line, 2 a gentle bend, 3+ a real curve, near 0 means the input was shrunk away.

The model stays as explainable as a GLM because it is still additive: score = curve for input 1 + curve for input 2 + ...
You can plot each curve and read it like a coefficient, which is what the charts below do.

Why it might help: draft pick, age and production are the classic places where a straight line could be wrong (the drop
from pick 1 to 32 is not the same as 100 to 132; age 20 vs 21 might matter more than 23 vs 24). Our models handle that
with hand-picked shapes: log(pick), shares, missing flags. A GAM would find the shape itself.

Why it didn't: every bend is extra parameters learned from few hits (QB top tier: 20 hits in 14 classes pre-draft). The
shapes our inputs already have (log pick, rates and shares) are close to what the data supports, so the GAM's freedom
mostly buys noise.

**Link to the earlier items:** the wiggle penalty is the same thing as a Bayesian prior that says "flat is likely", and
REML picking its size is empirical Bayes, the same idea as Bühlmann credibility choosing Z from the data. A GAM is a
credibility-weighted curve.

## What was fit

Same players, same live inputs, same in-fold preparation (medians and missing flags fit on training rows), same folds as
PR #75 / PR #78 (`Course_Technique_Audit/tests/ct_common.R`): strict rolling (test class 2016-2023, train on classes at
least 3 years earlier) and leave-one-class-out 2010-2023. Software: R `mgcv` (the standard GAM package; ATPA module 3
names GAMs as the next step after GLMs). Inputs standardized on the training rows.

| Model | Curves? | Form | What it tests |
|---|---|---|---|
| `lin` | no: each continuous input a straight line with its own ridge penalty, 0/1 flags share one | 3 yes/no models (top, top two, any tier), made nested | control |
| `gam` | every continuous input (8+ distinct values): smooth curve, 5-knot cubic spline with shrinkage (`cs`, can be dropped) | same | curves everywhere |
| `lin_ord` / `gam_ord` | as above | ONE ordinal model over tiers (mgcv `ocat`) | same, ordinal (PR #78 showed ordinal helps) |
| `key_ord` | curves ONLY on age at draft, log pick, production share and recruit rating; all else straight | ordinal | Kyle's exact question |
| `pool_lin_ord` / `pool_gam_ord` | straight / curved | ordinal, all four positions in one fit (inputs standardized within position, position shifts) | do curves pay once data is 4x bigger? |

Post-draft log pick: its straight-line part is never penalized (as live, A8); only its bend is.
Knots (5), basis, REML and the 8-distinct-values rule were fixed before any result was seen. `key_ord` and the pooled
models were added after the first results (curves on everything lost), and are reported in full.

Scoring: Brier skill vs the training base rate, mean over the three tier targets, AUC (any tier), calibration (predicted /
actual any-tier hits), paired bootstrap of the mean Brier difference (2,000 player resamples, seed 2026). "Better /
worse" = the 95% interval excludes 0.

## Results

Brier skill, all positions (higher = better). Files: `out/ga_pre_metrics.csv`, `out/ga_post_metrics.csv`,
`out/ga_*_boot.csv`.

| Model | Pre rolling | Pre LOCO | Post rolling | Post LOCO |
|---|---|---|---|---|
| Live | .180 | .194 | .245 | .252 |
| PR #75 pooled elastic net | .192 | .208 | .257 | .257 |
| PR #78 Bayes full pooling | **.221** | **.224** | .256 | .246 |
| Straight lines, 3 yes/no (`lin`) | .140 | .190 | .100 | .229 |
| GAM, 3 yes/no (`gam`) | .098 | .179 | -.103 | .202 |
| Straight lines, ordinal (`lin_ord`) | .175 | .206 | .206 | .252 |
| GAM, ordinal (`gam_ord`) | .152 | .191 | .137 | .220 |
| GAM, key curves only (`key_ord`) | .169 | .203 | .165 | .219 |
| Pooled straight lines (`pool_lin_ord`) | .214 | .219 | .247 | .251 |
| Pooled GAM (`pool_gam_ord`) | .201 | .209 | .243 | .252 |

![Accuracy, rolling](ga_plot_accuracy_rolling.png)

![Accuracy, leave one class out](ga_plot_accuracy_loco.png)

**The curve effect (each GAM minus its straight-line twin, all positions):**

| Comparison | Pre rolling | Pre LOCO | Post rolling | Post LOCO |
|---|---|---|---|---|
| curves everywhere, 3 yes/no | +4.3% worse (sig.) | +1.3% worse (sig.) | +24% worse (sig.) | +3.3% worse (sig.) |
| curves everywhere, ordinal | +2.8% worse (sig.) | +1.8% worse (sig.) | +9.0% worse (sig.) | +4.1% worse (sig.) |
| key curves only, ordinal | +0.9% (tie) | +0.5% (tie) | +5.4% worse (sig.) | +4.3% worse (sig.) |
| pooled positions, ordinal | +1.6% (tie) | +1.3% worse (sig.) | +1.1% (tie) | -0.2% (tie) |

By position, no GAM is significantly better than its straight-line twin anywhere; the losses are largest where data is
thinnest (QB and TE, and post-draft rolling, which trains on as few as four classes).

**Bendiness.** Across all backtest fits, inputs' edf: median 0 (shrunk out), 90th percentile 1.26 (pre) / 1.23 (post);
only 4% (pre) / 7% (post) above 1.5. In the full-data ordinal GAM (classes 2010-2023, `out/ga_*_edf.csv`) the inputs
that bend at all (edf > 1.5): pre-draft QB pass attempts, WR career receiving yards; post-draft QB age at draft, QB rushing
yards, QB log pick, RB career rushing yards, WR breakout age, WR log pick, TE log pick. Even those bends are gentle and
their 95% bands contain a straight line.

![How bendy](ga_plot_edf.png)

**One input at a time** (in sample, no other inputs): the shapes people expect show up here. Post-draft QB age peaks near
22 then falls (edf 3.5, AIC 5 better than a line), WR age at draft drops fast to ~21.5 then flattens (AIC +3.2), WR and
TE log pick have a shelf in the middle rounds (AIC +5.1 / +3.4), WR recruit rating dips slightly until ~0.85 then climbs.
Raw pick vs log pick: on the raw pick scale the GAM rediscovers a log-like drop for RB and TE; on the log scale it is
straight for RB and QB. Production share is a straight line for every position.
These are fits to the same players they describe; the backtest shows they do not carry over to new classes once the
other inputs are in the model.

![One input, post-draft](ga_plot_oneinput_post.png)

![One input, pre-draft](ga_plot_oneinput_pre.png)

**What the full GAM learned** (4 strongest inputs per position, others held fixed):

![Curves, pre-draft](ga_plot_curves_pre.png)

![Curves, post-draft](ga_plot_curves_post.png)

## Problems found and how they were handled

1. **mgcv crashes on the smallest training set.** Post-draft rolling 2016 QB (47 training QBs, ~40 inputs) ends in a
   memory error inside mgcv every time. That fold was run one position per process (`ga_00_merge.R`); the 2016 rolling QBs
   (15 players) have no GAM odds and are left out for every model in the post-draft rolling comparison.
2. **Some fits run very long.** A 180-second limit per fit was set after the first post-draft run stalled. 6 of 696
   post-draft per-position fits hit it and fell back to the base rate (noted in `out/ga_post_fitlog.csv`); none pre-draft.
   The pooled GAM hit it in 7 pre-draft and 14 post-draft folds when two backtests shared the 4 cores; those folds were
   rerun alone with 40-50 minute limits (2-5 minutes each post-draft, ~10 pre-draft) and merged, so the pooled GAM results
   have no fallbacks.
3. **Flexible fits are slower and less stable**, which is itself a cost of GAMs on small data.

## Files

| File | What |
|---|---|
| `ga_01_backtest.R` | lin, gam, lin_ord, gam_ord backtest (pre / post) |
| `ga_04_extra.R` | key_ord, pool_lin_ord, pool_gam_ord backtest |
| `ga_00_merge.R` | merges the separately run folds |
| `ga_02_score.R` | Brier skill, AUC, calibration, paired bootstrap vs live / PR #75 / PR #78 |
| `ga_03_full_fit.R` | full-data fits: curves, edf, one-input teaching fits |
| `ga_05_charts.py` | the charts |
| `out/` | out-of-fold odds, fit logs, metrics, bootstrap, curves, edf |

Rerun (cloud or PC, R 4.x with mgcv, dplyr, tidyr, glmnet, pROC): `Rscript ga_01_backtest.R pre` (then `post`), `Rscript
ga_04_extra.R pre|post`, `Rscript ga_00_merge.R`, `Rscript ga_02_score.R pre|post`, `Rscript ga_03_full_fit.R pre|post`,
`python3 ga_05_charts.py`. About 15 minutes per backtest on 4 cores, plus 15-40 minutes for the pooled GAM (run one backtest at a time).
