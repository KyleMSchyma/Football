# How do the prospect models score on accuracy, precision, sensitivity, specificity and F1? (research, 2026-11-30)

Kyle asked how "my model" does on the five classic classification metrics (accuracy, precision, sensitivity/recall,
specificity, F1). Research only: no model, value or site change.

## Set-up (plain English)

- **Honest predictions only.** For every draft class 2016-2023, each model was trained only on classes at least three
  years older (what was knowable on draft day), then scored on that class. Nothing here is graded on data the model saw.
- **Models.** Pre-draft (college stats only), draft slot only (a baseline that just uses where the player was picked),
  post-draft (live elastic net), and mixed (post-draft plus the faller bump, the site's default "Adjusted" grade).
  Sources: `PreDraft_Model/pd_<POS>_oof.csv` (Rolling) and `PostDraft_Model/exp_top_n_vs_slot/tn_rolling_player_odds.csv`.
- **Players.** 615 drafted QB/RB/WR/TE that all four models scored (20 of 635 have no college match). The pre-draft
  model is also scored on its own full pool (3,703 draft-eligible college players, drafted or not).
- **What counts as a "positive".** Three versions, best season in NFL years 1-3: top tier (QB8/RB8/WR12/TE6, 12% of
  drafted players), top two tiers (QB16/RB16/WR24/TE12, 19%), any tier = "hit" (QB24/RB24/WR36/TE18, 26%).
- **Turning odds into yes/no.** The models give odds, not yes/no, so every metric needs a cut-off:
  - *Expected-count rule (headline):* within each class and position, flag as many players as the model itself expects
    to hit (sum of its odds), highest odds first. Uses no outcomes, so it is honest.
  - *50% rule:* flag anyone with odds of 50% or more (textbook default).
  - *Grade rule:* flag A or A+ (top 15%), or B or better (top 35%), using the site grades (leave-one-class-out,
    2010-2023, 1,108 players).
  - *Four tiers:* the model's most likely tier, for a 4 x 4 confusion matrix.
- **Baselines.** "Always miss" (call every player a bust) and draft slot only. Class bootstrap (2,000 draws) for CIs.

## Headline: any-tier hit, expected-count rule (615 drafted players, 158 real hits)

| Model | Accuracy | Precision | Sensitivity | Specificity | F1 | AUC |
|---|---|---|---|---|---|---|
| Always "miss" | 74.3% | n/a | 0% | 100% | 0 | 0.50 |
| Pre-draft | 76.9% | 58.3% | 35.4% | 91.2% | 0.44 | 0.70 |
| Draft slot only | 82.4% | 67.6% | 60.8% | 89.9% | 0.64 | 0.85 |
| Post-draft | 81.8% | 66.4% | 58.9% | 89.7% | 0.62 | 0.83 |
| **Mixed (site)** | **81.8%** | **66.0%** | **60.1%** | **89.3%** | **0.63** | **0.84** |

In words: when the mixed model flags a drafted rookie as a likely hit, he hits about **2 times in 3** (precision 66%).
It catches about **6 of every 10** real hits (sensitivity 60%) and correctly clears about **9 of every 10** busts
(specificity 89%). F1 0.63. Mixed minus slot F1 = -0.011 [95% class bootstrap -0.045, +0.024]: **a tie with draft slot**.

Accuracy barely moves (74% for doing nothing vs 82%), which is exactly the trap in Kyle's table: three in four drafted
skill players never hit, so "always bust" already scores 74%.

| Outcome | Base rate | Mixed: precision / sensitivity / specificity / F1 | Slot F1 | Pre-draft F1 |
|---|---|---|---|---|
| Top tier | 12% | 45% / 38% / 94% / 0.41 | 0.41 | 0.25 |
| Top two tiers | 19% | 61% / 51% / 92% / 0.56 | 0.58 | 0.37 |
| Any tier | 26% | 66% / 60% / 89% / 0.63 | 0.64 | 0.44 |

The 50% rule (`cm_binary_metrics.csv`, rule `T50`) is more cautious: any-tier precision 75%, sensitivity 42%, F1 0.54.

## By position (any tier, expected-count rule)

| Position | Hits | Mixed precision / sensitivity / F1 | Slot F1 | Pre-draft F1 |
|---|---|---|---|---|
| QB | 27 of 93 | 66% / 70% / 0.68 | 0.63 | 0.49 |
| RB | 48 of 169 | 73% / 63% / 0.67 | 0.71 | 0.55 |
| WR | 58 of 247 | 63% / 50% / 0.56 | 0.59 | 0.33 |
| TE | 25 of 106 | 61% / 68% / 0.64 | 0.64 | 0.43 |

QB is the one position where the model beats draft slot (matches the top-N study, R64); WR is the weakest position.

## Other things examined

- **Threshold sweep** (`plot_threshold_sweep.png`, `cm_threshold_sweep.csv`): lowering the cut-off raises sensitivity and
  lowers precision. Any-tier F1 peaks around 0.63-0.64 at odds of 25-35%, which is roughly where the expected-count rule
  lands; the 50% default is too strict for a 26% event. Slot and mixed curves sit on top of each other.
- **Precision-recall curves** (`plot_pr_curves.png`): average precision 0.70 mixed, 0.70 slot, 0.69 post, 0.51 pre vs 0.26
  random.
- **Four-tier confusion matrix** (`plot_confusion_4tier.png`, `cm_4tier_*.csv`): picking the single most likely tier gives
  77% accuracy vs 74% for always "Miss", macro-F1 0.32. The models never pick the 2nd or 3rd tier as most likely: those
  middle tiers are never anybody's single most likely outcome, so a yes/no tier call is the wrong way to use an ordinal
  model. Read the odds, not the argmax.
- **The accuracy trap on the pre-draft pool** (`plot_accuracy_trap.png`, `cm_predraft_full_pool.csv`): across all 3,703
  draft-eligible college players only 4.4% ever hit. "Always miss" scores 95.6% accuracy; the pre-draft model scores
  95.3% while catching 45% of hits at 47% precision (F1 0.46, AUC 0.90). Its AUC is high here because it also has to
  sort who gets drafted at all; among drafted players only, AUC drops to 0.70.
- **Site grades as yes/no** (`plot_grade_flag.png`, `cm_grade_flag_metrics.csv`, 1,108 drafted 2010-2023, LOCO): "A or
  A+ = predicted hit" gives precision 64%, sensitivity 49%, specificity 92%, F1 0.55 (Adjusted grade). "B or better"
  catches 79% of hits at 52% precision (F1 0.63). Pre-draft A/A+: precision 59%, sensitivity 35%.

## What it means

1. On these five metrics the live (mixed) model is solid but **ties draft slot**: F1 0.63 vs 0.64, no significant gap at
   any tier. That agrees with the strict rolling Brier test (R64): the model's edge is in ranking the top 12 per class
   and at QB, not in the yes/no call overall.
2. **Accuracy is the wrong headline** for these models, exactly as Kyle's table warns. Lead with precision ("when we
   flag a hit, he hits 2 times in 3") and sensitivity ("we catch 6 in 10 hits").
3. The pre-draft model, which knows nothing about draft slot, still finds real signal (F1 0.44 vs 0 for the base rate),
   but draft capital adds a lot.
4. Thresholds are a choice, not a property of the model. 50% is too strict for 12-26% events.

## Caveats
- 8 test classes, 615 players; class-bootstrap CIs are wide (F1 roughly +/-0.05).
- The mixed faller bump flag uses the leave-one-class-out pre-draft grade (same caveat as R64).
- Pre-draft and drafted outcomes disagree for ~3% of players (different outcome builds); the drafted tier is used.

## Files
`cm_01_metrics.py` (everything; numpy, pandas, matplotlib), `cm_binary_metrics.csv`, `cm_bootstrap_vs_slot.csv`,
`cm_threshold_sweep.csv`, `cm_4tier_metrics.csv`, `cm_4tier_confusion_<model>.csv`, `cm_predraft_full_pool.csv`,
`cm_grade_flag_metrics.csv`, `plot_five_metrics.png`, `plot_confusion_any.png`, `plot_threshold_sweep.png`,
`plot_pr_curves.png`, `plot_by_position.png`, `plot_confusion_4tier.png`, `plot_accuracy_trap.png`, `plot_grade_flag.png`.
