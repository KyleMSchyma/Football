"""R34 (Kyle 2026-11-29): a league-specific 100k anchor so the #1 player sits near 100k in every league.
Data: ../history_rebuild/anchor_grid.csv (rebuilt history on the live method, 2018-2026, 192 lineup leagues, reference
scoring), r = #1 raw / top-10 mean raw. With 100k = c x top-10 mean, the #1 shows 100k x r / c.
Schemes (all keep the 12-team SF 2/3/1 no-flex reference league at ANCHOR_C = 1.33 / 1.31, so R parity holds):
  fixed     c = ANCHOR_C for every league (live)
  lookup    c_L = ANCHOR_C x mean r_L / mean r_ref, means over the fit seasons (a 192-row table)
  model     c_L = ANCHOR_C x exp(f(settings) - f(ref)), f linear in teams, SF, RB, WR, TE, flex on log r (fit seasons)
  weekly    c_L,t = ANCHOR_C x r_L,t / r_ref,t (this week's shape, no history needed)
Fit on 2018-2022, scored on 2023-2026. Scores: median |#1 - 100k| (all leagues and weeks), spread of league median #1
(structural bias: p10-p90 across leagues), and steadiness: share of weeks the scale (c x top-10 mean) rises 10%+, which
pushes every value in that league down."""
import pandas as pd, numpy as np
G = pd.read_csv('../history_rebuild/anchor_grid.csv')
AC = {'dynasty': 1.33, 'redraft': 1.31}
K = ['teams', 'sf', 'rb', 'wr', 'te', 'flex']
G['ref'] = (G.teams == 12) & (G.sf == 1) & (G.rb == 2) & (G.wr == 3) & (G.te == 1) & (G.flex == 0)
G = G.sort_values(['kind'] + K + ['season', 'week'])
fit = G.season <= 2022; test = G.season >= 2023
rows, tabs = [], []
for kind, D in G.groupby('kind'):
    D = D.copy(); ac = AC[kind]
    ref = D[D.ref].set_index(['season', 'week']).r
    mr = D[fit[D.index]].groupby(K).r.mean(); mref = mr.loc[(12, 1, 2, 3, 1, 0)]
    # linear model on log r (fit seasons)
    F = D[fit[D.index]]; Xf = np.column_stack([np.ones(len(F))] + [F[k] for k in K]); beta = np.linalg.lstsq(Xf, np.log(F.r), rcond=None)[0]
    fx = lambda d: np.column_stack([np.ones(len(d))] + [d[k] for k in K]) @ beta
    xref = np.array([1, 12, 1, 2, 3, 1, 0]) @ beta
    C = {'fixed': pd.Series(ac, index=D.index),
         'lookup': pd.Series(ac * D.set_index(K).index.map(mr).values / mref, index=D.index),
         'model': pd.Series(ac * np.exp(fx(D) - xref), index=D.index),
         'weekly': pd.Series(ac * D.r.values / D.set_index(['season', 'week']).index.map(ref).values, index=D.index)}
    tabs.append(pd.DataFrame({'kind': kind, 'term': ['const'] + K, 'beta': beta}))
    for s, c in C.items():
        d = D.assign(c=c.values, top1=1e5 * D.r / c.values, scale=c.values * D.top10_mean_raw)
        d['dscale'] = d.groupby(K + ['season']).scale.transform(lambda x: x / x.shift())
        t = d[test[d.index]]
        lm = t.groupby(K).top1.median()
        rows.append(dict(kind=kind, scheme=s, med_abs_top1_dev=np.median(np.abs(t.top1 - 1e5)), league_med_p10=lm.quantile(.1), league_med_p90=lm.quantile(.9),
                         league_med_min=lm.min(), league_med_max=lm.max(), scale_up10=(t.dscale > 1.10).mean(), mean_abs_dlog_scale=np.abs(np.log(t.dscale)).mean()))
R = pd.DataFrame(rows); R.to_csv('la_backtest.csv', index=False); pd.concat(tabs).to_csv('la_model_betas.csv', index=False)
pd.set_option('display.width', 220); print(R.round(3).to_string()); print(pd.concat(tabs).round(4).to_string())
