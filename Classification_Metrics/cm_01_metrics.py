"""
How do the rookie prospect models score on classification metrics?
(Kyle 2026-11-30, research only: accuracy, precision, sensitivity/recall, specificity, F1.)

All predictions are honest out-of-sample: for draft class Y every model was trained only on classes <= Y - 3
(strict rolling origin, test classes 2016-2023).
  pre   = pre-draft model, chosen model per position (QB/RB enet, WR 5-input logistic, TE ensemble),
          PreDraft_Model/pd_<POS>_oof.csv, scheme "Rolling". Its pool is EVERY draft-eligible college player.
  slot  = draft-slot-only baseline (ordinal logit on log(pick))       } PostDraft_Model/exp_top_n_vs_slot/
  post  = live post-draft model (elastic net, log pick unpenalized)    } tn_rolling_player_odds.csv
  mixed = post + faller bump refit each year (site default "Adjusted") } (drafted players, 635)
Outcomes (NFL years 1-3, best season): top tier QB8/RB8/WR12/TE6, top two QB16/RB16/WR24/TE12,
any tier ("hit") QB24/RB24/WR36/TE18.

Turning odds into yes/no calls (a threshold is needed for every metric Kyle listed):
  T50     flag when P >= 50%                       (the textbook default)
  EXPECT  within each class x position, flag the k highest-odds players where k = round(sum of the model's own
          odds) -- "flag as many as the model itself expects to hit". Uses no outcomes, so it stays honest.
  4-tier  pick the most likely of the four tiers (argmax), for the multi-class confusion matrix.
Baselines: "always miss" (predict no hit for everyone) and the slot model.
Uncertainty: 2,000-draw bootstrap over draft classes.
Run: python3 cm_01_metrics.py  (numpy, pandas, matplotlib). Writes CSVs + PNGs here.
"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
rng = np.random.default_rng(2026)
POS = ["QB", "RB", "WR", "TE"]; CHOSEN = dict(QB="enet", RB="enet", WR="glm", TE="ens")
STEPS = {"top": 1, "top2": 2, "any": 3}
STEP_LABEL = {"top": "Top tier (QB8/RB8/WR12/TE6)", "top2": "Top two tiers (16/16/24/12)", "any": "Any tier = 'hit' (24/24/36/18)"}
MODELS = ["pre", "slot", "post", "mixed"]
MLABEL = dict(pre="Pre-draft", slot="Draft slot only", post="Post-draft", mixed="Mixed (site default)", miss="Always 'miss'")
COL = dict(pre="#7a5195", slot="#8a8a8a", post="#2f6db5", mixed="#e0703a", miss="#c9c9c9")

# ---------------- data ----------------
fr = []
for p in POS:
    d = pd.read_csv(f"{ROOT}/PreDraft_Model/pd_{p}_oof.csv"); d = d[d.scheme == "Rolling"].copy(); d["position"] = p
    m = CHOSEN[p]
    for k in (1, 2, 3): d[f"pre{k}"] = d[f"p{k}_{m}"]
    fr.append(d[["position", "class", "name", "pick", "drafted", "tier", "pre1", "pre2", "pre3"]])
prepool = pd.concat(fr, ignore_index=True)

t = pd.read_csv(f"{ROOT}/PostDraft_Model/exp_top_n_vs_slot/tn_rolling_player_odds.csv")
for k in (1, 2, 3):
    t[f"slot{k}"] = t[f"s{k}"]; t[f"post{k}"] = t[f"q{k}"]; t[f"mixed{k}"] = t[f"m{k}"]
dr = t.merge(prepool[["position", "class", "name", "pick", "pre1", "pre2", "pre3"]], on=["position", "class", "name", "pick"], how="left")
common = dr.dropna(subset=["pre3"]).copy()          # 615 drafted players all four models scored
print("prepool", len(prepool), "drafted rolling", len(dr), "common", len(common))

def ys(df, step): return (df.tier <= STEPS[step]).astype(int).values

def flags(df, model, step, rule):
    p = df[f"{model}{STEPS[step]}"].values
    if rule == "T50": return (p >= 0.5).astype(int)
    if rule == "EXPECT":
        f = np.zeros(len(df), int)
        for _, idx in df.groupby(["class", "position"]).indices.items():
            k = int(round(p[idx].sum()))
            if k > 0: f[idx[np.argsort(-p[idx], kind="stable")[:k]]] = 1
        return f
    raise ValueError(rule)

def conf(y, f):
    tp = int(((f == 1) & (y == 1)).sum()); fp = int(((f == 1) & (y == 0)).sum())
    fn = int(((f == 0) & (y == 1)).sum()); tn = int(((f == 0) & (y == 0)).sum()); return tp, fp, fn, tn

def mets(tp, fp, fn, tn):
    n = tp + fp + fn + tn; dv = lambda a, b: a / b if b else np.nan
    pr, rc = dv(tp, tp + fp), dv(tp, tp + fn)
    return dict(n=n, hits=tp + fn, flagged=tp + fp, TP=tp, FP=fp, FN=fn, TN=tn, base_rate=(tp + fn) / n,
                accuracy=(tp + tn) / n, precision=pr, recall=rc, specificity=dv(tn, tn + fp),
                F1=(2 * pr * rc / (pr + rc)) if (pr == pr and rc == rc and pr + rc > 0) else 0.0,
                balanced_acc=np.nanmean([rc, dv(tn, tn + fp)]))

def auc(y, p):
    r = pd.Series(p).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan

def ap(y, p):  # average precision (area under precision-recall curve)
    o = np.argsort(-p, kind="stable"); yy = y[o]; tp = np.cumsum(yy); prec = tp / np.arange(1, len(yy) + 1)
    return (prec * yy).sum() / max(yy.sum(), 1)

# ---------------- 1. binary metrics: common set (all four models on the same 615 drafted players) ----------------
rows = []
for sample, df, models in [("drafted_common", common, MODELS), ("drafted_all", dr, ["slot", "post", "mixed"])]:
    for step in STEPS:
        y = ys(df, step)
        for posn in ["All"] + POS:
            sel = np.ones(len(df), bool) if posn == "All" else (df.position == posn).values
            rows.append(dict(sample=sample, step=step, position=posn, model="miss", rule="-", **mets(*conf(y[sel], np.zeros(sel.sum(), int))), AUC=0.5, AP=y[sel].mean()))
            for m in models:
                p = df[f"{m}{STEPS[step]}"].values
                for rule in ("T50", "EXPECT"):
                    f = flags(df, m, step, rule)
                    rows.append(dict(sample=sample, step=step, position=posn, model=m, rule=rule, **mets(*conf(y[sel], f[sel])),
                                     AUC=auc(y[sel], p[sel]), AP=ap(y[sel], p[sel])))
B = pd.DataFrame(rows); B.to_csv(f"{HERE}/cm_binary_metrics.csv", index=False)

# pre-draft model on its own full pool (every eligible college player): the accuracy trap
rows = []
for step in STEPS:
    y = ys(prepool, step); p = prepool[f"pre{STEPS[step]}"].values
    for posn in ["All"] + POS:
        sel = np.ones(len(prepool), bool) if posn == "All" else (prepool.position == posn).values
        rows.append(dict(step=step, position=posn, model="miss", rule="-", **mets(*conf(y[sel], np.zeros(sel.sum(), int)))))
        for rule in ("T50", "EXPECT"):
            f = flags(prepool, "pre", step, rule)
            rows.append(dict(step=step, position=posn, model="pre", rule=rule, **mets(*conf(y[sel], f[sel])), AUC=auc(y[sel], p[sel]), AP=ap(y[sel], p[sel])))
P = pd.DataFrame(rows); P.to_csv(f"{HERE}/cm_predraft_full_pool.csv", index=False)

# ---------------- 2. class bootstrap: model minus slot (EXPECT rule, common set) ----------------
classes = np.array(sorted(common["class"].unique())); idx_by = {c: np.where(common["class"].values == c)[0] for c in classes}
fl = {(m, s): flags(common, m, s, "EXPECT") for m in MODELS for s in STEPS}
rows = []
for step in STEPS:
    y = ys(common, step); draws = {m: [] for m in MODELS}
    for b in range(2000):
        ii = np.concatenate([idx_by[c] for c in rng.choice(classes, len(classes))])
        for m in MODELS: draws[m].append(mets(*conf(y[ii], fl[(m, step)][ii])))
    for m in MODELS:
        for met in ("accuracy", "precision", "recall", "specificity", "F1"):
            v = np.array([d[met] for d in draws[m]]); s = np.array([d[met] for d in draws["slot"]])
            point = mets(*conf(y, fl[(m, step)]))[met]
            rows.append(dict(step=step, model=m, metric=met, value=point, ci_lo=np.nanpercentile(v, 2.5), ci_hi=np.nanpercentile(v, 97.5),
                             minus_slot=point - mets(*conf(y, fl[("slot", step)]))[met],
                             diff_lo=np.nanpercentile(v - s, 2.5), diff_hi=np.nanpercentile(v - s, 97.5)))
BS = pd.DataFrame(rows); BS.to_csv(f"{HERE}/cm_bootstrap_vs_slot.csv", index=False)

# ---------------- 3. threshold sweep (common set) ----------------
rows = []
for step in STEPS:
    y = ys(common, step)
    for m in MODELS:
        p = common[f"{m}{STEPS[step]}"].values
        for th in np.round(np.arange(0.02, 0.99, 0.01), 2):
            rows.append(dict(step=step, model=m, threshold=th, **mets(*conf(y, (p >= th).astype(int)))))
SW = pd.DataFrame(rows); SW.to_csv(f"{HERE}/cm_threshold_sweep.csv", index=False)

# ---------------- 4. four-tier confusion matrices (argmax) ----------------
TN = ["Top", "2nd", "3rd", "Miss"]
def tierprobs(df, m):
    c1, c2, c3 = (df[f"{m}{k}"].values for k in (1, 2, 3)); return np.column_stack([c1, c2 - c1, c3 - c2, 1 - c3])
rows, mats = [], {}
for m in MODELS:
    pr = tierprobs(common, m); pred = pr.argmax(1) + 1; act = common.tier.values
    M = np.zeros((4, 4), int)
    for a, p_ in zip(act, pred): M[a - 1, p_ - 1] += 1
    mats[m] = M
    f1s = []
    for k in range(4):
        tp = M[k, k]; fp = M[:, k].sum() - tp; fn = M[k, :].sum() - tp; tn = M.sum() - tp - fp - fn
        r = mets(tp, fp, fn, tn); f1s.append(r["F1"]); rows.append(dict(model=m, tier=TN[k], **r))
    rows.append(dict(model=m, tier="ALL (accuracy / macro-F1)", n=M.sum(), accuracy=np.trace(M) / M.sum(), F1=np.mean(f1s)))
    pd.DataFrame(M, index=[f"actual {x}" for x in TN], columns=[f"pred {x}" for x in TN]).to_csv(f"{HERE}/cm_4tier_confusion_{m}.csv")
M4 = pd.DataFrame(rows); M4.to_csv(f"{HERE}/cm_4tier_metrics.csv", index=False)
maj = (common.tier == 4).mean(); print("4-tier majority accuracy", round(maj, 3))

# ---------------- 5. site grade framing: flag = grade A or A+ (LOCO grades, 2010-2023) ----------------
g = pd.read_csv(f"{ROOT}/PostDraft_Model/pd_post_player_grades.csv"); g = g[(g["class"] <= 2023) & g.outcome_complete].copy()
rows = []
for sysn, col in [("pre", "pre_pctile"), ("post", "post_pctile_draft"), ("mixed", "post_pctile")]:
    for cut, lab in [(0.85, "A or A+ (top 15%)"), (0.65, "B or better (top 35%)")]:
        for step in STEPS:
            y = (g.tier if "tier" in g else g.nfl_tier).values if False else (g.nfl_tier <= STEPS[step]).astype(int).values
            f = (g[col].values >= cut).astype(int)
            for posn in ["All"] + POS:
                sel = np.ones(len(g), bool) if posn == "All" else (g.position == posn).values
                rows.append(dict(system=sysn, flag=lab, step=step, position=posn, **mets(*conf(y[sel], f[sel]))))
G = pd.DataFrame(rows); G.to_csv(f"{HERE}/cm_grade_flag_metrics.csv", index=False)

# ======================= charts =======================
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
MET5 = ["accuracy", "precision", "recall", "specificity", "F1"]; MET5L = ["Accuracy", "Precision", "Sensitivity\n(recall)", "Specificity", "F1"]

# A. headline: five metrics, any-tier hit, EXPECT rule, common set
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
for ax, step in zip(axes, STEPS):
    sub = B[(B["sample"] == "drafted_common") & (B.step == step) & (B.position == "All")]
    bars = [("miss", sub[sub.model == "miss"].iloc[0])] + [(m, sub[(sub.model == m) & (sub.rule == "EXPECT")].iloc[0]) for m in MODELS]
    w = 0.16
    for j, (m, r) in enumerate(bars):
        vals = [r[x] if r[x] == r[x] else 0 for x in MET5]
        ax.bar(np.arange(5) + (j - 2) * w, vals, w, color=COL[m], label=MLABEL[m])
    ax.set_xticks(range(5)); ax.set_xticklabels(MET5L); ax.set_ylim(0, 1.05); ax.set_title(f"{STEP_LABEL[step]}\nbase rate {bars[0][1]['base_rate']:.0%}", fontsize=10)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.grid(axis="y", alpha=.3)
axes[0].legend(loc="upper left", fontsize=8, frameon=False)
fig.suptitle("Five metrics, 615 drafted QB/RB/WR/TE 2016-2023, strict out-of-sample. Rule: flag as many players as the model expects to hit", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_five_metrics.png", dpi=140); plt.close(fig)

# B. 2x2 confusion matrices, any tier, EXPECT rule
fig, axes = plt.subplots(1, 5, figsize=(17, 3.6))
y = ys(common, "any")
for ax, m in zip(axes, ["miss"] + MODELS):
    f = np.zeros(len(y), int) if m == "miss" else fl[(m, "any")]
    tp, fp, fn, tn = conf(y, f); M = np.array([[tp, fn], [fp, tn]])
    ax.imshow(np.array([[1, 0], [0, 1]]), cmap="Greens", alpha=.25, vmin=0, vmax=1.5)
    for (i, j), v in np.ndenumerate(M):
        lab = [["TP", "FN"], ["FP", "TN"]][i][j]; ax.text(j, i, f"{lab}\n{v}", ha="center", va="center", fontsize=12, fontweight="bold")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["flagged\n'hit'", "flagged\n'miss'"]); ax.set_yticks([0, 1]); ax.set_yticklabels(["actual hit", "actual miss"])
    r = mets(tp, fp, fn, tn)
    ax.set_title(f"{MLABEL[m]}\nacc {r['accuracy']:.0%}  prec {r['precision']:.0%}  rec {r['recall']:.0%}  F1 {r['F1']:.2f}" if r['precision'] == r['precision'] else f"{MLABEL[m]}\nacc {r['accuracy']:.0%}  rec 0%  F1 0", fontsize=9)
    for s in ax.spines.values(): s.set_visible(False)
fig.suptitle("Confusion matrices: any-tier hit (QB24/RB24/WR36/TE18 in years 1-3), 615 drafted players 2016-2023", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_confusion_any.png", dpi=140); plt.close(fig)

# C. threshold sweep, any tier: mixed solid, slot dashed
fig, axes = plt.subplots(1, 3, figsize=(15, 4.3), sharey=True)
for ax, step in zip(axes, STEPS):
    for met, c in zip(["precision", "recall", "specificity", "F1", "accuracy"], ["#2f6db5", "#e0703a", "#3a9a5b", "#111111", "#a0a0a0"]):
        s = SW[(SW.step == step) & (SW.model == "mixed")]; ax.plot(s.threshold, s[met], color=c, lw=2, label=met.capitalize() if met != "recall" else "Sensitivity (recall)")
        s = SW[(SW.step == step) & (SW.model == "slot")]; ax.plot(s.threshold, s[met], color=c, lw=1, ls="--")
    ax.axvline(.5, color="k", lw=.6, ls=":"); ax.set_title(STEP_LABEL[step], fontsize=10); ax.set_xlabel("flag a player when model odds >= ...")
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.grid(alpha=.3)
axes[0].legend(fontsize=8, frameon=False, loc="lower left")
fig.suptitle("Moving the cut-off trades precision for sensitivity. Solid = mixed model, dashed = draft slot only", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_threshold_sweep.png", dpi=140); plt.close(fig)

# D. precision-recall curves
fig, axes = plt.subplots(1, 3, figsize=(15, 4.3), sharey=True)
for ax, step in zip(axes, STEPS):
    y = ys(common, step)
    for m in MODELS:
        p = common[f"{m}{STEPS[step]}"].values; o = np.argsort(-p, kind="stable"); tp = np.cumsum(y[o])
        ax.plot(tp / y.sum(), tp / np.arange(1, len(y) + 1), color=COL[m], lw=2, label=f"{MLABEL[m]} (AP {ap(y, p):.2f})")
    ax.axhline(y.mean(), color="#999", ls=":", lw=1); ax.text(.98, y.mean() + .01, f"random = {y.mean():.0%}", ha="right", fontsize=8, color="#666")
    ax.set_xlabel("Sensitivity (recall): share of real hits caught"); ax.set_title(STEP_LABEL[step], fontsize=10); ax.legend(fontsize=8, frameon=False)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.grid(alpha=.3)
axes[0].set_ylabel("Precision: share of flagged players who hit")
fig.suptitle("Precision-recall curves, 615 drafted players 2016-2023 (higher and further right is better)", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_pr_curves.png", dpi=140); plt.close(fig)

# E. by position F1 / precision / recall, any tier, EXPECT
fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), sharey=True)
for ax, met in zip(axes, ["precision", "recall", "F1"]):
    sub = B[(B["sample"] == "drafted_common") & (B.step == "any") & (B.rule == "EXPECT")]
    for j, m in enumerate(MODELS):
        v = [sub[(sub.model == m) & (sub.position == p_)][met].iloc[0] for p_ in POS + ["All"]]
        ax.bar(np.arange(5) + (j - 1.5) * .2, v, .2, color=COL[m], label=MLABEL[m])
    ax.set_xticks(range(5)); ax.set_xticklabels(POS + ["All"]); ax.set_title({"recall": "Sensitivity (recall)"}.get(met, met.capitalize() if met != "F1" else "F1"))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)) if met != "F1" else None; ax.grid(axis="y", alpha=.3); ax.set_ylim(0, 1)
axes[0].legend(fontsize=8, frameon=False)
fig.suptitle("Any-tier hit by position (expected-count rule)", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_by_position.png", dpi=140); plt.close(fig)

# F. 4-tier confusion matrices
fig, axes = plt.subplots(1, 4, figsize=(17, 4.2))
for ax, m in zip(axes, MODELS):
    M = mats[m]; R = M / M.sum(1, keepdims=True)
    ax.imshow(R, cmap="Blues", vmin=0, vmax=1)
    for (i, j), v in np.ndenumerate(M): ax.text(j, i, str(v), ha="center", va="center", color="white" if R[i, j] > .55 else "black", fontsize=11)
    ax.set_xticks(range(4)); ax.set_xticklabels(TN); ax.set_yticks(range(4)); ax.set_yticklabels(TN); ax.set_xlabel("model's most likely tier"); ax.set_ylabel("actual best tier yrs 1-3")
    r = M4[(M4.model == m) & (M4.tier.str.startswith("ALL"))].iloc[0]
    ax.set_title(f"{MLABEL[m]}\naccuracy {r.accuracy:.0%}, macro-F1 {r.F1:.2f}", fontsize=10)
fig.suptitle(f"Four-tier confusion matrices (most likely tier). Always guessing 'Miss' scores {maj:.0%} accuracy", fontsize=11)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_confusion_4tier.png", dpi=140); plt.close(fig)

# G. accuracy trap: pre-draft full pool
fig, ax = plt.subplots(figsize=(8, 4))
sub = P[(P.step == "any") & (P.position == "All")]
mi = sub[sub.model == "miss"].iloc[0]; ex = sub[(sub.model == "pre") & (sub.rule == "EXPECT")].iloc[0]
for j, (lab, r, c) in enumerate([("Always 'miss'", mi, COL["miss"]), ("Pre-draft model", ex, COL["pre"])]):
    v = [r[x] if r[x] == r[x] else 0 for x in MET5]; ax.bar(np.arange(5) + (j - .5) * .35, v, .35, color=c, label=lab)
    for k, vv in enumerate(v): ax.text(k + (j - .5) * .35, vv + .01, f"{vv:.0%}" if k < 4 else f"{vv:.2f}", ha="center", fontsize=8)
ax.set_xticks(range(5)); ax.set_xticklabels(MET5L); ax.set_ylim(0, 1.1); ax.legend(frameon=False, fontsize=9)
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.set_title(f"The accuracy trap: all {int(mi.n):,} draft-eligible college QB/RB/WR/TE 2016-2023,\nonly {int(mi.hits)} ({mi.base_rate:.1%}) ever hit any tier", fontsize=10)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_accuracy_trap.png", dpi=140); plt.close(fig)

# H. grade framing
fig, ax = plt.subplots(figsize=(9, 4))
sub = G[(G.flag.str.startswith("A")) & (G.position == "All") & (G.step == "any")]
for j, s in enumerate(["pre", "post", "mixed"]):
    r = sub[sub.system == s].iloc[0]; v = [r[x] for x in MET5]
    ax.bar(np.arange(5) + (j - 1) * .25, v, .25, color=COL[s], label={"pre": "Pre-draft grade", "post": "Post-draft grade", "mixed": "Adjusted grade (site)"}[s])
    for k, vv in enumerate(v): ax.text(k + (j - 1) * .25, vv + .01, f"{vv:.0%}" if k < 4 else f"{vv:.2f}", ha="center", fontsize=7)
ax.set_xticks(range(5)); ax.set_xticklabels(MET5L); ax.set_ylim(0, 1.1); ax.legend(frameon=False, fontsize=8)
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.set_title(f"If 'A or A+' means 'predicted hit': 1,108 drafted players 2010-2023 (leave-one-class-out grades),\nany-tier base rate {sub.iloc[0].base_rate:.0%}", fontsize=10)
fig.tight_layout(); fig.savefig(f"{HERE}/plot_grade_flag.png", dpi=140); plt.close(fig)
print("done")
