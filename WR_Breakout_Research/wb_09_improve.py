"""WR breakout research, improvement test (Kyle 2026-12-05, research only): opportunity gate + more offseason info.

The step-3 breakout list leaned on healthy depth WRs who never got a bigger role. Two fixes, same rolling backtest:
 M0  current      : P(8+ games) x P(breakout | 8+), step-3 inputs.
 M1  + offseason  : same structure, plus inputs known before t+1 kicks off:
                    week-1 depth chart rank (nflverse depth_charts; 1 = listed starter), his cap hit % for t+1
                    (nflverse / OverTheCap contracts), incoming targets (season-t targets of players who joined his
                    t+1 team) and net open targets (vacated - incoming), WRs his team drafted in rounds 1-3 (count, best pick).
 M2  role gate    : P(8+ games) x P(bigger role | 8+) x P(breakout | bigger role, 8+), with the M1 inputs.
                    Bigger role = target share in t+1 at least 15% AND at least 3 points above his season-t share.
Each stage is an elastic net logistic (season-blocked inner CV, as step 2); availability = plain logistic.
Scored on test seasons 2015-2024 (outcomes 2016-2025): AUC, Brier, top-10% lift, and the top-10 hit count per season
(WRs with 4+ games in t, as in the published lists). 2026 lists come from models trained on 2012-2024.
Run: python3 wb_09_improve.py <nflverse_dir>  -> out/wb_imp_*.csv, plots/wb_20..wb_22
"""
import os, sys, warnings, numpy as np, pandas as pd, matplotlib
POS = os.environ.get("POS", "WR"); SUF = "" if POS == "WR" else "_" + POS   # step 5: RB / TE feature tables (no models)
KINK = {"WR": 27, "RB": 26, "TE": 28}[POS]
warnings.filterwarnings("ignore"); matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from wb_05_models import BASE, SIG, FULL, prep, enet_fit, lift

D = sys.argv[1] if len(sys.argv) > 1 else "../../nfl"
FIX = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}
RNG = np.random.default_rng(5)
d = pd.read_csv(f"out/wb_labels{SUF}.csv", low_memory=False)
d["age2"] = (d.age_next - KINK) ** 2; d["log_tgt"] = np.log1p(d.tgt.fillna(0)); d["g_t"] = d.g
for c in ["leader_left", "qb_change", "hc_change", "team_change", "early_wr_drafted"]: d[c] = d[c].astype(float)

# ---------- week-1 depth chart rank in t+1 ----------
dep = []
for y in range(2013, 2027):
    x = pd.read_parquet(f"{D}/depth_charts_{y}.parquet")
    if "week" in x.columns:
        x = x[(x.game_type == "REG") & (x.position == POS) & ~x.depth_position.str.strip().isin(["PR", "KR", "KOR", ""])]
        x = x[x.week == x.week.min()]
        r = x.assign(rank=pd.to_numeric(x.depth_team, errors="coerce")).groupby("gsis_id")["rank"].min()
    else:   # 2025+ ESPN-style snapshots: last snapshot before the season opener, best WR rank across the three WR slots
        x = x[(x.pos_abb == POS)]; cut = f"{y}-09-04"
        x = x[x.dt.str[:10] <= cut]; x = x[x.dt == x.dt.max()] if len(x) else x
        r = x.groupby("gsis_id").pos_rank.min()
    dep.append(pd.DataFrame({"player_id": r.index, "season": y - 1, "wk1_rank": r.values}))
DEP = pd.concat(dep)
# ---------- cap hit % in t+1 ----------
c = pd.read_parquet(f"{D}/contracts.parquet", columns=["gsis_id", "position", "season_history"]).dropna(subset=["gsis_id"])
rows = [(g, int(e["year"]), e["cap_percent"]) for g, h in zip(c.gsis_id, c.season_history) if h is not None
        for e in h if e["year"] and e["year"].isdigit() and e.get("cap_percent") is not None]
CAP = pd.DataFrame(rows, columns=["player_id", "year", "cap_pct"]).groupby(["player_id", "year"]).cap_pct.max().reset_index()
CAP["season"] = CAP.year - 1
# ---------- incoming targets to his t+1 team ----------
T = []
for y in range(2012, 2026):
    p = pd.read_parquet(f"{D}/play_by_play_{y}.parquet", columns=["season_type", "pass_attempt", "sack", "receiver_player_id", "posteam", "two_point_attempt"])
    p = p[(p.season_type == "REG") & (p.pass_attempt == 1) & (p.sack != 1) & p.receiver_player_id.notna() & (p.two_point_attempt != 1)]
    t = p.assign(posteam=p.posteam.replace(FIX)).groupby(["receiver_player_id", "posteam"]).size().rename("t").reset_index(); t["season"] = y
    T.append(t)
