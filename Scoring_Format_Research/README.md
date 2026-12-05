# Does league scoring change the prospect models? (research only, 2026-12-05)

**Question (Kyle):** would separate prospect models for full PPR vs half PPR, and for 6-pt vs 4-pt passing TDs,
change anything?

**Answer: no, not in a way worth building.** The prospect tiers are ranks within a position, and a scoring change
moves almost everyone at a position up or down together. Re-deriving every drafted player's tier (2010-2023) under each
setup changes **0.5% to 3%** of them, always by one tier and only next to a cut line. A model trained on each setup's
own tiers predicts that setup's tiers **no better** than the live full-PPR model: 94 of 100 Brier comparisons tie, the
5 "wins" are all in the rolling test only and none holds up in leave-one-class-out (the A127 adoption rule needs both).
Spearman (ranking) moves by ±0.00 to 0.03 either way. On the 2027 board a half-PPR or 6-pt model keeps 22-24 of each
position's top 24 and changes 0-4 of their grades, all by one letter. Nothing live changes. League scoring keeps
being handled where it already is: the Value column, rookie pick prices and trade values (A3, A156).

![Season ranks](sf_fig0_season_ranks.png)

## What was tested

Scoring setups (all regular season, nflverse weekly stats, rescored from the stat components):

| Code | Setup | Who it matters for |
|---|---|---|
| PPR4 | Full PPR, 4-pt pass TD | the live models (A3), site default scoring |
| HALF4 | Half PPR, 4-pt pass TD | RB / WR / TE |
| STD4 | Standard (no PPR), 4-pt | extreme reference only |
| PPR6 | Full PPR, 6-pt pass TD | QB |
| HALF6 | Half PPR, 6-pt pass TD | Kyle's League of Lampoons |
| DCONF | Half PPR, 6-pt pass TD, TE +0.5 per catch, first downs RB +0.25 / WR +0.5 / TE +1 | Kyle's Dynasty Confederates |

Steps:
1. `sf_00_season_stats.R`: download nflverse `stats_player` weekly 2010-2025, keep one row per player-season with
   standard points, receptions, pass TDs and rushing / receiving first downs (check: PPR minus standard = receptions in
   100% of player-seasons).
2. `sf_01_outcomes.R`: rank every season within position under each setup, then each prospect's best finish in NFL
   years 1-3 and tier (QB/RB 8/16/24, WR 12/24/36, TE 6/12/18). **The rebuilt full-PPR baseline matches the live
   tiers for 100% of players** (drafted tables and the pre-draft pool), so every difference below comes from scoring alone.
3. `sf_02_backtest.R pre|post`: for every setup, train the model recipe on that setup's tiers ("refit") and compare
   it with the model trained on the live full-PPR tiers ("keep"), **both scored against the setup's own tiers and
   points**. Recipe: per-position elastic-net logistic per tier rung (top / top two / any), alpha 0.5, class-grouped CV,
   live inputs and in-fold preprocessing; post-draft keeps log(pick) unpenalized (the PR #74 / #75 stand-in for the
   ordinalNet ladder). Validation: strict rolling (test 2016-2023, train on classes 3+ years older) and
   leave-one-class-out (LOCO) 2010-2023.
4. `sf_03_score.R`: Brier skill, AUC, Spearman of the tier score with the setup's 3-year points, A+ / A hit rates,
   how often the two models give a different grade letter, and a paired bootstrap (2,000 resamples) of refit minus keep.
5. `sf_04_board2027.R`: train once on 2010-2023 under each setup, score the 2027 pre-draft pool, compare ranks and grades.
6. `sf_05_charts.R`: charts.

## Results

### 1. Who changes tier (drafted players 2010-2023, 1,108 players, 264 with any-tier hits)

