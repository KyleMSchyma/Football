# What the 2027 board would look like with conformal sets and ranges (illustration only, nothing published).
#   Calibration = every past drafted player 2010-2023 (out-of-class odds / projections), the chosen methods from cf_01/cf_02:
#   tiers: ordinal sets with one threshold per position (ord, by_pos) and label-conditional LAC (lac, by_tier), 80%
#   PPG:   Mondrian by position x projection third, low/high quantiles (pos_band_asym), 80%
#   value: band_asym multipliers: the 80% range as a multiple of the projected rookie value, per projection fifth
import numpy as np, pandas as pd
from cf_common import load_tier_oof, cum_to_probs, scores_all, pred_sets, qhat, set_label

A = 0.2
# ---------------- tier sets
o = load_tier_oof("post"); o = o[o.scheme == "LOCO"].reset_index(drop=True)
P = cum_to_probs(o.live_q1, o.live_q2, o.live_q3); y = o.tier.values - 1
g = pd.read_csv("../PostDraft_Model/pd_post_2027_mock_grades.csv")
g = g[g.source == "mock draft"].reset_index(drop=True)
Pn = cum_to_probs(g.p_top, g.p_top2, g.p_any)
S_ord = scores_all(P, "ord"); S_lac = scores_all(P, "lac")
ord_sets = np.zeros((len(g), 4), bool)
thr_pos = {}
for pos in ["QB", "RB", "WR", "TE"]:
    c = o.pos.values == pos; i = g.position.values == pos
    thr_pos[pos] = qhat(S_ord[c, y[c]], A)
    if i.any(): ord_sets[i] = pred_sets(Pn[i], "ord", thr_pos[pos])
thr_tier = np.array([qhat(S_lac[y == k, k], A) for k in range(4)])
lac_sets = pred_sets(Pn, "lac", thr_tier)
pd.DataFrame({"threshold": ["ord_by_pos_" + k for k in thr_pos] + ["lac_by_tier_" + t for t in ["Elite", "Starter", "Flex", "Bench"]],
              "value": list(thr_pos.values()) + list(thr_tier), "meaning": ["probability mass to cover, ordinal set"] * 4 +
              ["include a tier when 1 - P(tier) is at most this, i.e. P(tier) >= " + f"{1 - v:.3f}" for v in thr_tier]}).round(4).to_csv("out/cf_2027_thresholds.csv", index=False)

# ---------------- PPG ranges
d = pd.read_csv("../PostDraft_Model/pd_post_proj_ppg.csv")
d = d[(d.source == "out-of-class") & (d.games_3yr > 0) & d.actual_ppg3.notna()]
pp = pd.read_csv("../PostDraft_Model/pd_post_2027_mock_proj_ppg.csv")
g = g.merge(pp[["position", "pick", "board_name", "proj_ppg3_mixed"]], on=["position", "pick", "board_name"], how="left")
lo = np.full(len(g), np.nan); hi = np.full(len(g), np.nan)
for pos in ["QB", "RB", "WR", "TE"]:
    c = d[d.position == pos]; r = (c.actual_ppg3 - c.proj_ppg3_mixed).values; fc = c.proj_ppg3_mixed.values
    cuts = np.quantile(fc, [1 / 3, 2 / 3]); bc = np.searchsorted(cuts, fc)
    i = np.where((g.position == pos).values & g.proj_ppg3_mixed.notna().values)[0]
    bt = np.searchsorted(cuts, g.proj_ppg3_mixed.values[i])
    for k in range(3):
        j = i[bt == k]; rk = r[bc == k]
        lo[j] = np.maximum(g.proj_ppg3_mixed.values[j] - qhat(-rk, A / 2), 0); hi[j] = g.proj_ppg3_mixed.values[j] + qhat(rk, A / 2)

# ---------------- value multipliers (realized rookie value as a multiple of the projection, per projection fifth)
v = pd.read_csv("data/rookie_value_backtest.csv"); f = np.log1p(v.tier_live.values); t = np.log1p(v.realized.values); r = t - f
cuts = np.quantile(f, [.2, .4, .6, .8]); b = np.searchsorted(cuts, f); mult = []
for k in range(5):
    rk = r[b == k]; fk = f[b == k]
    mult.append({"band": k + 1, "n": len(rk), "proj_value_from": np.expm1(fk.min()), "proj_value_to": np.expm1(fk.max()),
                 "low_x": np.median(np.maximum(np.expm1(fk - qhat(-rk, A / 2)), 0) / np.expm1(fk)),
                 "high_x": np.median(np.expm1(fk + qhat(rk, A / 2)) / np.expm1(fk)), "share_realized_zero": (v.realized.values[b == k] == 0).mean()})
pd.DataFrame(mult).round(3).to_csv("out/cf_value_multipliers.csv", index=False)

out = pd.DataFrame({"pos": g.position, "pick": g.pick, "name": g["name"], "team": g.team_abbr, "grade": g.post_grade,
                    "p_elite": Pn[:, 0].round(3), "p_starter": Pn[:, 1].round(3), "p_flex": Pn[:, 2].round(3), "p_bench": Pn[:, 3].round(3),
                    "set80_ordinal": [set_label(r) for r in ord_sets], "set80_by_tier": [set_label(r) for r in lac_sets],
                    "proj_ppg3": g.proj_ppg3_mixed, "ppg80_low": lo.round(1), "ppg80_high": hi.round(1)}).sort_values("pick")
out.to_csv("out/cf_2027_board.csv", index=False)
pd.set_option("display.width", 250); print(pd.read_csv("out/cf_2027_thresholds.csv")); print(pd.DataFrame(mult).round(2))
print(out.head(30).to_string(index=False)); print(out.set80_ordinal.value_counts()); print(out.set80_by_tier.value_counts())
