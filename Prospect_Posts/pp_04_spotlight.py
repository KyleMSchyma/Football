"""
Single-prospect spotlight post (Kyle 2026-12-10: "Do one about the QB Austin Simmons ... Predraft C. Would need what
draft capital to increase to B, A and A+. Show his 3 images as well").

Three images in the top-12 style (pp_01 helpers), for a prospect who is NOT in Kyle's mock:
  1_why     pre-draft SHAP drivers (what moves his college-only grade) + college-only tier odds
  2_ladder  post-draft grade by draft pick: his post-draft percentile at every pick, grade bands, the pick each grade needs
  3_card    scorecard: grades, college-only odds, value, pick each grade needs, closest past prospects (college profile only)

Inputs: outputs/spotlight_<slug>_pick_scan.csv = the post-draft model run with the player placed at a list of picks
(pd_09_mock_2027.R on a scan mock file; mixed = post-draft for anyone below the pre-draft A range, so no faller bump).
Usage: NAME="Austin Simmons" python3 pp_04_spotlight.py   (OUT env = image folder)
"""
import os, sys
import numpy as np, pandas as pd
sys.argv = sys.argv[:1]
import pp_01_top12_posts as T
from matplotlib.patches import Rectangle

NAME = os.environ.get("NAME", "Austin Simmons")
k = T.norm(NAME)
me = T.pool[(T.pool.key == k) & (T.pool["class"] == 2027)].iloc[0]
g = T.gr[(T.gr.key == k) & (T.gr["class"] == 2027)].iloc[0]
P = g.position
s = T.shap[P][(T.shap[P].athlete_id == me.athlete_id) & (T.shap[P]["class"] == 2027)]
brd = next((d for d in T.site["board"] if T.norm(d["name"]) == k), None)
scan = pd.read_csv(os.path.join(T.OUTD, f"spotlight_{k}_pick_scan.csv")).sort_values("pick")
r = dict(rank=int(g.pos_rank_class), name=NAME, pos=P, school=me.p_team, me=me, shap=s, pick=None,
         pre_grade=g.grade, pre_pct=g.pctile, pre_odds=(g.p_top, g.p_top2, g.p_any), p_declare=g.p_declare,
         value=int(brd["v"]) if brd else None, board_rank=brd["board_rank"] if brd else None, ovr=brd["ovr"] if brd else None)
r["comps"] = T.comps(r)
CUT = {"B": .65, "A": .85, "A+": .95}
def needed(gr):   # latest scanned pick that still reaches the grade (None = never)
    ok = scan[scan.post_pctile >= CUT[gr]]
    return int(ok.pick.max()) if len(ok) else None
NEED = {gr: needed(gr) for gr in CUT}
best = scan.iloc[0]
def need_txt(gr):
    n = NEED[gr]
    return "not reachable, even at pick 1" if n is None else ("pick 1 only" if n == 1 else f"about pick {n} or earlier")
TL = T.TIERS[P]
LOWER_BETTER = {"yrs_since_hs", "p_int_rate", "college_seasons"}

def canvas(kicker):
    f = T.plt.figure(figsize=(12, 15), dpi=100)
    f.text(.06, .955, kicker.upper(), color=T.OR, fontsize=17, weight="bold")
    f.text(.06, .915, NAME, color=T.INK, fontsize=40, weight="heavy", family="Inter Display", va="center")
    f.text(.94, .915, f"{P}{r['rank']}", color=T.OR, fontsize=40, weight="heavy", family="Inter Display", ha="right", va="center")
    f.text(.06, .878, f"{P} · {T.SCHOOL_SHOW.get(r['school'], r['school'])} · 2027 class", color=T.MUTED, fontsize=19)
    f.text(.94, .878, "pre-draft QB rank, 2027 class" if P == "QB" else "pre-draft rank", color=T.MUTED, fontsize=15, ha="right")
    f.text(.06, .03, "PROSPECT ACTUARY  ·  kylemschyma.github.io/prospect-actuary", color=T.MUTED, fontsize=13, weight="bold")
    f.text(.06, .012, "CC BY 4.0 · Data: CollegeFootballData.com (cfbfastR), nflverse, Pro Football Reference", color=T.DIM, fontsize=11)
    return f

