# =============================================================================
# Rookie-style challenger for dynasty future value (Kyle 2026-12-20: "if it doesn't do well, create a predictive model that
# predicts future scoring similar to that of the rookie model").
#   Rscript fv_02_challenger.R [OUT_DIR]        (run from the Football repo root, after fv_01_backtest.R)
#
# Like the rookie models: an ordinal tier model (MASS::polr, one per position and per future season t = 1..5) gives the
# odds of an Elite / Starter / Flex / Bench-or-out finish in season Y+t, and the expected value is
#   E[value_t] = sum over tiers of P(tier) x average (PPG - replacement)+ x games of past players in that tier,
# discounted like the live dynasty value (v = 1/1.15) and added to the live rest-of-season value.
# Tiers by season total full-PPR points at the position (rookie cutoffs): QB 8/16/24, RB 8/16/24, WR 12/24/36, TE 6/12/18.
#
# Inputs at the end of season Y (all from nflverse weekly stats + players file; nothing after Y):
#   PPG and games share in Y and Y-1, PPG in Y-2, opportunity share (targets + carries over team totals in games played;
#   QB: pass attempts share), age (natural spline, 3 df), experience, log draft pick (+ undrafted flag), pick x early career.
#
# Leak control: scored on the offseason (final week) snapshots of fv_01. For snapshot season S and horizon t, the model is
# fit on base seasons Y <= S - 1 - t (outcome seasons through S - 1), the same lag the live history uses.
# =============================================================================
suppressMessages({ library(dplyr); library(MASS); library(splines) })
select <- dplyr::select
a <- commandArgs(trailingOnly = TRUE)
OUT <- if (length(a) >= 1) a[1] else "Trade_Values/research/future_value_backtest/out"
CACHE <- file.path(dirname(OUT), "cache"); v <- 1 / 1.15; NFUT <- 5; POS <- c("QB", "RB", "WR", "TE")
TIER <- list(QB = c(8, 16, 24), RB = c(8, 16, 24), WR = c(12, 24, 36), TE = c(6, 12, 18))
TL <- c("Elite", "Starter", "Flex", "Bench/out")

# ---------- season table 2006-2026 ----------
get <- function(f, url) { p <- file.path(CACHE, f); if (!file.exists(p)) download.file(url, p, quiet = TRUE); p }
cols <- c("player_id", "position", "season", "week", "season_type", "team", "attempts", "carries", "targets", "fantasy_points_ppr")
wk <- bind_rows(lapply(2006:2026, function(y) read.csv(get(sprintf("stats_player_week_%d.csv", y),
  sprintf("https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_%d.csv", y)))[, cols])) %>%
  filter(season_type == "REG") %>% mutate(across(c(attempts, carries, targets, fantasy_points_ppr), ~ coalesce(as.numeric(.x), 0)))
tm <- wk %>% group_by(season, week, team) %>% summarise(t_att = sum(attempts), t_opp = sum(targets + carries), .groups = "drop")
wk <- wk %>% left_join(tm, by = c("season", "week", "team"))
LAST <- max(wk$season)
pl <- read.csv(get("players.csv", "https://github.com/nflverse/nflverse-data/releases/download/players/players.csv")) %>%
  transmute(player_id = gsis_id, birth = as.Date(birth_date), rookie = rookie_season, pick = draft_pick, ppos = position)
st <- wk %>% group_by(player_id, season) %>%
  summarise(pos = names(which.max(table(position))), g = n_distinct(week), pts = sum(fantasy_points_ppr),
            opp = sum(targets + carries) / pmax(sum(t_opp), 1), atts = sum(attempts) / pmax(sum(t_att), 1), .groups = "drop") %>%
  mutate(ppg = pts / g, len = ifelse(season >= 2021, 17, 16), gsh = pmin(g / len, 1))
# tier finish each season (by total points at the position, every player who played)
st <- st %>% filter(pos %in% POS) %>% group_by(season, pos) %>% mutate(rk = rank(-pts, ties.method = "first")) %>% ungroup() %>%
  mutate(tier = mapply(function(r, p) sum(r > TIER[[p]]), rk, pos))         # 0 Elite .. 3 Bench
