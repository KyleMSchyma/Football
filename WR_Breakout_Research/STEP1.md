# WR breakouts and declines, step 1: data and definition

**Research only (Kyle, 2026-12-05). Nothing live changes.** Step 1 of 3. Step 2 (six models) and step 3 (SHAP / PDP /
ICE, buy and sell list) wait for Kyle's OK. Every number below comes from the scripts in this folder.

Question: besides age, which season-*t* numbers tell us a veteran WR will break out, or decline, in season *t+1*?
Step 1 builds the expected-PPG baseline, tags breakouts and declines, and builds the signal table.

## 1. The baseline: what we expected next season

For every WR season *t* (2012-2024; outcome seasons 2013-2025; 2,906 WR seasons, plus 2025 -> 2026 to date):

1. **Credible PPG** at the start of season *t+1*, the same formula as the live values (`dv_10_ros_value.R`):
   games-weighted PPG over seasons *t-2* to *t*, blended toward a draft-capital prior with weight g / (g + 8.99)
   (8.99 = the live WR k2). The prior is PPG ~ spline(log pick) + years in league, refit each year on the 10 seasons before.
2. **Expected PPG** = credible PPG + age (age at Sept 1 of *t+1*, with a kink at 27), games-weighted, fitted
   leave-one-season-out so a season never helps predict itself:
   `PPG(t+1) = -0.79 + 1.056 x credible PPG - 0.35 x (age - 27) - 0.07 x max(age - 27, 0)`
   (each year of age costs about 0.35 PPG beyond what credibility already expects, 0.42 a year after 27).
3. **League environment.** Some years every WR scores less (2023: -1.11 PPG on average vs expectation; 2020: +0.82).
   That year's average miss is added back, so a breakout means "beat expectation in that year's league", not
   "played in a high-scoring year". Effects by outcome year: 2013 +0.81, 2014 -0.08, 2015 +0.59, 2016 +0.31,
   2017 -0.38, 2018 +0.66, 2019 +0.39, 2020 +0.82, 2021 -0.10, 2022 -0.46, 2023 -1.11, 2024 -0.32, 2025 -0.81, 2026 -0.24 so far.
4. **One SD**, scaled to the level (bigger players swing more, same idea as the Kalman ranges, A151):
   SD = 2.63 + 0.081 x expected PPG, so 3.0 PPG for a 5-PPG WR and 3.8 PPG for a 15-PPG WR.
   `z = (actual - expected) / SD`.

![calibration](plots/wb_01_baseline_calibration.png)

The baseline is fair across the range (chart 1): each tenth of expected PPG lands within about half a point of the
line, so "beat expectation" is not just "was underrated by the baseline".

![bands](plots/wb_02_residual_bands.png)

## 2. The definition and the "make it stick" rule

Kyle's rule: a breakout beats expected PPG by about 1 SD, a decline is the mirror, a hot stretch must not count, and a
one-spot tier move (WR13 to WR12) must not count. I tested the stick rule in steps (chart 3):

| Step | Rule added | Breakouts | Declines |
|---|---|---:|---:|
| R0 | z >= +1 (decline: z <= -1), any games | 290 | 476 |
| R1 | + at least **8 games** in *t+1* | 262 | 246 |
| R2 | + **both halves** of his season (first and second half of his games) at least 0.5 SD past expectation | 221 | 227 |
| **R2G (proposed)** | + a **real move of 2+ PPG** on his own last season (or credible PPG if he played under 4 games) | **179** | **179** |
| R3G (two-season) | + still 0.5 SD past the *old* expectation in *t+2* (4+ games; a decline also counts if he is out of the league) | 99 | 143 |
| R2G + floor | + a breakout must land at WR48 PPG or better / a decline must start from a WR48+ expectation | 130 | 56 |

![funnel](plots/wb_03_stick_rule_funnel.png)

**What each step removes (examples further down):**
- **8 games** removes small samples (most of the 476 raw declines were injured players, which is a different question:
  availability, already covered by the multi-state chain, A152).
- **Both halves** removes hot stretches: Chris Hogan 2017 (16.7 then 6.5), Jakeem Grant 2018. It also costs a few real
  ones that started slowly: Doug Baldwin 2015 (9.7 then 23.9) and Ja'Marr Chase 2024 (first half only +1 PPG over
  expectation). That is the price of the rule.
