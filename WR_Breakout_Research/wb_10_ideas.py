"""WR breakout research, step 5 (Kyle 2026-12-06 "Now let's continue 3-5"; research only): three more fixes on top of
step 4's offseason model (M1 = P(8+ games) x P(breakout | 8+), both with the week-1 inputs).

 Idea 5  pedigree : add the pre-draft model's out-of-sample hit chance (PreDraft_Model pd_<POS>_oof.csv, Rolling scheme
                    for classes 2016-2023, leave-one-class-out for 2010-2015; pd_<POS>_board.csv for 2024-2026 classes), as logit, plus a "young" interaction
                    (years 1-3 in the league at t+1) and a "known" flag. Matched on draft year + pick, or name + class (UDFA).
 Idea 4  pooled   : one model fitted on WR + RB + TE seasons (same tag rule per position, own credibility k2 and age kink),
                    with position dummies and position x key-input interactions; the elastic net shrinks the interactions
                    toward the shared slope (penalised stand-in for hierarchical / partial pooling). Scored on WRs only.
 Idea 3  stakes   : rank by expected gain = P(breakout) x E[PPG over replacement gained | breakout] (WR36 line of the
                    outcome season; gain model fitted on training breakouts). Judged on each season's top 10: hits,
                    starter-level hits (finish at or above the WR36 line), and realised PPG over replacement gained.
Same rolling backtest (test seasons 2015-2024, outcomes 2016-2025; 2025 -> 2026 lists), same bootstrap by player.
Run (after wb_01, wb_02 and wb_09 for POS=WR, RB, TE): python3 wb_10_ideas.py -> out/wb_s5_*.csv, plots/wb_22..wb_24
"""
import re, warnings, numpy as np, pandas as pd, matplotlib
warnings.filterwarnings("ignore"); matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import roc_auc_score
from scipy.stats import spearmanr
from wb_05_models import FULL, prep, enet_fit, lift

RNG = np.random.default_rng(7)
NEW = ["wk1_rank", "wk1_starter", "listed_wk1", "cap_pct", "cap_known", "incoming_share", "net_open", "wr_r13", "wr_best_pick_log"]
FULL2 = FULL + NEW
PED = ["ped", "ped_known", "ped_young"]
RUSH = ["rush_share", "log_car"]
INTER_BASE = ["cppg", "age_next", "tgt_share", "rush_share", "wk1_starter", "g_t"]
norm = lambda s: re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", str(s).lower()))

def pedigree(pos):
    o = pd.read_csv(f"../PreDraft_Model/pd_{pos}_oof.csv")
    o = o[(o.scheme == "Rolling") | ((o.scheme == "LOCO") & (o["class"] <= 2015))]   # Rolling starts with the 2016 class
    b = pd.read_csv(f"../PreDraft_Model/pd_{pos}_board.csv"); b = b[b["class"].between(2024, 2026)]
    x = pd.concat([o[["name", "class", "pick", "p3_ens"]], b[["name", "class", "pick", "p3_ens"]]])
    x["nm"] = x.name.map(norm); return x

F = []
for pos in ("WR", "RB", "TE"):
    d = pd.read_csv("out/wb_imp_features.csv" if pos == "WR" else f"out/wb_imp_features_{pos}.csv", low_memory=False)
    d["pos"] = pos; d["log_car"] = np.log1p(d.car.fillna(0)); d["rush_share"] = d.rush_share.fillna(0)
    pg = pedigree(pos); d["nm"] = d.name.map(norm)
    a = d.merge(pg[pg.pick.notna()][["class", "pick", "p3_ens"]], left_on=["draft_year", "draft_pick"], right_on=["class", "pick"], how="left")["p3_ens"].values
    u = d.merge(pg.drop_duplicates(["nm", "class"])[["nm", "class", "p3_ens"]], left_on=["nm", "rookie_season"], right_on=["nm", "class"], how="left")["p3_ens"].values
    d["p_pre"] = np.where(np.isnan(a), u, a)
    elig = d.rookie_season >= 2010
    print(pos, "pedigree matched among rookie seasons 2010+:", round(d.loc[elig, "p_pre"].notna().mean(), 3))
    F.append(d)
A = pd.concat(F, ignore_index=True)
A["ped"] = np.log(A.p_pre.clip(.002, .98) / (1 - A.p_pre.clip(.002, .98)))
A["ped_known"] = A.p_pre.notna().astype(float)
A["young"] = (A.exp_next <= 3).astype(float)
A["ped_young"] = ((A.ped - A.ped.median()) * A.young).fillna(0)
for p in ("RB", "TE"):
    A[f"is_{p}"] = (A.pos == p).astype(float)
    for c in INTER_BASE: A[f"{p}_x_{c}"] = A[f"is_{p}"] * A[c].fillna(A[c].median())
