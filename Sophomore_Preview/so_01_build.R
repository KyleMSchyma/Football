# =============================================================================
# Sophomore preview, step 1: build sophomore-snapshot inputs
#   (a) for every 2010-2023 pool player with a known NFL outcome (the backtest), and
#   (b) for the true sophomores of 2026 (high-school class 2025, still in college in 2026),
#       the earliest players eligible for the 2028 draft.
# Also lists the redshirt sophomores (HS class 2024, no college stats before 2025): they are
# 2027-eligible on paper and already sit in the live 2027 pool, but most will be 2028 picks.
# Outputs: soph_out/so_snap_hist.rds, so_snap_2028.rds, so_rs_soph_ids.csv, so_coverage.csv,
#          so_invisible_hits.csv; log printed.
# =============================================================================
source("pd_common.R")
source("so_common.R")
load_pd01_env()
cat("\nath rows:", nrow(ath), "  with hs_est:", sum(!is.na(ath$hs_est)), "\n")

live <- readRDS("pd_pool.rds")
hist_live <- live %>% filter(outcome_known, class %in% TRAIN_CLASSES)
FEAT_ALL <- unique(unlist(FEATS))
keep_cols <- c("athlete_id", "position", FEAT_ALL, "p_year", "p_team", "level", "snap_max_vol")

# (a) backtest snapshots, attached to the live pool's outcomes
snap_h <- bind_rows(lapply(POSITIONS, function(P)
  snap_build(P, ath %>% filter(athlete_id %in% hist_live$athlete_id[hist_live$position == P]))))
snap_h <- snap_h %>% select(any_of(keep_cols)) %>%
  inner_join(hist_live %>% select(athlete_id, position, name, class, drafted, round, pick, best, tier, total_pts_3yr),
             by = c("athlete_id", "position")) %>%
  mutate(y1 = as.integer(tier == 1), y2 = as.integer(tier <= 2), y3 = as.integer(tier <= 3))
check("one snapshot row per historical player", !any(duplicated(snap_h[, c("athlete_id", "position")])))
saveRDS(snap_h, "soph_out/so_snap_hist.rds")

# coverage: who is visible at the sophomore stage, and which hits are invisible?
# (PC fix: helper columns vis / dr, so summarize() does not overwrite visible / drafted with their
#  counts before the later columns use them)
cov <- hist_live %>% mutate(vis = paste(athlete_id, position) %in% paste(snap_h$athlete_id, snap_h$position),
                            dr = drafted == 1) %>%
  group_by(position) %>%
  summarize(pool = n(), visible = sum(vis), drafted = sum(dr), drafted_visible = sum(dr & vis),
            top_hits = sum(tier == 1), top_hits_visible = sum(tier == 1 & vis),
            any_hits = sum(tier <= 3), any_hits_visible = sum(tier <= 3 & vis), .groups = "drop")
cat("\n===== Coverage: 2010-2023 pool players with a qualifying season in their first two college years =====\n")
print(as.data.frame(cov), row.names = FALSE); write.csv(cov, "soph_out/so_coverage.csv", row.names = FALSE)
inv <- hist_live %>% filter(tier <= 3, !(paste(athlete_id, position) %in% paste(snap_h$athlete_id, snap_h$position))) %>%
  transmute(position, class, name, p_team, drafted, round, pick, tier, best, yrs_since_hs, recruit_missing, college_seasons) %>%
  arrange(position, tier, class)
write.csv(inv, "soph_out/so_invisible_hits.csv", row.names = FALSE)
cat("\ntop-tier hits invisible at the sophomore stage:\n")
print(as.data.frame(inv %>% filter(tier == 1)), row.names = FALSE)

# (b) 2028 board: true sophomores (HS class 2025) who played in 2026 and are not in the NFL
cand <- ath %>% filter(hs_est == 2025, last_season == 2026, is.na(nfl_pos))
cat("\nHS-2025 college players with 2026 stats:", nrow(cand), " by position:\n"); print(table(cand$position))
snap_28 <- bind_rows(lapply(POSITIONS, function(P) snap_build(P, cand))) %>% mutate(class = 2028L) %>%
  select(any_of(c(keep_cols, "player", "recruit_rating", "recruit_stars", "hs_year", "recruit_missing", "first_season")))
cat("2028 board (passes the productivity floor) by position:\n"); print(table(snap_28$position))
saveRDS(snap_28, "soph_out/so_snap_2028.rds")

# redshirt sophomores: HS 2024, first cfbd season 2025 or later, still in college in 2026 (already in the 2027 pool)
rs <- ath %>% filter(hs_est == 2024, last_season == 2026, first_season >= 2025, is.na(nfl_pos)) %>%
  select(athlete_id, position, player, first_season, hs_year)
rs <- rs %>% filter(athlete_id %in% live$athlete_id[live$class == 2027])
cat("\nredshirt sophomores in the live 2027 pool:", nrow(rs), "\n"); print(table(rs$position))
write.csv(rs, "soph_out/so_rs_soph_ids.csv", row.names = FALSE)

# sanity: well-known true sophomores should appear
for (nm in c("Bryce Underwood", "Dakorien Moore", "Tavien St. Clair")) {
  hit <- snap_28 %>% filter(str_detect(str_to_lower(player), str_to_lower(nm)))
  cat(sprintf("check %-18s in 2028 snapshot: %s\n", nm, if (nrow(hit)) paste(hit$position, hit$p_team, collapse = "; ") else "NOT FOUND"))
}