- **Real move of 2+ PPG** removes players who already broke out the year before and simply held the level (credibility
  still lags behind them: Edelman 2014 at 15.7 -> 16.3, Nico Collins 2024) and old players who only aged slower than the
  curve (Cole Beasley 2020). It also enforces Kyle's "no one-spot tier move" rule: after it, the smallest rise among
  breakouts is +2 PPG and the median rank jump is 36 spots (chart 6). The only small rank moves left are already-
  elite WRs taking a +3 to +8 PPG leap (Davante Adams 2020 WR6 -> WR1 at 25.6, CeeDee Lamb 2023 WR7 -> WR1).
- A second straight tagged season is **kept but flagged as a repeat** (15 cases, e.g. Emmanuel Sanders 2014 after his
  2013 step, JSN 2025): it is another real step up.

**Recommendation: R2G as the main definition** (179 / 179, about 14 of each per season, 11.3% of WR seasons with 8+
games each way). Use **R3G (two-season)** as the strict check in step 2, and report the WR48 relevance floor as a
fantasy-relevant subset rather than the main label, because declines with the floor drop to 56, too few to model.

**Sensitivity (out/wb_sensitivity.csv), all other parts of R2G held fixed:**

| Change | Breakouts | Declines |
|---|---:|---:|
| Both-halves bar 0 / 0.25 / **0.5** / 0.75 SD | 201 / 194 / **179** / 152 | 193 / 189 / **179** / 159 |
| Main bar 0.75 / **1.0** / 1.25 SD | 207 / **179** / 137 | 231 / **179** / 113 |
| Minimum games 6 / **8** / 10 | 186 / **179** / 171 | 225 / **179** / 144 |

![per season](plots/wb_04_counts_by_season.png)

Counts are steady by year (9-18 breakouts, 6-21 declines) once the league environment is removed; before that
adjustment the recent low-scoring years (2022-2025) showed half as many breakouts, which would have leaked "which
year" into the models.

![z](plots/wb_05_z_distribution.png)
![ranks](plots/wb_06_rank_moves.png)

### Research-retainer definitions (counted only, not used)

| Retainer definition | Tagged | Also tagged by R2G |
|---|---:|---:|
| Minimum jump: +3 PPG and +25% on last season (8+ games both years) | 257 | 135 |
| PPG over replacement (WR48 line) beats his prior best by 3+ PPG | 79 | 61 |

The minimum-jump version tags more players, mostly bounce-backs: 89% of the 122 it adds had a season *t* below their own credible PPG,
so the baseline already expected the rebound (median z only 0.75). The over-his-prior-best version is a strict subset in spirit: 77% of its cases are R2G
breakouts too.

## 3. Who it tags

![experience](plots/wb_10_rates_by_experience.png)

Breakout rates are flat from year 2 to years 5-6 (6-8% of all WR seasons) and drop after year 7 (4%, then 3%);
decline rates stay at 5-7% throughout. Age is a control in step 2, not a finding.

#### Biggest breakouts (proposed rule), 2013-2025



| WR                 |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |   z |   Rank before |   Rank after |   PPG yr after |
|:-------------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|----:|--------------:|-------------:|---------------:|
| Julian Edelman     |         2013 |  27.3 |             7.9 |        3.7 |     15.7 |       13.4 |       18   | 4.1 |            69 |           15 |           16.3 |
| Josh Gordon        |         2013 |  22.4 |             9.9 |       10.2 |     22.5 |       17   |       27.9 | 3.6 |            52 |            1 |           10.9 |
| Emmanuel Sanders   |         2014 |  27.5 |            11.3 |        7.7 |     18.9 |       20.2 |       17.5 | 3.4 |            36 |            7 |           15.1 |
| Jauan Jennings     |         2024 |  27.1 |             4   |        4.5 |     14   |       15.6 |       12.2 | 3.2 |           115 |           26 |           11.6 |
| Nico Collins       |         2023 |  24.5 |             9.7 |        7.4 |     17.4 |       15.4 |       19.6 | 3.1 |            52 |            7 |           17.6 |
| Cooper Kupp        |         2021 |  28.2 |            14   |       14.2 |     25.9 |       26.2 |       25.5 | 3.1 |            29 |            1 |           22.4 |
| Ted Ginn           |         2015 |  30.4 |             2.5 |        3.8 |     12.3 |       10   |       14.9 | 2.9 |           117 |           34 |           10.2 |
| Adam Thielen       |         2017 |  27   |            12.3 |        6.1 |     15   |       14.2 |       15.7 | 2.9 |            35 |           10 |           19.2 |
| Adam Thielen       |         2016 |  26   |             3.5 |        4   |     12.3 |        9.8 |       14.9 | 2.8 |           121 |           35 |           15   |
| Chris Godwin Jr.   |         2019 |  23.5 |            11.6 |       10.1 |     19.7 |       22.2 |       17.2 | 2.8 |            33 |            2 |           15.9 |
| Antonio Brown      |         2014 |  26.1 |            19.7 |       14.1 |     24.3 |       24.2 |       24.4 | 2.7 |             4 |            2 |           24.4 |
| DJ Chark           |         2019 |  22.9 |             2.7 |        6.6 |     15.1 |       17.9 |       11.8 | 2.7 |           124 |           19 |           11.8 |
| Deebo Samuel Sr.   |         2021 |  25.6 |            11.5 |       11.8 |     21.2 |       20.7 |       21.7 | 2.6 |               |            3 |           13   |
| Tyrell Williams    |         2016 |  24.6 |             4.2 |        5.6 |     13.6 |       12.1 |       15   | 2.6 |               |           23 |            8.6 |
| Jaxon Smith-Njigba |         2025 |  23.5 |            14.9 |       11.9 |     21.2 |       21.9 |       20.3 | 2.6 |            19 |            2 |           26.4 |

