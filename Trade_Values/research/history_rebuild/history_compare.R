# =============================================================================
# R32: old history (Football_repo/Trade_Values/history: no EWMA, #1 = 100k) vs the rebuild (EWMA 0.7, top-10 anchor).
#   Rscript history_compare.R        (run from research/history_rebuild, after hv_02 has scored both)
# Per season and format:
#   drop10    top-24 players by the previous week's rank, consecutive weeks of one season (week >= 2), share of weeks with a
#             10%+ drop of the published 100k value (same definition as research/steadiness_rerun sv_score.R)
#   spearman, top24_hit  mean over snapshots of the hv_02 track-record scores, all positions (dynasty from 2021 is
#             "so far": its 5-season window is not over)
#   median_top1_100k / median_top1_raw  median over the season's weeks of the #1 player's value
# Also the 2026 latest-week board check against the live published boards.
# =============================================================================
suppressMessages(library(dplyr))
RS <- "C:/Users/kylem/Documents/R Studio"
OLD <- file.path(RS, "Football_repo/Trade_Values/history"); NEW <- "."
rd <- function(dir) bind_rows(lapply(sort(list.files(dir, pattern = "^hv_\\d{4}_w\\d{2}\\.rds$", full.names = TRUE)), function(f) {
  s <- readRDS(f); m <- s$meta
  bind_rows(s$dynasty %>% transmute(kind = "dynasty", player_id, name, pos, rank, value, value_100k),
            s$redraft %>% transmute(kind = "redraft", player_id, name, pos, rank, value, value_100k)) %>%
    mutate(season = m$season, week = m$week) }))
O <- rd(file.path(OLD, "snapshots")); N <- rd(file.path(NEW, "snapshots"))
cat("old snapshots:", n_distinct(paste(O$season, O$week)), " new:", n_distinct(paste(N$season, N$week)), "\n")
drops <- function(x) x %>% arrange(kind, player_id, season, week) %>% group_by(kind, player_id, season) %>%
  mutate(pv = lag(value_100k), pr = lag(rank), pw = lag(week)) %>% ungroup() %>%
  filter(!is.na(pr), pr <= 24, week == pw + 1, week >= 2, pv > 0) %>%
  group_by(season, kind) %>% summarise(n_top24_weeks = n(), drop10 = mean(value_100k / pv - 1 < -0.10),
                                       drop20 = mean(value_100k / pv - 1 < -0.20), .groups = "drop")
top1 <- function(x) x %>% filter(rank == 1) %>% group_by(season, kind) %>%
  summarise(snapshots = n(), median_top1_100k = median(value_100k), median_top1_raw = median(value), .groups = "drop")
tr <- function(f) read.csv(f) %>% filter(pos == "ALL") %>% group_by(season, kind) %>%
  summarise(spearman = mean(spearman), top24_hit = mean(top_hit, na.rm = TRUE), complete = all(complete), .groups = "drop")
TO <- tr(file.path(OLD, "hv_track_record_by_snapshot.csv")); TN <- tr(file.path(NEW, "scored/hv_track_record_by_snapshot.csv"))
J <- function(a, b, by = c("season", "kind")) full_join(a, b, by = by, suffix = c("_old", "_new"))
C <- J(drops(O), drops(N)) %>% full_join(J(top1(O), top1(N)), by = c("season", "kind")) %>% full_join(J(TO %>% select(-complete), TN), by = c("season", "kind")) %>%
  transmute(season, kind, snapshots = snapshots_new, drop10_old, drop10_new, drop20_old, drop20_new,
            spearman_old, spearman_new, top24_hit_old, top24_hit_new, track_record = ifelse(is.na(complete), "not scored", ifelse(complete, "complete", "so far")),
            median_top1_100k_old, median_top1_100k_new, median_top1_raw_old, median_top1_raw_new) %>%
  arrange(kind, season) %>% mutate(across(c(starts_with("drop"), starts_with("spearman"), starts_with("top24")), ~ round(.x, 3)),
                                   across(starts_with("median"), ~ round(.x, 1)))
