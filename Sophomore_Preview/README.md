# Early look at the 2028 class from college sophomores (research only, 2026-12-06)

**Question (Kyle):** "Any way we can get a glimpse at the 2028 class by rating current college sophomores?"

**Answer: yes, as a watchlist.** After two college seasons the pre-draft model keeps about half to two-thirds of its
full-career skill for QB, RB and WR, and none for TE. Two things limit it:
- **Who is visible:** about 1 in 5 future top-tier hits had no qualifying season in his first two college years (Josh
  Allen, Burrow, Prescott, Kittle, Kupp, Puka Nacua, Deebo Samuel).
- **Grades move:** only a third to under half of drafted players keep the same grade by draft time, though 75-88% end
  within one grade.

Nothing live changes. The 2028 board is in [`out/so_2028_board_no_transfer.csv`](out/so_2028_board_no_transfer.csv).

## How it works

1. **Sophomore snapshot** (`so_01_build.R`): the live pool builder (`pd_01_pool_build.R`) is re-used unchanged. That
   means the same cfbd data, FCS translation, recruiting links, HS-year overrides and `feature_build()`. Each player
   keeps only his first two college years after his high-school class (true freshman and sophomore). The live
   productivity floor applies to everyone (QB 100 attempts, RB 50 touches, WR 15 catches, TE 8 catches in a snapshot
   season), and age inputs are set to the true-sophomore case (3 years out of high school at the draft).
2. **Backtest** (`so_02_backtest.R`): the live `pd_02` recipe (null, 5-input logistic, elastic net, random forest,
   xgboost, ensemble) with the live folds: strict rolling origin (test 2016-2023, train on classes up to Y - 3) and
   leave-one-class-out (LOCO) 2010-2023. It compares three gradings of the same players:
   - **FULL:** full-career inputs and model. This is the live board.
   - **LIVE2:** the live full-career model fed only the two-season snapshot.
   - **SOPH:** the same recipe re-trained on two-season snapshots.
   
   The scores are Brier skill vs the base rate, AUC, Spearman, top-K recall and bootstrap CIs. Each position's
   **live chosen model** is used: QB elastic net, RB elastic net, WR logistic, TE ensemble.
3. **Grades and board** (`so_03_board.R`, `so_03b_no_transfer.R`): five-grade scale (A+ top 5%, A 85-95, B 65-85,
   C 25-65, D bottom 25%), as the percentile of the score among drafted 2010-2023 players' out-of-class sophomore-stage
   scores. The 2028 board covers the true sophomores of 2026: HS class 2025, played in 2026, not in the NFL. 2026
   stats are pro-rated to 12 games, as on the live 2027 board.

Ran on Kyle's PC in a copy of the pre-draft folder (`E:\Claude\Football2_PreDraft_soph`). See
[`PC_RUN_NOTES.md`](PC_RUN_NOTES.md) for run times and the two small script fixes.

## Results

### 1. Coverage: who can a sophomore board even see? (`out/so_coverage.csv`, `out/so_invisible_hits.csv`)

| | Pool visible | Drafted visible | Top-tier hits visible | Any-tier hits visible |
|---|---|---|---|---|
| QB | 397 of 882 | 91 of 156 (58%) | 15 of 20 | 32 of 44 |
| RB | 915 of 1,618 | 203 of 287 (71%) | 29 of 36 | 61 of 81 |
| WR | 1,309 of 2,765 | 294 of 417 (71%) | 33 of 39 | 84 of 95 |
| TE | 382 of 997 | 109 of 189 (58%) | 11 of 13 | 38 of 47 |

The 20 invisible top-tier hits are late bloomers, small-school players and JUCO players: Tannehill, Prescott, Wentz,
Josh Allen, Burrow, Doug Martin, Alfred Morris, David Johnson, Ezekiel Elliott, James Robinson, James Cook, Achane,
Jordan Reed, Kittle, Michael Thomas, Golladay, Kupp, Deebo Samuel, Diontae Johnson and Puka Nacua. Several (Elliott,
Thomas, Cook, Achane) had **no linked recruiting record**. Their HS year is then estimated as the first season minus 1,
which leaves only one snapshot season (issue 76).

