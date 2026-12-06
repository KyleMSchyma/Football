"""WR breakout research, step 1b: expected-PPG baseline (credible PPG + age) and breakout / decline tags.

Season t = the season the signals come from (2012-2024 here); season t+1 = the outcome season (2013-2025).
Baseline (same credibility as the live values, dv_10_ros_value.R, at the start of a season):
  history  = games-weighted PPG over seasons t-2..t
  prior    = WR draft-capital prior: PPG ~ spline(log pick) + years in league, fit on the 10 seasons before t+1 (games-weighted)
  cppg     = g_h / (g_h + 9) * history + 9 / (g_h + 9) * prior          (k2 = 8.99 for WR, live constant)
  expected = a + b * cppg + age terms (age at t+1, kink at 27), games-weighted, fitted leave-one-season-out
  env      = that outcome season's average miss is added back (league scoring environment), so labels are within-season
  sd       = level-scaled residual spread (bigger expected PPG -> bigger normal swings), from seasons with 8+ games
  z        = (actual PPG in t+1 - expected) / sd
Run: python3 wb_02_labels.py   (after wb_01_build.py) -> out/wb_labels.csv, out/wb_label_counts.csv
"""
import os, numpy as np, pandas as pd
POS = os.environ.get("POS", "WR"); SUF = "" if POS == "WR" else "_" + POS   # step 5 (12-06): RB / TE for pooling
K2 = {"WR": 8.99, "RB": 25.0, "TE": 7.0}[POS]                 # live k2 by position
KINK = {"WR": 27, "RB": 26, "TE": 28}[POS]                    # age kink (WR fitted; RB / TE set from the live aging curves' peak range)
seas = pd.read_csv("out/wb_seasons.csv")
seas["rookie_season"] = seas.rookie_season.fillna(seas.groupby("player_id").season.transform("min"))
sig = pd.read_csv(f"out/wb_signals{SUF}.csv")

# --------- draft-capital prior (natural-spline-like basis: log pick + truncated cubic at knots log 32, log 100) ---------
def basis(lp, exp):
    k1, k2 = np.log(32), np.log(100)
    X = np.column_stack([np.ones(len(lp)), lp, np.clip(lp - k1, 0, None) ** 3, np.clip(lp - k2, 0, None) ** 3] +
                        [(exp == e).astype(float) for e in (1, 2, 3, 4)])
    return X
wrs = seas[seas.pos == POS].copy()
wrs["lp"] = np.log(wrs.draft_pick.fillna(262)); wrs["exp"] = (wrs.season - wrs.rookie_season).clip(0, 4)
PRIOR = {}
for Y in range(2013, 2028):
    tr = wrs[(wrs.season < Y) & (wrs.season >= Y - 10) & (wrs.g >= 1)]
    X = basis(tr.lp.values, tr.exp.values); W = np.sqrt(tr.g.values)
    PRIOR[Y] = np.linalg.lstsq(X * W[:, None], tr.ppg.values * W, rcond=None)[0]

# --------- history over t-2..t (all of his seasons, any position label) ---------
rows = []
for t in range(2012, 2027):
    h = seas[seas.season.between(t - 2, t)].groupby("player_id").agg(g_h=("g", "sum"), pts_h=("pts", "sum")).reset_index()
    h["season"] = t; rows.append(h)
H = pd.concat(rows); H["ppg_h"] = H.pts_h / H.g_h
d = sig.merge(H[["player_id", "season", "g_h", "ppg_h"]], on=["player_id", "season"], how="left")
d["rookie_season"] = d.rookie_season.fillna(d.groupby("player_id").season.transform("min"))
d["exp_next"] = (d.season + 1 - d.rookie_season).clip(0, None)
d["lp"] = np.log(d.draft_pick.fillna(262))
d["prior_ppg"] = np.nan
for Y in range(2013, 2028):
    i = d.season + 1 == Y
    d.loc[i, "prior_ppg"] = np.clip(basis(d.loc[i, "lp"].values, d.loc[i, "exp_next"].clip(0, 4).values) @ PRIOR[Y], 0, None)
