"""R34 step 4 (Kyle 11-29: why is the scoring part fitted on one week?): refit the scoring terms on every week of
2023-2026 (scoring_grid.csv: reference + 7 one-change scorings, 192 lineups, 65 weeks, rebuilt on the live method).
y = log r(variant) - log r(reference), same lineup and week; per-unit betas for half PPR, TE premium, pass-TD points,
first-down bonus. Checked leave-one-season-out: mean |log(#1 / reference-scoring #1-level)| i.e. |y - prediction| vs |y|
(no scoring terms) vs the one-week fit now in the branch. Writes la_scoring_multi.csv and la_scoring_loso.csv."""
import pandas as pd, numpy as np
G = pd.read_csv('../history_rebuild/scoring_grid.csv'); K = ['season', 'week', 'kind', 'teams', 'sf', 'rb', 'wr', 'te', 'flex']
ref = (G.ppr == 1) & (G.tep == 0) & (G.ptd == 4) & (G.fd == 0)
R = G[ref].set_index(K).r; V = G[~ref].copy(); V['y'] = np.log(V.r.values) - np.log(V.set_index(K).index.map(R).values)
V['half'] = (V.ppr == 0.5).astype(float); V['ptd4'] = V.ptd - 4; S = ['half', 'tep', 'ptd4', 'fd']
ONE = {'dynasty': dict(half=0.0675, tep=-0.0494, ptd4=-0.0119, fd=0.0757), 'redraft': dict(half=0.0355, tep=-0.0223, ptd4=-0.0035, fd=0.0599)}
def fit(d):   # no intercept: the reference scoring is 0
    return np.linalg.lstsq(d[S].values, d.y.values, rcond=None)[0]
out, lo = [], []
for kind, D in V.groupby('kind'):
    b = fit(D); out += [dict(kind=kind, term=t, beta=b[i], beta_one_week=ONE[kind][t]) for i, t in enumerate(S)]
    for s in sorted(D.season.unique()):
        tr, te = D[D.season != s], D[D.season == s]; bs = fit(tr); bo = np.array([ONE[kind][t] for t in S])
        lo.append(dict(kind=kind, season=s, none=np.abs(te.y).mean(), multi=np.abs(te.y - te[S].values @ bs).mean(), one_week=np.abs(te.y - te[S].values @ bo).mean()))
O = pd.DataFrame(out); L = pd.DataFrame(lo); O.to_csv('la_scoring_multi.csv', index=False); L.to_csv('la_scoring_loso.csv', index=False)
pd.set_option('display.width', 200); print(O.round(4).to_string()); print(L.round(4).to_string()); print(L.groupby('kind')[['none', 'multi', 'one_week']].mean().round(4))
