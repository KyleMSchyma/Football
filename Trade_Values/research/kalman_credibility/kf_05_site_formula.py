"""R93 site formula check (Kyle approved 12-04, Saturday batch): the site has only games, week and history level per player,
not the weekly point sequence. Kalman variance does not depend on the points, only on when games happened, so the site
rebuilds it from: weeks elapsed W, games played n (assumed to be the LAST n of the W weeks), level-scaled noise.
Range = live credible PPG (EWMA-smoothed, what the site shows) +/- 1.2816 x sqrt(P_W + drift over the games left + r / games left).
Checks out-of-sample coverage of that exact formula, 2018-2025, and writes the parameter table for shared/vet-range.js."""
import pandas as pd, numpy as np, json
P, V = pd.read_pickle('kf_variants.pkl'); PAR = pd.read_csv('kf_params.csv'); pr = PAR[PAR.variant == 'mle_het']
first = pd.read_pickle('kf_panel.pkl').groupby('player_id').season.min()
t = P.merge(pr[['season', 'pos', 'q', 'r', 'P0']], on=['season', 'pos'], how='left')
t['live_now'] = V['Live now (k1 + EWMA 0.7 + top-10 anchor)'].cppg.values
t['rookie'] = (t.player_id.map(first) == t.season) & (t.season > 2016)
def post_var(W, n, q, r, P0):
    """Kalman variance after W weeks, n games in the last n weeks (vectorised)"""
    W = np.asarray(W, int); n = np.minimum(np.asarray(n, int), W); Vv = np.asarray(P0, float).copy()
    for w in range(1, int(W.max()) + 1):
        act = w <= W
        Vv = np.where(act & (w > 1), Vv + q, Vv)
        g = act & (w > W - n)
        Vv = np.where(g, Vv * r / (Vv + r), Vv)
    return Vv
def half(t, h):
    sc = np.maximum(t.hist_ppg, 3) / 10
    Pw = post_var(t.week, t.games, t.q * 1.0, t.r * sc, t.P0 * sc)
    return 1.2816 * np.sqrt(Pw + t.q * (h + 1) * (2 * h + 1) / (6 * h) + t.r * sc / h)
m = (t.season <= 2025) & (t.n_ros >= 3) & t.live_now.notna() & t.hist_ppg.notna()
x = t[m].copy(); x['hw'] = half(x, x.n_ros.clip(lower=1))
x['inside'] = (x.ppg_ros - x.live_now).abs() <= x.hw; x['below'] = x.ppg_ros < x.live_now - x.hw
x['vet'] = np.where(x.rookie, 'Rookie', 'Veteran'); x['top24'] = x['rank'] <= 24
print('site formula, centred on live-now credible PPG:')
print(x.groupby('vet').agg(n=('inside', 'size'), inside=('inside', 'mean'), below=('below', 'mean'), hw=('hw', 'median')).round(3))
print(x.groupby(['vet', 'pos']).inside.mean().unstack().round(3))
print(x[x.top24].groupby('vet').agg(inside=('inside', 'mean'), below=('below', 'mean'), hw=('hw', 'median')).round(3))
x.groupby(['vet', 'pos']).agg(n=('inside', 'size'), inside=('inside', 'mean'), below=('below', 'mean'), hw=('hw', 'median')).round(3).to_csv('kf_site_formula_check.csv')
# parameters for the site: 2026 fit (seasons 2016-2025)
p26 = pr[pr.season == 2026].set_index('pos')[['q', 'r', 'P0']].round(4)
json.dump({k: [float(v) for v in p26.loc[k]] for k in p26.index}, open('kf_site_params.json', 'w'))
print(open('kf_site_params.json').read())
