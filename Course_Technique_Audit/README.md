# Course technique audit and tests: what's left from PA / ATPA (2026-12-03, RESEARCH ONLY)

Kyle asked: "what all is left from my PA/ATPA learning that could make these predictions more accurate?"
Nothing was rerun or changed. This compares every modelling technique in the PA modules (1-5) and ATPA modules
(1-4) against what the live models use and what past research already tested (RESEARCH_HANDOFF.md, technical
reference section 4, research folders and open PRs #73 / #74).

## Short answer

About 9 course techniques have not been tried on the prospect models or trade values. Four are worth testing.
None is likely to be a big jump: every technique swap so far (trees, GAMs, squared terms, stepwise selection,
Bühlmann-Straub prior, buckets for draft pick) landed inside the noise. Research on 12-03 (F#73) showed the gap
between the pre-draft model and draft slot is mostly missing *information* (what scouts know), not a missing
*technique*. So expect small gains, biggest where samples are thinnest (TE and QB).

![coverage](cta_coverage.png)

![gain vs effort](cta_gain_effort.png)

Gain and effort scores are my estimates from past results, not measurements.

## Test results (Kyle: "all of them", 2026-12-03; research only, nothing live changed)

Short answer: **pooling positions is the one technique that helps**. The other four (newer classes weighted,
tuning alpha, per-player aging, Bayesian priors) tie or lose. The Bayesian model does give honest ranges.

![Brier skill by technique](tests/ct_plot_brier_skill.png)

| Test | What changed | Result (strict rolling, classes 2016-2023; LOCO as a check) | Verdict |
|---|---|---|---|
| 1. Pool positions (ATPA 3.3) | One fit for all four positions: every input gets a shared effect plus a position deviation the penalty shrinks | Pre-draft Brier skill .177 -> .192 (significantly better; QB .261 -> .295 and RB .235 -> .253 significant, WR lean, TE tie). Beats the live chosen models too (.180; QB, RB significant; LOCO .208 vs .194, significant overall). Post-draft .245 -> .263 (just short of significant in rolling, significant in LOCO) and above pick-only (.251, n.s.) | **LEAD**: passes rolling and LOCO; confirm on the 2024 class and in the live ladder before any switch |
| 2. Newer classes count more (PA 4.2) | Class weights 0.5^(years back / 8) | Pre .177 -> .178, post .245 -> .247, LOCO worse for WR; pool + weights no better than pool alone | No gain: older classes still help |
| 5. Tune alpha (PA 4.4) | Alpha picked from 0.1-1 with lambda | Pre .177 -> .175, post .245 -> .241 | No gain: keep alpha 0.5 (A7) |
| 3. Per-player aging (ATPA 3.3) | Next-season PPG model with a random intercept (and age slope) per player, in the live dv_11 backtest (reproduced exactly from the PC's data first) | Ranking unchanged (Spearman .697-.699 vs .699); values too low (pred/actual .86-.93 vs .99); next-season PPG error up (4.19 / 4.11 vs 4.08) | Rejected: within-player curves fall faster (RB 35: 6.8 vs 9.0 PPG) but the live curve plus credible PPG is better calibrated |
| 4. Bayesian horseshoe (ATPA 3.5) | rstanarm logistic, horseshoe prior, same inputs | Accuracy tie or worse (pre .168 vs .177; QB and post TE significantly worse: it runs high for QB/TE). Ranges: actual hits per class land inside the 80% range 93% (pre) / 88% (post) of the time | No accuracy gain; ranges are honest but a little wide. Only worth building if Kyle wants ranges on the site |

![Aging test](tests/ct_plot_aging.png)

![Bayesian ranges](tests/ct_plot_bayes_ranges.png)

**Why pooling works, in plain words:** each position used to learn alone, so a QB model learned from about 70
QB hits. Pooling lets things that work the same way everywhere (being young, a big share of the offense, a high
recruiting rating, an early draft pick) be learned from all ~1,500 hits, and lets each position differ only where
its own data clearly says so. Actuaries call this credibility: borrow from the group, trust your own data in
proportion to how much you have.

**Caveats:** the test models are binary elastic nets per tier (the live post-draft model is an ordinal ladder, and
live WR/TE pre-draft use the 5-input GLM / ensemble; the live pre-draft odds were scored on the same players). TE
gains nothing pre-draft. Many comparisons were run, so the 2024 class is the honest confirmation (A127).

**Test files** (`tests/`): `ct_common.R` (loaders), `ct_01_pool_weights.R` (tests 1, 2, 5), `ct_02_score.R`,
`ct_03_aging.R` (run in a copy of the PC's Football2_Dynasty with its caches), `ct_04_bayes.R`, `ct_05_extra_score.R`,
`ct_06_charts.py`; outputs `ct_*_metrics.csv`, `ct_*_boot.csv`, `ct_pre_pool_vs_live.csv`, `ct_extra_*.csv`,
`ct_aging_*.csv`, `ct_bayes_*_classpi.csv`, out-of-fold odds `ct_*_oof.csv`, logs. Cloud R 4.3 (Ubuntu packages;
ordinalNet from conda-forge), glmnet 4.1-8, lme4, rstanarm.

## Dev build: pooling inside the live models (Kyle: "Build test copy now", 2026-12-03; research only)

Short answer: **pooling helps only the college-only pre-draft model.** Once the draft pick is in (post-draft ladder and
the mixed model), the pooled version ties the live one. Nothing on the site changed.

![Dev build](tests/ct_plot_dev_build.png)

| Model | How it was built | Live | Pooled | Verdict |
|---|---|---|---|---|
| Pre-draft (rolling, Brier skill) | Pooled elastic net vs live chosen models (QB/RB enet, WR GLM, TE ensemble) | .180 | .192 | Better (QB, RB sig.) |
| Pre-draft (LOCO) | same | .194 | .208 | Better (sig.) |
| Post-draft ordinal ladder (rolling) | ordinalNet cumulative logit, alpha .5, log(pick) unpenalized; pooled adds shared + position columns | .262 | .269 | Tie (RB lower, WR/TE higher, none sig.) |
| Post-draft ladder (LOCO) | same | .263 | .262 | Tie |
| Mixed (LOCO, faller bump refit nested) | bump refit on each version's own post odds | .267 | .267 | Tie |

**Grades (pre-draft, LOCO 2010-23, five-grade scale):** pooled A+ hit rate 73% vs 69% live; D 11.5% vs 13.0%. The
grades separate a bit better at both ends.

**2027 board if pre-draft were pooled:** 36 of 92 listed prospects change grade, mostly WR B -> C (the pooled model
spreads WR out more). Biggest moves: Eli Finley TE A+ -> B; Reed Harris and Collin Dixon WR A -> B; Nick Marsh WR, CJ Carr
and Julian Sayin QB B -> A. Order within position stays close for QB (Spearman .93) and RB (.96) but moves a lot for TE
(.75) and WR (.74). Full list: `tests/ct_pre_2027_compare.csv`.

**Recommendation:** keep post-draft and mixed per position. Pre-register the pooled pre-draft model for the 2024 class
check (with R70 / R76) and switch pre-draft only if it wins there. Because WR and TE grades would move a lot, a switch
should be announced, not slipped in.

**Caveats:** cloud ordinalNet is 2.12 (the PC runs a newer build); results on the PC could differ slightly. The ladder
was scored by mean Brier skill over the three nested tiers, like the other tests.

**Dev build files:** `ct_07_post_ladder.R`, `ct_08_pre_board.R`, `ct_09_mixed.R`, `ct_10_ladder_score.R`,
`ct_11_dev_chart.py`; outputs `ct_post_ladder_*`, `ct_pre_grade_hits.csv`, `ct_pre_pool_loco_grades.csv`,
`ct_pre_2027_compare.csv`, `ct_mixed_*`, `ct_plot_dev_build.png`.

## Ranked list of untried techniques (audit, before testing)

| Rank | Technique (course module) | Where it applies | Expected gain and why | Effort |
|---|---|---|---|---|
| 1 | **Partial pooling across positions** (ATPA 3.3 random slopes, mixed models) | Pre-draft, post-draft, mixed | Small to moderate, mainly TE and QB. Each position is fit alone, so TE learns from 14 TE6 hits. A pooled model lets age, production share and log(pick) share one effect across positions, with each position allowed to differ only as far as its own data supports (credibility for coefficients). Quick version: elastic net with shared columns plus position x input columns; full version: a GLMM. | Medium; runs in the cloud |
| 2 | **Prior weights: newer classes count more** (PA 4.2) | Pre, post, mixed; dynasty production model | Small. The game has changed since 2010 (RB usage, WR/TE roles, age of entry). Weighting each class by 0.5^(years back / H) and choosing H on the rolling test tells us whether older classes help or blur. Same idea already won in the trade market (A76). | Low |
| 3 | **Per-player longitudinal model for aging** (ATPA 3.3 repeated measures, random intercept + slope) | Dynasty values (dv_11) | Small to moderate on 2-5 year horizons. Today's aging curve is cross-sectional (next PPG on current PPG + an age spline, survivors only). A per-player model measures how the same player changes with age, which is the actuarial way to remove survivor bias from aging curves; old players are a known weak spot. | Medium; PC run |
| 4 | **Bayesian models with a horseshoe or informed prior** (ATPA 3.5) | Pre, post; credible PPG | Small on accuracy (shrinkage similar to the elastic net), but the main payoff is honest ranges: a credible interval for every grade odds and value (Fable finding 9 is still open). Also lets the log(pick) slope start from its long-run value. | High; Stan on the PC |
| 5 | Tune alpha together with lambda (PA 4.4) | Pre, post | Tiny. Alpha is fixed at 0.5 everywhere (A7); lambda.1se already lost. Cheap to add to test 1. | Very low |
| 6 | Model-based imputation, KNN or regression (ATPA 2.6), with the permutation test for missing-at-random | Pre (thin college rows), post (skipped drills) | Tiny to small. Median + missing flag works because missing is itself a signal; keep the flag either way. | Low |
| 7 | Outlier and data-quality scan, DBSCAN (ATPA 2.5-2.6) | All | Small but targeted: finds mismatched or partial players (cfbd position errors, partial seasons) that distort single grades rather than the averages. | Low |
| 8 | PCA of correlated college stat groups (PA 3.2, ATPA 3.7) | Pre-draft | Near zero for accuracy (elastic net already handles collinearity, QB VIF 171k); helps explanation. | Low |
| 9 | Rebalanced classes, over/undersampling (PA 5.2) | Pre, post | Zero or negative: it distorts the probabilities the values are priced from. Skip. | Low |

Not for accuracy but useful for explaining: a **global surrogate model** (ATPA 4.3), a single small tree that
mimics the TE ensemble or the mixed model, so Kyle can say "the model mostly does this".

## Already used or tested (don't redo without a new angle)

Live: elastic net / logistic / ordinal GLMs, PCA of WR combine drills, in-fold imputation + flags, Tweedie
production GLM (old value score), age and pick splines in trade values, Bühlmann credibility for PPG, TE
equal-weight ensemble, SHAP / PDP / ICE / lift-gain, Platt-style recalibration.

Tested, no gain: offsets for pick (pd_20), squared / interaction terms and GAM curvature (Interaction_Research,
2 of 133 inputs curved), RF / xgboost as main learner, neural nets and a stacking meta-learner (too few test
classes), random conference intercept, Bühlmann-Straub prospect prior (F#25) and textbook k, stepwise AIC/BIC
and lasso selection (F#68), clustering archetypes (F#53), draft-pick buckets (F#74), new college inputs (F#69),
combine in pre-draft (F#73).

## Suggested next step

Tests and the dev build are done (above). Pooling helps pre-draft only. Next: pre-register the pooled pre-draft model
for the 2024 class check with R70 / R76 and switch only if it wins there (A127). Post-draft and mixed stay per position.
Bayesian ranges only if Kyle wants ranges shown.

## Files

- `cta_01_charts.py`: both charts (statuses written in by hand from the handoff; no model is run).
- `cta_coverage.png`, `cta_gain_effort.png`.
