# Hierarchical Bayesian prospect models (2026-12-04, RESEARCH ONLY)

Kyle asked to learn hierarchical Bayesian models (players within positions within the league; the full version of the
Bühlmann credibility blending used in trade values) before anything goes live. Nothing live changed. This builds on
PR #75 (`Course_Technique_Audit/`), which found that pooling positions in one elastic net helps the pre-draft model.

## Short answer

- **Pre-draft: the Bayesian tier model is the most accurate pre-draft model tested so far.** Brier skill (higher is
  better) in the strict rolling test: live .180, PR #75 pooled elastic net .192, Bayesian hierarchical .212, Bayesian
  full pooling .221. Leave-one-class-out agrees: live .194, pooled enet .208, Bayesian .222 / .224. Both Bayesian
  pooled versions beat the live models **and** the PR #75 pooled model significantly in both tests. The biggest gain is
  on the hardest target, the top tier (QB8 / RB8 / WR12 / TE6): skill .12 -> .17-.18.
- **Post-draft: no gain.** Once the draft pick is in, every Bayesian version ties the live ordinal ladder (rolling .255 /
  .262 vs .253; leave-one-class-out .247 / .246 vs .252). Same lesson as PR #75: the pick already carries what pooling adds.
- **The data says the positions use each (standardized) input almost the same way.** The learned "spread" between
  positions is tiny (about 0.06 log-odds per standard deviation, 80% range .01-.11), so the hierarchical model ends up
  close to full pooling, and full pooling scored a hair better.
