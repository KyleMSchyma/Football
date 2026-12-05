# Charts for the multi-state career research (reads out/*.csv from ms_01 / ms_02). Run from MultiState_Research/.
import pandas as pd, matplotlib.pyplot as plt, numpy as np
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#ee7fac"]; INK = "#191919"; MUTED = "#666666"; GRID = "#e6e6e6"
POS = ["QB", "RB", "WR", "TE"]; ST = ["Start", "Bench", "Part", "Out1", "Out2", "Ret"]
LAB = {"Start": "Starter", "Bench": "Bench", "Part": "Part season", "Out1": "Out 1 yr", "Out2": "Out 2 yrs", "Ret": "Retired"}
SC = {"Start": C[2], "Bench": C[0], "Part": C[3], "Out1": C[1], "Out2": C[5], "Ret": "#999999"}
def style(ax, gx=False):
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x" if gx else "y", color=GRID, zorder=0); ax.tick_params(colors=INK, labelsize=9)
def title(fig, t, sub, y1=0.99, y2=0.895):
    fig.suptitle(t, x=0.01, y=y1, ha="left", fontsize=13.5, fontweight="bold", color=INK); fig.text(0.01, y2, sub, fontsize=9.5, color=MUTED)

# 1. empirical one-season transition matrices
e = pd.read_csv("out/ms_empirical_transitions.csv")
fig, axes = plt.subplots(1, 4, figsize=(17, 5.4))
for ax, ps in zip(axes, POS):
    m = e[e.pos == ps].pivot_table(index="cur", columns="to", values="share", fill_value=0)
    rows = [s for s in ST[:5] if s in m.index]; cols = [s for s in ST if s in m.columns]; m = m.loc[rows, cols]
    ax.imshow(m.values, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(rows)):
        for j in range(len(cols)):
            v = m.values[i, j]
            if v >= 0.005: ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=8.5, color="white" if v > 0.55 else INK)
    ax.set_xticks(range(len(cols)), [LAB[c] for c in cols], rotation=40, ha="right", fontsize=8.5); ax.set_yticks(range(len(rows)), [LAB[r] for r in rows], fontsize=8.5)
    ax.set_title(ps, loc="left", fontsize=12, fontweight="bold", color=INK); ax.set_xlabel("next season", color=MUTED, fontsize=9)
axes[0].set_ylabel("this season", color=MUTED)
title(fig, "What happens to a player next season, by where he is now", "Share of player-seasons 2009-2024 moving from each row state to each column state. Starter = half the team's games and PPG at or above the QB24/RB24/WR36/TE12 line.")
plt.tight_layout(rect=(0, 0, 1, 0.87)); plt.savefig("ms_plot_transitions.png", dpi=150); plt.close()

# 2. fitted transitions by age, from Starter
f = pd.read_csv("out/ms_fitted_transitions_by_age.csv")
fig, axes = plt.subplots(1, 4, figsize=(17, 4.6), sharey=True)
for ax, ps in zip(axes, POS):
    x = f[(f.pos == ps) & (f["from"] == "Start")]
    for s in ["Start", "Bench", "Part", "Out1"]: ax.plot(x.age, x[s], color=SC[s], lw=2.2, label=LAB[s] if ps == "QB" else None)
    ax.set_title(ps, loc="left", fontsize=12, fontweight="bold", color=INK); ax.set_xlabel("age", color=MUTED); style(ax); ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
axes[0].set_ylabel("chance next season", color=MUTED)
fig.legend(loc="lower center", ncol=4, frameon=False, fontsize=10)
title(fig, "A starter's next season, by age (fitted transition model)", "Typical starter at each position (median credible PPG of starters, 4+ years in, pick 50). Fit on seasons through 2024.")
plt.tight_layout(rect=(0, 0.07, 1, 0.86)); plt.savefig("ms_plot_age_curves.png", dpi=150); plt.close()

# 3. still playing: calibration and Brier gain
c = pd.read_csv("out/ms_calibration_play.csv"); b = pd.read_csv("out/ms_boot_play.csv")
fig, axes = plt.subplots(1, 3, figsize=(17, 4.8))
ax = axes[0]; yrs = c.t + 0
ax.plot(yrs, c.actual_play, color=INK, lw=2.5, marker="o", label="Actual"); ax.plot(yrs, c.live_play, color=C[1], lw=2, marker="o", label="Live S(t)")
ax.plot(yrs, c.ms_h_play, color=C[0], lw=2, marker="o", label="Multi-state chain"); style(ax); ax.legend(frameon=False, fontsize=9)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}")); ax.set_xlabel("seasons ahead", color=MUTED); ax.set_xticks([1, 2, 3, 4, 5])
ax.set_title("Share still playing (1+ game)", loc="left", fontsize=11.5, fontweight="bold", color=INK)
ax = axes[1]
ax.plot(yrs, c.actual_g, color=INK, lw=2.5, marker="o", label="Actual"); ax.plot(yrs, c.live_g, color=C[1], lw=2, marker="o", label="Live S(t) x availability")
ax.plot(yrs, c.ms_h_g, color=C[0], lw=2, marker="o", label="Multi-state chain"); style(ax); ax.legend(frameon=False, fontsize=9); ax.set_xlabel("seasons ahead", color=MUTED); ax.set_xticks([1, 2, 3, 4, 5])
ax.set_title("Average games played", loc="left", fontsize=11.5, fontweight="bold", color=INK)
ax = axes[2]
for k, (met, col, off) in enumerate([("brier", C[0], -0.12), ("rmse_games", C[2], 0.12)]):
    x = b[b.metric == met]; sc = 100 if met == "brier" else 1
    ax.errorbar(x.t + off, x.diff_ms_h_minus_live * sc, yerr=[(x.diff_ms_h_minus_live - x.lo) * sc, (x.hi - x.diff_ms_h_minus_live) * sc], fmt="o", color=col, capsize=4,
                label="Brier x100 (still playing)" if met == "brier" else "RMSE of games")
