"""Score the Kalman variants against the live credible PPG, on the same footing as value_stability/ (PR #43):
rest-of-season PPG error, next-season PPG error (dynasty surrogate), redraft / dynasty rank accuracy, week-to-week
stability of top-24 values on the 100k scale, and 80% range coverage for the Kalman posterior.
Values: redraft rebuilt exactly; dynasty by the PR #43 surrogate (player-season slope x change in credible PPG).
'Live now' = live credible PPG + EWMA 0.7 + top-10 anchor (shipped 2026-11-24, A87/A30 changes).
Scored seasons 2018-2025 (redraft / ROS) and 2018-2024 (next season complete); rolling-origin parameters only."""
import pandas as pd, numpy as np, warnings
from scipy.stats import norm
warnings.filterwarnings('ignore')
P = pd.read_pickle('kf_cppg.pkl')
P = P[(P.games >= 1) & (P.season >= 2018)].copy()
P['fut'] = P.dy_value - P.dy_value_ros
P['avail'] = (P.exp_games_left / P.team_games_left.replace(0, np.nan)).fillna(0)
P = P.sort_values(['player_id', 'season', 'week']).reset_index(drop=True)

def slopes(g):
    g = g.dropna(subset=['credible_ppg', 'fut', 'dy_ppg_next'])
    if len(g) < 5 or g.credible_ppg.std() < 0.2: return pd.Series({'b_next': np.nan, 'b_fut': np.nan})
    X = np.c_[np.ones(len(g)), g.credible_ppg, g.avail]
    return pd.Series({'b_next': np.polyfit(g.credible_ppg, g.dy_ppg_next, 1)[0], 'b_fut': np.linalg.lstsq(X, g.fut.values, rcond=None)[0][1]})
S = P.groupby(['player_id', 'season']).apply(slopes).reset_index(); P = P.merge(S, on=['player_id', 'season'], how='left')
med = P.groupby('pos')[['b_next', 'b_fut']].median()
for c in ['b_next', 'b_fut']: P[c] = P[c].fillna(P.pos.map(med[c]))
P['b_fut'] = P.b_fut.clip(lower=0)

def rep_lines(c):
    mg = np.minimum(6, np.maximum(1, np.floor(0.6 * P.week))); el = (P.games >= mg) & P.rep_ppg.notna()
    above = el & (P.credible_ppg >= P.rep_ppg - 1e-9); key = [P.season, P.week, P.pos]
    N = above.groupby(key).transform('sum'); cr = pd.Series(np.where(el, c, -np.inf)).groupby(key).rank(ascending=False, method='first')
    return pd.Series(np.where(el & (cr == N), c, np.nan)).groupby(key).transform('max').fillna(P.rep_ppg)
def build(c, anc=True):
    c = pd.Series(np.asarray(c, float)); rep = rep_lines(c); dc = c - P.credible_ppg
    ros = P.dy_value_ros + P.exp_games_left * dc * norm.cdf((P.credible_ppg - P.rep_ppg.fillna(rep)) / 4.0)
    x = pd.DataFrame({'cppg': c, 'rep': rep, 'red': (c - rep) * P.exp_games_left, 'dyn': ros + P.fut + P.b_fut * dc, 'nxt': P.dy_ppg_next + P.b_next * dc})
    for col in ['red', 'dyn']:
        t1 = x.groupby([P.season, P.week])[col].transform('max')
        if anc:
            t10 = x.groupby([P.season, P.week])[col].transform(lambda s: s.nlargest(10).mean())
            x[col + '100k'] = 1e5 * x[col] / t10 * (t10 / t1).groupby(P.season).transform('mean')
        else: x[col + '100k'] = 1e5 * x[col] / t1
    return x
def smooth(x, a=0.7):
    x = np.asarray(x, float); out = np.empty(len(P)); pk = None; s = 0.0
    for i, kk in enumerate(zip(P.player_id, P.season)):
        s = x[i] if kk != pk else a * x[i] + (1 - a) * s; out[i] = s; pk = kk
    return out

def vol(x, col, rk_n=24):
    d = pd.DataFrame({'pid': P.player_id, 's': P.season, 'w': P.week, 'v': x[col]})
    d['rank'] = d.groupby(['s', 'w']).v.rank(ascending=False, method='first')
    g = d.groupby(['pid', 's']); d['pv'] = g.v.shift(); d['pr'] = g['rank'].shift(); d['pw'] = g.w.shift()
    t = d[(d.pr <= rk_n) & (d.w == d.pw + 1) & (d.w >= 2)]; ch = t.v / t.pv - 1
    return dict(chg=ch.abs().mean(), drop10=(ch < -.10).mean(), drop20=(ch < -.20).mean(), rank_move=(t['rank'] - t.pr).abs().mean())
