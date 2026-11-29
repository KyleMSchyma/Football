#!/usr/bin/env bash
# Point-in-time value history: every snapshot, then the track record and the site files.
#   bash run_backfill.sh DYN_DIR OUT_DIR [SITE_DIR] [JOBS]
# DYN_DIR = the dynasty model folder (Football2_Dynasty); OUT_DIR gets snapshots/, state/, scored/, values/.
# Seasons run in parallel (JOBS at a time); the weeks of a season run in order (run_chain.sh), because each week's EWMA
# smoothing reads the previous week's state in OUT_DIR/state/<season>/. A full rebuild needs an empty OUT_DIR/state.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; DYN="$1"; OUT="$2"; SITE="${3:-}"; JOBS="${4:-4}"
mkdir -p "$OUT/snapshots" "$OUT/state" "$OUT/scored" "$OUT/values" "$OUT/logs"
LAST_WK=$(cd "$DYN" && Rscript -e 'x <- readRDS("nfl_weekly_2026.rds"); cat(max(x$week[x$season_type == "REG"]))')
{ for s in $(seq 2016 2025); do echo "$s $([ "$s" -ge 2021 ] && echo 18 || echo 17)"; done; echo "2026 $LAST_WK"; } > "$OUT/jobs.txt"
xargs -P "$JOBS" -L1 sh -c 'bash "'"$HERE"'/run_chain.sh" "'"$DYN"'" "'"$OUT"'" $0 $1' < "$OUT/jobs.txt"
cd "$DYN"
Rscript "$HERE/hv_02_track_record.R" "$OUT/snapshots" "$OUT/scored"
Rscript "$HERE/hv_04_export_csv.R" "$OUT/snapshots" "$OUT/values"
[ -n "$SITE" ] && Rscript "$HERE/hv_03_site_data.R" "$OUT/snapshots" "$OUT/scored" "$SITE"
echo "done"
