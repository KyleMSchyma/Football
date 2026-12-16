#!/usr/bin/env bash
# =============================================================================
# Weekly refresh, 2026 NFL regular season (runs every Tuesday morning through Week 18)
#
#   1. pull fresh nflverse data: 2026 weekly player stats, injury report, weekly rosters            (rf_01)
#   1b. role data for the trade values: depth charts, injuries, weekly rosters, snap counts, schedule (rl_00, rl_01
#       in the dynasty folder). A failed pull reuses last week's file and says so in the log; the run goes on.
#   2. re-run the redraft (rest-of-season) and dynasty trade values for every scoring preset, plus rookie picks (dv_13 -> dv_10 + dv_11)
#   3. rebuild the Prospect Actuary "Trade values" page                 (dv_12)
#      and the Dynasty Daddy snapshot for the "Value research" page     (dv_14, called by dv_12)
#   3c. browser vs R reconciliation data (dv_15)
#   4. while the college regular season is on: re-pull CFBD 2026 stats and re-grade the 2027 pre-draft
#      prospects (pd_01 pro-rated + as-is, pd_06, pd_11 drafted recalibration, pd_03 SHAP drivers for the post images),
#   4a. then re-grade the 2027 mock picks on those grades (post-draft pd_09 x3, pd_11 mixed, pd_12 range; Kyle 2026-11-29)
#   4b. after dv_13, every week: swap the data lines of the pre-draft and post-draft grade pages (rf_02, pd_10),
#      which carry the cross-position Value column (dv_rookie_board_values.csv from dv_13)
#   G. OUTPUT GATES (rf_03): every team in the latest week, no missing values, replacement lines and pick multiplier in
#      range, top-50 turnover vs last week, R and browser reconciliation. A failed gate stops the run: nothing is
#      committed or pushed.
#   H. point-in-time value history: this week added to the 2016-onward history (Trade_Values/history), track record
#      rescored, site data/history rebuilt (only once the site has /value-history/; a failure here does not stop the run)
#   A. dated archive of the week's redraft, dynasty and pick values + biggest movers (rf_04), into Trade_Values/archive/;
#      one snapshot per day (a same-day rerun keeps the first; ARCHIVE_OVERWRITE=1 replaces it); snapshots.json lists them all
#   5. push: the site (SITE_BRANCH, main for the live site) and the Football repo (FOOTBALL_BRANCH)
#   On any failure: a FAILED text file on the Desktop and a Windows popup, plus logs/last_status.txt.
#
# Post-draft grades of drafted classes are not re-run: they use draft capital and college data only, so new NFL weeks
# do not change them. The 2027 MOCK grades are re-run in step 4a while the pre-draft grades still move. The old /dynasty/ page is never published by this script.
#
# usage:  bash refresh.sh                    full run with pushes (live folders, site main, Football main)
#         NO_PUSH=1 bash refresh.sh          everything except git push
#         settings (environment): DYN_DIR, SITE_DIR, SITE_BRANCH, FOOTBALL_BRANCH, SKIP_PREDRAFT=1, ARCHIVE_DIR,
#         FORCE_GATE_FAIL=1 (test the failure path), NO_NOTIFY=1 (no popup). run_dev.sh sets the dev folders.
# =============================================================================
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
DYN="${DYN_DIR:-$ROOT/Football2_Dynasty}"; PRE="$ROOT/Football2_PreDraft"
SITE="${SITE_DIR:-$ROOT/ProspectActuary}"; REPO="$ROOT/Football_repo"
SITE_BRANCH="${SITE_BRANCH:-main}"
FOOTBALL_BRANCH="${FOOTBALL_BRANCH:-main}"   # Kyle 2026-11-11: push straight to main ("weekly-refresh" = branch + one PR instead)
ARCH="${ARCHIVE_DIR:-$HERE/archive}"; mkdir -p "$ARCH"
PREDRAFT_UNTIL="2026-12-16"                             # CFBD regular season is over by then; grades stop changing
STAMP="$(date +%Y-%m-%d_%H%M)"; LOGDIR="$HERE/logs/$STAMP"; mkdir -p "$LOGDIR"
LOG="$LOGDIR/refresh.txt"
export DYN_DIR="$DYN" SITE_DIR="$SITE" ARCHIVE_DIR="$ARCH"
say()  { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }
notify() {                                   # visible notice on the PC: Desktop file + popup (popup runs in the background)
  local msg="$1" desk; desk="$(powershell.exe -NoProfile -Command "[Environment]::GetFolderPath('Desktop')" 2>/dev/null | tr -d '\r')"
  [ -n "$desk" ] && printf 'Prospect Actuary weekly refresh FAILED (%s)\r\n%s\r\nLog: %s\r\nNothing was pushed after the failed step.\r\n' "$STAMP" "$msg" "$(cygpath -w "$LOG" 2>/dev/null || echo "$LOG")" \
    > "$(cygpath -u "$desk" 2>/dev/null || echo "$desk")/PROSPECT_ACTUARY_REFRESH_FAILED.txt"
  if [ -z "${NO_NOTIFY:-}" ]; then
    local m="${msg//\'/}"; m="${m:0:300}"
    powershell.exe -NoProfile -WindowStyle Hidden -Command "Add-Type -AssemblyName PresentationFramework; [void][System.Windows.MessageBox]::Show('Weekly refresh FAILED: $m. See PROSPECT_ACTUARY_REFRESH_FAILED.txt on the Desktop.', 'Prospect Actuary refresh')" >/dev/null 2>&1 &
  fi
}
fail() { say "FAILED: $*"; echo "FAILED $STAMP: $*" > "$HERE/logs/last_status.txt"; notify "$*"; exit 1; }
rr()   { local dir="$1" script="$2" log="$3"; shift 3; say "R: $script $*"
         "$HERE/run_r.sh" "$dir" "$script" "$LOGDIR/$log" "$@" || fail "$script (see $LOGDIR/$log)"; }

