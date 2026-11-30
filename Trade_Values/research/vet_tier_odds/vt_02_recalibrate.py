"""M7 step 2: the engine-style odds (A) run low (predicted 25% -> 39% happened). Recalibrate them on earlier seasons only
(logistic: logit(obs) = a + b x logit(pred), one fit per cumulative event, refit each target season on all earlier
targets), and test a 50/50 blend with the last-finish baseline (B). Targets 2021-2025 (2019-2020 are the first
calibration data). Writes vt_scores2.csv and vt_results2.json.  Run: python3 vt_02_recalibrate.py <this folder>"""
import sys, json, numpy as np, pandas as pd
D = sys.argv[1].rstrip("/") + "/"
P = pd.read_csv(D + "vt_preds.csv"); P["p"] = P.p.map(lambda s: np.array([float(x) for x in s.split()]))
lg = lambda p: np.log(np.clip(p, 1e-4, 1-1e-4) / (1 - np.clip(p, 1e-4, 1-1e-4)))
sig = lambda z: 1 / (1 + np.exp(-z))
def fit(x, y, it=50):
    X = np.column_stack([np.ones_like(x), x]); w = np.array([0.0, 1.0])
    for _ in range(it):
        p = sig(X @ w); W = p * (1 - p) + 1e-9; g = X.T @ (y - p); H = (X * W[:, None]).T @ X + 1e-6*np.eye(2)
        w = w + np.linalg.solve(H, g)
    return w
A = P[P.method == "A_engine"].reset_index(drop=True); B = P[P.method == "B_last_finish"].reset_index(drop=True)
assert (A.name.values == B.name.values).all() and (A.target.values == B.target.values).all()
cumA = np.cumsum(np.stack(A.p.values), axis=1)[:, :3]; cumB = np.cumsum(np.stack(B.p.values), axis=1)[:, :3]; y = A.y.values
Ycum = np.stack([(y <= j).astype(float) for j in range(3)], axis=1)
cal = np.full_like(cumA, np.nan); coefs = {}
for t in range(2021, int(A.target.max()) + 1):
    tr, te = A.target.values < t, A.target.values == t
    coefs[t] = []
    for j in range(3):
        w = fit(lg(cumA[tr, j]), Ycum[tr, j]); coefs[t].append([round(float(w[0]), 3), round(float(w[1]), 3)])
        cal[te, j] = sig(w[0] + w[1] * lg(cumA[te, j]))
cal = np.maximum.accumulate(cal, axis=1)          # keep Elite <= Starter+ <= Flex+
blend = 0.5 * cal + 0.5 * cumB
keep = A.target.values >= 2021
def to4(c): return np.column_stack([c[:, 0], c[:, 1] - c[:, 0], c[:, 2] - c[:, 1], 1 - c[:, 2]]).clip(1e-6, 1)
def score(c, msk):
    br = ((c[msk] - Ycum[msk]) ** 2).mean(axis=0); p4 = to4(c[msk]); yy = y[msk]
    return {"n": int(msk.sum()), "brier_elite": round(float(br[0]), 4), "brier_starter_plus": round(float(br[1]), 4), "brier_flex_plus": round(float(br[2]), 4),
            "logloss": round(float(-np.mean(np.log(p4[np.arange(len(yy)), yy]))), 4)}
M = {"A_engine": cumA, "A_recal": cal, "B_last_finish": cumB, "D_blend": blend}
rows = []
for m, c in M.items():
    rows.append({"method": m, "pos": "ALL", "target": "2021-25", **score(c, keep)})
    for p in ["QB", "RB", "WR", "TE"]: rows.append({"method": m, "pos": p, "target": "2021-25", **score(c, keep & (A.pos.values == p))})
    for t in range(2021, int(A.target.max()) + 1): rows.append({"method": m, "pos": "ALL", "target": t, **score(c, A.target.values == t)})
SC = pd.DataFrame(rows); SC.to_csv(D + "vt_scores2.csv", index=False)
calib = {}
for m, c in M.items():
    calib[m] = {}
    for j, ev in enumerate(["elite", "starter_plus", "flex_plus"]):
        pr, yy = c[keep, j], Ycum[keep, j]; b = []
        for lo in np.arange(0, 1, 0.1):
            msk = (pr >= lo) & (pr < lo + 0.1 + (1e-9 if lo >= 0.89 else 0))
            if msk.sum(): b.append({"lo": round(float(lo), 1), "n": int(msk.sum()), "pred": round(float(pr[msk].mean()), 3), "obs": round(float(yy[msk].mean()), 3)})
        calib[m][ev] = b
# top-player examples, 2025 outcome season, blend
t = int(A.target.max()); idx = np.where(A.target.values == t)[0]; idx = idx[np.argsort(-A.value.values[idx])][:20]
ex = [{"name": A.name[i], "pos": A.pos[i], "value": int(A.value[i]), "p_blend": [round(float(x), 3) for x in to4(blend[i:i+1])[0]],
       "p_engine": [round(float(x), 3) for x in to4(cumA[i:i+1])[0]], "y": int(y[i])} for i in idx]
json.dump({"scores": rows, "calibration": calib, "coefs": coefs, "examples": ex}, open(D + "vt_results2.json", "w"), indent=1)
print(SC[SC.target == "2021-25"].to_string(index=False))
print(SC[(SC.pos == "ALL") & (SC.target != "2021-25")].pivot(index="target", columns="method", values="logloss"))
print(json.dumps(coefs))