POOL = FULL2 + RUSH + ["is_RB", "is_TE"] + [f"{p}_x_{c}" for p in ("RB", "TE") for c in INTER_BASE]
# WR36 replacement line of each outcome season (PPG of the 36th WR among 8+ game WRs) and realised gain over it
S_ = pd.read_csv("out/wb_seasons.csv", low_memory=False)
L36 = S_[(S_.pos == "WR") & (S_.g >= 8)].groupby("season").ppg.apply(lambda s: s.sort_values(ascending=False).iloc[35])
A["line36"] = (A.season + 1).map(L36)
p1 = np.where(A.g1 >= 4, A.ppg1.fillna(0), 0)
A["gain_real"] = np.clip(p1 - A.line36, 0, None) - np.clip(A.expected - A.line36, 0, None)
A["starter_hit"] = A.bo_R2G & (A.ppg1 >= A.line36)
P = A[(A.season <= 2025) & A.team_wk1.notna()].copy()
W = P[P.pos == "WR"]; ev = W[W.season <= 2024]
print("WR breakouts that finished at WR36 PPG or better:", int(ev.starter_hit.sum()), "of", int(ev.bo_R2G.sum()))
print("young WR breakout rate by pedigree third (known pedigree, years 1-3 at t+1):")
yy = ev[(ev.young == 1) & (ev.ped_known == 1)].copy(); yy["third"] = pd.qcut(yy.ped, 3, labels=["low", "mid", "high"])
PT = yy.groupby("third").agg(n=("bo_R2G", "size"), breakouts=("bo_R2G", "sum"), rate=("bo_R2G", "mean"),
                             rate_8plus=("bo_R2G", lambda s: s[yy.loc[s.index, "play8"] == 1].mean())).reset_index()
print(PT.round(3).to_string()); PT.to_csv("out/wb_s5_pedigree_thirds.csv", index=False)

def two_part(tr, te, cols):
    Xa, Xate = prep(tr, te, cols)
    av = LogisticRegression(C=1.0, max_iter=5000).fit(Xa, tr.play8).predict_proba(Xate)[:, 1]
    tr8 = tr[tr.play8 == 1]; X8, X8te = prep(tr8, te, cols)
    en, _ = enet_fit(tr8, tr8.bo_R2G.astype(int).values, X8)
    return av * en.predict_proba(X8te)[:, 1]

MOD = {"M1 offseason (step 4)": ("WR", FULL2), "+ pedigree (5)": ("WR", FULL2 + PED),
       "pooled WR/RB/TE (4)": ("ALL", POOL), "pooled + pedigree": ("ALL", POOL + PED)}
rows, other = [], []
for T_ in range(2015, 2026):
    trA = P[P.season <= min(T_ - 1, 2024)]; teA = P[P.season == T_]
    trW = trA[trA.pos == "WR"]; teW = teA[teA.pos == "WR"]
    o = teW[["player_id", "name", "season", "team", "g", "exp_next", "young", "ped_known", "p_pre", "bo_R2G", "starter_hit",
             "play8", "ppg1", "g1", "expected", "line36", "gain_real", "cppg", "age_next", "tgt_share", "wk1_rank"]].copy()
    for m, (who, cols) in MOD.items():
        o[m] = two_part(trA if who == "ALL" else trW, teW, cols)
    # stakes: E[gain | breakout] from training breakouts (WR), linear in level, age, share
    gb = trW[trW.bo_R2G & trW.gain_real.notna()]; gc = ["expected", "cppg", "age_next", "tgt_share"]
    gm = LinearRegression().fit(gb[gc].fillna(gb[gc].median()), gb.gain_real)
    o["e_gain"] = np.clip(gm.predict(teW[gc].fillna(gb[gc].median())), 0.25, None)
    if T_ <= 2024:   # bonus: does pooling help RB / TE themselves?
        for p in ("RB", "TE"):
            tp = teA[teA.pos == p]
            if tp.bo_R2G.sum() == 0: continue
            other.append(pd.DataFrame({"pos": p, "season": T_, "y": tp.bo_R2G.astype(int).values,
                                       "own": two_part(trA[trA.pos == p], tp, FULL2 + RUSH), "pooled": two_part(trA, tp, POOL)}))
    rows.append(o); print("fold", T_, flush=True)
