# Charts for the course-technique tests (reads the CSVs written by ct_01..ct_05 and ct_03 aging).
import pandas as pd, matplotlib.pyplot as plt, numpy as np
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"]; INK = "#191919"; MUTED = "#666666"
POS = ["QB", "RB", "WR", "TE", "All"]

# ---- 1. Brier skill by technique, strict rolling test ----
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), sharey=False)
for ax, s, title in [(axes[0], "pre", "Pre-draft (college only)"), (axes[1], "post", "Post-draft (with draft pick)")]:
    m = pd.read_csv(f"ct_{s}_metrics.csv"); m = m[m.scheme == "Rolling"]
    ex = pd.read_csv(f"ct_extra_{s}.csv"); bay = ex[(ex.model == "bayes") & (ex.vs == "base")].set_index("pos").BSS_model
    ser = [("base", "Elastic net (current recipe)"), ("alpha", "Tune alpha"), ("w8", "Newer classes count more"), ("pool", "Pool positions"), ("bayes", "Bayesian (horseshoe)")]
    w = 0.16; x = np.arange(len(POS))
    for j, (v, lab) in enumerate(ser):
        vals = [bay[p] if v == "bayes" else m[(m.pos == p) & (m.variant == v)].BSS_mean.iloc[0] for p in POS]
        ax.bar(x + (j - 2) * w, vals, w * 0.9, color=C[j], label=lab, zorder=3)
    if s == "post":
        pk = [m[(m.pos == p) & (m.variant == "pick")].BSS_mean.iloc[0] for p in POS]
        ax.scatter(x, pk, marker="_", s=900, color=INK, zorder=4, label="Draft pick only")
    ax.set_xticks(x, POS); ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK)
    ax.grid(axis="y", color="#e6e6e6", zorder=0); ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylabel("Brier skill vs base rate (higher = better)", color=MUTED)
h, l = axes[1].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=6, frameon=False, fontsize=9.5)
fig.suptitle("Pooling positions is the only technique that gains; the others tie the current recipe", x=0.01, ha="left", fontsize=13.5, fontweight="bold")
fig.text(0.01, 0.905, "Strict rolling test, classes 2016-2023 (train on classes 3+ years earlier). Mean over the three tier targets.", fontsize=9.5, color=MUTED)
plt.tight_layout(rect=(0, 0.07, 1, 0.9)); plt.savefig("ct_plot_brier_skill.png", dpi=150)

# ---- 2. aging test ----
bt = pd.read_csv("ct_aging_backtest.csv"); cur = pd.read_csv("ct_aging_curves.csv")
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
ax = axes[0]; grp = ["age <24", "age 24-27", "age 27-30", "age 30+", "all"]; x = np.arange(len(grp))
for j, (v, lab) in enumerate([("live", "Live (cross-sectional age curve)"), ("mm_int", "Per-player intercept"), ("mm_slope", "Per-player intercept + aging slope")]):
    vals = [bt[(bt.group == g) & (bt.variant == v)].pred_over_actual.iloc[0] for g in grp]
    ax.bar(x + (j - 1) * 0.26, vals, 0.24, color=C[j], label=lab, zorder=3)
ax.axhline(1, color=INK, lw=1); ax.set_xticks(x, [g.replace("age ", "") for g in grp]); ax.set_ylim(0.6, 1.25)
ax.set_title("Predicted / actual 5-season value (1.0 = right on)", loc="left", fontsize=11.5, fontweight="bold")
ax.set_xlabel("Age at the snapshot", color=MUTED); ax.legend(frameon=False, fontsize=9, loc="upper left"); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#e6e6e6", zorder=0)
ax = axes[1]
for j, p in enumerate(["RB", "WR", "TE", "QB"]):
    d = cur[cur.pos == p]; ax.plot(d.age, d.live, color=C[j], lw=2, label=f"{p} live"); ax.plot(d.age, d.mm_int, color=C[j], lw=2, ls="--", label=f"{p} per-player")
ax.set_title("Next-season PPG for a 12-PPG player, by age", loc="left", fontsize=11.5, fontweight="bold")
ax.set_xlabel("Age", color=MUTED); ax.set_ylabel("Projected PPG next season", color=MUTED); ax.legend(frameon=False, fontsize=8.5, ncol=2); ax.spines[["top", "right"]].set_visible(False); ax.grid(color="#eeeeee")
fig.suptitle("Per-player aging curves fall faster but make values too low; the live curve stays", x=0.01, ha="left", fontsize=13.5, fontweight="bold")
plt.tight_layout(rect=(0, 0, 1, 0.93)); plt.savefig("ct_plot_aging.png", dpi=150)

# ---- 3. Bayesian ranges: class hit counts vs 80% intervals (pre-draft, any tier) ----
pi = pd.read_csv("ct_bayes_pre_classpi.csv"); pi = pi[pi.tier == 3]
fig, axes = plt.subplots(1, 4, figsize=(14, 4.4), sharey=False)
for ax, p in zip(axes, ["QB", "RB", "WR", "TE"]):
    d = pi[pi.pos == p]
    ax.errorbar(d["class"], d.expected, yerr=[d.expected - d.pi_lo, d.pi_hi - d.expected], fmt="o", color=C[0], ms=6, capsize=3, lw=2, label="Model: expected hits and 80% range")
    inside = d.inside.astype(bool)
    ax.scatter(d["class"][inside], d.actual[inside], marker="D", color=INK, s=28, zorder=4, label="Actual hits (inside)")
    ax.scatter(d["class"][~inside], d.actual[~inside], marker="X", color=C[1], s=70, zorder=4, label="Actual hits (outside)")
    ax.set_title(f"{p}: {int(inside.sum())} of {len(d)} inside", loc="left", fontweight="bold"); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#eeeeee")
    ax.set_xticks([2016, 2018, 2020, 2022])
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9.5)
fig.suptitle("Bayesian ranges are honest: actual hits per class land inside the 80% range about 9 times in 10", x=0.01, ha="left", fontsize=13, fontweight="bold")
fig.text(0.01, 0.89, "Pre-draft model, any-tier hits per draft class, strict rolling test. A bit wide (80% intended), so ranges would be slightly cautious.", fontsize=9.5, color=MUTED)
plt.tight_layout(rect=(0, 0.08, 1, 0.88)); plt.savefig("ct_plot_bayes_ranges.png", dpi=150)
print("ok")
