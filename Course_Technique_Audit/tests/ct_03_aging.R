# =============================================================================
# Course-technique test 3 (ATPA 3.3 repeated measures / longitudinal mixed model): per-player aging for dynasty values.
#   Run from a copy of the PC's Football2_Dynasty folder (live scripts + caches): Rscript ct_03_aging.R
#   The live dv_11 next-season PPG model is a cross-sectional lm: ppg_next ~ cppg + age spline + years + pick, fit on
#   every player-season (survivors with 4+ games next year). Every player's seasons enter as if independent.
# Variants (only the next-season PPG model changes; survival, availability, the stop-loss sd and QB depth layer stay live):
#   live      dv_11 as is (reproduces dv_v4_backtest.csv exactly)
#   mm_int    same formula + random intercept per player (lmer); the age curve is then learned mostly from how the SAME
#             player changes year to year (within-player aging, the actuarial fix for survivor bias); projections use the
#             fixed part only, so a player's level still comes from credible PPG
#   mm_slope  random intercept + random age slope per player; projections use each player's own estimated intercept and
#             aging slope (BLUPs; players new to the data get the average)
# Backtest: the live week-9 snapshots 2016-2020, models fit on seasons <= Y - 2, 5-season discounted points over
# replacement (bt_dyn). Also next-season PPG error for players who played, by age band.
# Outputs: ct_aging_backtest.csv, ct_aging_ppg_error.csv, ct_aging_boot.csv, ct_aging_curves.csv, ct_aging_bt.rds
# =============================================================================
suppressMessages(library(lme4))
NO_WRITE <- TRUE
source("dv_11_dynasty_v4.R")
cat("\n\n===== ct_03 aging test =====\n")
BT_live <- BT
fp_form <- ppg_next ~ cppg + age_ns(age) + factor(pmin(exp, 3)) + lpick:I(exp <= 2)
mmw <- function(lmfit, mm, mode) structure(list(lm = lmfit, mm = mm, mode = mode, weights = lmfit$weights), class = "mmw")
predict.mmw <- function(object, newdata, ...) {
  if (object$mode == "int") return(as.numeric(predict(object$mm, newdata, re.form = NA)))
  as.numeric(predict(object$mm, newdata, allow.new.levels = TRUE))
}
residuals.mmw <- function(object, ...) residuals(object$lm)   # stop-loss sd kept from the live model: only the mean changes
make_mm <- function(form, dat, lmfit, mode) {
  dat <- dat %>% mutate(agec = (age - 27) / 5)
  f <- if (mode == "int") update(form, . ~ . + (1 | player_id)) else update(form, . ~ . + (1 + agec | player_id))
  mm <- suppressWarnings(suppressMessages(lmer(f, data = dat, weights = g_next, REML = TRUE,
          control = lmerControl(calc.derivs = FALSE, check.conv.singular = "ignore"))))
  mmw(lmfit, mm, mode)
}
MODE <- "live"
fit_future_live <- fit_future
fit_future <- function(last_y) {
  F <- fit_future_live(last_y); if (MODE == "live") return(F)
  for (ps in POSITIONS) {
    x <- SE %>% filter(season <= last_y, pos == ps, g_next >= 4)
    if (ps == "QB" && QB_DEPTH) {
      f1 <- update(fp_form, . ~ . + depthf); f2 <- update(fp_form, . ~ . + depthf + ss)
      m1 <- make_mm(f1, x, F$QB$prod$m1, MODE); m2 <- make_mm(f2, x, F$QB$prod$m2, MODE)
      F$QB$prod <- avg_model(m1, m2)
    } else F[[ps]]$prod <- make_mm(fp_form, x, F[[ps]]$prod, MODE)
  }
  F
}
residuals.avgmod <- function(object, ...) residuals(if (inherits(object$m1, "mmw")) object$m1$lm else object$m1)
# project() must pass player ids and the centred age for the mixed models
src <- paste(deparse(project), collapse = "\n")
src <- sub("data.frame(cppg = cp,", "data.frame(player_id = x$player_id, agec = (x$age + t - 1 - 27) / 5, cppg = cp,", src, fixed = TRUE)
stopifnot(any(grepl("agec = ", src, fixed = TRUE)))
project <- eval(parse(text = src))

runs <- list(live = BT_live)
for (m in c("int", "slope")) { MODE <- m; cat("running", m, "\n"); runs[[paste0("mm_", m)]] <- bt_dyn() }
MODE <- "live"; chk <- bt_dyn(); stopifnot(isTRUE(all.equal(chk$pred, BT_live$pred)))   # patched project() = live when MODE is live