def img_why():
    f = canvas(f"Why the model has him at {r['pre_grade']}  ·  {P}{r['rank']}")
    keep, rest, nrest = T.driver_rows(r, k=7)
    f.text(.06, .835, "HIS COLLEGE PROFILE (PRE-DRAFT MODEL)", color=T.OR, fontsize=14, weight="bold")
    f.text(.06, .812, f"What pushed his grade up or down vs an average past {P} prospect", color=T.MUTED, fontsize=14.5)
    labs = list(keep.itertuples()) + ([None] if nrest else []); vals = [x.shap for x in keep.itertuples()] + ([rest] if nrest else [])
    n = len(labs); y0, h = .38, .41
    ax = f.add_axes([.42, y0, .28, h]); lim = max(abs(np.array(vals))) * 1.15
    for i, (x, v) in enumerate(zip(labs, vals)):
        y = n - 1 - i; yf = y0 + h * (y + .5) / n
        ax.barh(y, v, height=.56, color=(T.GRN if v > 0 else T.RED) if x is not None else T.DIM)
        if x is None:
            f.text(.06, yf, f"All {nrest} other inputs", color=T.MUTED, fontsize=16, va="center"); continue
        xv = float(me[x.variable]) if x.variable in me and pd.notna(me[x.variable]) else x.value
        f.text(.06, yf + .011, T.LABEL[x.variable], color=T.INK, fontsize=17, weight="bold", va="center")
        f.text(.06, yf - .013, T.fmt_val(x.variable, xv), color=T.MUTED, fontsize=14.5, va="center")
        if x.variable in T.BINARY: note = f"{T.LABEL[x.variable]}: {'yes' if x.value >= .5 else 'no'}"
        else:
            gp = T.good_pct(P, x.variable, xv)
            if x.variable not in LOWER_BETTER and T.DIR[P].get(x.variable, 1) < 0:   # model leans against a stat that is
                raw = T.pctile(P, x.variable, xv)                                     # normally good (overlap with a related input)
                note = f"higher than {raw:.0f}% of past {P}s"
            else:
                note = ("no data" if np.isnan(gp) else f"top 1% of past {P}s" if gp >= 99 else
                        f"better than {gp:.0f}% of past {P}s" if gp >= 50 else f"worse than {100 - gp:.0f}% of past {P}s")
        f.text(.94, yf, note, color=T.GRN if x.shap > 0 else T.RED, fontsize=13.5, va="center", ha="right", weight="semibold")
    ax.axvline(0, color=T.MUTED, lw=1.2); ax.set_xlim(-lim, lim); ax.set_ylim(-.5, n - .5)
    ax.set_yticks([]); ax.set_xticks([]); [sp.set_visible(False) for sp in ax.spines.values()]
    f.text(.42, .363, "◀ lowers grade", color=T.RED, fontsize=12.5); f.text(.70, .363, "raises grade ▶", color=T.GRN, fontsize=12.5, ha="right")
    f.text(.06, .325, f"College-only grade: {r['pre_grade']} ({T.ordinal(100 * r['pre_pct'])} percentile of {P} prospects)",
           color=T.INK, fontsize=15.5, weight="semibold")
    f.text(.06, .275, "ODDS OF A TIER SEASON IN NFL YEARS 1-3, COLLEGE PROFILE ONLY", color=T.OR, fontsize=14, weight="bold")
    ax2 = f.add_axes([.06, .145, .88, .1]); xs = np.arange(3)
    ax2.bar(xs, r["pre_odds"], .45, color="#3c5277")
    for i in range(3): ax2.text(i, r["pre_odds"][i] + .03, T.pct(r["pre_odds"][i]), ha="center", color=T.INK, fontsize=15, weight="bold")
    ax2.set_xticks(xs, [f"{t} season" for t in TL], color=T.INK, fontsize=14); ax2.set_ylim(0, max(.25, 1.6 * max(r["pre_odds"]))); ax2.set_yticks([])
    [sp.set_visible(False) for sp in ax2.spines.values()]; ax2.tick_params(length=0)
    T.box(f, .06, .055, .88, .052, fc="#1b2742")
    ups = keep[keep.shap > 0]; dns = keep[keep.shap < 0]
    up = T.SHORT.get(ups.iloc[0].variable, T.LABEL[ups.iloc[0].variable]).lower() if len(ups) else "nothing"
    neg = s[(s.shap < -0.05) & (~s.variable.isin(T.BINARY))].sort_values("shap")
    dns_l = [T.SHORT.get(v, T.LABEL[v]).lower() for v in neg.variable.head(4)]
    tot = T.shap[P].groupby(["athlete_id", "class"]).shap.sum()
    cls = tot.xs(2027, level="class")
    ahead = T.gr[(T.gr["class"] == 2027) & (T.gr.position == P) & (T.gr.pos_rank_class < g.pos_rank_class)].key
    ids = set(T.pool[(T.pool["class"] == 2027) & T.pool.key.isin(ahead)].athlete_id)
    mine = float(cls.loc[me.athlete_id]); above = cls[cls.index.isin(ids)]
    f.text(.08, .089, f"Better than an average past {P} prospect, but {len(above)} {P}s in this class grade out higher.",
           color=T.INK, fontsize=14.5, weight="bold", va="center")
    f.text(.08, .067, f"Total push {mine:+.1f} vs {above.min():+.1f} to {above.max():+.1f} for them. Held back by "
           + ", ".join(dns_l[:2]) + ".", color=T.INK, fontsize=13.5, va="center")
    T.save(f, f"spotlight_{k}_1_why.png")

