#!/usr/bin/env bash
# one scoring variant x one season, weeks in order (own EWMA state chain)
V="$1"; PPR="$2"; TE="$3"; PTD="$4"; FD="$5"; S_="$6"; LAST="$7"
R="/c/Users/kylem/Documents/R Studio/Football2/research/history_rebuild/scoring"; RS="/c/Program Files/R/R-4.6.1/bin/Rscript.exe"
cd "/c/Users/kylem/Documents/R Studio/Football2_Dynasty"
for w in $(seq 1 "$LAST"); do
  f=$(printf "%s/snapshots/%s/hv_%d_w%02d.rds" "$R" "$V" "$S_" "$w"); [ -f "$f" ] && continue
  "$RS" "$R/scripts/sc_snapshot.R" "$S_" "$w" "$R/snapshots/$V" "$R/state/$V/$S_" "$PPR" "$TE" "$PTD" "$FD" >> "$R/logs/chain_${V}_$S_.log" 2>> "$R/logs/err_${V}_$S_.log" \
    || { echo "FAILED $V $S_ $w" >> "$R/logs/failed.txt"; exit 1; }
done
echo "$V $S_ done $(date +%T)" >> "$R/logs/done.txt"
