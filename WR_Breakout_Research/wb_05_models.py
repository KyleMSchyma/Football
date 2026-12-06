"""WR breakout research, step 2: six models on the approved tags (A157), season-by-season backtest.

Population: WR seasons t = 2012-2024 who are on an NFL week-1 roster in t+1 (known when t+1 starts).
Targets (separately): breakout = bo_R2G, decline = de_R2G (A157); strict check = bo_R3G / de_R3G (two-season).
Backtest: for each test season T = 2015..2024 (outcome 2016-2025), train only on seasons <= T-1 (their outcomes are known
before T+1 starts; strict labels need t+2, so they train on <= T-2). Medians / scaling are fit on the training rows only.
Models: (1) baseline: credible PPG + age + age^2 (logistic); (2) GLM: baseline + all signals (logistic, near-unpenalised);
(3) elastic net logistic (l1 ratio and C chosen by inner season-blocked CV); (4) hierarchical Bayes logistic
(statsmodels BinomialBayesMixedGLM, variational Bayes: fixed effects with a normal prior, random intercepts for
years-in-league band and target-depth role, both pooled); (5) random forest; (6) XGBoost (fixed, conservative settings).
Scores on the pooled out-of-sample predictions: AUC, Brier, Brier skill vs the training base rate, top-10% lift,
with 1,000 paired bootstrap resamples (by player) for the difference to the baseline.
Run: python3 wb_05_models.py  -> out/wb_oof_preds.csv, out/wb_model_scores.csv, out/wb_model_vs_base.csv, out/wb_season_auc.csv,
     out/wb_enet_kept.csv, out/wb_glm_full.csv
"""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM

RNG = np.random.default_rng(2026)
d = pd.read_csv("out/wb_labels.csv", low_memory=False)
P = d[(d.season <= 2024) & d.team_wk1.notna()].copy()
for c in ["leader_left", "qb_change", "hc_change", "team_change", "early_wr_drafted"]:
    P[c] = P[c].astype(float)
P["age2"] = (P.age_next - 27) ** 2
P["log_tgt"] = np.log1p(P.tgt)
P["g_t"] = P.g
BASE = ["cppg", "age_next", "age2"]
SIG = ["tgt_share", "air_share", "rz_share", "ez_tgt_pg", "adot", "ypt", "catch_oe", "yac_oe", "td_oe",
       "tgt_share_trend", "wk_cv", "vacated_share", "leader_left", "qb_change", "hc_change", "team_change",
       "early_wr_drafted", "team_tgt_pg", "log_tgt", "g_t", "exp_next", "lp"]
FULL = BASE + SIG   # WOPR left out: it is exactly 1.5 x target share + 0.7 x air share (made the GLM unstable)
P["exp_band"] = pd.cut(P.exp_next, [0, 1, 2, 3, 5, 8, 30], labels=False).fillna(0).astype(int)
P["role"] = pd.cut(P.adot, [-99, 8, 11, 14, 99], labels=False).fillna(1).astype(int)   # short / mid / intermediate / deep

def prep(tr, te, cols):
    med = tr[cols].median()
    Xtr, Xte = tr[cols].fillna(med), te[cols].fillna(med)
    lo, hi = Xtr.quantile(.01), Xtr.quantile(.99)              # winsorise on training range
    Xtr, Xte = Xtr.clip(lo, hi, axis=1), Xte.clip(lo, hi, axis=1)
    mu, sd = Xtr.mean(), Xtr.std().replace(0, 1)
    return ((Xtr - mu) / sd).values, ((Xte - mu) / sd).values

def enet_fit(tr, y, Xtr):
    # inner CV blocked by season; grid over l1 ratio and C, pick by mean log loss
    seasons = sorted(tr.season.unique()); folds = [s for s in seasons[-4:]]
    best, bestp = 1e9, None
    for l1 in (0.2, 0.5, 0.8, 1.0):
        for C in (0.01, 0.03, 0.1, 0.3, 1.0):
            ll = []
            for s in folds:
                m_in = (tr.season < s).values; m_out = (tr.season == s).values
                if y[m_in].sum() < 10 or y[m_out].sum() == 0: continue
                m = LogisticRegression(penalty="elasticnet", solver="saga", l1_ratio=l1, C=C, max_iter=3000).fit(Xtr[m_in], y[m_in])
                p = np.clip(m.predict_proba(Xtr[m_out])[:, 1], 1e-4, 1 - 1e-4)
                ll.append(-np.mean(y[m_out] * np.log(p) + (1 - y[m_out]) * np.log(1 - p)))
            if ll and np.mean(ll) < best: best, bestp = np.mean(ll), (l1, C)
    bestp = bestp or (0.5, 0.1)   # too few inner-fold events (early strict folds): fixed middle setting
    l1, C = bestp
    return LogisticRegression(penalty="elasticnet", solver="saga", l1_ratio=l1, C=C, max_iter=5000).fit(Xtr, y), bestp