T = pd.concat(T).rename(columns={"receiver_player_id": "pid", "posteam": "team"})
R1 = []
for y in range(2013, 2027):
    r = pd.read_parquet(f"{D}/roster_weekly_{y}.parquet", columns=["team", "gsis_id", "week", "game_type"])
    r = r[r.game_type == "REG"]; r = r[r.week == r.week.min()].dropna(subset=["gsis_id"]).drop_duplicates("gsis_id")
    R1.append(pd.DataFrame({"pid": r.gsis_id, "team_n": r.team.replace(FIX), "season": y - 1}))
R1 = pd.concat(R1)
tt = T.groupby(["pid", "season"]).t.sum().reset_index()            # his season-t targets (all teams)
old_team = T.sort_values("t").groupby(["pid", "season"]).team.last().reset_index()
inc = R1.merge(old_team, on=["pid", "season"]).merge(tt, on=["pid", "season"])
inc = inc[inc.team != inc.team_n].groupby(["team_n", "season"]).t.sum().rename("inc_tgt").reset_index()
team_t = T.groupby(["team", "season"]).t.sum().rename("team_t").reset_index()
inc = inc.merge(team_t.rename(columns={"team": "team_n"}), on=["team_n", "season"], how="right").fillna({"inc_tgt": 0})
inc["incoming_share"] = inc.inc_tgt / inc.team_t
# ---------- WRs drafted rounds 1-3 by his t+1 team ----------
pl = pd.read_parquet(f"{D}/players.parquet", columns=["position", "draft_year", "draft_round", "draft_pick", "draft_team"])
dr = pl[(pl.position == POS) & pl.draft_round.isin([1, 2, 3])].copy(); dr["draft_team"] = dr.draft_team.replace(FIX)
drc = dr.groupby(["draft_team", "draft_year"]).agg(wr_r13=("draft_pick", "size"), wr_best_pick=("draft_pick", "min")).reset_index()
drc["season"] = drc.draft_year - 1
# ---------- assemble ----------
d = d.merge(DEP, on=["player_id", "season"], how="left").merge(CAP[["player_id", "season", "cap_pct"]], on=["player_id", "season"], how="left")
d = d.merge(inc[["team_n", "season", "incoming_share"]].rename(columns={"team_n": "team_next"}), on=["team_next", "season"], how="left")
d = d.merge(drc[["draft_team", "season", "wr_r13", "wr_best_pick"]].rename(columns={"draft_team": "team_next"}), on=["team_next", "season"], how="left")
d["listed_wk1"] = d.wk1_rank.notna().astype(float); d["wk1_rank"] = d.wk1_rank.fillna(5).clip(upper=5)
d["wk1_starter"] = (d.wk1_rank == 1).astype(float)
d["cap_known"] = d.cap_pct.notna().astype(float); d["cap_pct"] = d.cap_pct.fillna(0.004)          # unknown ~ minimum deal
d["wr_r13"] = d.wr_r13.fillna(0); d["wr_best_pick_log"] = np.log(d.wr_best_pick.fillna(262))
d["net_open"] = d.vacated_share - d.incoming_share
# outcome: bigger role in t+1
nxt = d[["player_id", "season", "tgt_share"]].rename(columns={"tgt_share": "tgt_share_next"}); nxt["season"] -= 1
d = d.merge(nxt, on=["player_id", "season"], how="left")
d["role_up"] = ((d.tgt_share_next >= 0.15) & (d.tgt_share_next >= d.tgt_share.fillna(0) + 0.03)).astype(int)
d["play8"] = (d.g1 >= 8).astype(int)
d.to_csv(f"out/wb_imp_features{SUF}.csv", index=False)   # step 5 reads these
if POS != "WR" or os.environ.get("FEATURES_ONLY"): sys.exit(0)
NEW = ["wk1_rank", "wk1_starter", "listed_wk1", "cap_pct", "cap_known", "incoming_share", "net_open", "wr_r13", "wr_best_pick_log"]
FULL2 = FULL + NEW
P = d[(d.season <= 2025) & d.team_wk1.notna()].copy()
ev = P[P.season <= 2024]
print("coverage of new inputs (t<=2024):", ev[["listed_wk1", "cap_known"]].mean().round(2).to_dict(), "incoming", ev.incoming_share.notna().mean().round(2))
print("bigger role rate:", ev.role_up.mean().round(3), "| among breakouts:", ev[ev.bo_R2G].role_up.mean().round(3),
      "| breakout rate given role & 8+:", ev[(ev.role_up == 1) & (ev.play8 == 1)].bo_R2G.mean().round(3),
      "| given no role & 8+:", ev[(ev.role_up == 0) & (ev.play8 == 1)].bo_R2G.mean().round(3))

