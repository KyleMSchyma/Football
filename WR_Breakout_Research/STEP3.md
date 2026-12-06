# WR breakouts and declines, step 3: interpretation and buy / sell lists

**Research only (Kyle, 2026-12-05). Nothing live changes; these lists are not on the site.** Kyle said "Start" after
step 2. Base rates: 7.2% of WR seasons are breakouts and 7.2% are declines (WRs on a week-1 roster the next season).

## Bottom line

1. **Breakouts are mostly about staying on the field.** Splitting breakout chance into "plays 8+ games" x
   "breaks out if he plays 8+ games" shows the availability part alone ranks breakouts as well as step 2's best model
   (AUC .648 vs .648). Among WRs who did play 8+ games, no signal model clearly beats age + credible PPG (best GLM +.039,
   range -.023 to +.100; the conditional elastic net is flat). Public box-score stats do not reliably predict *who* breaks
   out beyond age, credibility and health. What leans the right way (not proven): his team did **not** draft a round 1-2
   WR, he is early in his career, vacated targets on his team, a rising second-half target share, negative TD luck,
   and a later draft pick (cheap prior, more room to beat it).
2. **Declines have a real, explainable profile** (random forest, the step 2 winner, which held up among healthy WRs):
   the mid-tier WR. Risk rises with credible PPG from about 6 to 9 PPG, with 25-100 targets and a 14-22% target share,
   and is lower for true alphas (23%+ share, 100+ targets). Early draft picks (credible PPG still leaning on draft capital),
   a fading second-half share, younger age, very steady weekly scoring and a team change add risk. This matches the
   archetype lead that alpha WRs regress less (R45).
3. **2026 so far (provisional, weeks 1-13):** the breakout list scored well: AUC 0.76 overall and
   0.65 among WRs with 8+ games; its top 10% (21 WRs) already holds 4 of the 10 tagged 2026 breakouts
   (Luther Burden, Malik Washington, Parker Washington among the top 8). The decline list ranks declines at AUC
   0.67 overall but only 0.56 among healthy WRs, and its top 10% holds 2 of 16. One partial season
   is a small sample.
4. **2027 list:** built from 2026 games so far, with games and targets pro-rated to 17 team games. Offseason moves
   (team change, QB / coach change, vacated targets, round 1-2 WRs drafted) are unknown, so they are set to "no change";
   the list should be re-run after free agency and the 2027 draft. Decline chances top out around 24% (3x the base
   rate) and breakout chances around 19% (2.7x), so these are leans, not calls.

## A. Breakouts: availability split (same backtest as step 2, test seasons 2016-2025)

| Model | Scored on | AUC | Reference AUC | Gain (95% range) | Top-10% lift |
|---|---|---:|---:|---|---:|
| Availability model alone | all WRs | 0.648 | 0.559 | +0.088 (+0.040 to +0.139) | 1.14x |
| Conditional elastic net x availability | all WRs | 0.634 | 0.559 | +0.078 (+0.028 to +0.134) | 1.74x |
| Conditional baseline x availability | all WRs | 0.646 | 0.559 | +0.088 (+0.048 to +0.131) | 1.89x |
| Step-2 elastic net | all WRs | 0.648 | 0.559 | +0.088 (+0.037 to +0.139) | 2.12x |
| Conditional GLM | WRs who played 8+ games | 0.576 | 0.537 | +0.039 (-0.023 to +0.100) | 1.51x |
| Conditional elastic net | WRs who played 8+ games | 0.514 | 0.537 | -0.023 (-0.077 to +0.034) | 1.44x |
| Step-2 elastic net | WRs who played 8+ games | 0.573 | 0.537 | +0.034 (-0.026 to +0.098) | 1.59x |

Reference = step 2 baseline for "all WRs" rows and the conditional baseline (age + credible PPG fit on 8+ game WRs)
for the "8+ games" rows. The availability model is a logistic on the same inputs (a stand-in for the multi-state chain,
which runs in R on the PC); its strongest inputs are games played (+0.82 per SD), target share (+0.59), years in league
(+0.31), age (-0.46) and a head-coach change (-0.20).

## B. What drives each model

![shap decline](plots/wb_16_shap_decline.png)
![pdp decline](plots/wb_18_pdp_ice_decline.png)

The ICE lines (orange) mostly run parallel to the average (black): the forest's decline effects are similar for most
WRs, with a minority of WR seasons sitting higher across the board (other inputs already put them at risk).

![shap breakout](plots/wb_17_shap_breakout.png)
![pdp breakout](plots/wb_19_pdp_ice_breakout.png)

The breakout model is a straight-line (elastic net) model, so its ICE lines are parallel logistic curves. It kept 12 of
25 inputs (`out/wb_s3_final_coefs.csv`); it dropped credible PPG and age because the tag already beats them, plus every
usage share, QB / coach / team change, yards per target and catch / YAC over expected.

