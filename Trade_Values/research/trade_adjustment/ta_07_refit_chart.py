"""Chart 13: weekly refit backtest (ta_06)."""
import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#c3c2b7', 'axes.grid': True,
                     'grid.color': '#e7e6e2', 'figure.facecolor': '#fcfcfb', 'axes.facecolor': '#fcfcfb'})
R = pd.read_csv('ta_refit_backtest.csv'); C = pd.read_csv('ta_refit_coefs_1v2.csv')
lab = {'frozen': 'Frozen (fit once, before Oct 6)', 'expand': 'Weekly, all trades since Sep 8', 'last6w': 'Weekly, last 6 weeks (chosen)',
       'last4w': 'Weekly, last 4 weeks', 'hl21': 'Weekly, half-life 21 days'}
col = {'frozen': '#a3a29b', 'expand': '#7aa7e0', 'last6w': '#2a78d6', 'last4w': '#f0a27c', 'hl21': '#eb6834'}
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
base = R[R.scheme == 'frozen'].set_index('week').err
for k in lab:
    d = R[R.scheme == k].set_index('week').err
    ax[0].plot(range(len(d)), 100 * (d / base - 1), marker='o', lw=2 if k in ('frozen', 'last6w') else 1.2, color=col[k], label=lab[k])
ax[0].set_xticks(range(len(base)), [w[5:] for w in base.index]); ax[0].set_ylabel('Holdout error vs frozen fit (%)')
ax[0].set_xlabel('Test week (7 days from this Tuesday)'); ax[0].legend(frameon=False, fontsize=8, loc='lower left')
ax[0].set_title('Weekly refit: about 1% closer to how trades settle', loc='left', fontsize=11)
for k in ['frozen', 'last6w']:
    d = C[C.scheme == k]; g = np.log(2)
    ax[1].plot(range(len(d)), 100 * (np.exp(d.a + d.b * g + d.c * g * g) - 1), marker='o', color=col[k], lw=2, label=lab[k])
ax[1].set_xticks(range(len(base)), [w[5:] for w in base.index]); ax[1].set_ylabel('1-for-2 adjustment, best player 2x theirs (%)')
ax[1].set_xlabel('Fit as of'); ax[1].legend(frameon=False, fontsize=8); ax[1].set_title('The fitted curve barely moves week to week', loc='left', fontsize=11)
fig.text(.01, .01, 'Multi-player dynasty trades only (1-for-1 is never adjusted). Unadjusted error over the same weeks: 0.56; adjusted: 0.19.', fontsize=8.5, color='#6f6e69')
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig('charts/13_weekly_refit.png', dpi=160); plt.close()