#### Biggest declines (proposed rule), 2013-2025



| WR                  |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |    z |   Rank before |   Rank after |   PPG yr after |
|:--------------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|-----:|--------------:|-------------:|---------------:|
| Kenny Britt         |         2013 |  25   |             9.1 |       13.6 |      2.1 |        2.6 |        1.5 | -3.1 |            58 |          121 |            8.9 |
| Willie Snead        |         2017 |  24.9 |            12.8 |       11.3 |      2.2 |        1.6 |        2.8 | -2.6 |            29 |          128 |            9   |
| Corey Coleman       |         2018 |  24.2 |             7.3 |       10.5 |      1.6 |        1   |        2.2 | -2.6 |            68 |          134 |          nan   |
| Darrius Heyward-Bey |         2014 |  27.5 |             4.7 |        8.7 |      0.5 |        0.9 |        0   | -2.5 |            98 |          138 |            4.6 |
| Dede Westbrook      |         2021 |  27.8 |             0.7 |        9.3 |      1.1 |        1.6 |        0.6 | -2.4 |               |          144 |          nan   |
| Mike Williams       |         2024 |  29.9 |            16.7 |       12.9 |      4.1 |        3.9 |        4.3 | -2.4 |               |          109 |          nan   |
| Denarius Moore      |         2014 |  25.7 |            11.2 |       10.5 |      2.4 |        3.6 |        1.1 | -2.3 |            38 |          118 |            0   |
| Chase Claypool      |         2023 |  25.2 |             7   |       10   |      2   |        2.9 |        0.8 | -2.3 |            80 |          149 |          nan   |
| Michael Floyd       |         2017 |  27.8 |             8.3 |        9.5 |      1.8 |        2.3 |        1.3 | -2.3 |            72 |          134 |            2.8 |
| Ace Sanders         |         2014 |  22.8 |             7.4 |        8.3 |      1   |        1   |        0.9 | -2.2 |            73 |          129 |          nan   |
| Sterling Shepard    |         2023 |  30.6 |            11.5 |        9.4 |      2.2 |        1.3 |        3.1 | -2.1 |               |          143 |            6.2 |
| Miles Austin        |         2013 |  29.2 |            12.1 |       11.9 |      4.4 |        5   |        3.6 | -2.1 |            34 |          104 |            9.6 |
| Griff Whalen        |         2014 |  24.5 |             7.7 |        7.2 |      0.5 |        0   |        1.1 | -2.1 |            68 |          138 |            3.6 |
| Dez Bryant          |         2015 |  26.8 |            19.8 |       18.4 |      9.9 |       11.7 |        7.7 | -2.1 |             6 |           51 |           13.8 |
| Breshad Perriman    |         2017 |  24   |             6.7 |        8.4 |      1.6 |        1.1 |        2.2 | -2.1 |            81 |          136 |            6.2 |

#### 2025 breakouts



