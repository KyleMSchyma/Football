# =============================================================================
# Future value backtest (Kyle 2026-12-20): how well do the dynasty values predict what players actually score later?
#   Rscript fv_01_backtest.R [OUT_DIR]          (run from the Football repo root)
#
# Uses the point-in-time value history (Trade_Values/history): every Tuesday 2016-2026, values built only from data that
# existed that morning. Scored against nflverse weekly full-PPR points (the reference league of the history).
#
# Target (same as hv_02 / dv_11): rest of season + next 5 seasons of max(PPG - replacement, 0) x games, discounted 15%.
# "Complete" = all 5 later seasons are over (snapshot seasons 2016-2020). A 3-season window (2016-2022) and a per-season
# (horizon) breakdown (2016-2024) widen the sample.
#
# Questions:
#   Q1 reproduce the published track record (sanity check)
#   Q2 ranking accuracy (Spearman, normalized Gini) at the offseason snapshot (final week) and week 9, vs a naive baseline
#   Q3 calibration: predicted vs actual by value decile and by value tier (lift chart) + double lift vs naive
#   Q4 by position and by age band
#   Q5 horizon decay: accuracy of year 1, 2, ... 5 separately; still-playing / games and PPG parts
#   Q6 "who would you rather have": pairwise hit rate by value gap (ties to the 10% too-close-to-call rule)
#   Q7 3-season window 2016-2022 (newer seasons)
#   Q8 biggest misses
# =============================================================================
suppressMessages(library(dplyr))
a <- commandArgs(trailingOnly = TRUE)
OUT <- if (length(a) >= 1) a[1] else "Trade_Values/research/future_value_backtest/out"
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)
HIST <- "Trade_Values/history"; v <- 1 / 1.15; NFUT <- 5; POS <- c("QB", "RB", "WR", "TE")

# ---------- weekly points: PC cache if present, else nflverse release CSVs (cached in OUT/../cache) ----------
pc <- "../Football2/cache/nfl_weekly_raw.rds"
if (file.exists(pc)) {
  w <- readRDS(pc); if (file.exists("nfl_weekly_2026.rds")) { w26 <- readRDS("nfl_weekly_2026.rds"); w <- bind_rows(w, w26[, intersect(names(w26), names(w))]) }
} else {
  cdir <- file.path(dirname(OUT), "cache"); dir.create(cdir, showWarnings = FALSE)
  w <- bind_rows(lapply(2016:2026, function(y) { f <- file.path(cdir, sprintf("stats_player_week_%d.csv", y))
    if (!file.exists(f)) download.file(sprintf("https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_%d.csv", y), f, quiet = TRUE)
    read.csv(f)[, c("player_id", "season", "week", "season_type", "fantasy_points_ppr")] }))
}
w <- w %>% filter(season_type == "REG") %>% transmute(player_id, season, week, pts = coalesce(fantasy_points_ppr, 0))
LAST <- max(w$season)                                   # in progress (2026)
seas <- w %>% group_by(player_id, season) %>% summarise(g = n_distinct(week), pts = sum(pts), .groups = "drop")
ros_of <- function(S, W) w %>% filter(season == S, week > W) %>% group_by(player_id) %>% summarise(n_ros = n(), pts_ros = sum(pts), .groups = "drop")

# ---------- snapshots: dynasty values (CSV) + per-season pieces from the rds ($lg: G1..G5 games, P1..P5 PPG) ----------
V <- bind_rows(lapply(list.files(file.path(HIST, "values"), "^values_\\d{4}\\.csv$", full.names = TRUE), read.csv)) %>% filter(format == "dynasty")
fs <- sort(list.files(file.path(HIST, "snapshots"), "^hv_\\d{4}_w\\d{2}\\.rds$", full.names = TRUE))
H <- bind_rows(lapply(fs, function(f) { s <- readRDS(f); rep <- setNames(s$meta$rep_ppg$rep_ppg, s$meta$rep_ppg$pos)
  sd <- bind_rows(lapply(names(s$lg$sdk), function(p) as.data.frame(as.list(c(s$lg$sdk[[p]][paste0("sd", 1:NFUT)]))) %>% mutate(pos = p)))
  s$lg$pl %>% select(player_id, pos, G0, G1:G5, P1:P5) %>% left_join(sd, by = "pos") %>%
    mutate(season = s$meta$season, week = s$meta$week, rep = unname(rep[pos]), slen = s$meta$season_games) }))
