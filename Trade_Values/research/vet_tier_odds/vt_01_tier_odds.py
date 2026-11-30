"""M7 research (Kyle 2026-11-29): Elite / Starter / Flex / Bench odds for NFL veterans.

Question: can the dynasty model's own next-season projection (ppg_next, point in time) give honest tier odds for veterans?
Tiers = next-season finish by total full-PPR points at the position: Elite top QB8/RB8/WR12/TE6, Starter to 16/16/24/12,
Flex to 24/24/36/18, Bench otherwise (same cut-offs as the prospect models).

Data (all already in the repos, nothing downloaded):
  Football Trade_Values/history/values/values_S.csv   point-in-time snapshots; last week of season S, dynasty rows
  prospect-actuary data/production.json + data/players.json   actual season totals (nflverse fantasy_points_ppr)
Methods, each fit only on seasons before the target season (rolling origin, targets 2019-2025):
  A  engine-style: points = games x PPG, PPG ~ Normal(ppg_next, sd_pos), games drawn from the training seasons'
     next-season games of players in the same (position, games-this-season band, age band); tier lines = median Nth-place
     points of the training seasons. Monte Carlo, 4,000 draws.
  B  baseline "last finish": P(tier | this season's finish bucket at the position), training-season frequencies.
  C  baseline "base rate": P(tier | position) among players in the snapshot.
Scores: Brier on the three cumulative events, 4-class log loss, calibration bins. Output: vt_results.json, vt_scores.csv.
Run: python3 vt_01_tier_odds.py <Football repo root> <prospect-actuary root>
"""
import json, sys, math, csv, random
from collections import defaultdict
import pandas as pd, numpy as np

FB, SITE = sys.argv[1], sys.argv[2]
OUT = FB + "/Trade_Values/research/vet_tier_odds/"
T = {"QB": [8, 16, 24], "RB": [8, 16, 24], "WR": [12, 24, 36], "TE": [6, 12, 18]}
POS = list(T)
rng = np.random.default_rng(20261130)

# ---- actual season totals, by gsis id ----
players = json.load(open(SITE + "/data/players.json"))["players"]
gsis = {p["id"]: p.get("gsis") for p in players}
prod = json.load(open(SITE + "/data/production.json"))
cols = prod["cols"]; ci = {c: i for i, c in enumerate(cols)}
act = {}   # (gsis, season) -> (games, pts)
pos_of = {p["id"]: p["pos"] for p in players}
season_rows = defaultdict(list)   # (season, pos) -> list of pts (for finish ranks)
for pid, rec in prod["players"].items():
    g = gsis.get(pid)
    for r in rec["s"]:
        s, games, pts = r[ci["season"]], r[ci["games"]], r[ci["ppr_pts"]]
        if g: act[(g, s)] = (games, pts)
        if pos_of.get(pid) in T: season_rows[(s, pos_of[pid])].append((pts, g))
finish = {}   # (gsis, season) -> rank at position by total points
lineN = {}    # (season, pos) -> [pts of Nth place for the 3 cut-offs]
for (s, p), rows in season_rows.items():
    rows.sort(key=lambda x: -x[0])
    for k, (pts, g) in enumerate(rows):
        if g: finish[(g, s)] = k + 1
    lineN[(s, p)] = [rows[n - 1][0] if len(rows) >= n else 0 for n in T[p]]
LAST = prod["last"]

# ---- point-in-time snapshots: last week of each season, dynasty rows ----
snap = []
for S in range(2016, 2025):
    d = pd.read_csv(f"{FB}/Trade_Values/history/values/values_{S}.csv")
    d = d[(d.format == "dynasty") & (d.week == d.week.max()) & d.pos.isin(POS) & d.ppg_next.notna()].copy()
    d["S"] = S
    snap.append(d)
snap = pd.concat(snap, ignore_index=True)
def tier_of(g, s, p):
    r = finish.get((g, s))
    if r is None: return 3
    for k, n in enumerate(T[p]):
        if r <= n: return k
    return 3
snap["y"] = [tier_of(g, S + 1, p) for g, S, p in zip(snap.player_id, snap.S, snap.pos)]
snap["g_next"] = [act.get((g, S + 1), (0, 0))[0] for g, S in zip(snap.player_id, snap.S)]
snap["pts_next"] = [act.get((g, S + 1), (0, 0))[1] for g, S in zip(snap.player_id, snap.S)]
snap["ppg_act"] = np.where(snap.g_next > 0, snap.pts_next / snap.g_next.clip(lower=1), np.nan)
snap["fin_now"] = [finish.get((g, S)) for g, S in zip(snap.player_id, snap.S)]
snap["gband"] = pd.cut(snap.games, [-1, 5, 11, 99], labels=["0-5", "6-11", "12+"]).astype(str)
snap["aband"] = np.where(snap.age >= 30, "30+", np.where(snap.age >= 26, "26-29", "<26"))
def fbucket(r, p):
    if r is None or (isinstance(r, float) and math.isnan(r)): return "none"
    n1, n2, n3 = T[p]
    return "E" if r <= n1 else "S" if r <= n2 else "F" if r <= n3 else ("near" if r <= n3 * 1.5 else "deep")
snap["fb"] = [fbucket(r, p) for r, p in zip(snap.fin_now, snap.pos)]
# season length of the target season (16 before 2021, 17 from 2021)
glen = lambda s: 16 if s < 2021 else 17

