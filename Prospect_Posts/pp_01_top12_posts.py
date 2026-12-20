"""
Top 12 2027 prospect posts: three images per player, built only from this repo's model outputs.

  1 why_<slug>.png       Why he's rated this way: the pre-draft model's SHAP drivers (what pushed his
                         college-profile grade up or down vs an average past prospect at his position),
                         each with his value and percentile, then what the mock draft slot does to his odds.
  2 compare_<slug>.png   The top 12 side by side: shared drivers as within-position percentiles, his row
                         highlighted, grades, elite-tier odds and value on the right.
  3 card_<slug>.png      Scorecard: rank, pre/post/mixed grades, tier odds, value, projected PPG,
                         mock pick range and the three closest past prospects (comps).

Ranking: the site's /rookie-rankings/ order (Value, site default league, mixed model), saved from the
2026-11-25 weekly run in outputs/site_rookies_2026-11-25.json.

Comps (Kyle, 2026-11-29): every input is turned into a percentile within position against past
prospects, so every input is judged on the same 0-100 scale. Distance = weighted mean absolute
percentile gap. College inputs are weighted by how much each moves the pre-draft grade (mean |SHAP|
over the scored prospects); draft slot gets the same total weight as the college profile (50/50),
because the post-draft model is mostly draft slot. Pool = drafted players at the position,
2010-2023 classes (NFL years 1-3 known). Similarity = 100 - gap. Inputs missing for either player
are skipped for that pair. A comp is a profile match, not a prediction.

Inputs: PreDraft_Model/pd_pool.rds, pd_player_grades.csv, pd_<POS>_shap_prospects.csv;
        PostDraft_Model/pd_post_2027_mock_grades.csv, pd_post_2027_mock_proj_ppg.csv;
        outputs/site_rookies_2026-11-25.json (site values and OVR ranks).
Run:    python3 pp_01_top12_posts.py   (pandas, matplotlib, pyreadr). OUT env sets the image folder.
"""
import json, os, re
import numpy as np, pandas as pd, pyreadr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Ellipse, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUTD = os.path.join(HERE, "outputs"); os.makedirs(OUTD, exist_ok=True)
IMG = os.environ.get("OUT", os.path.join(OUTD, "images")); os.makedirs(IMG, exist_ok=True)
pdr = lambda *p: os.path.join(ROOT, *p)
N = int(os.environ.get("N", 12))          # N=24 builds the rookie top 24 (Kyle 2026-12-19: images for #7-24)
FROM = int(os.environ.get("FROM", 1))     # first rank to draw; earlier ranks still load (heatmap groups, position ranks)
GROUP = 12                                  # heatmap shows the block of 12 the player sits in (1-12, 13-24)

for f in fm.findSystemFonts():
    if "Inter" in f: fm.fontManager.addfont(f)
BG, PANEL, INK, MUTED, DIM, OR, GRN, RED, GRID = ("#0d1525", "#131d33", "#eef2f8", "#93a3bd", "#5d6b84",
                                                  "#f28c28", "#47cf98", "#f07373", "#22304d")
plt.rcParams.update({"font.family": "Inter", "text.color": INK, "figure.facecolor": BG, "axes.facecolor": BG})
TIERS = {"QB": ("QB8", "QB16", "QB24"), "RB": ("RB8", "RB16", "RB24"), "WR": ("WR12", "WR24", "WR36"),
         "TE": ("TE6", "TE12", "TE18")}
# school colors (primary, secondary) for the initials badge; no logos or photos (Kyle, 2026-11-29)
SCHOOL = {"Ohio State": ("#BB0000", "#B0B7BC"), "Indiana": ("#990000", "#EEEDEB"), "Texas": ("#BF5700", "#FFFFFF"),
          "Notre Dame": ("#0C2340", "#C99700"), "Oklahoma State": ("#FF7300", "#000000"),
          "Miami (FL)": ("#005030", "#F47321"), "Florida": ("#0021A5", "#FA4616"), "Mississippi": ("#14213D", "#CE1126"),
          "Rutgers": ("#CC0033", "#FFFFFF"), "Alabama": ("#9E1B32", "#FFFFFF"), "Utah": ("#CC0000", "#FFFFFF"),
          "Arizona State": ("#8C1D40", "#FFC627"), "Boise State": ("#0033A0", "#D64309"), "LSU": ("#461D7C", "#FDD023"),
          "South Carolina": ("#73000A", "#FFFFFF"), "Oregon": ("#154733", "#FEE123"), "Virginia Tech": ("#630031", "#CF4420"),
          "Texas A&M": ("#500000", "#FFFFFF"), "Missouri": ("#F1B82D", "#000000"), "Louisville": ("#AD0000", "#000000")}
