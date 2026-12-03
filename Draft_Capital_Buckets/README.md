# Draft-capital buckets vs log(pick) (research only, 2026-12-03)

**Question (Kyle):** would grouping draft capital into buckets, per position, predict NFL fantasy tier hits better than
the continuous log(pick) the post-draft models use now?

**Answer: no.** No bucket scheme, and no hybrid or spline, beat log(pick) on held-out draft classes at any position.
Out of 384 bootstrap comparisons (4 positions x 6 alternatives x 4 metrics x 2 validation schemes x 2 model families),
1 came out better (chance level), 155 worse and 228 tied. Buckets mostly lose **ranking** inside a bucket: they
treat pick 33 and pick 105 as the same player. The position-specific "cliffs" are real in the data, but log(pick)
already follows them closely enough, and cut points picked from 14 classes move around from fold to fold.
Nothing live changes.

## What was compared

Encodings of draft capital (every cut point and spline knot is fit inside each training fold, so there is no leakage):

| Code | Encoding |
|---|---|
| `log` | log(pick), the live input |
| `round` | round dummies 1 / 2 / 3 / 4 / 5-7 |
| `fixed` | football buckets: picks 1-12 / 13-32 / 33-105 (Day 2) / 106+ (Day 3) |
| `tree` | data-driven position buckets: a regression tree of tier points on pick (PA Module 5), pruned by its own 10-fold CV, min bucket max(8, 5% of rows) |
| `log+fixed`, `log+tree` | hybrids: smooth log(pick) plus bucket jumps |
| `spline` | natural cubic spline of log(pick), 3 df |

Model families:
- **pick only:** ordinal logit (polr) on the encoding alone. This is the pure draft-capital test.
- **full post-draft:** the post-draft elastic net (college, combine, age, landing spot) with log_pick swapped for the
  encoding. The capital columns are left (almost) unpenalized, as in the live model. There is one logistic net per tier
  rung, because ordinalNet can't be installed in the cloud container (see caveats).

Validation: **strict rolling** (test 2016-2023, train on classes at least 3 years earlier; the main test) and
**leave-one-class-out** 2010-2023 (more test rows, the same scheme as the live out-of-class grades). Metrics: log loss
on P(top) / P(top two) / P(any), RPS, AUC per rung, F1 at the expected-count cut-off (A125), Spearman vs 3-year points,
and calibration. A paired bootstrap (2000 draws) compares each alternative with log(pick).

## Results

Mean log loss over the three tier rungs, strict rolling, full post-draft model (lower is better):

| | log (live) | round | fixed | tree | log+fixed | log+tree | spline |
|---|---|---|---|---|---|---|---|
| QB | **0.378** | 0.415 | 0.409 | 0.428 | 0.387 | 0.380 | 0.403 |
| RB | 0.374 | 0.429 | 0.381 | 0.379 | 0.377 | **0.372** | 0.373 |
| WR | **0.348** | 0.356 | 0.372 | 0.366 | 0.352 | 0.352 | 0.357 |
| TE | **0.307** | 0.349 | 0.364 | 0.369 | 0.328 | 0.342 | 0.347 |

RB log+tree (-0.002) and RB spline (-0.001) are ties: their intervals cross zero. Spearman vs 3-year points shows the
cost of bucketing most clearly. RB drops from 0.68 (log) to 0.50 (fixed buckets), and TE drops from 0.61 to 0.46.

In-sample (all 2010-2023, the course's AIC/LRT checks), tree buckets look better: AIC is 6 to 18 points lower, and
the LRT p-values are under 0.01. That is the trap the held-out test catches. The cut points were chosen on the same data
that scores them, so AIC and the LRT are optimistic. Once the cuts have to be learned from earlier classes, the gain
disappears. A GAM smooth of log(pick) shows mild curvature (edf 1.0-3.1). The spline that follows it ties log(pick)
out of sample, so the curvature doesn't help predictions either.

Where the trees put the cliffs (stable folds): QB about 13 and 92, RB about 28 and 105 (end of round 3, the RB cliff),
WR about 28 and 96, TE about 43 and 115-146. See `dc_fig4_tree_cuts.png`.

## Charts and outputs

- `dc_fig1_pick_curves.png`: each encoding's pick-to-hit curve against the actual hit rates and a GAM smooth
- `dc_fig2_vs_log_rolling.png`, `dc_fig2_vs_log_loco.png`: every alternative minus log(pick), with bootstrap intervals
- `dc_fig3_calibration.png`: calibration of P(any tier) by quintile
- `dc_fig4_tree_cuts.png`: data-driven cut points in each fold
- `dc_fig5_logloss.png`: held-out log loss by encoding
- `dc_metrics.csv`: all metrics; `dc_bootstrap.csv`: paired bootstrap; `dc_insample_aic.csv`: AIC/BIC
- `dc_preds_<POS>.csv`: every held-out prediction; `dc_cuts_<POS>.csv`: tree cuts per fold; `dc_02_log.txt`: full printout

## Caveats

- The full-model family uses one logistic elastic net per tier rung (pd_20 variant "i"), not the live ordinalNet
  ladder. ordinalNet can't be installed in the cloud container. The pick-only family is a true ordinal model.
- The capital columns get a penalty factor of 0.001 instead of 0, because glmnet doesn't converge with fully unpenalized
  bucket dummies. In an earlier run with factor 0, many bucket fits collapsed to the base rate. That run
  was discarded.
- Probabilities are clipped to [0.001, 0.999] for log loss. This slightly favours buckets, which give near-zero odds to
  whole Day-3 groups.
- Small samples: 95-256 rolling test players per position, and 6-21 top-tier hits per position.

## Run

```
Rscript dc_01_bucket_experiment.R QB   # one process per position (about 8 min each); RB, WR, TE likewise
Rscript dc_02_metrics_charts.R
```
`dc_common.R` reuses the loaders and in-fold preprocessing from `PostDraft_Model/exp_pick_penalty/pd_20_pick_penalty_experiment.R`
and works from the GitHub layout (`QB_Model`, ...) or Kyle's PC (`Football2_QB`, ...).