D <- V %>% select(season, week, player_id, name, pos, age, games, ppg, value_ros, value, value_100k) %>%
  inner_join(H, by = c("season", "week", "player_id", "pos"))
stoploss <- function(mu, r, s) { z <- (mu - r) / s; s * dnorm(z) + (mu - r) * pnorm(z) }
for (t in 1:NFUT) D[[paste0("pv", t)]] <- D[[paste0("G", t)]] * stoploss(D[[paste0("P", t)]], D$rep, D[[paste0("sd", t)]])
D$pv0 <- D$value_ros
D$recon <- D$pv0 + as.vector(as.matrix(D[paste0("pv", 1:NFUT)]) %*% v^(1:NFUT))     # should equal value (QBs can differ: QB start model)
cat("value reconstruction from pieces: median |diff| =", round(median(abs(D$recon - D$value)), 3),
    "; share within 1% =", round(mean(abs(D$recon - D$value) <= 0.01 * pmax(D$value, 1)), 3), "\n")

# ---------- actuals per snapshot ----------
fin <- D %>% group_by(season) %>% summarise(fw = max(week), .groups = "drop")
snaps <- D %>% distinct(season, week)
A <- bind_rows(lapply(seq_len(nrow(snaps)), function(i) { S <- snaps$season[i]; W <- snaps$week[i]
  d <- D %>% filter(season == S, week == W) %>% select(season, week, player_id, rep) %>% left_join(ros_of(S, W), by = "player_id")
  d$a0 <- pmax(coalesce(d$pts_ros / d$n_ros, 0) - d$rep, 0) * coalesce(d$n_ros, 0L)
  for (t in 1:NFUT) { m <- seas %>% filter(season == S + t); j <- match(d$player_id, m$player_id); over <- S + t < LAST
    d[[paste0("g", t)]] <- if (over) coalesce(m$g[j], 0L) else NA_integer_
    d[[paste0("ppg", t)]] <- if (over) m$pts[j] / m$g[j] else NA_real_
    d[[paste0("a", t)]] <- if (over) pmax(coalesce(m$pts[j] / m$g[j], 0) - d$rep, 0) * coalesce(m$g[j], 0L) else NA_real_ }
  d %>% select(-rep, -n_ros, -pts_ros) }))
D <- D %>% left_join(A, by = c("season", "week", "player_id")) %>% left_join(fin, by = "season") %>%
  mutate(actual = a0 + a1 * v + a2 * v^2 + a3 * v^3 + a4 * v^4 + a5 * v^5,
         actual3 = a0 + a1 * v + a2 * v^2 + a3 * v^3,
         pred3 = pv0 + pv1 * v + pv2 * v^2 + pv3 * v^3,
         len = ifelse(season >= 2021, 17, 16),
         naive = pmax(ppg - rep, 0) * (pmax(len - week, 0) + len * sum(v^(1:NFUT))) * pmin(games / pmax(week, 1), 1),
         naive3 = pmax(ppg - rep, 0) * (pmax(len - week, 0) + len * sum(v^(1:3))) * pmin(games / pmax(week, 1), 1),
         complete = season + NFUT <= LAST - 1, complete3 = season + 3 <= LAST - 1,
         snap = case_when(week == fw ~ "offseason", week == 9 ~ "week 9", TRUE ~ "other"))
D$snap[is.na(D$snap)] <- "other"
D <- D %>% filter(games >= 3)                           # same board filter as hv_02

