#!/bin/bash
# Runs every backtest in sequence (each fit already uses 4 cores; ~3 min per pre-draft fit). Skips finished runs.
cd "$(dirname "$0")"
export HB_ITER=${HB_ITER:-600}
run() { [ -f out/hb_$1_$2_$3_oof.csv ] || Rscript hb_01_backtest.R $1 $2 $3 > logs/hb_$1_$2_$3.log 2>&1; }
for v in partial1 complete nopool partial; do run post Rolling $v; done
for v in partial1 complete nopool partial; do run pre Rolling $v; done
for v in partial1 complete nopool partial; do run post LOCO $v; done
for v in partial1 complete nopool partial; do run pre LOCO $v; done
echo ALLDONE
