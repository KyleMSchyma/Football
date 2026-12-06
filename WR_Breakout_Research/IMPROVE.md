# WR breakouts, step 4: can we make the breakout model better?

**Research only (Kyle, 2026-12-06: "Is there a way we could make it better?", then "Yes" to testing two fixes).
Nothing live changes; no list here is on the site.** Script: `wb_09_improve.py`. Same breakout tag (A157, R2G), same
season-by-season backtest as steps 2-3 (train only on earlier seasons; test seasons 2015-2024, outcomes 2016-2025),
same bootstrap by player (1,000 draws).

## Bottom line

1. **Offseason information is the first thing that beats age + credible PPG, even among healthy WRs.** Adding what is
   known by week 1 (week-1 depth chart spot, next-season cap hit, targets brought in by arrivals, net open targets,
   round 1-3 WRs the team drafted) lifts AUC from .637 to .718 (gain +.082, range +.047 to +.116) and improves Brier
   (-1.65 per 1,000, range -2.96 to -0.51). Both ranges clear zero, so it **clearly beats** the current model under the
   A159 rule. Among WRs who played 8+ games, where step 3 found no signal at all, it still gains +.056 (range +.010 to
   +.102). The single best breakout clue is being the **week-1 WR1 on the depth chart**.
2. **The opportunity gate puts the most hits in each top 10** (21 of 100 vs 14 now and 17 with offseason inputs;
   top-10% lift 2.5x) but its probabilities are no better (Brier tie). Its whole edge is predicting the bigger role
   (role AUC .695); once a WR gets a bigger role, nothing tells us which ones break out (AUC .46, a coin flip).
3. **Recommendation:** use the offseason inputs (M1) for chances, and the role gate (M2) as the ranking for a top-10
   list. Re-run both after the 2027 draft and week-1 depth charts (R104). Still research only.

## The three models

| Model | What it is |
|---|---|
| M0 current | Step 3's breakout model: P(plays 8+ games) x P(breakout given 8+), elastic net on the step-2 inputs |
| M1 + offseason | Same shape, with nine week-1 inputs added to both parts (list below) |
| M2 role gate | P(plays 8+) x P(bigger role given 8+) x P(breakout given bigger role); all with the week-1 inputs |

"Bigger role" = next-season target share of 15%+ **and** at least 3 points above this season. 11.3% of WR seasons get
one, but 59% of breakouts did. Breakout rate with a bigger role (8+ games) is 41.5%, without one 5.6%.

New week-1 inputs: depth-chart rank and "WR1" flag, "listed at all" flag (nflverse depth charts, first regular-season
week; 2025+ files use the last snapshot on or before Sept 4), next-season cap % and "cap known" flag (nflverse
contracts, OverTheCap-sourced), incoming share (last-season targets of arrivals / team targets), net open targets
(vacated share minus incoming share), the team's round 1-3 WR picks that spring (count and log best pick).

## Scores (out of sample, outcomes 2016-2025)

![scores](plots/wb_20_improve_scores.png)

| Model | AUC | Brier skill | Top-10% lift | Top-10 hits (10 seasons) | AUC gain vs M0 (95%) | Brier change x1000 (95%) | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| M0 current | .637 | .012 | 1.59x | 14 of 100 | | | |
| M1 + offseason | .718 | .040 | 2.12x | 17 of 100 | +.082 (+.047 to +.116) | -1.65 (-2.96 to -0.51) | **clearly beats** |
| M2 role gate | .702 | .017 | 2.50x | 21 of 100 | +.066 (+.027 to +.103) | -0.29 (-1.44 to +0.80) | better ranking, Brier tie |

Among WRs who played 8+ games (1,227 seasons, 132 breakouts): M0 .536, M1 .592 (gain +.056, +.010 to +.102), M2 .566
(+.030, -.023 to +.082).

![by season](plots/wb_21_improve_by_season.png)

Top-10 hits by outcome season (WRs with 4+ games): no model wins every year. M2 is steadier (at least 1 hit in 9 of 10
seasons); M0 had its best years in 2023 and 2025.

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|
| M0 current | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 4 | 2 | 4 |
| M1 + offseason | 1 | 1 | 0 | 0 | 1 | 5 | 2 | 1 | 4 | 2 |
| M2 role gate | 1 | 2 | 2 | 4 | 3 | 2 | 1 | 0 | 4 | 2 |

## What carries the gain (final fits on 2012-2024, standardised coefficients, `out/wb_imp_coefs.csv`)