def bayes_fit_predict(tr, te, y, Xtr, Xte):
    groups = ["exp_band", "role"]
    def Z(df):
        return np.column_stack([(df[g].values[:, None] == np.arange(6)[None, :]).astype(float) for g in groups])
    ident = np.repeat(np.arange(len(groups)), 6)
    Xc_tr = np.column_stack([np.ones(len(Xtr)), Xtr]); Xc_te = np.column_stack([np.ones(len(Xte)), Xte])
    m = BinomialBayesMixedGLM(y, Xc_tr, Z(tr), ident, vcp_p=0.5, fe_p=1.0).fit_vb()
    lin = Xc_te @ m.fe_mean + Z(te) @ m.vc_mean
    return 1 / (1 + np.exp(-lin)), m

def run(target, strict=False):
    out, kept, info = [], [], []
    for T in range(2015, 2025):
        lag = 2 if strict else 1
        tr = P[(P.season <= T - lag)]; te = P[P.season == T]
        y = tr[target].astype(int).values; yt = te[target].astype(int).values
        Xb_tr, Xb_te = prep(tr, te, BASE); Xf_tr, Xf_te = prep(tr, te, FULL)
        pr = {}
        pr["Baseline"] = LogisticRegression(C=1e4, max_iter=2000).fit(Xb_tr, y).predict_proba(Xb_te)[:, 1]
        pr["GLM"] = LogisticRegression(C=1e2, max_iter=5000).fit(Xf_tr, y).predict_proba(Xf_te)[:, 1]
        en, bp = enet_fit(tr, y, Xf_tr); pr["Elastic net"] = en.predict_proba(Xf_te)[:, 1]
        kept.append(pd.Series(np.abs(en.coef_[0]) > 1e-6, index=FULL, name=T)); info.append({"T": T, "l1": bp[0], "C": bp[1]})
        pr["Hier. Bayes"], _ = bayes_fit_predict(tr, te, y, Xf_tr, Xf_te)
        pr["Random forest"] = RandomForestClassifier(n_estimators=500, min_samples_leaf=15, max_features=0.33, n_jobs=-1,
                                                     random_state=1).fit(Xf_tr, y).predict_proba(Xf_te)[:, 1]
        pr["XGBoost"] = XGBClassifier(n_estimators=300, learning_rate=0.03, max_depth=3, subsample=0.8, colsample_bytree=0.7,
                                      min_child_weight=5, reg_lambda=5, eval_metric="logloss", n_jobs=4,
                                      random_state=1).fit(Xf_tr, y).predict_proba(Xf_te)[:, 1]
        o = te[["player_id", "name", "season"]].copy(); o["y"] = yt; o["train_rate"] = y.mean()
        for k, v in pr.items(): o[k] = v
        out.append(o); print(target, T, "train events", y.sum(), "test events", yt.sum(), flush=True)
    return pd.concat(out), pd.concat(kept, axis=1), pd.DataFrame(info)

MODELS = ["Baseline", "GLM", "Elastic net", "Hier. Bayes", "Random forest", "XGBoost"]
def lift(y, p, q=.10):
    k = max(1, int(round(len(y) * q))); idx = np.argsort(-p)[:k]
    return y[idx].mean() / y.mean()
def scores(o):
    y = o.y.values; r = []
    for m in MODELS:
        p = o[m].values; br = np.mean((p - y) ** 2); clim = np.mean((o.train_rate.values - y) ** 2)
        r.append({"model": m, "AUC": roc_auc_score(y, p), "Brier": br, "Brier_skill": 1 - br / clim, "top10_lift": lift(y, p),
                  "top10_hits": int(y[np.argsort(-p)[:int(round(len(y) * .1))]].sum()), "events": int(y.sum()), "n": len(y)})
    return pd.DataFrame(r)
def boot(o, B=1000):
    pids = o.player_id.unique(); idx = {p: np.where(o.player_id.values == p)[0] for p in pids}
    res = {m: {"dAUC": [], "dBrier": [], "dLift": []} for m in MODELS[1:]}
    y = o.y.values
    for b in range(B):
        s = np.concatenate([idx[p] for p in RNG.choice(pids, len(pids))])
        yb = y[s]
        if yb.sum() < 5: continue
        pb = o.Baseline.values[s]; a0 = roc_auc_score(yb, pb); b0 = np.mean((pb - yb) ** 2); l0 = lift(yb, pb)
        for m in MODELS[1:]:
            pm = o[m].values[s]
            res[m]["dAUC"].append(roc_auc_score(yb, pm) - a0); res[m]["dBrier"].append(np.mean((pm - yb) ** 2) - b0)
            res[m]["dLift"].append(lift(yb, pm) - l0)
    rows = []
    for m in MODELS[1:]:
        r = {"model": m}
        for k, v in res[m].items():
            v = np.array(v); r[k] = v.mean(); r[k + "_lo"] = np.percentile(v, 2.5); r[k + "_hi"] = np.percentile(v, 97.5)
        r["beats_baseline"] = bool((r["dAUC_lo"] > 0) and (r["dBrier_hi"] < 0))
        r["ties"] = bool((r["dAUC_lo"] <= 0 <= r["dAUC_hi"]) and (r["dBrier_lo"] <= 0 <= r["dBrier_hi"]))
        rows.append(r)
    return pd.DataFrame(rows)

