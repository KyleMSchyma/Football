# =============================================================================
# Multi-state career model research (Kyle's learning item 5: survival and multi-state models). RESEARCH ONLY.
#   Run from a copy of the PC's Football2_Dynasty folder (live scripts + caches): Rscript ms_01_backtest.R
#
# The live dynasty model (dv_11) follows each player with three separate chained models:
#   S(t)  "still playing": P(plays 1+ game next season | played this season), multiplied year after year.
#         Missing a whole season is treated as the end of the career (nobody comes back).
#   G(t)  availability: share of team games played next season, given he plays.
#   PPG_t aging model: next-season PPG ~ credible PPG + age curve + years + draft slot.
# A multi-state model (the actuarial tool for disability income / long-term care) replaces S(t) x G(t) with
# a career that moves between states each season, with fitted transition probabilities:
#   Start  played half or more of team games and PPG at or above the season's startable line (QB24/RB24/WR36/TE12)
#   Bench  played half or more of team games, PPG below that line
#   Part   played 1 game to under half (hurt, suspended or a part-time role)
#   Out1   no games this season (first year out)      -> can come back
#   Out2   no games two seasons in a row               -> can still come back
#   Ret    three seasons out: retired (absorbing state)
# Transitions are multinomial logits (one per position for active states; positions pooled for Out states):
#   next state ~ current state + credible PPG + age spline + years + log(pick) + availability this season
# Variants:
#   live   dv_11 as is (reproduces dv_v4_backtest.csv exactly)
#   ms_h   HEALTH chain: states Full (Start+Bench) / Part / Out1 / Out2 / Ret replace S(t) x G(t); PPG aging stays live
#   ms_p   PRODUCTION chain: Start / Bench / Part / Out1 / Out2 / Ret; value = P(Start) x games x average excess of a
#          starter (bell curve above the line) + P(Part) x games x stop-loss; PPG aging stays live
#   ms_0   TEXTBOOK chain: transitions on state + age only; reward = average points over replacement per state
#          (shows what the chain alone knows without the player's own level)
# Backtest: the live week-9 snapshots 2016-2020, models fit on seasons <= Y - 2, 5-season discounted points over
# replacement, same players and same outcome as dv_v4_backtest.csv.
# =============================================================================
suppressMessages(library(nnet))
NO_WRITE <- TRUE
source("dv_11_dynasty_v4.R")
cat("\n\n===== ms_01 multi-state test =====\n")
OUT <- if (exists("MS_OUT")) MS_OUT else "ms_out"; dir.create(OUT, showWarnings = FALSE)
BT_live <- BT

# ---------- 1. season states ----------
rep_season <- seasP %>% filter(g / tg_season >= 0.5) %>% group_by(season, pos) %>% arrange(desc(pts / g), .by_group = TRUE) %>%
  summarise(rep_line = (pts / g)[min(n(), STARTABLE[pos[1]])], .groups = "drop")
state_of <- function(g, tg, ppg, rep) ifelse(g == 0, "Out", ifelse(g / tg < 0.5, "Part", ifelse(ppg >= rep, "Start", "Bench")))
seas_st <- seasP %>% left_join(rep_season, by = c("season", "pos")) %>%
  transmute(player_id, season, st = state_of(g, tg_season, pts / g, rep_line), rate = pmin(g / tg_season, 1), ppg = pts / g)
LAST_LABEL <- 2025
ACT <- SE %>% filter(season <= LAST_LABEL - 1) %>% left_join(rep_season, by = c("season", "pos")) %>%
  mutate(cur = state_of(g, tg_season, ppg, rep_line)) %>%
  left_join(seas_st %>% transmute(player_id, season = season - 1L, nx = st), by = c("player_id", "season")) %>%
  mutate(nx = coalesce(nx, "Out"), yrs_out = 0L)
