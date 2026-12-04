# Charts for the conformal prediction research. Run from Conformal_Research/ after cf_01..cf_03.
import pandas as pd, numpy as np, matplotlib.pyplot as plt
from scipy.stats import binom
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#ee7fac", "#008a17"]; INK = "#191919"; MUTED = "#666666"; GRID = "#e6e6e6"


def style(ax, axis="y"):
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis=axis, color=GRID, zorder=0); ax.tick_params(colors=INK)


def title(fig, t, sub):
    fig.suptitle(t, x=0.01, ha="left", fontsize=13.5, fontweight="bold", color=INK)
    fig.text(0.01, 0.915, sub, fontsize=9.5, color=MUTED, ha="left")


# ---------------- 1. how it works: the calibration errors of the live Proj. PPG and the 80% cut points
d = pd.read_csv("../PostDraft_Model/pd_post_proj_ppg.csv")
d = d[(d.source == "out-of-class") & (d.games_3yr > 0) & d.actual_ppg3.notna()]
r = (d.actual_ppg3 - d.proj_ppg3_mixed).values
from cf_common import qhat
lo, hi = -qhat(-r, .1), qhat(r, .1); aq = qhat(np.abs(r), .2)
fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
ax = axes[0]; ax.hist(r, bins=np.arange(-14, 16, 1), color=C[0], edgecolor="white", zorder=3)
for v, lab in [(lo, f"10% of misses were\nbelow {lo:+.1f} PPG"), (hi, f"10% of misses were\nabove {hi:+.1f} PPG")]:
    ax.axvline(v, color=C[1], lw=2, zorder=4); ax.text(v + (0.4 if v > 0 else -0.4), ax.get_ylim()[1] * 0.85, lab, ha="left" if v > 0 else "right", fontsize=9.5, color=INK)
ax.set_xlabel("Actual minus projected 3-year PPG (1,011 drafted players 2010-23,\neach projected by a model that never saw his class)", color=MUTED, fontsize=9)
ax.set_ylabel("Players", color=MUTED); style(ax)
ax.set_title("Step 1-2: line up the model's past misses, find the cut points", loc="left", fontsize=11.5, fontweight="bold")
ax = axes[1]
ex = [("WR, projected 17.2 (a top pick)", 17.2), ("RB, projected 10.0", 10.0), ("TE, projected 5.0", 5.0)]
for k, (lab, f) in enumerate(ex):
    yk = 2 - k; ax.plot([max(f + lo, 0), f + hi], [yk, yk], color=C[0], lw=6, solid_capstyle="round", zorder=3)
    ax.scatter([f], [yk], s=70, color=INK, zorder=4)
    ax.text(f + hi + 0.4, yk, f"{max(f + lo, 0):.1f} to {f + hi:.1f} PPG", va="center", fontsize=10, color=INK)
ax.set_yticks([2, 1, 0], [e[0] for e in ex]); ax.set_xlim(0, 30); style(ax, "x")
ax.set_xlabel("PPG over NFL seasons 1-3 (dot = projection, bar = 80% range)", color=MUTED)
ax.set_title("Step 3: put the same cut points around every new projection", loc="left", fontsize=11.5, fontweight="bold")
title(fig, "How a conformal range is built (simplest version: one set of cut points for everyone)",
      "If future players are like past ones, the true value lands inside the bar 80% of the time. No bell curve assumed; the model can be anything.")
plt.tight_layout(rect=(0, 0, 1, 0.9)); plt.savefig("cf_plot_how_it_works.png", dpi=150); plt.close()

# ---------------- 2. tier sets: coverage and size, post-draft, 80%
s = pd.read_csv("out/cf_tier_summary.csv")
LAB = {("aps", "raw"): "No conformal: add tiers until\nthe odds reach the target", ("lac", "marginal"): "Conformal, simplest\n(1 - P(tier) score)",
       ("aps", "marginal"): "Conformal, adaptive\n(APS)", ("ord", "marginal"): "Conformal, adjacent\ntiers only (ordinal)",
       ("ord", "by_pos"): "Ordinal, one cut\nper position", ("lac", "by_tier"): "Label-conditional:\none cut per actual tier"}