def method_A(train, test, target):
    out = np.zeros((len(test), 4))
    sd = {}
    for p in POS:
        tr = train[(train.pos == p) & (train.g_next >= 6)]
        res = (tr.ppg_act - tr.ppg_next).dropna()
        sd[p] = float(np.sqrt(np.mean(res ** 2))) if len(res) > 20 else 5.0
    lines = {p: np.median([lineN[(s, p)] for s in range(2017, target) if (s, p) in lineN], axis=0) for p in POS}
    # empirical next-season games share (of season length), by position x games band x age band
    pool = defaultdict(list)
    for r in train.itertuples():
        share = r.g_next / glen(r.S + 1)
        pool[(r.pos, r.gband, r.aband)].append(share); pool[(r.pos, r.gband)].append(share); pool[(r.pos,)].append(share)
    N = 4000
    for k, r in enumerate(test.itertuples()):
        pp = pool.get((r.pos, r.gband, r.aband)) or []
        if len(pp) < 30: pp = pool.get((r.pos, r.gband)) or pool[(r.pos,)]
        share = rng.choice(np.array(pp), N)
        games = np.round(share * glen(target))
        ppg = np.maximum(0, rng.normal(r.ppg_next, sd[r.pos], N))
        pts = games * ppg
        L = lines[r.pos]
        c = [(pts >= L[0]).mean(), (pts >= L[1]).mean(), (pts >= L[2]).mean()]
        out[k] = [c[0], c[1] - c[0], c[2] - c[1], 1 - c[2]]
    return out, sd, lines

def freq(train, test, key):
    out = np.zeros((len(test), 4))
    tab = defaultdict(lambda: np.ones(4))   # add-one smoothing
    for r in train.itertuples(): tab[key(r)][r.y] += 1
    base = defaultdict(lambda: np.ones(4))
    for r in train.itertuples(): base[r.pos][r.y] += 1
    for k, r in enumerate(test.itertuples()):
        v = tab[key(r)] if key(r) in tab else base[r.pos]
        out[k] = v / v.sum()
    return out

rows, preds = [], []
for target in range(2019, LAST):     # outcome season; snapshot season = target-1
    train = snap[snap.S + 1 < target]
    test = snap[snap.S + 1 == target].reset_index(drop=True)
    if not len(test): continue
    A, sd, lines = method_A(train, test, target)
    B = freq(train, test, lambda r: (r.pos, r.fb))
    C = freq(train, test, lambda r: (r.pos,))
    for name, P in (("A_engine", A), ("B_last_finish", B), ("C_base_rate", C)):
        for k, r in enumerate(test.itertuples()):
            preds.append({"target": target, "method": name, "pos": r.pos, "name": r.name, "value": r.value_100k,
                          "p": [round(x, 4) for x in P[k]], "y": int(r.y)})
    rows.append({"target": target, "n": len(test), "sd": {p: round(v, 2) for p, v in sd.items()}})

P = pd.DataFrame(preds)
P.assign(p=P.p.map(lambda x: " ".join(map(str, x)))).to_csv(OUT + "vt_preds.csv", index=False)
def scores(df):
    p = np.array(df.p.tolist()); y = df.y.values
    cum = np.cumsum(p, axis=1)[:, :3]; ycum = np.stack([(y <= j).astype(float) for j in range(3)], axis=1)
    brier = ((cum - ycum) ** 2).mean(axis=0)
    ll = -np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-6, 1)))
    return {"n": len(df), "brier_elite": brier[0], "brier_starter_plus": brier[1], "brier_flex_plus": brier[2], "logloss": ll}
S_ = []
for m in P.method.unique():
    d = P[P.method == m]
    S_.append({"method": m, "pos": "ALL", "target": "all", **scores(d)})
    for p in POS: S_.append({"method": m, "pos": p, "target": "all", **scores(d[d.pos == p])})
    for t in sorted(d.target.unique()): S_.append({"method": m, "pos": "ALL", "target": int(t), **scores(d[d.target == t])})
SC = pd.DataFrame(S_)
for c in ["brier_elite", "brier_starter_plus", "brier_flex_plus", "logloss"]: SC[c] = SC[c].round(4)
SC.to_csv(OUT + "vt_scores.csv", index=False)
# calibration: cumulative events, 10 bins, pooled
cal = {}
for m in P.method.unique():
    d = P[P.method == m]; p = np.cumsum(np.array(d.p.tolist()), axis=1); y = d.y.values
    cal[m] = {}
    for j, ev in enumerate(["elite", "starter_plus", "flex_plus"]):
        pr, yy = p[:, j], (y <= j).astype(float); b = []
        for lo in np.arange(0, 1, 0.1):
            msk = (pr >= lo) & (pr < lo + 0.1 + (1e-9 if lo >= 0.9 else 0))
            if msk.sum(): b.append({"lo": round(lo, 1), "n": int(msk.sum()), "pred": round(float(pr[msk].mean()), 3), "obs": round(float(yy[msk].mean()), 3)})
        cal[m][ev] = b
# examples: the 2025 predictions (snapshot end of 2024) for the top 15 by value
ex = P[(P.target == LAST - 1) & (P.method == "A_engine")].sort_values("value", ascending=False).head(15)
json.dump({"seasons": rows, "calibration": cal, "scores": S_, "examples": ex.to_dict("records"),
           "n_snapshots": int(len(snap)), "base_rates": snap.groupby("pos").y.value_counts(normalize=True).round(3).unstack().to_dict()},
          open(OUT + "vt_results.json", "w"), default=float, indent=1)
print(SC[SC.target == "all"].to_string(index=False))
print(SC[(SC.pos == "ALL") & (SC.target != "all")].pivot(index="target", columns="method", values="logloss"))
