"""Sophomore preview, step 4: 2028 class vs past classes, and best / average / worst-case scenarios.

Kyle 2026-12-06 (agreed to the four recommendations in the thread):
  1. Scenarios = simulate the class: each 2028 sophomore's outcome is drawn from what happened to past sophomores
     at the same position and sophomore grade. Worst = 10th percentile, average = median, best = 90th percentile.
  2. Past classes get the same treatment as 2028: every sophomore of a high-school class is scored on his first two
     college years (out-of-class), and the same top N per position is taken (QB 12, RB 20, WR 32). The outcome line
     counts only players DRAFTED AS JUNIORS (3 years out of high school), as Kyle asked.
  3. Junior = drafted 3 years after his high-school class (true juniors + redshirt sophomores who declare).
  4. QB, RB, WR only (TE has no skill at the sophomore stage).

Inputs (all in this repo): out/so_<POS>_oof.csv (LOCO sophomore scores, chosen model), PreDraft_Model/pd_pool.rds
(years out of high school -> HS class), out/so_2028_board_no_transfer.csv (the 2028 board).
Comparison cohorts: HS classes 2007-2018 (projected junior classes 2010-2021). Later HS classes still have players
in college / within three NFL seasons, so their outcomes are incomplete.
Run: python3 -I so_04_scenarios.py   (from Sophomore_Preview/)
"""
import json, os
import numpy as np, pandas as pd, pyreadr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
POS = ["QB", "RB", "WR"]; K = {"QB": 12, "RB": 20, "WR": 32}
CHOSEN = {"QB": "enet", "RB": "enet", "WR": "glm"}
GR = ["D", "C", "B", "A", "A+"]; CUTS = [0, .25, .65, .85, .95, 1.0001]
COH = list(range(2007, 2019)); NSIM = 20000; rng = np.random.default_rng(2026)

def grade(p): return GR[np.searchsorted(CUTS, p, side="right") - 1]

pool = pyreadr.read_r(os.path.join(HERE, "..", "PreDraft_Model", "pd_pool.rds"))[None]
pool["hs"] = (pool["class"] - pool["yrs_since_hs"]).astype(int)
hist = []
for P in POS:
    o = pd.read_csv(os.path.join(OUT, f"so_{P}_oof.csv"), dtype={"athlete_id": str})
    o = o[(o.scheme == "LOCO") & (o.visible)].copy(); m = CHOSEN[P]
    o["score"] = o[f"SOPH_p1_{m}"] + o[f"SOPH_p2_{m}"] + o[f"SOPH_p3_{m}"]
    ref = np.sort(o.loc[o.drafted == 1, "score"].values)
    o["pct"] = np.searchsorted(ref, o.score, side="right") / len(ref)
    o["grade"] = [grade(x) for x in o.pct]; o["position"] = P
    o["full_score"] = o[f"FULL_p1_{m}"] + o[f"FULL_p2_{m}"] + o[f"FULL_p3_{m}"]
    allo = pd.read_csv(os.path.join(OUT, f"so_{P}_oof.csv"), usecols=["scheme", "drafted", f"FULL_p1_{m}", f"FULL_p2_{m}", f"FULL_p3_{m}"])
    allo = allo[(allo.scheme == "LOCO") & (allo.drafted == 1)]
    reff = np.sort((allo[f"FULL_p1_{m}"] + allo[f"FULL_p2_{m}"] + allo[f"FULL_p3_{m}"]).values)
    o["final_grade"] = [grade(x) for x in np.searchsorted(reff, o.full_score, side="right") / len(reff)]
    hist.append(o)
H = pd.concat(hist).merge(pool[["athlete_id", "position", "hs", "yrs_since_hs"]], on=["athlete_id", "position"], how="left")
assert H.hs.notna().all()
H["pts"] = 4 - H.tier                                   # tier points: top 3, middle 2, low 1, none 0
H["junior"] = ((H.drafted == 1) & (H.yrs_since_hs == 3)).astype(int)
H["jr_pts"] = H.pts * H.junior                          # outcome counted only if drafted as a junior
H["jr_hit"] = ((H.tier <= 3) & (H.junior == 1)).astype(int)
H["jr_A"] = ((H.junior == 1) & H.final_grade.isin(["A+", "A"])).astype(int)    # drafted as a junior with a final A / A+
H["jr_B"] = ((H.junior == 1) & H.final_grade.isin(["A+", "A", "B"])).astype(int)
H = H[H.hs.isin(COH)]