| WR                 |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |   z |   Rank before |   Rank after |   PPG yr after |
|:-------------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|----:|--------------:|-------------:|---------------:|
| Jaxon Smith-Njigba |         2025 |  23.5 |            14.9 |       11.9 |     21.2 |       21.9 |       20.3 | 2.6 |            19 |            2 |           26.4 |
| Puka Nacua         |         2025 |  24.3 |            18.8 |       15.4 |     23.4 |       22.4 |       24.5 | 2.1 |             2 |            1 |           24.8 |
| Rashee Rice        |         2025 |  25.4 |            16.2 |       12.3 |     18.8 |       19.3 |       18.2 | 1.8 |               |            5 |           11.5 |
| Ryan Flournoy      |         2025 |  25.8 |             2   |        2.6 |      7.6 |        5.5 |       10   | 1.8 |           132 |           60 |            9.5 |
| George Pickens     |         2025 |  24.5 |            11.7 |       11   |     17.2 |       17.9 |       16.3 | 1.8 |            36 |            6 |           16.7 |
| Parker Washington  |         2025 |  23.4 |             6.9 |        6.1 |     11.5 |        8.4 |       14.6 | 1.7 |            83 |           32 |           15.6 |
| Mack Hollins       |         2025 |  32   |             5.8 |        3.6 |      8.1 |        7.3 |        8.9 | 1.6 |            91 |           57 |           10.1 |
| Troy Franklin      |         2025 |  22.6 |             4.2 |        5.7 |     10.4 |       11.6 |        9.1 | 1.5 |           106 |           40 |            2.1 |
| Xavier Hutchinson  |         2025 |  25.3 |             1.7 |        1.9 |      6.1 |        7.7 |        4.5 | 1.5 |           138 |           75 |            8   |
| Alec Pierce        |         2025 |  25.3 |            10.1 |        7.4 |     12.2 |       11.6 |       13   | 1.5 |            49 |           24 |            6.1 |
| Wan'Dale Robinson  |         2025 |  24.7 |            10.7 |        9.6 |     13.6 |       12.4 |       14.8 | 1.2 |            43 |           15 |            9   |
| Chris Olave        |         2025 |  25.2 |             9.6 |       12.6 |     16.8 |       14.8 |       18.8 | 1.1 |            53 |            8 |           17   |
| Christian Watson   |         2025 |  26.3 |             7.5 |        9.4 |     13.2 |       11.5 |       15   | 1.1 |            73 |           16 |           18.2 |

#### 2025 declines



| WR                    |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |    z |   Rank before |   Rank after |   PPG yr after |
|:----------------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|-----:|--------------:|-------------:|---------------:|
| Justin Jefferson      |         2025 |  26.2 |            18.7 |       18.5 |     11.9 |       14.7 |        8.7 | -1.6 |             3 |           29 |           14.1 |
| Christian Kirk        |         2025 |  28.8 |             8.9 |       10.6 |      5.3 |        5.1 |        5.5 | -1.5 |            59 |           89 |          nan   |
| DeAndre Hopkins       |         2025 |  33.2 |             9.2 |        8.9 |      3.9 |        5   |        2.8 | -1.5 |            56 |          111 |          nan   |
| Adam Thielen          |         2025 |  35   |            14   |        7.2 |      2.8 |        2.2 |        3.5 | -1.4 |            28 |          125 |          nan   |
| Cooper Kupp           |         2025 |  32.2 |            14.6 |       12.2 |      7.3 |        8.3 |        6.2 | -1.4 |            21 |           64 |            7.5 |
| Brian Thomas Jr.      |         2025 |  22.9 |            16.7 |       15.2 |      9.9 |       11   |        8.8 | -1.4 |            11 |           44 |            5   |
| Josh Palmer           |         2025 |  25.9 |             7.2 |        8.8 |      4.4 |        6.2 |        2.5 | -1.3 |            75 |           96 |            5.5 |
| Elijah Moore          |         2025 |  25.4 |             7.1 |        7.3 |      3.2 |        3.8 |        2.4 | -1.3 |            78 |          121 |            3.6 |
| Jerry Jeudy           |         2025 |  26.4 |            14.2 |       11.6 |      7.1 |        7.5 |        6.6 | -1.3 |            23 |           65 |            6.6 |
| Rashod Bateman        |         2025 |  25.8 |            10.9 |        8.2 |      4.3 |        5.2 |        3.2 | -1.2 |            42 |          100 |            6.4 |
| Nick Westbrook-Ikhine |         2025 |  28.4 |             9.7 |        5.1 |      1.5 |        2   |        1   | -1.2 |            52 |          142 |            0   |
| Tyler Lockett         |         2025 |  32.9 |             7.1 |        7.8 |      3.9 |        2.9 |        5.1 | -1.2 |            77 |          110 |          nan   |
| Allen Lazard          |         2025 |  29.7 |            10.5 |        6.1 |      2.6 |        3.5 |        1.4 | -1.1 |            44 |          128 |          nan   |
| Xavier Worthy         |         2025 |  22.3 |            11.7 |       11.8 |      7.8 |        9   |        6.7 | -1.1 |            38 |           58 |            7.3 |
| Skyy Moore            |         2025 |  25   |             0   |        4.1 |      0.9 |        0.9 |        0.9 | -1.1 |               |          150 |            1.5 |
| Brandin Cooks         |         2025 |  31.9 |             7   |        7.3 |      4   |        3.8 |        4.2 | -1   |            82 |          107 |            3.4 |

