"""Step 2: would a recalibration layer (fit out of sample) make the tier odds better? (Kyle 2026-12-04, research only.)

Recalibration = a second, tiny model that maps the model's odds to corrected odds. It never changes the ORDER of players
(both maps below only move up), only the numbers. Tested, one map per event (Elite / Starter+ / Flex+):
  shift      calibration-in-the-large: logit(new) = a + logit(old)            (1 number: fixes "too low/high on average")
  platt      Platt scaling: logit(new) = a + b logit(old)                      (2 numbers: also fixes "too extreme/timid")
  platt_pos  Platt per position                                                 (8 numbers)
  isotonic   isotonic regression: any staircase that only goes up             (free shape; needs lots of data)
After any map the three are forced to stay nested (Elite <= Starter+ <= Flex+).

Honesty: a map is always fit on predictions for OTHER data than it is scored on.
  Rolling (rookies)  test class Y in 2019-2023, map fit on rolling predictions of classes <= Y-3 (outcomes known by then)
  LOCO   (rookies)   test class Y in 2010-2023, map fit on the 13 other classes (uses later classes: an upper bound)
  Veterans           test season t in 2022-2025, map fit on the live blend's predictions for 2021..t-1
Scores: Brier per event, RPS (mean of the three Brier = ranked probability score), 4-outcome log loss, ECE.
Uncertainty: cluster bootstrap of (method - raw) RPS, 2,000 draws (draft classes for rookies, players for veterans).
Outputs: cal_recal_scores.csv, cal_recal_bootstrap.csv, cal_recal_maps.csv, plot_09, plot_10 (plot_08: cal_03_gain_chart.py).
Run: python3 cal_02_recalibrate.py   (numpy, pandas, matplotlib, scikit-learn)
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.isotonic import IsotonicRegression
from cal_common import *

rng = np.random.default_rng(20261204)
COLS = ["#257de0", "#f47230", "#00b894"]; INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
MCOL = dict(raw="#8a8a8a", shift="#6a4ce2", platt="#257de0", platt_pos="#00b894", isotonic="#f47230")
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbbb", "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})
METHODS = ["raw", "shift", "platt", "platt_pos", "isotonic"]
ISO_CLIP = 0.005


def fit_map(method, p, y, pos):
    if method == "shift":
        a = logit_fit(None, y, offset=lg(p))[0]; return lambda q, qp: sig(a + lg(q))
    if method == "platt":
        w = logit_fit(lg(p), y); return lambda q, qp: sig(w[0] + w[1] * lg(q))
    if method == "platt_pos":
        W = {k: logit_fit(lg(p[pos == k]), y[pos == k]) if y[pos == k].sum() >= 3 else np.array([0.0, 1.0]) for k in POS}
        return lambda q, qp: np.array([sig(W[k][0] + W[k][1] * lg(v)) for v, k in zip(q, qp)])
    if method == "isotonic":
        ir = IsotonicRegression(out_of_bounds="clip", y_min=ISO_CLIP, y_max=1 - ISO_CLIP).fit(p, y)
        return lambda q, qp: ir.predict(q)


def recalibrate(g, method, splits):
    """splits: list of (train mask, test mask). Returns cumulative odds for the tested rows (NaN elsewhere)."""
    C = g[["c1", "c2", "c3"]].values.copy(); out = np.full_like(C, np.nan); pos = g.position.values
    for tr, te in splits:
        if method == "raw": out[te] = C[te]; continue
        for j in range(3):
            y = (g.tier0.values[tr] <= j).astype(float)
            f = fit_map(method, C[tr, j], y, pos[tr]); out[te, j] = f(C[te, j], pos[te])
        out[te] = nest(out[te])
    return out


def score(C, t0):
    Y = np.stack([(t0 <= j).astype(float) for j in range(3)], 1); br = ((C - Y) ** 2).mean(0)
    return dict(brier_elite=br[0], brier_starter=br[1], brier_flex=br[2], rps=br.mean(), logloss=logloss4(C, t0),
                ece_elite=ece(C[:, 0], Y[:, 0]), ece_starter=ece(C[:, 1], Y[:, 1]), ece_flex=ece(C[:, 2], Y[:, 2]),
                slope_elite=cal_slope_intercept(C[:, 0], Y[:, 0])[1], slope_flex=cal_slope_intercept(C[:, 2], Y[:, 2])[1])


R = load_rookies(); V = load_veterans()
TASKS = []
for m in ["pre_pool", "pre_drafted", "slot", "post", "mixed"]:
    g = R[(R.model == m) & (R.scheme == "Rolling")].reset_index(drop=True); cl = g.cls.values
    TASKS.append((m, "Rolling", g, [(cl <= Y - 3, cl == Y) for Y in range(2019, 2024)]))
    g = R[(R.model == m) & (R.scheme == "LOCO")].reset_index(drop=True); cl = g.cls.values
    TASKS.append((m, "LOCO", g, [(cl != Y, cl == Y) for Y in range(2010, 2024)]))
g = V[V.model == "vet_blend_live"].reset_index(drop=True); cl = g.cls.values
TASKS.append(("vet_blend_live", "Rolling", g, [(cl < t, cl == t) for t in range(2022, 2026)]))

rows, brows, store = [], [], {}
for m, s, g, splits in TASKS:
    tested = np.zeros(len(g), bool)
    for _, te in splits: tested |= te
    outs = {k: recalibrate(g, k, splits) for k in METHODS}
    store[(m, s)] = (g[tested].reset_index(drop=True), {k: v[tested] for k, v in outs.items()})
    t0 = g.tier0.values[tested]; unit = (g.name.values if m.startswith("vet") else g.cls.values)[tested]
    for k in METHODS: rows.append(dict(model=m, scheme=s, method=k, n=int(tested.sum()), **score(outs[k][tested], t0)))
    # class (or player) bootstrap of RPS difference vs raw
    Y = np.stack([(t0 <= j).astype(float) for j in range(3)], 1)
    sq = {k: ((outs[k][tested] - Y) ** 2).mean(1) for k in METHODS}
    u = np.unique(unit); idx = {x: np.where(unit == x)[0] for x in u}
    draws = [np.concatenate([idx[x] for x in rng.choice(u, len(u), True)]) for _ in range(2000)]
    for k in METHODS[1:]:
        d = np.array([sq[k][ix].mean() - sq["raw"][ix].mean() for ix in draws])
        brows.append(dict(model=m, scheme=s, method=k, rps_raw=sq["raw"].mean(), rps_new=sq[k].mean(), diff=sq[k].mean() - sq["raw"].mean(),
                          pct=100 * (sq[k].mean() / sq["raw"].mean() - 1), lo=np.percentile(d, 2.5), hi=np.percentile(d, 97.5),
                          p_better=(d < 0).mean()))
S = pd.DataFrame(rows); BS = pd.DataFrame(brows)
S.round(5).to_csv(f"{HERE}/cal_recal_scores.csv", index=False); BS.round(5).to_csv(f"{HERE}/cal_recal_bootstrap.csv", index=False)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
print(S.round(4).to_string(index=False)); print(); print(BS.round(4).to_string(index=False))

# ---------------------------------------------------------------- maps fit on ALL data (what a live layer would look like)
maps = []
for m, s in [("pre_drafted", "LOCO"), ("mixed", "LOCO"), ("post", "LOCO"), ("vet_blend_live", "Rolling"), ("pre_pool", "LOCO")]:
    g = (V[V.model == m] if m.startswith("vet") else R[(R.model == m) & (R.scheme == s)])
    for j, e in enumerate(EV):
        y = (g.tier0.values <= j).astype(float); w = logit_fit(lg(g[f"c{j+1}"].values), y); a0 = logit_fit(None, y, offset=lg(g[f"c{j+1}"].values))[0]
        maps.append(dict(model=m, scheme=s, event=e, shift_a=a0, platt_a=w[0], platt_b=w[1]))
MP = pd.DataFrame(maps); MP.round(4).to_csv(f"{HERE}/cal_recal_maps.csv", index=False); print(); print(MP.round(3).to_string(index=False))

# plot 08 (gain vs raw, with CIs) is drawn from cal_recal_bootstrap.csv by cal_03_gain_chart.py

# ---------------------------------------------------------------- plot 09: before / after reliability for the cases that matter
def rel_ax(a, C, t0, j, label, col, nb=10):
    y = (t0 <= j).astype(float); p = C[:, j]; b = bins_equal_count(p, nb)
    xs = [p[b == k].mean() for k in np.unique(b)]; ys = [y[b == k].mean() for k in np.unique(b)]
    a.plot(xs, ys, "o-", c=col, ms=4, lw=1.6, label=label)


cases = [("pre_drafted", "LOCO", 2, "Pre-draft, drafted players, Flex+"), ("mixed", "Rolling", 0, "Mixed, strict rolling, Elite"),
         ("mixed", "LOCO", 0, "Mixed, LOCO, Elite"), ("vet_blend_live", "Rolling", 2, "Veteran blend, Flex+")]
f, ax = plt.subplots(1, 4, figsize=(16, 4.3))
for a, (m, s, j, t) in zip(ax, cases):
    g, outs = store[(m, s)]; t0 = g.tier0.values; lim = max(0.05, min(1, np.nanmax(outs["raw"][:, j]) * 1.05))
    a.plot([0, 1], [0, 1], ls="--", c="#999999", lw=1)
    for k in ["raw", "platt", "isotonic"]: rel_ax(a, outs[k], t0, j, k, MCOL[k])
    a.set_xlim(0, lim); a.set_ylim(0, lim); a.grid(color=GRID, lw=0.6); a.set_title(t, fontsize=9.5, color=INK)
    a.set_xlabel("Predicted (out-of-sample after any map)")
ax[0].set_ylabel("Actual"); ax[0].legend(frameon=False, fontsize=8.5)
f.suptitle("Before and after recalibration (each map fit on other classes / earlier seasons only)", fontsize=11, color=INK)
f.tight_layout(); f.savefig(f"{HERE}/plot_09_recal_before_after.png"); plt.close(f)

# ---------------------------------------------------------------- plot 10: the maps themselves (Platt vs isotonic, fit on all)
f, ax = plt.subplots(1, 3, figsize=(13.5, 4.2))
for a, (m, s, j, t) in zip(ax, [("pre_drafted", "LOCO", 2, "Pre-draft (drafted), Flex+"), ("mixed", "LOCO", 0, "Mixed, Elite"),
                                ("vet_blend_live", "Rolling", 2, "Veteran blend, Flex+")]):
    g = (V[V.model == m] if m.startswith("vet") else R[(R.model == m) & (R.scheme == s)]); p = g[f"c{j+1}"].values; y = (g.tier0.values <= j).astype(float)
    x = np.linspace(max(p.min(), 1e-3), p.max(), 300); w = logit_fit(lg(p), y)
    ir = IsotonicRegression(out_of_bounds="clip", y_min=ISO_CLIP, y_max=1 - ISO_CLIP).fit(p, y)
    a.plot([0, 1], [0, 1], ls="--", c="#999999", lw=1, label="no change")
    a.plot(x, sig(w[0] + w[1] * lg(x)), c=MCOL["platt"], lw=2, label=f"Platt (a={w[0]:.2f}, b={w[1]:.2f})")
    a.step(x, ir.predict(x), where="post", c=MCOL["isotonic"], lw=1.6, label="isotonic staircase")
    lim = min(1, p.max() * 1.05); a.set_xlim(0, lim); a.set_ylim(0, max(lim, ir.predict(x).max()) * 1.02)
    a.set_title(t, fontsize=10, color=INK); a.set_xlabel("Model's odds"); a.grid(color=GRID, lw=0.6); a.legend(fontsize=8, frameon=False)
ax[0].set_ylabel("Recalibrated odds")
f.suptitle("What a recalibration map looks like: Platt is a smooth 2-number curve, isotonic a free staircase", fontsize=11, color=INK)
f.tight_layout(); f.savefig(f"{HERE}/plot_10_maps.png"); plt.close(f)