- **Every grade can carry an honest range.** Actual hits per class landed inside the model's 80% range 84-91% of the time
  (a little wide, like the PR #75 horseshoe test).
- **Recommendation:** keep this RESEARCH ONLY. Pre-register the Bayesian full-pooling and hierarchical pre-draft models
  next to the PR #75 pooled model for the 2024-class check (R83), and decide then. Post-draft and mixed stay as they are.

![Accuracy, rolling](hb_plot_accuracy_rolling.png)

![Accuracy, leave one class out](hb_plot_accuracy_loco.png)

## The idea in plain words (for explaining it to anyone)

Imagine you are pricing a brand-new rookie tight end. You have about 14 tight ends in history who became TE6 seasons:
far too few to learn reliably what matters. You have about 1,500 prospects at all four positions who did or didn't hit.

There are three ways to use that data:

1. **No pooling ("every position is its own island").** Learn tight ends only from tight ends. Honest, but noisy: with
   14 hits, a fluke in the data looks like a rule. This is how the live models work.
2. **Full pooling ("every position is the same").** Learn one effect for each input from all four positions together
   (each input measured against its own position first, so "a big share of the offense" means big *for a TE*). Lots of
   data, but it can't let a TE differ from a WR.
3. **Partial pooling ("credibility").** Learn a league-wide effect from everyone, then let each position move away from it
   only as far as its own data can prove. A position with lots of evidence moves more; a thin one stays near the league.
   That is exactly Bühlmann credibility, Z x (own experience) + (1 - Z) x (group), applied to model coefficients instead
   of PPG. The hierarchical Bayesian model goes one step further: it **learns from the data how different the positions
   really are** (the "spread"), instead of an analyst picking Z or a penalty.

The picture below shows it. Each hollow dot is what one position learned alone; the arrow shows where the hierarchical
model moved it; the black bar is the league-wide effect. Noisy single-position estimates get pulled in, and the pull is
strongest where a position has the least data (TE, QB).

![Shrinkage, pre-draft](hb_plot_shrinkage_pre.png)

Why it works so well here: the spread the model learned is close to zero, so the data is saying "once you compare each
player with his own position, being young, productive, well recruited and at a Power 5 school matters about the same
for a QB, RB, WR or TE". Sharing that across positions gives every position about four times the evidence.

**Two kinds of borrowing.** The model is also *ordinal*: one model for "no tier < low tier < middle tier < top tier",
instead of three separate yes/no models. So the rare top-tier outcome borrows from all tier finishes. That is why the
top-tier gain is the largest. The no-pooling Bayesian version isolates this: it gets most of the leave-one-class-out
gain on its own (.220), but in the stricter rolling test (fewer training classes) it gains little (.187) and pooling
across positions adds the rest (.212-.221). In short: **the less data you have, the more borrowing pays**, which is
the whole point of credibility.

**What "Bayesian" adds beyond accuracy:** every number is a distribution, not a single value. A prospect isn't "54%",
he is "54%, and 80% sure it's between 38% and 71%". Thin positions and unusual profiles get wider ranges automatically.

![2027 board with ranges](hb_plot_2027_ranges.png)

![How different are the positions](hb_plot_spread.png)

## What was fit

One Stan model (`hb_ordinal.stan`), cumulative-logit (ordinal) tier model over all four positions:

- outcome: tier 1-4 (top, middle, low, none) with the live tier lines (QB8/16/24, RB8/16/24, WR12/24/36, TE6/12/18);
- each position keeps its own cutpoints (base rates);
- input k at position p: effect = shared effect mu_k + spread x deviation_pk;
- shared effects: normal(0, sigma) with sigma learned (a Bayesian ridge); post-draft log_pick gets a wide normal(0, 3)
  prior (the live models leave it unpenalized);
- inputs standardized within position on the training rows, same in-fold median + missing-flag prep, same players and
  same folds as PR #75 (`ct_common.R` loaders);
- 4 chains x 600 iterations (300 warm-up), adapt_delta 0.9.

| Version | Spread between positions | Role |
|---|---|---|
| `nopool` | each position fit alone, same priors | the live idea, but Bayesian and ordinal |
| `complete` | 0 (one effect per input for everyone; position cutpoints only) | full pooling |
| `partial1` | ONE spread learned for all inputs, prior half-normal(0, 0.5) | **the hierarchical model** (v2) |
| `partial` | a separate spread per input | v1, first try |

**Honesty note:** v1 (`partial`, a spread per input) was the first version. It overfit the post-draft rolling test
(.213 vs live .253: about 200 extra position deviations, each with only 4 positions to learn its spread from), so I
added v2 (`partial1`, one spread) before running any pre-draft or leave-one-class-out test. Both are reported. v1 was
not run in the pre-draft leave-one-class-out test (it already trailed v2 and full pooling in the rolling test).

## Results

Brier skill vs the training base rate, mean over the three tier targets (same players for every model; paired bootstrap,
2,000 resamples: "better" = 95% interval of the Brier difference below 0). Files: `out/hb_pre_metrics.csv`,
`out/hb_post_metrics.csv`, `out/hb_*_boot.csv`.

**Pre-draft**

| Test | Position | Live | PR #75 pooled enet | Bayes no pool | Bayes hierarchical (v2) | Bayes full pool |
|---|---|---|---|---|---|---|
| Rolling 2016-23 | QB | .261 | .295 | .300 | .355 | .394 |
| | RB | .235 | .253 | .241 | .264 | .269 |
| | WR | .128 | .132 | .117 | .139 | .139 |
| | TE | .091 | .081 | .106 | .110 | .114 |
| | **All** | **.180** | **.192** | **.187** | **.212** | **.221** |
| LOCO 2010-23 | QB | .288 | .298 | .316 | .323 | .329 |
| | RB | .225 | .231 | .240 | .240 | .241 |
| | WR | .161 | .196 | .202 | .207 | .207 |
| | TE | .108 | .090 | .114 | .115 | .112 |
| | **All** | **.194** | **.208** | **.220** | **.222** | **.224** |

Significance (all positions together): hierarchical and full pooling beat live and beat PR #75 pooled in both rolling
and LOCO. By position: QB better than live in both tests (and better than PR #75 pooled in rolling); RB better than live
in rolling (hierarchical only); WR better than live in LOCO; TE ties everywhere (fewest hits, widest ranges). No-pool
Bayes beats live in LOCO only.

Any-tier AUC (ranking): rolling live .897, pooled enet .909, hierarchical .914, full pool .918.
Calibration (predicted / actual hits) is about the same as live: LOCO .98-1.01 for every model.

**Grades** (LOCO, five-grade scale by within-position percentile, same method for every model; all ~6,300 college
prospects so rates are low): A+ hit rate live 41.6%, pooled enet 41.3%, hierarchical 43.2%, full pool 44.1%;
D 0.1-0.2% for all. The Bayesian models sort the very top slightly better; most of the gain is sharper probabilities.
`out/hb_pre_grade_hits.csv`.

**Post-draft**

| Test | Live ladder | PR #75 pooled enet | PR #75 pooled ladder | Pick only | Bayes no pool | Bayes hierarchical (v2) | Bayes full pool | Bayes v1 |
|---|---|---|---|---|---|---|---|---|
| Rolling | .253 | .263 | .259 | .251 | .242 | .255 | .262 | .213 |
| LOCO | .252 | .257 | .251 | .248 | .246 | .247 | .246 | .231 |

All Bayesian versions tie the live ladder overall and no position is significantly better; WR is slightly worse for the
hierarchical and no-pool versions in one test each, and v1 is significantly worse. In LOCO the
Bayesian versions are slightly but significantly behind the PR #75 binary pooled enet.

**Ranges:** share of class x position x tier cells where the actual hit count fell inside the 80% predictive range:
pre 89-90%, post 83-91% (`out/hb_range_coverage.csv`). Honest, a little wide.

![Range coverage](hb_plot_range_coverage.png)

![Shrinkage, post-draft](hb_plot_shrinkage_post.png)

**2027 board (pre-draft, hierarchical v2 fit on 2010-23):** `out/hb_pre_2027.csv` (92 prospects from PR #75's list).
Order vs live within position (rank correlation): RB .96, QB .73, TE .59, WR .58; vs the PR #75 pooled model .85-.99,
so most of the reordering is the pooling itself, as in PR #75 (Finley TE live .48 -> .22; Marsh WR .26 -> .53). Average
80% range width: WR .13, RB .16, TE .21, QB .25 (thin positions get wider ranges).

## Caveats

- Many comparisons were run and the v2 spec was added after v1 failed post-draft rolling; the 2024 class is the honest
  confirmation (A127 rule).
- Live pre-draft WR is a 5-input GLM and TE an ensemble; the live post-draft ladder ran in cloud ordinalNet 2.12.
- MCMC: max R-hat up to 1.05 and minimum effective sample size 88 on some folds (600 iterations); 25 divergent
  transitions across 22 pre-draft v2 fits (none in the other pre-draft versions). Fine for comparing averaged odds;
  a live build would run longer chains.
- Cost: a pre-draft fit takes 1-4 minutes on 4 cores, so a weekly refresh could run it, but it needs rstan on the PC.
- 2027 odds are the raw model before declare and draft adjustments, like PR #75's comparison.

## Files

- `hb_ordinal.stan`: the model. `hb_common.R`: design builder (reuses PR #75 loaders), fit and predict helpers.
- `hb_01_backtest.R <pre|post> <Rolling|LOCO> <partial|partial1|complete|nopool>`; `run_all.sh` runs them all.
- `hb_02_score.R <pre|post>`: metrics + bootstrap vs live, PR #75 pooled enet, PR #75 pooled ladder, Bayes no-pool.
- `hb_03_full_fit.R <pre|post>`: full-data fits for the shrinkage and spread charts and the 2027 board.
- `hb_04_charts.py`: all charts. `hb_05_grades.R`: grade hit rates.
- `out/`: out-of-fold odds with 10th/90th percentiles (`hb_<set>_<scheme>_<version>_oof.csv`), class hit-count ranges
  (`_classpi.csv`), convergence diagnostics (`_diag.csv`), metrics, bootstrap, coefficients, spreads, 2027 board.
- Cloud R 4.3.3, rstan 2.32.5 (Ubuntu packages; the BH package needs `include` linked to /usr/include).
