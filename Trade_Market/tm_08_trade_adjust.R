# =============================================================================
# tm_08_trade_adjust.R: weekly refit of the Trade Calculator's trade-type adjustment (Kyle 2026-11-29, R30).
# Same model as shared/trade-adjust.js and Trade_Values/research/trade_adjustment/ta_01_fit_market.py (system ADD):
#   side 1 = the side with the single best asset; type = n1 v n2 (1-3 a side, 1-for-1 never adjusted);
#   g = ln(best1 / best2); r = ln(sum1 / sum2) on OUR point-in-time dynasty raw values; real trades are taken as fair, so
#   adj(type, g) = a + b g + c g^2 = -E[r | type, g], fitted per type with a Huber loss (delta 0.5); g_max = 95th pct of g.
# Window: the last 42 days of trades (ta_06 backtest 11-29: last 6 weeks 0.1899 vs frozen 0.1911 holdout error, expanding
#   0.1901, half-life 21 d 0.1901). Guards: a type with fewer than MIN_N trades, or whose new curve moves more than 0.35
#   (log) from the frozen 11-24 fit at any g in its range, is left out and the page keeps the frozen numbers for it.
# Scope (as the research): dynasty, superflex, 10-14 teams, 0.5/1 PPR, TE premium <= 1, no best ball, 6-14 starters,
#   players only (any pick or unmapped asset drops the trade). Raw trades (with league ids) are read here and never written.
# Usage: Rscript tm_08_trade_adjust.R <raw_dir> <values_2026.csv> <sleeper_ids.json> <dest ta_fit.js>
# Run by tm_weekly.sh after tm_07; refresh.sh copies out/ta_fit.js to the site's trade-calculator/data/ta_fit.js.
# =============================================================================
suppressMessages(library(jsonlite))
a <- commandArgs(TRUE); RAW <- a[1]; VALS <- a[2]; SLID <- a[3]; DEST <- a[4]
WINDOW_D <- 42; MIN_N <- 200; MAX_MOVE <- 0.35; EPS <- 0.5
FROZEN <- list("1v2" = c(0.30370636, -0.89416928, -0.01887787, 1.853), "1v3" = c(0.46886815, -0.82676742, -0.02292916, 1.862),
               "2v1" = c(-0.30022622, -0.94660735, -0.01064944, 1.783), "2v2" = c(-0.00616422, -0.71971167, -0.07587482, 1.480),
               "2v3" = c(0.14040998, -0.62076633, -0.07936280, 1.411), "3v1" = c(-0.47208060, -0.92075280, -0.02942676, 1.724),
               "3v2" = c(-0.16150054, -0.68431486, -0.09212458, 1.272), "3v3" = c(-0.02496583, -0.51690607, -0.13628551, 1.232))
norm <- function(s) { s <- tolower(iconv(s, "UTF-8", "ASCII//TRANSLIT")); s <- gsub("\\b(jr|sr|ii|iii|iv|v)\\b\\.?", "", s); gsub("[^a-z]", "", s) }
fs <- sort(list.files(RAW, pattern = "^dynasty_.*\\.rds$", full.names = TRUE))
D <- do.call(rbind, lapply(fs, function(f) { x <- readRDS(f); x[, c("transaction_id", "date", "sf", "teams", "ppr", "tep", "bestball", "starters", "sidea", "sideb")] }))
D <- D[!duplicated(D$transaction_id), ]
D$when <- as.POSIXct(substr(D$date, 1, 19), format = "%Y-%m-%dT%H:%M:%S", tz = "UTC")
if (all(is.na(D$when))) D$when <- as.POSIXct(substr(D$date, 1, 19), tz = "UTC")
END <- max(D$when, na.rm = TRUE); START <- END - WINDOW_D * 86400
D <- D[!is.na(D$when) & D$when > START & D$sf & D$teams %in% c(10, 12, 14) & D$ppr %in% c(0.5, 1) & D$tep <= 1 & !D$bestball &
       D$starters >= 6 & D$starters <= 14, ]