SCHOOL_SHOW = {"Mississippi": "Ole Miss"}
LABEL = {"yrs_since_hs": "Years out of high school", "recruit_rating": "Recruiting rating", "power5": "Power 5 school",
         "college_seasons": "College seasons", "transferred": "Transferred", "early": "Early declare",
         "final_short": "Short final season", "recruit_missing": "No recruiting rating", "ever_breakout": "Broke out",
         "p_rec": "Receptions", "p_rec_yds": "Receiving yards", "p_rec_td": "Receiving TDs", "p_ypr": "Yards per catch",
         "p_rec_share": "Share of team catches", "p_dominator": "Dominator rating", "p_ypta": "Yards per team pass att.",
         "best_dominator": "Best-season dominator", "career_rec_yds": "Career receiving yards",
         "career_rush_yds": "Career rushing yards", "featured_seasons": "Featured seasons", "breakout_yrs": "Breakout seasons",
         "p_att": "Pass attempts", "p_comp_pct": "Completion %", "p_ypa": "Yards per attempt", "p_aya": "Adj. yards/attempt",
         "p_td_rate": "TD rate", "p_int_rate": "INT rate", "p_pass_share": "Share of team passes",
         "p_rush_yds": "Rushing yards", "p_rush_td": "Rushing TDs", "best_aya": "Best-season adj. yards/att",
         "career_att": "Career pass attempts", "starter_seasons": "Starting seasons", "p_car": "Carries",
         "p_ypc": "Yards per carry", "p_car_share": "Share of team carries", "p_scrim_share": "Share of team scrimmage yds",
         "p_td_share": "Share of team TDs", "best_scrim_share": "Best-season scrimmage share", "career_rec": "Career receptions"}
SHORT = {"recruit_rating": "Recruiting", "yrs_since_hs": "Years since HS", "p_rec_yds": "Receiving yards",
         "p_dominator": "Dominator", "power5": "Power 5", "best_aya": "Adj. yards/att", "p_comp_pct": "Completion %",
         "p_pass_share": "Pass share", "best_scrim_share": "Scrimmage share", "p_ypc": "Yards per carry",
         "final_short": "Short final season", "p_rush_td": "Rushing TDs"}
LOWER_BETTER = {"yrs_since_hs", "p_int_rate", "college_seasons"}   # stats where lower really is better (same as pp_04)
BINARY = {"power5", "transferred", "early", "final_short", "recruit_missing", "ever_breakout"}
COUNT = {"p_rec", "p_rec_yds", "p_rec_td", "p_att", "p_rush_yds", "p_rush_td", "p_car"}   # 2026 season, 12-game pace
norm = lambda s: re.sub(r"[^a-z]", "", str(s).lower())

# ----------------------------------------------------------------------------- data
# site default league values from the site's own engine (pp_values.js); SITE=<prospect-actuary checkout> refreshes them,
# otherwise the last saved outputs/site_values.json is used
VALS = os.path.join(OUTD, "site_values.json")
if os.environ.get("SITE"):
    import subprocess
    open(VALS, "w").write(subprocess.check_output(["node", os.path.join(HERE, "pp_values.js"), os.environ["SITE"]]).decode())
site = json.load(open(VALS))
top = pd.DataFrame([dict(r=d["rookie_rank"], n=d["name"], v=d["v"], ovr=d["ovr"]) for d in site["mixed"]]).head(N)
pool = list(pyreadr.read_r(pdr("PreDraft_Model", "pd_pool.rds")).values())[0]
pool["athlete_id"] = pool.athlete_id.astype(str); pool["key"] = pool.name.map(norm)
pool["p_scrim_yds"] = pool.p_rush_yds.fillna(0) + pool.p_rec_yds.fillna(0)
pool["p_pass_yds"] = pool.p_att * pool.p_ypa
gr = pd.read_csv(pdr("PreDraft_Model", "pd_player_grades.csv")); gr["key"] = gr.name.map(norm)
mk = pd.read_csv(pdr("PostDraft_Model", "pd_post_2027_mock_grades.csv")); mk["key"] = mk.name.map(norm)
ppg = pd.read_csv(pdr("PostDraft_Model", "pd_post_2027_mock_proj_ppg.csv")); ppg["key"] = ppg.name.map(norm)
shap = {P: pd.read_csv(pdr("PreDraft_Model", f"pd_{P}_shap_prospects.csv"), dtype={"athlete_id": str}) for P in TIERS}
# importance weight per input = mean |SHAP| over scored prospects; direction = sign of value-vs-SHAP slope
W, DIR = {}, {}
for P, s in shap.items():
    w = s.groupby("variable").shap.apply(lambda x: x.abs().mean()); W[P] = w[w > 1e-9]
    DIR[P] = {v: np.sign(np.nan_to_num(np.corrcoef(g.value.astype(float), g.shap)[0, 1])) if g.value.nunique() > 1 and g.shap.std() > 0 else 0
              for v, g in s.dropna(subset=["value"]).groupby("variable")}

