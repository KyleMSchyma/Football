"""Charts for the Kalman credibility research (PNG, charts/)."""
import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P, V = pd.read_pickle('kf_variants.pkl'); R = pd.read_csv('kf_results.csv'); PAR = pd.read_csv('kf_params.csv')
C = dict(live='#257de0', kal='#f47230', aqua='#00b894', yel='#f2a600', grey='#8a8a8a', ink='#222222')
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#bbbbbb',
                     'axes.grid': True, 'grid.color': '#eeeeee', 'axes.titleweight': 'bold', 'axes.titlesize': 11})
def save(f, name): f.tight_layout(); f.savefig(f'charts/{name}.png', dpi=150); plt.close(f)

# 1. weight each game gets at week 10 (WR, 2026 parameters): live = flat, Kalman with drift = recent games count more
def weights(q, r, P0, nw=10):
    # weights on the prior and on each game y_1..y_n in the filtered mean, by running the filter on unit vectors
    out = []
    for j in range(nw + 1):
        m = 1.0 if j == 0 else 0.0; V_ = P0
        for t in range(1, nw + 1):
            if t > 1: V_ += q
            K = V_ / (V_ + r); y = 1.0 if t == j else 0.0; m = m + K * (y - m); V_ = (1 - K) * V_
        out.append(m)
    return np.array(out)
k1 = P[(P.season == 2026) & (P.pos == 'WR')].k1.iloc[0]; r = 60.0
wl = weights(0, r, r / k1); wd = weights(0.005 * r, r, r / k1); p = PAR[(PAR.season == 2026) & (PAR.pos == 'WR') & (PAR.variant == 'mle_const')].iloc[0]
wm = weights(p.q, p.r, p.P0)
f, ax = plt.subplots(figsize=(8, 4)); x = np.arange(11); bw = 0.27
ax.bar(x - bw, wl, bw, color=C['live'], label=f'Live (no drift, k = {k1:.1f})')
ax.bar(x, wd, bw, color=C['aqua'], label='Kalman, drift tuned to rest of season')
ax.bar(x + bw, wm, bw, color=C['kal'], label='Kalman, drift fitted by likelihood')
ax.set_xticks(x, ['History\n(prior)'] + [f'Wk {i}' for i in range(1, 11)]); ax.set_ylabel('Weight in credible PPG after week 10')
ax.set_title('How much each game counts after 10 games (WR, 2026 settings)'); ax.legend(frameon=False, fontsize=9); save(f, 'kf_c1_game_weights')

# 2. one player, week by week
cand = P[(P.season == 2025) & (P['rank'] <= 40)].copy(); cand['d'] = (cand.kf_mle_const - cand.credible_ppg).abs()
pid = cand.groupby('player_id').d.max().idxmax()
for pid_, ttl in [(pid, None)]:
    t = P[(P.player_id == pid_) & (P.season == 2025)].sort_values('week'); nm = t.name.iloc[0]
    f, ax = plt.subplots(figsize=(8, 4.2))
    g = t[t.g_wk == 1]; ax.scatter(g.week, g.pts_wk, s=40, color=C['grey'], label='Points that week', zorder=3)
    ax.plot(t.week, t.credible_ppg, color=C['live'], lw=2, label='Live credible PPG')
    ax.plot(t.week, t.kf_mle_const, color=C['kal'], lw=2, label='Kalman with drift (likelihood fit)')
    ax.fill_between(t.week, t.kf_mle_const - 1.28 * t.kfsd_mle_const, t.kf_mle_const + 1.28 * t.kfsd_mle_const, color=C['kal'], alpha=.15, lw=0, label='80% band for true talent')
    ax.plot(t.week, t.ppg_ros, color=C['ink'], lw=1.2, ls=':', label='Actual PPG over rest of season')
    ax.axhline(t.hist_ppg.iloc[0], color=C['grey'], lw=1, ls='--'); ax.text(t.week.max() + .2, t.hist_ppg.iloc[0], 'history\nprior', fontsize=8, color=C['grey'], va='center')
    ax.set_xticks(range(1, int(t.week.max()) + 1, 2)); ax.set_xlabel('Week (2025)'); ax.set_ylabel('Fantasy points (full PPR)'); ax.set_title(f'{nm}, 2025: live blend vs Kalman filter'); ax.legend(frameon=False, fontsize=8, ncol=2, loc='upper left')
    save(f, 'kf_c2_player_example')
print('example player:', nm)

