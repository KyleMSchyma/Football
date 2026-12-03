# Course technique audit charts (research only; no model is run). Statuses come from RESEARCH_HANDOFF.md,
# MODELS_TECHNICAL_REFERENCE.md section 4 and the research folders, as read on 2026-12-03.
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

LIVE, TRIED, UNTRIED, NA = "#257de0", "#b8b8b8", "#f47230", "#ffffff"
lab = {LIVE: "L", TRIED: "T", UNTRIED: "?", NA: ""}
areas = ["Pre-draft", "Post-draft / mixed", "Trade values"]
rows = [  # technique (module), statuses per area
 ("Elastic net / lasso / ridge (PA 4.4)",            [LIVE, LIVE, NA]),
 ("Tune alpha with lambda (PA 4.4)",                  [UNTRIED, UNTRIED, NA]),
 ("Prior weights: newer classes count more (PA 4.2)", [UNTRIED, UNTRIED, UNTRIED]),
 ("Offsets (PA 4.2)",                                 [NA, TRIED, NA]),
 ("Tweedie / count GLMs (PA 4.1)",                    [NA, TRIED, LIVE]),
 ("Interactions / squared terms (PA 4.3)",            [TRIED, TRIED, TRIED]),
 ("Trees: RF, boosting (PA 5)",                       [TRIED, TRIED, TRIED]),
 ("Rebalanced classes (PA 5.2)",                      [UNTRIED, UNTRIED, NA]),
 ("PCA / dimension reduction (PA 3.2, ATPA 3.7)",     [UNTRIED, LIVE, NA]),
 ("Clustering (PA 3.3)",                              [NA, NA, TRIED]),
 ("Model-based imputation (ATPA 2.6)",                [UNTRIED, UNTRIED, NA]),
 ("Outlier scan, DBSCAN (ATPA 2.6)",                  [UNTRIED, UNTRIED, UNTRIED]),
 ("GAM smooths (ATPA 3.2)",                           [TRIED, TRIED, LIVE]),
 ("Random intercept, conference (ATPA 3.3)",          [TRIED, NA, NA]),
 ("Partial pooling across positions (ATPA 3.3)",      [UNTRIED, UNTRIED, NA]),
 ("Per-player longitudinal model (ATPA 3.3)",         [NA, NA, UNTRIED]),
 ("Buhlmann-Straub credibility (ATPA 3.3)",           [TRIED, NA, LIVE]),
 ("Neural networks (ATPA 3.4)",                       [TRIED, TRIED, NA]),
 ("Bayesian, horseshoe prior (ATPA 3.5)",             [UNTRIED, UNTRIED, UNTRIED]),
 ("Stacking (ATPA 3.6)",                              [LIVE, TRIED, NA]),
 ("SHAP / PDP / ICE, lift-gain (ATPA 4.3)",           [LIVE, LIVE, LIVE]),
]
fig, ax = plt.subplots(figsize=(10, 9.2))
for i, (name, st) in enumerate(rows):
    y = len(rows) - 1 - i
    for j, c in enumerate(st):
        ax.add_patch(plt.Rectangle((j + 0.04, y + 0.06), 0.92, 0.88, color=c if c != NA else "#f4f4f4", lw=0))
        ax.text(j + 0.5, y + 0.5, lab[c] if c != NA else "n/a", ha="center", va="center",
                fontsize=10, color="white" if c in (LIVE, UNTRIED) else "#555555", fontweight="bold" if c != NA else "normal")
    ax.text(-0.08, y + 0.5, name, ha="right", va="center", fontsize=10, color="#191919")
ax.set_xlim(0, 3); ax.set_ylim(0, len(rows))
for j, a in enumerate(areas): ax.text(j + 0.5, len(rows) + 0.25, a, ha="center", va="bottom", fontsize=11, fontweight="bold")
ax.axis("off")
ax.legend(handles=[Patch(color=LIVE, label="L  Used live"), Patch(color=TRIED, label="T  Tried, no gain (or no longer used)"),
                   Patch(color=UNTRIED, label="?  Not tried yet")], loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=3, frameon=False, fontsize=10)
fig.suptitle("Which course techniques the models have already used or tested", fontsize=14, fontweight="bold", x=0.02, ha="left")
plt.tight_layout(); plt.savefig("cta_coverage.png", dpi=150, bbox_inches="tight")

# --- chart 2: expected gain vs effort for the untried candidates (estimates, not measured) ---
cand = [  # rank, short name, effort 1-5, expected gain 0-5
 (1, "Pool positions\n(partial pooling)", 2.6, 3.4),
 (2, "Newer classes\ncount more", 1.4, 2.3),
 (3, "Per-player aging\nmodel (values)", 3.0, 2.6),
 (4, "Bayesian priors\n+ ranges", 4.3, 2.0),
 (5, "Tune alpha", 1.0, 1.0),
 (6, "Model-based\nimputation", 1.9, 1.2),
 (7, "Outlier / data\nquality scan", 1.6, 1.6),
 (8, "PCA of college\nstat groups", 1.6, 0.5),
 (9, "Rebalanced\nclasses", 1.2, 0.2),
]
fig, ax = plt.subplots(figsize=(9, 6.2))
ax.axvline(2.5, color="#dddddd", lw=1); ax.axhline(1.75, color="#dddddd", lw=1)
for r, n, e, g in cand:
    col = UNTRIED if r <= 4 else "#999999"
    ax.scatter(e, g, s=140, color=col, edgecolor="white", linewidth=2, zorder=3)
    ax.annotate(f"{r}. {n}", (e, g), xytext=(9, 0), textcoords="offset points", va="center", fontsize=9.5, color="#191919")
ax.set_xlim(0.6, 5.4); ax.set_ylim(-0.2, 4.2)
ax.set_xlabel("Effort (1 = an afternoon, 5 = a multi-day PC build)", fontsize=10.5, color="#444444")
ax.set_ylabel("Expected accuracy gain (my estimate, 0 = none)", fontsize=10.5, color="#444444")
for s in ["top", "right"]: ax.spines[s].set_visible(False)
ax.text(0.7, 4.05, "Quick wins", color="#888888", fontsize=10); ax.text(4.2, 4.05, "Bigger bets", color="#888888", fontsize=10)
ax.text(0.7, -0.1, "Cheap, little to gain", color="#888888", fontsize=10); ax.text(3.9, -0.1, "Skip", color="#888888", fontsize=10)
fig.suptitle("Untried techniques: expected gain vs effort (orange = top 4 to test)", fontsize=13.5, fontweight="bold", x=0.02, ha="left")
plt.tight_layout(); plt.savefig("cta_gain_effort.png", dpi=150, bbox_inches="tight")