lag_of <- function(k) st %>% transmute(player_id, season = season + k, !!paste0("ppg_l", k) := ppg, !!paste0("gsh_l", k) := gsh)
X <- st %>% left_join(lag_of(1), by = c("player_id", "season")) %>% left_join(lag_of(2), by = c("player_id", "season")) %>%
  left_join(pl, by = "player_id") %>%
  mutate(age = as.numeric(as.Date(paste0(season, "-09-01")) - birth) / 365.25,
         exp = pmax(season - coalesce(rookie, season), 0), undrafted = as.integer(is.na(pick)), lpick = log(coalesce(pick, 260)),
         has_l1 = as.integer(!is.na(ppg_l1)), ppg_l1 = coalesce(ppg_l1, 0), gsh_l1 = coalesce(gsh_l1, 0),
         has_l2 = as.integer(!is.na(ppg_l2)), ppg_l2 = coalesce(ppg_l2, 0), use = ifelse(pos == "QB", atts, opp), early = as.integer(exp <= 2)) %>%
  filter(!is.na(age))
# outcome for season Y + t
fut <- function(t) st %>% transmute(player_id, season = season - t, f_g = g, f_ppg = ppg, f_tier = tier)

form <- f_tier ~ ppg + gsh + ppg_l1 + gsh_l1 + has_l1 + ppg_l2 + has_l2 + use + ns(age, 3) + pmin(exp, 4) + lpick + undrafted + lpick:early
fit_one <- function(tr) { tr$f_tier <- factor(tr$f_tier, levels = 0:3, ordered = TRUE)
  m <- tryCatch(polr(form, data = tr, Hess = FALSE, method = "logistic"), error = function(e) NULL)
  if (is.null(m)) m <- tryCatch(polr(update(form, . ~ . - ns(age, 3) + age + I(age^2)), data = tr, Hess = FALSE), error = function(e) NULL); m }

# ---------- backtest on fv_01's offseason snapshots ----------
D <- readRDS(file.path(OUT, "fv_scored_players.rds")) %>% filter(snap == "offseason")
RES <- list(); IMP <- list()
for (S in sort(unique(D$season))) {
  te <- D %>% filter(season == S) %>% select(season, player_id, pos, rep, value, matches("^pv[0-5]$"), matches("^a[0-5]$"), actual, naive, dppg = ppg, dgames = games, dweek = week, dlen = len) %>%
    left_join(X %>% select(-pos), by = c("player_id", "season"))
  for (t in 1:NFUT) {
    tr <- X %>% filter(season <= S - 1 - t, season >= 2007, g >= 3) %>% inner_join(fut(t), by = c("player_id", "season")) %>%
      bind_rows(X %>% filter(season <= S - 1 - t, season >= 2007, g >= 3) %>% anti_join(fut(t), by = c("player_id", "season")) %>%
                  mutate(f_g = 0, f_ppg = 0, f_tier = 3))                        # did not play in Y + t = Bench/out
    ev <- rep(NA_real_, nrow(te))
    for (ps in POS) { trp <- tr %>% filter(pos == ps); i <- which(te$pos == ps & !is.na(te$age)); if (!length(i)) next
      m <- fit_one(trp); if (is.null(m)) next
      P <- predict(m, newdata = te[i, ], type = "probs")
      rp <- te$rep[i[1]]
      mt <- sapply(0:3, function(k) { z <- trp %>% filter(f_tier == k); if (!nrow(z)) 0 else mean(pmax(z$f_ppg - rp, 0) * z$f_g) })   # tier average value at this rep
      ev[i] <- as.vector(P %*% mt)
      if (t == 1) IMP[[length(IMP) + 1]] <- tibble(season = S, pos = ps, term = names(coef(m)), coef = coef(m),
                                                    sd = sapply(names(coef(m)), function(n) { mm <- model.matrix(form, trp %>% mutate(f_tier = 0)); if (n %in% colnames(mm)) sd(mm[, n]) else NA })) }
    te[[paste0("cv", t)]] <- ev
  }
  RES[[length(RES) + 1]] <- te
}
R <- bind_rows(RES)
for (t in 1:NFUT) R[[paste0("cv", t)]] <- coalesce(R[[paste0("cv", t)]], R[[paste0("pv", t)]])   # no age in players file: fall back to live
R <- R %>% mutate(chal = pv0 + cv1 * v + cv2 * v^2 + cv3 * v^3 + cv4 * v^4 + cv5 * v^5, blend = (value + chal) / 2)
cat("players without age (fell back to live):", sum(is.na(R$age)), "of", nrow(R), "\n")