# Out rows: first and second season with no games after an active season (covariates carried forward one/two years)
out1 <- ACT %>% filter(nx == "Out") %>% mutate(season = season + 1L, age = age + 1, exp = exp + 1, yrs_out = 1L, cur = "Out1") %>%
  left_join(seas_st %>% transmute(player_id, season = season - 1L, nx2 = st), by = c("player_id", "season")) %>%
  mutate(nx = coalesce(nx2, "Out")) %>% select(-nx2) %>% filter(season <= LAST_LABEL - 1)
out2 <- out1 %>% filter(nx == "Out") %>% mutate(season = season + 1L, age = age + 1, exp = exp + 1, yrs_out = 2L, cur = "Out2") %>%
  left_join(seas_st %>% transmute(player_id, season = season - 1L, nx2 = st), by = c("player_id", "season")) %>%
  mutate(nx = coalesce(nx2, "Out")) %>% select(-nx2) %>% filter(season <= LAST_LABEL - 1)
PAN <- bind_rows(ACT, out1, out2) %>% mutate(cur = factor(cur, levels = c("Start", "Bench", "Part", "Out1", "Out2")))
cat("panel rows:", nrow(PAN), " (active", nrow(ACT), ", out1", nrow(out1), ", out2", nrow(out2), ")\n")
# how often do players come back after a full season out (and after three)?
ret3 <- { o3 <- out2 %>% filter(nx == "Out", season <= LAST_LABEL - 3) %>% select(player_id, season)
  back <- sapply(seq_len(nrow(o3)), function(i) any(seas_st$player_id == o3$player_id[i] & seas_st$season > o3$season[i] + 1 & seas_st$season <= o3$season[i] + 3))
  data.frame(n_out3 = nrow(o3), came_back_within_3 = sum(back)) }
print(ret3)
write.csv(ret3, file.path(OUT, "ms_return_after_3_out.csv"), row.names = FALSE)

# ---------- 2. transition models ----------
ST_P <- c("Start", "Bench", "Part", "Out1", "Out2", "Ret")     # production chain state space
nx_lab <- function(cur, nx) ifelse(nx != "Out", nx, ifelse(cur %in% c("Out1"), "Out2", ifelse(cur == "Out2", "Ret", "Out1")))
mn <- function(f, d) suppressWarnings(multinom(f, data = d, trace = FALSE, maxit = 1000, MaxNWts = 5000))
fit_ms <- function(last_y, textbook = FALSE) {
  d <- PAN %>% filter(season <= last_y) %>% mutate(to = nx_lab(as.character(cur), nx))
  a <- d %>% filter(yrs_out == 0) %>% mutate(to = factor(to, levels = c("Start", "Bench", "Part", "Out1")), cur = droplevels(cur))
  o <- d %>% filter(yrs_out > 0) %>% mutate(to = factor(ifelse(to %in% c("Out2", "Ret"), "Stay", to), levels = c("Stay", "Start", "Bench", "Part")),
                                            yo = factor(yrs_out))
  act <- lapply(setNames(POSITIONS, POSITIONS), function(ps) { x <- a %>% filter(pos == ps)
    if (textbook) mn(to ~ cur + age_ns(age), x) else mn(to ~ cur + cppg + age_ns(age) + factor(pmin(exp, 3)) + lpick + avail, x) })
  out <- if (textbook) mn(to ~ yo + pos + age, o) else mn(to ~ yo + pos + cppg + age + lpick, o)
  # state averages from the training seasons: availability (share of team games) and points over the season's line per game
  nxt <- seas_st %>% filter(season <= last_y + 1) %>% inner_join(seasP %>% select(player_id, season, pos), by = c("player_id", "season")) %>%
    left_join(rep_season, by = c("season", "pos"))
  r_s <- nxt %>% group_by(pos, st) %>% summarise(rate = mean(rate), xs = mean(pmax(ppg - rep_line, 0)), .groups = "drop")
  list(act = act, out = out, r_s = r_s, textbook = textbook)
}
# one-step transition matrix rows for a set of players (newdata nd) currently in each state; returns n x 6 x 6 array
trans <- function(M, ps, nd) {
  n <- nrow(nd); P <- array(0, c(n, 6, 6), dimnames = list(NULL, ST_P, ST_P))
  for (s in c("Start", "Bench", "Part")) { x <- nd; x$cur <- factor(s, levels = c("Start", "Bench", "Part"))
    if (s != "Start" || TRUE) x$avail <- if (!is.null(nd[[paste0("avail_", s)]])) nd[[paste0("avail_", s)]] else nd$avail
    pr <- predict(M$act[[ps]], x, type = "probs"); if (is.null(dim(pr))) pr <- matrix(pr, nrow = 1, dimnames = list(NULL, names(pr)))
    P[, s, "Start"] <- pr[, "Start"]; P[, s, "Bench"] <- pr[, "Bench"]; P[, s, "Part"] <- pr[, "Part"]; P[, s, "Out1"] <- pr[, "Out1"] }
  for (s in c("Out1", "Out2")) { x <- nd; x$yo <- factor(if (s == "Out1") 1 else 2, levels = 1:2); x$pos <- ps
    pr <- predict(M$out, x, type = "probs"); if (is.null(dim(pr))) pr <- matrix(pr, nrow = 1, dimnames = list(NULL, names(pr)))
    P[, s, c("Start", "Bench", "Part")] <- pr[, c("Start", "Bench", "Part")]; P[, s, if (s == "Out1") "Out2" else "Ret"] <- pr[, "Stay"] }
  P[, "Ret", "Ret"] <- 1
  P
}

