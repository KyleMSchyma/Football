"""WR breakout research, step 6 (Kyle 2026-12-06: "Instead of using rank, could we tie our dynasty value to it?"; research only).

Scores and ranks the breakout lists in OUR dynasty value (point-in-time Value History, Trade_Values/history/values,
dynasty format, 100k scale) instead of WR rank / PPG:
  buy  = his dynasty value at the last snapshot of season t (what our board showed going into the offseason)
  sell = his dynasty value at the last snapshot of season t+1 (2026: latest week so far); off the board = 0
  dv   = sell - buy
Rankings compared on each season's top 10 (WRs with 4+ games in t; role gate chance from step 4, out of sample):
  chance        P(breakout) (role gate)
  PPG stakes    P x E[PPG over WR36 gained | breakout]   (step 5, Kyle's pick)
  value stakes  P x E[dv | breakout]
  value EV      P x E[dv | breakout] + (1 - P) x E[dv | no breakout]   (expected dynasty value change)
  value ROI     value EV / buy value (value gained per value spent; buy floored at 1,000)
E[dv | ...] = linear fits on earlier seasons only (buy value, expected PPG, age, target share). Value history starts in
2016, so the gain fits need t >= 2016 and are scored on outcome seasons 2018-2025 (8 seasons) plus a 2026 provisional list.
Run: python3 wb_11_value.py (after wb_10_ideas.py) -> out/wb_s6_*.csv, plots/wb_25_value.png
"""
import glob, warnings, numpy as np, pandas as pd, matplotlib
warnings.filterwarnings("ignore"); matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

V = pd.concat([pd.read_csv(f, usecols=["season", "week", "format", "player_id", "pos", "value_100k"])
               for f in sorted(glob.glob("../Trade_Values/history/values/values_*.csv"))])
V = V[(V.format == "dynasty")]
last = V.groupby("season").week.max()
V = V[V.week == V.season.map(last)].drop_duplicates(["player_id", "season"])
val = V.set_index(["player_id", "season"]).value_100k
print("value snapshots used (season: last week):", last.to_dict())

O = pd.read_csv("out/wb_s5_oof.csv")
O["stakes_ppg"] = O["M2 role gate"] * O.e_gain
O = O[O.season >= 2016].copy()
O["buy"] = [val.get((p, s), 0.0) for p, s in zip(O.player_id, O.season)]
O["sell"] = [val.get((p, s + 1), 0.0) if (s + 1) in last.index else np.nan for p, s in zip(O.player_id, O.season)]
O["dv"] = O.sell - O.buy
X = ["buy", "expected", "age_next", "tgt_share"]
rows = []
for T_ in sorted(O.season.unique()):
    if T_ < 2017: continue
    tr = O[(O.season < T_) & O.dv.notna()]; te = O[O.season == T_].copy()
    med = tr[X].median(); P = te["M2 role gate"].values
    gb = LinearRegression().fit(tr[tr.bo_R2G][X].fillna(med), tr[tr.bo_R2G].dv)
    gn = LinearRegression().fit(tr[~tr.bo_R2G][X].fillna(med), tr[~tr.bo_R2G].dv)
    te["e_dv_bo"] = gb.predict(te[X].fillna(med)); te["e_dv_no"] = gn.predict(te[X].fillna(med))
    te["value_stakes"] = P * te.e_dv_bo
    te["value_ev"] = P * te.e_dv_bo + (1 - P) * te.e_dv_no
    te["value_roi"] = te.value_ev / te.buy.clip(lower=1000)
    rows.append(te)
R = pd.concat(rows); R.to_csv("out/wb_s6_oof.csv", index=False)
RK = {"chance (role gate)": "M2 role gate", "PPG stakes (chosen)": "stakes_ppg", "value stakes": "value_stakes",
      "value EV": "value_ev", "value ROI": "value_roi"}
B = R[(R.season <= 2024) & (R.g >= 4)]
res, per = [], []
for lab, c in RK.items():
    T = pd.concat([g.nlargest(10, c) for _, g in B.groupby("season")])
    res.append({"ranking": lab, "seasons": T.season.nunique(), "hits": int(T.bo_R2G.sum()),
                "mean_buy": T.buy.mean(), "mean_dv": T.dv.mean(), "share_gained": (T.dv > 0).mean(),
                "roi_pct": 100 * T.dv.sum() / T.buy.clip(lower=1000).sum(), "worst_dv": T.dv.min(), "best_dv": T.dv.max()})
    for s, g in T.groupby("season"): per.append({"ranking": lab, "outcome_season": s + 1, "mean_dv": g.dv.mean()})
al = B[B.buy >= 1000]
res.append({"ranking": "all WRs on the board (reference)", "seasons": al.season.nunique(), "hits": np.nan, "mean_buy": al.buy.mean(),
            "mean_dv": al.dv.mean(), "share_gained": (al.dv > 0).mean(), "roi_pct": 100 * al.dv.sum() / al.buy.sum(),
            "worst_dv": al.dv.min(), "best_dv": al.dv.max()})
S = pd.DataFrame(res); S.to_csv("out/wb_s6_scores.csv", index=False); print(S.round(3).to_string())
PS = pd.DataFrame(per).pivot(index="ranking", columns="outcome_season", values="mean_dv").reindex(list(RK)); PS.to_csv("out/wb_s6_by_season.csv")
print(PS.round(0).to_string())
L = []
for yr in (2024, 2025, 2026):
    g = R[(R.season == yr - 1) & (R.g >= 4)]
    for lab in ("PPG stakes (chosen)", "value EV", "value ROI"):
        t = g.nlargest(10, RK[lab]).assign(ranking=lab, outcome_season=yr, rank=range(1, 11))
        L.append(t[["outcome_season", "ranking", "rank", "name", "team", "M2 role gate", "buy", "sell", "dv", "bo_R2G", "ppg1", "expected"]])
pd.concat(L).to_csv("out/wb_s6_lists.csv", index=False)

BLUE, GRAY, TXT, GREEN, ORANGE, PURPLE = "#257de0", "#9c9c9c", "#191919", "#00b894", "#f47230", "#7c5cd6"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#eeeeee", "axes.axisbelow": True})
f, axs = plt.subplots(1, 3, figsize=(14, 4.3)); cols = [GREEN, ORANGE, BLUE, PURPLE, "#2a9d8f", GRAY]
labs = ["Chance", "PPG stakes\n(chosen)", "Value\nstakes", "Value EV", "Value ROI", "All WRs\non board"]
for ax, (k, t, fmt) in zip(axs, [("mean_dv", "Avg dynasty value change per pick", "{:+,.0f}"),
                                 ("share_gained", "Share of picks that gained value", "{:.0%}"),
                                 ("roi_pct", "Value gained per value spent (%)", "{:+.0f}%")]):
    v = S[k].values; ax.bar(range(len(v)), v, color=cols, width=.6); ax.axhline(0, color="#191919", lw=.8)
    for i, x in enumerate(v): ax.text(i, x + (max(abs(v)) * .02 if x >= 0 else -max(abs(v)) * .07), fmt.format(x), ha="center", fontsize=8.5, color=TXT)
    ax.set_xticks(range(len(v))); ax.set_xticklabels(labs, fontsize=8.5); ax.set_title(t, loc="left", fontsize=10)
f.suptitle("25. Breakout top 10s scored in our dynasty value (100k scale), outcome seasons 2018-2025", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_25_value.png"); plt.close(f)