def img_ladder():
    f = canvas("What draft capital would it take?")
    f.text(.06, .838, f"His post-draft grade if drafted at each pick (same college profile, everything else held fixed).",
           color=T.MUTED, fontsize=14.5)
    f.text(.06, .815, f"Grade = percentile of post-draft score among {P}s drafted 2010-2023.", color=T.MUTED, fontsize=14.5)
    ax = f.add_axes([.12, .40, .8, .38]); ax.set_facecolor(T.BG)
    bands = [(0, .25, "D", T.GCOL["D"]), (.25, .65, "C", T.GCOL["C"]), (.65, .85, "B", T.GCOL["B"]),
             (.85, .95, "A", T.GCOL["A"]), (.95, 1.0, "A+", T.GCOL["A+"])]
    for lo, hi, lab, c in bands:
        ax.axhspan(100 * lo, 100 * hi, color=c, alpha=.13, lw=0)
        ax.text(290, 100 * (lo + hi) / 2, lab, color=c, fontsize=17, weight="heavy", va="center", ha="left")
    ax.plot(scan.pick, 100 * scan.post_pctile, color=T.OR, lw=4, marker="o", ms=6)
    ax.set_xscale("log"); ax.set_xlim(.9, 270); ax.set_ylim(0, 100)
    tk = [1, 3, 10, 32, 64, 100, 257]
    ax.set_xticks(tk, ["1", "3", "10", "32\n(end R1)", "64\n(end R2)", "100\n(R4)", "257"], color=T.INK, fontsize=13)
    ax.minorticks_off(); ax.set_yticks([0, 25, 50, 65, 85, 95, 100], ["0", "25", "50", "65", "85", "95", "100"], color=T.MUTED, fontsize=12)
    ax.tick_params(colors=T.MUTED, length=0); [sp.set_color(T.GRID) for sp in ax.spines.values()]
    ax.set_xlabel("Draft pick (log scale)", color=T.MUTED, fontsize=13.5); ax.set_ylabel("Post-draft percentile", color=T.MUTED, fontsize=13.5)
    ax.grid(axis="y", color=T.GRID, lw=.8)
    ax.annotate(f"Pick 1: {T.ordinal(100 * best.post_pctile)} pctile ({best.post_grade})", (1, 100 * best.post_pctile), (3.2, 93),
                color=T.INK, fontsize=13.5, weight="bold", arrowprops=dict(arrowstyle="-", color=T.MUTED))
    # what each grade needs
    f.text(.06, .325, "WHAT EACH GRADE NEEDS", color=T.OR, fontsize=14, weight="bold")
    for i, gr in enumerate(["B", "A", "A+"]):
        y = .285 - i * .052; T.box(f, .06, y - .02, .88, .042)
        f.text(.085, y, gr, color=T.GCOL[gr], fontsize=24, weight="heavy", va="center", family="Inter Display")
        f.text(.16, y, f"{T.ordinal(100 * CUT[gr])} percentile", color=T.MUTED, fontsize=14, va="center")
        f.text(.92, y, need_txt(gr), color=T.INK, fontsize=17, weight="bold", va="center", ha="right")
    lines = [f"Today: pre-draft {r['pre_grade']} ({T.ordinal(100 * r['pre_pct'])} pctile). Below the A range, so the mixed model adds no faller bump:",
             "the site grade after the draft would equal the post-draft grade shown here. Model estimate; landing team held fixed.",
             "Inputs not known yet (combine, exact age) are set to the average past tester, as for every mocked prospect."]
    for j, l in enumerate(lines): f.text(.06, .118 - j * .021, l, color=T.MUTED, fontsize=11.8)
    T.save(f, f"spotlight_{k}_2_ladder.png")

