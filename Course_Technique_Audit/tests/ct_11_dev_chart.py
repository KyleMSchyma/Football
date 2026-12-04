# Dev-build chart: pooled vs live in the live model forms (pre-draft chosen models, post-draft ordinal ladder, mixed).
import pandas as pd, matplotlib.pyplot as plt, numpy as np
C = ["#257de0", "#f2a600"]; INK = "#191919"; MUTED = "#666666"; POS = ["QB", "RB", "WR", "TE", "All"]
pre = pd.read_csv("ct_pre_metrics.csv"); lad = pd.read_csv("ct_post_ladder_metrics.csv"); mix = pd.read_csv("ct_mixed_metrics.csv")
panels = [
 ("Pre-draft, rolling", lambda p: (pre[(pre.scheme == "Rolling") & (pre.pos == p) & (pre.variant == "live")].BSS_mean.iloc[0], pre[(pre.scheme == "Rolling") & (pre.pos == p) & (pre.variant == "pool")].BSS_mean.iloc[0])),
 ("Pre-draft, leave-one-class-out", lambda p: (pre[(pre.scheme == "LOCO") & (pre.pos == p) & (pre.variant == "live")].BSS_mean.iloc[0], pre[(pre.scheme == "LOCO") & (pre.pos == p) & (pre.variant == "pool")].BSS_mean.iloc[0])),
 ("Post-draft ladder, rolling", lambda p: tuple(lad[(lad.scheme == "Rolling") & (lad.pos == p) & (lad.model == m)].BSS.iloc[0] for m in ["live", "pool"])),
 ("Mixed, leave-one-class-out", lambda p: tuple(mix[(mix.pos == p) & (mix.model == m)].BSS.iloc[0] for m in ["live_mixed", "pool_mixed"])),
]
fig, axes = plt.subplots(1, 4, figsize=(15, 4.6), sharey=True); x = np.arange(len(POS))
for ax, (t, f) in zip(axes, panels):
    v = np.array([f(p) for p in POS])
    ax.bar(x - 0.2, v[:, 0], 0.38, color=C[0], label="Live (per position)", zorder=3); ax.bar(x + 0.2, v[:, 1], 0.38, color=C[1], label="Pooled positions", zorder=3)
    ax.set_xticks(x, POS); ax.set_title(t, loc="left", fontsize=11, fontweight="bold"); ax.grid(axis="y", color="#e6e6e6", zorder=0); ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Brier skill vs base rate (higher = better)", color=MUTED)
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, frameon=False)
fig.suptitle("Pooling helps the college-only pre-draft model; once the draft pick is in, it ties live", x=0.01, ha="left", fontsize=13.5, fontweight="bold")
fig.text(0.01, 0.885, "Live = the chosen models as published (pre-draft QB/RB enet, WR 5-input GLM, TE ensemble; post-draft ordinal ladder; mixed faller bump, refit without the test class).", fontsize=9.5, color=MUTED)
plt.tight_layout(rect=(0, 0.07, 1, 0.87)); plt.savefig("ct_plot_dev_build.png", dpi=150); print("ok")