O = pd.concat(rows)
m2 = pd.read_csv("out/wb_imp_oof.csv")[["player_id", "season", "M2 role gate"]]
O = O.merge(m2, on=["player_id", "season"], how="left")
M = list(MOD)
best_new = None
O.to_csv("out/wb_s5_oof.csv", index=False)

# ---------- scores: ideas 4 and 5 vs step-4 M1 ----------
B = O[O.season <= 2024]; y = B.bo_R2G.astype(int).values; pid = B.player_id.values
pids = np.unique(pid); idx = {p: np.where(pid == p)[0] for p in pids}
SS = [np.concatenate([idx[p] for p in RNG.choice(pids, len(pids))]) for _ in range(1000)]
h8 = (B.play8 == 1).values
def t10(df, col, what="bo_R2G"):
    return float(sum(g[g.g >= 4].nlargest(10, col)[what].sum() for _, g in df.groupby("season")))
res = []
for m in M:
    p = B[m].values
    r = {"model": m, "AUC": roc_auc_score(y, p), "Brier_skill": 1 - np.mean((p - y) ** 2) / np.mean((y.mean() - y) ** 2),
         "top10pct_lift": lift(y, p), "top10_hits": t10(B, m), "AUC_8plus": roc_auc_score(y[h8], p[h8]),
         "AUC_young": roc_auc_score(y[B.young.values == 1], p[B.young.values == 1])}
    if m != M[0]:
        p0 = B[M[0]].values
        dA = [roc_auc_score(y[s], p[s]) - roc_auc_score(y[s], p0[s]) for s in SS]
        dB = [(np.mean((p[s] - y[s]) ** 2) - np.mean((p0[s] - y[s]) ** 2)) * 1000 for s in SS]
        r.update({"dAUC": np.mean(dA), "dAUC_lo": np.percentile(dA, 2.5), "dAUC_hi": np.percentile(dA, 97.5),
                  "dBrier_x1000": np.mean(dB), "dB_lo": np.percentile(dB, 2.5), "dB_hi": np.percentile(dB, 97.5)})
        r["verdict"] = "clearly beats" if (r["dAUC_lo"] > 0 and r["dB_hi"] < 0) else ("worse" if (r["dAUC_hi"] < 0 and r["dB_lo"] > 0) else "tie")
    res.append(r)
R = pd.DataFrame(res); R.to_csv("out/wb_s5_scores.csv", index=False); print(R.round(3).to_string())
OT = pd.concat(other)
ot = pd.DataFrame([{"pos": p, "n": len(g), "breakouts": int(g.y.sum()), "AUC_own": roc_auc_score(g.y, g.own), "AUC_pooled": roc_auc_score(g.y, g.pooled),
                    "Brier_own": np.mean((g.own - g.y) ** 2), "Brier_pooled": np.mean((g.pooled - g.y) ** 2)} for p, g in OT.groupby("pos")])
ot.to_csv("out/wb_s5_pooling_rb_te.csv", index=False); print(ot.round(4).to_string())

# ---------- idea 3: stakes ranking ----------
best = R.loc[R.AUC.idxmax(), "model"]
for m in (M[0], "M2 role gate", best):
    B[f"stakes | {m}"] = B[m] * B.e_gain; O[f"stakes | {m}"] = O[m] * O.e_gain
RANK = [M[0], "M2 role gate", f"stakes | {M[0]}", "stakes | M2 role gate"] + ([best, f"stakes | {best}"] if best != M[0] else [])
st = []
for c in RANK:
    st.append({"ranking": c, "top10_hits": t10(B, c), "top10_starter_hits": t10(B, c, "starter_hit"),
               "top10_ppg_over_repl_gained": t10(B, c, "gain_real"),
               "spearman_vs_gain_all": spearmanr(B[c], B.gain_real, nan_policy="omit")[0]})
ST = pd.DataFrame(st); ST.to_csv("out/wb_s5_stakes.csv", index=False); print(ST.round(3).to_string())
per = pd.DataFrame({c: [g[g.g >= 4].nlargest(10, c).bo_R2G.sum() for _, g in B.groupby("season")] for c in RANK},
                   index=sorted(B.season.unique() + 1)); per.index.name = "outcome_season"
per.to_csv("out/wb_s5_top10_by_season.csv"); print(per.T)