# ---------- 3. projection: live PPG chain + multi-state occupancy ----------
mills <- function(mu, r, s) { z <- (mu - r) / s; s * dnorm(z) / pmax(pnorm(z), 1e-9) + (mu - r) }   # E[X - r | X > r]
project_ms <- function(d, F, M, sd0, kind) {
  out <- matrix(0, nrow(d), NFUT + 1); Gm <- matrix(0, nrow(d), NFUT); Pi <- array(0, c(nrow(d), NFUT, 6), dimnames = list(NULL, NULL, ST_P))
  for (ps in POSITIONS) { i <- which(d$pos == ps); if (!length(i)) next
    f <- F[[ps]]; x <- d[i, ]; rs <- M$r_s %>% filter(pos == ps); R <- setNames(rs$rate, rs$st); XS <- setNames(rs$xs, rs$st)
    out[i, 1] <- x$tg_left * x$cavail * stoploss(x$cppg, x$rep_ppg, sd0[ps])   # rest of this season: unchanged (live)
    # starting state at the snapshot: Part if under half the team's games so far, else Start/Bench by credible PPG vs the line
    pi <- matrix(0, length(i), 6, dimnames = list(NULL, ST_P))
    s0 <- ifelse(x$rate_cur < 0.5, "Part", ifelse(x$cppg >= x$rep_ppg, "Start", "Bench")); pi[cbind(seq_along(i), match(s0, ST_P))] <- 1
    cp <- x$cppg; av <- x$cavail
    for (t in 1:NFUT) {
      nd <- data.frame(cppg = cp, age = x$age + t - 1, exp = x$exp + t - 1, lpick = x$lpick, avail = x$cavail)
      if (t > 1) { nd$avail_Start <- R["Start"]; nd$avail_Bench <- R["Bench"]; nd$avail_Part <- R["Part"] }   # later years: the state's typical availability
      if (QB_DEPTH) { nd$depthf <- dep_f(rep(t == 1, nrow(x)), x$depth3); nd$ss <- pmin(coalesce(x$n_s, 0L) / pmax(x$tg_cur, 1), 1) }
      P <- trans(M, ps, nd)
      pi <- t(sapply(seq_along(i), function(j) pi[j, ] %*% P[j, , ])); colnames(pi) <- ST_P
      Pi[i, t, ] <- pi
      ppg_t <- predict(f$prod, nd); nd$avail <- av; av_t <- predict(f$av, nd, type = "response"); sd_t <- if (SIG_H) f$sig_h[t] else f$sig * sqrt(t)
      g_full <- GLEN_[t] * (pi[, "Start"] * R["Start"] + pi[, "Bench"] * R["Bench"]); g_part <- GLEN_[t] * pi[, "Part"] * R["Part"]
      out[i, t + 1] <- switch(kind,
        h = (g_full + g_part) * stoploss(ppg_t, x$rep_ppg, sd_t),
        s = rowSums(pi[, c("Start", "Bench", "Part"), drop = FALSE]) * GLEN_[t] * av_t * stoploss(ppg_t, x$rep_ppg, sd_t),
        p = GLEN_[t] * pi[, "Start"] * R["Start"] * mills(ppg_t, x$rep_ppg, sd_t) + g_part * stoploss(ppg_t, x$rep_ppg, sd_t),
        `0` = GLEN_[t] * (pi[, "Start"] * R["Start"] * XS["Start"] + pi[, "Bench"] * R["Bench"] * XS["Bench"] + pi[, "Part"] * R["Part"] * XS["Part"]))
      Gm[i, t] <- if (kind == "s") rowSums(pi[, c("Start", "Bench", "Part"), drop = FALSE]) * GLEN_[t] * av_t else g_full + g_part
      cp <- ppg_t; av <- av_t
    }
  }
  list(value = as.vector(out %*% v^(0:NFUT)), seasons = out, Pi = Pi, G = Gm)
}

