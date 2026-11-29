#!/usr/bin/env bash
# run_r.sh <folder> <script.R> <logfile> [args...]: runs Rscript in <folder> with Kyle's .Renviron (CFBD key)
RENV="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/.Renviron"   # CFBD key in the project root (E:/Claude/.Renviron since 2026-11-29; was C:/Users/kylem/Documents/.Renviron)
[ -f "$RENV" ] || RENV="C:/Users/kylem/Documents/.Renviron"; RENV="$(cygpath -m "$RENV" 2>/dev/null || echo "$RENV")"
dir="$1"; script="$2"; log="$3"; shift 3
cd "$dir" && R_ENVIRON_USER="$RENV" "/c/Program Files/R/R-4.6.1/bin/Rscript.exe" "$script" "$@" > "$log" 2>&1
