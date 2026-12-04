# Conformal RANGES for rookie projections (regression), checked out of sample on past classes.
#   usage: python3 cf_02_ranges.py      (writes out/cf_range_*.csv)
#
# Two projections:
#   ppg   : the LIVE "Proj. PPG" board column (pd_13: elastic net, PPR points per game over NFL seasons 1-3, mixed version),
#           out-of-class projections for 2010-2023 drafted QB/RB/WR/TE with 1+ NFL game (PostDraft_Model/pd_post_proj_ppg.csv)
#   value : the LIVE rookie value (dv_13 tier method) vs realized value (discounted points over replacement, seasons to
#           2025), 2016-2022 drafted players, out of class (data/rookie_value_backtest.csv, from the points-projection
#           research PR #33). Value is done on the log(1 + value) scale (69% of rookies realize 0) and turned back.
# Range methods (all give [low, high] for a stated level, e.g. 80%):
#   normal    : NOT conformal. projection +/- z x SD of past errors (assumes bell-shaped, same-size errors for everyone)
#   abs       : split conformal, one width for everyone (quantile of |error|)
#   abs_pos   : same, one width per position (Mondrian)
#   scaled    : normalized conformal: error divided by an expected error size that grows with the projection
#               (|error| ~ a + b x projection + position, fit on the calibration classes), so better players get wider ranges
#   scaled_asym: scaled, but the low side and high side get their own quantiles (alpha/2 each): handles skew
#   band_asym : Mondrian by projection band (fifths of the calibration projections), low and high side quantiles per band
#   pos_band_asym: Mondrian by position x projection third, low and high side quantiles per cell
#   cqr       : conformalized quantile regression: fit 10th / 90th percentile lines on half the calibration classes,
#               then widen (or narrow) them by the conformal quantile of their misses on the other half
# Designs: LOCO (calibrate on every other class) and Past (calibrate on earlier classes only, strict).
import numpy as np, pandas as pd, warnings
from statsmodels.regression.quantile_regression import QuantReg
from scipy.stats import norm
from cf_common import qhat
warnings.filterwarnings("ignore")


def load(which):
    if which == "ppg":
        d = pd.read_csv("../PostDraft_Model/pd_post_proj_ppg.csv")
        d = d[(d.source == "out-of-class") & (d.games_3yr > 0) & d.actual_ppg3.notna()]
        return pd.DataFrame({"pos": d.position, "class": d["class"], "pick": d.pick, "name": d.name, "pred": d.proj_ppg3_mixed,
                             "y": d.actual_ppg3, "games": d.games_3yr}).reset_index(drop=True)
    d = pd.read_csv("data/rookie_value_backtest.csv")
    return pd.DataFrame({"pos": d.pos, "class": d["class"], "pick": d.pick, "name": d.name, "pred": d.tier_live,
                         "y": d.realized, "games": np.nan}).reset_index(drop=True)


def design(df):
    X = pd.DataFrame({"c": 1.0, "f": df.f.values, "f2": df.f.values ** 2})
    for p in ["RB", "WR", "TE"]: X[p] = (df.pos.values == p).astype(float)
    return X.values


def intervals(cal, te, a, method):
    """cal/te have columns f (projection on the working scale), t (outcome on the working scale), pos, class."""
    r = cal.t.values - cal.f.values; f = te.f.values
    if method == "normal":
        z = norm.ppf(1 - a / 2); s = r.std(ddof=1); return f - z * s, f + z * s
    if method == "abs":
        q = qhat(np.abs(r), a); return f - q, f + q
    if method == "abs_pos":
        lo = np.empty(len(te)); hi = np.empty(len(te))
        for p in te.pos.unique():
            i = te.pos.values == p; q = qhat(np.abs(r[cal.pos.values == p]), a); lo[i] = f[i] - q; hi[i] = f[i] + q
        return lo, hi
    if method in ("scaled", "scaled_asym"):
        # expected size of the miss: least squares of |error| on projection + position (2-5 parameters, little overfit)
        Xc = design(cal); b = np.linalg.lstsq(Xc[:, [0, 1, 3, 4, 5]], np.abs(r), rcond=None)[0]
        sig = lambda d: np.maximum(design(d)[:, [0, 1, 3, 4, 5]] @ b, 0.25 * np.abs(r).mean())
        sc, st = sig(cal), sig(te); u = r / sc
        if method == "scaled":
            q = qhat(np.abs(u), a); return f - q * st, f + q * st
        ql = qhat(-u, a / 2); qh = qhat(u, a / 2); return f - ql * st, f + qh * st
    if method == "band_asym":
        # Mondrian by projection band: cut points = fifths of the calibration projections; each band gets its own
        # low-side and high-side error quantiles (alpha/2 each), so top projections get a range built from top projections
        cuts = np.quantile(cal.f.values, [.2, .4, .6, .8]); bc = np.searchsorted(cuts, cal.f.values); bt = np.searchsorted(cuts, f)
        lo = np.empty(len(te)); hi = np.empty(len(te))
        for k in range(5):
            i = bt == k; rk = r[bc == k]
            if i.any(): lo[i] = f[i] - qhat(-rk, a / 2); hi[i] = f[i] + qhat(rk, a / 2)
        return lo, hi
    if method == "pos_band_asym":
        # Mondrian by position x projection third (fewer bands so each cell keeps ~25+ calibration players)
        lo = np.empty(len(te)); hi = np.empty(len(te))
        for p in te.pos.unique():
            cp = cal.pos.values == p; tp = te.pos.values == p
            cuts = np.quantile(cal.f.values[cp], [1 / 3, 2 / 3]); bc = np.searchsorted(cuts, cal.f.values[cp]); bt = np.searchsorted(cuts, f[tp])
            rp = r[cp]; ix = np.where(tp)[0]
            for k in range(3):
                i = ix[bt == k]; rk = rp[bc == k]
                if len(i): lo[i] = f[i] - qhat(-rk, a / 2); hi[i] = f[i] + qhat(rk, a / 2)
        return lo, hi
    if method == "cqr":
        cls = np.sort(cal["class"].unique()); A = np.isin(cal["class"].values, cls[::2]); B = ~A
        fa = cal[A]; fb = cal[B]
        mlo = QuantReg(fa.t.values, design(fa)).fit(q=a / 2, max_iter=5000); mhi = QuantReg(fa.t.values, design(fa)).fit(q=1 - a / 2, max_iter=5000)
        lb, hb = mlo.predict(design(fb)), mhi.predict(design(fb))
        E = np.maximum(lb - fb.t.values, fb.t.values - hb); Q = qhat(E, a)
        return mlo.predict(design(te)) - Q, mhi.predict(design(te)) + Q
    raise ValueError(method)


