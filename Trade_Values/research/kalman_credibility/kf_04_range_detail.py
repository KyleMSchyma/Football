"""Detail of the level-scaled Kalman 80% rest-of-season PPG range (Kyle 12-04: 'how accurate is it for veterans?').
Coverage by veteran / rookie, position, point in season, value rank, and which side misses fall on. Out of sample 2018-2025."""
import pandas as pd, numpy as np
P, V = pd.read_pickle('kf_variants.pkl'); PAR = pd.read_csv('kf_params.csv'); pr = PAR[PAR.variant == 'mle_het']
first = pd.read_pickle('kf_panel.pkl').groupby('player_id').season.min()
t = P.merge(pr[['season', 'pos', 'q', 'r']], on=['season', 'pos'], how='left')
t['rookie'] = (t.player_id.map(first) == t.season) & (t.season > 2016)
sc = np.maximum(t.hist_ppg, 3) / 10; h = t.n_ros.clip(lower=1)
sd = np.sqrt(t.kfsd_mle_het ** 2 + t.q * (h + 1) * (2 * h + 1) / (6 * h) + t.r * sc / h)
t['lo'] = t.kf_mle_het - 1.2816 * sd; t['hi'] = t.kf_mle_het + 1.2816 * sd
t = t[(t.season <= 2025) & (t.n_ros >= 3) & t.kf_mle_het.notna()].copy()
t['inside'] = (t.ppg_ros >= t.lo) & (t.ppg_ros <= t.hi); t['above'] = t.ppg_ros > t.hi; t['below'] = t.ppg_ros < t.lo
t['width'] = t.hi - t.lo
t['who'] = np.where(t.rookie, 'Rookie', 'Veteran')
t['wk'] = pd.cut(t.week, [0, 4, 8, 12, 18], labels=['1-4', '5-8', '9-12', '13-18'])
t['rk'] = pd.cut(t['rank'], [0, 24, 50, 100, 200, 1e4], labels=['top 24', '25-50', '51-100', '101-200', '200+'])
def tab(by):
    g = t.groupby(by, observed=True)
    return pd.DataFrame({'n': g.size(), 'inside_%': g.inside.mean() * 100, 'above_%': g.above.mean() * 100, 'below_%': g.below.mean() * 100, 'median_width': g.width.median()}).round(1)
out = []
for nm, by in [('who', ['who']), ('veteran x position', ['who', 'pos']), ('veteran x weeks', ['who', 'wk']), ('veteran x rank', ['who', 'rk']), ('season', ['season'])]:
    x = tab(by).reset_index(); x.insert(0, 'cut', nm); out.append(x); print(x.to_string(index=False))
pd.concat(out).to_csv('kf_range_detail.csv', index=False)