#### Cut by the both-halves rule (a hot stretch, not a new level)



| WR             |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |   z |   Rank before |   Rank after |   PPG yr after |
|:---------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|----:|--------------:|-------------:|---------------:|
| Doug Baldwin   |         2015 |  26.9 |            10.5 |        8.7 |     16.8 |        9.7 |       23.9 | 2.4 |            47 |           15 |           15.8 |
| Chris Hogan    |         2017 |  29.9 |             8.6 |        5.4 |     12.2 |       16.7 |        6.5 | 2.2 |            69 |           26 |            7.1 |
| Michael Wilson |         2025 |  25.5 |             7.8 |        7.7 |     13   |        5.7 |       21.2 | 1.6 |            70 |           18 |           13.4 |
| Cooper Kupp    |         2018 |  25.2 |            11.8 |       11.4 |     16.9 |       21   |       12.8 | 1.6 |            27 |           15 |           16.9 |
| Antonio Brown  |         2015 |  27.1 |            24.3 |       18   |     24.4 |       18   |       30.7 | 1.6 |             2 |            1 |           20.5 |
| Cooper Kupp    |         2022 |  29.2 |            25.9 |       16.6 |     22.4 |       26.4 |       17.3 | 1.5 |             1 |            1 |           13.7 |
| Ja'Marr Chase  |         2024 |  24.5 |            16.4 |       17.9 |     23.7 |       18.9 |       29.2 | 1.4 |            12 |            1 |           19.6 |
| Jakeem Grant   |         2018 |  25.8 |             3.1 |        3.3 |      7.2 |       10.1 |        4.3 | 1.4 |           117 |           77 |            5.3 |

#### Cut by the real-move guard (under +2 PPG on his own last season)

Players who already broke out the year before and held the level (credibility still lags behind them), or who only aged slower than the curve.

| WR               |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |   z |   Rank before |   Rank after |   PPG yr after |
|:-----------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|----:|--------------:|-------------:|---------------:|
| Julian Edelman   |         2014 |  28.3 |            15.7 |        7.5 |     16.3 |       14.4 |       18.3 | 2.7 |            15 |           15 |           19.2 |
| DeAndre Carter   |         2022 |  29.4 |             5.1 |        1.1 |      6.7 |        8.2 |        5   | 2.1 |           100 |           85 |            0.6 |
| Cole Beasley     |         2020 |  31.4 |            12.3 |        7.5 |     13.8 |       12.8 |       15   | 2   |            37 |           31 |           10   |
| Nico Collins     |         2024 |  25.5 |            17.4 |       10.9 |     17.6 |       19.4 |       15.8 | 1.9 |             7 |            8 |           15.1 |
| Eric Decker      |         2013 |  26.5 |            16.8 |       10.9 |     17.5 |       16.1 |       18.9 | 1.9 |             9 |            9 |           13.3 |
| Rishard Matthews |         2016 |  26.9 |            12.1 |        7.2 |     13.2 |       10.1 |       16.4 | 1.9 |            36 |           25 |           11.2 |
| Jauan Jennings   |         2025 |  28.1 |            14   |        6   |     11.6 |        9.8 |       13.6 | 1.8 |            26 |           31 |            2.3 |
| Randall Cobb     |         2014 |  24   |            17.7 |       12.1 |     18.5 |       19.3 |       17.6 | 1.8 |               |            8 |           12.7 |
| Demaryius Thomas |         2013 |  25.7 |            18.3 |       13.5 |     19.9 |       19.1 |       20.8 | 1.7 |             7 |            3 |           21.3 |
| Russell Gage     |         2021 |  25.6 |            11.3 |        7.3 |     12.5 |        9.4 |       16.2 | 1.6 |            45 |           32 |            9.5 |

#### Second straight tagged season (kept, flagged as a repeat)



