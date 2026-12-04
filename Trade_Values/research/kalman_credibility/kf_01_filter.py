"""Kalman credibility research (Kyle learning item 6, 2026-12-04): week-by-week credibility as a state-space model.

Local-level model, one player-season at a time, one step per NFL week:
    true talent    mu_t = mu_(t-1) + eta_t,   eta_t ~ N(0, q)    (talent drifts a little each week; q = 0 means fixed)
    weekly points  y_t  = mu_t + eps_t,       eps_t ~ N(0, r)    (one game is a noisy look at talent)
    season start   mu_0 ~ N(hist_ppg, P0)                          (prior = live 3-season + draft-prior history PPG)
Kalman update after each game: K = P_pred / (P_pred + r);  m = m_pred + K (y - m_pred);  P = (1 - K) P_pred.
With q = 0 and P0 = r / k1 this is EXACTLY the live Buhlmann blend Z = n / (n + k1) (checked below), so the live
method is the special case 'talent never drifts'. Variants let talent drift (q > 0), fit q, r, P0 by maximum
likelihood, let noise grow with the player's level, and carry the filter across seasons (a career filter).
Rolling origin: parameters for season S use seasons before S only (2016 is the first season with weekly points).
Output: kf_cppg.pkl = panel + one credible-PPG column per variant (+ posterior sd), kf_params.csv."""
import pandas as pd, numpy as np, warnings
from scipy.optimize import minimize
warnings.filterwarnings('ignore')
P = pd.read_pickle('kf_panel.pkl')
P = P[P.pos.isin(['QB', 'RB', 'WR', 'TE']) & P.hist_ppg.notna()].copy()
P = P.sort_values(['player_id', 'season', 'week']).reset_index(drop=True)
POS = ['QB', 'RB', 'WR', 'TE']; W = 18

# ---- player-season x week matrices ----
ps = P[['player_id', 'season', 'pos']].drop_duplicates().reset_index(drop=True); ps['i'] = np.arange(len(ps))
P = P.merge(ps[['player_id', 'season', 'i']], on=['player_id', 'season'])
n = len(ps)
Y = np.full((n, W), np.nan)
ok = P.g_wk == 1
Y[P.i[ok], P.week[ok] - 1] = P.pts_wk[ok]
H0 = P.groupby('i').hist_ppg.first().reindex(ps.i).values           # season-start prior mean (constant within season)
K1 = P.groupby('i').k1.first().reindex(ps.i).values
ps['hist'] = H0; ps['k1'] = K1

def kfilter(Y, m0, P0, q, r, ll=False):
    """Vectorised filter over all rows; q, r, P0 arrays (per row). Returns filtered mean/var per week (after update)."""
    m = m0.copy(); V = P0.copy(); M = np.empty_like(Y); S = np.empty_like(Y); L = 0.0
    for t in range(Y.shape[1]):
        if t > 0: V = V + q                      # drift between weeks (also through byes / missed games)
        y = Y[:, t]; o = ~np.isnan(y)
        F = V[o] + r[o]; v = y[o] - m[o]; Kg = V[o] / F
        if ll: L += -0.5 * np.sum(np.log(2 * np.pi * F) + v * v / F)
        m[o] = m[o] + Kg * v; V[o] = (1 - Kg) * V[o]
        M[:, t] = m; S[:, t] = V
    return (M, S, L) if ll else (M, S)

def noise_scale(hist, het):
    return np.maximum(hist, 3.0) / 10.0 if het else np.ones_like(hist)  # het: noise variance proportional to level

# ---- check: q = 0, P0 = r / k1 reproduces the live blend ----
r0 = np.full(n, 60.0)
M, S = kfilter(Y, H0, r0 / K1, np.zeros(n), r0)
P['kf_check'] = M[P.i, P.week - 1]
d = (P.kf_check - P.credible_ppg).abs()
print('static Kalman (q=0, P0=r/k1) vs live credible PPG: mean abs diff', round(d.mean(), 4), '| max', round(d.max(), 3))