# ---------- metrics ----------
ngini <- function(pred, act) { g <- function(s) { o <- order(-s, seq_along(s)); x <- cumsum(act[o]) / sum(act); n <- length(act)
  sum(x - (1:n) / n) / n }; g(pred) / g(act) }          # normalized Gini (1 = perfect order, 0 = random)
top_hit <- function(p, a, k) if (length(p) < k) NA else mean(order(-p)[1:k] %in% order(-a)[1:k])
sc <- function(x, p = "value", y = "actual", nv = "naive") tibble(n = nrow(x),
  spearman = cor(x[[p]], x[[y]], method = "spearman"), spearman_naive = cor(x[[nv]], x[[y]], method = "spearman"),
  gini = ngini(x[[p]], x[[y]]), gini_naive = ngini(x[[nv]], x[[y]]),
  top24_hit = top_hit(x[[p]], x[[y]], 24), top24_hit_naive = top_hit(x[[nv]], x[[y]], 24),
  pred_over_actual = sum(x[[p]]) / sum(x[[y]]))
r3 <- function(d) d %>% mutate(across(where(is.double), ~ round(.x, 3)))
wr <- function(d, f) { write.csv(r3(d), file.path(OUT, f), row.names = FALSE); cat("\n==", f, "\n"); print(as.data.frame(r3(d)), row.names = FALSE) }
options(width = 220)

# Q1 reproduce hv_02 (mean over every complete Tuesday)
q1 <- D %>% filter(complete) %>% group_by(season, week) %>% group_modify(~ sc(.x)) %>% ungroup() %>%
  summarise(snapshots = n(), spearman = mean(spearman), spearman_naive = mean(spearman_naive), top24_hit = mean(top24_hit, na.rm = TRUE))
wr(q1, "q1_reproduce_track_record.csv")

# Q2 one snapshot a season (offseason = final week, and week 9), complete seasons
q2 <- D %>% filter(complete, snap != "other") %>% group_by(snap, season) %>% group_modify(~ sc(.x)) %>% ungroup()
q2all <- D %>% filter(complete, snap != "other") %>% group_by(snap) %>% group_modify(~ sc(.x)) %>% ungroup() %>% mutate(season = "2016-20 pooled")
wr(bind_rows(q2 %>% mutate(season = as.character(season)), q2all), "q2_ranking_by_season.csv")
# paired bootstrap of players: model minus naive Spearman, offseason pooled
set.seed(20261220); xo <- D %>% filter(complete, snap == "offseason")
bs <- replicate(1000, { i <- sample(nrow(xo), replace = TRUE); cor(xo$value[i], xo$actual[i], method = "spearman") - cor(xo$naive[i], xo$actual[i], method = "spearman") })
cat("\noffseason Spearman gain over naive: ", round(mean(bs), 3), " 95% CI ", paste(round(quantile(bs, c(.025, .975)), 3), collapse = " to "), "\n")

# Q3 calibration: deciles and value tiers (offseason + week 9 pooled, complete)
cal <- D %>% filter(complete, snap != "other") %>% group_by(snap, season) %>% mutate(rk = rank(-value, ties.method = "first")) %>% ungroup()
q3d <- cal %>% group_by(snap) %>% mutate(decile = ntile(value, 10)) %>% group_by(snap, decile) %>%
  summarise(n = n(), mean_pred = mean(value), mean_actual = mean(actual), ratio = mean_pred / mean_actual,
            share_zero = mean(actual == 0), .groups = "drop")
wr(q3d, "q3_calibration_deciles.csv")
tiers <- c(0, 12, 24, 48, 100, 200, Inf); tl <- c("1-12", "13-24", "25-48", "49-100", "101-200", "201+")
q3t <- cal %>% mutate(tier = cut(rk, tiers, tl)) %>% group_by(snap, tier) %>%
  summarise(n = n(), mean_pred = mean(value), mean_actual = mean(actual), ratio = mean_pred / mean_actual,
            mean_pred_100k = mean(value_100k), mean_actual_100k = mean(actual * value_100k / pmax(value, 1e-9)), .groups = "drop")
