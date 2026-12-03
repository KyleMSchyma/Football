# Pre-draft accuracy: what is the post-draft model getting from draft capital? (research, 2026-12-03)

Kyle (12-03): "We need to increase our predictive accuracy of our predraft model. There is obviously something missing
if the only thing driving the post-draft model is draft capital." Research only: models, grades and the site are unchanged.

## Questions
1. **How much of draft position can our public numbers explain?** Draft pick is split, out of class, into three parts.
2. **Does the part we can't explain actually predict NFL hits,** or is it noise?
3. **Can a public input close the gap?** The combine (every invitee, drafted or not, from nflverse) is public by early
   March, so it could feed a "post-combine pre-draft" stage (the A14 alternative).

## Method (`pa_01_ceiling.R`, `pa_02_results.py`)
- **Part A, drafted players 2010-23** (QB 156, RB 287, WR 417, TE 189). log(pick) is predicted, leaving one class out,
  by an elastic net on (a) the live pre-draft inputs (college stats + recruiting + age proxy), (b) those + combine
  (invite, height, weight, forty, vertical, broad, speed score), (c) those + true age at the draft. That gives
  **college part**, **combine + age part** and **unexplained part** = actual log(pick) minus (c). Logistic hit models
  (QB8/16/24, RB8/16/24, WR12/24/36, TE6/12/18 in NFL years 1-3) then use each part. Strict rolling (test class Y,
  train <= Y-3, 2016-23) and leave-one-class-out (LOCO 2010-23).
- **Part B, the live pre-draft setting** (every eligible player, ~10,000): the live model, + combine invite flag,
  + invite + measurements, and two ceilings: draft pick only (undrafted = pick 300) and pick + the 5-input GLM.
  The refit live models reproduce the published `pd_02` rolling Brier skill exactly (WR .1278, RB .2351, QB .2614 vs
  .2612, TE enet .0777). TE's live model is an ensemble (enet + RF + xgboost); xgboost is not installed in the cloud R,
  so TE was tested on its elastic net.
- Score: Brier skill vs the base rate, averaged over the three tiers; 1,000-draw class bootstrap for every comparison.
- Combine match: name + class, school or position must agree. Drafted coverage matches the position model tables
  (WR forty 420 of 426 identical). Undrafted invitees found: WR 257, plus RB/QB/TE (`pa_combine_match_all.csv`).

## Results

### 1. Our numbers explain 25-40% of draft position (`plot_pick_explained.png`, `pa_pick_r2_all.csv`)
| | College stats + recruiting | + combine + true age | Not explained by public numbers |
|---|---|---|---|
| QB | 24% | +6% | 70% |
| RB | 29% | +10% | 61% |
| WR | 32% | +9% | 60% |
| TE | 19% | +8% | 73% |

### 2. The unexplained part predicts hits about as well as the pick itself (`plot_parts_predict_hits.png`, `plot_hit_by_private_part.png`)
Drafted players, strict rolling, Brier skill:

| | College part only | + combine/age part | College part + unexplained part | Actual pick |
|---|---|---|---|---|
| QB | .156 | .178 | .298 | .304 |
| RB | .130 | **.176** (clearly better, both tests) | .322 | .319 |
| WR | .064 | .065 | .164 | .166 |
| TE | .037 | .052 | .270 | .288 |

Per unit of log(pick), the unexplained part predicts hits nearly as strongly as the college part (WR logistic: -1.43 vs
-1.91; RB -1.87 vs -2.08; TE -2.19 vs -2.47; QB -0.92 vs -1.15). Hold the college profile fixed and the hit rate still
moves a lot with where teams took the player: among players whose stats said "early pick", 69% hit when teams took them
much earlier than the stats said, 14% when much later (bottom-half stats: 40% vs 8%).

### 3. The combine closes little of the gap (`plot_pool_ladder.png`, `pa_bootstrap.csv`, `pa_gap_closed.csv`)
Every eligible player, strict rolling Brier skill:

