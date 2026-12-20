# =============================================================================
# Hybrid dynasty future value + three-way comparison (Kyle 2026-12-20: "Do the hybrid then let's compare all 3").
#   Rscript fv_03_hybrid.R [OUT_DIR]        (run from the Football repo root, after fv_01 and fv_02)
#
# Hybrid (R117) = the live dv_11 structure with the challenger's strongest inputs added to each future season:
#   value_t = G_t x stoploss(PPG_t, replacement, sd_t)    (same formula as dv_11)
#   G_t   : LIVE expected games (multi-state chain: still playing x availability), taken from the snapshot
#   PPG_t : direct regression per position x future season t (like dv_11's PPG lm, weights = games, players with 4+ games),
#           inputs = this season's PPG and games share, last season's PPG and games share, PPG two seasons ago,
#           opportunity share, age (spline), experience, pick x early career, undrafted
#   sd_t  : that regression's weighted residual sd (dv_11's sig_h idea)
# Variant "hybrid + games": also replaces G_t with a direct games-share model (quasi-binomial, same inputs) x season length.
#
# Leak control: as fv_02, offseason snapshots, fit on base seasons Y <= S - 1 - t (outcomes through S - 1).
# Compared: live, rookie-style challenger (fv_02), hybrid, hybrid + games, 50/50 live + challenger blend, naive.
# =============================================================================
suppressMessages({ library(dplyr); library(MASS); library(splines) })
select <- dplyr::select
a <- commandArgs(trailingOnly = TRUE)
OUT <- if (length(a) >= 1) a[1] else "Trade_Values/research/future_value_backtest/out"
CACHE <- file.path(dirname(OUT), "cache"); v <- 1 / 1.15; NFUT <- 5; POS <- c("QB", "RB", "WR", "TE")
TIER <- list(QB = c(8, 16, 24), RB = c(8, 16, 24), WR = c(12, 24, 36), TE = c(6, 12, 18))
source("Trade_Values/research/future_value_backtest/fv_features.R")
stoploss <- function(mu, r, s) { z <- (mu - r) / s; s * dnorm(z) + (mu - r) * pnorm(z) }
fp <- f_ppg ~ ppg + gsh + ppg_l1 + gsh_l1 + has_l1 + ppg_l2 + has_l2 + use + ns(age, 3) + pmin(exp, 4) + undrafted + lpick:early
fg <- f_sh ~ ppg + gsh + ppg_l1 + gsh_l1 + has_l1 + ppg_l2 + has_l2 + use + ns(age, 3) + pmin(exp, 4) + undrafted + lpick:early

R <- readRDS(file.path(OUT, "fv_challenger_players.rds"))      # fv_02 output: live pieces, challenger cv1..cv5, actuals, inputs
H <- readRDS(file.path(OUT, "fv_scored_players.rds")) %>% filter(snap == "offseason") %>% select(season, player_id, G1:G5, P1:P5, slen, matches("^g[1-5]$"), matches("^ppg[1-5]$"))
R <- R %>% left_join(H, by = c("season", "player_id"))
COEF <- list()
for (S in sort(unique(R$season))) for (t in 1:NFUT) {
  base <- X %>% filter(season <= S - 1 - t, season >= 2007, g >= 3)
  tr <- base %>% left_join(fut(t), by = c("player_id", "season")) %>%
    mutate(f_g = coalesce(f_g, 0L), f_len = ifelse(season + t >= 2021, 17, 16), f_sh = pmin(f_g / f_len, 1))
  for (ps in POS) { i <- which(R$season == S & R$pos == ps & !is.na(R$age)); if (!length(i)) next
    trp <- tr %>% filter(pos == ps); m <- lm(fp, data = trp %>% filter(f_g >= 4), weights = f_g)
    sig <- sqrt(sum(m$weights * residuals(m)^2) / sum(m$weights))
    gm <- glm(fg, data = trp, family = quasibinomial())
    nd <- R[i, ]
    P <- predict(m, newdata = nd); Gh <- predict(gm, newdata = nd, type = "response") * nd$slen
    R[i, paste0("hp", t)] <- P; R[i, paste0("hv", t)] <- R[[paste0("G", t)]][i] * stoploss(P, nd$rep, sig)
    R[i, paste0("hg", t)] <- Gh * stoploss(P, nd$rep, sig)
    if (t == 1) COEF[[length(COEF) + 1]] <- tibble(season = S, pos = ps, term = names(coef(m)), coef = coef(m)) }
}
for (t in 1:NFUT) for (k in c("hv", "hg")) { n <- paste0(k, t); R[[n]] <- coalesce(R[[n]], R[[paste0("pv", t)]]) }   # no age: live
R <- R %>% mutate(hyb = pv0 + hv1 * v + hv2 * v^2 + hv3 * v^3 + hv4 * v^4 + hv5 * v^5,
                  hybg = pv0 + hg1 * v + hg2 * v^2 + hg3 * v^3 + hg4 * v^4 + hg5 * v^5,
                  hyb12 = pv0 + hg1 * v + hg2 * v^2 + pv3 * v^3 + pv4 * v^4 + pv5 * v^5)   # chosen AFTER seeing h4 (new inputs win years 1-2, live wins 4-5): confirm on 2021+