# ---------- scoring ----------
ngini <- function(pred, act) { g <- function(s) { o <- order(-s, seq_along(s)); x <- cumsum(act[o]) / sum(act); n <- length(act); sum(x - (1:n) / n) / n }; g(pred) / g(act) }
r3 <- function(d) d %>% mutate(across(where(is.double), ~ round(.x, 3)))
wr <- function(d, f) { write.csv(r3(d), file.path(OUT, f), row.names = FALSE); cat("\n==", f, "\n"); print(as.data.frame(r3(d)), row.names = FALSE) }
options(width = 220)
# per future season, every season where it is over
c1 <- bind_rows(lapply(1:NFUT, function(t) { x <- R %>% filter(!is.na(.data[[paste0("a", t)]])); ac <- x[[paste0("a", t)]]
  lv <- x[[paste0("pv", t)]]; cv <- x[[paste0("cv", t)]]; nv <- pmax(x$dppg - x$rep, 0) * x$dlen * pmin(x$dgames / pmax(x$dweek, 1), 1)
  bs <- x %>% mutate(ac = ac, lv = lv, cv = cv, nv = nv) %>% group_by(season) %>%
    summarise(l = cor(lv, ac, method = "spearman"), c = cor(cv, ac, method = "spearman"), n = cor(nv, ac, method = "spearman"),
              b = cor(lv + cv, ac, method = "spearman"), .groups = "drop")
  tibble(year = t, seasons = paste(range(x$season), collapse = "-"), n = nrow(x),
         spearman_live = mean(bs$l), spearman_challenger = mean(bs$c), spearman_blend = mean(bs$b), spearman_naive = mean(bs$n),
         challenger_wins_seasons = paste0(sum(bs$c > bs$l), "/", nrow(bs)),
         gini_live = ngini(lv, ac), gini_challenger = ngini(cv, ac),
         ratio_live = sum(lv) / sum(ac), ratio_challenger = sum(cv) / sum(ac),
         rmse_live = sqrt(mean((lv - ac)^2)), rmse_challenger = sqrt(mean((cv - ac)^2)), rmse_blend = sqrt(mean(((lv + cv) / 2 - ac)^2))) }))
wr(c1, "c1_challenger_by_future_season.csv")
# full 5-season value, complete seasons, by season and pooled; also top-K
x5 <- R %>% filter(!is.na(actual))
c2 <- x5 %>% group_by(season) %>% summarise(n = n(),
  rmse_live = sqrt(mean((value - actual)^2)), rmse_challenger = sqrt(mean((chal - actual)^2)), rmse_blend = sqrt(mean((blend - actual)^2)),
  live = cor(value, actual, method = "spearman"), challenger = cor(chal, actual, method = "spearman"),
  blend = cor(blend, actual, method = "spearman"), naive = cor(naive, actual, method = "spearman"),
  ratio_live = sum(value) / sum(actual), ratio_challenger = sum(chal) / sum(actual), .groups = "drop")