def rmse(a, p, w, m): return np.sqrt(np.average((a[m] - p[m]) ** 2, weights=w[m]))
def acc(x):
    o = {}; r = (P.season <= 2025) & (P.n_ros >= 3) & x.cppg.notna()
    o['ROS RMSE'] = rmse(P.ppg_ros, x.cppg, P.n_ros, r); o['ROS RMSE top 50'] = rmse(P.ppg_ros, x.cppg, P.n_ros, r & (P['rank'] <= 50))
    for lo, hi in [(1, 4), (5, 8), (9, 12), (13, 18)]: o[f'ROS RMSE wk {lo}-{hi}'] = rmse(P.ppg_ros, x.cppg, P.n_ros, r & P.week.between(lo, hi))
    n = (P.season <= 2024) & (P.g_next >= 4) & P.dy_ppg_next.notna()
    o['Next RMSE'] = rmse(P.ppg_next_act, x.nxt, P.g_next, n); o['Next RMSE top 50'] = rmse(P.ppg_next_act, x.nxt, P.g_next, n & (P.dy_rank <= 50))
    act_r = (P.ppg_ros.fillna(0) - x.rep) * P.n_ros
    act_d = np.maximum(P.ppg_ros.fillna(0) - x.rep, 0) * P.n_ros + np.maximum(P.ppg_next_act.fillna(0) - x.rep, 0) * P.g_next.fillna(0) / 1.15
    m = (P.season <= 2025) & (P.games >= 3)
    o['Redraft Spearman'] = pd.DataFrame({'a': act_r[m], 'v': x.red[m], 's': P.season[m], 'w': P.week[m]}).groupby(['s', 'w']).apply(lambda g: g.v.corr(g.a, method='spearman')).mean()
    m2 = (P.season <= 2024) & (P.games >= 3)
    o['Dynasty Spearman'] = pd.DataFrame({'a': act_d[m2], 'v': x.dyn[m2], 's': P.season[m2], 'w': P.week[m2]}).groupby(['s', 'w']).apply(lambda g: g.v.corr(g.a, method='spearman')).mean()
    return o

NAMES = {'mle_nodrift': 'Kalman, no drift, MLE noise (fitted k)', 'mle_const': 'Kalman + drift, MLE, same noise for all',
         'mle_het': 'Kalman + drift, MLE, noise grows with level', 'tuned_drift': 'Kalman + drift tuned to ROS, live prior weight',
         'career': 'Career Kalman (replaces 3-season history)'}
V = {'Live before 11-24 (k1, #1 = 100k)': build(P.credible_ppg, anc=False), 'Live now (k1 + EWMA 0.7 + top-10 anchor)': build(smooth(P.credible_ppg))}
for k, nm in NAMES.items():
    V[nm] = build(P['kf_' + k])
    V[nm + ' + EWMA 0.7'] = build(smooth(P['kf_' + k]))
rows = []
for k, x in V.items():
    a = acc(x); dv = vol(x, 'dyn100k'); rv = vol(x, 'red100k')
    rows.append(dict(variant=k, **a, dyn_chg=dv['chg'], dyn_drop10=dv['drop10'], dyn_drop20=dv['drop20'], dyn_rank_move=dv['rank_move'],
                     red_chg=rv['chg'], red_drop10=rv['drop10'], red_rank_move=rv['rank_move']))
    print(k, {kk: round(v, 3) for kk, v in rows[-1].items() if kk != 'variant'}, flush=True)
R = pd.DataFrame(rows); R.to_csv('kf_results.csv', index=False)

# ---- paired bootstrap (by player-season) of ROS / next-season MSE difference vs live now ----
rng = np.random.default_rng(7); base = V['Live now (k1 + EWMA 0.7 + top-10 anchor)']
key = P.player_id + '_' + P.season.astype(str); u = key.unique(); idx = pd.Series(np.arange(len(u)), index=u)[key].values
def boot(x, tgt):
    if tgt == 'ros': m = (P.season <= 2025) & (P.n_ros >= 3); a, w, pa, pb = P.ppg_ros, P.n_ros, x.cppg, base.cppg
    else: m = (P.season <= 2024) & (P.g_next >= 4) & P.dy_ppg_next.notna(); a, w, pa, pb = P.ppg_next_act, P.g_next, x.nxt, base.nxt
    m = m.values; d = (w * ((a - pa) ** 2 - (a - pb) ** 2)).values[m]; ww = w.values[m]; gi = idx[m]
    sd = np.bincount(gi, d, len(u)); sw = np.bincount(gi, ww, len(u)); out = []
    for _ in range(500):
        b = rng.integers(0, len(u), len(u)); out.append(sd[b].sum() / sw[b].sum())
    return np.mean(d) / np.mean(ww), np.percentile(out, 2.5), np.percentile(out, 97.5)
B = []
for k, x in V.items():
    for t in ['ros', 'next']:
        e, lo, hi = boot(x, t); B.append(dict(variant=k, target=t, mse_diff=e, lo=lo, hi=hi))
B = pd.DataFrame(B); B.to_csv('kf_bootstrap.csv', index=False); print(B.round(3).to_string())

# ---- 80% range coverage for rest-of-season PPG (Kalman posterior + future noise) ----
PAR = pd.read_csv('kf_params.csv'); CP = pd.read_csv('kf_career_params.csv')
cov = []
for k in ['mle_nodrift', 'mle_const', 'mle_het', 'career']:
    if k == 'career': pr = CP.rename(columns={}); het = True
    else: pr = PAR[PAR.variant == k]; het = k != 'mle_const'
    t = P.merge(pr[['season', 'pos', 'q', 'r']], on=['season', 'pos'], how='left')
    sc = np.maximum(t.hist_ppg, 3) / 10 if het else 1.0
    h = t.n_ros.clip(lower=1); q = t.q * (sc if k == 'career' else 1.0)
    var = t['kfsd_' + k] ** 2 + q * (h + 1) * (2 * h + 1) / (6 * h) + t.r * sc / h
    m = (t.season <= 2025) & (t.n_ros >= 3) & t['kf_' + k].notna()
    z = (t.ppg_ros - t['kf_' + k]) / np.sqrt(var); inside = (z.abs() <= 1.2816)
    top = m & (t['rank'] <= 50)
    cov.append(dict(variant=NAMES[k], coverage_80=inside[m].mean(), coverage_80_top50=inside[top].mean(), median_halfwidth=(1.2816 * np.sqrt(var[m])).median()))
COV = pd.DataFrame(cov); COV.to_csv('kf_coverage.csv', index=False); print(COV.round(3))
pd.to_pickle((P, V), 'kf_variants.pkl')