# ---- 1. class strength on paper: sum of top-N sophomore scores (expected tier points), per HS cohort -------------
def topn(d, P): return d[d.position == P].nlargest(K[P], "score")
rows = []
for c in COH:
    d = H[H.hs == c]
    for P in POS:
        t = topn(d, P)
        rows.append(dict(cohort=c, junior_class=c + 3, position=P, n_soph=int((d.position == P).sum()),
                         paper=t.score.sum(), jr_pts_top=t.jr_pts.sum(), jr_hits_top=t.jr_hit.sum(),
                         jr_drafted_top=t.junior.sum(),
                         jr_pts_all=d[d.position == P].jr_pts.sum(), jr_hits_all=d[d.position == P].jr_hit.sum(),
                         n_Ap=int(((d.position == P) & (d.grade == "A+")).sum()), n_A=int(((d.position == P) & (d.grade == "A")).sum()),
                         n_B=int(((d.position == P) & (d.grade == "B")).sum()),
                         jr_A=int(d[d.position == P].jr_A.sum()), jr_B=int(d[d.position == P].jr_B.sum())))
C = pd.DataFrame(rows)
B = pd.read_csv(os.path.join(OUT, "so_2028_board_no_transfer.csv"))
B = B[B.position.isin(POS)].copy()
b_rows = [dict(cohort=2025, junior_class=2028, position=P, n_soph=int((B.position == P).sum()),
               paper=B[B.position == P].nlargest(K[P], "score").score.sum(),
               n_Ap=int(((B.position == P) & (B.grade == "A+")).sum()), n_A=int(((B.position == P) & (B.grade == "A")).sum()),
               n_B=int(((B.position == P) & (B.grade == "B")).sum())) for P in POS]
C = pd.concat([C, pd.DataFrame(b_rows)], ignore_index=True)

def pctl(x, ref): return (np.sum(np.array(ref) < x) + 0.5 * np.sum(np.array(ref) == x)) / len(ref)
# class grades use the site's five-grade cut points on the percentile among the 12 past classes
# (A+ = better than every past class, A 85-95, B 65-85, C 25-65, D bottom 25%)
def class_grade(p): return grade(p)
for P in POS:
    i = C.position == P; ref = C.loc[i & (C.cohort < 2025), "paper"].values
    mu, sd = ref.mean(), ref.std(ddof=1)
    C.loc[i, "paper_pct"] = [pctl(x, ref) for x in C.loc[i, "paper"]]
    C.loc[i, "paper_z"] = (C.loc[i, "paper"] - mu) / sd
C["paper_grade"] = [class_grade(p) for p in C.paper_pct]
C["paper_rank"] = C.groupby("position").paper.rank(ascending=False, method="min").astype(int)
O = C.groupby(["cohort", "junior_class"]).agg(z=("paper_z", "mean"), paper=("paper", "sum"),
                                              jr_pts_top=("jr_pts_top", "sum"), jr_hits_top=("jr_hits_top", "sum"),
                                              jr_hits_all=("jr_hits_all", "sum")).reset_index()
O.loc[O.cohort == 2025, ["jr_pts_top", "jr_hits_top", "jr_hits_all"]] = np.nan
ref = O.loc[O.cohort < 2025, "z"].values
O["pct"] = [pctl(x, ref) for x in O.z]; O["grade"] = [class_grade(p) for p in O.pct]
O["rank"] = O.z.rank(ascending=False, method="min").astype(int)
hist_o = O[O.cohort < 2025]
print("on paper vs junior outcome, correlation across 12 classes:",
      round(np.corrcoef(hist_o.paper, hist_o.jr_pts_top)[0, 1], 2))
for P in POS:
    h = C[(C.position == P) & (C.cohort < 2025)]
    print(P, "paper vs junior pts corr", round(np.corrcoef(h.paper, h.jr_pts_top)[0, 1], 2))

# ---- 2. scenarios: resample past sophomores at the same position and sophomore grade --------------------------------
pools = {(P, g): H[(H.position == P) & (H.grade == g)][["jr_pts", "jr_hit", "junior"]].values for P in POS for g in GR}
print("resampling cells (position, grade -> past sophomores):", {f"{k[0]} {k[1]}": len(v) for k, v in pools.items()})
sims = {}
for P in POS:
    top = B[B.position == P].nlargest(K[P], "score")
    pts = np.zeros(NSIM); hits = np.zeros(NSIM); jr = np.zeros(NSIM)
    for g in top.grade:
        arr = pools[(P, g)]; draw = arr[rng.integers(0, len(arr), NSIM)]
        pts += draw[:, 0]; hits += draw[:, 1]; jr += draw[:, 2]
    sims[P] = dict(pts=pts, hits=hits, jr=jr)