sm2 <- function(x) x %>% summarise(n = n(), spearman = cor(pred, actual, method = "spearman"), pred_over_actual = sum(pred) / sum(actual),
  rmse_100 = sqrt(mean((pred - actual)^2)) / 100, .groups = "drop")
tab <- bind_rows(lapply(names(runs), function(v) { b <- runs[[v]] %>% mutate(ageband = cut(age, c(0, 24, 27, 30, 99), c("<24", "24-27", "27-30", "30+")))
  bind_rows(b %>% group_by(group = pos) %>% sm2(), b %>% group_by(group = paste("age", ageband)) %>% sm2(), b %>% mutate(group = "all") %>% group_by(group) %>% sm2()) %>%
    mutate(variant = v) })) %>% mutate(across(where(is.double), ~ round(.x, 3)))
write.csv(tab, "ct_aging_backtest.csv", row.names = FALSE)
options(width = 200); print(as.data.frame(tidyr::pivot_wider(tab, id_cols = group, names_from = variant, values_from = c(spearman, pred_over_actual))))

# next-season PPG error, t = 1..5, players who played (AP = actual PPG, P = projected PPG)
pe <- bind_rows(lapply(names(runs), function(v) { b <- runs[[v]]
  bind_rows(lapply(1:5, function(t) data.frame(variant = v, t = t, pos = b$pos, age = b$age + t, pred = b$P[, t], act = b$AP[, t], g = b$AG[, t]))) })) %>%
  filter(!is.na(act), g >= 4)
pet <- pe %>% mutate(ageband = cut(age, c(0, 25, 28, 31, 99), c("<25", "25-28", "28-31", "31+"))) %>%
  group_by(variant, ageband) %>% summarise(n = n(), rmse = sqrt(weighted.mean((pred - act)^2, g)), bias = weighted.mean(pred - act, g), .groups = "drop") %>%
  bind_rows(pe %>% group_by(variant) %>% summarise(ageband = "all", n = n(), rmse = sqrt(weighted.mean((pred - act)^2, g)), bias = weighted.mean(pred - act, g), .groups = "drop")) %>%
  mutate(across(c(rmse, bias), ~ round(.x, 3)))
write.csv(pet, "ct_aging_ppg_error.csv", row.names = FALSE); print(as.data.frame(pet))

# paired bootstrap by player: Spearman and RMSE differences vs live (player-seasons resampled in player clusters)
set.seed(2026); ids <- unique(BT_live$player_id); B <- 1000
bo <- list()
for (v in c("mm_int", "mm_slope")) {
  a <- BT_live; b <- runs[[v]]; stopifnot(identical(a$player_id, b$player_id))
  idx <- split(seq_len(nrow(a)), a$player_id)
  st <- function(r) c(d_spearman = cor(b$pred[r], b$actual[r], method = "spearman") - cor(a$pred[r], a$actual[r], method = "spearman"),
                      d_rmse = sqrt(mean((b$pred[r] - b$actual[r])^2)) - sqrt(mean((a$pred[r] - a$actual[r])^2)))
  pt <- st(seq_len(nrow(a))); bd <- t(replicate(B, st(unlist(idx[sample(names(idx), replace = TRUE)], use.names = FALSE))))
  bo[[v]] <- data.frame(variant = v, metric = names(pt), diff = round(pt, 4), lo = round(apply(bd, 2, quantile, .025), 4), hi = round(apply(bd, 2, quantile, .975), 4))
}
bo <- bind_rows(bo); write.csv(bo, "ct_aging_boot.csv", row.names = FALSE); print(bo)

# fitted aging curves on all data (<= 2024): fixed-effect PPG change by age, typical player (cppg 12, exp 3+, round 2)
MODE <- "int"; Fi <- fit_future(2024); MODE <- "live"; Fl <- fit_future(2024)
ag <- seq(22, 36, 0.5)
cur <- bind_rows(lapply(c("RB", "WR", "TE", "QB"), function(ps) { nd <- data.frame(cppg = 12, age = ag, agec = (ag - 27) / 5, exp = 4, lpick = log(50), player_id = "new", depthf = factor("1", levels = c("1", "2", "3", "unk")), ss = 1)
  data.frame(pos = ps, age = ag, live = predict(Fl[[ps]]$prod, nd), mm_int = predict(Fi[[ps]]$prod, nd)) }))
write.csv(cur, "ct_aging_curves.csv", row.names = FALSE)
saveRDS(runs, "ct_aging_bt.rds")
cat("done\n")
