# Shared definitions for the scoring-format research (research only).
suppressMessages({ library(dplyr); library(tidyr) })
select <- dplyr::select
POSITIONS <- c("QB", "RB", "WR", "TE")
TIERS <- list(QB = c(8, 16, 24), RB = c(8, 16, 24), WR = c(12, 24, 36), TE = c(6, 12, 18))
# Scoring setups. ppr = points per reception, te_extra = TE premium on top of ppr, ptd = points per passing TD,
# fd = first-down bonus per rushing or receiving first down (never passing), by position.
SETUPS <- list(
  PPR4   = list(label = "Full PPR, 4-pt pass TD (live models)", ppr = 1,   te_extra = 0,   ptd = 4, fd = c(QB = 0, RB = 0,    WR = 0,   TE = 0)),
  HALF4  = list(label = "Half PPR, 4-pt pass TD",               ppr = 0.5, te_extra = 0,   ptd = 4, fd = c(QB = 0, RB = 0,    WR = 0,   TE = 0)),
  STD4   = list(label = "Standard (no PPR), 4-pt pass TD",      ppr = 0,   te_extra = 0,   ptd = 4, fd = c(QB = 0, RB = 0,    WR = 0,   TE = 0)),
  PPR6   = list(label = "Full PPR, 6-pt pass TD",               ppr = 1,   te_extra = 0,   ptd = 6, fd = c(QB = 0, RB = 0,    WR = 0,   TE = 0)),
  HALF6  = list(label = "Half PPR, 6-pt pass TD (League of Lampoons)", ppr = 0.5, te_extra = 0, ptd = 6, fd = c(QB = 0, RB = 0, WR = 0, TE = 0)),
  DCONF  = list(label = "Dynasty Confederates: half PPR, 6-pt pass TD, TE +0.5, 1st downs RB .25 / WR .5 / TE 1",
                ppr = 0.5, te_extra = 0.5, ptd = 6, fd = c(QB = 0, RB = 0.25, WR = 0.5, TE = 1))
)
score_seasons <- function(s, st) {
  s %>% mutate(pts = fp_std + st$ppr * rec + ifelse(position == "TE", st$te_extra * rec, 0) + (st$ptd - 4) * pass_td +
                 coalesce(unname(st$fd[position]), 0) * (rush_fd + rec_fd))
}
# Season rank within position, then best finish and 3-year points over NFL years 1-3 for (gsis_id, class, pos) rows.
outcomes_for <- function(people, s, st) {
  sc <- score_seasons(s, st) %>% filter(position %in% POSITIONS) %>% group_by(season, position) %>%
    mutate(rk = rank(-pts, ties.method = "min")) %>% ungroup()
  people %>% distinct(gsis_id, class, pos) %>% crossing(k = 0:2) %>% mutate(season = class + k) %>% filter(season <= 2025) %>%
    left_join(sc %>% select(gsis_id = player_id, season, spos = position, rk, pts), by = c("gsis_id", "season")) %>%
    mutate(rk = ifelse(!is.na(spos) & spos != pos, NA, rk)) %>%
    group_by(gsis_id, class, pos) %>%
    summarize(n_obs = n(), best = suppressWarnings(min(rk, na.rm = TRUE)), pts3 = sum(pts, na.rm = TRUE), .groups = "drop") %>%
    mutate(best = ifelse(is.finite(best), best, 999), best = ifelse(n_obs == 3, best, NA), pts3 = ifelse(n_obs == 3, pts3, NA))
}
tier_of <- function(best, pos) {
  sapply(seq_along(best), function(i) { b <- best[i]; ct <- TIERS[[pos[i]]]
    if (is.na(b)) NA_integer_ else if (b <= ct[1]) 1L else if (b <= ct[2]) 2L else if (b <= ct[3]) 3L else 4L })
}
season_components <- function() read.csv(gzfile(file.path(SF_DIR, "cache/sf_season_components.csv.gz")), stringsAsFactors = FALSE)