# ---------- three-way (plus) comparison ----------
M <- c(live = "value", challenger = "chal", hybrid = "hyb", `hybrid + games` = "hybg", `hybrid yrs 1-2` = "hyb12", `live/challenger blend` = "blend", naive = "naive")
ngini <- function(pred, act) { g <- function(s) { o <- order(-s, seq_along(s)); x <- cumsum(act[o]) / sum(act); n <- length(act); sum(x - (1:n) / n) / n }; g(pred) / g(act) }
r3 <- function(d) d %>% mutate(across(where(is.double), ~ round(.x, 3)))
wr <- function(d, f) { write.csv(r3(d), file.path(OUT, f), row.names = FALSE); cat("\n==", f, "\n"); print(as.data.frame(r3(d)), row.names = FALSE) }
options(width = 220)
sp <- function(x, col) cor(x[[col]], x$actual, method = "spearman")
x5 <- R %>% filter(!is.na(actual))
topk <- function(K) { x5 %>% group_by(season) %>% mutate(keep = Reduce(`|`, lapply(unname(M), function(cc) rank(-cur_data()[[cc]]) <= K))) %>% filter(keep) %>% ungroup() }
h1 <- bind_rows(lapply(names(M), function(nm) { m <- M[[nm]]
  per <- function(d) mean(sapply(split(d, d$season), sp, col = m))
  tibble(model = nm, all_players = per(x5), producing = per(x5 %>% filter(actual > 0 | naive > 0)),
         top50 = per(topk(50)), top100 = per(topk(100)), top150 = per(topk(150)),
         gini = mean(sapply(split(x5, x5$season), function(d) ngini(d[[m]], d$actual))),
         rmse = sqrt(mean((x5[[m]] - x5$actual)^2)), pred_over_actual = sum(x5[[m]]) / sum(x5$actual)) }))
wr(h1, "h1_compare_five_season.csv")
# seasons won vs live and bootstrap CI (top 100, producing players)
set.seed(20261220)
h2 <- bind_rows(lapply(c("challenger", "hybrid", "hybrid + games", "hybrid yrs 1-2", "live/challenger blend"), function(nm) bind_rows(lapply(list(top100 = topk(100), producing = x5 %>% filter(actual > 0 | naive > 0)), function(d) {
  dif <- function(dd) mean(sapply(split(dd, dd$season), function(z) sp(z, M[[nm]]) - sp(z, "value")))
  b <- replicate(500, dif(d %>% group_by(season) %>% slice_sample(prop = 1, replace = TRUE) %>% ungroup()))
  w <- sapply(split(d, d$season), function(z) sp(z, M[[nm]]) > sp(z, "value"))
  tibble(model = nm, diff_vs_live = dif(d), ci_low = quantile(b, .025), ci_high = quantile(b, .975), seasons_better = paste0(sum(w), "/", length(w))) })) %>%
  mutate(group = c("top100", "producing"), .before = 2)))