m <- fromJSON(SLID)$m; sl <- vapply(m, function(x) { p <- strsplit(x, "|", fixed = TRUE)[[1]]; paste0(norm(p[1]), "|", p[2]) }, "")
V <- read.csv(VALS, stringsAsFactors = FALSE); V <- V[V$format == "dynasty", ]; V$key <- paste0(norm(V$name), "|", V$pos)
dates <- sort(unique(V$date)); VL <- lapply(split(V, V$date), function(g) setNames(g$value, g$key))
rows <- list()
for (i in seq_len(nrow(D))) {
  A <- strsplit(D$sidea[i], "|", fixed = TRUE)[[1]]; B <- strsplit(D$sideb[i], "|", fixed = TRUE)[[1]]
  if (length(A) < 1 || length(A) > 3 || length(B) < 1 || length(B) > 3 || !all(c(A, B) %in% names(sl))) next
  sn <- dates[dates <= format(D$when[i], "%Y-%m-%d")]; if (!length(sn)) next
  vv <- VL[[sn[length(sn)]]]; ka <- sl[A]; kb <- sl[B]; if (!all(c(ka, kb) %in% names(vv))) next
  va <- pmax(unname(vv[ka]), EPS); vb <- pmax(unname(vv[kb]), EPS)
  if (max(vb) > max(va)) { t <- va; va <- vb; vb <- t }
  rows[[length(rows) + 1]] <- c(n1 = length(va), n2 = length(vb), g = log(max(va) / max(vb)), r = log(sum(va) / sum(vb)))
}
X <- as.data.frame(do.call(rbind, rows)); X$type <- paste0(X$n1, "v", X$n2)
cat("trades in window", format(START, "%Y-%m-%d"), "to", format(END, "%Y-%m-%d"), ":", nrow(D), "compatible,", nrow(X), "usable\n")
huber <- function(x, d = 0.5) { ax <- abs(x); ifelse(ax <= d, x * x / 2, d * (ax - d / 2)) }
curve <- function(p, g) p[1] + p[2] * g + p[3] * g * g
FIT <- list(); LOG <- list()
for (ty in names(FROZEN)) {
  q <- X[X$type == ty, ]; n <- nrow(q); keep <- FALSE; p <- c(NA, NA, NA); gm <- NA; move <- NA
  if (n >= MIN_N) {
    p <- optim(c(0, 0, 0), function(z) sum(huber(q$r + curve(z, q$g))), method = "Nelder-Mead", control = list(maxit = 4000, reltol = 1e-12))$par
    gm <- unname(quantile(q$g, .95)); gg <- seq(0, gm, length.out = 26)
    move <- max(abs(curve(p, gg) - curve(FROZEN[[ty]], pmin(gg, FROZEN[[ty]][4]))))
    keep <- move <= MAX_MOVE
  }
  if (keep) FIT[[ty]] <- round(c(p, gm), 8)
  LOG[[ty]] <- data.frame(type = ty, n = n, a = p[1], b = p[2], c = p[3], g_max = gm, move_vs_frozen = move, used = keep)
}
L <- do.call(rbind, LOG); print(L, digits = 4)
out <- c(FIT, list(asof = format(END, "%Y-%m-%d"), trades = nrow(X), window_days = WINDOW_D))
dir.create(dirname(DEST), showWarnings = FALSE, recursive = TRUE)
writeLines(c("/* Trade Calculator trade-type adjustment, refit weekly by Football Trade_Market/tm_08_trade_adjust.R (R30).",
             "   type: [a, b, c, g_max]; types missing here use the frozen 11-24 fit in shared/trade-adjust.js. */",
             paste0("window.PA_TA_FIT = ", toJSON(out, auto_unbox = TRUE, digits = 8), ";")), DEST)
write.csv(L, sub("\\.js$", "_log.csv", DEST), row.names = FALSE)
cat("wrote", DEST, "with", length(FIT), "of", length(FROZEN), "types\n")
