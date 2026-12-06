# WR breakouts, step 6: scoring the lists in our dynasty value

**Research only (Kyle, 2026-12-06: "Instead of using rank, could we tie our dynasty value to it?").** Script `wb_11_value.py`.
Uses the point-in-time Value History (`Trade_Values/history/values`, dynasty, 100k scale; no snapshot sees later games).
Buy = his value at the last snapshot of season t. Sell = his value at the last snapshot of season t+1 (2026: week 12).
Off the board = 0. Value history starts in 2016, so the value fits are scored on outcome seasons 2018-2025 (8 seasons).

![value](plots/wb_25_value.png)

| Top-10 ranking (role gate chance) | Hits | Avg buy | Avg value change | Share that gained | Value gained per value spent |
|---|---:|---:|---:|---:|---:|
| Chance | 18 | 14,423 | +908 | 50% | +6% |
| PPG stakes (step 5 pick) | 12 | 38,920 | **-4,981** | 44% | -13% |
| Value stakes = P x E[value gain if breakout] | 17 | 23,848 | +1,274 | 54% | +5% |
| Value EV = expected value change | 12 | 2,803 | **+1,956** | 44% | **+65%** |
| Value ROI = value EV / buy | 4 | 880 | +278 | 34% | +22% |
| All WRs on the board (reference) | | 14,686 | -3,008 | 27% | -20% |

Average value change per pick by outcome season (`out/wb_s6_by_season.csv`):

| Ranking | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chance | +3,148 | +11,901 | -445 | +341 | +737 | -7,280 | +3,755 | -4,897 |
| PPG stakes | +756 | -13,663 | -5,353 | -7,000 | +1,838 | -11,252 | -620 | -4,552 |
| Value stakes | +3,980 | +14,317 | +2,736 | -4,466 | -1,052 | -9,293 | +8,523 | -4,552 |
| Value EV | +3,718 | +3,822 | +22 | +5,369 | +1,944 | -1,515 | +2,520 | -233 |

## What it means

1. **In our own dynasty values, the PPG-stakes list loses value** (-4,981 per pick, worse than the average WR at -3,008).
   It buys established starters at full price, and our values already expect them to regress or age.
2. **Ranking by expected dynasty value change (value EV) is the only list that gains value nearly every year** (6 of 8
   seasons; +65% on value spent). But it is a list of cheap darts: median buy is about 1,900 on the 100k scale (waiver
   or last-roster-spot cost). It adds about +2,000 per pick, or about +20,000 for the whole top 10.
3. **Value stakes** (upside only, if he breaks out) sits in between: more breakouts (17), mid-priced players, +5%,
   with big swings by year.
4. The whole board drifts down (-20%) because older players lose value each year and the 100k scale is re-anchored
   every week. "Beat the average WR" is the fair bar, and every list except PPG stakes clears it.

## Lists (buy > sell, * = breakout)

- **2024 value EV (+25,203 total, 4 hits):** Mooney* 0.8k>6.1k, Iosivas 0.5k>1.0k, Shakir* 1.9k>8.9k, D. Davis 0.7k>0.2k,
  Douglas 3.8k>4.3k, Shenault 0.4k>0.0k, Bateman 2.2k>7.6k, T. Palmer 2.5k>0.4k, McLaurin* 5.6k>13.2k, Tolbert* 0.5k>2.2k
- **2025 value EV (-2,330, 0 hits):** T. Marshall, Corley, J. Baker, K. Johnson, Thrash, T. Scott, Burks, Gould, Hyatt, Shenault
- **2026 value EV (+3,951 so far, 1 hit):** Tre Harris 1.9k>3.3k, TeSlaa 2.4k>1.1k, M. Washington* 1.1k>3.5k, Mingo,
  Kyle Williams, Savion Williams 0.4k>1.4k, Bech 2.0k>3.2k, Felton, E. Moore, D. Walker
- PPG stakes for comparison: 2024 -6,203 total (Lamb 99.5k>47.1k, Pittman 26.1k>5.2k), 2025 -45,520 (Chase 108k>68k,
  BTJ 65k>22k), 2026 +5,150 so far. Full lists: `out/wb_s6_lists.csv`.

## Caveats

- These are our values, not the market's. Cheap darts may cost more in a real trade than our board says. The
  Dynasty Daddy market test (offered 12-06) is still the check on that.
- The gain fits are linear (buy value, expected PPG, age, target share) and trained only on earlier seasons. The
  first scored season (2018) learned from 2 seasons.
- 2026 is provisional (week 12).