d["cppg"] = d.g_h / (d.g_h + K2) * d.ppg_h + K2 / (d.g_h + K2) * d.prior_ppg
bd = pd.to_datetime(d.birth_date, errors="coerce")
d["age_next"] = (pd.to_datetime((d.season + 1).astype(str) + "-09-01") - bd).dt.days / 365.25
d["age_next"] = d.age_next.fillna(d.groupby("exp_next").age_next.transform("median")).fillna(d.age_next.median())
d["age"] = d.age_next - 1

# --------- outcomes: t+1 and t+2 ---------
o = seas[["player_id", "season", "g", "ppg", "hppg1", "hppg2", "hg1", "hg2"]].copy()
o1 = o.rename(columns={"g": "g1", "ppg": "ppg1", "hppg1": "h1_ppg1", "hppg2": "h2_ppg1", "hg1": "h1_g1", "hg2": "h2_g1"}); o1["season"] -= 1
o2 = o[["player_id", "season", "g", "ppg"]].rename(columns={"g": "g2", "ppg": "ppg2"}); o2["season"] -= 2
d = d.merge(o1, on=["player_id", "season"], how="left").merge(o2, on=["player_id", "season"], how="left")
d["g1"] = d.g1.fillna(0); d["g2"] = d.g2.fillna(0)

# WR PPG lines per season (rank by PPG among WRs with 8+ games)
lines = {}
for y, x in seas[(seas.pos == POS) & (seas.g >= 8)].groupby("season"):
    s = x.ppg.sort_values(ascending=False).values
    lines[y] = {f"wr{n}": s[n - 1] for n in (12, 24, 36, 48)}
L = pd.DataFrame(lines).T
def rank_in(y, ppg):
    x = seas[(seas.pos == POS) & (seas.g >= 8) & (seas.season == y)].ppg.values
    return (x > ppg).sum() + 1 if pd.notna(ppg) else np.nan
d["rank_t"] = [rank_in(y, p) if g >= 8 else np.nan for y, p, g in zip(d.season, d.ppg, d.g)]
d["rank_t1"] = [rank_in(y + 1, p) if g >= 8 else np.nan for y, p, g in zip(d.season, d.ppg1, d.g1)]
d["wr48_line_t1"] = d.season.add(1).map(L.wr48); d["wr24_line_t1"] = d.season.add(1).map(L.wr24)

# --------- expected PPG: credible PPG + age, leave-one-season-out ---------
def Xe(x):
    a = x.age_next.values
    return np.column_stack([np.ones(len(x)), x.cppg.values, a - KINK, np.clip(a - KINK, 0, None)])
fit = d[(d.season <= 2024) & (d.g1 >= 1)].copy()
d["expected"] = np.nan
COEF = {}
for y in sorted(d.season.unique()):
    tr = fit[fit.season != y]; W = np.sqrt(tr.g1.values)
    b = np.linalg.lstsq(Xe(tr) * W[:, None], tr.ppg1.values * W, rcond=None)[0]; COEF[y] = b
    i = d.season == y
    d.loc[i, "expected"] = Xe(d[i]) @ b
# league-environment adjustment: each outcome season's games-weighted mean miss (all WRs who played) is removed, so a
# breakout means "beat expectation in that year's league", not "played in a high-scoring year"
d["resid_raw"] = d.ppg1 - d.expected
pl1 = d[d.g1 >= 1]
ENV = pl1.groupby(pl1.season + 1).apply(lambda x: np.average(x.resid_raw, weights=x.g1), include_groups=False)
print("season environment effect (PPG):", ENV.round(2).to_dict())
d["env"] = (d.season + 1).map(ENV).fillna(0)
d["expected_raw"] = d.expected
d["expected"] = (d.expected + d.env).clip(lower=0.5)
bfull = np.linalg.lstsq(Xe(fit) * np.sqrt(fit.g1.values)[:, None], fit.ppg1.values * np.sqrt(fit.g1.values), rcond=None)[0]
print("baseline (all seasons): PPG(t+1) = %.2f + %.3f*cppg + %.3f*(age-27) + %.3f*max(age-27,0)" % tuple(bfull))
d["resid"] = d.ppg1 - d.expected
# level-scaled sd: E|resid| = a + b*expected  ->  sd = sqrt(pi/2) * (a + b*expected), seasons with 8+ games
s8 = d[(d.g1 >= 8) & (d.season <= 2024)]
A = np.column_stack([np.ones(len(s8)), s8.expected.values])
ab = np.linalg.lstsq(A, s8.resid.abs().values, rcond=None)[0]
d["sd"] = np.sqrt(np.pi / 2) * (ab[0] + ab[1] * d.expected)
print("sd(expected) = %.3f + %.3f * expected  (e.g. 5 PPG -> %.2f, 15 PPG -> %.2f)" % (
    np.sqrt(np.pi / 2) * ab[0], np.sqrt(np.pi / 2) * ab[1], d.sd[d.expected.between(4.9, 5.1)].mean(), d.sd[d.expected.between(14.9, 15.1)].mean()))