### 2. Accuracy: sophomore grades vs full-career grades, same players (`out/so_summary_metrics.csv`)

![Brier skill](out/so_plot_brier_skill.png)

The table shows any-tier rung, LOCO. Rolling is similar; full tables are in `out/so_<POS>_metrics.csv`.

| | FULL (live) BSS / AUC / Spearman | LIVE2 | SOPH (re-trained) |
|---|---|---|---|
| QB (QB24) | .46 / .95 / .43 | .30 / .88 / .36 | .29 / .84 / .31 |
| RB (RB24) | .31 / .93 / .37 | **-.18** / .79 / .25 | .13 / .81 / .27 |
| WR (WR36) | .24 / .89 / .33 | .14 / .86 / .30 | .14 / .85 / .29 |
| TE (TE18) | .15 / .86 / .38 | .02 / .73 / .23 | .03 / .63 / .15 |

![Spearman](out/so_plot_spearman.png)

**Bootstrap** (`out/so_<POS>_boot.csv`, players resampled):
- SOPH beats the base rate on the top-two and any-tier rungs for QB, RB and WR, in both schemes. TE ties the base rate
  everywhere, so it has **no skill**.
- FULL is significantly better than SOPH on QB top-two / any (LOCO), RB any (both) and top-two (LOCO), WR any (LOCO)
  and TE any (both). The rest tie. More college data really helps.
- SOPH vs LIVE2 mostly ties. The exception is RB: the live model fed two seasons is badly miscalibrated (negative skill,
  because career totals look small), and SOPH beats it on all three RB rungs (LOCO) and on the TE top rung. **So a
  sophomore board needs a model re-trained on sophomore snapshots (A165).**

**Top-K boards** (`out/so_topk_summary.csv`): share of each class's any-tier hits that sit in its top K (QB 12, RB 20,
WR 32, TE 15), LOCO. Full career / sophomore re-trained / live model on two seasons:

| QB | RB | WR | TE |
|---|---|---|---|
| 80% / 61% / 61% | 82% / 56% / 54% | 79% / 71% / 73% | 83% / 57% / 66% |

![Top K](out/so_plot_topk.png)

### 3. Do sophomore grades mean anything? (`out/so_hit_by_grade.csv`)

![Hit rate by grade](out/so_plot_hit_by_grade.png)

Drafted players, LOCO, top-tier / any-tier hit rate by **sophomore** grade:

| | A+ | A | B | C | D |
|---|---|---|---|---|---|
| QB | 40% / 80% (5) | 44% / 89% (9) | 17% / 39% (18) | 8% / 24% (37) | 14% / 18% (22) |
| RB | 45% / 45% (11) | 25% / 60% (20) | 15% / 24% (41) | 11% / 25% (81) | 8% / 22% (50) |
| WR | 33% / 53% (15) | 20% / 37% (30) | 24% / 48% (58) | 6% / 23% (118) | 1% / 10% (73) |
| TE | 17% / 33% (6) | 18% / 45% (11) | 9% / 32% (22) | 9% / 30% (43) | 7% / 37% (27) |

QB, RB and WR sophomore A/A+ grades hit at 2-4 times the C/D rate. Sophomore D grades still hit 18-22% at QB/RB,
compared with 0-4% for full-career D grades, because many players grow after year 2. TE is flat.

### 4. How much do grades move by draft time? (`out/so_grade_stability.csv`, `out/so_grade_moves.csv`)

| | Players | Same grade | Within one grade | Rank correlation |
|---|---|---|---|---|
| QB | 91 | 44% | 88% | .65 |
| RB | 203 | 33% | 78% | .39 |
| WR | 294 | 40% | 82% | .60 |
| TE | 109 | 32% | 75% | .44 |

![Grade moves](out/so_plot_grade_moves.png)

### 5. Problem found and fixed: the transfer flag (`so_03b_no_transfer.R`)

Before the portal era, almost nobody transferred by year 2 (2010-2023 snapshots: 1 QB, 1 RB, 6 WRs and no TEs). So the
re-trained model read `transferred = 1` as a near-certain hit, and every one of the 14 RBs on the 2028 board who had
transferred graded A+, mostly 2-3 star backs at Group of 5 or FCS schools. This is drift, not a code bug. The board
drops `transferred` and keeps everything else the same. Historical skill is unchanged (LOCO any-tier AUC QB .84, RB .81,
WR .85, TE .63; WR is identical because its logistic never used the flag) (A166). The flagged board is kept for
reference in `out/so_2028_board.csv`.

