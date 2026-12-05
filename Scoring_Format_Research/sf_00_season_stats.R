# =============================================================================
# Scoring-format research, step 0 (Kyle 2026-12-05; research only, nothing live changes).
# Downloads nflverse weekly player stats (stats_player release, 2010-2025, regular season) and keeps one row per
# player-season with the stat components each scoring setup needs. Writes cache/sf_season_components.csv.gz.
#   Run: Rscript sf_00_season_stats.R   (from Scoring_Format_Research/)
# =============================================================================
suppressMessages({ library(dplyr) })
dir.create("cache", showWarnings = FALSE)
url <- "https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_%d.csv.gz"
num0 <- function(x) { x <- suppressWarnings(as.numeric(x)); x[is.na(x)] <- 0; x }
out <- list()
for (y in 2010:2025) {
  f <- file.path(tempdir(), sprintf("sp_%d.csv.gz", y))
  if (!file.exists(f)) download.file(sprintf(url, y), f, quiet = TRUE, mode = "wb")
  w <- read.csv(gzfile(f), stringsAsFactors = FALSE) %>% filter(season_type == "REG")
  out[[as.character(y)]] <- w %>% group_by(player_id, season) %>%
    summarize(position = first(position), name = first(player_display_name), games = n_distinct(week),
              fp_std = sum(num0(fantasy_points)), fp_ppr = sum(num0(fantasy_points_ppr)),
              rec = sum(num0(receptions)), pass_td = sum(num0(passing_tds)),
              rush_fd = sum(num0(rushing_first_downs)), rec_fd = sum(num0(receiving_first_downs)),
              pass_fd = sum(num0(passing_first_downs)), .groups = "drop")
  cat(y, nrow(out[[as.character(y)]]), "\n")
}
s <- bind_rows(out)
cat("check: PPR - standard = receptions in", round(mean(abs(s$fp_ppr - s$fp_std - s$rec) < 0.05), 4), "of player-seasons\n")
write.csv(s, gzfile("cache/sf_season_components.csv.gz"), row.names = FALSE)
