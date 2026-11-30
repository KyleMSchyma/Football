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

## Stricter test: each class trained only on classes 3+ years earlier (tn_03, 2026-11-29, R64)
Test classes 2016-2023 (635 players). For class Y every model was trained on classes <= Y - 3 only (what was known on
draft day), using pd_20's rolling predictions (`../exp_pick_penalty/pd20_oof_*.csv`). Slot = ordinal logit on log(pick);
post = the live form (log_pick unpenalized); post_old = the earlier penalized version quoted in MODELS_TECHNICAL_REFERENCE
2.6 / the guide; mixed = post + faller bump refit for each Y on classes <= Y - 3 (`tn_rolling_bump.csv`, odds x1.7-5.0).

| Pool | Any-tier Brier slot / post / mixed / old | Mixed - slot [95% class boot] | Any-tier AUC slot / post / mixed |
|---|---|---|---|
| Top 12 (96) | 0.200 / 0.195 / 0.189 / 0.215 | -0.011 [-0.027, +0.001] | 0.659 / 0.708 / 0.714 (model better *) |
| Top 24 (192) | 0.212 / 0.214 / 0.210 / 0.230 | -0.003 [-0.011, +0.006] | 0.732 / 0.736 / 0.744 |
| Top 48 (384) | 0.181 / 0.184 / 0.179 / 0.195 | -0.002 [-0.008, +0.006] | 0.780 / 0.766 / 0.780 |
| All (635) | 0.128 / 0.130 / 0.128 / 0.138 | -0.001 [-0.004, +0.003] | 0.844 / 0.828 / 0.835 |

- With honest training windows the edge from tn_01 mostly goes away: the live mixed model **ties draft slot** on accuracy
  in every pool. The one place it is ahead is the **top 12 per class**, where it ranks players better (AUC +0.05,
  significant by class bootstrap, not by player bootstrap) and is slightly ahead on Brier (not significant).
- Elite tier: a tie everywhere (top 12 Brier 0.222 mixed vs 0.221 slot).
- The older penalized version (the guide's source) is significantly worse than slot (top 24 +0.018, all +0.010), which is
  why the guide reads "slot as good or better". The live version fixed most of that gap.
- By position (top 24): QB model ahead (0.200 mixed vs 0.221 slot); RB even; WR and TE slot a little ahead.
- Every model under-predicts the top 12's any-tier rate (73% actual vs 64-67%): hit rates for top picks rose after the
  older training classes.
- mixed_strict (bump fit only on rolling odds, 2019-2023): weaker than mixed (too few fallers to fit 3 steps), file
  `tn_rolling_strict_mixed_2019_2023.csv`.
- Caveats: 8 test classes; the faller flag uses the pre-draft grade, which is itself leave-one-class-out.

Files: `tn_03_rolling.R`, `tn_04_rolling_charts.R`, `tn_rolling_metrics.csv`, `tn_rolling_bootstrap.csv`,
`tn_rolling_by_position.csv`, `tn_rolling_bump.csv`, `tn_rolling_strict_mixed_2019_2023.csv`, `tn_rolling_player_odds.csv`,
`tn_rolling_gap.png`.
