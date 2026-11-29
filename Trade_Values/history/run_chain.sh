#!/usr/bin/env bash
# One season of the history, every week in order (the EWMA state in OUT/state/<S>/ is per season, so week W needs week W-1).
#   bash run_chain.sh DYN_DIR OUT_DIR S LAST_WEEK
# Skips weeks whose snapshot exists. Stops the season at the first failure (later weeks would smooth against a gap).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; DYN="$1"; OUT="$2"; S="$3"; LAST="$4"
mkdir -p "$OUT/snapshots" "$OUT/logs"; cd "$DYN"
for w in $(seq 1 "$LAST"); do
  f=$(printf "%s/snapshots/hv_%d_w%02d.rds" "$OUT" "$S" "$w"); [ -f "$f" ] && continue
  Rscript "$HERE/hv_01_snapshot.R" "$S" "$w" "$OUT/snapshots" >> "$OUT/logs/chain_$S.log" 2>> "$OUT/logs/err_$S.log" \
    || { echo "FAILED $S $w"; exit 1; }
done
echo "$S done"
