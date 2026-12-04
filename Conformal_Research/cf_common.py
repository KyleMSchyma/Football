# Shared helpers for the conformal prediction research (2026-12-04, RESEARCH ONLY). Run scripts from Conformal_Research/.
#
# Conformal prediction in one line: take a model's past OUT-OF-SAMPLE mistakes (the "calibration set"), find how big a
# mistake you must allow to cover 80% (or 90%...) of them, and allow that much on every new prediction. If past and
# future players are exchangeable, the new range covers the truth at least 80% of the time, whatever the model is.
import numpy as np, pandas as pd

TIERS = ["Elite", "Starter", "Flex", "Bench"]          # tier 1..4 = top / middle / low / no tier season in NFL years 1-3
POS = ["QB", "RB", "WR", "TE"]
ROOT = ".."


def cum_to_probs(q1, q2, q3):
    """Cumulative tier odds (P top, P top-2, P any) -> 4 tier probabilities (Elite, Starter, Flex, Bench)."""
    q1, q2, q3 = (np.asarray(x, float) for x in (q1, q2, q3))
    q2 = np.maximum(q2, q1); q3 = np.maximum(q3, q2)
    p = np.column_stack([q1, q2 - q1, q3 - q2, 1 - q3]).clip(0, 1)
    return p / p.sum(1, keepdims=True)


def qhat(scores, alpha):
    """Conformal quantile: the ceil((n+1)(1-alpha))-th smallest calibration score (finite-sample correction)."""
    s = np.sort(np.asarray(scores, float)); n = len(s)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return np.inf if k > n else s[k - 1]


# ---------------------------------------------------------------- tier prediction sets (classification)
def order_greedy(p):
    """Label order for APS: most likely tier first."""
    return np.argsort(-p, axis=1, kind="stable")


def order_contiguous(p):
    """Label order for the ORDINAL set: start at the most likely tier, then add whichever neighbour (one tier up or one
    tier down) is more likely, so every set is a run of adjacent tiers ("Starter to Flex"), never "Elite or Bench"."""
    out = np.zeros_like(p, dtype=int)
    for i, r in enumerate(p):
        lo = hi = int(np.argmax(r)); seq = [lo]
        while len(seq) < 4:
            up = r[lo - 1] if lo > 0 else -1; dn = r[hi + 1] if hi < 3 else -1
            if up >= dn: lo -= 1; seq.append(lo)
            else: hi += 1; seq.append(hi)
        out[i] = seq
    return out


def scores_all(p, method):
    """Nonconformity score of EVERY label (n x 4). Bigger = the model found that tier stranger.
    lac: 1 - P(tier).  aps / ord: probability mass you must add (in that method's label order) to reach the tier."""
    if method == "lac":
        return 1 - p
    order = order_greedy(p) if method == "aps" else order_contiguous(p)
    s = np.zeros_like(p)
    for i in range(len(p)):
        s[i, order[i]] = np.cumsum(p[i, order[i]])
    return s


def pred_sets(p, method, thr):
    """Boolean n x 4 set membership. thr is a scalar or a length-4 array (label-conditional thresholds).
    The most likely tier is always included (never an empty set; this can only raise coverage)."""
    s = scores_all(p, method)
    m = s <= np.asarray(thr)
    m[np.arange(len(p)), p.argmax(1)] = True
    return m


def raw_sets(p, level, method):
    """NOT conformal: take tiers in the method's order until the model's own probabilities add up to `level`."""
    order = order_greedy(p) if method != "ord" else order_contiguous(p)
    m = np.zeros_like(p, dtype=bool)
    for i in range(len(p)):
        c = 0
        for j in order[i]:
            m[i, j] = True; c += p[i, j]
            if c >= level - 1e-12: break
    return m


def set_label(row):
    idx = [j for j in range(4) if row[j]]
    if len(idx) == 1: return TIERS[idx[0]]
    if idx == list(range(idx[0], idx[-1] + 1)) and len(idx) > 2: return f"{TIERS[idx[0]]} to {TIERS[idx[-1]]}"
    return " or ".join(TIERS[j] for j in idx)


# ---------------------------------------------------------------- loaders
def load_tier_oof(which):
    """Out-of-sample tier odds for every past prospect, from earlier research (same players and folds as PR #75 / #78).
    which = 'post' (drafted players) or 'pre' (all college prospects). Returns one row per player x scheme with
    tier (1-4) and probability columns for the live model and the Bayesian full-pooling model (PR #78)."""
    ct = pd.read_csv(f"{ROOT}/Course_Technique_Audit/tests/ct_{which}_oof.csv")[["pos", "id", "class", "tier", "scheme"]]
    if which == "post":
        import glob
        lv = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{ROOT}/Course_Technique_Audit/tests/ct_post_ladder_oof_*.csv"))])
        lv = lv.drop_duplicates(["scheme", "id"])[["pos", "id", "scheme", "live_q1", "live_q2", "live_q3"]]
    else:
        chosen = {"QB": "enet", "RB": "enet", "WR": "glm", "TE": "ens"}
        rows = []
        for P, m in chosen.items():
            l = pd.read_csv(f"{ROOT}/PreDraft_Model/pd_{P}_oof.csv")
            rows.append(pd.DataFrame({"pos": P, "id": l.athlete_id.astype(str) + " " + l["class"].astype(str), "scheme": l.scheme,
                                      "live_q1": l[f"p1_{m}"], "live_q2": l[f"p2_{m}"], "live_q3": l[f"p3_{m}"]}))
        lv = pd.concat(rows)
    o = ct.merge(lv, on=["pos", "id", "scheme"], how="inner")
    hb = pd.concat([pd.read_csv(f"{ROOT}/Hierarchical_Bayes/out/hb_{which}_{s}_complete_oof.csv") for s in ["Rolling", "LOCO"]])
    hb = hb.rename(columns={"q1": "hb_q1", "q2": "hb_q2", "q3": "hb_q3"})[["pos", "id", "scheme", "hb_q1", "hb_q2", "hb_q3"]]
    o = o.merge(hb, on=["pos", "id", "scheme"], how="inner").dropna()
    return o.reset_index(drop=True)