| WR                 |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |   z |   Rank before |   Rank after |   PPG yr after |
|:-------------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|----:|--------------:|-------------:|---------------:|
| Emmanuel Sanders   |         2014 |  27.5 |            11.3 |        7.7 |     18.9 |       20.2 |       17.5 | 3.4 |            36 |            7 |           15.1 |
| Adam Thielen       |         2017 |  27   |            12.3 |        6.1 |     15   |       14.2 |       15.7 | 2.9 |            35 |           10 |           19.2 |
| Antonio Brown      |         2014 |  26.1 |            19.7 |       14.1 |     24.3 |       24.2 |       24.4 | 2.7 |             4 |            2 |           24.4 |
| Jaxon Smith-Njigba |         2025 |  23.5 |            14.9 |       11.9 |     21.2 |       21.9 |       20.3 | 2.6 |            19 |            2 |           26.4 |
| Adam Thielen       |         2018 |  28   |            15   |       10.4 |     19.2 |       25.2 |       13.2 | 2.6 |            10 |            8 |           11.4 |
| Noah Brown         |         2023 |  27.7 |             7.2 |        3.5 |     10.2 |       14.2 |        6.2 | 2.3 |            76 |           50 |            7.8 |
| Davante Adams      |         2018 |  25.7 |            15.9 |       13.7 |     22   |       21.6 |       22.4 | 2.2 |             8 |            1 |           17.7 |
| DeAndre Hopkins    |         2015 |  23.2 |            14.4 |       13   |     20.7 |       23.9 |       17.5 | 2.1 |            18 |            5 |           12.3 |
| Julian Edelman     |         2015 |  29.3 |            16.3 |       12.2 |     19.2 |       22.2 |       15.3 | 1.9 |            15 |            7 |           14.5 |
| Amon-Ra St. Brown  |         2023 |  23.9 |            16.7 |       13.8 |     20.7 |       21.3 |       20.1 | 1.8 |            10 |            4 |           18.6 |

#### Breakouts that did NOT hold the following season (pass proposed, fail two-season)



| WR                 |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |   z |   Rank before |   Rank after |   PPG yr after |
|:-------------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|----:|--------------:|-------------:|---------------:|
| Josh Gordon        |         2013 |  22.4 |             9.9 |       10.2 |     22.5 |       17   |       27.9 | 3.6 |            52 |            1 |           10.9 |
| Deebo Samuel Sr.   |         2021 |  25.6 |            11.5 |       11.8 |     21.2 |       20.7 |       21.7 | 2.6 |               |            3 |           13   |
| Adam Thielen       |         2018 |  28   |            15   |       10.4 |     19.2 |       25.2 |       13.2 | 2.6 |            10 |            8 |           11.4 |
| Keenan Allen       |         2023 |  31.3 |            16.4 |       12.6 |     21.5 |       21.3 |       21.7 | 2.4 |            11 |            3 |           12.3 |
| Mack Hollins       |         2022 |  29   |             4   |        2.3 |      9.1 |        9.3 |        8.8 | 2.4 |           119 |           56 |            3.6 |
| Cedrick Wilson Jr. |         2021 |  25.8 |             4   |        4.2 |     10.6 |        9.1 |       12   | 2.1 |           117 |           43 |            2   |
| DeAndre Hopkins    |         2015 |  23.2 |            14.4 |       13   |     20.7 |       23.9 |       17.5 | 2.1 |            18 |            5 |           12.3 |
| Devin Hester       |         2014 |  31.8 |             0.4 |        1.4 |      7.1 |        8.1 |        6.2 | 2.1 |           131 |           76 |            0   |
| Kendrick Bourne    |         2023 |  28.1 |             5.5 |        6.1 |     12.5 |       11.4 |       13.6 | 2   |            95 |           34 |            5.4 |
| Hunter Renfrow     |         2021 |  25.7 |             8.2 |        8.5 |     15.2 |       13.9 |       16.7 | 2   |            70 |           17 |            7.9 |

#### 2026 so far (weeks 1-13, provisional)

Breakouts