fig, axes = plt.subplots(3, 1, figsize=(13, 13))
for j, (setn, sc, a) in enumerate([("post", "LOCO", .2), ("post", "Rolling", .2), ("pre", "LOCO", .05)]):
    ax = axes[j]; q = s[(s.set == setn) & (s.scheme == sc) & (s.alpha == a) & (s.model == "live")]
    x = np.arange(len(LAB)); vals = [q[(q.method == m) & (q.variant == v)] for (m, v) in LAB]
    ax.bar(x - .2, [v.coverage.iloc[0] for v in vals], .38, color=C[0], label="Coverage: all players", zorder=3)
    ax.bar(x + .2, [v.coverage_hits.iloc[0] for v in vals], .38, color=C[1], label="Coverage: players who reached a tier", zorder=3)
    for xi, v in zip(x, vals): ax.text(xi, 1.02, f"{v.avg_size.iloc[0]:.1f} tiers", ha="center", fontsize=8.5, color=INK)
    ax.axhline(1 - a, color=INK, lw=1.2, ls="--", zorder=4); ax.set_ylim(0, 1.1); ax.set_xticks(x, list(LAB.values()), fontsize=9, rotation=0)
    nm = {"post": "Post-draft (drafted players)", "pre": "Pre-draft (all college prospects)"}[setn]
    ax.set_title(f"{nm}, {sc}, target {int((1 - a) * 100)}%", loc="left", fontsize=10.5, fontweight="bold"); style(ax)
axes[0].set_ylabel("Share whose actual tier was inside the set", color=MUTED)
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, frameon=False)
fig.suptitle("Tier prediction sets: did the actual tier land inside the set?", x=0.01, ha="left", fontsize=13.5, fontweight="bold")
fig.text(0.01, 0.955, "Dashed line = promised rate; label above bars = average set size (of 4 tiers). Live tier odds, out of sample.\n'Simplest' keeps the promise overall mostly by saying 'Bench'; it misses most players who actually hit.", fontsize=9.5, color=MUTED, va="top")
plt.tight_layout(rect=(0, 0.04, 1, 0.94)); plt.savefig("cf_plot_tier_coverage.png", dpi=150); plt.close()

# ---------------- 3. tier sets by actual tier
a = pd.read_csv("out/cf_tier_by_actual.csv")
q = a[(a.set == "post") & (a.scheme == "LOCO") & (a.alpha == .2) & (a.model == "live")]
fig, ax = plt.subplots(figsize=(12, 5)); tiers = ["Elite", "Starter", "Flex", "Bench"]; keys = list(LAB)
w = 0.13
for j, (m, v) in enumerate(keys):
    vals = [q[(q.method == m) & (q.variant == v) & (q.actual == t)].coverage.iloc[0] for t in tiers]
    ax.bar(np.arange(4) + (j - 2.5) * w, vals, w * .92, color=C[j], label=LAB[(m, v)].replace("\n", " "), zorder=3)
ax.axhline(.8, color=INK, ls="--", lw=1.2); ax.set_xticks(range(4), [f"Actually {t}" for t in tiers]); style(ax)
ax.set_ylabel("Share covered", color=MUTED); ax.legend(frameon=False, fontsize=8.5, ncol=3, loc="lower center", bbox_to_anchor=(.5, -.32))
title(fig, "Who gets covered? Post-draft 80% tier sets split by the tier the player actually reached (LOCO)",
      "Only the label-conditional version covers ~80% of real Elite, Starter and Flex players; the others lean on the 76% who end up Bench.")
plt.tight_layout(rect=(0, 0, 1, 0.9)); plt.savefig("cf_plot_tier_by_actual.png", dpi=150); plt.close()