# ---- MLE fit per position, rolling origin ----
def fit(rows, het, drift=True, p0free=True):
    Yt = Y[rows]; h = H0[rows]; sc = noise_scale(h, het); k1 = K1[rows]
    def nll(th):
        q = np.exp(th[0]) if drift else 0.0; r = np.exp(th[1]) * sc
        P0 = np.exp(th[2]) * sc if p0free else r / k1
        return -kfilter(Yt, h, P0, np.full(len(h), q), r, ll=True)[2]
    th0 = np.array([np.log(0.3), np.log(50.0), np.log(10.0)]); simplex = np.vstack([th0] + [th0 + 0.7 * np.eye(3)[j] for j in range(3)])
    res = minimize(nll, th0, method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-2, maxiter=400, initial_simplex=simplex))
    return np.exp(res.x), -res.fun

PAR = []
VAR = {'mle_const': dict(het=False), 'mle_het': dict(het=True), 'mle_nodrift': dict(het=True, drift=False)}
for s in range(2018, 2027):
    for pos in POS:
        tr = (ps.season < s).values & (ps.pos == pos).values
        for nm, kw in VAR.items():
            th, L = fit(tr, kw['het'], kw.get('drift', True))
            PAR.append(dict(season=s, pos=pos, variant=nm, q=th[0] if kw.get('drift', True) else 0.0, r=th[1], P0=th[2], loglik=L,
                            k_equiv=th[1] / th[2], snr=(th[0] / th[1]) if kw.get('drift', True) else 0.0))
    print(s, 'fitted', flush=True)
PAR = pd.DataFrame(PAR); PAR.to_csv('kf_params.csv', index=False)
print(PAR[PAR.season == 2026].round(3).to_string())

def run_variant(nm, het):
    out_m = np.full((n, W), np.nan); out_s = np.full((n, W), np.nan)
    for s in range(2018, 2027):
        for pos in POS:
            rows = ((ps.season == s) & (ps.pos == pos)).values
            p = PAR[(PAR.season == s) & (PAR.pos == pos) & (PAR.variant == nm)].iloc[0]
            sc = noise_scale(H0[rows], het); r = p.r * sc
            M, S = kfilter(Y[rows], H0[rows], p.P0 * sc, np.full(rows.sum(), p.q), r)
            out_m[rows] = M; out_s[rows] = S
    return out_m, out_s

OUT = {}
for nm, kw in VAR.items(): OUT[nm] = run_variant(nm, kw['het'])

# ---- tuned drift: keep live prior weight (P0 = r / k1), pick the drift ratio q / r that best predicts the rest of the season
#      (rolling origin; ROS error weighted by games left). This isolates 'does letting talent drift help?' ----
grid = [0, 0.0025, 0.005, 0.01, 0.02, 0.04, 0.08]
P['n_ros_w'] = P.n_ros.where(P.n_ros >= 3, 0)
ROS = {}
for g in grid:
    r = np.full(n, 60.0); M, _ = kfilter(Y, H0, r / K1, g * r, r); ROS[g] = M[P.i, P.week - 1]
TUNE = []
tm = np.full((n, W), np.nan); tsd = np.full((n, W), np.nan)
for s in range(2018, 2027):
    for pos in POS:
        tr = (P.season < s) & (P.pos == pos) & (P.n_ros_w > 0)
        errs = {g: np.average((P.ppg_ros[tr] - ROS[g][tr]) ** 2, weights=P.n_ros_w[tr]) for g in grid}
        gb = min(errs, key=errs.get); TUNE.append(dict(season=s, pos=pos, snr=gb, **{f'mse_{g}': e for g, e in errs.items()}))
        rows = ((ps.season == s) & (ps.pos == pos)).values; r = np.full(rows.sum(), 60.0)
        M, S = kfilter(Y[rows], H0[rows], r / K1[rows], gb * r, r); tm[rows] = M; tsd[rows] = S
TUNE = pd.DataFrame(TUNE); TUNE.to_csv('kf_tuned_drift.csv', index=False); print(TUNE[['season', 'pos', 'snr']].pivot(index='season', columns='pos', values='snr'))
OUT['tuned_drift'] = (tm, tsd)