| Setup | QB (163) | RB (298) | WR (445) | TE (202) | All | Lose top tier / gain top tier |
|---|---|---|---|---|---|---|
| Half PPR | 0 | 11 | 16 | 3 | **30 (2.7%)** | 3 / 1 |
| 6-pt pass TD | 4 | 0 | 1 | 0 | **5 (0.5%)** | 2 / 0 |
| Half PPR + 6-pt (Lampoons) | 4 | 11 | 16 | 4 | **35 (3.2%)** | 5 / 1 |
| Confederates | 4 | 10 | 9 | 0 | **23 (2.1%)** | 4 / 1 |
| Standard (0 PPR), reference | 0 | 24 | 29 | 14 | 67 (6.0%) | 10 / 1 |

In the whole pre-draft pool (6,262 prospects incl. undrafted) it is 0.1% to 0.6%. Every move is exactly one tier.
The Confederates' TE premium + first-down bonus puts TEs back exactly where full PPR has them (0 changes).

![Tier changes](sf_fig1_tier_changes.png)
![Transitions](sf_fig2_transitions.png)

Who moves (full list in `out/sf_movers_post.csv`): with 6-pt TDs, Ryan Tannehill and Justin Fields drop from QB8 to
tier 2 and Sam Bradford from 2 to 3 (rushing QBs lose a little share); Mike Glennon rises to tier 3. In half PPR,
catch-first backs drop a tier (Nyheim Hines, D'Andre Swift, Kenyan Drake, Rhamondre Stevenson 1 to 2) and
yards-and-TD backs rise (Carlos Hyde, Ronald Jones, Kenneth Walker); WR deep threats rise (Amari Cooper 2 to 1,
Mike Williams, Tavon Austin, Christian Watson) and volume slot types drop (Wan'Dale Robinson, Michael Wilson 1 to 2);
Kyle Pitts drops from TE6 to tier 2.

### 2. Does a separate model predict its own scoring better? No.

All positions together, Brier skill (higher = better) and Spearman with 3-year points:

| | Post-draft rolling keep / refit | Post-draft LOCO keep / refit | Pre-draft rolling keep / refit | Pre-draft LOCO keep / refit |
|---|---|---|---|---|
| Half PPR, skill | .248 / .258 | .258 / .257 | .178 / .182 | .211 / .210 |
| Half PPR, Spearman | .609 / .617 | .661 / .658 | .465 / .467 | .506 / .508 |
| 6-pt TD, skill | .243 / .243 | .245 / .246 | .174 / .174 | .200 / .198 |
| Lampoons, skill | .244 / .253 | .252 / .251 | .176 / .179 | .209 / .205 |
| Confederates, skill | .247 / .247 | .252 / .254 | .176 / .175 | .204 / .200 |

Paired bootstrap verdicts (4 positions + all x 5 setups x 2 schemes x pre/post = 100 per metric):
- **Brier:** 94 ties, 5 refit better, 1 refit worse. The 5 wins are post-draft WR and all-positions half PPR / Lampoons
  (-2.8% / -1.3% Brier) and pre-draft WR standard, **all in the rolling test only**; LOCO for the same cells ties or
  leans the other way (post WR half PPR +0.04%). None passes "better in rolling and lower in LOCO" (A127).
- **Spearman:** 77 ties, 13 refit better, 10 refit worse, every difference 0.03 or less, no position consistently
  ahead (pre-draft TE half PPR +0.02 LOCO but tie rolling; post-draft RB half PPR -0.02 rolling).
- **A+ hit rates** (share of A+ prospects who hit any tier): post-draft 86-88% keep vs 86-92% refit; pre-draft 41% vs
  40-43%. Same story.

![Brier](sf_fig3_brier_refit_vs_keep.png)
![Spearman](sf_fig4_spearman.png)

### 3. How many grades would differ on the same players (LOCO, every class once)

| Setup | Post-draft letters changed (of 1,108) | A+ that stay A+ | Pre-draft letters changed (of 6,262) | A+ that stay A+ |
|---|---|---|---|---|
| Half PPR | 56 (5.1%) | 61 of 64 | 296 (4.7%) | 303 of 317 |
| 6-pt TD | 22 (2.0%) | 64 of 64 | 106 (1.7%) | 312 of 317 |
| Lampoons | 70 (6.3%) | 61 of 64 | 356 (5.7%) | 300 of 317 |
| Confederates | 40 (3.6%) | 63 of 64 | 266 (4.2%) | 295 of 317 |

Changes are one letter at a time, mostly between B, C and D in the middle of the pool.

### 4. 2027 pre-draft board

| Position | Setup | Top-24 kept in top 24 | Top-12 kept in top 12 | Top-24 grade changes | Biggest top-24 move |
|---|---|---|---|---|---|
| QB | 6-pt TD (also Lampoons / Confederates) | 23 | 11 | 2 | 12 spots (Jax Leatherwood 24 to 36) |
| RB | Half PPR | 24 | 12 | 0 | 4 |
| WR | Half PPR | 23 | 11 | 0 | 6 |
| TE | Half PPR | 22 | 11 | 4 | 4 |
| RB / WR / TE | Confederates | 23-24 | 12 | 0 | 0-6 |

![2027 board](sf_fig5_board2027.png)

## Why (in plain words)

A tier asks "was he a top-8 RB?", not "how many points did he score?". Switching to half PPR takes points away from
every RB, so the ranking barely moves: season ranks under full and half PPR correlate 0.987-0.997 (top chart). Only a
player sitting right on a cut line, with an unusual mix (a lot of catches for his yards, or a lot of rushing for a QB),
can cross it. The models then see almost the same hitters, so they learn almost the same weights. Where scoring really
matters is **across positions** (a QB vs a WR in 6-pt superflex) and in **how many points** a hit is worth. The site
already handles both through the league settings: the Value column, rookie pick values and trade values rescore points
for the chosen league.

## Possible problems, solutions and recommendations

1. **Stand-in models.** The refit uses the per-rung elastic net, not the exact live chosen models (WR 5-input GLM, TE
   ensemble, post-draft ordinalNet ladder), because ordinalNet / xgboost can't be installed in the cloud container.
   "Keep" and "refit" use the same recipe, so the comparison is fair; absolute skill numbers differ a little from the
   live files. The 2027 board check is the stand-in too, not the live board.
2. **Small top tiers.** QB and TE top tiers have 21 and 14 drafted hits, so a few players moving can swing rolling
   results; that is why the 5 rolling "wins" don't survive LOCO.
3. **Data source.** Outcomes were rebuilt from the nflverse `stats_player` release (the old `player_stats` release stops
   at 2024). The full-PPR rebuild matched the live tiers for every player, so this did not matter.
4. **Recommendation:** keep one set of prospect models trained on full PPR (A3 stays, A156 added). No separate scoring
   models. If ever wanted for display, a league-specific note could flag the few prospects whose profile is
   scoring-sensitive (catch-first RBs, rushing QBs), but the data says grades would barely move (R99, low priority).

## Files

- `sf_fig0_season_ranks.png` ... `sf_fig5_board2027.png`: charts above
- `out/sf_check_live.csv`: rebuilt baseline vs live tiers (all 1.0)
- `out/sf_tier_changes.csv`, `out/sf_transitions.csv`, `out/sf_movers_post.csv`: who changes tier
- `out/sf_outcomes_post.csv`, `out/sf_outcomes_pre.csv`: tier and 3-year points per setup for every prospect
- `out/sf_post_oof.csv`, `out/sf_pre_oof.csv`: every held-out prediction (keep and refit per setup)
- `out/sf_metrics.csv`, `out/sf_boot.csv`, `out/sf_grade_changes.csv`: scores, bootstrap, grade transitions
- `out/sf_board2027.csv`, `out/sf_board2027_summary.csv`: 2027 board under each setup
- `out/sf_0*_log.txt`: printouts; `cache/sf_season_components.csv.gz`: rescorable season stats 2010-2025
