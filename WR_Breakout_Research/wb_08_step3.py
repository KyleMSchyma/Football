"""WR breakout research, step 3: availability split for breakouts, SHAP / PDP / ICE, and buy / sell lists.

Research only (Kyle, 2026-12-05). Run after wb_05_models.py.
Part A (backtest, same seasons as step 2): breakout chance = P(breakout | he plays 8+ games) x P(he plays 8+ games).
  The conditional model is trained only on WRs who played 8+ games next season; the availability model on everyone.
  This separates "will he break out" from "will he stay on the field", the leak found in step 2.
Part B (all 2012-2024 seasons): final fits. Random forest for declines (step 2 winner), conditional elastic net for
  breakouts, availability logistic. SHAP (TreeExplainer / LinearExplainer), PDP + ICE for the top signals.
Part C: lists. (1) 2026 check: models trained on 2012-2024 rate every WR from his 2025 season; compared with what has
  happened in 2026 so far (weeks 1-13, provisional). (2) 2027 list: same models on 2026 signals to date, with games and
  targets pro-rated to 17 team games; offseason moves (team / QB / coach change, vacated targets, rookies) are not known
  yet, so they are set to "no change" and the list must be re-run after the 2027 draft.
Outputs: out/wb_s3_*.csv, plots/wb_16..wb_22.
"""
import warnings, numpy as np, pandas as pd, matplotlib
warnings.filterwarnings("ignore"); matplotlib.use("Agg")
import matplotlib.pyplot as plt, shap
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from sklearn.inspection import PartialDependenceDisplay
from wb_05_models import P, BASE, SIG, FULL, prep, enet_fit, lift

RNG = np.random.default_rng(11)
BLUE, ORANGE, GRAY, TXT, TXT2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": "#eeeeee", "figure.dpi": 110})
LAB = {"tgt_share": "Target share", "air_share": "Air yards share", "rz_share": "Red-zone target share", "ez_tgt_pg": "End-zone targets / game",
       "adot": "aDOT", "ypt": "Yards per target", "catch_oe": "Catch rate over exp.", "yac_oe": "YAC over exp.", "td_oe": "TDs over exp.",
       "tgt_share_trend": "Target share trend (2nd - 1st half)", "wk_cv": "Weekly volatility (CV)", "vacated_share": "Vacated targets, next team",
       "leader_left": "Target leader left", "qb_change": "Week-1 QB changed", "hc_change": "Head coach changed", "team_change": "Changed teams",
       "early_wr_drafted": "Team drafted Rd 1-2 WR", "team_tgt_pg": "Team targets / game", "log_tgt": "Season targets (log)",
       "g_t": "Games played", "exp_next": "Years in league", "lp": "Draft pick (log)", "cppg": "Credible PPG", "age_next": "Age", "age2": "Age squared"}
P["play8"] = (P.g1 >= 8).astype(int)

def boot_auc(y, a, b, pid, B=1000):
    pids = np.unique(pid); idx = {p: np.where(pid == p)[0] for p in pids}; out = []
    for _ in range(B):
        s = np.concatenate([idx[p] for p in RNG.choice(pids, len(pids))])
        if y[s].sum() < 3: continue
        out.append(roc_auc_score(y[s], a[s]) - roc_auc_score(y[s], b[s]))
    return np.mean(out), np.percentile(out, 2.5), np.percentile(out, 97.5)

# ---------------- Part A: conditional x availability backtest ----------------
rows = []
for T in range(2015, 2025):
    tr = P[P.season <= T - 1]; te = P[P.season == T]; tr8 = tr[tr.play8 == 1]
    yb8 = tr8.bo_R2G.astype(int).values; ya = tr.play8.values
    Xb8, Xbte = prep(tr8, te, BASE); Xf8, Xfte = prep(tr8, te, FULL)
    p_cb = LogisticRegression(C=1e4, max_iter=2000).fit(Xb8, yb8).predict_proba(Xbte)[:, 1]
    p_cg = LogisticRegression(C=1e2, max_iter=5000).fit(Xf8, yb8).predict_proba(Xfte)[:, 1]
    en, _ = enet_fit(tr8, yb8, Xf8); p_ce = en.predict_proba(Xfte)[:, 1]
    Xa, Xate = prep(tr, te, FULL)
    p_av = LogisticRegression(C=1.0, max_iter=5000).fit(Xa, ya).predict_proba(Xate)[:, 1]
    o = te[["player_id", "name", "season", "bo_R2G", "play8"]].copy()
    o["cond_base"], o["cond_glm"], o["cond_enet"], o["avail"] = p_cb, p_cg, p_ce, p_av
    rows.append(o); print("A", T, flush=True)