ax.axhline(0, color=INK, lw=0.8); style(ax); ax.legend(frameon=False, fontsize=9); ax.set_xlabel("seasons ahead", color=MUTED); ax.set_xticks([1, 2, 3, 4, 5])
ax.set_title("Chain minus live (below 0 = chain better)", loc="left", fontsize=11.5, fontweight="bold", color=INK)
title(fig, "Staying in the league: the multi-state chain is better calibrated", "Backtest players (week-9 snapshots 2016-2020, n = 2,122), models fit on seasons up to Y-2. Bars = 95% player-cluster bootstrap.")
plt.tight_layout(rect=(0, 0, 1, 0.86)); plt.savefig("ms_plot_still_playing.png", dpi=150); plt.close()

# 4. value backtest
t = pd.read_csv("out/ms_backtest.csv"); V = [("live", "Live (survival x availability x aging)"), ("ms_h", "Health chain + live aging"), ("ms_p", "Production chain + live aging"), ("ms_0", "Textbook chain (state + age only)")]
G = ["QB", "RB", "WR", "TE", "age <24", "age 24-27", "age 27-30", "age 30+", "all"]
fig, axes = plt.subplots(1, 2, figsize=(17, 5.2))
for ax, met, lab in [(axes[0], "spearman", "Spearman: predicted vs actual 5-season value"), (axes[1], "pred_over_actual", "Total predicted / total actual (1.0 = right level)")]:
    x = np.arange(len(G)); w = 0.2
    for j, (v, l) in enumerate(V):
        vals = [t[(t.variant == v) & (t.group == g)][met].iloc[0] for g in G]
        ax.bar(x + (j - 1.5) * w, vals, w * 0.9, color=C[j], label=l, zorder=3)
    ax.set_xticks(x, G, fontsize=9); style(ax); ax.set_title(lab, loc="left", fontsize=11.5, fontweight="bold", color=INK)
    if met == "spearman": ax.set_ylim(0.4, 0.75)
    else: ax.axhline(1, color=INK, lw=0.8); ax.set_ylim(0.5, 1.35)
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=10)
title(fig, "Dynasty value accuracy: multi-state chains vs the live model", "Same 2,122 backtest players and outcome (discounted points over replacement, 5 seasons). Health chain ties live (Spearman .701 vs .699, not significant).")
plt.tight_layout(rect=(0, 0.07, 1, 0.86)); plt.savefig("ms_plot_backtest.png", dpi=150); plt.close()

# 5. example careers, 2027-2031 state odds
o = pd.read_csv("out/ms_2026_occupancy.csv")
EX = ["Jeremiyah Love", "Christian McCaffrey", "Trey McBride", "Dak Prescott"]
fig, axes = plt.subplots(1, 4, figsize=(17, 4.6), sharey=True)
for ax, nm in zip(axes, EX):
    x = o[o.name == nm].sort_values("season")
    if not len(x): continue
    ax.stackplot(x.season, [x[s] for s in ST], colors=[SC[s] for s in ST], labels=[LAB[s] for s in ST], alpha=0.9)
    ax.plot(x.season, x.live_S, color=INK, lw=2, ls="--", label="Live S(t)")
    ax.set_title(f"{nm} ({x.pos.iloc[0]}, {x.age.iloc[0]:.0f})", loc="left", fontsize=11, fontweight="bold", color=INK)
    ax.set_xticks(x.season); ax.set_ylim(0, 1); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}")); ax.spines[["top", "right"]].set_visible(False)
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=7, frameon=False, fontsize=10)
title(fig, "Career odds by season, 2027-2031 (multi-state chain, current board)", "Each band is the chance of being in that state that season. Dashed line = the live model's chance he is still playing.")
plt.tight_layout(rect=(0, 0.08, 1, 0.86)); plt.savefig("ms_plot_careers.png", dpi=150); plt.close()

# 6. comebacks after a full season out
cb = pd.read_csv("out/ms_comebacks.csv"); cb = cb[cb.yrs_out == 1]; AB = ["<26", "26-28", "29-31", "32+"]
fig, ax = plt.subplots(figsize=(10, 4.6)); x = np.arange(len(AB)); w = 0.2
for j, ps in enumerate(POS):
    v = [cb[(cb.pos == ps) & (cb.ageband == a)].back.iloc[0] for a in AB]
    ax.bar(x + (j - 1.5) * w, v, w * 0.9, color=C[j], label=ps, zorder=3)
