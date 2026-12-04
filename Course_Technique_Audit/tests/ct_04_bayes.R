# =============================================================================
# Course-technique test 4 (ATPA 3.5 Bayesian models): logistic regression with a horseshoe prior (rstanarm), per position
# and nested tier, same inputs and in-fold preprocessing as test 1's base elastic net, strict rolling origin only
# (test Y = 2016-2023, train <= Y - 3). Compared with the elastic net base (ct_<set>_oof.csv) on the same players.
#   Horseshoe: most inputs shrunk hard to ~0, a few allowed to stay large (Piironen & Vehtari global scale with a prior
#   guess of 5 relevant inputs). 2 chains x 600 iterations (300 warm-up).
# What only a Bayesian model gives: a full posterior for each player's odds, so every grade and value can carry a range.
#   Checked here: for each class x position, an 80% posterior-predictive interval for the number of hits (draws of the
#   model's odds, then simulated outcomes) -- does the actual count fall inside about 80% of the time?
#   usage: Rscript ct_04_bayes.R pre|post        Outputs: ct_bayes_<set>_oof.csv, ct_bayes_<set>_classpi.csv
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); SET <- if (length(args)) args[1] else "post"
source("ct_common.R"); suppressMessages({ library(rstanarm); library(parallel) })
ROOT <- normalizePath("../.."); D <- if (SET == "pre") load_pre(ROOT) else load_post(ROOT)
NCORE <- as.integer(Sys.getenv("CT_CORES", "2"))
fit_pred <- function(Xtr, y, Xte) {
  ce <- colMeans(Xtr); sc <- apply(Xtr, 2, sd); Z <- scale(Xtr, ce, sc); Zt <- scale(Xte, ce, sc)
  n <- nrow(Z); p <- ncol(Z); p0 <- 5
  df <- data.frame(y = y, Z); nd <- data.frame(Zt); names(nd) <- names(df)[-1]
  f <- suppressWarnings(stan_glm(y ~ ., data = df, family = binomial(), prior = hs(df = 1, global_df = 1, global_scale = p0 / (p - p0) / sqrt(n)),
         prior_intercept = normal(0, 2.5), chains = 2, iter = 600, refresh = 0, seed = 2026, cores = 1, adapt_delta = 0.95))
  posterior_epred(f, newdata = nd, draws = 400)    # draws x players
}
job <- function(P) {
  d <- D[[P]]; out <- list(); pis <- list()
  for (Y in 2016:2023) {
    tr <- d$raw[d$raw$class <= Y - 3, ]; te <- d$raw[d$raw$class == Y, ]; if (!nrow(te)) next
    pp <- d$prep(tr, te); keep <- apply(pp$Xtr, 2, sd) > 0; Xtr <- pp$Xtr[, keep, drop = FALSE]; Xte <- pp$Xte[, keep, drop = FALSE]
    dr <- lapply(1:3, function(k) fit_pred(Xtr, as.integer(tr$tier <= k), Xte))
    dr[[2]] <- pmax(dr[[2]], dr[[1]]); dr[[3]] <- pmax(dr[[3]], dr[[2]])
    o <- data.frame(pos = P, id = d$train$id[d$raw$class == Y], class = Y, scheme = "Rolling")
    for (k in 1:3) { o[[paste0("p", k, "_bayes")]] <- colMeans(dr[[k]]); o[[paste0("lo", k)]] <- apply(dr[[k]], 2, quantile, .1); o[[paste0("hi", k)]] <- apply(dr[[k]], 2, quantile, .9) }
    out[[as.character(Y)]] <- o
    set.seed(Y); for (k in 1:3) { sims <- rowSums(matrix(rbinom(length(dr[[k]]), 1, dr[[k]]), nrow = nrow(dr[[k]])))
      pis[[length(pis) + 1]] <- data.frame(pos = P, class = Y, tier = k, actual = sum(te$tier <= k), expected = sum(colMeans(dr[[k]])),
        pi_lo = quantile(sims, .1), pi_hi = quantile(sims, .9)) }
    cat(P, Y, "\n")
  }
  list(oof = bind_rows(out), pi = bind_rows(pis))
}
R <- mclapply(POSITIONS, job, mc.cores = NCORE)
for (r in R) if (inherits(r, "try-error")) print(r)
write.csv(bind_rows(lapply(R, `[[`, "oof")), sprintf("ct_bayes_%s_oof.csv", SET), row.names = FALSE)
pi <- bind_rows(lapply(R, `[[`, "pi")) %>% mutate(inside = actual >= pi_lo & actual <= pi_hi)
write.csv(pi, sprintf("ct_bayes_%s_classpi.csv", SET), row.names = FALSE)
cat("80% interval coverage of class hit counts:", round(mean(pi$inside), 3), "of", nrow(pi), "\n")
