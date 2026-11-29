# =============================================================================
# Scoring part of the league anchor (research, 2026-11-29): r = (#1 raw) / (top-10 mean raw) for 7 scoring variants and the
# reference scoring, every week of 2023-2026, the 192-league lineup grid, dynasty and redraft.
#   Rscript scripts/scoring_grid.R        (run from research/history_rebuild/scoring)
# Reference rows come from the R32 rebuild (../snapshots, full PPR, no TE premium, 4-pt pass TD, no first-down bonus);
# variants from snapshots/<variant>/ (sc_snapshot.R: the same as-of model refit under that scoring, own EWMA chain).
# Grid math (vals, rep_lines, ratio, GRID) is taken from ../scripts/anchor_grid.R unchanged.
# =============================================================================
src <- readLines("../scripts/anchor_grid.R"); eval(parse(text = src[1:(grep("^# ---------- history", src) - 1)]))
VAR <- tibble::tribble(~variant, ~ppr, ~tep, ~ptd, ~fd,
  "reference", 1, 0, 4, 0, "half", 0.5, 0, 4, 0, "tep0.5", 1, 0.5, 4, 0, "tep1", 1, 1, 4, 0,
  "ptd5", 1, 0, 5, 0, "ptd6", 1, 0, 6, 0, "fd0.5", 1, 0, 4, 0.5, "fd1", 1, 0, 4, 1)
t0 <- Sys.time()
OUT <- bind_rows(lapply(seq_len(nrow(VAR)), function(j) { vr <- VAR[j, ]
  dir <- if (vr$variant == "reference") "../snapshots" else file.path("snapshots", vr$variant)
  fs <- sort(list.files(dir, pattern = "^hv_(\\d{4})_w\\d{2}\\.rds$", full.names = TRUE))
  fs <- fs[as.integer(substr(basename(fs), 4, 7)) >= 2023]
  bind_rows(lapply(fs, function(f) { s <- readRDS(f); L <- s$lg
    if (vr$variant != "reference") stopifnot(isTRUE(all.equal(s$meta$ewma_a, 0.7)))
    b <- L$pl %>% mutate(n_cur = ifelse(pool == 1, 99, 0))
    grid_rows(b, L$sdk, L$v, L$nf, s$meta$season, s$meta$week, nrow(s$redraft) > 0 && max(b$G0) > 0) })) %>%
    mutate(ppr = vr$ppr, tep = vr$tep, ptd = vr$ptd, fd = vr$fd, .before = top1_raw) }))
OUT <- OUT %>% mutate(across(c(top1_raw, top10_mean_raw), ~ round(.x, 3)), r = round(r, 4))
write.csv(OUT, "scoring_grid.csv", row.names = FALSE)
cat("scoring grid:", nrow(OUT), "rows in", round(as.numeric(difftime(Sys.time(), t0, units = "secs"))), "s\n")
cnt <- OUT %>% distinct(ppr, tep, ptd, fd, season, week) %>% count(ppr, tep, ptd, fd, season); print(as.data.frame(cnt))

# summary: mean r by variant and season (all 192 leagues), and the difference to the reference on the same league-week
key <- c("season", "week", "kind", "teams", "sf", "rb", "wr", "te", "flex")
ref <- OUT %>% filter(ppr == 1, tep == 0, ptd == 4, fd == 0) %>% select(all_of(key), r_ref = r)
lab <- function(d) with(d, ifelse(ppr == 0.5, "half PPR", ifelse(tep > 0, paste0("TE prem ", tep), ifelse(ptd != 4, paste0("pass TD ", ptd),
  ifelse(fd > 0, paste0("1st down ", fd), "reference")))))
SM <- OUT %>% mutate(variant = lab(.)) %>% left_join(ref, by = key) %>% group_by(kind, variant, season) %>%
  summarise(mean_r = mean(r, na.rm = TRUE), mean_r_ref = mean(r_ref, na.rm = TRUE), mean_diff = mean(r - r_ref, na.rm = TRUE),
            sd_diff = sd(r - r_ref, na.rm = TRUE), .groups = "drop") %>% mutate(across(where(is.double), ~ round(.x, 3)))
write.csv(SM, "scoring_grid_summary.csv", row.names = FALSE)
options(width = 200); print(as.data.frame(SM), row.names = FALSE)
# reference league only (12 tm SF 2/3/1, no flex)
RL <- OUT %>% filter(teams == 12, sf == 1, rb == 2, wr == 3, te == 1, flex == 0) %>% mutate(variant = lab(.)) %>%
  group_by(kind, variant) %>% summarise(mean_r = round(mean(r, na.rm = TRUE), 3), .groups = "drop")
cat("\nreference league, 2023-2026:\n"); print(as.data.frame(RL), row.names = FALSE)
