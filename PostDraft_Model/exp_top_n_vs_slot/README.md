# Draft slot vs the post-draft and mixed models on each class's top prospects (research only, 2026-11-29)

Kyle: "Can we test this for the top 12, then top 24, then top 48 prospects for each year? I'm thinking that it is fitting
the 'worst' players best on average than the actual players that we would be wanting to target."

## Set-up
- Players: drafted QB/RB/WR/TE, classes 2010-2023 (outcomes complete), n = 1,108, from `../pd_post_player_grades.csv`.
- Pools per class, all positions together, ranked by NFL draft pick: top 12 (168 players), top 24 (336), top 48 (672), all.
  Draft pick defines the pool so neither side picks its own players.
- Odds compared, all held out by leaving one class out:
  - **slot**: logit P(step) = a + b log(pick), per position and ladder step (fit here, `tn_01`).
  - **post**: post-draft elastic net (`p_*_draft` columns).
  - **mixed**: live mixed model (`p_*` columns). The faller bump (3 numbers) was fit on all 2010-2023, so mixed is a
    little optimistic here.
- Steps: top tier (QB8/RB8/WR12/TE6), top two (16/16/24/12), any tier (24/24/36/18). Brier per step, 4-outcome log loss,
  AUC inside the pool, average odds vs actual rate. 2,000-draw class bootstrap of model minus slot.

## Results (any-tier Brier; lower is better)
| Pool | Slot | Post | Mixed | Post - slot [95%] | Mixed - slot [95%] | AUC slot / post / mixed |
|---|---|---|---|---|---|---|
| Top 12 | 0.197 | 0.189 | 0.187 | -0.008 [-0.020, +0.003] | -0.010 [-0.024, +0.003] | 0.706 / 0.727 / 0.729 |
| Top 24 | 0.218 | 0.211 | 0.208 | -0.007 [-0.014, -0.002] * | -0.011 [-0.019, -0.003] * | 0.712 / 0.727 / 0.738 |
| Top 48 | 0.182 | 0.178 | 0.175 | -0.004 [-0.007, -0.001] * | -0.007 [-0.012, -0.002] * | 0.767 / 0.776 / 0.785 |
| All drafted | 0.128 | 0.126 | 0.125 | -0.002 [-0.004, -0.000] * | -0.004 [-0.007, -0.001] * | 0.838 / 0.842 / 0.846 |

Relative to slot, the post model's any-tier edge is 4.1% (top 12), 3.3% (top 24), 2.2% (top 48), 1.7% (all): Kyle's hunch
holds. The model's edge is biggest among the players we would target, and the all-player number dilutes it with late picks
that both sides call near zero.

Top tier (elite) is the exception: slot is slightly better in every pool (top 12 0.203 vs 0.212 post / 0.208 mixed),
never significantly. The post model over-states elite odds for the top 12 (38.5% average vs 36.3% actual) and under-states
any-tier odds for the top 24 (50.5% vs 53.3%); slot is close on both (`tn_calibration.png`).

By position inside the top 48 (`tn_by_position.csv`): QB is where the model clearly wins (any-tier Brier 0.152 post /
0.146 mixed vs 0.172 slot); WR a small win; RB and TE about even.

## Caveats
- This test does not match the one quoted on the guide and in MODELS_TECHNICAL_REFERENCE section 2.6 (Phase 3 position
  models, rolling origin 2016-2023, "top-24 season" hit, where slot looked as good or better at WR/RB/TE). Here the live
  grade model (pd_07), the tier ladder and leave-one-class-out 2010-2023 are used. On this test the model is a little
  better than slot even on all players.
- Leave-one-class-out trains on later classes too (both sides). Pools are small (12 a class); top-12 gaps are not
  significant.

## Files
`tn_01_top_n_vs_slot.R` (all numbers), `tn_02_charts.R`, `tn_metrics.csv`, `tn_bootstrap.csv`, `tn_by_position.csv`,
`tn_player_odds.csv`, `tn_brier_gap.png`, `tn_calibration.png`.