### 6. Early 2028 watchlist: true sophomores, HS class 2025 (`out/so_2028_board_no_transfer.csv`)

![2028 top 10](out/so_plot_2028_top10.png)

The model graded 488 players (QB 63, RB 132, WR 201, TE 92). The top names:

- **QB:** no A or A+. B grades: Kamario Taylor (Mississippi State), Marcus Stokes (Memphis), Braden Atkinson (Oregon
  State) and Keelon Russell (Alabama). Bryce Underwood (Michigan) is a C at #7.
- **RB:** Nate Sheppard (Duke) A+, Caleb Hawkins (Oklahoma State) A+, Bo Jackson (Ohio State) A. B grades: Daniel Bray
  (Utah), Jaylon Coleman (Liberty) and Jeffrey Overton Jr. (Virginia Tech).
- **WR:** five A grades: Isaiah Mizell (Arizona), Chris Lawson (Washington), Malachi Toney (Miami), Dakorien Moore
  (Oregon) and Donovan Olugbode (Missouri). Then B grades: JJ Buchanan, Talyn Taylor, Dallas Wilson, Ed Small, Lotzeir
  Brooks, Dezmen Roebuck, Gio Richardson, Dalen Penson, Jack Foley, Jalen Cooper and Jordan Allen.
- **TE:** Kari Ashley (TCU) A+ and Jeremiah Scoby (Bowling Green) A, then 10 B grades. **TE has no backtest skill at
  this stage, so treat these as noise.**

Unrecruited players (Stokes, Atkinson, Ashley) have an *estimated* HS year (first cfbd season minus 1). If any of them
spent years at D2 or JUCO first, he is older than the model assumes. This is the same caveat as the 2027 board, so
check before trusting the grade.

**Redshirt sophomores** (HS 2024, first cfbd season 2025+) can be drafted in 2027 but most will be 2028 picks. They are
already on the live 2027 pool and are graded there with the live model: `out/so_2028_rs_soph.csv` (438 players, 9 B
grades: QBs C.J. Carr (Notre Dame) and Trinidad Chambliss (Ole Miss); TEs Cade Keith, Jeter Purdy and Luke Dehnicke).

## Site page: 2028 early look (Kyle 2026-12-06, held for the Saturday 12-12 batch)

Kyle asked to publish this on the Prospect site with best-, average- and worst-case class scenarios and a comparison
with past classes, counting only players drafted as juniors. He agreed to four choices
(`so_04_scenarios.py`, `so_05_site_page.py`, `site/`):

1. **Scenarios:** 20,000 simulations of the class. Each of the top N 2028 sophomores (QB 12, RB 20, WR 32) gets the
   outcome of a randomly drawn past sophomore at the same position and sophomore grade. The outcome is his tier points
   (top 3, middle 2, low 1) if he was drafted as a junior, else 0. Worst / average / best = the 10th / 50th / 90th
   percentile. Each is graded against the 12 past classes' actual results.
2. **Past classes treated like 2028:** grouped by high-school class (2007-2018, i.e. junior classes 2010-2021).
   Every sophomore is scored out-of-class, and the same top N is taken. Later HS classes still have players in
   college or within three NFL seasons, so they are left out.
3. **Junior** = drafted 3 years after high school (true juniors and redshirt sophomores who declare). Redshirt
   juniors count as seniors.
4. **Positions:** QB, RB and WR only.

Class grades use the site's five-grade cut points on the percentile among the 12 past classes.

**2028 on paper:** C overall, 6th of 13 (QB C 7th, RB B 4th, WR B 5th).

**Scenarios, all three positions** (`out/so_2028_scenarios.csv`):

| Scenario | Grade | Rank vs the 12 past classes | Tier hits drafted as juniors | Drafted as juniors |
|---|---|---|---|---|
| Worst | D | 11th | 3 | 9 |
| Average | C | 6th | 5 | 13 |
| Best | A | 2nd | 8 | 16 |

