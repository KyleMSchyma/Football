# Post-Draft Player Grades

The post-draft companion to [`../PreDraft_Model`](../PreDraft_Model/README.md). It gives
every drafted QB, RB, WR and TE from 2010-2026 a letter grade (A+, A, B, C or D; A+ to F before 2026-11-25) from the
**post-draft** version of each position model (college profile + draft pick + landing
spot), and puts it next to the pre-draft (college-only) grade so you can see how much
draft capital moved each player and each class.

Results page: https://claude.ai/artifact/CXjjafaBwrK84knShtR4n6 (offline copy:
`pd_post_player_grades.html`). It uses the same layout as the pre-draft grades page.

**What drives the model:** [PREDICTORS.md](PREDICTORS.md) explains, position by position,
which inputs the post-draft model leans on (permutation importance, odds per SD, PDP/ICE and
SHAP), how much draft capital dominates, and which high ranks come from data artifacts.
`pd_08_post_predictors.R` rebuilds it.

## Design

- **Source model:** the "post" tier ladder of each position model (QB/RB/TE phase 4, WR
  phase 6). It is an ordinal elastic net on college features + age + log(pick) + landing
  spot (vacated share, incumbent production), with tiers QB/RB 8/16/24, TE 6/12/18 (since 2026-11-12) and WR 12/24/36.
- **Scores:** 2010-2023 use leave-one-class-out (LOCO) predictions, and 2024-2026 use the
  final post model (trained on 2010-2023) from each position's board. Score = expected tier
  points = P(top) + P(top two) + P(any tier). 2027 is graded separately from a mock
  draft (see below).
- **Grade:** the same five-grade cut points as the pre-draft grades (A+ top 5%, A 85-95, B 65-85, C 25-65, D bottom 25%), applied to the
  percentile of the post-draft score among drafted players at the position in 2010-2023.
- **Join to pre-draft:** by position, class and pick (1,289 of 1,351 players match).
  `grade_move` = post grade step minus pre grade step.

## Findings (players with both grades, 2010-2023)

Any-tier hit rate by grade band, pre to post: A 59% to 66%, B 28% to 34%, C 14% to 10%,
D/F 13% to 4% (TE alone, TE18 tiers: A 46% to 59%, B 33% to 33%, C 14% to 16%, D/F 11% to 0%). Within-class rank correlation with actual tier rises from 0.31-0.45 to
0.49-0.61. The post model beats pick-only for QBs (QB16 AUC 0.91 vs 0.87) and trails it
slightly for RB, WR and TE.

## 2027 class from a mock draft (`pd_09_mock_2027.R`)

Nobody in the 2027 class has been drafted yet, so a mock draft stands in for the draft. Each
mocked QB, RB, WR and TE takes the mock's pick as his draft capital and the mock's team as his
landing spot, then goes through the same post-draft model as every drafted player. The current
run uses **Kyle's own 7-round 2027 mock** (made on the NFL Mock Draft Database simulator,
2026-11-15; Kyle picked for Minnesota, the simulator for everyone else). It has 80
fantasy-position picks out of 257. Three names differ from the board and are mapped to the
board's names (Ryan Coleman-Williams = Ryan Williams, Hollywood Smothers = Daylan Smothers,
Quintrevion Wisner = Tre Wisner); Brendan Sorsby is a 2026-class row on the board, so he is
skipped. The earlier run used the Renner 2027 mock (30 picks, rounds 1-3).

Inputs that don't exist yet are estimated:

- **College profile:** the player's 2027 row on the pre-draft board. On the 2024-2026 drafted
  players these columns match the position models' own columns almost exactly.
- **Age, breakout age and QB starter age:** fit from years since high school on the 2024-2026
  drafted players.
- **Combine:** the player is treated as an average tester at his position. Height and weight
  come from the mock for round 1 and are the position median otherwise.
- **Landing spot:** departures after 2026 are unknown. The vacated share is the 2010-2023
  median, every 2026 player is assumed to stay, and 2026 stats through week 9 are pro-rated to
  17 games.

