# Archetype follow-ups: aging/survival by style, and do top producers regress less? (research, step 3)

Status: **RESEARCH ONLY**, 2026-11-29. Nothing live changed. Kyle asked for these follow-ups on 11-29 ("I agree. And
let's test that") after [DOUBLE_COUNT.md](DOUBLE_COUNT.md) recommended them.

Scripts:
- `ar_08_aging_survival.py` writes `tables/as_*.csv` and `plots/as_*.png`.
- `ar_09_top_regression.py` writes `tables/tr_*.csv` and `plots/tr_*.png`.
- `ar_common.py` holds the shared baseline. It is the same one step 2 used: this-season and last-season PPG and
  games, age, and draft pick.

## Short version

1. **Style does not change aging or survival once production and age are known.** Holdout tests on 2020-2025 found no
   gain at any position, for either outcome:
   - still being fantasy-relevant next season;
   - the next-season PPG change.
2. **Two in-sample leads point the opposite way from the usual dynasty talk, and neither held up out of sample:**
   - Running QBs decline about 0.6 PPG per year of age faster than pocket QBs (style x age block p = .03).
   - Receiving backs decline about 0.5 PPG per year faster than balanced backs (p = .035).
   - So the common idea that receiving backs age better is not supported here.
3. **Top producers do not regress less than a straight line predicts.** The linear credibility-style baseline is well
   calibrated across the whole PPG range. No curved form beats it in holdout:
   - PPG squared;
   - a spline in PPG;
   - position-rank tiers;
   - credibility that grows with games played.

   The step-2 lead (alpha WRs and every-down TEs beat the baseline by about 0.65 PPG) shrinks to about +0.3 PPG
   (WR top 36) and +0.35 PPG (TE top 12) here. Top-12 QBs actually regress *more* than the line predicts (-1.0 PPG).
4. **Recommendation: no change to values, aging curves or credibility.** Archetypes stay plain-English description
   tags (A101 in RESEARCH_HANDOFF).

---

## A. Aging and survival by style (R45)

Groups:
- QB: the rushing layer (Runner, Mobile, Pocket), because that is the stable QB trait.
- RB, WR, TE: the approved style layer.

Sample: qualifying seasons from 2016 to 2025.

### Raw curves (no controls)

![Raw curves](plots/as_raw_curves_by_style.png)

Read the raw curves with care. Receiving TEs "decline" faster here mostly because they start from higher PPG, which
regresses more. That is why the model tests below control for production.

Table: `tables/as_raw_curves.csv`.

### Holdout: does style (or style x age) add anything beyond production and age?

Method:
- Rolling origin: each test season from 2020 to 2025 is predicted using only earlier seasons.
- Logistic regression predicts "still relevant next season". Ridge regression predicts next-season PPG.
- The baseline is the production baseline plus age squared.

![Holdout](plots/as_holdout.png)

| Position | Survival log-loss: + style | + style x age | Next PPG RMSE: + style | + style x age |
|---|---|---|---|---|
| QB | -0.006 (n.s.) | +0.009 (n.s.) | +0.04 (n.s.) | -0.01 (n.s.) |
| RB | -0.006 (n.s.) | -0.006 (n.s.) | +0.01 (n.s.) | -0.00 (n.s.) |
| WR | +0.004 (n.s.) | +0.005 (n.s.) | +0.02 (n.s.) | +0.02 (n.s.) |
| TE | -0.007 (n.s.) | -0.002 (n.s.) | **+0.02 worse** | +0.03 (n.s.) |

Each cell is the change against the baseline; negative means better. "n.s." means the 95% bootstrap interval includes
0. Table: `tables/as_holdout.csv`.

### In-sample tests (all 2016-2025 seasons, `tables/as_in_sample_tests.csv`)

| Position | Survival next season | Next-season PPG change with age |
|---|---|---|
| QB | Runners less likely to stay relevant (coef -1.32, p = .01) | Runners lose 0.59 PPG more per year of age than pocket QBs (block p = .03) |
| RB | Power backs slightly more likely to stay relevant (p = .07) | Receiving backs lose 0.52 PPG more per year of age (block p = .035) |
| WR | Short/slot and big red-zone receivers slightly less likely to stay relevant (p = .03 / .05) | No style x age effect (p = .32) |
| TE | Blockers more likely to stay relevant (+0.74, p = .006), because blockers keep roster spots | No effect (p = .29) |

These are leads only. There are 8 in-sample tests, the samples of older runners are small, and none of the leads
improved the holdout. The TE blocker survival effect is about keeping a roster spot, not about fantasy value.

---

## B. Do top producers regress less? (R46)

Method:
- Same baseline, target and rolling origin as step 2.
- Alternatives tested: PPG squared, a cubic spline in PPG, top-half and top-group position-rank tiers, and
  credibility interactions (PPG x games).
- The "top group" is QB12, RB24, WR36 and TE12.

![Calibration](plots/tr_calibration.png)

![Holdout](plots/tr_holdout.png)

| Position | Linear baseline RMSE | Best alternative | Change | Top group: average miss (actual - predicted) | Everyone else: average miss |
|---|---|---|---|---|---|
| QB | 3.95 | PPG squared | -0.03 (CI -0.055 to 0.000) | **-1.03** (top QBs fall further than predicted) | +0.10 |
| RB | 3.96 | spline | -0.02 (n.s.) | +0.43 | -0.02 |
| WR | 3.50 | rank tier | -0.00 (n.s.) | -0.42 | -0.73 |
| TE | 2.46 | PPG x games | -0.01 (n.s.) | +0.35 | -0.30 |

Read the misses relative to the rest of the position. The WR and TE gaps of about 0.3-0.65 PPG are real but small,
and none of the curved models captures them out of sample. The calibration chart shows the straight line tracking
actual next-season PPG in every band. The one band it misses is the top QB band, where it over-predicts.

Table: `tables/tr_holdout.csv`. Calibration by band: `tables/tr_calibration_by_ppg_band.csv`.

---

## Possible problems

| Problem | Effect | Solution |
|---|---|---|
| Only one season ahead | Dynasty values run to 2031, and style could matter over 3-5 years | Multi-year survival test (time to falling out of fantasy relevance) by style, if Kyle wants it |
| Few older runners and receiving backs | The in-sample age effects rest on small cells | Recheck after the 2026 season, and pool QB runner seasons back to 2010 using nflverse play-by-play (2016+ is used here) |
| The baseline is a ridge stand-in for the live credible PPG | The live formula could miss what the stand-in catches | Rerun Part B on the PC with live credible PPG as the production input |
| Labels are single-season | Noisy for veterans | Use multi-season labels in any rerun |
| 2026 target is partial (weeks 1-12) | Small downward shift in 2025 test-season errors | Rerun after week 18 |

## Recommendations

1. Make no changes to values, aging curves or credibility.
2. Optionally, watch the two in-sample leads (running QBs and receiving backs age faster) and retest them with the 2026
   season and a multi-year survival test before using them in dynasty curves.
3. The archetype work is complete for veteran values. The remaining open question is prospect archetypes from college
   data (R43 in RESEARCH_HANDOFF.md), only if Kyle asks.