hist = pool[pool["class"] <= 2026]                       # percentile reference: past prospects 2010-2026
_REF = {}
def _ref(P, var):
    k = (P, var)
    if k not in _REF: _REF[k] = np.sort(hist.loc[hist.position == P, var].dropna().astype(float).values)
    return _REF[k]
def pctile(P, var, x):
    """percentile of x among past prospects at P (mid-rank for ties), 0-100"""
    ref = _ref(P, var)
    if x is None or np.isnan(x) or len(ref) == 0: return np.nan
    lo, hi = np.searchsorted(ref, x, "left"), np.searchsorted(ref, x, "right")
    return 100 * (lo + 0.5 * (hi - lo)) / len(ref)
def good_pct(P, var, x, d=None):
    """percentile oriented so 100 = best for the grade (younger, more production)"""
    p = pctile(P, var, x); d = DIR[P].get(var, 1) if d is None else d
    return p if d >= 0 else 100 - p
drafted_ref = pool[(pool.drafted == 1) & (pool["class"] <= 2026)]
def pick_pct(P, pick):
    ref = drafted_ref.loc[drafted_ref.position == P, "pick"].dropna().values
    return 100 * (np.mean(ref > pick) + 0.5 * np.mean(ref == pick))

rows = []
for _, t in top.iterrows():
    k = norm(t.n); m = mk[mk.key == k].iloc[0]; P = m.position
    me = pool[(pool.key == k) & (pool["class"] == 2027)].iloc[0]
    g = gr[(gr.key == k) & (gr["class"] == 2027)]
    # pd_player_grades.csv keeps only the top of each 2027 position board, so lower prospects (e.g. LaNorris Sellers, #15 in
    # 2026-12) have no row. Fall back to the mock file's pre-draft grade and score (same scale), and read the percentile
    # and college-only odds off the same position's graded rows by score (score -> pctile/odds is monotone, rank r >= .98)
    if len(g): g = g.iloc[0]
    else:
        gp = gr[gr.position == P].sort_values("score"); g27 = gp[gp["class"] == 2027]
        g = pd.Series(dict(grade=m.pre_grade, pctile=np.interp(m.pre_score, gp.score, gp.pctile),
                           **{c: float(np.interp(m.pre_score, g27.score, g27[c])) for c in ("p_top", "p_top2", "p_any")}))
    s = shap[P][(shap[P].athlete_id == me.athlete_id) & (shap[P]["class"] == 2027)]
    rows.append(dict(rank=int(t.r), ovr=int(t.ovr), name=t.n, pos=P, school=m.school, aid=me.athlete_id, me=me,
                     value=int(t.v), pick=int(m.pick), best_pick=int(m.best_pick), worst_pick=int(m.worst_pick),
                     team=m.team_abbr, picks=m.picks_in_mocks, age=m.age_est,
                     pre_grade=g.grade, pre_pct=g.pctile, pre_odds=(g.p_top, g.p_top2, g.p_any),
                     post_grade=m.post_grade_draft, mixed_grade=m.post_grade, faller=int(m.mixed_faller),
                     odds=(m.p_top, m.p_top2, m.p_any), odds_draft=(m.p_top_draft, m.p_top2_draft, m.p_any_draft),
                     ppg=float(ppg[ppg.key == k].proj_ppg3_mixed.iloc[0]), shap=s))
pos_rank = {}
for r in rows: pos_rank[r["pos"]] = pos_rank.get(r["pos"], 0) + 1; r["pos_rank"] = pos_rank[r["pos"]]

# ----------------------------------------------------------------------------- comps
comp_pool = pool[(pool.drafted == 1) & (pool["class"] <= 2023) & (pool.outcome_known == True)]
_CP = {}
_PP = {}
def _pick_pcts(P, vals):
    if P not in _PP: _PP[P] = np.array([pick_pct(P, x) for x in vals])
    return _PP[P]
def _comp_pct(P, v, vals):
    k = (P, v)
    if k not in _CP: _CP[k] = np.array([pctile(P, v, x) for x in vals])
    return _CP[k]
def comps(r, n=3):
    P = r["pos"]; w = W[P]; me = r["me"]; c = comp_pool[comp_pool.position == P].copy()
    mine = {v: pctile(P, v, float(me[v])) if v in me and pd.notna(me[v]) else np.nan for v in w.index}
    num = np.zeros(len(c)); den = np.zeros(len(c))
    for v, wt in w.items():
        if np.isnan(mine[v]): continue
        pc = _comp_pct(P, v, c[v].astype(float).values)
        ok = ~np.isnan(pc); num[ok] += wt * np.abs(pc[ok] - mine[v]); den[ok] += wt
    college_gap = num / np.where(den > 0, den, np.nan)
    if r.get("pick") is None or pd.isna(r.get("pick")): c["gap"] = college_gap      # not in the mock: college profile only
    else:
        mp = pick_pct(P, r["pick"]); cp = _pick_pcts(P, c.pick.values)   # comp pool rows keep the same order per position, so cached
        c["gap"] = 0.5 * college_gap + 0.5 * np.abs(cp - mp)
    c["sim"] = 100 - c.gap
    c = c.dropna(subset=["gap"]).sort_values("gap").head(n)
    out = []
    for _, x in c.iterrows():
        t = int(x.tier); tl = TIERS[P]
        bf = x.best_finish_3yr   # 60 = finished outside the top 60 (cap in the pool)
        res = (f"best {P}{int(bf)}" if bf < 60 else f"never top-60 {P}") if pd.notna(bf) else "no NFL stats"
        hit = {1: f"{tl[0]} hit", 2: f"{tl[1]} hit", 3: f"{tl[2]} hit"}.get(t, "no tier season")
        out.append(dict(name=x["name"], cls=int(x["class"]), pick=int(x.pick), sim=float(x.sim), res=res, hit=hit, tier=t))
    return out