wr(q3t, "q3_calibration_tiers.csv")
# double lift: sort by model / naive ratio; which one tracks actual where they disagree?
q3dl <- cal %>% filter(snap == "offseason") %>% group_by(season) %>%
  mutate(m = value / mean(value), nv = naive / mean(naive), ac = actual / mean(actual)) %>% ungroup() %>%
  mutate(sr = (m + 1e-3) / (nv + 1e-3), bin = ntile(sr, 5)) %>% group_by(bin) %>%
  summarise(n = n(), model = mean(m), naive = mean(nv), actual = mean(ac), .groups = "drop")
wr(q3dl, "q3_double_lift_offseason.csv")

# Q4 by position and age (offseason + week 9, complete)
ageb <- function(a) cut(a, c(0, 23.99, 26.99, 29.99, Inf), c("<=23", "24-26", "27-29", "30+"))
q4p <- cal %>% group_by(snap, pos) %>% group_modify(~ sc(.x)) %>% ungroup()
q4a <- cal %>% mutate(age_band = ageb(age)) %>% group_by(snap, age_band) %>% group_modify(~ sc(.x)) %>% ungroup()
q4pa <- cal %>% filter(snap == "offseason", rk <= 150) %>% mutate(age_band = ageb(age)) %>% group_by(pos, age_band) %>%
  summarise(n = n(), mean_pred = mean(value), mean_actual = mean(actual), ratio = mean_pred / mean_actual, .groups = "drop")
wr(q4p, "q4_by_position.csv"); wr(q4a, "q4_by_age.csv"); wr(q4pa, "q4_top150_pos_age_ratio.csv")

# Q5 horizon decay: each future season separately, offseason snapshots, every season where it is over
q5 <- bind_rows(lapply(1:NFUT, function(t) { x <- D %>% filter(snap == "offseason", !is.na(.data[[paste0("a", t)]]))
  pv <- x[[paste0("pv", t)]]; ac <- x[[paste0("a", t)]]; G <- x[[paste0("G", t)]]; g <- x[[paste0("g", t)]]
  P <- x[[paste0("P", t)]]; pp <- x[[paste0("ppg", t)]]; ok <- !is.na(pp) & g >= 4
  nv <- pmax(x$ppg - x$rep, 0) * x$len * pmin(x$games / pmax(x$week, 1), 1)
  tibble(year = t, seasons = paste(range(x$season), collapse = "-"), n = nrow(x),
         spearman = cor(pv, ac, method = "spearman"), spearman_naive = cor(nv, ac, method = "spearman"), gini = ngini(pv, ac),
         pred_over_actual = sum(pv) / sum(ac),
         games_pred = mean(G), games_actual = mean(g), share_playing_pred = NA, share_playing_actual = mean(g > 0),
         ppg_cor = cor(P[ok], pp[ok]), ppg_rmse = sqrt(mean((P[ok] - pp[ok])^2)), ppg_bias = mean(P[ok] - pp[ok]),
         ppg_rmse_naive = sqrt(mean((x$ppg[ok] - pp[ok])^2))) }))
wr(q5 %>% select(-share_playing_pred), "q5_horizon_decay.csv")
q5s <- D %>% filter(snap == "offseason", !is.na(a1)) %>% group_by(season) %>%
  summarise(spearman_y1 = cor(pv1, a1, method = "spearman"), ratio_y1 = sum(pv1) / sum(a1), .groups = "drop")
