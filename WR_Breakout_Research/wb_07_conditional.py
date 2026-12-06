"""WR breakout research, step 2 check: how much of the model edge is just 'who plays 8+ games next season'?
Re-scores the out-of-sample predictions only on WRs who did play 8+ games in t+1 (the stick rule needs 8 games, so
availability alone separates tagged from untagged players). -> out/wb_within8_auc.csv"""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
RNG = np.random.default_rng(7)
MODELS = ["Baseline", "GLM", "Elastic net", "Hier. Bayes", "Random forest", "XGBoost"]
d = pd.read_csv("out/wb_labels.csv", low_memory=False)[["player_id", "season", "g1"]]
P = pd.read_csv("out/wb_oof_preds.csv").merge(d, on=["player_id", "season"])
rows = []
for t in P.target.unique():
    q = P[(P.target == t) & (P.g1 >= 8)].reset_index(drop=True)
    pids = q.player_id.unique(); idx = {p: np.where(q.player_id.values == p)[0] for p in pids}
    S = [np.concatenate([idx[p] for p in RNG.choice(pids, len(pids))]) for _ in range(1000)]
    for m in MODELS:
        dA = [roc_auc_score(q.y.values[s], q[m].values[s]) - roc_auc_score(q.y.values[s], q.Baseline.values[s]) for s in S]
        rows.append({"target": t, "model": m, "n": len(q), "events": int(q.y.sum()), "AUC_within_8plus": roc_auc_score(q.y, q[m]),
                     "dAUC_vs_base": np.mean(dA), "lo": np.percentile(dA, 2.5), "hi": np.percentile(dA, 97.5)})
r = pd.DataFrame(rows); r.to_csv("out/wb_within8_auc.csv", index=False); print(r.round(3).to_string())