## C. 2026 check (models trained on 2012-2024, rating each WR from his 2025 season)

Sell side (credible PPG 8+), highest decline chance:

| WR               | Team 2025   |   Age 2026 |   Credible PPG | Decline chance   |   2026 games |   2026 PPG |   z so far | Tag so far         |
|:-----------------|:------------|-----------:|---------------:|:-----------------|-------------:|-----------:|-----------:|:-------------------|
| Jayden Reed      | GB          |       26.3 |           11.7 | 21.7%            |            2 |        3.2 |       -2.4 | fewer than 8 games |
| Romeo Doubs      | GB          |       26.4 |            9.8 | 21.7%            |            6 |        9.7 |        0   | fewer than 8 games |
| Malik Nabers     | NYG         |       23.1 |           15.8 | 21.7%            |           11 |       15.2 |       -0.5 | -                  |
| Jordan Addison   | MIN         |       24.6 |           12.1 | 21.6%            |            7 |        7.7 |       -1.4 | fewer than 8 games |
| Christian Watson | GB          |       27.3 |           10.4 | 20.4%            |           11 |       18.2 |        2.5 | breakout           |
| Mike Evans       | TB          |       33   |           15   | 18.7%            |            8 |       14.7 |        0.7 | -                  |
| Xavier Worthy    | KC          |       23.3 |           10.1 | 18.5%            |           12 |        7.3 |       -1   | -                  |
| Christian Kirk   | HOU         |       29.8 |            9.3 | 18.2%            |            0 |      nan   |      nan   | fewer than 8 games |
| Marquise Brown   | KC          |       29.2 |            9.8 | 18.0%            |            4 |        3.1 |       -1.6 | fewer than 8 games |
| Ricky Pearsall   | SF          |       26   |            9.5 | 17.6%            |            0 |      nan   |      nan   | fewer than 8 games |
| Josh Downs       | IND         |       25.1 |           10   | 17.1%            |           13 |        9.2 |       -0.3 | -                  |
| Brian Thomas Jr. | JAX         |       23.9 |           13   | 17.0%            |           10 |        5   |       -2.4 | decline            |
| Terry McLaurin   | WAS         |       31   |           12.6 | 16.9%            |            5 |        9.2 |       -0.4 | fewer than 8 games |
| Keon Coleman     | BUF         |       23.3 |            9   | 16.6%            |           11 |        7   |       -0.8 | -                  |
| Jerry Jeudy      | CLE         |       27.4 |           10.3 | 16.2%            |           10 |        6.6 |       -0.9 | -                  |

Buy side (4+ games in 2025), highest breakout chance:

| WR                | Team 2025   |   Age 2026 |   Credible PPG | Plays 8+ chance   | Breakout if 8+   | Breakout chance   |   2026 games |   2026 PPG |   z so far | Tag so far         |
|:------------------|:------------|-----------:|---------------:|:------------------|:-----------------|:------------------|-------------:|-----------:|-----------:|:-------------------|
| Luther Burden III | CHI         |       22.7 |            8.9 | 93.4%             | 20.0%            | 18.6%             |           11 |       13.4 |        1   | breakout           |
| Malik Washington  | MIA         |       25.9 |            5.7 | 83.3%             | 22.3%            | 18.6%             |           11 |        9.1 |        1.2 | breakout           |
| Michael Wilson    | ARI         |       26.5 |            9.8 | 92.1%             | 19.5%            | 17.9%             |            9 |       13.4 |        1.2 | -                  |
| Tre Harris        | LAC         |       24.5 |            6   | 86.2%             | 20.4%            | 17.6%             |           10 |        7.7 |        0.5 | -                  |
| Gunner Olszewski  | NYG         |       29.8 |            2.4 | 76.5%             | 22.4%            | 17.1%             |            0 |      nan   |      nan   | fewer than 8 games |
| Jaylin Lane       | WAS         |       24.3 |            4.6 | 77.3%             | 20.9%            | 16.1%             |            4 |        1.1 |       -1.2 | fewer than 8 games |
| Kyle Williams     | NE          |       23.8 |            5.5 | 88.8%             | 17.5%            | 15.6%             |           11 |        3.5 |       -0.8 | -                  |
| Parker Washington | JAX         |       24.4 |            8   | 93.5%             | 16.1%            | 15.0%             |           10 |       15.6 |        2.2 | breakout           |
| DeMario Douglas   | NE          |       25.7 |            7.3 | 85.9%             | 16.2%            | 13.9%             |           11 |        9.3 |        0.7 | -                  |
| Kameron Johnson   | TB          |       24.5 |            2.1 | 78.1%             | 17.8%            | 13.9%             |            9 |        0.1 |       -0.7 | -                  |
| Jayden Higgins    | HOU         |       23.7 |            8.3 | 93.4%             | 14.8%            | 13.9%             |            0 |      nan   |      nan   | fewer than 8 games |
| Emeka Egbuka      | TB          |       23.9 |           11.1 | 95.8%             | 14.2%            | 13.6%             |            9 |       11.4 |       -0.1 | -                  |
| Matthew Golden    | GB          |       23.1 |            7   | 84.7%             | 16.0%            | 13.5%             |           11 |       16.4 |        2.7 | breakout           |
| Jakobi Meyers     | JAX         |       29.8 |           11.8 | 91.4%             | 14.8%            | 13.5%             |           11 |        9.7 |       -0.2 | -                  |
| Adonai Mitchell   | IND         |       23.9 |            5.5 | 85.6%             | 15.3%            | 13.1%             |            8 |        9.7 |        1.3 | -                  |