**Check:** the 2024-2026 drafted players were scored the same way and compared with their real
post-draft scores. Spearman is QB .96, RB .95, WR .98 and TE .92. The estimate ran low for QB
and TE (by about 0.1), so the final grade maps the estimated score onto the real-score scale
with a per-position linear fit from that check. `post_grade_raw` keeps the uncalibrated grade.
After calibration, the share of players landing within one grade of their real grade is
QB 74%, RB 96%, WR 97% and TE 88%. The tier probabilities (`p_top`, `p_top2`, `p_any`) are
uncalibrated.

**Mock file:** the mock itself isn't stored here. The script reads it from `MOCK_FILE`
(columns: round, pick, team, team_abbr, player, pos, school, height_in, weight_lb), and the
picks it used appear in `pd_post_2027_mock_grades.csv`.

```bash
MOCK_FILE=mock_2027/mock_2027_fantasy_positions.csv MOCK_NAME="Our 7-round 2027 mock (2026-11-15)" ./run.sh pd_09_mock_2027.R phase9_log.txt
```

| File | What it holds |
|---|---|
| `pd_09_mock_2027.R` | The script |
| `pd_post_2027_mock_grades.csv` | One row per mocked player: pick, team, post-draft grade (calibrated and raw), pre-draft grade, `grade_move`, tier probabilities, estimated inputs |
| `pd_post_2027_mock_check.csv` | 2024-2026 check: real vs estimated post score and grade |
| `pd_post_2027_mock_inputs.csv` | Every model input for every mocked player (long format) |
| `phase9_log.txt` | Console log of the last run |

## Mixed draft model (`pd_11_mixed_model.R`, live since 2026-11-17)

The grades on the site come from the **mixed draft model**: the post-draft model above, plus
one correction. Players whose **pre-draft grade was in the A range (top 15%: A+ or A; A+, A or A- on the old scale) but whose
post-draft grade fell below it** get a bump on their odds of reaching each tier.

Why: from 2010-2023, those 75 "fallers" reached a tier 40% of the time, but the post-draft
model gave them about 25%. The NFL dropped them, but their college profile still carried
signal the draft-slot-heavy model threw away. In a leave-one-class-out backtest the bump
brought their predicted rate to 41% (actual 40%), improved log loss in 10 of 14 classes, and
held for every position and both halves of the period. Variants tried and rejected: a bump
only for drops of 2+ grade steps (weaker; one-step fallers also beat their grade), a bump for
every pre-draft A player (smaller, could be noise), and a bump that grows with the size of the
drop (worse: it lifted late-round players who fell to D, and all of them missed).

How: for each tier step k (top, top two, any), fit on 2010-2023
`logit P(hit_k) = a_k + qlogis(p_k) + b_k * faller` with the post-draft probability as an
offset. Fallers' odds are multiplied by `exp(b_k)` (about 3.2, 2.0 and 2.3 when first fit);
nobody else's probabilities change. The score moves by the change in expected tier points,
and grades are cut on the same fixed scale as before (percentiles of the original
2010-2023 post-draft scores), so only fallers' grades change. The 2027 mock grades get the same rule.

On the site, the post-draft page has a three-way switch: Pre-draft | Post-draft (`?model=post`, the
plain post-draft model) | Mixed (`?model=mixed`, the default). `pd_10_site_page.R` writes each
boosted row's plain post-draft values as `dr` so the page can show either view.

`pd_11` rewrites `pd_post_player_grades.csv` and `pd_post_2027_mock_grades.csv` in place
(draft-only values kept in `*_draft` columns, plus `mixed_faller`), recomputes the
validation, by-round, vs-pick and scale tables, and writes the fit to
`pd_mixed_model_fit.csv`. It is safe to rerun. **Run it after every `pd_07` or `pd_09` run**,
before the page and trade values (`dv_13`) are rebuilt.

## Custom Mock export (`pd_16_custom_mock_export.R`, Kyle 2026-12-01)

The site's Custom Mock tab (`custom-mock/`) lets a visitor give any 2027 prospect his own pick (1-257), or mark him
UDFA or College, and re-runs the post-draft model in the browser. pd_16 re-fits the ladder exactly as pd_09 and writes
`custom_mock_model.json`: per prospect (93 mocked + 41 on the pre-draft list) his three cumulative logits at pick 1
(inputs as pd_09: average-tester combine, estimated age, landing team from our mocks or an average landing spot) and
his pd_13 Proj. PPG line `c + m log(pick)`; per position the log-pick slope, the pd_09 calibration map, the 2010-2023
reference scores (grade percentile), pd_13's faller PPG bump and pd_12's UDFA rates; pd_11's faller odds bumps.
For a parallel-terms cumulative logit, `logit P(tier <= k | pick) = L_k + B log(pick)` is exact when the other inputs
are held. Gates: one slope for every player and step, exact at pick 100, calibration recovered, official mock odds and
Proj. PPG reproduced at each median pick. `pd_custom_mock_check.csv` holds the odds check. Runs after pd_09/11/12/13
(`./run.sh pd_16_custom_mock_export.R phase16_log.txt`); the weekly refresh publishes the JSON only if every gate passes.

