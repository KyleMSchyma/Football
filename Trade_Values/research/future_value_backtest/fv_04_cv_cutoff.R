# =============================================================================
# Cross-validated hybrid cutoff (Kyle 2026-12-25: "setting the years variable using cv would be the solution")
#   Rscript fv_04_cv_cutoff.R [OUT_DIR]     (run from the Football repo root, after fv_01, fv_02 and fv_03)
#
# Cutoff k = 0..5: future seasons 1..k use the hybrid + games pieces (hg), seasons k+1..5 stay live (pv).
# k = 0 is live, k = 2 is "hybrid yrs 1-2" (A180), k = 5 is "hybrid + games".
# Nested leave-one-season-out: k is chosen on the other four snapshot seasons, then scored on the held-out one.
# Walk-forward: 3-season window, k (0..3) chosen only from windows that had finished before season S.
# =============================================================================
suppressMessages(library(dplyr))
a <- commandArgs(trailingOnly = TRUE)
OUT <- if (length(a) >= 1) a[1] else "Trade_Values/research/future_value_backtest/out"
v <- 1 / 1.15
R <- readRDS(file.path(OUT, "fv_hybrid_players.rds"))
comb <- function(k, H) { s <- R$pv0; for (t in 1:H) s <- s + v^t * R[[paste0(if (t <= k) "hg" else "pv", t)]]; s }
for (k in 0:5) R[[paste0("cut", k)]] <- comb(k, 5)          # "cut" prefix: hg1..hg5 are fv_03's per-season columns
for (k in 0:3) R[[paste0("cut3_", k)]] <- comb(k, 3)
stopifnot(isTRUE(all.equal(R$cut2, R$hyb12)), isTRUE(all.equal(R$cut5, R$hybg)))

M <- c("value", "chal", "hyb", "hybg", "hyb12", "blend", "naive")     # same top-100 board as fv_03
x5 <- R %>% filter(!is.na(actual))
boards <- list(
  top100 = bind_rows(lapply(split(x5, x5$season), function(z) z[Reduce(`|`, lapply(M, function(m) rank(-z[[m]]) <= 100)), ])),
  producing = x5 %>% filter(actual > 0 | naive > 0))
per <- function(d, col, y = "actual") sapply(split(d, d$season), function(z) cor(z[[col]], z[[y]], method = "spearman"))

set.seed(20261225)
res <- list(); folds <- list()
for (g in names(boards)) {
  d <- boards[[g]]
  S <- sapply(0:5, function(k) per(d, paste0("cut", k)))
  pick <- sapply(seq_len(nrow(S)), function(i) which.max(colMeans(S[-i, , drop = FALSE])))
  nested <- S[cbind(seq_len(nrow(S)), pick)]
  res[[g]] <- tibble(group = g, k = c(as.character(0:5), "nested CV"), spearman = c(colMeans(S), mean(nested)))
  folds[[g]] <- tibble(group = g, season = as.integer(rownames(S)), k_chosen = pick - 1, held_out = nested, live = S[, 1], k2 = S[, 3])
  # player bootstrap within season, folds' chosen k held fixed
  b <- replicate(500, {
    z <- d %>% group_by(season) %>% slice_sample(prop = 1, replace = TRUE) %>% ungroup()
    B <- sapply(0:5, function(k) per(z, paste0("cut", k)))
    n <- B[cbind(seq_len(nrow(B)), pick)]
    c(mean(n - B[, 1]), mean(n - B[, 3])) })
  cat(sprintf("\n%s: nested - live %.3f (95%% CI %.3f to %.3f); nested - k2 %.3f (%.3f to %.3f)\n", g,
      mean(nested - S[, 1]), quantile(b[1, ], .025), quantile(b[1, ], .975),
      mean(nested - S[, 3]), quantile(b[2, ], .025), quantile(b[2, ], .975)))
}

W <- R %>% mutate(act3 = a0 + a1 * v + a2 * v^2 + a3 * v^3,
                  nv3 = pmax(dppg - rep, 0) * dlen * pmin(dgames / pmax(dweek, 1), 1) * sum(v^(1:3))) %>%
  filter(!is.na(act3), act3 > 0 | nv3 > 0)
S <- sapply(0:3, function(k) per(W, paste0("cut3_", k), "act3")); yr <- as.integer(rownames(S))
wf <- bind_rows(lapply(yr[yr >= min(yr) + 4], function(s) {
  k <- which.max(colMeans(S[yr <= s - 4, , drop = FALSE])); i <- match(s, yr)
  tibble(season = s, k_chosen = k - 1, chosen = S[i, k], live = S[i, 1], k2 = S[i, 3]) }))

r3 <- function(d) d %>% mutate(across(where(is.double), ~ round(.x, 3)))
wr <- function(d, f) { write.csv(r3(d), file.path(OUT, f), row.names = FALSE); cat("\n==", f, "\n"); print(as.data.frame(r3(d)), row.names = FALSE) }
wr(bind_rows(res), "cv1_cutoff_scores.csv")
wr(bind_rows(folds), "cv2_leave_one_season_out.csv")
wr(wf, "cv3_walk_forward_3yr.csv")