def fit_predict(tr, te):
    out = {}
    Xa, Xate = prep(tr, te, FULL)
    av = LogisticRegression(C=1.0, max_iter=5000).fit(Xa, tr.play8).predict_proba(Xate)[:, 1]
    Xa2, Xate2 = prep(tr, te, FULL2)
    av2 = LogisticRegression(C=1.0, max_iter=5000).fit(Xa2, tr.play8).predict_proba(Xate2)[:, 1]
    tr8 = tr[tr.play8 == 1]; y8 = tr8.bo_R2G.astype(int).values
    X8, X8te = prep(tr8, te, FULL); en, _ = enet_fit(tr8, y8, X8); out["M0 current"] = av * en.predict_proba(X8te)[:, 1]
    X82, X82te = prep(tr8, te, FULL2); en2, _ = enet_fit(tr8, y8, X82); out["M1 + offseason"] = av2 * en2.predict_proba(X82te)[:, 1]
    yr = tr8.role_up.values; enr, _ = enet_fit(tr8, yr, X82); p_role = enr.predict_proba(X82te)[:, 1]
    trr = tr8[tr8.role_up == 1]; yb = trr.bo_R2G.astype(int).values
    Xr, Xrte = prep(trr, te, FULL2); enb, _ = enet_fit(trr, yb, Xr); p_b = enb.predict_proba(Xrte)[:, 1]
    out["M2 role gate"] = av2 * p_role * p_b
    out["_avail"], out["_role"], out["_bo_given_role"] = av2, p_role, p_b
    return out

rows = []
for T_ in range(2015, 2026):          # 2025 = predict 2026 (provisional outcomes), trained on <= 2024
    tr = P[P.season <= min(T_ - 1, 2024)]; te = P[P.season == T_]
    o = te[["player_id", "name", "season", "team", "g", "cppg", "bo_R2G", "play8", "role_up", "ppg1", "expected", "g1", "wk1_rank", "cap_pct"]].copy()
    for k, v in fit_predict(tr, te).items(): o[k] = v
    rows.append(o); print("fold", T_, flush=True)
O = pd.concat(rows); O.to_csv("out/wb_imp_oof.csv", index=False)
M = ["M0 current", "M1 + offseason", "M2 role gate"]
B = O[O.season <= 2024]; y = B.bo_R2G.astype(int).values; pid = B.player_id.values
def top10_hits(df, m):
    return int(sum(g[g.g >= 4].nlargest(10, m).bo_R2G.sum() for _, g in df.groupby("season")))
res = []
pids = np.unique(pid); idx = {p: np.where(pid == p)[0] for p in pids}
S = [np.concatenate([idx[p] for p in RNG.choice(pids, len(pids))]) for _ in range(1000)]
for m in M:
    p = B[m].values; r = {"model": m, "AUC": roc_auc_score(y, p), "Brier": np.mean((p - y) ** 2),
                         "Brier_skill": 1 - np.mean((p - y) ** 2) / np.mean((y.mean() - y) ** 2), "top10pct_lift": lift(y, p),
                         "top10_hits_per_season_total": top10_hits(B, m), "top10_slots": 10 * B.season.nunique()}
    if m != M[0]:
        p0 = B[M[0]].values
        dA = [roc_auc_score(y[s], p[s]) - roc_auc_score(y[s], p0[s]) for s in S]
        dB = [np.mean((p[s] - y[s]) ** 2) - np.mean((p0[s] - y[s]) ** 2) for s in S]
        r.update({"dAUC_vs_M0": np.mean(dA), "lo": np.percentile(dA, 2.5), "hi": np.percentile(dA, 97.5),
                  "dBrier_x1000": np.mean(dB) * 1000, "dB_lo": np.percentile(dB, 2.5) * 1000, "dB_hi": np.percentile(dB, 97.5) * 1000})
    res.append(r)
