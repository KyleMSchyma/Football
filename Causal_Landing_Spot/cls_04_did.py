"""
Causal landing-spot study, step 4: difference-in-differences (DiD).

Question: when a young player's team loses a big share of the position's opportunity (a veteran
leaves), does the young player's usage and scoring go up BECAUSE of it?

Design (2 x 2): young skill players (drafted 2010-2025) in NFL years 2-4, on the same team in
season s-1 and season s.
  Treated = the team lost >= 40% of last year's position opportunity, NOT counting the player
            himself (a real vacancy opened).
  Control = the team lost <= 15% (depth chart stayed put).
  Change  = season s minus season s-1 for the same player: his share of the team's position
            opportunity (QB pass attempts, RB carries + targets, WR/TE targets) and his PPR PPG.
  DiD     = average change for treated minus average change for control. Subtracting the
            control group's change removes the normal 'young players grow' trend.
Key assumption (parallel trends): without the vacancy, treated players would have changed like
control players. We check it with the season BEFORE (s-2 to s-1): if treated players were already
rising faster, the vacancy is not the cause (teams may let veterans go because the kid is ready).
"""
import os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ps = pd.read_csv(os.path.join(HERE, "cls_player_seasons.csv"))
pl = pd.read_csv(os.path.join(HERE, "cls_players.csv"))[["gsis_id", "pre_pctile", "log_pick"]]
ps = ps.dropna(subset=["team"])
w = ps.pivot_table(index=["gsis_id", "position", "class"], columns="yr",
                   values=["share", "ppg", "vac_other", "gp"], aggfunc="first")
tm = ps.pivot_table(index=["gsis_id", "position", "class"], columns="yr", values="team", aggfunc="first")

rows = []
for (gid, pos, cl), r in w.iterrows():
    for k in [2, 3, 4]:
        if k not in tm.columns or pd.isna(tm.loc[(gid, pos, cl)].get(k)) or pd.isna(tm.loc[(gid, pos, cl)].get(k - 1)):
            continue
        if tm.loc[(gid, pos, cl), k] != tm.loc[(gid, pos, cl), k - 1]:
            continue
        if r[("gp", k - 1)] < 4 or r[("gp", k)] < 4:
            continue
        row = {"gsis_id": gid, "position": pos, "class": cl, "yr": k, "vac": r[("vac_other", k)],
               "share_pre": r[("share", k - 1)], "share_post": r[("share", k)],
               "ppg_pre": r[("ppg", k - 1)], "ppg_post": r[("ppg", k)]}
        # season before that (for the pre-trend check), only if same team and played
        if k - 2 >= 1 and not pd.isna(tm.loc[(gid, pos, cl)].get(k - 2)) and \
                tm.loc[(gid, pos, cl), k - 2] == tm.loc[(gid, pos, cl), k - 1] and r[("gp", k - 2)] >= 4:
            row["share_pre2"] = r[("share", k - 2)]
            row["ppg_pre2"] = r[("ppg", k - 2)]
        rows.append(row)
D = pd.DataFrame(rows).merge(pl, on="gsis_id", how="left")
D["group"] = np.select([D.vac >= 0.40, D.vac <= 0.15], ["treated", "control"], "middle")
D["d_share"] = D.share_post - D.share_pre
D["d_ppg"] = D.ppg_post - D.ppg_pre
D["d_share_pre"] = D.share_pre - D.share_pre2
D["d_ppg_pre"] = D.ppg_pre - D.ppg_pre2
D.to_csv(os.path.join(HERE, "cls_did_rows.csv"), index=False)
T = D[D.group != "middle"].copy()
T["treated"] = (T.group == "treated").astype(int)
print(T.groupby(["position", "group"]).size().unstack())

out = []
for pos in ["ALL", "QB", "RB", "WR", "TE"]:
    d = T if pos == "ALL" else T[T.position == pos]
    for y in ["share", "ppg"]:
        g = d.groupby("treated")
        means = {f"{s}_{lab}": g[f"{y}_{s}"].mean().get(i, np.nan)
                 for s in ["pre", "post"] for i, lab in [(0, "control"), (1, "treated")]}
        did = smf.ols(f"d_{y} ~ treated" + (" + C(position)" if pos == "ALL" else "") + " + C(yr)", d) \
            .fit(cov_type="cluster", cov_kwds={"groups": d["class"]})
        ctl = smf.ols(f"d_{y} ~ treated + {y}_pre + pre_pctile + log_pick" +
                      (" + C(position)" if pos == "ALL" else "") + " + C(yr)",
                      d.dropna(subset=["pre_pctile"])).fit(cov_type="cluster",
                                                           cov_kwds={"groups": d.dropna(subset=["pre_pctile"])["class"]})
        dp = d.dropna(subset=[f"d_{y}_pre"])
        pre = smf.ols(f"d_{y}_pre ~ treated" + (" + C(position)" if pos == "ALL" else "") + " + C(yr)", dp) \
            .fit(cov_type="cluster", cov_kwds={"groups": dp["class"]})
        out.append({"position": pos, "outcome": y, "n_treated": int(d.treated.sum()),
                    "n_control": int((1 - d.treated).sum()), **means,
                    "did": did.params["treated"], "did_se": did.bse["treated"], "did_p": did.pvalues["treated"],
                    "did_controls": ctl.params["treated"], "did_controls_se": ctl.bse["treated"],
                    "pretrend": pre.params["treated"], "pretrend_se": pre.bse["treated"],
                    "pretrend_p": pre.pvalues["treated"], "n_pretrend": len(dp)})