for r in rows: r["comps"] = comps(r)

# ----------------------------------------------------------------------------- drawing helpers
pct = lambda x: "n/a" if pd.isna(x) else f"{100 * x:.0f}%"
def ordinal(n):
    n = int(round(n)); return f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
def school(r): return SCHOOL_SHOW.get(r["school"], r["school"])
def slug(r): return norm(r["name"])
def fmt_val(v, x):
    if pd.isna(x): return "n/a"
    if v in BINARY: return "yes" if x >= .5 else "no"
    if v in ("p_dominator", "p_rec_share", "p_pass_share", "p_scrim_share", "best_scrim_share", "best_dominator", "p_car_share", "p_td_share", "p_comp_pct"):
        return f"{100 * x:.0f}%"
    if v == "recruit_rating": return f"{x:.4f} (247 composite)"
    if v in ("p_ypc", "p_ypr", "p_ypa", "p_aya", "best_aya", "p_ypta"): return f"{x:.1f}"
    if v in ("p_td_rate", "p_int_rate"): return f"{100 * x:.1f}%"
    s = f"{x:,.0f}"; return s + " (12-game pace)" if v in COUNT else s
def canvas(r, kicker):
    f = plt.figure(figsize=(12, 15), dpi=100)
    f.text(.06, .955, kicker.upper(), color=OR, fontsize=17, weight="bold")
    f.text(.06, .915, r["name"], color=INK, fontsize=40, weight="heavy", family="Inter Display", va="center")
    f.text(.94, .915, f"#{r['rank']}", color=OR, fontsize=40, weight="heavy", family="Inter Display", ha="right", va="center")
    f.text(.06, .878, f"{r['pos']} · {school(r)} · 2027 class", color=MUTED, fontsize=19)
    f.text(.94, .878, "of the 2027 class", color=MUTED, fontsize=15, ha="right")
    f.text(.06, .03, "PROSPECT ACTUARY  ·  kylemschyma.github.io/prospect-actuary", color=MUTED, fontsize=13, weight="bold")
    f.text(.06, .012, "CC BY 4.0 · Data: CollegeFootballData.com (cfbfastR), nflverse, Pro Football Reference", color=DIM, fontsize=11)
    return f
def save(f, name): f.savefig(os.path.join(IMG, name), dpi=200, facecolor=BG); plt.close(f)
def box(f, x, y, w, h, fc=PANEL, ec=None, lw=0):
    f.add_artist(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.012", transform=f.transFigure,
                                fc=fc, ec=ec or fc, lw=lw))

# ----------------------------------------------------------------------------- 1. why
def driver_rows(r, k=6):
    s = r["shap"].copy(); s = s[s.shap.abs() > 1e-6].copy()
    s["a"] = s.shap.abs(); s = s.sort_values("a", ascending=False)
    keep = s.head(k); rest = s.iloc[k:].shap.sum()
    return keep, rest, len(s) - len(keep)
def takeaway(r, keep):
    ups = keep[keep.shap > 0]; dns = keep[keep.shap < 0]
    up = SHORT.get(ups.iloc[0].variable, LABEL[ups.iloc[0].variable]).lower() if len(ups) else None
    dn = SHORT.get(dns.iloc[0].variable, LABEL[dns.iloc[0].variable]).lower() if len(dns) else None
    if up and dn: a = f"{up.capitalize()} carries his college grade; {dn} is the biggest drag."
    elif up: a = f"{up.capitalize()} leads, and no input pulls his college grade down."
    else: a = f"His college profile runs below average, led by {dn}."
    e0, e1 = r["pre_odds"][0], r["odds"][0]; tl = TIERS[r["pos"]][0]
    b = (f"Mock pick {r['pick']} puts his {tl} odds at {pct(e1)}." if pd.isna(e0) else
         f"Mock pick {r['pick']} lifts his {tl} odds from {pct(e0)} to {pct(e1)}." if e1 > e0 + .03 else
         f"Mock pick {r['pick']} trims his {tl} odds from {pct(e0)} to {pct(e1)}." if e1 < e0 - .03 else
         f"Mock pick {r['pick']} keeps his {tl} odds near {pct(e1)}.")
    return a, b