# ---------- 4. backtest (same snapshots, players and outcome as bt_dyn) ----------
runs <- list(live = BT_live); PI <- list(); FITS <- list()
for (kind in c("h", "s", "p", "0")) { cat("running ms_", kind, "\n", sep = ""); B <- list()
  for (Y in 2016:2020) {
    F <- fix_sig(fit_future(Y - 2)); M <- fit_ms(Y - 2, textbook = kind == "0"); if (kind == "p") FITS[[as.character(Y)]] <- M
    d <- value_board(bt %>% filter(season == Y)) %>% filter(n_cur >= BT_MIN) %>%
      mutate(age = as.numeric(as.Date(paste0(Y, "-09-01")) - birth_date) / 365.25) %>% filter(!is.na(age))
    GLEN_ <<- if (LENFIX) tg_of(Y + 1:NFUT) else rep(17, NFUT)
    pr <- project_ms(d, F, M, SD0, kind); GLEN_ <<- rep(17, NFUT)
    b <- BT_live %>% filter(season == Y); stopifnot(identical(b$player_id, d$player_id))
    b$pred <- pr$value; b$G <- pr$G; B[[as.character(Y)]] <- b; PI[[paste(kind, Y)]] <- pr$Pi
  }
  runs[[paste0("ms_", kind)]] <- bind_rows(B)
}

sm2 <- function(x) x %>% summarise(n = n(), spearman = cor(pred, actual, method = "spearman"), pred_over_actual = sum(pred) / sum(actual),
  rmse_100 = sqrt(mean((pred - actual)^2)) / 100, .groups = "drop")
tab <- bind_rows(lapply(names(runs), function(v) { b <- runs[[v]] %>% mutate(ageband = cut(age, c(0, 24, 27, 30, 99), c("<24", "24-27", "27-30", "30+")))
  bind_rows(b %>% group_by(group = pos) %>% sm2(), b %>% group_by(group = paste("age", ageband)) %>% sm2(),
            b %>% filter(young) %>% group_by(group = "years 0-2") %>% sm2(), b %>% mutate(group = "all") %>% group_by(group) %>% sm2()) %>%
    mutate(variant = v) })) %>% mutate(across(where(is.double), ~ round(.x, 3)))
write.csv(tab, file.path(OUT, "ms_backtest.csv"), row.names = FALSE)
options(width = 220); print(as.data.frame(tidyr::pivot_wider(tab, id_cols = group, names_from = variant, values_from = c(spearman, pred_over_actual, rmse_100))))

