# Charts for the hierarchical Bayesian research (reads out/*.csv from hb_02 and hb_03). Run from Hierarchical_Bayes/.
import pandas as pd, matplotlib.pyplot as plt, numpy as np, os
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#ee7fac"]; INK = "#191919"; MUTED = "#666666"; GRID = "#e6e6e6"
POS = ["QB", "RB", "WR", "TE", "All"]
def style(ax):
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color=GRID, zorder=0); ax.tick_params(colors=INK)

# ---- 1. Brier skill: live vs PR #75 pooled vs the three Bayesian pooling choices ----
SER = [("live", "Live model"), ("enet_pooled", "PR #75 pooled elastic net"), ("hb_nopool", "Bayes: no pooling (each position alone)"),
       ("hb_complete", "Bayes: full pooling (one effect for all)"), ("hb_partial1", "Bayes: partial pooling (hierarchical)"),
       ("hb_partial", "Bayes: partial, spread per input (v1)")]
for scheme in ["Rolling", "LOCO"]:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.4))
    for ax, s, title in [(axes[0], "pre", "Pre-draft (college only)"), (axes[1], "post", "Post-draft (with draft pick)")]:
        f = f"out/hb_{s}_metrics.csv"
        if not os.path.exists(f): continue
        m = pd.read_csv(f); m = m[m.scheme == scheme]
        w = 0.135; x = np.arange(len(POS))
        for j, (v, lab) in enumerate(SER):
            vals = [m[(m.pos == p) & (m.model == v)].BSS_mean.iloc[0] if len(m[(m.pos == p) & (m.model == v)]) else np.nan for p in POS]
            ax.bar(x + (j - 2.5) * w, vals, w * 0.9, color=C[j], label=lab, zorder=3)
        ax.set_xticks(x, POS); ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK); style(ax)
        ax.set_ylabel("Brier skill vs base rate (higher = better)", color=MUTED)
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9.5)
    test = "strict rolling test, classes 2016-2023 (train on classes 3+ years earlier)" if scheme == "Rolling" else "leave-one-class-out, classes 2010-2023"
    fig.suptitle(f"Accuracy by pooling choice ({scheme})", x=0.01, ha="left", fontsize=13.5, fontweight="bold")
    fig.text(0.01, 0.905, f"Same players and folds for every model, {test}. Mean Brier skill over the three tier targets.", fontsize=9.5, color=MUTED)
    plt.tight_layout(rect=(0, 0.11, 1, 0.9)); plt.savefig(f"hb_plot_accuracy_{scheme.lower()}.png", dpi=150); plt.close()

# ---- 2. shrinkage picture: per-position effects alone vs hierarchical, with the shared effect ----
for s in ["pre", "post"]:
    f = f"out/hb_{s}_coefs.csv"
    if not os.path.exists(f): continue
    co = pd.read_csv(f); hb = co[co.model == "partial1"]; npl = co[co.model == "nopool"]
    sh = hb.groupby("input").shared.first()
    # the 10 inputs used by all four positions with the biggest shared effect (missing flags left out)
    allpos = hb.groupby("input").pos.nunique(); cand = [i for i in sh.index if allpos[i] == 4 and not i.startswith("na_")]
    top = sorted(cand, key=lambda i: -abs(sh[i]))[:10]
    fig, ax = plt.subplots(figsize=(12, 6.4)); y = np.arange(len(top))[::-1]
    for j, p in enumerate(["QB", "RB", "WR", "TE"]):
        off = (j - 1.5) * 0.17
        for yy, i in zip(y, top):
            a = npl[(npl.pos == p) & (npl.input == i)]; b = hb[(hb.pos == p) & (hb.input == i)]
            if not len(a) or not len(b): continue
            ax.annotate("", xy=(b.est.iloc[0], yy + off), xytext=(a.est.iloc[0], yy + off), arrowprops=dict(arrowstyle="->", color=C[j], lw=1.4))
            ax.scatter(a.est.iloc[0], yy + off, s=26, facecolor="white", edgecolor=C[j], zorder=4, lw=1.4)
            ax.scatter(b.est.iloc[0], yy + off, s=34, color=C[j], zorder=5, label=p if yy == y[0] else None)
    for yy, i in zip(y, top): ax.plot([sh[i]] * 2, [yy - .4, yy + .4], color=INK, lw=2, zorder=6, label="Shared (league-wide) effect" if yy == y[0] else None)
    ax.axvline(0, color=MUTED, lw=.8); ax.set_yticks(y, top); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color=GRID, zorder=0)
    ax.set_xlabel("Effect on the odds of a tier finish (log-odds per 1 SD of the input)", color=MUTED)
    ax.legend(frameon=False, fontsize=9.5, loc="lower right")
    nm = "Pre-draft" if s == "pre" else "Post-draft"
    ax.set_title(f"{nm}: hollow dot = position fit alone, filled dot = hierarchical fit (arrow = how far it was pulled)", loc="left", fontsize=11.5, fontweight="bold")
    plt.tight_layout(); plt.savefig(f"hb_plot_shrinkage_{s}.png", dpi=150); plt.close()

# ---- 3. how different are the positions? posterior of the spread ----
rows = []
for s in ["pre", "post"]:
    f = f"out/hb_{s}_tau.csv"
    if os.path.exists(f): t = pd.read_csv(f); t["set"] = s; rows.append(t)