ax.set_xticks(x, AB); style(ax); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}")); ax.legend(frameon=False, ncol=4)
ax.set_xlabel("age in the season he missed", color=MUTED)
title(fig, "After a full season with no games, who comes back?", "Share playing again the next season. The live model assumes 0%. Only 2 to 3% come back as starters, and comebacks were ~1% of backtest value.", 0.98, 0.88)
plt.tight_layout(rect=(0, 0, 1, 0.84)); plt.savefig("ms_plot_comebacks.png", dpi=150); plt.close()
print("charts done")

# 7. injured-star fix (ms_04): who a part season really was, accuracy of each fix, 2026 examples
nx = pd.read_csv("out/ms4_part_next_state.csv"); rb = pd.read_csv("out/ms4_rb_split_backfield.csv")
bo = pd.read_csv("out/ms4_boot.csv"); bt = pd.read_csv("out/ms4_backtest.csv"); b26 = pd.read_csv("out/ms4_2026_board.csv")
fig, axes = plt.subplots(1, 3, figsize=(18, 5.4))
ax = axes[0]; rows = []
for rule, lab_i, lab_r in [("role", "Role rule: starter who missed time", "Role rule: part-timer"), ("injury report", "Injury report: injured", "Injury report: not injured")]:
    for lab, nm in [("PartI", lab_i), ("PartR", lab_r)]:
        x = nx[(nx.rule == rule) & (nx.lab == lab)].set_index("nx").share; rows.append((nm, x.get("Start", 0), x.get("Out", 0)))
for _, r in rb.iterrows(): rows.append((("RB " + ("team-relative" if "relative" in r.rule else "fixed 60%") + (": lead back" if r.lab == "PartI" else ": part-timer")), r.start_next, r.out_next))
y = np.arange(len(rows))[::-1]
ax.barh(y + 0.2, [r[1] for r in rows], 0.38, color=C[2], label="Starter next season", zorder=3); ax.barh(y - 0.2, [r[2] for r in rows], 0.38, color=C[1], label="Out of the league next season", zorder=3)
ax.set_yticks(y, [r[0] for r in rows], fontsize=8.5); style(ax, gx=True); ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}")); ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.4, -0.06), ncol=2)
ax.set_title("After a part season: what happens next", loc="left", fontsize=11.5, fontweight="bold", color=INK)
ax = axes[1]; F = [("inj", "Injury report"), ("int", "PPG slope"), ("both", "Injury + slope"), ("role", "Role rule"), ("role_int", "Role + slope"), ("role_rb_int", "Role + slope,\nRB team-relative")]
x = bo[bo.metric == "vs_chain_rmse"].set_index("variant")
for j, (v, l) in enumerate(F):
    r = x.loc[v]; ax.errorbar(j, r["diff"], yerr=[[r["diff"] - r.lo], [r.hi - r["diff"]]], fmt="o", color=C[0] if "role" in v else C[3], capsize=4)
ax.axhline(0, color=INK, lw=0.8); ax.set_xticks(range(len(F)), [l for _, l in F], fontsize=8.5, rotation=20); style(ax)
ax.set_title("Error vs the unfixed chain (below 0 = better)", loc="left", fontsize=11.5, fontweight="bold", color=INK); ax.set_ylabel("change in RMSE, 5-season value", color=MUTED)
ax = axes[2]; EXN = ["De'Von Achane", "Jalen Hurts", "Lamar Jackson", "Jaxson Dart", "Davante Adams"]
cols = [("k_live", "Live", "#999999"), ("k_chain", "Unfixed chain", C[1]), ("k_role_int", "Role + slope", C[0]), ("k_role_rb_int", "Role + slope, RB team-relative", C[2])]
xx = np.arange(len(EXN)); w = 0.2
for j, (c, l, col) in enumerate(cols):
    ax.bar(xx + (j - 1.5) * w, [b26[b26.name == n][c].iloc[0] for n in EXN], w * 0.9, color=col, label=l, zorder=3)
ax.set_xticks(xx, [n.split()[-1] for n in EXN]); style(ax); ax.legend(frameon=False, fontsize=8.5, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.08)); ax.set_ylim(0, 24000); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v/1000:g}k"))
ax.set_title("2026 dynasty value, hurt players (100k scale)", loc="left", fontsize=11.5, fontweight="bold", color=INK)
title(fig, "Fixing the injured-star weak spot: role when active, not games played", "Part season = played under half the team's games. Backtest: 2,122 players, week-9 snapshots 2016-2020; bars = 95% player-cluster bootstrap. Every fix ties live on ranking (.701 vs .699).")
plt.tight_layout(rect=(0, 0, 1, 0.86)); plt.subplots_adjust(bottom=0.2); plt.savefig("ms_plot_injured_fix.png", dpi=150); plt.close()
print("fix chart done")