| WR                 |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |   z |   Rank before |   Rank after |   PPG yr after |
|:-------------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|----:|--------------:|-------------:|---------------:|
| Jaxon Smith-Njigba |         2026 |  24.5 |            21.2 |       15   |     26.4 |       27.5 |       25   | 3   |             2 |            1 |            nan |
| Matthew Golden     |         2026 |  23.1 |             5   |        7.7 |     16.4 |       16.8 |       16   | 2.7 |            90 |            9 |            nan |
| Christian Watson   |         2026 |  27.3 |            13.2 |        9.8 |     18.2 |       19.8 |       16.3 | 2.5 |            16 |            6 |            nan |
| Parker Washington  |         2026 |  24.4 |            11.5 |        8.3 |     15.6 |       16.3 |       14.9 | 2.2 |            32 |           12 |            nan |
| Kalif Raymond      |         2026 |  32.1 |             4.5 |        2.2 |      7.1 |        9.4 |        4.4 | 1.7 |            95 |           57 |            nan |
| Devaughn Vele      |         2026 |  28.7 |             7.4 |        5.8 |     10.8 |       11.6 |       10   | 1.6 |            62 |           30 |            nan |
| Jalen Coker        |         2026 |  24.8 |             8.2 |        7.5 |     12.5 |       14   |       11.1 | 1.6 |            55 |           25 |            nan |
| CeeDee Lamb        |         2026 |  27.4 |            15.5 |       17.8 |     22.7 |       21.8 |       23.6 | 1.2 |            10 |            2 |            nan |
| Malik Washington   |         2026 |  25.9 |             6.9 |        5.4 |      9.1 |        9.4 |        8.6 | 1.2 |            67 |           46 |            nan |
| Luther Burden III  |         2026 |  22.7 |             8.5 |        9.8 |     13.4 |       12.2 |       14.8 | 1   |            54 |           22 |            nan |

#### 2026 so far, declines (weeks 1-13, provisional)



| WR                  |   Outcome yr |   Age |   PPG yr before |   Expected |   Actual |   1st half |   2nd half |    z |   Rank before |   Rank after |   PPG yr after |
|:--------------------|-------------:|------:|----------------:|-----------:|---------:|-----------:|-----------:|-----:|--------------:|-------------:|---------------:|
| Brian Thomas Jr.    |         2026 |  23.9 |             9.9 |       13.8 |      5   |        5.1 |        4.9 | -2.4 |            44 |           74 |            nan |
| Troy Franklin       |         2026 |  23.6 |            10.4 |        8.2 |      2.1 |        2.4 |        1.7 | -1.9 |            40 |           99 |            nan |
| Jauan Jennings      |         2026 |  29.1 |            11.6 |        8   |      2.3 |        0.7 |        3.9 | -1.7 |            31 |           96 |            nan |
| Luke McCaffrey      |         2026 |  25.4 |             5.7 |        5   |      0.2 |        0   |        0.4 | -1.6 |            83 |          118 |            nan |
| Marvin Harrison Jr. |         2026 |  24.1 |            10.6 |       12.3 |      6.7 |        4.9 |        8.6 | -1.5 |            38 |           59 |            nan |
| Quentin Johnston    |         2026 |  25   |            13.2 |       10.2 |      5.3 |        5   |        5.6 | -1.4 |            17 |           71 |            nan |
| Calvin Ridley       |         2026 |  31.7 |             6.8 |        9.2 |      4.4 |        3.3 |        5.4 | -1.4 |               |           79 |            nan |
| Courtland Sutton    |         2026 |  30.9 |            12.9 |       10.9 |      5.9 |        5.2 |        6.7 | -1.4 |            20 |           68 |            nan |
| Malachi Corley      |         2026 |  24.4 |             2.6 |        4.8 |      0.6 |        0   |        1.3 | -1.4 |           126 |          115 |            nan |
| Greg Dortch         |         2026 |  28.3 |             6.3 |        3.9 |      0   |        0   |        0   | -1.3 |            72 |          121 |            nan |
| Jalen Royals        |         2026 |  23.5 |             1.2 |        6.1 |      2   |        2.5 |        1.3 | -1.3 |               |          100 |            nan |
| Tay Martin          |         2026 |  28.7 |             2.2 |        3.9 |      0.3 |        0   |        0.5 | -1.2 |               |          117 |            nan |


## 4. The signal table (season *t*, known before *t+1* starts)

`out/wb_signals.csv`, one row per WR season 2012-2025, all from nflverse play-by-play, weekly stats, week-1 rosters and
nfldata games (starting QB, head coach). Shares are "when active": his targets over the team's targets in games he was
targeted. Coverage among WRs with 8+ games next season is 94-100% for every signal.

