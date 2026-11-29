"""R30 backtest (Kyle 2026-11-29: refit the calculator's trade-type adjustment weekly). Is a weekly refit better than the
frozen fit, and which training window? Additive system (live), 1-for-1 never adjusted, same model as ta_01 / shared/trade-adjust.js:
adj(type, g) = a + b g + c g^2 per type (Huber), g clipped to the training 95th percentile.
Rolling origin: each test week = the 7 days after a Tuesday cut, Oct 6 to Nov 17 2026. Schemes fit on trades before the cut:
  frozen   trades before Oct 6 only (stands in for a one-off fit that is never refreshed)
  expand   every trade since Sep 8
  last6w / last4w   sliding windows
  hl21 / hl10       every trade, weight 0.5^(age days / half-life)
Score: mean |ln(S1/S2) + adj| on the test week's multi-player trades (lower = closer to how those trades settled)."""
import pandas as pd, numpy as np, warnings
from scipy.optimize import minimize
warnings.filterwarnings('ignore')
exec(open('ta_01_fit_market.py').read().split('import sys')[0])          # X: when, A, B, type, g ; SYS
X['r'] = np.log(X.A.map(lambda v: SYS['ADD'](v).sum()) / X.B.map(lambda v: SYS['ADD'](v).sum()))
X = X[X.type != '1v1'].copy()
def huber(x, d=0.5): ax = np.abs(x); return np.where(ax <= d, x * x / 2, d * (ax - d / 2))
def fit(d, w):
    out = {}
    for ty, q in d.groupby('type'):
        ww = w[q.index]; y = q.r.values; g = q.g.values
        if len(q) < 40: continue
        p = minimize(lambda z: (ww * huber(y + z[0] + z[1] * g + z[2] * g * g)).sum(), [0, 0, 0], method='Nelder-Mead', options={'maxiter': 4000}).x
        out[ty] = (p, np.quantile(g, .95))
    return out
def score(F, d):
    adj = np.array([np.nan if t not in F else (lambda p, gm, x: p[0] + p[1] * x + p[2] * x * x)(*F[t], min(gi, F[t][1])) for t, gi in zip(d.type, d.g)])
    ok = ~np.isnan(adj); return np.abs(d.r.values[ok] + adj[ok]).mean(), np.abs(d.r.values[ok]).mean(), ok.sum()
cuts = pd.date_range('2026-10-06', '2026-11-17', freq='7D')
first = cuts[0]; rows, coefs = [], []
F_frozen = fit(X[X.when < first], pd.Series(1.0, index=X.index))
for c in cuts:
    test = X[(X.when >= c) & (X.when < c + pd.Timedelta(days=7))]; tr = X[X.when < c]
    if not len(test): continue
    age = (c - tr.when).dt.total_seconds() / 86400
    S = {'frozen': F_frozen, 'expand': fit(tr, pd.Series(1.0, index=tr.index)),
         'last6w': fit(tr[age <= 42], pd.Series(1.0, index=tr.index)), 'last4w': fit(tr[age <= 28], pd.Series(1.0, index=tr.index)),
         'hl21': fit(tr, 0.5 ** (age / 21)), 'hl10': fit(tr, 0.5 ** (age / 10))}
    for k, F in S.items():
        e, e0, n = score(F, test); rows.append(dict(week=c.date(), scheme=k, err=e, err_unadj=e0, n=n))
        if '1v2' in F: coefs.append(dict(week=c.date(), scheme=k, a=F['1v2'][0][0], b=F['1v2'][0][1], c=F['1v2'][0][2]))
    print(c.date(), len(test), {k: round(r['err'], 4) for k, r in zip(S, rows[-len(S):])}, flush=True)
R = pd.DataFrame(rows); R.to_csv('ta_refit_backtest.csv', index=False); pd.DataFrame(coefs).to_csv('ta_refit_coefs_1v2.csv', index=False)
T = R.groupby('scheme').apply(lambda q: pd.Series({'err': np.average(q.err, weights=q.n), 'err_unadj': np.average(q.err_unadj, weights=q.n), 'weeks': len(q)}))
print(T.sort_values('err').round(4))