wr(q5s, "q5_year1_by_season.csv")
# games / still-playing calibration (year 1 and 3): expected games bins vs actual games
q5g <- bind_rows(lapply(c(1, 3), function(t) D %>% filter(snap == "offseason", !is.na(.data[[paste0("g", t)]])) %>%
  mutate(G = .data[[paste0("G", t)]], g = .data[[paste0("g", t)]], bin = cut(G, c(-Inf, 2, 5, 8, 11, 14, Inf), c("0-2", "2-5", "5-8", "8-11", "11-14", "14+"))) %>%
  group_by(bin) %>% summarise(year = t, n = n(), exp_games = mean(G), actual_games = mean(g), share_0_games = mean(g == 0), .groups = "drop")))
wr(q5g, "q5_games_calibration.csv")

# Q6 pairwise: top 150 per offseason snapshot (complete), who scored more by value gap
pw <- bind_rows(lapply(split(cal %>% filter(snap == "offseason", rk <= 150), ~ season), function(x) {
  cb <- t(combn(nrow(x), 2)); hi <- ifelse(x$value[cb[, 1]] >= x$value[cb[, 2]], cb[, 1], cb[, 2]); lo <- ifelse(hi == cb[, 1], cb[, 2], cb[, 1])
  tibble(gap = x$value[hi] / x$value[lo] - 1, win = x$actual[hi] > x$actual[lo], tie = x$actual[hi] == x$actual[lo],
         win_naive = (x$naive[hi] > x$naive[lo]) == (x$actual[hi] > x$actual[lo])) }))
q6 <- pw %>% filter(!tie) %>% mutate(gap_band = cut(gap, c(-Inf, .1, .25, .5, 1, 2, Inf), c("<10%", "10-25%", "25-50%", "50-100%", "100-200%", "200%+"))) %>%
  group_by(gap_band) %>% summarise(pairs = n(), higher_value_scored_more = mean(win), .groups = "drop")
wr(q6, "q6_pairwise_by_gap.csv")

# Q7 3-season window, offseason + week 9, 2016-2022
q7 <- D %>% filter(complete3, snap != "other") %>% group_by(snap, season) %>% group_modify(~ sc(.x, "pred3", "actual3", "naive3")) %>% ungroup()
wr(q7, "q7_three_season_window.csv")

# Q8 biggest misses (offseason, complete), in 100k terms
q8 <- cal %>% filter(snap == "offseason") %>% mutate(k = value_100k / pmax(value, 1e-9), actual_100k = round(actual * k), miss_100k = value_100k - actual_100k) %>%
  filter(value_100k > 0) %>% select(season, name, pos, age, rk, value_100k, actual_100k, miss_100k)
wr(bind_rows(q8 %>% arrange(desc(miss_100k)) %>% head(15) %>% mutate(type = "over"), q8 %>% arrange(miss_100k) %>% head(15) %>% mutate(type = "under")), "q8_biggest_misses.csv")
# Q9 decision-relevant players only: top K by model OR naive at the offseason snapshot (fair to both)
q9 <- bind_rows(lapply(c(50, 100, 150, 300, Inf), function(K) { x <- D %>% filter(snap == "offseason", !is.na(a1)) %>% group_by(season) %>%
  mutate(rm = rank(-value), rn = rank(-naive)) %>% ungroup() %>% filter(rm <= K | rn <= K) %>% mutate(nv1 = pmax(ppg - rep, 0) * len * pmin(games / pmax(week, 1), 1))
  r <- x %>% group_by(season) %>% summarise(y1 = cor(pv1, a1, method = "spearman"), y1n = cor(nv1, a1, method = "spearman"),
    f5 = if (all(is.na(actual))) NA else cor(value, actual, method = "spearman"), f5n = if (all(is.na(actual))) NA else cor(naive, actual, method = "spearman"), .groups = "drop")
  tibble(top_k = K, year1_spearman = mean(r$y1), year1_spearman_naive = mean(r$y1n), seasons_y1 = "2016-2024",
         five_season_spearman = mean(r$f5, na.rm = TRUE), five_season_spearman_naive = mean(r$f5n, na.rm = TRUE), seasons_5 = "2016-2020") }))
