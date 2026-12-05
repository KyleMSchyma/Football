# Multi-state research, step 2: significance of the "still playing" calibration gain, and who comes back after a season out.
# Reads ms_out/ms_bt.rds from ms_01_backtest.R. Run in the same folder: Rscript ms_02_extra.R
suppressMessages(library(dplyr))
OUT <- "ms_out"; X <- readRDS(file.path(OUT, "ms_bt.rds")); cal <- X$cal
cal$pid <- rep(X$runs$live$player_id, 5)
set.seed(2026); idx <- split(seq_len(nrow(cal)), cal$pid)
bs <- bind_rows(lapply(1:5, function(tt) { r0 <- which(cal$t == tt); cc <- cal[r0, ]; ix <- split(seq_len(nrow(cc)), cc$pid)
  st <- function(r) c(brier = mean((cc$ms_h_play[r] - cc$actual_play[r])^2) - mean((cc$live_play[r] - cc$actual_play[r])^2),
                      rmse_games = sqrt(mean((cc$ms_h_g[r] - cc$actual_g[r])^2)) - sqrt(mean((cc$live_g[r] - cc$actual_g[r])^2)))
  pt <- st(seq_len(nrow(cc))); bd <- t(replicate(1000, st(unlist(ix[sample(names(ix), replace = TRUE)], use.names = FALSE))))
  data.frame(t = tt, metric = names(pt), diff_ms_h_minus_live = round(pt, 4), lo = round(apply(bd, 2, quantile, .025), 4), hi = round(apply(bd, 2, quantile, .975), 4)) }))
print(bs); write.csv(bs, file.path(OUT, "ms_boot_play.csv"), row.names = FALSE)
# comebacks: share of players back the next season after one / two seasons out, by position and age band (all seasons)
cb <- X$PAN %>% filter(yrs_out > 0) %>% mutate(back = nx != "Out", ageband = cut(age, c(0, 26, 29, 32, 99), c("<26", "26-28", "29-31", "32+"))) %>%
  group_by(yrs_out, pos, ageband) %>% summarise(n = n(), back = round(mean(back), 3), back_as_starter = round(mean(nx == "Start"), 3), .groups = "drop")
print(as.data.frame(cb)); write.csv(cb, file.path(OUT, "ms_comebacks.csv"), row.names = FALSE)
# value of comebacks the live model ignores: backtest points scored in seasons after a 0-game season
b <- X$runs$live; AG <- b$AG; AV <- b$AV
after_gap <- sapply(seq_len(nrow(b)), function(j) { g <- AG[j, ]; z <- which(g == 0); if (!length(z)) return(0); k <- min(z)
  if (k >= 5) return(0); sum(AV[j, (k + 1):5] * (1 / 1.15)^((k + 1):5)) })
cat("share of 5-season actual value scored after a season with 0 games:", round(sum(after_gap) / sum(b$actual), 4), "\n")
cat("players with any such points:", sum(after_gap > 0), "of", nrow(b), "\n")
write.csv(data.frame(share_value_after_zero_season = sum(after_gap) / sum(b$actual), players = sum(after_gap > 0), n = nrow(b)),
          file.path(OUT, "ms_value_after_gap.csv"), row.names = FALSE)
