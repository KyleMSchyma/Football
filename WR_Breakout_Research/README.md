# WR_Breakout_Research

Research only (Kyle, 2026-12-05). What, besides age, predicts a veteran WR breakout or decline next season?
No model, value or site change.

- **Step 1 (data and definition): [STEP1.md](STEP1.md)**: expected-PPG baseline (credible PPG + age), breakout /
  decline tags with the required "make it stick" rule, candidate signal table, counts, examples and charts.
- **Step 2 (six models): [STEP2.md](STEP2.md)**: baseline, GLM, elastic net, hierarchical Bayes, random forest,
  XGBoost; season-by-season backtest; AUC, Brier, top-10% lift; availability check. 
- **Step 3 (interpretation): [STEP3.md](STEP3.md)**: availability split for breakouts, SHAP / PDP / ICE, 2026 check
  and 2027 buy / sell lists (research only, not on the site).
- **Step 4 (making it better): [IMPROVE.md](IMPROVE.md)**: week-1 offseason inputs and an opportunity gate vs the
  current breakout model; revised 2024-2026 top 10s.
- **Step 5 (ideas 3-5): [IDEAS_3_5.md](IDEAS_3_5.md)**: rank by stakes, pool WR / RB / TE, college pedigree.

Files: `wb_01_build.py` (data + signals), `wb_02_labels.py` (baseline + tags), `wb_03_charts.py` (charts),
`wb_04_examples.py` (example tables), `wb_05_models.py` + `wb_06_model_charts.py` + `wb_07_conditional.py` (step 2), `wb_08_step3.py` (step 3), `wb_09_improve.py` (step 4), `wb_10_ideas.py` (step 5; `POS=RB|TE` runs of wb_01 / wb_02 / wb_09 first); outputs in `out/`, charts in `plots/`. Run instructions at the end of STEP1.md.