def img_why(r):
    f = canvas(r, f"Why he's rated {r['mixed_grade']}  ·  {r['pos']}{r['pos_rank']}")
    keep, rest, nrest = driver_rows(r)
    f.text(.06, .835, "STEP 1  ·  HIS COLLEGE PROFILE (PRE-DRAFT MODEL)", color=OR, fontsize=14, weight="bold")
    f.text(.06, .812, f"What pushed his grade up or down vs an average past {r['pos']} prospect", color=MUTED, fontsize=14.5)
    labs = list(keep.itertuples()) + ([None] if nrest else [])
    ax = f.add_axes([.42, .40, .28, .39]); n = len(labs)
    vals = [x.shap for x in keep.itertuples()] + ([rest] if nrest else [])
    lim = max(abs(np.array(vals))) * 1.15
    for i, (x, v) in enumerate(zip(labs, vals)):
        y = n - 1 - i
        ax.barh(y, v, height=.56, color=(GRN if v > 0 else RED) if x is not None else DIM)
        yf = .40 + .39 * (y + .5) / n
        if x is None:
            f.text(.06, yf, f"All {nrest} other inputs", color=MUTED, fontsize=16, va="center")
            continue
        f.text(.06, yf + .011, LABEL[x.variable], color=INK, fontsize=17, weight="bold", va="center")
        f.text(.06, yf - .013, fmt_val(x.variable, float(r["me"][x.variable]) if x.variable in r["me"] and pd.notna(r["me"][x.variable]) else x.value),
               color=MUTED, fontsize=14.5, va="center")
        if x.variable in BINARY: note = "yes" if x.value >= .5 else "no"; note = f"{LABEL[x.variable]}: {note}"
        else:
            xv = float(r["me"][x.variable]) if pd.notna(r["me"][x.variable]) else np.nan
            gp = good_pct(r["pos"], x.variable, xv)
            lean_against = x.variable not in LOWER_BETTER and DIR[r["pos"]].get(x.variable, 1) < 0   # model leans against a normally-good stat
            clash = not np.isnan(gp) and ((x.shap < 0 and gp >= 50) or (x.shap > 0 and gp < 50))   # bar and "better/worse" disagree (TE xgboost)
            if lean_against or clash:                                                           # say it neutrally
                note = f"higher than {pctile(r['pos'], x.variable, xv):.0f}% of past {r['pos']}s"
            else: note = ("no data" if np.isnan(gp) else f"top 1% of past {r['pos']}s" if gp >= 99 else
                    f"better than {gp:.0f}% of past {r['pos']}s" if gp >= 50 else f"worse than {100 - gp:.0f}% of past {r['pos']}s")
        f.text(.94, yf, note, color=GRN if x.shap > 0 else RED, fontsize=13.5, va="center", ha="right", weight="semibold")
    ax.axvline(0, color=MUTED, lw=1.2); ax.set_xlim(-lim, lim); ax.set_ylim(-.5, n - .5)
    ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    f.text(.42, .383, "◀ lowers grade", color=RED, fontsize=12.5); f.text(.70, .383, "raises grade ▶", color=GRN, fontsize=12.5, ha="right")
    f.text(.06, .355, f"College-only grade: {r['pre_grade']} ({ordinal(100 * r['pre_pct'])} percentile of {r['pos']} prospects)",
           color=INK, fontsize=15.5, weight="semibold")
    # step 2: draft slot
    f.text(.06, .305, f"STEP 2  ·  ADD THE MOCK DRAFT SLOT (POST-DRAFT + MIXED MODEL)", color=OR, fontsize=14, weight="bold")
    f.text(.06, .282, f"Mock pick {r['pick']} ({r['team']}; range {r['best_pick']}-{r['worst_pick']} in Kyle's mocks). "
                      f"Odds of a {'/'.join(TIERS[r['pos']])} season in NFL years 1-3:", color=MUTED, fontsize=13.5)
    ax2 = f.add_axes([.06, .145, .88, .1]); tl = TIERS[r["pos"]]; xs = np.arange(3)
    ax2.bar(xs - .19, np.nan_to_num(np.array(r["pre_odds"], float)), .34, color="#3c5277", label="College profile only")
    ax2.bar(xs + .19, r["odds"], .34, color=OR, label=f"With mock pick {r['pick']}")
    for i in range(3):
        po = r["pre_odds"][i]; ax2.text(i - .19, (0 if pd.isna(po) else po) + .03, pct(po), ha="center", color=MUTED, fontsize=14)
        ax2.text(i + .19, r["odds"][i] + .03, pct(r["odds"][i]), ha="center", color=INK, fontsize=14, weight="bold")
    ax2.set_xticks(xs, [f"{t} season" for t in tl], color=INK, fontsize=14); ax2.set_ylim(0, 1.18); ax2.set_yticks([])
    [s.set_visible(False) for s in ax2.spines.values()]; ax2.tick_params(length=0)
    ax2.legend(loc="upper left", frameon=False, fontsize=12.5, labelcolor=MUTED, ncol=2, bbox_to_anchor=(0, 1.42))
    a, b = takeaway(r, keep)
    box(f, .06, .055, .88, .052, fc="#1b2742")
    f.text(.08, .089, a, color=INK, fontsize=14.5, weight="bold", va="center")
    f.text(.08, .067, b + (" Mixed-model faller bump applied." if r["faller"] else ""), color=INK, fontsize=14.5, va="center")
    save(f, f"{r['rank']:02d}_{slug(r)}_1_why.png")
    return a, b

