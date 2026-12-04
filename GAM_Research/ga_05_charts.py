# Charts for the GAM research (reads out/*.csv from ga_02, ga_03). Run from GAM_Research/.
import pandas as pd, matplotlib.pyplot as plt, numpy as np, os
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#ee7fac"]; INK = "#191919"; MUTED = "#666666"; GRID = "#e6e6e6"
POS = ["QB", "RB", "WR", "TE", "All"]
def style(ax, gx=False):
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x" if gx else "y", color=GRID, zorder=0); ax.tick_params(colors=INK, labelsize=9)
def title(fig, t, sub, y1=0.98, y2=0.915):
    fig.suptitle(t, x=0.01, y=y1, ha="left", fontsize=13.5, fontweight="bold", color=INK); fig.text(0.01, y2, sub, fontsize=9.5, color=MUTED)

# ---- 1. accuracy by model ----
SER = [("live", "Live model"), ("ga_lin_ord", "Straight lines (control, same engine)"), ("ga_gam_ord", "GAM: curves on every input"),
       ("ga_key_ord", "GAM: curves on pick / age / production / recruit only"), ("ga_pool_gam_ord", "GAM pooled over positions"),
       ("hb_complete", "Bayes full pooling (PR #78, best so far)")]
for scheme in ["Rolling", "LOCO"]:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))
    for ax, s, t in [(axes[0], "pre", "Pre-draft (college only)"), (axes[1], "post", "Post-draft (with draft pick)")]:
        f = f"out/ga_{s}_metrics.csv"
        if not os.path.exists(f): continue
        m = pd.read_csv(f); m = m[m.scheme == scheme]; w = 0.135; x = np.arange(len(POS))
        for j, (v, lab) in enumerate(SER):
            vals = [m[(m.pos == p) & (m.model == v)].BSS_mean.iloc[0] if len(m[(m.pos == p) & (m.model == v)]) else np.nan for p in POS]
            ax.bar(x + (j - 2.5) * w, vals, w * 0.9, color=C[j], label=lab, zorder=3)
            if not np.isnan(vals[-1]): ax.text(x[-1] + (j - 2.5) * w, max(vals[-1], 0) + 0.004, f"{vals[-1]:.3f}".lstrip("0"), ha="center", fontsize=7, color=INK, rotation=90)
        ax.axhline(0, color=INK, lw=0.8); ax.set_xticks(x, POS); ax.set_title(t, loc="left", fontsize=12, fontweight="bold", color=INK); style(ax)
        ax.set_ylabel("Brier skill vs base rate (higher = better)", color=MUTED)
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9.5)
    test = "strict rolling test, classes 2016-2023 (train on classes 3+ years earlier)" if scheme == "Rolling" else "leave-one-class-out, classes 2010-2023"
    title(fig, f"Do smooth curves beat straight lines? Accuracy ({scheme})", f"Same players and folds for every model, {test}. Mean Brier skill over the three tier targets; numbers = all positions.")
    plt.tight_layout(rect=(0, 0.11, 1, 0.9)); plt.savefig(f"ga_plot_accuracy_{scheme.lower()}.png", dpi=150); plt.close()

# ---- 2. the curve effect itself: curve model minus its straight-line twin, with 95% interval ----
PAIRS = [("ga_gam", "ga_lin", "Curves on every input (3 yes/no models)"), ("ga_gam_ord", "ga_lin_ord", "Curves on every input (ordinal)"),
         ("ga_key_ord", "ga_lin_ord", "Curves on pick/age/production/recruit only"), ("ga_pool_gam_ord", "ga_pool_lin_ord", "Curves, positions pooled (4x data)")]
fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
for ax, s, t in [(axes[0], "pre", "Pre-draft"), (axes[1], "post", "Post-draft")]:
    f = f"out/ga_{s}_boot.csv"
    if not os.path.exists(f): continue
    b = pd.read_csv(f); b = b[b.pos == "All"]
    for i, (v, r, lab) in enumerate(PAIRS):
        for j, (sc, col, off) in enumerate([("Rolling", C[0], -0.12), ("LOCO", C[1], 0.12)]):
            row = b[(b.model == v) & (b.vs == r) & (b.scheme == sc)]
            if not len(row): continue
            row = row.iloc[0]; y = len(PAIRS) - 1 - i + off
            ax.plot([row.rel * 100 * row.lo / row["diff"] if row["diff"] else 0, row.rel * 100 * row.hi / row["diff"] if row["diff"] else 0], [y, y], color=col, lw=2, zorder=3)
            ax.plot(row.rel * 100, y, "o", color=col, ms=8, mec="white", mew=1.5, zorder=4, label=sc if i == 0 else None)
    ax.axvline(0, color=INK, lw=0.9); ax.set_yticks(range(len(PAIRS)), [p[2] for p in PAIRS][::-1]); style(ax, gx=True)
    ax.set_title(t, loc="left", fontsize=12, fontweight="bold", color=INK); ax.set_xlabel("Change in Brier score vs the straight-line twin, % (left of 0 = curves help)", color=MUTED)
    ax.text(0.99, 1.01, "curves hurt  >", transform=ax.transAxes, ha="right", va="bottom", fontsize=9, color=MUTED)
axes[0].legend(frameon=False, loc="upper right", fontsize=9.5)
title(fig, "The curve effect on its own: each GAM vs the identical model with straight lines", "All positions, mean Brier over the 3 tier targets; dot = average, line = 95% bootstrap interval (2,000 player resamples).")
plt.tight_layout(rect=(0, 0, 1, 0.9)); plt.savefig("ga_plot_curve_effect.png", dpi=150); plt.close()

# ---- 3. one-input teaching charts ----
LAB = {"pick": "Draft pick (raw)", "log_pick": "log(draft pick)", "age_at_draft": "Age at draft", "production": "College production share",
       "recruit_rating": "Recruit rating", "yrs_since_hs": "Years since high school"}
for s in ["pre", "post"]:
    f = f"out/ga_{s}_oneinput.csv"
    if not os.path.exists(f): continue
    o = pd.read_csv(f); bn = pd.read_csv(f"out/ga_{s}_oneinput_bins.csv")
    ins = [i for i in ["pick", "log_pick", "age_at_draft", "production", "recruit_rating", "yrs_since_hs"] if i in set(o.input) and not (s == "pre" and "pick" in i)]
    fig, axes = plt.subplots(len(ins), 4, figsize=(15, 2.9 * len(ins) + 1.2), squeeze=False)
    for r, inp in enumerate(ins):
        for c, p in enumerate(["QB", "RB", "WR", "TE"]):
            ax = axes[r][c]; d = o[(o.input == inp) & (o.pos == p)]; bb = bn[(bn.input == inp) & (bn.pos == p)]; style(ax)
            if not len(d): ax.set_visible(False); continue
            ax.scatter(bb.x, bb.rate * 100, s=22, color=MUTED, zorder=3, label="actual hit rate (10 equal-size bins)")
            ax.plot(d.x, d.line * 100, color=C[0], lw=2, zorder=4, label="straight line on the log-odds scale (GLM)")
            ax.plot(d.x, d.gam * 100, color=C[1], lw=2, zorder=5, label="GAM smooth curve")
            dA = d.aic_line.iloc[0] - d.aic_gam.iloc[0]
            ax.set_title(f"{p}: {LAB[inp]}", loc="left", fontsize=10, fontweight="bold", color=INK)
            ax.text(0.98, 0.95, f"bend (edf) {d.edf.iloc[0]:.1f}\nAIC gain {dA:+.1f}", transform=ax.transAxes, ha="right", va="top", fontsize=8, color=INK)
            if c == 0: ax.set_ylabel("chance of any tier, %", color=MUTED, fontsize=9)
    h, l = axes[0][0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9.5)
    title(fig, f"One input at a time ({'pre-draft pool, all college prospects' if s == 'pre' else 'drafted players'}, classes 2010-2023): curve vs straight line",
          "edf = how bendy REML let the curve be (1 = straight line). AIC gain > 2 = curve fits better in sample; it says nothing yet about new classes.",
          y1=1 - 0.25 / (2.9 * len(ins) + 1.2), y2=1 - 0.75 / (2.9 * len(ins) + 1.2))
    plt.tight_layout(rect=(0, 0.04, 1, 1 - 0.9 / (2.9 * len(ins) + 1.2))); plt.savefig(f"ga_plot_oneinput_{s}.png", dpi=130); plt.close()