# ---------------- 4. tier set size vs how good the model thought the player was
b = pd.read_csv("out/cf_tier_by_pbin.csv")
order = ["(-0.001, 0.05]", "(0.05, 0.15]", "(0.15, 0.3]", "(0.3, 0.5]", "(0.5, 0.7]", "(0.7, 1.0]"]
nice = ["0-5%", "5-15%", "15-30%", "30-50%", "50-70%", "70-100%"]
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for ax, (m, v) in zip(axes, [("ord", "by_pos"), ("lac", "by_tier")]):
    q = b[(b.set == "post") & (b.scheme == "LOCO") & (b.alpha == .2) & (b.model == "live") & (b.method == m) & (b.variant == v)].set_index("p_any_bin").reindex(order)
    ax.bar(range(6), q.avg_size, color=C[0], zorder=3)
    for i, (sz, cv, n) in enumerate(zip(q.avg_size, q.coverage, q.n)): ax.text(i, sz + .06, f"covers {cv:.0%}\n(n={int(n)})", ha="center", fontsize=8.5)
    ax.set_xticks(range(6), nice); ax.set_ylim(0, 4.7); style(ax); ax.set_xlabel("Model's chance of any tier season (P(Elite, Starter or Flex))", color=MUTED)
    ax.set_title(LAB[(m, v)].replace("\n", " "), loc="left", fontsize=11, fontweight="bold")
axes[0].set_ylabel("Average number of tiers in the 80% set", color=MUTED)
title(fig, "Sure busts get a 1-tier set; anyone the model gives a real chance gets 3 of the 4 tiers",
      "Post-draft live odds, 80% sets, leave-one-class-out. That is the honest width of a rookie's outcome, not a flaw of the method.")
plt.tight_layout(rect=(0, 0, 1, 0.9)); plt.savefig("cf_plot_tier_set_size.png", dpi=150); plt.close()

# ---------------- 5. ranges: coverage and sharpness by method
s = pd.read_csv("out/cf_range_summary.csv")
ML = {"normal": "Bell curve\n(not conformal)", "abs": "Conformal,\none width", "abs_pos": "One width\nper position", "scaled": "Scaled by\nprojection",
      "scaled_asym": "Scaled,\nskew-aware", "band_asym": "Per projection\nfifth", "pos_band_asym": "Per position x\nprojection third", "cqr": "Quantile\nregression (CQR)"}
fig, axes = plt.subplots(2, 2, figsize=(15, 8.6))
for i, tg in enumerate(["ppg", "value"]):
    for j, sc in enumerate(["LOCO", "Past"]):
        ax = axes[i, j]; q = s[(s.target == tg) & (s.scheme == sc) & (s.alpha == .2)].set_index("method").reindex(list(ML))
        bars = ax.bar(range(len(ML)), q.coverage, color=[C[1] if m == "normal" else C[0] for m in ML], zorder=3)
        for k, (cv, wk, ub) in enumerate(zip(q.coverage, q.winkler, q.unbounded)):
            ax.text(k, min(.42, cv / 2), f"{cv:.0%}\n\nscore\n{wk:.1f}" + (f"\n\n{ub:.0%}\nopen" if ub > 0 else ""), ha="center", va="center", fontsize=8.5, color="white", fontweight="bold")
        ax.axhline(.8, color=INK, ls="--", lw=1.2); ax.set_ylim(0, 1.12); ax.set_xticks(range(len(ML)), list(ML.values()), fontsize=7.6); style(ax)
        nm = "Proj. PPG (live board column)" if tg == "ppg" else "Rookie value (live tier method)"
        ax.set_title(f"{nm}, {'leave-one-class-out' if sc == 'LOCO' else 'past classes only'}", loc="left", fontsize=10.5, fontweight="bold")
axes[0, 0].set_ylabel("Coverage of the 80% range", color=MUTED); axes[1, 0].set_ylabel("Coverage of the 80% range", color=MUTED)
title(fig, "80% ranges: coverage by method ('score' = interval score: width plus a penalty for each miss; lower is better)",
      "Every conformal method lands near 80%; the bell curve misses (78% PPG, 45-51% value). Value is fit on log(1 + value); 69% of rookies realize 0.")