## D. 2027 list (from 2026 weeks 1-13; offseason moves unknown)

Sell side (credible PPG 8+), highest decline chance:

| WR                | Team   |   Age 2027 |   2026 games |   2026 PPG |   Credible PPG | Target share   | Decline chance   |
|:------------------|:-------|-----------:|-------------:|-----------:|---------------:|:---------------|:-----------------|
| Jordyn Tyson      | NO     |       23.1 |            4 |        8.2 |           10.4 | 19.0%          | 23.8%            |
| Courtland Sutton  | DEN    |       31.9 |           11 |        5.9 |           11.7 | 16.9%          | 22.8%            |
| Makai Lemon       | PHI    |       23.2 |           11 |        8.3 |            9.2 | 18.8%          | 20.9%            |
| Terry McLaurin    | WAS    |       32   |            5 |        9.2 |           12.5 | 17.9%          | 19.5%            |
| Omar Cooper Jr.   | NYJ    |       23.7 |            4 |       15.6 |           11.5 | 21.6%          | 18.9%            |
| Wan'Dale Robinson | TEN    |       26.7 |            9 |        9   |           11.3 | 19.9%          | 18.3%            |
| Quentin Johnston  | LAC    |       26   |           10 |        5.3 |           10.6 | 12.9%          | 18.2%            |
| Germie Bernard    | PIT    |       23.7 |           10 |        8.5 |            8.8 | 18.0%          | 17.8%            |
| Deebo Samuel Sr.  | SF     |       31.6 |            8 |       13.9 |           11.4 | 17.5%          | 17.6%            |
| A.J. Brown        | NE     |       30.2 |            4 |        6   |           13.4 | 22.2%          | 17.3%            |
| Caleb Douglas     | MIA    |       24   |            8 |       10.4 |            9.3 | 23.8%          | 16.8%            |
| Xavier Worthy     | KC     |       24.3 |           12 |        7.3 |            9.4 | 15.8%          | 16.3%            |
| Alec Pierce       | IND    |       27.3 |            2 |        6.1 |           10.6 | 11.9%          | 16.0%            |
| Davante Adams     | LA     |       34.7 |            6 |       17   |           15.2 | 20.2%          | 15.8%            |
| Rashee Rice       | KC     |       27.4 |            9 |       11.5 |           13.6 | 18.9%          | 15.2%            |
| Rome Odunze       | CHI    |       25.2 |           11 |       11.3 |           10.7 | 17.9%          | 15.0%            |
| Denzel Boston     | CLE    |       23.7 |           10 |       10.5 |           10   | 19.6%          | 14.8%            |
| Romeo Doubs       | NE     |       27.4 |            6 |        9.7 |            9.6 | 13.4%          | 14.8%            |
| Jordan Addison    | MIN    |       25.6 |            7 |        7.7 |           11.1 | 19.8%          | 14.7%            |
| Ladd McConkey     | LAC    |       25.8 |            8 |        9.8 |           12.1 | 16.2%          | 14.6%            |

Buy side (4+ games in 2026), highest breakout chance:

| WR                    | Team   |   Age 2027 |   2026 games |   2026 PPG |   Credible PPG | Target share   | Plays 8+ chance   | Breakout if 8+   | Breakout chance   |
|:----------------------|:-------|-----------:|-------------:|-----------:|---------------:|:---------------|:------------------|:-----------------|:------------------|
| Chimere Dike          | TEN    |       25.7 |           11 |        5.1 |            6.9 | 11.7%          | 88.9%             | 21.9%            | 19.4%             |
| Elic Ayomanor         | TEN    |       24.2 |           11 |        6.3 |            6.9 | 12.9%          | 88.9%             | 21.1%            | 18.8%             |
| Malachi Fields        | NYG    |       24   |           11 |        8.3 |            8.3 | 14.7%          | 92.6%             | 18.8%            | 17.4%             |
| Antonio Williams      | WAS    |       23.1 |           11 |        9.2 |            8.8 | 16.3%          | 93.8%             | 18.4%            | 17.2%             |
| Makai Lemon           | PHI    |       23.2 |           11 |        8.3 |            9.2 | 18.8%          | 95.5%             | 17.4%            | 16.6%             |
| Darius Cooper         | PHI    |       25.8 |           11 |        6.3 |            5   | 13.5%          | 88.5%             | 18.6%            | 16.4%             |
| Josh Cameron          | JAX    |       24.5 |           11 |        6.1 |            5.7 | 11.5%          | 88.6%             | 17.9%            | 15.8%             |
| Caleb Douglas         | MIA    |       24   |            8 |       10.4 |            9.3 | 23.8%          | 90.3%             | 17.4%            | 15.7%             |
| Malachi Corley        | CLE    |       25.4 |           11 |        0.6 |            3.5 | 5.8%           | 83.4%             | 18.5%            | 15.5%             |
| Matthew Golden        | GB     |       24.1 |           11 |       16.4 |           10.2 | 27.4%          | 96.8%             | 16.0%            | 15.5%             |
| Isaiah Bond           | CLE    |       23.5 |            7 |        1.9 |            3.5 | 9.5%           | 71.1%             | 21.2%            | 15.1%             |
| Germie Bernard        | PIT    |       23.7 |           10 |        8.5 |            8.8 | 18.0%          | 91.6%             | 16.3%            | 14.9%             |
| Tez Johnson           | TB     |       25.3 |           11 |        4.7 |            5.4 | 8.6%           | 82.5%             | 18.0%            | 14.8%             |
| Konata Mumpfield      | LA     |       24.9 |           11 |        5.6 |            4.4 | 10.3%          | 82.1%             | 17.9%            | 14.7%             |
| Chris Bell            | MIA    |       23.2 |           10 |        3.6 |            5.5 | 12.5%          | 86.0%             | 17.0%            | 14.7%             |
| J. Michael Sturdivant | GB     |       25   |           10 |        2   |            2.9 | 5.6%           | 75.5%             | 19.3%            | 14.6%             |
| Zavion Thomas         | CHI    |       23.5 |           10 |        2.4 |            5   | 6.6%           | 81.7%             | 17.7%            | 14.4%             |
| KC Concepcion         | CLE    |       22.9 |           11 |       10.1 |           10.1 | 20.1%          | 95.7%             | 14.6%            | 14.0%             |
| Jacob Cowing          | SF     |       26.6 |           11 |        1   |            2.6 | 7.6%           | 75.6%             | 18.4%            | 13.9%             |
| Jakobi Meyers         | JAX    |       30.8 |           11 |        9.7 |           10.7 | 18.4%          | 85.7%             | 16.2%            | 13.9%             |

Many names on both 2027 lists are 2026 rookies: year 2 is when both breakouts and declines are most common (step 1
chart 10), and their credible PPG still leans on draft capital. Full lists: `out/wb_s3_list_2027.csv`,
`out/wb_s3_check_2026.csv`.

## Possible problems and fixes

1. **The availability model is a stand-in.** The live multi-state chain (A152) already predicts games; a PC run that
   swaps it in would make "plays 8+ chance" match the site.
2. **2026 is 13 weeks:** pro-rating games and targets assumes the same pace; target shares, efficiency and trend are
   season-to-date. Re-run after week 18 and again after the 2027 draft (offseason signals).
3. **SHAP for the forest is on training data** (all 2012-2024); it explains the fitted model, not out-of-sample truth.
   The step 2 backtest is what says the forest is worth explaining.
4. **Small samples:** about 14 events a year; single-season checks (like 2026 so far) swing a lot.

## Recommendations

- **R103 (only if Kyle wants it on the site):** a "Decline risk" note on veteran WR profiles from the forest, re-run after
  the 2027 draft, labelled as a lean (3x base rate at the top). Not a value input until it beats the live veteran tier odds
  (A117) in a backtest.
- Breakouts: no new value input. If anything, show "chance he plays 8+ games" (already in the multi-state chain) next to
  credible PPG, since that is most of what predicts a breakout.
- Re-check both models after the 2026 season ends (2026 outcomes complete) and after routes / YPRR become legally
  available (they are the missing usage piece).

## Run

```
python3 wb_08_step3.py   # Part A backtest, final fits, SHAP / PDP / ICE (plots 16-19), 2026 check, 2027 list (~2 min)
```
Needs the step 1-2 outputs, play_by_play_2026.parquet in the nflverse folder (for team games so far), and shap.