res = pd.DataFrame(out)
res.to_csv(os.path.join(HERE, "cls_did_estimates.csv"), index=False)
with pd.option_context("display.width", 250):
    print(res.round(3).to_string())

# dose response: change in share by vacated bin (all rows incl. middle)
D["vbin"] = pd.cut(D.vac, [-0.01, 0.05, 0.15, 0.3, 0.45, 0.6, 0.8, 1.0])
dr = D.groupby("vbin", observed=True).agg(n=("d_share", "size"), d_share=("d_share", "mean"),
                                          d_ppg=("d_ppg", "mean"), d_share_pre=("d_share_pre", "mean"),
                                          vac=("vac", "mean")).reset_index()
dr.to_csv(os.path.join(HERE, "cls_did_dose.csv"), index=False)
print(dr.round(3).to_string())

# ---- charts ------------------------------------------------------------------------------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#999999"})
# event-study style picture: mean share at s-2, s-1, s for treated vs control (players with all 3)
E = T.dropna(subset=["share_pre2"])
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
for ax, y, lab in [(axs[0], "share", "Share of team's position opportunity"), (axs[1], "ppg", "PPR points per game")]:
    for grp, col, name in [(0, "#257de0", "Control: depth chart stayed (<=15% lost)"),
                           (1, "#f47230", "Treated: big vacancy (>=40% lost)")]:
        g = E[E.treated == grp]
        m = [g[f"{y}_pre2"].mean(), g[f"{y}_pre"].mean(), g[f"{y}_post"].mean()]
        ax.plot([-2, -1, 0], m, color=col, marker="o", lw=2, label=f"{name} (n={len(g)})")
    ax.axvline(-0.5, color="#999999", ls="--", lw=1)
    ax.set_xticks([-2, -1, 0])
    ax.set_xticklabels(["2 seasons before", "Season before", "Vacancy season"])
    ax.set_title(lab, fontsize=10)
axs[0].legend(frameon=False, fontsize=8, loc="lower right")
fig.suptitle("Difference-in-differences: young players whose team lost a big share at their position\nvs those whose "
             "depth chart stayed put (players with 3 straight seasons on one team)", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig9_did_trends.png"), dpi=150)
plt.close(fig)

fig, axs = plt.subplots(1, 2, figsize=(11, 3.4), sharey=True)
pcs = ["ALL", "QB", "RB", "WR", "TE"]
for ax, y, lab in [(axs[0], "share", "Change in opportunity share"), (axs[1], "ppg", "Change in PPR PPG")]:
    yy = np.arange(len(pcs))[::-1]
    ax.axvline(0, color="#999999", lw=1)
    for i, pos in enumerate(pcs):
        r = res[(res.position == pos) & (res.outcome == y)].iloc[0]
        ax.plot([r.did - 1.645 * r.did_se, r.did + 1.645 * r.did_se], [yy[i] + .12] * 2, color="#f47230", lw=2)
        ax.scatter(r.did, yy[i] + .12, color="#f47230", s=40, zorder=3, edgecolor="white", linewidth=1.5,
                   label="DiD effect (vacancy season)" if i == 0 else None)
        ax.plot([r.pretrend - 1.645 * r.pretrend_se, r.pretrend + 1.645 * r.pretrend_se], [yy[i] - .12] * 2,
                color="#999999", lw=2)
        ax.scatter(r.pretrend, yy[i] - .12, color="#999999", s=40, zorder=3, edgecolor="white", linewidth=1.5,
                   label="Pre-trend check (season before; should be 0)" if i == 0 else None)
    ax.set_yticks(yy)
    ax.set_yticklabels(["All", "QB", "RB", "WR", "TE"])
    ax.set_title(lab, fontsize=10)
axs[0].legend(frameon=False, fontsize=8, loc="lower right")
fig.suptitle("DiD estimates with 90% intervals (clustered by draft class)", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig10_did_estimates.png"), dpi=150)
plt.close(fig)
print("done")
