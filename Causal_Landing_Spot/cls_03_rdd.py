"""
Causal landing-spot study, step 3: regression discontinuity at draft-round cutoffs.

Question: does draft capital itself CAUSE playing time, beyond talent? Teams might give more snaps
to a player because they spent a higher pick on him (sunk cost), not because he is better.

Idea: the last pick of round 2 and the first pick of round 3 are one slot apart, so the players
should be almost identical in talent. But one is a "2nd-rounder" and one is a "3rd-rounder". If
playing time JUMPS at the cutoff (instead of sliding smoothly), the round label itself is doing
something. If it slides smoothly, draft capital works only through talent (the pick is a signal,
not a cause), at least at that margin.

Data: every drafted player 2010-2025 (cls_all_picks.csv), all positions except specialists.
Running variable: picks from the round cutoff (negative = earlier round = 'treated').
Estimator: local linear regression on each side, triangular kernel, bandwidth h picks, all six
cutoffs (1|2 ... 6|7) stacked with cutoff x draft-year fixed effects; SEs clustered by draft year.
Outcomes: rookie snap share, year-2 snap share (classes 2013+), seasons as primary starter
(PFR, classes 2010-2019). Continuity checks: age at draft, pre-draft college percentile
(QB/RB/WR/TE only). Placebo: fake cutoffs in the middle of rounds should show nothing.
"""
import os
import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
A = pd.read_csv(os.path.join(HERE, "cls_all_picks.csv"))
A = A[A.side.isin(["O", "D"]) & ~A.position.isin(["K", "P", "LS"])].copy()
S = pd.read_csv(os.path.join(HERE, "cls_players.csv"))[["class", "pick", "pre_pctile", "rookie_ppg", "hit_any"]]
A = A.merge(S, on=["class", "pick"], how="left")
A.loc[A.seasons_started.isna(), "seasons_started"] = 0
A.loc[A["class"] > 2019, "seasons_started"] = np.nan
cuts = A.groupby(["class", "round"]).pick.max().rename("last").reset_index()

OUT = {"snap_y1": "Rookie snap share", "snap_y2": "Year-2 snap share",
       "seasons_started": "Seasons as primary starter (2010-19)", "age": "Age at draft (should be smooth)",
       "pre_pctile": "Pre-draft college pctile, skill pos. (should be smooth)"}


def stack(offset=0.0):
    """one row per player per nearby cutoff; r = pick - (cutoff + 0.5 + offset)"""
    out = []
    for k in range(1, 7):
        c = cuts[cuts["round"] == k][["class", "last"]]
        d = A.merge(c, on="class")
        d["r"] = d.pick - (d["last"] + 0.5 + offset)
        d["cut"] = k
        out.append(d)
    return pd.concat(out)


def rdd(y, h, offset=0.0, cutsel=None, data=None):
    d = stack(offset) if data is None else data
    d = d[(d.r.abs() <= h)].dropna(subset=[y]).copy()
    if cutsel is not None:
        d = d[d.cut.isin(cutsel)]
    d["T"] = (d.r < 0).astype(float)
    d["rT"] = d.r * d["T"]
    d["w"] = 1 - d.r.abs() / (h + 1)
    fe = pd.get_dummies(d.cut.astype(str) + "_" + d["class"].astype(str), drop_first=True, dtype=float)
    X = sm.add_constant(pd.concat([d[["T", "r", "rT"]], fe], axis=1))
    m = sm.WLS(d[y].astype(float), X, weights=d.w).fit(cov_type="cluster", cov_kwds={"groups": d["class"]})
    return {"est": m.params["T"], "se": m.bse["T"], "p": m.pvalues["T"], "n": len(d),
            "mean_right": d.loc[d["T"] == 0, y].mean()}


rows = []
for y in OUT:
    for h in [8, 12, 16, 24]:
        r = rdd(y, h)
        rows.append({"outcome": y, "test": "pooled cutoffs", "bandwidth": h, **r})
    for k in range(1, 7):
        r = rdd(y, 16, cutsel=[k])
        rows.append({"outcome": y, "test": f"cutoff {k}|{k+1}", "bandwidth": 16, **r})
    r = rdd(y, 8, offset=-16)
    rows.append({"outcome": y, "test": "placebo: mid-round fake cutoff", "bandwidth": 8, **r})