for P in POS:
    cells = {g: H[(H.position == P) & (H.grade == g)][["jr_A", "jr_B"]].values for g in GR}
    a = np.zeros(NSIM); bb = np.zeros(NSIM)
    for g, n in B[B.position == P].grade.value_counts().items():
        arr = cells[g]
        for _ in range(int(n)):
            draw = arr[rng.integers(0, len(arr), NSIM)]; a += draw[:, 0]; bb += draw[:, 1]
    sims[P]["jrA"] = a; sims[P]["jrB"] = bb
sims["ALL"] = {k: sum(sims[P][k] for P in POS) for k in ["pts", "hits", "jr", "jrA", "jrB"]}
# the same resampling applied to each past class checks that the method is fair (actual should sit inside 10-90%)
check = []
for c in COH:
    d = H[H.hs == c]; inside = []
    for P in POS:
        t = topn(d, P); pts = np.zeros(4000)
        for g in t.grade:
            others = H[(H.position == P) & (H.grade == g) & (H.hs != c)].jr_pts.values
            pts += others[rng.integers(0, len(others), 4000)]
        lo, hi = np.percentile(pts, [10, 90]); a = t.jr_pts.sum()
        check.append(dict(cohort=c, position=P, actual=a, p10=lo, p50=np.median(pts), p90=hi, inside=lo <= a <= hi,
                          below=a < lo, above=a > hi))
CK = pd.DataFrame(check)
print("backtest of the scenario method (each past class simulated from the OTHER classes):")
print(CK.groupby("position")[["inside", "below", "above"]].mean().round(2))

ref_pts = {P: C[(C.position == P) & (C.cohort < 2025)].jr_pts_top.values for P in POS}
ref_pts["ALL"] = hist_o.jr_pts_top.values
ref_A = {P: C[(C.position == P) & (C.cohort < 2025)].jr_A.values for P in POS}
ref_A["ALL"] = C[C.cohort < 2025].groupby("cohort").jr_A.sum().values
ref_B = {P: C[(C.position == P) & (C.cohort < 2025)].jr_B.values for P in POS}
ref_B["ALL"] = C[C.cohort < 2025].groupby("cohort").jr_B.sum().values
ref_hits = {P: C[(C.position == P) & (C.cohort < 2025)].jr_hits_top.values for P in POS}
ref_hits["ALL"] = hist_o.jr_hits_top.values
S = []
for P in POS + ["ALL"]:
    for lab, q in [("Worst case", 10), ("Average case", 50), ("Best case", 90)]:
        v = np.percentile(sims[P]["pts"], q); h = np.percentile(sims[P]["hits"], q); j = np.percentile(sims[P]["jr"], q)
        p = pctl(v, ref_pts[P]); rk = int(np.sum(ref_pts[P] > v)) + 1
        va = np.percentile(sims[P]["jrA"], q); vb = np.percentile(sims[P]["jrB"], q)
        S.append(dict(position=P, scenario=lab, sim_pctile=q, tier_points=round(v, 1), tier_hits=round(h, 1),
                      drafted_juniors=round(j, 1), jr_A_or_better=round(va, 1), jr_B_or_better=round(vb, 1),
                      past_avg_A=round(float(np.mean(ref_A[P])), 1), past_range_A=f"{int(np.min(ref_A[P]))}-{int(np.max(ref_A[P]))}",
                      past_avg_B=round(float(np.mean(ref_B[P])), 1), past_range_B=f"{int(np.min(ref_B[P]))}-{int(np.max(ref_B[P]))}",
                      rank_A_vs_12_past=int(np.sum(ref_A[P] > va)) + 1, pct_vs_past=round(p, 3), rank_vs_12_past=rk, class_grade=class_grade(p)))
S = pd.DataFrame(S)
print(S.to_string(index=False))

# ---- outputs -------------------------------------------------------------------------------------------------------------
C.round(3).to_csv(os.path.join(OUT, "so_class_compare_by_position.csv"), index=False)
O.round(3).to_csv(os.path.join(OUT, "so_class_compare_overall.csv"), index=False)
S.to_csv(os.path.join(OUT, "so_2028_scenarios.csv"), index=False)
CK.round(2).to_csv(os.path.join(OUT, "so_scenario_backtest.csv"), index=False)
print(C[C.cohort == 2025].round(3).to_string(index=False)); print(O.round(3).to_string(index=False))