say "weekly refresh start ($STAMP): dynasty folder $DYN, site $SITE ($SITE_BRANCH), Football repo target: $FOOTBALL_BRANCH"

# ---------- 0. site repo must be clean, on its branch, and current ----------
cd "$SITE" || fail "no site folder $SITE"
[ "$(git branch --show-current)" = "$SITE_BRANCH" ] || fail "site checkout is not on $SITE_BRANCH"
[ -z "$(git status --porcelain)" ] || fail "site checkout has uncommitted changes; commit or discard them first"
git pull -q --ff-only origin "$SITE_BRANCH" >> "$LOG" 2>&1 || fail "git pull site ($SITE_BRANCH)"

# ---------- 1. data ----------
rr "$HERE" rf_01_pull_nfl.R 01_pull_nfl.txt
cat "$LOGDIR/01_pull_nfl.txt" >> "$LOG"
# 1b. role data (depth charts, injuries, rosters): guarded, a failure keeps last week's files
if "$HERE/run_r.sh" "$DYN" rl_00_pull_role_data.R "$LOGDIR/01b_role_pull.txt"; then
  grep -h "REUSED\|failed" "$LOGDIR/01b_role_pull.txt" | sed 's/^/  role data: /' | tee -a "$LOG"
  say "role data pulled"
else say "WARNING: role data pull failed, reusing last week's cached files (see 01b_role_pull.txt)"; fi
if "$HERE/run_r.sh" "$DYN" rl_01_role_build.R "$LOGDIR/01c_role_build.txt"; then say "role tables rebuilt"
else say "WARNING: role table build failed, reusing last week's tables (see 01c_role_build.txt)"; fi

