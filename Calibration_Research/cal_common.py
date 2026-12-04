"""Shared loaders and calibration maths for the tier-odds calibration study (Kyle 2026-12-04, research only).

Every probability here is a CUMULATIVE tier probability, one per "event":
  Elite      = top tier       (QB8 / RB8 / WR12 / TE6)
  Starter+   = top two tiers  (QB16 / RB16 / WR24 / TE12)
  Flex+      = any tier "hit" (QB24 / RB24 / WR36 / TE18)
Rookies: best season in NFL years 1-3.  Veterans: next season's finish.
"""
import os, numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
POS = ["QB", "RB", "WR", "TE"]
EV = ["Elite", "Starter+", "Flex+"]
CHOSEN = dict(QB="enet", RB="enet", WR="glm", TE="ens")     # live pre-draft model per position (as Classification_Metrics)
EPS = 1e-4


def lg(p):
    p = np.clip(p, EPS, 1 - EPS); return np.log(p / (1 - p))


def sig(z): return 1 / (1 + np.exp(-np.clip(z, -35, 35)))


def logit_fit(x, y, offset=None, it=60, ridge=1e-6):
    """Logistic regression y ~ a + b x (+ offset) by Newton-Raphson. x=None -> intercept only."""
    n = len(y); off = np.zeros(n) if offset is None else offset
    X = np.ones((n, 1)) if x is None else np.column_stack([np.ones(n), x])
    w = np.zeros(X.shape[1]);
    if x is not None: w[1] = 1.0
    for _ in range(it):
        p = sig(X @ w + off); W = p * (1 - p) + 1e-9
        H = (X * W[:, None]).T @ X + ridge * np.eye(X.shape[1]); g = X.T @ (y - p)
        step = np.linalg.solve(H, g); w = w + step
        if np.max(np.abs(step)) < 1e-9: break
    return w


def cal_slope_intercept(p, y):
    """Calibration slope b (y ~ a + b logit p; ideal 1) and calibration-in-the-large a0 (y ~ a0 + offset logit p; ideal 0)."""
    b = logit_fit(lg(p), y)[1]
    a0 = logit_fit(None, y, offset=lg(p))[0]
    return a0, b


