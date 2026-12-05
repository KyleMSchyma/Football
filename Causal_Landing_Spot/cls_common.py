"""Shared helpers for the causal landing-spot study: propensity scores, matching, IPW, AIPW,
balance (standardized mean differences) and bootstrap."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression

RNG = np.random.default_rng(20261204)


def design(df, cols):
    """numeric matrix of confounders; position becomes dummy columns"""
    X = df[cols].copy()
    if "position" in cols:
        X = pd.get_dummies(X, columns=["position"], drop_first=True, dtype=float)
    return X.astype(float)


def pscore(X, t):
    m = LogisticRegression(C=1e6, max_iter=5000)
    Z = (X - X.mean()) / X.std().replace(0, 1)
    m.fit(Z, t)
    return m.predict_proba(Z)[:, 1]


def smd(x, t, w=None):
    """standardized mean difference (treated minus control) / pooled SD of the unweighted sample"""
    w = np.ones(len(x)) if w is None else w
    m1 = np.average(x[t == 1], weights=w[t == 1])
    m0 = np.average(x[t == 0], weights=w[t == 0])
    sd = np.sqrt((x[t == 1].var() + x[t == 0].var()) / 2)
    return (m1 - m0) / sd if sd > 0 else 0.0


def match_weights(ps, t, groups, caliper=0.2):
    """1:1 nearest-neighbour matching on logit(ps), with replacement, within `groups`
    (position), caliper = 0.2 SD of logit ps. Returns control weights (times used) and
    treated weights (1 if matched else 0) -> estimand is the ATT on matched treated."""
    lp = np.log(ps / (1 - ps))
    cal = caliper * lp.std()
    w = np.zeros(len(t))
    for g in np.unique(groups):
        idx = np.where(groups == g)[0]
        tr = idx[t[idx] == 1]
        co = idx[t[idx] == 0]
        if len(co) == 0:
            continue
        for i in tr:
            d = np.abs(lp[co] - lp[i])
            j = d.argmin()
            if d[j] <= cal:
                w[i] += 1
                w[co[j]] += 1
    return w


def ipw_weights(ps, t, trim=(0.05, 0.95)):
    """stabilized inverse-probability weights for the ATE; ps trimmed to [0.05, 0.95]"""
    ps = np.clip(ps, *trim)
    pt = t.mean()
    return np.where(t == 1, pt / ps, (1 - pt) / (1 - ps))


def estimates(df, tcol, ycol, xcols, binary_y=False):
    """naive, regression-adjusted, matched (ATT), IPW (ATE), AIPW (ATE). Returns dict."""
    d = df.dropna(subset=[tcol, ycol] + [c for c in xcols if c != "position"]).reset_index(drop=True)
    t = d[tcol].to_numpy().astype(int)
    y = d[ycol].to_numpy().astype(float)
    X = design(d, xcols)
    out = {"n": len(d), "n_treated": int(t.sum())}
    out["naive"] = y[t == 1].mean() - y[t == 0].mean()
    XT = X.assign(T=t)
    out["regression"] = LinearRegression().fit(XT, y).coef_[-1]
    ps = pscore(X, t)
    groups = d["position"].to_numpy() if "position" in d else np.zeros(len(d))
    mw = match_weights(ps, t, groups)
    out["matched"] = (np.average(y[t == 1], weights=mw[t == 1]) - np.average(y[t == 0], weights=mw[t == 0])
                      if mw[t == 0].sum() > 0 else np.nan)
    iw = ipw_weights(ps, t)
    out["ipw"] = np.average(y[t == 1], weights=iw[t == 1]) - np.average(y[t == 0], weights=iw[t == 0])
    # AIPW: outcome models fit separately in each arm, then augmented with IPW residuals
    m1 = LinearRegression().fit(X[t == 1], y[t == 1])
    m0 = LinearRegression().fit(X[t == 0], y[t == 0])
    mu1, mu0 = m1.predict(X), m0.predict(X)
    psc = np.clip(ps, 0.05, 0.95)
    out["aipw"] = np.mean(mu1 - mu0 + t * (y - mu1) / psc - (1 - t) * (y - mu0) / (1 - psc))
    out["_ps"], out["_t"], out["_mw"], out["_iw"], out["_X"], out["_d"] = ps, t, mw, iw, X, d
    return out


METHODS = ["naive", "regression", "matched", "ipw", "aipw"]


def bootstrap(df, tcol, ycol, xcols, reps=300, by="position"):
    """percentile 90% intervals: resample players within position"""
    vals = {m: [] for m in METHODS}
    d = df.dropna(subset=[tcol, ycol]).reset_index(drop=True)
    gidx = [np.where(d[by] == g)[0] for g in d[by].unique()]
    for _ in range(reps):
        ix = np.concatenate([RNG.choice(g, len(g), replace=True) for g in gidx])
        try:
            e = estimates(d.iloc[ix], tcol, ycol, xcols)
        except Exception:
            continue
        for m in METHODS:
            vals[m].append(e[m])
    return {m: (np.nanpercentile(v, 5), np.nanpercentile(v, 95), np.nanstd(v)) for m, v in vals.items()}
