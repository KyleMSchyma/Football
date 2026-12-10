# TE scoring and 2-TE lineup test (research only, 2026-12-09)

Kyle asked how one of his leagues would change if it moved from **TE premium +0.5 and a TE first-down bonus of +1,
starting 1 TE** to **no TE premium, TE first-down bonus +0.5, starting 2 TE**. Nothing here is live; site values and
defaults are unchanged.

League tested (all else fixed): 12 teams, superflex, 1 QB / 2 RB / 3 WR / 2 FLEX, half PPR, 6-pt pass TD,
first-down bonus RB +0.25 / WR +0.5. The proposed TE scoring is exactly the WR scoring (0.5 per catch + 0.5 per first
down). "2 TE" adds a slot (flex stays 2); `alt1flex` is the other reading (2 TE, 1 FLEX).

Method: the live site engine (`prospect-actuary/shared/engine.js`) on the week-13 data (`trade-values/data/tv.js`,
refresh of 2026-12-08), same as the Trade Values page with that league chosen. Values are the dynasty 100k scale
with the league-specific anchor (R34), so compare shares or ranks, not raw sums, across lineups.

| Scenario | Replacement PPG QB / RB / WR / TE | TEs started | TE share of value | TEs in top 100 |
|---|---|---|---|---|
| current | 16.0 / 9.55 / 9.62 / 9.35 | 23 (11 in flex) | 16.5% | 14 |
| TE premium 0 only | 16.0 / 9.06 / 9.04 / 9.08 | 15 | 9.4% | 9 |
| TE first down 0.5 only | 16.0 / 9.55 / 9.09 / 9.12 | 18 | 12.6% | 11 |
| both scoring changes | 16.0 / 8.92 / 9.02 / 8.44 | 12 | 7.6% | 7 |
| 2 TE only | 16.0 / 9.03 / 9.02 / 8.95 | 25 | 16.7% | 14 |
| **proposed (all three)** | 16.0 / 8.92 / 9.02 / **6.87** | 24 | **12.6%** | 11 |
| 2 TE, 1 FLEX | 16.0 / 9.59 / 9.62 / 6.87 | 24 | 13.8% | 11 |

Findings:

- TE points per game drop ~25% (Bowers credible PPG 21.1 -> 15.9; TE12 11.1 -> 8.4). TE values fall ~20% at every
  rank (median -20%); WR +15%, RB +13%, QB +0.6% (scale only), picks ~+1%.
- The current scoring already makes TEs flex-worthy (23 TEs start in a 1-TE league), so the 2nd TE slot mostly
  locks in what already happens. The net effect is the scoring cut, partly cushioned by the forced slot, which drops
  the TE replacement line from 9.3 to 6.9 PPG.
- Overall ranks: Bowers #2 -> #4, McBride #11 -> #33, Warren #30 -> #45, top-12 TEs fall 2-31 spots.
- 2027 picks: 1.01 +11%; late 1sts / early 2nds -6 to -12% (fewer TE prospects priced at those slots); rounds 2-4
  otherwise up a little.
- Team-level effects were run on the real league privately (rosters stay out of this public repo): TE-heavy rosters
  lose about 0.2-0.6 points of league value share, TE-light rosters gain up to +0.25; lineup ranks barely move.

Limits: the engine can't model yardage bonuses (100/200-yd) that the real league uses; the replacement line is built
from all projected players (free agents included), as on the site.

Files: `te_01_engine_scenarios.js` (node; arg 1 = prospect-actuary checkout, arg 2 = output json),
`te_02_charts.py` (charts 1-4, 6 from that json), `te_scoring_summary.csv`, `te_scoring_player_values.csv`,
`te_scoring_pick_values.csv`, PNG charts.

## Follow-up (same day): RB/WR-only flex instead of the TE change

Current TE scoring kept (premium +0.5, first down +1, 1 TE). The engine has no RB/WR flex, so `te_03_engine_rbwr_flex.js`
adds one (filled after position slots, before FLEX and SUPERFLEX). `te_04_flex_scenarios.js` runs the lineups;
`flex_summary.csv`, chart 7.

| Lineup | Replacement PPG RB / WR / TE | TEs started | Share QB / RB / WR / TE |
|---|---|---|---|
| now: 2 FLEX | 9.55 / 9.62 / 9.35 | 23 | 27.3 / 25.3 / 30.8 / 16.5 |
| 1 FLEX + 1 RB/WR flex | identical | 23 | identical |
| 1 FLEX + 2 RB/WR flex | 8.92 / 9.02 / 9.06 | 24 | 24.8 / 26.4 / 32.6 / 16.2 |
| 2 FLEX + 1 RB/WR flex | 9.03 / 9.02 / 8.95 | 25 | 24.9 / 25.8 / 32.7 / 16.7 |

- Swapping one FLEX for an RB/WR flex changes nothing: league-wide the 24 flex spots already hold 13 RB/WRs, and no
  team starts a third TE, so the restriction never binds.
- The other two add a 12th starter. Both cut QB share ~2.5 points (QBs -5%) and lift WR / RB 6-10%; TEs stay flat
  (0% and +4%). A flex rule can't reduce TE value here; the TE scoring is what makes TEs strong.

## Follow-up 2: "TEs valuable but not overpowering" (Kyle's goal)

Grid over TE premium (0, 0.5) x TE first-down bonus (0-1) x 1 or 2 TE (`te_06_settings_grid.js`,
`te_settings_grid.csv`). Yardstick: with 1 TE and 3 WR slots, balance means TE n is worth about WR 3n (chart 8).
Today TE6 = WR11 and 23 TEs start (overpowered). Best one-setting fit: keep the 0.5 premium and cut the TE
first-down bonus 1 -> 0.5 (TE3 = WR11, TE6 = WR23, TE12 = WR36; 18 TEs start; TE share 16.5% -> 12.6%; TE values
-20%, WR +13%, others flat; Bowers #2 -> #4). The 2-TE proposal is also close to balanced but forces a weak TE2.
