"""Chart 14: league-specific anchor (R34)."""
import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#c3c2b7', 'axes.grid': True,
                     'grid.color': '#e7e6e2', 'figure.facecolor': '#fcfcfb', 'axes.facecolor': '#fcfcfb'})
Q = pd.read_csv('la_presets_top1_dynasty.csv'); Lo = pd.read_csv('la_loso.csv')
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
bins = np.arange(85, 160, 2.5)
ax[0].hist(Q.top1_fixed / 1e3, bins=bins, color='#a3a29b', alpha=.8, label='Today: one constant for every league')
ax[0].hist(Q.top1_fitted / 1e3, bins=bins, color='#2a78d6', alpha=.75, label='League-specific anchor')
ax[0].set_xlabel('#1 dynasty value (thousands), week 11'); ax[0].set_ylabel('Leagues (of 17,280 settings)'); ax[0].legend(frameon=False, fontsize=8.5)
ax[0].set_title('Where the #1 player lands, by league setting', loc='left', fontsize=11)
d = Lo[Lo.kind == 'dynasty'].pivot(index='season', columns='scheme', values='width') / 1e3; x = np.arange(len(d))
ax[1].bar(x - .2, d['fixed'], .38, color='#a3a29b', label='Today'); ax[1].bar(x + .2, d['fitted'], .38, color='#2a78d6', label='League-specific (fit without that season)')
ax[1].set_xticks(x, d.index); ax[1].set_ylabel('Spread of #1 across leagues (p10-p90, thousands)'); ax[1].legend(frameon=False, fontsize=8.5)
ax[1].set_title('Held-out seasons: smaller league-to-league spread', loc='left', fontsize=11)
fig.text(.01, .01, 'Left: 2026 week-11 projections before smoothing, so the common level sits above 100k that week. Right: 192 lineup leagues, reference scoring, 2018-2026.', fontsize=8.5, color='#6f6e69')
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig('14_league_anchor.png', dpi=160); plt.close()