# 3. accuracy vs stability
f, ax = plt.subplots(figsize=(8, 5))
for _, row in R.iterrows():
    v = row.variant; ew = 'EWMA' in v or v.startswith('Live now')
    col = C['live'] if v.startswith('Live') else (C['aqua'] if 'tuned' in v else (C['yel'] if 'Career' in v else C['kal']))
    ax.scatter(row.dyn_drop10 * 100, row['ROS RMSE'], s=70, color=col, marker='o' if ew else 's', edgecolor='white', lw=1.5, zorder=3)
    lab = v.replace(' (k1 + EWMA 0.7 + top-10 anchor)', '').replace(' (k1, #1 = 100k)', '').replace('Kalman', 'K').replace(' + EWMA 0.7', ' +E')
    ax.annotate(lab, (row.dyn_drop10 * 100, row['ROS RMSE']), fontsize=7, xytext=(5, 2), textcoords='offset points', color=C['ink'])
ax.set_xlabel('Top-24 dynasty values: weeks with a 10%+ drop (%)  -> jumpier'); ax.set_ylabel('Rest-of-season PPG error (RMSE)  -> worse')
ax.set_title('Accuracy vs steadiness (2018-2025). Bottom-left is best.\nsquare = no EWMA, circle = with EWMA 0.7; +E = EWMA', fontsize=10)
save(f, 'kf_c3_accuracy_vs_stability')

# 4. rest-of-season error by week, relative to live now
base = R[R.variant.str.startswith('Live now')].iloc[0]; cols = ['ROS RMSE wk 1-4', 'ROS RMSE wk 5-8', 'ROS RMSE wk 9-12', 'ROS RMSE wk 13-18']
show = [('Live before 11-24 (k1, #1 = 100k)', 'Live before 11-24 (no EWMA)', C['live']), ('Kalman + drift tuned to ROS, live prior weight', 'Kalman drift tuned', C['aqua']),
        ('Kalman + drift, MLE, same noise for all', 'Kalman drift, likelihood fit', C['kal']), ('Career Kalman (replaces 3-season history)', 'Career Kalman', C['yel'])]
f, ax = plt.subplots(figsize=(8, 4)); x = np.arange(4); bw = 0.2
for j, (v, lab, col) in enumerate(show):
    row = R[R.variant == v].iloc[0]; ax.bar(x + (j - 1.5) * bw, [row[c] - base[c] for c in cols], bw, color=col, label=lab)
ax.axhline(0, color=C['ink'], lw=1); ax.set_xticks(x, ['Weeks 1-4', '5-8', '9-12', '13-18']); ax.set_ylabel('RMSE minus live now (PPG); below 0 = better')
ax.set_title('Rest-of-season error by point in the season, vs live now'); ax.legend(frameon=False, fontsize=8); save(f, 'kf_c4_ros_by_week')

# 5. fitted parameters: prior weight in games (k) and weekly drift
f, axs = plt.subplots(1, 2, figsize=(9, 3.8)); pos = ['QB', 'RB', 'WR', 'TE']; x = np.arange(4); bw = .27
s26 = PAR[PAR.season == 2026]; kl = [P[(P.season == 2026) & (P.pos == p_)].k1.iloc[0] for p_ in pos]
axs[0].bar(x - bw, kl, bw, color=C['live'], label='Live k1 (fitted to predict)')
axs[0].bar(x, [s26[(s26.pos == p_) & (s26.variant == 'mle_nodrift')].k_equiv.iloc[0] for p_ in pos], bw, color=C['aqua'], label='Likelihood, no drift')
axs[0].bar(x + bw, [s26[(s26.pos == p_) & (s26.variant == 'mle_const')].k_equiv.iloc[0] for p_ in pos], bw, color=C['kal'], label='Likelihood, with drift')
axs[0].set_xticks(x, pos); axs[0].set_ylabel('Prior worth this many games (k = r / P0)'); axs[0].set_title('Weight on history'); axs[0].legend(frameon=False, fontsize=8)
axs[1].bar(x, [np.sqrt(s26[(s26.pos == p_) & (s26.variant == 'mle_const')].q.iloc[0]) for p_ in pos], .5, color=C['kal'])
axs[1].set_xticks(x, pos); axs[1].set_ylabel('Talent drift per week (sd, PPG)'); axs[1].set_title('Fitted drift (2026 settings)')
save(f, 'kf_c5_parameters')

# 6. 80% range coverage
cv = pd.read_csv('kf_coverage.csv'); f, ax = plt.subplots(figsize=(8, 3.6)); y = np.arange(len(cv))
ax.barh(y + .18, cv.coverage_80 * 100, .34, color=C['kal'], label='All players'); ax.barh(y - .18, cv.coverage_80_top50 * 100, .34, color=C['yel'], label='Top 50')
ax.axvline(80, color=C['ink'], lw=1, ls='--'); ax.set_yticks(y, cv.variant, fontsize=8); ax.set_xlim(50, 100); ax.set_xlabel('% of players whose rest-of-season PPG landed inside the 80% range')
ax.set_title('Do the Kalman ranges keep their 80% promise?'); ax.legend(frameon=False, fontsize=8, loc='lower right'); save(f, 'kf_c6_range_coverage')