d["z"] = d.resid / d.sd
d["z_h1"] = (d.h1_ppg1 - d.expected) / d.sd; d["z_h2"] = (d.h2_ppg1 - d.expected) / d.sd
d["z2"] = (d.ppg2 - d.expected) / d.sd                         # season t+2 against the ORIGINAL expectation

# --------- tags ---------
Z, ZH, ZC = 1.0, 0.5, 0.5
up, dn = d.z >= Z, d.z <= -Z
d["bo_R0"] = up & (d.g1 >= 1)                                   # no stick rule (for comparison only)
d["bo_R1"] = up & (d.g1 >= 8)                                   # 8+ games
d["bo_R2"] = d.bo_R1 & (d.z_h1 >= ZH) & (d.z_h2 >= ZH)          # 8+ games AND both halves of his season well above
d["bo_R3"] = d.bo_R2 & (d.g2 >= 4) & (d.z2 >= ZC)               # R2 AND still above in t+2 (4+ games)
d["de_R0"] = dn & (d.g1 >= 1)
d["de_R1"] = dn & (d.g1 >= 8)
d["de_R2"] = d.de_R1 & (d.z_h1 <= -ZH) & (d.z_h2 <= -ZH)
d["de_R3"] = d.de_R2 & (((d.g2 >= 4) & (d.z2 <= -ZC)) | (d.g2 == 0))   # still down in t+2, or out of the league
# relevance floor (proposal): a breakout must land at WR48 PPG or better; a decline must start from an expectation at WR48 or better
d["bo_R2F"] = d.bo_R2 & (d.ppg1 >= d.wr48_line_t1)
d["de_R2F"] = d.de_R2 & (d.expected >= d.wr48_line_t1)
d["bo_R3F"] = d.bo_R3 & (d.ppg1 >= d.wr48_line_t1)
d["de_R3F"] = d.de_R3 & (d.expected >= d.wr48_line_t1)
# guard G (proposal): a real move on his own last season (season-t PPG, or credible PPG if he played under 4 games) of
# at least 2 PPG in the right direction, so "held his level" or "aged slower than the curve" does not count.
# A second straight tagged season is kept (it is another real step up) but flagged as a repeat.
d["ref_ppg"] = np.where(d.g >= 4, d.ppg, d.cppg)
d = d.copy()
pv = d[["player_id", "season", "bo_R2", "de_R2"]].rename(columns={"bo_R2": "prev_bo", "de_R2": "prev_de"}); pv["season"] += 1
d = d.merge(pv, on=["player_id", "season"], how="left")
d["prev_bo"] = d.prev_bo.fillna(False).astype(bool); d["prev_de"] = d.prev_de.fillna(False).astype(bool)
d["bo_R2G"] = d.bo_R2 & (d.ppg1 >= d.ref_ppg + 2)
d["de_R2G"] = d.de_R2 & (d.ppg1 <= d.ref_ppg - 2)
d["bo_repeat"] = d.bo_R2G & d.prev_bo
d["bo_R3G"] = d.bo_R3 & d.bo_R2G
d["de_R3G"] = d.de_R3 & d.de_R2G
d["bo_R2GF"] = d.bo_R2G & (d.ppg1 >= d.wr48_line_t1)
d["de_R2GF"] = d.de_R2G & (d.expected >= d.wr48_line_t1)
d["outcome_status"] = np.select([d.g1 == 0, d.g1 < 8], ["no games t+1", "1-7 games t+1"], "8+ games t+1")