A = pd.concat(rows)
A["comb_base"] = A.cond_base * A.avail; A["comb_enet"] = A.cond_enet * A.avail
S2 = pd.read_csv("out/wb_oof_preds.csv"); S2 = S2[S2.target == "Breakout"][["player_id", "season", "Baseline", "Elastic net"]]
A = A.merge(S2, on=["player_id", "season"])
y = A.bo_R2G.astype(int).values; pid = A.player_id.values; m8 = A.play8.values == 1
res = []
def add(name, scope, p, ref, mask):
    yy, pp, rr, pi = y[mask], p[mask], ref[mask], pid[mask]
    d, lo, hi = boot_auc(yy, pp, rr, pi)
    res.append({"model": name, "scored_on": scope, "AUC": roc_auc_score(yy, pp), "ref_AUC": roc_auc_score(yy, rr), "dAUC": d, "lo": lo, "hi": hi,
                "top10_lift": lift(yy, pp), "n": int(mask.sum()), "events": int(yy.sum())})
add("Availability model alone", "all WRs", A.avail.values, A.Baseline.values, np.ones(len(A), bool))
add("Conditional elastic net x availability", "all WRs", A.comb_enet.values, A.Baseline.values, np.ones(len(A), bool))
add("Conditional baseline x availability", "all WRs", A.comb_base.values, A.Baseline.values, np.ones(len(A), bool))
add("Step-2 elastic net", "all WRs", A["Elastic net"].values, A.Baseline.values, np.ones(len(A), bool))
add("Conditional GLM", "WRs who played 8+ games", A.cond_glm.values, A.cond_base.values, m8)
add("Conditional elastic net", "WRs who played 8+ games", A.cond_enet.values, A.cond_base.values, m8)
add("Step-2 elastic net", "WRs who played 8+ games", A["Elastic net"].values, A.cond_base.values, m8)
R = pd.DataFrame(res); R.to_csv("out/wb_s3_availability_split.csv", index=False); print(R.round(3).to_string())
A.to_csv("out/wb_s3_oof_conditional.csv", index=False)

# ---------------- Part B: final fits on 2012-2024 ----------------
def raw(df, ref):
    med = ref[FULL].median(); lo, hi = ref[FULL].quantile(.01), ref[FULL].quantile(.99)
    return df[FULL].astype(float).fillna(med).clip(lo, hi, axis=1)
Xall = raw(P, P)
rf = RandomForestClassifier(n_estimators=500, min_samples_leaf=15, max_features=0.33, n_jobs=-1, random_state=1).fit(Xall, P.de_R2G.astype(int))
mu, sd = Xall.mean(), Xall.std()
P8 = P[P.play8 == 1]; X8 = (raw(P8, P) - mu) / sd
en8, bp8 = enet_fit(P8, P8.bo_R2G.astype(int).values, X8.values)
av = LogisticRegression(C=1.0, max_iter=5000).fit((Xall - mu) / sd, P.play8)
coef = pd.DataFrame({"signal": FULL, "breakout_given_8plus_coef_per_sd": en8.coef_[0], "availability_coef_per_sd": av.coef_[0]})
coef.to_csv("out/wb_s3_final_coefs.csv", index=False); print(coef.round(3).to_string(), "enet params", bp8)

# SHAP: decline random forest
sv = shap.TreeExplainer(rf).shap_values(Xall)
sv = sv[1] if isinstance(sv, list) else (sv[:, :, 1] if sv.ndim == 3 else sv)
Xlab = Xall.rename(columns=LAB)
plt.figure(); shap.summary_plot(sv, Xlab, show=False, max_display=15, plot_size=(9, 7))
plt.title("16. Decline forest SHAP (dot = WR season; right = more risk)", loc="left", fontsize=11)
plt.tight_layout(); plt.savefig("plots/wb_16_shap_decline.png", dpi=110); plt.close("all")
imp_de = pd.Series(np.abs(sv).mean(0), index=FULL).sort_values(ascending=False)
# SHAP: conditional breakout elastic net (linear)
sv8 = shap.LinearExplainer(en8, X8.values).shap_values(X8.values)
plt.figure(); shap.summary_plot(sv8, raw(P8, P).rename(columns=LAB), show=False, max_display=15, plot_size=(9, 7))
plt.title("17. Breakout if 8+ games, elastic net SHAP (right = more)", loc="left", fontsize=11)
plt.tight_layout(); plt.savefig("plots/wb_17_shap_breakout.png", dpi=110); plt.close("all")
imp_bo = pd.Series(np.abs(sv8).mean(0), index=FULL).sort_values(ascending=False)
pd.DataFrame({"decline_rf_mean_abs_shap": imp_de, "breakout_cond_enet_mean_abs_shap": imp_bo}).to_csv("out/wb_s3_shap_importance.csv")
print(imp_de.head(10).round(4).to_dict()); print(imp_bo.head(10).round(4).to_dict())