# ----------------------------------------------------------------------------- 2. compare
COLS = [("Production", {"WR": "p_rec_yds", "TE": "p_rec_yds", "RB": "p_scrim_yds", "QB": "p_pass_yds"}),
        ("Share of\noffense", {"WR": "p_dominator", "TE": "p_dominator", "RB": "best_scrim_share", "QB": "p_pass_share"}),
        ("Efficiency", {"WR": "p_ypta", "TE": "p_ypta", "RB": "p_ypc", "QB": "best_aya"}),
        ("Youth", {P: "yrs_since_hs" for P in TIERS}),
        ("Recruiting", {P: "recruit_rating" for P in TIERS})]
def cmp_matrix():
    M = []
    for r in rows:
        row = []
        for _, mp in COLS:
            v = mp[r["pos"]]; x = float(r["me"][v]) if pd.notna(r["me"][v]) else np.nan
            row.append(good_pct(r["pos"], v, x, d=-1 if v == "yrs_since_hs" else 1))
        row.append(pick_pct(r["pos"], r["pick"])); M.append(row)
    return np.array(M)
M = cmp_matrix()
def cell_color(p):
    if np.isnan(p): return "#26324a"
    lo, mid, hi = np.array([0xa8, 0x3a, 0x45]) / 255, np.array([0x26, 0x32, 0x4a]) / 255, np.array([0x1f, 0x9e, 0x74]) / 255
    t = p / 100; return tuple(lo + (mid - lo) * t / .5) if t < .5 else tuple(mid + (hi - mid) * (t - .5) / .5)
def img_compare(hl):
    r0 = rows[hl]; g0 = hl // GROUP * GROUP; grp = range(g0, min(g0 + GROUP, len(rows)))
    f = canvas(r0, "How the top 12 compare" if g0 == 0 else f"How #{g0 + 1}-{grp[-1] + 1} compare")
    f.text(.06, .838, "Each cell: percentile vs past prospects at the same position (100 = best, younger = higher).",
           color=MUTED, fontsize=13.5)
    heads = [c for c, _ in COLS] + ["Draft\nslot"]; tails = ["Pre", "Mixed", "Elite\nodds", "Value"]
    x0, nameW, cw, tw = .06, .215, .069, .058; top_y, rh = .79, .052
    xs = [x0 + nameW + i * cw for i in range(len(heads))]; xt = [xs[-1] + cw + .012 + i * tw for i in range(3)] + [xs[-1] + cw + .012 + 3 * tw + .012]
    for x, h in zip(xs, heads): f.text(x + cw / 2, top_y + .006, h, ha="center", va="bottom", color=INK, fontsize=12.5, weight="bold")
    for x, h in zip(xt, tails): f.text(x + tw / 2, top_y + .006, h, ha="center", va="bottom", color=INK, fontsize=12.5, weight="bold")
    for k, i in enumerate(grp):
        r = rows[i]; y = top_y - (k + 1) * rh; me = i == hl
        if me: box(f, x0 - .012, y - .003, .904, rh + .006 - .004, fc="#2b2416", ec=OR, lw=2.2)
        f.text(x0, y + rh * .62, f"{r['rank']}. {r['name']}", color=INK if me else "#d9e0ec", fontsize=14.5, weight="heavy" if me else "semibold", va="center")
        f.text(x0 + .028, y + rh * .26, f"{r['pos']} · {school(r)}", color=MUTED, fontsize=11.5, va="center")
        for j, x in enumerate(xs):
            p = M[i, j]
            f.add_artist(Rectangle((x + .003, y + .004), cw - .006, rh - .01, transform=f.transFigure, fc=cell_color(p), ec="none"))
            f.text(x + cw / 2, y + rh / 2 - .001, "–" if np.isnan(p) else f"{p:.0f}", ha="center", va="center", color=INK, fontsize=15, weight="bold" if me else "medium")
        e = r["odds"][0]
        vals = [r["pre_grade"], r["mixed_grade"], f"{pct(e)}", f"{r['value'] / 1000:.1f}k"]
        for x, v in zip(xt, vals): f.text(x + tw / 2, y + rh / 2, v, ha="center", va="center", color=INK, fontsize=15, weight="bold" if me else "medium")
    yb = top_y - len(grp) * rh - .03
    lines = ["Production: WR receiving yds, RB scrimmage yds, QB passing yds (2026 season, 12-game pace).",
             "Share of offense: WR dominator, RB best-season scrimmage share, QB share of team passes.",
             "Efficiency: WR yds per team pass att, RB yds/carry, QB best-season adj. yds/att. Youth: years out of HS.",
             "Draft slot: Kyle's mock pick vs past drafted players. Elite odds: top-tier season (QB8/RB8/WR12/TE6) in years 1-3.",
             "Pre = college-only grade; Mixed = site grade with the mock pick. Value: dynasty, 100k scale, 12-team SF PPR."]
    for k, l in enumerate(lines): f.text(.06, yb - k * .021, l, color=MUTED, fontsize=11.6)
    save(f, f"{r0['rank']:02d}_{slug(r0)}_2_compare.png")

