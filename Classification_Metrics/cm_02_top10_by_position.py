"""
Kyle 2026-11-30: "Does my model or draft slot do better at predicting which of the top 10 WRs have a better chance?" then
"should be top 5 te, 5qb, 8rb, and 10wr"
Pool: each class's first 5 QB / 8 RB / 10 WR / 5 TE drafted (by pick). Within that pool, compare draft slot vs
post-draft vs mixed (and pre-draft on the strict set) at sorting who hits.
Two tests: STRICT (rolling, class Y trained on <= Y-3, classes 2016-2023) and LOCO (2010-2023, more classes, a bit optimistic).
Metrics: within-pool AUC (pooled over classes, but pairs only compared inside the same class), Brier, top-3 pick hit rate
(of each side's 3 favourites per class, how many hit), Spearman of odds vs actual tier, class bootstrap of model - slot.
Outcomes: any tier (QB24/RB24/WR36/TE18), top two tiers, top tier.
"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
rng = np.random.default_rng(2026); POS = ["QB", "RB", "WR", "TE"]; STEPS = {"top": 1, "top2": 2, "any": 3}
K = dict(QB=5, RB=8, WR=10, TE=5)  # Kyle 11-30: top 5 QB, 8 RB, 10 WR, 5 TE per class

strict = pd.read_csv(f"{ROOT}/PostDraft_Model/exp_top_n_vs_slot/tn_rolling_player_odds.csv")
pre = []
for p, m in dict(QB="enet", RB="enet", WR="glm", TE="ens").items():
    d = pd.read_csv(f"{ROOT}/PreDraft_Model/pd_{p}_oof.csv"); d = d[d.scheme == "Rolling"]; d = d.assign(position=p)
    for k in (1, 2, 3): d[f"r{k}"] = d[f"p{k}_{m}"]
    pre.append(d[["position", "class", "name", "pick", "r1", "r2", "r3"]])
strict = strict.merge(pd.concat(pre), on=["position", "class", "name", "pick"], how="left")
loco = pd.read_csv(f"{ROOT}/PostDraft_Model/exp_top_n_vs_slot/tn_player_odds.csv").rename(columns={"nfl_tier": "tier"})
SETS = {"strict 2016-23": (strict, ["s", "q", "m", "r"]), "LOCO 2010-23": (loco, ["s", "q", "m"])}
ML = dict(s="Draft slot", q="Post-draft", m="Mixed (site)", r="Pre-draft")

def pool(df, pos):
    d = df[df.position == pos].sort_values(["class", "pick"]); return d.groupby("class").head(K[pos]).copy()

def within_auc(d, col, y):
    num = den = 0
    for _, g in d.groupby("class"):
        a = g[col].values; yy = g[y].values; pos_, neg = a[yy == 1], a[yy == 0]
        if len(pos_) and len(neg):
            num += ((pos_[:, None] > neg[None, :]).sum() + 0.5 * (pos_[:, None] == neg[None, :]).sum()); den += len(pos_) * len(neg)
    return num / den if den else np.nan

def top3(d, col, y):
    return np.mean([g.sort_values(col, ascending=False, kind="stable").head(3)[y].mean() for _, g in d.groupby("class")])

def stats(d, m, step):
    y = f"y_{step}"; col = f"{m}{STEPS[step]}"; d = d.dropna(subset=[col])
    br = (d[col] - d[y]) ** 2
    if m == "s": d = d.assign(**{col: -d.pick})  # slot ranks by pick within position+class (its odds are monotone in pick)
    return dict(AUC=within_auc(d, col, y), Brier=br.mean(), top3_hit=top3(d, col, y), spearman=spearmanr(d[col], -d.tier).statistic)

rows, boots = [], []
for sname, (df, models) in SETS.items():
    for pos in POS:
        d = pool(df, pos)
        for step, k in STEPS.items(): d[f"y_{step}"] = (d.tier <= k).astype(int)
        for step in STEPS:
            base = {m: stats(d, m, step) for m in models}
            for m in models:
                rows.append(dict(test=sname, position=pos, n=len(d), classes=d["class"].nunique(), hits=int(d[f"y_{step}"].sum()), step=step, model=ML[m], **base[m]))
            cls = d["class"].unique(); groups = {c: d[d["class"] == c] for c in cls}
            dr = {m: {"AUC": [], "Brier": [], "top3_hit": []} for m in models if m != "s"}
            for b in range(500):
                bb = pd.concat([groups[c].assign(**{"class": i}) for i, c in enumerate(rng.choice(cls, len(cls)))])
                s0 = stats(bb, "s", step)
                for m in dr:
                    s1 = stats(bb, m, step)
                    for met in dr[m]: dr[m][met].append(s1[met] - s0[met])
            for m in dr:
                for met, v in dr[m].items():
                    v = np.array(v); boots.append(dict(test=sname, position=pos, step=step, model=ML[m], metric=met,
                        diff=base[m][met] - base["s"][met], lo=np.nanpercentile(v, 2.5), hi=np.nanpercentile(v, 97.5)))
R = pd.DataFrame(rows); R.to_csv(f"{HERE}/cm_top10_by_position.csv", index=False)
BT = pd.DataFrame(boots); BT.to_csv(f"{HERE}/cm_top10_bootstrap.csv", index=False)

# chart: within-pool AUC, any tier, by position, both tests
fig, axes = plt.subplots(1, 2, figsize=(13, 4.3), sharey=True)
COL = {"Draft slot": "#8a8a8a", "Post-draft": "#2f6db5", "Mixed (site)": "#e0703a", "Pre-draft": "#7a5195"}
for ax, sname in zip(axes, SETS):
    sub = R[(R.test == sname) & (R.step == "any")]; ms = [ML[m] for m in SETS[sname][1]]
    for j, m in enumerate(ms):
        v = [sub[(sub.model == m) & (sub.position == p)].AUC.iloc[0] for p in POS]
        ax.bar(np.arange(4) + (j - (len(ms) - 1) / 2) * .2, v, .2, color=COL[m], label=m)
        for i, vv in enumerate(v): ax.text(i + (j - (len(ms) - 1) / 2) * .2, vv + .01, f"{vv:.2f}", ha="center", fontsize=7)
    ax.axhline(.5, color="k", lw=.6, ls=":"); ax.set_ylim(.3, 1); ax.set_xticks(range(4)); ax.set_xticklabels([f"{p}\n({int(sub[sub.position == p].n.iloc[0])} players)" for p in POS])
    ax.set_title(f"{sname}: who hits among each class's first QB5 / RB8 / WR10 / TE5 drafted", fontsize=10); ax.grid(axis="y", alpha=.3)
axes[0].set_ylabel("Ranking accuracy (AUC, 0.5 = coin flip)"); axes[0].legend(fontsize=8, frameon=False, loc="upper left")
fig.suptitle("Any tier (QB24/RB24/WR36/TE18 in years 1-3). Pairs compared only within the same class", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_top10_by_position.png", dpi=140); plt.close(fig)
print("ok")