| | Live | + combine invite | + invite + measurements | Draft pick only (ceiling) |
|---|---|---|---|---|
| QB (enet) | .261 | .263 (n.s.) | .196 (**worse**, significant) | .391 |
| RB (enet) | .235 | .240 (n.s.) | .263 (n.s.; LOCO .242 vs .225, n.s.) | .405 |
| WR (GLM) | .128 | .096 (n.s.) | .116 (n.s.) | .254 |
| TE (enet) | .078 | .120 (better rolling, n.s. LOCO) | .085 (n.s.) | .399 |

The combine raises AUC a lot (WR .85 to .91) because "invited or not" separates the ~10% of players who get drafted, but
it hardly improves the probabilities: the hits are among the invitees, and the invite doesn't rank them. Best case it
closes 17% of the gap to draft capital (RB, measurements) or 13% (TE, invite), and neither passes A127 (better in both
tests).

## What this means (plain English)
- **Nothing is broken in the pre-draft model.** Draft position is mostly (60-73%) information that no public number we
  have captures: film study, medicals, interviews, scheme fit, and some noise. That information is real: it predicts NFL
  success nearly as well as the college stats do. The post-draft model "only uses draft capital" because draft capital is
  where all of that information ends up.
- **Two caveats make the gap look bigger than the true scouting edge:** a high pick also *causes* opportunity (teams play
  their first-rounders), so part of the "unexplained part predicts hits" result is self-fulfilling; and team need moves
  picks without saying anything about talent.
- **More college stats won't close it.** This repeats F#68 (selection) and F#69 (new inputs): tuning and new box-score
  inputs each move skill by 1-2 points, the gap is 13-32 points.
- **The combine is the one new public number, and it helps only RBs** (weight + speed among drafted RBs, clearly better in
  both tests). At the full-pool level even that is not significant.
- **The only way to put the missing information into a pre-draft grade is a public estimate of where teams will pick a
  player** (consensus big boards / mock drafts). The site already does this for 2027 with Kyle's own mocks (Mock / Mixed
  view). Training a "pre-draft + expected pick" model needs consensus boards back to ~2012 under terms that allow use;
  none is confirmed yet (MDDB, PFF and KTC are banned; candidates need a terms check, R77).

## Recommendations
1. Keep the live pre-draft models (A133). Present the pre-draft view as "what the stats say" and the Mock/Mixed view as
   the best pre-draft forecast, since it carries the market's information.
2. R76: RB post-combine lead: pre-register "RB live enet + combine measurements" and check it on the 2024 class with R70.
3. R77: check terms of use for a historical consensus draft board (expected draft position); if one is usable, test a
   "college + expected pick" pre-draft model, which is the only route with a ceiling near the post-draft model.

## Files
`pa_01_ceiling.R` (`Rscript pa_01_ceiling.R WR`, run from this folder beside `PreDraft_Model`), `pa_02_results.py`,
`nflverse_combine_skill.csv` (nflverse combine, CC BY 4.0, QB/RB/WR/TE/FB 2009-2026), per position `pa_<POS>_log.txt`,
`pa_<POS>_drafted_oof.csv`, `pa_<POS>_pool_oof.csv`, `pa_<POS>_pick_r2.csv`, `pa_<POS>_scores.csv`,
`pa_<POS>_combine_match.csv`; summaries `pa_scores_summary.csv`, `pa_bootstrap.csv`, `pa_gap_closed.csv`,
`pa_pick_r2_all.csv`, `pa_hit_by_private_quintile.csv`, `pa_biggest_gaps.csv` (players taken far from what the numbers
said), charts `plot_pick_explained.png`, `plot_parts_predict_hits.png`, `plot_hit_by_private_part.png`,
`plot_pool_ladder.png`. Run time in the cloud ~8 min per position (parallel).
