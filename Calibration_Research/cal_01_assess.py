"""Step 1: how well calibrated are the live tier odds? (Kyle 2026-12-04, research only; nothing live changes.)

Models (all honest, out-of-sample predictions already saved in the repo):
  pre_pool     pre-draft model on every draft-eligible college player (what the 2027 board shows)
  pre_drafted  the same raw pre-draft odds, drafted players only (known ~30% low there; pd_11 fixes it for pricing)
  slot         draft-slot-only baseline (logit on log pick)
  post         post-draft elastic net
  mixed        post + faller bump (site default "Adjusted")
  vet_*        veteran next-season odds: raw engine, engine recalibrated, last-finish table, live 50/50 blend (dv_16a)
Schemes: Rolling (rookies: trained on classes <= Y-3, test 2016-2023; veterans: targets 2021-2025)
         LOCO (rookies: leave one class out, 2010-2023; more data, slightly optimistic for mixed)
Outputs: cal_metrics.csv, cal_metrics_by_position.csv, cal_bins.csv, plots plot_*.png
Run: python3 cal_01_assess.py   (numpy, pandas, matplotlib)
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from cal_common import *

rng = np.random.default_rng(2026)
B = 1000
COLS = ["#257de0", "#f47230", "#00b894"]           # Elite, Starter+, Flex+ (validated categorical slots 1-3)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})

R = load_rookies(); V = load_veterans(); ALL = pd.concat([R, V], ignore_index=True)
SETS = [("pre_pool", "Rolling"), ("pre_pool", "LOCO"), ("pre_drafted", "Rolling"), ("pre_drafted", "LOCO"),
        ("slot", "Rolling"), ("slot", "LOCO"), ("post", "Rolling"), ("post", "LOCO"), ("mixed", "Rolling"), ("mixed", "LOCO"),
        ("vet_engine_raw", "Rolling"), ("vet_engine_recal", "Rolling"), ("vet_last_finish", "Rolling"), ("vet_blend_live", "Rolling")]


def boot_ci(g, j, stat):
    """Cluster bootstrap: rookies resample draft classes; veterans resample players (only 5 seasons)."""
    unit = g.name.values if g.model.iloc[0].startswith("vet") else g.cls.values
    u = np.unique(unit); idx = {k: np.where(unit == k)[0] for k in u}; out = []
    for _ in range(B):
        take = np.concatenate([idx[k] for k in rng.choice(u, len(u), True)])
        y = (g.tier0.values[take] <= j).astype(float)
        if y.sum() < 3 or y.sum() > len(y) - 3: continue
        v = stat(g[f"c{j+1}"].values[take], y)
        if np.isfinite(v) and abs(v) < 10: out.append(v)   # drop the rare draw where a tiny resample separates perfectly
    return np.percentile(out, [2.5, 97.5])


rows, prow, brows = [], [], []
for m, s in SETS:
    g = ALL[(ALL.model == m) & (ALL.scheme == s)]
    for j, e in enumerate(EV):
        p = g[f"c{j+1}"].values; y = (g.tier0.values <= j).astype(float); r = metrics(p, y)
        lo, hi = boot_ci(g, j, lambda p, y: cal_slope_intercept(p, y)[1]); r.update(slope_lo=lo, slope_hi=hi)
        lo, hi = boot_ci(g, j, lambda p, y: cal_slope_intercept(p, y)[0]); r.update(int_lo=lo, int_hi=hi)
        lo, hi = boot_ci(g, j, lambda p, y: ece(p, y)); r.update(ece_lo=lo, ece_hi=hi)
        rows.append(dict(model=m, scheme=s, event=e, **r))
        nb = 20 if m == "pre_pool" else 10; b = bins_equal_count(p, nb)
        for k in np.unique(b):
            mk = b == k; n = mk.sum(); o = y[mk].mean(); z = 1.96
            den = 1 + z * z / n; c = (o + z * z / (2 * n)) / den; h = z * np.sqrt(o * (1 - o) / n + z * z / (4 * n * n)) / den
            brows.append(dict(model=m, scheme=s, event=e, bin=k, n=n, mean_pred=p[mk].mean(), observed=o, lo=c - h, hi=c + h))
        for pos in POS:
            gp = g[g.position == pos]; yp = (gp.tier0.values <= j).astype(float)
            if yp.sum() < 3: continue
            rp = metrics(gp[f"c{j+1}"].values, yp, nb=5)
            lo, hi = boot_ci(gp, j, lambda p, y: cal_slope_intercept(p, y)[1])
            prow.append(dict(model=m, scheme=s, event=e, position=pos, slope_lo=lo, slope_hi=hi, **rp))
M = pd.DataFrame(rows); P = pd.DataFrame(prow); BN = pd.DataFrame(brows)
M.round(4).to_csv(f"{HERE}/cal_metrics.csv", index=False); P.round(4).to_csv(f"{HERE}/cal_metrics_by_position.csv", index=False)
BN.round(4).to_csv(f"{HERE}/cal_bins.csv", index=False)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
print(M[["model", "scheme", "event", "n", "mean_pred", "observed", "brier", "reliability", "resolution", "uncertainty", "bss", "ece",
         "cal_intercept", "int_lo", "int_hi", "cal_slope", "slope_lo", "slope_hi"]].round(3).to_string(index=False))


# ---------------------------------------------------------------- 0. concept chart (teaching, simulated on purpose)
def concept():
    x = np.linspace(0.01, 0.99, 200); f, ax = plt.subplots(1, 4, figsize=(13, 3.4), sharey=True)
    cases = [("Well calibrated", x, "Said 30% -> ~30% happened"),
             ("Too low (under-predicts)", sig(lg(x) + 0.8), "Said 30% -> ~49% happened\n(intercept above 0)"),
             ("Too extreme (over-confident)", sig(0.55 * lg(x)), "Highs too high, lows too low\n(slope below 1)"),
             ("Too timid (under-confident)", sig(1.6 * lg(x)), "Highs too low, lows too high\n(slope above 1)")]
    for a, (t, yv, note) in zip(ax, cases):
        a.plot([0, 1], [0, 1], ls="--", c="#999999", lw=1); a.plot(x, yv, c=COLS[0], lw=2)
        a.set_title(t, fontsize=10, color=INK); a.text(0.03, 0.83, note, fontsize=8.5, color=INK2, transform=a.transAxes)
        a.set_xlabel("What the model said"); a.set_xlim(0, 1); a.set_ylim(0, 1); a.grid(color=GRID, lw=0.6)
    ax[0].set_ylabel("What actually happened")
    f.suptitle("How to read a reliability diagram (illustration, not real data): the dashed line is perfect", fontsize=11, color=INK)
    f.tight_layout(); f.savefig(f"{HERE}/plot_00_concept.png"); plt.close(f)


concept()


# ---------------------------------------------------------------- 1. reliability diagrams
def reliability(models, scheme, fname, title, zoom=None):
    f, ax = plt.subplots(1, len(models), figsize=(4.1 * len(models), 4.4), squeeze=False); ax = ax[0]
    for a, m in zip(ax, models):
        g = ALL[(ALL.model == m) & (ALL.scheme == scheme)]; lim = zoom or 1.0
        a.plot([0, lim], [0, lim], ls="--", c="#999999", lw=1)
        for j, e in enumerate(EV):
            b = BN[(BN.model == m) & (BN.scheme == scheme) & (BN.event == e)]
            a.errorbar(b.mean_pred, b.observed, yerr=[b.observed - b.lo, b.hi - b.observed], fmt="o-", ms=4.5, lw=1.6, c=COLS[j],
                       elinewidth=0.8, capsize=0, label=e, alpha=0.95)
            mm = M[(M.model == m) & (M.scheme == scheme) & (M.event == e)].iloc[0]
            a.text(0.97, 0.05 + 0.075 * j, f"{e}: slope {mm.cal_slope:.2f}, ECE {mm.ece*100:.1f} pts", fontsize=7.5, color=INK2,
                   ha="right", transform=a.transAxes)
        a.set_xlim(0, lim); a.set_ylim(0, lim); a.grid(color=GRID, lw=0.6)
        a.set_title(f"{LABEL[m]}\n{scheme}, n={len(g)}", fontsize=9.5, color=INK); a.set_xlabel("Average predicted chance (bin)")
    ax[0].set_ylabel("Actual hit rate (bin, 95% CI)"); ax[0].legend(loc="upper left", frameon=False, fontsize=8.5)
    f.suptitle(title, fontsize=11, color=INK); f.tight_layout(); f.savefig(f"{HERE}/{fname}"); plt.close(f)


reliability(["pre_pool", "pre_drafted"], "LOCO", "plot_01_reliability_predraft.png",
            "Pre-draft odds: right on average for all college players, about 35% too low once a player is drafted", zoom=0.7)
reliability(["slot", "post", "mixed"], "Rolling", "plot_02_reliability_rookies_rolling.png",
            "Drafted rookies, strict rolling test 2016-2023 (model trained only on classes 3+ years older)")
reliability(["slot", "post", "mixed"], "LOCO", "plot_03_reliability_rookies_loco.png",
            "Drafted rookies, leave-one-class-out 2010-2023 (more data)")
reliability(["vet_engine_raw", "vet_last_finish", "vet_blend_live"], "Rolling", "plot_04_reliability_veterans.png",
            "Veteran next-season odds, seasons 2021-2025 (each season predicted from earlier seasons only)", zoom=0.8)


# ---------------------------------------------------------------- 2. slope / intercept dot-and-whisker
def forest(models, fname):
    f, ax = plt.subplots(1, 2, figsize=(12, 0.42 * len(models) * 3 + 1.6), sharey=True)
    lab, yy = [], 0
    for m, s in models:
        for j, e in enumerate(EV):
            r = M[(M.model == m) & (M.scheme == s) & (M.event == e)].iloc[0]
            ax[0].errorbar(r.cal_intercept, yy, xerr=[[r.cal_intercept - r.int_lo], [r.int_hi - r.cal_intercept]], fmt="o", c=COLS[j], ms=5, lw=1.4)
            ax[1].errorbar(r.cal_slope, yy, xerr=[[r.cal_slope - r.slope_lo], [r.slope_hi - r.cal_slope]], fmt="o", c=COLS[j], ms=5, lw=1.4)
            lab.append(f"{LABEL[m]} ({s}) - {e}"); yy -= 1
        yy -= 0.6
    ys = [y for y in np.arange(0, yy, -1)]
    pos = []; yy = 0
    for m, s in models:
        for j in range(3): pos.append(yy); yy -= 1
        yy -= 0.6
    ax[0].set_yticks(pos); ax[0].set_yticklabels(lab, fontsize=8)
    ax[0].axvline(0, c="#999999", ls="--", lw=1); ax[1].axvline(1, c="#999999", ls="--", lw=1)
    ax[0].set_title("Calibration-in-the-large (ideal 0)\nabove 0 = odds too LOW on average", fontsize=10, color=INK)
    ax[1].set_title("Calibration slope (ideal 1)\nbelow 1 = too extreme, above 1 = too timid", fontsize=10, color=INK)
    for a in ax: a.grid(axis="x", color=GRID, lw=0.6)
    f.tight_layout(); f.savefig(f"{HERE}/{fname}"); plt.close(f)


forest([("pre_pool", "LOCO"), ("pre_drafted", "LOCO"), ("slot", "Rolling"), ("post", "Rolling"), ("mixed", "Rolling"),
        ("slot", "LOCO"), ("post", "LOCO"), ("mixed", "LOCO"), ("vet_engine_raw", "Rolling"), ("vet_blend_live", "Rolling")],
       "plot_05_slope_intercept.png")


# ---------------------------------------------------------------- 3. Brier decomposition
def decomp(fname):
    sets = [("pre_pool", "LOCO"), ("pre_drafted", "LOCO"), ("slot", "LOCO"), ("post", "LOCO"), ("mixed", "LOCO"),
            ("slot", "Rolling"), ("post", "Rolling"), ("mixed", "Rolling"), ("vet_engine_raw", "Rolling"), ("vet_blend_live", "Rolling")]
    f, ax = plt.subplots(1, 3, figsize=(14, 4.8), sharey=True)
    for a, e in zip(ax, EV):
        d = pd.DataFrame([M[(M.model == m) & (M.scheme == s) & (M.event == e)].iloc[0] for m, s in sets])
        y = np.arange(len(d))[::-1]
        a.barh(y + 0.2, d.resolution / d.uncertainty, height=0.38, color="#00b894", label="Resolution (sorting skill, higher = better)")
        a.barh(y - 0.2, d.reliability / d.uncertainty, height=0.38, color="#ec4647", label="Reliability error (miscalibration, lower = better)")
        for yi, (rs, rl) in zip(y, zip(d.resolution / d.uncertainty, d.reliability / d.uncertainty)):
            a.text(rs + 0.005, yi + 0.2, f"{rs:.2f}", va="center", fontsize=7.5, color=INK2)
            a.text(rl + 0.005, yi - 0.2, f"{rl:.3f}", va="center", fontsize=7.5, color=INK2)
        a.set_title(e, fontsize=10, color=INK); a.set_xlabel("Share of the 'know-nothing' Brier score"); a.grid(axis="x", color=GRID, lw=0.6)
        a.set_yticks(y); a.set_yticklabels([f"{LABEL[m]} ({s})" for m, s in sets], fontsize=8)
    h, l = ax[0].get_legend_handles_labels(); f.legend(h, l, loc="lower center", ncol=2, fontsize=8.5, frameon=False)
    f.suptitle("Brier score split into sorting skill (resolution) and miscalibration (reliability). Skill = resolution - reliability",
               fontsize=11, color=INK)
    f.tight_layout(rect=(0, 0.06, 1, 1)); f.savefig(f"{HERE}/{fname}"); plt.close(f)


decomp("plot_06_brier_decomposition.png")


# ---------------------------------------------------------------- 4. by position (slope + average ratio)
def by_pos(fname, sets):
    f, ax = plt.subplots(len(sets), 2, figsize=(12, 2.7 * len(sets)), squeeze=False)
    for i, (m, s) in enumerate(sets):
        d = P[(P.model == m) & (P.scheme == s)]
        for j, e in enumerate(EV):
            x = d[d.event == e]; xi = np.array([POS.index(p) for p in x.position]) + (j - 1) * 0.22
            ax[i, 0].bar(xi, x.ratio, width=0.2, color=COLS[j], label=e)
            ax[i, 1].errorbar(xi, x.cal_slope, yerr=[x.cal_slope - x.slope_lo, (x.slope_hi - x.cal_slope).clip(0)], fmt="o", c=COLS[j], ms=4.5, lw=1.2)
        ax[i, 0].axhline(1, c="#999999", ls="--", lw=1); ax[i, 1].axhline(1, c="#999999", ls="--", lw=1)
        ax[i, 0].set_ylabel(f"{LABEL[m]}\n({s})", fontsize=8.5); ax[i, 1].set_ylim(0, 3)
        for a in ax[i]: a.set_xticks(range(4)); a.set_xticklabels(POS); a.grid(axis="y", color=GRID, lw=0.6)
    ax[0, 0].set_title("Average predicted / actual rate (1 = right on average)", fontsize=10, color=INK)
    ax[0, 1].set_title("Calibration slope by position (1 = right spread; 95% CI)", fontsize=10, color=INK)
    ax[0, 0].legend(fontsize=8, frameon=False, ncol=3)
    f.tight_layout(); f.savefig(f"{HERE}/{fname}"); plt.close(f)


by_pos("plot_07_by_position.png", [("pre_pool", "LOCO"), ("pre_drafted", "LOCO"), ("post", "LOCO"), ("mixed", "LOCO"),
                                    ("mixed", "Rolling"), ("vet_blend_live", "Rolling")])
print("\nby position (selected):")
print(P[P.model.isin(["mixed", "pre_pool", "vet_blend_live"])][["model", "scheme", "event", "position", "n", "events", "mean_pred", "observed",
      "ratio", "cal_slope", "slope_lo", "slope_hi", "ece"]].round(3).to_string(index=False))