# site data (prospect-actuary /sophomores-2028/)
site = dict(
    generated="2026-12-06",
    note="Research preview: true sophomores (HS class 2025) graded on their first two college seasons, projected as 2028 juniors.",
    top_n=K,
    board=[dict(position=r.position, rank=int(r.pos_rank), name=r["name"], team=r.team, stars=None if pd.isna(r.recruit_stars) else int(r.recruit_stars),
                p_top=round(r.p_top, 3), p_any=round(r.p_any, 3), score=round(r.score, 3), pctile=round(r.pctile, 3), grade=r.grade)
           for _, r in B.sort_values(["position", "pos_rank"]).groupby("position").head(40).iterrows()],
    classes=[dict(junior_class=int(r.junior_class), position=r.position, paper=round(r.paper, 2), rank=int(r.paper_rank), grade=r.paper_grade,
                  n_Ap=int(r.n_Ap), n_A=int(r.n_A), n_B=int(r.n_B),
                  jr_A=None if pd.isna(r.get("jr_A")) else int(r.jr_A), jr_B=None if pd.isna(r.get("jr_B")) else int(r.jr_B),
                  jr_hits=None if pd.isna(r.get("jr_hits_top")) else int(r.jr_hits_top),
                  jr_pts=None if pd.isna(r.get("jr_pts_top")) else int(r.jr_pts_top)) for _, r in C.iterrows()],
    overall=[dict(junior_class=int(r.junior_class), z=round(r.z, 3), rank=int(r["rank"]), grade=r.grade,
                  jr_hits=None if r.cohort == 2025 else int(r.jr_hits_top), jr_pts=None if r.cohort == 2025 else int(r.jr_pts_top)) for _, r in O.iterrows()],
    scenarios=S.to_dict(orient="records"),
    method_check={P: dict(zip(["inside", "below", "above"], CK[CK.position == P][["inside", "below", "above"]].mean().round(2).tolist())) for P in POS},
)
# grade moves (sophomore grade -> final pre-draft grade), drafted players, from step 3
hg = pd.read_csv(os.path.join(OUT, "so_hist_grades.csv")); hg = hg[(hg.drafted == 1) & (hg.visible.astype(str) == "True") & hg.position.isin(POS)].copy()
hg["d"] = hg.full_grade.map(GR.index) - hg.soph_grade.map(GR.index)
site["grade_moves"] = [dict(position=P, grade=g, n=int(len(x)), up=round((x.d > 0).mean(), 2), same=round((x.d == 0).mean(), 2),
                            down=round((x.d < 0).mean(), 2), up2=round((x.d >= 2).mean(), 2), down2=round((x.d <= -2).mean(), 2))
                       for P in POS for g in GR[::-1] for x in [hg[(hg.position == P) & (hg.soph_grade == g)]]]
with open(os.path.join(OUT, "so_2028_site.json"), "w") as f: json.dump(site, f, indent=1)

# charts
fig, axes = plt.subplots(1, 4, figsize=(15, 4.2))
for ax, P in zip(axes, POS + ["ALL"]):
    d = (C[C.position == P] if P != "ALL" else O.assign(paper=O.z)).sort_values("junior_class")
    col = ["#7B3FA0" if c == 2028 else "#0072B2" for c in d.junior_class]
    ax.bar(d.junior_class.astype(str), d.paper, color=col)
    ax.set_title(f"{P}: on paper (top {K[P]} sophomores)" if P != "ALL" else "All three: average z-score")
    ax.tick_params(axis="x", rotation=60, labelsize=8)
fig.suptitle("2028 sophomores vs past classes at the same stage (purple = 2028)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "so_plot_class_compare.png"), dpi=130); plt.close(fig)
fig, axes = plt.subplots(1, 4, figsize=(15, 4.2))
for ax, P in zip(axes, POS + ["ALL"]):
    ax.hist(sims[P]["pts"], bins=40, color="#BBBBBB")
    for q, c in [(10, "#D55E00"), (50, "#000000"), (90, "#009E73")]: ax.axvline(np.percentile(sims[P]["pts"], q), color=c, lw=2)
    for v in ref_pts[P]: ax.plot(v, 0, "|", color="#0072B2", ms=14, mew=2)
    ax.set_title(f"{P}: drafted-junior tier points"); ax.set_yticks([])
fig.suptitle("2028 scenarios (grey = 20,000 simulations; red worst 10%, black average, green best 10%; blue ticks = past classes' actual)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "so_plot_2028_scenarios.png"), dpi=130); plt.close(fig)
print("written")