if __name__ == "__main__":
    allp, allS, allB, allA, allK = [], [], [], [], []
    for tgt, lab, strict in [("bo_R2G", "Breakout", False), ("de_R2G", "Decline", False),
                             ("bo_R3G", "Breakout (two-season)", True), ("de_R3G", "Decline (two-season)", True)]:
        o, kept, info = run(tgt, strict); o["target"] = lab; allp.append(o)
        s = scores(o); s["target"] = lab; allS.append(s)
        b = boot(o); b["target"] = lab; allB.append(b)
        a = o.groupby("season").apply(lambda x: pd.Series({m: roc_auc_score(x.y, x[m]) if x.y.nunique() > 1 else np.nan for m in MODELS}),
                                      include_groups=False).reset_index(); a["target"] = lab; allA.append(a)
        k = kept.mean(axis=1).rename("share_of_folds_kept").reset_index().rename(columns={"index": "signal"}); k["target"] = lab
        k = k.merge(info.assign(target=lab).groupby("target")[["l1", "C"]].agg(lambda v: "/".join(map(str, v))).reset_index(), on="target")
        allK.append(k)
        print(s.round(3).to_string()); print(b.round(3).to_string())
    pd.concat(allp).to_csv("out/wb_oof_preds.csv", index=False)
    pd.concat(allS).to_csv("out/wb_model_scores.csv", index=False)
    pd.concat(allB).to_csv("out/wb_model_vs_base.csv", index=False)
    pd.concat(allA).to_csv("out/wb_season_auc.csv", index=False)
    pd.concat(allK).to_csv("out/wb_enet_kept.csv", index=False)
    # full-sample GLM odds ratios (standardised signals) for the write-up: which way each signal points
    rows = []
    for tgt, lab in [("bo_R2G", "Breakout"), ("de_R2G", "Decline")]:
        import statsmodels.api as sm
        Xf, _ = prep(P, P, FULL); y = P[tgt].astype(int).values
        m = sm.Logit(y, sm.add_constant(Xf)).fit(disp=0)
        ci = m.conf_int()
        for i, c in enumerate(FULL):
            rows.append({"target": lab, "signal": c, "odds_ratio_per_sd": np.exp(m.params[i + 1]), "lo": np.exp(ci[i + 1, 0]),
                         "hi": np.exp(ci[i + 1, 1]), "p": m.pvalues[i + 1]})
    pd.DataFrame(rows).to_csv("out/wb_glm_full.csv", index=False)
    # one signal at a time on top of the baseline (same rolling backtest): does it add anything alone?
    one = []
    for tgt, lab in [("bo_R2G", "Breakout"), ("de_R2G", "Decline")]:
        preds = {c: [] for c in ["__base"] + SIG}; ys = []; pid = []
        for T in range(2015, 2025):
            tr = P[P.season <= T - 1]; te = P[P.season == T]; y = tr[tgt].astype(int).values
            ys.append(te[tgt].astype(int).values); pid.append(te.player_id.values)
            for c in ["__base"] + SIG:
                cols = BASE + ([] if c == "__base" else [c])
                Xtr, Xte = prep(tr, te, cols)
                preds[c].append(LogisticRegression(C=1e4, max_iter=2000).fit(Xtr, y).predict_proba(Xte)[:, 1])
        y = np.concatenate(ys); pid = np.concatenate(pid); pb = np.concatenate(preds["__base"])
        pids = np.unique(pid); idx = {p: np.where(pid == p)[0] for p in pids}
        samp = [np.concatenate([idx[p] for p in RNG.choice(pids, len(pids))]) for _ in range(500)]
        for c in SIG:
            pc = np.concatenate(preds[c])
            dA = [roc_auc_score(y[s], pc[s]) - roc_auc_score(y[s], pb[s]) for s in samp]
            dB = [np.mean((pc[s] - y[s]) ** 2) - np.mean((pb[s] - y[s]) ** 2) for s in samp]
            Xa, _ = prep(P, P, BASE + [c]); m = LogisticRegression(C=1e4, max_iter=2000).fit(Xa, P[tgt].astype(int).values)
            one.append({"target": lab, "signal": c, "dAUC": roc_auc_score(y, pc) - roc_auc_score(y, pb),
                        "dAUC_lo": np.percentile(dA, 2.5), "dAUC_hi": np.percentile(dA, 97.5),
                        "dBrier": np.mean((pc - y) ** 2) - np.mean((pb - y) ** 2), "dBrier_lo": np.percentile(dB, 2.5),
                        "dBrier_hi": np.percentile(dB, 97.5), "odds_ratio_per_sd_full": np.exp(m.coef_[0][-1])})
    pd.DataFrame(one).to_csv("out/wb_single_signal.csv", index=False); print(pd.DataFrame(one).round(3).to_string())