def img_card():
    f = canvas(f"2027 prospect scorecard  ·  {P}{r['rank']}")
    c1, c2 = T.SCHOOL.get(r["school"], {"Missouri": ("#F1B82D", "#000000")}.get(r["school"], ("#3c5277", "#ffffff")))
    f.add_artist(T.Ellipse((.155, .775), .144, .144 * 12 / 15, transform=f.transFigure, fc=c1, ec=c2, lw=5))
    ini = "".join(w[0] for w in NAME.replace(".", "").split()[:2])
    f.text(.155, .775, ini, ha="center", va="center", color="#000000" if c1 == "#F1B82D" else "#ffffff", fontsize=44, weight="heavy", family="Inter Display")
    f.text(.27, .82, f"{P}{r['rank']} in the 2027 class (pre-draft)", color=T.INK, fontsize=24, weight="heavy")
    if r["value"] is not None:
        f.text(.27, .785, f"#{r['board_rank']} on the pre-draft rookie board  ·  #{r['ovr']} on the full dynasty board", color=T.MUTED, fontsize=15.5)
    f.text(.27, .752, f"Not in Kyle's mocks · {int(me.yrs_since_hs)} years out of HS · {int(me.college_seasons)} college seasons, transferred",
           color=T.MUTED, fontsize=15.5)
    f.text(.06, .675, "GRADES", color=T.OR, fontsize=14, weight="bold")
    for i, (lab, sub, gr) in enumerate([("Pre-draft", "college only, today", r["pre_grade"]),
                                        ("Best case", "if taken 1st overall", best.post_grade),
                                        ("Top-32 pick", "post-draft at pick 32", scan[scan.pick == 32].post_grade.iloc[0])]):
        x = .06 + i * .30; T.box(f, x, .545, .28, .115)
        f.text(x + .02, .63, lab, color=T.INK, fontsize=16, weight="bold"); f.text(x + .02, .605, sub, color=T.MUTED, fontsize=12.5)
        f.text(x + .26, .592, gr, color=T.GCOL.get(gr, T.INK), fontsize=46, weight="heavy", ha="right", va="center", family="Inter Display")
    f.text(.06, .508, "DRAFT SLOT EACH GRADE NEEDS", color=T.OR, fontsize=14, weight="bold")
    for i, gr in enumerate(["B", "A", "A+"]):
        y = .465 - i * .042
        f.text(.06, y, gr, color=T.GCOL[gr], fontsize=20, va="center", weight="heavy")
        f.text(.94, y, need_txt(gr), color=T.INK, fontsize=16, va="center", ha="right", weight="bold")
    nums = [(f"{r['value']:,}" if r["value"] is not None else "–", "dynasty value (100k scale)"),
            (T.pct(r["pre_odds"][0]), f"{TL[0]} odds, college only"),
            (T.pct(r["p_declare"]) if pd.notna(r["p_declare"]) else "–", "chance he declares for 2027")]
    for i, (big, lab) in enumerate(nums):
        x = .06 + i * .30; T.box(f, x, .255, .28, .1)
        f.text(x + .02, .32, big, color=T.INK, fontsize=30, weight="heavy", va="center", family="Inter Display")
        f.text(x + .02, .275, lab, color=T.MUTED, fontsize=12.5, va="center")
    f.text(.06, .215, "CLOSEST PAST PROSPECTS (COLLEGE PROFILE ONLY)", color=T.OR, fontsize=14, weight="bold")
    for i, c in enumerate(r["comps"]):
        y = .183 - i * .032
        col = T.GRN if c["tier"] == 1 else ("#66aef5" if c["tier"] in (2, 3) else T.RED)
        f.text(.06, y, c["name"], color=T.INK, fontsize=15.5, weight="bold", va="center")
        f.text(.33, y, f"{c['cls']}, pick {c['pick']}", color=T.MUTED, fontsize=14, va="center")
        f.text(.53, y, f"{min(c['sim'], 99):.0f}% match", color=T.INK, fontsize=14, va="center")
        f.text(.94, y, f"{c['res']} · {c['hit']}", color=col, fontsize=14, va="center", ha="right", weight="semibold")
    f.text(.06, .072, "Match = percentile gap on the model's college inputs (weighted by how much each moves the grade).\n"
                      "A profile match, not a prediction. 2026 college stats are on a 12-game pace.", color=T.DIM, fontsize=11.5, va="center")
    T.save(f, f"spotlight_{k}_3_card.png")

T.GCOL = getattr(T, "GCOL")
img_why(); img_ladder(); img_card()
print("needs:", NEED, "| pick 1:", best.post_grade, round(best.post_pctile, 3), "| comps:", [c["name"] for c in r["comps"]])