# ----------------------------------------------------------------------------- 3. scorecard
GCOL = {"A+": "#47cf98", "A": "#7fd8b0", "B": "#66aef5", "C": "#f0b35b", "D": "#f07373"}
def img_card(r):
    f = canvas(r, f"2027 prospect scorecard  ·  {r['pos']}{r['pos_rank']}")
    c1, c2 = SCHOOL.get(r["school"], ("#3c5277", "#ffffff"))
    f.add_artist(Ellipse((.155, .775), .144, .144 * 12 / 15, transform=f.transFigure, fc=c1, ec=c2, lw=5))
    ini = "".join(w[0] for w in r["name"].replace(".", "").split()[:2])
    f.text(.155, .775, ini, ha="center", va="center", color="#ffffff", fontsize=44, weight="heavy", family="Inter Display")
    f.text(.27, .82, f"#{r['rank']} rookie, all positions", color=INK, fontsize=24, weight="heavy")
    f.text(.27, .785, f"{r['pos']}{r['pos_rank']} in the class  ·  #{r['ovr']} on the full dynasty board", color=MUTED, fontsize=15.5)
    f.text(.27, .752, f"Mock pick {r['pick']} ({r['team']}) · range {r['best_pick']}-{r['worst_pick']} · age {r['age']:.1f} at draft (est.)", color=MUTED, fontsize=15.5)
    # grades
    f.text(.06, .675, "GRADES", color=OR, fontsize=14, weight="bold")
    for i, (lab, sub, g) in enumerate([("Pre-draft", "college only", r["pre_grade"]), ("Post-draft", f"+ mock pick {r['pick']}", r["post_grade"]),
                                       ("Mixed", "site grade", r["mixed_grade"])]):
        x = .06 + i * .30; box(f, x, .545, .28, .115)
        f.text(x + .02, .63, lab, color=INK, fontsize=16, weight="bold"); f.text(x + .02, .605, sub, color=MUTED, fontsize=12.5)
        f.text(x + .26, .592, g, color=GCOL.get(g, INK), fontsize=46, weight="heavy", ha="right", va="center", family="Inter Display")
    # odds
    f.text(.06, .508, "ODDS IN NFL YEARS 1-3 (MIXED MODEL)", color=OR, fontsize=14, weight="bold")
    for i, (t, p) in enumerate(zip(TIERS[r["pos"]], r["odds"])):
        y = .465 - i * .042
        f.text(.06, y, f"{t} season", color=INK, fontsize=15.5, va="center", weight="semibold")
        f.add_artist(Rectangle((.22, y - .011), .62, .022, transform=f.transFigure, fc=GRID, ec="none"))
        f.add_artist(Rectangle((.22, y - .011), .62 * p, .022, transform=f.transFigure, fc=OR, ec="none"))
        f.text(.94, y, pct(p), color=INK, fontsize=16, va="center", ha="right", weight="bold")
    # numbers
    for i, (big, lab) in enumerate([(f"{r['value']:,}", "dynasty value (100k scale)"), (f"{r['ppg']:.1f}", "projected PPR PPG, yrs 1-3"),
                                    (f"{ordinal(100 * r['pre_pct'])}", f"pctile, college score vs {r['pos']}s")]):
        x = .06 + i * .30; box(f, x, .255, .28, .1)
        f.text(x + .02, .32, big, color=INK, fontsize=30, weight="heavy", va="center", family="Inter Display")
        f.text(x + .02, .275, lab, color=MUTED, fontsize=12.5, va="center")
    # comps
    f.text(.06, .215, "CLOSEST PAST PROSPECTS", color=OR, fontsize=14, weight="bold")
    for i, c in enumerate(r["comps"]):
        y = .183 - i * .032
        col = GRN if c["tier"] == 1 else ("#66aef5" if c["tier"] in (2, 3) else RED)
        f.text(.06, y, f"{c['name']}", color=INK, fontsize=15.5, weight="bold", va="center")
        f.text(.33, y, f"{c['cls']}, pick {c['pick']}", color=MUTED, fontsize=14, va="center")
        f.text(.53, y, f"{min(c['sim'], 99):.0f}% match", color=INK, fontsize=14, va="center")
        f.text(.94, y, f"{c['res']} · {c['hit']}", color=col, fontsize=14, va="center", ha="right", weight="semibold")
    f.text(.06, .072, "Match = percentile gap on the model's inputs (weighted by how much each moves the grade) plus draft slot.\n"
                      "A profile match, not a prediction. 2026 college stats are on a 12-game pace.", color=DIM, fontsize=11.5, va="center")
    save(f, f"{r['rank']:02d}_{slug(r)}_3_card.png")