wr(h2, "h2_vs_live_significance.csv")
# calibration by live board tier
h3 <- x5 %>% group_by(season) %>% mutate(rk = rank(-value)) %>% ungroup() %>% mutate(tier = cut(rk, c(0, 12, 24, 48, 100, 200, Inf), c("1-12", "13-24", "25-48", "49-100", "101-200", "201+"))) %>%
  group_by(tier) %>% summarise(n = n(), across(all_of(unname(M[1:6])), ~ sum(.x) / sum(actual), .names = "ratio_{.col}"), mean_actual = mean(actual), .groups = "drop")
names(h3) <- sub("ratio_hyb12", "ratio_hybrid_yrs12", names(h3)); names(h3) <- sub("ratio_value", "ratio_live", sub("ratio_chal", "ratio_challenger", sub("ratio_hybg", "ratio_hybrid_games", sub("ratio_hyb$", "ratio_hybrid", names(h3)))))
wr(h3, "h3_calibration_by_tier.csv")
# each future season (2016-2024 where over): Spearman among producing players, Gini, pred/actual
h4 <- bind_rows(lapply(1:NFUT, function(t) { x <- R %>% filter(!is.na(.data[[paste0("a", t)]])); ac <- x[[paste0("a", t)]]
  nv <- pmax(x$dppg - x$rep, 0) * x$dlen * pmin(x$dgames / pmax(x$dweek, 1), 1)
  cols <- list(live = x[[paste0("pv", t)]], challenger = x[[paste0("cv", t)]], hybrid = x[[paste0("hv", t)]], `hybrid + games` = x[[paste0("hg", t)]], naive = nv)
  bind_rows(lapply(names(cols), function(nm) { p <- cols[[nm]]; keep <- ac > 0 | nv > 0
    tibble(year = t, model = nm, spearman_producing = mean(sapply(split(seq_along(p)[keep], x$season[keep]), function(j) cor(p[j], ac[j], method = "spearman"))),
           gini = ngini(p, ac), pred_over_actual = sum(p) / sum(ac)) })) }))
wr(h4, "h4_by_future_season.csv")
# PPG accuracy of hybrid vs live (players who played 4+ games in Y+t)
h5 <- bind_rows(lapply(1:NFUT, function(t) { x <- R %>% filter(!is.na(.data[[paste0("ppg", t)]]), .data[[paste0("g", t)]] >= 4, !is.na(.data[[paste0("hp", t)]]))
  a_ <- x[[paste0("ppg", t)]]; tibble(year = t, n = nrow(x), rmse_live = sqrt(mean((x[[paste0("P", t)]] - a_)^2)), rmse_hybrid = sqrt(mean((x[[paste0("hp", t)]] - a_)^2)),
    bias_live = mean(x[[paste0("P", t)]] - a_), bias_hybrid = mean(x[[paste0("hp", t)]] - a_)) }))