By position, worst / average / best: QB D / D / B (junior QB hits are rare), RB D / C / A, WR D / C / A.

![Scenarios](out/so_plot_2028_scenarios.png)
![Class compare](out/so_plot_class_compare.png)

**Checks:**
- **Scenario method:** each past class was simulated from the other classes. The actual result landed inside the
  10-90% range for 75% of QB classes, 92% of RB classes and 92% of WR classes (`out/so_scenario_backtest.csv`). Misses
  lean high (actual above the range), so the ranges are a little conservative.
- **On-paper strength vs the drafted-junior outcome:** correlation across the 12 classes is 0.62 for all three
  positions combined (RB 0.67, QB 0.42, WR 0.13).

**Small mismatch:** the past classes use step 2's sophomore scores, which include the transfer flag, while the 2028
board uses the model without it. Only 8 past players had transferred by year 2, so the effect is negligible.

**Kyle's priority (12-06, later):** player grades first, then each position, then the whole class. The page is
ordered that way: (1) players: the watchlist plus 2028's count of A+ / A / B sophomores vs the past average; (2) each
position: scenario cards that lead with **how many players drafted as juniors reach an A or A+ final pre-draft grade**
(every graded 2028 sophomore resampled by position x grade), then the class table (A+ / A / B counts, on-paper grade,
juniors drafted A/A+, junior hits); (3) the whole class.

A or A+ juniors, worst / average / best (past average, range):

| Position | Worst | Average | Best | Past average (range) |
|---|---|---|---|---|
| QB | 0 | 0 | 1 | 0.7 (0-2) |
| RB | 0 | 2 | 4 | 1.6 (0-4) |
| WR | 2 | 4 | 6 | 3.1 (1-7) |
| All three | 3 | 6 | 9 | 5.3 (2-12) |

**Page:** `prospect-actuary/sophomores-2028/` (static, inline data, not part of the weekly refresh). It has a nav entry
under Prospects ("2028 early look") and a sitemap entry, and was checked at 360, 390 and 1200 px with no horizontal
overflow and no console errors. Rebuild it with `python3 -I so_05_site_page.py <prospect-actuary path>`.

## Possible problems, solutions, recommendations

- **Players with no recruiting link get a one-season snapshot**, because the estimated HS year is the first season minus
  1. This hurts the backtest (e.g. Elliott and Michael Thomas are "invisible") and any unrecruited 2028 player. Fix:
  a better recruiting match, or a snapshot defined as "first two seasons with stats" for unrecruited players (R107).
- **The 2026 season is pro-rated from about 10 games** (the 11-10 pull). A full-season pull would sharpen the board
  (R106).
- **TE:** no skill at the sophomore stage. Show TEs only as names, if at all.
- **Re-grade after each season:** once 2027 is in, these players get three seasons and land on the normal 2028
  pre-draft board. That is the real test (R106).
- **Course techniques used:** the ATPA 4.5 model comparison (six models, rolling + LOCO, Brier skill, bootstrap CIs),
  calibration by grade band, permutation importance (`out/so_plot_importance.png`, `out/so_importance.csv`), and
  distribution-shift diagnosis (the transfer flag).

## Files

| File | What |
|---|---|
| `so_common.R` | Re-uses `pd_01` up to the pool step; snapshot builder; the `pd_02` model recipe; grade cuts |
| `so_01_build.R` | Snapshots for 2010-2023 and for the 2028 true sophomores; coverage; redshirt sophomore ids |
| `so_02_backtest.R POS` | FULL / LIVE2 / SOPH backtest, metrics, bootstrap, top-K |
| `so_03_board.R` | Grade scale, hit rates by grade, grade moves, importance, 2028 board, charts |
| `so_03b_no_transfer.R` | Same recipe without `transferred` (the board to use) |
| `so_04_scenarios.py` | Past classes by HS cohort, on-paper comparison, scenario simulation, site JSON |
| `so_05_site_page.py`, `site/` | Builds the site page from the JSON |
| `run_all.sh` | Runs everything from a copy of the PreDraft folder |
| `out/` | CSVs, logs and charts (`.rds` snapshots are not committed) |