# paired cluster bootstrap by player vs live
set.seed(2026); bo <- list(); a <- BT_live; idx <- split(seq_len(nrow(a)), a$player_id)
for (vv in setdiff(names(runs), "live")) { b <- runs[[vv]]
  st <- function(r) c(d_spearman = cor(b$pred[r], b$actual[r], method = "spearman") - cor(a$pred[r], a$actual[r], method = "spearman"),
                      d_rmse = sqrt(mean((b$pred[r] - b$actual[r])^2)) - sqrt(mean((a$pred[r] - a$actual[r])^2)))
  pt <- st(seq_len(nrow(a))); bd <- t(replicate(1000, st(unlist(idx[sample(names(idx), replace = TRUE)], use.names = FALSE))))
  bo[[vv]] <- data.frame(variant = vv, metric = names(pt), diff = round(pt, 4), lo = round(apply(bd, 2, quantile, .025), 4), hi = round(apply(bd, 2, quantile, .975), 4)) }
bo <- bind_rows(bo); write.csv(bo, file.path(OUT, "ms_boot.csv"), row.names = FALSE); print(bo)

# ---------- 5. calibration of the career pieces, t = 1..5 seasons ahead ----------
# still playing (1+ game), and expected games, predicted vs actual, live S/G vs the chains
cal <- bind_rows(lapply(1:NFUT, function(t) {
  a <- BT_live; agm <- a$AG[, t]
  pl <- data.frame(t = t, pos = a$pos, age = a$age, actual_play = as.numeric(agm > 0), actual_g = agm,
                   live_play = a$S[, t], live_g = a$G[, t])
  for (k in c("h", "p")) { P <- do.call(rbind, lapply(2016:2020, function(Y) PI[[paste(k, Y)]][, t, ]))
    pl[[paste0("ms_", k, "_play")]] <- rowSums(P[, c("Start", "Bench", "Part")]); pl[[paste0("ms_", k, "_g")]] <- runs[[paste0("ms_", k)]]$G[, t] }
  pl }))
calt <- cal %>% group_by(t) %>% summarise(n = n(), actual_play = mean(actual_play), live_play = mean(live_play), ms_h_play = mean(ms_h_play),
  ms_p_play = mean(ms_p_play), actual_g = mean(actual_g), live_g = mean(live_g), ms_h_g = mean(ms_h_g), .groups = "drop")
write.csv(calt, file.path(OUT, "ms_calibration_play.csv"), row.names = FALSE); print(as.data.frame(calt))
# Brier score of "still playing in season t"
brier <- cal %>% group_by(t) %>% summarise(live = mean((live_play - actual_play)^2), ms_h = mean((ms_h_play - actual_play)^2),
                                           ms_p = mean((ms_p_play - actual_play)^2), .groups = "drop")
brier <- brier %>% left_join(cal %>% group_by(t) %>% summarise(rmse_g_live = sqrt(mean((live_g - actual_g)^2)), rmse_g_ms_h = sqrt(mean((ms_h_g - actual_g)^2)), .groups = "drop"), by = "t")
# calibration by age band and position (t = 1 and t = 3)
calb <- cal %>% filter(t %in% c(1, 3)) %>% mutate(ageband = cut(age, c(0, 24, 27, 30, 99), c("<24", "24-27", "27-30", "30+"))) %>%
  group_by(t, pos, ageband) %>% summarise(n = n(), actual_play = mean(actual_play), live_play = mean(live_play), ms_h_play = mean(ms_h_play),
    actual_g = mean(actual_g), live_g = mean(live_g), ms_h_g = mean(ms_h_g), .groups = "drop") %>% mutate(across(where(is.double), ~ round(.x, 3)))
write.csv(calb, file.path(OUT, "ms_calibration_by_age.csv"), row.names = FALSE)
write.csv(brier, file.path(OUT, "ms_brier_play.csv"), row.names = FALSE); print(as.data.frame(brier))
saveRDS(list(runs = runs, PI = PI, cal = cal, PAN = PAN, rep_season = rep_season), file.path(OUT, "ms_bt.rds"))

