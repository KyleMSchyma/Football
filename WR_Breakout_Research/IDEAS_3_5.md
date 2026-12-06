# WR breakouts, step 5: ranking by stakes, pooling positions, college pedigree (ideas 3-5)

**Research only (Kyle, 2026-12-06: "Now let's continue 3-5"). Nothing live changes; no list here is on the site.**
Script: `wb_10_ideas.py`. These build on step 4 ([IMPROVE.md](IMPROVE.md)), which added week-1 offseason inputs (M1) and
the opportunity gate (M2). The breakout tag (A157), the season-by-season backtest (test seasons 2015-2024, outcomes
2016-2025) and the bootstrap by player (1,000 draws) are all unchanged. M1 is refit here, so its scores move slightly
from step 4 (AUC .715 vs .718; the elastic net wobbles a little from run to run).

## Bottom line

1. **Pooling WR, RB and TE (idea 4) is the best chance model so far.** AUC rises from .715 to .752 (gain +.037, range
   +.020 to +.052), and among WRs who played 8+ games from .589 to .633. Brier also improves (-0.73 per 1,000), but its
   range only just touches zero (-1.53 to +0.01), so under the strict A159 rule this is a tie that sits right at the
   edge of a clear win. Pooling also helps RBs (AUC .742 to .775) and ties for TEs.
2. **College pedigree (idea 5) adds nothing once draft capital and credibility are in.** It ties: +.004 AUC (range
   -.003 to +.011). Young WRs with high pre-draft grades do break out more often (11.7% vs 4.9% for the bottom third,
   chart 24), but the model already sees this through draft pick and the draft-capital prior in credible PPG.
3. **Ranking by stakes (idea 3) changes what the top 10 is for.** Chance x expected gain over the WR36 line gives
   fewer total hits but more fantasy-relevant ones. The **role gate (M2) ranked by stakes** gains the most PPG over
   replacement (77 summed across ten top 10s, vs 45 for M1 by chance). The **role gate ranked by plain chance** has
   the most starter-level hits (16, vs 8 for M1).
4. **Recommendation:** for dynasty decisions, use the role gate list ranked by stakes. For the cleanest probabilities,
   use the pooled model. A pooled version of the role gate is the natural next test (R105). Both lists should be
   re-run after the 2027 draft and week-1 depth charts (R104).

## Chosen method and its weighted accuracy (Kyle 12-06: "Let's do that")