# ----------------------------------------------------------------------------- run
def main():
    global facts
    facts = []
    for i, r in enumerate(rows):
        if r["rank"] < FROM: continue
        a, b = img_why(r); img_compare(i); img_card(r)
        keep, _, _ = driver_rows(r)
        facts.append(dict(rank=r["rank"], name=r["name"], pos=r["pos"], pos_rank=r["pos_rank"], school=school(r), value=r["value"], ovr=r["ovr"],
                          pick=r["pick"], pick_range=[r["best_pick"], r["worst_pick"]], team=r["team"],
                          grades=dict(pre=r["pre_grade"], post=r["post_grade"], mixed=r["mixed_grade"]), pre_pctile=r["pre_pct"],
                          odds_pre=[None if pd.isna(x) else round(x, 3) for x in r["pre_odds"]], odds_mixed=[round(float(x), 3) for x in r["odds"]], tiers=TIERS[r["pos"]],
                          proj_ppg=r["ppg"], faller=r["faller"], takeaway=[a, b],
                          drivers={x.variable: round(x.shap, 3) for x in keep.itertuples()},
                          heatmap=dict(zip([c.replace("\n", " ") for c, _ in COLS] + ["Draft slot"], [None if np.isnan(v) else round(v) for v in M[i]])),
                          comps=r["comps"]))
    drawn = [r for r in rows if r["rank"] >= FROM]
    def note_for(r, v):
        if v in BINARY: return None
        gp = good_pct(r["pos"], v, float(r["me"][v]))
        return f"top 1% of past {r['pos']}s" if gp >= 99 else f"better than {gp:.0f}% of past {r['pos']}s"
    cap = [f"# Top {N} 2027 prospects: X caption drafts (for Kyle's review; never posted automatically)", "",
           f"Ranking: site /rookie-rankings/ order. {site['asof']} League: {site['league']}.", ""]
    for r, fct in zip(drawn, facts):
        up = r["shap"][r["shap"].shap > 0].sort_values("shap", ascending=False)
        v = next((x for x in up.variable if x not in BINARY), up.variable.iloc[0])
        nt = note_for(r, v); x = float(r["me"][v])
        UNIT = {"p_rec_yds": "receiving yards", "p_rush_yds": "rushing yards", "p_rush_td": "rushing TDs", "p_rec_td": "receiving TDs", "p_rec": "catches"}
        if v == "recruit_rating": what = f"a {int(r['me'].recruit_stars)}-star recruit ({x:.4f})"
        elif v in UNIT: what = f"{x:,.0f} {UNIT[v]} on a 12-game pace"
        elif v == "yrs_since_hs": what = f"youth, {int(x)} years out of high school"
        else: what = f"{LABEL[v][0].lower() + LABEL[v][1:]} of {fmt_val(v, x)}"
        tl = TIERS[r["pos"]][0]; c = r["comps"][0]
        t = (f"#{r['rank']} in my 2027 rookie model: {r['name']} ({r['pos']}, {school(r)}), {r['mixed_grade']}.\n\n"
             f"Biggest plus: {what}" + (f", {nt}" if nt else "") + ".\n" +
             (f"College-only grade {r['pre_grade']}; mock pick {r['pick']} puts his {tl} odds at {pct(r['odds'][0])}.\n" if pd.isna(r['pre_odds'][0]) else
              f"College-only grade {r['pre_grade']}; mock pick {r['pick']} moves his {tl} odds {pct(r['pre_odds'][0])} to {pct(r['odds'][0])}.\n") +
             f"Closest past profile: {c['name']} ({c['res']}).")
        cap += [f"## {r['rank']}. {r['name']} ({len(t)} chars)", "", t, "",
                f"Images: {r['rank']:02d}_{slug(r)}_1_why.png, _2_compare.png, _3_card.png", ""]
    tag = "" if (N, FROM) == (12, 1) else f"_top{N}"   # weekly default keeps its file names
    open(os.path.join(OUTD, f"captions{tag}.md"), "w").write("\n".join(cap))
    json.dump(dict(asof=site["asof"], league=site["league"], players=facts), open(os.path.join(OUTD, "top12_facts.json" if not tag else f"top{N}_facts.json"), "w"), indent=1, default=float)
    print("wrote", len(facts) * 3, "images to", IMG)

if __name__ == "__main__":
    main()