# ---- career filter: carry the state across seasons (dynamic Buhlmann for the history part too) ----
#   season start: m0 = last season's final filtered mean, P0 = final var + q_off; new / returning-after-gap players
#   start from the live history PPG. Fitted by MLE (q, r, P0 for newcomers, q_off) on seasons before S.
ps_sorted = ps.sort_values(['player_id', 'season'])
prev = ps_sorted.groupby('player_id').i.shift(); gap = ps_sorted.season - ps_sorted.groupby('player_id').season.shift()
ps['prev_i'] = pd.Series(np.where(gap == 1, prev, np.nan), index=ps_sorted.index).reindex(ps.index)
def career(seasons_rows, th, het, ll=False):
    q, r_, P0n, qoff = th; m_end = {}; v_end = {}; L = 0.0; Mall = np.full((n, W), np.nan); Sall = np.full((n, W), np.nan)
    for s in sorted(ps.season.unique()):
        rows = np.where((ps.season == s).values & seasons_rows)[0]
        if len(rows) == 0: continue
        pi = ps.prev_i.values[rows]; sc = noise_scale(H0[rows], het)
        m0 = H0[rows].copy(); P0 = P0n * sc
        has = np.array([not np.isnan(x) and int(x) in m_end for x in pi])
        if has.any():
            m0[has] = [m_end[int(x)] for x in pi[has]]; P0[has] = np.array([v_end[int(x)] for x in pi[has]]) + qoff * sc[has]
        res = kfilter(Y[rows], m0, P0, np.full(len(rows), q) * sc, r_ * sc, ll=ll)
        M, S = res[0], res[1]
        if ll and s >= 2017: L += res[2]          # 2016 = burn-in (everyone starts from history PPG)
        last = np.where(~np.isnan(M[:, -1]), M[:, -1], m0); lastv = np.where(~np.isnan(S[:, -1]), S[:, -1], P0)
        for j, ii in enumerate(rows): m_end[ii] = last[j]; v_end[ii] = lastv[j]
        Mall[rows] = M; Sall[rows] = S
    return (Mall, Sall, L) if ll else (Mall, Sall)

CP = []; cm = np.full((n, W), np.nan); csd = np.full((n, W), np.nan)
for s in range(2018, 2027):
    for pos in POS:
        tr_rows = ((ps.season < s) & (ps.pos == pos)).values
        f = lambda th: -career(tr_rows, np.exp(th), True, ll=True)[2]
        x0 = np.log([0.3, 40.0, 12.0, 4.0]); simplex = np.vstack([x0] + [x0 + 0.7 * np.eye(4)[j] for j in range(4)])
        res = minimize(f, x0, method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-2, maxiter=400, initial_simplex=simplex))
        th = np.exp(res.x); CP.append(dict(season=s, pos=pos, q=th[0], r=th[1], P0_new=th[2], q_off=th[3], loglik=-res.fun))
        run_rows = ((ps.season <= s) & (ps.pos == pos)).values
        M, S = career(run_rows, th, True); rows = ((ps.season == s) & (ps.pos == pos)).values
        cm[rows] = M[rows]; csd[rows] = S[rows]
    print('career', s, flush=True)
CP = pd.DataFrame(CP); CP.to_csv('kf_career_params.csv', index=False); print(CP[CP.season == 2026].round(3))
OUT['career'] = (cm, csd)

# ---- back to panel rows: value after this week's games; weeks with no game carry the last update forward ----
for nm, (M, S) in OUT.items():
    Mf = pd.DataFrame(M).ffill(axis=1).values; Sf = pd.DataFrame(S).ffill(axis=1).values
    # before the first game the estimate is the prior mean (history PPG for in-season variants)
    P['kf_' + nm] = Mf[P.i, P.week - 1]; P['kfsd_' + nm] = np.sqrt(Sf[P.i, P.week - 1])
    miss = P['kf_' + nm].isna() & (P.season >= 2018)
    if nm != 'career': P.loc[miss, 'kf_' + nm] = P.hist_ppg[miss]
P.to_pickle('kf_cppg.pkl')
print(P.filter(like='kf_').describe().round(2).T)