## Running it

Needs the four position models' outputs (`../QB_Model`, `../RB_Model`, `../WR_Model`,
`../TE_Model`) and the pre-draft grades (`../PreDraft_Model/pd_player_grades.csv`, from
`pd_06_player_grades.R`). It also reuses `../PreDraft_Model/pd_common.R`. From this folder:

```bash
./run.sh pd_07_postdraft_grades.R phase7_log.txt
./run.sh pd_08_post_predictors.R phase8_log.txt
./run.sh pd_11_mixed_model.R phase11_mixed_log.txt   # mixed draft model, always last
```

`pd_10_site_page.R page.html` rebuilds the two data lines of the public post-draft page
(`window.PD` players + validation tables, `window.MOCK27` mock draft), including the
cross-position Value column read from `../Trade_Values/dv_rookie_board_values.csv` (PC:
`../Football2_Dynasty/`, written by `dv_13_league_presets.R`). The weekly refresh runs it every
Tuesday after the trade values.

`pd_08_post_predictors.R` only needs the position folders' model tables
(`qb_model_table.rds`, `rb_model_table.rds`, `te_model_table.rds`, `wr_model_table.rds` +
`phase5_finish_targets.csv`) and their `*_common.R` helpers. It refits the final post ladder
on 2010-2023 and takes about 1.5 minutes.

The script finds its sibling folders under either the repo names (`PreDraft_Model`, ...)
or Kyle's PC names (`Football2_PreDraft`, ...). The file name keeps its old `pd_07` prefix
from when it was Phase 7 of the pre-draft model, so older links and logs still match.

## Files

| File | What it holds |
|---|---|
| `pd_07_postdraft_grades.R` | The script |
| `pd_11_mixed_model.R` | Mixed draft model: faller bump on top of pd_07/pd_09 outputs |
| `pd_mixed_model_fit.csv` | The fitted faller bump (odds multiplier and 95% interval) per tier step |
| `pd_post_player_grades.csv` | Every graded player, with the pre-draft grade and `grade_move` |
| `pd_post_grade_scale.csv` | Grade cut points and score thresholds by position |
| `pd_post_grade_validation.csv` | Hit rates by post-draft grade, 2010-2023 |
| `pd_post_vs_pre_metrics.csv` | AUC and Spearman: pre-draft vs post-draft vs pick only |
| `pd_post_grade_vs_pick.csv` | Grade vs pick only vs pick + grade: AUC, Spearman, likelihood-ratio test |
| `pd_post_grade_by_round.csv` | Hit rates by grade band within draft-round bands |
| `pd_post_class_summary.csv` | Per class: average grade move, expected vs actual tier points |
| `plot_post_vs_pre.png` | Pre-draft vs post-draft percentile by position |
| `pd_post_player_grades.html` | Offline copy of the results page |
| `phase7_log.txt` | Console log of the last run |
| `PREDICTORS.md` | What drives the post-draft model, by position |
| `pd_08_post_predictors.R` | Refits the final post ladders and builds the predictor tables and plots |
| `pd_post_<pos>_importance.csv` | Permutation importance (AUC drop) with coefficients and odds per SD |
| `pd_post_<pos>_coefs.csv` | Every model column's ordinal coefficient, odds per SD and SD |
| `pd_post_<pos>_pdp_ice.csv` | PDP (id 0) and 40 ICE curves for the top 3 inputs |
| `pd_post_predictors_summary.csv` | Training n, hits, inputs kept, log-pick dominance by position |
| `plot_post_<pos>_importance.png`, `plot_post_<pos>_pdp_ice.png`, `plot_post_<pos>_shap.png` | Predictor plots |
| `phase8_log.txt` | Console log of the predictors run |
