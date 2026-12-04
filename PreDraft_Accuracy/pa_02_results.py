"""Summary tables, class bootstrap and charts for pa_01_ceiling.R (run from this folder after all four positions)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

POS = ["QB", "RB", "WR", "TE"]
LIVE = {"QB": "enet", "RB": "enet", "WR": "glm", "TE": "enet"}
C = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # categorical slots 1-4 (validated default palette)
GREY = "#b9bcc2"; INK = "#2b2d31"; MUTED = "#6b6f76"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#c9ccd1", "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})

def brier_rows(d, m):
    return sum((d[f"p{k}_{m}"] - d[f"y{k}"]) ** 2 for k in (1, 2, 3)) / 3

def bss(d, m):
    return np.mean([1 - ((d[f"p{k}_{m}"] - d[f"y{k}"]) ** 2).mean() / ((d[f"p{k}_null"] - d[f"y{k}"]) ** 2).mean() for k in (1, 2, 3)])

def class_boot(d, a, b, B=1000, seed=2026):
    """mean Brier(a) - Brier(b) over the three tiers; resample classes. Negative = a better."""
    d = d.assign(diff=brier_rows(d, a) - brier_rows(d, b))
    g = d.groupby("class")["diff"].agg(["sum", "count"])
    rng = np.random.default_rng(seed); cls = g.index.values
    est = g["sum"].sum() / g["count"].sum(); draws = []
    for _ in range(B):
        s = rng.choice(cls, len(cls), replace=True)
        draws.append(g.loc[s, "sum"].sum() / g.loc[s, "count"].sum())
    return est, np.percentile(draws, 2.5), np.percentile(draws, 97.5)

rows, boots, r2s, cov = [], [], [], []
drafted_all = []
for p in POS:
    po = pd.read_csv(f"pa_{p}_pool_oof.csv"); dr = pd.read_csv(f"pa_{p}_drafted_oof.csv")
    r2s.append(pd.read_csv(f"pa_{p}_pick_r2.csv")); cov.append(pd.read_csv(f"pa_{p}_combine_match.csv"))
    for s in ("Rolling", "LOCO"):
        x = po[po.scheme == s]
        for m in ["enet", "enet_inv", "enet_comb", "glm", "glm_inv", "glm_comb", "cap_only", "cap_plus_glm"]:
            rows.append(dict(position=p, set="pool", scheme=s, model=m, live=(m == LIVE[p]), mean_BSS=bss(x, m)))
        base = LIVE[p]
        for m in ([base + "_inv", base + "_comb", "cap_only"] + (["enet", "enet_inv", "enet_comb"] if base == "glm" else [])):
            if m == base: continue
            ref = base if m.startswith(base) or m == "cap_only" else "enet"
            e, lo, hi = class_boot(x, m, ref)
            boots.append(dict(position=p, scheme=s, model=m, vs=ref, brier_diff=e, lo=lo, hi=hi,
                              verdict="better" if hi < 0 else ("worse" if lo > 0 else "no clear difference")))
        y = dr[dr.scheme == s]
        for m in ["college_part", "college_plus_combine", "college_part_plus_private_only", "all_three_parts", "draft_capital"]:
            rows.append(dict(position=p, set="drafted", scheme=s, model=m, live=False, mean_BSS=bss(y, m)))
        e, lo, hi = class_boot(y, "college_plus_combine", "college_part")
        boots.append(dict(position=p, scheme=s, model="drafted: college_plus_combine", vs="college_part", brier_diff=e, lo=lo, hi=hi,
                          verdict="better" if hi < 0 else ("worse" if lo > 0 else "no clear difference")))
    d = dr[dr.scheme == "LOCO"].copy(); d["position"] = p; drafted_all.append(d)

S = pd.DataFrame(rows); S["mean_BSS"] = S.mean_BSS.round(4); S.to_csv("pa_scores_summary.csv", index=False)
Bt = pd.DataFrame(boots).round(5); Bt.to_csv("pa_bootstrap.csv", index=False)
R2 = pd.concat(r2s).round(3); R2.to_csv("pa_pick_r2_all.csv", index=False)
pd.concat(cov).to_csv("pa_combine_match_all.csv", index=False)
print(S.pivot_table(index=["set", "model"], columns=["position", "scheme"], values="mean_BSS").round(3).to_string())
print(Bt.to_string())

# gap closed: (variant - live) / (draft capital only - live), rolling
gap = []
for p in POS:
    x = S[(S.position == p) & (S.set == "pool") & (S.scheme == "Rolling")].set_index("model").mean_BSS
    b = LIVE[p]
    for m in (b + "_inv", b + "_comb"):
        gap.append(dict(position=p, model=m, live_BSS=x[b], variant_BSS=x[m], capital_BSS=x["cap_only"],
                        share_of_gap_closed=(x[m] - x[b]) / (x["cap_only"] - x[b])))
G = pd.DataFrame(gap).round(3); G.to_csv("pa_gap_closed.csv", index=False); print(G.to_string())

# ---- chart 1: what explains draft position ----
fig, ax = plt.subplots(figsize=(8, 3.4))
for i, p in enumerate(POS):
    r = R2[R2.position == p].set_index("block").oof_r2
    col = max(r["college"], 0); cmb = max(max(r["college_combine"], r["college_combine_age"]) - col, 0); rest = 1 - col - cmb
    left = 0
    for v, c, lab in ((col, C[0], "College stats + recruiting (our pre-draft inputs)"), (cmb, C[1], "Combine + true age"),
                      (rest, GREY, "Not explained by public numbers (film, medicals, interviews, noise)")):
        ax.barh(i, v - 0.004, left=left, color=c, height=0.62, label=lab if i == 0 else None)
        if v > 0.06: ax.text(left + v / 2, i, f"{v:.0%}", ha="center", va="center", color="white" if c != GREY else INK, fontsize=9)
        left += v
ax.set_yticks(range(4)); ax.set_yticklabels(POS); ax.invert_yaxis(); ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
ax.set_title("Where draft position comes from: share of log(pick) explained, out of class (drafted 2010-23)", loc="left", fontsize=10.5, color=INK)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False, fontsize=8.5)
fig.tight_layout(); fig.savefig("plot_pick_explained.png", dpi=150); plt.close(fig)

# ---- chart 2: does each part predict NFL hits? (drafted players, strict rolling) ----
labs = [("college_part", "College part of pick"), ("college_plus_combine", "+ combine/age part"),
        ("college_part_plus_private_only", "College part + unexplained part"), ("draft_capital", "Actual draft pick")]
fig, ax = plt.subplots(figsize=(8, 3.6)); w = 0.2
for j, (m, lab) in enumerate(labs):
    v = [S[(S.position == p) & (S.set == "drafted") & (S.scheme == "Rolling") & (S.model == m)].mean_BSS.iloc[0] for p in POS]
    ax.bar(np.arange(4) + (j - 1.5) * w, v, w * 0.92, color=C[j], label=lab)
ax.set_xticks(range(4)); ax.set_xticklabels(POS); ax.axhline(0, color="#c9ccd1", lw=1)
ax.set_ylabel("Brier skill vs base rate\n(drafted players, strict rolling)")
ax.set_title("The part of the pick our numbers can't explain predicts NFL hits about as well as the pick itself", loc="left", fontsize=10.5, color=INK)
ax.legend(frameon=False, fontsize=8.5, ncol=2, loc="upper left"); ax.grid(axis="y", color="#eceef1"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("plot_parts_predict_hits.png", dpi=150); plt.close(fig)

# ---- chart 3: pool-level ladder ----
fig, ax = plt.subplots(figsize=(8, 3.6))
ms = [("LIVE", "Live pre-draft model"), ("_inv", "+ combine invite"), ("_comb", "+ combine invite + measurements"), ("cap_only", "Draft pick only (ceiling)")]
for j, (m, lab) in enumerate(ms):
    v = []
    for p in POS:
        name = LIVE[p] if m == "LIVE" else (LIVE[p] + m if m.startswith("_") else m)
        v.append(S[(S.position == p) & (S.set == "pool") & (S.scheme == "Rolling") & (S.model == name)].mean_BSS.iloc[0])
    ax.bar(np.arange(4) + (j - 1.5) * w, v, w * 0.92, color=C[j] if j < 3 else GREY, label=lab)
ax.set_xticks(range(4)); ax.set_xticklabels([f"{p}\n(live: {"GLM" if LIVE[p]=="glm" else ("ensemble; enet tested" if p=="TE" else "elastic net")})" for p in POS]); ax.axhline(0, color="#c9ccd1", lw=1)
ax.set_ylabel("Brier skill vs base rate\n(every eligible player, strict rolling)")
ax.set_title("Adding the combine closes little of the gap to draft capital", loc="left", fontsize=10.5, color=INK)
ax.legend(frameon=False, fontsize=8.5, ncol=2, loc="upper left"); ax.grid(axis="y", color="#eceef1"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("plot_pool_ladder.png", dpi=150); plt.close(fig)

# ---- chart 4: hit rate by the unexplained part, within college-part halves ----
D = pd.concat(drafted_all)
D["priv_q"] = D.groupby("position")["part_private"].transform(lambda s: pd.qcut(s, 5, labels=False))
D["col_half"] = D.groupby("position")["part_college"].transform(lambda s: (s > s.median()).astype(int))
H = D.groupby(["col_half", "priv_q"]).agg(n=("y3", "size"), hit=("y3", "mean")).reset_index(); H.to_csv("pa_hit_by_private_quintile.csv", index=False)
fig, ax = plt.subplots(figsize=(8, 3.4))
for j, (h, lab) in enumerate(((0, "Stats said: early pick (top half)"), (1, "Stats said: later pick (bottom half)"))):
    x = H[H.col_half == h]
    ax.bar(x.priv_q + (j - 0.5) * 0.38, x.hit, 0.35, color=C[j], label=lab)
ax.set_xticks(range(5)); ax.set_xticklabels(["Teams much higher\nthan stats", "Higher", "About the same", "Lower", "Teams much lower\nthan stats"])
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1)); ax.set_ylabel("Any-tier hit rate (NFL yrs 1-3)")
ax.set_title("Same college profile, different hit rates: teams' extra information is real (drafted 2010-23, all positions)", loc="left", fontsize=10, color=INK)
ax.legend(frameon=False, fontsize=8.5); ax.grid(axis="y", color="#eceef1"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("plot_hit_by_private_part.png", dpi=150); plt.close(fig)

# examples: biggest gaps between the pick and what the numbers predicted
D["pick_from_numbers"] = np.exp(D.part_college + D.part_combine).round(0)
ex = D.assign(outcome=np.where(D.y3 == 1, "hit", "miss")).sort_values("part_private")[
    ["position", "name", "class", "pick", "pick_from_numbers", "part_private", "outcome"]]
pd.concat([ex.head(25), ex.tail(25)]).round(2).to_csv("pa_biggest_gaps.csv", index=False)
print(pd.concat([ex.head(15), ex.tail(10)]).round(2).to_string())
print(H.to_string())
