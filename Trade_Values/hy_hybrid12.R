# =============================================================================
# Hybrid future seasons 1-2 for dynasty values (Kyle 2026-12-20 "Build it on the PC, then review"; Football A180, R119)
# Sourced by dv_11_dynasty_v4.R after ms_chain.R when HYBRID12 is TRUE (default FALSE = live unchanged; env DV_HYBRID12=1).
#
# Research (Trade_Values/research/future_value_backtest/fv_03): the next 1-2 seasons rank better when PPG and games are
# predicted DIRECTLY for each season with a few more inputs; seasons 3-5 stay better on the live chain and aging path.
# So for t = 1, 2 only:
#   PPG_t   = lm per position:  PPG in season Y+t ~ credible PPG + games share this season + last season's PPG and games
#             share (+ flag) + opportunity share (targets + carries over team totals in games played; QB: pass attempts
#             share) + age spline + years + pick x early career            (weights = games, players with 4+ games)
#   share_t = quasi-binomial per position: share of team games played in Y+t (0 if out of the league), same inputs
#   value_t = 17 x share_t x stop-loss(PPG_t, replacement, sd_t),  sd_t = the PPG model's weighted residual sd
# Seasons 3-5: the live chain and aging path, unchanged (they start from the chain's own season-2 state and PPG).
# S(t) (still playing) stays the chain's for every season (profiles / career odds unchanged).
# Fit window: same as the live models (fit_future(last_y): base seasons <= last_y, outcome seasons <= last_y + 1).
# =============================================================================
HY_T <- 1:2
# opportunity share by player-season (and through a cut week for snapshots), from the raw weekly file (as-of cut applies)
hy_w <- local({ r <- readRDS(file.path(SHARED, "nfl_weekly_raw.rds")); r26 <- readRDS("nfl_weekly_2026.rds")
  keep <- c("player_id", "season", "week", "season_type", "team", "attempts", "carries", "targets")
  bind_rows(r[, intersect(keep, names(r))], r26[, intersect(keep, names(r26))]) %>% filter(season_type == "REG") %>%
    mutate(across(c(attempts, carries, targets), ~ coalesce(as.numeric(.x), 0))) %>%
    group_by(season, week, team) %>% mutate(t_att = sum(attempts), t_opp = sum(targets + carries)) %>% ungroup() })
hy_use <- function(cut = 99) hy_w %>% filter(week <= cut) %>% group_by(player_id, season) %>%
  summarise(opp_sh = sum(targets + carries) / pmax(sum(t_opp), 1), att_sh = sum(attempts) / pmax(sum(t_att), 1), .groups = "drop")
HY_USE <- hy_use()
hy_l1 <- seas %>% transmute(player_id, season = season + 1L, ppg_l1 = pts / g, gsh_l1 = pmin(g / tg_season, 1))
hy_inputs <- function(d, use_tab) {     # d: player_id, season, pos, cppg, avail (games share this season), age, exp, lpick
  d %>% select(-any_of(c("ppg_l1", "gsh_l1", "use", "opp_sh", "att_sh"))) %>%
    left_join(hy_l1, by = c("player_id", "season")) %>% left_join(use_tab, by = c("player_id", "season")) %>%
    mutate(has_l1 = as.numeric(!is.na(ppg_l1)), ppg_l1 = coalesce(ppg_l1, 0), gsh_l1 = coalesce(gsh_l1, 0),
           use = coalesce(ifelse(pos == "QB", att_sh, opp_sh), 0))
}
HY_F <- ~ cppg + avail + ppg_l1 + gsh_l1 + has_l1 + use + age_ns(age) + factor(pmin(exp, 3)) + lpick:I(exp <= 2)
# training panel: season-end rows (SE) with outcomes in season y + h (games 0 if out of the league)
HY_SE <- hy_inputs(SE, HY_USE)
hy_out <- function(h) seas %>% transmute(player_id, season = season - h, hy_g = g, hy_ppg = pts / g, hy_tg = tg_season)
fit_hy <- function(last_y) lapply(setNames(HY_T, HY_T), function(h) {
  d <- HY_SE %>% filter(season <= last_y + 1 - h, season + h <= LAST_FULL) %>% left_join(hy_out(h), by = c("player_id", "season")) %>%
    mutate(hy_g = coalesce(hy_g, 0L), hy_tg = coalesce(hy_tg, tg_of(season + h)), hy_sh = pmin(hy_g / hy_tg, 1))
  lapply(setNames(POSITIONS, POSITIONS), function(ps) { x <- d %>% filter(pos == ps)
    pm <- lm(update(HY_F, hy_ppg ~ .), data = x %>% filter(hy_g >= 4), weights = hy_g)
    gm <- glm(update(HY_F, hy_sh ~ .), data = x, family = quasibinomial, weights = hy_tg)
    list(prod = pm, games = gm, sig = sqrt(sum(pm$weights * residuals(pm)^2) / sum(pm$weights))) }) })
fit_future_ms <- fit_future
fit_future <- function(last_y) { F <- fit_future_ms(last_y); F$HY <- fit_hy(last_y); F }
fix_sig_ms <- fix_sig
fix_sig <- function(F) { hy <- F$HY; F$HY <- NULL; F <- fix_sig_ms(F); F$HY <- hy; F }
project_ms <- project
project <- function(d, F, sd0) {
  pr <- project_ms(d, F, sd0)
  Y <- if ("season" %in% names(d) && !all(is.na(d$season))) d$season[1] else CUR
  cut <- if (Y == CUR) CUT26 else CUT
  nd <- hy_inputs(d %>% mutate(season = Y, avail = coalesce(rate_cur, pmin(n_cur / pmax(tg_cur, 1), 1))), hy_use(cut))
  for (h in HY_T) for (ps in POSITIONS) { i <- which(d$pos == ps); if (!length(i)) next
    m <- F$HY[[as.character(h)]][[ps]]; x <- nd[i, ]
    ppg <- predict(m$prod, x); g <- GLEN_[h] * predict(m$games, x, type = "response")
    pr$seasons[i, h + 1] <- g * stoploss(ppg, d$rep_ppg[i], m$sig); pr$ppg[i, h + 1] <- ppg; pr$G[i, h + 1] <- g }
  pr$value <- as.vector(pr$seasons %*% v^(0:NFUT)); pr
}
cat("hybrid seasons 1-2 ON (hy_hybrid12.R): direct PPG + games-share models with games share, last season, opportunity share\n")