# ---- 4. full multi-input ordinal GAM: fitted curves for each position's 4 strongest inputs ----
for s in ["pre", "post"]:
    f = f"out/ga_{s}_curves.csv"
    if not os.path.exists(f): continue
    cu = pd.read_csv(f); ed = pd.read_csv(f"out/ga_{s}_edf.csv")
    fig, axes = plt.subplots(4, 4, figsize=(15, 12))
    for r, p in enumerate(["QB", "RB", "WR", "TE"]):
        top = ed[ed.pos == p].sort_values("chisq", ascending=False).input.head(4).tolist()
        for c in range(4):
            ax = axes[r][c]; style(ax)
            if c >= len(top): ax.set_visible(False); continue
            d = cu[(cu.pos == p) & (cu.input == top[c])]; e = ed[(ed.pos == p) & (ed.input == top[c])].iloc[0]
            ax.fill_between(d.x, d.fit - 1.96 * d.se, d.fit + 1.96 * d.se, color=C[0], alpha=0.18, lw=0)
            ax.plot(d.x, d.fit, color=C[0], lw=2); ax.axhline(0, color=MUTED, lw=0.7)
            shape = "straight" if 0.7 <= e.edf < 1.3 else ("curved" if e.edf >= 1.3 else "shrunk toward flat")
            ax.set_title(f"{p}: {top[c]}", loc="left", fontsize=10, fontweight="bold", color=INK)
            ax.text(0.02, 0.95, f"edf {e.edf:.2f} ({shape})", transform=ax.transAxes, va="top", fontsize=8.5, color=INK)
            if c == 0: ax.set_ylabel("effect on log-odds of a better tier", color=MUTED, fontsize=9)
    title(fig, f"What the full GAM learned ({s}-draft, ordinal, all inputs, classes 2010-2023): the 4 strongest inputs per position",
          "Line = the input's fitted curve with the other inputs held fixed; band = 95%. A straight line here means the GAM chose not to bend.", y1=0.985, y2=0.955)
    plt.tight_layout(rect=(0, 0, 1, 0.945)); plt.savefig(f"ga_plot_curves_{s}.png", dpi=130); plt.close()

# ---- 5. how bendy is every curve ----
fig, ax = plt.subplots(figsize=(12, 4.6)); style(ax, gx=True)
rows = []
for k, s in enumerate(["pre", "post"]):
    f = f"out/ga_{s}_edf.csv"
    if not os.path.exists(f): continue
    ed = pd.read_csv(f)
    for j, p in enumerate(["QB", "RB", "WR", "TE"]):
        e = ed[ed.pos == p].edf.values; y = (1 - k) * 5 + (3 - j)
        ax.scatter(e, np.full(len(e), y) + np.random.default_rng(j).uniform(-0.18, 0.18, len(e)), s=28, color=C[k], alpha=0.75, zorder=3, label=f"{s}-draft" if j == 0 else None)
        rows.append((y, f"{s}  {p}"))
ax.set_yticks([r[0] for r in rows], [r[1] for r in rows]); ax.axvspan(0.7, 1.3, color=GRID, zorder=0)
ax.set_xlabel("effective degrees of freedom per input (0 = dropped, 1 = straight line, 2+ = real curve; shaded = straight)", color=MUTED)
ax.legend(frameon=False, loc="upper right")
title(fig, "How much did each input bend? (full ordinal GAM, classes 2010-2023)", "Every dot is one input in one position's model. Almost all sit at 1 or below: REML chose straight lines or shrank the input away.", y1=0.985, y2=0.89)
plt.tight_layout(rect=(0, 0, 1, 0.86)); plt.savefig("ga_plot_edf.png", dpi=150); plt.close()
print("charts done")
