#!/bin/bash
# Run from a COPY of the PreDraft folder (PC: E:\Claude\Football2_PreDraft_soph) holding these so_*.R files.
# Uses only cached data (no API pulls). Outputs and logs go to ./soph_out/.
set -e
mkdir -p soph_out
Rscript so_01_build.R > soph_out/so_01_log.txt 2>&1
for p in QB RB WR TE; do Rscript so_02_backtest.R $p > soph_out/so_02_${p}_log.txt 2>&1 & done
wait
Rscript so_03_board.R > soph_out/so_03_log.txt 2>&1
Rscript so_03b_no_transfer.R > soph_out/so_03b_log.txt 2>&1   # PC addition: sensitivity board without `transferred`
echo ALLDONE
