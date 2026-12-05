"""WR breakout research, step 1c: charts and tables for Kyle (descriptive only, no model).
Run: python3 wb_03_charts.py  (after wb_02_labels.py) -> plots/*.png, out/wb_signal_summary.csv, out/wb_examples.csv
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
BLUE, ORANGE, GRAY, TXT, TXT2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#eeeeee", "figure.dpi": 110})
d = pd.read_csv("out/wb_labels.csv", low_memory=False)
e = d[d.season <= 2024].copy()                       # outcome seasons 2013-2025
e8 = e[e.g1 >= 8].copy()
e8["group"] = np.select([e8.bo_R2G, e8.de_R2G], ["Breakout", "Decline"], "Neither")
COL = {"Breakout": BLUE, "Decline": ORANGE, "Neither": GRAY}

# 1. baseline calibration
f, ax = plt.subplots(figsize=(6, 5))
b = e[e.g1 >= 1].copy(); b["dec"] = pd.qcut(b.expected, 10, labels=False)
c = b.groupby("dec").apply(lambda x: pd.Series({"exp": np.average(x.expected, weights=x.g1), "act": np.average(x.ppg1, weights=x.g1)}), include_groups=False)
ax.plot([0, 20], [0, 20], color=GRAY, lw=1, ls="--", label="perfect")
ax.plot(c.exp, c.act, "o-", color=BLUE, lw=2, ms=8, label="WR seasons, by tenth of expected PPG")
ax.set_xlabel("Expected PPG next season (credible PPG + age)"); ax.set_ylabel("Actual PPG next season (games-weighted)")
ax.set_title("1. The baseline is fair: expected vs actual, 2013-2025", loc="left"); ax.legend(frameon=False)
f.tight_layout(); f.savefig("plots/wb_01_baseline_calibration.png"); plt.close(f)

# 2. residual spread vs expected with the +/-1 SD bands
f, ax = plt.subplots(figsize=(8, 5))
for g in ["Neither", "Decline", "Breakout"]:
    x = e8[e8.group == g]; ax.scatter(x.expected, x.ppg1 - x.expected, s=12 if g == "Neither" else 18, color=COL[g], alpha=.45 if g == "Neither" else .8, label=f"{g} ({len(x)})", edgecolor="white", linewidth=.4)
xx = np.linspace(.5, 20, 50); sd = np.interp(xx, *zip(*sorted(zip(e8.expected, e8.sd))))
ax.plot(xx, sd, color=TXT, lw=1.5); ax.plot(xx, -sd, color=TXT, lw=1.5); ax.axhline(0, color=GRAY, lw=1)
ax.text(19.5, sd[-1] + .4, "+1 SD", ha="right", color=TXT); ax.text(19.5, -sd[-1] - 1.2, "-1 SD", ha="right", color=TXT)
ax.set_xlabel("Expected PPG"); ax.set_ylabel("Actual minus expected PPG")
ax.set_title("2. Misses vs expectation (8+ games). Bands widen with the level", loc="left"); ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.13), ncol=3)
f.tight_layout(); f.savefig("plots/wb_02_residual_bands.png"); plt.close(f)

# 3. how each "make it stick" option changes the totals
rules = [("R0", "1 SD, any games"), ("R1", "+ 8 games"), ("R2", "+ both halves"), ("R2G", "+ real move of 2+ PPG\n(PROPOSED)"),
         ("R3G", "+ holds in year after\n(two-season)"), ("R2GF", "PROPOSED + relevance\nfloor (WR48)")]
bo = [e[f"bo_{r}"].sum() for r, _ in rules]; de = [e[f"de_{r}"].sum() for r, _ in rules]
f, ax = plt.subplots(figsize=(10, 5)); x = np.arange(len(rules)); w = .38
b1 = ax.bar(x - w / 2 - .01, bo, w, color=BLUE, label="Breakouts"); b2 = ax.bar(x + w / 2 + .01, de, w, color=ORANGE, label="Declines")
for bars in (b1, b2):
    for r in bars: ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 5, int(r.get_height()), ha="center", color=TXT, fontsize=9)
ax.set_xticks(x); ax.set_xticklabels([l for _, l in rules], fontsize=9); ax.set_ylabel("WR seasons tagged, 2013-2025")
ax.set_title(f"3. Each stick rule, step by step (out of {len(e):,} WR seasons)", loc="left"); ax.legend(frameon=False)
f.tight_layout(); f.savefig("plots/wb_03_stick_rule_funnel.png"); plt.close(f)

# 4. counts per outcome season
f, ax = plt.subplots(figsize=(9, 4.8)); yrs = sorted((e.season + 1).unique())
for col, lab, colr, ls in [("bo_R2G", "Breakouts (proposed)", BLUE, "-"), ("de_R2G", "Declines (proposed)", ORANGE, "-"),
                           ("bo_R3G", "Breakouts, two-season", BLUE, ":"), ("de_R3G", "Declines, two-season", ORANGE, ":")]:
    v = e.groupby(e.season + 1)[col].sum().reindex(yrs); ax.plot(yrs, v, ls=ls, marker="o", ms=7, lw=2, color=colr, label=lab)
ax.set_ylim(0, None); ax.set_xlabel("Outcome season"); ax.set_ylabel("WRs tagged")
ax.set_title("4. Breakouts and declines per season", loc="left"); ax.legend(frameon=False, ncol=2)
f.tight_layout(); f.savefig("plots/wb_04_counts_by_season.png"); plt.close(f)

# 5. z distribution
f, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(e8.z.clip(-4, 5), bins=60, color=GRAY, edgecolor="white")
for v, colr in [(1, BLUE), (-1, ORANGE)]: ax.axvline(v, color=colr, lw=2)
ax.text(1.1, ax.get_ylim()[1] * .9, "breakout side", color=TXT); ax.text(-1.1, ax.get_ylim()[1] * .9, "decline side", color=TXT, ha="right")
ax.set_xlabel("z = (actual - expected) / SD"); ax.set_ylabel("WR seasons (8+ games)")
ax.set_title("5. How far players land from expectation", loc="left")
f.tight_layout(); f.savefig("plots/wb_05_z_distribution.png"); plt.close(f)

# 6. rank t vs t+1 (one-spot tier moves check)
f, ax = plt.subplots(figsize=(6.5, 6))
for g in ["Neither", "Decline", "Breakout"]:
    x = e8[(e8.group == g) & e8.rank_t.notna()]; ax.scatter(x.rank_t, x.rank_t1, s=12 if g == "Neither" else 20, color=COL[g], alpha=.35 if g == "Neither" else .85, label=g, edgecolor="white", linewidth=.4)
ax.plot([0, 140], [0, 140], color=TXT, lw=1, ls="--")
for t in (12, 24, 36): ax.axhline(t, color="#dddddd", lw=1); ax.axvline(t, color="#dddddd", lw=1)
ax.set_xlim(0, 140); ax.set_ylim(140, 0); ax.set_xlim(140, 0)
ax.set_xlabel("WR rank by PPG, season t"); ax.set_ylabel("WR rank by PPG, next season")
ax.set_title("6. Rank before vs after (up-right = improved)", loc="left"); ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.12), ncol=3, markerscale=1.5)
f.tight_layout(); f.savefig("plots/wb_06_rank_moves.png"); plt.close(f)

# 7. signal distributions by group
SIG = [("tgt_share", "Target share"), ("air_share", "Air yards share"), ("wopr", "WOPR"), ("rz_share", "Red-zone target share"),
       ("ez_tgt_pg", "End-zone targets / game"), ("adot", "aDOT"), ("ypt", "Yards per target"), ("catch_oe", "Catch rate over expected"),
       ("yac_oe", "YAC per catch over expected"), ("td_oe", "TDs over expected"), ("tgt_share_trend", "Target share: 2nd half minus 1st"),
       ("wk_cv", "Weekly volatility (CV)"), ("vacated_share", "Vacated targets on next team"), ("team_tgt_pg", "Team targets / game"),
       ("age_next", "Age next season (control)"), ("cppg", "Credible PPG (control)")]
BIN = [("leader_left", "Team target leader left"), ("qb_change", "Week-1 QB changed"), ("hc_change", "Head coach changed"),
       ("team_change", "Changed teams"), ("early_wr_drafted", "Team drafted a Rd 1-2 WR")]
f, axs = plt.subplots(4, 4, figsize=(14, 12)); grp = ["Breakout", "Neither", "Decline"]
for ax, (c, lab) in zip(axs.flat, SIG):
    data = [e8.loc[e8.group == g, c].dropna() for g in grp]
    lo, hi = np.nanpercentile(e8[c], [2, 98])
    bp = ax.boxplot([x.clip(lo, hi) for x in data], tick_labels=grp, patch_artist=True, widths=.55, showfliers=False,
                    medianprops={"color": TXT, "lw": 1.5})
    for p, g in zip(bp["boxes"], grp): p.set_facecolor(COL[g]); p.set_alpha(.75); p.set_edgecolor("white")
    ax.set_title(lab, fontsize=10, loc="left"); ax.tick_params(labelsize=8)
f.suptitle("7. Season-t signals by what happened next (WRs with 8+ games next season; boxes = middle 50%)", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_07_signal_boxplots.png"); plt.close(f)

f, ax = plt.subplots(figsize=(9, 4.5)); x = np.arange(len(BIN)); w = .27
for i, g in enumerate(grp):
    v = [e8.loc[e8.group == g, c].mean() * 100 for c, _ in BIN]
    bars = ax.bar(x + (i - 1) * (w + .01), v, w, color=COL[g], label=g)
    for r in bars: ax.text(r.get_x() + r.get_width() / 2, r.get_height() + .8, f"{r.get_height():.0f}", ha="center", fontsize=8, color=TXT)
ax.set_xticks(x); ax.set_xticklabels([l for _, l in BIN], fontsize=9); ax.set_ylabel("% of WR seasons")
ax.set_title("8. Offseason changes by what happened next", loc="left"); ax.legend(frameon=False)
f.tight_layout(); f.savefig("plots/wb_08_offseason_flags.png"); plt.close(f)

# 9. overlap between signals (for the elastic net / correlated-usage problem)
cols = [c for c, _ in SIG] + [c for c, _ in BIN]
C = e8[cols].corr(method="spearman")
f, ax = plt.subplots(figsize=(10, 8.5))
im = ax.imshow(C, cmap="RdBu_r", vmin=-1, vmax=1)
labs = [l for _, l in SIG] + [l for _, l in BIN]
ax.set_xticks(range(len(cols))); ax.set_xticklabels(labs, rotation=70, ha="right", fontsize=8); ax.set_yticks(range(len(cols))); ax.set_yticklabels(labs, fontsize=8)
ax.grid(False)
for i in range(len(cols)):
    for j in range(len(cols)):
        if i != j and abs(C.iat[i, j]) >= .5: ax.text(j, i, f"{C.iat[i, j]:.1f}", ha="center", va="center", fontsize=6.5, color="white" if abs(C.iat[i, j]) > .7 else TXT)
f.colorbar(im, ax=ax, shrink=.7, label="Spearman correlation")
ax.set_title("9. Which signals overlap (|r| >= 0.5 labelled)", loc="left")
f.tight_layout(); f.savefig("plots/wb_09_signal_overlap.png"); plt.close(f)

# 10. rates by years in league
e["yr"] = pd.cut(e.exp_next, [0, 1, 2, 3, 5, 8, 30], labels=["Year 2", "Year 3", "Year 4", "Years 5-6", "Years 7-9", "Year 10+"])
r = e.groupby("yr", observed=True).agg(bo=("bo_R2G", "mean"), de=("de_R2G", "mean"), n=("bo_R2G", "size"))
f, ax = plt.subplots(figsize=(8, 4.5)); x = np.arange(len(r)); w = .38
b1 = ax.bar(x - w / 2 - .01, r.bo * 100, w, color=BLUE, label="Breakout rate"); b2 = ax.bar(x + w / 2 + .01, r.de * 100, w, color=ORANGE, label="Decline rate")
for bars in (b1, b2):
    for q in bars: ax.text(q.get_x() + q.get_width() / 2, q.get_height() + .2, f"{q.get_height():.1f}", ha="center", fontsize=8, color=TXT)
ax.set_xticks(x); ax.set_xticklabels([f"{i}\n(n={n})" for i, n in zip(r.index, r.n)], fontsize=9); ax.set_ylabel("% of all WR seasons")
ax.set_title("10. Breakout and decline rates by NFL season of the outcome year", loc="left"); ax.legend(frameon=False)
f.tight_layout(); f.savefig("plots/wb_10_rates_by_experience.png"); plt.close(f)

# tables
summ = []
for c, lab in SIG + BIN:
    row = {"signal": lab, "column": c, "coverage_pct": round(e8[c].notna().mean() * 100, 1)}
    for g in grp: row[f"median_{g.lower()}" if c not in dict(BIN) else f"pct_{g.lower()}"] = round(e8.loc[e8.group == g, c].median() if c not in dict(BIN) else e8.loc[e8.group == g, c].mean() * 100, 3)
    summ.append(row)
pd.DataFrame(summ).to_csv("out/wb_signal_summary.csv", index=False)
keep = ["name", "season", "team", "age_next", "g", "ppg", "cppg", "expected", "g1", "ppg1", "h1_ppg1", "h2_ppg1", "z", "rank_t", "rank_t1", "g2", "ppg2", "z2", "bo_R2G", "bo_R3G", "de_R2G", "de_R3G", "bo_repeat"]
ex = pd.concat([e[e.bo_R2G].assign(tag="breakout"), e[e.de_R2G].assign(tag="decline")])[["tag"] + keep].sort_values(["tag", "season", "z"])
ex.round(2).to_csv("out/wb_examples.csv", index=False)
print("charts done;", len(ex), "tagged rows")