| New input | Plays 8+ games | Breakout given 8+ (M1) | Bigger role (M2) |
|---|---:|---:|---:|
| Week-1 depth rank (lower = higher) | -0.60 | -0.14 | -0.16 |
| Week-1 WR1 | 0.00 | **+0.16** (largest input) | **+0.50** |
| Listed on week-1 depth chart | +0.62 | +0.08 | 0 |
| Cap % next season | +0.22 | 0 | +0.18 |
| Cap known | +0.71 | 0 | 0 |
| Incoming share (arrivals' targets) | -0.35 | 0 | 0 |
| Net open targets | -0.21 | +0.10 | +0.09 |
| Team's round 1-3 WRs drafted | +0.20 | -0.06 | 0 |
| Log best WR pick (higher = later / none) | +0.37 | +0.10 | +0.08 |

Most of the "plays 8+ games" gain is roster status at week 1 (listed, has a contract, depth spot). The breakout part
leans on: being the week-1 WR1, open targets left behind (net of arrivals), and the team **not** spending an early pick
on a WR. The bigger-role model is mostly this season's share and targets plus the WR1 flag.

## Revised top 10s (* = tagged breakout). Each list uses only seasons before it.

**2024 (2023 signals + 2024 week-1 info)**

| # | M0 current | M1 + offseason | M2 role gate |
|---|---|---|---|
| 1 | Britain Covey | Derius Davis | Andrei Iosivas |
| 2 | Austin Trammell | Andrei Iosivas | Derius Davis |
| 3 | Xavier Gipson | Britain Covey | DeMario Douglas |
| 4 | Andrei Iosivas | Darnell Mooney * | Khalil Shakir * |
| 5 | Khalil Shakir * | Ray-Ray McCloud * | Terry McLaurin * |
| 6 | Marvin Mims Jr. | DeMario Douglas | Darnell Mooney * |
| 7 | Dontayvion Wicks | Quentin Johnston * | Trey Palmer |
| 8 | Derius Davis | Khalil Shakir * | Quentin Johnston * |
| 9 | Terry McLaurin * | Rashid Shaheed | Josh Palmer |
| 10 | Davante Adams | Jamison Crowder | Chris Godwin Jr. |
| Hits | 2 | 4 | 4 |

**2025**

| # | M0 current | M1 + offseason | M2 role gate |
|---|---|---|---|
| 1 | Puka Nacua * | Puka Nacua * | Jaxon Smith-Njigba * |
| 2 | Brian Thomas Jr. | Jaxon Smith-Njigba * | Xavier Worthy |
| 3 | Marvin Mims Jr. | Jerry Jeudy | Jerry Jeudy |
| 4 | Jaxon Smith-Njigba * | Xavier Worthy | Ja'Marr Chase |
| 5 | Calvin Austin III | Jauan Jennings | Khalil Shakir |
| 6 | Parker Washington * | Brian Thomas Jr. | Michael Pittman |
| 7 | Jerry Jeudy | Khalil Shakir | Brian Thomas Jr. |
| 8 | Jordan Whittington | Cedric Tillman | Puka Nacua * |
| 9 | Malik Washington | Michael Pittman | Drake London |
| 10 | Troy Franklin * | Drake London | DJ Moore |
| Hits | 4 | 2 | 2 |

**2026 (provisional, weeks 1-13)**

| # | M0 current | M1 + offseason | M2 role gate |
|---|---|---|---|
| 1 | Malik Washington * | Malik Washington * | Malik Washington * |
| 2 | Luther Burden III * | Tre Tucker | Luther Burden III * |
| 3 | Michael Wilson | Rashee Rice | Tre Harris |
| 4 | Tre Harris | Christian Watson * | Christian Watson * |
| 5 | Gunner Olszewski | Ladd McConkey | Tre Tucker |
| 6 | Jaylin Lane | Parker Washington * | Jack Bech |
| 7 | Kyle Williams | Tre Harris | Matthew Golden * |
| 8 | Parker Washington * | Michael Wilson | Isaac TeSlaa |
| 9 | Kameron Johnson | Luther Burden III * | George Pickens |
| 10 | DeMario Douglas | Brian Thomas Jr. | Ladd McConkey |
| Hits | 3 | 4 | 4 |

Over the three seasons: M0 9 hits, M1 10, M2 10. The new models drop the return-man and deep-bench names (Covey,
Trammell, Gipson, Olszewski) that M0 ranked high on availability alone. 2025 was the old model's best year; the new
ones leaned toward established starters (Jeudy, Worthy, Pittman, London) who did not break out.

## Caveats

1. **Contract timing:** nflverse contracts give each player's cap % by season, but a deal signed later (an in-season
   extension, a mid-season signing) can show up in that season too, so "cap known" is a little better informed than a
   true week-1 snapshot. Its weight is in the "plays 8+" part, not the breakout part.
2. **Depth charts have gaps:** 71% of WR seasons are listed on a week-1 depth chart (deep-bench and practice-squad
   players are often missing, filled as rank 5). The 2025+ files have a different format (snapshots by date).
3. **Bigger role** is our own rule (15% share and +3 points); other cut-offs were not tested.
4. The availability part is still a logistic stand-in for the multi-state chain (A152).
5. Elastic-net tuning gives small run-to-run wobble (M0 AUC .634-.637 across runs; step 3 had .636).
6. The 2026 lists are provisional (13 weeks of 2026). A 2027 list needs the 2027 draft and week-1 depth charts, so it
   is not made here (R104).

## Files

- `wb_09_improve.py` (run: `python3 wb_09_improve.py <nflverse folder>`)
- `out/wb_imp_scores.csv` (scores + bootstrap), `out/wb_imp_oof.csv` (out-of-sample chances),
  `out/wb_imp_top10_by_season.csv`, `out/wb_imp_lists.csv` (2024-2026 top 10s), `out/wb_imp_coefs.csv`
- `plots/wb_20_improve_scores.png`, `plots/wb_21_improve_by_season.png`