# ---------- lists 2024-2026 ----------
Ls = []
for yr in (2024, 2025, 2026):
    g = O[(O.season == yr - 1) & (O.g >= 4)]
    for c in RANK:
        t = g.nlargest(10, c).assign(ranking=c, outcome_season=yr, rank=range(1, 11), score=lambda x: x[c], chance=lambda x: x[best])
        Ls.append(t[["outcome_season", "ranking", "rank", "name", "team", "score", "chance", "e_gain", "expected", "ppg1", "line36", "bo_R2G", "starter_hit"]])
pd.concat(Ls).to_csv("out/wb_s5_lists.csv", index=False)

# ---------- charts ----------
BLUE, GRAY, TXT, GREEN, PURPLE, ORANGE = "#257de0", "#9c9c9c", "#191919", "#00b894", "#7c5cd6", "#f47230"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#eeeeee", "axes.axisbelow": True})
cols = [GRAY, BLUE, GREEN, PURPLE]; lab = ["M1 offseason\n(step 4)", "+ pedigree\n(idea 5)", "pooled\n(idea 4)", "pooled +\npedigree"]
f, axs = plt.subplots(1, 3, figsize=(14, 4.3))
for ax, (k, t) in zip(axs, [("AUC", "AUC, all WRs"), ("AUC_8plus", "AUC, WRs who played 8+ games"), ("top10_hits", "Hits in each season's top 10 (of 100)")]):
    v = R[k].values; ax.bar(range(4), v, color=cols, width=.6)
    for i, x in enumerate(v): ax.text(i, x + (0.003 if k != "top10_hits" else 0.3), f"{x:.3f}" if k != "top10_hits" else f"{int(x)}", ha="center", fontsize=9, color=TXT)
    ax.set_xticks(range(4)); ax.set_xticklabels(lab, fontsize=8.5); ax.set_title(t, loc="left", fontsize=10)
    if k.startswith("AUC"): ax.set_ylim(.5, .78)
f.suptitle("22. Ideas 4 and 5 vs the step-4 model, out of sample 2016-2025", x=.01, ha="left", fontsize=12); f.tight_layout()
f.savefig("plots/wb_22_ideas45_scores.png"); plt.close(f)
f, axs = plt.subplots(1, 3, figsize=(14, 4.3)); sc = [GRAY, GREEN, ORANGE, "#2a9d8f", BLUE, PURPLE][:len(ST)]
SL = {M[0]: "M1\nchance", "M2 role gate": "M2 gate\nchance", f"stakes | {M[0]}": "M1\nstakes", "stakes | M2 role gate": "M2 gate\nstakes"}
sl = [SL.get(c, c.replace("stakes | ", "").replace("pooled + pedigree", "pooled+ped") + ("\nstakes" if c.startswith("stakes") else "\nchance")) for c in ST.ranking]
for ax, (k, t) in zip(axs, [("top10_hits", "All breakouts in top 10s"), ("top10_starter_hits", "Starter-level breakouts (WR36+) in top 10s"),
                            ("top10_ppg_over_repl_gained", "PPG over WR36 line gained, top 10s summed")]):
    v = ST[k].values; ax.bar(range(len(v)), v, color=sc, width=.6)
    for i, x in enumerate(v): ax.text(i, x + max(v) * .01, f"{x:.0f}" if k != "top10_ppg_over_repl_gained" else f"{x:.1f}", ha="center", fontsize=9, color=TXT)
    ax.set_xticks(range(len(v))); ax.set_xticklabels(sl, fontsize=8); ax.set_title(t, loc="left", fontsize=10)
f.suptitle("23. Idea 3: rank by chance or by stakes (chance x expected gain), top 10s 2016-2025", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_23_stakes.png"); plt.close(f)
f, ax = plt.subplots(figsize=(7.5, 4))
ax.bar(range(3), PT.rate * 100, color=BLUE, width=.55, label="all")
for i, (r_, n) in enumerate(zip(PT.rate, PT.n)): ax.text(i, r_ * 100 + .3, f"{r_*100:.1f}% (n={n})", ha="center", fontsize=9)
ax.axhline(ev.bo_R2G.mean() * 100, color=GRAY, ls="--", lw=1); ax.text(-0.3, ev.bo_R2G.mean() * 100 + .25, "all WR seasons", fontsize=8, color="#666666", ha="left")
ax.set_xticks(range(3)); ax.set_xticklabels(["Low pre-draft grade", "Middle", "High"]); ax.set_ylabel("Breakout rate next season (%)")
ax.set_title("24. Young WRs (years 1-3): breakout rate by pre-draft grade third, 2013-2025", loc="left", fontsize=10)
f.tight_layout(); f.savefig("plots/wb_24_pedigree.png"); plt.close(f)
print("best by AUC:", best)
