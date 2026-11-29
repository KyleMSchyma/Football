"""Archetype research, step 3b (R45): do top producers regress to the mean less than a straight line assumes?
Lead from step 2 Part C: the linear production baseline under-predicted alpha WRs and every-down TEs next season.
Tests (qualifying seasons, target = next-season PPR PPG, next season 4+ games, rolling origin test seasons 2020-2025):
 baseline (linear in this-season PPG) vs + PPG^2 vs spline in PPG vs + position-rank tier (top 12 / 13-24 / rest)
 vs credibility that grows with PPG (PPG x games interaction). Calibration by PPG decile; residual for the top 12.
Outputs: tables/tr_*.csv, plots/tr_*.png"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.linear_model import RidgeCV
from sklearn.preprocessing import StandardScaler, SplineTransformer
from sklearn.pipeline import make_pipeline
from ar_common import load, BASE
PAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999999",
                     "xtick.color": "#666666", "ytick.color": "#666666", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
rng = np.random.default_rng(5)
rows, top_rows, cal = [], [], []
for pos in ["QB", "RB", "WR", "TE"]:
    d = load(pos); m = d[(d.season <= 2025) & (d.games_next >= 4) & d.ppg_next.notna()].copy().reset_index(drop=True)
    # position rank by PPG within season among qualifying players (all qualifying, not only those with next season)
    allq = d[d.season <= 2025][["player_id", "season", "ppg"]].copy()
    allq["pos_rank"] = allq.groupby("season").ppg.rank(ascending=False, method="first")
    m = m.merge(allq[["player_id", "season", "pos_rank"]], on=["player_id", "season"], how="left")
    top = 12 if pos in ("QB", "TE") else (24 if pos == "RB" else 36)
    m["tier_top"] = (m.pos_rank <= top / 2).astype(float); m["tier_mid"] = ((m.pos_rank > top / 2) & (m.pos_rank <= top)).astype(float)
    def spline_cols(train_ppg, all_ppg):
        st = SplineTransformer(n_knots=4, degree=3, include_bias=False).fit(train_ppg.reshape(-1, 1))
        return st.transform(all_ppg.reshape(-1, 1))
    sets = ["Baseline (linear in PPG)", "+ PPG squared", "+ spline in PPG", "+ position-rank tier", "+ PPG x games (credibility)"]
    preds = {s: np.full(len(m), np.nan) for s in sets}
    for t in range(2020, 2026):
        tr = (m.season < t).values; te = (m.season == t).values
        B = m[BASE].values
        X = {"Baseline (linear in PPG)": B,
             "+ PPG squared": np.column_stack([B, m.ppg ** 2]),
             "+ spline in PPG": np.column_stack([B, spline_cols(m.ppg.values[tr], m.ppg.values)]),
             "+ position-rank tier": np.column_stack([B, m.tier_top, m.tier_mid]),
             "+ PPG x games (credibility)": np.column_stack([B, m.ppg * m.games, m.ppg_prev * m.games_prev])}
        for s in sets:
            mod = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 20))).fit(X[s][tr], m.ppg_next[tr])
            preds[s][te] = mod.predict(X[s][te])
    ev = ~np.isnan(preds[sets[0]]); y = m.ppg_next.values[ev]; mm = m[ev].reset_index(drop=True)
    pid = mm.player_id.values; up = np.unique(pid); idx = {q: np.where(pid == q)[0] for q in up}
    base = preds[sets[0]][ev]; topmask = (mm.pos_rank <= top).values
    for s in sets:
        p = preds[s][ev]; e = (p - y) ** 2; eb = (base - y) ** 2; diffs = []
        for _ in range(1000):
            b = np.concatenate([idx[q] for q in rng.choice(up, len(up))]); diffs.append(np.sqrt(e[b].mean()) - np.sqrt(eb[b].mean()))
        rows.append(dict(position=pos, model=s, n_test=len(y), rmse=round(np.sqrt(e.mean()), 3), d_rmse=round(np.sqrt(e.mean()) - np.sqrt(eb.mean()), 4),
                         ci_lo=round(np.percentile(diffs, 2.5), 4), ci_hi=round(np.percentile(diffs, 97.5), 4),
                         top_group=f"top {top}", top_n=int(topmask.sum()), top_mean_miss=round((y - p)[topmask].mean(), 3),
                         top_rmse=round(np.sqrt(e[topmask].mean()), 3), rest_mean_miss=round((y - p)[~topmask].mean(), 3)))
    # calibration by decile of this-season PPG
    mm["dec"] = pd.qcut(mm.ppg, 8, labels=False, duplicates="drop")
    for s in [sets[0], "+ spline in PPG"]:
        mm["p"] = preds[s][ev]
        g = mm.groupby("dec").agg(ppg=("ppg", "mean"), actual=("ppg_next", "mean"), pred=("p", "mean"), n=("p", "size"),
                                  sd=("ppg_next", "std")).reset_index()
        g["model"] = s; g["position"] = pos; cal.append(g)
R = pd.DataFrame(rows); R.to_csv("tables/tr_holdout.csv", index=False); print(R.to_string())
C = pd.concat(cal); C.to_csv("tables/tr_calibration_by_ppg_band.csv", index=False)
fig, axs = plt.subplots(1, 4, figsize=(17, 4.3))
for ax, pos in zip(axs, ["QB", "RB", "WR", "TE"]):
    c = C[C.position == pos]; b = c[c.model.str.startswith("Baseline")]; s = c[c.model == "+ spline in PPG"]
    ax.errorbar(b.ppg, b.actual, yerr=1.96 * b.sd / np.sqrt(b.n), fmt="o", color="#191919", ms=6, capsize=2, label="actual next-season PPG")
    ax.plot(b.ppg, b.pred, color=PAL[0], lw=2, marker="s", ms=5, label="linear baseline prediction")
    ax.plot(s.ppg, s.pred, color=PAL[1], lw=2, marker="^", ms=5, label="spline prediction")
    lo, hi = c.ppg.min(), c.ppg.max(); ax.plot([lo, hi], [lo, hi], color="#bbbbbb", lw=1, ls="--", label="no regression (next = this)")
    ax.set_title(pos, loc="left", fontweight="bold"); ax.set_xlabel("this-season PPG (8 equal-count bands)")
axs[0].set_ylabel("next-season PPG"); axs[0].legend(fontsize=7.5, frameon=False)
fig.suptitle("Holdout calibration (test seasons 2020-2025): does the straight line under-predict the best producers?", x=0.01, ha="left", fontweight="bold", fontsize=10)
fig.tight_layout(); fig.savefig("plots/tr_calibration.png", dpi=130); plt.close(fig)
fig, axs = plt.subplots(1, 4, figsize=(17, 3.6), sharey=True)
mods = [s for s in R.model.unique() if not s.startswith("Baseline")]
for ax, pos in zip(axs, ["QB", "RB", "WR", "TE"]):
    r = R[(R.position == pos) & R.model.isin(mods)].set_index("model").reindex(mods)
    ax.errorbar(r.d_rmse, range(len(mods)), xerr=[r.d_rmse - r.ci_lo, r.ci_hi - r.d_rmse], fmt="o", color=PAL[0], ms=7, capsize=3)
    ax.axvline(0, color="#191919", lw=1); ax.set_yticks(range(len(mods))); ax.set_yticklabels(mods); ax.invert_yaxis()
    b = R[(R.position == pos) & R.model.str.startswith("Baseline")].iloc[0]
    ax.set_title(f"{pos} (baseline RMSE {b.rmse:.2f}; {b.top_group} miss {b.top_mean_miss:+.2f})", loc="left", fontsize=9, fontweight="bold")
fig.supxlabel("change in holdout RMSE vs linear baseline (PPG; left of 0 = better), 95% bootstrap CI", fontsize=9)
fig.tight_layout(); fig.savefig("plots/tr_holdout.png", dpi=130); plt.close(fig)
