"""Summarize ni_01 (new-input test): scores, class bootstrap of each new input vs its base model, charts."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
POS = [p for p in ["WR", "QB", "RB", "TE"] if os.path.exists(f"{HERE}/ni_{p}_oof.csv")]
LIVE = dict(QB="enet", RB="enet", WR="glm5", TE="ens")
LAB = dict(ni_slope="Share trend (slope over seasons)", ni_jump="Jump into final season", ni_young="Production in first 2 years",
           ni_peak_before="Earlier peak share", ni_u="Target share (final season)", ni_u_best="Best target share",
           ni_u_trend="Target-share trend", ni_e1="Yards per target", ni_e2="Catch rate", ni_e3="PPA per target",
           ni_early_x="Early declare x production", enet_traj="+ trajectory block", enet_usage="+ target-share block",
           enet_early="+ early x production", enet_all="+ all new inputs")
LAB_POS = dict(RB=dict(ni_u="Usage share (final season)", ni_u_best="Best usage share", ni_u_trend="Usage trend",
                       ni_e1="PPA per rush", ni_e2="Receiving usage", enet_usage="+ usage block"),
               QB=dict(ni_u="Usage share (final season)", ni_u_best="Best usage share", ni_u_trend="Usage trend",
                       ni_e1="PPA per pass", ni_e2="PPA per rush", enet_usage="+ usage block"))
def lab(p, m): return LAB_POS.get(p, {}).get(m.replace("glm5_", ""), LAB.get(m.replace("glm5_", ""), m))
rng = np.random.default_rng(2026)
def brier(p, y): return np.mean((p - y) ** 2)
def auc(y, p):
    r = pd.Series(p).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan

rows, boots = [], []
for pos in POS:
    d = pd.read_csv(f"{HERE}/ni_{pos}_oof.csv")
    meth = [c[3:] for c in d.columns if c.startswith("p1_") and c != "p1_null"]
    if pos == "TE":   # live TE model is the ensemble; bring its out-of-fold predictions in (Rolling and LOCO only)
        live = pd.read_csv(f"{ROOT}/PreDraft_Model/pd_TE_oof.csv")[["athlete_id", "class", "scheme", "p1_ens", "p2_ens", "p3_ens"]]
        d = d.merge(live, on=["athlete_id", "class", "scheme"], how="left"); meth.append("ens")
    for sch in ["Rolling", "LOCO", "LOCO14"]:
        s = d[d.scheme == sch].reset_index(drop=True)
        if s.empty: continue
        cls = s["class"].unique(); idx = {c: np.where(s["class"].values == c)[0] for c in cls}
        def mb(m, ii): return np.mean([1 - brier(s[f"p{k}_{m}"].values[ii], s[f"y{k}"].values[ii]) / brier(s[f"p{k}_null"].values[ii], s[f"y{k}"].values[ii]) for k in (1, 2, 3)])
        full = np.arange(len(s))
        for m in meth:
            if s[f"p1_{m}"].isna().any(): continue
            r = dict(position=pos, scheme=sch, method=m, label=lab(pos, m), live=(m == LIVE[pos]))
            for k in (1, 2, 3):
                y = s[f"y{k}"].values; p = s[f"p{k}_{m}"].values
                r[f"BSS{k}"] = 1 - brier(p, y) / brier(s[f"p{k}_null"].values, y); r[f"AUC{k}"] = auc(y, p)
            r["BSS_mean"] = np.mean([r["BSS1"], r["BSS2"], r["BSS3"]]); r["AUC_mean"] = np.mean([r["AUC1"], r["AUC2"], r["AUC3"]])
            rows.append(r)
        draws = [np.concatenate([idx[c] for c in rng.choice(cls, len(cls))]) for _ in range(1000)]
        cache = {}
        def bv(m):
            if m not in cache: cache[m] = np.array([mb(m, ii) for ii in draws])
            return cache[m]
        for m in meth:
            if m in ("glm5", "enet", "ens") or s[f"p1_{m}"].isna().any(): continue
            base = "glm5" if m.startswith("glm5_") else "enet"
            v = bv(m) - bv(base)
            boots.append(dict(position=pos, scheme=sch, method=m, label=lab(pos, m), base=base, diff=mb(m, full) - mb(base, full),
                              lo=np.percentile(v, 2.5), hi=np.percentile(v, 97.5), share_better=(v > 0).mean()))
R = pd.DataFrame(rows); R.to_csv(f"{HERE}/ni_scores.csv", index=False)
B = pd.DataFrame(boots); B.to_csv(f"{HERE}/ni_bootstrap_vs_base.csv", index=False)
pd.set_option("display.width", 200)
print(R[R.scheme == "Rolling"].pivot(index="method", columns="position", values="BSS_mean").round(3))
print(B.round(4).to_string(index=False))

# --- chart 1: WR, each new input's change in Brier skill vs its base model, 3 test schemes ---------------------------
def gain_chart(pos, fn):
    b = B[B.position == pos]; order = [m for m in dict.fromkeys(b.method)]
    fig, axs = plt.subplots(1, 3, figsize=(15, 0.42 * len(order) + 2), sharey=True)
    for ax, sch, ttl in zip(axs, ["Rolling", "LOCO", "LOCO14"], ["Strict rolling 2016-23 (main test)", "Leave one class out 2010-23", "LOCO, 2014-23 classes only"]):
        t = b[b.scheme == sch].set_index("method").reindex(order); yy = np.arange(len(order))[::-1]
        col = ["#009E73" if lo > 0 else ("#D55E00" if hi < 0 else "#7f7f7f") for lo, hi in zip(t.lo, t.hi)]
        ax.errorbar(t["diff"], yy, xerr=[t["diff"] - t.lo, t.hi - t["diff"]], fmt="none", ecolor=col, elinewidth=2)
        ax.scatter(t["diff"], yy, c=col, zorder=3); ax.axvline(0, color="k", lw=0.8)
        ax.set_title(ttl, fontsize=10); ax.set_xlabel("change in Brier skill vs base (right = better)")
        ax.axhline(len(order) - sum(m.startswith("glm5_") for m in order) - 0.5, color="#bbb", lw=0.6, ls="--")
    axs[0].set_yticks(np.arange(len(order))[::-1]); axs[0].set_yticklabels([("GLM5 + " if m.startswith("glm5_") else "Elastic net ") + lab(pos, m) for m in order], fontsize=9)
    fig.suptitle(f"{pos}: does a new input improve the held-out score? (95% class-bootstrap CI; green = clearly better, red = clearly worse)", fontsize=11)
    fig.tight_layout(); fig.savefig(f"{HERE}/{fn}", dpi=130); plt.close(fig)
for pos in POS: gain_chart(pos, f"plot_{pos}_gain.png")

# --- chart 2: blocks across positions ---------------------------------------------------------------------------------
blocks = ["enet_traj", "enet_usage", "enet_early", "enet_all"]
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
for ax, sch in zip(axs, ["Rolling", "LOCO14"]):
    for i, pos in enumerate(POS):
        t = B[(B.position == pos) & (B.scheme == sch)].set_index("method").reindex(blocks)
        x = np.arange(len(blocks)) + (i - 1.5) * 0.18
        ax.errorbar(x, t["diff"], yerr=[t["diff"] - t.lo, t.hi - t["diff"]], fmt="o", label=pos, capsize=2)
    ax.axhline(0, color="k", lw=0.8); ax.set_xticks(range(len(blocks))); ax.set_xticklabels([LAB[b] for b in blocks], rotation=15, fontsize=9)
    ax.set_title({"Rolling": "Strict rolling 2016-23", "LOCO14": "Leave one class out, 2014-23 classes"}[sch], fontsize=10)
axs[0].set_ylabel("change in Brier skill vs live elastic net"); axs[0].legend()
fig.suptitle("New input blocks added to the elastic net, all positions (95% CI)"); fig.tight_layout(); fig.savefig(f"{HERE}/plot_blocks_all_positions.png", dpi=130); plt.close(fig)

# --- chart 3 and 4: WR coverage and univariate signal; chart 5: early declare -------------------------------------------
F = {p: pd.read_csv(f"{HERE}/ni_{p}_features.csv") for p in POS}; C = {p: pd.read_csv(f"{HERE}/ni_{p}_coverage.csv") for p in POS}
c = C["WR"]; fig, ax = plt.subplots(figsize=(8, 3.6))
for v, l in [("ni_u", "target share"), ("ni_e1", "yards per target"), ("ni_slope", "share trend"), ("ni_young", "first-2-year production")]:
    ax.plot(c["class"], c[v] * 100, marker="o", label=l)
ax.set_ylabel("% of WR pool with a value"); ax.set_xlabel("draft class"); ax.legend(fontsize=8); ax.set_title("WR: how much of the pool each new input covers (target share starts with the 2014 class)")
fig.tight_layout(); fig.savefig(f"{HERE}/plot_WR_coverage.png", dpi=130); plt.close(fig)

w = F["WR"]; NEW = [c for c in w.columns if c.startswith("ni_")]; sig = []
fig, axs = plt.subplots(3, 4, figsize=(15, 9)); axs = axs.ravel()
for ax, v in zip(axs, NEW):
    t = w[w[v].notna()].copy(); t["q"] = pd.qcut(t[v].rank(method="first"), 5, labels=False) + 1
    hr = t.groupby("q").agg(rate=("y3", "mean"), n=("y3", "size"))
    ax.bar(hr.index, hr.rate * 100, color="#56B4E9"); ax.set_title(lab("WR", v), fontsize=9); ax.set_xticks(range(1, 6))
    ax.set_xlabel("quintile (1 = lowest)", fontsize=8); ax.set_ylabel("% WR36 hit", fontsize=8)
    sig.append(dict(input=v, label=lab("WR", v), n=len(t), auc_any_tier=auc(t.y3.values, t[v].values),
                    spearman_with_dominator=t[v].rank().corr(t["p_dominator"].rank()), hit_rate_top_quintile=hr.rate.iloc[-1], hit_rate_bottom_quintile=hr.rate.iloc[0]))
for ax in axs[len(NEW):]: ax.axis("off")
fig.suptitle("WR: any-tier (WR36) hit rate by quintile of each new input, players with a value, 2010-23 classes (signal on its own)")
fig.tight_layout(); fig.savefig(f"{HERE}/plot_WR_signal.png", dpi=130); plt.close(fig)
S = pd.DataFrame(sig); S.to_csv(f"{HERE}/ni_WR_univariate.csv", index=False); print(S.round(3).to_string(index=False))

ms = dict(QB="p_aya", RB="p_scrim_share", WR="p_dominator", TE="p_dominator"); er = []
fig, axs = plt.subplots(1, len(POS), figsize=(4 * len(POS), 3.8))
for ax, pos in zip(np.atleast_1d(axs), POS):
    t = F[pos].copy(); t["prod"] = pd.qcut(t[ms[pos]].rank(method="first"), 3, labels=["low", "mid", "high"])
    g = t.groupby(["prod", "early"], observed=True).agg(rate=("y3", "mean"), n=("y3", "size")).reset_index()
    for e, off, colr in [(0, -0.2, "#E69F00"), (1, 0.2, "#0072B2")]:
        gg = g[g.early == e]; ax.bar(np.arange(3) + off, gg.rate * 100, 0.4, color=colr, label="early (<=3 yrs from HS)" if e else "4+ years")
    ax.set_xticks(range(3)); ax.set_xticklabels(["low", "mid", "high"]); ax.set_xlabel(f"{ms[pos]} tercile"); ax.set_title(pos)
    g["position"] = pos; er.append(g)
np.atleast_1d(axs)[0].set_ylabel("% any-tier hit"); np.atleast_1d(axs)[0].legend(fontsize=8)
fig.suptitle("Early declares vs 4+ year players, by production (any-tier hit rate, 2010-23 pool)"); fig.tight_layout()
fig.savefig(f"{HERE}/plot_early_declare.png", dpi=130); plt.close(fig)
pd.concat(er).to_csv(f"{HERE}/ni_early_declare.csv", index=False); print(pd.concat(er).round(3).to_string(index=False))

# --- WR: any-tier hits caught by each class's top 12 (strict rolling) ---------------------------------------------------
s = pd.read_csv(f"{HERE}/ni_WR_oof.csv"); s = s[s.scheme == "Rolling"]; tk = []
for m in ["glm5", "enet"] + [c[3:] for c in s.columns if c.startswith("p3_glm5_") or c.startswith("p3_enet_")]:
    caught = sum(g.nlargest(12, f"p3_{m}").y3.sum() for _, g in s.groupby("class"))
    tk.append(dict(method=m, label=lab("WR", m), wr36_hits_in_top12=caught, wr36_hits_total=int(s.y3.sum())))
T = pd.DataFrame(tk); T.to_csv(f"{HERE}/ni_WR_top12_caught.csv", index=False); print(T.to_string(index=False))