METHODS = ["normal", "abs", "abs_pos", "scaled", "scaled_asym", "band_asym", "pos_band_asym", "cqr"]
rows = []
for which in ["ppg", "value"]:
    d = load(which)
    if which == "ppg": d["f"], d["t"] = d.pred, d.y
    else: d["f"], d["t"] = np.log1p(d.pred), np.log1p(d.y)
    back = (lambda v: np.maximum(v, 0)) if which == "ppg" else (lambda v: np.maximum(np.expm1(v), 0))
    classes = sorted(d["class"].unique())
    for scheme in ["LOCO", "Past"]:
        for t in classes:
            te = d[d["class"] == t]; cal = d[d["class"] != t] if scheme == "LOCO" else d[d["class"] < t]
            if cal["class"].nunique() < 2: continue
            for a in [0.2, 0.1]:
                for m in METHODS:
                    lo, hi = intervals(cal, te, a, m); lo, hi = back(lo), back(hi)
                    y = te.y.values
                    rows.append(pd.DataFrame({"target": which, "scheme": scheme, "alpha": a, "method": m, "class": t, "pos": te.pos.values,
                                              "pick": te.pick.values, "name": te.name.values, "pred": te.pred.values, "y": y, "games": te.games.values,
                                              "lo": lo, "hi": hi, "covered": (y >= lo - 1e-9) & (y <= hi + 1e-9), "width": hi - lo,
                                              "below": y < lo - 1e-9, "above": y > hi + 1e-9,
                                              "winkler": (hi - lo) + (2 / a) * np.maximum(lo - y, 0) + (2 / a) * np.maximum(y - hi, 0)}))
R = pd.concat(rows, ignore_index=True)
# too few calibration players in a cell -> conformal honestly says "no finite range" (inf). Count those, and average the
# widths of the finite ranges only.
R["unbounded"] = ~np.isfinite(R.width); R.loc[R.unbounded, ["width", "winkler"]] = np.nan
R.to_csv("out/cf_range_players.csv.gz", index=False)
key = ["target", "scheme", "alpha", "method"]
S = R.groupby(key).agg(n=("covered", "size"), coverage=("covered", "mean"), below=("below", "mean"), above=("above", "mean"),
                       avg_width=("width", "mean"), median_width=("width", "median"), winkler=("winkler", "mean"),
                       unbounded=("unbounded", "mean")).reset_index()
cc = R.groupby(key + ["class"]).covered.mean().groupby(key)
S["worst_class"] = cc.min().values; S["best_class"] = cc.max().values
S.round(4).to_csv("out/cf_range_summary.csv", index=False)
R.groupby(key + ["pos"]).agg(n=("covered", "size"), coverage=("covered", "mean"), avg_width=("width", "mean")).reset_index().round(4).to_csv("out/cf_range_by_pos.csv", index=False)
# conditional coverage by projection band (fifths of the projection within the target)
R["band"] = R.groupby(["target", "scheme", "alpha", "method"]).pred.transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=["1 lowest", "2", "3", "4", "5 highest"]))
R.groupby(key + ["band"]).agg(n=("covered", "size"), coverage=("covered", "mean"), avg_width=("width", "mean"), avg_pred=("pred", "mean")).reset_index().round(4).to_csv("out/cf_range_by_band.csv", index=False)
R.groupby(key + ["class"]).agg(n=("covered", "size"), coverage=("covered", "mean"), avg_width=("width", "mean")).reset_index().round(4).to_csv("out/cf_range_by_class.csv", index=False)
pd.set_option("display.width", 250)
print(S.round(3).to_string(index=False))
