"""Plot 08: change in ranked probability score from each out-of-sample recalibration map vs the model as it is.
Reads cal_recal_bootstrap.csv (cal_02). Run: python3 cal_03_gain_chart.py"""
import pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from cal_common import HERE, LABEL
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
MCOL = dict(shift="#6a4ce2", platt="#257de0", platt_pos="#00b894", isotonic="#f47230")
MLAB = dict(shift="Shift only (1 number)", platt="Platt (2 numbers)", platt_pos="Platt per position (8 numbers)", isotonic="Isotonic (free staircase)")
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbbb", "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})
BS = pd.read_csv(f"{HERE}/cal_recal_bootstrap.csv")
order = [("pre_pool", "Rolling"), ("pre_pool", "LOCO"), ("pre_drafted", "Rolling"), ("pre_drafted", "LOCO"), ("slot", "Rolling"), ("slot", "LOCO"),
         ("post", "Rolling"), ("post", "LOCO"), ("mixed", "Rolling"), ("mixed", "LOCO"), ("vet_blend_live", "Rolling")]
LO, HI = -6, 14
f, ax = plt.subplots(figsize=(11, 7.8)); yy = 0; ticks, labs = [], []
for m, s in order:
    for i, k in enumerate(MCOL):
        r = BS[(BS.model == m) & (BS.scheme == s) & (BS.method == k)].iloc[0]; y = yy - i * 0.2
        c, lo, hi = [100 * v / r.rps_raw for v in (r["diff"], r.lo, r.hi)]
        if c > HI:
            ax.annotate(f"{c:+.0f}% (off scale)", (HI, y), xytext=(HI - 4.6, y), fontsize=7.5, color=MCOL[k], va="center",
                        arrowprops=dict(arrowstyle="->", color=MCOL[k], lw=1)); continue
        ax.errorbar(c, y, xerr=[[c - lo], [min(hi, HI) - c]], fmt="o", c=MCOL[k], ms=5, lw=1.3, label=MLAB[k] if (m, s) == order[0] else None)
    ticks.append(yy - 0.3); labs.append(f"{LABEL[m]} ({s})"); yy -= 1.2
ax.axvline(0, c="#999999", ls="--", lw=1); ax.set_yticks(ticks); ax.set_yticklabels(labs, fontsize=8.5); ax.set_xlim(LO, HI)
ax.set_xlabel("Change in ranked probability score vs the odds as they are (%, 95% class bootstrap CI)\nleft of 0 = the map helps, right of 0 = it hurts")
ax.grid(axis="x", color=GRID, lw=0.6); ax.legend(title="Out-of-sample recalibration map", fontsize=8.5, frameon=False, loc="lower right")
ax.set_title("No recalibration map beats the odds as they are by a clear margin; the free-shape and per-position maps usually hurt",
             fontsize=10.5, color=INK)
f.tight_layout(); f.savefig(f"{HERE}/plot_08_recal_gain.png"); plt.close(f)