wr(h5, "h5_ppg_accuracy.csv")
h6 <- x5 %>% group_by(pos) %>% summarise(n = n(), across(all_of(unname(M)), ~ cor(.x, actual, method = "spearman"))) %>% rename(live = value, challenger = chal, hybrid = hyb, hybrid_games = hybg, hybrid_yrs12 = hyb12)
wr(h6, "h6_by_position.csv")
h7 <- bind_rows(COEF) %>% group_by(pos, term) %>% summarise(coef = mean(coef), .groups = "drop") %>% filter(!grepl("ns\\(", term))
wr(h7, "h7_hybrid_year1_ppg_coefficients.csv")
# 3-season window (rest of season + years 1-3), snapshot seasons 2016-2022: adds 2021-2022, the newest data
h8 <- R %>% filter(!is.na(a3)) %>% mutate(act3 = a0 + a1 * v + a2 * v^2 + a3 * v^3, nv3 = pmax(dppg - rep, 0) * dlen * pmin(dgames / pmax(dweek, 1), 1) * sum(v^(1:3)),
  live = pv0 + pv1 * v + pv2 * v^2 + pv3 * v^3, challenger = pv0 + cv1 * v + cv2 * v^2 + cv3 * v^3, hybrid = pv0 + hv1 * v + hv2 * v^2 + hv3 * v^3,
  hybrid_games = pv0 + hg1 * v + hg2 * v^2 + hg3 * v^3, hybrid_yrs12 = pv0 + hg1 * v + hg2 * v^2 + pv3 * v^3) %>%
  filter(act3 > 0 | nv3 > 0) %>% group_by(season) %>% summarise(n = n(), across(c(live, challenger, hybrid, hybrid_games, hybrid_yrs12, nv3), ~ cor(.x, act3, method = "spearman")), .groups = "drop") %>%
  rename(naive = nv3)
wr(bind_rows(h8 %>% mutate(season = as.character(season)), h8 %>% summarise(season = "mean", across(-season, mean))), "h8_three_season_producing.csv")
saveRDS(R, file.path(OUT, "fv_hybrid_players.rds"))

png(file.path(OUT, "fv_charts_5_three_way.png"), 1600, 1200, res = 130); par(mfrow = c(2, 2), mar = c(4.5, 4.5, 3, 1))
cl <- c("#1f5fa8", "#c2410c", "#7c3aed", "#a78bfa", "#db2777", "#15803d", "grey70")
m <- as.matrix(h1[, c("producing", "top50", "top100", "top150", "all_players")])
barplot(m, beside = TRUE, col = cl, ylim = c(0, .8), names.arg = c("Producing", "Top 50", "Top 100", "Top 150", "All"), main = "5-season Spearman (2016-20 offseason)", ylab = "Spearman")
legend("topright", h1$model, fill = cl, bty = "n", cex = .7, ncol = 2)
x <- h4 %>% filter(model != "naive"); plot(NA, xlim = c(1, 5), ylim = range(h4$spearman_producing), xlab = "Seasons ahead", ylab = "Spearman (producing players)", main = "Each future season")
for (k in seq_along(unique(x$model))) { z <- x %>% filter(model == unique(x$model)[k]); lines(z$year, z$spearman_producing, type = "b", pch = 19, col = cl[k]) }
z <- h4 %>% filter(model == "naive"); lines(z$year, z$spearman_producing, type = "b", pch = 17, col = "grey50")
legend("topright", c(unique(x$model), "naive"), col = c(cl[1:4], "grey50"), pch = c(rep(19, 4), 17), bty = "n", cex = .75)
r <- as.matrix(h3[, c("ratio_live", "ratio_challenger", "ratio_hybrid", "ratio_hybrid_games", "ratio_hybrid_yrs12", "ratio_blend")])
barplot(t(pmin(r, 2)), beside = TRUE, names.arg = as.character(h3$tier), col = cl[1:6], ylim = c(0, 2.1), main = "Predicted / actual by live board rank (capped at 2)", xlab = "Live board rank")
abline(h = 1, lty = 2); legend("topleft", c("live", "challenger", "hybrid", "hybrid + games", "hybrid yrs 1-2", "blend"), fill = cl[1:6], bty = "n", cex = .7)
plot(h5$year, h5$rmse_live, type = "b", pch = 19, col = cl[1], ylim = range(c(h5$rmse_live, h5$rmse_hybrid)), xlab = "Seasons ahead", ylab = "PPG RMSE (played 4+ games)", main = "Points per game error: live vs hybrid")
lines(h5$year, h5$rmse_hybrid, type = "b", pch = 19, col = cl[3]); legend("bottomright", c("live", "hybrid"), col = cl[c(1, 3)], pch = 19, bty = "n")
dev.off(); cat("\nwrote", OUT, "\n")
