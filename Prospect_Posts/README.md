# Prospect Posts

X post images for the top 12 2027 prospects, built only from this repo's model outputs. Drafts for Kyle; nothing posts
automatically. Research/content only: nothing here changes a grade, a value or the site.

## Top 12 2027 prospects, three images each (2026-11-29)

`pp_01_top12_posts.py` writes 36 images (2400x3000, `outputs/images/`, not committed; the set Kyle reviews lives in the
project files `x_posts/top12_2027/`), `outputs/captions.md` (one caption draft per player) and
`outputs/top12_facts.json` (every number on the images). Run: `python3 pp_01_top12_posts.py` (pandas, matplotlib, pyreadr).

| Image | What it shows | Source |
|---|---|---|
| 1 Why he's rated this way | Step 1: the pre-draft model's SHAP drivers (what pushed his college grade up or down vs an average past prospect at his position), with his value and "better than X% of past [pos]s". Step 2: his tier odds from the college profile alone vs with the mock pick (mixed model). One-line takeaway. | `pd_<POS>_shap_prospects.csv`, `pd_pool.rds`, `pd_player_grades.csv`, `pd_post_2027_mock_grades.csv` |
| 2 How the top 12 compare | All 12 rows, his highlighted. Production, share of offense, efficiency, youth, recruiting, draft slot as within-position percentiles (100 = best), then pre-draft grade, mixed grade, elite-tier odds, value. | same + mock pick |
| 3 Scorecard | Initials badge in school colors (no photos), rank, position rank, OVR on the dynasty board, mock pick and range, pre/post/mixed grades, tier odds, value, projected PPG, three closest past prospects with their NFL result. | same + `pd_post_2027_mock_proj_ppg.csv`, `outputs/site_rookies_2026-11-25.json` |

Order = the site's `/rookie-rankings/` (Value, site default league 12-team SF PPR 2 FLEX, mixed model). Values come from
the site's own engine through `pp_values.js` (Node): run with `SITE=<prospect-actuary checkout>` to refresh
`outputs/site_values.json`; without it the last saved file is used.

### Comps (Kyle, 2026-11-29)
Every input becomes a percentile within position against past prospects, so each is judged on the same 0-100 scale.
Gap = weighted mean absolute percentile difference: college inputs weighted by mean |SHAP| (how much each moves the
pre-draft grade; zero-weight inputs ignored), draft slot weighted equal to the whole college profile (50/50). Pool =
drafted players at the position, 2010-2023 (NFL years 1-3 known). Match = 100 - gap (shown capped at 99%). Missing inputs
are skipped for that pair. A profile match, not a prediction. NFL result "never top-60" = best_finish_3yr of 60 or worse.

### Caveats
- SHAP files (`pd_<POS>_shap_prospects.csv`) are refreshed every Tuesday from 2026-12-01 (Kyle 11-29): refresh.sh runs
  `pd_03_interpret.R` after the 2027 regrade and pushes the SHAP files and `pd_pool.rds`, so a rerun of this script after
  the refresh gives current bars. Until the first such run the bars predate the 11-23 regrade.
- 2026 counting stats are a 12-game pace (pro-rated), not final; regrade after the December re-pull (R2).
- Big jumps from the mock pick (e.g. Cam Coleman WR12 8% to 46%) are mostly draft slot; post-draft WR odds at early picks
  run hot (handoff issue 32 on F#54).

## Prospect master file, all classes (2026-11-29)

Kyle: "a single master file that has all the prospect information within it including the shap values and every little
information", values in the site default league; then "All prospects" and "Only on football repo but it should be CSV
with JSON". `pp_02_master_file.py` (imports `pp_01_top12_posts.py`, which only draws images when run directly) writes:

- `outputs/prospects_master.csv`: one row per graded prospect, every class 2010-2027 (1,424 on 11-29: the pre-draft
  board's drafted QB/RB/WR/TE 2010-2026, the 93 projected 2027 prospects and 42 more from Kyle's mock), ~530 columns.
  Prefixes: `id_`, `val_` (site default league via the site engine: 2027 projected rookie value; earlier classes today's
  dynasty/redraft value and rank), `pre_` (pre-draft board incl. NFL outcome, drafted recalibration, proj/actual PPG),
  `post_` (post-draft grade row), `mock_` and `postin_` (2027 mock), `col_` (every college pool field),
  `in_<var>_value/_pct/_better/_shap` (every pre-draft model input), `hm_`, `why_`, `comp1-3_` (never the player himself),
  `shap_source`.
- `outputs/prospects_master.json`: the same, nested per prospect, with a `meta` block.
- `outputs/prospects_master_columns.csv`: data dictionary.

SHAP for classes before 2024: `pd_03_interpret.R` now scores every class (11-29). Until the PC runs it, QB/RB/WR rows
before 2024 are rebuilt exactly from the linear models and TE rows before 2024 are blank (`shap_source` says which).

`pp_03_site_data.py` writes only the compact 2027 file the site's player profiles read (`pre-draft/data/prospects_2027.json`).

Weekly: after the Tuesday refresh, `SITE=<site> python3 pp_01_top12_posts.py && python3 pp_02_master_file.py &&
SITE=<site> python3 pp_03_site_data.py`.
