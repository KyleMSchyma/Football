# Course technique audit: what's left from PA / ATPA (2026-12-03, AUDIT ONLY)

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

## Ranked list of untried techniques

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

Test 1 and 2 together (with 5 as a free add-on) on the pre-draft and post-draft models, using the same strict
rolling-origin test, paired bootstrap and A127 adoption rule as earlier research; then 3 on dynasty values.
Model parity (A25) applies if anything wins. 4 is worth it mainly if Kyle wants ranges on the site.

## Files

- `cta_01_charts.py`: both charts (statuses written in by hand from the handoff; no model is run).
- `cta_coverage.png`, `cta_gain_effort.png`.
