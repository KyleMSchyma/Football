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

## 2027 prospect master file (2026-11-29)

Kyle: "a single master file that has all the prospect information within it including the shap values and every little
information", values in the site default league. `pp_02_master_file.py` (imports `pp_01_top12_posts.py`, which only draws
images when run directly) writes:

- `outputs/prospects_2027_master.csv`: one row per 2027 prospect (pre-draft board + everyone in Kyle's mock, 135 on
  11-29), ~480 columns. Prefixes: `id_`, `val_` (site default league values via the site engine), `pre_` (pre-draft board,
  drafted recalibration, P(declare), proj PPG), `mock_` (post-draft, mixed, best/worst mock pick, proj PPG), `postin_`
  (post-draft model inputs at his mock pick), `col_` (every college pool field), `in_<var>_value/_pct/_better/_shap`
  (every pre-draft model input: value, percentile, oriented percentile, SHAP), `hm_` (heatmap percentiles), `why_`
  (top drivers), `comp1-3_` (comps; college profile only for prospects not in the mock).
- `outputs/prospects_2027_master.json`: the same, nested per prospect, with a `meta` block (league, as-of, license, notes).
- `outputs/prospects_2027_columns.csv`: data dictionary.

Weekly: after the Tuesday refresh pushes new grades and SHAP files, run
`SITE=<site> python3 pp_01_top12_posts.py && python3 pp_02_master_file.py`.