plt.tight_layout(rect=(0, 0, 1, 0.9)); plt.savefig("cf_plot_range_coverage.png", dpi=150); plt.close()

# ---------------- 6. conditional coverage by projection band
b = pd.read_csv("out/cf_range_by_band.csv")
fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
for ax, tg, ms in [(axes[0], "ppg", ["normal", "abs", "scaled_asym", "pos_band_asym"]), (axes[1], "value", ["normal", "abs", "scaled_asym", "band_asym"])]:
    for j, m in enumerate(ms):
        q = b[(b.target == tg) & (b.scheme == "LOCO") & (b.alpha == .2) & (b.method == m)].sort_values("band")
        ax.plot(range(5), q.coverage, marker="o", lw=2, ms=8, color=C[[1, 0, 2, 4][j]], label=ML[m].replace("\n", " "))
    ax.axhline(.8, color=INK, ls="--", lw=1.2); ax.set_xticks(range(5), ["lowest fifth", "2nd", "3rd", "4th", "highest fifth"]); ax.set_ylim(0, 1.05); style(ax)
    ax.set_xlabel("Projection band (fifths of the projection)", color=MUTED); ax.legend(frameon=False, fontsize=9, loc="lower left")
    ax.set_title("Proj. PPG" if tg == "ppg" else "Rookie value", loc="left", fontsize=11, fontweight="bold")
axes[0].set_ylabel("Coverage of the 80% range", color=MUTED)
title(fig, "Covered on average is not covered for everyone: one-width ranges are too wide for low projections and too narrow for the top",
      "Leave-one-class-out. Giving each projection band (and position) its own cut points brings every band back to about 80%.")
plt.tight_layout(rect=(0, 0, 1, 0.9)); plt.savefig("cf_plot_range_by_band.png", dpi=150); plt.close()

# ---------------- 7. coverage class by class (what random variation around 80% looks like)
c1 = pd.read_csv("out/cf_tier_by_class.csv"); c2 = pd.read_csv("out/cf_range_by_class.csv")
series = [("Tier sets: ordinal, cut per position (post)", c1[(c1.set == "post") & (c1.scheme == "LOCO") & (c1.alpha == .2) & (c1.model == "live") & (c1.method == "ord") & (c1.variant == "by_pos")].rename(columns={"test_class": "class"})),
          ("Tier sets: label-conditional (post)", c1[(c1.set == "post") & (c1.scheme == "LOCO") & (c1.alpha == .2) & (c1.model == "live") & (c1.method == "lac") & (c1.variant == "by_tier")].rename(columns={"test_class": "class"})),
          ("Proj. PPG: per position x third", c2[(c2.target == "ppg") & (c2.scheme == "LOCO") & (c2.alpha == .2) & (c2.method == "pos_band_asym")]),
          ("Rookie value: per projection fifth", c2[(c2.target == "value") & (c2.scheme == "LOCO") & (c2.alpha == .2) & (c2.method == "band_asym")])]
fig, ax = plt.subplots(figsize=(13, 5))
n = 75; lo_b, hi_b = binom.ppf(.05, n, .8) / n, binom.ppf(.95, n, .8) / n
ax.axhspan(lo_b, hi_b, color="#efefef", zorder=0, label="90% of classes should land here by luck alone (n = 75, true rate 80%)")
for j, (lab, q) in enumerate(series): ax.plot(q["class"], q.coverage, marker="o", lw=2, ms=7, color=C[j], label=lab)
ax.axhline(.8, color=INK, ls="--", lw=1.2); ax.set_ylim(.55, 1.02); style(ax); ax.set_ylabel("Coverage within the class", color=MUTED)
ax.legend(frameon=False, fontsize=8.8, loc="lower left", ncol=2)
title(fig, "Class by class: the 80% promise holds on average, single classes wander from about 70% to 95%",
      "~75-80 drafted players per class, so luck alone moves a class's coverage by several points. Tier sets sit high (~90%): with only 4 tiers a set can't hold 'part' of a tier.")