Kyle chose the role gate ranked by stakes for lists and the pooled model for odds. Accuracy weights each top-10 spot
10, 9, ... 1 (the #1 pick counts 10 times the #10 pick), on top 10s from 2016 to 2025:

| Ranking | Weighted hit rate | Weighted starter-level hit rate | Plain hit rate | #1 pick hit |
|---|---:|---:|---:|---:|
| Role gate by stakes (chosen) | 14.2% | 14.2% | 14% | 3 of 10 |
| Role gate by chance | 19.3% | 15.6% | 21% | 2 of 10 |
| M1 by chance | 20.9% | 7.6% | 17% | 5 of 10 |
| Pooled + pedigree by chance | 23.3% | 9.6% | 21% | 4 of 10 |
| Base rate (any WR with 4+ games) | 7.4% | 4.3% | | |

Chosen list by season (weighted): 2016 0%, 2017 6%, 2018 22%, 2019 2%, 2020 29%, 2021 0%, 2022 0%, 2023 11%, 2024 42%,
2025 31%, 2026 so far 33% (29% starter-level). File: `out/wb_s5_weighted_accuracy.csv`.

## Idea 4: pooling positions

RB and TE seasons were tagged with the same rule as WRs (`POS=RB` / `POS=TE` runs of `wb_01`, `wb_02`, `wb_09`), each
with its own live credibility constant (k2 RB 25, TE 7) and age kink (RB 26, TE 28). That gives 113 RB breakouts and
80 TE breakouts for 2013-2025. One model is then fit on all three positions. It uses the same inputs plus rushing share
and carries, position flags, and position x key-input terms (credible PPG, age, target share, rushing share, week-1
starter, games). The elastic net shrinks the position terms toward the shared slope. That is the penalised version of
"Bayes-style" partial pooling: a position keeps its own slope only where the data insist on it. The model is scored on
WRs only.

![ideas 4 and 5](plots/wb_22_ideas45_scores.png)

| Model | AUC | AUC, 8+ games | AUC, years 1-3 | Brier skill | Top-10% lift | Top-10 hits (of 100) | AUC gain vs M1 (95%) | Brier change x1000 (95%) | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| M1 offseason (step 4) | .715 | .589 | .712 | .038 | 2.35x | 17 | | | |
| + pedigree (idea 5) | .719 | .595 | .717 | .040 | 2.58x | 16 | +.004 (-.003 to +.011) | -0.09 (-0.33 to +0.17) | tie |
| Pooled WR/RB/TE (idea 4) | .752 | .633 | .734 | .051 | 3.18x | 19 | +.037 (+.020 to +.052) | -0.73 (-1.53 to +0.01) | tie (AUC clear, Brier just misses) |
| Pooled + pedigree | .753 | .633 | .736 | .051 | 3.03x | 21 | +.038 (+.020 to +.054) | -0.69 (-1.51 to +0.09) | tie (AUC clear) |

Does pooling help RBs and TEs themselves? (outcomes 2016-2025)

| Position | Seasons | Breakouts | AUC own model | AUC pooled | Brier own | Brier pooled |
|---|---:|---:|---:|---:|---:|---:|
| RB | 1,335 | 78 | .742 | .775 | .0536 | .0521 |
| TE | 1,140 | 62 | .763 | .766 | .0489 | .0490 |

## Idea 5: college pedigree

The input is the pre-draft model's out-of-sample hit chance (`PreDraft_Model/pd_WR_oof.csv`). The rolling version is
used for the 2016-2023 classes, leave-one-class-out for 2010-2015, and the board for 2024-2026. It enters as a logit,
plus a "years 1-3" interaction and a "known" flag. Players are matched on draft year + pick, or on name + class for
undrafted players: 84% of WR seasons from the 2010+ classes match.

![pedigree](plots/wb_24_pedigree.png)

| Pre-draft grade third (young WRs, known grade) | WR seasons | Breakouts | Rate | Rate if 8+ games |
|---|---:|---:|---:|---:|
| Low | 369 | 18 | 4.9% | 10.5% |
| Middle | 371 | 23 | 6.2% | 10.6% |
| High | 367 | 43 | 11.7% | 15.0% |

The signal is real on its own, but it overlaps draft pick (already an input) and the draft-capital prior in credible
PPG. In the model it adds nothing.

## Idea 3: rank by stakes

Stakes = P(breakout) x E[PPG over replacement gained | breakout]. Replacement is the WR36 PPG line of the outcome
season (12-team, 3 WR starters). The expected gain comes from a linear fit on the training breakouts (expected PPG,
credible PPG, age, target share), with a floor of 0.25 PPG. Each ranking is judged on its season top 10s (WRs with 4+
games): all hits, starter-level hits (a breakout that finished at or above the WR36 line; 110 of the 178 breakouts did),
and realised PPG over the line gained, summed.

![stakes](plots/wb_23_stakes.png)

| Ranking | All hits | Starter-level hits | PPG over WR36 gained (sum of top 10s) | Rank correlation with gain (all WRs) |
|---|---:|---:|---:|---:|
| M1 by chance | 17 | 8 | 45.0 | .12 |
| M2 role gate by chance | 21 | **16** | 64.0 | .15 |
| M1 by stakes | 11 | 11 | 58.3 | .15 |
| M2 role gate by stakes | 14 | 14 | **77.4** | .16 |
| Pooled + pedigree by chance | 21 | 11 | 48.1 | .15 |
| Pooled + pedigree by stakes | 11 | 11 | 71.7 | **.17** |

Ranking by stakes swaps the return men and deep backups for established starters. Every stakes hit was a
starter-level hit. A stakes list is also more useful in dynasty: one starter's breakout is worth more than three
returners' breakouts.

## Revised top 10s (** = starter-level breakout, * = breakout below the WR36 line)

Lists for M0 / M1 / M2 by chance are in [IMPROVE.md](IMPROVE.md). Below are the two new recommended lists.

**2024**

| # | M2 role gate by stakes | Pooled + pedigree by chance |
|---|---|---|
| 1 | Terry McLaurin ** | Andrei Iosivas |
| 2 | CeeDee Lamb | Britain Covey |
| 3 | Chris Godwin Jr. | Trey Palmer |
| 4 | Tee Higgins ** | Rashid Shaheed |
| 5 | Drake London ** | Darnell Mooney ** |
| 6 | Cooper Kupp | DeMario Douglas |
| 7 | DeMario Douglas | Ray-Ray McCloud * |
| 8 | Rashee Rice | Jalen Tolbert * |
| 9 | Michael Pittman | Kalif Raymond |
| 10 | Justin Jefferson | Calvin Austin III |
| Hits (starter-level) | 3 (3) | 3 (1) |

**2025**

| # | M2 role gate by stakes | Pooled + pedigree by chance |
|---|---|---|
| 1 | Ja'Marr Chase | Khalil Shakir |
| 2 | Jaxon Smith-Njigba ** | Jauan Jennings |
| 3 | Puka Nacua ** | Xavier Worthy |
| 4 | Jerry Jeudy | Puka Nacua ** |
| 5 | Brian Thomas Jr. | Jaxon Smith-Njigba ** |
| 6 | Drake London | Brian Thomas Jr. |
| 7 | Xavier Worthy | Jerry Jeudy |
| 8 | DJ Moore | Drake London |
| 9 | Michael Pittman | Zay Flowers |
| 10 | Tyreek Hill | Michael Pittman |
| Hits (starter-level) | 2 (2) | 2 (2) |

**2026 (provisional, weeks 1-13)**

| # | M2 role gate by stakes | Pooled + pedigree by chance |
|---|---|---|
| 1 | George Pickens | Malik Washington * |
| 2 | Luther Burden III ** | Tre Tucker |
| 3 | Justin Jefferson | Christian Watson ** |
| 4 | Christian Watson ** | Emeka Egbuka |
| 5 | Rashee Rice | Ladd McConkey |
| 6 | Ladd McConkey | Tetairoa McMillan |
| 7 | Nico Collins | Alec Pierce |
| 8 | Ja'Marr Chase | Zay Flowers |
| 9 | Malik Washington * | Puka Nacua |
| 10 | Tetairoa McMillan | Rashee Rice |
| Hits (starter-level) | 3 (2) | 2 (1) |

Hits on these three seasons, all hits (starter-level):

| Ranking | 2024 | 2025 | 2026 |
|---|---|---|---|
| M1 by chance | 4 (2) | 2 (2) | 4 (3) |
| M2 gate by chance | 4 (3) | 2 (2) | 4 (3) |
| M2 gate by stakes | 3 (3) | 2 (2) | 3 (2) |
| Pooled + pedigree by chance | 3 (1) | 2 (2) | 2 (1) |

Three seasons is a small sample. Over these three, the step-4 M2 list ranked by chance did as well as anything; the
ten-season table above is the evidence.

## Caveats

1. RB and TE tags reuse the WR rule. The k2 values are the live ones, but the RB/TE age kinks (26 / 28) were set from
   the live aging curves' peak range, not fitted here. The RB "incoming share" counts targets only, not carries.
2. The pre-draft grades for the 2010-2015 classes are leave-one-class-out, so they saw later classes (the model's
   general lean, not the player's outcome). The pre-draft model's own outcome (tiers in years 1-3) overlaps the breakout
   seasons of years 2-3. Neither helped the pedigree test, which tied anyway.
3. Stakes uses one replacement line (WR36, 12 teams, 3 WR starters) and next-season PPG only. It counts no future
   seasons, which favours established starters. A dynasty version would value the whole career gain (R105).
4. Partial pooling is done with elastic-net shrinkage of the position terms, not a full Bayesian hierarchical fit.
5. 2026 outcomes are provisional (13 weeks).

## Files

- `wb_10_ideas.py` (run after `wb_01`, `wb_02`, `wb_09` with `POS=WR`, `POS=RB`, `POS=TE`; WR with `FEATURES_ONLY=1`)
- `out/wb_s5_scores.csv`, `out/wb_s5_pooling_rb_te.csv`, `out/wb_s5_stakes.csv`, `out/wb_s5_top10_by_season.csv`,
  `out/wb_s5_lists.csv`, `out/wb_s5_pedigree_thirds.csv`, `out/wb_s5_oof.csv`
- `plots/wb_22_ideas45_scores.png`, `plots/wb_23_stakes.png`, `plots/wb_24_pedigree.png`
- RB / TE label counts: `out/wb_label_counts_RB.csv`, `out/wb_label_counts_TE.csv`
