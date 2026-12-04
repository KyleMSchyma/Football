# Conformal prediction SETS for rookie tiers (Elite / Starter / Flex / Bench), checked out of sample on past classes.
#   usage: python3 cf_01_tier_sets.py            (writes out/cf_tier_players.csv.gz, out/cf_tier_summary.csv, ...)
#
# For each past draft class t (the "test" class):
#   1. calibration set = the out-of-sample tier odds of OTHER classes
#        LOCO design:    every other class 2010-2023 (each one's odds came from a model fit without it)
#        Rolling design: only EARLIER classes (strict: odds from the rolling backtest, which trains on older classes only)
#   2. compute each calibration player's nonconformity score for his ACTUAL tier
#   3. threshold = conformal quantile of those scores at level 1 - alpha
#   4. class t players get every tier whose score is under the threshold -> the prediction set
#   5. coverage = share of class t players whose actual tier is inside their set
# Score methods: lac (1 - P(tier)), aps (adaptive: add tiers from most to least likely), ord (adaptive, but the set must
# be a run of adjacent tiers). Variants: marginal (one threshold), by_pos (Mondrian: one threshold per position),
# by_tier (label-conditional: one threshold per ACTUAL tier, so even real Elite players get covered ~1-alpha of the time).
# Baseline "raw": no calibration, just take tiers until the model's own probabilities reach 1 - alpha.
import numpy as np, pandas as pd
from cf_common import load_tier_oof, cum_to_probs, qhat, scores_all, pred_sets, raw_sets, TIERS

ALPHAS = [0.2, 0.1, 0.05]; METHODS = ["lac", "aps", "ord"]
rows = []
for which in ["post", "pre"]:
    o = load_tier_oof(which)
    print(which, o.groupby("scheme").size().to_dict())
    for model in ["live", "hb"]:
        for scheme in ["LOCO", "Rolling"]:
            d = o[o.scheme == scheme].reset_index(drop=True)
            P = cum_to_probs(d[f"{model}_q1"], d[f"{model}_q2"], d[f"{model}_q3"]); y = d.tier.values - 1
            S = {m: scores_all(P, m) for m in METHODS}
            classes = sorted(d["class"].unique())
            for t in classes:
                te = np.where(d["class"].values == t)[0]
                ca = np.where(d["class"].values != t)[0] if scheme == "LOCO" else np.where(d["class"].values < t)[0]
                if len(ca) < 40: continue  # rolling: the first class has nothing earlier to calibrate on
                base = dict(set=which, model=model, scheme=scheme, test_class=t, n_cal=len(ca))
                for a in ALPHAS:
                    res = {}
                    for m in METHODS:
                        sc = S[m][ca, y[ca]]
                        res[(m, "marginal")] = pred_sets(P[te], m, qhat(sc, a))
                        mk = np.zeros((len(te), 4), bool)
                        for pos in d.pos.unique():
                            ti = d.pos.values[te] == pos; ci = d.pos.values[ca] == pos
                            if ti.any(): mk[ti] = pred_sets(P[te][ti], m, qhat(S[m][ca[ci], y[ca[ci]]], a))
                        res[(m, "by_pos")] = mk
                        thr = np.array([qhat(sc[y[ca] == k], a) if (y[ca] == k).sum() > 0 else np.inf for k in range(4)])
                        res[(m, "by_tier")] = pred_sets(P[te], m, thr)
                    for m in ["aps", "ord"]:
                        res[(m, "raw")] = raw_sets(P[te], 1 - a, m)
                    for (m, v), mk in res.items():
                        cov = mk[np.arange(len(te)), y[te]]
                        rows.append(pd.DataFrame({**base, "alpha": a, "method": m, "variant": v, "pos": d.pos.values[te],
                                                  "id": d.id.values[te], "tier": y[te] + 1, "covered": cov, "size": mk.sum(1),
                                                  "has_elite": mk[:, 0], "mask": [''.join('1' if b else '0' for b in r) for r in mk],
                                                  "p_elite": P[te][:, 0], "p_any": 1 - P[te][:, 3]}))
R = pd.concat(rows, ignore_index=True)
R.to_csv("out/cf_tier_players.csv.gz", index=False)

key = ["set", "model", "scheme", "alpha", "method", "variant"]
summ = R.groupby(key).agg(n=("covered", "size"), coverage=("covered", "mean"), avg_size=("size", "mean"),
                          singleton=("size", lambda s: (s == 1).mean()), all4=("size", lambda s: (s == 4).mean())).reset_index()
summ["target"] = 1 - summ.alpha
# coverage for players who actually reached a tier (the ones that matter) and for each actual tier
hit = R[R.tier < 4].groupby(key).covered.mean().rename("coverage_hits")
summ = summ.merge(hit, on=key)
summ["worst_class"] = R.groupby(key + ["test_class"]).covered.mean().groupby(key).min().values
summ["best_class"] = R.groupby(key + ["test_class"]).covered.mean().groupby(key).max().values
summ.round(4).to_csv("out/cf_tier_summary.csv", index=False)
R.groupby(key + ["pos"]).agg(n=("covered", "size"), coverage=("covered", "mean"), avg_size=("size", "mean")).reset_index().round(4).to_csv("out/cf_tier_by_pos.csv", index=False)
R.assign(actual=R.tier.map(lambda k: TIERS[k - 1])).groupby(key + ["actual"]).agg(n=("covered", "size"), coverage=("covered", "mean")).reset_index().round(4).to_csv("out/cf_tier_by_actual.csv", index=False)
R.groupby(key + ["test_class"]).agg(n=("covered", "size"), coverage=("covered", "mean"), avg_size=("size", "mean")).reset_index().round(4).to_csv("out/cf_tier_by_class.csv", index=False)
# coverage by how good the model thought the player was (conditional coverage check)
R["p_any_bin"] = pd.cut(R.p_any, [0, .05, .15, .3, .5, .7, 1.0], include_lowest=True).astype(str)
R.groupby(key + ["p_any_bin"]).agg(n=("covered", "size"), coverage=("covered", "mean"), avg_size=("size", "mean")).reset_index().round(4).to_csv("out/cf_tier_by_pbin.csv", index=False)

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
print(summ[(summ.model == "live")].round(3).to_string(index=False))