plt.tight_layout(rect=(0, 0, 1, 0.9)); plt.savefig("cf_plot_coverage_by_class.png", dpi=150); plt.close()

# ---------------- 8. 2027 board: PPG ranges + tier sets, top 24 by mock pick
g = pd.read_csv("out/cf_2027_board.csv").dropna(subset=["proj_ppg3"]).sort_values("pick").head(24).iloc[::-1]
fig, ax = plt.subplots(figsize=(13, 9)); pc = {"QB": C[0], "RB": C[1], "WR": C[2], "TE": C[4]}
for k, (_, rw) in enumerate(g.iterrows()):
    ax.plot([rw.ppg80_low, rw.ppg80_high], [k, k], color=pc[rw.pos], lw=6, solid_capstyle="round", alpha=.85, zorder=3)
    ax.scatter([rw.proj_ppg3], [k], color=INK, s=30, zorder=4)
    ax.text(25.3, k, f"{rw.set80_ordinal}", va="center", fontsize=8.8, color=INK)
ax.set_yticks(range(len(g)), [f"{r.pos} {r['name']} (#{int(r.pick)}, {r.team})" for _, r in g.iterrows()], fontsize=8.8)
ax.set_xlim(0, 33); style(ax, "x"); ax.set_xlabel("PPG over NFL seasons 1-3: dot = live Proj. PPG, bar = 80% conformal range", color=MUTED)
ax.text(25.3, len(g) - .2, "80% tier set", fontsize=9, fontweight="bold", color=INK)
for p_, c_ in pc.items(): ax.plot([], [], color=c_, lw=6, label=p_)
ax.legend(frameon=False, loc="upper right", ncol=4, bbox_to_anchor=(1, 1.06))
title(fig, "2027 mock board (first 24 picks): what conformal ranges would show (illustration only, not on the site)",
      "Ranges calibrated on 2010-2023 drafted players' out-of-class misses, per position and projection third. Tier set = ordinal, cut per position.")
plt.tight_layout(rect=(0, 0, 1, 0.92)); plt.savefig("cf_plot_2027_board.png", dpi=150); plt.close()
print("charts done")

# ---------------- 9. same promise, smaller sets = sharper model: live vs Bayesian full pooling (PR #78)
s = pd.read_csv("out/cf_tier_summary.csv"); q = s[(s.method == "lac") & (s.variant == "by_tier")]
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for ax, setn in zip(axes, ["pre", "post"]):
    cells = [(sc, a) for sc in ["LOCO", "Rolling"] for a in [.2, .1, .05]]; x = np.arange(len(cells))
    for j, (m, lab) in enumerate([("live", "Live model"), ("hb", "Bayesian full pooling (PR #78)")]):
        v = [q[(q.set == setn) & (q.scheme == sc) & (q.alpha == a) & (q.model == m)].avg_size.iloc[0] for sc, a in cells]
        ax.bar(x + (j - .5) * .38, v, .36, color=C[j], label=lab, zorder=3)
        for xi, vi in zip(x, v): ax.text(xi + (j - .5) * .38, vi + .04, f"{vi:.1f}", ha="center", fontsize=8.5)
    ax.set_xticks(x, [f"{sc}\n{int((1 - a) * 100)}%" for sc, a in cells]); ax.set_ylim(0, 4.3); style(ax)
    ax.set_title("Pre-draft (all college prospects)" if setn == "pre" else "Post-draft (drafted players)", loc="left", fontsize=11, fontweight="bold")
axes[0].set_ylabel("Average tiers in the set (fewer = sharper)", color=MUTED); h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, frameon=False, loc="lower center", ncol=2)
title(fig, "Same coverage promise, smaller sets: conformal set size is a fair way to compare two models",
      "Label-conditional sets (every actual tier covered at the promised rate). Pre-draft Bayesian sets are 10-40% smaller; post-draft ties in LOCO, a bit smaller in rolling. Matches PR #78.")
plt.tight_layout(rect=(0, 0.06, 1, 0.9)); plt.savefig("cf_plot_model_sharpness.png", dpi=150); plt.close()
print("chart 9 done")
