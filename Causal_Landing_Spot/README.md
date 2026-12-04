# Does landing spot CAUSE rookie breakouts? (causal inference)

Research only (2026-12-04, Kyle's learning item 7). Nothing on the site or in the models changed.

**Questions**

1. Does landing on an **open depth chart** (a lot of last year's targets / touches / pass attempts at the
   position gone), a **good offense**, or a **good QB** *cause* a rookie to play and score more, or does it only
   look that way because those teams also spend higher picks on better players?
2. Does **draft capital itself cause playing time**, beyond talent (do teams play a 2nd-rounder more *because*
   he is a 2nd-rounder)?
3. When a young player's team **loses a veteran** in his years 2-4, does his usage go up *because* of it?

## Short answer

| Question | Method | Answer |
|---|---|---|
| Open depth chart | Propensity scores (matching, weighting, doubly robust) | **Yes, a real but modest cause, mostly in year 1.** Open job: +5 points of snap share (20% -> 25%), +0.7 PPR points per team game as a rookie (+28%), +0.5 PPG over years 1-3 (+15%). Odds of ever hitting a tier: +2 points, **not reliable**. About 60% of the raw gap is draft capital, not the job. **QBs: zero** once the pick is held fixed. |
| Good prior-year offense | Same | Rookies play a bit **less** (-3 points of snap share); points: nothing reliable. Matches the 11-17 study. |
| Good prior-year QB (WR/TE) | Same | Nothing. |
| Placebo (another position's vacancy) | Same | Zero, as it should be: the method is not just picking up "bad team". |
| Round label (2nd vs 3rd round etc.) | Regression discontinuity at the 6 round cutoffs, every drafted player 2010-2025 | **No jump.** The last pick of a round and the first pick of the next play the same snaps (rookie +0.006, year 2 +0.007, seasons as starter -0.03; none close to significant). The round label is not a cause. |
| Veteran leaves in years 2-4 | Difference-in-differences | **Mostly not causal.** Share up +2.6 points vs control, but the treated players were *already* rising faster the year before (+4.9 points, p = .01): teams let veterans go *because* the young player was ready. PPG change: nothing. |

**Plain English:** an open depth chart gives a rookie a head start: more snaps and more points in year 1, and a
little more over years 1-3. It does not turn a non-breakout into a breakout often enough to measure. Most of the
"landing spot" story people tell is really draft capital: teams with an open job spend a higher pick at that
position. And the round a player goes in doesn't earn him snaps by itself; the smooth slope of pick -> playing
time is what matters.

**What it means for our models:** nothing changes live. The post-draft model already uses vacated share for RB and
TE (the elastic net zeroed it for WR). The causal estimate for WRs is real (+0.7 PPG years 1-3) but small at the
tier level, which is why the prediction model can't use it. Worth one re-test (R91 below) with the draft-day measure
(R92), not a build.

## The methods, explained

### 1. Correlation vs cause: the confounding problem

Rookies on open depth charts score far more (naive gap +1.9 points per team game). But open-job teams also draft
the position earlier (log(pick) gap -0.38 standard deviations, `cls_fig2_balance.png`) and are worse teams. Pick
and team quality are **confounders**: they drive both the landing spot and the outcome. Causal inference tries to
compare like with like.

### 2. Propensity scores (`cls_02_propensity.py`)

- **Propensity score** = the probability a player lands in an open spot, given his position, pre-draft college
  percentile (talent without draft capital), log(pick), age, draft year and team offense. Logistic regression.
- **Overlap check** (`cls_fig1_overlap.png`): for every kind of player there are open and crowded examples, so a
  fair comparison exists.
- **Matching** (ATT): pair each open-spot rookie with the crowded-spot rookie whose propensity is closest (same
  position, within 0.2 SD), then compare.
- **Inverse probability weighting** (IPW, ATE): weight each player by 1 / P(what happened to him), so the crowded
  group is re-weighted to look like everyone. Weights stabilized, scores trimmed to 5-95%.
- **AIPW / doubly robust**: an outcome regression plus the IPW correction; right if *either* model is right.
- **Balance check** (`cls_fig2_balance.png`): after matching or weighting every confounder's standardized
  difference is under 0.1 (log pick -0.38 -> +0.10 matched / -0.01 weighted; team offense -0.40 -> -0.07 / 0.00).
- **Placebo treatment:** another position's vacancy (RB vacated for QB/WR/TE, TE vacated for RB). Comes out zero
  everywhere (`cls_fig4_all_treatments.png`).
- **E-value** (`cls_ps_evalues.csv`): how strong a hidden confounder would need to be to explain the effect away.
  For tier hits the intervals already include zero, so E-value of the interval = 1 (no hidden confounder needed).

**Main result (all positions, AIPW, 90% bootstrap interval, `cls_ps_estimates.csv`, `cls_fig3_open_methods.png`):**

| Outcome (crowded-spot average) | Naive gap | Matched | AIPW |
|---|---|---|---|
| Rookie snap share (0.20) | +0.111 | +0.045 | **+0.049** (0.026 to 0.070) |
| Rookie opportunity share (0.066) | +0.065 | +0.013 | **+0.025** (0.013 to 0.039) |
| Rookie PPR points / team game (2.66) | +1.87 | +0.74 | **+0.74** (0.36 to 1.04) |
| Years 1-3 PPR points / game (3.13) | +1.43 | +0.33 | **+0.47** (0.15 to 0.80) |
| Ever hit a tier (19.7%) | +10.0 pts | -2.1 pts | +2.1 pts (-1.6 to +5.8) |

All five methods agree on sign and size except matching on the tier hit (noisiest method, matched pairs only).

**Draft capital is most of the story** (`cls_ps_capital_confounding.csv`): leaving log(pick) out of the
adjustment, the rookie points effect is +1.66; adding it drops it to +0.74. Tier hits: +9.3 points -> +2.1.

**By position** (`cls_ps_by_position.csv`, `cls_fig5_by_position.png`, AIPW):

| | Rookie snap share | Rookie pts / team game | Yrs 1-3 PPG | Hit a tier |
|---|---|---|---|---|
| QB | -0.01 (naive +0.24) | -0.03 (naive +4.05) | -0.25 | -2 pts |
| RB | **+0.05** | **+1.06** | +0.41 | +1 pt |
| WR | **+0.06** | **+0.80** | **+0.69** | +4 pts (n.s.) |
| TE | **+0.05** | **+0.70** | **+0.64** | +6 pts (n.s.) |

QBs are the clearest example of confounding: a huge naive gap (open-job QBs are top-10 picks who start day 1) that
disappears once the pick is held fixed. Dose response (`cls_fig6_dose_response.png`): the effect appears once ~30%
of the position's opportunity is gone and does not keep climbing much after that.

**Good offense / good QB** (`cls_fig3b_offense_methods.png`): good offense -0.03 snap share, -0.02 opportunity
share (both reliable), rookie points -0.20 (n.s.), years 1-3 +0.33 (n.s.), tier hit +3.6 pts (borderline). Good QB
for WR/TE: all near zero. Neither is a usable cause.

### 3. Regression discontinuity (`cls_03_rdd.py`)

The last pick of round 2 and the first pick of round 3 are one slot apart, so they are about equally talented. If
teams play "their 2nd-rounder" more because of the label (sunk cost), playing time should **jump** at the cutoff.

- Running variable: picks from the cutoff. Local straight lines on each side, triangular weights, bandwidths 8, 12,
  16 and 24 picks; all six cutoffs stacked with cutoff x year fixed effects; SEs clustered by draft year. 4,093
  drafted players (all positions but specialists), snaps 2013+.
- **Continuity checks:** age at draft is smooth (-0.005 years); pre-draft college percentile (skill positions) dips
  slightly on the earlier side (-0.06, p = .13), not a red flag but noted.
- **Placebo:** fake cutoffs in the middle of rounds: nothing.

| Outcome (h = 16) | Jump | p |
|---|---|---|
| Rookie snap share | +0.006 | .74 |
| Year-2 snap share | +0.007 | .77 |
| Seasons as primary starter (classes 2010-19) | -0.03 | .87 |
| Skill positions: rookie PPR points / team game | -0.24 | .60 |

Charts: `cls_fig7_rdd_binned.png` (the picture: dots slide straight through the dashed line),
`cls_fig8_rdd_estimates.png` (every bandwidth and every cutoff). Single cutoffs bounce both ways (1|2 and 3|4
negative, 2|3 and 5|6 positive); with 18 single-cutoff tests a few p < .05 are expected by chance and the signs
don't agree. **Answer to "does capital cause opportunity beyond talent":** the round label doesn't. RDD can't tell
us whether the smooth pick slope is talent or teams' commitment (the 12-03 accuracy-gap study found the part of the
pick that public numbers can't explain predicts hits about as well as the pick itself).

### 4. Difference-in-differences (`cls_04_did.py`)

Young players (drafted 2010-2025) in NFL years 2-4, same team two seasons in a row, 4+ games each. **Treated** =
team lost >= 40% of last year's position opportunity, not counting the player; **control** = lost <= 15%.
DiD = (treated change) - (control change); the control's change removes normal young-player growth. The key
assumption is **parallel trends**, tested on the season before.

| | Opportunity share DiD | Pre-trend (should be 0) | PPG DiD | Pre-trend |
|---|---|---|---|---|
| All (517 treated / 592 control) | +0.026 (p = .045) | **+0.049 (p = .01)** | +0.13 (n.s.) | +0.32 (n.s.) |
| RB | +0.020 | **+0.068 (p = .03)** | +0.11 | **+1.23 (p = .04)** |
| WR | +0.008 | +0.022 | +0.11 | +0.23 |
| TE | **+0.060 (p = .01)** | +0.061 (n.s.) | +0.49 | -0.27 |
| QB | +0.015 | +0.071 | -0.65 | -0.57 |

`cls_fig9_did_trends.png` shows it: the treated players' share jumped **before** the vacancy (0.36 -> 0.44), then
held. Parallel trends fail, so the DiD is not a clean causal estimate; the honest reading is **reverse causality**:
teams let veterans walk because the young player already earned the job. The vacancy itself adds little.
`cls_fig10_did_estimates.png` puts each DiD next to its pre-trend check.

## Caveats

1. **Vacated share uses the season roster**, not the roster on draft day: a veteran cut in camp *because* the
   rookie beat him counts as "vacated". That leaks a little of the outcome into the treatment and pushes the
   estimate up, so the true effect is, if anything, smaller (R92).
2. **Unmeasured talent:** we hold the college score and the pick fixed, but scouts know more than both. If teams
   give open jobs to rookies they privately like more, part of the effect is still talent. The pick soaks up most of
   this, which is why including it matters.
3. Snap counts start in 2013 (snap outcomes cover classes 2013-2025). Years 1-3 and tier hits cover 2010-2023.
4. Many tests (5 outcomes x 4 treatments x methods x positions); treat single borderline results as leads.

## Files

| File | What it is |
|---|---|
| `cls_01_build.py` | Builds `cls_players.csv`, `cls_all_picks.csv`, `cls_player_seasons.csv` from nflverse (set `NFLVERSE_DIR`) + `../Landing_Spot_Offense/lso_players.csv` |
| `cls_common.py` | Propensity score, matching, IPW, AIPW, balance, bootstrap helpers |
| `cls_02_propensity.py` | Propensity analyses, `cls_ps_*.csv`, figures 1-6, log `cls_02_log.txt` |
| `cls_03_rdd.py` | Regression discontinuity, `cls_rdd_*.csv`, figures 7-8, log `cls_03_log.txt` |
| `cls_04_did.py` | Difference-in-differences, `cls_did_*.csv`, figures 9-10, log `cls_04_log.txt` |

Data: nflverse-data releases (draft_picks, player_stats / stats_player, rosters, snap_counts) and our pre-draft
grades. Python 3 with pandas, scikit-learn, statsmodels, matplotlib. `REPS=300` bootstrap (default) takes ~10 min.
