# =============================================================================
# Credibility weights for the site (UX spec M4, Kyle 2026-11-29 "Do M4 now"; RESEARCH_HANDOFF A119)
# Each player's credible PPG = Z x 2026 PPG + (1 - Z) x history, Z = n / (n + k1) (Buhlmann form, dv_10); the history part
# is itself last-3-seasons PPG blended toward a draft-slot prior with weight g / (g + k2). This exports, per player, the
# numbers behind that blend so profiles can show "how much this season counts": Z, 2026 games and PPG, past games and PPG,
# credible PPG. Reference league (12-team SF full PPR, no flex): Z depends only on games, the PPGs on the scoring.
# Input : dv_ros_2026_board.csv, dv_ros_credibility_k.csv (dv_10, run by dv_13)
# Output: <site>/trade-values/data/cred.js -> window.TVC = {asof, k: {pos: [k1, k2]}, c: [...], r: {gsis: [...]}}
# Run   : Rscript dv_12b_credibility.R <site root>   (after dv_12 in the weekly refresh; a failure keeps last week's file)
# =============================================================================
a <- commandArgs(TRUE); site <- if (length(a)) a[1] else "../ProspectActuary"
suppressMessages(library(jsonlite))
b <- read.csv("dv_ros_2026_board.csv", stringsAsFactors = FALSE)
K <- read.csv("dv_ros_credibility_k.csv", stringsAsFactors = FALSE)
b <- b[!is.na(b$player_id) & b$player_id != "" & !is.na(b$Z_2026), ]
stopifnot(nrow(b) >= 200, all(b$Z_2026 >= 0 & b$Z_2026 <= 1))
r <- setNames(lapply(seq_len(nrow(b)), function(i) list(round(b$Z_2026[i], 2), b$games_2026[i], b$hist_games[i],
  round(b$ppg_2026[i], 2), if (is.na(b$hist_ppg[i])) NULL else round(b$hist_ppg[i], 2), round(b$credible_ppg[i], 2))), b$player_id)
k <- setNames(lapply(seq_len(nrow(K)), function(i) round(c(K$k1[i], K$k2[i]), 2)), K$pos)
js <- toJSON(list(asof = format(Sys.Date()), k = k, c = c("Z", "games_2026", "hist_games", "ppg_2026", "hist_ppg", "credible_ppg"), r = r),
             auto_unbox = TRUE, digits = NA, null = "null")
dir.create(file.path(site, "trade-values", "data"), recursive = TRUE, showWarnings = FALSE)
writeLines(paste0("window.TVC = ", js, ";"), file.path(site, "trade-values", "data", "cred.js"), useBytes = TRUE)
cat("wrote cred.js:", nrow(b), "players; k1 =", paste(K$pos, round(K$k1, 1), collapse = ", "), "\n")
