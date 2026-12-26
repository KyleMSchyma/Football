# Research Handoff and Update Tracker

This file lets another analyst, or another AI, pick up the whole Football / Prospect Actuary project without missing
anything. It records what exists, how it was built, every decision and assumption (with the directions each one could
have taken), what was tried and rejected, and what to do next.

**It is a living file.** Every change to the models, the research, the site or the weekly refresh must add an entry to
the [Update log](#3-update-log), update the [Assumptions register](#6-assumptions-register) if an assumption was made
or changed, and update [Future recommendations](#9-future-recommendations). See [How to update this file](#1-how-to-update-this-file).

- Created: 2026-11-22 (covers the project from 2026-11-04 to 2026-11-22)
- Last updated: 2026-12-25 (cross-validated hybrid inputs and calibration: drop two-seasons-ago PPG, years 1-3 approved, A181, not built, necessary to-do, F#102) (cross-validated hybrid cutoff: CV mostly picks 4 years, not separable from 2; RESEARCH ONLY, F#102) (2026-12-20: hybrid future value: new inputs (games share, prior PPG, opportunity share, pick) for future seasons 1-2 on top of the live chain beat live on top 100 (+.053, CI .031-.075, 5 of 5 seasons) and producing players (+.029, CI .013-.043), calibrated (pred/actual 1.00), confirmed on 2021-2022 3-season windows; RESEARCH ONLY, candidate A180, R119 (12-20, F#102)) (dynasty future value backtest: point-in-time values 2016-2024 scored against the next 5 seasons; calibrated (pred/actual .96), beats the naive baseline in season (Spearman .69 vs .62) and on players who produce (5-season .48 vs .32), full-board offseason "tie" is a zero-tie artifact; rookie-style ordinal tier challenger ties live overall, better top 100 (5 of 5 seasons, +.037, CI .003-.071), worse calibration at depth; RESEARCH ONLY, A178-A179, R116-R118, issue 81 (12-20, F# this PR)) (2026-12-19: prospect post images extended to ranks 13-24: `N=24 FROM=7` build of #7-24, #13-24 heatmap, interpolated pre-draft odds for board prospects outside the grades file, neutral driver wording; GRAPHICS ONLY, A177, R115, issue 80 (12-19, F# this PR)) (research PRs F#42, F#72, F#85, F#89, F#96 merged; renumbered to A171-A176, R110-R114, issues 78-79) (2027 pre-draft board: Luke Dehnicke (TE, D2 transfer) restored by a hand-checked high-school-year override, Emmett Mosley V (WR) added to the watchlist; Dehnicke B, Mosley C; Benjamin Brahmer drops off the TE top-15 cut; A154, R97, issue 73, F#87, merged 12-11) (TE scoring / 2-TE lineup test for one of Kyle's leagues: TE values -20%, TE share 16.5% -> 12.6%, 2nd TE slot mostly formalises today's TE flex use; RB/WR-only flex variants leave TE value flat; RESEARCH ONLY, A170, R109 (12-09, F#96)) (backup QB values research: starter-chance model, Backup = 0, IR starters, Maye tag, RESEARCH ONLY, A173-A176, R111-R114, issues 78-79 (11-24, F#42)) (stat hexagon batch: top 48 per class 2010-2027 ranked by site-default rookie Value, 864 cards in project files, GRAPHICS ONLY (12-02, F#72)) (Sumer Sports checked as a private college data source: REJECTED, ToS bans training any ML model on its content, college data only PFF-credited 2025-26 draft guides, A171, R110; Fantasy Points Data Suite NFL only, no college routes, A172 (12-04, F#85)) (Sharp Football (sharpfootballanalysis.com / Sharp Football Stats) checked as a college data source: REJECTED, NFL team-level visualized data only, no college player stats, routes or YPRR; terms personal non-commercial, no derivative works, no automated access, manual copying needs written consent, A155, R98 (12-05, F#89)) (multi-year class picker LIVE on the pre-draft and post-draft / Adjusted boards: several draft classes on one board, grades not recomputed, A169, R108, issue 77 (12-09, S#63, F#95)) (2028 early look site page BUILT for the Sat 12-12 batch: sophomore watchlist, best / average / worst-case class scenarios (resampled past sophomores by position x grade, drafted-junior outcomes only; all three positions D 11th / C 6th / A 2nd of 12), on-paper class comparison by HS cohort (2028 C, 6th of 13), A167-A168, site PR pending (12-06, F#92)) (sophomore preview of the 2028 class: the pre-draft recipe re-trained on each player's first two college years keeps about half to two-thirds of full-career skill for QB / RB / WR (LOCO any-tier Brier skill .29 / .13 / .14 vs .46 / .31 / .24) and none for TE; ~1 in 5 top-tier hits invisible after two seasons; grades within one letter for 75-88%; live model fed two seasons is miscalibrated (RB negative skill), so re-train (A165); `transferred` dropped for the 2028 board (portal drift, A166); early 2028 watchlist of 488 true sophomores; RESEARCH ONLY, R106-R107, issue 76 (12-06, F#92)) (WR breakouts step 6, lists scored in our point-in-time dynasty value: the chosen PPG-stakes list loses value (-4,981 per pick, -13%) because it buys starters at full price; ranking by expected dynasty value change gains value 6 of 8 seasons (+1,956 per pick, +65% of value spent) but is a cheap-darts list (median buy ~1,900); RESEARCH ONLY, A164, issue 75 (12-06, F#91)) (WR breakouts step 5, ideas 3-5: pooling WR / RB / TE in one shrunk model is the best breakout chance model (AUC .752 vs .715, 8+ games .633 vs .589; Brier range just touches 0, tie under A159; also helps RBs .742 -> .775); pre-draft pedigree ties (+.004) because draft pick / prior already carry it; ranking by stakes (chance x PPG over WR36 gained) trades total hits for starter-level ones, role gate by stakes gains the most PPG over replacement (77 vs 45); RESEARCH ONLY, A162-A163, R105, issue 75 (12-06, F#91)) (WR breakouts step 4, improving the breakout model: week-1 offseason inputs (depth-chart spot, cap %, arrivals' targets, net open targets, team's round 1-3 WRs) clearly beat the current model (AUC .718 vs .637, Brier better, +.056 among healthy WRs, first signal to beat age + credible PPG there); opportunity gate P(bigger role) x P(breakout | role) gives the most top-10 hits (21 vs 14 of 100, lift 2.5x) but ties on Brier, and breakout given a bigger role is unpredictable (AUC .46); RESEARCH ONLY, A161, R104, issue 75 (12-06, F#91)) (WR breakouts / declines step 3, interpretation: breakout chance = plays 8+ games x breakout if 8+; availability alone ranks breakouts as well as the best step-2 model (AUC .648) and no signal model beats age + credible PPG among healthy WRs; decline forest SHAP / PDP / ICE = mid-tier WR profile (6-9+ credible PPG, 25-100 targets, 14-22% share; alphas safer), early picks, fading share, team change; 2026 check (wks 1-13) breakout AUC .76, decline .67; 2027 buy / sell lists (offseason unknown); RESEARCH ONLY, A160, R101 done, R103, issue 75 (12-05, F#91)) (WR breakouts / declines step 2, six models: elastic net beats the credible PPG + age baseline on breakouts (AUC .648 vs .559, Brier better, top-10% lift 2.1x) but the edge is mostly availability (no model beats baseline among WRs who play 8+ games); random forest ranks declines best (AUC .695 vs .629) and keeps it within 8+ games (.641 vs .540) and two-season, Brier range touches zero; RESEARCH ONLY, A159, R100 done, R102, issue 75 (12-05, F#91)) (WR breakouts / declines step 1, data and definition: expected PPG = live credible PPG + age, league-year adjusted, level-scaled SD; proposed tag R2G = beat expectation by 1 SD, 8+ games, both halves 0.5 SD, real move of 2+ PPG; 179 breakouts / 179 declines 2013-2025 (two-season check 99 / 143); 20-signal table (usage, efficiency, TD over expected, vacated targets, QB / coach / team change, early WR drafted, trend); usage shares overlap credible PPG 0.6-0.9; RESEARCH ONLY, A157 approved by Kyle (definition), A158, R100-R101, issue 75 (12-05, F# this PR)) (scoring format and the prospect models: half vs full PPR, 4 vs 6-pt pass TD and Kyle's two leagues change 0.5-3% of drafted players' tiers (one step, at cut lines); a model trained on each scoring's own tiers ties the live full-PPR model out of sample (94 of 100 Brier checks tie, none passes A127); 2027 top 24s keep 22-24 players; RESEARCH ONLY, A156, R99, issue 74 (12-05, F# this PR)) (guide: new "The post-draft model" section under Rookie grades, documentation only, site PR S#60 pending Kyle, F#88; Value History rebuilt on the multi-state chain, swapped in by the Tue 12-08 refresh; issue 72) (rest-of-2026 PPG likely range (80%) LIVE on player profiles: Kalman uncertainty rebuilt in the browser (shared/vet-range.js) around the live credible PPG; site formula out-of-sample veterans 82%, top-24 veterans 80%, rookies 80%; values unchanged; R93 done, A151 (12-05, S# this batch, F#84); Kalman filter (state-space, week-by-week credibility) for credible PPG: the live blend is exactly a no-drift Kalman filter (matches to 0.003 PPG); letting talent drift ties old live on rest-of-season error (3.461 vs 3.462, helps weeks 13-18 by ~0.02-0.04) but values get jumpier (top-24 10%+ drops 19.8% vs 16.8% with EWMA) and next season is no better; textbook maximum-likelihood fits trust the current season too much (history worth 2-4 games vs live 4-6) and are significantly worse next season; a career-long filter doesn't beat the 3-season history; Kalman 80% rest-of-season ranges keep their promise with level-scaled noise (82%, top 50 80.5%); RESEARCH ONLY, A149-A150, R93-R94, issue 71 (12-04, F# this PR); causal inference on landing spot (propensity matching / weighting / doubly robust, regression discontinuity at round cutoffs, difference-in-differences): an open depth chart is a real but modest cause (+5 pts rookie snap share, +0.7 rookie PPR pts/team game, +0.5 PPG yrs 1-3, tier hits +2 pts n.s.; ~60% of the raw gap is draft capital; QBs zero); good offense / good QB no usable effect; round label causes no jump in snaps or starts; veteran departures in years 2-4 follow the young player's rise (pre-trend fails); RESEARCH ONLY, A147-A148, R91-R92, issue 70 (12-04, F# this PR); GAMs (smooth curves for age, pick, production) tested for the pre-draft and post-draft tier models: curves lose to or tie the identical straight-line model in every comparison (pre +1 to +4%, post +3 to +24% Brier worse), the fitting method keeps ~95% of inputs straight or drops them, none beats live or the Bayesian pooled model; side finding: a pooled straight-line REML ordinal model ties Bayes full pooling pre-draft in a minute; RESEARCH ONLY, A144-A145, R89, issue 68 (12-04, F# this PR); Proj. PPG "likely range" LIVE on the pre-draft, post-draft / mixed / 2027 mock boards and the custom mock: 80% conformal range per position x projection level, smoothed, computed in the browser from shared/ppg-range.js (out-of-sample coverage 81-83%), A142 ACTIVE, R87 done for PPG, issue 66a fixed (12-04, F#80 / S#57); conformal prediction: tier sets, Proj. PPG and rookie value ranges checked out of sample; every conformal range keeps its 80% promise (PPG 80-82%, value 80-87%) while a bell curve misses (PPG 78%, value 45-51%); one width under-covers top projections (67-70%), per position x projection band fixes it (80-84% every band); tier sets honest but wide (3 of 4 tiers for anyone with a real chance), not for display; Bayesian pre-draft sets 10-40% smaller at equal coverage; RESEARCH ONLY, A142-A143, R87-R88, issue 66 (12-04); tier odds calibration check: site odds well calibrated (pre-draft pool, post/mixed, veteran blend); top-rookie Elite odds a bit high (slope 0.72-0.80), veteran blend a bit timid (slope 1.11-1.20); no out-of-sample Platt / isotonic map reliably helps; RESEARCH ONLY, nothing live, A139, R85, issue 64 (12-04); hierarchical Bayesian tier models (Stan, ordinal, positions pooled): pre-draft Brier skill .212-.221 rolling / .222-.224 LOCO vs live .180 / .194 and PR #75 pooled .192 / .208, sig.; post-draft ties live; learned spread between positions ~0.06 so full pooling ~ hierarchical; 80% ranges cover 84-91%; RESEARCH ONLY, A140-A141, R86, issue 65 (12-04); tier odds legend + tap for meaning on search cards, profiles and calculator, LIVE S#56, A138, R84, issue 63 (12-04); pre-draft accuracy gap (12-03, F#73): public numbers explain 25-40% of draft position, the unexplained 60-73% predicts NFL hits nearly as well as the pick; combine closes little (RB lead only); live models kept, RESEARCH ONLY, A132-A133, R76-R77, issue 61; draft-capital buckets vs log(pick): round, football, tree-chosen position buckets, hybrids and a spline; none beats log(pick) out of sample at any position; follow-up 1 to 10 buckets (equal-count and tree-placed): 0 of 640 checks better, RESEARCH ONLY, A134, R78, issue 62 (12-03); pooled-position DEV BUILD: pooling helps the pre-draft model only (rolling .180 -> .192 vs live chosen, LOCO .194 -> .208); post-draft ordinal ladder and mixed model tie live; 2027 board would move 36 of 92 grades; RESEARCH ONLY, A136 updated, R83 narrowed to pre-draft; course technique TESTS: pooling positions is a lead (pre-draft Brier skill .177 -> .192, sig.; post .245 -> .263), newer-class weights, alpha tuning, per-player aging and Bayesian horseshoe no gain, Bayesian ranges honest, RESEARCH ONLY, A136-A137 proposed, R83; PA/ATPA course technique audit: 9 course techniques untried, top 4 to test = partial pooling across positions, newer classes weighted more, per-player aging model, Bayesian priors + ranges; AUDIT ONLY, nothing changed, A135 proposed, R79-R82; post-draft "stat hexagon" player cards: five top inputs + OTHER, percentile vs 2010-23 drafted, share of grade push, GRAPHICS ONLY, A131, R74-R75, issue 60; Custom Mock tab: visitor's own 2027 picks, College / UDFA, scored in the browser from the pd_16 export, BUILT for the Saturday batch, A128-A130, R71-R73, issues 57-58; pd_09 landing-spot NA fix LIVE; new college inputs for the pre-draft models: target share, yards per target, PPA per target, per-season trajectory, early x production; nothing beats the live models, WR PPA per target and final-season jump are leads to confirm on 2024, RESEARCH ONLY, A127 proposed, R70, issue 56; pre-draft predictor selection: stepwise AIC/BIC, lasso, relaxed lasso, transforms; none beats the live models, RESEARCH ONLY, A126, R69; top prospects by position, model vs slot: WR top 10 model better at WR24 (AUC .75 vs .70, sig.), tie on WR36, RB/TE lean slot, RESEARCH ONLY; classification metrics for the prospect models: mixed any-tier precision 66% / sensitivity 60% / specificity 89% / F1 0.63, ties draft slot, RESEARCH ONLY, A125 proposed, R66-R67, issue 55; strict rolling rerun: live mixed model ties draft slot, ahead only on top-12 ranking, R64 done, issue 54 updated; draft slot vs post/mixed on each class's top 12/24/48, RESEARCH ONLY, A124 proposed, issue 54, R64-R65; M2 search filters S#51, M5 live league re-render S#52 + template, M6 calibration chart / baselines / past-Tuesday board S#53, A122-A123; M4 credibility export + market value on our scale, M8 homepage snapshot LIVE S#50/F#64, A119-A121, R61/R62 partly done, issue 52; veteran next-season tier odds LIVE: dv_16a fit + dv_16 weekly step, vt.js, profiles/search/calculator, A117 ACTIVE, A118, R63 done, issue 51; M7 veteran tier odds research: blend of recalibrated engine + last-finish table wins, RESEARCH ONLY, A117 proposed, R63; M3 profile summary card, actuarial drawer, Win-Now/Balanced/Rebuild now-vs-future view, calculator package readout LIVE S#48/F#61, A115-A116; UX spec audit + M1 workbench tray, quick league bar, freshness, Ctrl+K LIVE S#47/F#60, A114; PC folders moved to E:\Claude, C: copy safe to delete F#48 A113; mock/mixed weekly re-run A111 F#57; R30/R32/R34 installed on the PC; R30 weekly trade-type refit, R32 history on the new method, R34 league-specific anchor LIVE; value stability research F#43; archetype research F#53; 2027 prospect posts F#55, S#44; pick pockets F#49; ALSO Multi-state survival chain LIVE in dynasty values + career odds on profiles (Kyle "Run it now", manual PC run, S#59, F# this PR), A152 / A153 ACTIVE, A35 SUPERSEDED, issue 72; R96 injured-star fix: chain Part state split by Kyle's role rule (snap share >= 60% / depth #1 / QB starts, or PPG at the line, or Starter last season) + Part PPG slope, RBs team-relative for split backfields (40%+ snaps or lead back); ties live, lowest error of the fixes, Achane / Hurts / Lamar back to or above live, A153; Kyle: one survival model, the multi-state health chain drives profile career odds AND dynasty still-playing / games, A152 supersedes A146, Saturday 12-05 batch, value preview top 150, R96; multi-state career model (starter / bench / part season / out / retired chain, fitted transitions) vs live survival x availability x aging: chain predicts still playing and games better at every horizon (sig.) but dynasty value ranking ties (.701 vs .699) and production / textbook chains lose; comebacks after a 0-game season = 1% of value; RESEARCH ONLY, A146, R90, issue 69 (12-04, F# this PR); GAMs (smooth curves for age, pick, production) tested for the pre-draft and post-draft tier models: curves lose to or tie the identical straight-line model in every comparison (pre +1 to +4%, post +3 to +24% Brier worse), the fitting method keeps ~95% of inputs straight or drops them, none beats live or the Bayesian pooled model; side finding: a pooled straight-line REML ordinal model ties Bayes full pooling pre-draft in a minute; RESEARCH ONLY, A144-A145, R89, issue 68 (12-04, F# this PR); Proj. PPG "likely range" LIVE on the pre-draft, post-draft / mixed / 2027 mock boards and the custom mock: 80% conformal range per position x projection level, smoothed, computed in the browser from shared/ppg-range.js (out-of-sample coverage 81-83%), A142 ACTIVE, R87 done for PPG, issue 66a fixed (12-04, F#80 / S#57); conformal prediction: tier sets, Proj. PPG and rookie value ranges checked out of sample; every conformal range keeps its 80% promise (PPG 80-82%, value 80-87%) while a bell curve misses (PPG 78%, value 45-51%); one width under-covers top projections (67-70%), per position x projection band fixes it (80-84% every band); tier sets honest but wide (3 of 4 tiers for anyone with a real chance), not for display; Bayesian pre-draft sets 10-40% smaller at equal coverage; RESEARCH ONLY, A142-A143, R87-R88, issue 66 (12-04); tier odds calibration check: site odds well calibrated (pre-draft pool, post/mixed, veteran blend); top-rookie Elite odds a bit high (slope 0.72-0.80), veteran blend a bit timid (slope 1.11-1.20); no out-of-sample Platt / isotonic map reliably helps; RESEARCH ONLY, nothing live, A139, R85, issue 64 (12-04); hierarchical Bayesian tier models (Stan, ordinal, positions pooled): pre-draft Brier skill .212-.221 rolling / .222-.224 LOCO vs live .180 / .194 and PR #75 pooled .192 / .208, sig.; post-draft ties live; learned spread between positions ~0.06 so full pooling ~ hierarchical; 80% ranges cover 84-91%; RESEARCH ONLY, A140-A141, R86, issue 65 (12-04); tier odds legend + tap for meaning on search cards, profiles and calculator, LIVE S#56, A138, R84, issue 63 (12-04); pre-draft accuracy gap (12-03, F#73): public numbers explain 25-40% of draft position, the unexplained 60-73% predicts NFL hits nearly as well as the pick; combine closes little (RB lead only); live models kept, RESEARCH ONLY, A132-A133, R76-R77, issue 61; draft-capital buckets vs log(pick): round, football, tree-chosen position buckets, hybrids and a spline; none beats log(pick) out of sample at any position; follow-up 1 to 10 buckets (equal-count and tree-placed): 0 of 640 checks better, RESEARCH ONLY, A134, R78, issue 62 (12-03); pooled-position DEV BUILD: pooling helps the pre-draft model only (rolling .180 -> .192 vs live chosen, LOCO .194 -> .208); post-draft ordinal ladder and mixed model tie live; 2027 board would move 36 of 92 grades; RESEARCH ONLY, A136 updated, R83 narrowed to pre-draft; course technique TESTS: pooling positions is a lead (pre-draft Brier skill .177 -> .192, sig.; post .245 -> .263), newer-class weights, alpha tuning, per-player aging and Bayesian horseshoe no gain, Bayesian ranges honest, RESEARCH ONLY, A136-A137 proposed, R83; PA/ATPA course technique audit: 9 course techniques untried, top 4 to test = partial pooling across positions, newer classes weighted more, per-player aging model, Bayesian priors + ranges; AUDIT ONLY, nothing changed, A135 proposed, R79-R82; post-draft "stat hexagon" player cards: five top inputs + OTHER, percentile vs 2010-23 drafted, share of grade push, GRAPHICS ONLY, A131, R74-R75, issue 60; Custom Mock tab: visitor's own 2027 picks, College / UDFA, scored in the browser from the pd_16 export, BUILT for the Saturday batch, A128-A130, R71-R73, issues 57-58; pd_09 landing-spot NA fix LIVE; new college inputs for the pre-draft models: target share, yards per target, PPA per target, per-season trajectory, early x production; nothing beats the live models, WR PPA per target and final-season jump are leads to confirm on 2024, RESEARCH ONLY, A127 proposed, R70, issue 56; pre-draft predictor selection: stepwise AIC/BIC, lasso, relaxed lasso, transforms; none beats the live models, RESEARCH ONLY, A126, R69; top prospects by position, model vs slot: WR top 10 model better at WR24 (AUC .75 vs .70, sig.), tie on WR36, RB/TE lean slot, RESEARCH ONLY; classification metrics for the prospect models: mixed any-tier precision 66% / sensitivity 60% / specificity 89% / F1 0.63, ties draft slot, RESEARCH ONLY, A125 proposed, R66-R67, issue 55; strict rolling rerun: live mixed model ties draft slot, ahead only on top-12 ranking, R64 done, issue 54 updated; draft slot vs post/mixed on each class's top 12/24/48, RESEARCH ONLY, A124 proposed, issue 54, R64-R65; M2 search filters S#51, M5 live league re-render S#52 + template, M6 calibration chart / baselines / past-Tuesday board S#53, A122-A123; M4 credibility export + market value on our scale, M8 homepage snapshot LIVE S#50/F#64, A119-A121, R61/R62 partly done, issue 52; veteran next-season tier odds LIVE: dv_16a fit + dv_16 weekly step, vt.js, profiles/search/calculator, A117 ACTIVE, A118, R63 done, issue 51; M7 veteran tier odds research: blend of recalibrated engine + last-finish table wins, RESEARCH ONLY, A117 proposed, R63; M3 profile summary card, actuarial drawer, Win-Now/Balanced/Rebuild now-vs-future view, calculator package readout LIVE S#48/F#61, A115-A116; UX spec audit + M1 workbench tray, quick league bar, freshness, Ctrl+K LIVE S#47/F#60, A114; PC folders moved to E:\Claude, C: copy safe to delete F#48 A113; mock/mixed weekly re-run A111 F#57; R30/R32/R34 installed on the PC; R30 weekly trade-type refit, R32 history on the new method, R34 league-specific anchor LIVE; value stability research F#43; archetype research F#53; 2027 prospect posts F#55, S#44; pick pockets F#49)
- Companion documents: [MODELS_TECHNICAL_REFERENCE.md](MODELS_TECHNICAL_REFERENCE.md) (formulas, features, coefficients and
  metrics for the rookie, pre-draft and post-draft models), [MODELS_GUIDE.md](MODELS_GUIDE.md) (plain English),
  [FABLE_REVIEW.md](FABLE_REVIEW.md) (end-to-end review, 2026-11-13), the README in each model folder.
  This file does not repeat their tables; it says where they are and what was decided.

---

## Contents

0. [The project in one page](#0-the-project-in-one-page)
1. [How to update this file](#1-how-to-update-this-file)
2. [System map: where everything lives and how it runs](#2-system-map)
3. [Update log](#3-update-log)
4. [Research and builds by area](#4-research-and-builds-by-area)
5. [Closed, rejected and parked ideas](#5-closed-rejected-and-parked-ideas)
6. [Assumptions register](#6-assumptions-register)
7. [Data sources, terms of use and privacy](#7-data-sources-terms-of-use-and-privacy)
8. [Known issues, documentation drift and open questions](#8-known-issues-documentation-drift-and-open-questions)
9. [Future recommendations](#9-future-recommendations)
10. [Working rules and Kyle's preferences](#10-working-rules-and-kyles-preferences)
11. [Index of reports, artifacts and branches](#11-index-of-reports-artifacts-and-branches)

---

## 0. The project in one page

**Goal.** Kyle (an actuarial student taking the SOA PA and ATPA courses) applies predictive-analytics methods from those
courses to fantasy football, and wants to understand the models well enough to explain them to non-technical people.
The work became a public site, **Prospect Actuary** ("Evaluate. Value. Decide."), at
https://kylemschyma.github.io/prospect-actuary/.

**Three model families.**

| Family | Question | Core method | Status |
|---|---|---|---|
| Re-anchor values so raw sums compare across different lineups | 12-09 | PARKED: league comparisons use value shares and ranks instead (A170); the R34 anchor keeps the #1 near 100k per league by design | Kyle wants a cross-league raw comparison |
| Rookie prospect models (WR, QB, RB, TE; pre-draft and post-draft) | How likely is a prospect to have a top-tier fantasy season in NFL years 1-3? | Elastic-net logistic / ordinal elastic net on college stats (+ draft pick and landing spot after the draft), rolling-origin validation by draft class | Live. Grades A+ to F for every drafted QB/RB/WR/TE 2010-2026 plus the 2027 class |
| Trade values (redraft and dynasty) | What is each NFL player and 2027 rookie pick worth, on one additive 100,000-point scale, in your league? | Credibility-weighted PPG over replacement x expected games; dynasty adds aging, survival, availability, stop-loss upside over 2027-2031 | Live, refreshed every Tuesday through 2027-01-05 |
| Research studies | One-off questions (landing spot, matchups, pick strategy, interactions, starter rate, priors, fallers...) | Backtests against the live method | Results recorded in section 4; most are research only |

**Headline findings to carry forward.**

1. At the draft, draft slot carries nearly all predictable signal; college stats add little after the pick (except QBs).
   Before the draft, college stats have real but modest signal (rolling Spearman about 0.2-0.4).
2. After one NFL season, NFL production dominates; usage models tie rookie points (QBs are the exception, usage wins).
3. College data cannot find Day-3 or undrafted stars; rookie-season usage can.
4. Pre-draft A-range players who fall in the draft beat both their slot and their post-draft grade, so the live
   "mixed draft model" boosts them.
5. Trade values backtest well against point-in-time history (dynasty Spearman 0.677 vs 0.610 naive; redraft 0.644 vs 0.563).
6. Almost every attempted "upgrade" since 2026-11-17 (team offense, priors, start rate, interactions, points targets,
   PPG-model values) failed to beat the live method out of sample. The live methods are the result of that testing.

---

## 1. How to update this file

Standing rule (Kyle, 2026-11-22): **every change that adds, removes or alters research, a model, a site feature, the
refresh, a data source or a decision must update this file in the same pull request.** Research that changes nothing
live still gets an entry. A rejected idea still gets an entry.

For each change:

1. **Update log (section 3).** Add a dated entry at the top of the log in this format:

   ```
   ### YYYY-MM-DD: short title
   - What: one or two sentences on what was asked and done.
   - Result: the key numbers (with the test used) or what is now live.
   - Status: LIVE / RESEARCH ONLY / REJECTED / PARKED / CLOSED, with PR numbers (Football #n, site #n).
   - Files: folders or scripts.
   - Assumptions: ids added or changed in section 6 (e.g. "A31 changed", "A62 new").
   - Recommendations: what this suggests doing next (also added to section 9).
   ```

2. **Section 4.** Update the area's write-up (what is live, how it works, where it lives).
3. **Section 6.** Add or edit assumptions. Never delete one; mark it `SUPERSEDED (date)` and add the new one, so the
   history of choices stays readable.
4. **Section 5.** Move ideas between parked / rejected / built as they change.
5. **Section 8.** Add any new known issue or doc drift found; strike through when fixed (with the date).
6. **Section 9.** Re-rank future recommendations; mark done ones with the date and the log entry.
7. Change "Last updated" at the top.

Keep private data out (section 7): this repository is public.

---

## 2. System map

### 2.1 Repositories

| Repo | Visibility | Role |
|---|---|---|
| [KyleMSchyma/Football](https://github.com/KyleMSchyma/Football) | Public | All model code, outputs, research, docs. Weekly refresh pushes outputs to `main`. Account was renamed from `kylejoe05-ai` (Kyle's GitHub login is still `kylejoe05-ai`). |
| [KyleMSchyma/prospect-actuary](https://github.com/KyleMSchyma/prospect-actuary) | Public | Static site on GitHub Pages. Displays model output; computes league-specific values in the browser. No backend. |

Kyle usually clicks Merge himself. When he says "merge and publish immediately", threads may merge.

### 2.2 Football repo folders

| Folder | What |
|---|---|
| `WR_Model/`, `QB_Model/`, `RB_Model/`, `TE_Model/` | Rookie position models, phases 1-10 (WR) / 1-7 (others): data build, targets, draft-time models, tier ladders, value score, year-2 and year-3 breakout models, UDFAs, buy/sell lists |
| `PreDraft_Model/` | College-only model (pd_01-pd_06, pd_11 drafted calibration, pd_12 2027 declare), PREDICTORS.md |
| `PostDraft_Model/` | Post-draft grades (pd_07), predictors (pd_08), 2027 mock grading (pd_09), site page data (pd_10), mixed model (pd_11), mock range (pd_12), pick-penalty experiments (pd_20/21), `exp_*` research |
| `Trade_Values/` | dv_01-dv_15 (dynasty and redraft values, presets, page), rl_* role layer, `weekly_refresh/`, `history/` (point-in-time backfill), `archive/` (weekly snapshots), `dev_role_layer/` (Fable build reports), `research/` (value stability, trade adjustment, anchor, history rebuild, vet tier odds, Kalman credibility 12-04) |
| `Track_Record/` | Frozen 2024-2026 grades (SHA-256 hashed) and scoring scripts |
| `Mock_Drafts/` | Kyle's own four 2027 mocks (full 257 picks) + `combine_mocks.py` + `range/` |
| `Landing_Spot_Offense/` | Research: team offense vs rookie production (Python) |
| `Causal_Landing_Spot/` | Research 12-04: does landing spot / draft round CAUSE rookie usage and breakouts? Propensity scores, regression discontinuity, difference-in-differences (Python); research only (A147-A148) |
| `Archetype_Research/` | Research: formal QB/RB/WR/TE archetypes (approved 11-28), double-counting test, aging/survival and top-producer regression (Python) |
| `Rookie_Pick_Strategy/` | Research: rookie pick slot value, trade-downs, picks vs veterans, 2027, league guidelines (Python) |
| `Draft_Capital_Buckets/` | Research 12-03: draft-capital buckets / hybrids / spline vs log(pick) for the post-draft models (R); none wins (A134) |
| `Calibration_Research/` | Research 12-04: are the Elite/Starter/Flex odds calibrated (reliability diagrams, slope, Brier decomposition, ECE) and do Platt / isotonic maps help (Python); no map adopted (A139) |
| `Hierarchical_Bayes/` | Research 12-04: hierarchical Bayesian ordinal tier models in Stan (no / full / partial pooling across positions) vs live and PR #75 pooled; pre-draft best yet, post ties (A140-A141) |
| `MultiState_Research/` | Research 12-04/05 (chain LIVE 12-05 via Trade_Values/ms_chain.R): multi-state career model (starter / bench / part / out / retired Markov chain) vs live dynasty survival x availability x aging; better still-playing calibration, values tie (A146) |
| `GAM_Research/` | Research 12-04: generalized additive models (smooth curves per input, R mgcv) vs straight-line twins, live, PR #75 and PR #78 for the pre/post-draft tier models; curves never help (A144) |
| `Conformal_Research/` | Research 12-04: conformal prediction sets for rookie tiers and conformal ranges for Proj. PPG and rookie value, coverage checked out of sample (Python); research only (A142-A143) |
| `Scoring_Format_Research/` | Research 12-05: half / full PPR, 4 / 6-pt pass TD and Kyle's two leagues: tier changes and refit-vs-keep backtest of the pre/post-draft tier models (R); separate scoring models add nothing (A156) |
| `WR_Breakout_Research/` | Research 12-05: what besides age predicts a veteran WR breakout or decline; step 1 = expected-PPG baseline, breakout / decline tags with the "make it stick" rule, signal table (Python); steps 2-5 done 12-05/12-06 (A157-A163; STEP2/STEP3/IMPROVE/IDEAS_3_5.md) |
| `Prospect_Posts/` | X post images for the top 12 2027 prospects: why-he's-rated, top-12 heatmap, scorecard with comps (Python) |
| Root docs | README, MODELS_TECHNICAL_REFERENCE, MODELS_GUIDE, ROOKIE_MODELS_README, FABLE_REVIEW, this file, CLAUDE.md |

Research that lives only on unmerged branches: see [section 11](#11-index-of-reports-artifacts-and-branches).

### 2.3 Kyle's PC (Windows, R 4.6.1) and where models run

R model runs happen on Kyle's PC through Remote Control sessions, because the cloud container cannot install some
CRAN packages (ordinalNet) and cannot reach some hosts. Some research ran in the cloud with R from apt or in Python.

Since 2026-11-25 every folder below lives in `E:\Claude\` (moved from `C:\Users\kylem\Documents\R Studio\`, which ran
low on space). Scripts find each other by relative path from their own folder, so only the Task Scheduler entries and
`register_task.ps1` name the drive. R 4.6.1, Git Bash and the R user library stay on C:.

| PC folder (`E:\Claude\`, formerly `Documents\R Studio\`) | Role |
|---|---|
| `Football2` | Rookie WR model + shared `cache/` (cfbd and nflverse pulls) |
| `Football2_QB`, `_RB`, `_TE` | Position models (repo copies read `../Football2/cache`) |
| `Football2_PreDraft` | Pre-draft model (live) |
| `Football2_PostDraft` | Post-draft model (live, unpenalized pick regrade since 2026-11-14); `mock_2027/` holds the mock used (never committed if it is someone else's) |
| `Football2_Dynasty` | Trade values (live). `tv_page_template.html` here is what the refresh uses: template edits must reach the PC before Tuesday |
| `Weekly_Refresh` | `refresh.sh`, rf_* scripts, logs; Windows Task Scheduler "Prospect Actuary weekly refresh" |
| `ProspectActuary` | Local clone of the site repo |
| `Football_repo` | Local clone of the Football repo (refresh uses a worktree; Kyle's checkout was on `revert-dynasty-model`) |
| `_backup_*` folders | Backups before risky changes (TE tiers, Fable switch-over, mixed model) |
| Dev copies (`*_dev`) | Used for the Fable build; never edit live folders in place for experiments |

The cfbd API key lives in `E:\Claude\.Renviron` (since 2026-11-29; `run_r.sh` and each `run.sh` set `R_ENVIRON_USER` to
`<project root>/.Renviron`, falling back to `C:\Users\kylem\Documents\.Renviron`); never commit it.

### 2.4 Weekly refresh (Tuesdays 10:00 AM Central, 2026-11-17 to 2027-01-05)

Details: [Trade_Values/weekly_refresh/README.md](Trade_Values/weekly_refresh/README.md). In short: pull nflverse stats,
injuries, rosters, depth charts, snaps (guarded: a failed pull reuses last week's file) -> rerun dv_13 (all 20
scoring variants, runs dv_10 + dv_11) -> rebuild the Trade Values page from the template -> until Dec 16, re-pull
2026 college stats and re-grade 2027 pre-draft prospects (pd_01, pd_06, pd_11, pd_12 declare) -> swap the `window.PD=`
data line of the grade pages (page JS edits persist) -> output gates (any failure stops the run, writes a Desktop
FAILED file + popup) -> archive snapshot (one per day) -> append a value-history snapshot -> pull Dynasty Daddy values
for Market Check -> push site and Football `main` (Kyle approved direct pushes to main).

Not rerun weekly on purpose: post-draft grades, mock grading (pd_09/11/12; rerun when Kyle adds a mock), model training.

### 2.5 Site map (prospect-actuary)

Since 2026-11-24 (redesign Phase 1): logo = home (`index.html`), then five sections in `shared/nav.js` and the phone
bottom bar: **Values** (`trade-values/`, page title "Actuarial Trade Values", dynasty default), **Usage** (`buy-sell/` =
Breakout Watch, "2026 preseason list"; `team-analytics/`), **Prospects** (`pre-draft/`, `post-draft/` with a Before
Draft | After Draft | Adjusted switch, default Adjusted = the mixed model; 2027 class by default; `pick-pockets/` = static 2027 pick-pocket graphics, S#40), **Tools**
(`trade-calculator/`, `value-research/` = Market Check, `moves/`, `league/` Sleeper, `compare/`), **Research**
(`research/`, `guide/`, `track-record/`, `value-history/`, `about/`). Earlier (11-14 to 11-24): Dashboard / Prospect
Lab / Player Values / Trade Center / Research. Profiles `player/?id=`,
`compare/?ids=`. Shared code: `theme.css`, `nav.js`, `mobile.js`, `search.js`, `league.js`, `engine.js` (the one
copy of value math), `league-value.js`, `data.js`, `sleeper.js`, `moves.js`, `teams.js`. Python builders in `scripts/`
run by the `player-ids` GitHub Action. GoatCounter analytics (code `kylemschyma`) on github.io only. Folder URLs never
change (the refresh hardcodes them).

---

## 3. Update log

Newest first. Football PRs are "F#", site PRs "S#". All dates 2026 unless noted.

### 2026-12-25: Cross-validated hybrid inputs, then years, and calibration (RESEARCH ONLY, nothing live)

- **What:** Kyle: "cv on the hybrid model to determine the inputs. then we will need to do cv again from years 0-5", then
  "check calibration". `fv_05_cv_inputs.R`: 128 input sets, nested leave-one-season-out (inputs, then years).
- **Result:** every fold drops PPG two seasons ago. Top 100: live .587, old hybrid (k=2) .640, CV .649; producing .480 /
  .509 / .512. New inputs by k=0..5 (top 100): .587 / .622 / .644 / .650 / .651 / .648. Pred/actual all players .96 /
  .97 / .99 / 1.01 / 1.03 / 1.05; top 12 1.05 / 1.04 / 1.05 / 1.08 / 1.11 / 1.15.
- **Status:** RESEARCH ONLY. F#102. A181 APPROVED by Kyle 12-25 (new inputs, k=3), not built (necessary to-do, section 9); A180 SUPERSEDED. The
  HYBRID12 switch in dv_11 is unchanged (old inputs, years 1-2). Files: `fv_05_cv_inputs.R`, out/cv4-cv6.
- **Assumptions:** A181. **Recommendations:** if A181 is approved, R119 should build it instead of A180.
- **Possible problems:** candidate inputs chosen after earlier looks; overlapping windows; k=3 is a judgement call
  (strict CV says 4 on the top 100); gain over the old inputs not significance-tested.

### 2026-12-25: Cross-validated cutoff for the hybrid (RESEARCH ONLY, nothing live)

- **What:** Kyle: "setting the years variable using cv would be the solution." `fv_04_cv_cutoff.R` chooses k (hybrid +
  games for future seasons 1..k, live after) by nested leave-one-season-out on 2016-2020, plus a walk-forward check.
- **Result (5-season Spearman):** top 100, k=0..5: .587 / .623 / .640 / .645 / .647 / .643, nested .645 (vs live +.058,
  CI .026-.090). Producing: .480 / .502 / .509 / .510 / .510 / .506, nested .507 (vs live +.027, CI .005-.049). CV mostly
  picks k=4, but nested CV vs k=2 is +.005 / -.002 with CIs including 0. Walk-forward (3-season) picks 2, 2, 3 for
  2020-2022 and beats live in all three.
- **Status:** RESEARCH ONLY. F#102. A180 stays PROPOSED with k=2; HYBRID12 switch unchanged.
- **Possible problems / recommendations:** overlapping windows and only five seasons; input choice is still post hoc.
  h4 (each season alone) favors live in years 4-5 while the cumulative score favors k=4, so k=2 remains defensible.
  Calibration (pred/actual, all players) favors k=2: .96 / .97 / 1.00 / 1.02 / 1.05 / 1.07 for k=0..5.
  Rerun as new windows complete (R118).

### 2026-12-20: Hybrid future value and the three-way comparison (RESEARCH ONLY, nothing live)

- **What:** Kyle: "Do the hybrid then let's compare all 3." `fv_03_hybrid.R` (R117): keeps dv_11's formula
  value_t = G_t x stoploss(PPG_t, rep, sd_t) and the live multi-state-chain expected games G_t, but predicts PPG_t with a
  direct regression per position x future season (weights = games, 4+ games) on this season's PPG and games share, last
  season's PPG and games share, PPG two seasons ago, opportunity share, age spline, experience, pick x early career,
  undrafted; sd_t = its residual sd. Variants: "hybrid + games" (G_t from a direct games-share model too) and "hybrid
  yrs 1-2" (hybrid + games for future seasons 1-2, live for 3-5). Same leak rule as fv_02 (outcomes through S-1).
  Shared inputs moved to `fv_features.R` (fv_02 output unchanged).
- **Result (5-season windows, 2016-2020 offseason, Spearman):**

  | | producing | top 50 | top 100 | top 150 | all | Gini | pred/actual |
  |---|---|---|---|---|---|---|---|
  | live | .480 | .374 | .587 | .597 | .619 | .868 | .96 |
  | rookie-style challenger | .502 | .418 | .624 | .623 | .617 | .878 | 1.05 |
  | hybrid | .499 | .454 | .626 | .619 | .620 | .882 | 1.03 |
  | hybrid + games | .506 | .467 | .643 | .630 | .622 | .886 | 1.07 |
  | hybrid yrs 1-2 | .509 | .445 | .640 | .632 | .626 | .883 | 1.00 |
  | naive | .315 | .328 | .479 | .507 | .622 | .856 | 1.33 |

  vs live (bootstrap 95% CI, seasons better): hybrid yrs 1-2 top 100 +.053 (.031 to .075, 5/5), producing +.029 (.013 to
  .043, 5/5), the only variant significant on both; hybrid + games top 100 +.056 (.020 to .094) but producing n.s. and
  over-predicts the top 12 (1.20). By future season: every new-input model beats live in years 1-2 (producing .38-.39 vs
  .36), live wins years 4-5 (.36 vs .30-.32): the direct PPG regression drifts high far out (bias +1.2-1.6 PPG in years
  3-5 vs live +0.5-0.8) because it conditions on playing 4+ games, which the chain already handles. 3-season windows incl.
  2021-2022 (newest data): hybrid yrs 1-2 .505 vs live .482, better in all 7 seasons (h8). QB gains most (.73 vs .69);
  RB / TE / WR within .01. Tier calibration about the same as live (ranks 25-48 still .81, issue 81).
- **Status:** RESEARCH ONLY, nothing live. F#102. Candidate A180 (hybrid yrs 1-2) PROPOSED; A179 stays ACTIVE until
  Kyle decides. Files: `fv_03_hybrid.R`, `fv_features.R`, out/h1-h8, `fv_charts_5_three_way.png`.
- **Possible problems / solutions / recommendations:** (1) the years 1-2 / 3-5 split was chosen after seeing h4
  (selection risk); 2021-2022 agree, but rerun as 2021+ 5-season windows complete (R118). (2) Built in the cloud on season
  stats, not dv_11's credible PPG; a live build would add the inputs inside dv_11's PPG and availability models on the PC
  (R119) and must also flow through dv_13 presets, the history and the redraft side where applicable (model parity).
  (3) Rookie / first-year players have no prior season (has_l1 = 0); their prior-year term is the intercept shift only.

### 2026-12-20: How accurate is dynasty future value? Backtest + rookie-style challenger (RESEARCH ONLY, nothing live)

- **What:** Kyle: "Can we backtest the future value of players and how accurate the predictive ability of it is?" and
  "If it doesn't do well, then I would like to create a predictive model that predicts future scoring similar to that of
  the rookie model." `Trade_Values/research/future_value_backtest/`: `fv_01_backtest.R` scores the point-in-time value
  history (every Tuesday 2016-2026, as-of data, live method) against nflverse full-PPR points; `fv_02_challenger.R`
  builds and scores the challenger. Target = hv_02 / dv_11's: rest of season + 5 seasons of (PPG - replacement)+ x games,
  discounted 15%. Complete windows: snapshot seasons 2016-2020; per-season (horizon) pieces 2016-2024 from the
  snapshots' `$lg` G1-G5 / P1-P5 (rebuilt values match the published value to 0.003 points median).
- **Result (live model):** (1) reproduces the published track record exactly (75 Tuesdays, Spearman .679 vs naive .610).
  (2) Calibrated: offseason pred/actual .96, deciles on the 45-degree line, age bands .92-1.06, each future season
  .96-1.10, expected games per bin within ~0.5 game. Exception: board ranks 25-48 score ~25% more than predicted (.80).
  (3) Ranking: week 9 beats naive every season (.69 vs .62); offseason top 100 / 150 5-season .60 / .60 vs .49 / .50.
  (4) Full-board offseason Spearman ties naive (.62 / .62) and naive "wins" each single future season (year 1 .63 vs
  .57), but this is a tie artifact: ~80% of naive values and ~83% of actual year-1 values are exactly 0. Breaking naive's
  ties with the model drops it to .56; among players who scored or had naive > 0 the model wins (year 1 .36 vs .27,
  5-season .48 vs .32); normalized Gini model .87 vs .78. Use Gini / producing players, not full-board Spearman (A178).
  (5) Pairwise: two players within 10% in value = 51% (coin flip, backs the too-close-to-call rule); 25-50% gap 60%,
  2x gap 74%, 3x+ 87%. (6) Accuracy per future season: Spearman .57 / .52 / .47 / .42 / .37 for years 1-5.
  (7) Biggest misses are injuries / collapses (Michael Thomas 2019, Gurley, Bell, Watson 2020) and late breakouts
  (Josh Allen 2019, Kelce, Davante Adams, Lamar, Henry, Ekeler, Hurts).
- **Challenger (rookie-style):** ordinal logit (MASS::polr) per position x future season (1-5): Elite / Starter / Flex /
  Bench-or-out at rookie cutoffs (QB/RB 8/16/24, WR 12/24/36, TE 6/12/18, by season points); inputs PPG and games share
  (Y, Y-1), PPG Y-2, opportunity share (targets + carries; QB attempts share), age spline, experience, log pick +
  undrafted + pick x early career; E[value_t] = sum P(tier) x past tier average (PPG - rep)+ x games; fit on outcome
  seasons through S-1 (same lag as the history). Result: ties live overall (5-season .617 vs .619; each future season
  equal), better at the top (top 50 .43 vs .38, top 100 .62 vs .59 in 5 of 5 seasons, +.037, bootstrap CI .003-.071;
  QB .71 vs .69), 50/50 blend best by a hair (.624, RMSE 50.8 vs 51.5). Worse calibration: too much value to deep
  players (ranks 101-200 pred/actual 1.25, 201+ 3.75) and years 4-5 (1.21 / 1.35); top 12 .92. Double lift: live too
  high on its own top picks, challenger too high at depth. Strongest year-1 inputs: current PPG, games share, prior-year
  PPG, pick x early career; opportunity share adds little once PPG is in.
- **Status:** RESEARCH ONLY, nothing live. F# this PR. Files: the folder above (CSVs q1-q9, c1-c8, charts fv_charts_1-4).
- **Assumptions:** A178 (how to score future value), A179 (live future value kept over the rookie-style challenger).
- **Possible problems / solutions / recommendations:** (1) only 5 complete 5-season windows (2016-2020): small sample;
  rerun each offseason as 2021+ windows complete. (2) Baseline uses this season's games share, which the live model
  partly lacks at depth; the challenger's edge at the top is probably from games share / prior-year PPG / pick
  directly in each horizon (R117). (3) The challenger runs in the cloud from nflverse release CSVs (players file for
  age / pick; players with no birth date fall back to the live value). (4) The 25-48 under-prediction (issue 81) is the
  most actionable calibration fix (R116). (5) Market comparison (DynastyProcess git history or Dynasty Daddy history,
  R21) not done: the repo is outside this session's GitHub scope.

### 2026-12-19: Prospect post images for ranks 7-24 (GRAPHICS ONLY)

- **What:** Kyle: "create the 3 pictures for each player from 7 through 24". `pp_01_top12_posts.py` now takes `N`
  (players loaded, default 12) and `FROM` (first rank drawn, default 1); `N=24 FROM=7` draws #7-24 (54 images) and
  writes `outputs/captions_top24.md` + `outputs/top24_facts.json`. The weekly default (`N=12`) keeps its file names and
  its facts output is byte-identical. The heatmap image shows the block of 12 the player sits in ("How #13-24 compare").
- **Fixes found on the way:** (1) `pd_player_grades.csv` only keeps the top of each 2027 position board, so LaNorris
  Sellers (#15) had no row and the script crashed. Fallback = the mock file's pre-draft grade and score (same scale),
  with percentile and college-only odds read off the same position's graded rows by score (score -> pctile / odds rank
  r >= .98) (A177, issue 80). (2) Driver notes now use neutral "higher than X% of past Ps" when the bar and the
  better/worse wording disagree (TE xgboost, or the model leaning against a normally-good stat), as in pp_04. This also
  changes a few top-12 notes (e.g. QB yards per attempt). (3) Heatmap footer names TE6. (4) School colors added for
  Arizona State, Boise State, LSU, South Carolina, Oregon, Virginia Tech, Texas A&M, Missouri, Louisville.
- **Status:** GRAPHICS ONLY. Images in project files `x_posts/top24_2027/2026-12-19/` (week-14 data). Stacks on F#100.

### 2026-12-10: Research PRs merged together (housekeeping, nothing live changed)

- **What:** Kyle asked to merge the open research-only PRs: F#96 (TE scoring what-if), F#89 (Sharp Football terms),
  F#85 (Sumer Sports / Fantasy Points terms), F#72 (stat hexagons top-48 batch, graphics only), F#42 (backup QB values).
- **Renumbered on merge** (their numbers had since been used on main): F#85 A151-A152 -> A171-A172, R95 -> R110;
  F#42 A87-A90 -> A173-A176, R29-R32 -> R111-R114, issues 20-21 -> 78-79. F#89 (A155, R98) and F#96 (A170, R109)
  kept their numbers. A154, R97 and issue 73 belong to F#87 (merged 12-11).
- **Not merged:** F#87 (missing 2027 prospects) edits `pd_01_pool_build.R` and `pd_2027_watchlist.csv`, which the
  weekly refresh runs, so it changes live grades; it needs Kyle's own merge. UPDATE 12-11: Kyle approved; merged.
- **Status:** CLOSED (housekeeping). Files: this file only.

### 2026-12-09: TE scoring and 2-TE lineup test for one of Kyle's leagues (RESEARCH ONLY)

- **What:** Kyle asked how moving a league from TE premium +0.5 and TE first-down bonus +1 (1 TE) to no TE premium,
  TE first-down bonus +0.5 and 2 TE would change it. Ran the live engine (`shared/engine.js`) on week-13 data for
  current, each change alone, the proposal, and 2 TE with 1 FLEX (`Trade_Values/research/te_scoring_test/`).
- **Result:** TE PPG falls ~25%; TE dynasty values -20% at every rank, WR +15%, RB +13%, QB flat. The current scoring
  already starts 23 TEs (11 in flex), so the 2nd TE slot mostly formalises that; net TE share of value 16.5% -> 12.6%
  (scoring alone 7.6%, the forced slot gives some back by dropping the TE replacement line 9.3 -> 6.9 PPG). Bowers
  #2 -> #4, McBride #11 -> #33. 2027 1.01 +11%, late 1sts -6 to -12%. Team-level run on the real league kept private:
  TE-heavy rosters lose 0.2-0.6 points of value share, TE-light gain up to 0.25; lineup ranks barely move.
- **Status:** RESEARCH ONLY, nothing live (F#96). A170, R109.
- **Follow-up (same day, Kyle):** keep the TE scoring and change the flex instead (RB/WR-only flex added to a research
  copy of the engine, `te_03` / `te_04`). 1 FLEX + 1 RB/WR flex is identical to today (the 24 flex spots already hold
  13 RB/WRs and no team starts a third TE). 1 FLEX + 2 RB/WR flex and 2 FLEX + 1 RB/WR flex add a starter: QBs -5%,
  WR / RB +6-10%, TEs flat (TE share 16.2% / 16.7% vs 16.5%). Flex rules don't reduce TE value in this league; TE
  scoring does.
- **Follow-up 2 (Kyle's goal: TEs valuable, not overpowering):** grid of premium x first-down bonus x TE slots
  (`te_06`, chart 8). Yardstick: TE n worth about WR 3n with 1 TE / 3 WR slots. Today TE6 = WR11, 23 TEs start
  (overpowered). Best single change: keep premium 0.5, TE first-down bonus 1 -> 0.5 (TE6 = WR23, TE12 = WR36, 18 TEs
  start, TE share 12.6%, TE values -20%, others flat except WR +13%). Recommendation only; league settings are Kyle's.
- **Possible problems / solutions / recommendations:** the engine has no yardage bonuses (the real league has
  100 / 200-yd bonuses), so absolute PPG is a little low for all positions; shares and ranks are the reliable read.
  Values use the R34 league anchor, so compare shares, not raw sums, across lineups. If Kyle wants this as a tool,
  a "compare two leagues" view on the Trade Values page is the natural build (R109), only on his go.

### 2026-12-09: Multi-year class picker on the prospect boards (LIVE)

- **What:** Kyle: "add selecting multiple years for the prospect pages so I can see specific years combined", then
  "Just add it immediately" (shipped outside the Saturday batch). Site `shared/years.js` turns the Class select on
  `/pre-draft/` and `/post-draft/` (After Draft and Adjusted) into a year-chip picker with quick picks (All classes,
  2027 only, Last 3 drafted, Last 5 drafted). The hidden select stays the page's control (one year = that year, several
  = "multi", none = all), so the phone Filters sheet and its Reset keep working. `?class=2024,2025,2026` links; the
  Before / After / Adjusted switch carries the classes. Page JS outside the `window.PD=` line only, so `rf_02` /
  `pd_10` swaps keep it; no R, refresh or PC change.
- **Result:** 2027 alone stays the default. Combined classes are one board sorted in the current order (Value, or
  percentile / score within position); Rank keeps its all-class number, Class rank stays within the player's own class,
  grades are not recomputed (A169). Tested with Playwright at 1280px and 390px on both pages, no console errors.
- **Status:** LIVE (S#63, F#95). A169, R108, issue 77.
- **Possible problems / solutions / recommendations:**
  - A combined board mixes 2027 projected / mock rows with drafted classes; their Value comes from different
    probability sources (see the Value tooltip). Use the Players filter (pre-draft) to drop 2027 if that matters.
  - Rank shows the all-class number, so a combined board can start at Rank 8. If Kyle prefers 1..N within the
    selection, it is a one-line change (R108).
  - Other prospect pages (`/custom-mock/`, `/rookie-rankings/`, `/sophomores-2028/`) are single-class by design and
    were not changed.

### 2026-12-06: 2028 early look page for the Prospect site (BUILT, held for the Saturday 12-12 batch)

- **What:** Kyle: "post these on the prospect site" with best / worst / average-case class scenarios and a comparison
  with past classes, counting only players drafted as juniors (seniors excluded). He agreed to four recommendations:
  1. Scenarios = simulation from past sophomores' outcomes by position x grade.
  2. Past classes get the same treatment (every sophomore of an HS class, same top N, out-of-class), with the outcome
     line = drafted juniors only.
  3. Junior = drafted 3 years out of high school.
  4. QB / RB / WR only.
  
  Files: `Sophomore_Preview/so_04_scenarios.py`, `so_05_site_page.py`, `site/`; site page `sophomores-2028/` plus nav
  and sitemap entries.
- **Result:** 2028 on paper C, 6th of 13 (QB C 7th, RB B 4th, WR B 5th). Scenarios, all three positions:
  - Worst: D, 11th, 3 tier hits drafted as juniors.
  - Average: C, 6th, 5 hits.
  - Best: A, 2nd, 8 hits.
  
  The scenario method backtest put actual results inside the 10-90% range for 75% of QB classes and 92% of RB and WR
  classes. On-paper strength vs the junior outcome: correlation .62 (RB .67, QB .42, WR .13).
- **Status:** BUILT on site branch claude/project-thread-soadrf (site PR, not merged), held for the Sat 12-12 1 AM CT
  batch per Kyle's schedule. Static page, no weekly-refresh step, no PC copy needed. A167-A168.
- **Possible problems / solutions / recommendations:**
  - QB junior hits are rare, so the QB scenarios are lumpy (worst = average = 0 points).
  - Comparison classes stop at junior class 2021 because outcomes are incomplete after that.
  - Past-class scores still include the transfer flag (8 transfers, negligible).
  - Re-run with full 2026 stats when available (R106).
- **Update 12-06 (Kyle: "grade of the players first, then the amount in each position, then total class last"):** the
  page is reordered to players, then positions, then the whole class. The scenario headline is now the number of
  players drafted as juniors with a final A/A+ pre-draft grade. Worst / average / best: QB 0 / 0 / 1 (past average
  0.7), RB 0 / 2 / 4 (1.6), WR 2 / 4 / 6 (3.1), all three 3 / 6 / 9 (5.3). 2028 sophomores graded A+ / A / B:
  QB 0 / 0 / 4, RB 2 / 1 / 3, WR 0 / 5 / 11.

### 2026-12-06: Early look at the 2028 class from college sophomores (RESEARCH ONLY, nothing live)

- **What:** Kyle "Any way we can get a glimpse at the 2028 class by rating current college sophomores?" -> "Yes".
  `Sophomore_Preview/` (R, run on Kyle's PC in a copy of the pre-draft folder, `E:\Claude\Football2_PreDraft_soph`).
  Sophomore snapshot = the live `pd_01` builder unchanged, but each player keeps only his first two college years after
  his HS class; live productivity floor for everyone; age inputs = true sophomore (3 years out at the draft). Backtest
  with the live `pd_02` recipe and folds (rolling 2016-23, LOCO 2010-23) on the same players: FULL (live), LIVE2 (live
  model fed two seasons), SOPH (re-trained on snapshots); live chosen model per position. Five-grade scale from drafted
  2010-23 LOCO sophomore scores. Board = true sophomores (HS 2025, played 2026, 2026 pro-rated to 12 games).
- **Result:** visible after two seasons: drafted 58-71%, top-tier hits 15/20 QB, 29/36 RB, 33/39 WR, 11/13 TE (20
  invisible incl. Allen, Burrow, Prescott, Kittle, Kupp, Puka). LOCO any-tier BSS / AUC FULL vs SOPH: QB .46/.95 vs
  .29/.84, RB .31/.93 vs .13/.81, WR .24/.89 vs .14/.85, TE .15/.86 vs .03/.63 (TE ties base rate = no skill). FULL
  sig. better on the broad rungs; SOPH vs LIVE2 ties except RB (LIVE2 BSS -.18, SOPH sig. better all rungs). Top-K
  share of class hits: full 79-83%, sophomore 56-71%. Sophomore A/A+ hit 2-4x C/D for QB / RB / WR. Grades: same
  32-44%, within one 75-88%, rank corr .39-.65. Transfer flag: 0-6 transfers by year 2 in 2010-23, so all 14
  transferred 2028 RBs graded A+; board re-run without it (skill unchanged). 2028 watchlist (488 graded): QB no A
  (Kamario Taylor, Marcus Stokes, Braden Atkinson, Keelon Russell B); RB Nate Sheppard A+, Caleb Hawkins A+, Bo Jackson
  A; WR A: Isaiah Mizell, Chris Lawson, Malachi Toney, Dakorien Moore, Donovan Olugbode; TE Kari Ashley A+, Jeremiah
  Scoby A (noise). Redshirt sophomores listed from the live 2027 pool (`out/so_2028_rs_soph.csv`).
- **Status:** RESEARCH ONLY, nothing live, nothing on the site. A165-A166, R106-R107, issue 76.
- **Possible problems / solutions / recommendations:** unrecruited / unlinked players get a one-season snapshot (HS
  year = first season - 1); 2026 pro-rated from ~10 games; TE noise; re-grade when 2027 stats arrive (R106); better
  recruiting link or "first two seasons with stats" rule for unrecruited players (R107). Publishing a 2028 watchlist on
  the site only if Kyle asks.

### 2026-12-06: What predicts WR breakouts? Step 6, lists scored in our dynasty value (RESEARCH ONLY, nothing live)

- **What:** Kyle "Instead of using rank, could we tie our dynasty value to it?". `WR_Breakout_Research/wb_11_value.py`,
  `VALUE.md`, plot 25. Buy = point-in-time dynasty value_100k at the last snapshot of season t (Trade_Values/history);
  sell = last snapshot of t+1; off board = 0. Rankings from the role-gate chance: chance, PPG stakes (A163), value stakes
  P x E[dv | bo], value EV (expected value change), value ROI (EV / buy); E[dv] fits on earlier seasons; scored on
  outcome seasons 2018-2025.
- **Result:** per pick (hits / avg buy / avg change / % gained / value gained per value spent): chance 18 / 14.4k / +908
  / 50% / +6%; PPG stakes 12 / 38.9k / -4,981 / 44% / -13%; value stakes 17 / 23.8k / +1,274 / 54% / +5%; value EV 12 /
  2.8k / +1,956 / 44% / +65% (positive 6 of 8 seasons); value ROI 4 / 0.9k / +278 / 34% / +22%; all WRs -3,008, -20%.
- **Status:** RESEARCH ONLY, nothing live. A164 APPROVED by Kyle 12-06 ("use breakout odds to pick cheap darts, not
  to buy starters"); A163 SUPERSEDED for buy lists. R104 now = 2027 cheap-darts list (value EV) after the draft. Issue 75.
- **Possible problems / solutions / recommendations:** our values, not market; value EV list = near-free darts; next =
  Dynasty Daddy market check (offered to Kyle 12-06, not approved yet).

### 2026-12-06: What predicts WR breakouts? Step 5, stakes ranking, pooled positions, college pedigree (RESEARCH ONLY, nothing live)

- **What:** Kyle "Now let's continue 3-5" (coordinator's ideas 3-5 after step 4). `WR_Breakout_Research/wb_10_ideas.py`,
  write-up `IDEAS_3_5.md`, plots 22-24. `wb_01`, `wb_02`, `wb_09` now take `POS=RB|TE` (own k2 25 / 7, age kink 26 / 28,
  same tag rule; WR outputs unchanged, checked) and `wb_01` adds carries / rushing share. Idea 4: one elastic net on
  WR + RB + TE with position flags and position x input terms (shrinkage = partial pooling), scored on WRs. Idea 5:
  pre-draft out-of-sample hit chance (pd_WR_oof Rolling 2016-23, LOCO 2010-15, board 2024-26) as logit + years 1-3
  interaction + known flag (84% matched). Idea 3: stakes = P(breakout) x E[PPG over WR36 line gained | breakout].
- **Result:** vs refit M1 (.715): pedigree .719 (+.004 [-.003, +.011], tie); pooled .752 (+.037 [+.020, +.052],
  Brier -0.73 [-1.53, +0.01], tie that just misses clear), 8+ games .633 vs .589; pooled + pedigree .753. Pooling helps RB
  (.742 -> .775), TE tie. Young WRs by pre-draft third: 4.9 / 6.2 / 11.7% breakout. Top 10s 2016-2025 (all hits /
  starter-level / PPG over WR36 gained): M1 chance 17 / 8 / 45; M2 gate chance 21 / 16 / 64; M2 gate stakes 14 / 14 / 77;
  pooled+ped chance 21 / 11 / 48; pooled+ped stakes 11 / 11 / 72. 2024-2026 lists in IDEAS_3_5.md.
- **Status:** RESEARCH ONLY, nothing live, nothing on the site, nothing to copy to the PC. A162-A163 APPROVED by Kyle 12-06
  ("Let's do that": role gate ranked by stakes for lists, pooled model for odds). Rank-weighted accuracy (weights 10..1,
  #1 counts most): 14.2% of the weighted top 10 are breakouts, all starter-level (base 7.4% / 4.3%); by season 0-42%,
  2024 42%, 2025 31%, 2026 33% so far; `out/wb_s5_weighted_accuracy.csv`. R105. Issue 75.
- **Possible problems / solutions / recommendations:** (1) RB / TE kinks not fitted; RB incoming share counts targets
  only. (2) LOCO pedigree for 2010-15 classes sees later classes. (3) stakes counts next season only (favours vets);
  dynasty version = career gain. (4) Recommendation: role gate by stakes for dynasty lists, pooled model for
  chances; test a pooled role gate and a career-gain stakes (R105); keep pedigree out.

### 2026-12-06: What predicts WR breakouts? Step 4, can the breakout model be better? (RESEARCH ONLY, nothing live)

- **What:** Kyle asked "Is there a way we could make it better?" and said "Yes" to testing (1) an opportunity gate,
  P(bigger role) x P(breakout | bigger role), and (2) offseason inputs known by week 1. `WR_Breakout_Research/wb_09_improve.py`,
  write-up `IMPROVE.md`, plots 20-21. New inputs: week-1 depth-chart rank / WR1 / listed (nflverse depth_charts; 2025+
  snapshot on or before Sept 4), next-season cap % / cap known (nflverse contracts), incoming share (arrivals' last-season
  targets / team targets), net open = vacated - incoming, team's round 1-3 WR picks (count, log best pick). Bigger role =
  next-season target share 15%+ and +3 points. Same A157 tag, same rolling backtest and bootstrap as steps 2-3.
- **Result:** M0 current AUC .637, M1 + offseason .718 (gain +.082 [+.047, +.116], Brier -1.65/1000 [-2.96, -0.51]:
  clearly beats), M2 role gate .702 (+.066 [+.027, +.103], Brier tie). Top-10 hits 2016-2025: 14 / 17 / 21 of 100;
  top-10% lift 1.59x / 2.12x / 2.50x. Among 8+ game WRs: M1 +.056 [+.010, +.102] (first signal to beat age + credible PPG
  there), M2 +.030 (range crosses 0). Role model AUC .695; breakout given bigger role .46 (no skill). 59% of breakouts
  had a bigger role (11.3% base). Top breakout clue = week-1 WR1; also open targets net of arrivals, team not drafting a
  round 1-3 WR. 2024-2026 top-10 hits: M0 2/4/3, M1 4/2/4, M2 4/2/4.
- **Status:** RESEARCH ONLY, nothing live, nothing on the site, nothing to copy to the PC. A161. R104. Issue 75 updated.
- **Possible problems / solutions / recommendations:** (1) contract cap % can include deals signed after week 1; a
  dated-signing filter would tighten it. (2) 29% of WR seasons are missing from week-1 depth charts (filled as rank 5).
  (3) "bigger role" cut-offs untested. (4) Recommendation: M1 for chances, M2 ordering for top-10 lists; re-run after the
  2027 draft and week-1 depth charts (R104); still no value input.

### 2026-12-05: What predicts WR breakouts and declines? Step 3, interpretation and lists (RESEARCH ONLY, nothing live)

- **What:** Kyle said "Start" after step 2. `WR_Breakout_Research/wb_08_step3.py`, write-up `STEP3.md`, plots 16-19.
  (A) backtest of breakout chance = P(plays 8+ games) x P(breakout | 8+ games), conditional models trained only on 8+ game
  WRs; (B) final fits on 2012-2024: random forest decline model (SHAP TreeExplainer, PDP + ICE top 6), conditional
  elastic net breakout model (SHAP LinearExplainer, PDP + ICE), availability logistic; (C) 2026 check (2025 signals vs
  2026 weeks 1-13) and a 2027 list from 2026 signals to date (games / targets pro-rated to 17 team games; offseason moves
  unknown, set to no change). Data build now also pulls play_by_play_2026 and keeps 2026 signal rows (step 1-2 counts
  unchanged; 2026 offseason-change fields left unknown).
- **Result:** availability alone AUC .648 (= step-2 elastic net .648); conditional baseline x availability .646, lift
  1.89x; conditional elastic net x availability .636. Among 8+ game WRs: conditional GLM +.039 [-.023, +.100],
  conditional elastic net -.012, step-2 elastic net +.034: no breakout signal beats age + credible PPG once health is
  removed. Leans (final conditional elastic net, 12 of 25 inputs kept): no round 1-2 WR drafted, fewer years in league,
  games played, vacated targets, rising second-half share, later draft pick, negative TD luck. Decline forest (mean |SHAP|):
  credible PPG, season targets, target share, draft pick, weekly volatility, red-zone share, share trend; PDP: risk
  rises from ~6 to ~9 credible PPG then flat, peaks at 25-100 targets and 14-22% share, lower for 23%+ share alphas
  (matches R45), higher for early picks, low volatility, team change. 2026 check: breakout AUC .76 (8+ games .65), top
  10% holds 4 of 10 tagged breakouts (Burden, M. Washington, P. Washington); decline AUC .67 (8+ games .56), top 10%
  2 of 16. 2027 lists: top decline chance ~24% (3x base), top breakout chance ~19% (2.7x); many 2026 rookies.
- **Status:** RESEARCH ONLY, nothing live, nothing on the site, nothing to copy to the PC. A160. R101 DONE. R103.
  Issue 75 updated.
- **Possible problems / solutions / recommendations:** (1) availability model is a logistic stand-in for the multi-state
  chain (A152); a PC run could swap the chain in. (2) 2026 is 13 weeks; re-run after week 18 and after the 2027 draft.
  (3) forest SHAP is in-sample (explains the fit; the step-2 backtest is the evidence). (4) Recommendation: no breakout
  value input; optional "decline risk" profile note (R103) only if Kyle wants it and only after it beats the veteran
  tier odds (A117) in a backtest.

### 2026-12-05: What predicts WR breakouts and declines? Step 2, six models (RESEARCH ONLY, nothing live)

- **What:** Kyle said "go" on step 2 after approving A157. `WR_Breakout_Research/wb_05_models.py` (backtest),
  `wb_06_model_charts.py` (charts 11-15), `wb_07_conditional.py` (availability check); write-up `STEP2.md`.
  Population: WR seasons 2012-2024 on a week-1 roster next season (2,459; 178 breakouts / 177 declines). Test seasons
  2015-2024 (outcomes 2016-2025; 2,059 rows, 132 / 126 events), each trained only on earlier seasons with known outcomes.
  Models: baseline logistic (credible PPG, age, age^2); GLM; elastic net (season-blocked inner CV); hierarchical Bayes
  logistic (statsmodels variational Bayes, pooled intercepts by years-in-league band and target-depth role); random
  forest; XGBoost. 26 inputs (WOPR dropped: exact combination of target and air share). AUC, Brier, top-10% lift,
  1,000 player bootstraps; "clearly beats" = AUC gain range > 0 and Brier change range < 0 (A159).
- **Result:** breakouts: elastic net is the only model that clearly beats baseline (AUC .648 vs .559, gain +.089
  [+.037, +.143], Brier -1.16 [-2.00, -0.36] per 1000, top-10% lift 2.12x = 28 of 132); GLM / Bayes .65 rank better but
  tie on Brier; RF / XGBoost tie. Within WRs who played 8+ games next season no model clearly beats baseline (best GLM
  +.055 [-.010, +.120]): most of the edge is availability (games / targets in season t; 79% of 12+ game WRs reach 8 games
  next season vs 24% of 0-4 game WRs). Declines: random forest AUC .695 vs .629 (+.067 [+.017, +.110]), Brier -0.95
  [-2.01, +0.20], holds within 8+ games (.641 vs .540, +.101 [+.050, +.156]) and two-season (+.054 [+.008, +.108]).
  Two-season breakouts: elastic net AUC .657 vs .519 (+.137 [+.058, +.224]), Brier tie. Single signals over baseline
  (breakouts): games +.104, targets +.098, target share +.042, team drafted round 1-2 WR +.032 (OR 0.77 per SD); trend and
  vacated targets lean, ranges cross zero; no single decline signal clears zero. All-seasons GLM: declines = low weekly
  volatility (OR 0.54), many targets but lower share, team change (1.39); TD luck, catch / YAC over expected, aDOT, QB and
  coach change show nothing once the others are in. Hierarchical Bayes ties the GLM (pooling adds nothing here).
- **Status:** RESEARCH ONLY, nothing live, nothing to copy to the PC. A159. R100 DONE. R102 (step 3). Issue 75 updated.
- **Possible problems / solutions / recommendations:** (1) the 8-game stick rule lets availability into breakout
  prediction; for step 3 model "breakout given 8+ games" and multiply by the multi-state chain's games chance, or label
  the list "healthy volume WRs" (recommended: the first). (2) 132 / 126 test events, wide ranges. (3) Bayes is variational
  (no Stan in the cloud); GLM and Bayes tie, so a Stan rerun is low value. (4) Best AUCs .65-.70: a lean, not a call.
  Recommendation: step 3 on the random forest decline model (availability-proof) plus the conditional breakout model.

### 2026-12-05: What predicts WR breakouts and declines? Step 1, data and definition (RESEARCH ONLY, nothing live)

- **What:** Kyle asked which metrics besides age lead to a veteran WR breakout or decline. He chose the "beat
  expectation" definition, required a "make it stick" rule for every method, put the minimum-jump and
  over-his-prior-best definitions on research retainer, and approved step 1 only (data and definition).
  `WR_Breakout_Research/` (Python; nflverse weekly stats 2008-2026, play-by-play 2011-2025, week-1 rosters, nfldata
  games): `wb_01_build.py` signals, `wb_02_labels.py` baseline and tags, `wb_03_charts.py` ten charts,
  `wb_04_examples.py` example tables. Write-up with every chart and table: `WR_Breakout_Research/STEP1.md`.
- **Baseline:** live credible PPG at the start of *t+1* (3-season games-weighted PPG, draft-capital prior, WR k2 8.99)
  + age (kink at 27), games-weighted, fitted leave-one-season-out: PPG(t+1) = -0.79 + 1.056 cppg - 0.35 (age-27)
  - 0.07 max(age-27, 0); calibrated across deciles. Each outcome year's average miss (-1.11 in 2023 to +0.82 in 2020)
  is added back (league environment); SD level-scaled 2.63 + 0.081 x expected (3.0 PPG at 5, 3.8 at 15).
- **Result (2,906 WR seasons, outcomes 2013-2025):** z >= 1 alone tags 290 breakouts / 476 declines; + 8 games
  262 / 246; + both halves 0.5 SD 221 / 227; + real move of 2+ PPG on his own last season (PROPOSED, R2G) 179 / 179
  (about 14 a year each, 11.3% of 8+ game seasons each way); + still above the old expectation in *t+2* (R3G) 99 / 143;
  WR48 relevance floor 130 / 56. Sensitivity: halves bar 0-0.75 SD gives 201-152 breakouts; main bar 0.75-1.25 SD
  207-137; min games 6-10 186-171. The 2+ PPG move removes "already broke out and held" and "aged slower than the
  curve" cases and enforces "no one-spot tier move" (median rank jump 36). Retainer definitions: minimum jump 257 (135
  shared, mostly bounce-backs the baseline expected), over prior best 79 (61 shared). Breakout rate 6-8% of WR seasons
  through years 5-6, 4% years 7-9, 3% year 10+. Signals (94-100% coverage): target / air share, WOPR, red-zone share,
  end-zone targets, aDOT, YPT, catch rate and YAC over expected, TDs over expected, vacated targets, leader left,
  week-1 QB change, head coach change, team change, round 1-2 WR drafted, second-half target-share trend, weekly
  volatility. Raw leads (not yet controlled): opportunity (leader left 18% vs 12%, fewer early WRs drafted 16% vs
  25-30%), disruption for declines (team change 37% vs 22%, coach change 47% vs 34%), negative TD luck and rising
  second-half share before breakouts. Usage shares correlate 0.6-0.9 with credible PPG (A99 double-count risk).
- **Status:** RESEARCH ONLY, nothing live, nothing to copy to the PC. A157 APPROVED by Kyle 12-05 (definition for steps 2-3), A158 PROPOSED with it. R100-R101. Issue 75.
- **Possible problems / solutions / recommendations:** (1) no routes / YPRR / alignment (no permitted source); air
  yards share stands in; play-caller = head coach only (no OC data in nflverse). (2) Week-1 rosters define departures
  (camp cuts count as gone, season-long IR counts as staying); QB change = last season's most-started QB vs week-1
  starter. (3) The leave-one-season-out baseline uses later seasons for four numbers; it only defines the label, so
  step 2 must still backtest season by season with no future data in the predictors. (4) Declines with the WR48 floor
  are too few (56) to model on their own; use R2G for models and report the floor as a subset. Next: R100 (step 2).

### 2026-12-05: Does league scoring change the prospect models? (RESEARCH ONLY, nothing live)

- **What:** Kyle asked whether separate prospect models for full vs half PPR and 4 vs 6-pt passing TDs would change
  anything. `Scoring_Format_Research/`: rebuilt every season's position ranks 2010-2025 from nflverse `stats_player`
  under six setups (full PPR 4-pt = live, half PPR, standard, full PPR 6-pt, Lampoons half + 6-pt, Dynasty Confederates
  half + 6-pt + TE +0.5 + first downs RB .25 / WR .5 / TE 1), re-derived every prospect's best-finish tier (years 1-3),
  then trained the model recipe on each setup's own tiers ("refit") vs the live full-PPR tiers ("keep"), both scored
  against the setup's tiers: pre-draft pool and drafted post-draft tables, strict rolling 2016-23 and LOCO 2010-23,
  Brier skill, AUC, Spearman with the setup's 3-year points, A+ / A hit rates, grade-letter agreement, paired bootstrap.
  Also scored the 2027 pre-draft pool under each setup. Charts and every output in the folder README.
- **Result:** the rebuilt full-PPR tiers match live for 100% of players. Tier changes among 1,108 drafted players:
  half PPR 30 (2.7%; QB 0, RB 11, WR 16, TE 3), 6-pt TD 5 (0.5%; QB 4), Lampoons 35 (3.2%), Confederates 23 (2.1%;
  TE 0, the premium + first downs restore full-PPR TE order), standard 67 (6%); every move is one tier, only near a cut
  line (season ranks correlate .987-.997). Refit vs keep: Brier 94 ties / 5 refit better (rolling only: post WR and all
  half PPR / Lampoons -2.8% / -1.3%, pre WR standard) / 1 worse; none better in LOCO, so none passes A127. Spearman
  77 ties, 13 better, 10 worse, all within 0.03. Same players graded under a refit: 2-6% of letters change, one step,
  mostly B/C/D; A+ kept 61-64 of 64 post-draft. 2027 board: half PPR / 6-pt models keep 22-24 of each top 24, 0-4
  top-24 grade changes (TE 4, QB 2), biggest move QB 12 spots.
- **Status:** RESEARCH ONLY, nothing live, nothing to copy to the PC. A156 (keep one full-PPR prospect model set; A3
  confirmed). R99. Issue 74 (stand-in models).
- **Possible problems / solutions / recommendations:** (1) per-rung elastic net stand-in, not the live WR GLM / TE
  ensemble / ordinalNet ladder (cloud container), same recipe for keep and refit so the comparison is fair; a PC
  rerun with the live recipes would only matter if Kyle wants scoring-specific boards. (2) QB / TE top tiers are thin
  (21 / 14 drafted hits), so rolling-only wins are noise-sized. (3) Scoring is best handled where it already is: Value
  column, rookie pick prices and trade values rescore points for the chosen league. Low-priority idea R99: flag
  scoring-sensitive prospects (catch-first RBs, rushing QBs) in a league note rather than separate models.

### 2026-12-05: Sharp Football as an advanced-metrics source (TERMS CHECK, REJECTED, nothing pulled)

- **What:** Kyle asked whether Sharp Football Stats (sharpfootballstats.com, part of sharpfootballanalysis.com, Warren
  Sharp) would work for advanced metrics: mainly college predictors (routes, yards per route run, target share) for the
  pre-draft models, NFL metrics second. Research only: public pages and Terms of Service read, nothing scraped or pulled.
- **Coverage found:** the Stats hub (`/stats-nfl/`) is NFL only and team level: pass rate over expected, pace, EPA /
  success-rate box scores, red zone, personnel, coverage schemes, offensive and defensive line, tendencies, strength of
  schedule, mostly the current season. No player receiving tables, routes, YPRR or target share were found, and no
  export or API. College football appears only as betting picks, props, DFS previews and draft articles; there is no
  college stats product. Sharp Football Stats is described as "visualized play-by-play data"; no data provider is
  credited on the stats pages.
- **Terms (Terms of Service, Sharp Football Holdings / Sharp Football Analysis LLC, undated, page stamp 2024-08-23):**
  personal, non-commercial use only; no derivative works, distributing, modifying, public display or storing; printing
  or downloading "a reasonable number of pages" for personal use only; any automatic device or process to access the
  site is banned, and manual monitoring or copying needs prior written consent; no AI / ML clause; other uses: contact
  support@sharpfootballanalysis.com.
- **Result:** REJECTED for all three uses (A155). Model training: no college data to train on, and copying even NFL
  tables into a dataset needs written consent. Public CC BY site: no (non-commercial, no derivative works or display).
  Private use: reading it yourself is fine, building a dataset from it is not without consent. The NFL team metrics it
  shows (PROE, EPA, personnel) can be computed from nflverse play-by-play, which we already use under CC BY.
- **Files:** this file only (sections 3, 5, 6, 7, 9).

### 2026-12-05: Guide section "The post-draft model" (DOCUMENTATION ONLY, S#60 + F#88 awaiting Kyle)

- **What:** Kyle asked for a "The post-draft model" entry in the guide's Rookie grades list that explains the post-draft
  model the way "The pre-draft model" explains the pre-draft one. New `guide/#postmodel` section (between Pre-draft
  grades and Post-draft grades): what it predicts, final model in plain words, key drivers, landing spot, 2027 mock
  players. The old one-paragraph "Final model" text in `#post` now links up to it; section numbers shift (post grades 4,
  redraft 5, dynasty 6); research hub lists the new section.
- **Result:** no model, value or data change. Every number is quoted from existing sources: PostDraft_Model/PREDICTORS.md
  (training n, inputs kept, log(pick) 38-64% of mean |SHAP|, RB P(any tier) by pick), PostDraft_Model/README.md (2027
  mock check Spearman .92-.98), the draft-capital buckets / GAM entries (A134, A144) and the causal landing-spot entry
  (A147: +0.74 rookie pts / team game, QB zero). Checked at 375 px: no horizontal scroll, no console errors.
- **Status:** DOCUMENTATION ONLY; S#60 and F#88 open, held for Kyle's ship-now / Saturday call. Files: site `guide/index.html`,
  `research/index.html`.
- **Assumptions:** none added or changed. **Recommendations:** none new. **Possible problems:** the guide quotes
  PREDICTORS.md numbers, so a post-draft refit (pd_08 rerun) should recheck them (add to the doc-drift list if they move).

### 2026-12-05: Missing 2027 prospects: Dehnicke eligibility bug fixed, Mosley watchlisted (LIVE on the PC, site at the Tue 12-08 refresh)

- **Ask (Kyle 12-05):** are RB J'Koby Williams, RB Dylan Riley, WR Emmett Mosley, WR Joseph Williams, TE Luke Dehnicke in
  the 2027 pre-draft model? Check why not.
- **Result:** J'Koby Williams (RB #5), Dylan Riley (RB #2) and Joseph Williams (WR #4) were already on the board.
  - **Emmett Mosley V (WR, Texas; Stanford 2024):** in the pool all along but ranked WR #35 on the current run (WR #47 in the older pd_WR_board.csv), below the top-32
    cut (pd_06 NTOP_2027) and not on the watchlist. Added to `pd_2027_watchlist.csv`. Grade **C** (score .183, pctile .55,
    WR #35 of the board), Proj. PPG 10.3, P(declare) refit .27.
  - **Luke Dehnicke (TE, Northwestern; D2 Minnesota Duluth 2024 redshirt / 2025 61-1,119-14):** BUG. cfbd has no D2 box
    scores and no recruiting record for him, so pd_01's hs_est (first cfbd season minus one year) put his high-school
    class at 2025: 2 years out, dropped by the 3-year eligibility filter. Roster (nusports.com) says RS sophomore, HS 2024.
    New `PreDraft_Model/pd_hs_year_overrides.csv` (name, team, hs_year, source) fills hs_est for unrecruited players only
    (recruit_missing stays 1); pd_01 prints how many matched. Also watchlisted. Grade **B** (score .293, pctile .71, TE
    #11), Proj. PPG 6.3, P(declare) refit .30. Graded on 2026 Northwestern only (28-496-2, dominator .15); the D2 season is
    invisible to the model and he is not flagged as a transfer.
- **Side effect:** Dehnicke takes a top-15 TE slot, so TE Benjamin Brahmer (Penn State, C, .206, was TE #16) drops off
  the board (counts QB 15 / RB 24 / TE 17 / WR 37). No other 2027 grade or score changed (91 players checked).
- **Runs (PC, E:\Claude\Football2_PreDraft):** backup in `_backup_2026-12-05`; pd_01 (default + PD_NO_SCALE=1), pd_06,
  pd_12, pd_14 rerun; pd_02 not rerun (training classes unchanged). Not yet rerun: pd_11 drafted calibration, pd_03
  SHAP prospects, mock / mixed (Football2_PostDraft pd_09 x3, pd_11, pd_12, pd_13, pd_16, pd_10), dv_13, rf_02. The Tue
  12-08 refresh reruns all of them (still inside PREDRAFT_UNTIL 12-16), so the site picks both players up then.
- **Status:** LIVE on the PC (F#87, repo merge 12-11 on Kyle's OK); site at the 12-08 refresh. Assumptions: A154 (new). Issues: 73. Recs: R97.

### 2026-12-05: Value History rebuilt on the multi-state chain (Kyle "Rebuild history on the Tuesday update")

- **What:** Kyle approved publishing the chain values (site data pushed from the PC 12-05) and rebuilding Value History
  on the chain so it has no method break (issue 72). `history/hv_common.R` now copies `ms_chain.R` with the other live
  scripts (exact-once edit: dv_11 sources it from the generated folder). The PC reran `run_backfill.sh` (every 2016-2026
  snapshot, as-of data, empty EWMA state); the rebuilt snapshots, state, values CSVs and track record replace the folder
  and `METHOD` changes to `ewma0.7_top10anchor_mschain rebuilt 2026-12-05`, so refresh step H swaps the PC's local
  history once on Tue 12-08 and the site's /value-history/ switches then (not before).
- **Result (PC rebuild 12-05, 15 min, 187 snapshots, no errors):** 2026 week-12 dynasty top 15 matches the live board
  player for player (values within 0.7%). Redraft track record exactly unchanged; EWMA state files byte-identical. Dynasty,
  old -> new, complete seasons 2016-20 (75 snapshots): Spearman ALL .677 -> .679 (QB .654 -> .641, RB .631 -> .632, TE
  .549 -> .559, WR .679 -> .678); top hit .433 -> .432; pred/actual .929 -> .932 (QB .986 -> .999, TE .916 -> .867).
  Seasons in progress (80): Spearman .680 -> .679. So history accuracy is unchanged, as in the backtest.
- **Status:** LIVE from the Tue 12-08 refresh. Issue 72 CLOSED on that run. A110 (history on the live method) holds.
- **Problems / fixes:** if the swap or the week-13 snapshot fails, step H keeps last week's site history (no broken page);
  rerun step H by hand. Old-method snapshots stay in git history (this PR's parent) for rollback.

### 2026-12-05: Multi-state survival chain LIVE: dynasty values + career odds by season (S#59, F# this PR)

- **What:** Kyle "Run it now" (Saturday batch run early). `Trade_Values/ms_chain.R` (new) is sourced by
  `dv_11_dynasty_v4.R` (switch `MS_CHAIN`, default TRUE) and replaces project()'s still-playing S(t) and availability
  G(t) with the career-state chain (Start / Bench / PartI / PartR / Out1 / Out2 / Ret; A152, A153 incl. the role rule and
  RB team-relative split-backfield rule). Credible PPG, PPG aging, stop-loss and the rest of 2026 are unchanged. The
  site's dynasty values (browser engine) read the per-season expected games and "still playing in 2030" from tv.js, so
  they follow automatically. `dv_13` exports the default-scoring career odds (Starter / Bench / Part season / Out per
  season 2027-2031, state-major) as `presets$career`; `dv_12` writes `trade-values/data/career.js` (window.TVCO). Site:
  player profiles show a "Career odds by season" table in the actuarial breakdown; guide #survival-aging rewritten.
- **Check:** cloud run of the new dv_11 reproduces the ms_04 role_rb_int backtest exactly (Spearman .701, pred/actual .991).
  Site tested at 390px. PC run: dv_13 (all presets) -> dv_12 -> dv_12b -> dv_15 -> grade pages -> gates -> site push (manual,
  no archive / history step).
- **PC run result (12-05 ~2:30 Z):** all 7 gates PASS (top-50 turnover: 1 dynasty, 0 redraft; R page math 1.1e-13;
  browser max diff 5.1 players / 44 picks). dv_13 20 scoring runs in 10.8 min, chain ON in every run. Default backtest
  Spearman .701 (QB .644, RB .668, TE .555, WR .713), pred/actual .991; lineup settings .614-.736 dynasty (naive
  .551-.674), pred/actual .95-1.02. The new dv_13 had one extra ")" in the career block (the PC session fixed it; repo
  fix 59d2abf). Movers (top 150 before, 100k scale): median +1.6% (QB +1.6, RB +1.5, TE -3.1, WR +3.9), top-100 rank
  Spearman .992. Risers: Mendoza +29.6% (S 2030 .57 -> .88), Richardson +23.1%, Darnold +13.8%, Dart +10.6%, Caleb
  Williams +8.8%, Jeremiyah Love +8.7%, young WRs +9-14%. Fallers: Daniel Jones -37.5%, Davante Adams -32.0%, Willis
  -23.7%, Cousins -16.1%, Brissett -15.7%, Stafford -12.0%, Geno -11.6%, Kelce -9.4%. Backups of the old boards on the PC:
  `*_pre_chain.*` in Football2_Dynasty.
- **Status:** LIVE 2026-12-05. A152, A153 ACTIVE; A35 SUPERSEDED; A146 SUPERSEDED.
- **Possible problems / solutions / recommendations:** (1) Value History (R32) snapshots before 12-05 use the old S(t);
  Tuesday snapshots from 12-08 use the chain, so the history has a method break (issue 72); rebuild history on the chain
  with a METHOD bump if Kyle wants a clean line. (2) dv_13 runtime rises (chain fits per backtest year and lineup test);
  watch the Tuesday log time. (3) Old receivers and backup QBs fall most; compare to Market Check after the refresh. (4)
  Recheck hurt stars (R96) after 2-3 refreshes. (5) To roll back: set `MS_CHAIN <- FALSE` at the top of dv_11 on the PC.

### 2026-12-05: Injured-star fix for the multi-state chain (R96; goes into the Saturday 12-05 build)

- **What:** Kyle asked how to stop hurt starters inheriting part-timers' exit odds, and proposed using PPG and snap
  counts this season and before to tell starters from backups. `MultiState_Research/ms_04_part_split.R` tests four fixes
  in the same backtest: injury-report split (3+ weeks Out/Doubtful or Reserve/PUP), a Part-only credible-PPG slope,
  both, Kyle's role split (snap share >= 60% when active, depth #1 when snaps are missing, QBs started half their games,
  or PPG at/above the line, or Starter the season before), and role + slope.
- **Result:** all tie live on ranking (.701). Error vs the unfixed chain: injury -0.17 (sig.), slope -0.07, injury +
  slope -0.22 (sig.), role -0.18, role + slope -0.26 (lowest; 69.88 vs live 69.85). Role rule separates part seasons
  best (starter next year 14.7% vs 1.2%; out 32% vs 48%; injury rule 8.5% vs 1.4%). 2026: Achane 6,276 -> 7,614 (live
  7,447), Hurts 16,786 -> 19,381, Lamar 17,079 -> 19,772; Adams stays ~-30%. Top-150 median vs live +2.1%.
- **Split backfields (Kyle 12-05):** RB lead/co-lead = snap share >= 40% or led the team's RBs in snaps in most games
  played; tags 101 vs 58 RB part seasons as lead backs (17% vs 26% starter next year), part-timers unchanged; backtest
  69.89 (ties). Chosen so 50/50 committee backs aren't called part-timers; Achane 7,147 (live 7,447).
- **Status:** CHOSEN for the Saturday build: role + slope with RB team-relative rule (A153). Chart `ms_plot_injured_fix.png`. Only 15 backtest players were hurt starters at week 9, so
  the group-level check is thin; watch hurt stars after the first refresh. Snap share is a state label only, never in credible PPG.
- **Files:** `ms_04_part_split.R`, `out/ms4_*.csv`, `out/ms_04_log.txt`; README section "Fixing the injured-star weak spot".

### 2026-12-05: Kyle decides one survival model: the multi-state chain for values and career odds (APPROVED, Saturday 12-05 batch)

- **What:** Kyle asked whether using the chain for profile career odds while values keep S(t) is actuarially sound
  ("two different survival models") and chose one model. The health chain (Starter+Bench / Part / Out1 / Out2 / Retired)
  will supply the still-playing odds and expected games in dynasty values (2027-2031) and the profile career odds /
  survival badge. Credible PPG, PPG aging, stop-loss and the rest of 2026 stay as they are.
- **Checked before building:** added variant ms_s (chain still playing x live availability) to the backtest: Spearman .701,
  RMSE +0.24 (n.s.), pred/actual 1.02. Health chain ms_h: .701, RMSE +0.29 (+0.4%, sig. but tiny), .99. Chosen: ms_h,
  because one model then gives both the career states shown on profiles and the games in the value.
- **Value preview (reference league, top 150):** median -1.9%; under 24 +1.5%, 24-27 -2.0%, 27-30 -4.2%, 30+ -7.2%; top
  100 Spearman .993 vs live, 18 move 5+ spots. Risers: young starting QBs (Caleb Williams +6.6%, Lawrence +5.1%,
  Daniels +5.1%), Jeanty +4.7%. Fallers: backup / old QBs (Daniel Jones -39%, Willis -29%, Cousins -23%, Brissett -22%,
  Geno -20%), Davante Adams -35%, Achane -16% (hurt this season). `MultiState_Research/out/ms_2026_value_preview_top150.csv`.
- **Status:** APPROVED, to build in the Saturday 12-05 batch (dv_11 / dv_13 presets, profile chart, badge; PC copies
  before the Tue 12-08 refresh). A152 (supersedes A146), A35 SUPERSEDED on build, R90 approved and widened, R96, issue 69.
- **Possible problems / solutions / recommendations:** (1) Part state mixes injured starters with part-timers, so a
  hurt star gets part-timer exit odds (Achane); fix = split Part by injury-report / IR status (R96). (2) Values drop
  for old QBs and veteran WRs more than the market may; check against Market Check after the first refresh. (3) The
  league presets (dv_13) refit per scoring setting, so the chain must be fit inside that loop or once (state cut uses
  the reference lines); decide in the build. (4) Model parity: picks and rookies use the tier method, not dv_11, so no
  change there.

### 2026-12-04: Multi-state career model vs live survival and aging (RESEARCH ONLY, nothing live)

- **What:** Kyle's learning item 5 (survival and multi-state models). `MultiState_Research/`: each player-season gets a
  state (Starter = half the team's games and PPG at or above the season's QB24/RB24/WR36/TE12 line; Bench; Part season
  = 1 game to under half; Out 1 yr; Out 2 yrs; Retired after three out, absorbing), 13,458 player-seasons 2009-2025.
  One-season transitions fit as multinomial logits per position (current state + credible PPG + age spline + years +
  log(pick) + availability; out states pooled over positions), chained forward as a Markov chain. Three variants run
  through the live dv_11 backtest (week-9 snapshots 2016-2020, fit on seasons <= Y-2, 5-season discounted points over
  replacement; live reproduced exactly first from staged E:\Claude caches): health chain (replaces S(t) x availability,
  live PPG aging kept), production chain (P(starter) x bell-curve excess of a starter), textbook chain (state + age only).
- **Result:** health chain ties live on value (Spearman .701 vs .699, diff +.001, CI -.001 to +.004; RMSE +0.4%, sig.
  but tiny; pred/actual .99 both). Production chain .696 (n.s.; QB 1.27 / TE 0.72 level off), textbook .622 (sig. worse):
  the player's own level carries the information. The chain is much better calibrated on still playing (1-5 seasons:
  actual 82/69/56/45/36%, live 78/62/50/39/31%, chain 82/67/55/44/35%; Brier better at every horizon, all sig.) and a
  little better on games (sig. at 2-4 seasons). Why values don't move: live availability already makes total games right,
  and comebacks after a 0-game season (12-26% return, 1-3% as starters) were 1.0% of backtest value. Old-QB survival not
  fixed (R8). 2026 top-100 order with the health chain: Spearman .993 vs live.
- **Status:** RESEARCH ONLY, nothing live, nothing to copy to the PC. A146 (keep live survival engine for values), R90
  (optional career-odds display), issue 69 (snapshot start state, mean-field shortcut).
- **Possible problems / solutions / recommendations:** (1) the week-9 start state is approximated (under half the team's
  games so far = Part); a mid-season state model would be cleaner. (2) Covariates follow the live mean PPG path instead
  of path-by-path simulation; a simulation version could matter for the production chain but not the health chain. (3)
  If Kyle wants "career odds" on profiles (chance he is a starter / still playing in 2029), the health chain is the
  honest number to show (R90); values stay on the live engine.
### 2026-12-05: Rest-of-2026 PPG likely range (80%) on player profiles (LIVE, R93, Saturday batch run early)

- **What:** Kyle approved R93 on 12-04 ("add them on the site", Saturday batch; run early 12-05 02:04Z). New site file
  `shared/vet-range.js`: per position [q, r, P0] from the 2016-2025 maximum-likelihood fit with level-scaled noise
  (`kf_site_params.json`). The Kalman variance depends only on games and weeks, not on points, so the browser rebuilds it
  from weeks played (TV.asof), his 2026 games and history level (cred.js), plus drift and game noise over his expected
  games left (rest-of-2026 dynasty part). Centre = his credible PPG in your league (the number the site already shows);
  width scaled by league / reference credible PPG. Profile badge "Rest of 2026 likely a-b PPG in the games he plays";
  guide `#ros-range`. Players with < 0.5 expected games left get no range.
- **Check (`kf_05_site_formula.py`, `kf_site_formula_check.csv`):** the exact site formula centred on live-now credible
  PPG (EWMA), 2018-2025 out of sample: veterans 82.1% inside (QB 80, RB 84, WR 81, TE 83%), top-24 veterans 80.0%
  (misses mostly low, 12.6%), rookies 80.0%; median half-width 4.3 PPG, top 24 about 5.7.
- **Status:** LIVE (site PR this batch, F#84). No R or PC change: nothing to copy; static table like ppg-range.js.
  A151. R93 DONE.
- **Possible problems / solutions / recommendations:** (1) the static parameters don't refit; rerun `kf_01`/`kf_05` each
  offseason (R95). (2) Game order is assumed (missed weeks first); exact order changes width by a few tenths at most.
  (3) Other scorings use a linear unit scaling, untested out of sample (tests were full PPR). (4) The range uses
  expected games left; a player ruled out for the season shows none.

### 2026-12-04: Kalman filter (week-by-week credibility) for credible PPG (RESEARCH ONLY, nothing live)

- **What:** Kyle's learning item 6: state-space models / Kalman filters ("dynamic Bühlmann"). `Trade_Values/research/
  kalman_credibility/` (Python, same panel and scoring as the value stability study F#43, from the pre-R32 point-in-time
  history so the history part backs out exactly). Local-level model per player-season: true talent drifts by q each
  week, weekly points = talent + noise r, season-start prior = live history PPG with variance P0. Variants (rolling
  origin, fit on earlier seasons only): no drift with q/r/P0 by maximum likelihood; drift by MLE with constant or
  level-scaled noise; drift ratio q/r tuned to rest-of-season PPG keeping the live prior weight; a career filter that
  carries the state across seasons (replaces the 3-season history). Each with and without the live EWMA 0.7, all on the
  top-10 anchor. Scored on rest-of-season PPG 2018-2025, next-season PPG 2018-2024 (dynasty surrogate), redraft /
  dynasty Spearman, top-24 week-to-week drops, 500-rep bootstrap by player-season, and 80% range coverage. Plain-English
  method explainer and 6 charts in the README.
- **Result:** (1) the live blend Z = n/(n + k1) IS the Kalman filter with q = 0 and P0 = r/k1 (matches live to 0.003
  PPG). (2) Drift tuned to rest of season ties the old live method overall (ROS RMSE 3.461 vs 3.462; vs live now 3.472
  incl. EWMA), helps weeks 13-18 (4.079 vs 4.097), costs next season a little (3.503 vs 3.497, n.s.) and is jumpier
  (top-24 dynasty 10%+ drops 19.8% with EWMA vs live now 16.8%). (3) MLE fits put the history at 2.2-4.5 games (live
  k1 3.8-5.9) and drift 0.45-0.8 PPG/week; next-season MSE +0.16 to +0.27 vs live (every 95% interval above 0), dynasty
  Spearman 0.645-0.648 vs 0.654: the one-week-ahead fit is the wrong target (same lesson as textbook B-S k, F#43).
  (4) Career filter: best redraft Spearman (0.650) but worse PPG errors and dynasty ranks. (5) Ranges: level-scaled
  noise Kalman 80% ROS ranges cover 82% (top 50 80.5%, median half-width 4.3 PPG); same-noise ranges miss the top 50
  (71%). Detail (`kf_04_range_detail.py`, `kf_range_detail.csv`): veterans 82.6% (QB 82, RB 84, WR 81, TE 84;
  every week band 82-83%; top 24 79% with misses mostly below, 14.5% vs 6.5%; ranks 101-200 77%), rookies 80% with misses
  mostly above (15% vs 4%); every season 2018-2025 80-85%. Kyle 12-04 approved R93 for the Saturday 12-05 batch.
- **Status:** RESEARCH ONLY, nothing live, nothing to copy to the PC. A149 (credible PPG stays the no-drift blend with
  k fit to the forecast horizon), A150 (research weekly points from snapshot differences, pre-R32 history). R93-R94.
  Issue 71.
- **Possible problems / solutions / recommendations:** (1) dynasty values use the F#43 surrogate, not a dv_11 rerun;
  a full rerun only if a drift variant is ever proposed. (2) Normal noise ignores the skew of weekly points;
  level-scaled noise is the partial fix. (3) Drift runs per calendar week (byes, missed games); a per-game clock is
  untried (R94). Next: R93 only if Kyle wants a veteran rest-of-season PPG range; otherwise no build.

### 2026-12-04: Sumer Sports as a college data source (TERMS CHECK, REJECTED, nothing pulled)

- **What:** Kyle asked whether SumerSports.com could supply extra college predictors (yards per route run, grades) for a
  PRIVATE pre-draft model kept off the public site and repos. Research only: pages and Terms read, no data viewed in
  bulk, scraped or pulled.
- **Coverage found:** public stat tables (routes, YPRR, EPA, target share) are NFL only (percentile benchmarks
  2022-25); SumerPass ($10/week, $20/month, $100/year) unlocks more NFL splits, no college. College: free 2025 and 2026
  Draft Guides only (~150 prospects, scouting text and badges), whose stats are credited "courtesy of Pro Football
  Focus" (so PFF data relayed). The SumerNCAA player database (~16k FBS players, grades, WAA value) is a team product
  (demo limited to NCAA staff and accredited media, no public price). No CSV export anywhere. Nothing near the 2014+
  history the models train on.
- **Terms (Platform Terms of Service, effective 2026-04-24):** prohibited uses include bots / scraping (item 9),
  copying or making derivative works of Content (item 8), commercial use (item 4) and, item 20, developing or training
  any AI, machine learning or LLM model with the platform or its outputs. That last clause rules out even a private
  local model; PFF at least has a narrow local-model carve-out (PFF terms 1.6, but bans manual transcription 1.5(h)).
- **Result:** REJECTED as a data source, public or private (A171). "A permitted route source" for YPRR (section 5)
  stays open; R110 records the only remaining path.
- **Follow-up, Fantasy Points (fantasypoints.com), same day:** the Data Suite ($200/year) has routes, coverage and EPA
  with export, but is NFL only; the College Football package ($150/year) is CFB fantasy projections, DFS and simple
  fantasy reports, with no charted college routes or YPRR found. Data Suite terms (undated): personal non-commercial
  use, one downloaded copy allowed, scraping / data mining banned (8a), no use "for personal gain" (7), attribution
  required; no AI / ML clause. Not a college source (A172). Its NFL export is the friendliest terms seen so far if a
  private veteran model ever wants charted NFL data.
- **Files:** this file only (sections 3, 5, 6, 7, 9).

### 2026-12-04: Causal inference: does landing spot CAUSE rookie breakouts? (RESEARCH ONLY, nothing live)

- **What:** Kyle's learning item 7 (after calibration F#77, hierarchical Bayes F#78, conformal F#79, GAMs F#81,
  multi-state F#82): causal inference. `Causal_Landing_Spot/` (Python): (1) propensity scores (logistic P(treated |
  position, pre-draft college percentile, log pick, age, draft year, other landing measure); 1:1 caliper matching,
  stabilized IPW, AIPW doubly robust; balance / overlap checks, 300-rep bootstrap, E-values, placebo treatment) for
  three draft-time landing measures: open depth chart (vacated share of last year's position opportunity above the
  position median), good prior-year offense, good prior-year QB (WR/TE), on rookie snap share, rookie opportunity share,
  rookie PPR points per team game, years 1-3 PPG and ever hitting a tier (1,351 drafted QB/RB/WR/TE 2010-2025);
  (2) regression discontinuity at the six round cutoffs for all 4,093 drafted players 2010-2025 (snaps, year-2 snaps,
  seasons as starter; continuity, bandwidth and mid-round placebo checks); (3) difference-in-differences for young
  players in years 2-4 whose team lost >= 40% of position opportunity vs <= 15%, with a pre-trend test. Plain-English
  method explainers and 10 charts in the README.
- **Result:** open depth chart = real but modest cause, mostly year 1: AIPW +0.049 snap share (crowded 0.20), +0.025
  opportunity share, +0.74 rookie pts/team game (crowded 2.66), +0.47 PPG years 1-3, tier hit +2.1 pts (n.s.). Naive gaps
  were 2-5x larger; leaving out log(pick) roughly doubles every estimate, so most of the raw "landing spot" effect is
  teams with open jobs spending higher picks. By position: RB / WR / TE all positive in year 1 (+0.7 to +1.1 pts), WR and
  TE still +0.6-0.7 PPG over years 1-3; QB zero (naive +4.0 -> -0.03). Good offense: -0.03 snap share (reliable), points
  nothing reliable (tier hit +3.6 pts borderline). Good QB: nothing. Placebo (another position's vacancy): zero. RDD: no
  jump at round cutoffs (rookie snaps +0.006 p .74, year-2 +0.007, starts -0.03), placebo zero; single cutoffs noisy with
  mixed signs, so the round label is not a cause (no sunk-cost effect). DiD: +0.026 share (p .045) but pre-trend +0.049
  (p .01): treated players were already rising, teams let veterans go because the young player was ready; PPG nothing.
- **Status:** RESEARCH ONLY, nothing live, nothing to copy to the PC. A147 (vacated share stays as is in the post-draft
  model; no team offense / QB quality; no round-label term), A148 (research vacated share is measured from the season
  roster, an approximation). R91-R92. Issue 70.
- **Possible problems / solutions / recommendations:** (1) vacated share uses the season roster, so a veteran cut because
  the rookie beat him counts as vacated (pushes the estimate up); fix = draft-day rosters (R92). (2) Scouts know more
  than the college score + pick; open jobs may go to privately liked rookies, so part of the year-1 effect could still be
  talent. (3) Many tests; single borderline cells are leads only. Next: R91 re-tests WR vacated share in the post-draft
  model with the draft-day measure; otherwise no build.

### 2026-12-04: GAMs: smooth curves instead of straight lines (RESEARCH ONLY, nothing live)

- **What:** Kyle's learning item 4 (after calibration F#77, hierarchical Bayes F#78, conformal F#79): generalized
  additive models, where each input gets a smooth fitted curve (penalized spline, wiggle chosen by REML) instead of a
  straight line, log or squared term. `GAM_Research/` (R mgcv): per position, every continuous input curved vs the
  identical model with straight lines (same engine and penalties), as 3 yes/no models and as one ordinal model; curves
  only on age at draft / log pick / production share / recruit rating; and all four positions pooled with curves vs
  straight lines. Same players, inputs, in-fold prep and folds as PR #75 / #78 (rolling 2016-23, LOCO 2010-23), scored
  against live, PR #75 pooled enet and PR #78 Bayes. Plain-language explainer, one-input teaching charts, fitted curves
  and edf ("how bendy") charts in the README.
- **Result:** curves never help. Each GAM vs its straight-line twin (all positions, Brier): pre-draft curves everywhere
  +4.3% / +1.3% (3 yes/no, rolling / LOCO, sig.), ordinal +2.8% / +1.8% (sig.), key curves only +0.9% / +0.5% (ties),
  pooled +1.6% (tie) / +1.3% (sig.); post-draft +24% / +3.3%, +9.0% / +4.1%, key +5.4% / +4.3% (all sig.), pooled +1.1% / -0.2% (ties, the only post-draft case not worse). No
  position better anywhere. REML kept ~95% of inputs straight or dropped them (median edf 0; only 4% pre / 7% post above
  1.5). One-input fits do bend in sample (post QB age peaks ~22, WR/TE log pick mid-round shelf, WR age drop to ~21.5),
  but with the other inputs in the model the bend is noise on new classes. Best GAM pre-draft .169 rolling / .203 LOCO
  Brier skill vs live .180 / .194 and Bayes full pool .221 / .224. Side finding: pooled straight-line REML ordinal
  (`pool_lin_ord`) .214 / .219 pre-draft beats live in both tests and ties Bayes full pooling (+0.5-0.7%, n.s.), fitting in
  ~1 minute instead of hours of MCMC; post-draft it ties live.
- **Status:** RESEARCH ONLY, nothing live, nothing to copy to the PC. A144 (no GAM curves; keeps A13 and log(pick), A134),
  A145 (if the Bayesian pooled pre-draft model is adopted, the REML pooled ordinal is an acceptable fast stand-in only if
  it matches on the 2024 check). R89. Issue 68 (mgcv crash on the smallest fold, time limits).
- **Possible problems / solutions / recommendations:** (1) curves need data: with ~80 drafted top-tier hits per position
  over 14 classes the penalty can't tell a real bend from noise; recheck only when many more classes exist. (2) mgcv
  crashed on post-draft rolling 2016 QB (47 training QBs); those 15 QBs are left out of that comparison for every model.
  (3) Pooled GAM fits take 2-10 minutes per fold and stall when CPU is shared; not a refresh candidate anyway. Next: R89 adds `pool_lin_ord` to the 2024
  check next to R86.

### 2026-12-04: Proj. PPG "likely range" LIVE on every prospect board (F#80, S#57)

- **What:** Kyle (12-04, after F#79): "I would like a likely range so let's add it to the site for each prospect. Merge
  and push live." Every Proj. PPG on the pre-draft board, the post-draft board (After Draft, Adjusted and the 2027 mock
  rows) and the Custom Mock now shows a small 80% likely range under it (e.g. Jeremiah Smith 17.2, 11.3-22.5). Method =
  A142: conformal, per position x projection third, low and high side separately, SMOOTHED between thirds (linear between
  each third's median projection; fixes issue 66a's jumps). The table (24 rows per scope) is built by
  `Conformal_Research/cf_05_site_ranges.py` from the out-of-class history of the live projections (pd_14
  `pd_proj_ppg.csv` for pre-draft, pd_13 `pd_post_proj_ppg.csv` mixed for post / mock / custom mock) and written to the
  site's `shared/ppg-range.js`; the browser computes low = max(PPG - low offset, 0), high = PPG + high offset. Legend text
  in both boards' "About this board"; tooltip on each range. Phones: inside "More" with Proj. PPG.
- **Check (out of sample, smoothed version):** LOCO coverage pre 80.6% (QB 82, RB 80, TE 80, WR 81; low / mid / high
  third 83 / 80 / 78), post 81.4% (QB 81, RB 82, TE 83, WR 81; 84 / 80 / 81); past-classes-only pre 83%, post 81%.
  Average width pre 11.4 PPG (QB 17.0), post 9.5 (QB 12.7). `Conformal_Research/out/cf_site_range_check.csv`.
- **Refresh / PC:** no PC copy and no refresh change needed: the weekly refresh only swaps the boards' data lines, the
  range JS reads `p.pp` already in the data. The table is static; rebuild it with cf_05 (and copy shared/ppg-range.js to
  the site) only if pd_13 / pd_14 change their model or inputs.
- **Status:** LIVE. A142 PROPOSED -> ACTIVE. R87 done for PPG (value "0 to X" range not built). Issue 66a fixed; added
  issue 67 (static table).
- **Possible problems / solutions / recommendations:** (1) ranges are for "PPG if he plays", like Proj. PPG; the chance
  of never playing stays in the grade and odds. (2) Pre-draft QB ranges are wide (17 PPG on average): honest, college
  stats leave QBs very uncertain. (3) If pd_13 / pd_14 are refit with new inputs, rerun cf_05. Next: Kyle real-phone check
  that the small range under Proj. PPG reads well inside "More".

### 2026-12-04: Conformal prediction: honest ranges for tiers, Proj. PPG and rookie value (RESEARCH ONLY, nothing live)

- **What:** Kyle's learning item 3 (after calibration F#77 and hierarchical Bayes F#78). Conformal prediction builds
  ranges from a model's own past out-of-sample misses, with a coverage promise that needs no bell curve, only that future
  classes resemble past ones. `Conformal_Research/` (Python): (1) tier prediction sets over Elite / Starter / Flex / Bench
  from the PR #75 / #78 out-of-sample odds (live and Bayesian full pooling; post-draft 1,108 drafted / pre-draft 6,262
  prospects), scores LAC / APS / ordinal, variants marginal / per position / per actual tier, 80-90-95%; (2) 80% and 90%
  ranges for the live Proj. PPG column (pd_13, 1,011 drafted 2010-23) and the live rookie value (dv_13 tier method vs
  realized, 526 drafted 2016-22), eight methods incl. a bell-curve baseline, Mondrian bands and CQR. Designs: LOCO and
  strict past-classes-only. 2027 mock board illustration. Plain-language explainer and 9 charts in the README.
- **Result:** every conformal method keeps the promise in both designs; the bell curve doesn't (PPG 78%, value 45-51%
  because 69% of rookies realize zero). One width covers low projections 95% but the top two fifths 67-70% (PPG) and QBs
  51%; per position x projection third gives 80-84% in every band and position and the best PPG interval score (12.8 vs
  14.0 for one width); for value, per projection fifth is best (score 165, 80-83% in every band); the 80% value low end is
  0 in every band, high end ~2.8x the projection for the top fifth. Tier sets: simplest set keeps 80% by saying only
  "Bench" for 90% of drafted players (covers 20% of real hits); label-conditional sets cover ~80% of real Elite, Starter
  and Flex players at 2.2 tiers (LOCO) / 2.7 (rolling); anyone with a 15-70% any-tier chance gets ~3 of 4 tiers. At equal
  coverage the PR #78 Bayesian pre-draft model needs 10-40% smaller sets than live (2.2 vs 3.5 tiers at 95% LOCO), post
  ties in LOCO: independent confirmation of F#78. Coverage per class wanders 69-93% (luck with ~75 players).
- **Status:** RESEARCH ONLY, nothing live changed. A142 proposed (any range shown on the site is conformal, per position x
  projection band, not a bell curve), A143 proposed (tier odds stay; no tier sets on the site). R87 (optional Proj. PPG
  80% range + "0 to X" value range on the boards), R88 (conformal coverage and set size in the 2024-class check).
  Issue 66 (band-edge steps, exchangeability, discreteness).

### 2026-12-04: Calibration of the tier odds (RESEARCH ONLY, nothing live)
- What: Kyle picked "probability calibration" (from a list of techniques beyond the PA/ATPA courses) to learn before
  anything goes live: when the site says 30% Elite, do ~30% hit? Checked the Elite / Starter+ / Flex+ odds of pre-draft
  (pool and drafted-only), draft slot, post-draft, mixed and veteran next-season models on saved out-of-sample
  predictions (strict rolling 2016-23 and LOCO 2010-23 rookies; veteran seasons 2021-25): reliability diagrams,
  calibration intercept and slope with class bootstrap CIs, Brier (Murphy) decomposition, ECE, per position. Then tested
  shift, Platt, per-position Platt and isotonic recalibration maps fit out of sample. `Calibration_Research/` (README with
  plain-English explainer, cal_01-cal_03 Python, 11 charts, 6 CSVs).
- Result: the odds the site shows are well calibrated: pre-draft pool slope 0.94-1.00 and intercept ~0 (LOCO); mixed LOCO
  Starter+/Flex+ slope 0.95/1.06, average within 1 point; veteran live blend average within 0.6 points. Miscalibration is
  0-2% of the know-nothing Brier; nearly all remaining error is sorting. Three patterns: (1) post/mixed Elite odds too
  extreme (slope 0.72-0.80, CI below 1; top tenth of mixed Elite said 53%, 41% happened LOCO; 50% vs 44% rolling; slot
  similar); (2) veteran blend slightly timid (slope 1.11-1.20; averaging two forecasts squeezes them), veteran TE Elite high
  (5.4% vs 3.9%); (3) raw pre-draft odds ~35% low for drafted players (known; pd_11's Platt map already fixes it for
  pricing). Strict rolling rookie odds run ~10-20% low overall (newer classes hit more); LOCO is centered.
  Recalibration: no map beats the odds as they are by a clear margin. Best: Platt on pre-draft-drafted LOCO -1.6%
  RPS [-3.9, +0.6]; mixed LOCO Platt -0.0%; veteran blend Platt +0.5%. Isotonic and per-position Platt hurt (rolling
  +8-12%, sig.); Platt fit on one class (rolling pre-draft drafted, 2019) blew up (+42%).
- Status: RESEARCH ONLY. No model, value, grade, site or refresh change; nothing to copy to the PC. Assumption A139 (no
  recalibration layer on top of the live odds beyond the existing pd_11 and dv_16a maps). Issue 64. Recommendation R85
  (recheck the top-rookie Elite slope and the veteran blend with the 2024 class / 2026 season).
### 2026-12-04: Hierarchical Bayesian tier models (RESEARCH ONLY, nothing live)

- **What:** Kyle picked hierarchical Bayesian models from the list of techniques beyond the courses, to learn them before
  anything goes live. One Stan cumulative-logit (ordinal) tier model over all four positions (`Hierarchical_Bayes/`):
  each input = shared effect + learned spread x position deviation, position cutpoints, shared effects with a learned
  normal scale, post-draft log_pick wide prior. Four versions: no pooling, full pooling, hierarchical with one learned
  spread (v2), hierarchical with a spread per input (v1). Same players, in-fold prep and folds as PR #75 (strict rolling
  2016-23, LOCO 2010-23), scored against the live models, the PR #75 pooled elastic net and the PR #75 pooled ladder.
  Plain-language explainer, shrinkage and spread charts, 2027 board with 80% ranges in the README.
- **Result:** Pre-draft: Bayesian pooled models are the most accurate pre-draft models tested so far. Brier skill rolling
  live .180, PR #75 pooled .192, Bayes no pool .187, hierarchical .212, full pool .221; LOCO .194 / .208 / .220 / .222 /
  .224. Hierarchical and full pool beat live AND PR #75 pooled significantly in both tests (QB both tests, RB rolling,
  WR LOCO; TE ties). Biggest gain on the top tier (skill .12 -> .17-.18): the ordinal form lets the rare top tier borrow
  from all tier finishes. Post-draft: ties live in both tests (no position better). The learned spread between positions
  is ~0.06 log-odds per SD (80% .01-.11), so hierarchical ~ full pooling. v1 (spread per input) overfit post-draft
  rolling (.213 vs .253) and was replaced by v2 before any pre-draft or LOCO run (both reported). 80% hit-count ranges
  cover 84-91%. 2027 order vs live: RB .96, QB .73, TE .59, WR .58 (vs PR #75 pooled .85-.99).
- **Status:** RESEARCH ONLY, nothing live changed. A140 proposed (Bayesian pooled pre-draft joins the 2024 check), A141
  (post-draft and mixed stay as they are). R86 added; R81 (Bayesian ranges) updated. Issue 65 (MCMC caveats).

### 2026-12-04: Tier odds legend and tap-for-meaning (LIVE, site only)
- What: Kyle saw "2027 ODDS ... E 11% · S 13% · F 19% · B 57%" on a search card and did not know what the letters meant;
  asked for "Legend and tap for meaning. Push and merge" (merged same day, outside the Saturday batch at his request).
- Result: every place the E/S/F/B odds show now has a visible key and tappable tiers that open an explainer with the
  position's cut-offs: search cards (E/S/F/B chips + "E Elite · S Starter · F Flex · B Bench" key line), profile legends
  (Elite / Starter / Flex / Bench buttons), trade calculator package odds (key with all four positions' cut-offs, because a
  package mixes positions). Desktop also gets hover text. B = Bench (the site's existing name), not "Below".
- Cut-offs come from `PAHorizon.TIERS` in shared/horizon.js (the same table the bars use): QB 8/16/24, RB 8/16/24,
  WR 12/24/36, TE 6/12/18. Wording is exclusive: Starter = best finish QB9-16 (prospects: best season in years 1-3;
  NFL players: next season's finish). The profile's prospect table used to say "at least one top-16 season" for Starter,
  which did not match the exclusive percentages; it now uses the same wording.
- Status: LIVE, site S#56. Files: shared/horizon.js (defs, odds, key, delegated tap handler), shared/search.js,
  shared/theme.css, player/index.html, trade-calculator/index.html. No model, data or refresh change; nothing to copy to
  the PC. Assumption A138. Issue 63. Recommendation R84.
- Tested: Playwright at 390 px (iPhone 13) and 1280 px: tapping a chip opens/closes the explainer, keeps the search
  results open and does not navigate; tapping the name still opens the profile; no horizontal scroll; no page errors.

### 2026-12-03: Pre-draft accuracy: what draft capital knows that the pre-draft model doesn't (RESEARCH ONLY, nothing live)
- What: Kyle: "We need to increase our predictive accuracy of our predraft model. There is obviously something missing if
  the only thing driving the post-draft model is draft capital." Split log(pick) of drafted players 2010-23 out of class into
  a college part (live pre-draft inputs), a combine + true-age part and an unexplained part; tested which parts predict
  NFL tier hits; then added the combine (nflverse, every invitee incl. undrafted, public by March) to the live pool-level
  pre-draft models. `PreDraft_Accuracy/` (pa_01_ceiling.R, pa_02_results.py, README, 4 charts).
- Result: our numbers explain 24-32% of log(pick) (TE 19%), the combine + age add 6-10%, 60-73% is unexplained. The
  unexplained part predicts hits about as well as the pick (drafted, strict rolling Brier skill, college part -> college +
  unexplained: QB .156 -> .298, RB .130 -> .322, WR .064 -> .164, TE .037 -> .270). Combine at pool level: QB worse with
  measurements (significant), RB +.028 n.s., WR GLM worse n.s., TE invite flag +.042 rolling (significant) but n.s. LOCO;
  best case closes 17% of the gap to draft-pick-only skill. Among drafted RBs only, the combine part clearly helps (both
  tests). Refit live models reproduce published pd_02 skill exactly (gate).
- Status: RESEARCH ONLY. Live pre-draft models unchanged. Assumptions A132 (decomposition method), A133 (no combine in
  the pre-draft model). Issue 61 (TE tested on enet; unexplained part mixes scouting info, opportunity and team need).
  Recommendations R76 (RB combine lead on 2024), R77 (terms check for a historical consensus draft board).
### 2026-12-04: Pooled-position dev build in the live model shapes (RESEARCH ONLY)

- **What:** Kyle chose "Build test copy now" (R83). Pooling (shared column + position deviation) built into the live
  shapes: pre-draft pooled elastic net vs the live chosen models; post-draft ordinalNet cumulative-logit ladder (alpha .5,
  log_pick unpenalized) live vs pooled; mixed faller bump refit nested on each version. Rolling (2016-23) and LOCO
  (2010-23), paired bootstrap. `Course_Technique_Audit/tests/ct_07`-`ct_11`, chart `ct_plot_dev_build.png`.
- **Result:** Pre-draft: pooled beats live (rolling Brier skill .192 vs .180, QB/RB sig.; LOCO .208 vs .194 sig.);
  LOCO grade hit rates A+ 73% vs 69%, D 11.5% vs 13.0%. Post-draft ladder: tie (rolling .269 vs .262, LOCO .262 vs
  .263, no position sig.). Mixed: tie (LOCO .267 vs .267). 2027 board under pooled pre-draft: 36 of 92 listed prospects
  change grade (mostly WR B -> C; Finley TE A+ -> B; Marsh WR, Carr and Sayin QB B -> A); within-position Spearman QB .93,
  RB .96, TE .75, WR .74.
- **Status:** RESEARCH ONLY, nothing live changed. A136 updated: pooling is a pre-draft lead only; post-draft and mixed
  stay per position. R83 narrowed to pre-registering pooled pre-draft for the 2024 check. Caveat: cloud ordinalNet 2.12.

### 2026-12-03: Course technique tests: pooling, class weights, alpha, per-player aging, Bayesian (RESEARCH ONLY)

- **What:** Kyle said test "all of them" from the audit below. `Course_Technique_Audit/tests/` (scripts, CSVs, three
  charts); README results section. Cloud R (Ubuntu packages) on the repo's model tables; the aging test ran on a copy
  of the PC's Football2_Dynasty caches and first reproduced dv_v4_backtest.csv exactly.
- **Result:** (1) **Pooling positions** (shared effect + shrunk position deviation, one elastic net for all four):
  pre-draft rolling Brier skill .177 -> .192 (sig.; QB .261 -> .295, RB .235 -> .253 sig., WR lean, TE tie), also above
  the live chosen models (.180) and in LOCO; post-draft .245 -> .263 (rolling just short of sig., LOCO sig.), above
  pick-only .251 (n.s.). (2) Newer classes weighted (H 8): no gain. (5) Alpha tuning: no gain. (3) Per-player
  random-effect aging in dv_11: ranking unchanged, values too low (pred/actual .86-.93 vs .99): rejected. (4) Bayesian
  horseshoe: accuracy tie or worse (runs high for QB/TE); 80% class-hit ranges cover 93% / 88% (honest, a bit wide).
- **Status:** RESEARCH ONLY, nothing live changed. Pooling is a LEAD (A136 proposed), needs the 2024 class and a
  live-pipeline dev build before any switch (R83). A137 proposed (weights/alpha/per-player aging closed).

### 2026-12-03: PA / ATPA course technique audit (AUDIT ONLY, nothing changed)

- **What:** Kyle asked what is left from his PA / ATPA courses that could make the predictions more accurate. Every
  technique in PA modules 1-5 and ATPA modules 1-4 was checked against the live models and past research
  (`Course_Technique_Audit/README.md`, coverage and gain-vs-effort charts, `cta_01_charts.py`).
- **Result:** 9 techniques are untried. Ranked: (1) partial pooling across positions (ATPA 3.3), (2) prior weights so
  newer draft classes count more (PA 4.2), (3) per-player longitudinal aging model for dynasty values (ATPA 3.3),
  (4) Bayesian horseshoe / informed priors, mainly for honest ranges (ATPA 3.5), then tune alpha, model-based
  imputation, outlier scan, PCA of college stat groups, rebalanced classes (skip). Expected gains are small: past
  technique swaps all landed in the noise and F#73 showed the gap to draft slot is missing information.
- **Status:** AUDIT ONLY, F# this PR. Assumption A135 proposed; recommendations R79-R82. Kyle decides which to test.
### 2026-12-03: Draft-capital buckets vs log(pick) (RESEARCH ONLY, nothing live)
- What: Kyle asked whether grouping draft capital into position-specific buckets would predict better than the continuous
  log(pick) used by the post-draft models (and so the mixed model and rookie pick values). He also asked how PA handles
  bucketing: Module 3 treats binned versions as optional features and prefers a log transform for skewed effects, then
  declines to group age when "there is no obvious grouping"; Module 4 notes glmnet shrinks each dummy separately;
  Module 5 trees make data-driven buckets (minbucket).
- How: `Draft_Capital_Buckets/` (dc_01, dc_02, README). Seven encodings: log (live), round dummies (1/2/3/4/5-7), football
  buckets (1-12 / 13-32 / 33-105 / 106+), tree-chosen position buckets (regression tree of tier points on pick, pruned by
  its own CV, fit inside each training fold), log+football, log+tree, natural spline of log(pick) (3 df). Two families:
  pick-only ordinal logit (polr) and the full post-draft elastic net with log_pick swapped (per-rung logistic nets,
  capital columns penalty factor 0.001). Strict rolling 2016-23 (train <= Y-3) and leave-one-class-out 2010-23. Log
  loss per rung, RPS, AUC, F1 (A125 cut-off), Spearman vs 3-yr points, calibration, paired bootstrap vs log(pick).
- Result: no encoding beats log(pick). 384 bootstrap comparisons: 1 better (TE spline Spearman, rolling full; chance
  level), 155 worse, 228 ties. Rolling full-model mean log loss, log vs best alternative: QB .378 vs .380 (log+tree), RB
  .374 vs .372 (log+tree, tie), WR .348 vs .352, TE .307 vs .328. Buckets lose ranking inside a bucket (Spearman RB .68 ->
  .50, TE .61 -> .46 with football buckets). In-sample AIC and LRT favour tree buckets (AIC -6 to -18, LRT p < .01), but
  the cut points were picked on the same data; the held-out test removes the gain. GAM edf 1.0-3.1 (mild curvature); the
  spline ties. Tree cliffs: QB ~13/92, RB ~28/105 (end of round 3), WR ~28/96, TE ~43/115-146.
- Follow-up (Kyle, same day): 1 to 10 buckets per position, equal-count (pick quantiles) and best-split (tree pruned
  to k leaves), learned in-fold (`dc_03_k_buckets.R`, `dc_04_k_charts.R`). 0 of 640 bootstrap checks better, 238 ties,
  402 worse; closest: WR pick-only 4-7 equal-count buckets (.338-.341 vs .350 rolling, tie), RB 3 tree buckets (cuts
  ~26 / 105). Held-out error bottoms out around 3 buckets and then flattens or rises, while in-sample fit keeps
  improving with k (bias-variance; tree k = 10 fits 2010-23 better than log(pick) at QB/RB/WR but predicts worse).
- Status: RESEARCH ONLY. Keep log(pick) (A134). Model parity: nothing changes, so nothing to carry to the pre-draft or
  mixed models. Issue 62; recommendation R78.

### 2026-12-02: Post-draft "stat hexagon" player cards (GRAPHICS / RESEARCH ONLY, nothing live)
- What: Kyle asked for the top post-draft predictors per position (answered from `PostDraft_Model/PREDICTORS.md`), then
  for one graphic per position in a hexagon "stat chart" style: each axis a top predictor, the point nearer the edge the
  closer the player is to the 100th percentile, the inside shaded, and the sixth axis "Other" = a combined percentile of
  every remaining input.
- How: `PostDraft_Model/pd_22_stat_hexagons.R`. No refit: betas from `pd_post_<pos>_coefs.csv` (the pd_08 refit of the
  live post ladder), training rows and preprocessing from pd_08's `load_pos()` (now also returns every class, so 2024-26
  drafted players work). Gate: rebuilt training SDs equal the saved ones (max rel. gap 0). Axes: QB pick, completion %,
  starter age, best-year rushing, career rushing; RB pick, receptions, vacated touches, speed score, career YPC; WR pick,
  breakout age, athletic PC1, college seasons, age; TE pick, recruiting, vacated targets, 3-cone, catch share. Each named
  axis = percentile of the input among 2010-23 drafted players at the position, flipped so outward = the good football
  direction. OTHER = percentile of the player's summed SHAP over all other inputs vs the same sum on the training rows.
  Under each axis: up/down arrow + |SHAP| share of the player's total |SHAP| ("share of grade push"). Rings = five-grade
  cut points (25/65/85/95). Header: post grade and its percentile (pd_07 / pd_09 files).
  Kyle's 12-02 follow-up: axes now run clockwise from the top by that player's grade push (largest first, OTHER always
  last), so axis order can differ between players; a letter grade above each axis = that input's percentile on the
  five-grade scale (A+ 95+, A 85-95, B 65-85, C 25-65, D under 25).
  Batch (Kyle "Go", 12-02): `--top48` draws the top 48 per class 2010-2027 (all positions ranked together by post-draft
  grade percentile, within position; 2027 from the mock) = 864 cards, none skipped, ~3 min, 148 MB. Written to project
  files research/postdraft_predictors/hexagons/top48/<class>/ (+ zip and hex_values.csv), not to the repo. 2010-23 cards
  note that the header grade is the out-of-class (LOCO) grade while the axes use the final model.
  Re-ranked (Kyle, 12-02): top 48 per class by rookie Value in the site default league (site engine prospectValue,
  mixed model, via Pick_Pocket_Research pp_01 + pp_02, `pd_22_value_rank.py`; 2010-26 draft-day value at the real pick,
  2027 mocked prospects only). `HEX_RANK=hex_value_rank.csv` -> top48_value/<class>/, card subtitle adds the Value and
  class rank. 864 cards, none skipped. Value uses the mixed model; the card's header grade and axes are the plain
  post-draft model, so a faller can rank higher by Value than his post grade suggests.
- Result: default run = #1 post grade per position in the 2027 mock (Mestemaker, Baugh, J. Smith, J. Johnson) and the
  2026 class (Mendoza, Love, Tate, Sadiq); `PostDraft_Model/hexagons/` (8 PNGs + `hex_values.csv`). Draft pick is 67-90%
  of each player's grade push. 2027 combine axes are hollow "combine pending" (pd_09 uses position-median drills).
- Status: GRAPHICS ONLY. Nothing on the site or in the refresh. Assumption A131; issue 60; recommendations R74-R75.

### 2026-12-01: Custom Mock tab + pd_09 landing-spot fix (BUILT, ships in the Saturday 12-05 batch; pd_09 fix LIVE 12-01)
- What: Kyle asked for a separate "Custom Mock" tab where a visitor enters his own draft capital for the 2027 prospects
  (one player or a full mock) and sees grades, tier odds, Proj. PPG, Value and the 2027 rookie pick values change, plus
  two special picks: **College** (returns to school: value removed) and **UDFA** (undrafted, can be picked up).
- How: `PostDraft_Model/pd_16_custom_mock_export.R` (runs on the PC after pd_09/11/12/13; needs ordinalNet) re-fits the
  post-draft ladder exactly as pd_09 and exports, for every 2027 pool prospect (134: 93 mocked + 41 pre-draft list only),
  his three cumulative logits at pick 1 and the position's log-pick slope (parallel-terms cumulative logit, so
  logit P(tier <= k | pick) = L_k + B log(pick) is exact with other inputs held), plus the pd_13 Proj. PPG line
  c + m log(pick), the pd_09 calibration map (a, b), the 2010-23 reference scores for the grade percentile, pd_11's faller
  bumps and pd_12's UDFA rates (`custom_mock_model.json`). Inputs: average-tester combine, estimated age, landing team from
  Kyle's mocks (average landing spot for unmocked). Site page `custom-mock/` re-runs the model in the browser, prices Value
  with shared/engine.js prospectValue in the visitor's league and re-ranks the pool into picks 1.01-4.TT.
  Gates (12-01 run): slope identical across players and steps (max dev 1e-13), exact at pick 100, calibration recovered
  (resid <= .001), official mock odds reproduced to .0005 for RB/WR/TE and 17 of 19 QBs, Proj. PPG to .1. The 2 IND QBs
  failed: see the fix below. Rerun after the 12-01 refresh (fix in place): every gate passes, QB odds to .0005, Proj. PPG
  exact; 134 prospects (26 QB, 31 RB, 52 WR, 25 TE). In the browser the rebuilt official pool reproduces Player Values' 2027 pick values to 0.5%
  (age table on a 0.1-year grid).
- UDFA choice (A129): priced at the pd_12 undrafted base rates (2010-23 UDFAs with NFL stats: RB 2.5%, WR 1.7%, TE 1.6%,
  QB 0% any tier), the rate the live mock range already uses; he stays in the pick pool and almost always falls past the
  last rookie pick. College (A130): out of the 2027 pool, value 0, everyone behind moves up a pick.
- Bug fix (Kyle chose "fix before the refresh", 12-01): nflverse 2026 week 11 has 11 blank rows (no player id/position)
  for ATL, BUF, CAR, CLE, DAL, IND, JAX, NE, NYG, SEA. In pd_09 `land_est`, `max(c(0, pts[pos == "QB"]))` then returned NA,
  so those teams' incumbent points fell to the training median. One-line fix: drop rows with no player id or position
  (pd_09 line 78). Copied to the PC before the 12-01 10 AM refresh, which re-ran pd_09 x3, pd_11, pd_12 with it.
- Refresh: refresh.sh runs pd_16 after pd_13 and publishes the JSON only when every pd_16 gate passes (install on the PC
  E:\Claude\Weekly_Refresh at the Saturday batch). Status: BUILT (site S#55, F#70, Saturday batch); pd_09 fix LIVE.
  A128-A130 new. R71-R73 new. Issues 57-59.

### 2026-11-30: New college inputs for the pre-draft models (RESEARCH ONLY)
- What: Kyle said yes to testing new inputs, WR first (weakest position). `New_Inputs/` (ni_01_test.R, ni_02_results.py,
  README, 8 charts). Run on the PC from E:\Claude\Football2_NewInputs; reads Football2_PreDraft and Football2\cache only.
- Inputs (cfbd via cfbfastR, already cached): per-season trajectory (share slope, jump into the final season, production
  in first 2 years, earlier peak); target share (cfbd usage, 2013+ seasons), best target share and trend, yards per
  target and catch rate (estimated targets), PPA per target; early declare x production (`early` is already live).
  Yards per route run not testable: routes are only in proprietary PFF data; p_ypta is the live stand-in.
- How: pd_02 pool, targets, prep and folds; each input added to the live WR 5-input GLM, each block to the live elastic
  net; strict rolling 2016-23, LOCO 2010-23 and LOCO on 2014-23 classes only; class bootstrap vs the base model; all
  four positions (model parity).
- Result: nothing clearly beats the live models. WR target share is a strong signal alone but adds nothing (rank corr .73
  with yards share). Two WR leads: PPA per target is better in all three tests (rolling +.010 Brier skill, CI +.004 to
  +.017; LOCO +.009 n.s.; LOCO14 +.020 borderline), final-season jump +.027 on average but significant only in LOCO.
  11 inputs x 3 tests make 1-2 chance "wins" likely, and PPA per target does not help TE. Early x production slightly
  worse (youth already in the model; top-production early declares hit 21% vs 6% for 4+ year WRs). Blocks added to the
  elastic net never help; RB usage block clearly worse (-.034 rolling). QB usage block +.027 in LOCO14 only.
- Status: RESEARCH ONLY (models, grades, site unchanged). A127 PROPOSED. R70 new. Issue 56. This PR.

### 2026-11-30: Predictor selection for the pre-draft models (RESEARCH ONLY)
- What: Kyle asked why WR uses a fixed 5-input GLM instead of choosing more or fewer inputs by predictability.
  `Predictor_Selection/` (ps_01_selection.R, ps_02_results.py, README, 3 charts).
- How: pd_02's pool, targets, preprocessing and folds (reproduces live scores exactly). Forward stepwise AIC and BIC,
  lasso (best CV and 1-SE), relaxed lasso, and log1p / 3-df spline transforms competing (lasso 1-SE, stepwise BIC); all
  selection inside each training fold; strict rolling (2016-23) and LOCO; class bootstrap vs the live model.
- Result (rolling mean Brier skill): no method beats the live model at any position. QB live enet .261 vs best other
  lasso .250; RB enet .235 vs lasso .237 (tie); WR GLM .128 vs enet .124 / lasso .121 (tie, LOCO enet +.034 CI to +.076);
  TE ensemble .091 vs enet .078. Stepwise AIC worst (QB -.244); BIC and 1-SE keep 2-4 inputs and lose signal; transforms
  no help. Only a few inputs are kept in most folds (WR ypta 88%, breakout years and Power 5 71%).
- Status: RESEARCH ONLY (models unchanged). A126 ACTIVE. R69 new. Same PR as below (F#68).

### 2026-11-30: Each class's top QB5 / RB8 / WR10 / TE5: model vs draft slot (RESEARCH ONLY)
- What: Kyle asked whether his model or draft slot better predicts which of each class's top 10 WRs hit, then set
  pools to the first 5 QB, 8 RB, 10 WR, 5 TE drafted. `Classification_Metrics/cm_02_top10_by_position.py` (README part 2).
- How: within-class AUC, Brier, favourite-3 hit rate; strict rolling (2016-23) and LOCO (2010-23); class bootstrap.
- Result: WR top 10: mixed better at WR24 (AUC .75 vs .70 strict, CI +.01 to +.11; LOCO +.04, Brier sig.), tie at WR36
  (.72 vs .73), slot's 3 earliest picks hit WR36 a bit more (75% vs 71%, n.s.). QB tie (LOCO model ahead). RB and TE lean
  slot in the strict test (AUC .85 vs .81, .93 vs .86, CIs touch 0), tie LOCO. Pre-draft behind everywhere in these pools.
- Status: RESEARCH ONLY. Same PR as the entry below (F#68). R68 new.

### 2026-11-30: Classification metrics for the prospect models (RESEARCH ONLY)
- What: Kyle asked how "my model" does on accuracy, precision, sensitivity (recall), specificity and F1.
  `Classification_Metrics/` (cm_01_metrics.py, CSVs, 8 charts, README).
- How: strict rolling predictions (class Y trained on classes <= Y - 3, tests 2016-2023) for pre-draft, draft slot only,
  post-draft and mixed, on the 615 drafted QB/RB/WR/TE all four scored; pre-draft also on its full 3,703-player pool;
  site grades (LOCO 2010-23) as yes/no. Positives: top tier, top two, any tier. Cut-offs: flag as many as the model
  expects to hit per class x position (headline, A125), 50%, grade A/A+ or B+, and most likely tier (4 x 4).
- Result (any tier, base rate 26%): always "miss" accuracy 74%; mixed accuracy 82%, precision 66%, sensitivity 60%,
  specificity 89%, F1 0.63 (AUC 0.84); slot F1 0.64; post 0.62; pre-draft 0.44. Mixed minus slot F1 -0.011 [-0.045,
  +0.024], tie at every tier. QB is the one position the model beats slot (F1 0.68 vs 0.63); WR weakest (0.56). F1 peaks
  at odds of about 25-35%; 50% is too strict (F1 0.54). Most-likely-tier calls never pick the middle tiers (macro-F1 0.32).
  Pre-draft full pool: "always miss" 95.6% accuracy vs model 95.3% while catching 45% of hits (the accuracy trap).
  Site "A or A+" as a hit call: precision 64%, sensitivity 49%, F1 0.55.
- Reading: matches R64 (ties slot on draft day; edge at QB and in ranking the top 12). Quote precision and sensitivity,
  not accuracy.
- Status: RESEARCH ONLY (models and site unchanged). A125 PROPOSED. R66-R67 new. Issue 55.

### 2026-11-30: Strict rolling rerun of the top-N draft-slot test (R64, RESEARCH ONLY)
- What: Kyle 11-29 9:03 PM CT "Do 1". Same pools as the entry below, but each test class 2016-2023 is predicted only from
  classes 3+ years earlier (pd_20 rolling odds), with the mixed faller bump refit per year. `exp_top_n_vs_slot/tn_03`.
- Result: the leave-one-class-out edge mostly disappears. Any-tier Brier mixed - slot: top 12 -0.011 [-0.027, +0.001],
  top 24 -0.003, top 48 -0.002, all -0.001 (none significant); plain post-draft +0.002 on all players. Top 12 ranking:
  AUC 0.714 mixed vs 0.659 slot (class bootstrap significant). Elite step: tie. The older penalized post model (the
  guide's source) is significantly worse than slot (all +0.010), which explains the guide's "slot as good or better".
  QB model ahead; WR/TE slot slightly ahead in the top 24.
- Reading: on draft day the live model is about as good as draft slot, and a little better at sorting the top 12. The
  LOCO edge (entry below) was partly from training on later classes.
- Status: RESEARCH ONLY. R64 DONE. Issue 54 updated. R65 (guide card) ready for Kyle.

### 2026-11-30: Draft slot vs the post-draft and mixed models on each class's top 12 / 24 / 48 (RESEARCH ONLY)
- What: Kyle 11-29 8:51 PM CT asked to rerun the guide's "draft slot vs model" comparison on each class's top 12, 24 and 48
  prospects, suspecting the all-player test rewards fitting late picks. `PostDraft_Model/exp_top_n_vs_slot/`.
- How: classes 2010-2023, pools ranked by draft pick (all positions together); slot = logit on log(pick) per position and
  ladder step, leave one class out; post = `p_*_draft`, mixed = `p_*` (LOCO; faller bump fit in-sample). Class bootstrap.
- Result: any-tier Brier, model minus slot: top 12 post -0.008 / mixed -0.010 (not significant), top 24 -0.007 / -0.011,
  top 48 -0.004 / -0.007, all -0.002 / -0.004 (all significant). Relative edge 4.1% -> 3.3% -> 2.2% -> 1.7%: the
  model's advantage is largest among the top prospects. Top tier: slot slightly better in every pool, not significant
  (post over-states elite odds for the top 12, 38.5% vs 36.3%). QB is the clear model win; RB/TE about even.
- Conflict: this test (live pd_07 model, ladder, LOCO 2010-23) disagrees with the Phase 3 rolling test quoted on the guide
  baseline strip and in MODELS_TECHNICAL_REFERENCE 2.6 (slot as good or better at WR/RB/TE). Issue 54, R65.
- Status: RESEARCH ONLY (site unchanged). A124 PROPOSED. R64-R65 new.

### 2026-11-30: M2 search filters, M5 live re-render, M6 research polish LIVE (S#51, S#52, S#53, F#65)
- What: Kyle 11-29 8:36 PM CT "Go" (M2, then M5, then M6). Front-end only; nothing re-modelled.
- M2 (S#51, `shared/search.js`): filter words in the site search: qb / rb / wr / te, age < 24 / under 24 / over 30,
  a class year (2027), risers / fallers (data/movers.csv, dynasty, reference league). Filters alone list the top 8 by
  dynasty value in the visitor's league (prospects by projected value; age from birth date, board age if missing);
  combined with name words; pick queries unchanged. Years 1-3 tier bar for 2027 prospects and the 2026 class in results.
- M5 (S#52, `shared/nav.js`, trade-calculator, trade-values + `Trade_Values/tv_page_template.html`): the quick league bar
  and the site-bar league panel fire a cancelable "pa:league-apply"; Player Values and the Trade Calculator redraw in place
  (recompute, re-render, panel marks), other pages reload as before. Template change copied to the PC (Football2_Dynasty).
- M6 (S#53): guide #calibration SVG chart (post-draft grades + veteran next-season odds vs the diagonal) and a baseline
  strip (veteran odds 0.390 vs last finish 0.406 vs base rate 0.579; dynasty rank match vs "current pace" live from
  data/history/index.json; post-draft model vs draft slot alone, WR top-24 Brier 0.117 vs 0.111, slot as good or better
  at WR/RB/TE, model better at QB); Value History "The board on any past Tuesday" (top 25 of any of the 186 snapshots,
  with end-of-season and latest value).
- Status: LIVE. A122 (search filter words), A123 (live re-render contract). UX spec milestones M1-M8 all shipped; open:
  2028 picks (only if Kyle wants), profile/home live re-render (reload kept), issue 53.

### 2026-11-30: M4 exports (credibility, market value on our scale) + M8 homepage snapshot LIVE (S#50, F#64)
- What: Kyle 11-29 8:24 PM CT "Do M4 and M8 now" (planned for Monday night). 2028 picks left out (only if Kyle wants them).
- M4 credibility: `Trade_Values/dv_12b_credibility.R` (weekly, after dv_12; a failure keeps last week's file) writes
  `<site>/trade-values/data/cred.js` (window.TVC: per player Z = games / (games + k1), 2026 games and PPG, past games and
  PPG, credible PPG; per position k1, k2; reference league). Profile: "Credibility" badge ("this season counts 72% (10
  games), his history 28% (49 past games)") and the formula in the actuarial drawer. A119.
- M4 market value on our scale: profile Market comparison adds "Market value on our scale" = our value of the player at
  Dynasty Daddy's rank, in the fixed Market Check league (same rank mapping as A98), with the 10% rule for "no real
  disagreement". Front-end from the existing dd.js and engine, no R needed. A121.
- M8: `weekly_refresh/rf_05_home_snapshot.R` (refresh step H3, after the vet odds step) writes the top 5 rows of each
  "What changed this week" tab (value movers, Breakout Watch buys, 2027 prospects by reference-league value) into
  index.html between SNAP markers (<template id="snap-*">); the page shows them at once and without JavaScript, then
  redraws for the visitor's league. index.html is added to the refresh's git add. Idempotent (a second run changes
  nothing). A120.
- Tested at 360/390/1280 px on 15 pages, no JavaScript, and with the data files blocked: no errors, no overflow.
- Status: LIVE (S#50, F#64). PC copy: dv_12b_credibility.R to E:\Claude Football2_Dynasty; refresh.sh and
  rf_05_home_snapshot.R to E:\Claude Weekly_Refresh, before Tue 12-01 10 AM CT. Issue 52 new. R61 done except 2028
  picks; R62 M8 part done.

### 2026-11-30: Veteran next-season tier odds LIVE (M4 part, R63; S#49, F#63)
- What: Kyle 11-29 8:10 PM CT approved adding the M7 blend to the M4 export, then "Do it now, not tonight".
- Built (Football): `Trade_Values/dv_16a_vet_tier_fit.R` = the research method ported to R (fit on snapshots 2016-2024,
  outcomes 2017-2025; the held-out check reproduces the research exactly: engine 0.4054, last finish 0.4064, blend 0.3898);
  writes `vt_model.json` (PPG spread, tier lines, games-share pools, recalibration, last-finish table). Refit once a year
  after the season (past seasons do not change in-season), not weekly. `dv_16_vet_tier_odds.R` = weekly step: reads this
  week's dynasty snapshot `history/values/values_2026.csv` + vt_model.json, scales mid-season inputs to a full season
  (games x 17 / team games so far for the games band; finish band = rank by points so far), writes
  `<site>/trade-values/data/vt.js` (window.TVT, by gsis id). Gate: rows sum to 1, no top-5 player under 30% Elite +
  Starter, >= 200 players; a failure keeps last week's file. `weekly_refresh/refresh.sh` step H2 (after the value history
  step; failure only warns) and the copy-back list.
- Built (site): `shared/horizon.js` vet() / vetSeason(); profile summary card "his 2027 season finish (next season)" bar
  for every NFL player (2026 class keeps the draft model's years 1-3 bar under it) and a next-season odds table in the
  actuarial drawer; search rows "2027 odds" (data.js also loads vt.js + horizon.js); calculator package odds now count
  players (next season) and 2027 picks (years 1-3) together, labelled as different windows and independent.
- First run (2026 week 11 snapshot, 588 players): e.g. Chase 43/17/12/28, Gibbs 50/21/12/17, Burrow 53/22/12/14.
  Tested at 360/390/1280 px on 15 pages: no errors, no horizontal overflow.
- Status: LIVE (S#49, F#63). A117 ACTIVE, A116 SUPERSEDED by A118, issue 51 new, R63 done. PC copy needed:
  dv_16_vet_tier_odds.R, dv_16a_vet_tier_fit.R, vt_model.json to E:\Claude Football2_Dynasty; refresh.sh to
  E:\Claude Weekly_Refresh, before Tue 12-01 10 AM CT.

### 2026-11-30: M7 veteran tier odds research (RESEARCH ONLY)
- What: Kyle 11-30 "Do M7 now". Can NFL veterans get Elite / Starter / Flex / Bench odds for next season (same cut-offs
  as the prospect models: QB 8/16/24, RB 8/16/24, WR 12/24/36, TE 6/12/18 by total full-PPR points; Bench includes not
  playing)? Inputs: end-of-season value snapshots 2016-2024 (`history/values/values_S.csv`, 5,402 veteran rows,
  point-in-time); actual finishes from the site's nflverse season totals. Strict rolling origin: every method fit only on
  seasons before the target.
- Methods: (A) engine Monte Carlo: PPG drawn around the model's projected PPG (spread fit on earlier seasons) x games
  drawn from similar players' next-year games (position, games, age), compared with the typical 8th/16th/24th finisher;
  (B) last-finish frequency table (this year's finish band -> next year's tier); (C) base rate; (A recal) Platt
  recalibration of A per cumulative event; (D) blend = 0.5 A recal + 0.5 B.
- Result (targets 2021-2025, 3,069 player-seasons, 4-outcome log loss): blend 0.390, last finish 0.406, engine 0.405,
  engine recal. ~0.40. Blend best in 2021-2024; 2025 recal. engine edged it (0.395 vs 0.398). Best or tied at every
  position; QB hardest (0.643). Engine alone is under-confident: predicted 25% -> ~39% happened; gives stars 30-40% Bench
  (pessimistic games draw), the blend ~15-20%. Recalibration learned ~ a flat lift (slope ~1.03, shift +0.53 log-odds).
- Files: `Trade_Values/research/vet_tier_odds/` vt_01_tier_odds.py, vt_02_recalibrate.py, vt_scores*.csv,
  vt_results*.json, vt_preds.csv. Report with charts: https://claude.ai/artifact/32fFsUqeZhFBwtdN99AzYV
- Status: RESEARCH ONLY (nothing on the site changed). Assumption A117 PROPOSED. Issue 50 new. R63 new (ship via M4 if
  Kyle approves). A116 unchanged until then.

### 2026-11-30: M3 profiles, now-vs-future view, calculator package readout (S#48, F#61)
- What: Kyle asked for the Dec 12 milestone before the Tue 12-01 refresh ("Go"). Front-end only; nothing needing new R
  work was built (credibility weight badge, veteran tier odds, value drivers, 2028 picks stay in R61/R62).
- Built: `shared/horizon.js` (new): Win-Now / Balanced / Rebuild = rest-of-2026 part / full dynasty value / 2027-2031 part
  of the same engine value (parts[0], the /moves/ split), saved in `pa-horizon` and `?horizon=`; no discount rate is
  shown or changed (Kyle 11-30); tier bar with Elite / Starter / Flex / Bench = top / second / third / no tier season
  (QB 8/16/24, RB 8/16/24, WR 12/24/36, TE 6/12/18), whole percentages summing to 100 (largest remainder).
  `player/index.html`: summary card (value in the chosen view, weekly change from data/movers.csv or data/history in the
  reference league and labelled so, rank gap vs Dynasty Daddy from the existing market block, outcome bar for 2027
  prospects and the 2026 class only, value-shape badge = share of value in rest of 2026 + 2027 (>=60% front-loaded,
  42-59% balanced, <42% long-tail), survival badge = P(playing in 2030)); "See actuarial breakdown" drawer (open on
  desktop, closed on phones, remembered in `pa_tier2_open`): SVG bars of each season's share of dynasty value with a line
  for expected games, tier table for prospects, links to comparables and guide anchors. `guide/index.html`: anchors
  #points-over-replacement, #credibility, #survival-aging, #present-value, #tier-definitions. `trade-calculator/`:
  dynasty-mode "View" toggle with a now/future/all table per side and a secondary verdict for the chosen view (10% rule;
  the main verdict stays on the full value); package readout per side: concentration tag (rookie picks >= 50% "Future
  pick variance", biggest asset >= 60% or one asset "Consolidated stud", else "Multi-asset depth") and, for 2027 picks
  only, P(at least one Elite or Starter) = 1 - product(1 - p) and expected Elite/Starter count. `shared/theme.css` styles.
- Tested: Playwright at 360/390/430/1280 px: profiles of a veteran (Chase: Win-Now 13,200 + Rebuild 56,700 = 70,000),
  a 2026 rookie and a 2027 prospect; calculator with players and picks; 21-page regression: no script errors, no
  sideways scroll. Refresh untouched (it does not write player/, trade-calculator/, guide/ or shared/); no PC copy.
- Status: LIVE (S#48, F#61). Assumptions A115, A116 new. Issue 49 new. R60 done; R61/R62 unchanged.
- Possible problems: the weekly-change pill is the reference league (no flex, full PPR), not the visitor's league; the
  first non-mover profile view downloads data/history (~2 MB) when the browser is idle; tier odds for drafted rookies
  are draft-time forecasts (shown only for the 2026 class); concentration cut-offs are proposals, not fitted.

### 2026-11-30: UX spec audit; M1 workbench tray, quick league bar, freshness badge, Ctrl+K (S#47, F#60)
- What: Kyle pasted a 5-phase "UX, workflow and actuarial UI" spec (shared state store, league-context bar, command
  search, workbench tray, 3-tier profiles, research calibration). Audit first (doc
  https://claude.ai/artifact/E1hoEq2Sduhpz24GjoKcj3): about 40% was already live; the spec's values.html / js/state.js /
  pa_league_v1 do not exist, so everything is built inside the folder-per-page URLs and shared/*.js, keeping
  `pa-tv-league` and `?league=`. Kyle chose M1 for the Dec 5 batch, then (11-30) "Go early", before the Tue 12-01 refresh.
- Built (site only, no R, no template change): `shared/workbench.js` (new; trade + compare store in localStorage
  `pa-workbench`, `pa:state-change` event, bottom tray with live totals from shared/engine.js and the calculator's 10%
  too-close-to-call rule, "Open in Trade Calculator" / "Compare side by side", minimize remembered in `pa-wb-min`, hidden
  on the calculator; compare part hidden on compare/); `shared/nav.js` (quick league bar: 1QB/Superflex, 0.5 PPR/PPR,
  TEP none/+0.5/+1.0, 8/10/12/14 teams, "More settings" opens the full panel; changes save the same league and reload
  like Apply; not on Market Check (fixed league) or Research; "Updated YYYY-MM-DD · Week N" from data/manifest.json;
  Ctrl/Cmd+K opens search; loads workbench.js); `shared/search.js` (+ Trade / + Compare buttons in results; fixed the
  pick result's "+ Add to trade" link, which sent `k:1.01` that the calculator could not read); `player/index.html`
  (+ Compare / + Trade buttons); `shared/theme.css` (styles, phone layout above the bottom bar).
- Decisions (Kyle 11-30): no per-row trade buttons (11-14 rule kept); values stay to the nearest 100; Win-Now /
  Balanced / Rebuild toggle approved as a now-vs-future split of existing value (rest of 2026 / 2027-2031 / full), never
  a discount-rate change, planned with the profile work (M3). Tier names Elite/Starter/Flex/Bench only for prospects and
  picks (existing tier odds), not yet built.
- Tested: Playwright at 360/390/430 and 1280 px on 21 pages: no script errors, no sideways scroll; tray totals equal the
  calculator's for the same trade (165,800 vs 17,400); quick bar writes `?league=` and `pa-tv-league`; Ctrl+K focuses
  search. Real iOS/Android not testable from the cloud (checklist sent to Kyle).
- Weekly refresh: untouched. refresh.sh rewrites pre-draft/, post-draft/ and trade-values/ (from the template), which
  load shared/nav.js, so they get the bar and tray without edits; no PC copy needed.
- Status: LIVE (S#47, F#60). Assumption A114 new. Issue 48 new. R31 partly done; R59-R62 new.
- Possible problems: tray takes ~150 px on phones (minimize to one line); the quick bar scrolls away rather than
  sticking (deliberate, phone space); the tray reads tv.js (~0.9 MB) on pages that did not load it before, only when a
  trade is in the tray; items saved before a player leaves the trade values show 0 until removed.

### 2026-11-29: 2027 mock and mixed grades re-run every Tuesday (refresh step 4a)
- What: Kyle asked why CJ Carr is B on the pre-draft board but A in the mock file. Cause: pd_09 copies the pre-draft
  grade into the mock file when it runs, and the refresh never re-ran it (last run 11-25), while pd_06 re-grades the
  board weekly. 8 prospects disagreed; the mixed faller bump (pd_11) used the stale grade, so Parker and Matthews were
  boosted though now B and Reed Harris (now A) was not (issue 45).
- Kyle 11-29 (card): "Yes, starting this Tuesday". refresh.sh step 4a runs pd_09 (median/best/worst mock), pd_11 and
  pd_12 right after the pre-draft grades, before dv_13 prices the picks; guarded with restore of last week's files.
  The refresh now also copies the post-draft outputs into the Football repo. PC `Weekly_Refresh/refresh.sh` replaced
  (backup in project files) and checked against the repo copy. `pd_03_interpret.R` copied to Football2_PreDraft (R49 done).
- Status: LIVE from Tue 12-01 (F#57). Assumption A111 new; duplicate A103 (master file) renumbered A112;
  issues 44 (renumbered from duplicate 35), 45, 46; recommendation R58.
- Possible problems: first real test is Tuesday (ordinalNet cannot install in the cloud); adds ~7 minutes; 2027 college
  inputs to the post model still come from the 11-13 board export (issue 46).

### 2026-11-25 to 11-29: PC project folders moved to E:\Claude (F#48)
- What: Kyle copied every project folder from `C:\Users\kylem\Documents\R Studio\` to `E:\Claude\` (C: low on space),
  asked for everything to be repointed and tested before the Dec 1 refresh (11-25), then for E: to hold everything so
  C: can be deleted (11-29). 11-25: re-synced 316 files changed on C: after the copy; repaired the git worktree links
  (`Football_tm`, `Football_repo_rolewt`, `ProspectActuary_wt`) to the E: clones; both Task Scheduler tasks (trade
  market Tue 5 AM, weekly refresh Tue 10 AM) run the E: copies. 11-29: threads had kept writing to C: after the move;
  merged the C:-only step 4a (2027 mock + mixed re-run) into E:'s refresh.sh (which already had R30/R32/R56), copied
  the C:-only tv_page_template.html (license block, F#52), pd_03_interpret.R (all classes) and research/history_rebuild;
  copied the CFBD key file to `E:\Claude\.Renviron` and pointed run_r.sh, every run.sh and refresh.sh's key check at it.
  The Tuesday R56 check routine now reads E:\Claude logs.
- Result: no-push refresh from E: passed every gate on 11-25 and on 11-29 with the merged script (4a, R32 method swap,
  R30 ta_fit.js copy all ran); the trade-market task passed from Task Scheduler on 11-25. Live folders were backed up
  before each test and restored after. No model output changes.
- Status: LIVE (PC paths). Known issue 43 fixed; 47 new.
- Files: Trade_Market/tm_01, tm_02, tm_04, tm_weekly.sh; Trade_Values/weekly_refresh/refresh.sh, run_r.sh; this file.
- Assumptions: A113 new (numbered A111 on the branch; A111 went to the mock/mixed re-run, F#57).
- Recommendations: R0 (delete the C: folder); threads work only in E:\Claude.

### 2026-11-29: R30/R32/R34 installed on the PC (E:\Claude); tm_weekly.sh keeps TM_ROOT
- What: Kyle said ship now instead of overnight. F#58 + S#46 merged; the PC copy went to the live E:\Claude folders (both
  scheduled tasks run from there): tm_08 + tm_weekly.sh -> Football2\research\dd_trades, refresh.sh -> Weekly_Refresh,
  dv_10 + dv_15 -> Football2_Dynasty (old files kept as .bak_20261129). First tm_08 run: 42,465 usable trades
  (10-14 to 11-25), all 8 types refit, largest move from the frozen fit 0.034 (3v1), none fell back.
- Fix: the PC's tm_weekly.sh had a PC-only `export TM_ROOT="$DDT"` (the R scripts otherwise default to the old C: folder).
  Added to the repo copy so a future copy from the repo can't drop it.
- Status: LIVE (this PR). No assumptions touched. Issue 43 new.

### 2026-11-29: Weekly trade-type refit (R30), Value History on the new method (R32), league-specific anchor (R34)
- What: Kyle 11-29 "do all 3 of those follow ups", then "update it before the Tuesday run, preferably overnight tonight"
  (Saturday-batch hold waived for these three). Built and tested; merged overnight 11-29 for the Tue 12-01 refresh.
- R30 weekly refit: `Trade_Market/tm_08_trade_adjust.R` (R; the PC has no Python) refits adj(type, g) on the last 42 days of
  Dynasty Daddy trades against our point-in-time values (Value History values_2026.csv) and writes `out/ta_fit.js`;
  tm_weekly.sh step 4; refresh.sh step 4d copies it to the site's `trade-calculator/data/ta_fit.js`; `shared/trade-adjust.js`
  uses each refit type and keeps the frozen 11-24 numbers for any type with < 200 trades or a curve that moved > 0.35.
  Backtest (ta_06, rolling weekly Oct 6 - Nov 17): holdout error frozen 0.1911, last 6 weeks 0.1899, last 4 weeks
  0.1898, all trades 0.1901, half-life 21 d 0.1901 (unadjusted 0.5615): ~1% gain; the curve barely moves (chart 13).
  First R run on trades to 11-24: 42,946 usable trades, all 8 types within 0.03 of the frozen fit.
- R32 history: all 186 snapshots (2016 w1 - 2026 w11) rebuilt in week order on the live method (EWMA 0.7 with a
  per-season state, top-10 anchor 1.33 / 1.31) on the PC (13 min, 0 failures). hv_01_snapshot.R now uses the new method
  with state in <snapshots>/../state/<season>; snapshots keep per-player league pieces (17 MB vs 7.3 MB). Old vs new
  (history_compare.csv): dynasty top-24 10%+ drops 27.6% -> 15.7%, 20%+ 9.8% -> 3.6%, Spearman 0.678 -> 0.678, top-24
  hit 0.461 -> 0.464; redraft 32.3% -> 21.6%, Spearman 0.643 -> 0.642. Median #1 by season 93k-132k (2019 McCaffrey
  year highest). `Trade_Values/history/METHOD` makes refresh step H swap the PC's local history once. Site
  value-history data rebuilt; its chart axis now goes past 100k.
- R34 league anchor: r = #1 raw / top-10 mean for 192 lineup leagues on every rebuilt snapshot 2018+ (anchor_grid.csv)
  plus 17,280 scoring x lineup settings at 2026 week 11. c_L = ANCHOR_C x exp(sum beta (x - x_ref)); lineup betas from
  the history (season-week effects removed). Reference league = exactly ANCHOR_C. Leave-one-season-out: league-to-league
  #1 spread (p10-p90) smaller in 8 of 9 dynasty seasons and 9 of 9 redraft. A weekly ratio version was rejected
  (matches #1 exactly but scale jumps 10%+ in 8.6% of weeks vs 1.2%). shared/engine.js anchorC and dv_10 anchor_league
  agree exactly.
  Scoring terms: first fitted on the 2026 week-11 preset grid only (the only week with every scoring; history was
  reference scoring only). Kyle asked why one week; the PC then reran 2023-2026 (65 weeks) under 7 one-change scorings
  (455 snapshots, scoring_grid.csv). Refit on all weeks, the effects are small and flip sign by season (dynasty half
  PPR -0.006, TE prem +0.011, pass TD -0.006/pt, first-down +0.004/pt); leave-one-season-out mean |log r gap| dynasty
  none 0.0358, multi-season fit 0.0393, one-week fit 0.0462; redraft 0.0263 / 0.0259 / 0.0261. So scoring terms are
  set to 0 (the one-week fit would have hurt). On the live tv.js across 192 lineups (reference scoring): dynasty #1
  99.5k-138.3k -> 101.4k-125.6k (p10-p90 105.4k-122.9k -> 106.3k-118.1k); redraft 108.4k-139.9k -> 109.1k-126.3k.
- Status: LIVE from the 11-29 overnight merge (F# and S# of this branch). Charts 13 (trade_adjustment/charts) and 14
  (research/league_anchor). Files: Trade_Market/tm_08_trade_adjust.R; Trade_Values/research/{trade_adjustment/ta_06,
  history_rebuild, league_anchor}; Trade_Values/history (rebuilt); dv_10, dv_15, refresh.sh, tm_weekly.sh; site
  shared/engine.js, shared/trade-adjust.js, trade-calculator, guide, value-history, data/history.
- Assumptions: A108 (league-specific anchor), A109 (weekly refit), A110 (history on the live method); A89 and A92
  updated. Issues 21, 23, 25 CLOSED; new issues 40-42. Recommendations R30, R32, R34 DONE; new R56-R57.

### 2026-11-29: Value stability and logged-values research merged (F#43); three follow-ups approved
- What: Kyle merged the research PR (value stability backtest, Bijan vs Gibbs, anchor and value-system tests, logged
  values + trade-type adjustment). Both approved builds were already live from 11-24 (F#44, F#45, S#37, S#38).
- Kyle 11-29: first "list them as future ideas", then "do all 3 of those follow ups": weekly refit of the calculator's
  trade-type coefficients (R30), rebuilding Value History on the new method (R32), a league-specific anchor (R34).
- Status: CLOSED (research); the three follow-ups APPROVED 11-29, being built (section 5). Housekeeping: this branch's duplicate A87/A88 renumbered A106/A107
  (A106 SUPERSEDED by A91/A92; A107 keeps "additive, not logged"); its issues 20-22 renumbered 37-39.
### 2026-11-29: Archetypes: aging/survival by style and "do top producers regress less?" (research, step 3)
- What: Kyle 11-29 "I agree. And let's test that" (the two step-2 follow-ups), then "Do what you recommend then
  resolve" (no changes; merged F#53). (a) Style vs aging and survival: still fantasy-relevant next season and
  next-season PPG change, baseline (production, age, age^2, pick) vs + style vs + style x age; QB uses the rushing
  layer. (b) Linear baseline vs PPG^2, spline in PPG, position-rank tiers, PPG x games credibility. Rolling origin,
  test seasons 2020-2025, paired player bootstrap; calibration by PPG band.
- Result: no holdout gain anywhere (both outcomes, all positions; TE style slightly worse on PPG). In-sample leads only:
  running QBs lose ~0.6 PPG/yr of age more than pocket QBs (p=.03) and receiving backs ~0.5 PPG/yr more than balanced
  backs (p=.035), i.e. the opposite of "receiving backs age better"; TE blockers keep roster spots (survival, not value).
  Top producers do NOT regress less: the linear baseline is calibrated across PPG bands; no curve beats it (best QB
  PPG^2 -0.03, CI to 0.000); top-12 QBs fall further than predicted (-1.0 PPG); WR top-36 / TE top-12 gaps vs the rest
  ~+0.3 / +0.65 PPG are not captured by any curve out of sample.
- Status: RESEARCH ONLY (F#53, merged 11-29). No change to values, aging curves or credibility. R53, R54 DONE (no change).
- Files: `Archetype_Research/AGING_AND_REGRESSION.md`, `ar_common.py`, `ar_08_aging_survival.py`,
  `ar_09_top_regression.py`, `tables/as_*.csv`, `tables/tr_*.csv`, `plots/as_*.png`, `plots/tr_*.png`.
- Assumptions: A105 reconfirmed (tags only). Existing credibility (A31) and aging assumptions unchanged.
- Possible problems: one season ahead only (dynasty runs to 2031); few old runners / receiving backs; ridge stand-in
  for live credible PPG; 2026 target partial.
- Recommendations: R55 (optional) retest the two age leads with the 2026 season and a multi-year survival model
  before any dynasty-curve use.

### 2026-11-28: Do archetypes double count production? (research, step 2)
- What: Kyle approved the archetype definitions ("Yeah that works for me": two-layer role x style, explosive RB and
  red-zone TE dropped) and hypothesised they "will double count with actual production due to our definitions".
  Tested: (A) how well production + age + pick identify each label (5-fold logistic, AUC); (B) rolling-origin holdout
  of next-season PPR PPG (test 2020-2025, train on earlier seasons; ridge) for baseline (this + last season PPG and
  games, age, log pick) vs + role, + style, + both, + raw usage inputs, archetypes only; paired player bootstrap;
  gradient-boosting robustness; (C) baseline holdout residuals by archetype (ANOVA; season-centred 2020-2024 check).
- Result: hypothesis CONFIRMED. Role layer is mostly production (AUC RB .80-.93, WR .88-.96, TE .71-.89); WR/RB style
  is new information (AUC .40-.75) but does not predict. No add-on lowers holdout RMSE at any position (best QB style
  -0.01, n.s.); style worsens RB +0.02 and TE +0.05 PPG (CI excludes 0); raw usage inputs no help either. Archetypes
  alone R2 .13-.43 = the same signal production carries. Lead only: baseline under-predicts WR alpha +0.68 and TE
  every-down +0.64 PPG (p .03/.05 of 8 tests) = top producers regress less, a PPG-curve question, not archetypes.
- Status: RESEARCH ONLY (F#53). Values, models, site unchanged.
- Files: `Archetype_Research/DOUBLE_COUNT.md`, `ar_07_double_count.py`, `tables/dc_*.csv`, `plots/dc_*.png`;
  `ar_03_rules.py` two_layer() now the approved version (A104 approved).
- Assumptions: A104 changed to APPROVED 11-28; A105 new (archetypes are descriptive tags, not value inputs).
- Possible problems: baseline is a ridge stand-in for the live credible-PPG blend; only next-season PPG tested (not
  aging, survival, games); 2026 target partial (weeks 1-12).
- Recommendations: R50 DONE for veteran values (no gain); R52 show archetypes as description tags only if Kyle wants;
  R53 aging/survival curves by style; R54 test "top producers regress less" as a PPG curve; R51 stays for prospects.

### 2026-11-28: Player archetypes by position: formal definitions (research, step 1)
- What: Kyle 11-28 "Yes let's create the archetypes first. Get a formal definition." Wrote measurable, plain-English
  definitions for the standard labels (QB dual-threat / hybrid / pocket / gunslinger / game manager; RB workhorse /
  receiving / power / explosive / committee; WR X / deep / YAC-gadget / big red zone / slot-possession; TE hybrid /
  receiving-move / red-zone / inline) from nflverse play-by-play, on-field ids, PFR snaps and NGS, 2016-2025 (2026 wks
  1-12 applied as examples); checked separation (PCA, k-means k=2-8, Gaussian mixture BIC, silhouette, ARI, depth-3
  tree), year-to-year stability, and college proxies. Predictive value NOT tested (step 2 waits for Kyle's approval).
- Result: rules are simple (a depth-3 tree recovers 79-95% of them) but the data has no natural separate groups
  (silhouette 0.05-0.08 for our labels, best 0.19-0.26 at k=2 for any clustering). The one natural split per position is
  the classic one: QB runner vs pocket, RB lead vs committee, WR short/slot vs deep/outside, TE receiving vs blocking.
  Labels are a real trait: same label next season 44-55% vs 22-29% chance; dual-threat QB 68%, workhorse 62%, inline TE
  75%; explosive RB (14% vs 13%), red-zone TE (8%), balanced lead back (9%) and gunslinger (24%) are near chance. A
  two-layer version (role x style) is steadier for RB/WR/TE style (kappa 0.39-0.44 vs single label 0.28-0.39); for QBs
  the rushing layer is the stable one (0.55), passing style is not (0.16). College proxies: QB rushing share AUC 0.89,
  TE receiving-yards share 0.75, RB power by weight 0.80 (n=7), WR deep by YPR 0.67, RB receiving back 0.50 (invisible).
- Status: RESEARCH ONLY (F#53). Models, values, site unchanged.
- Files: `Archetype_Research/` (ARCHETYPES.md write-up with all charts; ar_01-ar_06 Python; ar_labels_*.csv; tables/, plots/).
- Assumptions: A103 new (archetype definitions v1, thresholds), A104 new (two-layer role x style recommended).
- Possible problems: no public slot/alignment, routes or blocking data (slot = short aDOT, targets/snap stands in for
  targets/route, hybrid TE = every-down TE with targets); thresholds set and tested on the same seasons; 2026 has no
  participation file (no run tilt); roster positions misfile gadget players (Taysom Hill as inline TE).
- Recommendations: R49 (Kyle approves or edits definitions; prefer two-layer, drop explosive RB / red-zone TE as
  stand-alone labels), R50 (step 2 predictive test with thresholds frozen, out-of-sample 2024-25), R51 (cfbfastR
  play-by-play pull if prospect archetypes are needed).

### 2026-11-29: Top 12 2027 prospect post images (content only, F# this PR)
- Kyle 11-29: one X post per top-12 2027 prospect with images that explain WHY each is ranked where he is and let readers
  compare them ("a plain ranking bar chart just says this is their ranking"). Three images each; drafts only.
- Built `Prospect_Posts/pp_01_top12_posts.py`: (1) "Why he's rated" = pre-draft SHAP drivers with value and percentile
  vs past prospects at the position, then tier odds college-only vs with the mock pick; (2) top-12 heatmap of shared
  drivers as within-position percentiles + grades, elite odds, value, his row highlighted; (3) scorecard with
  pre/post/mixed grades, tier odds, value, proj PPG, mock range and three comps. 36 images + captions in project files
  `x_posts/top12_2027/`.
- Decisions: no player photos (none licensed in the repos or project files); initials badge in school colors (Kyle).
  Comps: Kyle asked that every input be turned into a percentile so each is judged fairly; importance weights chosen
  (A100). Order = site rookie rankings by Value (A101).
- Results worth knowing: Smith's comps Amari Cooper, Sammy Watkins, Ja'Marr Chase (99%). Four of the top 12 owe most of
  their rank to the mock pick (college-only grade B or C, mixed A/A+): Coleman (WR12 8% to 46%), Marsh, Lacy (C, RB8
  1% to 24%), Carr/Mestemaker. Several comps for later picks never had a top-60 season (Becker: Kevin White; Coleman:
  Jalen Reagor; Parker: Spiller, Mike Davis, Ka'Deem Carey).
- Possible problems: SHAP file predates the 11-23 regrade (issue 34); 12-game pace stats; draft-slot jumps inherit the
  hot early-pick WR odds (issue 32 on F#54). Solutions/recommendations: R46 (rerun before posting each week), R47.
- Kyle 11-29 follow-up: "I need the SHAP bars updated weekly as well." `Trade_Values/weekly_refresh/refresh.sh` now runs
  `pd_03_interpret.R` in step 4 (after pd_06/pd_11/pd_12/pd_14, guarded) and pushes `pd_<POS>_shap_prospects.csv` +
  `pd_pool.rds` to Football. Needs the PC copy in `Weekly_Refresh/` replaced before Tuesday 12-01 (issue 34).
- PC copy of refresh.sh replaced and verified byte-for-byte 11-29 (Kyle "okay to copy"); `E:\Claude\Weekly_Refresh`
  still holds the old copy (not reachable from this thread).
- Kyle 11-29: "a single master file that has all the prospect information within it including the shap values and every
  little information ... use the default values." Built `Prospect_Posts/pp_02_master_file.py` -> 
  `outputs/prospects_2027_master.csv/.json` + column dictionary: 135 prospects (93 pre-draft board + 42 mock-only), ~480
  columns (A102). Values come from the site engine in the site default league (`pp_values.js`, same numbers as
  /rookie-rankings/). pp_01 now reads those values too (top 12 unchanged). Site part merged early in S#44 (Kyle 11-29
  "merge all", Saturday hold waived): player profile section "Why the model rates him this way" for 2027 prospects (SHAP
  bars, six percentile tiles, three comps, downloads) + master file in `pre-draft/data/` (`pp_03_site_data.py` writes
  it). Tested 360/390/1280 px.
- Status: RESEARCH ONLY / content; refresh change LIVE on the PC from Tue 12-01.
- Kyle 11-29 follow-up on the master file: "1. All prospects. 2. Only on football repo but it should be CSV with JSON
  3. correct" (default league). Master file now covers every class: `outputs/prospects_master.csv/.json` + column guide,
  1,424 prospects, ~530 columns (A112, renumbered from duplicate A103, supersedes A102). Past classes get today's dynasty/redraft value, post-draft grade
  row, real-pick comps (never themselves). `pd_03_interpret.R` now scores all classes (vectorised value lookup); until
  the PC copy is replaced, pre-2024 QB/RB/WR SHAP are rebuilt exactly from the linear models and TE is blank (issue 35).
  Site downloads removed (S#45); the profile section stays.

### 2026-11-26: Open license and credit requirements (S#43, F#52) LIVE
- Kyle 11-26: "I like open sourcing my stuff, I just want permission. I also don't mind other AI connecting to my site,
  I just want credit." Then "Live now" (Saturday-batch hold waived; merged same day).
- Read as: everything open, credit required; ask-first only for what the credit rule does not cover. Chose CC BY 4.0
  (A95) for everything Prospect Actuary makes, MIT for code (A96). Third-party data not relicensed.
- Site (S#43): `LICENSE`, `LICENSE-CODE`, new `/use/` page (Research > "Use and credit": free uses incl. AI training,
  copy-ready credit lines, BibTeX "Cite this", ask-first list via GitHub issue, what is not covered), `shared/nav.js`
  footer license line + "Source: Prospect Actuary, kylemschyma.github.io/prospect-actuary" line under each section with a
  data table (5+ rows), chart or large image + ImageObject license JSON-LD; static `<link rel="license">` + schema.org
  JSON-LD (WebPage; Dataset with CSV links on pre-draft/post-draft/trade-values) inside every `<!--share-->` block;
  `CITATION.cff`, `llms.txt`, `robots.txt` (allow all), `CREDIT.md` in data folders, `value-research/data/NOTICE.md`
  (Dynasty Daddy / DynastyProcess files excluded). No log-ins, no bot blocking.
- Football (F#52): `LICENSE` (CC BY 4.0 for write-ups/results), `LICENSE-CODE` (MIT), `CITATION.cff`, README section,
  `Trade_Values/tv_page_template.html` given the same license block (copied to the PC's Football2_Dynasty).
  Project file `x_posts/weekly/tools/site_rookies.js` now also rewrites the JSON-LD description (backup kept).
- Refresh safety: grade pages only swap `window.PD=` lines; trade-values is rebuilt from the template (updated in both
  places); rookie pages copy the pick-pockets share block; visible credit lives in nav.js, which every page loads.
- Tested 360/390/1280 px on 21 pages: no sideways scroll, no page errors, license line on every page.
- Possible problems: robots.txt and llms.txt only count at a host root, and this is a project site
  (kylemschyma.github.io/prospect-actuary/), so crawlers will not read them automatically (issue 30, R37); visible
  credit lines are added by JavaScript (non-JS scrapers see the JSON-LD and footer source text instead); CSV files carry
  no credit row on purpose (would break parsers); CC BY cannot force credit from people who ignore it.
  Recommendations: R37 (user-site root repo), R38 (share/download-image button that stamps the credit).

### 2026-11-26: 2027 rookies rounds 3-4 page + weekly Wednesday swap (S#42) LIVE
- Kyle 11-26: "Yes swap in new pic each Wednesday. Also, do rounds 3-4 as well" ... "In a separate page". Read "rounds
  3-4" as rookie-draft rounds 3-4 (ranks 25-48 in a 12-team league), matching the top 24 = rounds 1-2 page.
- New page `/rookie-rankings-3-4/` (Prospects nav "2027 rookies, rounds 3-4", sitemap): same image + text table as
  `/rookie-rankings/`. Both pages are now written by `x_posts/weekly/tools/site_rookies.js` (project files; uses
  extract.js + render.js, the site's own engine on committed data; nothing hand-entered).
- Scheduled task "Wednesday site swap: 2027 rookie rankings pages" (Wed 8:12 AM Central, after the 7:38 rookie X draft;
  ends after 2027-01-07): pulls main, checks a "Weekly refresh" commit landed since Tuesday, runs site_rookies.js, tests
  at phone widths, PR + self-merge, posts the images. No change -> no PR.
- Tested 360/390/1280 px both pages: no sideways scroll, no JS errors, 24 rows each.
- Possible problems: a failed Wednesday run leaves last week's images (page dates show which week); mock-based grades
  only move when a mock is added or pd_09/11/12 rerun, so weekly changes are mostly from value/replacement shifts.
  Known issue 29 updated: pages now refresh weekly.

### 2026-11-26: 2027 top 24 rookies page (S#41) LIVE
- Kyle 11-26 asked for the updated top 24 2027 rookies (class rank, player, school, positional rank, plus extras), then:
  "Photo please and push it live on the site". New page `/rookie-rankings/` (Prospects nav "2027 top 24 rookies",
  sitemap): the weekly rookie X image (mixed model, Kyle's 4 mocks by median pick, Nov 24 refresh / week 11, 12-team SF
  full PPR 2 FLEX) plus an expandable text table (rank, player, school, position rank, grade, value, mock pick range).
- Numbers come from the site's own engine via `x_posts/weekly/tools/extract.js`; nothing hand-entered. No model,
  value or refresh change.
- Tested at 360/390/1280 px: no page sideways scroll, no JS errors, nav highlights the page.
- Possible problems: the page is a static snapshot and does not update with the weekly refresh (it says so and links
  the live 2027 mock board); image text is small on phones (the text table covers it). Recommendation: if Kyle wants it
  kept current, copy the new Wednesday image and table in after each refresh (or generate it in the refresh; issue 29).
### 2026-11-25: 2027 rookie pick pockets vs past classes (research)
- Kyle shared a summary of a Dynasty Domain video ("2027 Picks Are GOLD"): 2027 ranks 1.01 S-tier, 1.02-04 5th, 1.05-08
  7th, 1.09-12 3rd, 2.01-06 2nd, 2.07-12 1st, Rounds 3/4 ~1st of 13 classes, WR-driven depth, buy 2nds, 3rds/4ths as
  throw-ins. Tested as a hypothesis with our own models (`Pick_Pocket_Research/`).
- Method: every drafted QB/RB/WR/TE 2010-2026 plus the 2027 board, three lenses (pre-draft only, post-draft at the actual /
  mock-median pick, mixed live), priced with the site engine (`prospectValue`) in site default, 1QB, TE-premium and the
  trade-market league; pick k = k-th best prospect by value (reproduces the site's 1.01-4.12 values). Pockets ranked vs
  2014-2026 (13 classes) and 2010-2026. Realized check 2010-2021; Monte Carlo over mock pick range and non-declarations;
  market = trade-market generic "mid" pick per round put on our scale by rank. Dynasty Daddy's public API has no pick values.
- Result (mixed, SF, rank of 14): 1.01 6th (Smith 1.10x an average 1.01), 1.02-04 11th, 1.05-08 11th, 1.09-12 8th,
  2.01-06 9th, **2.07-12 3rd, Round 3 1st, Round 4 1st**. Agree on 1.01, the weak middle first and late depth; disagree
  on 1.02-04 (below average) and 1.09-2.06 (average): the depth starts at 2.07, not 1.09. Every lens shows the same shape.
  Depth is not WR-driven: picks 1.09-3.12 are 43% WR (history 48%) and 21% QB (history 8%); the WRs are 1.01-1.04.
  2025 RB-driven confirmed (43% RB). 1QB: 1.05-1.12 weaker (0.87x). Realized check: per pocket, luck SD (~1 hit) is 2-3x
  the between-class signal; summed over 1.09-3.12 expected vs actual Spearman .72; 2027 depth = 5th of 18 (+0.8 hits).
  Curve: 1.06 to 2.02 keeps 51% (normal); 2.01-2.12, 2.07-3.06, 3.01-4.12 are the flattest of 18. Market vs our mid pick:
  1st 0.73x, 2nd 0.73x, 3rd 0.32x, 4th 0.09x, so 2nds are not cheaper than 1sts; 3rds/4ths are where the market and we
  differ most. Late-2nd edge needs most prospects to declare; the R3/R4 edge survives, but unmocked prospects (priced
  without capital) lift it (1.29x/1.19x without them).
- Status: RESEARCH ONLY (F#49). Values unchanged. A97, A98 new. Issues 32, 33. R40.
- 11-26 (Kyle asked): five site-style graphics (2027 by pocket vs all classes since 2010; 2027 vs 2026, 2025, 2024 head to
  head; past classes at real draft capital, draft-day view) put on a new static page `/pick-pockets/` under Prospects (S#40).
  Images are a Nov 25 snapshot, not refreshed weekly. Sources: project files `x_posts/pick_pockets_2027/` (graphic.html,
  compare.html, compare_data.json). Kyle wants public graphics framed as his own findings, not comparisons to other creators.

### 2026-11-25: Five-grade scale A+ / A / B / C / D (F#46, S#39) LIVE
- Kyle 11-25: "Let's do those 5 groups then and rename them as such: A+, A, B, C, and D." Kyle first chose the Saturday
  batch, then said "just do it now" the same evening: F#46 and S#39 merged 11-25. New cuts (percentile within position, drafted 2010-2023): **A+ 95-100, A 85-95, B 65-85,
  C 25-65, D 0-25**. Old -> new: A+ -> A+; A, A- -> A; B+, B -> B; B-, C+, C, C- -> C; D, F -> D (bands nest exactly).
- Model parity: pre-draft (pd_06), post-draft (pd_07), 2027 mock (pd_09) and mixed (pd_11) all write the new scale; bands
  in the validation tables are now the five grades. Scores, percentiles, odds, values and the mixed faller set are
  unchanged (pd_11 keeps A_RANGE = A+, A, A-, which is exactly the top 15% on either scale; the same 90 fallers before and after, checked on the converted file).
- New `PostDraft_Model/pd_15_grade_scale5.R`: converts saved grade files in place (letter fields only, token by token,
  so quoting and number formats stay; rebuilds validation / by-round / scale tables; safe to rerun, verified identical
  on a second run; A+ rows of the rebuilt validation tables match the old ones exactly). `pd_10` and `rf_02` call it
  automatically if they see old letters, so a missed PC copy self-heals at the next refresh.
- Site: pre-draft, post-draft and player pages (grade lists, filters, findings, round-band table, D misses, scale text),
  guide (scale explanation, hit rates, calibration chart regrouped by n-weighted old grades: A+ 81/93%, A 53/67%,
  B 31/30%, C 16/15%, D 6/9% said/hit), research page text. Repo copies of both boards patched the same way. Docs:
  MODELS_GUIDE, MODELS_TECHNICAL_REFERENCE, model READMEs.
- New hit rates (any tier, drafted 2010-2023): pre-draft A+ 69%, A 53%, B 31%, C 16%, D 13%; Adjusted A+ 91%, A 54%,
  B 39%, C 11%, D 3%.
- Tested: phone 390px and desktop, pre/post/plain-post/player/mock-player/guide/home: no JS errors, no sideways scroll,
  no old letters left except class grades (separate scale, unchanged).
- Possible problems: (1) the cut was chosen after seeing the data (in-sample), so its Brier gain is optimistic;
  (2) Track Record keeps its frozen 11-grade boards and old A/B/C/D-F bands (a published record; issue 27);
  (3) class grades (pd_04: A, A-, B, C, C-, D, F) still use the old letter style (issue 28); (4) the PC must get the new
  scripts before the 12-01 refresh, else pd_06 writes old letters (rf_02/pd_10 convert them, but the repo CSVs flip
  back and forth for a week); (5) `Trade_Values/dev_role_layer` rf_02 copy not updated (dev only).
- PC (11-25): scripts copied (no PC-only edits found), pd_15 run twice with identical counts (pre A+ 69 / A 132 / B 320 /
  C 542 / D 319; post A+ 73 / A 169 / B 252 / C 529 / D 328; 90 fallers), backups in `backup_pre5grade_2026-11-25`
  in Football2_PreDraft and Football2_PostDraft, `rf_02_predraft_page.R.bak_2026-11-25` in Weekly_Refresh.
- Status: LIVE 2026-11-25. A93 SUPERSEDED, A94 new. Issues 26 (closed), 27, 28. R35 done, R36.

### 2026-11-25: Do B and C grades differ? (research, part 2)
- Kyle asked for the same tests on B+/B/B- and C+/C/C- (`Grade_Tier_Research/gt_02_bc_tiers.py`, same data and tests).
- Result (adjusted; post-draft the same): **B+ vs B no difference** (any tier 39% vs 40%); **B vs B- is a big cliff**
  (40% vs 16%, p<.001; PPG 7.6 vs 5.0); B- vs C+ a small lean (16% vs 9%, p=.22); **C+, C, C- flat** (9/12/6%, all
  p>.14; C vs C- PPG 4.5 vs 3.4, p=.009); C- vs D and D vs F not different. Pre-draft: gentle slope, no significant
  adjacent B/C gaps except C+ vs C (p=.05). Percentile still predicts inside B (p=.0001), not inside C.
- Splits (LOCO Brier, class bootstrap): merging B+/B is significantly better (adjusted any tier -.0015); B 65-85 /
  C 25-65 (B- joins C) better still (-.0023) but chosen after seeing the data. Outcomes form ~5 groups:
  A+ | A, A- | B+, B | B-, C | D, F.
- Status: RESEARCH ONLY (same PR, F#46). Grades unchanged. A93 updated. Issue 26 updated. R35 updated.

### 2026-11-25: Do A+, A and A- grades differ? (research)
- Kyle asked whether the top three grade tiers are meaningfully different. Data: 1,108 drafted QB/RB/WR/TE 2010-2023,
  LOCO grades from `pd_post_player_grades.csv` (pre-draft, plain post-draft `*_draft`, and the mixed "Adjusted" grade),
  outcomes = top / top-2 / any tier in NFL years 1-3 and yrs 1-3 PPG. Tests: Wilson CIs, CMH by position, within-position
  permutation for PPG, Fisher by position, logistic trend inside the top 15%, power, LOCO Brier of alternative cuts.
- Result: **A+ vs A is a real gap in all three models** (adjusted: any tier 91% vs 62%, p=.001; top tier 55% vs 26%,
  p=.003; PPG 13.5 vs 10.6, p<.001). **A vs A- is a lean, not proven**: adjusted any tier 62% vs 47% (p=.08), top-2
  p=.045, PPG p=.16; post-draft borderline (any tier p=.04); pre-draft A- actually did slightly better than A (noise).
  Post-draft A- vs B+: no gap (44% vs 45%). With ~55-75 players per grade only gaps of ~21-26 points are detectable.
  Inside the A range the percentile still predicts strongly (adjusted any-tier odds x9 per 10 pctile, p<.0001), so the
  information is real but the 5-point bins are narrow.
- Alternative cut points (LOCO Brier, class bootstrap): one merged A band is significantly worse (post/adjusted); two
  bands (A+ 95, A 85) ties the current three; nothing beats the current scale.
- Status: RESEARCH ONLY (this PR). Grades, values and the site unchanged. Files: `Grade_Tier_Research/` (script
  `gt_01_tier_tests.py`, CSVs, 3 charts, README). A93 new. Issue 26. R35.

### 2026-11-24: Steadier values: EWMA 0.7 on credible PPG and a top-10 anchored 100k scale (F#45, S#38)
- Kyle 11-24 approved the steadiness candidate subject to a faithful R rerun with a holdout. Rerun on the PC (hv_01
  method, real dv_10 / dv_11, 1,692 weekly snapshots 2018-2025, 12 settings; files on the PC in
  `Football2\research\steadiness_rerun\`, not in the repo): the candidate (k1 x1.25, EWMA 0.7, top-10 anchor) passed only
  by 0.0006 on rest-of-season RMSE (+0.0294 of a +0.03 limit); the setting picked on 2018-2022 alone (k1 x1.5, EWMA 0.6)
  FAILED (+0.060). Kyle chose the safer setting (decision card 11-24): **k1 unchanged, EWMA a = 0.7, top-10 anchor**.
- Holdout 2023-2025 for the chosen setting vs live: top-24 dynasty weeks with a 10%+ drop 26.4% -> 13.9% (-47%), 20%+
  drops 8.7% -> 2.7%, ROS RMSE +0.014 PPG (limit +0.03), next-season top-50 RMSE +0.008 (limit +0.02). Steadier in
  every season 2018-2025.
- Build: dv_10 `EWMA_A = 0.7` (credible PPG = 0.7 x this week + 0.3 x last published, unrounded state in
  `Trade_Values/cppg_state/`, one CSV per scoring variant, seeded from a week-11 rerun; no smoothing in week 1, for a
  player with no earlier row, or a week against itself); `K1_MULT = 1`; `anchor_top()` with `ANCHOR_C` dynasty 1.33 /
  redraft 1.31 (2023-25 mean of #1 / top-10 average for this setting) used by dv_10, dv_11, dv_13, dv_15, rf_04 and
  `shared/engine.js`. History (hv_01) keeps the old method (no smoothing, #1 = 100k) so it never touches live state.
- Checks (scratch copy on the PC): all 7 refresh gates passed; 6a 1e-13; 6b max 11 / 15 / 39 (dynasty / redraft /
  picks, limit 100); control with the old engine.js failed 6b by ~20,000. Week-11 rerun: credible PPG and every rank
  identical to live; only the scale moves (dynasty +11.2%: #1 JSN 111,176; redraft +9.2%: #1 Gibbs 109,194). A +1 PPG
  shift in last week's state moves every credible PPG by exactly 0.3.
- One-time effects on 12-01: movers show everyone up ~9-11% (archive is on the old scale); dv_15 board-vs-pick numbers
  scale the same way.
- PC copy after merge: dv_10, dv_11, dv_13, dv_15, tv_page_template.html -> Football2_Dynasty; cppg_state/*.csv ->
  Football2_Dynasty\cppg_state\; rf_04_archive.R -> Weekly_Refresh.
- Status: LIVE from the 12-01 refresh (site engine live on merge). A30 SUPERSEDED in part (scale), A91-A92 new.
  Issues 23-24. R32-R33.

### 2026-11-24: Nov 28 site batch done early: redesign Phase 1 and approved value changes (F#44, S#37)
- Kyle 11-24: "Lets do all the Nov 28 work right now including the Redesign, Phase 1". Source of truth:
  project files `site_redesign/redesign_handoff_2026-11-24.md` and `saturday_2026-11-28_plan.md`.
- **Redesign Phase 1 (site, presentation only):** navy + teal tokens in `shared/theme.css` (accent #107F80, darker than
  the handoff's #148A8A so white text passes 4.5:1, A87); grade badges by family (A/B/C/D/F tints); 16px body; nav
  Values / Usage / Prospects / Tools / Research with the logo as home (2.5); new homepage (hero, search, three core
  cards Values / Usage / Prospects, "What changed this week" tabs with value movers, evidence strip, supporting tools,
  methodology statement, quiet footer; quick calculator, pick grid and freshness table removed); short intros with
  methodology folded into details on boards, Values and Breakout Watch; "Adjusted" replaces "Mixed" as the consumer
  label (mixed model stays the methodology name); Buy / Sell renamed Breakout Watch under Usage with a "2026 preseason
  list" badge (no weekly usage score; handoff rule 12); share tags (Open Graph / Twitter card, favicon, 1200x630
  card image, `sitemap.xml`). URLs unchanged.
- **Prospect boards:** 2027 class by default (`?class=` overrides, `all` = every class); new Class Rank column = overall
  rank within the class across positions, in the board's current order (Value or percentile); column stays "Value"
  (Kyle) with a "Grade vs Value" explainer that links to Values.
- **2027 rookie picks through round 4 (4.12 in 12 teams)** in the engine, calculator, Sleeper page, moves, search and
  Market Check; R side: dv_15 checks 4 x teams picks, dv_13 prints 1.01-4.12, dv_14 pulls DD 2027 1st-4th picks,
  tm_07 writes 2027 mid 1st-4th market prices. Existing player and pick values unchanged (256-league check: 0 diffs;
  +2,816 new pick rows; 12-team 4.12 = 3,784).
- **Market Check:** labelled fixed league 12-team superflex half PPR (badge says so, cannot be changed there); all
  sources now rank-matched (our value at the market's rank) and the table shows ranks and positional ranks only (no
  curve fit, no package power, A88 supersedes A83 for display); moves list market and our ranks per player; new
  "2027 rookie picks, rounds 1-4" table (market: what player rank the pick trades like; ours: our slots' rank range).
  Trade market picks from tm.js now; Dynasty Daddy picks after the next dv_14 run; DynastyProcess picks live.
- **Trade Calculator:** verdict sentence fixed (percent = how much more the bigger side gets, "you get / you give"
  wording, no "the you" typo). New secondary line "Adjusted for trade type" for dynasty trades with 3+ assets and no
  picks (`shared/trade-adjust.js`, coefficients from F#43 `ta_01_fit_market.py`, system ADD, 68,903 DD trades; 1-for-1
  unadjusted; throw-in pieces under 25% of the best asset phased out). Our additive verdict and values unchanged (A89).
- **Not built (Kyle held 11-24):** sign-off box, player notes, review sheets; profiles leading with odds (Dec 12);
  table presets, league drawer, trade tray (Dec 5).
- **Steadiness candidate** (in-season k x1.25, EWMA a = 0.7, top-10 anchor): R point-in-time rerun with a 2023-2025
  holdout running on Kyle's PC; ships only if it passes (see the next entry when it lands).
- Template: `Trade_Values/tv_page_template.html` regenerated from the live page (only the data line differs); must be
  copied to the PC's Football2_Dynasty with dv_13 / dv_14 / dv_15 before Tuesday, and tm_07 to the trade-market folder.
- Status: LIVE (F#44, S#37). Assumptions A87-A90. Issues 20-22. Recommendations R29-R31.
### 2026-11-24: Kyle approves two value changes for the Saturday 11-28 batch
- What: Kyle approved (1) the trade adjustment on ADDITIVE values: adj(type, g) per trade type, g = best-asset gap,
  fitted on Dynasty Daddy trades with 1-for-1 left unadjusted (ta_01 default), used for calculator verdicts; values
  stay additive and unlogged; and (2) the steadiness candidate: in-season k x 1.25 + EWMA a = 0.7 on credible PPG +
  100k scale anchored on the top-10 average.
- Status: APPROVED, to build Sat 2026-11-28. Not live yet.
- Build notes: run the PC rerun (done 11-24) (faithful PC rerun + holdout) first and stop if it fails; add smooth small-asset weighting to
  the adjustment so a bench throw-in cannot flip a verdict (built 11-24, A89); refit the adjustment weekly with tm_weekly.
  The adjustment pulls multi-player verdicts toward market prices; frame it on the site as such.
- Assumptions: A30 (#1 = 100,000), A44 (no consolidation premium), A106 (no smoothing) and the "no adjustment" half
  of A107 change on build; "no logging" in A107 stays.

### 2026-11-24: Logged values + trade-type adjustment (research only)
- What: Kyle's proposal (do not implement): log the values for stability, and drop additivity only with a trade value
  adjustment that depends on the gap between each side's best asset and the trade type (1:1, 2:1, 2:2, 2:3, 1:3,
  3:3...). Tested additive (live) vs ln(1 + raw/c), c = 5/20/60, each with adj(type, g) = a + b g + c g^2,
  g = ln(best asset / other side's best asset). Fitted on 68,903 Dynasty Daddy dynasty trades (Sep 8 - Nov 20, last
  14 days held out) and on realized points (simulated trades from the history, fit 2018-21, test 2022-24).
- Result: (1) Logging cuts top-24 10%+ drops from 25.6% to 9.2% (c=60), 3.9% (c=20), 1.3% (c=5), but only by
  squeezing the scale (#24 = 73% of #1 at c=20 vs 40% live); ranks and rank moves are identical. (2) With the type +
  gap adjustment, additive matches accepted trades best in every type (normalized holdout error 1v2 0.23 vs log
  0.36-0.55). (3) Most of the gap term is our price vs the market's (our 1-for-1s differ ~2x from the market); the
  pure type premium vs a 1-for-1 at the same gap is +35-49% for the lone player in 1v2, +60-88% in 1v3. (4) Kyle's
  design (1-for-1 untouched, type adjustment on top) makes multi-player agreement WORSE: additive 0.80 -> 0.98, log
  c=20 1.03 -> 1.18, c=60 0.84 -> 1.08, c=5 1.50 -> 1.27: our additive scale is already steeper than market
  straight-up prices by about the package premium. (5) Realized points: the adjustment adds nothing (error ~1.09 for
  every system); additive is already about fair; unadjusted logs favour the 2-player side. (6) A type switch makes
  throw-ins swing verdicts (100 v 50 = +100% as a 1-for-1, +31% after adding a 5-point bench player).
- Status: RESEARCH ONLY (Football PR #43). Nothing live changed. Recommendation: keep additive, do not log; use A91/A92
  for steadiness. A107 new.
- Files: `Trade_Values/research/trade_adjustment/` (ta_00-ta_05, CSVs, charts 09-12, README). Raw trades private.
- Assumptions: A107 new; A30 and A44 unchanged.
- Recommendations: done 11-24 (calculator adjustment with throw-in guard shipped, A89).

### 2026-11-24: Value stability backtest: steadier top values (research only)
- What: Kyle: top values drop too often week to week; backtest adding consistency, maybe with Bühlmann-Straub. Tested
  on the point-in-time history (186 snapshots): larger in-season k, textbook B-S k (EPV/VHM), k fitted per week group
  and per horizon (rest of season, next season), trimming extreme games, EWMA smoothing of credible PPG, anchoring the
  100k scale on the top-10 average, and a k x EWMA x anchor grid. Rolling origin; scored 2018-2025.
- Result: live top-24 dynasty values drop 10%+ in 25.6% of weeks (33% in 2026). Causes: a bad game moving credible
  PPG 59%, the #1 = 100k rescale 15%, injury/status 15%, clock/replacement 10%. Leverage: 1% in credible PPG = ~2.7% in
  dynasty value. Textbook B-S k (1.2-2.0) is jumpier AND less accurate (its complement is the position mean, ours is
  the player's history); horizon-fitted k lands near live k1. Trimming games rejected (ROS RMSE 3.462 -> 3.564).
  Candidate k x 1.25 + EWMA a = 0.7 + top-10 anchor: 10%+ drops 25.6% -> 15.4%, 20%+ drops 9.5% -> 3.3%, rank moves
  3.7 -> 2.9; ROS PPG RMSE 3.462 -> 3.478, next-season top-50 RMSE 3.620 -> 3.600, Spearman -0.002 / -0.001. Without
  the anchor (keeps #1 = 100,000): 18.4% drops. Fewer big drops in every season 2018-2025.
  Kyle follow-up (dynasty values are predictions; Bijan 42,700 vs Gibbs 85,800): the gap is 2026 PPG 28.1 vs 19.8 over
  10 games, projected 2027 PPG 23.0 vs 17.7, doubled by subtracting replacement. Top-12 projections ARE over-separated
  in hindsight (calibration slope 0.52, 90% 0.23-0.77), but two rolling fixes (knot shrink, top-tier recalibration)
  made next-season top-24 RMSE worse (3.76 -> 3.83): rejected for now.
  Kyle follow-up 2 (anchor the 2nd/3rd/5th player at 100k, let the top float): no steadier (10%+ drops 25.6% at #2,
  23.6% at #3, 24.4% at #5 vs 21.6% for the top-10 average) and #1 reaches 142k-216k; averaging is what steadies.
  Kyle follow-up 3 (best system with no anchor, still exponential; vs_09): points with one fixed unit 26.3% drops
  (no better); points^1.25-2 jumpier (32-42%) and stars over-priced in realized terms (top-3 star / equal-value pair
  realized 0.65-0.73, live 0.86); rank-exponential 100k x e^(-0.024 (rank-1)) 18.1% drops and 1.01 fair (candidate
  model 12.8%, 0.93). Market pays the opposite (+48% for the lone player). Research only; A30 unchanged.
- Status: RESEARCH ONLY (Football PR for this branch). Nothing live changed. Dynasty measured with a surrogate (slope of
  the live model's value on credible PPG within each player-season), not an R rerun.
- Files: `Trade_Values/research/value_stability/` (vs_00-vs_04, results CSVs, charts, README).
- Assumptions: A106 new (values recomputed fresh each week, no smoothing); A30 and A31 unchanged, notes added.
- Recommendations: done 11-24 (F#45, S#38: EWMA + top-10 anchor shipped, A91, A92).

### 2026-11-24: Backup QB values (research only)
- Kyle (11-23/24): QBs tagged Backup get 0 redraft value; starters on IR (Maye / Daniels / Lamar type) keep redraft value
  with at least 4 fewer games (model 4, adjust later); future value kept for young consistently good backups and
  high-draft-capital backups with few snaps. Fit P(backup becomes a starter within 1-2 years) x value of starting,
  backtest, compare models. Also check Drake Maye's Backup tag (18.8k redraft / 34.7k dynasty at the site default).
- Built (Python, cloud, nflverse open data + the point-in-time snapshots): `Trade_Values/research/backup_qb/` bq_01-bq_04,
  logs, CSVs, figs, README. Report: https://claude.ai/artifact/M1h5RGzxeiZFTRwNNNzGk7
- **Maye:** ESPN depth chart moved him QB1 -> QB3 on 11-22 during NE's week 11 bye; ACT, no injury status, listed week 12
  starter: a data glitch (board shows 4.9 expected games left). Other last-starter mismatches are real (Daniel Jones cut
  by IND before week 12; Carson Beck back at ARI QB1).
- **Starter chance:** 707 backup seasons 2012-2023 (fewer than half the team's starts, did not open the season as the
  starter, on a roster at season end); 10.6% started half a season within 2 years (7.2% next year). Kyle's five-factor
  logistic regression (age, credible spot-start PPG vs QB24, starts, log pick + undrafted, years in league): test
  2020-2023 AUC .836, Brier skill 14.9%. GLM + history, elastic net, random forest and xgboost never beat it with a
  bootstrap interval excluding 0 (RF best on leave-one-season-out, BSS .151 vs .136). Age and years in league correlate
  .97 (entering young matters); pick weak once starts are in.
- **Future value (2016-2020 backups, models fit 2006-2015):** hurdle V2 = M1 chance x gamma-GLM value if starting:
  RMSE 36.6 vs live 39.8 (bootstrap -3.2 [-6.2, 0.0]); totals 0.94 vs live 0.67 of realized. Young (<=25) picks 1-64:
  live 0.29, V2 0.51 (Kyle's hunch holds; Mahomes/Hurts/Lamar still missed). Veterans 30+: live 1.07, V2 0.76. On
  board-tagged Backups both are calibrated (0.99 / 0.96). Tweedie GLM rejected (explodes), Tweedie GBM too low (0.37).
- **Rule A (Backup = 0 redraft):** 2,974 Backup snapshot rows 2016-2025: RMSE 7.54 live vs 7.85 at 0; live already gives
  0-start backups ~0; ~10% of rows realize value (Herbert 2020, Tannehill 2019 takeovers).
- **Rule B (IR starters, team games left - 4):** 2022-2025 IR starters played 0.8 of 6.7 games left; rule 2.9, live 1.7.
  Played again: 71% with 11+ games left, ~22% with 7 or fewer. Rule x 0.59 (calibrated 2020-2025, in-sample) has the
  lowest value RMSE in 2022-2025 (7.99 vs live 8.66, rule 8.73). Small samples (17 players 2022-2025).
- Status: RESEARCH ONLY (F#42). Assumptions A173-A176. Recommendations R111-R114. Issues 78-79.

### 2026-11-23: Contending / Rebuild toggle for Market Check moves (site S#36)
- Kyle: add a contending/rebuild toggle to Best market moves; trades stay equal in value and follow the same rules, but
  prioritize (> 50%) the team's need: contend = redraft/now value, rebuild = future value; a contender gives a future
  piece for a contending piece and vice versa. "If the market check page doesn't have that data, then use the ratios
  from our own values to give them 'pseudo' values."
- Built (page only, `value-research/index.html`): toggle Best value (default, unchanged) | Contending | Rebuild,
  remembered per browser (`pa-vr-goal`). Dynasty only. Each player's market value is split with OUR ratio: future share
  = (our dynasty value minus its rest-of-2026 part) / our dynasty value (same split as /moves/); now share = 1 minus it.
  Contending (Rebuild) move: market-fair as before (1:1 prices for pivots, 2:1 prices for uptier/downtier), same shape
  rules (same-position lead piece > 50%), our dynasty values within 10% of each other, the side you get carries over
  half of the trade's pseudo now (future) value and more than 10% and >= 1,000 more than you give, and you give up more
  pseudo future (now) value. Ranked by pseudo need value gained. Works for all three sources (DD/DP on rank-matched values).
- Examples (trade market, 11-23 data): contending pivot Jeremiyah Love -> Christian McCaffrey; rebuild the reverse;
  rebuild downtier Gibbs -> Kenneth Walker + Brock Bowers.
- Assumption A86. Status: site PR S#36.

### 2026-11-23: Uptier / downtier shape rule (site S#35)
- Kyle (example he likes: A.J. Brown + Tucker Kraft -> Carnell Tate): the two-piece side must be led by a player at the
  single player's position, a tier or so lower (below the single player on market value), holding more than half of
  that side's market value; the other piece makes up the difference (any position). Applies to uptiers and downtiers.
- Status: site PR S#35. Assumption A85 updated.

### 2026-11-23: Market moves for every source; weekly trade-market update
- Kyle: "I want the trade data updated weekly. If our values aren't directly comparable (dynasty daddy/process) we will
  have to base it off of similar positional/overall ranking values. When it comes to a downtier, we need the same
  position back and then any position after that. Pivot can be any position. Actuarial values are included in ours."
- Page (S#34): Best market moves now show for all three sources. Dynasty Daddy / DynastyProcess use rank-matched values
  (each player gets our value at the same overall rank in that source's list; packages add on that scale). Downtier
  requires one returned piece at the same position as the player given; uptiers the same (one of the two given matches
  the received player's position; Kyle 11-23). Roster-spot caveats removed (our values
  already carry the actuarial parts).
- Weekly: `Trade_Market/tm_weekly.sh` (+ `tm_weekly.cmd`, Task Scheduler Tuesday 5:00 AM on the PC, from
  `Football2/research/dd_trades`): tm_01 dynasty pull of new weeks (TM_TYPES=Dynasty), tm_04 4-shape refit (~1.5 h),
  tm_07 -> `out/tm.js` (`tm_07_site_data.R`, an R port, because the PC has no Python; the .py stays for the cloud). refresh.sh step 4c copies tm.js to the site and the aggregate CSVs + scripts to
  `Trade_Market/` when it changed; a failed 5 AM run keeps last week's file. tm_04 meta now carries first/last trade dates.
- Status: S#34 OPEN; PC scheduling via Remote Control. Assumption A85; R28 DONE (weekly), R27 open (redraft).

### 2026-11-23: Trade market source on Market Check (S#34)
- What: Kyle chose to show the curve-matched trade-market values on the Market Check page as a third source (dynasty
  only), with the situations where the market doesn't add up listed beside them.
- How: `Trade_Market/tm_07_site_data.py` writes `value-research/data/tm.js` (log 1:1 value per player at the page's
  league: 12 teams, 0.5 PPR, SF, 8 starters; from the 4-shape run). The page fits one power in the browser so the
  market's top-150 curve matches ours (2.03 at this league), shows Our value / Market value next to the ranks, and a
  note box: 1-for-2 ~+20% for the single player, 2-for-3 ~+5%, bigger packages not used, close swaps, settings the
  market barely prices, recency, rare players. Rank correlation top 150: .86.
- Best market moves (Kyle: "publish the 1:1, 2:1 versions. 1:1 is pivot section, 2:1 is uptier/downtier"): with the
  Trade market source selected the page lists Pivots (1-for-1: market 1:1 prices within 10%, our dynasty value gain
  > 10% and >= 1,000; best target per player given) and Uptier / Downtier (2-for-1: market 2:1 package prices, i.e. the
  1:1 values to the power 2.546 at which held-out 1-for-2 trades balance, two pieces within 10% of the single player;
  same gain rule), top 200 players, plus a "moves for one player" search. Our values don't credit the roster spot an
  uptier frees.
- Status: site PR S#34 OPEN (awaiting Kyle's merge). tm.js is a static snapshot (not in the weekly refresh).
- Assumptions: A83 now LIVE once S#34 merges. Recommendation R28 added.

### 2026-11-23: Trade market values on our additive scale (research)
- What: Kyle asked to translate the market values to be additive so they compare directly with ours. Kyle's framing
  (11-23): the point is to show where the market (people's preferences) sits relative to our methodology, measured on
  our method's terms; neither is "right", only the differences are reported.
- Synthetic tests (made-up trades with known values): tm_02's settings compress values even when the true market is
  perfectly additive (fitted log-value spread 1/1.24 of the truth; a fake 1-for-2 "premium" of ~19%). Two causes:
  shrinkage toward position means (LAMBDA0 = 2) and the fact that every observed trade is roughly fair, so squeezing
  values together always looks "fairer". Rejected along the way: a per-asset roster cost (package = sum of (v - c)) is
  the same additive model, so c cannot be estimated (fit gave c .80 vs true .15 with a lower loss); a depth discount
  (k-th asset counts lambda^(k-1)) cannot be fitted because lambda = 0 with equal values makes every trade fair.
- Method (`tm_04_additive_calibrated.R`): tm_02 with light shrinkage (LAMBDA0 = 0.05), then one stretch s on the
  fitted log values (v' = v^s), s chosen so the 14-day holdout shows no consolidation gap. Synthetic: recovers the true
  spread (slope .97). `tm_05_compare_additive.py` charts the result against our values (site default league).
- Result, dynasty all trades (1.56M): s = 1.71. Kyle then asked to use only 1-for-1, 1-for-2, 2-for-2 and 2-for-3 trades
  (bigger trades are large steps): 1.18M trades, s = 2.44. Measured with straight-up prices (s = 1), the single player
  in a 1-for-2 fetches +48% over the two pieces, the smaller side of a 2-for-3 +24% (all-trade run: +34% 1-for-2).
  Making those trades fair on one additive scale needs a curve much steeper than ours (rank 24: market 25k, ours 39k;
  rank 50: 14k vs 27k), while straight-up prices give a flatter one (47k, 34k); 1-for-1 holdout error .19 at s = 1 vs
  .47 at s = 2.44, so no single additive scale fits both. Player-level differences are the same in every view: market
  above our method on J. Allen, Bijan, C. Williams, Jefferson, L. Jackson, Mendoza; below on Jeanty, McCaffrey, Stroud,
  Nacua, 2026 rookies (Tate, O. Cooper Jr., J. Love) and 2027 picks (mid 1st ~40% of ours). Spearman top 150 .889.
- Curve match (Kyle: "match an exponential function like our values so it is 1:1 with our site values";
  `tm_06_curve_match.py`): market 1:1 values raised to one power p = 1.81 so the top-150 value-by-rank curve matches
  ours (log RMSE .06; rank 24: 36k vs our 39k). Kyle chose to KEEP this curve-matched scale. Position level: QB +2%,
  RB -2%, WR -8%, TE +22%. Market above our method: C. Williams 56k vs 33k, Jefferson 48k vs 25k, Allen 88k vs 66k,
  Bijan 78k vs 56k, L. Jackson, Mendoza, Achane, McBride; below: Jeanty 32k vs 54k, O. Cooper Jr., Stroud, McCaffrey,
  Nacua, Gibbs, Tate, Goff, J. Love; 2027 mid 1st 18k vs 24k. On held-out trades at this scale: 1-for-2 lone player
  still +20% over the sum, 2-for-3 +6%, 1-for-1 typical miss 34% (19% at raw 1:1). Kyle asked for these exceptions to
  be listed on the site; where it goes on the site is pending his choice (Market Check source recommended).
- Redraft: run paused by Kyle at the final fit (holdout chose s = 2.12; reference fell back to a player because
  redraft has almost no 2027 1st trades). Kyle: focus on dynasty.
- Status: RESEARCH ONLY. Files: `Trade_Market/tm_04_additive_calibrated.R` (TM_SHAPES, TM_TAG options),
  `tm_05_compare_additive.py`, `out/dynasty_add_*.csv`, `out/dynasty_add4_*.csv`, `compare_additive/`, `compare_add4/`.
- Assumptions: A80-A82 added; A75 kept and annotated. Issue 18 updated, 19 added. R23 done; R26-R27 added.

### 2026-11-23: "Trade" value method from real trades (research)
- What: Kyle asked for a separate value method built from real trades, recent trades more credible, only leagues our
  settings can describe, comparable to any scoring setting, NOT built into the current values. Sleeper's Terms of Use
  ban crawling other leagues without approval, so the data comes from the Dynasty Daddy Trade Database instead (DD's
  owner told Kyle he may use it, 11-22). Pulled 1.80M dynasty trades (since 05-01) and 710k redraft trades (since 09-01)
  on Kyle's PC; fit on 1,562,946 / 686,944 usable trades from 180k / 190k leagues.
- Method: each trade treated as fair; log value of each asset = theta + position-specific setting terms (SF, full PPR,
  TE premium, team count, starters); robust (Huber) fit of log(sum side A) - log(sum side B) = 0. Long-run fit plus a
  credibility fit: weight 0.5^(age/H), shrink to long-run with k, Z = I/(I+k). H, k chosen on a 14-day time holdout.
- Result: best H = 7 days, k = 2 in both formats (edge of grid). Holdout mean |log gap| dynasty .296 vs .341 all trades
  equal and .305 last 30 days; redraft .285 vs .301 / .293. Rank agreement with our values, top 150 at the site default:
  dynasty Spearman .897, redraft .837 (48 settings: dynasty .82-.90, redraft .71-.89). The market is NOT additive: the
  fewer-asset side fetched +35% (1-for-2), +54% (1-for-3), +67% (1-for-4) over the additive fit, so trade values are
  much flatter than ours. The market barely prices settings: SF off cuts top QBs 35% (ours 66%); TE premium +1 lifts top
  TEs 16% (ours 116%); PPR and team count move prices 2% or less. Market pays more for Jefferson, C. Williams, L. Jackson,
  J. Allen, Bijan; less for Jeanty, Nacua, CMC, Stroud, Tate. 2027 mid 1st 27.7k (ours 24.0k), mid 2nd 15.6k (9.8k).
- Status: RESEARCH ONLY (nothing on the site). Files: `Trade_Market/` (tm_01 pull, tm_02 fit, tm_03 charts,
  `out/` aggregates without league ids, `compare/` charts). Report: https://claude.ai/artifact/D57WtFX8mNemAZ647ujpz5
- Assumptions: A75-A79 added. Recommendations: R23-R25.

### 2026-11-23: Mock range capped at the median
- What: 8 of 94 mocked prospects had a worst case worth more than the median, or a best case worth less. Cause: the
  mixed model's faller bump, not landing spot (landing spot barely matters: WR zero, RB vacated touches x1.08/SD, TE
  vacated targets x1.17/SD). A later pick drops the plain grade below A-, he becomes a "faller", and the bump (odds about
  x2) lifts him above his median (CJ Carr, Mensah, KJ Duff, Leavitt, Hoover); Luke Reynolds is the reverse (boosted at
  the median, not at his best pick); Chambliss and Dante Moore are small landing-spot differences.
- Fix (Kyle: "fix it where it gets the boost, but it maxed out at the median"): `pd_12_mock_range.R` keeps each case's
  boost but caps worst-case odds and grade at the median's and floors the best case at the median's, tier by tier, for
  both the mixed and plain post-draft ranges. Rejected: faller status fixed at the median pick; best/worst from the plain
  model only.
- Status: built; goes LIVE with the next PC rerun of pd_12, dv_13, pd_10. A74.

### 2026-11-23: Proj. PPG column on the draft boards (F#33, S#33)
- What: Kyle approved both PRs and asked for projected 3-YEAR PPG (not total points) next to the grade, on the pre-draft,
  post-draft and mixed boards, wired so the weekly refresh keeps it.
- Result: new `PreDraft_Model/pd_14_proj_ppg.R` and `PostDraft_Model/pd_13_proj_ppg.R` (elastic net on the grade's own
  inputs, target = PPR points per game over seasons 1-3 for players who played, weighted by games; past classes
  out-of-class, 2024+ and the 2027 mock from a final 2010-2023 fit). Out-of-class Spearman with actual 3-yr PPG:
  post-draft QB .61, RB .59, WR .59, TE .59; pre-draft QB .25, RB .43, WR .35, TE .31. Mixed view adds a faller bump in
  PPG (QB +3.9, RB +1.5, TE +1.7, WR +0.9; 11-27 fallers each, noisy). `rf_02_predraft_page.R` and `pd_10_site_page.R`
  write `pp` (mixed / pre) and `ppd` (plain post-draft) into the data lines; `refresh.sh` runs pd_14 (with the pre-draft
  regrade) and pd_13 (before pd_10), both guarded (a failure keeps last week's CSV). Site: "Proj. PPG" column after Grade,
  note above each board; the Post-draft switch shows `ppd`.
- Status: LIVE once F#33 and S#33 are merged AND the four scripts are copied to the PC (pd_13 + pd_10 to
  Football2_PostDraft, pd_14 to Football2_PreDraft, rf_02 + refresh.sh to Weekly_Refresh). Until the PC has them, the
  refresh rewrites the data lines without `pp` and the column shows blank (no error).
- Display only: grades, Value and pick prices do not use it (A73).
- Assumptions: A72, A73 added. Recommendations: R22.

### 2026-11-22: Dynasty Daddy historical values (research)
- What: Kyle asked whether Dynasty Daddy has time-stamped historical values. Checked the documented API, DD's front-end
  code and the history endpoints it calls, from Kyle's PC (cloud is blocked).
- Result: yes, via UNDOCUMENTED endpoints: `/api/v1/player/{name_id}?isAllTime=true` (one row per day per player) and
  `/api/v1/player/all/prev/{days}` (top-500 board N days ago). DD's own values (`daddy_*`, = public API today) start
  2024-08-01 (~2.3 seasons); DD v2 from 2026-08-26; FantasyCalc and DynastyProcess from 2023-05; the 2021+ unprefixed
  fields are KeepTradeCut (never use). 1QB and SF for every market; redraft 0 in the offseason. DD weekly noise
  ~2% median with one-day spikes. No ToS page found; the docs only ask to cache and keep load low.
- Status: RESEARCH ONLY (nothing pulled by the refresh, nothing on site). Files: `Trade_Values/research/dd_history/`
  (README, weekly sample for 4 players, chart). PR: this one.
- Assumptions: A71 added; A51 unchanged.
- Recommendations: R21 (ask DD permission, then one paced history pull and a market backtest).

### 2026-11-22: Research handoff and update tracker (this file)
- What: Kyle asked for one exhaustive, always-updated handoff of all research, with an update log, an assumptions
  register (with alternative directions) and future recommendations at each update.
- Result: this file, a root `CLAUDE.md` with the standing update rule, README link, project memory rule.
- Status: Football PR #35, open for Kyle's merge.
- Assumptions: register A1-A70 created from the full history.
- Recommendations: see section 9; first priorities are the offseason plan (R1-R5).

### 2026-11-22: Rookie pick strategy research merged (F#34)
- What: which rookie slots pay off vs price (2010-2023), trade-downs, picks vs veterans, 2027 class, Kyle's two leagues.
- Result: keep 1.01 (1.15x price; 14/14 any-tier, 10/14 top tier); 1.02-1.03 0.70x (QB busts); 1.04-1.06 1.2x; cliff after
  1.06 (top-tier 49% vs 20%, Fisher p = .0002); top 10% of picks = 59% of value; position not significant beyond price
  (elasticity 0.86). 2027: same shape, cliff after 1.07; late 2nds/3rds priced above history (sell). Cheap (<10k) picks
  beat cheap veterans (1.24-1.34x vs .44-.60x); at 20-35k prime vets 25-27 beat picks (1.19x vs .88x). League versions in
  the README.
- Status: RESEARCH ONLY (nothing on site), merged to main. Files: `Rookie_Pick_Strategy/`.
- Recommendations: R20 (surface pick-slot history on the Picks tab, only if Kyle asks).

### 2026-11-21: Kyle's league advice (League of Lampoons)
- What: trade and roster advice for Kyle's 10-team league using the site values and the pick research.
- Result: advice only. Personal trade details are kept in project memory, not in this public repo.

### 2026-11-21: PPG-model values, top-24 split, hybrid (research)
- What: price rookies from PPG models (rookie or years 1-3 PPG over replacement) instead of the tier method; split the
  test at the consensus top 24; hybrid (PPG for top 24, tiers outside).
- Result: PPG values Spearman .519/.516 vs live .540 (gap CI overlaps 0); top-12 rookie-draft realized 1231/1236 vs 1300.
  Hybrid .491/.488 vs .494. None beat live. Live over-values top 24 slightly (pred/actual 1.09); PPG models under-value
  outside top 24 (.78-.81).
- Status: REJECTED for values. Files: branch of F#33 `Interaction_Research/points_projection/` (pp_06, pp_09), project
  files `research/points_projection/`.

### 2026-11-21: Projected 3-year points column (preview)
- What: show projected 3-yr points next to grades (pre, post and mixed versions).
- Result: mixed points fix fallers' level but do not rank better. Rookie value backtest 2016-22: live tier method best
  at every position (cross-position Spearman .540 vs year-1 points .501, 3-yr points .495, mixed .502).
- Status: site S#33 DRAFT preview, do not merge (refresh would overwrite it; needs an R generator to go live).

### 2026-11-20: Squared and interaction terms (research)
- What: test x^2 and pairwise products (inspired by ATPA `pairs(auto)`), H-statistics, GAM curvature, collinearity.
- Result: pre-draft up to 10-15% worse log loss; post-draft no reliable gain; 2 of 133 GAM checks curved; huge VIF (QB
  171k) but elastic net handles it. Points vs hits: log(1+3yr pts) ranks pre-draft WR/TE better (CIs > 0); year-1 hit
  model weakest. Trade values: still-playing model + cppg^2 + cppg:age + lpick:exp improves log loss 0.4-2.4%, but the
  value-level backtest moved Spearman only .699 -> .700 and QB A/E got worse (.917 -> .877).
- Status: Kyle DECIDED leave it out. Research on F#33 (open). Assumption A13, A40.

### 2026-11-20: Starter rate and "Market adjusted" toggle
- What: should players started less in fantasy lineups (or spiky scorers) rate below steady starters at the same PPG?
  Then: apply it to trade value via ESPN % rostered.
- Result: 9 PPG variants, none beat live (rolling 2019-2025); NFL-starter-only and snap-weighted games clearly worse.
  ESPN rostered %: lightly rostered QBs sell ~0.68x our value on Dynasty Daddy and DynastyProcess (WR/TE no gap). A
  toggle (multiplier 0.85 at rel <= 0.5 to 1.0 at rel >= 0.9) was built (F#32 + S#32).
- Status: CLOSED unmerged the same day. Kyle: "I don't want anything published yet. Just research." Code kept on branch
  `claude/project-thread-m614pm`. Rostered/start % is only ever for trade value, never for predicting production.
- Follow-up (11-20, research): % started with week-11 byes (ATL, CLE, GB, LA, NE, SEA) and injured players removed
  (n=108). At equal value and rostered %, the start/rostered ratio predicted a higher Dynasty Daddy price (+0.77 log,
  95% +0.43 to +1.18) but nothing on DynastyProcess (-0.01, -0.50 to +0.53). One week is too thin. The model already
  has a season-level "theoretical start %" (redraft: hard cut at the replacement line; dynasty: E[(PPG - rep)+]), but
  not weekly start/sit. Kyle (11-20): start % is a crowd-trust signal to compare with our model ("who should be
  trusted"). Proposed test: when our model's start chance and the crowd's start % disagree, who is right over the next
  4 weeks (redraft) and next season (dynasty value)? If we win, the gap is a buy-low / sell-high signal. Needs 4-6
  weeks of archived ESPN start % first (not set up; nothing published).

### 2026-11-20: CJ Stroud QB3 explanation
- What: why Stroud ranked QB3 on the dynasty board.
- Result: credible PPG 18.5 (2026 20.5 over 9 games with ~60% weight vs 15.3 in 2023-25), age 24.9 keeps ~19 PPG through
  2031, 90% still starting 2030. Market has him QB11-13. Not a bug; it shows the small-sample weight on the current
  season (A31) and that IR players (Lamar, Hurts) drop.

### 2026-11-19: Fourth mock; mock range rebuilt (F#29 closed, F#30, F#31, S#31)
- Result: 94 prospects, 93 graded (Sorsby ungraded: board lists him in the 2026 class). All 7 gates passed.
- Quirk: worst case can beat median when the landing team differs or the mixed boost applies only at one pick.

### 2026-11-18: Mock pick range (F#28, S#29, S#30)
- What: grade each 2027 prospect at his MEDIAN pick across Kyle's mocks (Kyle changed from mean), show best/worst, value
  = share drafted x value at median + share undrafted x undrafted value.
- Result: LIVE 2026-11-19. Undrafted base rates (2010-23 UDFAs): RB any-tier 2.5%, WR 1.7%, TE 1.6%, QB 0%.
- Assumptions A26-A29.

### 2026-11-18: Saved mock list (F#26, F#27)
- Kyle's own mocks only, full 257 picks, in `Mock_Drafts/`. Not used by models beyond the range pipeline.

### 2026-11-18: Model parity rule
- Kyle: anything that feeds the mixed model must also feed post and pre models where applicable. A25.

### 2026-11-18: Rookie-model prior for player values (F#25 open, research)
- What: the parked "Bühlmann-Straub prior swap": replace the draft-pick credibility prior with prospect-model priors.
- Result: no version beats the pick prior (<1% PPG error change; rolling version worst). Not adopted. A31.

### 2026-11-18: 2027 rookie class total value
- Result: 2027 top 24 = 426k, 8th of 18 classes (avg 399k; best 2015 502k; worst 2013 282k). Jeremiah Smith 51.7k is the
  highest #1 rookie of any class. 8 QBs in the top 24 (normal about 4). Research only; project files
  `research/rookie_class_value/`.

### 2026-11-18: Site analytics (S#27, S#28)
- GoatCounter, injected by `shared/nav.js` on github.io only; `#no-count` opts out.

### 2026-11-18: Rookie grade model switch (S#26, F#24)
- Pre-draft | Post-draft (`?model=post`) | Mixed (default). pd_10 writes `dr` (plain post-draft values) for boosted rows.

### 2026-11-17: Mixed draft model (F#22, F#23, S#24, S#25)
- What: players with a pre-draft A-range grade who fell below A- after the draft.
- Result: fallers (n 75) hit any-tier 40% vs ~25% predicted. Flat odds bump best in LOCO backtest (log loss -13, CI -28.6
  to +0.1, 9/14 classes). LIVE: `pd_11_mixed_model.R` offset-logistic bump (odds about x3.2 / 2.0 / 2.3 by tier), only
  fallers' grades change (89 changes). Must rerun after every pd_07/pd_09, before dv_13 and pd_10. A24.

### 2026-11-17: Landing-spot offense (F#20)
- Result: holding the post-draft score fixed, prior-year team offense adds ~0 for RB/WR/TE; QB rookie year -0.9 pts/game
  per SD (sitting behind a starter), fades by years 1-3. Pre-draft QB effect is mostly draft capital. REJECTED as a model
  input. A11.

### 2026-11-17: Team matchup projections (F#19 open, research)
- Result: multiplicative Bühlmann credibility (offense x opponent defense) R² 9.1%; v2 with closing lines + weather/home
  Poisson GLM R² 17.6%; ceiling ~15-24%. Head-to-head, the higher projection wins 65%. Not on site.

### 2026-11-17: NFL Team Analytics (S#22), profile NFL sections (S#21), phone layout (S#20)
- Team offense PPG split passing/rushing/receiving and points allowed by position, 2016 on, scored in the browser.
- Profiles: NFL production and usage; 5 nearest past seasons as comparables (outcomes, not forecasts; not in values).
- Phones keep the light theme (Kyle's choice over the dark spec). `shared/mobile.js` + CSS block at end of theme.css.

### 2026-11-17: 2 FLEX footer restore (F#21, S#23)
- The Nov 17 refresh used the old PC template and reverted footer text. Lesson: template edits must reach the PC.

### 2026-11-16: Contending / Rebuild moves (S#19)
- One-for-one swaps within 10% dynasty value; Contending = >10% more redraft value; Rebuild = >10% more future value.

### 2026-11-16: Point-in-time value history 2016-2026 (F#18, S#18)
- What: rebuild weekly values as the refresh would have produced them each Tuesday using only data known then.
- Result: 185 snapshots; live mode reproduces live 2026 week 10 exactly. Dynasty Spearman .677 vs naive .610 (pred/actual
  .936); redraft .644 vs .563 (1.091). Tuesday refresh appends each week. No historical rookie pick values (Kyle).
- Leak found and fixed for the history: dv_10 k1-k4 were fit on all 2016-2025 seasons. A48.

### 2026-11-15: Kyle's 7-round mock replaces Renner (F#16, S#16)
- 80 QB/RB/WR/TE picks from Kyle's own MDDB simulator mock (his user content). LIVE same day.

### 2026-11-15: Site default league = 2 FLEX (F#17, S#17)
- 12 teams, SF, full PPR, 4-pt pass TD, 1QB/2RB/3WR/1TE/2FLEX (code `12_1_0_4_1_2_3_1_2_0_0_0_0`). R models keep the no-flex
  reference league. A32.

### 2026-11-15: Weekly X post drafts set up
- Tuesday values, Wednesday 2027 rookies; drafts only (Kyle posts himself). Tools in project files `x_posts/weekly/`.

### 2026-11-14: Sleeper integration (S#14, S#15)
- `/league/`: settings auto-fill, priced rosters, team ranks, needs map, trade partners, calculator gap-fill.

### 2026-11-14: Releases 1-2 of the unified platform (S#9-S#13, F#11-F#15)
- Five sections, navy/orange, player ids, profiles, compare, saved leagues, data status, snapshots with ids/versions,
  table layout rules (header always visible, only Rank frozen, one trade button). Release 3 (snapshots charts,
  risers/fallers, exports) was not approved; parts later arrived via Value History.

### 2026-11-13 to 11-14: Fable Review and full build (F#10, S#8)
- Review: 10 priority findings (FABLE_REVIEW.md). Kyle: "Do it all", test each change before it replaces anything.
- KEPT: status-based expected games (redraft Spearman .669 -> .686), horizon-specific stop-loss sd (dynasty pred/actual
  1.20 -> 0.99), QB depth rank + share of starts (backup QBs 1.43 -> 0.92 of actual), guarded refresh with 6+ gates,
  archive, failure alert, post-draft regrade with log_pick unpenalized (Spearman up every position; 356 of 1,351 letter
  changes), 2027 P(declare) adjustment, Track Record and Buy/Sell pages, nearest-100 display, "Too close to call" within
  10%, Known limits notes.
- DROPPED (worse out of sample): QB P(start) x starter value, snap share/depth in PPG, direct horizon models, still
  playing = 4+ games, old-age fixes, lambda.1se, usage-model prior for years 1-3.
- Pick multiplier now 1.03 (95% 0.73-1.34). LIVE on PC 2026-11-14.

### 2026-11-13: Navigation redesign (S#7)
- Rookies / Trade / Guide menu, board first, Market check renamed from Value research. All URLs kept.

### 2026-11-13: Dynasty window extended to 2031 for all players and picks; pick calibration
- Kyle: everyone valued over the same period. Pick tier values calibrated so 2016-22 round-1 backtest lands ~1.0 (was 20% low).

### 2026-11-12: Many site and model builds
- Trade Calculator (S#2), All-positions tab + 2027 on both boards (S#3), Value Research vs DynastyProcess and Dynasty
  Daddy (S#4, S#5), 2027 post-draft grades from a mock (F#8, S#1; Renner mock, fantasy picks only, credited).
- TE tiers changed to 6/12/18 (F#9, S#6); pre-draft TE switched to ensemble. A2.
- Pre-draft drafted-player recalibration + cross-position Value column (pd_11 drafted calibration, dv_13). A15.
- First-down bonus and customizable scoring LIVE. A42.
- 2027 picks priced with the post-draft model at Kyle's mock slot; non-mocked prospects with pre-draft. A39.
- KTC compared and rejected on terms (A51). X rookie guide (QB set drafted; branch `claude/project-thread-e3qnnu`).

### 2026-11-11: Trade values v1, league customization, weekly refresh, predictors pages
- Kyle's value rule: points over replacement per game, credible PPG, injury factor, 100k scale, additive. Redraft = rest
  of 2026; dynasty = plus future seasons. Survival-based "Dynasty Value Score" with an anchor-trade exponential curve
  (dv_08) was merged (F#3) then reverted (F#4) as not ready; replaced by the additive per-game method. A30.
- Customizable leagues LIVE: 8/10/12/14 teams, 0.5/1 PPR, TE premium, pass TD 4/5/6, SF, starters, flex.
- Weekly refresh set up (F#7 closed; refresh pushes to main). PREDICTORS pages (F#5, F#6).

### 2026-11-10: Rookie models complete, pre-draft and post-draft grades, docs, public site
- WR phases 1-10, QB/RB/TE phases 1-7 run on the PC. Pre-draft model (pd_01-06), post-draft grades, FCS translation,
  conference test (rejected). Docs: technical reference + guide. Main brought up to date (F#1, F#2). Public site repo launched.

### 2026-11-04: WR model roadmap
- Plan: WR-only first, years 1-3 PPR + top-24 hit, elastic net + credibility, rolling origin by class, pick-only
  benchmark. Phase 1 scripts written. Built on Kyle's ATPA coursework (`ATPA/Module/Rookie_Model`), which found XGB RMSE
  3.19 vs null 4.27 for rookie PPG and the draft_picks career-yardage leak.

---

## 4. Research and builds by area

### 4.1 Rookie position models (WR, QB, RB, TE)

- **Live use:** source of the post-draft tier ladders (ordinal elastic net) that become post-draft grades; tier
  calibration for rookie pick values; year-2/3 models feed buy/sell lists only.
- **Design:** one row per drafted player, classes 2010-2026; targets = best finish in years 1-3 as nested tier hits,
  3-yr points, finish score; pick-only benchmark; leakage-safe in-fold preprocessing; strict rolling origin (train <=
  Y-3) as the headline test, LOCO as an optimistic check; 2,000-draw paired bootstrap for every comparison.
- **Results:** post-draft elastic net never significantly beats pick-only (sometimes worse: QB points, RB top-24, RB
  ladder). Year-2 usage beats pick and ties rookie points except QB (usage significantly better). Day-3 WR hits (Hill,
  Renfrow, Mooney, Davis, St. Brown, Doubs, Nacua) found by rookie usage, not by college data.
- **Details:** MODELS_TECHNICAL_REFERENCE.md section 2 and each folder README.
- **Not used anywhere live:** year-2/year-3 usage models in dynasty values (tested as a prior 2026-11-13, dropped).

### 4.2 Pre-draft (college-only) model

- **Spec (Kyle):** no draft pick, no landing spot, no combine; college production, usage shares, age proxy, recruiting,
  Power 5 flag, FCS translation. Use model comparison, PDP/ICE, SHAP.
- **Pool:** every draft-eligible college player (not just drafted), so P(tier) includes the chance of never being drafted.
- **Chosen models** (rolling BSS rule): QB enet, RB enet, WR 5-input logistic, TE ensemble (enet + RF + xgb) since TE6/12/18.
- **Grades:** score = P(top) + P(top two) + P(any); five grades since 2026-11-25 (A+ top 5%, A 85-95, B 65-85, C 25-65,
  D bottom 25%; before that eleven, A+ ... F) among drafted players 2010-2023 at the position (fixed cut points, within
  position). 2010-2023 use LOCO predictions. Five-grade hit rates: A+ 69%, A 53%, B 31%, C 16%, D 13% (A94).
- **Validation:** any-tier hit ~59% A range, 31% B, 14% C and below (C/D/F similar, so grades separate the top). Grade adds
  to pick significantly only for QBs. Rolling hit rates (Fable build): A 62% pre-draft.
- **Drafted recalibration** (pd_11_drafted_calibration.R): two-parameter logit map on drafted rows fixes the ~30% low level
  for pricing; grades unchanged.
- **2027:** in-progress college season pro-rated to 12 games (and an as-is version); re-pulled weekly until Dec 16;
  P(declare) adjustment (pd_12_declare_2027.R) multiplies non-declared underclassmen by a refit P(declare) (picks 1.01-1.04
  unchanged, rest of R1 -10-20%, R2 -30-50%).
- **New inputs tested 11-30** (`New_Inputs/`): target share, yards per target, catch rate, PPA per target, per-season
  trajectory and early x production add nothing reliable at any position; WR PPA per target and final-season jump are
  pre-registered leads for the 2024 class (R70, A127).
- **Accuracy gap to draft capital (12-03, `PreDraft_Accuracy/`):** public numbers explain 25-40% of draft position; the
  unexplained 60-73% predicts hits nearly as well as the pick (film, medicals, interviews, plus opportunity that a high
  pick itself creates). The combine closes little of the gap (only RB among drafted players is clearly better). The only
  route to a much better pre-draft forecast is a public expected-draft-position input (Kyle's mocks already do this for
  2027 in the Mock/Mixed view; a historical consensus board needs a terms check, R77). A132-A133.
- **Hierarchical Bayesian version (12-04, research, `Hierarchical_Bayes/`):** one ordinal Stan model over all positions
  (shared effect + learned position spread) beats the live chosen models and the PR #75 pooled elastic net in rolling
  (.212-.221 vs .180 / .192) and LOCO (.222-.224 vs .194 / .208). The data says positions use standardized inputs almost
  identically (spread ~0.06), so full pooling does as well. Gives an 80% credible range for every prospect's odds.
  Pre-registered for the 2024 check with the PR #75 pooled model (R83, R86); not live. A140.
- **GAM curves (12-04, research, `GAM_Research/`):** letting each input bend into a smooth curve (mgcv, REML) loses to
  the same model with straight lines (+1 to +4% Brier, sig. for curves on every input; ties for curves on production /
  recruit only) and never beats live or the Bayesian pooled model. The pooled straight-line REML ordinal model ties the
  Bayesian full pooling model (.214 / .219 vs .221 / .224) at a fraction of the run time (R89). A144-A145.
- **Conformal set size (12-04, research, `Conformal_Research/`):** at the same guaranteed coverage the Bayesian
  full-pooling pre-draft model needs 10-40% smaller tier sets than the live models (2.2 vs 3.5 tiers at 95% LOCO), a
  second, independent confirmation of the F#78 accuracy gain (R88).
- **Sophomore preview of the 2028 class (12-06, research, `Sophomore_Preview/`):** the recipe re-trained on two-season
  snapshots keeps about half to two-thirds of full-career skill for QB / RB / WR and none for TE; the live model fed
  two seasons is miscalibrated for RB, so any sophomore board must use a re-trained model (A165) without the
  `transferred` flag (A166). Early 2028 watchlist in `Sophomore_Preview/out/so_2028_board_no_transfer.csv`.

- **High-school year overrides (12-05):** unrecruited players whose early seasons were below cfbd's reach (D2, NAIA,
  JUCO) get a hand-checked HS class from `pd_hs_year_overrides.csv`; otherwise hs_est assumes one year before the first
  cfbd season and can wrongly fail the 3-year eligibility rule (Luke Dehnicke, 2027). The board shows the top K per
  position (QB 12 / RB 20 / WR 32 / TE 15, scaled and as-is) plus Kyle's watchlist (37 names). A154.
- **Details:** technical reference section 3, PreDraft_Model/README.md, PREDICTORS.md.

### 4.3 Post-draft grades and the mixed draft model

- **Post-draft:** ordinal elastic net on the pre-draft features + log_pick (unpenalized since 2026-11-14) + vacated
  share + incumbent production. Hit rates by grade band (pre -> post): A 59 -> 66%, B 28 -> 34%, C 14 -> 10%, D/F 13 -> 4%
  (rolling version: A 75% post, D/F 9%).
- **Grade tiers (research 11-25):** A+ separates clearly from A; A vs A- is a lean, not significant; keep the scale and
  separate A-range players with Proj. PPG / Value (`Grade_Tier_Research/README.md`, A93). B+ and B have the same hit
  rates; the B to B- step is the biggest cliff below A+; C+/C/C- are flat (part 2).
- **Mixed (default on site):** pd_11_mixed_model.R boosts pre-draft A-range players who fell out of A after the draft.
  Rewrites post-draft and 2027 mock CSVs in place, keeps `*_draft` columns (plain post-draft) for the model switch.
- **Run order:** pd_07 -> pd_09 (x3: median, best, worst) -> pd_11 -> pd_12 -> pd_13 (Proj. PPG) -> dv_13 -> pd_10.
- **Proj. PPG (2026-11-23):** pd_13_proj_ppg.R writes projected 3-year PPG (plain and mixed) for the board and the 2027
  mock; pd_14_proj_ppg.R does the same for the pre-draft board. Display column only (A72, A73).
- **Likely range LIVE (12-04, F#80 / S#57):** every Proj. PPG on the boards and the custom mock shows an 80% conformal
  range (site `shared/ppg-range.js`, built by `Conformal_Research/cf_05_site_ranges.py`; out-of-sample coverage 81-83%).
- **Conformal ranges (12-04, research, `Conformal_Research/`):** an 80% range around Proj. PPG built from past
  out-of-class misses, per position x projection third, covers 80-84% in every band and position (bell curve 78% overall,
  63-68% at the top). Rookie value range: 0 to ~2.8x the projection (top fifth). Tier prediction sets are honest but hold
  ~3 of 4 tiers for anyone with a real chance, so the odds bars stay (A142-A143, R87).

- **Classification metrics (11-30, research):** strict rolling, 615 drafted 2016-23, any tier, expected-count cut-off
  (A125): mixed precision 66%, sensitivity 60%, specificity 89%, F1 0.63, accuracy 82% vs 74% for always "miss"; ties
  draft slot (F1 0.64); pre-draft F1 0.44 (`Classification_Metrics/README.md`).
- **Model vs draft slot on top prospects (11-30, research):** on each class's top 12 / 24 / 48 by pick, the post and
  mixed models beat a log(pick) baseline on any-tier Brier (edge 4.1% / 3.3% / 2.2% vs 1.7% on all players); slot is
  slightly better on the elite step. Strict rolling rerun (classes 3+ years earlier only): live mixed ties slot on accuracy
  in every pool, ranks the top 12 better (AUC 0.71 vs 0.66). `exp_top_n_vs_slot/README.md`.

- **Hierarchical Bayesian version (12-04, research):** ties the live ordinal ladder in rolling and LOCO; pooling adds
  nothing once log(pick) is in (as PR #75 found). Post-draft and mixed stay per position (A141).
- **Causal landing spot (12-04, research):** propensity matching / weighting / doubly robust: an open depth chart
  causes more year-1 usage (+5 pts snap share, +0.7 rookie pts/team game) and a little more over years 1-3 (+0.5 PPG), not
  measurably more tier hits; ~60% of the raw landing-spot gap is draft capital, QBs zero. Regression discontinuity: the
  round label causes no jump in snaps or starts. So the existing vacated / incumbent inputs are the right size; no new
  landing or round inputs (`Causal_Landing_Spot/README.md`, A147).
- **GAM curves (12-04, research):** curves on log pick, age and everything else lose to straight lines per position (+3 to +24%
  Brier, all sig.; pooled positions tie); log pick's bend (WR/TE mid-round shelf) shows in one-input fits but not out of sample. Keep log(pick) (A144).
- **Draft-capital encoding (12-03, research):** round dummies, football buckets (1-12 / 13-32 / Day 2 / Day 3),
  tree-chosen position buckets, hybrids and a spline all fail to beat log(pick) on held-out classes (1 better of 384
  bootstrap checks; 1 to 10 equal-count or tree buckets: 0 better of 640); buckets cost within-bucket ranking. Keep log(pick) (`Draft_Capital_Buckets/README.md`, A134).

### 4.4 The 2027 class: mocks and pick range

- **Draft-capital placeholder:** Kyle's own MDDB simulator mocks (four, 2026-11-15 to 11-19). Grade and value at the
  median pick across mocks that draft the player; best/worst case shown; undrafted share priced at UDFA base rates.
- **History of the placeholder:** StickToTheModel 100-pick mock (2026-11-11, private, never used in values) -> Renner mock
  (2026-11-12 to 11-15, 30 fantasy picks credited on site) -> Kyle's 7-round mock (11-15) -> median of four mocks (11-19).
- **Prospects not in any mock:** pre-draft model, drafted-recalibrated, x P(declare).
- **To add a mock:** save the CSV in `Mock_Drafts/`, run `combine_mocks.py --aliases <alias file>`, merge, then on the PC
  pd_09 x3, pd_11, pd_12, copy mock grades to the site, refresh.sh. MDDB pastes drop picks at page breaks; check 257 rows.
- **Weekly re-run (from Tue 12-01, A111):** refresh.sh step 4a re-runs pd_09 x3, pd_11 and pd_12 on the PC's
  `mock_2027/range/` files after the pre-draft grades, so the mock file's pre-draft grade and the mixed faller bump
  follow the weekly board (issue 45). The 2027 college profile pd_09 reads is still the 11-13 board export (issue 46).
- **Class shape by pick pocket (research 11-25, `Pick_Pocket_Research/`):** vs 2010-2026 on the same engine, 2027 is a
  strong 1.01 (6th of 18), below average 1.02-1.08, average 1.09-2.06 and strong 2.07-4.12 (late 2nd 3rd, Rounds 3-4
  1st of 18), with QB-heavy depth. Single-pocket ranks are mostly luck; the 1.09-3.12 total predicts (Spearman .72). (A97)
- **Custom Mock tab (12-01, A128-A130):** visitors set their own pick (1-257), UDFA or College for any of the 134 pool
  prospects; the browser re-runs the post-draft model from `custom_mock_model.json` (pd_16: logits at pick 1 + log-pick
  slope, PPG line, calibration, faller bump, UDFA rates). Only draft capital changes; combine, age and landing spot stay
  at the published placeholders. Saved in the visitor's browser (localStorage "pa-custom-mock", share link #s=...),
  labeled "Your scenario, not our rankings"; official numbers untouched.

### 4.5 Trade values (redraft and dynasty)

- **Rule (Kyle, 2026-11-11):** value = fantasy points over replacement per game x expected games; 100k scale where the
  top player = 100,000; values add. Redraft = rest of 2026. Dynasty = rest of 2026 + 2027-2031 for every player and pick.
- **Credible PPG (dv_10):** last-3-season games-weighted PPG blended with a draft-pick regression prior
  (Z = g/(g+k2)), then 2026 PPG blended with Z = n/(n+k1). Current k (default scoring): QB k1 5.9 / k2 15.4, RB 3.8 /
  25.3, WR 3.8 / 9.0, TE 4.4 / 6.9; availability k3/k4 QB 6.7/51.9, RB 5.4/91.1, WR 5.8/185.7, TE 7.6/54.0.
- **Expected games:** status-based (IR / Out / Doubtful / Questionable / starter / backup) role x health with credibility
  (Fable A2).
- **Dynasty (dv_11):** value = sum over t of v^t x S(t) x G(t) x E[(PPG_t - rep)+], v = 1/1.15; PPG_t from a fitted
  aging model; S(t) logistic still-playing model (QB adds depth rank + share of starts); stop-loss upside with
  horizon-specific sd.
- **Leagues (dv_13):** 20 per-position scoring runs (pass TD x first-down bonus for QB; PPR x FD for RB/WR; TE catch value
  x FD) precomputed weekly; lineup settings (teams, SF, starters, flex) computed in the browser (replacement lines by
  filling every lineup; flex greedily by projected PPG).
- **Rookie picks:** tier probabilities x tier calibration (games, PPG, spread by tier and season from 2010-2022 classes,
  season 5 from 2010-2021) with age adjustment, x a calibration multiplier (1.03, 95% 0.73-1.34) so 2016-22 slots
  1.01-1.12 match realized. 2027 rounds 1-4 valued since 2026-11-24 (rounds 1-3 before); picks shown as slots, not names (Kyle).
- **Backtests:** dynasty pred/actual ~0.99 after Fable; point-in-time history in 4.7.
- **Multi-state survival LIVE 2026-12-05 (A152, A153):** S(t) and expected games 2027-2031 come from the career-state chain
  (`ms_chain.R`); profiles show career odds by season. Rollback switch `MS_CHAIN`.
- **Multi-state check (12-04, MultiState_Research/):** a starter / bench / part / out / retired chain predicts still playing
  and games better than S(t) (live under-predicts still playing by 4-7 points) but dynasty values tie (Spearman .701 vs
  .699); live engine kept (A146).
- **Known weak spots:** backup QBs still somewhat above market; old QB survival high (Fable 8, fixes failed; multi-state chain no better);
  small-sample current-season weight (Stroud); week-to-week volatility of top values (top-24 dynasty drop 10%+ in one
  week in four). Stability research 11-24 (`Trade_Values/research/value_stability/`): k x 1.25 + EWMA 0.7 on credible
  PPG (+ optional top-10 anchor of the 100k scale) cuts big drops by 30-40% at about no accuracy cost; not built.
- **Additivity vs logged values (11-24, `Trade_Values/research/trade_adjustment/`):** logging (ln(1 + raw/c)) only steadies
  values by compressing the scale, and needs a large type/gap correction to price packages; additive + correction fits
  real trades better, and a type premium on top of our 1-for-1 values worsens agreement (our scale is already steeper
  than market straight-up prices). Values stay additive and unlogged (A107); the type/gap read was built as a
  secondary calculator line (A89), refit weekly since 11-29 (A109).
- **Anchor and history (11-29):** the 100k constant is league-specific (A108) and Value History is on the live method (A110).
- **Kalman filter test (12-04, `Trade_Values/research/kalman_credibility/`):** the in-season blend is the no-drift
  special case of a Kalman filter; letting talent drift week to week, fitting by likelihood, or a career-long filter
  does not beat it (drift helps late season slightly, values get jumpier; likelihood fits hurt next season). Kept as is
  (A149). Level-scaled Kalman ranges for rest-of-season PPG are calibrated and LIVE on profiles since 12-05 (A151).

- **Backup QB research (11-24, research only, `research/backup_qb/`):** starter-chance GLM (AUC .84) x value of
  starting beats the live future value on 2016-2020 backups (RMSE 36.6 vs 39.8), mainly by valuing young high picks
  more and 30+ veterans less; Backup = 0 redraft costs little accuracy; IR starters return far less often than
  "team games left - 4" assumes unless 8+ games remain. Maye's Backup tag is an ESPN depth-chart glitch.
- **No technical-reference section yet** for trade values (see R9); code headers in dv_10, dv_11, dv_13 and the Fable
  build report are the best documentation.

- **League-settings what-if (12-09, research only):** `Trade_Values/research/te_scoring_test/` runs the live engine
  on any two leagues and compares replacement lines, position shares, ranks and pick values (A170).

### 4.6 Market comparison and track record

- **Market Check** (`/value-research/`): ranks vs Dynasty Daddy (default; dynasty + redraft, cached weekly by dv_14),
  DynastyProcess (dynasty, live with fallback) and the Trade market. Fixed 12-team SF half PPR (labelled on the page and
  badge since 11-24). Overall + positional rank differences only; every source rank-matched for moves (A88). 2027 pick
  table rounds 1-4 (11-24). Never KTC.
- **Dynasty Daddy history** (research 11-22, `Trade_Values/research/dd_history/`): daily DD values exist from
  2024-08-01 via undocumented endpoints (player history, whole-board `prev/{days}`); also FantasyCalc/DynastyProcess
  from 2023-05. Not pulled; permission to be asked first (R21). Use: backtest our values vs the market over time.
- **Trade Market values** (research 11-23, `Trade_Market/`): a separate "trade" method from 1.56M dynasty and 687k
  redraft real trades (Dynasty Daddy Trade Database, with permission). Values solved so trades balance, with setting
  terms by position and recency credibility (H = 7 days, k = 2 by holdout). Ranks agree with ours (dynasty .90,
  redraft .84 Spearman); the market pays a large consolidation premium and barely adjusts for PPR, TE premium or team
  count. Not on the site. See the 11-23 log entry. Market Check moves have a Best value | Contending | Rebuild toggle
  (S#36, A86): contending/rebuild moves split market values with our now/future ratio. On our additive scale (tm_04, 11-23): the market pays a large
  consolidation premium (+48% for the single player in 1-for-2 trades at straight-up prices), so one additive market
  scale is either flatter (straight-up prices) or much steeper (package-fair) than ours; player-level differences
  (Allen, Bijan, young QBs above ours; Jeanty, CMC, Stroud, rookies, picks below) hold in both views.
- **Track Record** (`Track_Record/`, `/track-record/`): 2024-2026 grades frozen 2026-11-13 with hashes; scored as
  outcomes arrive.
- **Value History** (`Trade_Values/history/`, `/value-history/`): weekly point-in-time values 2016+, scored against what
  happened.

### 4.7 Point-in-time value history

See [Trade_Values/history/README.md](Trade_Values/history/README.md). As-of rules: games before that Tuesday only;
draft known from May; credibility k's, priors, role layer, aging/survival refit each season on earlier seasons only;
early-week replacement pool min games = min(6, max(1, floor(0.6W))). Remaining leaks: nflverse stat corrections,
hindsight model design.

Accuracy of dynasty future value (12-20, `Trade_Values/research/future_value_backtest/`): calibrated (offseason
pred/actual .96; every age band and future season .92-1.10), beats naive in season and among producing players; ranks
25-48 under-predicted ~20%; full-board Spearman is distorted by zero ties, use normalized Gini or producing players
(A178). A rookie-style ordinal tier challenger ties overall, edges the top 100, over-values depth (A179, R117).
Cross-validated hybrid cutoff (12-25, fv_04): rank accuracy is flat for k=2..5 and all beat live on the top 100; calibration is best at k=2.
Cross-validated inputs (fv_05): drop PPG two seasons ago; proposed years 1-3 (A181, not live).

### 4.8 Site features (beyond the boards)

Multi-year class picker (12-09, S#63, A169): the pre-draft and post-draft / Adjusted boards can show several draft classes as one board (`shared/years.js`, `?class=2024,2025`); 2027 alone stays the default; grades not recomputed.
Tier odds key (12-04, S#56, A138): E/S/F/B legend and tap-for-meaning with position cut-offs on search cards, profiles and calculator package odds.
Custom Mock (12-01, `/custom-mock/`, Saturday 12-05 batch, A128-A130): a visitor's own 2027 picks, UDFA or College, scored in the browser; see 4.4.
Profiles (11-30, S#48, A115-A116): summary card, Win-Now / Balanced / Rebuild view, actuarial breakdown drawer; calculator
now/future table and package readout. Workbench (11-30, S#47, A114): bottom trade/compare tray on every page (shared/workbench.js), quick league bar with
data freshness under the menu, Ctrl/Cmd+K search, + Trade / + Compare in search and on profiles. UX spec milestones
M2-M8 in section 9 (R59-R62). Veteran tier odds (M7, 11-30, research only): blend of recalibrated engine
simulation and last-finish table beats either alone; shipped 11-30 (dv_16, vt.js; A117, A118): next-season bars on every NFL profile, search rows, calculator package odds.
M4/M8 (11-30, S#50/F#64): credibility badge (cred.js, A119), market value on our scale (A121), homepage snapshot (A120).
Trade Calculator (gap-fill suggestions, "Too close to call" inside 10%), Sleeper league page (needs, partners), Contending /
Rebuild moves, Buy/Sell page, Team Analytics, profiles with NFL comparables, compare, saved leagues, data status, phone
layout, homepage movers ("What changed this week"). Calculator "Adjusted for trade type" line (11-24, A89). Share tags,
favicon, sitemap (11-24). 2027 rookie rankings pages `/rookie-rankings/` (top 24, S#41) and `/rookie-rankings-3-4/` (25-48, S#42), rebuilt each Wednesday by site_rookies.js. Open license (11-26, S#43): CC BY 4.0 content, MIT code, `/use/` Use and credit page, credit lines and license metadata from nav.js. Details in the site README and memory notes listed in section 11.

### 4.9 Research studies (one-offs)

| Date | Study | Answer | Status |
|---|---|---|---|
| 12-06 | WR breakouts, step 6: lists scored in our dynasty value | PPG-stakes list loses value (-13% of value spent); expected-value-change ranking gains in 6 of 8 seasons (+65%) but on cheap darts | Research only (`WR_Breakout_Research/VALUE.md`) |
| 12-06 | WR breakouts, step 5: stakes ranking, pooled WR/RB/TE model, college pedigree | Pooling is the best chance model (AUC .752 vs .715; Brier just misses clear); pedigree ties; stakes ranking (chance x PPG over WR36 gained) favours starter-level hits, role gate by stakes gains most (77 vs 45 PPG) | Research only (`WR_Breakout_Research/IDEAS_3_5.md`) |
| 12-06 | WR breakouts, step 4: offseason inputs and opportunity gate vs current model | Week-1 inputs (depth-chart WR1, cap %, arrivals, open targets, early WR picks) clearly beat current (AUC .718 vs .637, Brier better, +.056 among healthy WRs); role gate gives most top-10 hits (21 vs 14 of 100) but Brier tie; breakout given bigger role unpredictable | Research only (`WR_Breakout_Research/IMPROVE.md`) |
| 12-05 | WR breakouts / declines, step 3: availability split, SHAP / PDP / ICE, 2026 check, 2027 lists | Breakout prediction is mostly "plays 8+ games"; no signal beats age + credible PPG among healthy WRs. Declines = mid-tier WR profile (25-100 targets, 14-22% share; alphas safer), early picks, fading share, team change. 2026 check (wks 1-13): breakout AUC .76, decline .67 | Research only (`WR_Breakout_Research/STEP3.md`); lists not on the site |
| 12-05 | WR breakouts / declines, step 2: six models (baseline, GLM, elastic net, hierarchical Bayes, RF, XGBoost), season-by-season backtest | Breakouts: elastic net beats baseline (AUC .648 vs .559, lift 2.1x) but mostly via availability; within 8+ game WRs nothing clearly beats baseline. Declines: random forest AUC .695 vs .629, holds within 8+ games (.641 vs .540) and two-season | Research only, step 3 awaits Kyle (`WR_Breakout_Research/STEP2.md`) |
| 12-05 | WR breakouts / declines, step 1: expected-PPG baseline (credible PPG + age), "make it stick" tags, 20-signal table | Proposed tag (1 SD, 8+ games, both halves, 2+ PPG real move) gives 179 breakouts / 179 declines 2013-2025; two-season check 99 / 143; raw leads = vacated targets / leader left, early WR drafted (-), team and coach change for declines, TD luck, late-season share trend; usage shares overlap credible PPG | Research only, steps 2-3 await Kyle (`WR_Breakout_Research/STEP1.md`) |
| 12-04 | Multi-state career model (Markov chain of starter / bench / part / out / retired, multinomial transitions) vs live dynasty survival and aging | Still playing and games better calibrated (Brier better at 1-5 seasons, sig.); value ranking ties (.701 vs .699); production and textbook chains lose; comebacks = 1% of value | Research only (A146); optional career-odds display (R90) |
| 12-04 | Causal landing spot: propensity scores, regression discontinuity at round cutoffs, difference-in-differences | Open depth chart causes +5 pts rookie snap share, +0.7 rookie pts/team game, +0.5 PPG yrs 1-3; tier hits n.s.; ~60% of raw gap is draft capital; QB zero; offense / QB quality no usable effect; round label no jump; vet departures follow the kid's rise | Research only (A147-A148, R91-R92) |
| 12-04 | GAMs: smooth curves per input (mgcv) vs straight-line twins, pre and post, per position / ordinal / pooled | Curves never help (pre +1 to +4%, post +3 to +24% Brier vs straight lines; post pooled ties); ~95% of inputs stay straight or drop; pooled straight-line REML ordinal ties Bayes full pooling pre-draft | Research only (A144); pool_lin_ord joins 2024 check (R89) |
| 12-04 | Conformal prediction: tier sets, Proj. PPG and rookie value ranges | Conformal ranges keep the 80% promise (PPG 80-82%, value 80-87%); bell curve misses (78%, 45-51%); per position x band needed for every group to get 80%; tier sets ~3 of 4 tiers for real prospects; Bayesian pre-draft sets 10-40% smaller | Research only; PPG/value ranges ready if wanted (R87), set size joins 2024 check (R88) |
| 12-04 | Hierarchical Bayesian ordinal tier models (no / full / partial pooling, Stan) | Pre-draft best yet (.212-.221 rolling, .222-.224 LOCO vs live .180 / .194, sig.); post ties; spread between positions ~0.06 | Research only; pre-draft joins the 2024 check (R86) |
| 12-04 | Pooled-position dev build (pre chosen models, post ordinal ladder, mixed bump) | Pre-draft pooled beats live (.192 vs .180 rolling, .208 vs .194 LOCO); post ladder and mixed tie | Research only; pre-draft lead (R83) |
| 12-03 | Course technique tests (pool, weights, alpha, per-player aging, Bayesian) | Pooling positions gains (pre .177 -> .192 sig.; post .245 -> .263); rest no gain; Bayesian ranges honest | Research only; pooling = lead (R83) |
| 12-03 | PA/ATPA course technique audit | 9 untried; top 4 = pool positions, newer classes count more, per-player aging, Bayesian priors + ranges; small gains expected | Audit only (`Course_Technique_Audit/`) |
| 11-12 | QB grade drop pre -> post | 11 of 27 pre-A QBs fell out of A, mostly later picks; several still hit (Wilson, Lamar, Watson, Nix) | Led to the mixed model |
| 11-12 | Tier system review | Keep best season yrs 1-3, season totals; 3/2/1 weights don't change ranks; TE to 6/12/18 | TE change LIVE |
| 11-17 | Landing-spot offense | No effect beyond post-draft grade | Rejected |
| 11-17 | Team matchup model | R² 9-18%, credible tilt, not a point forecast | Research (F#19 open) |
| 11-17 | Grade fallers | Fallers beat slot and post grade | LIVE as mixed model |
| 11-18 | Class total value | 2027 = 8th of 18 | Research |
| 11-18 | Prospect-model prior | No gain over pick prior | Rejected (F#25 open) |
| 11-20 | Starter rate / market adjusted | No PPG gain; market discount is a QB effect | Closed, research only |
| 11-20 | Interactions / squared terms | No gain for rookies; tiny gain for still-playing model left out | Rejected (F#33 open) |
| 11-20/21 | Points / PPG targets | Better pre-draft WR/TE ranking by points, but values worse | Display-only preview (S#33 draft) |
| 11-21 | Rookie pick strategy | Keep 1.01, cliff after 1.06, sell late 2nds/3rds | Research (F#34 merged) |
| 11-25 | A+ vs A vs A- grade tiers | A+ is a real step up in every model; A vs A- is a lean (adjusted p=.08), noise pre-draft; no alternative cut beats the current scale | Research only (Grade_Tier_Research/) |
| 11-25 | 2027 rookie pick pockets vs a dynasty video's claims | 1.01 6th of 14; 1.02-1.08 below average; 1.09-2.06 average; 2.07-4.12 strong (3rd/1st/1st); not WR-driven (QB-heavy depth); market prices 2nds like 1sts but 3rds/4ths near zero | Research only (Pick_Pocket_Research/, F#49) |
| 11-25 | B and C grade tiers | B+ = B; big cliff B to B-; B- and C+/C/C- near flat; ~5 real outcome groups | Research only (Grade_Tier_Research/ part 2) |
| 11-28 | Player archetypes (definitions, step 1) | Clear rules, but a continuum, not natural clusters; one real split per position; labels 2x more stable than chance; explosive RB and red-zone TE are noise; role x style two-layer version steadier; QB rushing readable from college (AUC 0.89), RB receiving role not (0.50) | Research only (Archetype_Research/); definitions approved 11-28 |
| 11-28 | Archetypes vs production (step 2) | Kyle's double-counting hypothesis confirmed: role layer ~ production (AUC .80-.96), no holdout gain from any archetype or usage add-on; only lead: alpha WR / every-down TE regress less | Research only (DOUBLE_COUNT.md); not used in values |
| 11-29 | Archetype aging/survival; top-producer regression | No holdout gain from style or style x age; top producers do not regress less than a straight line (top QBs regress more) | Research only (AGING_AND_REGRESSION.md); no change |
| 11-30 | Classification metrics (accuracy, precision, sensitivity, specificity, F1) | Mixed any-tier: precision 66%, sensitivity 60%, specificity 89%, F1 0.63 vs always-miss accuracy 74%; ties draft slot (F1 0.64); QB the only clear model win; pre-draft F1 0.44 | Research only (Classification_Metrics/) |
| 11-30 | Top QB5/RB8/WR10/TE5 per class: model vs slot | WR: model better at WR24 (sig.), tie at WR36; QB tie/model; RB/TE lean slot (strict) | Research only (Classification_Metrics/ part 2) |
| 11-30 | Pre-draft predictor selection (stepwise AIC/BIC, lasso, relaxed lasso, transforms) | No method beats the live models; stepwise chases noise; WR 5-input GLM ties the elastic net | Rejected (Predictor_Selection/) |
| 12-04 | Calibration of the tier odds (pre, slot, post, mixed, veteran) + Platt / isotonic recalibration | Site odds well calibrated; top-rookie Elite odds a bit high (slope ~0.75), veteran blend a bit timid (slope ~1.15); no out-of-sample map reliably helps | Research only (Calibration_Research/), R85 |
| 12-05 | League scoring (half / full PPR, 4 / 6-pt pass TD, Kyle's leagues) and the prospect tier models | 0.5-3% of drafted players change tier (one step, at cut lines); separate models per scoring tie the live full-PPR model out of sample; 2027 top 24s keep 22-24 | Research only (Scoring_Format_Research/), A156, R99 |
| 11-24 | Backup QB values | Starter-chance x value-of-starting beats live future value a little; Backup = 0 cheap; IR "-4 games" too generous late in the season; Maye tag = depth-chart glitch | Research only |

Earlier one-offs inside model work: conference as predictor (rejected), college usage/PPA (not adopted; only 2014+), WR
value score (Day-3 tiebreaker only), WR finish/hurdle/tier ladder (no gain vs pick), UDFAs (no conclusion changes).

### 4.10 Social posts (X)

Drafts only; Kyle posts. Weekly tools in project files `x_posts/weekly/` (extract.js runs the site's engine on committed
data; render.js makes a 2400x3000 navy/orange top-24 image with an OVR column; gated on a weekly refresh commit).
2027 rookie guide (pre-draft model only, QB first, one position per approval) on branch `claude/project-thread-e3qnnu`.
Top 12 2027 prospect posts (11-29): `Prospect_Posts/` makes three explain-the-rank images per player (SHAP drivers,
top-12 percentile heatmap, scorecard with comps); comps = importance-weighted percentile match + draft slot (A100).
Since 12-19 the same script draws ranks 13-24 too (`N=24 FROM=<rank>`; heatmap per block of 12; A177).
The same folder builds the 2027 prospect master file (every field, SHAP, percentiles, comps, site-default values; A102).
Post-draft "stat hexagon" cards (12-02, graphics only): `PostDraft_Model/pd_22_stat_hexagons.R`, five top inputs + OTHER
as percentiles vs 2010-23 drafted players, with each input's share of the grade push (A131).

---

## 5. Closed, rejected and parked ideas

| Idea | Date | Outcome and reason | Revisit if |
| Recalibration layer (shift, Platt, per-position Platt, isotonic) on post-draft, mixed, slot, pre-draft pool or veteran blend odds | 12-04 | PARKED: out of sample no map beats the odds as they are (best -1.6% RPS n.s.; isotonic / per-position up to +12% worse); Platt straightens Elite (slope 0.80 -> 0.98) but the score does not move (`Calibration_Research/`) | 2024 class / 2026 season shows a clear win in both rolling and LOCO (R85) |
|---|---|---|---|
| Rookie-style ordinal tier model (polr per position x future season) in place of the live dynasty future value | 12-20 | PARKED: ties live overall (5-season Spearman .617 vs .619), better in the top 100 (+.037, CI .003-.071) but over-values deep players (ranks 101-200 pred/actual 1.25) and years 4-5; a 50/50 blend is best by a hair (`Trade_Values/research/future_value_backtest/`, A179) | R117 hybrid (games share / prior PPG / pick per horizon in dv_11, or blend top 150 only) wins on 2021-2022 windows |
| Choosing the hybrid's years cutoff by cross-validation (k = 0..5) instead of 2 | 12-25 | RESEARCH ONLY: CV mostly picks 4 (.647 vs .640 top 100), difference from 2 not significant and calibration worse (1.05 vs 1.00) | New 5-season windows (2021+) separate the cutoffs |
| PPG two seasons ago as a hybrid input | 12-25 | Dropped by cross-validation in every fold (fv_05); proposal only | Later windows favor keeping it |
| Live pre-draft model applied to sophomore (two-season) inputs; `transferred` in a sophomore model | 12-06 | REJECTED: live model fed two seasons is miscalibrated (RB LOCO any-tier Brier skill -.18; re-trained .13, sig. better); transfers by year 2 were near zero before the portal, so the flag reads as a near-certain hit (all 14 transferred 2028 RBs A+) (`Sophomore_Preview/`, A165-A166) | Enough portal-era classes with outcomes (about 2030+) to learn a transfer effect |
| WR breakout definitions on research retainer: minimum jump (+3 PPG and +25%) and PPG over replacement vs his prior best | 12-05 | PARKED (Kyle): counted only in step 1 (257 and 79 tags, 135 and 61 shared with the proposed "beat expectation" tag); minimum jump mostly catches bounce-backs the credible baseline already expected | Kyle wants a second definition tested in step 2 |
| Separate prospect models per league scoring (half PPR, 6-pt pass TD, TE premium, first-down bonus) | 12-05 | REJECTED: tiers are within-position ranks, so only 0.5-3% of drafted players change tier; models trained on each scoring's tiers tie the live full-PPR model in rolling + LOCO (94 of 100 Brier ties, no A127 pass) (`Scoring_Format_Research/`, A156) | A new scoring rule moves whole stat types (e.g. 1 pt per carry) or Kyle wants league-specific boards for display |
| Round label (sunk cost) term in the post-draft model or pick values | 12-04 | REJECTED: regression discontinuity at the six round cutoffs shows no jump in rookie / year-2 snaps or seasons as starter (`Causal_Landing_Spot/`); log(pick) already carries the smooth slope (A134) | Never, unless the rookie wage scale changes |
| Prior-year team offense or QB quality as a cause of rookie production | 12-04 | REJECTED again: propensity / doubly robust estimates show slightly fewer rookie snaps on good offenses and no reliable points effect; good QB nothing (`Causal_Landing_Spot/`, A11) | Draft-day landing data shows otherwise |
| Combine (invite + measurements) in the pre-draft models | 12-03 | Pool-level skill not reliably better at any position; QB worse; closes at most 17% of the gap to draft capital (`PreDraft_Accuracy/`, A133) | RB lead (R76) confirms on 2024 |
| KeepTradeCut values | 11-12 | Never use: terms ban scraping and reuse on another site | KTC grants written permission |
| Crawl Sleeper leagues for trades | 11-22 | Sleeper Terms of Use 11.1/11.3 ban crawling and automated collection without written approval; used the Dynasty Daddy Trade Database (permission given) instead | Sleeper approves in writing |
| MDDB published mocks / consensus | 11-15 | Not usable: only R1 free, ToS bans using content to train/evaluate ML | Written permission or paid API |
| StickToTheModel mock in values | 11-11 | Personal non-commercial terms; kept private, not used | Never on the public site |
| Anchor-trade exponential trade curve (dv_08) | 11-10/11 | Reverted; replaced by additive per-game values (no consolidation premium) | Kyle wants a 2-for-1 premium (see R14) |
| Trade market: per-asset roster cost (package = sum of (v - c)) | 11-23 | Mathematically the same additive model; c not identifiable (synthetic fit c .80 vs true .15) | Never |
| Trade market: depth discount (k-th asset counts lambda^(k-1)) fitted jointly | 11-23 | lambda = 0 with equal values makes every trade fair, so the fit collapses | lambda fixed from outside data |
| Old `/dynasty/` page | 11-11 | Kept down; refresh stops if the folder reappears | Never |
| Player photos / headshots on post images | 11-29 | None licensed in repos or project files; scraping school/ESPN photos breaks their terms; initials badge in school colors used (Kyle) | CC-licensed or permissioned photos for all 12 |
| Equal-weight comps | 11-29 | Would weigh recruiting stars like production though the model barely uses stars; importance weights used (A100) | Kyle prefers simplicity |
| Block AI crawlers, log-ins, or a non-commercial (BY-NC) license | 11-26 | Kyle wants open use and AI access with credit; BY-NC would make commercial AI and media use unclear | Kyle wants paid or permission-only commercial use |
| Conference indicators / random conference intercept | 11-10 | No variant improved Brier | New level data |
| College usage / PPA features | 11-10 | Hurt WR hit Brier; data only 2014+ | Longer history |
| Draft-capital buckets (round, 1-12/13-32/Day 2/Day 3, tree-chosen position cuts, 1 to 10 equal-count or tree buckets) or log+bucket / spline in place of log(pick) | 12-03 | No held-out gain at any position (1 better of 384 bootstrap checks, 155 worse); buckets lose within-bucket ranking; in-sample AIC gains are cut-point overfitting (`Draft_Capital_Buckets/`) | Much more data (20+ more classes) or a structural change such as a new rookie wage scale |
| Target share, best target share, yards per target, catch rate as pre-draft inputs | 11-30 | Strong alone but no held-out gain at any position (move with yards share, rank corr .73); catch rate worse | Longer history or route data |
| Early declare x production; per-season share slope | 11-30 | Youth is already a live input; interaction and slope no gain (worse at WR/RB/TE) | - |
| WR PPA per target / final-season jump in the 5-input GLM | 11-30 | PARKED: leads (PPA better in all 3 tests, sig. in rolling) but within chance for 33 tests; not at TE | 2024 class confirms (R70) |
| Yards per route run | 11-30 | Not testable: routes only in proprietary PFF data | A permitted route source |
| Sharp Football (Sharp Football Stats) for college or NFL advanced metrics | 12-05 | No college player stats, routes or YPRR; NFL stats are team level, no export; terms personal non-commercial, no derivative works, no automated access, manual copying needs written consent (A155) | Sharp launches college player data and grants a written license |
| Sumer Sports college data (YPRR, grades) for a private model | 12-04 | Terms ban training any ML model on platform content (item 20) and scraping / copying; college data is only PFF-credited 2025-26 draft guides and a team-only NCAA database (A171) | Sumer grants a written data license |
| Rebalanced classes (over/undersampling, PA 5.2) for prospect models | 12-03 | Not run: distorts the odds that values are priced from; audit ranks it last (Course_Technique_Audit) | Grades only, never prices |
| Newer draft classes weighted more (0.5^(years back / 8)) | 12-03 | No gain pre or post; worse WR LOCO (Course_Technique_Audit/tests) | Rules change sharply (e.g. new CBA, scoring era) |
| Tuning alpha with lambda (0.1-1) | 12-03 | No gain; alpha 0.5 kept (A7) | - |
| Per-player random-effect aging curve in dv_11 (intercept or intercept + age slope) | 12-03 | Rejected: ranking unchanged, values too low (pred/actual .86-.93 vs .99), PPG error up | - |
| Bayesian horseshoe prospect model for accuracy | 12-03 | No gain (QB, post TE worse); ranges honest (80% ranges cover 88-93%) | Kyle wants ranges on the site |
| Conformal tier prediction sets on the site (e.g. "80%: Starter to Bench") | 12-04 | PARKED: honest but wide (about 3 of 4 tiers for anyone with a 15-70% any-tier chance); the calibrated odds bars say more; simplest sets look perfect while covering 20% of real hits (`Conformal_Research/`, A143) | A much sharper model (fewer tiers per set) |
| Multi-state chain in place of S(t) x availability (or x aging) in dynasty values | 12-04 | REVERSED 12-05: Kyle chose one survival model, health chain APPROVED for values (A152); production chain still rejected. Was REJECTED for values: health chain ties live (.701 vs .699, RMSE +0.4%), production chain and textbook chain worse; kept as a possible display (R90) | Comebacks or role changes becoming a bigger share of value; many more seasons |
| GAM smooth curves (all inputs, key inputs only, or pooled positions) in prospect tier models | 12-04 | REJECTED: worse than or tied with the identical straight-line model in every comparison (pre +1 to +4%, post +3 to +24% Brier; post pooled ties); REML keeps ~95% of inputs straight or drops them (A144) | Many more classes (curves need data) |
| Bell-curve (normal) ranges for rookie PPG or value | 12-04 | REJECTED: under-covers (PPG 78%, 63-68% for top projections; value 45-51%) because outcomes are skewed and spread grows with the projection (A142) | - |
| Conformal Proj. PPG / rookie value ranges on the boards | 12-04 | PPG range BUILT and LIVE 12-04 (F#80 / S#57, smoothed per position x projection third, 81-83% coverage); rookie value "0 to X" range still PARKED (R87) | Kyle asks for value ranges |
| Hierarchical Bayesian tier model, spread per input (v1) | 12-04 | REJECTED: overfits (post rolling .213 vs live .253); one learned spread (v2) or full pooling instead | - |
| Hierarchical Bayesian tier model (v2) / Bayesian full pooling, pre-draft | 12-04 | PARKED as the strongest pre-draft lead (beats live and PR #75 pooled in rolling and LOCO); post-draft ties live, CLOSED there | 2024 class confirms (R86) |
| Pooling positions (partial pooling) | 12-03, dev build 12-04 | PARKED as a pre-draft lead (beats live chosen models); post-draft ladder and mixed tie live, so CLOSED there | 2024 class confirms for pre-draft (R83) |
| Trees (RF, xgb) as main learner | 11-10 | Lost on rolling BSS (more variance) | Much larger samples |
| Engine simulation alone for veteran tier odds | 11-30 | Under-confident (said 25%, ~39% happened) and loses to a last-finish table; replaced by the recalibrated blend (A117) | Games projection fixed (issue 50) |
| Stacking meta-learner, neural nets | 11-10 | 8 rolling classes can't support it | - |
| lambda.1se | 11-13 | Worse out of sample | - |
| QB P(start) x starter value (A3) | 11-13 | Overcorrected backup QBs once the sd fix was in | - |
| Snap share / depth in PPG (A4) | 11-13 | Dynasty RMSE worse | - |
| Direct horizon models, still-playing 4+ games, old-age fixes | 11-13 | Worse out of sample | Old QB survival still high (R8) |
| Usage-model prior for years 1-3 in dynasty | 11-13 | Hurt redraft out of sample | - |
| Bühlmann-Straub prospect-model prior | 11-18 | No gain | - |
| Textbook Bühlmann-Straub k (EPV/VHM vs position mean) for the in-season blend | 11-24 | Rejected: k 1.2-2.0, values jumpier and less accurate (next top-50 RMSE 3.62 -> 3.84) | - |
| Kalman filter with talent drift for credible PPG (MLE or tuned to rest of season) | 12-04 | Rejected: tuned drift ties old live ROS (3.461 vs 3.462), jumpier (19.8% vs 16.8% big drops); MLE fits worse next season (MSE +0.16 to +0.27, sig.) | Late-season-only drift, or a per-game clock (R94) |
| Career-long Kalman filter replacing the 3-season history | 12-04 | Rejected: worse PPG errors and dynasty ranks; no aging / draft-prior pull | - |
| Trim extreme games (limited fluctuation) for steadier values | 11-24 | Rejected: steadier but ROS RMSE 3.462 -> 3.564 | - |
| Steeper (power > 1) or no-anchor fixed-unit value scale | 11-24 | Rejected: jumpier, stars over-priced vs realized pairs | - |
| Rank-exponential value curve (100k x e^(-0.024 (rank-1))) | 11-24 | PARKED: steadier (18.1% vs 25.6% big drops) and realized-fair (1.01), but ignores gap sizes and replaces A30 | Kyle chooses it |
| Shrink top-tier next-season projections toward each other (Bijan vs Gibbs) | 11-24 | Rejected: in-hindsight slope 0.52 for the top 12, but rolling fixes worsen top-24 next-season RMSE 3.76 -> 3.83 | More seasons, or a market-informed prior |
| Steadier values: k x 1.25 + EWMA 0.7 + top-10 anchor | 11-24 | BUILT 11-24 in the safer form (k1 unchanged, EWMA 0.7, top-10 anchor) after the PC rerun: F#45, S#38 (A91, A92) | - |
| Logged values (ln(1 + raw/c)) + trade-type/best-asset-gap adjustment (Kyle's proposal) | 11-24 | Logging rejected (steadier only by compressing the scale; A107). Kyle then approved the type/gap adjustment on ADDITIVE values as a calculator read: BUILT 11-24 (A89, S#37) | - |
| Weekly refit of the calculator's trade-type adjustment (tm_weekly writes shared/trade-adjust.js) | 11-29 | LIVE 11-29: coefficients are a frozen fit on trades to 11-20 (R30, issue 21) | - |
| Rebuild Value History on the new method (EWMA + top-10 anchor, 2016+) | 11-29 | LIVE 11-29: history stays on the old method, so 11-28 shows a one-time method jump (R32, issue 23) | - |
| League-specific 100k anchor so #1 stays near 100k in every league | 11-29 | LIVE 11-29: #1 shows ~95k-140k by league today (R34, issue 25) | - |
| Prior-year team offense in rookie models | 11-17 | No gain beyond grade | - |
| Fantasy start rate in PPG | 11-20 | No gain | Archived real start % exists |
| Market adjusted toggle (ESPN % rostered) | 11-20 | Built then closed: Kyle wants research only | Kyle asks again |
| Crowd start % vs model start chance ("who was right", buy/sell signal) | 11-20 | Idea; one-week test mixed | 4-6 weeks of archived ESPN start % |
| Squared / interaction terms | 11-20 | No gain (rookies); trade-value gain too small, QB worse | - |
| Points or PPG models for rookie values | 11-21 | Tier method better | - |
| Rushing per-carry bonus | 11-12 | Kyle passed | Kyle asks |
| Historical rookie pick values in Value History | 11-16 | Kyle chose players only (no mocks back then) | - |
| Release 3 of the redesign | 11-14 | Not approved (parts arrived via Value History) | Kyle asks |
| 3-level site split | 11-14 | Superseded by the unified platform spec | - |
| Handcuffs section (backup RB/QB starter potential) | 11-12 | IDEA ONLY, do not build until Kyle says. Spec: raw small-sample spot-start PPG over replacement, discounted by expected starts; backups on the main board stay; separate Handcuffs section | Kyle says build |
| Dynasty Daddy value history (bulk pull, market backtest) | 11-22 | PARKED: exists from 2024-08 via undocumented endpoints; ask DD first, Kyle decides (R21) | DD says OK and Kyle asks |
| Paywall (custom leagues, handcuffs, deep dives, exports) | 11-12 | Advice only; keep default boards and Market Check free | Kyle asks |
| 2-for-1 consolidation moves; check incoming player starts | 11-16 | Not built | Kyle asks |
| Fable optional items: 2028 picks, contend/rebuild toggle, live home lead, renv | 11-14 | Not built | Kyle asks |
| Weekly usage score / route participation / air-yard share on Usage | 11-24 | PARKED: no researched model yet (handoff rule 12); Usage launches with Breakout Watch | A usage model is built, tested and Kyle approves |
| Sign-off box, per-player notes, review sheets | 11-24 | HELD by Kyle | Kyle says build |
| Market Check curve fit / package power for DD and DP | 11-24 | Dropped for rank-matching (Kyle 11-24) | Never unless Kyle asks |
| Change the A+/A/A- cut points (merge A and A-, A+ top 3%, wider bands) | 11-25 | REJECTED: none beat the current 95/90/85 cuts in LOCO Brier; one merged A band is significantly worse | Samples double (R3 retrains) and A vs A- still flat |
| Archetypes as value inputs (veteran next-season PPG) | 11-28 | REJECTED 11-28: double counts production, no holdout gain (Archetype_Research/DOUBLE_COUNT.md) | A live-formula rerun or aging/survival test shows a gain |
| Style-specific aging curves; curved (top-producer) credibility | 11-29 | REJECTED: no holdout gain (AGING_AND_REGRESSION.md) | 2026 season retest (R55) shows a gain |
| Keep 2027 mock grades frozen between manual pd_09 runs | 11-29 | SUPERSEDED 11-29 by the weekly re-run (A111): frozen copies fed stale pre-draft grades into the faller bump | - |
| Fewer, data-led grades below A (merge B+/B; B- into C) | 11-25 | BUILT 11-25 as the five-grade scale (Kyle asked; see the 11-25 log entry and A94) | - |
| Backup QB future value as one Tweedie GLM / Tweedie xgboost on realized value | 11-24 | GLM explodes on a few players (Watson 2017: 3,259 pts); boosting predicts 0.37 of realized | Much larger samples |
| Backup QB starter chance from trees / elastic net / GLM + career history | 11-24 | None beat Kyle's five-factor GLM out of sample (bootstrap intervals include 0) | More seasons |

---

## 6. Assumptions register

Each row: the assumption, where it lives, the directions it could have gone, why this one was chosen, and how it was
tested. Status: ACTIVE, CHANGED (with date), or SUPERSEDED.

### 6.1 Outcomes and targets

| Id | Assumption | Where | Alternatives | Why chosen / evidence | Status |
|---|---|---|---|---|---|
| A1 | Rookie success = best finish tier in NFL years 1-3 (nested hits) | all rookie models, pre/post grades | Career value; years 1-4/5; total or per-game points; first-year only | Three complete seasons exist for 2010-2023; tier review 11-12: year 4 adds few hitters; points targets (11-20/21) rank pre-draft WR/TE better but price rookies worse | ACTIVE |
| A2 | Tier cutoffs QB/RB 8/16/24, WR 12/24/36, TE 6/12/18 | `te_common.R TE_CUT`, `pd_common.R TIERS`, site TIER | Same cutoffs for all; cutoffs from league starters; PPG thresholds | Kyle's choice matching 12-team starters; TE was 8/16/24 until 2026-11-12 (TE16/24 below replacement). TE6 is thin (14 hits) | CHANGED 2026-11-12 (TE) |
| A3 | Targets scored with nflverse full PPR (QB 4-pt pass TD), regular season | rookie models, tier calibration | Half PPR; 6-pt TD; league-specific | Standard, available; league scoring handled later in values. Pick research rescored for Kyle's leagues. Tested 12-05: separate scoring models add nothing (A156) | ACTIVE |
| A4 | A season with no games counts 0 points (a bust), not missing | rookie models | Drop or impute | Missing seasons are real outcomes for drafted players | ACTIVE |
| A5 | Season totals (not PPG) define finishes | rookie targets | PPG with games minimum | Tier review: PPG gives about the same hitters | ACTIVE |
| A6 | Training classes start 2010 | all rookie/pre models | Extend to 2006 (roadmap plan) | cfbd has almost no player data before 2008 | ACTIVE |
| A156 | One set of prospect models trained on full-PPR, 4-pt pass TD tiers serves every league; league scoring enters only through points (Value column, rookie pick prices, trade values), not through the tier models | rookie models, pre/post/mixed grades | Separate models per PPR level / pass-TD value; league-specific tiers from the visitor's settings; a scoring-mix input | 12-05 backtest (`Scoring_Format_Research/`): 0.5-3% of tiers change, refit ties keep in 94 of 100 Brier checks, none passes A127; 2027 top 24 keeps 22-24; extra models would cost refresh time and model-parity work for no gain. Confirms A3 | ACTIVE 12-05 |

### 6.2 Rookie and pre-draft modeling

| Id | Assumption | Where | Alternatives | Why chosen / evidence | Status |
|---|---|---|---|---|---|
| A7 | Elastic net, alpha 0.5, lambda.min, CV folds = draft classes | everywhere | Tuned alpha; lambda.1se; random folds | Keeps correlated stats together; class folds avoid leakage; lambda.1se tested 11-13, worse | ACTIVE |
| A8 | Draft capital enters as log(pick), unpenalized in post-draft | post-draft ladders | Raw pick; pick value chart; offset; pick-only for RB/WR/TE; penalized | Value falls steeply early; Fable finding 3: unpenalized never worse, better in 5 places; Kyle chose unpenalized for all positions | CHANGED 2026-11-14 (was penalized) |
| A9 | Strict rolling origin (train <= Y-3) is the honest test; historical grades use LOCO predictions | validation, grades | Rolling grades everywhere; untouched holdout | LOCO gives a prediction for every class; rolling check (11-13) confirmed published hit rates | ACTIVE (see R6 holdout) |
| A10 | Missing values: in-fold median + missing flag (pre-draft flag only if >1% missing) | preprocessing | Model-based imputation; drop rows | Leak-safe (ATPA 3.7a); flags carry signal (skipped drills, missing team totals) | ACTIVE |
| A11 | Landing spot = vacated share + incumbent production; no team offense quality | post-draft | Prior-year team fantasy offense; coaching; scheme | Team offense tested 11-17: no gain | ACTIVE |
| A12 | Linear penalized models beat trees; no stacking or neural nets | model choice | RF/xgb main; stacking; NN | Rolling BSS; 8 test classes too few for meta-learner | ACTIVE |
| A13 | No squared or interaction terms | all rookie models | x^2, pairwise products, GAM splines | Tested 11-20: worse or no gain; full GAM test 12-04 agrees (A144) | ACTIVE |
| A14 | Pre-draft model: no combine, no pick, no landing spot | pre-draft | Add combine as a post-combine stage | Kyle's spec: grade before the draft process | ACTIVE |
| A15 | Pre-draft pool = all eligible productive college players; drafted recalibration used only for pricing | pd_01, pd_11 | Train on drafted only | Learns P(tier) including not being drafted; level fixed for drafted players by a 2-parameter logit map | ACTIVE |
| A16 | Age proxy = years since high school; value age = 18.6 + years out of HS (or real birth date / mock age) | pre-draft, dv_13 | Birth dates (unavailable for college); class year | College data has no birth dates. Fable 5: yrs_since_hs effect partly selection | ACTIVE |
| A17 | FCS production deflated by transfer-based factors (receiving 0.685, rushing 0.685, passing 0.789), capped at 1 | pd_01 | Conference effects; no adjustment; drop FCS | Minor-league-translation style; FBS->FBS control group | ACTIVE |
| A18 | In-progress 2026 college season pro-rated to 12 games | pd_01 (2027 pool) | As-is (also computed, PD_NO_SCALE=1) | Mid-season comparability | ACTIVE until season ends (R2) |
| A19 | Model selection rule: highest rolling Brier skill averaged over 3 thresholds (simplest model wins ties) | pd_02 | AUC; log loss; LOCO | Probability quality matters for pricing | ACTIVE |
| A20 | Grades are within-position percentiles among drafted 2010-2023 players, fixed cut points | pd_06, pd_07 | Cross-position grade; class-relative | Comparable across classes; cross-position handled by the Value column | ACTIVE |
| A21 | Score = P(top) + P(top two) + P(any) (3/2/1 weighting) | grades | Other weights; expected points | Tier review: weights don't change rankings | ACTIVE |
| A22 | Class grades use the top K prospects (QB 12, RB 20, WR 32, TE 15) | pd_04 | Whole-class sums | Growing cfbd coverage would inflate later classes | ACTIVE |
| A23 | 2027 prospects: P(declare) adjustment for non-declared underclassmen (rookie picks); originally "assume everyone declares" | pd_12_declare_2027, dv_13 | Assume all declare; use declare flag only | Fable 5/10: selection effect ~2x overstatement; refit P(declare) | CHANGED 2026-11-14 |
| A24 | Mixed model: flat odds bump only for pre-draft A-range players who fell below A- | pd_11_mixed_model | 2+ step drop; gap-scaled; all pre-A players; stacked pre+post | LOCO backtest: flat bump best (log loss -13, 9/14 classes); gap-scaled lifted late D/F fallers who all missed | ACTIVE (2026-11-17) |
| A25 | Model parity: anything feeding the mixed model also feeds post and pre (where applicable) | all 2027 outputs | Mixed-only features | Kyle's rule 11-18: the model switch must compare models, not inputs | ACTIVE |
| A165 | A sophomore (two-season) prospect board uses the pre-draft recipe RE-TRAINED on 2010-2023 sophomore snapshots (first two years after the HS class, live productivity floor for everyone, 3 years out at the draft), each position's live chosen model, graded on the five-grade scale against drafted players' out-of-class sophomore scores | Sophomore_Preview/so_01-03 | Live full-career model fed two seasons (miscalibrated: RB BSS -.18); "first two seasons with stats" snapshot (untested, R107); separate model choice by sophomore rolling skill | Re-trained ties or beats the live model fed two seasons everywhere (RB sig.), and the grade scale must match the stage | RESEARCH ONLY (12-06); watchlist only, not on the site |
| A166 | Drop `transferred` from sophomore-stage models | Sophomore_Preview/so_03b_no_transfer.R | Keep it (all 14 transferred 2028 RBs A+); cap its coefficient; portal-era-only training (too few outcomes) | 0-6 transfers by year 2 in 2010-23, so the flag is portal-era drift; dropping it leaves LOCO skill unchanged | RESEARCH ONLY (12-06) |
| A167 | 2028 class scenarios = resample past sophomores' drafted-as-junior outcomes (tier points 3/2/1/0, 0 if not drafted as a junior) by position x sophomore grade for the top N (QB 12 / RB 20 / WR 32); worst / average / best = 10th / 50th / 90th percentile of 20,000 simulations, graded against the 12 past classes (HS 2007-2018) | Sophomore_Preview/so_04_scenarios.py | Per-player best / worst grades (overstates swings); model probabilities as Bernoulli draws (ignores the junior rule); finer score bins (thin cells) | Kyle agreed 12-06; checks out: actual inside 10-90% for 75-92% of past classes | BUILT for site (Sat 12-12 batch) |
| A168 | Class comparison for a sophomore board = past HS cohorts scored the same way (all sophomores, out-of-class, top N), outcome line = players drafted 3 years out of high school only; five-grade cut points on the percentile among past classes | Sophomore_Preview/so_04_scenarios.py | Compare with drafted juniors only (survivor bias makes 2028 look weak); include seniors (Kyle excluded) | Like-for-like on paper, Kyle's junior rule for outcomes | BUILT for site (Sat 12-12 batch) |

### 6.3 2027 draft capital

| Id | Assumption | Where | Alternatives | Why chosen / evidence | Status |
|---|---|---|---|---|---|
| A26 | Draft capital for 2027 = Kyle's own mocks | pd_09, combine_mocks.py | Analyst mocks (Renner, STM); MDDB consensus; ADP/rankings; no capital (pre-draft only) | Kyle owns his mocks; others restricted by terms. Renner used 11-12 to 11-15 | CHANGED 2026-11-15 |
| A27 | Grade at the MEDIAN pick across mocks that draft him; value = share drafted x value at median + share undrafted x UDFA value | pd_12_mock_range | Mean pick (Kyle's first choice); probability-weighted over every pick; best/worst | Kyle changed mean to median 11-18; best/worst shown as range | ACTIVE |
| A28 | Landing team = team in the mock nearest the median | pd_12 | Average of teams; no landing features | Needs one team for vacated/incumbent features; causes worst-case-above-median quirks | ACTIVE |
| A29 | Undrafted base rates from 2010-23 UDFAs (RB 2.5%, WR 1.7%, TE 1.6%, QB 0%) | pd_12 | Zero value; pre-draft model | Empirical | ACTIVE |
| A128 | Custom Mock scores the post-draft model in the browser from exported logits at pick 1 + one log-pick slope per position; only the pick changes (combine = average tester, age estimated, landing team from our mocks or average if unmocked) | pd_16, custom-mock/ | Export all coefficients + inputs and rebuild the design matrix in JS; precompute odds for every pick 1-257; let visitors change team too | Exact for a parallel-terms cumulative logit (gated), 20 KB, no preprocessing to port; team effect is small (A28 research) and would need the landing table per team | ACTIVE (site from 12-05) |
| A129 | Custom Mock "UDFA" = pd_12 undrafted base rates; player stays in the rookie pool | custom-mock/ | Zero (waiver value); post-draft model at pick 258+; pre-draft odds | Real outcomes of undrafted players; same rate the live mock range uses; the model has no undrafted pick to score | ACTIVE (site from 12-05) |
| A130 | Custom Mock "College" = removed from the 2027 pool (value 0, picks behind move up); a custom pick means drafted for certain (no share-undrafted blend) | custom-mock/ | Keep in pool at 0; carry to 2028 | Kyle: "College removes their value" | ACTIVE (site from 12-05) |
| A131 | Stat hexagon: named axes = raw input percentile vs 2010-23 drafted players at the position (outward = good football direction); OTHER = percentile of the summed SHAP of all remaining inputs; "grade push" = |SHAP| share of the player's total |SHAP| (log-odds, exact linear) | PostDraft_Model/pd_22 | Percentile of each input's SHAP (identical ranks for linear inputs, but flips "athletic" WRs inward); share of predicted P(any tier) change; percentile vs whole draft class; OTHER as an average of input percentiles | Raw percentiles read naturally ("93rd percentile completion %"), and SHAP share says how much it matters; summed SHAP is the only "other" measure that respects the model's weights | ACTIVE (graphics only) |
| A132 | "What draft capital knows that we don't" = residual of an out-of-class elastic net of log(pick) on the live pre-draft inputs + combine + true age (drafted 2010-23); parts entered as separate logistic inputs | PreDraft_Accuracy/pa_01 | Raw pick vs pre-draft score correlation; in-sample OLS; rank (pick-order) residual; modelling undrafted with a Tobit | Out of class avoids overfitting the "explained" share; log pick matches the post-draft model's pick term; drafted-only because undrafted have no pick | ACTIVE (research) |
| A133 | Pre-draft models stay combine-free (A14 kept): no position passes A127 (better in rolling and LOCO); RB measurements are a pre-registered lead | PreDraft_Accuracy | Post-combine pre-draft stage for all positions; invite flag only for TE; RB only now | Gains are small, mixed and not significant at pool level; QB measurements significantly worse | PROPOSED |
| A134 | Draft capital enters the post-draft models as continuous log(pick), not buckets | PostDraft_Model, position models, Draft_Capital_Buckets/ | Round dummies; football buckets 1-12 / 13-32 / 33-105 / 106+; tree-chosen position buckets; 1 to 10 equal-count or tree-placed buckets; log + bucket jumps; spline of log(pick) | Tested 12-03: none beats log(pick) on strict rolling or leave-one-class-out (log loss, RPS, AUC, Spearman); buckets discard order within a bucket and learned cut points are unstable across folds | ACTIVE (confirmed 12-03) |

### 6.4 Trade values

| Id | Assumption | Where | Alternatives | Why chosen / evidence | Status |
|---|---|---|---|---|---|
| A30 | Value = PPG over replacement x expected games, additive, 100k scale (top = 100,000) | dv_10, dv_11, engine.js | Rank-based convex curve fit to anchor trades (dv_08, #1 = #8 + #20); per-setting consolidation curve from simulated lineups; total points | Kyle's rule 11-11: additive and explainable. Anchor checks still printed (dv_anchor_check.csv: ratios 0.93-1.08) | ACTIVE (value rule); the "top = 100,000" scale part SUPERSEDED 2026-11-24 by A92 |
| A31 | Credible PPG: Bühlmann blends, 3-season games-weighted history with draft-pick prior (k2), then current season (k1), k fit per position on week-9 backtests | dv_10 | Classic EPV/VHM k; prospect-model prior; 5 seasons; start-rate weighting | Fit empirically; priors (11-18) and start rate (11-20) tested, no gain. Side effect: 9 hot games get ~60% weight (Stroud) | ACTIVE |
| A32 | Replacement = credible PPG of the Nth player (6+ games); reference league QB24/RB24/WR36/TE12 (12 teams, SF, no flex); site default adds 2 FLEX filled greedily by projected PPG | dv_10 LG_DEFAULT, engine.js | VOLS/VORP variants; waiver-wire average; dynamic by week | Simple, league-aware; R reference league kept for calibration, backtests, downloads, snapshots | CHANGED 2026-11-15 (site default) |
| A33 | Dynasty horizon = rest of 2026 + 2027-2031 for everyone (players and picks); discount v = 1/1.15 per season | dv_11, dv_13 | Age-based horizons; perpetuity; other discount | Kyle 11-13: same window for all | CHANGED 2026-11-13 (was to 2030) |
| A34 | Future upside via stop-loss E[(X - rep)+] with horizon-specific sd from h-year residuals | dv_11 | sd x sqrt(t) (old); no upside (floor at 0) | Old version made values 20% high; fix gives pred/actual 0.99 | CHANGED 2026-11-13 |
| A35 | Still-playing S(t): logistic by position (QB adds depth rank + share of starts) | dv_03, dv_11 | Kaplan-Meier; Cox; survival forest; 4+ games definition | Compared in dv_03; 4+ games and old-age fixes worse; multi-state chain 12-04 better calibrated on still playing (live ~4-7 pts low) but ties on value (A146) | SUPERSEDED 2026-12-05 by A152 (multi-state chain LIVE) |
| A36 | PPG aging: next-season PPG ~ current credible PPG + age curve + experience + draft slot (young) | dv_11 | Direct horizon models; usage priors | Direct horizons worse (11-13) | ACTIVE |
| A37 | Expected games from status: IR/Out/Doubtful/Q ratios, role x health credibility; own history counts injury misses only | rl_common, rl_dv10 | Games-played rate only; snap/depth in PPG | +.016 redraft Spearman (sig) | ACTIVE (2026-11-13) |
| A38 | Future seasons are 17 games | dv_11 | 18-game season | Current NFL schedule | ACTIVE |
| A39 | 2027 pick value = tier probabilities x historical tier outcomes (2010-22, season 5 from 2010-21) x age adjustment x calibration multiplier (1.03); slot = rank of value in the chosen league; only rounds 1-3 of 2027 | dv_13 | PPG models (rejected 11-21); market pick values; include 2028 | Backtest-calibrated; picks named by slot only (Kyle) | ACTIVE |
| A40 | Still-playing model without interaction terms | dv_11 | + cppg^2, cppg:age, lpick:exp | Kyle decided leave out 11-20 | ACTIVE |
| A41 | Scoring presets: each knob touches one position; QB catches full PPR and RB/WR pass TDs 4 pts in every preset | dv_13 | Full grid | Rounding error; 20 runs instead of hundreds | ACTIVE |
| A42 | First-down bonus 0-1 per rushing/receiving first down by position, never passing | dv_10/13 | Include passing FDs; per-carry bonus | Kyle's spec 11-12 | ACTIVE |
| A43 | Values are purely production-based; no market adjustment | engine.js | Market-adjusted toggle (ESPN rostered) | Kyle wants research only (11-20) | ACTIVE |
| A44 | No consolidation premium: 2-for-1 equals the sum | engine.js, moves.js | Convex curve | Additivity rule; moves are one-for-one | ACTIVE |
| A45 | A trade is "Too close to call" inside 10% | calculator, moves | 5% "About even" (old) | Values carry noise; Kyle's redesign spec keeps 10% | CHANGED 2026-11-14 |
| A46 | Values shown to the nearest 100, no interval | site | Ranges / tiers | Fable 9: avoid false precision; ranges not built | ACTIVE |
| A106 | Values are recomputed from scratch every week: no memory of last week's value, in-season k fit only at week 9, 100k scale anchored on the #1 player | dv_10, dv_11, engine.js | EWMA smoothing of credible PPG; k x 1.25-2; per-week or per-horizon k; top-10 average anchor; trimmed games | Simplest and best on ROS RMSE; stability research 11-24 found k x 1.25 + EWMA 0.7 cuts big drops by 30-40% for +0.016 ROS RMSE and better next-season top-50 error (R29) | SUPERSEDED 11-24 by A91 (EWMA smoothing) and A92 (top-10 anchor); renumbered from duplicate A87 (then A97) on 11-29 |
| A107 | Values stay additive and unlogged, with no trade-type or best-asset-gap adjustment on the calculator | engine.js, calculator, moves | ln(1 + raw/c) values (c 5/20/60) + adj(type, g) fitted on DD trades or on realized points; type premium on top of untouched 1-for-1s | 11-24 research: logging steadies only by compressing; additive + adjustment beats log + adjustment on real trades; the type premium on top of our values worsens multi-player agreement (0.80 -> 0.98) and adds nothing on realized points (error ~1.09) | ACTIVE for 'additive, not logged'; the 'no adjustment' half SUPERSEDED 11-24 by A89; renumbered from duplicate A88 (then A98) on 11-29 |
| A108 | 100k anchor constant set per league: c = ANCHOR_C x exp(sum beta (x - x_ref)) over teams, SF, RB, WR, TE, FLEX (scoring terms 0: a 65-week refit did not help out of sample); reference league exactly 1.33 / 1.31 | shared/engine.js anchorC, dv_10 anchor_league, dv_15 | One constant for all leagues (A92); a lookup table of 192 lineups; a weekly ratio to the reference league; scoring terms from one week or from 65 weeks | 11-29: league-to-league #1 spread smaller out of sample in 17 of 18 season x sheet checks; constant per league keeps steadiness; weekly ratio rejected (scale jumps 10%+ in 8.6% of weeks vs 1.2%) | ACTIVE 11-29 (refines A92) |
| A109 | Calculator trade-type coefficients refit weekly on the last 42 days of trades; a type with < 200 trades or a curve > 0.35 from the 11-24 fit keeps the 11-24 numbers | tm_08, trade-calculator/data/ta_fit.js, shared/trade-adjust.js | Frozen 11-24 fit; all trades since Sep 8; half-life 10/21 days; last 4 weeks | ta_06 rolling backtest: last 6 weeks 0.1899 vs frozen 0.1911 (last 4 weeks 0.1898 but noisier week to week) | ACTIVE 11-29 (updates A89) |
| A110 | Value History uses the live method (EWMA 0.7 per-season state, top-10 anchor), rebuilt in week order 2016-2026 | Trade_Values/history (hv_01, run_chain.sh, METHOD, state/) | Keep the old method for history (11-24 choice) | Kyle 11-29; same accuracy (Spearman 0.678 both), history and live on one scale | ACTIVE 11-29 |
| A113 | PC project root is `E:\Claude` (from 2026-11-25) and the CFBD key file is `E:\Claude\.Renviron`; scripts locate siblings relative to their own folder, only Task Scheduler entries and register_task.ps1 name the drive | refresh.sh, run_r.sh, run.sh, tm_weekly.sh, tm_0x | Keep C:\...\Documents\R Studio; hardcode E: in every script; leave the key on C: | C: was out of space; relative paths survive another move with only the two task entries to change | ACTIVE 2026-11-29 |
| A114 | The workbench tray keeps trades in the calculator's link format ("Name|POS", "pick-1.01") and compare items as players.json ids, in this browser only; totals use the saved league and mode with the calculator's 10% rule; no per-row table buttons | shared/workbench.js | Spec's new js/state.js and pa_league_v1 / pa_workbench_v1 keys; ES modules; per-row buttons on every table | Keeps saved leagues and shared links working, one engine and one verdict rule, Kyle's 11-14 one-button-per-table rule (11-30 default, not overruled) | ACTIVE |
| A115 | Win-Now / Balanced / Rebuild = rest-of-2026 part / full dynasty value / 2027-2031 part of the same engine value; picks are all future; additive | shared/horizon.js | Spec's per-horizon discount rates (higher/baseline/lower r) | Kyle 11-30: "basically now/future values; don't include the discount value"; keeps one value, R parity and the 100k anchor | ACTIVE |
| A116 | (SUPERSEDED 11-30 by A118) Elite / Starter / Flex / Bench names = the models' top / second / third / no tier season in years 1-3, shown only for 2027 prospects, the 2026 class and 2027 picks; percentages by largest remainder; package odds use picks only, assuming independence | shared/horizon.js, calculator | Veteran tier odds from a normal approximation of PPG; show draft-time odds for every drafted player | Only current forecasts are shown; no veteran tier model exists yet (R62); independence is a simplification | SUPERSEDED 11-30 (A118) |
| A117 | (ACTIVE 11-30, dv_16) Veteran next-season tier odds = 0.5 x engine Monte Carlo recalibrated on earlier seasons + 0.5 x last-finish frequency table; year 1 only, labelled "next season" | Trade_Values/research/vet_tier_odds/ | Engine simulation alone (under-confident, log loss 0.405); last-finish table alone (0.406); tuned blend weight (overfit risk on 5 seasons) | Lowest held-out log loss (0.390) in 4 of 5 seasons and at every position, calibration near the diagonal; fit once a year (dv_16a), applied weekly (dv_16) | ACTIVE |
| A118 | Tier names on the site: prospects, the 2026 class and 2027 picks = best finish in years 1-3 (draft models); every NFL player = next season's finish (A117, vt.js), the 2026 class shows both, labelled. Calculator package odds count players and picks together: P(at least one Elite or Starter) = 1 - product(1 - p), labelled as different windows and independent. Mid-season inputs scaled to a full season | shared/horizon.js, player/, shared/search.js, trade-calculator/ | Players only after the season ends; picks-only package odds (A116); a correlation adjustment for teammates | Kyle 11-29 wanted veterans and picks side by side now; independence noted on the page | ACTIVE |
| A119 | Credibility shown per player = the dv_10 weight Z = n / (n + k1) on 2026 PPG (k1 already includes the 11-24 steadiness multiplier), with games and PPG of both parts, reference league; credible PPG also carries the week-to-week smoothing, so Z x 2026 + (1 - Z) x history is close to, not exactly, the credible PPG | dv_12b_credibility.R, cred.js, player/ | Recompute Z in the browser from tv.js games and k1; show k2 (prior) weights too | One source of truth from the R model; k2 detail is in the drawer formula only | ACTIVE |
| A120 | Homepage snapshot: the refresh writes each tab's top 5 into index.html (templates between SNAP markers), reference-league values; the live script redraws for the visitor's league | rf_05_home_snapshot.R, index.html | Separate JSON file (still needs a fetch); server-side rendering per league (no backend) | Instant and no-JS content with one small step; markers keep the rest of the page hand-edited | ACTIVE |
| A121 | Market value on our scale = our value of the player at the market's (Dynasty Daddy) rank, in the fixed Market Check league | player/ (front-end) | Power-curve fit of market values to ours (A83, superseded); export from R | Same rank mapping as A98; shape-free; no new R export needed | ACTIVE |
| A122 | Search filter words (qb/rb/wr/te, age < N / under N / over N, a class year, risers/fallers) filter instead of matching names; filters alone rank by dynasty value in the visitor's league; without a class or move filter only current players and 2027 prospects are listed | shared/search.js | A separate filter UI; a query language with field:value | Typing stays the one interaction (spec M2); words that read naturally | ACTIVE |
| A123 | Live league change contract: nav.js fires cancelable "pa:league-apply" {S}; a page that redraws itself calls preventDefault, otherwise the page reloads. Player Values and the Trade Calculator handle it; profiles, boards and home reload | shared/nav.js, trade-calculator/, tv_page_template.html | Re-render every page; a global state store with subscriptions (spec's state.js) | Smallest change that keeps one engine call per render; pages opt in one at a time | ACTIVE |
| A124 | Draft-model checks are reported on each class's top 12 / 24 / 48 by draft pick as well as on all drafted players; the pool is chosen by pick so neither model picks its own players | PostDraft_Model/exp_top_n_vs_slot | All players only (late picks dominate); pools chosen by each model's own rank (biased); fantasy ADP (no licensed data) | Kyle 11-29: the players worth targeting are the top of each class | PROPOSED |
| A125 | Yes/no metrics for the prospect models use a cut-off that flags, per class and position, as many players as the model itself expects to hit (sum of its odds); 50% and grade cut-offs reported alongside | Classification_Metrics | 50% (too strict for 12-26% events); F1-optimal cut-off (picked with hindsight); grade A/A+ (LOCO only) | Uses no outcomes, so stays out-of-sample; lands near the F1 peak (odds 25-35%) | PROPOSED |
| A126 | Pre-draft inputs are chosen by shrinkage (elastic net / live chosen model), not by hard selection | PreDraft_Model/pd_02 | Forward stepwise AIC/BIC; lasso 1-SE; relaxed lasso; transform candidates | Predictor_Selection test 11-30: none beats live in strict rolling; stepwise AIC far worse | ACTIVE |
| A127 | New pre-draft inputs are adopted only if fixed in advance and better in strict rolling AND both LOCO checks, then confirmed on a class not used in the test (next: 2024) | New_Inputs | Adopt on rolling alone; adopt on average gain; drop leads entirely | 11 inputs x 3 tests x 4 positions make chance wins likely; the 2024 class is fresh data | PROPOSED |
| A135 | Remaining course techniques are tested in the audit's order (pooling + class weights first, then per-player aging, Bayesian last) under the A127 adoption rule; rebalanced classes and refits of already-tested methods are not re-run | Course_Technique_Audit | Test all 9 at once; Bayesian first for ranges; stop technique work and only seek new data (R77) | Past swaps were within noise, so a few pre-registered tests limit chance wins; thin TE/QB samples are where pooling and weights can help | PROPOSED 12-03 |
| A136 | Pooling positions is the leading accuracy improvement but is NOT adopted until confirmed: one penalized model over QB/RB/WR/TE, each input = shared column + position deviation (same in-fold prep, standardized within position, position intercepts and post-draft shared log_pick unpenalized) | Course_Technique_Audit/tests ct_01 | Adopt now on the rolling result; separate models per position (live); full GLMM / hierarchical Bayes | Rolling and LOCO agree, but many comparisons were run and the test used binary enets, not the live ordinal ladder / WR GLM / TE ensemble | PROPOSED 12-03. UPDATED 12-04 (dev build): pre-draft only; the pooled ordinal ladder and mixed model tie live, so post-draft and mixed stay per position (A25 parity does not force pooling there: parity covers inputs, not model form) |
| A137 | Class weights (newer classes count more), tuned alpha and per-player random-effect aging stay out | tests ct_01, ct_03 | Adopt any of them | No gain in rolling or LOCO; per-player aging under-predicts values | PROPOSED 12-03 |
| A140 | The Bayesian ordinal pre-draft model (hierarchical v2 and full pooling) is pre-registered with the PR #75 pooled elastic net for the 2024-class check and NOT adopted now; if one is adopted, prefer full pooling or one learned spread over a spread per input | Hierarchical_Bayes/ hb_01-hb_05 | Adopt now (wins rolling and LOCO); keep live; per-input spreads (v1) | Many comparisons and a spec change (v1 -> v2) after the first post-draft run; the 2024 class is the clean test (A127); v1 overfit; it also needs rstan on the PC | PROPOSED 12-04 |
| A142 | If a range is ever shown for Proj. PPG or rookie value, it is a conformal range from past out-of-class misses, with separate cut points per position x projection band (value: per projection fifth on log(1 + value)), low and high sides set separately, 80% | Conformal_Research/ cf_02, cf_03 | Bell curve +/- z SD; one width for everyone; scaled by projection; CQR; Bayesian predictive ranges (F#78) | Bell curve under-covers (PPG 78%, value 45-51%); one width covers top projections 67-70% and QBs 51%; per-band keeps 80-84% in every band and position with the best or near-best interval score in both designs. Bayesian ranges only exist for tier odds, not PPG | ACTIVE 12-04 (LIVE on the boards, F#80 / S#57; smoothed between thirds) |
| A143 | Tier odds stay as probability bars; no conformal tier prediction sets on the site | Conformal_Research/ cf_01 | Label-conditional or ordinal 80% sets next to the odds | Sets are honest but hold ~3 of 4 tiers for any real prospect, so they add little to calibrated odds (F#77); marginal sets cover 20% of real hits and would mislead | PROPOSED 12-04 |
| A144 | Prospect tier models keep straight lines on their prepared inputs (log(pick), shares, rates); no GAM smooth curves | GAM_Research/ ga_01, ga_04 | Smooth curves on every input; curves only on age / pick / production / recruit; curves with positions pooled | No curve version beats its straight-line twin out of sample (pre +1 to +4%, post +3 to +24% Brier worse; key-only and pooled versions tie at best); REML itself keeps ~95% of inputs straight; curves need more hits than 14 classes give | PROPOSED 12-04 |
| A146 | Dynasty values keep the live two-state survival engine (S(t) logistic, missing a season ends the career) x availability x PPG aging; no multi-state chain | MultiState_Research/ ms_01 | Health chain (starter+bench / part / out1 / out2 / retired) for survival and games; production chain (starter / bench / part) for value; textbook chain (state + age only) | Health chain ties on value (.701 vs .699) though better on still playing; production chain .696 and textbook .622 worse; comebacks are 1% of value; live is simpler and already right on total games | SUPERSEDED 2026-12-05 by A152 (Kyle: one survival model) |
| A145 | If a pooled pre-draft model is adopted after the 2024 check, a REML-penalized pooled ordinal model with straight lines (mgcv ocat, GAM_Research pool_lin_ord) is an acceptable fast substitute for the Stan model only if it scores within noise of it on 2024 | GAM_Research/ ga_04 | Stan only; PR #75 pooled enet | Ties Bayes full pooling on 2010-23 (.214 / .219 vs .221 / .224, n.s.) and fits in ~1 minute with no MCMC checks | PROPOSED 12-04 |
| A147 | Landing spot is treated as a real but modest cause of year-1 usage: post-draft keeps vacated share + incumbent production as is (RB/TE in, WR zeroed by the elastic net), no team-offense or QB-quality input, no round-label (sunk cost) term | Causal_Landing_Spot/ cls_02, cls_03, cls_04 | Force vacated share into the WR model; add team offense / QB; add round dummies; add a causal landing adjustment to rookie values | AIPW open-job effect +0.7 rookie pts/team game, +0.5 PPG yrs 1-3, tier hits +2 pts n.s. (too small to move tier odds); offense / QB effects unreliable; RDD finds no round-label jump | PROPOSED 12-04 |
| A148 | In research, vacated share = 1 - (last year's position opportunity held by players on the team's season roster or with a stat for the team in the draft year) / (last year's position opportunity); opportunity = QB pass attempts, RB carries + targets, WR/TE targets | Causal_Landing_Spot/ cls_01 | Draft-day roster (transactions); week-1 roster; post-draft model's own vacated feature | nflverse rosters are season-level (last team), so draft-day status isn't available without transactions; leaks camp cuts into the treatment (biases up) | ACTIVE (research only, 12-04) |
| A149 | In-season credible PPG stays the static Bühlmann blend (Kalman filter with no talent drift, prior worth k1 games), with k fit to the forecast horizon, not by likelihood | dv_10 (unchanged) | Local-level Kalman with drift (MLE or ROS-tuned q); level-scaled noise; career-long filter replacing the 3-season history | Kalman_credibility 12-04: drift ties ROS and is jumpier; MLE trusts the season too much (next-season MSE +0.16 to +0.27 sig.); career filter worse | ACTIVE (confirmed 12-04) |
| A150 | In Kalman research, weekly points = change in cumulative points between point-in-time snapshots (reference scoring), from the pre-R32 history (raw credible PPG) | Trade_Values/research/kalman_credibility/ kf_00 | Rebuild from nflverse weekly stats; R32 (EWMA) history | Matches the F#43 panel exactly (history PPG backs out with sd 0.007); R32 history stores smoothed credible PPG | ACTIVE (research only, 12-04) |
| A151 | Profile rest-of-2026 PPG range = live credible PPG +/- 1.2816 x sqrt(Kalman variance after W weeks / n games (level-scaled noise, MLE q, r, P0 per position, 2016-2025) + drift and noise over expected games left), x league/reference credible PPG | prospect-actuary shared/vet-range.js; Football kf_05 | Conformal range per position x level (A142 style); range around the Kalman mean; no range | Out-of-sample veterans 82%, top-24 80%; computed in the browser with no new data file; keeps the displayed credible PPG as the centre | ACTIVE (LIVE 12-05) |
| A152 | Dynasty values (2027-2031) and profile career odds use ONE survival model: the multi-state health chain (Starter+Bench / Part / Out1 / Out2 / Retired, multinomial transitions per position) for still-playing odds and expected games; credible PPG, PPG aging and stop-loss unchanged | MultiState_Research/ ms_01 (ms_h); Saturday build in dv_11 | Keep live S(t) x availability (A146); chain survival x live availability (ms_s); production chain | Kyle 12-05: two survival models is not actuarially consistent; ms_h ties live on value (.701 vs .699) and is better calibrated on still playing and games; ms_s ties too but keeps a second games model | ACTIVE 2026-12-05 (LIVE, ms_chain.R) |
| A154 | Years since high school for an unrecruited player = a hand-checked HS class from `pd_hs_year_overrides.csv` where listed, else first cfbd season minus one year (unchanged); the override sets eligibility and yrs_since_hs only, recruit_missing stays 1 | PreDraft_Model/pd_01_pool_build.R, pd_hs_year_overrides.csv | Keep the one-year guess for everyone; treat every unrecruited 2027 player as eligible; pull lower-division stats (no licensed source) | Fixes a real eligibility miss (Dehnicke, HS 2024, looked 2 years out) without changing any historical row; hand list stays tiny and sourced | ACTIVE 2026-12-05 (LIVE on the PC) |
| A153 | The chain's part-season state is split by role when active: "starter who missed time" if snap share >= 60% in games played (depth #1 if snaps missing; QBs started half their games; RBs team-relative: >= 40% snaps or the team's lead back in most games, for split backfields), or PPG at/above the startable line, or Starter state last season; else "part-timer"; Part transitions also get their own credible-PPG slope. Snap share labels the state only, not credible PPG | MultiState_Research/ ms_04 | One Part state; injury-report split (3+ weeks Out/Doubtful/Reserve/PUP); PPG slope only; injury + slope | Kyle's rule 12-05; sharpest separation (starter next year 14.7% vs 1.2%), lowest error (69.88, level with live 69.85), fixes Achane / Hurts / Lamar; differences between fixes within noise | ACTIVE 2026-12-05 (LIVE) |
| A155 | Sharp Football (sharpfootballanalysis.com / Sharp Football Stats) is not a data source for any model, public or private; NFL team metrics it shows (PROE, EPA, personnel) come from nflverse play-by-play instead | (none) | Use its NFL team tables privately; ask Sharp for written consent | No college player data, routes or YPRR; ToS: personal non-commercial, no derivative works, no automated access, manual copying needs prior written consent; nflverse covers the same NFL team metrics under CC BY | ACTIVE (12-05) |
| A171 | Sumer Sports is not a data source for any model, public or private | (none) | Use free draft-guide stats privately; transcribe by hand; buy SumerPass | Platform ToS item 20 bans training any ML model on its content, items 8-9 ban copying and scraping; college coverage is 2025-26 only and PFF-sourced; SumerPass is NFL only | ACTIVE (12-04) |
| A172 | Fantasy Points is not a college data source | (none) | College Football package; Data Suite | Data Suite is NFL only; the college package has projections and fantasy reports, no charted routes or YPRR; terms are personal non-commercial with a scraping ban | ACTIVE (12-04) |
| A141 | Post-draft and mixed models stay per position and non-Bayesian | Hierarchical_Bayes/ | Bayesian hierarchical or full-pooling ladder | Ties the live ordinal ladder in rolling and LOCO; slightly behind the PR #75 binary pooled enet in LOCO; log(pick) already carries what pooling adds | PROPOSED 12-04 |
| A138 | Tier odds explanations: letters E/S/F/B = Elite/Starter/Flex/Bench; cut-offs read from PAHorizon.TIERS (QB/RB 8/16/24, WR 12/24/36, TE 6/12/18); worded as exclusive bands (best finish QB9-16), matching how the bars split the cumulative odds; tap opens an inline explainer (no floating tooltip) | shared/horizon.js, search.js, player/, trade-calculator/ | Hover-only title text (does not work on phones); floating popover (clipped inside the scrolling search tray); "Below" instead of Bench (Bench already used site-wide) | Inline expansion works on phones and inside the search tray; one handler serves every page | ACTIVE |
| A139 | (ACTIVE 12-04) Tier odds are shown as the models produce them, with no extra recalibration map beyond the existing ones (pd_11 Platt for drafted-player pricing, dv_16a Platt on the veteran engine) | Calibration_Research/ | Platt map per event on post/mixed/veteran blend; Elite-only Platt or a cap on Elite odds above ~40%; isotonic; per-position Platt | Site odds calibrated (pre pool slope ~1, mixed LOCO average within 1 pt, vet blend within 0.6 pt); no out-of-sample map wins (best -1.6% RPS n.s.), flexible maps overfit (+8-12% rolling); known deviations (top-rookie Elite slope ~0.75, vet blend ~1.15) small in score terms | ACTIVE |
| A173 | Backup season (research) = fewer than half the team's starts, did not start the team's first game, on a roster at season end; "becomes a starter" = half or more of team starts in y+1 or y+2 | research/backup_qb bq_01 | Depth-chart tag at a snapshot (only 2012+, noisy); any start; 8+ starts | Season-level, available 2002+, separates injured starters (rule B) from true backups | RESEARCH 11-24 |
| A174 | Backup QBs get 0 redraft value in every league setting | Kyle 11-23 (not built) | Live role model (P(play) x credible PPG); start-chance model | Kyle's rule; backtest: RMSE 7.85 vs 7.54 live, so it costs little | PROPOSED 11-24 (not live) |
| A175 | Starters on IR keep redraft value with expected games = team games left - 4 (start at 4, adjust) | Kyle 11-23 (not built) | Live status ratio (~1.7 games); rule x 0.59 return factor; rule only with 8+ games left | Kyle's rule; backtest says x ~0.6 or a games-left condition fits better | PROPOSED 11-24 (not live) |
| A176 | Backup QB future value = P(starter within 2 yrs, 5-factor GLM) x E[future value if starting] (gamma GLM: age, spot-start PPG, log pick) + (1 - P) x E[value if not] | research/backup_qb bq_03 | Live dv_11 path; constant value if starting; Tweedie GLM / GBM | Lowest RMSE on 2016-2020 backups; values young high picks more, veterans less | RESEARCH 11-24 |

### 6.5 History, research and site

| Id | Assumption | Where | Alternatives | Why chosen / evidence | Status |
|---|---|---|---|---|---|
| A47 | Value history: data before each Tuesday only; models refit on earlier seasons; future seasons same length as season S | Trade_Values/history | Use final models (leaky) | Kyle asked point-in-time; leak list documented | ACTIVE |
| A48 | Value history excludes rookie picks | history | Price picks from past mocks | No mocks existed back then; Kyle's choice | ACTIVE |
| A49 | Team matchup projection = multiplicative credibility (+ closing lines when available) | Team_Matchup_Model (branch) | GBM; additive off+def | GBM 1-2 R² points worse; naive additive worse than league average | RESEARCH |
| A50 | Pick strategy: price = dv_13 value at draft; realized on the same scale (v = 0.93 as recorded in project memory) | Rookie_Pick_Strategy | Market prices (not available historically) | Only consistent price history we own | RESEARCH |
| A51 | Market references = Dynasty Daddy + DynastyProcess, never KTC | value-research | KTC, FantasyCalc, others | Terms of use | ACTIVE |
| A52 | Site is static (GitHub Pages), all league math in the browser, one engine.js | site | Backend/API | Free hosting, no keys, Kyle's spec | ACTIVE |
| A53 | Phones keep the light theme | theme.css | Dark charcoal theme (Kyle's original spec) | Kyle chose matching desktop | ACTIVE |
| A54 | Table rules: header always visible; only Rank frozen; one "Start a trade" button | site tables | Frozen name column | Kyle 11-14 | ACTIVE |
| A55 | Default league on site: 12 teams, SF, full PPR, 4-pt TD, 1/2/3/1 + 2 FLEX | shared/league.js DEF | No-flex (old default) | Kyle 11-15, matches X images | CHANGED 2026-11-15 |
| A56 | Player ids are permanent slugs `name-class` | data/players.json | gsis/pfr ids | Covers college prospects who have no NFL id | ACTIVE |
| A57 | Sleeper picks: 2027 rounds 1-3 valued (exact slot if order set, else round average); 2028+ and round 4+ listed, not valued | shared/sleeper.js | Value future picks at a discount | No model for 2028 classes yet | ACTIVE |
| A58 | Team needs: bottom third = Need, top third = Strength; spare = next player >= half an average starter | league page | Absolute thresholds | Relative to the league | ACTIVE |
| A59 | Contending/Rebuild: fair = within 10% dynasty; contend = +10% redraft; rebuild = +10% future; gains < 1,000 dropped | moves.js | Consolidation moves | Kyle 11-16 | ACTIVE |
| A60 | Profile comparables = 5 closest past seasons by age, PPG, prior PPG; shown as outcomes, not used in values | build_production.py | Use in projections | Display only | ACTIVE |
| A61 | Team analytics: passing and receiving double count by design | teams.js | Split credit | Stated on page | ACTIVE |
| A62 | Weekly gates: replacement lines within 2016-2025 week-9 range +-2 PPG; pick multiplier 0.7-1.6; <= 15 players leave either top 50 (from week 8); browser within 100 points of R | rf_03_gates.R, rf_gate_limits.csv | Looser/stricter limits | Historical maxima (never more than 8 top-50 exits) | ACTIVE |
| A63 | Redraft "now" = latest week; credibility constants still fit on week-9 backtests | dv_10 CUT26 | Refit k by week | Simplicity; history uses early-week min-games rule | ACTIVE |
| A64 | Post-draft grades are not rerun weekly | refresh | Rerun weekly | They use draft capital and college data only | ACTIVE |
| A65 | Snap features before 2013 imputed | year-2 models | Drop 2010-12 rookies | Snap counts start 2013 | ACTIVE |
| A66 | The 2026 season is the "current" season; replacement and values use 2026 week-by-week data | everything live | - | Calendar | ACTIVE until season ends (R1) |
| A67 | Kyle's leagues (half PPR, 6-pt TD, TE premium, FD bonuses) are evaluated by rescoring production with generic prices | Rookie_Pick_Strategy rp_07 | League-specific price model | Only generic price history exists | RESEARCH |
| A68 | Research uses Python in the cloud when R is unavailable, matching R outputs (e.g. realized value r = .99 with pp_03) | research folders | Always R on PC | Container lacks some packages; checked against R | ACTIVE |
| A69 | Year-2/3 usage models are research and buy/sell only, not in values | position models | Feed dynasty values | Tested as prior 11-13, hurt redraft | ACTIVE |
| A70 | 2027 board names: alias list maps mock names to board names (Ryan Coleman-Williams = Ryan Williams, Hollywood Smothers = Daylan Smothers, Quintrevion Wisner = Tre Wisner) | combine_mocks.py aliases | Fuzzy matching | Exact and auditable | ACTIVE |
| A72 | Board "Proj. PPG" = projected PPR points per game over NFL seasons 1-3 in games played, elastic net on the grade's own inputs, trained on players with 1+ game weighted by games; past classes out-of-class; mixed = post + faller bump in PPG | pd_13, pd_14 | Projected total 3-yr points (S#33 first preview); rookie-year PPG; expected PPG including zero-game risk | Kyle chose 3-yr PPG 11-23; per-game separates "how good when he plays" from the grade's "will he make it"; 3-yr PPG beat rookie-year PPG in the value tests | ACTIVE |
| A73 | Rookie values and pick prices stay on the tier odds; Proj. PPG is display only | dv_13 | PPG-model values; hybrid (PPG top 24, tiers outside) | Tier method best in every 11-21 backtest (.540 vs .516-.519; hybrid .491) | ACTIVE |
| A74 | Mock range: best/worst cases keep their own faller boost, but worst <= median <= best on each tier's odds and the grade (capped / floored at the median-pick case) | pd_12_mock_range | Per-case boost with no cap (worst > median for 5 players); faller status fixed at the median; best/worst from the plain post-draft model only | Kyle's call 2026-11-23: keep the boost, max it at the median | ACTIVE 2026-11-23 |
| A75 | "Trade" values: every trade is roughly fair and package values add (sum of asset values per side) | Trade_Market tm_02 | Consolidation exponent (sum of v^alpha); per-shape term; pairwise 1-for-1 only | Additive matches our 100k scale; holdout shows a large stud premium, so this is the first thing to revisit (R23) | RESEARCH 11-23; 11-23 tm_04 keeps additivity but recalibrates the spread (A80); the gap is partly a fit artifact and partly a real market premium |
| A76 | Trade recency: weight 0.5^(age/H), credibility shrink to the long-run fit with k; H = 7 days, k = 2 | tm_02 | All trades equal; last 30 days only; H 14-120; k 10/50 | Best on a 14-day time holdout in dynasty and redraft; both at the edge of the grid (3 days added for the next run) | RESEARCH 11-23 |
| A77 | Trade leagues kept only if our settings describe them: 8-14 teams, 0.5/1 PPR, TE premium <= 1, no best ball; settings enter as SF, full PPR, TEP, (teams-12)/2, starters-10 per position group | tm_01, tm_02 | Exact-setting subsets (too thin); all leagues pooled with no terms | Lets one model give values for any of our settings; pass TD and first-down bonus are not in the data, so trade values ignore them | RESEARCH 11-23 |
| A78 | Trade source = Dynasty Daddy Trade Database (`api.dynasty-daddy.com/api/v1/trade/search`), pulled once from Kyle's PC at ~2.5 s per call; raw trades and league ids stay private on the PC | tm_01 | Crawl Sleeper ourselves | DD owner gave Kyle permission 11-22; Sleeper ToS bans crawling | ACTIVE 11-23 |
| A80 | Market values on our additive scale: light shrinkage (LAMBDA0 0.05) and one stretch v' = v^s chosen so holdout trades show no consolidation gap | tm_04 | tm_02 as is (flat); roster cost; depth discount; stretch by MAE (always s = 1) | Only option that recovers known values in synthetic tests and puts package prices on an additive scale; the s = 1 (straight-up) view is reported next to it | RESEARCH 11-23 |
| A81 | Dynasty market comparison uses only 1-for-1, 1-for-2, 2-for-2, 2-for-3 trades (75% of trades) | tm_04 TM_SHAPES | All shapes | Kyle 11-23: bigger trades are large steps | RESEARCH 11-23 |
| A82 | Market comparison is descriptive: differences are "market above / below our method", never errors on either side | Trade_Market write-ups | Treat the market as truth or as noise | Kyle 11-23 | ACTIVE 11-23 |
| A83 | Market values shown on our curve: 1:1 market values raised to one power fitted so the top-150 curve matches ours; package exceptions listed beside them | tm_06 | Package-fair scale (s 2.44); raw 1:1 (flatter) | Kyle 11-23: "keep the 1:1" with our site values; differences become pure player placement | SUPERSEDED 2026-11-24 for the site by A88 (rank differences) |
| A84 | Market moves: fair = market prices within 10% (1:1 prices for pivots, 2:1 package prices for uptier/downtier); listed when our dynasty value gains > 10% and >= 1,000 | value-research page (S#34) | Fair on our values (as /moves/); fair on the curve-matched scale; 2-for-3 calibration (power 2.09) | Kyle 11-23; matches the site's 10% too-close-to-call rule; 2:1 power from 1-for-2 holdout trades only | RESEARCH 11-23, LIVE when S#34 merges |
| A86 | Market moves Contending / Rebuild: market values split into now / future with our own per-player ratio (pseudo values); need side > 50% of the trade's need value and > 10% / >= 1,000 above the other side; give up more of the other kind; our dynasty values within 10%; ranked by pseudo need gain | value-research page (S#36) | Our redraft / future values directly (no market side); need share threshold on the whole package; our dynasty gain still required | Kyle 11-23 ("use the ratios from our own values to give them pseudo values"); keeps both sides "value equal" and judges the need on market terms | LIVE when S#36 merges |
| A85 | DD / DynastyProcess moves use rank-matched values (our value at the same overall rank); downtier and uptier: the two-piece side is led by a same-position player below the single player with > 50% of that side's market value (11-23, S#35), the other piece any position; pivots any position | value-research page (S#34) | Positional-rank matching; no moves for DD/DP | Kyle 11-23 | LIVE when S#34 merges |
| A79 | Assets with fewer than 25 trades pooled per position; reference asset 2027 mid 1st (redraft: most-traded player) | tm_02 | Separate tiny-sample values; another reference | Stable fit; values are rescaled to 100k per league anyway | RESEARCH 11-23 |
| A87 | Site accent teal #107F80 (handoff asked #148A8A) | shared/theme.css | #148A8A as given; navy-only buttons | #148A8A with white text is 4.2:1, under WCAG AA 4.5:1; #107F80 is 4.8:1 and reads the same | ACTIVE 11-24 |
| A88 | Market Check: every source rank-matched (each player gets our value at his market overall rank) and shown as overall + positional rank differences; 2-for-1 moves use rank-matched values for all sources | value-research page | Curve fit with package power for the trade market (A83); positional-rank matching | Kyle 11-24 approved rank differences for all sources | ACTIVE 11-24; A83 SUPERSEDED for display 11-24 |
| A89 | Calculator trade-type adjustment is a secondary "market-style read": adj = a + b g + c g^2 by type (n1 v n2), g = ln(best1/best2) clipped to the training range; 1-for-1 and trades with picks get none; pieces under 25% of the best asset phase out linearly from 25% to 5% | shared/trade-adjust.js | Make it the headline verdict; no adjustment; refit live | Kyle 11-24 "keep values additive and add the adjustment as tested"; F#43 found the gap term mostly encodes market-vs-our pricing, so it stays beside, not instead of, our verdict | ACTIVE 11-24; coefficients refit weekly from 11-29 (A109) |
| A90 | 2027 rookie picks valued through round 4 (4 x teams slots) | engine.js, dv_15, dv_13, dv_14, tm_07 | Rounds 1-3 | Kyle 11-24 | ACTIVE 11-24 |
| A91 | Credible PPG smoothed week to week: cppg_t = 0.7 x new_t + 0.3 x published_(t-1), from an unrounded per-scoring-variant state file; k1 unchanged | dv_10 (EWMA_A, K1_MULT), Trade_Values/cppg_state | k1 x1.25 (+ EWMA 0.7, passed by 0.0006); k1 x1.5 + EWMA 0.6 (failed holdout); textbook B-S k (jumpier); no smoothing | Faithful R rerun 2018-2025, chosen by Kyle 11-24: -47% big drops, ROS +0.014 PPG | ACTIVE from 12-01 |
| A92 | 100k scale = ANCHOR_C x mean of the top-10 raw values per sheet (dynasty 1.33, redraft 1.31; #1 alone if fewer than 10), so #1 averages ~100k but floats | dv_10 anchor_top, dv_11, dv_13, dv_15, rf_04, engine.js | #1 = 100,000 (A30); top-5 average; fixed raw divisor | Removes the 15% of big drops caused by the #1 rescale; constants = 2023-25 mean of #1 / top-10 for this setting; refresh each preseason | ACTIVE from 12-01; constant made league-specific 11-29 (A108) |
| A93 | Grade cut points stay at A+ 95 / A 90 / A- 85 / B+ 75 / B 65 / B- 55 / C+ 45 / C 35 / C- 25 / D 10 percentile (within position, drafted 2010-2023); A+ is a real step, A vs A- a lean, B+ = B, B to B- a cliff, C+/C/C- flat (11-25 part 2) | pd_06, pd_07 (unchanged) | Merge A and A- (two bands); one A band; A+ top 3%; A+ 92 / A 85 / A- 75; probability-based bands | 11-25 research: merged A band significantly worse, others tie or lose (LOCO Brier, class bootstrap) | SUPERSEDED 2026-11-25 by A94 (Kyle chose the five groups) |
| A94 | Five grades: A+ 95-100, A 85-95, B 65-85, C 25-65, D 0-25 percentile within position (drafted 2010-2023), same for pre-draft, post-draft, 2027 mock and mixed; each grade is its own band in validation tables | pd_06, pd_07, pd_09, pd_11, pd_10, rf_02, pd_15 (converter), site pages | Keep eleven grades (A93); merge only B+/B; probability-based bands; A+ / A / B / C / D / F with F kept | Kyle 11-25 picked the five groups that the research found (B+ = B, B to B- cliff, C flat, C-/D/F near zero); caveat: chosen in-sample | ACTIVE, LIVE 2026-11-25 |
| A95 | Everything Prospect Actuary makes (grades, scores, tier odds, values, rankings, charts, images, text, CSVs, research write-ups and results) is CC BY 4.0; credit line "Source: Prospect Actuary (kylemschyma.github.io/prospect-actuary)"; third-party data is not relicensed | LICENSE (both repos), site `/use/`, nav.js, JSON-LD | CC BY-NC 4.0 (commercial users ask first); CC BY-SA; CC0; all rights reserved with a permission form | Kyle 11-26: open source, AI welcome, wants credit. BY is the standard open license that requires credit and matches nflverse's own license; NC would block or muddy AI and media reuse | ACTIVE 11-26 |
| A96 | Code (site HTML/CSS/JS/Python, R and shell in Football) is MIT | LICENSE-CODE (both repos) | CC BY 4.0 for code too; Apache 2.0 | Creative Commons advises against CC for software; MIT also keeps the copyright notice (credit) | ACTIVE 11-26 |
| A97 | Rookie pick pocket strength = average value of the k-th best prospects by our model value in that class (site engine, 100k scale, today's replacement lines), compared with 2010-2026 classes valued the same way; 2027 uses mock-median capital, unmocked prospects pre-draft odds x P(declare) | Pick_Pocket_Research pp_01-03 | Real rookie ADP slots (no allowed source: KTC/MDDB terms); realized outcomes only (2024-27 incomplete); expected hit counts only | Matches how the site prices picks (pick k = k-th best prospect); same engine for every class so ranks are comparable | ACTIVE (research only, 11-25) |
| A98 | Trade-market pick prices put on our scale by rank: the market's Nth asset gets our Nth player's value in the same league | Pick_Pocket_Research pp_04 | Power fit of market log values to ours (Market Check page); raw log values | Simple and shape-free; the market only has one generic "mid" pick per round | ACTIVE (research only, 11-25) |
| A100 | Prospect comps: every input as a percentile within position vs past prospects; gap = weighted mean absolute percentile difference; college inputs weighted by mean \|SHAP\| (zero-weight inputs dropped), draft slot = 50% of the total; pool = drafted 2010-2023 at the position; match = 100 - gap | Prospect_Posts/pp_01 | Equal weights (stars count as much as production); college inputs only (undrafted comps for top picks); pool restricted to +/- one round; existing pd_04 "comps" column (raw-unit distance) | Kyle 11-29 asked for percentiles so inputs are judged fairly; importance weights match on what drives the grade; post-draft model is mostly draft slot | ACTIVE 11-29 (posts only) |
| A177 | Prospect posts for 2027 board prospects missing from pd_player_grades.csv: pre-draft grade + score from the mock file, percentile and college-only odds interpolated by score from the same position's graded rows | Prospect_Posts/pp_01 | Leave odds blank ("n/a"); re-run pd_07 for every board prospect; drop the player | Score -> pctile / odds is monotone (rank r >= .98), so the estimate is close; blank odds would make the card look broken | ACTIVE 12-19 (graphics) |
| A178 | Future value accuracy is judged by calibration (pred/actual by tier, age, horizon), normalized Gini, Spearman among producing players (actual or naive > 0) and top-K Spearman; full-board Spearman only alongside them | research/future_value_backtest | Full-board Spearman alone (hv_02 headline); RMSE; Kendall | ~80% of naive and actual values are exactly 0, so full-board Spearman rewards matching zeros (naive tie-broken by the model drops .63 -> .56) | ACTIVE 12-20 (research) |
| A179 | Dynasty future seasons stay on the live dv_11 path (credible PPG -> aging lm, multi-state chain, stop-loss), not a rookie-style ordinal tier model | dv_11 | polr tier odds per future season x tier average value (fv_02); 50/50 blend | Challenger ties overall, edges the top 100 but is worse calibrated at depth and years 4-5; a blend gains .005 | ACTIVE 12-20 |
| A180 | Dynasty future seasons 1-2 priced with the hybrid (live chain games replaced by a games-share model, PPG by a direct regression adding games share, prior-season PPG / games, opportunity share, pick x early career); seasons 3-5 stay on live dv_11 | research/future_value_backtest fv_03 | Live (A179); rookie-style challenger; hybrid all 5 years; hybrid + games all 5 years; live/challenger blend | Only variant better than live on both top 100 and producing players with CIs above 0, 5 of 5 seasons; calibrated (1.00); live is better in years 4-5 | PROPOSED 12-20 (Kyle to decide). 12-25 cross-validation (fv_04): k=4 scores highest but is not separable from k=2. SUPERSEDED 12-25 by A181 |
| A181 | Hybrid without PPG two seasons ago, used for future seasons 1-3; seasons 4-5 live | research/future_value_backtest fv_05 | A180 (all inputs, 1-2); any of 128 input sets; k=0..5 (strict CV: 4 on top 100, 3 on producing) | Inputs chosen in every CV fold; k=3 ranks within .001 of k=4 and is better calibrated (judgement call) | APPROVED 12-25 (Kyle), NOT BUILT: necessary to-do in section 9 |
| A112 | Prospect master file = every graded prospect, all classes 2010-2027 (pre-draft board + 2027 mock-only), same field groups as A102 plus post-draft rows, today's dynasty/redraft value for past classes, real-pick comps excluding the player; Football repo only, CSV + matching JSON | Prospect_Posts/pp_02, pd_03 (all classes) | 2027 only (A102); every pool prospect incl. ~9,500 undrafted (no grades, 10x size); site downloads | Kyle 11-29 "All prospects", "Only on football repo ... CSV with JSON" | ACTIVE 11-29 |
| A111 | 2027 mock + mixed grades are re-run every Tuesday while the pre-draft grades move (pd_09 x3, pd_11, pd_12 after pd_03, before dv_13), on the PC's current mock range files | Weekly_Refresh/refresh.sh step 4a | Keep mock grades frozen between manual pd_09 runs (old behaviour); read pre grades live in pd_11/dv_13 without re-running pd_09 | Frozen copies let the mixed faller bump use stale pre-draft grades (11-29: Parker, Matthews boosted though now B; Reed Harris now A but not boosted). Re-running the whole chain keeps grade, bump, range and pick values consistent | ACTIVE from Tue 12-01 (Kyle 11-29 card: "Yes, starting this Tuesday") |
| A102 | 2027 master file = one row per prospect on the pre-draft board or in Kyle's mock; every field from the pre-draft, post-draft/mock/mixed, post-draft inputs and college pool files plus per-input value, percentile, oriented percentile and SHAP, heatmap percentiles, drivers and comps; values in the site default league from the site engine | Prospect_Posts/pp_02, pp_values.js | Top 48 only; pre-draft board only (misses 42 mocked players); reference-league values from dv_rookie_board_values (differ from the site) | Kyle 11-29 "every little information", "use the default values"; site engine = the numbers readers see | SUPERSEDED 2026-11-29 by A112 (numbered A103 until 11-29) |
| A103 | Player archetypes v1: one primary label per qualifying season by priority rules with round-number thresholds near 2016-2025 percentiles (QB: rush yds/g >= 30 dual-threat, 20-30 hybrid; gunslinger aDOT >= 8.5 and INT >= 2.5% or tight-window >= 18%; game manager aDOT < 7.5 and EPA/db < 0.05. RB: workhorse snaps >= 60% and 16+ touches/g; receiving 3.5+ tgt/g and target mix >= 28%; power GL share >= 45%; explosive 15+ yd runs >= 6%; committee RB opp share < 50%. WR: X tgt share >= 20%, air share >= 25%, aDOT >= 9; deep aDOT >= 14 and deep rate >= 25%; YAC aDOT < 8, YAC >= 5, behind-line >= 20% or 0.5 carries/g; big RZ 6'3"/215 and RZ mix >= 15%; slot aDOT < 10. TE: hybrid snaps >= 75% and tgt/snap >= 0.10; receiving tgt/snap >= 0.10; RZ mix >= 25% and TD/tgt >= 8%; inline tgt/snap < 0.08 and run tilt >= 5 pts) | Archetype_Research/ar_03_rules.py | k-means / Gaussian-mixture clusters as the labels; percentile-only cuts; multi-label tags | Rules are explainable (Kyle's goal) and recover cleanly; clusters are weak (silhouette <= 0.26) and harder to explain (depth-3 tree recovers 61-73%) | RESEARCH 11-28 (definitions awaiting Kyle) |
| A104 | Recommended form: two layers per season, role (how much) x style (how); QB = rushing layer x passing style | ar_03_rules.py two_layer(), ar_06 | Single label (A103); continuous scores only | Style layer more stable for RB/WR/TE (kappa .39-.44); stops alphas with short aDOT reading as "slot" | APPROVED 11-28 (Kyle; explosive RB and red-zone TE dropped from style) |
| A105 | Archetypes are description tags only, not inputs to player values | Archetype_Research/DOUBLE_COUNT.md | Add role/style dummies or usage inputs to the credible-PPG prior | 11-28 holdout: no RMSE gain at any position, style slightly worse for RB/TE; labels restate production (Kyle's hypothesis) | ACTIVE 11-28 |
| A101 | "Top 12 prospects" for posts = site /rookie-rankings/ order (Value, site default league, mixed model) | Prospect_Posts/pp_01 | Within-position ranks; pre-draft score only | Matches what readers see on the site; Value already crosses positions | ACTIVE 11-29 |
| A71 | Market history, if used, = Dynasty Daddy's own `daddy_*` fields from DD's history endpoints, only after DD permission; never the unprefixed/KTC fields | research/dd_history | Use documented current API only and build our own weekly archive of it; use FantasyCalc history | DD history is the only dated market source found that we may use; own archive starts from zero | ACTIVE |
| A157 | APPROVED by Kyle 12-05: a WR breakout (decline) in season t+1 = actual PPG at least 1 SD above (below) expected PPG, with 8+ games, both halves of his games at least 0.5 SD past expectation, and a real move of 2+ PPG on his own last season (credible PPG if under 4 games); a second straight tag is kept and flagged as a repeat; strict check = still 0.5 SD past the old expectation in t+2 | WR_Breakout_Research/wb_02_labels.py | Raw 1 SD (hot stretches, injuries); 8 games only; halves at 0 / 0.25 / 0.75 SD; two-season rule as main (half the sample); WR48 relevance floor (56 declines); first-time only (removed real second steps like Sanders 2014, JSN 2025); minimum jump or over-prior-best (retainer) | Kyle's beat-expectation choice + required stick rule; keeps 179 / 179 cases, steady by year; removes hot stretches, held-level and aged-slower cases and one-spot tier moves | ACTIVE (research label; Kyle approved 12-05) |
| A158 | Breakout baseline: expected PPG = live credible PPG (WR k2 8.99, draft prior) + age with a kink at 27, games-weighted, fitted leave-one-season-out; plus each outcome year's average miss (league environment); SD level-scaled 2.63 + 0.081 x expected | WR_Breakout_Research/wb_02_labels.py | Raw season-to-season change; one flat SD; no year adjustment (recent low-scoring years had half the breakouts); rolling-only fit | Matches the live values' credibility, calibrated by decile, year counts steady, bigger players swing more (as in A151) | PROPOSED |
| A159 | WR breakout models are judged on pooled out-of-sample predictions from a season-by-season backtest (train on earlier seasons with known outcomes only); a model "clearly beats" the credible PPG + age baseline only if the bootstrap (by player) AUC gain range is above zero AND the Brier change range is below zero; availability is checked by re-scoring within WRs who played 8+ games | WR_Breakout_Research/wb_05_models.py, wb_07_conditional.py | LOCO; random splits (leak future seasons); AUC alone; lift alone | Matches the prospect-model rules (strict rolling, A127 style); the within-8-games check exposed that the breakout edge is mostly availability | ACTIVE (research) |
| A160 | WR breakout chance is split into P(plays 8+ games next season) x P(breakout given 8+ games); only the second part counts as "breakout signal" | WR_Breakout_Research/wb_08_step3.py | One model for everything (hides that most of the edge is availability); drop the 8-game rule (breaks A157) | Step 2 showed the 8-game stick rule lets health drive the breakout models; the split shows availability alone matches the best model | ACTIVE (research) |
| A161 | WR breakout chances may use information known by week 1 of the target season (week-1 depth chart, cap %, arrivals, team's draft picks); best form = M1 (8+ games x breakout, both with week-1 inputs) for chances, the role gate (8+ x bigger role x breakout given role) for top-10 ordering; lists are only final after the draft and week-1 depth charts | WR_Breakout_Research/wb_09_improve.py | Season-end signals only (A160 models; lower AUC); role gate alone (best top 10s, Brier tie); one combined model (untested) | M1 clearly beats current under A159 and is the first signal to beat age + credible PPG among 8+ game WRs; role gate is steadier in top 10s | PROPOSED (research) |
| A162 | WR breakout chances may be fitted on WR + RB + TE seasons together (same tag rule per position, own k2 / age kink), with position flags and position x input terms shrunk by the elastic net (partial pooling); scored on WRs; pre-draft pedigree NOT added (ties) | WR_Breakout_Research/wb_10_ideas.py | WR only (A161 M1); full Bayesian hierarchical fit (not run); pedigree as input (tie, +.004) | Best AUC of any breakout model (.752), helps RBs too; Brier gain range just touches zero so not yet "clearly beats" | APPROVED by Kyle 12-06 ("Let's do that"; research method for breakout odds, nothing on the site) |
| A163 | For dynasty-facing breakout lists, rank by stakes = P(breakout) x E[PPG over the WR36 line gained | breakout] (next season), using the role-gate chance; plain chance stays the probability shown | WR_Breakout_Research/wb_10_ideas.py | Rank by chance (more total hits, many returners / depth WRs); career-gain stakes (untested, R105); value-over-replacement on the 100k scale | Role gate by stakes gains the most PPG over replacement (77 vs 45) and every hit is starter-level; rank-weighted (10..1) top-10 hit rate 14.2% vs 7.4% base, all starter-level | SUPERSEDED 12-06 by A164 for buy lists (Kyle: cheap darts, not starters); kept as a description of fantasy upside only |
| A164 | When breakout lists are judged in our dynasty value (point-in-time Value History), use expected dynasty value change (P x E[dv | breakout] + (1-P) x E[dv | no breakout]) to rank buy targets; PPG stakes (A163) is NOT a buy list in value terms | WR_Breakout_Research/wb_11_value.py | PPG stakes (-13% of value spent); value stakes (+5%, swings); value ROI (+22%, mostly near-zero players); market (Dynasty Daddy) prices (untested) | Only ranking that gains value in 6 of 8 seasons (+65% of value spent), though on cheap players | APPROVED by Kyle 12-06 ("use breakout odds to pick cheap darts, not to buy starters"); research method, nothing on the site; supersedes A163 for buy lists |
| A169 | Prospect boards can show several draft classes at once; combined rows are sorted in the board's current order with grades, percentiles and Class rank unchanged from each class (no cross-class recompute), Rank keeps its all-class number, 2027 alone stays the default | site shared/years.js, pre-draft/, post-draft/ | Recompute percentiles within the selection; renumber Rank 1..N; separate tables per class | Grades already sit on one fixed 2010+ scale, so recomputing would change a player's grade by which years are ticked; Kyle asked to see years combined, not re-graded | ACTIVE 12-09 (S#63) |
| A170 | League what-if comparisons (scoring / lineup changes) are read as value shares, ranks and replacement PPG from the live engine, not raw value sums | Trade_Values/research/te_scoring_test | Raw 100k values; re-anchor to the current league; points-only comparison | The R34 anchor rescales each league so its #1 is near 100k, so raw sums move with the anchor; shares and ranks are scale-free | ACTIVE 12-09 (research) |

---

## 7. Data sources, terms of use and privacy

| Source | Use | Terms / limits |
|---|---|---|
| nflverse via nflreadr (draft picks, combine, players, weekly stats, snaps, injuries, rosters, depth charts, pbp) | Everything NFL | CC BY 4.0; credit on site. Stat corrections can change history |
| CollegeFootballData.com via cfbfastR | College stats, team stats, recruiting, usage/PPA | API key private (`.Renviron`); credit on site. FCS only vs FBS before 2022 |
| Pro Football Reference | Credited on site | - |
| Dynasty Daddy public API | Market Check snapshot | Allowed (Kyle confirmed); cache, low request rate; blocked from cloud (fetch via Kyle's PC) |
| Dynasty Daddy history endpoints (`/player/{id}?isAllTime=true`, `/player/all/prev/{days}`) | Research sample only (11-22) | Undocumented; no ToS page; ask DD before bulk use; rows also carry KTC fields, which stay unused |
| DynastyProcess open data | Market Check, Sleeper id map | Open data on GitHub |
| Dynasty Daddy Trade Database (`/api/v1/trade/search`) | Trade Market research (11-23) | DD's owner gave Kyle permission 11-22; one paced pull from the PC; raw trades contain league ids and stay private, only aggregates in the repo |
| Sleeper public API | League import in the visitor's browser | Read-only; blocked from the cloud container. API docs: non-commercial use; Terms of Use ban crawling other leagues without written approval (checked 11-22) |
| ESPN `kona_player_info` | Research only (rostered %) | Works from Kyle's PC only; current week only |
| KeepTradeCut | NOT USED | Terms ban scraping and reuse |
| Sharp Football / Sharp Football Stats (sharpfootballanalysis.com) | NOT USED (checked 12-05) | NFL team-level visualized data, no college player stats or routes, no export; ToS personal non-commercial, no derivative works or display, no automated access, manual copying needs written consent |
| PFF (Premium Stats, college routes / YPRR) | NOT USED (checked 12-02) | Personal non-commercial use; bans scraping and manual transcription; narrow local-model carve-out (1.6); NCAA from 2014 |
| Fantasy Points Data Suite (fantasypoints.com) | NOT USED (checked 12-04) | NFL only (no college routes); personal non-commercial use, one download copy, scraping banned, attribution required; no AI / ML clause |
| Sumer Sports (sumersports.com) | NOT USED (checked 12-04) | Platform ToS (eff. 2026-04-24) bans ML / AI training on its content, scraping and copying; college data = PFF-credited 2025-26 draft guides; NCAA database is a team product |
| Prospect Actuary's own outputs (both repos) | Everything we publish | CC BY 4.0 (code MIT) since 11-26 (A95, A96); Dynasty Daddy values (`dd.js`, `tm.js`) and DynastyProcess (`dp.js`) excluded, see `value-research/data/NOTICE.md` |
| NFL Mock Draft Database | Only Kyle's own simulator mocks | Their mocks: ToS bans ML use; R2-7 paywalled; never bypass |
| StickToTheModel mock | Private project file only | Personal non-commercial use; never in public repos or the site |
| Renner 2027 mock (analyst) | 30 fantasy picks graded and credited 11-12 to 11-15; private copy in project files | Not committed to public repos |

**Privacy.** Both repos are public. Never commit: the cfbd key, Kyle's email, private mocks (StickToTheModel, Renner),
Kyle's personal league ids and trade history. Those stay in project memory or project files. League *settings* are
fine (already in Rookie_Pick_Strategy/README.md).

---

## 8. Known issues, documentation drift and open questions

1. `Mock_Drafts/README.md` still says "Average pick" and "not live yet"; live uses the MEDIAN pick and has been live since
   2026-11-19 (pd_12). Fix wording.
2. MODELS_TECHNICAL_REFERENCE.md has no trade-values section (Fable suggestion, not built).
3. Root README.md does not list the research folders or the pick-strategy study (partly fixed by linking this file).
4. Sorsby is ungraded (board lists him in the 2026 class).
5. Dante Moore's 2027 QB row shows only 132 primary-season attempts (likely partial or mismatched data).
6. Players missing from trade values though the market ranks them: Jayden Higgins, Travis Hunter, Brandon Aiyuk, Carson Beck.
7. Backup QBs still rate above market (lightly rostered QBs sell ~0.68x our value); old QB survival too high (Stafford
   example in FABLE_REVIEW finding 8).
8. Current-season small samples get large credibility weight (Stroud QB3 vs market QB11-13); IR players drop sharply.
9. Mock range quirk: worst case can beat the median (landing team or mixed boost at one pick only), e.g. CJ Carr, Luke
   Reynolds, KJ Duff, Mensah.
10. Template trap: `refresh.sh` rebuilds the Trade Values page from the PC's `tv_page_template.html` and copies it back
    to the repo. Any template edit must be copied to the PC before Tuesday (it broke the footer once, 2026-11-17).
11. Wednesday rookie X posts barely change week to week because mock grades are not rerun weekly.
12. Open research PRs never merged: F#19 (team matchup), F#25 (prospect prior). Their findings are recorded here; code
    lives only on the branches. (F#33 now carries the Proj. PPG build as well as the interaction/points research.)
16. Proj. PPG needs pd_13, pd_14, pd_10, rf_02 and refresh.sh on the PC; otherwise the column is blank after a refresh.
    The pre-draft PPG model is weak for QBs (Spearman .25) and the mixed QB faller bump (+3.9 PPG) rests on 11 players.
13. Sleeper settings the site cannot model (e.g. Lampoons' TE +0.25 and yardage bonuses).
14. The refresh only runs if the PC is on (Task Scheduler runs it at the next start-up otherwise).
15. Market Check is a single snapshot; dd.js keeps no history (each refresh overwrites it). DD history would fix this (R21).
17. Trade Market run 11-23: already-drafted 2026 picks (`2026.1.1.pi`) were labelled OTH and the final long-run fit hit its
    iteration cap (the credibility fit converged). Both fixed in tm_02 for the next run; outputs not yet rerun.
18. Trade Market values are additive but the market is not. 11-23 (tm_04): part of tm_02's premium was a fit artifact
    (shrinkage + compression), but a real premium remains (+48% 1-for-2 at straight-up prices), so any single additive
    market scale misprices either straight-up or package trades. Compare levels with both views side by side.
19. tm_04's long-run fit stops at its 800-iteration cap (the credibility fit converges); redraft run paused 11-23.
20. 11-24: Dynasty Daddy 2027 pick prices are blank on Market Check until dv_14 runs on the PC (the cloud cannot reach
    the DD API). Trade market gives one generic (mid) price per round, so early/late picks compare to a round average.
21. CLOSED 11-29 (R30, tm_08 weekly refit). 11-24: the calculator's trade-type coefficients are a frozen 11-24 fit; they are not refit weekly yet (tm_weekly does
    not write them). Round-4 picks sit near the replacement line, so small values in deep leagues.
22. 11-24: robots.txt cannot live under a GitHub project subpath; submit `sitemap.xml` in Search Console instead.
23. CLOSED 11-29 (R32, history rebuilt on the live method). 11-24: Value History stays on the old method (no smoothing, #1 = 100k), so history and live values are on slightly
    different scales from 12-01; the 12-01 movers list shows everyone up ~9-11% once.
24. 11-24: if `Football2_Dynasty\cppg_state\` is missing on the PC, the refresh publishes unsmoothed values and smoothing
    starts a week later; a same-week rerun replaces that week's state rows (by design).
25. CLOSED 11-29 (R34, league-specific anchor). 11-24: ANCHOR_C was fitted in the reference league only. Across 256 site leagues the week-11 rescale runs 0.95x
    (14-team SF TE premium) to 1.40x (8-team, half PPR, FD bonus), so the #1 shows ~95k to ~140k depending on league.
    Ranks and trade verdicts are unaffected (one factor per sheet). Fix if wanted: R34.
26. 11-25: A vs A- grades are not significantly different in outcomes (adjusted p=.08; pre-draft reversed, noise).
    The site and guide present them as ordered steps; treat A vs A- as a tiebreaker. Wording change only if Kyle asks (R35).
    Part 2: B+ and B have the same hit rates, and C+/C/C- are flat; the grade letters imply more steps than outcomes show.
    CLOSED 11-25: five-grade scale built (A94).
27. 11-25: Track Record keeps its frozen 2024-2026 boards on the old 11-grade letters and bands (A / B / C / D-F). Its A
    band equals today's A+ and A; its B and C bands do not match the new B and C. Re-band at the next scoring run if Kyle
    wants (R36).
28. 11-25: Class grades (pd_04, guide 'Class grades') still use their own scale (A = top 10%, A-, B, C, C-, D, F); they
    were not part of the change.
32. 11-25: 2027 prospects that no mock drafts are priced on pre-draft odds x P(declare) with no draft capital (dv_13). In
    the pocket research they lift Rounds 3-4 noticeably (R3 1.49x vs 1.29x without them); the site's 2027 Round 3-4 pick
    values may be a little high for the same reason. Fix idea in R40.
33. 11-25: 2027 prospect ages default to 22.0 for most players (no birthdates yet), so 2027 pick values ignore age
    differences that history includes.
29. 11-26: `/rookie-rankings/` and `/rookie-rankings-3-4/` are images rebuilt by a Wednesday scheduled cloud run (S#42),
    not by the PC refresh; if that run fails they show the previous week (live board: post-draft/#mock-2027).
30. 11-26: `robots.txt` and `llms.txt` sit at /prospect-actuary/, not at the host root (kylemschyma.github.io), so
    crawlers do not read them automatically; they are linked from `/use/` and README. Fix: R37.
31. 11-26: Visible credit lines are added by `shared/nav.js` (JavaScript). Scrapers that do not run JS still get the
    static JSON-LD license block and footer text. The CSV files have no credit row (by design; `CREDIT.md` sits beside them).
44. 11-29 (was 35; FIXED 11-29, PC copy replaced and checked byte for byte): The PC's `Football2_PreDraft/pd_03_interpret.R` had to be replaced with the repo copy (scores all classes) before
    the Tuesday refresh; until then pre-2024 TE SHAP in the master file stays blank and QB/RB/WR are rebuilt from the
    linear models (exact). The SHAP files grow to ~11k prospects x ~22 inputs.
34. 11-29: `pd_<POS>_shap_prospects.csv` was not rewritten by the weekly refresh, so post-image SHAP bars lagged the
    current 2027 grades. FIXED in repo refresh.sh 11-29 (pd_03 step); live once the PC `Weekly_Refresh/refresh.sh` is
    replaced with the repo copy. Separate: CJ Carr's pre-grade is B on the refreshed board but A in the mock file
    (pd_09 is not rerun weekly), so the scorecard uses the board grade. See issue 45.
45. 11-29: The 2027 mock file kept the pre-draft grades of the last manual pd_09 run (11-25); 8 prospects disagreed with
    the refreshed board (CJ Carr A vs B, KJ Duff A vs B, Wayshawn Parker A vs B, Mike Matthews A vs B, Reed Harris B vs A,
    Chris Marshall, Wayne Knight, Antwan Raymond). Two got a stale mixed faller bump (Parker p_top .067 -> .186, Matthews
    .037 -> .109) and Harris missed one. FIXED 11-29: refresh.sh step 4a re-runs pd_09 x3, pd_11, pd_12 weekly (A111);
    PC copy replaced and checked. First live run Tue 12-01; pick values for these players will move. Not testable in the
    cloud (ordinalNet cannot install), so the 12-01 log (05f-05h) is the first real test; failure restores last week's files.
46. 11-29: pd_09 reads each 2027 prospect's college profile from `pd_<POS>_board.csv`, which pd_02 writes and the weekly
    refresh does not rerun (PC files dated 11-13). The post-draft college inputs for 2027 therefore lag the in-season stats
    even after A109. Open: rerun pd_02 board export weekly, or read the profile from pd_pool.rds. Only if Kyle asks.
35. 11-28: Archetype labels use stand-ins because slot alignment, routes run and blocking grades are not public:
    "slot" = short aDOT, targets per snap stands in for targets per route, hybrid TE = every-down TE with targets. 2026
    has no pbp_participation file yet, so TE run tilt is missing for 2026 (stricter fallback used).
36. 11-28: Archetype thresholds were set and tested on the same 2016-2025 seasons; freeze them before any step-2 test.
37. Top values are volatile week to week: top-24 dynasty values drop 10%+ in 25.6% of weeks (2018-2026; 33% in 2026),
    mostly from one game moving credible PPG, amplified ~2.7x by value over replacement; 15% of big drops are only the
    #1 player rising (100k rescale). See the 11-24 log entry and A91/A92 (steadier values shipped 11-24).
38. Elite players' next-season projections are over-separated in hindsight (top-12 calibration slope 0.52), so dynasty
    gaps between stars (Gibbs 2x Bijan) look larger than realized gaps; no out-of-sample fix found yet (11-24).
39. Our dynasty values differ from market straight-up prices by ~2x in a typical accepted 1-for-1 (median |ln ratio|
    0.68, 11-24), larger than the market's package premium; multi-player trades line up with our values better than
    1-for-1s do. See the 11-24 logged-values entry.
40. 11-29: the anchor has no scoring terms (half PPR, TE premium, pass TD, first-down bonus): a 65-week refit found
    effects that flip by season and do not help out of sample. If a scoring setting proves to shift the #1 consistently,
    the archived weekly presets (refresh step 2, presets_archive/) allow a refit (R56).
41. 11-29: history snapshots now carry per-player league pieces: 17 MB for 186 snapshots (was 7.3 MB), ~90 KB more per week.
42. 11-29: the weekly trade-type refit maps trades to our values by name + position (Sleeper ids -> names); unmatched
    players drop the trade (~15% of compatible trades usable). Same rule as the research.
43. ~~11-29: the stale C:\Users\kylem\Documents\R Studio copies still exist; tm_02/tm_04 default TM_ROOT and refresh.sh's
    .Renviron path (CFBD key) still point at C:. Live runs set TM_ROOT; repoint the .Renviron path before deleting C:.~~
    Fixed 11-29 (PC folder move log entry): tm_0x default to TM_ROOT or the working folder, the key is read from
    `E:\Claude\.Renviron`, and E: holds everything the runs need. The C: copy can be deleted (section 9, R0).
47. 11-29: work saved to the old C: folder after the move (mock/mixed step 4a in refresh.sh, the license block in
    tv_page_template.html, pd_03_interpret.R for all classes, research/history_rebuild) was copied or merged into E:.
    Threads must work in `E:\Claude` only.
48. 11-30: the workbench tray stores trade items by "Name|POS"; a player renamed or dropped from tv.js stays in a
    saved tray at value 0 until removed. The calculator has the same rule for shared links.
49. 11-30: the profile's weekly change pill uses the reference league's snapshots (no flex, full PPR), not the visitor's
    league, and a player outside data/movers.csv makes the page fetch data/history (~2 MB) when idle. A small per-player
    weekly-change file from the refresh would fix both (fold into R62).
50. 11-30 (M7): the engine's games-played draw is pessimistic for proven starters (stars get 30-40% chance of a Bench
    season next year, ~15-20% happens). Values use expected games, not tiers, so values are not shown to be wrong, but
    any tier odds must use the recalibrated blend (A117). Worth checking the games projection's effect on values later.
51. 11-30: mid-season, the last-finish half uses the rank by points so far, so a good player who missed games is placed in a
    low band (Jeremiyah Love, IR, 6 games, RB48 so far: 84% Bench next season while the draft model gives 99% Elite in
    years 1-3). The research tested end-of-season ranks, which have the same effect, so this is the tested method, but a
    per-game band for partial seasons could be tested (research first). Also: the games scale assumes the busiest player
    has played every team game.
52. 11-30: the homepage snapshot is in the reference league, so a visitor with a saved league sees the 2027-prospect
    values change (e.g. 49.1K -> 57.1K) when the live script finishes; the footer says so. Value movers and Breakout Watch
    are reference-league / fixed lists anyway.
53. 11-30: the M6 baseline strip quotes the WR post-draft vs draft-slot Brier from MODELS_TECHNICAL_REFERENCE (rolling
    test) as static text; if the rookie models are refit, update guide/index.html by hand. The search "risers" filter
    uses this week's movers file only (top movers, so often few risers).

54. 11-30: two draft-slot comparisons disagree. Phase 3 rolling test (MODELS_TECHNICAL_REFERENCE 2.6, guide baseline
    strip): slot as good or better at WR/RB/TE. Live-model ladder test, LOCO 2010-23 (`exp_top_n_vs_slot`): post and mixed
    a little better on any tier, more so on the top 12-48 per class; slot slightly better on the elite step. Different
    models, targets and splits; the guide card describes only the first (R65). 11-30 strict rolling rerun (tn_03): the
    guide's source was the older penalized post model, significantly worse than slot; the live form ties slot and ranks
    the top 12 better. Guide card still describes the old model until R65.

55. 11-30: the prospect boards show odds and grades, never a yes/no "hit" call, so precision / sensitivity depend on a
    chosen cut-off (A125). The most-likely-tier call never picks the middle tiers (Starter/Flex), so a 4-tier "predicted
    tier" label would mislead; use odds. Classification metrics are on 615 drafted players, 8 classes (F1 CI about +/-0.05).
57. 12-01: nflverse 2026 weekly data has blank rows (week 11, no player id) that made pd_09's incumbent points NA for 9
    teams; fixed in pd_09 land_est (drop rows with no player id/position). Other scripts that take max over position
    subsets of the 2026 weekly file may have the same exposure; not audited.
58. 12-01: Custom Mock official vs custom Value differ even at a mocked player's median pick when some mocks leave him
    undrafted (official blends the undrafted share, A27; a custom pick is certain). Explained on the page.
59. 12-01: the site's `post-draft/data/pd_post_2027_mock_grades.csv` (read by profiles, search and Custom Mock through
    data.js) was not copied by the refresh, so after step 4a (weekly mock re-grade) it stayed at the 11-25 manual run while
    the post-draft page's embedded data moved. Fixed in refresh.sh (copy after pd_10; F#70) and refreshed in S#55.
60. 12-02: stat hexagon percentiles use mid-ranks for ties, so pick 1 shows as the 97th (QB) not the 100th, because several
    training QBs also went first; and the 2027 mock cards have placeholder combine drills (hollow points) until the
    combine. The WR athleticism axis points outward for faster forty, but the model gives athletic PC1 a small negative
    weight given the pick, so a high point there can carry a down arrow.
    The top-48 batch ranks positions together by within-position percentile, so a deep TE or QB class can place more
    players in a class's top 48 than their fantasy Value would (2026: 11 TEs). The site's rookie rankings use Value.
56. 11-30: cfbd usage/PPA start with the 2013 season, so new-input rolling folds for 2016-17 train with no target-share data
    (imputed + flag), and classes 2010-13 never have it; target counts are estimated (usage share x team pass attempts).
    Yards per route run is not available from a permitted source.
64. 12-04: the top tenth of post-draft / mixed Elite odds runs ~5-12 points high (mixed LOCO said 53%, 41% happened;
    rolling 50% vs 44%), the veteran blend is slightly timid (slope 1.11-1.20) and veteran TE Elite odds run high (5.4% vs
    3.9%, 25 events). Small in score terms and no recalibration map fixed it out of sample (`Calibration_Research/`, A139);
    recheck with R85. Strict rolling rookie odds also run ~10-20% low overall (era drift; the live refit on all classes is
    centered).
63. 12-04: tier odds explainers are built in the browser from PAHorizon.TIERS; if the model tier cut-offs ever change
   (e.g. TE moved to 6/12/18 on 11-12), update TIERS in shared/horizon.js too, or the legend will show the old bands.
77. 12-09 (site multi-year picker, S#63): on a combined prospect board Rank is still the all-class number, and 2027
    rows (pre-draft projected / mock) mix with drafted classes whose Value is draft-time value in today's league; the
    count line says so. Shared code lives in site `shared/years.js`; any new prospect board with a Class select should
    call `PAYears.init` and filter with `PAYears.ok`.
76. 12-06 (Sophomore_Preview): players with no linked recruiting record get HS year = first cfbd season - 1, so their
    sophomore snapshot has one season (Elliott, Michael Thomas, Cook, Achane look "invisible"; unrecruited 2028 players
    such as Marcus Stokes, Braden Atkinson, Kari Ashley may be older than assumed). 2026 stats pro-rated from the 11-10
    pull. TE sophomore grades have no skill. `so_01` coverage table and a `so_02` bracket fixed on the PC run (PC_RUN_NOTES.md).
75. 12-05 (WR_Breakout_Research, step 1): no routes / YPRR / alignment source (air yards share stands in); play-caller =
    head coach only (no OC data in nflverse); departures from week-1 rosters (camp cuts = gone, season-long IR = staying);
    QB change = last season's most-started QB vs week-1 starter (a late-season injury can look like a change); the
    leave-one-season-out baseline uses later seasons to define labels only, so step 2 must keep predictors strictly
    season-by-season; 2026 outcomes provisional (weeks 1-13).
    Step 2 (12-05): the 8-game stick rule lets availability (games / targets in season t) drive most of the breakout
    models' edge; hierarchical Bayes is statsmodels variational Bayes, not Stan; WOPR dropped from model inputs (exact
    linear combination of target and air share).
    Step 3 (12-05): the availability model is a logistic stand-in for the multi-state chain; 2027 lists use 2026 weeks
    1-13 pro-rated, with offseason moves unknown (re-run after the 2027 draft); forest SHAP is in-sample.
    Step 4 (12-06): nflverse contract cap % can include deals signed after week 1; 29% of WR seasons are not on a week-1
    depth chart (filled as rank 5); 2025+ depth charts are dated snapshots (last on or before Sept 4); bigger-role rule
    (15% share, +3 points) is ours and untested; small run-to-run elastic-net wobble (M0 AUC .634-.637).
    Step 5 (12-06): RB / TE age kinks (26 / 28) set, not fitted; RB incoming share counts targets only; pre-draft
    pedigree for 2010-15 classes is leave-one-class-out (sees later classes); stakes uses next-season PPG over the WR36
    line only.
    Step 6 (12-06): value outcome uses our own point-in-time dynasty values (not market); whole board drifts down
    (-20% a year, aging + re-anchored scale), so compare lists with the all-WR reference.
74. 12-05 (Scoring_Format_Research): refit vs keep uses the per-rung elastic-net stand-in (ordinalNet / xgboost not
    installable in the cloud container), not the live WR 5-input GLM, TE ensemble or post-draft ordinalNet ladder; the
    2027 board check is the stand-in too. Outcomes come from nflverse `stats_player` (the old `player_stats` release
    stops at 2024); the full-PPR rebuild matched live tiers for every player.

73. 12-05 (missing prospects): (a) the pre-draft model never sees D2 / NAIA / JUCO seasons, so a lower-division transfer
    like Dehnicke is graded on his FBS season only and not flagged as a transfer; his breakout year is invisible; (b) the
    hs_est one-year guess can still drop other unrecruited lower-division transfers: only names in
    `pd_hs_year_overrides.csv` are fixed; (c) adding a watchlist or override player can push the last top-K player off
    the board (Brahmer, TE #16, 12-05).
72. 12-05 (multi-state LIVE; FIX APPROVED 12-05, history rebuilt on the chain, swapped by the Tue 12-08 refresh): Value History snapshots before 12-05 use the old logistic S(t) x availability; from the
    Tue 12-08 refresh they use the chain, so history has a method break. Fix = rebuild history on the chain (METHOD bump,
    as R32 did) if Kyle wants it. veteran tier odds (vt.js) read the dynasty snapshot and are unaffected in method.
71. 12-04 (kalman_credibility): (a) the panel needs the pre-R32 history (`git show d57dbb3:...values_YYYY.csv`); the
    live history now stores EWMA-smoothed credible PPG, so history PPG no longer backs out exactly (sd 0.30); (b) dynasty
    effects use the F#43 linear surrogate; (c) 2026 data stops at week 10 in the pre-R32 files.
70. 12-04 (Causal_Landing_Spot): (a) vacated share is built from season rosters, not draft-day rosters (A148), so camp
    cuts caused by the rookie count as vacated; (b) the propensity and DiD estimates assume no unmeasured confounding
    beyond college percentile, pick, age, year and team offense; scouts' private grades are unmeasured; (c) the DiD
    parallel-trends check FAILS overall and for RBs, so its estimate is not causal; (d) snaps start 2013 and the 2012 nflverse
    snap file is empty.
69. 12-04 (MultiState_Research): the chain's start state at the week-9 snapshot is a stand-in (under half the team's
    games so far = Part; else Starter/Bench by credible PPG vs the line) for a model fit on full-season states; later
    seasons follow the live mean PPG path (mean-field) rather than simulated paths. Live S(t) under-predicts still playing
    by 4-7 points at 1-5 seasons (it never lets a player return); harmless for values because availability compensates,
    but any page showing "chance still playing" from S(t) is too low.
68. 12-04 (GAM_Research): mgcv crashes with a memory error on post-draft rolling 2016 QB (47 training QBs, ~40 inputs),
    every run; those 15 QBs are left out of that comparison for every model. A 180-second limit per fit was added: 6 of
    696 post-draft per-position fits hit it and fell back to the base rate (`out/ga_post_fitlog.csv`); pooled GAM folds
    that hit it were refit with 40-50 minute limits. Research only; no live impact.
67. 12-04 (likely range): the site's range table (shared/ppg-range.js) is static, built once from the 2010-23
    out-of-class Proj. PPG history; if pd_13 / pd_14 are refit with new inputs or a new class joins the history, rerun
    `Conformal_Research/cf_05_site_ranges.py <site folder>` and push the new file. The weekly refresh doesn't do it.
66. 12-04 (Conformal_Research): (a) FIXED 12-04 for the live range by smoothing between thirds (F#80); per-band ranges jump at band edges (QB Chambliss 12.2 projected gets 1.5-16.4, QB
    Sellers 13.1 gets 7.2-17.0); a live build should smooth across bands. (b) Coverage assumes future classes are
    exchangeable with 2010-23; a rule or scoring-era change would break it until new classes are calibrated. (c) Adaptive
    tier sets over-cover (~90% at 80%) because a set can't hold part of a tier. (d) Small cells return open ranges in the
    past-only design (PPG 1%, value 5%). (e) Tier odds, value backtest and Proj. PPG histories come from earlier research
    files (F#75, F#78, F#33, pd_post_proj_ppg.csv), not re-fit; the per-player tier file is regenerated, not committed.
65. 12-04 (Hierarchical_Bayes): short MCMC runs (4 chains x 600 iterations): max R-hat up to 1.05, minimum effective
    sample size 88, 25 divergent transitions across the 22 pre-draft v2 fits. Fine for averaged odds; a live build should
    run longer chains and check these. The cloud BH package needed `include` linked to /usr/include for rstan to compile.
    2027 odds in hb_pre_2027.csv are raw model odds before declare / draft adjustments.
62. 12-03: the bucket test's full-model family uses per-rung logistic elastic nets, not the live ordinalNet ladder
    (ordinalNet can't be installed in the cloud container), with capital columns at penalty factor 0.001 (glmnet doesn't
    converge with fully unpenalized bucket dummies). The pick-only family is a true ordinal model and gives the same
    verdict. A PC rerun with ordinalNet would close this gap (R78).

78. ESPN depth-chart snapshots can drop a healthy starter mid-week (Drake Maye QB1 -> QB3 on 11-22 during NE's bye), which
    tags him Backup and cuts his expected games. No guard yet (R111).
79. Cut players keep their last team and tag until the next refresh (Daniel Jones, cut by IND before week 12, shows IND Backup).
80. `PreDraft_Model/pd_player_grades.csv` keeps only the top of each 2027 position board; ~45 mock prospects (e.g.
    LaNorris Sellers, Jayden Maiava, DJ Lagway) have no pre-draft percentile or college-only odds there, and the mock
    file's `pre_pctile` is blank for them. Posts interpolate (A177); a proper fix is R115.
81. Dynasty values under-predict board ranks 25-48 by ~20-25% (offseason pred/actual .80, week 9 .89, 2016-2020);
    ranks 1-12 slightly high (1.05). The scale compresses the second tier (future value backtest 12-20, R116).

---
61. 12-03 (PreDraft_Accuracy): TE's live model is the enet + RF + xgboost ensemble, but the cloud R has no xgboost, so TE
    combine variants were tested on the TE elastic net. The "unexplained part" of draft position is not purely teams'
    private scouting: it also holds opportunity a high pick creates (self-fulfilling) and team need, so it overstates the
    scouting edge a public input could capture.

## 9. Future recommendations

Ranked. Each says why, and which log entry or assumption it comes from. Mark done items with the date. Nothing here is
approved to build unless Kyle says so (see section 10).

### TO DO, NECESSARY (Kyle, 2026-12-25)

- **Build the approved hybrid (A181) into dv_11 on the PC, when Kyle is able to.** No PPG two seasons ago; hybrid for
  future seasons 1-3, live for 4-5. Then rebuild the value history, compare against `fv_05`, check the 2027 board before
  any site push, and carry it through dv_13 presets (model parity). Not built yet; the HYBRID12 switch still runs the
  old inputs for seasons 1-2. Replaces the scope of R119.

### Added 2026-12-20 (future value backtest)

- **R116. Medium (issue 81):** find why board ranks 25-48 score ~20-25% more than their dynasty value (stop-loss sd,
  survival of mid-tier starters, or the aging curve) and test a fix on the history backtest; affects trade fairness
  between tier-1 and tier-2 players.
- **R117. DONE 12-20 (F#102, see A180).** hybrid future value: add this season's games share, prior-year PPG and pick x early career to
  each dv_11 horizon (or blend the fv_02 challenger in for the top 150 only), score on the 2021-2022 3-season windows and
  the 2016-2020 5-season windows. Only build on Kyle's go.
- **R119. High if Kyle approves (A180, or A181: no two-seasons-ago PPG, years 1-3):** build hybrid years 1-2 into dv_11 on the PC (inputs inside the PPG and
  availability models, horizon-specific fits for t = 1-2), rebuild the history, compare against `fv_03` and check the
  2027 board changes before any site push; carry through dv_13 presets (model parity).
- **R118. Low:** rerun `fv_04` (cross-validated cutoff) with them; rerun `fv_01` / `fv_02` each offseason as more 5-season windows complete; add a market baseline
  (DynastyProcess values history, open data) if the repo is added to scope.

### Added 2026-12-19 (prospect posts)

- **R115. Low (issue 80, A177):** write pre-draft percentile and tier odds for every 2027 prospect in Kyle's mock (not
  only the top of each board) so posts, the mock file and the master file stop needing the interpolation.

### Added 2026-12-05 (WR breakouts, ranked first among open research)

- **R105. Medium, with R104 (A162-A163):** pooled WR / RB / TE role gate; stakes on career gain (dynasty value) rather
  than next season only; fit RB / TE age kinks. Research only unless Kyle asks to publish.

- **R104. Medium, after the 2027 draft and week-1 depth charts (A161, A164):** re-run `wb_09_improve.py` / `wb_10` /
  `wb_11` with 2026 full-season signals to make the 2027 cheap-darts list (role gate odds ranked by expected dynasty
  value change); test one combined model and a dated-signing filter on
  cap %. Still research only unless Kyle asks to publish.

- **R103. Low priority, only if Kyle wants it on the site:** a "decline risk" lean on veteran WR profiles from the step-3
  random forest (re-run after the 2027 draft so offseason moves are known), shown as a lean (top ~3x base rate), never a
  value input unless it beats the veteran tier odds (A117) in the same backtest. Re-check breakout / decline models after
  the 2026 season completes. (A160)

- **R100. DONE 2026-12-05 (STEP2.md, A159). WR breakout step 2, only on Kyle's OK:** six models (age + credible PPG baseline, GLM, elastic net,
  hierarchical Bayes, random forest, XGBoost) on the A157 tags, season-by-season backtest (train on earlier seasons,
  test each newer one), AUC, Brier and top-10% lift; a model must clearly beat the baseline. Run breakouts and declines
  separately, R3G as the strict check, signals from `WR_Breakout_Research/out/wb_signals.csv`. Watch the usage /
  credible PPG overlap (A99). (A157-A158)
- **R102. DONE 2026-12-05 (STEP3.md part A). Step 3 shape (only on Kyle's OK):** model "breakout given 8+ games" separately and combine it with the
  multi-state chain's chance of 8+ games, so the breakout list is not just "who stays healthy"; SHAP / PDP / ICE on the
  random forest decline model (the availability-proof signal) and on the conditional breakout model. (A159)
- **R101. DONE 2026-12-05 (STEP3.md, A160). Step 3, after R100:** SHAP / PDP / ICE for the winner, then a 2027 buy / sell list from 2026 signals. If a
  signal survives, consider it for the veteran tier odds (A117) or value notes; anything live needs Kyle's go.

### Added 2026-12-06 (sophomore preview, ranked after R104-R105)

- **R106. Low, after the 2027 college season (A165):** re-pull 2026 full-season stats, re-grade the 2028 watchlist,
  then compare each player's sophomore grade with his three-season grade on the normal 2028 board. Research only
  unless Kyle asks to publish.
- **R109. Low (12-09, A170):** if Kyle wants league what-ifs on the site, add a "compare two leagues" view to the Trade
  Values page (replacement lines, position shares, biggest movers) using the same engine; only on his go.

- **R108. Low (12-09, A169, issue 77):** if Kyle wants it, renumber Rank 1..N within the selected classes on a
  combined prospect board (today it keeps the all-class number).

- **R107. Low (issue 76):** for players with no recruiting link, test a "first two seasons with stats" snapshot (or a
  better recruiting match) and rerun the coverage check.

### Added 2026-12-05 (Sharp Football terms check)

- **R98. Low priority: if NFL team context (PROE, pace, personnel, EPA) is ever wanted as a model input, compute it from
  nflverse play-by-play** rather than any site's tables. Sharp Football is ruled out as a source (A155); it has no college
  data, so the college route gap stays open (only paid PFF with its narrow local-model clause has been found).

### Added 2026-12-04 (Sumer Sports terms check)

- **R110. Private route data: PFF is the only candidate checked so far.** Before Kyle buys PFF Premium Stats for a
  private model, confirm on the purchased account that college route stats can be exported (manual transcription is
  banned, 1.5(h)) and that the 1.6 local-model clause covers it; otherwise ask PFF for a written personal-research OK.
  Results stay off the public site and repos. Sumer (A171) and Fantasy Points (A172, NFL only) are ruled out. Ranks below R77 (a consensus board has a far
  higher ceiling than route data).

### Added 2026-12-05 (missing 2027 prospects)

- **R97. Sweep the 2027 pool for other unrecruited lower-division transfers** (first cfbd season 2025 or 2026, no
  recruiting row, P5/G5 now, strong 2026 shares) and check their HS class on team rosters; add confirmed ones to
  `pd_hs_year_overrides.csv`. (Kyle 12-05: Benjamin Brahmer stays off the watchlist.) (A154, issue 73)

### Added 2026-12-03 (pre-draft accuracy gap)

- **R77. Check terms of use for a historical consensus draft board / expected draft position** (candidates: Grinding the
  Mocks EDP, FantasyPros consensus big board, other public consensus boards; MDDB, PFF, KTC are banned). If one allows use
  back to ~2012, test a "college inputs + expected pick" pre-draft model: it is the only route with a ceiling near the
  post-draft model (pick-only skill .25-.40 vs live .08-.26). Ask Kyle before any pull. (A132)
- **R76. RB post-combine lead:** pre-register "RB live enet + combine measurements" (pool-level rolling .263 vs .235,
  n.s.; drafted-only clearly better) and score it on the 2024 class with R70, no re-selection. (A133)
### Added 2026-12-04 (causal landing spot)

- **R91. Re-test WR vacated share in the post-draft model** (LOCO and rolling, forced in vs zeroed) using the draft-day
  measure from R92. The causal effect for WRs is real (+0.7 PPG years 1-3) but small at the tier level, so expect at most
  a tiny gain; adopt only if it wins both tests. Same for the 2027 mock grades (model parity). (A147)
- **R92. Build a draft-day vacated-share measure** from nflverse transactions / contracts (who was under contract on draft
  day) to remove the camp-cut leak, then rerun `cls_02` to confirm the size of the open-job effect. (A148, issue 70a)

### Added 2026-12-04 (Kalman credibility)

- **R93. DONE 2026-12-05 (LIVE on profiles, A151). Rest-of-season PPG 80% range from the level-scaled Kalman posterior**
  (`kf_02_evaluate.py` coverage block: talent variance + drift over the games left + game noise / games left). Covers
  82% overall and 80.5% for the top 50 out of sample. Credible PPG itself stays live (A149). Compare with a conformal
  range (A142 style) before choosing.
- **R94. Low priority: late-season-only drift or a per-game clock.** Drift's only gain is weeks 13-18 (~0.02-0.04 PPG
  RMSE); retest after the 2026 season completes, and only adopt if it does not raise top-24 big drops above live. (A149)
- **R95. Refit the profile range parameters each offseason** (`kf_00`-`kf_05`, then paste `kf_site_params.json` into
  `shared/vet-range.js`) and check full-PPR vs half-PPR coverage once a half-PPR history exists. (A151)
### Added 2026-12-05 (scoring format)

- **R99. Low priority, only if Kyle wants league-specific boards:** instead of separate scoring models (rejected, A156),
  flag scoring-sensitive prospects in a league note (catch-first RBs in half PPR, rushing QBs with 6-pt pass TDs), using
  `Scoring_Format_Research/out/sf_movers_post.csv` patterns. Grades would barely move, so this is display only.

### Added 2026-12-04 (multi-state careers)

- **R96. (DONE 12-05: role + slope chosen, A153; recheck hurt stars after the first refresh) Split the chain's Part state into injured (injury report / IR, cache_role) vs part-time role** so hurt starters
  don't inherit part-timers' exit odds (Achane 24% out in 2027). Test in the same backtest before or right after the
  Saturday build. (A152, issue 69)
- **R90. (APPROVED 12-05, Saturday batch, widened: values use the chain too, A152) Career odds from the multi-state chain on player profiles:** chance of being a starter /
  bench / part season / out in each season to 2031, and the profile survival badge (P(playing in 2030)) from the chain instead of S(t) (which runs
  4-7 points low, issue 69). (12-05: values use the chain too, A152.) Needs a weekly export step (dv_11 side) and a
  profile chart; low priority versus the 2024-class checks (R83 / R86 / R89).

### Added 2026-12-04 (GAMs)

- **R89. Add the pooled straight-line REML ordinal model (`GAM_Research/ga_04_extra.R`, pool_lin_ord) to the 2024-class
  check (R83 / R86)** next to the Stan full pooling model and the PR #75 pooled enet, fixed as is. If Bayes full pooling
  wins and pool_lin_ord is within noise, it is the cheaper build (minutes, no MCMC diagnostics). Do not re-test GAM curves
  before many more classes exist. (A144, A145)

### Added 2026-12-04 (conformal prediction)

- **R87. DONE for Proj. PPG 12-04 (F#80 / S#57); value "0 to X" range still open. Optional: 80% range next to Proj. PPG (and "0 to X" rookie value) on the boards and profiles.** pd_13 already
  writes out-of-class projections with actual PPG for 2010-23, so the cut points (per position x projection third, low
  and high side) are a few lines in pd_13 plus one column in pd_10 / site JS; smooth across band edges (issue 66) and
  recompute each refresh. Only if Kyle wants ranges on the site (Saturday batch). (A142)
- **R88. Add conformal coverage and set size to the 2024-class check (R83 / R86):** calibrate on 2010-23, score the 2024
  class's coverage and average tier-set size for live vs PR #75 pooled vs Bayesian; at equal coverage, smaller sets =
  sharper model. Research. (A143)

### Added 2026-12-04 (hierarchical Bayes)

- **R86. Add the Bayesian ordinal pre-draft model (full pooling and hierarchical v2) to the R83 2024-class check:**
  score them, fixed as in `Hierarchical_Bayes/hb_ordinal.stan`, next to the live models and the PR #75 pooled model on the
  2024 class with R70 / R76, no re-selection. If a Bayesian version wins, it would also give every pre-draft grade an 80%
  range (R81) from the same fit; needs rstan on the PC (1-4 min per fit). Research. (A140)
- R81 (Bayesian ranges) updated 12-04: the hierarchical model gives honest ranges (80% ranges cover 84-91%) AND better
  pre-draft accuracy, so ranges no longer cost accuracy.

### Added 2026-12-04 (tier odds legend)

- **R84. One-time "What do E/S/F/B mean?" first-visit hint, and the same key on any future page that shows tier odds**
  (boards, rookie rankings images, X post graphics). Low effort; check Kyle's real-phone tap test first. (A138)

### Added 2026-12-04 (pooled dev build)

- **R83 (narrowed 12-04). Pooled pre-draft model, confirm on 2024 before any switch:** dev build done (pre-draft wins,
  post ladder and mixed tie). Pre-register the pooled pre-draft model and score it on the 2024 class with R70 / R76;
  switch pre-draft only if it wins there (A127). If switched, announce it: 36 of 92 2027 grades move, mostly WR/TE.
  Post-draft and mixed stay per position. Research. (A136)

### Added 2026-12-03 (course technique tests)

- **R83 (original). Pooled-position model, confirm before any switch:** dev build of pooling in the live pipeline (pre-draft pd_02
  alongside the chosen models; post-draft ordinal ladder with shared columns; mixed bump refit), pre-register it and score
  it on the 2024 class with R70 / R76; adopt only if it wins there (A127) and across pre, post and mixed (A25). Research. (A136)
- R79 DONE 12-03 (pooling lead; weights and alpha no gain). R80 DONE 12-03 (rejected). R81 DONE 12-03 (no accuracy gain;
  ranges honest, build only if Kyle wants ranges). R82 not run (data-quality pass still open, low priority).

### Added 2026-12-03 (course technique audit)

- **R79. Partial pooling across positions + newer classes weighted more (+ alpha tuning):** one test on pre-draft and
  post-draft (shared inputs plus position x input columns in the elastic net; class weights 0.5^(years back / H), H
  chosen on rolling), strict rolling + paired bootstrap, A127 rule; model parity if it wins. Research. (A135)
- **R80. Per-player longitudinal aging model for dynasty values:** random intercept + age slope per player vs the
  dv_11 cross-sectional spline, on the week-9 snapshot backtest; watch older players. Research, PC. (A135)
- **R81. Bayesian prospect model with horseshoe / informed log(pick) prior:** mainly to publish ranges for odds and
  values (Fable finding 9); only if Kyle wants ranges. Research, PC (Stan). (A135)
- **R82. Data-quality pass:** outlier / DBSCAN scan of college and combine rows plus KNN imputation check; low effort,
  fixes single grades rather than averages. Research. (A135)

### Added 2026-12-03 (draft-capital buckets)

- **R78. Leave draft capital as log(pick).** Don't re-propose buckets or cut points. If someone wants extra confirmation,
  rerun `Draft_Capital_Buckets/dc_01` on the PC with the ordinalNet ladder (issue 62). Low priority: the pick-only
  ordinal test already settles it. Revisit only with 20+ more classes. (A134)

### Added 2026-12-02 (stat hexagons)

- **R74. Re-run pd_22 after the 2027 combine** so the drill axes fill in, and for any player Kyle wants to post
  (`Rscript pd_22_stat_hexagons.R "Name"` for 2027 mock players, `"Name|2026"` for drafted ones). Needs no ordinalNet. (A131)
- **R75. If Kyle wants hexagons on the site**, export `hex_values.csv` for every board player and draw them in the profile
  card with SVG; same definitions, so the PNG and the site agree. Kyle's call. (A131)

### Added 2026-12-01 (Custom Mock)

- **R71. Let visitors change the landing team in Custom Mock:** export pd_09's per-team landing table (incumbent points,
  team targets) and the post model's landing coefficients so a custom pick can carry a team. Small effect (WR zero), so
  only if visitors ask. Site + pd_16. (A128)
- **R72. Reprice rookie picks from a visitor's Custom Mock on Player Values / the calculator:** an opt-in "use my mock"
  switch reading the same localStorage scenario. Site change; Kyle's call. (A128)
- **R73. Audit other 2026 weekly-data consumers for blank rows** (issue 57): dv_*/rl_* scripts that subset by position.
  Research, quick.

### Added 2026-11-30 (new inputs)

- **R70. Confirm the WR new-input leads on the 2024 class:** when 2024 outcomes complete (after the 2026 season), score
  the live WR GLM vs "GLM + PPA per target" and "GLM + final-season jump" (fixed now, no re-selection) together with R69;
  switch only if a candidate wins there too, then test the same input at the other positions and in post-draft/mixed
  (model parity). Research. (A127)

### Added 2026-11-30 (classification metrics)

- **R66. Plain-language accuracy card:** if Kyle wants it on the guide, show "when we flag a hit he hits 2 in 3 (precision
  66%), we catch 6 in 10 hits (sensitivity 60%)" next to the always-miss 74% accuracy, alongside R65. Site change; Kyle's
  call. (A125, issue 55)
- **R69. Revisit WR pre-draft model choice after 2024:** the 5-input GLM and elastic net tie in the strict test, enet a
  little ahead in LOCO; rerun pd_02 + Predictor_Selection when 2024 outcomes complete and switch if enet wins. Research. (A126)
- **R68. Use the model to order the top 10 WRs for upside:** inside each class's first 10 WRs, the model ranks WR24
  outcomes better than draft order; a "starter upside" sort or note on the 2027 WR board could use it. Site change; Kyle's
  call. Recheck on 2024 outcomes first (R67).
- **R67. Recheck after the 2024 class completes:** rerun `Classification_Metrics/cm_01_metrics.py` once 2024 outcomes are
  final (needs the strict rolling odds file extended). Research.

### Added 2026-11-30 (draft slot on top prospects)

- **R64. (DONE 11-30, tn_03: mixed ties slot, ahead on top-12 ranking.) Rolling-origin rerun of the top-N test:** repeat `exp_top_n_vs_slot` with training on earlier classes only
  (2016-2023 tests) and the mixed bump refit per fold, so the mixed number is not optimistic. Research. (A124)
- **R65. Guide baseline card:** replace the old-model WR number with the strict rolling result (live mixed model ties
  draft slot overall, ranks each class's top 12 better: AUC 0.71 vs 0.66; elite a tie). Site change; Kyle's call. (issue 54)

### Added 2026-11-30 (UX spec, audit doc https://claude.ai/artifact/E1hoEq2Sduhpz24GjoKcj3)

- **R59. (DONE 11-30, S#51.) M2 search upgrade:** query filters (age < 24, position, 2027, pick, risers/fallers from movers.csv), tier mini
  bar for prospects and picks only. Front-end. (A114)
- **R60. (DONE 11-30, S#48.) M3 profiles (Dec 12):** summary card, Elite/Starter/Flex/Bench bar for prospects and picks, value-shape badge,
  per-year value chart with P(playing) line, Win-Now / Balanced / Rebuild toggle as a now-vs-future split (Kyle 11-30, no
  discount change), research anchors. Front-end.
- **R61. (DONE 11-30 except 2028 picks, S#50/F#64.) M4 R exports:** credibility Z and k per player (dv_ scripts) for a credibility badge; market value on our scale
  in the Market Check league; 2028 picks only if Kyle wants them. PC copy before a Tuesday.
- **R62. (DONE 11-30: M5 S#52, M6 S#53, M8 S#50; NFL tier odds S#49.) M5-M8:** live re-render without reload (Values page via the template), SVG calibration chart and benchmark
  strip (no ADP data: use draft pick / naive baseline), snapshot explorer, homepage inline snapshot via refresh.sh;
  NFL-player tier odds only as research first.

### Added 2026-11-30 (M7)

- **R63. (DONE 11-30, S#49/F#63.) Ship veteran tier odds with M4:** weekly R step writes each veteran's blend odds (A117) into
  tv.js, refit on all past seasons each week; tier bars on veteran profiles labelled "next season", search rows and the
  calculator's package odds then cover players; gate: odds sum to 1 and no top-5 player under 30% Elite + Starter. PC copy
  before a Tuesday. (A117, issue 50)

### Added 2026-11-29

- **R0. Delete the old C: project folder (`C:\Users\kylem\Documents\R Studio`).** E:\Claude passed a full no-push refresh
  (11-25 and 11-29) and the trade-market task from Task Scheduler (11-25). Keep R, Git, the R user library and
  `~/.gitconfig` on C:. From the folder move log entry.

### As of 2026-11-22

**Offseason plan (time-sensitive)**

- **R1. Plan the end of the 2026 season (refresh ends 2027-01-05).** After week 18: freeze final redraft values, decide
  whether the dynasty window rolls to 2027-2032 and when, retire the Tuesday task, and run one archive snapshot. (A33, A66)
- **R2. Re-pull the full 2026 college season after Dec 16** and regrade 2027 prospects without pro-rating; compare to
  the pro-rated grades. (A18)
- **R3. Retrain rookie models with the 2024 class** once its third season (2026) is complete, so training becomes
  2010-2024; refit tier calibration (2010-2023) and the pick multiplier. Record changes against the frozen Track Record. (A1, A39)
- **R4. After the April 2027 NFL draft:** grade the real 2027 class with actual picks, retire the mocks, score the mock
  approach against the real draft, and price 2028 picks (needs a 2028 pre-draft board). (A26-A29, A57)
- **R5. Score the frozen 2024-2026 Track Record** after the 2026 season and publish the result.

**Model quality**

- **R111. (11-24) Depth-chart guard:** a QB who started his team's most recent game, is ACT and has no injury status stays
  depth 1 even if the newest ESPN snapshot drops him. Small change in rl_01 / role_snapshot; needs Kyle's OK. (issue 78)
- **R112. (11-24) Kyle's redraft rules for QBs:** Backup = 0 (A174); IR starters with team games left - 4 (A175), scaled by a
  return factor ~0.6 or applied only with 8+ games left. Revisit the 4 and the factor after the season. Needs Kyle's OK.
- **R113. (11-24) Backup QB future value V2 (A176)** in place of the dv_11 path for Backup-tagged QBs, after checking
  Winston-type cases (33-year-old with 4 starts at 58%) and rerunning on the PC with each league's replacement line
  (dv_13 presets). Needs Kyle's OK.
- **R114. (11-24) Backup RB handcuffs** could reuse the same hurdle shape (the parked Handcuffs idea) if Kyle asks.

- **R6. Keep an untouched holdout** (Fable 7): freeze one season of value predictions and one class of grades before any
  new modeling, so future tests have a clean check.
- **R7. (partly answered 11-24 by research/backup_qb; see R111-R113)** Backup QB discount research using archived ESPN rostered % (archive 4-6 weeks first, no publishing), test a
  QB-only adjustment. (A43, issue 7)
  The same archive enables the crowd-vs-model start % test (section 3, 2026-11-20 follow-up).
- **R8. Old QB survival:** a new angle is needed (the 11-13 fixes failed), e.g. contract or depth-chart-based exits.
- **R9. Write the trade-values section of MODELS_TECHNICAL_REFERENCE.md** (formulas, k table, backtests). Documentation only.
- **R10. Current-season credibility weight check:** test whether k1 should vary by week or by prior sample size, since
  9 hot games carry ~60% weight. (A31, A63)
- **R11. Investigate the missing players** (Higgins, Hunter, Aiyuk, Beck), Sorsby and Dante Moore. (issues 4-6)

- **R22. Copy the Proj. PPG scripts to the PC** (pd_13 + pd_10 -> Football2_PostDraft, pd_14 -> Football2_PreDraft,
  rf_02 + refresh.sh -> Weekly_Refresh) before the next Tuesday refresh after F#33/S#33 merge. (A72, issue 16)

**Product (only when Kyle asks)**

- **R12. Handcuffs section** per the parked spec. **R13. Value ranges / uncertainty bands** (Fable 9).
- **R14. 2-for-1 consolidation** (simulation-based premium per league) if Kyle wants it on the calculator. (A44)
- **R15. Points column on boards** needs an R generator in pd_10 before S#33 can go live. (11-21)
- **R16. Team matchup projections** on the site as a weekly tilt (not a point forecast). (A49)

**Housekeeping**

- **R17. Merge or archive the open research PRs** (F#19, F#25, F#33) so the code sits on main next to these findings.
- **R18. Fix doc drift** in Mock_Drafts/README.md and the root README. (issues 1, 3)
- **R19. renv lockfile** for the R environment (Fable, not built).
- **R20. Pick-slot history on the Picks tab** (from Rookie_Pick_Strategy) only if Kyle asks.

**Market data**

- **R21. Dynasty Daddy history:** ask DD (Discord/X) whether pulling history from its undocumented endpoints is OK; if
  yes, one paced pull from Kyle's PC (~120 weekly `prev/{days}` calls, cached, never re-pulled) and a backtest of our
  point-in-time values vs DD against next-season PPG, by position. Meanwhile, cheap fallback: keep each week's dd.js
  in the archive so our own market history starts now. (11-22, A71)

**Nov 28 batch follow-ups (11-24)**

- **R29. Copy the regenerated `tv_page_template.html`, dv_13, dv_14, dv_15 to Football2_Dynasty and tm_07 to the trade
  market folder before Tuesday 12-01.** (issue 10, A90)
- **R30. DONE 11-29 (tm_08). Have tm_weekly write the trade-type coefficients** into `shared/trade-adjust.js` so the calculator line refits
  weekly. (A89, issue 21)
- **R31. (Trade tray + quick league bar DONE 11-30, S#47.) Dec 5 / Dec 12 phases** per the redesign handoff (tables, league drawer, trade tray; profiles). Weekly usage
  score only after research.

- **R32. DONE 11-29 (rebuilt). Decide whether to rebuild Value History on the new method** (full rebuild in week order, 2016+) so history and
  live share one scale. Only if Kyle asks. (A91, A92, issue 23)
- **R34. DONE 11-29 (anchorC / anchor_league). League-specific anchor:** derive the anchor constant per league setting (or from the league's own #1 / top-10
  ratio smoothed over weeks) so the #1 stays near 100k in shallow and deep leagues. (issue 25)
- **R56. Recheck league-anchor scoring terms each offseason** from the archived weekly presets
  (`Football2_Dynasty/presets_archive/`, kept by refresh step 2 since 11-29) and scoring_grid.R; add a term only if it
  helps leave-one-season-out. (A108, issue 40)
- **R57. Refresh ANCHOR_C and the lineup terms each preseason** from the last three seasons of the rebuilt history (with R33). (A108, A110)
- **R36. Five-grade follow-ups:** (PC copy + pd_15 run DONE 11-25) watch the 12-01 refresh output for old letters; re-test the
  five groups on the 2024 class after the R3 retrain (the cut was chosen in-sample); decide whether Track Record re-bands
  (issue 27) and whether class grades follow (issue 28). (A94)
- **R35. (DONE 11-25, became the five-grade scale A94) Grade-tier wording (only if Kyle asks):** say in the guide that A+ is a clear step and A vs A- is a lean, and
  recheck A vs A- after the R3 retrain adds the 2024 class. If Kyle wants fewer grades, test a data-led scale
  (A+ | A | B (65-85) | C (25-65) | D) on the 2024 class first, since it was chosen in-sample. (A93, issue 26)
- **R33. Refresh ANCHOR_C each preseason** from the last three seasons (#1 / top-10 mean) and recheck the holdout. (A92)

**Open license follow-ups (11-26)**

- **R37. Root robots.txt / llms.txt:** create a `kylemschyma.github.io` user-site repo holding only `robots.txt` and
  `llms.txt` that point to /prospect-actuary/, so crawlers find them at the host root. Needs Kyle to create the repo.
  (issue 30)
- **R38. "Share image" / "Download" buttons** on boards and the calculator that export a PNG or CSV with the credit
  line stamped in, so shared screenshots always carry it. Only if Kyle asks. (A95)
- **R39. Add the license line to future generated images** (x_posts render.js already prints the site URL; add
  "CC BY 4.0" if Kyle wants). (A95)
- **R40. 2027 pick pockets follow-ups (research 11-25):** rerun `Pick_Pocket_Research/` after the April draft with real
  capital (with R4); give unmocked 2027 prospects a Day-3 / undrafted capital assumption in dv_13 before trusting Round 4
  values (issue 32); test the "2027 picks fell since May" claim with the raw DD trades by month on the PC. A "class by
  pocket" strip on the rookie board only if Kyle asks. (A97, A98)

**Player archetypes (research 11-28)**

- **R49. (DONE 11-28: approved, two-layer, explosive RB and red-zone TE dropped) Kyle reviews `Archetype_Research/ARCHETYPES.md` and approves or edits the definitions.** Recommended: the
  two-layer role x style version (A104); drop explosive RB and red-zone TE as stand-alone labels (near-chance stability)
  or require two seasons; use multi-season labels for veterans. (A103, A104)
- **R50. (DONE 11-28 for veteran values: no gain, DOUBLE_COUNT.md) Step 2 (only after R49):** test whether archetypes add signal beyond the live models (rookie tier odds,
  next-season PPG, aging/survival by archetype), thresholds frozen, 2024-2025 out of sample, continuous inputs tested
  alongside labels. Model parity rule applies if anything feeds a model. (issue 36)
- **R51. If prospect archetypes are needed:** pull cfbfastR play-by-play for goal-line share, explosive runs and
  designed runs vs scrambles; RB receiving role is not visible in college box scores (AUC 0.50). (issue 35)

- **R52. Archetype tags on player profiles** as plain-English description only (never in values), only if Kyle asks. (A105)
- **R53. (DONE 11-29: no holdout gain, AGING_AND_REGRESSION.md) Aging and survival by style** (e.g. receiving vs power backs) on the dynasty curves: the one value use the
  next-season test did not cover. (A105)
- **R54. (DONE 11-29: they do not; linear baseline calibrated) "Top producers regress less":** test a curve in PPG (or position-rank-dependent credibility) for WR alphas
  and every-down TEs, the only residual pattern found (11-28 Part C). Rerun Part B with the live credible PPG on the PC.
- **R55. (Optional) Retest the two in-sample age leads** (running QBs and receiving backs lose ~0.5-0.6 PPG per year
  of age faster) with the 2026 season and a multi-year survival model before any dynasty-curve use. (11-29)

**Trade Market (research 11-23)**

- **R28. DONE 11-23 (weekly tm_weekly.sh + refresh step 4c).** Refresh the Trade market source: tm.js is a one-off snapshot of trades to 11-23; add a periodic re-pull and
  refit (paced, from the PC, DD permission) if Kyle wants it kept current. (A83, S#34)
- **R26. Two-number market summary:** report the market as straight-up values (s = 1) plus a measured consolidation
  premium by trade shape, rather than one stretched scale; optionally compare with our own 2-for-1 premium idea (R14).
  Only if Kyle asks. (A80-A82)
- **R27. Finish or drop the paused redraft tm_04 run** when Kyle says; raise the long-fit iteration cap. (issue 19)
- **R23. DONE 11-23 (see log; tm_04).** Consolidation-aware trade values: fit an exponent (package value = (sum v^alpha)^(1/alpha)) or a per-shape term,
  compare on the same 14-day holdout (1-for-3 trades now miss by 57%), and re-express values on the 100k additive scale.
  Needed before comparing value levels with ours. (A75, issue 18)
- **R24. Rerun tm_02 with the fixes** (pick labels, 3-day half-life, smaller k such as 0.5) and pull the two unfinished
  weeks after 11-27. (A76, issue 17)
- **R25. Use the trade market as a check on our setting effects:** traders price TE premium and SF far less than our
  model does; test which one predicts realised points better before changing anything. Only if Kyle asks. (A77)

- **R46. (Copy DONE 11-29.) Copy the repo `refresh.sh` to the PC's `Weekly_Refresh/` before Tue 12-01**, then regenerate the top-12 post
  images after each refresh (`Prospect_Posts/pp_01_top12_posts.py`) so bars, grades and values match the site. (issue 34)
- **R48. Weekly master-file rebuild:** Wednesday 5:47 AM CT cloud run (scheduled 11-29): rerun pp_01, pp_02, pp_03,
  PR the master file to Football and the compact profile data to the site. (A112)
- **R49. (DONE 11-29.) Copy `PreDraft_Model/pd_03_interpret.R` to the PC's Football2_PreDraft before Tue 12-01** (issue 44).
- **R58. Check the Tue 12-01 refresh logs 05f-05h** (mock/mixed re-run, A111): grades in the mock file match the board,
  Parker/Matthews lose the faller bump, gates pass. Then decide on issue 46 (2027 college profile for the post model).
- **R47. Comps on the site:** if Kyle likes the 11-29 comps, add the three closest past prospects to each 2027 profile
  card (same method, A100). Only if Kyle asks.

---

### Added 2026-12-04 (tier odds calibration)

- **R85. Recheck calibration when new outcomes land:** after the 2024 class is scored (Jan 2027, with R69/R70/R83) re-run
  `Calibration_Research/cal_01_assess.py` and `cal_02_recalibrate.py`; adopt an Elite-only Platt map for post-draft and
  mixed only if it wins in both strict rolling and LOCO. At the annual dv_16a refit (after the 2026 season) check the
  veteran blend slope and TE Elite level; if the timid slope persists, test a Platt map on the blend or a tuned blend
  weight. Low effort (scripts exist). (A139, issue 64)

## 10. Working rules and Kyle's preferences

- **Approval:** build only what Kyle asked for. Research requests are research only unless he says publish
  ("I don't want anything published yet. Just research", 2026-11-20). Ideas marked IDEA ONLY wait for him.
- **Merging:** open PRs for Kyle to merge; he usually clicks Merge. Weekly refresh pushes straight to main (approved).
- **Live folders on the PC:** never edit in place for experiments; work in a `_dev` copy, back up before switch-over,
  get Kyle's written approval naming the live folders.
- **Show everything:** in research, show Kyle the charts and outputs of everything examined, not just conclusions
  (2026-11-20).
- **Methods:** always apply ATPA/PA techniques (rolling splits, model comparison, varimp / PDP / ICE / SHAP, bootstrap CIs).
- **Explainability:** Kyle wants to explain the models to non-technical people; plain-English write-ups, insurance
  analogies work well.
- **Model parity rule** (A25). **Additive value rule** (A30). **10% too-close-to-call** (A45). **Never fabricate data.**
- **X posts:** drafts only, short casual single posts, content first, site link on the side; never post for him.
- **Kyle's leagues:** findings should also be tailored to League of Lampoons (10 teams, 1QB/2RB/3WR/1TE/2FLEX, SF, half
  PPR, 6-pt pass TD) and Dynasty Confederates (12 teams, same lineup, SF, half PPR, TE +0.5, 6-pt pass TD, first-down
  bonus RB +0.25 / WR +0.5 / TE +1), not only the site default.
- **Update this file** with every change (section 1).

---

## 11. Index of reports, artifacts and branches

**Write-ups (claude.ai artifacts, private to Kyle unless shared)**

| Topic | Link |
|---|---|
| Model write-up | https://claude.ai/artifact/LpjqTZULpQXjUzYEnTzFYr |
| Pre-draft player grades | https://claude.ai/artifact/XAVUw32K3yMb7atWgpov3i |
| Post-draft player grades | https://claude.ai/artifact/CXjjafaBwrK84knShtR4n6 |
| WR roadmap / WR summary | https://claude.ai/artifact/2DrQ7HFQgH6Lb41PQs72J5 , https://claude.ai/artifact/2TuvoX47nj6zuNzyiNrbbT |
| Site organization plan | https://claude.ai/artifact/2HpfnuUN1hAMh4Dssc9L2Y |
| Platform audit (redesign) | https://claude.ai/artifact/RCecJm9ZCDhhdhxgYYDjFx |
| Team matchup model | https://claude.ai/artifact/7qkYEDDyJsjw25gQfRksnA |
| Prospect-model prior backtest | https://claude.ai/artifact/7SuXy2ubvAKdJFAKRGZDrj |
| Starter rate research | https://claude.ai/artifact/MC4T33mjaH2Uu5oV3onTyN |
| Interactions / squared terms | https://claude.ai/artifact/NsvDr1nxQ78NeP47kMdmcw |
| Top-24 boards (points vs tiers) | https://claude.ai/artifact/6UXRNYjU8YddKV9ajiXGej |
| Rookie pick strategy | https://claude.ai/artifact/WKN1QzTfvdzKTgKzg6rR6T |
| Trade Market values (Trade_Market; includes the 11-23 additive-scale section) | https://claude.ai/artifact/D57WtFX8mNemAZ647ujpz5 |
| Value stability backtest (steadier top values) | https://claude.ai/artifact/EAM6b8NqqNa1SB9XuimdQ3 |
| Backup QB values (research/backup_qb) | https://claude.ai/artifact/M1h5RGzxeiZFTRwNNNzGk7 |

**Reports in this repo:** FABLE_REVIEW.md; `Trade_Values/dev_role_layer/FABLE_BUILD_REPORT.md` and
`ROLE_AND_CALIBRATION_REPORT.md`; `Trade_Values/history/README.md`; `Landing_Spot_Offense/README.md`;
`Rookie_Pick_Strategy/README.md`; `Calibration_Research/README.md`; `Archetype_Research/ARCHETYPES.md`, `DOUBLE_COUNT.md`, `AGING_AND_REGRESSION.md`; `PostDraft_Model/exp_mixed_model/README.md`; `Trade_Values/research/value_stability/README.md`; `Trade_Values/research/kalman_credibility/README.md`;
`Trade_Values/research/trade_adjustment/README.md`; each model folder README and PREDICTORS.md.

**Branches with work not on main**

| Branch | What | PR |
|---|---|---|
| `claude/project-thread-9maezz` | Team_Matchup_Model research | F#19 open |
| `claude/project-thread-hdosin` | Trade_Values/prospect_prior research | F#25 open |
| `claude/project-thread-81ioqt` | Interaction_Research (squared/interaction, points, PPG values, hybrid) | F#33 open; site preview S#33 draft |
| `claude/project-thread-m614pm` | Market adjusted toggle, rf_05 ESPN pull, research_start_pct | F#32 / S#32 closed |
| `claude/project-thread-e3qnnu` | X_Posts/2027_Rookie_Guide (QB) | none |
| `dynasty-model`, `revert-dynasty-model` | First dynasty model (anchor curve) and its revert | F#3 / F#4 |
| Older feature branches (`wr-model`, `rb-model`, `te-model`, `pre-draft-model`, `player-grades`, ...) | Merged history | F#1-F#6 |

**Project files (private, not in repos):** `mock_drafts/` (STM, Renner, Kyle's mock fantasy positions + alias file),
`research/` (grade_fallers, interactions_squared, points_projection, rookie_class_value, rookie_pick_strategy,
starter_rate), `reviews/FABLE_REVIEW.md`, `x_posts/`, `team_matchup/`, `value_history_install/`, `ATPA/` and `PA/`
coursework (the course prototypes in `ATPA/Module/Rookie_Model` and `Fantasy_Football` are the project's origin).
