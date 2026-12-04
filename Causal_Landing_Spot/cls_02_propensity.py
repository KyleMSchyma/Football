"""
Causal landing-spot study, step 2: propensity scores (matching, weighting, doubly robust).

Question: does landing in an OPEN depth chart (lots of last year's position opportunity gone)
CAUSE more rookie usage and production, or does it only look that way because teams with open
jobs also spend higher picks on better players?

Treatments (binary, decided at the draft):
  open     vacated share at the player's position above that position's median
  offense  drafting team's prior-year fantasy offense above league average (z > 0)
  good_qb  drafting team's prior-year QB fantasy scoring above average (WR and TE only)
  placebo  another position's vacancy (WR/TE/QB: RB vacated; RB: TE vacated) above median.
           It should do nothing; if it "works", the method is picking up team quality, not cause.
Confounders (things that drive both the landing spot and the outcome):
  position, pre-draft college percentile (talent without draft capital), log(pick), age,
  draft year, plus the other landing-spot measure (offense for 'open', vacated for 'offense').
Outcomes: rookie snap share (2013+), rookie opportunity share, rookie PPR points per team game,
  years 1-3 PPR points per game, ever reached a tier (QB24/RB24/WR36/TE18).
Methods: naive difference, regression adjustment, 1:1 propensity matching (ATT), inverse
  probability weighting (ATE), AIPW doubly robust (ATE); 90% bootstrap intervals (300 reps).
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cls_common import estimates, bootstrap, smd, design, METHODS

HERE = os.path.dirname(os.path.abspath(__file__))
P = pd.read_csv(os.path.join(HERE, "cls_players.csv"))
P = P[P["class"] <= 2025].copy()
P["open"] = (P.vacated_share > P.groupby("position").vacated_share.transform("median")).astype(int)
P["offense"] = (P.prev_ppg_z > 0).astype(int)
P["good_qb"] = (P.prev_ppg_QB_z > 0).astype(int)
plac = np.where(P.position == "RB", P.vac_TE, P.vac_RB)
P["placebo_vac"] = plac
P["placebo"] = (P.placebo_vac > P.groupby("position").placebo_vac.transform("median")).astype(int)
P["hit"] = P.hit_any
P.loc[~P.rookie_complete.astype(bool), "rookie_ppg"] = np.nan
P.loc[~P.y13_complete.astype(bool), "y13_ppg"] = np.nan
P = P.dropna(subset=["pre_pctile", "age", "prev_ppg_z"])

OUTCOMES = {"snap_y1": "Rookie snap share", "opp_share_y1": "Rookie opportunity share",
            "rookie_ppg": "Rookie PPR pts / team game", "y13_ppg": "Years 1-3 PPR pts / game",
            "hit": "Ever hit a tier (prob.)"}
BASE = ["position", "pre_pctile", "log_pick", "age", "class"]
TREAT = {"open": (BASE + ["prev_ppg_z"], P),
         "offense": (BASE + ["vacated_share"], P),
         "good_qb": (BASE + ["vacated_share"], P[P.position.isin(["WR", "TE"])]),
         "placebo": (BASE + ["prev_ppg_z", "vacated_share"], P)}
TLABEL = {"open": "Open depth chart", "offense": "Good prior-year offense",
          "good_qb": "Good prior-year QB (WR/TE)", "placebo": "Placebo: other position open"}
COL = {"naive": "#999999", "regression": "#257de0", "matched": "#f47230", "ipw": "#00b894", "aipw": "#6a4ce2"}
REPS = int(os.environ.get("REPS", 300))

rows, log = [], []
for tr, (xc, d) in TREAT.items():
    for y in OUTCOMES:
        e = estimates(d, tr, y, xc)
        b = bootstrap(d, tr, y, xc, reps=REPS)
        for m in METHODS:
            rows.append({"treatment": tr, "outcome": y, "method": m, "estimate": e[m], "lo90": b[m][0],
                         "hi90": b[m][1], "se": b[m][2], "n": e["n"], "n_treated": e["n_treated"],
                         "control_mean": e["_d"][y][e["_t"] == 0].mean()})
        print(tr, y, {m: round(e[m], 3) for m in METHODS}, flush=True)
res = pd.DataFrame(rows)
res.to_csv(os.path.join(HERE, "cls_ps_estimates.csv"), index=False)

# ---- per-position AIPW for the main treatment ----------------------------------------------
pos_rows = []
for pos in ["QB", "RB", "WR", "TE"]:
    d = P[P.position == pos]
    xc = [c for c in TREAT["open"][0] if c != "position"] + ["position"]
    for y in OUTCOMES:
        e = estimates(d, "open", y, xc)
        b = bootstrap(d, "open", y, xc, reps=REPS)
        pos_rows.append({"position": pos, "outcome": y, "naive": e["naive"], "aipw": e["aipw"],
                         "lo90": b["aipw"][0], "hi90": b["aipw"][1], "n": e["n"],
                         "control_mean": e["_d"][y][e["_t"] == 0].mean()})
pos_res = pd.DataFrame(pos_rows)
pos_res.to_csv(os.path.join(HERE, "cls_ps_by_position.csv"), index=False)
print(pos_res.round(3).to_string())

# ---- what draft capital does to the 'open' estimate --------------------------------------
cap = []
for y in OUTCOMES:
    for label, xc in [("talent + age + year only", ["position", "pre_pctile", "age", "class", "prev_ppg_z"]),
                      ("+ log(pick)", TREAT["open"][0])]:
        e = estimates(P, "open", y, xc)
        cap.append({"outcome": y, "adjusted_for": label, "naive": e["naive"], "aipw": e["aipw"]})
cap = pd.DataFrame(cap)
cap.to_csv(os.path.join(HERE, "cls_ps_capital_confounding.csv"), index=False)
print(cap.round(3).to_string())

# ---- E-values (how strong would a hidden confounder need to be?) ------------------------
ev = []
for tr in TREAT:
    r = res[(res.treatment == tr) & (res.outcome == "hit") & (res.method == "aipw")].iloc[0]
    p0 = r.control_mean
    rr = (p0 + r.estimate) / p0
    rr_lo = (p0 + r.lo90) / p0
    def evalue(x):
        x = 1 / x if x < 1 else x
        return x + np.sqrt(x * (x - 1))
    ev.append({"treatment": tr, "risk_ratio": rr, "rr_lo90": rr_lo, "e_value": evalue(rr),
               "e_value_ci": 1.0 if (r.lo90 <= 0 <= r.hi90) else evalue(rr_lo)})
pd.DataFrame(ev).to_csv(os.path.join(HERE, "cls_ps_evalues.csv"), index=False)

# ---- charts -----------------------------------------------------------------------------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#999999", "axes.labelcolor": "#191919", "text.color": "#191919"})

# 1. overlap of propensity scores, open treatment, by position
e = estimates(P, "open", "rookie_ppg", TREAT["open"][0])
d, ps, t = e["_d"], e["_ps"], e["_t"]
fig, axs = plt.subplots(1, 4, figsize=(13, 3.4), sharey=False)
for ax, pos in zip(axs, ["QB", "RB", "WR", "TE"]):
    m = (d.position == pos).to_numpy()
    bins = np.linspace(0, 1, 21)
    ax.hist(ps[m & (t == 0)], bins=bins, color="#257de0", alpha=.75, label="Crowded (control)", edgecolor="white")
    ax.hist(ps[m & (t == 1)], bins=bins, color="#f47230", alpha=.6, label="Open (treated)", edgecolor="white")
    ax.set_title(pos)
    ax.set_xlabel("Propensity score: P(open | talent, pick, age, year, offense)")
axs[0].set_ylabel("Players")
axs[0].legend(frameon=False, fontsize=8)
fig.suptitle("Overlap check: open and crowded landing spots have players with the same propensity, so they can be compared",
             fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig1_overlap.png"), dpi=150)
plt.close(fig)

# 2. love plot: balance before and after
X = e["_X"]
lab = {"pre_pctile": "Pre-draft college percentile", "log_pick": "log(pick)", "age": "Age at draft",
       "class": "Draft year", "prev_ppg_z": "Prior-year team offense", "position_RB": "Position: RB",
       "position_TE": "Position: TE", "position_WR": "Position: WR"}
bal = pd.DataFrame({"variable": [lab.get(c, c) for c in X.columns],
                    "before": [smd(X[c].to_numpy(), t) for c in X.columns],
                    "matched": [smd(X[c].to_numpy(), t, e["_mw"] + 1e-12 * (e["_mw"] == 0)) if True else 0
                                for c in X.columns],
                    "weighted (IPW)": [smd(X[c].to_numpy(), t, e["_iw"]) for c in X.columns]})
# matched SMD must only use matched units
mw = e["_mw"]
keep = mw > 0
bal["matched"] = [smd(X[c].to_numpy()[keep], t[keep], mw[keep]) for c in X.columns]
bal.to_csv(os.path.join(HERE, "cls_ps_balance.csv"), index=False)
fig, ax = plt.subplots(figsize=(7.5, 4))
yy = np.arange(len(bal))
ax.axvspan(-0.1, 0.1, color="#eeeeee")
ax.axvline(0, color="#999999", lw=1)
for c, col, mk in [("before", "#999999", "o"), ("matched", "#f47230", "s"), ("weighted (IPW)", "#00b894", "D")]:
    ax.scatter(bal[c], yy, color=col, marker=mk, s=40, label=c, zorder=3, edgecolor="white", linewidth=1.5)
ax.set_yticks(yy)
ax.set_yticklabels(bal.variable)
ax.set_xlabel("Standardized mean difference, open minus crowded (|SMD| < 0.1 shaded = balanced)")
ax.legend(frameon=False, loc="lower right")
ax.set_title("Balance check: before adjustment open-job rookies were picked earlier;\nafter matching / weighting the groups look alike")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig2_balance.png"), dpi=150)
plt.close(fig)

# 3. forest plot: open treatment, all methods, all outcomes
def forest(tr, fname, title):
    sub = res[res.treatment == tr]
    fig, axs = plt.subplots(1, len(OUTCOMES), figsize=(15, 3.2), sharey=True)
    for ax, y in zip(axs, OUTCOMES):
        s = sub[sub.outcome == y].set_index("method").loc[METHODS]
        yy = np.arange(len(METHODS))[::-1]
        ax.axvline(0, color="#999999", lw=1)
        for i, m in enumerate(METHODS):
            ax.plot([s.lo90[m], s.hi90[m]], [yy[i]] * 2, color=COL[m], lw=2)
            ax.scatter(s.estimate[m], yy[i], color=COL[m], s=45, zorder=3, edgecolor="white", linewidth=1.5)
        ax.set_title(f"{OUTCOMES[y]}\n(crowded avg {s.control_mean.iloc[0]:.2f})", fontsize=9)
        ax.set_yticks(yy)
        ax.set_yticklabels(["Naive", "Regression", "Matched (ATT)", "IPW", "AIPW (doubly robust)"])
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, fname), dpi=150)
    plt.close(fig)


forest("open", "cls_fig3_open_methods.png",
       "Effect of an open depth chart (above-median vacated share), 90% bootstrap intervals")
forest("offense", "cls_fig3b_offense_methods.png",
       "Effect of landing on an above-average prior-year offense, 90% bootstrap intervals")

# 4. all treatments, AIPW, expressed as % of the control mean
fig, axs = plt.subplots(1, len(OUTCOMES), figsize=(15, 3.2), sharey=True)
trs = list(TREAT)
tcol = {"open": "#f47230", "offense": "#257de0", "good_qb": "#00b894", "placebo": "#999999"}
for ax, y in zip(axs, OUTCOMES):
    yy = np.arange(len(trs))[::-1]
    ax.axvline(0, color="#999999", lw=1)
    for i, tr in enumerate(trs):
        r = res[(res.treatment == tr) & (res.outcome == y) & (res.method == "aipw")].iloc[0]
        ax.plot([r.lo90, r.hi90], [yy[i]] * 2, color=tcol[tr], lw=2)
        ax.scatter(r.estimate, yy[i], color=tcol[tr], s=45, zorder=3, edgecolor="white", linewidth=1.5)
    ax.set_title(OUTCOMES[y], fontsize=9)
    ax.set_yticks(yy)
    ax.set_yticklabels([TLABEL[t] for t in trs])
fig.suptitle("Doubly robust (AIPW) effect of each landing-spot feature, holding talent, pick, age and year fixed "
             "(90% intervals; the placebo should sit on zero)", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig4_all_treatments.png"), dpi=150)
plt.close(fig)

# 5. by position
fig, axs = plt.subplots(1, len(OUTCOMES), figsize=(15, 3.0), sharey=True)
pcol = {"QB": "#257de0", "RB": "#f47230", "WR": "#00b894", "TE": "#6a4ce2"}
for ax, y in zip(axs, OUTCOMES):
    yy = np.arange(4)[::-1]
    ax.axvline(0, color="#999999", lw=1)
    for i, pos in enumerate(["QB", "RB", "WR", "TE"]):
        r = pos_res[(pos_res.position == pos) & (pos_res.outcome == y)].iloc[0]
        ax.plot([r.lo90, r.hi90], [yy[i]] * 2, color=pcol[pos], lw=2)
        ax.scatter(r.aipw, yy[i], color=pcol[pos], s=45, zorder=3, edgecolor="white", linewidth=1.5)
        ax.scatter(r.naive, yy[i], color="#999999", marker="|", s=80, zorder=2)
    ax.set_title(OUTCOMES[y], fontsize=9)
    ax.set_yticks(yy)
    ax.set_yticklabels(["QB", "RB", "WR", "TE"])
fig.suptitle("Open depth chart by position: AIPW estimate with 90% interval (gray tick = naive difference)",
             fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig5_by_position.png"), dpi=150)
plt.close(fig)

# 6. dose response: outcome residualized on confounders vs vacated share decile
from sklearn.linear_model import LinearRegression
fig, axs = plt.subplots(1, 3, figsize=(13, 3.6))
for ax, y in zip(axs, ["snap_y1", "rookie_ppg", "y13_ppg"]):
    d = P.dropna(subset=[y])
    Xc = design(d, BASE + ["prev_ppg_z"])
    resid = d[y] - LinearRegression().fit(Xc, d[y]).predict(Xc)
    rv = d.vacated_share - LinearRegression().fit(Xc, d.vacated_share).predict(Xc)
    q = pd.qcut(d.vacated_share.rank(method="first"), 10, labels=False)
    g = pd.DataFrame({"q": q, "x": d.vacated_share, "r": resid, "raw": d[y] - d[y].mean()}).groupby("q").mean()
    ax.axhline(0, color="#999999", lw=1)
    ax.plot(g.x, g.raw, color="#999999", marker="o", lw=2, label="Raw (vs overall mean)")
    ax.plot(g.x, g.r, color="#f47230", marker="o", lw=2, label="After holding talent, pick, age, year, offense")
    slope = LinearRegression().fit(rv.to_numpy().reshape(-1, 1), resid).coef_[0]
    ax.set_title(f"{OUTCOMES[y]}\nadjusted slope: {slope:+.3f} per 100% vacated", fontsize=9)
    ax.set_xlabel("Vacated share at position (decile averages)")
axs[0].legend(frameon=False, fontsize=8)
fig.suptitle("Dose response: more vacated opportunity, more rookie usage; the gap narrows over years 1-3", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "cls_fig6_dose_response.png"), dpi=150)
plt.close(fig)
print("done")
