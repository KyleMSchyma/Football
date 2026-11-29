"""Archetype research, step 3a (R44): do styles age or survive differently, beyond production?
QB uses the rushing (role) layer (Runner / Mobile / Pocket); RB, WR, TE use the approved style layer.
Outcomes, for each qualifying season 2016-2025: (1) still a qualifying (fantasy-relevant) player next season,
(2) next-season PPG minus this season's PPG (players with 4+ games next season).
Tests: descriptive curves by age (charts); logistic / ridge models baseline vs + style vs + style x age, rolling-origin
holdout (test seasons 2020-2025), paired player bootstrap; in-sample likelihood-ratio test for the style x age terms.
Outputs: tables/as_*.csv, plots/as_*.png"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy import stats
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import log_loss, brier_score_loss
import statsmodels.api as sm
from ar_common import load, BASE
PAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999999",
                     "xtick.color": "#666666", "ytick.color": "#666666", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
LAYER = {"QB": "role_layer", "RB": "style_layer", "WR": "style_layer", "TE": "style_layer"}
ORDER = {"QB": ["Runner", "Mobile", "Pocket"], "RB": ["Receiving", "Power", "Balanced"],
         "WR": ["Deep", "YAC / gadget", "Big red zone", "Short / slot", "Intermediate outside"], "TE": ["Receiver", "Blocker", "Balanced"]}
AGEBIN = {"QB": [21, 25, 28, 31, 34, 45], "RB": [20, 23, 25, 27, 29, 40], "WR": [20, 23, 25, 27, 30, 40], "TE": [20, 24, 26, 28, 31, 40]}
rng = np.random.default_rng(11)
desc, hold, lrt = [], [], []
fig, axs = plt.subplots(2, 4, figsize=(17, 7.6))
for k, pos in enumerate(["QB", "RB", "WR", "TE"]):
    d = load(pos); d = d[d.season <= 2025].copy(); L = LAYER[pos]; labs = ORDER[pos]
    d["age_bin"] = pd.cut(d.age, AGEBIN[pos], right=False)
    d["dppg"] = d.ppg_next - d.ppg
    # ---- descriptive curves
    for j, lab in enumerate(labs):
        g = d[d[L] == lab]
        s = g.groupby("age_bin", observed=False).agg(n=("qual_next", "size"), surv=("qual_next", "mean"))
        gg = g[g.games_next >= 4].groupby("age_bin", observed=False).dppg.agg(["mean", "std", "size"])
        x = [iv.left + (iv.right - iv.left) / 2 for iv in s.index]
        ok = s.n >= 8
        se = np.sqrt(s.surv * (1 - s.surv) / s.n)
        axs[0, k].errorbar(np.array(x)[ok] + (j - 1) * 0.15, s.surv[ok], yerr=1.96 * se[ok], color=PAL[j], marker="o", ms=5, lw=2, capsize=2, label=lab)
        ok2 = gg["size"] >= 8
        axs[1, k].errorbar(np.array(x)[ok2] + (j - 1) * 0.15, gg["mean"][ok2], yerr=(1.96 * gg["std"] / np.sqrt(gg["size"]))[ok2], color=PAL[j], marker="o", ms=5, lw=2, capsize=2, label=lab)
        for iv, r in s.iterrows():
            desc.append(dict(position=pos, group=lab, age_bin=str(iv), n=int(r.n), still_relevant_next=round(r.surv, 3),
                             ppg_change_next=round(gg["mean"].get(iv, np.nan), 2) if iv in gg.index else np.nan))
    axs[0, k].set_title(f"{pos}: still fantasy-relevant next season", loc="left", fontweight="bold", fontsize=9.5)
    axs[0, k].set_ylim(0, 1.05); axs[0, k].legend(fontsize=7.5, frameon=False)
    axs[1, k].axhline(0, color="#191919", lw=1)
    axs[1, k].set_title(f"{pos}: PPG change next season", loc="left", fontweight="bold", fontsize=9.5); axs[1, k].set_xlabel("age")
    # ---- models
    D = pd.get_dummies(d[L], prefix="g", dtype=float)
    ref = f"g_{labs[-1]}"; D = D.drop(columns=[ref]) if ref in D else D.iloc[:, 1:]
    DA = D.mul(d.age - 27, axis=0).add_suffix("_x_age")
    Xs = {"Baseline": d[BASE].assign(age2=(d.age - 27) ** 2),
          "+ style": pd.concat([d[BASE].assign(age2=(d.age - 27) ** 2), D], axis=1),
          "+ style + style x age": pd.concat([d[BASE].assign(age2=(d.age - 27) ** 2), D, DA], axis=1)}
    for outcome in ["qual_next", "dppg"]:
        m = d if outcome == "qual_next" else d[d.games_next >= 4]
        y = m[outcome].values
        preds = {}
        for name, X in Xs.items():
            X = X.loc[m.index]; p = np.full(len(m), np.nan)
            for t in range(2020, 2026):
                tr = (m.season < t).values; te = (m.season == t).values
                if outcome == "qual_next":
                    mod = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=3000)).fit(X[tr], y[tr]); p[te] = mod.predict_proba(X[te])[:, 1]
                else:
                    # predict next PPG level (dppg + ppg) so RMSE is in PPG
                    mod = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 20))).fit(X[tr], y[tr]); p[te] = mod.predict(X[te])
            preds[name] = p
        ev = ~np.isnan(preds["Baseline"]); yy = y[ev]; pid = m.player_id.values[ev]; up = np.unique(pid); idx = {q: np.where(pid == q)[0] for q in up}
        if outcome == "qual_next": loss = lambda p, s=slice(None): np.mean(-(yy[s] * np.log(np.clip(p[s], 1e-6, 1)) + (1 - yy[s]) * np.log(np.clip(1 - p[s], 1e-6, 1))))
        else: loss = lambda p, s=slice(None): np.sqrt(np.mean((p[s] - yy[s]) ** 2))
        bl = preds["Baseline"][ev]
        for name in Xs:
            pp = preds[name][ev]; diffs = []
            for _ in range(800):
                s = np.concatenate([idx[q] for q in rng.choice(up, len(up))]); diffs.append(loss(pp, s) - loss(bl, s))
            hold.append(dict(position=pos, outcome={"qual_next": "still relevant next season (log loss)", "dppg": "next-season PPG change (RMSE, PPG)"}[outcome],
                             model=name, n_test=int(ev.sum()), metric=round(loss(pp), 4), d_vs_base=round(loss(pp) - loss(bl), 4),
                             ci_lo=round(np.percentile(diffs, 2.5), 4), ci_hi=round(np.percentile(diffs, 97.5), 4)))
        # in-sample LR / F test for the style x age block (all seasons)
        Xa = sm.add_constant(Xs["+ style + style x age"].loc[m.index].astype(float)); Xb = sm.add_constant(Xs["+ style"].loc[m.index].astype(float))
        if outcome == "qual_next":
            fa = sm.Logit(y, Xa).fit(disp=0); fb = sm.Logit(y, Xb).fit(disp=0); stat = 2 * (fa.llf - fb.llf); df = DA.shape[1]; p = stats.chi2.sf(stat, df)
            coefs = fa.params[[c for c in Xa.columns if c.endswith("_x_age")]]
        else:
            fa = sm.OLS(y, Xa).fit(); fb = sm.OLS(y, Xb).fit(); stat, p, df = fa.compare_f_test(fb); coefs = fa.params[[c for c in Xa.columns if c.endswith("_x_age")]]
        fs = (sm.Logit(y, Xb).fit(disp=0) if outcome == "qual_next" else sm.OLS(y, Xb).fit())
        lrt.append(dict(position=pos, outcome=outcome, ref_group=labs[-1], style_main_effects=" ; ".join(f"{c[2:]} {fs.params[c]:+.3f} (p={fs.pvalues[c]:.3f})" for c in D.columns),
                        style_x_age_terms=" ; ".join(f"{c[2:]} {v:+.3f}" for c, v in coefs.items()), p_style_x_age=round(float(p), 4)))
fig.suptitle("Raw curves by age (no production controls). Top: share still fantasy-relevant next season. Bottom: next-season PPG minus this season. 95% CI; bins with 8+ seasons",
             x=0.01, ha="left", fontweight="bold", fontsize=10)
fig.tight_layout(); fig.savefig("plots/as_raw_curves_by_style.png", dpi=125); plt.close(fig)
pd.DataFrame(desc).to_csv("tables/as_raw_curves.csv", index=False)
H = pd.DataFrame(hold); H.to_csv("tables/as_holdout.csv", index=False); print(H.to_string())
T = pd.DataFrame(lrt); T.to_csv("tables/as_in_sample_tests.csv", index=False); print(T.to_string())
# holdout chart
fig, axs = plt.subplots(2, 4, figsize=(16, 5.2))
for r, oc in enumerate(H.outcome.unique()):
    for k, pos in enumerate(["QB", "RB", "WR", "TE"]):
        h = H[(H.position == pos) & (H.outcome == oc) & (H.model != "Baseline")].reset_index(drop=True)
        ax = axs[r, k]
        ax.errorbar(h.d_vs_base, range(len(h)), xerr=[h.d_vs_base - h.ci_lo, h.ci_hi - h.d_vs_base], fmt="o", color=PAL[0], ms=7, capsize=3)
        ax.axvline(0, color="#191919", lw=1); ax.set_yticks(range(len(h))); ax.set_yticklabels(h.model, fontsize=8.5); ax.invert_yaxis(); ax.set_ylim(len(h) - 0.5, -0.5)
        ax.set_title(f"{pos}: {oc}", loc="left", fontsize=8.5, fontweight="bold")
fig.suptitle("Holdout (test seasons 2020-2025): change vs production + age baseline; left of 0 = better, 95% bootstrap CI", x=0.01, ha="left", fontweight="bold", fontsize=10)
fig.tight_layout(); fig.savefig("plots/as_holdout.png", dpi=125); plt.close(fig)