wr(bind_rows(c2 %>% mutate(season = as.character(season)), c2 %>% summarise(season = "mean", across(-season, mean))), "c2_challenger_five_season.csv")
c3 <- bind_rows(lapply(c(50, 100, 150, 300, Inf), function(K) x5 %>% group_by(season) %>%
  mutate(r1 = rank(-value), r2 = rank(-chal), r3 = rank(-naive)) %>% filter(r1 <= K | r2 <= K | r3 <= K) %>%
  summarise(live = cor(value, actual, method = "spearman"), challenger = cor(chal, actual, method = "spearman"),
            blend = cor(blend, actual, method = "spearman"), naive = cor(naive, actual, method = "spearman"), .groups = "drop") %>%
  summarise(top_k = K, across(c(live, challenger, blend, naive), mean))))
wr(c3, "c3_challenger_top_k.csv")
c4 <- R %>% filter(!is.na(actual)) %>% group_by(pos) %>% summarise(n = n(), live = cor(value, actual, method = "spearman"),
  challenger = cor(chal, actual, method = "spearman"), blend = cor(blend, actual, method = "spearman"), naive = cor(naive, actual, method = "spearman"), .groups = "drop")
wr(c4, "c4_challenger_by_position.csv")
# double lift live vs challenger (course technique): where they disagree, which tracks actual?
c5 <- x5 %>% group_by(season) %>% mutate(l = value / mean(value), c = chal / mean(chal), ac = actual / mean(actual)) %>% ungroup() %>%
  filter(value > 1 | chal > 1) %>% mutate(bin = ntile((c + .01) / (l + .01), 5)) %>% group_by(bin) %>%
  summarise(n = n(), live = mean(l), challenger = mean(c), actual = mean(ac), .groups = "drop")
wr(c5, "c5_double_lift_live_vs_challenger.csv")
# year-1 coefficient sizes (standardized: coef x sd of the input, sign flipped so positive = better tier), averaged over seasons
c6 <- bind_rows(IMP) %>% filter(!grepl("ns\\(age", term)) %>% mutate(std_effect = -coef * sd) %>% group_by(pos, term) %>%
  summarise(std_effect = mean(std_effect, na.rm = TRUE), .groups = "drop") %>% arrange(pos, desc(abs(std_effect)))
wr(c6, "c6_year1_standardized_effects.csv")
# Spearman tie check: ~80% of naive values and ~83% of actual year-1 values are exactly 0, so full-board Spearman rewards
# the naive baseline for matching zeros. Break the ties or drop the double zeros to see the real ranking skill.
c7 <- R %>% filter(!is.na(a1)) %>% mutate(nv1 = pmax(dppg - rep, 0) * dlen * pmin(dgames / pmax(dweek, 1), 1)) %>%
  { bind_rows(mutate(., group = "all players"), filter(., a1 > 0 | nv1 > 0) %>% mutate(group = "scored or naive > 0"), filter(., nv1 > 0) %>% mutate(group = "naive > 0")) } %>%
  group_by(group, season) %>% summarise(live = cor(pv1, a1, method = "spearman"), challenger = cor(cv1, a1, method = "spearman"), naive = cor(nv1, a1, method = "spearman"),
    naive_ties_broken_by_live = cor(nv1 + 1e-6 * pv1, a1, method = "spearman"), live_zeroed_where_naive_zero = cor(ifelse(nv1 == 0, 0, pv1), a1, method = "spearman"), .groups = "drop") %>%
  group_by(group) %>% summarise(across(-season, mean), .groups = "drop")
wr(c7, "c7_year1_spearman_tie_check.csv")
c8 <- x5 %>% { bind_rows(mutate(., group = "all players"), filter(., actual > 0 | naive > 0) %>% mutate(group = "scored or naive > 0")) } %>%
  group_by(group, season) %>% summarise(n = n(), live = cor(value, actual, method = "spearman"), challenger = cor(chal, actual, method = "spearman"),
    blend = cor(blend, actual, method = "spearman"), naive = cor(naive, actual, method = "spearman"), .groups = "drop") %>%
  group_by(group) %>% summarise(across(-season, mean), .groups = "drop")
wr(c8, "c8_five_season_spearman_tie_check.csv")
saveRDS(R, file.path(OUT, "fv_challenger_players.rds"))

