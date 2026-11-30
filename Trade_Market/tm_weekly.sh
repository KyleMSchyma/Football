#!/usr/bin/env bash
# =============================================================================
# tm_weekly.sh: weekly update of the Market Check "Trade market" source (Kyle 2026-11-23: "I want the trade data
# updated weekly"). Runs on Kyle's PC before the Tuesday refresh (Task Scheduler: Tuesday 5:00 AM, tm_weekly.cmd).
#   1. tm_01: pull the newest week(s) of dynasty trades from the Dynasty Daddy Trade Database (finished weeks skipped)
#   2. tm_04: refit dynasty on 1-for-1, 1-for-2, 2-for-2, 2-for-3 trades (about 1.5 h, one core)
#   3. tm_07 (R; the PC has no Python): write out/tm.js (the page data). refresh.sh copies it to the site and the aggregates to the Football repo.
#   4. tm_08 (R30, Kyle 2026-11-29): refit the Trade Calculator's trade-type adjustment on the last 42 days -> out/ta_fit.js
#      (needs the Value History values, Weekly_Refresh/history/values/values_2026.csv). A failure here keeps last week's file.
# Raw trades (with league ids) stay in dd_trades/raw and are never copied anywhere.
# Folder: <project root>/Football2/research/dd_trades (E:/Claude on Kyle's PC since 2026-11-25; scripts copied there). Log: logs/tm_<date>.txt; status: logs/tm_last_status.txt
# =============================================================================
set -u
export PATH="/c/Program Files/R/R-4.6.1/bin:$PATH"   # Rscript is not on Git Bash's PATH on Kyle's PC
DDT="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$DDT/../../.." && pwd)"            # project root (E:/Claude)
SITE="${SITE_DIR:-$ROOT/ProspectActuary}"
mkdir -p "$DDT/logs"; LOG="$DDT/logs/tm_$(date +%Y-%m-%d_%H%M).txt"
say() { echo "$(date +%H:%M:%S) $*" | tee -a "$LOG"; }
fail() { say "FAILED: $*"; echo "FAILED $(date +%F) $*" > "$DDT/logs/tm_last_status.txt"; exit 1; }
cd "$DDT"; export TM_ROOT="$(cygpath -m "$DDT" 2>/dev/null || echo "$DDT")"   # the R scripts read and write raw/ and out/ here
say "pull"; TM_TYPES=Dynasty Rscript tm_01_pull_dd_trades.R >> "$LOG" 2>&1 || fail "tm_01 pull"
say "fit";  TM_SHAPES=1-1,1-2,2-2,2-3 TM_TAG=add4 Rscript tm_04_additive_calibrated.R dynasty >> "$LOG" 2>&1 || fail "tm_04 fit"
say "site data"
Rscript tm_07_site_data.R "$DDT/out" "$SITE/data/sleeper_ids.json" "$DDT/out/tm.js" >> "$LOG" 2>&1 || fail "tm_07 site data"
say "trade-type adjustment refit"
HV_VALUES="${HV_VALUES:-$ROOT/Weekly_Refresh/history/values/values_2026.csv}"
if [ -f "$HV_VALUES" ]; then
  Rscript tm_08_trade_adjust.R "$DDT/raw" "$HV_VALUES" "$SITE/data/sleeper_ids.json" "$DDT/out/ta_fit.js" >> "$LOG" 2>&1 \
    || say "WARNING: tm_08 trade-type refit failed; the site keeps last week's ta_fit.js (or the frozen fit)"
else say "WARNING: no $HV_VALUES; trade-type refit skipped"; fi
echo "OK $(date +%F)" > "$DDT/logs/tm_last_status.txt"; say "done"