# PDP + ICE: decline RF top 6 (raw units)
top = [c for c in imp_de.index if c not in ("age2",)][:6]
f, axs = plt.subplots(2, 3, figsize=(14, 8))
PartialDependenceDisplay.from_estimator(rf, Xall, top, kind="both", subsample=250, random_state=1, ax=axs.ravel(),
                                        ice_lines_kw={"color": ORANGE, "alpha": .08, "lw": .6}, pd_line_kw={"color": TXT, "lw": 2.5})
for ax, c in zip(axs.ravel(), top): ax.set_xlabel(LAB[c]); ax.set_ylabel("Decline chance")
f.suptitle("18. Decline random forest: PDP (black = average) and ICE (orange = individual WR seasons)", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_18_pdp_ice_decline.png"); plt.close(f)
# PDP for the conditional breakout enet: logistic curve per signal, holding others at their own values (ICE)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
pipe = make_pipeline(StandardScaler(), LogisticRegression(penalty="elasticnet", solver="saga", l1_ratio=bp8[0], C=bp8[1], max_iter=5000)).fit(raw(P8, P), P8.bo_R2G.astype(int))
topb = [c for c in imp_bo.index if c not in ("age2",)][:6]
f, axs = plt.subplots(2, 3, figsize=(14, 8))
PartialDependenceDisplay.from_estimator(pipe, raw(P8, P), topb, kind="both", subsample=250, random_state=1, ax=axs.ravel(),
                                        ice_lines_kw={"color": BLUE, "alpha": .08, "lw": .6}, pd_line_kw={"color": TXT, "lw": 2.5})
for ax, c in zip(axs.ravel(), topb): ax.set_xlabel(LAB[c]); ax.set_ylabel("Breakout chance (given 8+ games)")
f.suptitle("19. Breakout (given 8+ games) elastic net: PDP (black) and ICE (blue)", x=.01, ha="left", fontsize=12)
f.tight_layout(); f.savefig("plots/wb_19_pdp_ice_breakout.png"); plt.close(f)

# ---------------- Part C: lists ----------------
d = pd.read_csv("out/wb_labels.csv", low_memory=False)
d["age2"] = (d.age_next - 27) ** 2; d["log_tgt"] = np.log1p(d.tgt.fillna(0)); d["g_t"] = d.g
for c in ["leader_left", "qb_change", "hc_change", "team_change", "early_wr_drafted"]: d[c] = d[c].astype(float)
def score(df):
    X = raw(df, P)
    out = df[["name", "season", "team", "age_next", "g", "ppg", "cppg", "tgt_share"]].copy()
    out["decline_chance"] = rf.predict_proba(X)[:, 1]
    Xs = (X - mu) / sd
    out["play8_chance"] = av.predict_proba(Xs)[:, 1]
    out["breakout_if_8plus"] = en8.predict_proba(Xs.values)[:, 1]
    out["breakout_chance"] = out.breakout_if_8plus * out.play8_chance
    return out
base_de, base_bo = P.de_R2G.mean(), P.bo_R2G.mean()
# (1) 2026 check from 2025 seasons
c25 = d[(d.season == 2025) & d.team_wk1.notna()].copy()
s25 = score(c25).join(c25[["g1", "ppg1", "expected", "z", "bo_R2G", "de_R2G"]])
s25.to_csv("out/wb_s3_check_2026.csv", index=False)
# (2) 2027 list from 2026 signals to date: pro-rate games and targets to 17 team games; offseason unknown -> no change
c26 = d[d.season == 2026].copy()
tg = pd.read_csv("out/wb_seasons.csv", usecols=["player_id", "season", "team", "g"])
team_g = pd.read_parquet("/home/user/nfl/play_by_play_2026.parquet", columns=["game_id", "posteam", "season_type"])
team_g = team_g[team_g.season_type == "REG"].groupby("posteam").game_id.nunique()
c26["team_games"] = c26.team.map(team_g).fillna(team_g.median())
c26["g_t"] = (c26.g * 17 / c26.team_games).clip(upper=17); c26["log_tgt"] = np.log1p(c26.tgt.fillna(0) * 17 / c26.team_games)
for c in ["leader_left", "qb_change", "hc_change", "team_change", "early_wr_drafted"]: c26[c] = 0.0
c26["vacated_share"] = P.vacated_share.median()
s26 = score(c26); s26.to_csv("out/wb_s3_list_2027.csv", index=False)
print("base rates: breakout", round(base_bo, 3), "decline", round(base_de, 3))
for nm, s in [("2026 check", s25), ("2027 list", s26)]:
    print(nm, "| sell (cppg >= 8):"); print(s[s.cppg >= 8].sort_values("decline_chance", ascending=False).head(12).round(3).to_string())
    print(nm, "| buy:"); print(s[s.g >= 4].sort_values("breakout_chance", ascending=False).head(12).round(3).to_string())
