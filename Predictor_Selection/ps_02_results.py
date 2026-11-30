"""Summarize ps_01 (predictor selection test): scores, class-bootstrap vs the live model, inputs kept, charts."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
POS = ["QB", "RB", "WR", "TE"]; LIVE = dict(QB="enet", RB="enet", WR="glm5", TE="ens")
METHODS = ["glm5", "enet", "lasso_min", "lasso_1se", "relaxed", "fwd_aic", "fwd_bic", "tx_lasso", "tx_bic"]
ML = dict(glm5="5-input GLM (live WR)", enet="Elastic net (live QB/RB)", ens="Ensemble (live TE)", lasso_min="Lasso (best CV)",
          lasso_1se="Lasso (1-SE, stricter)", relaxed="Relaxed lasso -> GLM", fwd_aic="Forward stepwise AIC",
          fwd_bic="Forward stepwise BIC", tx_lasso="Lasso + transforms", tx_bic="Stepwise BIC + transforms")
rng = np.random.default_rng(2026)
def brier(p, y): return np.mean((p - y) ** 2)
def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
def auc(y, p):
    r = pd.Series(p).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan

rows, boots, allsel = [], [], []
for pos in POS:
    d = pd.read_csv(f"{HERE}/ps_{pos}_oof.csv")
    live = pd.read_csv(f"{ROOT}/PreDraft_Model/pd_{pos}_oof.csv")[["athlete_id", "class", "scheme"] + [f"p{k}_ens" for k in (1, 2, 3)] + [f"p{k}_glm" for k in (1, 2, 3)] + [f"p{k}_enet" for k in (1, 2, 3)]]
    live = live.rename(columns={f"p{k}_{m}": f"live{k}_{m}" for k in (1, 2, 3) for m in ("ens", "glm", "enet")})
    d = d.merge(live, on=["athlete_id", "class", "scheme"], how="left")
    for k in (1, 2, 3): d[f"p{k}_ens"] = d[f"live{k}_ens"]
    ms = METHODS + ["ens"]
    for sch in ("Rolling", "LOCO"):
        s = d[d.scheme == sch]
        for m in ms:
            r = dict(position=pos, scheme=sch, method=m, live=(m == LIVE[pos]))
            bss = []
            for k in (1, 2, 3):
                y = s[f"y{k}"].values; p = s[f"p{k}_{m}"].values; pn = s[f"p{k}_null"].values
                b = 1 - brier(p, y) / brier(pn, y); bss.append(b)
                r[f"BSS{k}"] = b; r[f"AUC{k}"] = auc(y, p); r[f"LL{k}"] = ll(p, y)
            r["BSS_mean"] = np.mean(bss); r["AUC_mean"] = np.nanmean([r["AUC1"], r["AUC2"], r["AUC3"]])
            rows.append(r)
        # class bootstrap: method minus live, mean BSS
        cls = s["class"].unique(); idx = {c: np.where(s["class"].values == c)[0] for c in cls}
        Y = {k: s[f"y{k}"].values for k in (1, 2, 3)}; PN = {k: s[f"p{k}_null"].values for k in (1, 2, 3)}
        def mb(m, ii): return np.mean([1 - brier(s[f"p{k}_{m}"].values[ii], Y[k][ii]) / brier(PN[k][ii], Y[k][ii]) for k in (1, 2, 3)])
        draws = [np.concatenate([idx[c] for c in rng.choice(cls, len(cls))]) for _ in range(1000)]
        lv = np.array([mb(LIVE[pos], ii) for ii in draws]); full = np.arange(len(s))
        for m in ms:
            if m == LIVE[pos]: continue
            v = np.array([mb(m, ii) for ii in draws]) - lv
            boots.append(dict(position=pos, scheme=sch, method=m, live_method=LIVE[pos], diff=mb(m, full) - mb(LIVE[pos], full),
                              lo=np.percentile(v, 2.5), hi=np.percentile(v, 97.5), share_better=(v > 0).mean()))
    sel = pd.read_csv(f"{HERE}/ps_{pos}_selected.csv"); sel["position"] = pos; allsel.append(sel)

R = pd.DataFrame(rows); R.to_csv(f"{HERE}/ps_scores.csv", index=False)
BT = pd.DataFrame(boots); BT.to_csv(f"{HERE}/ps_bootstrap_vs_live.csv", index=False)
S = pd.concat(allsel); S.to_csv(f"{HERE}/ps_selected_all.csv", index=False)

# inputs kept: count per fold/target, and pick frequency (rolling folds x 3 targets)
cnt = S[S.scheme == "Rolling"].groupby(["position", "method", "fold", "target"]).input.apply(lambda x: x.notna().sum()).reset_index(name="n_inputs")
NI = cnt.groupby(["position", "method"]).n_inputs.agg(["mean", "min", "max"]).reset_index(); NI.to_csv(f"{HERE}/ps_n_inputs.csv", index=False)
roll = S[(S.scheme == "Rolling") & S.input.notna()]
nfold = S[S.scheme == "Rolling"].groupby(["position", "method"]).apply(lambda g: g[["fold", "target"]].drop_duplicates().shape[0]).rename("nft")
F = roll.groupby(["position", "method", "input"]).size().rename("picked").reset_index().merge(nfold.reset_index(), on=["position", "method"])
F["share"] = F.picked / F.nft; F.sort_values(["position", "method", "share"], ascending=[True, True, False]).to_csv(f"{HERE}/ps_pick_frequency.csv", index=False)

# ---------------- charts ----------------
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
order = ["glm5", "enet", "ens", "lasso_min", "lasso_1se", "relaxed", "fwd_aic", "fwd_bic", "tx_lasso", "tx_bic"]
fig, axes = plt.subplots(1, 4, figsize=(17, 5), sharey=False)
for ax, pos in zip(axes, POS):
    sub = R[(R.position == pos) & (R.scheme == "Rolling")].set_index("method").loc[order]
    cols = ["#e0703a" if m == LIVE[pos] else ("#2f6db5" if m in ("glm5", "enet", "ens") else "#7a9cc6") for m in order]
    ax.barh(range(len(order)), sub.BSS_mean.values, color=cols)
    for i, v in enumerate(sub.BSS_mean.values): ax.text(v + (0.002 if v >= 0 else -0.002), i, f"{v:.3f}", va="center", ha="left" if v >= 0 else "right", fontsize=7)
    ax.set_yticks(range(len(order))); ax.set_yticklabels([ML[m] for m in order] if pos == "QB" else [""] * len(order))
    ax.axvline(0, color="k", lw=.6); ax.invert_yaxis(); ax.set_title(f"{pos} (orange = live model)"); ax.set_xlabel("Brier skill vs base rate (higher = better)")
fig.suptitle("Pre-draft predictor selection, strict rolling test 2016-2023 (mean of the 3 tier targets). Selection done inside each training fold", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_scores.png", dpi=140); plt.close(fig)

fig, axes = plt.subplots(1, 4, figsize=(17, 4.2))
for ax, pos in zip(axes, POS):
    for m in METHODS:
        x = NI[(NI.position == pos) & (NI.method == m)]["mean"].iloc[0]
        y = R[(R.position == pos) & (R.scheme == "Rolling") & (R.method == m)].BSS_mean.iloc[0]
        ax.scatter(x, y, s=45, color="#e0703a" if m == LIVE[pos] else "#2f6db5"); ax.annotate(m, (x, y), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set_xlabel("average inputs kept"); ax.set_title(pos); ax.grid(alpha=.3)
axes[0].set_ylabel("rolling Brier skill")
fig.suptitle("More inputs is not better: inputs kept vs held-out skill", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_inputs_vs_skill.png", dpi=140); plt.close(fig)

fig, axes = plt.subplots(1, 4, figsize=(18, 7))
for ax, pos in zip(axes, POS):
    sub = F[(F.position == pos) & F.method.isin(["lasso_1se", "fwd_bic", "fwd_aic", "tx_bic"])]
    top = sub.groupby("input").share.max().sort_values(ascending=False).head(18).index
    M = sub.pivot_table(index="input", columns="method", values="share", fill_value=0).reindex(index=top, columns=["fwd_bic", "fwd_aic", "lasso_1se", "tx_bic"]).fillna(0)
    ax.imshow(M.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for (i, j), v in np.ndenumerate(M.values): ax.text(j, i, f"{v:.0%}" if v else "", ha="center", va="center", fontsize=7, color="white" if v > .6 else "black")
    ax.set_xticks(range(4)); ax.set_xticklabels(["step BIC", "step AIC", "lasso 1SE", "BIC+tx"], fontsize=8); ax.set_yticks(range(len(top))); ax.set_yticklabels(top, fontsize=8)
    ax.set_title(f"{pos}: how often each input was kept\n(8 rolling folds x 3 targets)", fontsize=9)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_pick_frequency.png", dpi=140); plt.close(fig)
print(R[R.scheme == "Rolling"].pivot(index="method", columns="position", values="BSS_mean").round(4))
print(R[R.scheme == "LOCO"].pivot(index="method", columns="position", values="BSS_mean").round(4))
print(BT.round(4).to_string()); print(NI.round(1).to_string())