# --------- research-retainer alternatives (counted only, not used) ---------
d = d.copy()
d["alt_minjump"] = (d.g >= 8) & (d.g1 >= 8) & (d.ppg1 - d.ppg >= 3) & (d.ppg1 >= 1.25 * d.ppg)
best = []
for pid, x in seas[(seas.pos == POS) & (seas.g >= 8)].sort_values("season").groupby("player_id"):
    x = x.assign(por=x.ppg - x.season.map(L.wr48)); x["best_prior"] = x.por.cummax()
    best.append(x[["player_id", "season", "best_prior"]])
B = pd.concat(best)
d = d.merge(B, on=["player_id", "season"], how="left")
d["por1"] = d.ppg1 - d.wr48_line_t1
d["alt_por_best"] = (d.g1 >= 8) & (d.por1 > 0) & (d.por1 - d.best_prior.fillna(-99).clip(lower=0) >= 3)

d.to_csv(f"out/wb_labels{SUF}.csv", index=False)
ev = d[d.season <= 2024]
sens = []
for zh in (0, 0.25, 0.5, 0.75):
    bo = ev.bo_R1 & (ev.z_h1 >= zh) & (ev.z_h2 >= zh) & (ev.ppg1 >= ev.ref_ppg + 2)
    de = ev.de_R1 & (ev.z_h1 <= -zh) & (ev.z_h2 <= -zh) & (ev.ppg1 <= ev.ref_ppg - 2)
    sens.append({"half_threshold_sd": zh, "breakouts": int(bo.sum()), "declines": int(de.sum())})
for zz in (0.75, 1.0, 1.25):
    bo = (ev.z >= zz) & (ev.g1 >= 8) & (ev.z_h1 >= ZH) & (ev.z_h2 >= ZH) & (ev.ppg1 >= ev.ref_ppg + 2)
    de = (ev.z <= -zz) & (ev.g1 >= 8) & (ev.z_h1 <= -ZH) & (ev.z_h2 <= -ZH) & (ev.ppg1 <= ev.ref_ppg - 2)
    sens.append({"main_threshold_sd": zz, "breakouts": int(bo.sum()), "declines": int(de.sum())})
for mg in (6, 8, 10):
    bo = up & (d.g1 >= mg) & (d.z_h1 >= ZH) & (d.z_h2 >= ZH) & (d.ppg1 >= d.ref_ppg + 2) & (d.season <= 2024)
    de = dn & (d.g1 >= mg) & (d.z_h1 <= -ZH) & (d.z_h2 <= -ZH) & (d.ppg1 <= d.ref_ppg - 2) & (d.season <= 2024)
    sens.append({"min_games": mg, "breakouts": int(bo.sum()), "declines": int(de.sum())})
pd.DataFrame(sens).to_csv(f"out/wb_sensitivity{SUF}.csv", index=False); print(pd.DataFrame(sens).to_string())
ev = d[d.season <= 2024]
cols = ["bo_R0", "bo_R1", "bo_R2", "bo_R2G", "bo_R3", "bo_R3G", "bo_R2F", "bo_R2GF", "de_R0", "de_R1", "de_R2", "de_R2G", "de_R3", "de_R3G", "de_R2F", "de_R2GF", "bo_repeat", "alt_minjump", "alt_por_best"]
cnt = ev.groupby(ev.season + 1)[cols].sum().astype(int); cnt.index.name = "outcome_season"
cnt.loc["total"] = cnt.sum(); cnt["wr_seasons"] = list(ev.groupby(ev.season + 1).size()) + [len(ev)]
cnt.to_csv(f"out/wb_label_counts{SUF}.csv")
print(cnt.to_string())
print("population (t=2012-2024):", len(ev), ev.outcome_status.value_counts().to_dict())
