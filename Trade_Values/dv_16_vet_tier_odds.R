# =============================================================================
# Veteran next-season tier odds, step 2 of 2: WEEKLY (UX spec M4, Kyle approved 2026-11-29; RESEARCH_HANDOFF A117, R63)
#
# For every NFL player in this week's dynasty snapshot (history/values/values_<season>.csv, written by hv_04 in the refresh),
# the odds of an Elite / Starter / Flex / Bench finish NEXT season, from the model fitted by dv_16a_vet_tier_fit.R
# (vt_model.json): 0.5 x recalibrated engine simulation + 0.5 x last-finish table.
# Mid-season the inputs are scaled to a full season: games this season x 17 / team games so far (games band), and the
# finish band is this season's rank by points so far at the position.
# Gate (a failure keeps last week's file): every row sums to 1 and no top-5 player by value has Elite + Starter under 30%.
#
# Output : <site>/trade-values/data/vt.js  ->  window.TVT = {asof, season, week, fit, r: {gsis: [name, pos, E, S, F, B]}}
#          read by shared/horizon.js (profiles, search, calculator package odds).
# Run    : Rscript dv_16_vet_tier_odds.R <values_<season>.csv> <site root>      (working directory = folder with vt_model.json)
# =============================================================================
suppressMessages(library(jsonlite))
a <- commandArgs(TRUE); vfile <- a[1]; site <- if (length(a) >= 2) a[2] else "../ProspectActuary"
M <- fromJSON("vt_model.json", simplifyVector = FALSE)
TI <- lapply(M$tiers, unlist); POS <- names(TI)
set.seed(20261130)
d <- read.csv(vfile, stringsAsFactors = FALSE)
season <- max(d$season); d <- d[d$format == "dynasty", ]; wk <- max(d$week); d <- d[d$week == wk & d$pos %in% POS, ]
glen <- function(s) ifelse(s < 2021, 16, 17); target <- season + 1
full <- max(d$games, na.rm = TRUE)                                      # team games so far (an every-week starter)
scale <- if (full > 0 && full < glen(season)) glen(season) / full else 1
d$games[is.na(d$games)] <- 0; d$ppg[is.na(d$ppg)] <- 0
d$pts <- d$games * d$ppg
d <- d[order(d$pos, -d$pts), ]; d$rk <- ave(d$pts, d$pos, FUN = seq_along); d$rk[d$pts <= 0] <- NA
d <- d[!is.na(d$ppg_next), ]
tier_of <- function(rk, p) { T <- TI[[p]]; if (is.na(rk)) 3 else if (rk <= T[1]) 0 else if (rk <= T[2]) 1 else if (rk <= T[3]) 2 else 3 }
fb <- mapply(function(rk, p) { if (is.na(rk)) return("none"); t <- tier_of(rk, p)
  if (t < 3) c("E", "S", "F")[t + 1] else if (rk <= TI[[p]][3] * 1.5) "near" else "deep" }, d$rk, d$pos)
ge <- d$games * scale
gb <- ifelse(ge <= 5, "0-5", ifelse(ge <= 11, "6-11", "12+"))
ab <- ifelse(!is.na(d$age) & d$age >= 30, "30+", ifelse(!is.na(d$age) & d$age >= 26, "26-29", "<26"))
lg <- function(p) { p <- pmin(pmax(p, 1e-4), 1 - 1e-4); log(p / (1 - p)) }
N <- 4000
P <- t(vapply(seq_len(nrow(d)), function(i) { p <- d$pos[i]
  pp <- unlist(M$pools[[paste(p, gb[i], ab[i], sep = "|")]]); if (length(pp) < 30) pp <- unlist(M$pools[[paste(p, gb[i], sep = "|")]])
  if (!length(pp)) pp <- unlist(M$pools[[p]])
  g <- round(sample(pp, N, TRUE) * glen(target)); pts <- g * pmax(0, rnorm(N, d$ppg_next[i], M$sd[[p]])); L <- unlist(M$lines[[p]])
  A <- c(mean(pts >= L[1]), mean(pts >= L[2]), mean(pts >= L[3]))
  A <- cummax(sapply(1:3, function(j) { co <- unlist(M$recal[[j]]); plogis(co[1] + co[2] * lg(A[j])) }))
  v <- M$last_finish[[paste(p, fb[i], sep = "|")]]; if (is.null(v)) v <- M$base[[p]]; v <- unlist(v); B <- cumsum(v / sum(v))[1:3]
  c <- M$blend_weight * A + (1 - M$blend_weight) * B
  c(c[1], c[2] - c[1], c[3] - c[2], 1 - c[3]) }, numeric(4)))
P <- round(pmax(P, 0), 3)
# ---- gate ----
ok <- TRUE
if (any(abs(rowSums(P) - 1) > 0.005)) { ok <- FALSE; cat("GATE FAIL: a row does not sum to 1\n") }
top <- order(-d$value_100k)[1:min(5, nrow(d))]
low <- top[P[top, 1] + P[top, 2] < 0.30]
if (length(low)) { ok <- FALSE; cat("GATE FAIL: top-5 player under 30% Elite + Starter:", paste(d$name[low], collapse = ", "), "\n") }
if (nrow(d) < 200) { ok <- FALSE; cat("GATE FAIL: only", nrow(d), "players\n") }
if (!ok) { cat("vt.js NOT written; last week's file kept\n"); quit(status = 1) }
r <- setNames(lapply(seq_len(nrow(d)), function(i) list(d$name[i], d$pos[i], P[i, 1], P[i, 2], P[i, 3], P[i, 4])), d$player_id)
js <- toJSON(list(asof = sprintf("%d week %d snapshot", season, wk), season = target, week = wk, fit = M$fit_date, r = r), auto_unbox = TRUE, digits = NA)
dir.create(file.path(site, "trade-values", "data"), recursive = TRUE, showWarnings = FALSE)
writeLines(paste0("window.TVT = ", gsub("</", "<\\/", js, fixed = TRUE), ";"), file.path(site, "trade-values", "data", "vt.js"), useBytes = TRUE)
cat(sprintf("wrote vt.js: %d players, %d week %d -> %d odds (games scale %.2f)\n", nrow(d), season, wk, target, scale))
o <- order(-d$value_100k)[1:12]
print(data.frame(name = d$name[o], pos = d$pos[o], elite = P[o, 1], starter = P[o, 2], flex = P[o, 3], bench = P[o, 4]), row.names = FALSE)