Rz = pd.DataFrame(res); Rz.to_csv("out/wb_imp_scores.csv", index=False); print(Rz.round(3).to_string())
# role stage quality
print("role model AUC:", round(roc_auc_score(B[B.play8 == 1].role_up, B[B.play8 == 1]._role), 3),
      "| breakout-given-role AUC (role & 8+):", round(roc_auc_score(B[(B.play8 == 1) & (B.role_up == 1)].bo_R2G, B[(B.play8 == 1) & (B.role_up == 1)]._bo_given_role), 3))
per = pd.DataFrame({m: [g[g.g >= 4].nlargest(10, m).bo_R2G.sum() for _, g in B.groupby("season")] for m in M}, index=sorted(B.season.unique() + 1))
per.index.name = "outcome_season"; per.to_csv("out/wb_imp_top10_by_season.csv"); print(per.T)
# lists 2024-2026
L = []
for yr in (2024, 2025, 2026):
    g = O[(O.season == yr - 1) & (O.g >= 4)]
    for m in M:
        t = g.nlargest(10, m).assign(model=m, outcome_season=yr, rank=range(1, 11), chance=lambda x: x[m])
        L.append(t[["outcome_season", "model", "rank", "name", "team", "chance", "wk1_rank", "expected", "ppg1", "g1", "bo_R2G"]])
pd.concat(L).to_csv("out/wb_imp_lists.csv", index=False)

# charts
BLUE, GRAY, TXT, TXT2, GREEN = "#257de0", "#9c9c9c", "#191919", "#666666", "#00b894"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#eeeeee", "axes.axisbelow": True})
f, axs = plt.subplots(1, 3, figsize=(14, 4.3))
cols = [GRAY, BLUE, GREEN]
for ax, (k, lab) in zip(axs, [("AUC", "AUC"), ("top10pct_lift", "Top-10% lift (x base rate)"), ("top10_hits_per_season_total", "Hits in each season's top 10 (sum of 10 seasons)")]):
    v = Rz[k].values; ax.bar(range(3), v, color=cols, width=.6)
    for i, x in enumerate(v): ax.text(i, x * 1.01, f"{x:.2f}" if k != "top10_hits_per_season_total" else f"{int(x)} of 100", ha="center", fontsize=9, color=TXT)
    ax.set_xticks(range(3)); ax.set_xticklabels(M, fontsize=9); ax.set_title(lab, loc="left", fontsize=10)
    if k == "AUC": ax.set_ylim(.5, .75)
f.suptitle("20. Breakout model fixes, out of sample 2016-2025", x=.01, ha="left", fontsize=12); f.tight_layout(); f.savefig("plots/wb_20_improve_scores.png"); plt.close(f)
f, ax = plt.subplots(figsize=(9, 4.3)); x = np.arange(len(per)); w = .27
for i, (m, c_) in enumerate(zip(M, cols)): ax.bar(x + (i - 1) * (w + .01), per[m], w, color=c_, label=m)
ax.set_xticks(x); ax.set_xticklabels(per.index); ax.set_ylabel("Breakouts in the top 10"); ax.set_ylim(0, 6); ax.legend(frameon=False, ncol=3, loc="upper left")
ax.set_title("21. Top-10 hits by season (WRs with 4+ games)", loc="left"); f.tight_layout(); f.savefig("plots/wb_21_improve_by_season.png"); plt.close(f)

# ---- final fits on all seasons <= 2024: which inputs carry the gain (standardised coefficients)
tr8 = ev[ev.play8 == 1]
Xa2, _ = prep(ev, ev, FULL2)
co = {"avail (plays 8+)": LogisticRegression(C=1.0, max_iter=5000).fit(Xa2, ev.play8).coef_[0]}
X82, _ = prep(tr8, tr8, FULL2)
co["breakout | 8+ (M1)"] = enet_fit(tr8, tr8.bo_R2G.astype(int).values, X82)[0].coef_[0]
co["bigger role | 8+ (M2)"] = enet_fit(tr8, tr8.role_up.values, X82)[0].coef_[0]
C = pd.DataFrame(co, index=FULL2); C["new_input"] = C.index.isin(NEW)
C.round(3).to_csv("out/wb_imp_coefs.csv"); print(C[C.new_input].round(3).to_string())