# ---------- 6. teaching outputs: transition matrices from the full fit (seasons <= 2024) ----------
Mf <- fit_ms(2024)
# empirical one-year transition matrix by position (counts -> row shares), active states + out states
emp <- PAN %>% mutate(to = nx_lab(as.character(cur), nx)) %>% count(pos, cur, to) %>% group_by(pos, cur) %>% mutate(share = n / sum(n)) %>% ungroup()
write.csv(emp, file.path(OUT, "ms_empirical_transitions.csv"), row.names = FALSE)
# fitted transition probabilities by age for a typical player in each state (median cppg of that state, 4+ years, pick 50)
typ <- PAN %>% filter(yrs_out == 0) %>% group_by(pos, cur) %>% summarise(cppg = median(cppg), avail = median(avail), .groups = "drop")
ages <- 22:37
fitc <- bind_rows(lapply(POSITIONS, function(ps) bind_rows(lapply(c("Start", "Bench", "Part"), function(s) {
  ty <- typ %>% filter(pos == ps, cur == s)
  nd <- data.frame(cppg = ty$cppg, age = ages, exp = 4, lpick = log(50), avail = ty$avail)
  P <- trans(Mf, ps, nd)[, s, ]; data.frame(pos = ps, from = s, age = ages, P) }))))
write.csv(fitc, file.path(OUT, "ms_fitted_transitions_by_age.csv"), row.names = FALSE)
# example careers: state occupancy over 2027-2031 for 2026 board players (credible PPG and age from the live board)
d26x <- d26 %>% mutate(rate_cur = pmin(n_cur / pmax(tg_cur, 1), 1))
GLEN_ <<- rep(17, NFUT); pr26 <- project_ms(d26x, F <- fix_sig(fit_future(2024)), Mf, SD0, "p"); pr26h <- project_ms(d26x, F, Mf, SD0, "h"); pr26s <- project_ms(d26x, F, Mf, SD0, "s"); prl <- project(d26x, F, SD0)
occ <- bind_rows(lapply(1:NFUT, function(t) data.frame(name = d26x$name, pos = d26x$pos, age = round(d26x$age, 1), season = 2026 + t,
  pr26$Pi[, t, ], live_S = prl$S[, t + 1]))) 
b26c <- data.frame(name = d26x$name, pos = d26x$pos, team = d26x$team, age = round(d26x$age, 1), exp = d26x$exp, live = prl$value, ms_h = pr26h$value, ms_s = pr26s$value, ms_p = pr26$value) %>%
  arrange(desc(ms_h)) %>% mutate(rank_ms_h = row_number()) %>% arrange(desc(ms_s)) %>% mutate(rank_ms_s = row_number()) %>%
  arrange(desc(live)) %>% mutate(rank_live = row_number()) %>% arrange(desc(ms_p)) %>% mutate(rank_ms_p = row_number()) %>% arrange(rank_live)
write.csv(occ %>% filter(name %in% head(b26c$name, 150)), file.path(OUT, "ms_2026_occupancy.csv"), row.names = FALSE)
b26c <- b26c %>% mutate(k100_live = round(100000 * pmax(live, 0) / anchor_top(live, ANCHOR_C["dynasty"])),
                        k100_ms_h = round(100000 * pmax(ms_h, 0) / anchor_top(ms_h, ANCHOR_C["dynasty"])),
                        k100_ms_s = round(100000 * pmax(ms_s, 0) / anchor_top(ms_s, ANCHOR_C["dynasty"])))
write.csv(b26c %>% mutate(across(c(live, ms_h, ms_s, ms_p), ~ round(.x, 1))), file.path(OUT, "ms_2026_board_compare.csv"), row.names = FALSE)
cat("2026 top-100 rank Spearman live vs ms_h:", round(cor(b26c$rank_live[1:100], b26c$rank_ms_h[1:100], method = "spearman"), 3), "\n")
cat("2026 top-100 rank Spearman live vs ms_p:", round(cor(b26c$rank_live[1:100], b26c$rank_ms_p[1:100], method = "spearman"), 3), "\n")
cat("done\n")
