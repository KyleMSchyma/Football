# New inputs for the pre-draft prospect models (research, 2026-11-30)

Kyle said yes to testing new college inputs, starting with WR (the weakest position). The 11-30 predictor-selection
study (`Predictor_Selection/`, F#68) showed tuning can't help: the models are limited by what they know. This asks whether
**new information** helps. Research only: models, grades and the site are unchanged.

## What was tested
All inputs come from CollegeFootballData.com via cfbfastR (already cached on the PC; nothing new pulled, no banned sources).
The pre-draft models stay college-only (no combine, no draft slot).

| Block | Input | What it measures |
|---|---|---|
| Trajectory (every class) | Share trend | slope of his share of team receiving yards across college seasons |
| | Jump into final season | primary-season share minus the season before |
| | Production in first 2 years | best share in his first two seasons out of high school |
| | Earlier peak share | best share before his primary season |
| Target share (2013+ seasons, so classes 2014+) | Target share | share of team pass plays he was targeted on (cfbd usage), final season |
| | Best target share, target-share trend | best season; final minus previous |
| | Yards per target, catch rate | yards (catches) / estimated targets (target share x team pass attempts, 20+) |
| | PPA per target | predicted points added per pass play to him (cfbd PPA, 20+ plays) |
| Early declare | Early declare x production | `early` and years since high school are **already live inputs**; this tests "young and productive" |

**Yards per route run was not tested:** routes run are only in PFF's proprietary data. Yards per team pass attempt
(`p_ypta`) is the usual public stand-in and is already a live WR/TE input. QB/RB used the matching blocks (QB: AY/A trend,
usage, PPA per pass/rush; RB: scrimmage-share trend, usage, PPA per rush, receiving usage).

**How:** the same pool, targets (top tier / top two / any tier in NFL years 1-3), preprocessing and folds as the live
`pd_02_models.R`. Each new input was added to the live WR 5-input GLM one at a time, and each block was added to the live
elastic net. Three tests: strict rolling (class Y predicted only from classes <= Y-3, 2016-23; the main test),
leave-one-class-out 2010-23, and LOCO on 2014-23 classes only (where target share exists for everyone). Inputs were fixed in
advance; the penalty is tuned inside each training fold. Score: Brier skill vs the base rate, averaged over the three tiers;
1,000-draw class bootstrap of each version minus its base model.

## Result for WR (`plot_WR_gain.png`, `ni_bootstrap_vs_base.csv`)

| Model | Strict rolling | LOCO 2010-23 | LOCO 2014-23 | WR36 hits in each class's top 12 (rolling) |
|---|---|---|---|---|
| **Live 5-input GLM** | **0.128** | 0.161 | 0.184 | 29 of 59 |
| + PPA per target | 0.138 (+.010, CI +.004 to +.017) | 0.171 (+.009, n.s.) | 0.203 (+.020, CI -.000 to +.039) | 31 |
| + Jump into final season | 0.154 (+.027, n.s.) | 0.188 (+.027, CI +.002 to +.058) | 0.189 (+.005, n.s.) | 33 |
| + Production in first 2 years | 0.142 (+.014, n.s.) | 0.184 (+.022, n.s.) | 0.197 (+.013, n.s.) | 33 |
| + Target share (final season) | 0.120 (-.008) | 0.152 (-.009) | 0.178 (-.005) | 29 |
| + Catch rate | 0.126 (-.002) | 0.148 (-.013, worse) | 0.167 (-.017, worse) | 28 |
| + Early declare x production | 0.113 (-.015, worse) | 0.154 (-.008) | 0.178 (-.006) | 29 |
| Live elastic net | 0.124 | 0.195 | 0.178 | 31 |
| Elastic net + trajectory block | 0.137 (+.013, n.s.) | 0.202 (+.007) | 0.178 (-.001) | 31 |
| Elastic net + target-share block | 0.121 (-.003) | 0.195 (-.001) | 0.180 (+.002) | 31 |
| Elastic net + all new inputs | 0.123 (-.001) | 0.191 (-.004) | 0.178 (-.001) | 30 |

**Plain English:**
- **Target share adds nothing.** On its own it is a strong signal (top fifth of WRs hit 11%, bottom fifth 0.3%;
  `plot_WR_signal.png`), but it moves with receiving-yards share (rank correlation .73), which the model already has.
  Same for best target share and yards per target. This repeats the 11-10 finding with the drafted-only model.
- **Two leads, neither proven.** *PPA per target* (how much each pass to him gained, in expected points) is the only input
  that is better in all three tests, and clearly so in the main one. *Jump into final season* is the biggest gain on
  average (+.027) but is clearly better in one test only. With 11 inputs x 3 tests, one or two "clear" results are expected
  by chance, so these are leads to confirm on new data, not wins.
- **Early declares:** being young is already in the model, and it matters a lot (`plot_early_declare.png`: among the most
  productive WRs, 21% of early declares hit vs 6% of 4+ year players). Adding "young x productive" on top made things
  slightly worse: the model already captures it.
- **Adding blocks of inputs to the elastic net never helps** at any position (`plot_blocks_all_positions.png`); at RB the
  usage block is clearly worse (-.034 rolling). More inputs with these few hits mainly adds noise.

## Other positions (model parity)
Nothing wins outside WR. QB: usage block +.027 in LOCO 2014-23 only (rolling -.004); PPA per pass no help. RB: usage
block and all new inputs clearly worse in rolling; PPA per rush slightly positive in all three tests but not significant
(+.005 / +.014 / +.015). TE: PPA per target no help (-.017 rolling); share trend and jump clearly worse in rolling. So the
WR PPA lead does not carry over to TE, which makes a chance finding more likely.

## Recommendation
Keep the live models. Lock in "WR 5-input GLM + PPA per target" (and separately "+ jump into final season") as the
pre-registered candidates and check them on the 2024 class when its 3-year window closes (after the 2026 season, with R69).
Only switch if they beat the live GLM there too. Target share, catch rate and early-declare interactions are closed.

## Files
`ni_01_test.R` (R; `Rscript ni_01_test.R WR`, run from a folder beside `PreDraft_Model`/`Football2_PreDraft`; reads the
pool, rebuilds the per-season table exactly as pd_01 without writing, reads cached `cfbd_usage_raw.rds` / `cfbd_ppa_raw.rds`),
`ni_02_results.py` (summary + charts), `ni_<POS>_oof.csv`, `ni_<POS>_features.csv`, `ni_<POS>_coverage.csv`,
`ni_<POS>_log.txt`, `ni_scores.csv`, `ni_bootstrap_vs_base.csv`, `ni_WR_univariate.csv`, `ni_WR_top12_caught.csv`,
`ni_early_declare.csv`, charts `plot_WR_gain.png`, `plot_QB/RB/TE_gain.png`, `plot_blocks_all_positions.png`,
`plot_WR_signal.png`, `plot_WR_coverage.png`, `plot_early_declare.png`. Run time on the PC 10-16 min per position.
