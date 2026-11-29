# =============================================================================
# R34 data: league-specific anchor. For every rebuilt snapshot 2018+ and a grid of 192 lineup leagues (reference scoring:
# full PPR, no TE premium, 4-pt passing TD, no first-down bonus), r = (#1 raw value) / (top-10 mean raw value), dynasty and
# redraft. Values follow the page math (shared/engine.js = dv_13 league_values): replacement lines from dv_10 rep_lines
# (dedicated slots, then FLEX by credible PPG, then SUPERFLEX), redraft = (credible PPG - rep) x expected games left,
# dynasty = sum_t v^t x G_t x stoploss(PPG_t, rep, sd_t), t = 0 (rest of season) .. 5.
# Also the current 2026 week from dv_league_presets.rds with dv_13 league_values() itself, for every scoring preset.
#   Rscript anchor_grid.R          (run from research/history_rebuild)
# =============================================================================
suppressMessages(library(dplyr))
DYN <- "C:/Users/kylem/Documents/R Studio/Football2_Dynasty"
POSITIONS <- c("QB", "RB", "WR", "TE"); MIN_G_REP <- 6
# take the live function definitions verbatim from the model scripts
grab <- function(file, names) { ex <- parse(file.path(DYN, file), keep.source = FALSE)
  for (e in ex) if (is.call(e) && identical(e[[1]], as.name("<-")) && is.name(e[[2]]) && as.character(e[[2]]) %in% names) eval(e, globalenv()) }
grab("dv_10_ros_value.R", c("LG_DEFAULT", "rep_lines"))
grab("dv_13_league_presets.R", c("stoploss", "league_values"))

GRID <- expand.grid(teams = c(8, 10, 12, 14), sf = 0:1, rb = 2:3, wr = 2:3, te = 1:2, flex = 0:2)
stopifnot(nrow(GRID) == 192)
lg_of <- function(i) list(teams = GRID$teams[i], qb = 1, rb = GRID$rb[i], wr = GRID$wr[i], te = GRID$te[i], flex = GRID$flex[i], sf = GRID$sf[i])

# vectorised page math on a player table b (pos, n_cur, cppg, G0, G1..Gn, P1..Pn) with sdk per position and discount v
vals <- function(b, sdk, v, nf, lg) {
  rp <- rep_lines(b, lg); rep <- rp$rep_ppg[match(b$pos, rp$pos)]
  red <- (b$cppg - rep) * b$G0
  dyn <- rep(NA_real_, nrow(b))
  for (ps in POSITIONS) { i <- which(b$pos == ps); if (!length(i)) next; s <- sdk[[ps]]
    sdt <- if (length(s) > 2) s[2 + 1:nf] else s[2] * sqrt(1:nf)
    x <- b$G0[i] * stoploss(b$cppg[i], rep[i], s[1])
    for (t in 1:nf) x <- x + v^t * b[[paste0("G", t)]][i] * stoploss(b[[paste0("P", t)]][i], rep[i], sdt[t])
    dyn[i] <- x }
  list(redraft = red, dynasty = dyn)
}
ratio <- function(x) { x <- sort(x[is.finite(x)], decreasing = TRUE); if (length(x) < 10 || x[1] <= 0) return(c(NA, NA, NA))
  c(x[1], mean(x[1:10]), x[1] / mean(x[1:10])) }
grid_rows <- function(b, sdk, v, nf, season, week, has_red) bind_rows(lapply(seq_len(nrow(GRID)), function(i) {
  V <- vals(b, sdk, v, nf, lg_of(i))
  bind_rows(lapply(c("dynasty", if (has_red) "redraft"), function(k) { r <- ratio(V[[k]])
    tibble(season = season, week = week, kind = k, GRID[i, ], top1_raw = r[1], top10_mean_raw = r[2], r = r[3]) })) }))

# ---------- history: rebuilt snapshots 2018+ ----------
files <- sort(list.files("snapshots", pattern = "^hv_(\\d{4})_w\\d{2}\\.rds$", full.names = TRUE))
files <- files[as.integer(substr(basename(files), 4, 7)) >= 2018]
t0 <- Sys.time(); H <- list(); CHK <- list()
for (f in files) { s <- readRDS(f); L <- s$lg
  b <- L$pl %>% mutate(n_cur = ifelse(pool == 1, 99, 0))
  has_red <- nrow(s$redraft) > 0 && max(b$G0) > 0
  H[[f]] <- grid_rows(b, L$sdk, L$v, L$nf, s$meta$season, s$meta$week, has_red)
  # check: the default league with the page math vs the snapshot's own dv_10 / dv_11 numbers (the page ignores the QB relief
  # term and uses cppg, not cppg_rep, for the lines, so small differences are expected; reported, not enforced)
  V <- vals(b, L$sdk, L$v, L$nf, LG_DEFAULT); m <- match(s$dynasty$player_id, b$player_id)
  CHK[[f]] <- tibble(season = s$meta$season, week = s$meta$week,
                     dyn_top1_snapshot = max(s$dynasty$value), dyn_top1_page = max(V$dynasty, na.rm = TRUE),
                     dyn_spearman = cor(s$dynasty$value, V$dynasty[m], method = "spearman", use = "complete.obs"))
}
G <- bind_rows(H) %>% mutate(across(c(top1_raw, top10_mean_raw), ~ round(.x, 3)), r = round(r, 4))
write.csv(G, "anchor_grid.csv", row.names = FALSE)
write.csv(bind_rows(CHK), "logs/anchor_grid_default_check.csv", row.names = FALSE)
cat("history grid:", nrow(G), "rows from", length(files), "snapshots in", round(as.numeric(difftime(Sys.time(), t0, units = "secs"))), "s\n")