if rows:
    t = pd.concat(rows); fig, axes = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw=dict(width_ratios=[1, 2.2]))
    ax = axes[0]; one = t[t.model == "partial1"].reset_index(drop=True)
    for j, r in one.iterrows():
        ax.errorbar(j, r.tau, yerr=[[r.tau - r.lo], [r.hi - r.tau]], fmt="o", color=C[j], ms=8, capsize=6, lw=2)
    ax.set_xticks(range(len(one)), ["Pre-draft" if s == "pre" else "Post-draft" for s in one.set]); ax.set_xlim(-.6, len(one) - .4); style(ax)
    ax.set_ylabel("Spread between positions (log-odds per SD)", color=MUTED); ax.set_ylim(0, None)
    ax.set_title("One learned spread (v2): 80% range", loc="left", fontsize=11.5, fontweight="bold")
    ax = axes[1]; per = t[(t.model == "partial") & (t.set == "pre")].sort_values("tau", ascending=False).head(14)
    ax.barh(np.arange(len(per))[::-1], per.tau, color=C[0], zorder=3, height=.6)
    ax.errorbar(per.tau, np.arange(len(per))[::-1], xerr=[per.tau - per.lo, per.hi - per.tau], fmt="none", color=INK, lw=1, capsize=3, zorder=4)
    ax.set_yticks(np.arange(len(per))[::-1], per.input); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color=GRID, zorder=0)
    ax.set_title("Pre-draft, spread per input (v1): the 14 inputs that differ most by position", loc="left", fontsize=11.5, fontweight="bold")
    ax.set_xlabel("Spread between positions (posterior mean, 80% range)", color=MUTED)
    fig.suptitle("How differently do the positions use each input? (0 = identical, the model learns this from the data)", x=0.01, ha="left", fontsize=13, fontweight="bold")
    plt.tight_layout(rect=(0, 0, 1, 0.93)); plt.savefig("hb_plot_spread.png", dpi=150); plt.close()

# ---- 4. 2027 board with ranges ----
if os.path.exists("out/hb_pre_2027.csv"):
    b = pd.read_csv("out/hb_pre_2027.csv").sort_values("hb_any", ascending=False).head(24).iloc[::-1]
    fig, ax = plt.subplots(figsize=(11, 8.5)); y = np.arange(len(b)); pc = {p: C[i] for i, p in enumerate(["QB", "RB", "WR", "TE"])}
    for yy, (_, r) in zip(y, b.iterrows()):
        ax.plot([r.hb_any_lo, r.hb_any_hi], [yy, yy], color=pc[r.position], lw=5, alpha=.35, solid_capstyle="round", zorder=3)
        ax.scatter(r.hb_any, yy, color=pc[r.position], s=46, zorder=5)
        ax.scatter(r.live_any, yy, marker="|", color=INK, s=160, zorder=6)
    ax.set_yticks(y, [f"{n} ({p})" for n, p in zip(b.name, b.position)]); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color=GRID, zorder=0)
    ax.set_xlabel("Chance of any tier finish (QB24 / RB24 / WR36 / TE18)", color=MUTED); ax.set_xlim(0, 1)
    from matplotlib.lines import Line2D
    ax.legend([Line2D([], [], color=C[0], lw=5, alpha=.35), Line2D([], [], marker="o", color=C[0], lw=0), Line2D([], [], marker="|", color=INK, lw=0, ms=12)],
              ["Hierarchical Bayes 80% credible range", "Hierarchical Bayes estimate", "Live pre-draft odds"], frameon=False, loc="lower right", fontsize=9.5)
    ax.set_title("2027 board, top 24 by hierarchical Bayes odds: every grade comes with a range", loc="left", fontsize=12, fontweight="bold")
    plt.tight_layout(); plt.savefig("hb_plot_2027_ranges.png", dpi=150); plt.close()

# ---- 5. are the ranges honest? class hit-count coverage ----
rows = []
for f in sorted(os.listdir("out")):
    if f.endswith("_classpi.csv"):
        _, s, sc, v, _x = f.split("_"); d = pd.read_csv("out/" + f); rows.append(dict(set=s, scheme=sc, variant=v, cover=d.inside.mean(), n=len(d)))
if rows:
    cv = pd.DataFrame(rows); cv.to_csv("out/hb_range_coverage.csv", index=False)
    fig, ax = plt.subplots(figsize=(11, 4.8)); labs = []; k = 0
    for v, lab in [("nopool", "No pooling"), ("complete", "Full pooling"), ("partial1", "Partial (v2)"), ("partial", "Partial (v1)")]:
        for s in ["pre", "post"]:
            for sc in ["Rolling", "LOCO"]:
                d = cv[(cv.set == s) & (cv.scheme == sc) & (cv.variant == v)]
                if len(d): ax.bar(k, d.cover.iloc[0], color=C[["nopool", "complete", "partial1", "partial"].index(v) + 2], zorder=3); labs.append(f"{lab}\n{s} {sc}"); k += 1
    ax.axhline(.8, color=INK, lw=1.2, ls="--"); ax.text(k - .5, .81, "target 80%", ha="right", color=INK, fontsize=9)
    ax.set_xticks(range(k), labs, fontsize=7.5); ax.set_ylim(0, 1); style(ax); ax.set_ylabel("Share of class x position x tier inside the 80% range", color=MUTED)
    ax.set_title("Are the Bayesian ranges honest? Actual hit counts per class vs the 80% predictive range", loc="left", fontsize=12, fontweight="bold")
    plt.tight_layout(); plt.savefig("hb_plot_range_coverage.png", dpi=150); plt.close()
print("charts done")