png(file.path(OUT, "fv_charts_3_challenger.png"), 1600, 1200, res = 130); par(mfrow = c(2, 2), mar = c(4.5, 4.5, 3, 1))
plot(c1$year, c1$spearman_live, type = "b", pch = 19, col = "#1f5fa8", ylim = c(.3, .8), xlab = "Seasons ahead", ylab = "Spearman (mean over seasons)", main = "Each future season: live vs challenger")
lines(c1$year, c1$spearman_challenger, type = "b", pch = 15, col = "#c2410c"); lines(c1$year, c1$spearman_naive, type = "b", pch = 17, col = "grey50")
legend("topright", c("Live", "Rookie-style challenger", "Naive"), col = c("#1f5fa8", "#c2410c", "grey50"), pch = c(19, 15, 17), bty = "n")
plot(c2$season, c2$live, type = "b", pch = 19, col = "#1f5fa8", ylim = c(.45, .8), xlab = "Snapshot season", ylab = "Spearman", main = "5-season value (offseason)")
lines(c2$season, c2$challenger, type = "b", pch = 15, col = "#c2410c"); lines(c2$season, c2$naive, type = "b", pch = 17, col = "grey50")
lines(c2$season, c2$blend, type = "b", pch = 18, col = "#15803d"); legend("bottomleft", c("Live", "Challenger", "50/50 blend", "Naive"), col = c("#1f5fa8", "#c2410c", "#15803d", "grey50"), pch = c(19, 15, 18, 17), bty = "n", cex = .85)
m <- as.matrix(c3[, c("live", "challenger", "blend", "naive")]); barplot(t(m), beside = TRUE, names.arg = ifelse(is.finite(c3$top_k), paste("Top", c3$top_k), "All"),
  col = c("#1f5fa8", "#c2410c", "#15803d", "grey70"), ylim = c(0, .9), main = "5-season Spearman by board depth", ylab = "Spearman")
legend("topleft", c("Live", "Challenger", "Blend", "Naive"), fill = c("#1f5fa8", "#c2410c", "#15803d", "grey70"), bty = "n", cex = .8, ncol = 2)
plot(c5$bin, c5$actual, type = "b", pch = 19, col = "black", ylim = range(c(c5$live, c5$challenger, c5$actual)), xlab = "Bin (challenger / live ratio, low to high)",
  ylab = "Relative to season average", main = "Double lift: where the two disagree"); lines(c5$bin, c5$live, type = "b", pch = 19, col = "#1f5fa8"); lines(c5$bin, c5$challenger, type = "b", pch = 15, col = "#c2410c")
legend("topleft", c("Actual", "Live", "Challenger"), col = c("black", "#1f5fa8", "#c2410c"), pch = c(19, 19, 15), bty = "n")
dev.off(); cat("\nwrote challenger outputs to", OUT, "\n")
png(file.path(OUT, "fv_charts_4_tie_check.png"), 1600, 650, res = 130); par(mfrow = c(1, 2), mar = c(4.5, 4.5, 3, 1))
m <- as.matrix(c7[match(c("all players", "scored or naive > 0"), c7$group), c("live", "challenger", "naive")])
barplot(t(m), beside = TRUE, names.arg = c("All players", "Scored or naive > 0"), col = c("#1f5fa8", "#c2410c", "grey70"), ylim = c(0, .8),
        main = "Next season: Spearman with and without the zero crowd", ylab = "Spearman"); legend("topright", c("Live", "Challenger", "Naive"), fill = c("#1f5fa8", "#c2410c", "grey70"), bty = "n")
m <- as.matrix(c8[match(c("all players", "scored or naive > 0"), c8$group), c("live", "challenger", "naive")])
barplot(t(m), beside = TRUE, names.arg = c("All players", "Scored or naive > 0"), col = c("#1f5fa8", "#c2410c", "grey70"), ylim = c(0, .8),
        main = "5 seasons: Spearman with and without the zero crowd", ylab = "Spearman")
dev.off()