wr(q9, "q9_top_k_offseason.csv")
saveRDS(D, file.path(OUT, "fv_scored_players.rds"))

# ---------- charts ----------
png(file.path(OUT, "fv_charts_1.png"), 1600, 1200, res = 130); par(mfrow = c(2, 2), mar = c(4.5, 4.5, 3, 1))
x <- q3d %>% filter(snap == "offseason"); m <- max(c(x$mean_pred, x$mean_actual))
plot(x$mean_pred, x$mean_actual, pch = 19, col = "#1f5fa8", xlim = c(0, m), ylim = c(0, m), xlab = "Predicted value (points over replacement)",
     ylab = "Actual (next 5 seasons, discounted)", main = "Calibration by decile (offseason, 2016-20)"); abline(0, 1, lty = 2, col = "grey40")
text(x$mean_pred, x$mean_actual, x$decile, pos = 4, cex = .7)
x <- q3t %>% filter(snap == "offseason"); barplot(rbind(x$mean_pred, x$mean_actual), beside = TRUE, names.arg = x$tier, col = c("#1f5fa8", "#e08a2c"),
     main = "Average value by board tier (offseason)", ylab = "Points over replacement", xlab = "Board rank"); legend("topright", c("Predicted", "Actual"), fill = c("#1f5fa8", "#e08a2c"), bty = "n")
x <- q2 %>% filter(snap == "offseason"); plot(x$season, x$spearman, type = "b", pch = 19, col = "#1f5fa8", ylim = c(.4, .9), xlab = "Snapshot season",
     ylab = "Spearman rank correlation", main = "Ranking accuracy, model vs naive (offseason)"); lines(x$season, x$spearman_naive, type = "b", pch = 17, col = "grey50")
legend("bottomright", c("Model", "Naive (this season's PPG)"), col = c("#1f5fa8", "grey50"), pch = c(19, 17), bty = "n")
plot(q6$higher_value_scored_more, type = "b", pch = 19, col = "#1f5fa8", ylim = c(.4, 1), xaxt = "n", xlab = "Value gap between the two players",
     ylab = "Share where higher value scored more", main = "Who would you rather have? (top 150 pairs)"); axis(1, seq_along(q6$gap_band), as.character(q6$gap_band), cex.axis = .8); abline(h = .5, lty = 2, col = "grey40")
dev.off()
png(file.path(OUT, "fv_charts_2.png"), 1600, 1200, res = 130); par(mfrow = c(2, 2), mar = c(4.5, 4.5, 3, 1))
plot(q5$year, q5$spearman, type = "b", pch = 19, col = "#1f5fa8", ylim = c(0.2, 0.9), xlab = "Seasons ahead", ylab = "Spearman", main = "Accuracy by future season (offseason snapshot)")
lines(q5$year, q5$spearman_naive, type = "b", pch = 17, col = "grey50"); legend("topright", c("Model", "Naive"), col = c("#1f5fa8", "grey50"), pch = c(19, 17), bty = "n")
plot(q5$year, q5$pred_over_actual, type = "b", pch = 19, col = "#1f5fa8", ylim = c(.5, 1.5), xlab = "Seasons ahead", ylab = "Predicted / actual", main = "Bias by future season"); abline(h = 1, lty = 2)
x <- q4p %>% filter(snap == "offseason"); barplot(rbind(x$spearman, x$spearman_naive), beside = TRUE, names.arg = x$pos, col = c("#1f5fa8", "grey70"), ylim = c(0, 1),
     main = "Spearman by position (offseason)"); legend("topright", c("Model", "Naive"), fill = c("#1f5fa8", "grey70"), bty = "n")
x <- q4a %>% filter(snap == "offseason"); barplot(x$pred_over_actual, names.arg = as.character(x$age_band), col = "#1f5fa8", ylim = c(0, 1.6), main = "Predicted / actual by age (offseason)", xlab = "Age")
abline(h = 1, lty = 2)
dev.off()
cat("\nwrote", OUT, "\n")