# ---------- current 2026 week: dv_league_presets.rds, every scoring preset, dv_13 league_values() ----------
P <- readRDS(file.path(DYN, "dv_league_presets.rds"))
SCO <- expand.grid(ppr = c(1, 0.5), tep = c(0, 0.5, 1), ptd = c(4, 5, 6), fd = c(0, 0.25, 0.5, 0.75, 1))
# league_values() itself loops per player and is too slow for 90 scorings x 192 leagues; vals() is the same math, checked
# equal to league_values() to 1e-13 on this file (scripts/check_vals.R) and spot-checked again below
unpack <- function(key) { b <- P$base; k <- key[b$pos]
  gx <- function(j) unname(mapply(function(kk, id) { x <- P$rd[[kk]][[id]]; if (is.null(x)) NA else x[j] }, k, b$player_id))
  b$cppg <- gx(2); b$G0 <- gx(3); b$n_cur <- ifelse(b$pool == 1, 99, 0)
  D <- t(sapply(seq_len(nrow(b)), function(j) { x <- P$dy[[k[j]]][[b$player_id[j]]]; if (is.null(x)) rep(NA, 2 * P$nf + 1) else x }))
  for (t in 1:P$nf) { b[[paste0("G", t)]] <- D[, 2 * t - 1]; b[[paste0("P", t)]] <- D[, 2 * t] }
  list(b = b, sdk = setNames(lapply(POSITIONS, function(p) P$sdk[[key[[p]]]]), POSITIONS)) }
t1 <- Sys.time()
PR <- bind_rows(lapply(seq_len(nrow(SCO)), function(j) { sc <- SCO[j, ]
  key <- c(QB = paste0("QB_p", sc$ptd, "f", sc$fd), RB = paste0("RB_r", sc$ppr, "f", sc$fd), WR = paste0("WR_r", sc$ppr, "f", sc$fd),
           TE = paste0("TE_t", sc$ppr + sc$tep, "f", sc$fd))
  U <- unpack(key)
  if (j %in% c(2, 17, 90)) { fd <- c(QB = sc$fd, RB = sc$fd, WR = sc$fd, TE = sc$fd)       # spot check against league_values()
    for (i in c(7, 150)) { A <- vals(U$b, U$sdk, P$v, P$nf, lg_of(i)); B <- league_values(P, lg_of(i), sc$ppr, sc$tep, sc$ptd, fd)$players
      stopifnot(max(abs(A$dynasty - B$dynasty), na.rm = TRUE) < 1e-8, max(abs(A$redraft - B$redraft), na.rm = TRUE) < 1e-8) } }
  grid_rows(U$b, U$sdk, P$v, P$nf, 2026L, P$week, TRUE) %>% mutate(ppr = sc$ppr, tep = sc$tep, ptd = sc$ptd, fd = sc$fd, .before = top1_raw) }))
PR <- PR %>% mutate(across(c(top1_raw, top10_mean_raw), ~ round(.x, 3)), r = round(r, 4))
write.csv(PR, "anchor_grid_2026_presets.csv", row.names = FALSE)
cat("2026 presets grid:", nrow(PR), "rows in", round(as.numeric(difftime(Sys.time(), t1, units = "secs"))), "s\n")

# ---------- summary ----------
sm <- function(x) x %>% summarise(n = n(), mean_r = mean(r, na.rm = TRUE), sd_r = sd(r, na.rm = TRUE), .groups = "drop")
wk <- G %>% arrange(season, week) %>% group_by(kind, teams, sf, rb, wr, te, flex, season) %>%
  mutate(dr = r - lag(r)) %>% ungroup()
by_league <- wk %>% group_by(kind, teams, sf, rb, wr, te, flex) %>%
  summarise(n = n(), mean_r = mean(r, na.rm = TRUE), sd_r = sd(r, na.rm = TRUE), sd_week_change = sd(dr, na.rm = TRUE), .groups = "drop")
write.csv(by_league %>% mutate(across(where(is.double), ~ round(.x, 4))), "anchor_grid_by_league.csv", row.names = FALSE)
marg <- bind_rows(lapply(c("teams", "sf", "rb", "wr", "te", "flex"), function(v) wk %>% group_by(kind, level = .data[[v]]) %>%
  summarise(mean_r = mean(r, na.rm = TRUE), sd_r = sd(r, na.rm = TRUE), sd_week_change = sd(dr, na.rm = TRUE), .groups = "drop") %>%
  mutate(setting = v, .before = 1)))
write.csv(marg %>% mutate(across(where(is.double), ~ round(.x, 4))), "anchor_grid_summary.csv", row.names = FALSE)
options(width = 200)
print(as.data.frame(marg %>% mutate(across(where(is.double), ~ round(.x, 3)))))
cat("\nall leagues: \n"); print(as.data.frame(wk %>% group_by(kind) %>% summarise(mean_r = mean(r, na.rm = TRUE), sd_r = sd(r, na.rm = TRUE),
  sd_week_change = sd(dr, na.rm = TRUE), min_league_mean = min(by_league$mean_r[by_league$kind == kind[1]]),
  max_league_mean = max(by_league$mean_r[by_league$kind == kind[1]]))))
cat("\nreference league (12 tm SF 2/3/1, no flex):\n"); print(as.data.frame(by_league %>% filter(teams == 12, sf == 1, rb == 2, wr == 3, te == 1, flex == 0)))