# ---------- 4. pre-draft grades (college season only) ----------
PRE_DONE=0; MOCK_DONE=0; POST="$ROOT/Football2_PostDraft"
if [ -z "${SKIP_PREDRAFT:-}" ] && [[ "$(date +%Y-%m-%d)" < "$PREDRAFT_UNTIL" || "$(date +%Y-%m-%d)" == "$PREDRAFT_UNTIL" ]]; then
  mkdir -p "$LOGDIR/cfbd_prev"
  for f in cfbd_stats_2026.rds cfbd_team_stats_2026.rds; do [ -f "$PRE/cache/$f" ] && mv "$PRE/cache/$f" "$LOGDIR/cfbd_prev/"; done
  restore() { for f in cfbd_stats_2026.rds cfbd_team_stats_2026.rds; do [ -f "$LOGDIR/cfbd_prev/$f" ] && cp "$LOGDIR/cfbd_prev/$f" "$PRE/cache/"; done; }
  "$HERE/run_r.sh" "$PRE" pd_01_pool_build.R "$LOGDIR/04_pd01.txt" || { restore; fail "pd_01 (see 04_pd01.txt)"; }
  PD_NO_SCALE=1 "$HERE/run_r.sh" "$PRE" pd_01_pool_build.R "$LOGDIR/04_pd01_asis.txt" || { restore; fail "pd_01 as-is"; }
  rr "$PRE" pd_06_player_grades.R 05_pd06.txt
  rr "$PRE" pd_11_drafted_calibration.R 05b_pd11.txt   # pre-draft probabilities conditional on being drafted (2027 picks + Value column)
  rr "$PRE" pd_12_declare_2027.R 05c_pd12.txt          # FABLE: P(declare) for 2027 prospects, applied to pre-draft-priced picks in dv_13
  # projected 3-year PPG (display column, Kyle 2026-11-23): guarded, a failure keeps last week's pd_proj_ppg.csv
  "$HERE/run_r.sh" "$PRE" pd_14_proj_ppg.R "$LOGDIR/05d_pd14.txt" || say "WARNING: pd_14 projected PPG failed, keeping last week's file (see 05d_pd14.txt)"
  # SHAP drivers for the 2027 prospects (Kyle 2026-11-29: the "why he's rated" post images must follow the weekly grades).
  # pd_03 also rewrites importance/PDP, which only use the fixed 2010-2023 training rows, so those do not move.
  # Guarded: a failure keeps last week's pd_<POS>_shap_prospects.csv and the run goes on.
  "$HERE/run_r.sh" "$PRE" pd_03_interpret.R "$LOGDIR/05e_pd03.txt" || say "WARNING: pd_03 SHAP refresh failed, keeping last week's SHAP files (see 05e_pd03.txt)"
  cp "$PRE"/pd_player_grades.csv "$PRE"/pd_grade_validation.csv "$PRE"/pd_grade_vs_pick.csv \
     "$PRE"/pd_grade_by_round.csv "$PRE"/pd_grade_scale.csv "$SITE/pre-draft/data/"
  PRE_DONE=1; say "pre-draft 2027 board refreshed"
  # 4a. 2027 mock + mixed grades follow this week's pre-draft grades (Kyle 2026-11-29). pd_09 copies each prospect's
  # pre-draft grade into the mock file and pd_11 gives the faller bump to pre-draft A-range players, so without this
  # step the mock file kept the grades of the last manual pd_09 run (11-25) and stale fallers got the bump.
  # Order as in pd_12's header: pd_09 x3 (median / best / worst pick), pd_11, pd_12. Runs before dv_13 (pick values)
  # and pd_13 (mixed PPG). Guarded: any failure restores last week's post-draft files and the run goes on.
  mkdir -p "$LOGDIR/post_prev"; cp "$POST"/pd_post_*.csv "$POST"/pd_mixed_model_fit.csv "$LOGDIR/post_prev/" 2>/dev/null
  restore_post() { cp "$LOGDIR"/post_prev/*.csv "$POST/"; }
  if MOCK_FILE=mock_2027/range/mock_2027_avg.csv "$HERE/run_r.sh" "$POST" pd_09_mock_2027.R "$LOGDIR/05f_pd09.txt" &&
     MOCK_FILE=mock_2027/range/mock_2027_best.csv OUT_TAG=_best "$HERE/run_r.sh" "$POST" pd_09_mock_2027.R "$LOGDIR/05f_pd09_best.txt" &&
     MOCK_FILE=mock_2027/range/mock_2027_worst.csv OUT_TAG=_worst "$HERE/run_r.sh" "$POST" pd_09_mock_2027.R "$LOGDIR/05f_pd09_worst.txt" &&
     "$HERE/run_r.sh" "$POST" pd_11_mixed_model.R "$LOGDIR/05g_pd11_mixed.txt" &&
     RANGE_FILE=mock_2027/range/mock_2027_range_players.csv "$HERE/run_r.sh" "$POST" pd_12_mock_range.R "$LOGDIR/05h_pd12.txt"; then
    MOCK_DONE=1; say "2027 mock + mixed grades re-run on this week's pre-draft grades"
  else restore_post; say "WARNING: 2027 mock/mixed re-run failed, kept last week's mock grades (see 05f-05h logs)"; fi
else
  say "pre-draft skipped (college regular season over, or SKIP_PREDRAFT)"
fi

# ---------- 2-3. trade values (after the pre-draft grades: 2027 rookie picks come from them) ----------
rr "$DYN" dv_13_league_presets.R 02_values.txt       # runs dv_11 (and dv_10) once per scoring preset group; default run writes the usual boards
cp "$LOGDIR/02_values.txt" "$DYN/dv_13_log.txt"      # read by the reconciliation gate
# keep a dated copy of the per-scoring presets so the league anchor's scoring terms can be refit on many weeks (R56, 11-29)
mkdir -p "$DYN/presets_archive" && cp "$DYN/dv_league_presets.rds" "$DYN/presets_archive/dv_league_presets_$(date +%Y-%m-%d).rds" 2>/dev/null \
  || say "WARNING: could not archive dv_league_presets.rds"
rr "$DYN" dv_12_trade_values_page.R 03_page.txt
# credibility weights per player for profiles (UX spec M4, A119); a failure keeps last week's cred.js
if [ -f "$DYN/dv_12b_credibility.R" ]; then "$HERE/run_r.sh" "$DYN" dv_12b_credibility.R "$LOGDIR/03b_credibility.txt" "$SITE" \
  || { say "WARNING: credibility export failed (see 03b_credibility.txt); last week's cred.js kept"; git -C "$SITE" checkout -q -- trade-values/data/cred.js 2>/dev/null; }; fi
cat "$LOGDIR/03_page.txt" >> "$LOG"
rr "$DYN" dv_15_board_value_check.R 03c_dv15.txt     # board values + browser reconciliation data (dv_15_expected.js)

# ---------- 3b. grade pages: swap only their data lines (window.PD, window.MOCK27) ----------
# Runs every week, after dv_13: the boards' cross-position Value column (dv_rookie_board_values.csv) moves with the
# NFL replacement lines even after the college season. The post-draft grades themselves are not re-run.
rr "$HERE" rf_02_predraft_page.R 06_predraft_page.txt "$SITE/pre-draft/index.html"
# projected 3-year PPG for the post-draft board and 2027 mock (display column, Kyle 2026-11-23): guarded
"$HERE/run_r.sh" "$ROOT/Football2_PostDraft" pd_13_proj_ppg.R "$LOGDIR/06a_pd13.txt" || say "WARNING: pd_13 projected PPG failed, keeping last week's files (see 06a_pd13.txt)"
# Custom Mock tab (Kyle 2026-12-01, A128): the post-draft model as logits + log-pick slope for the browser; after pd_09/11/12/13.
# Published only when every pd_16 gate passes (it reproduces this week's official mock odds and Proj. PPG); else last week's file stays.
if [ -d "$SITE/custom-mock" ] && [ -f "$ROOT/Football2_PostDraft/pd_16_custom_mock_export.R" ]; then
  if "$HERE/run_r.sh" "$ROOT/Football2_PostDraft" pd_16_custom_mock_export.R "$LOGDIR/06c_pd16.txt" && grep -q "^\[PASS\] all gates passed" "$LOGDIR/06c_pd16.txt"; then
    mkdir -p "$SITE/custom-mock/data" && cp "$ROOT/Football2_PostDraft/custom_mock_model.json" "$SITE/custom-mock/data/custom_mock_model.json" && say "custom mock model published"
  else say "WARNING: pd_16 custom mock export failed a gate, keeping last week's custom_mock_model.json (see 06c_pd16.txt)"; fi
fi
"$HERE/run_r.sh" "$ROOT/Football2_PostDraft" pd_10_site_page.R "$LOGDIR/06b_postdraft_page.txt" "$SITE/post-draft/index.html" || fail "post-draft page (see 06b_postdraft_page.txt)"
cp "$DYN"/dv_rookie_board_values.csv "$SITE/pre-draft/data/rookie_board_values.csv"
# the 2027 mock grades CSV the profiles, search and Custom Mock read (data.js keys.mock): step 4a re-grades the mock weekly
# since 12-01, so publish it with the page (issue 59; before this the site copy stayed at the last manual run, 11-25)
cp "$ROOT/Football2_PostDraft/pd_post_2027_mock_grades.csv" "$SITE/post-draft/data/pd_post_2027_mock_grades.csv"

# ---------- G. output gates: nothing is committed or pushed unless every gate passes ----------
"$HERE/run_r.sh" "$HERE" rf_03_gates.R "$LOGDIR/08_gates.txt" "$LOGDIR/gates_report.csv"; GST=$?
grep "^\[" "$LOGDIR/08_gates.txt" | tee -a "$LOG"
[ "$GST" = 0 ] || fail "output gates: $(grep '^\[FAIL\]' "$LOGDIR/08_gates.txt" | sed 's/^\[FAIL\] //' | tr '\n' ';')"

# ---------- A. dated archive + biggest movers ----------
rr "$HERE" rf_04_archive.R 09_archive.txt
grep -h "archived\|movers\|snapshot\|player ids\|WARNING" "$LOGDIR/09_archive.txt" | tee -a "$LOG"
# A2. publish the newest movers file for the Dashboard's risers and fallers (site data/movers.csv; header-only until two weeks exist)
MV="$(ls -1 "$ARCH"/*_movers.csv 2>/dev/null | sort | tail -1)"
if [ -n "$MV" ]; then mkdir -p "$SITE/data" && cp "$MV" "$SITE/data/movers.csv" && say "movers published: $(basename "$MV")"; fi
# A3. publish the snapshot list (Dashboard: first snapshot date, how many weeks are stored)
[ -f "$ARCH/snapshots.json" ] && mkdir -p "$SITE/data" && cp "$ARCH/snapshots.json" "$SITE/data/snapshots.json"

# ---------- H. point-in-time value history (Kyle 2026-11-16): add this Tuesday to the 2016-onward history ----------
# The Football repo (main) is the durable store: its Trade_Values/history holds the scripts and snapshots/ (one .rds per
# Tuesday). They are copied into HIST (scripts replaced, snapshots only added), this week's snapshot is rebuilt as of today
# with the same rules as the backfill, then the track record, the per-season CSVs and the site's data/history files are
# rebuilt, and step 5b pushes the new snapshot back to the repo. Runs only once the site has the /value-history/ page.
# A failure here keeps last week's history files and does not stop the refresh.
HIST="${HIST_DIR:-$HERE/history}"; HIST_DONE=0
if [ -d "$SITE/value-history" ]; then
  mkdir -p "$HIST/snapshots" "$LOGDIR/hist_src"
  if git -C "$REPO" fetch -q origin >> "$LOG" 2>&1 && git -C "$REPO" archive origin/main Trade_Values/history | tar -x -C "$LOGDIR/hist_src" 2>> "$LOG"; then
    HSRC="$LOGDIR/hist_src/Trade_Values/history"
    cp "$HSRC"/hv_*.R "$HIST/" 2>/dev/null
    # METHOD (R32, 2026-11-29): when the repo's history was rebuilt on a new value method, replace the local snapshots,
    # EWMA state, CSVs and scores once; otherwise only add snapshots / state files that are missing locally.
    if [ -f "$HSRC/METHOD" ] && ! cmp -s "$HSRC/METHOD" "$HIST/METHOD" 2>/dev/null; then
      rm -rf "$HIST/snapshots" "$HIST/state" "$HIST/values" "$HIST/scored"; mkdir -p "$HIST/snapshots"
      cp "$HSRC"/snapshots/hv_*.rds "$HIST/snapshots/" 2>/dev/null; [ -d "$HSRC/state" ] && cp -r "$HSRC/state" "$HIST/state"
      cp "$HSRC/METHOD" "$HIST/METHOD"; say "value history: switched to method $(head -1 "$HIST/METHOD")"
    else
      cp -n "$HSRC"/snapshots/hv_*.rds "$HIST/snapshots/" 2>/dev/null
      [ -d "$HSRC/state" ] && mkdir -p "$HIST/state" && cp -rn "$HSRC/state/." "$HIST/state/" 2>/dev/null
    fi
  else say "WARNING: could not read Trade_Values/history from the Football repo; using the local copy in $HIST"; fi
fi
if [ -d "$SITE/value-history" ] && [ -f "$HIST/hv_01_snapshot.R" ]; then
  HWK="$(grep -o 'week[0-9]*' <<<"$(ls -1 "$ARCH"/*_dynasty.csv 2>/dev/null | sort | tail -1)" | tail -1 | tr -dc 0-9)"
  HWK="$((10#${HWK:-0}))"
  if [ "$HWK" -gt 0 ] && "$HERE/run_r.sh" "$DYN" "$HIST/hv_01_snapshot.R" "$LOGDIR/10_history_snapshot.txt" 2026 "$HWK" "$HIST/snapshots" \
     && "$HERE/run_r.sh" "$DYN" "$HIST/hv_02_track_record.R" "$LOGDIR/10b_history_score.txt" "$HIST/snapshots" "$HIST/scored" \
     && "$HERE/run_r.sh" "$DYN" "$HIST/hv_04_export_csv.R" "$LOGDIR/10c_history_csv.txt" "$HIST/snapshots" "$HIST/values" \
     && "$HERE/run_r.sh" "$DYN" "$HIST/hv_03_site_data.R" "$LOGDIR/10d_history_site.txt" "$HIST/snapshots" "$HIST/scored" "$SITE"; then
    HIST_DONE=1; say "value history: added 2026 week $HWK ($(ls -1 "$HIST/snapshots"/hv_*.rds | wc -l) snapshots)"
  else
    say "WARNING: value history step failed (see $LOGDIR/10*_history_*.txt); last week's history files kept"
    git -C "$SITE" checkout -q -- data/history 2>/dev/null
  fi
else say "value history skipped (no value-history page on the site yet, or no $HIST/hv_01_snapshot.R)"; fi

# ---------- H2. veteran next-season tier odds (UX spec M4, Kyle 2026-11-29; Football A117, R63) ----------
# dv_16 reads this week's dynasty snapshot (the history CSV just written; last week's if the history step failed) and the
# fitted model vt_model.json (dv_16a, refit once a year after the season), and writes trade-values/data/vt.js. Its gate
# (rows sum to 1, no top-5 player under 30% Elite + Starter) or any failure keeps last week's vt.js; the refresh goes on.
VTV="$(ls -1 "$HIST"/values/values_20*.csv 2>/dev/null | sort | tail -1)"
if [ -f "$DYN/dv_16_vet_tier_odds.R" ] && [ -f "$DYN/vt_model.json" ] && [ -n "$VTV" ]; then
  if "$HERE/run_r.sh" "$DYN" dv_16_vet_tier_odds.R "$LOGDIR/10e_vet_tier_odds.txt" "$VTV" "$SITE"; then say "veteran tier odds: $(grep -m1 '^wrote vt.js' "$LOGDIR/10e_vet_tier_odds.txt")"
  else say "WARNING: veteran tier odds failed or failed the gate (see 10e_vet_tier_odds.txt); last week's vt.js kept"
    git -C "$SITE" checkout -q -- trade-values/data/vt.js 2>/dev/null; fi
else say "veteran tier odds skipped (no dv_16_vet_tier_odds.R / vt_model.json in $DYN, or no history CSV)"; fi

# ---------- H3. homepage snapshot (UX spec M8, A120): top 5 rows of each "What changed this week" tab into index.html ----------
# Runs after the movers, grade and value files are in $SITE. A failure restores index.html and the refresh goes on.
if [ -f "$HERE/rf_05_home_snapshot.R" ]; then
  if "$HERE/run_r.sh" "$HERE" rf_05_home_snapshot.R "$LOGDIR/10f_home_snapshot.txt" "$SITE"; then say "homepage snapshot: $(tail -1 "$LOGDIR/10f_home_snapshot.txt")"
  else say "WARNING: homepage snapshot failed (see 10f_home_snapshot.txt); index.html unchanged"; git -C "$SITE" checkout -q -- index.html 2>/dev/null; fi
fi

# ---------- 4c. Market Check "Trade market" source (tm_weekly.sh in Football2/research/dd_trades runs at 5 AM) ----------
DDT="$ROOT/Football2/research/dd_trades"; TM_DONE=0
if [ -f "$DDT/out/tm.js" ] && [ -d "$SITE/value-research/data" ]; then
  if ! cmp -s "$DDT/out/tm.js" "$SITE/value-research/data/tm.js"; then cp "$DDT/out/tm.js" "$SITE/value-research/data/tm.js"; TM_DONE=1
    say "trade market: new tm.js ($(grep -o '"asof":"[0-9-]*"' "$DDT/out/tm.js"))"
  else say "trade market: tm.js unchanged (weekly fit not newer)"; fi
  grep -q '^OK' "$DDT/logs/tm_last_status.txt" 2>/dev/null || say "WARNING: last trade-market run did not finish OK (see $DDT/logs); last good tm.js kept"
else say "trade market skipped (no $DDT/out/tm.js)"; fi
# 4d. Trade Calculator trade-type adjustment, refit weekly by tm_08 (R30, Kyle 2026-11-29)
if [ -f "$DDT/out/ta_fit.js" ] && [ -d "$SITE/trade-calculator" ]; then mkdir -p "$SITE/trade-calculator/data"
  if ! cmp -s "$DDT/out/ta_fit.js" "$SITE/trade-calculator/data/ta_fit.js"; then cp "$DDT/out/ta_fit.js" "$SITE/trade-calculator/data/ta_fit.js"
    say "trade-type adjustment: new ta_fit.js ($(grep -o '"asof":"[0-9-]*"' "$DDT/out/ta_fit.js"))"
  else say "trade-type adjustment: ta_fit.js unchanged"; fi
else say "trade-type adjustment skipped (no $DDT/out/ta_fit.js)"; fi

# ---------- 5a. publish the site ----------
cd "$SITE"
[ -e dynasty ] && fail "a dynasty/ folder is on the site; it must stay unpublished. Nothing pushed."
git add trade-values trade-calculator/data pre-draft post-draft custom-mock/data value-research data index.html   # index.html: homepage snapshot (H3); value-research/data/tm.js: Trade market (step 4c); value-research/data/dd.js: Dynasty Daddy snapshot (dv_14, run by dv_12); data/movers.csv: Dashboard
WK="$(grep -o 'through week [0-9]*' "$SITE/trade-values/index.html" | head -1)"
WHAT=""; [ "$PRE_DONE" = 1 ] && WHAT=" and 2027 pre-draft grades"
if git diff --cached --quiet; then say "site: no changes"
else git commit -q -m "Weekly refresh: trade values$WHAT, 2026 stats $WK" >> "$LOG" 2>&1 || fail "site commit"; fi
if [ -n "$(git rev-list "origin/$SITE_BRANCH"..HEAD)" ]; then
  if [ -z "${NO_PUSH:-}" ]; then git push -q origin "$SITE_BRANCH" >> "$LOG" 2>&1 || fail "site push"; say "site pushed: $(git log -1 --format=%h)"
  else say "site committed locally, not pushed (NO_PUSH)"; fi
fi

# ---------- 5b. Football repo, through a temporary worktree (other work may have the checkout on another branch) ----------
cd "$REPO" || fail "no Football_repo"
git fetch -q origin >> "$LOG" 2>&1 || fail "git fetch Football"
BASE="origin/main"
if [ "$FOOTBALL_BRANCH" != "main" ] && git rev-parse -q --verify "origin/$FOOTBALL_BRANCH" >/dev/null \
   && ! git merge-base --is-ancestor "origin/$FOOTBALL_BRANCH" origin/main; then BASE="origin/$FOOTBALL_BRANCH"; fi
WT="$(mktemp -d)/football_wt"
git worktree add -q --detach "$WT" "$BASE" >> "$LOG" 2>&1 || fail "worktree"
cleanup_wt() { cd "$REPO"; git worktree remove --force "$WT" >/dev/null 2>&1; }
mkdir -p "$WT/Trade_Values/weekly_refresh" "$WT/Trade_Values/archive"
if [ "$HIST_DONE" = 1 ]; then mkdir -p "$WT/Trade_Values/history/values" "$WT/Trade_Values/history/snapshots"
  cp "$HIST"/values/values_*.csv "$WT/Trade_Values/history/values/"; cp "$HIST"/snapshots/hv_*.rds "$WT/Trade_Values/history/snapshots/"
  cp "$HIST"/scored/hv_track_record_by_snapshot.csv "$HIST"/scored/hv_track_record_summary.csv "$WT/Trade_Values/history/"
  [ -d "$HIST/state" ] && mkdir -p "$WT/Trade_Values/history/state" && cp -r "$HIST/state/." "$WT/Trade_Values/history/state/"; fi   # EWMA state of the history (R32)
cp "$DYN"/dv_common.R "$DYN"/dv_10_ros_value.R "$DYN"/dv_11_dynasty_v4.R "$DYN"/dv_12_trade_values_page.R "$DYN"/dv_14_value_research_data.R "$DYN"/tv_page_template.html \
   "$DYN"/dv_ros_2026_board.csv "$DYN"/dv_v4_board.csv "$DYN"/dv_v4_backtest.csv "$DYN"/dv_ros_backtest_parts.csv \
   "$DYN"/dv_ros_backtest_value.csv "$DYN"/dv_ros_credibility_k.csv "$DYN"/dv_13_league_presets.R "$DYN"/dv_league_backtest.csv \
   "$DYN"/dv_scoring_backtest.csv "$DYN"/dv_anchor_check.csv "$DYN"/dv_rookie_board_values.csv "$WT/Trade_Values/"
cp "$DYN"/rl_00_pull_role_data.R "$DYN"/rl_01_role_build.R "$DYN"/rl_common.R "$DYN"/rl_dv10.R "$DYN"/rl_dv11_ext.R "$DYN"/rl_dv11_qb.R \
   "$DYN"/dv_15_board_value_check.R "$DYN"/dv_15_check.js "$WT/Trade_Values/" 2>/dev/null
cp "$DYN"/dv_12b_credibility.R "$DYN"/dv_16_vet_tier_odds.R "$DYN"/dv_16a_vet_tier_fit.R "$DYN"/vt_model.json "$WT/Trade_Values/" 2>/dev/null   # veteran tier odds (A117)
cp "$ARCH"/*.csv "$ARCH"/snapshots.json "$WT/Trade_Values/archive/" 2>/dev/null
if [ "$TM_DONE" = 1 ]; then mkdir -p "$WT/Trade_Market/out"   # aggregates only (no league ids); raw trades never leave the PC
  cp "$DDT"/out/dynasty_add4_*.csv "$WT/Trade_Market/out/" 2>/dev/null
  cp "$DDT"/tm_weekly.sh "$DDT"/tm_weekly.cmd "$DDT"/tm_01_pull_dd_trades.R "$DDT"/tm_04_additive_calibrated.R "$DDT"/tm_07_site_data.R "$DDT"/tm_08_trade_adjust.R "$WT/Trade_Market/" 2>/dev/null; fi
cp "$HERE"/refresh.sh "$HERE"/run_r.sh "$HERE"/rf_01_pull_nfl.R "$HERE"/rf_02_predraft_page.R "$HERE"/rf_03_gates.R "$HERE"/rf_04_archive.R "$HERE"/rf_05_home_snapshot.R \
   "$HERE"/rf_gate_limits.csv "$HERE"/run_weekly.cmd "$HERE"/README.md "$WT/Trade_Values/weekly_refresh/" 2>/dev/null
if [ "$PRE_DONE" = 1 ]; then
  cp "$PRE"/pd_player_grades.csv "$PRE"/pd_grade_validation.csv "$PRE"/pd_grade_vs_pick.csv "$PRE"/pd_grade_by_round.csv \
     "$PRE"/pd_grade_scale.csv "$PRE"/pd_player_probs_drafted.csv "$PRE"/pd_drafted_calibration.csv "$PRE"/pd_drafted_calibration_check.csv \
     "$PRE"/pd_drafted_calibration_bins.csv "$WT/PreDraft_Model/"
  cp "$PRE"/pd_QB_shap_prospects.csv "$PRE"/pd_RB_shap_prospects.csv "$PRE"/pd_WR_shap_prospects.csv "$PRE"/pd_TE_shap_prospects.csv \
     "$PRE"/pd_pool.rds "$WT/PreDraft_Model/" 2>/dev/null
  if [ "$MOCK_DONE" = 1 ]; then   # 4a outputs (mock, best/worst, mixed board) so the repo matches what priced the picks
    cp "$POST"/pd_post_2027_mock_*.csv "$POST"/pd_post_player_grades.csv "$POST"/pd_mixed_model_fit.csv "$POST"/pd_mock_range_udfa_rates.csv \
       "$POST"/pd_post_grade_validation.csv "$POST"/pd_post_grade_by_round.csv "$POST"/pd_post_grade_vs_pick.csv "$POST"/pd_post_grade_scale.csv \
       "$POST"/pd_post_proj_ppg.csv "$WT/PostDraft_Model/" 2>/dev/null; fi
  "$HERE/run_r.sh" "$HERE" rf_02_predraft_page.R "$LOGDIR/07_repo_page.txt" "$WT/PreDraft_Model/pd_player_grades.html" || { cleanup_wt; fail "repo pre-draft page"; }
fi
cd "$WT"
KEY="$(sed -n 's/^CFBD_API_KEY=//p' "$ROOT/.Renviron" | tr -d '\r\n"')"
if [ -n "$KEY" ] && git grep -q -I -F "$KEY" -- . ; then cleanup_wt; fail "CFBD key found in repo files; nothing pushed"; fi
[ "$TM_DONE" = 1 ] && git add -A Trade_Market
git add -A Trade_Values PreDraft_Model
[ "$MOCK_DONE" = 1 ] && git add PostDraft_Model/*.csv
if git diff --cached --quiet; then say "Football repo: no changes"
else
  git -c user.name="Kyle" -c user.email="329119484+kylejoe05-ai@users.noreply.github.com" commit -q \
    -m "Weekly refresh: trade values$WHAT, 2026 stats $WK" >> "$LOG" 2>&1 || { cleanup_wt; fail "Football commit"; }
  if [ -z "${NO_PUSH:-}" ]; then
    git push -q origin "HEAD:refs/heads/$FOOTBALL_BRANCH" >> "$LOG" 2>&1 || { cleanup_wt; fail "Football push"; }
    say "Football pushed to $FOOTBALL_BRANCH: $(git log -1 --format=%h)"
    if [ "$FOOTBALL_BRANCH" != "main" ]; then     # one open PR for the branch; later weeks just add commits to it
      TOKEN="$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | sed -n 's/^password=//p')"
      API="https://api.github.com/repos/KyleMSchyma/Football/pulls"
      if ! curl -s -H "Authorization: token $TOKEN" "$API?state=open&head=KyleMSchyma:$FOOTBALL_BRANCH" | grep -q '"number"'; then
        curl -s -H "Authorization: token $TOKEN" -X POST "$API" -d "{\"title\":\"Weekly refresh: 2026 trade values and pre-draft grades\",\"head\":\"$FOOTBALL_BRANCH\",\"base\":\"main\",\"body\":\"Automatic weekly refresh from Kyle's PC (Weekly_Refresh/refresh.sh). Each Tuesday through Week 18 adds a commit with updated trade values (Trade_Values/) and, during the college season, updated 2027 pre-draft grades (PreDraft_Model/). Merge whenever you like; the next run starts a new PR.\"}" \
          | grep -o '"html_url": *"[^"]*pull[^"]*"' | head -1 | tee -a "$LOG"
      fi
    fi
  else say "Football committed in worktree only (NO_PUSH)"; fi
fi
cleanup_wt

echo "OK $STAMP: $WK" > "$HERE/logs/last_status.txt"
say "done"
