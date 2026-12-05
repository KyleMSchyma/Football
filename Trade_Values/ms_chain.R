# =============================================================================
# Multi-state career chain for dynasty values (LIVE from 2026-12-05, Kyle: "one survival model"; Football A152, A153)
# Sourced by dv_11_dynasty_v4.R when MS_CHAIN is TRUE (default). Replaces the still-playing S(t) and availability
# G(t) pieces of project() with one Markov chain over career states; credible PPG, PPG aging and the stop-loss stay.
#   States per season: Start (half the team's games + PPG at/above the season's QB24/RB24/WR36/TE12 line), Bench (half
#   the games, below the line), PartI (under half the games, but a starter's role when active: snap share >= 60%,
#   depth #1 if no snaps, QBs started half their games, RBs >= 40% snaps or their team's lead back; or PPG at/above the
#   line; or Start the season before), PartR (other part seasons), Out1, Out2 (no games one / two seasons), Ret
#   (three seasons out, absorbing).
#   Transitions: multinomial logit per position for active states (state + credible PPG + credible PPG x part season
#   + age spline + years + log(pick) + availability); out states pooled over positions (years out + position + credible
#   PPG + age + log(pick)).
#   Value in season t: expected games = 17 x sum over active states of P(state) x that state's average share of team
#   games; points = expected games x stop-loss(projected PPG). S(t) = P(any active state).
# Research and backtest: MultiState_Research/ (ms_01, ms_04 variant role_rb_int).
# =============================================================================
suppressMessages(library(nnet))
MS_ACTS <- c("Start", "Bench", "PartI", "PartR"); MS_STS <- c(MS_ACTS, "Out1", "Out2", "Ret")
ms_rep <- seasP %>% filter(g / tg_season >= 0.5) %>% group_by(season, pos) %>% arrange(desc(pts / g), .by_group = TRUE) %>%
  summarise(rep_line = (pts / g)[min(n(), STARTABLE[pos[1]])], .groups = "drop")
ms_st0 <- seasP %>% left_join(ms_rep, by = c("season", "pos")) %>%
  transmute(player_id, season, pos, rate = pmin(g / tg_season, 1), ppg = pts / g, rep_line,
            st = ifelse(g / tg_season < 0.5, "Part", ifelse(ppg >= rep_line, "Start", "Bench")))
MS_RW <- readRDS("cache_role/role_week.rds")
ms_role <- function(cut = 99) MS_RW %>% filter(week <= cut, week <= 18, played == 1) %>%
  group_by(season, week, team, pos) %>% mutate(top = !is.na(off_pct) & off_pct >= max(off_pct, na.rm = TRUE) - 1e-9) %>% ungroup() %>%
  group_by(season, player_id) %>%
  summarise(snap = mean(off_pct, na.rm = TRUE), lead = mean(top), d1 = mean(depth_rank == 1, na.rm = TRUE), qbs = mean(qb_start), .groups = "drop") %>%
  mutate(snap = ifelse(is.nan(snap), NA, snap), d1 = ifelse(is.nan(d1), NA, d1))
ms_starter_role <- function(rt, season, pid, pos) { k <- match(paste(season, pid), paste(rt$season, rt$player_id))
  sn <- rt$snap[k]; d1 <- rt$d1[k]; q <- rt$qbs[k]; ld <- rt$lead[k]
  ifelse(is.na(k), FALSE, ifelse(pos == "QB", coalesce(q, 0) >= 0.5,
    ifelse(pos == "RB" & !is.na(sn), sn >= 0.4 | coalesce(ld, 0) >= 0.5, ifelse(!is.na(sn), sn >= 0.6, coalesce(d1, 0) >= 0.5)))) }
ms_prev_start <- function(season, pid) { k <- match(paste(season - 1, pid), paste(ms_st0$season, ms_st0$player_id)); !is.na(k) & ms_st0$st[k] == "Start" }
MS_RT <- ms_role()
ms_seas <- ms_st0 %>% mutate(st = ifelse(st == "Part", ifelse(ms_starter_role(MS_RT, season, player_id, pos) | ppg >= rep_line |
                                                                 ms_prev_start(season, player_id), "PartI", "PartR"), st))
