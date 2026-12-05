"""WR breakout research, step 2 charts (run after wb_05_models.py) -> plots/wb_11..wb_15"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
BLUE, ORANGE, GRAY, TXT, TXT2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
CAT = ["#9c9c9c", "#257de0", "#00b894", "#6a4ce2", "#f2a600", "#ee7fac"]
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "xtick.color": TXT2, "ytick.color": TXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#eeeeee", "figure.dpi": 110})
MODELS = ["Baseline", "GLM", "Elastic net", "Hier. Bayes", "Random forest", "XGBoost"]
S = pd.read_csv("out/wb_model_scores.csv"); B = pd.read_csv("out/wb_model_vs_base.csv")
TG = ["Breakout", "Decline", "Breakout (two-season)", "Decline (two-season)"]

# 11. AUC and top-10% lift per model, four targets, with bootstrap 95% range of the gain over baseline
f, axs = plt.subplots(2, 4, figsize=(16, 7.5), sharey="row")
for j, t in enumerate(TG):
    s = S[S.target == t].set_index("model").loc[MODELS]; b = B[B.target == t].set_index("model")
    for i, (met, dk, lab) in enumerate([("AUC", "dAUC", "AUC (0.5 = coin flip)"), ("top10_lift", "dLift", "Top-10% lift (x base rate)")]):
        ax = axs[i, j]; base = s.loc["Baseline", met]
        err = [[0] + [s.loc[m, met] - (base + b.loc[m, dk + "_lo"]) for m in MODELS[1:]],
               [0] + [(base + b.loc[m, dk + "_hi"]) - s.loc[m, met] for m in MODELS[1:]]]
        err = np.clip(np.array(err), 0, None)
        ax.bar(range(6), s[met], color=CAT, yerr=err, capsize=3, ecolor=TXT2, width=.7)
        ax.axhline(base, color=TXT, lw=1, ls="--")
        for k, v in enumerate(s[met]): ax.text(k, v + .01 if met == "AUC" else v + .05, f"{v:.2f}", ha="center", fontsize=8, color=TXT)
        if met == "AUC": ax.set_ylim(.45, .8)
        ax.set_xticks(range(6)); ax.set_xticklabels(MODELS, rotation=40, ha="right", fontsize=8)
        if j == 0: ax.set_ylabel(lab)
        if i == 0: ax.set_title(t, loc="left", fontsize=10)
f.suptitle("11. Out-of-sample scores, test seasons 2016-2025 (dashed = baseline; whiskers = 95% range of the gain over baseline)", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_11_model_scores.png"); plt.close(f)

# 12. AUC by test season (breakouts and declines)
A = pd.read_csv("out/wb_season_auc.csv")
f, axs = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
for ax, t in zip(axs, TG[:2]):
    a = A[A.target == t]
    for m, c in zip(MODELS, CAT):
        ax.plot(a.season + 1, a[m], marker="o", ms=5, lw=2.2 if m in ("Baseline", "Elastic net", "Random forest") else 1.2,
                color=c, label=m, alpha=1 if m in ("Baseline", "Elastic net", "Random forest") else .55)
    ax.axhline(.5, color=TXT2, lw=1, ls=":"); ax.set_title(t, loc="left"); ax.set_xlabel("Outcome season")
axs[0].set_ylabel("AUC that season"); axs[1].legend(frameon=False, fontsize=8, ncol=2, loc="lower right")
f.suptitle("12. Season by season: small samples (6-18 events a year) make single years noisy", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_12_auc_by_season.png"); plt.close(f)

# 13. one signal at a time on top of the baseline
O = pd.read_csv("out/wb_single_signal.csv")
LAB = {"tgt_share": "Target share", "air_share": "Air yards share", "rz_share": "Red-zone target share", "ez_tgt_pg": "End-zone targets / game",
       "adot": "aDOT", "ypt": "Yards per target", "catch_oe": "Catch rate over exp.", "yac_oe": "YAC over exp.", "td_oe": "TDs over exp.",
       "tgt_share_trend": "Target share trend (2nd - 1st half)", "wk_cv": "Weekly volatility", "vacated_share": "Vacated targets, next team",
       "leader_left": "Target leader left", "qb_change": "Week-1 QB changed", "hc_change": "Head coach changed", "team_change": "Changed teams",
       "early_wr_drafted": "Team drafted Rd 1-2 WR", "team_tgt_pg": "Team targets / game", "log_tgt": "Targets (season total, log)",
       "g_t": "Games played in season t", "exp_next": "Years in league", "lp": "Draft pick (log)"}
f, axs = plt.subplots(1, 2, figsize=(14, 7.5), sharey=True)
order = O[O.target == "Breakout"].sort_values("dAUC").signal.tolist()
for ax, t, col in zip(axs, ["Breakout", "Decline"], [BLUE, ORANGE]):
    o = O[O.target == t].set_index("signal").loc[order]; y = np.arange(len(o))
    sig = (o.dAUC_lo > 0)
    ax.errorbar(o.dAUC, y, xerr=[o.dAUC - o.dAUC_lo, o.dAUC_hi - o.dAUC], fmt="none", ecolor="#cccccc", lw=2)
    ax.scatter(o.dAUC, y, s=55, color=np.where(sig, col, GRAY), zorder=3, edgecolor="white")
    for yy, (d, orr) in enumerate(zip(o.dAUC, o.odds_ratio_per_sd_full)):
        ax.text(o.dAUC_hi.iloc[yy] + .004, yy, f"OR {orr:.2f}", va="center", fontsize=7.5, color=TXT2)
    ax.axvline(0, color=TXT, lw=1); ax.set_title(f"{t}: AUC gain over baseline", loc="left"); ax.set_xlabel("Change in out-of-sample AUC (95% range)")
axs[0].set_yticks(range(len(order))); axs[0].set_yticklabels([LAB[c] for c in order], fontsize=9)
f.suptitle("13. One signal at a time added to age + credible PPG (coloured = range above zero; OR = odds ratio per 1 SD, all seasons)", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_13_single_signal.png"); plt.close(f)

# 14. calibration of the breakout elastic net vs baseline (out of sample)
P = pd.read_csv("out/wb_oof_preds.csv")
f, axs = plt.subplots(1, 2, figsize=(12, 4.8))
for ax, t, mm in zip(axs, ["Breakout", "Decline"], ["Elastic net", "Random forest"]):
    p = P[P.target == t]
    for m, c in [("Baseline", GRAY), (mm, BLUE if t == "Breakout" else ORANGE)]:
        q = pd.qcut(p[m].rank(method="first"), 10, labels=False)
        g = p.groupby(q).agg(pred=(m, "mean"), act=("y", "mean"))
        ax.plot(g.pred * 100, g.act * 100, "o-", color=c, lw=2, ms=7, label=m)
    ax.plot([0, 25], [0, 25], color=TXT2, ls="--", lw=1); ax.set_xlim(0, 25); ax.set_ylim(0, 25)
    ax.set_xlabel("Predicted chance (%), tenths of the test rows"); ax.set_ylabel("Actual rate (%)"); ax.set_title(t, loc="left"); ax.legend(frameon=False)
f.suptitle("14. Calibration out of sample: the signal models spread players out; the baseline barely does", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_14_calibration.png"); plt.close(f)

# 15. elastic net: share of the 10 yearly fits that kept each signal
K = pd.read_csv("out/wb_enet_kept.csv"); K = K[K.target.isin(TG[:2])]
M = K.pivot(index="signal", columns="target", values="share_of_folds_kept").loc[[c for c in order[::-1] if c in K.signal.values] + ["cppg", "age_next", "age2"]]
f, ax = plt.subplots(figsize=(6, 9))
im = ax.imshow(M.values, cmap="Blues", vmin=0, vmax=1, aspect="auto"); ax.grid(False)
ax.set_yticks(range(len(M))); ax.set_yticklabels([LAB.get(c, {"cppg": "Credible PPG", "age_next": "Age", "age2": "Age squared"}.get(c, c)) for c in M.index], fontsize=9)
ax.set_xticks(range(2)); ax.set_xticklabels(M.columns)
for i in range(len(M)):
    for j in range(2): ax.text(j, i, f"{M.iat[i, j]:.0%}", ha="center", va="center", fontsize=8, color="white" if M.iat[i, j] > .6 else TXT)
ax.set_title("15. Elastic net: share of the 10 yearly\nfits that kept each signal", loc="left")
f.tight_layout(); f.savefig("plots/wb_15_enet_kept.png"); plt.close(f)
print("ok")
