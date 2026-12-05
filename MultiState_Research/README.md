# Multi-state career models for dynasty values (2026-12-04, RESEARCH ONLY)

Kyle's learning item 5: survival and multi-state models. Treat an NFL career like an actuarial policy that moves
between states each season (starter, bench, part season, out, retired) with fitted transition probabilities, and test
whether that beats the live dynasty model's survival and aging pieces. Nothing live changed.

## Short answer

**The multi-state chain is the better description of a career, but it doesn't make dynasty values more accurate.**

- The chain predicts **who is still playing** 1 to 5 seasons out much better than the live model (Brier score lower at
  every horizon, all significant). The live model says 78% of backtest players are still playing next season; the
  truth is 82%, and the chain says 82%. Five seasons out: live 31%, chain 35%, actual 36%.
- It also predicts **games played** a little better (significant at 2 to 4 seasons out).
- But the **dynasty value ranking ties** (Spearman .701 vs .699, not significant) and the value error is a hair worse
  (+0.4%, significant but tiny). The live model already gets total games right (its availability model makes up for
  the low survival), and the players the chain "brings back" are mostly backups worth almost nothing.
- Letting the chain also drive **production** (starter vs bench by age) is worse, and a **textbook chain** that only
  knows state and age (not the player's own level) is much worse (.622). The player's credible PPG carries most of the
  information; the state adds little on top.

**Kyle's decision (2026-12-04 evening):** for actuarial consistency, one survival model: the health chain drives both
the profile career odds AND the still-playing / games part of dynasty values (A147, supersedes A146). PPG aging stays
live. Scheduled for the Saturday 12-05 batch. Preview of value moves: `out/ms_2026_value_preview_top150.csv` and the
section below.

**Original recommendation (before Kyle's decision):** keep the live S(t) x availability x aging engine for values (A146). The chain is worth keeping as a
display/explanation tool (career odds by season, chance he is still playing in 2029) if Kyle wants that on profiles
(R90). It is not a fix for old-QB survival (R8): the chain is no better there.

## The method in plain words

An actuary pricing disability insurance doesn't ask only "is this person alive next year?" They ask "will they be
healthy, disabled, recovered or dead next year?", because each state pays differently and each state has its own odds
of moving to the others. That is a **multi-state model**. The table of one-year moves is a **transition matrix**, and
multiplying it year after year (a **Markov chain**) gives the odds of being in each state in any future year.

For a football career the states are, each season:

| State | Definition |
|---|---|
| Starter | played half or more of the team's games and PPG at or above that season's startable line (QB24 / RB24 / WR36 / TE12) |
| Bench | half or more of the games, PPG below the line |
| Part season | 1 game to under half (hurt, suspended, part-time role) |
| Out 1 yr | no games this season (can come back) |
| Out 2 yrs | no games two seasons in a row (can still come back) |
| Retired | three seasons out. Absorbing: of 1,493 players out three straight seasons, 16 ever played again |

The live model treats a season with no games as the end of a career (it multiplies "still playing" odds forward and
never lets anyone return). That is a **two-state** (alive / dead) survival model.

### What actually happens (raw one-season moves, 2009-2024)

![Transitions](ms_plot_transitions.png)

How to read it: a QB starter stays a starter 70% of the time; an RB starter only 54% (31% drop to bench). A
part-season player is out of the league the next year about half the time (RB 48%, WR 52%). After a full season out,
12 to 26% come back, but almost never as a starter (1-3 players a year).

### Fitted transitions: the same moves as a function of age

Each row of the matrix is a multinomial logistic regression (one per position):
`next state ~ current state + credible PPG + age spline + years in league + log(pick) + availability`. The out states
(few rows) are pooled across positions. Here is a typical starter's next season by age:

![Age curves](ms_plot_age_curves.png)

RB starters fall off a cliff from 25 to 29 (stay-a-starter odds 62% -> 34%); WRs decline steadily; QBs barely move.
This is the same aging story as the live model, told as state moves instead of a PPG curve.

### Who comes back after a full season out?

![Comebacks](ms_plot_comebacks.png)

Young QBs and TEs come back most (about 1 in 3). Points scored after a 0-game season were only **1.0% of all backtest
value** (28 of 2,122 players), which is why fixing this doesn't move values.

### Example: career odds on the current board

![Careers](ms_plot_careers.png)

Christian McCaffrey (30): the chain gives him about a 30% chance to still be a starter in 2029, and spreads the rest
over bench, part season and out. The live model's dashed line only tracks "still playing", which says nothing about
which role he plays. (Jeremiyah Love starts with a part-season 2026, so the chain begins him there.)

## Backtest: same players, same outcome as the live model

Week-9 snapshots 2016-2020 (2,122 players), every model fit only on seasons up to Y-2, outcome = discounted points
over replacement over the next five seasons (exactly the live `dv_v4_backtest.csv`, reproduced to the decimal first).
The rest of the current season is valued the live way in every variant.

| Variant | What replaces what | Spearman | Pred / actual | RMSE vs live (95% CI) |
|---|---|---|---|---|
| Live | S(t) logistic x availability model x PPG aging | .699 | 0.99 | - |
| **Health chain** (ms_h) | Starter+Bench / Part / Out1 / Out2 / Retired replace S(t) x availability; PPG aging live | **.701** (+.001, -.001 to +.004) | 0.99 | +0.29 (+0.02 to +0.59) |
| Chain survival x live availability (ms_s) | only S(t) swapped for the chain's chance of still playing; live availability and aging kept | .701 (+.002, n.s.) | 1.02 | +0.24 (-0.11 to +0.66) |
| Production chain (ms_p) | Starter / Bench / Part chain; value = P(starter) x games x bell-curve excess of a starter; PPG aging live | .696 (-.003, n.s.) | 0.98 (QB 1.27, TE 0.72) | +1.74 (+0.75 to +2.84) |
| Textbook chain (ms_0) | state + age only; value = average points over the line per state | .622 (-.077, sig.) | 0.81 | +7.8 (+3.8 to +12.2) |

![Backtest](ms_plot_backtest.png)

### Where the chain wins: staying in the league and games

![Still playing](ms_plot_still_playing.png)

| Seasons ahead | Actual still playing | Live S(t) | Chain | Brier, chain minus live (95% CI) |
|---|---|---|---|---|
| 1 | 82.4% | 77.8% | 82.5% | -.0078 (-.012 to -.004) |
| 2 | 69.2% | 61.9% | 67.5% | -.0141 (-.019 to -.009) |
| 3 | 55.8% | 49.5% | 54.8% | -.0127 (-.018 to -.007) |
| 4 | 45.2% | 39.5% | 43.9% | -.0099 (-.014 to -.005) |
| 5 | 35.8% | 31.1% | 34.5% | -.0066 (-.010 to -.003) |

By position and age (`out/ms_calibration_by_age.csv`): the chain fixes the live model's low survival for young RBs,
WRs and TEs; both models are too high for WRs 27-30 and for old QBs at 3 seasons out (old-QB survival, R8, not fixed).

### 2026 board if the health chain were used

Top-100 order barely moves (Spearman .993 with live). Values rise a few percent for young players (more chance to come
back from a lost season); Trevor Lawrence 205 -> 219 raw, Dak Prescott 205 -> 195. Full list
`out/ms_2026_board_compare.csv` (raw value units, not 100k).

## Preview: how 2026 dynasty values move with the health chain (reference league, 100k scale)

Top 150 by live value. Median move -1.9%; the top 100 order stays close (Spearman .993, 18 players move 5+ spots).
By age the chain lifts the young and trims the old (median: under 24 +1.5%, 24-27 -2.0%, 27-30 -4.2%, 30+ -7.2%).

| Biggest risers (veterans) | Live -> chain | | Biggest fallers | Live -> chain | |
|---|---|---|---|---|---|
| Caleb Williams QB | 41,049 -> 43,770 | +6.6% | Daniel Jones QB | 4,773 -> 2,890 | -39% |
| Sam Darnold QB | 14,781 -> 15,671 | +6.0% | Davante Adams WR (33.7) | 11,062 -> 7,232 | -35% |
| Anthony Richardson QB | 9,625 -> 10,190 | +5.9% | Malik Willis QB | 6,397 -> 4,521 | -29% |
| Baker Mayfield QB | 13,164 -> 13,890 | +5.5% | Kirk Cousins QB (38) | 16,482 -> 12,700 | -23% |
| Trevor Lawrence QB | 43,761 -> 45,991 | +5.1% | Jacoby Brissett QB | 11,450 -> 8,974 | -22% |
| Jayden Daniels QB | 36,943 -> 38,819 | +5.1% | Geno Smith QB (35.9) | 13,461 -> 10,711 | -20% |
| Ashton Jeanty RB | 48,828 -> 51,147 | +4.7% | De'Von Achane RB | 7,447 -> 6,276 | -16% |

Watch item (FIXED, see the next section): the "Part season" state mixed hurt starters with part-time players. A starter who has missed half his
team's games so far (Achane) starts the chain in Part and inherits part-timers' high exit odds (24% out in 2027). The
live model is also harsh on him (S 2031 = .49 vs chain .41 playing). Splitting Part into "injured" (injury report /
IR, from cache_role) and "part-time role" is the first fix to try if the Saturday build shows this on other stars (R91).

## Fixing the injured-star weak spot (R91, Kyle 2026-12-05; `ms_04_part_split.R`)

Kyle: "look at their individual PPG and snap counts... to determine if they were really the starter or backup this
season and previous seasons." Tested four fixes in the same backtest (health chain, everything else equal):

| Fix | Rule | Value Spearman | RMSE vs live | RMSE vs unfixed chain (95% CI) | 2026 Achane / Hurts / Lamar (100k) |
|---|---|---|---|---|---|
| Live | - | .699 | 69.85 | | 7,447 / 18,616 / 18,167 |
| Unfixed chain | one Part state | .701 | 70.14 | - | 6,276 / 16,786 / 17,079 |
| Injury report | Part split: 3+ weeks Out/Doubtful or Reserve/PUP = injured (2012+; PPG proxy before) | .701 | 69.97 | -0.17 (-0.30 to -0.05) | 7,045 / 19,170 / 19,477 |
| PPG slope | no split; Part gets its own credible-PPG slope | .701 | 70.07 | -0.07 (-0.15 to +0.01) | 6,670 / 18,436 / 18,832 |
| Injury + slope | both | .701 | 69.93 | -0.22 (-0.38 to -0.04) | 7,098 / 19,327 / 19,643 |
| **Role (Kyle's rule)** | Part split: starter role when active (snap share >= 60%, depth #1 if no snaps; QB started half his games) OR PPG at/above the line OR Starter last season | .701 | 69.96 | -0.18 (-0.46 to +0.07) | 7,614 / 18,035 / 18,367 |
| Role + slope | Kyle's rule + Part PPG slope | .701 | **69.88** | -0.26 (-0.54 to +0.05) | 7,614 / 19,381 / 19,772 |
| **Role + slope, RB team-relative (chosen)** | as above, but an RB counts as a lead / co-lead back if his snap share is >= 40% or he led his team's RBs in snaps in most games played (split backfields, Kyle 12-05) | .701 | 69.89 | -0.25 (-0.54 to +0.02) | 7,147 / 19,360 / 19,746 |

What the split shows (next season after a part season, all positions 2009-2024, `out/ms4_part_next_state.csv`):

| Part season type | Starter next year | Out of the league | 
|---|---|---|
| Role rule: starter who missed time (15% of part seasons) | 14.7% | 32% |
| Role rule: part-timer / backup | 1.2% | 48% |
| Injury-report rule: injured | 8.5% | 38% |
| Injury-report rule: not injured | 1.4% | 49% |

![Injured-star fix](ms_plot_injured_fix.png)

Split backfields (`out/ms4_rb_split_backfield.csv`, RB part seasons 2012-2024): a fixed 60% snap cutoff tags only 58
RBs as lead backs who missed time (26% starter next year); the team-relative rule tags 101 (17% starter, 30% out) and
leaves part-timers the same (1.3% starter, 51% out). Both tie in the backtest; the team-relative rule is chosen because
it doesn't call a 50/50 committee back a part-timer. Cost: the lead-back group is a bit weaker on average, so Achane
lands at 7,147 (live 7,447) instead of 7,614.

Kyle's role rule separates the two groups more sharply than the injury report does. Every fix ties live on ranking;
role + slope has the lowest error (level with live, 69.88 vs 69.85; RB team-relative 69.89) and brings hurt starters back: Achane 6,276 ->
7,614 (above live), Hurts and Lamar above live, Dart and the hurt rookies (Omar Cooper Jr., Jordyn Tyson) up. Davante Adams
stays about -30% (age 33.7 plus a part season: the chain's exit odds for old receivers are real). Top-150 median move vs
live becomes +2.1% (unfixed chain -1.9%). Snap share is used only to classify the state, never in credible PPG (A64 /
starter-rate research kept). Caveat: only 15 backtest players were hurt starters at week 9, so the backtest can't
confirm the fix on that group alone (their value level: live .90, unfixed .88, role + slope .90).

## Caveats

- Snapshot start state is a stand-in: week 9 is mid-season, so a player under half the team's games so far starts in
  Part. The chain is fit on full-season states.
- Covariates are carried forward with the live mean PPG path (a "mean-field" shortcut), not simulated path by path.
- Games are counted from weekly stat rows (as live): an active player with no stats in a week doesn't count.
- Out-state transitions are pooled over positions (few rows), with position as an input.
- One backtest design (2016-2020 snapshots). Many comparisons; the value tie is clear, the calibration gain is large
  relative to its interval.

## Files

| File | What |
|---|---|
| `ms_01_backtest.R` | Builds the season-state panel (13,458 rows), fits the chains, runs the three variants through the live backtest, calibration, teaching outputs. Run from a copy of the PC's `Football2_Dynasty` (live scripts + caches) |
| `ms_02_extra.R` | Bootstrap of the still-playing / games gain, comebacks table, share of value after a 0-game season |
| `ms_03_charts.py` | The six charts |
| `out/ms_backtest.csv`, `ms_boot.csv` | Value backtest by group, paired player-cluster bootstrap vs live |
| `out/ms_calibration_play.csv`, `ms_brier_play.csv`, `ms_boot_play.csv`, `ms_calibration_by_age.csv` | Still-playing and games calibration |
| `out/ms_empirical_transitions.csv`, `ms_fitted_transitions_by_age.csv`, `ms_comebacks.csv`, `ms_return_after_3_out.csv`, `ms_value_after_gap.csv` | Teaching tables |
| `out/ms_2026_occupancy.csv`, `ms_2026_board_compare.csv` | Current-board state odds 2027-2031 and live vs chain values |
| `out/ms_01_log.txt`, `ms_02_log.txt` | Run logs |

Cloud R 4.3 (Ubuntu packages: dplyr, tidyr, survival, nnet). Inputs staged from `E:\Claude\Football2_Dynasty` (live
dv_10 / dv_11 / rl_* scripts, `cache_role/`, `nfl_weekly_2026.rds`) and `E:\Claude\Football2\cache`
(`nfl_weekly_raw.rds`, `players_raw.rds`). The live backtest reproduced exactly before any variant ran.