| Group | Signal | How |
|---|---|---|
| Usage | target share, air yards share, WOPR (1.5 x target share + 0.7 x air share), red-zone target share (inside the 20), end-zone targets per game (throw reaches the end zone), aDOT, team targets per game | play-by-play |
| Efficiency | yards per target, catch rate over expected (nflverse cp model), YAC per catch over expected (nflverse xYAC) | play-by-play |
| Regression flags | TDs over expected (expected TD rate per target by field position x depth), plus big volume / low efficiency (step 2 interaction) | play-by-play |
| Opportunity change | vacated target share on the team he plays for next (targets from players not on its week-1 roster), team target leader left, week-1 starting QB differs from last season's main QB, head coach changed, changed teams, team drafted a round 1-2 WR | week-1 rosters, games.csv, players |
| Trend | target share second half minus first half, weekly volatility (CV of weekly points) | weekly stats |
| Controls | age next season, credible PPG, years in league, draft pick | as in the baseline |

**Not available:** routes run, YPRR, slot / wide alignment (no permitted source: PFF, Sumer, Sharp, Fantasy Points all
checked). Air yards share stands in. **Play-caller** is the head coach only; offensive coordinators are not in nflverse.

### First look (descriptive only, no model yet)

![signals](plots/wb_07_signal_boxplots.png)
![flags](plots/wb_08_offseason_flags.png)

Medians and rates for WRs with 8+ games next season (`out/wb_signal_summary.csv`):

| Signal | Breakout | Neither | Decline |
|---|---:|---:|---:|
| Credible PPG (control) | 7.3 | 7.8 | 9.0 |
| Target share | .144 | .146 | .159 |
| TDs over expected (count) | -0.24 | -0.06 | -0.09 |
| YAC per catch over expected | -0.57 | -0.44 | -0.80 |
| Target share, 2nd half minus 1st | +.011 | +.002 | .000 |
| Vacated target share, next team | .279 | .233 | .256 |
| Team target leader left | 17.6% | 11.9% | 17.1% |
| Head coach changed | 35.9% | 33.8% | 47.1% |
| Changed teams | 24.7% | 21.6% | 37.3% |
| Team drafted a round 1-2 WR | 16.2% | 24.6% | 29.6% |

Leads worth testing in step 2 (raw gaps only; the models must show they survive the age + credible PPG controls):
1. **Opportunity:** breakouts more often had a target leader leave and more vacated targets; fewer had a new
   round 1-2 WR arrive (16% vs 25-30%).
2. **Disruption:** declines more often changed teams (37% vs 22%) and coaches (47% vs 34%).
3. **TD luck:** breakouts scored fewer TDs than expected the year before (regression up).
4. **Late-season trend:** breakouts were gaining target share in the second half.

![overlap](plots/wb_09_signal_overlap.png)

**Watch-out for step 2:** target share, air share, WOPR, red-zone share and end-zone targets correlate 0.7-1.0 with each
other and 0.6-0.9 with credible PPG. That is the archetype "double count" again (A99): usage mostly restates
production. The elastic net and the "beat the baseline" test in step 2 are there to catch it. QB change, coach change
and team change also overlap (0.6-0.7).

## 5. Possible problems and fixes

1. **Week-1 rosters** decide "who left", so a player cut in camp counts as departed (known at season start, so fair),
   but a player on IR all year counts as staying. Small.
2. **QB change** compares last season's most-started QB with the week-1 starter, so a QB hurt late in season *t* can
   look like a change. Fine for step 2; could add "QB missed 4+ games" later.
3. **Season positions** come from the weekly label; a few WR/RB hybrids (Deebo Samuel) are in with their rushing points.
4. **Leave-one-season-out baseline** uses later seasons to fit the four baseline numbers for earlier ones. That only
   defines the label; step 2's backtest must still be season-by-season with no future data in the predictors.
5. **The 2026 rows are provisional** (weeks 1-13), and the two-season check cannot be judged yet for 2025 breakouts
   beyond 13 weeks of 2026.

## Run

```
# nflverse files in <dir>: stats_player_week_2008..2026, play_by_play_2011..2025, roster_weekly_2012..2026,
# players.parquet (releases on github.com/nflverse/nflverse-data) and games.csv (nflverse/nfldata)
python3 wb_01_build.py <dir>   # -> out/wb_seasons.csv (not committed, rebuildable), out/wb_signals.csv
python3 wb_02_labels.py        # -> out/wb_labels.csv, out/wb_label_counts.csv, out/wb_sensitivity.csv
python3 wb_03_charts.py        # -> plots/, out/wb_signal_summary.csv, out/wb_examples.csv
python3 wb_04_examples.py      # -> out/wb_examples.md
```
Python 3 with pandas, numpy, pyarrow, matplotlib, tabulate. Data: nflverse (CC BY 4.0).