res = pd.DataFrame(rows)
res.to_csv(os.path.join(HERE, "cls_rdd_estimates.csv"), index=False)
with pd.option_context("display.width", 200):
    print(res.round(3).to_string())

# skill positions only, fantasy outcomes (small samples)
sk = []
st = stack()
st = st[st.position.isin(["QB", "RB", "WR", "TE"])]
st.loc[st["class"] > 2025, "rookie_ppg"] = np.nan
for y in ["snap_y1", "rookie_ppg", "hit_any"]:
    for h in [16, 24]:
        sk.append({"outcome": y, "bandwidth": h, **rdd(y, h, data=st)})
sk = pd.DataFrame(sk)
sk.to_csv(os.path.join(HERE, "cls_rdd_skill_positions.csv"), index=False)
print(sk.round(3).to_string())

# ---- charts -----------------------------------------------------------------------------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#999999"})
st = stack()
fig, axs = plt.subplots(1, 5, figsize=(17, 3.6))
for ax, y in zip(axs, OUT):
    d = st[st.r.abs() <= 24].dropna(subset=[y]).copy()
    d[y + "_c"] = d[y] - d.groupby(["cut", "class"])[y].transform("mean") + d[y].mean()
    d["bin"] = (np.floor(d.r / 3) * 3 + 1.5)
    g = d.groupby("bin")[y + "_c"].mean()
    left, right = g[g.index < 0], g[g.index > 0]
    ax.scatter(left.index, left.values, color="#f47230", s=28, zorder=3, edgecolor="white", linewidth=1)
    ax.scatter(right.index, right.values, color="#257de0", s=28, zorder=3, edgecolor="white", linewidth=1)
    for side, col in [(d.r < 0, "#f47230"), (d.r > 0, "#257de0")]:
        dd = d[side]
        b = np.polyfit(dd.r, dd[y + "_c"], 1)
        xs = np.linspace(dd.r.min(), dd.r.max(), 10) if side.iloc[0] is not None else None
        xs = np.array([dd.r.min(), dd.r.max()])
        ax.plot(xs, np.polyval(b, xs), color=col, lw=2)
    ax.axvline(0, color="#999999", lw=1, ls="--")
    r = res[(res.outcome == y) & (res.test == "pooled cutoffs") & (res.bandwidth == 16)].iloc[0]
    ax.set_title(f"{OUT[y]}\njump {r.est:+.3f} (SE {r.se:.3f}, p={r.p:.2f})", fontsize=9)
    ax.set_xlabel("Picks from round cutoff\n(left = earlier round)")
fig.suptitle("Regression discontinuity: does being the last pick of a round (vs the first pick of the next) change "
             "playing time? All six cutoffs stacked, 2010-2025", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig7_rdd_binned.png"), dpi=150)
plt.close(fig)

fig, axs = plt.subplots(1, 3, figsize=(14, 3.8), sharey=False)
for ax, y in zip(axs, ["snap_y1", "snap_y2", "seasons_started"]):
    s = res[res.outcome == y].reset_index(drop=True)
    yy = np.arange(len(s))[::-1]
    ax.axvline(0, color="#999999", lw=1)
    for i, r in s.iterrows():
        col = "#999999" if "placebo" in r.test else ("#257de0" if "pooled" in r.test else "#00b894")
        ax.plot([r.est - 1.645 * r.se, r.est + 1.645 * r.se], [yy[i]] * 2, color=col, lw=2)
        ax.scatter(r.est, yy[i], color=col, s=40, zorder=3, edgecolor="white", linewidth=1.5)
    ax.set_yticks(yy)
    ax.set_yticklabels([f"{r.test} (h={r.bandwidth})" for _, r in s.iterrows()], fontsize=8)
    ax.set_title(OUT[y], fontsize=9)
fig.suptitle("Jump at the round cutoff, earlier-round side minus later-round side (90% intervals)", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig8_rdd_estimates.png"), dpi=150)
plt.close(fig)
print("done")
