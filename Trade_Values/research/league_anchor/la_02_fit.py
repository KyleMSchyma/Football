"""R34 step 2: fit the league-specific anchor and check it out of sample.
c_L = ANCHOR_C x exp(sum_k beta_k (x_k - x_ref,k)), reference league (12 teams, SF, 2 RB / 3 WR / 1 TE, no flex, full PPR,
no TE premium, 4-pt pass TD, no first-down bonus) keeps exactly ANCHOR_C, so the reference board and every R output
for it are unchanged. Constant per league: week-to-week steadiness is exactly the same as live.
  lineup terms  (teams, SF, RB, WR, TE, FLEX): log r on the rebuilt 2018-2026 history (anchor_grid.csv), every season.
                Checked leave-one-season-out: league-median #1 spread in the held-out season, fixed vs fitted.
  scoring terms (half PPR, TE premium, pass-TD points, first-down bonus): log r on the 2026 week-11 preset grid
                (anchor_grid_2026_presets.csv), with lineup x week effects absorbed (deviation from the same lineup's
                reference-scoring r). Checked by fitting on half the lineup leagues and scoring the other half.
Writes la_coefficients.csv (what engine.js and dv_10 use), la_loso.csv, la_scoring_cv.csv, la_presets_top1.csv."""
import pandas as pd, numpy as np
AC = {'dynasty': 1.33, 'redraft': 1.31}
L = ['teams', 'sf', 'rb', 'wr', 'te', 'flex']; REF = dict(teams=12, sf=1, rb=2, wr=3, te=1, flex=0, ppr=1.0, tep=0.0, ptd=4, fd=0.0)
G = pd.read_csv('../history_rebuild/anchor_grid.csv'); P = pd.read_csv('../history_rebuild/anchor_grid_2026_presets.csv')
def ols(d, cols, y): X = np.column_stack([np.ones(len(d))] + [d[c] for c in cols]); return np.linalg.lstsq(X, y, rcond=None)[0]
coef, loso, cv = [], [], []
for kind in ['dynasty', 'redraft']:
    D = G[G.kind == kind].copy(); ac = AC[kind]
    # season-week fixed effect removed so the lineup terms are pure shape (the common level is what ANCHOR_C sets)
    D['y'] = np.log(D.r) - np.log(D.r).groupby([D.season, D.week]).transform('mean')
    b = ols(D, L, D.y.values)[1:]
    for s in sorted(D.season.unique()):
        tr, te = D[D.season != s], D[D.season == s]; bs = ols(tr, L, tr.y.values)[1:]
        c = ac * np.exp(sum(bs[i] * (te[k] - REF[k]) for i, k in enumerate(L)))
        for nm, cc in [('fixed', ac), ('fitted', c)]:
            med = (1e5 * te.r / cc).groupby([te[k] for k in L]).median()
            loso.append(dict(kind=kind, season=s, scheme=nm, league_med_p10=med.quantile(.1), league_med_p90=med.quantile(.9), width=med.quantile(.9) - med.quantile(.1),
                             min=med.min(), max=med.max()))
    Q = P[P.kind == kind].copy()
    ref_sc = (Q.ppr == 1) & (Q.tep == 0) & (Q.ptd == 4) & (Q.fd == 0)
    base = Q[ref_sc].set_index(L).r; Q['y'] = np.log(Q.r) - np.log(Q.set_index(L).index.map(base).values)
    Q['half'] = (Q.ppr == 0.5).astype(float); S = ['half', 'tep', 'ptd', 'fd']
    bsc = ols(Q, S, Q.y.values)[1:]
    lg = Q[L].drop_duplicates().reset_index(drop=True); rng = np.random.default_rng(3); idx = rng.permutation(len(lg)); A = lg.iloc[idx[:len(lg) // 2]]
    inA = Q.set_index(L).index.isin(pd.MultiIndex.from_frame(A))
    bA = ols(Q[inA], S, Q.y[inA].values); pr = bA[0] + sum(bA[1 + i] * Q.loc[~inA, k] for i, k in enumerate(S))
    cv.append(dict(kind=kind, sd_before=Q.y[~inA].std(), sd_after=(Q.y[~inA] - pr).std(), n_test=int((~inA).sum())))
    for i, k in enumerate(L): coef.append(dict(kind=kind, term=k, beta=b[i], ref=REF[k]))
    for i, k in enumerate(S): coef.append(dict(kind=kind, term=k, beta=bsc[i], ref=0.0 if k == 'half' else REF[k]))
    # presets at week 11: #1 by league, fixed vs fitted
    cfull = ac * np.exp(sum(b[i] * (Q[k] - REF[k]) for i, k in enumerate(L)) + sum(bsc[i] * (Q[k] - (0 if k == 'half' else REF[k])) for i, k in enumerate(S)))
    Q['top1_fixed'] = 1e5 * Q.r / ac; Q['top1_fitted'] = 1e5 * Q.r / cfull; Q['c'] = cfull
    Q[L + ['ppr', 'tep', 'ptd', 'fd', 'r', 'c', 'top1_fixed', 'top1_fitted']].assign(kind=kind).to_csv(f'la_presets_top1_{kind}.csv', index=False)
    print(kind, 'week-11 presets #1, fixed p5/p50/p95', np.percentile(Q.top1_fixed, [5, 50, 95]).round(-2), 'min/max', Q.top1_fixed.min().round(-2), Q.top1_fixed.max().round(-2))
    print(kind, '                  fitted p5/p50/p95', np.percentile(Q.top1_fitted, [5, 50, 95]).round(-2), 'min/max', Q.top1_fitted.min().round(-2), Q.top1_fitted.max().round(-2))
    print(kind, 'c range', round(cfull.min(), 3), round(cfull.max(), 3))
pd.DataFrame(coef).to_csv('la_coefficients.csv', index=False); Lo = pd.DataFrame(loso); Lo.to_csv('la_loso.csv', index=False); pd.DataFrame(cv).to_csv('la_scoring_cv.csv', index=False)
pd.set_option('display.width', 200)
print(pd.DataFrame(coef).round(4).to_string()); print(Lo.pivot_table(index=['kind', 'season'], columns='scheme', values='width').round(-2)); print(pd.DataFrame(cv).round(4))