# all-seasons rows (snapshot-weighted for track record, top-24-week-weighted for drops)
write.csv(C, "history_compare.csv", row.names = FALSE, na = "")
options(width = 250); print(as.data.frame(C))
cat("\nmean over seasons:\n")
print(as.data.frame(C %>% group_by(kind) %>% summarise(across(c(drop10_old, drop10_new, drop20_old, drop20_new, spearman_old, spearman_new,
  top24_hit_old, top24_hit_new), ~ round(mean(.x, na.rm = TRUE), 3)), median_top1_100k_new = median(median_top1_100k_new))))

# ---------- 2026 latest week: rebuilt board vs the live published boards ----------
LW <- max(N$week[N$season == 2026])
nb <- readRDS(sprintf("snapshots/hv_2026_w%02d.rds", LW)); ob <- readRDS(file.path(OLD, sprintf("snapshots/hv_2026_w%02d.rds", LW)))
live_d <- read.csv(file.path(RS, "Football2_Dynasty/dv_v4_board.csv")); live_r <- read.csv(file.path(RS, "Football2_Dynasty/dv_ros_2026_board.csv"))
pub_d <- read.csv(file.path(RS, "ProspectActuary/trade-values/data/dynasty_trade_values.csv"))
pub_r <- read.csv(file.path(RS, "ProspectActuary/trade-values/data/redraft_trade_values.csv"))
key <- function(d) paste(d$name, d$pos)
cmp <- function(lab, live, lv, lr, rb, top = 100) {
  live <- live %>% mutate(k = key(.)) %>% arrange(lr(.)) %>% head(top)
  rb <- rb %>% mutate(k = key(.))
  m <- match(live$k, rb$k); d <- rb$value_100k[m] - lv(live); rk <- rb$rank[m] - lr(live)
  # common scale: the live 100k values re-anchored with the top-10 rule (constant from the live board's own top 10)
  c_ <- if (grepl("dynasty", lab)) 1.33 else 1.31
  lv_all <- sort(lv(live), decreasing = TRUE); res <- 1e5 / (c_ * mean(lv_all[1:10]))
  d2 <- rb$value_100k[m] - lv(live) * res
  tibble(comparison = lab, top = top, matched = sum(!is.na(m)), max_abs_value_diff = max(abs(d), na.rm = TRUE),
         median_abs_value_diff = median(abs(d), na.rm = TRUE),
         max_abs_diff_rescaled = max(abs(d2), na.rm = TRUE), median_abs_diff_rescaled = median(abs(d2), na.rm = TRUE),
         max_abs_rank_change = max(abs(rk), na.rm = TRUE), median_abs_rank_change = median(abs(rk), na.rm = TRUE),
         share_same_rank = mean(rk == 0, na.rm = TRUE), rebuilt_top1 = rb$name[rb$rank == 1], live_top1 = live$name[1],
         rebuilt_top1_100k = rb$value_100k[rb$rank == 1])
}
BC <- bind_rows(
  cmp("dynasty: rebuilt vs live dv_v4_board.csv", live_d, function(x) x$value_100k, function(x) x$rank, nb$dynasty),
  cmp("dynasty: rebuilt vs published site csv", pub_d, function(x) x$trade_value, function(x) x$rank, nb$dynasty),
  cmp("dynasty: rebuilt vs old history (same week, no EWMA, #1=100k)", ob$dynasty, function(x) x$value_100k, function(x) x$rank, nb$dynasty),
  cmp("redraft: rebuilt vs live dv_ros_2026_board.csv", live_r, function(x) x$value_100k, function(x) x$rank, nb$redraft),
  cmp("redraft: rebuilt vs published site csv", pub_r, function(x) x$trade_value, function(x) x$rank, nb$redraft, top = min(100, nrow(pub_r))),
  cmp("redraft: rebuilt vs old history (same week, no EWMA, #1=100k)", ob$redraft, function(x) x$value_100k, function(x) x$rank, nb$redraft)) %>%
  mutate(week = LW, across(where(is.double), ~ round(.x, 3)))
write.csv(BC, "board_check_2026.csv", row.names = FALSE)
cat("\n2026 week", LW, "board check (top 100 of the live board):\n"); print(as.data.frame(BC))
cat("\nrebuilt EWMA log at week", LW, ":", nb$meta$ewma_log, "\n")