def bins_equal_count(p, nb=10):
    """Bin index per row: equal-count bins on the forecast (ties kept together)."""
    r = pd.Series(p).rank(method="first").values
    return np.minimum((r - 1) * nb // len(p), nb - 1).astype(int)


def murphy(p, y, nb=10):
    """Brier = reliability - resolution + uncertainty (+ a small within-bin term because forecasts are binned)."""
    b = bins_equal_count(p, nb); ybar = y.mean(); n = len(y)
    rel = res = 0.0
    for k in np.unique(b):
        m = b == k; nk = m.sum(); fk = p[m].mean(); ok = y[m].mean()
        rel += nk * (fk - ok) ** 2; res += nk * (ok - ybar) ** 2
    return rel / n, res / n, ybar * (1 - ybar)


def ece(p, y, nb=10):
    b = bins_equal_count(p, nb); return sum((b == k).mean() * abs(p[b == k].mean() - y[b == k].mean()) for k in np.unique(b))


def metrics(p, y, nb=10):
    a0, b = cal_slope_intercept(p, y); rel, res, unc = murphy(p, y, nb)
    return dict(n=len(y), events=int(y.sum()), mean_pred=p.mean(), observed=y.mean(), ratio=p.mean() / max(y.mean(), 1e-9),
                brier=np.mean((p - y) ** 2), reliability=rel, resolution=res, uncertainty=unc,
                bss=1 - np.mean((p - y) ** 2) / max(unc, 1e-12), ece=ece(p, y, nb), cal_intercept=a0, cal_slope=b)


def nest(C):
    """Force Elite <= Starter+ <= Flex+ after any recalibration."""
    return np.maximum.accumulate(np.clip(C, EPS, 1 - EPS), axis=1)


def to4(C):
    return np.column_stack([C[:, 0], C[:, 1] - C[:, 0], C[:, 2] - C[:, 1], 1 - C[:, 2]]).clip(1e-6, 1)


def logloss4(C, tier0):
    """4-outcome log loss; tier0 = 0 Elite, 1 Starter, 2 Flex, 3 Bench/miss."""
    P = to4(C); return -np.mean(np.log(P[np.arange(len(tier0)), tier0]))


# ---------------------------------------------------------------- data sets
def load_rookies():
    """One long frame: model, scheme, position, class, name, tier0 (0..3), c1..c3 cumulative odds."""
    out = []
    for p in POS:
        d = pd.read_csv(f"{ROOT}/PreDraft_Model/pd_{p}_oof.csv"); m = CHOSEN[p]
        for sch in ("Rolling", "LOCO"):
            x = d[d.scheme == sch]
            base = pd.DataFrame(dict(scheme=sch, position=p, cls=x["class"].values, name=x.name.values,
                                     drafted=x.drafted.values, pick=x.pick.values, tier0=x.tier.values - 1,
                                     c1=x[f"p1_{m}"].values, c2=x[f"p2_{m}"].values, c3=x[f"p3_{m}"].values))
            out.append(base.assign(model="pre_pool"))
            out.append(base[base.drafted == 1].assign(model="pre_drafted"))
    for f, sch, tc in (("tn_rolling_player_odds.csv", "Rolling", "tier"), ("tn_player_odds.csv", "LOCO", "nfl_tier")):
        t = pd.read_csv(f"{ROOT}/PostDraft_Model/exp_top_n_vs_slot/{f}")
        for mdl, pre in (("slot", "s"), ("post", "q"), ("mixed", "m")):
            out.append(pd.DataFrame(dict(scheme=sch, position=t.position.values, cls=t["class"].values, name=t.name.values, drafted=1,
                                         pick=t.pick.values, tier0=t[tc].values - 1, c1=t[f"{pre}1"].values, c2=t[f"{pre}2"].values,
                                         c3=t[f"{pre}3"].values, model=mdl)))
    R = pd.concat(out, ignore_index=True)
    for k in ("c1", "c2", "c3"): R[k] = R[k].astype(float).clip(EPS, 1 - EPS)
    R["tier0"] = R.tier0.astype(int)
    return R


def load_veterans():
    """Veteran next-season odds, targets 2019-2025 (research/vet_tier_odds/vt_preds.csv) + the live blend rebuilt as in dv_16a:
    blend = 0.5 x engine recalibrated on EARLIER targets (Platt per cumulative event) + 0.5 x last-finish table; targets 2021+."""
    P = pd.read_csv(f"{ROOT}/Trade_Values/research/vet_tier_odds/vt_preds.csv")
    P["v"] = P.p.map(lambda s: np.array([float(x) for x in s.split()]))
    A = P[P.method == "A_engine"].reset_index(drop=True); B = P[P.method == "B_last_finish"].reset_index(drop=True)
    assert (A.name.values == B.name.values).all() and (A.target.values == B.target.values).all()
    cA = np.cumsum(np.stack(A.v.values), axis=1)[:, :3]; cB = np.cumsum(np.stack(B.v.values), axis=1)[:, :3]
    y = A.y.values.astype(int); Y = np.stack([(y <= j).astype(float) for j in range(3)], axis=1); tg = A.target.values
    cR = np.full_like(cA, np.nan)
    for t in range(2021, tg.max() + 1):
        tr, te = tg < t, tg == t
        for j in range(3):
            w = logit_fit(lg(cA[tr, j]), Y[tr, j]); cR[te, j] = sig(w[0] + w[1] * lg(cA[te, j]))
    cR = np.maximum.accumulate(cR, axis=1); cD = 0.5 * cR + 0.5 * cB
    rows = []
    for mdl, C in (("vet_engine_raw", cA), ("vet_engine_recal", cR), ("vet_last_finish", cB), ("vet_blend_live", cD)):
        rows.append(pd.DataFrame(dict(scheme="Rolling", position=A.pos.values, cls=tg, name=A.name.values, drafted=1, pick=np.nan,
                                      tier0=y, c1=C[:, 0], c2=C[:, 1], c3=C[:, 2], model=mdl, value=A.value.values)))
    V = pd.concat(rows, ignore_index=True); V = V[V.cls >= 2021].copy()
    for k in ("c1", "c2", "c3"): V[k] = V[k].clip(EPS, 1 - EPS)
    return V


LABEL = dict(pre_pool="Pre-draft (all college players)", pre_drafted="Pre-draft (drafted players only)", slot="Draft slot only",
             post="Post-draft", mixed="Mixed (site default)", vet_engine_raw="Veteran engine, raw",
             vet_engine_recal="Veteran engine, recalibrated", vet_last_finish="Veteran last-finish table",
             vet_blend_live="Veteran odds (live blend)")