# transition panel: active seasons (from SE) plus first and second seasons out
local({
  nxt <- ms_seas %>% transmute(player_id, season = season - 1L, nx = st)
  act <- SE %>% filter(season <= 2024) %>% left_join(ms_seas %>% select(player_id, season, cur = st), by = c("player_id", "season")) %>%
    left_join(nxt, by = c("player_id", "season")) %>% mutate(nx = coalesce(nx, "Out"), yrs_out = 0L) %>% filter(!is.na(cur))
  o1 <- act %>% filter(nx == "Out") %>% mutate(season = season + 1L, age = age + 1, exp = exp + 1, yrs_out = 1L, cur = "Out1") %>%
    select(-nx) %>% left_join(nxt, by = c("player_id", "season")) %>% mutate(nx = coalesce(nx, "Out")) %>% filter(season <= 2024)
  o2 <- o1 %>% filter(nx == "Out") %>% mutate(season = season + 1L, age = age + 1, exp = exp + 1, yrs_out = 2L, cur = "Out2") %>%
    select(-nx) %>% left_join(nxt, by = c("player_id", "season")) %>% mutate(nx = coalesce(nx, "Out")) %>% filter(season <= 2024)
  MS_PAN <<- bind_rows(act, o1, o2) %>% mutate(to = ifelse(nx != "Out", nx, ifelse(cur == "Out1", "Out2", ifelse(cur == "Out2", "Ret", "Out1"))))
})
ms_mn <- function(f, d) suppressWarnings(multinom(f, data = d, trace = FALSE, maxit = 1000, MaxNWts = 5000))
fit_ms <- function(last_y) {
  d <- MS_PAN %>% filter(season <= last_y)
  a <- d %>% filter(yrs_out == 0) %>% mutate(to = factor(to, levels = c(MS_ACTS, "Out1")), cur = factor(cur, levels = MS_ACTS), ispart = as.numeric(grepl("Part", cur)))
  o <- d %>% filter(yrs_out > 0) %>% mutate(to = factor(ifelse(to %in% c("Out2", "Ret"), "Stay", to), levels = c("Stay", MS_ACTS)), yo = factor(yrs_out, levels = 1:2))
  act <- lapply(setNames(POSITIONS, POSITIONS), function(ps)
    ms_mn(to ~ cur + cppg + cppg:ispart + age_ns(age) + factor(pmin(exp, 3)) + lpick + avail, a %>% filter(pos == ps)))
  r_s <- ms_seas %>% filter(season <= last_y + 1) %>% group_by(pos, st) %>% summarise(rate = mean(rate), .groups = "drop")
  list(act = act, out = ms_mn(to ~ yo + pos + cppg + age + lpick, o), r_s = r_s)
}
ms_trans <- function(M, ps, nd) {
  n <- nrow(nd); P <- array(0, c(n, length(MS_STS), length(MS_STS)), dimnames = list(NULL, MS_STS, MS_STS))
  pp <- function(m, x) { pr <- predict(m, x, type = "probs"); if (is.null(dim(pr))) matrix(pr, nrow = 1, dimnames = list(NULL, names(pr))) else pr }
  for (s in MS_ACTS) { x <- nd; x$cur <- factor(s, levels = MS_ACTS); x$ispart <- as.numeric(grepl("Part", s))
    if (!is.null(nd[[paste0("avail_", s)]])) x$avail <- nd[[paste0("avail_", s)]]
    pr <- pp(M$act[[ps]], x); for (k in c(MS_ACTS, "Out1")) P[, s, k] <- pr[, k] }
  for (s in c("Out1", "Out2")) { x <- nd; x$yo <- factor(if (s == "Out1") 1 else 2, levels = 1:2); x$pos <- ps
    pr <- pp(M$out, x); P[, s, MS_ACTS] <- pr[, MS_ACTS]; P[, s, if (s == "Out1") "Out2" else "Ret"] <- pr[, "Stay"] }
  P[, "Ret", "Ret"] <- 1; P
}
# starting state at the snapshot (season Y through week cut): under half the team's games so far = part season
ms_start_state <- function(d) {
  Y <- if ("season" %in% names(d) && !all(is.na(d$season))) d$season[1] else CUR
  cut <- if (Y == CUR) CUT26 else CUT
  rc <- if ("rate_cur" %in% names(d)) d$rate_cur else pmin(d$n_cur / pmax(d$tg_cur, 1), 1)
  star <- ms_starter_role(ms_role(cut), rep(Y, nrow(d)), d$player_id, d$pos) | coalesce(d$ppg_cur >= d$rep_ppg, FALSE) | ms_prev_start(rep(Y, nrow(d)), d$player_id)
  ifelse(coalesce(rc, 1) < 0.5, ifelse(star, "PartI", "PartR"), ifelse(d$cppg >= d$rep_ppg, "Start", "Bench"))
}
fit_future_live <- fit_future
fit_future <- function(last_y) { F <- fit_future_live(last_y); F$MS <- fit_ms(last_y); F }
fix_sig_live <- fix_sig
fix_sig <- function(F) { ms <- F$MS; F$MS <- NULL; F <- fix_sig_live(F); F$MS <- ms; F }
project <- function(d, F, sd0) {
  M <- F$MS; out <- matrix(0, nrow(d), NFUT + 1); Sm <- matrix(1, nrow(d), NFUT + 1); Pm <- matrix(NA, nrow(d), NFUT + 1)
  Gm <- matrix(0, nrow(d), NFUT + 1); Pi <- array(0, c(nrow(d), NFUT, length(MS_STS)), dimnames = list(NULL, NULL, MS_STS))
  s0 <- ms_start_state(d)
  for (ps in POSITIONS) { i <- which(d$pos == ps); if (!length(i)) next
    f <- F[[ps]]; x <- d[i, ]; rs <- M$r_s %>% filter(pos == ps); R <- setNames(rs$rate, rs$st)[MS_ACTS]
    Pm[i, 1] <- x$cppg; Gm[i, 1] <- x$tg_left * x$cavail
    out[i, 1] <- x$tg_left * x$cavail * stoploss(x$cppg, x$rep_ppg, sd0[ps])      # rest of this season: unchanged
    pi <- matrix(0, length(i), length(MS_STS), dimnames = list(NULL, MS_STS)); pi[cbind(seq_along(i), match(s0[i], MS_STS))] <- 1
    cp <- x$cppg
    for (t in 1:NFUT) {
      nd <- data.frame(cppg = cp, age = x$age + t - 1, exp = x$exp + t - 1, lpick = x$lpick, avail = x$cavail)
      if (t > 1) for (s in MS_ACTS) nd[[paste0("avail_", s)]] <- R[s]
      if (QB_DEPTH) { nd$depthf <- dep_f(rep(t == 1, nrow(x)), x$depth3); nd$ss <- pmin(coalesce(x$n_s, 0L) / pmax(x$tg_cur, 1), 1) }
      P <- ms_trans(M, ps, nd); pi <- t(sapply(seq_along(i), function(j) pi[j, ] %*% P[j, , ])); colnames(pi) <- MS_STS
      ppg_t <- predict(f$prod, nd); sd_t <- if (SIG_H) f$sig_h[t] else f$sig * sqrt(t)
      g <- GLEN_[t] * as.vector(pi[, MS_ACTS, drop = FALSE] %*% R)
      out[i, t + 1] <- g * stoploss(ppg_t, x$rep_ppg, sd_t)
      Sm[i, t + 1] <- rowSums(pi[, MS_ACTS, drop = FALSE]); Pm[i, t + 1] <- ppg_t; Gm[i, t + 1] <- g; Pi[i, t, ] <- pi
      cp <- ppg_t
    }
  }
  list(value = as.vector(out %*% v^(0:NFUT)), seasons = out, S = Sm, ppg = Pm, G = Gm, Pi = Pi)
}
cat("multi-state chain ON (ms_chain.R): S(t) and expected games from the career-state chain\n")
