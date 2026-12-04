# =============================================================================
# Pooling dev build, part 1: post-draft ORDINAL ladder (the live model form) -- research only, nothing live changes.
#   live  per-position ordinalNet ladder exactly as pd_21 "unpen" (live since 2026-11-14): cumulative logit, parallel
#         terms, alpha 0.5, 20 lambdas, log_pick unpenalized, lambda = best class-fold CV log-likelihood
#   pool  ONE ordinalNet ladder over QB/RB/WR/TE: each input = shared column + position column (standardized within
#         position on the training rows), position shifts unpenalized, shared log_pick unpenalized (its position
#         deviations penalized), same tuning
# Strict rolling (Y 2016-2023, train <= Y-3) and leave-one-class-out (2010-2023). Writes ct_post_ladder_oof.csv with
# q1/q2/q3 = P(top tier) / P(top two) / P(any tier) for both models.
# =============================================================================
source("ct_common.R"); suppressMessages(library(ordinalNet)); ROOT <- normalizePath("../..")
D <- load_post(ROOT)
ladder <- function(Xs, y, cls, pf, Xt, nl = 20) {
  y <- factor(y, levels = 1:4, ordered = TRUE); folds <- split(seq_len(nrow(Xs)), cls)
  fit <- ordinalNet(Xs, y, family = "cumulative", link = "logit", alpha = 0.5, parallelTerms = TRUE, nonparallelTerms = FALSE,
                    nLambda = nl, standardize = FALSE, penaltyFactors = pf)
  tune <- tryCatch(ordinalNetTune(Xs, y, lambdaVals = fit$lambdaVals, folds = folds, printProgress = FALSE, warn = FALSE, family = "cumulative",
                   link = "logit", alpha = 0.5, parallelTerms = TRUE, nonparallelTerms = FALSE, standardize = FALSE, penaltyFactors = pf), error = function(e) NULL)
  b <- if (is.null(tune)) length(fit$lambdaVals) %/% 2 else { m <- rowMeans(tune$loglik); m[!is.finite(m)] <- -Inf; which.max(m) }
  p <- matrix(predict(fit, Xt, whichLambda = b, type = "response"), ncol = 4)
  cbind(p[, 1], p[, 1] + p[, 2], p[, 1] + p[, 2] + p[, 3])
}
one_fold <- function(trc, tec) {
  stk <- list(); out <- list()
  for (P in POSITIONS) {
    d <- D[[P]]; tr <- d$raw[trc(d$raw$class), ]; te <- d$raw[tec(d$raw$class), ]; if (!nrow(te)) next
    pp <- d$prep(tr, te); keep <- apply(pp$Xtr, 2, sd) > 0; Xtr <- pp$Xtr[, keep, drop = FALSE]; Xte <- pp$Xte[, keep, drop = FALSE]
    ce <- colMeans(Xtr); sc <- apply(Xtr, 2, sd); Z <- scale(Xtr, ce, sc); Zt <- scale(Xte, ce, sc)
    q <- ladder(Z, tr$tier, tr$class, as.numeric(colnames(Z) != "log_pick"), Zt, if (P == "WR") 25 else 20)
    out[[P]] <- data.frame(pos = P, id = d$train$id[tec(d$raw$class)], class = te$class, pick = te$pick, tier = te$tier,
                           live_q1 = q[, 1], live_q2 = q[, 2], live_q3 = q[, 3])
    stk[[P]] <- list(Z = Z, Zt = Zt, tr = tr)
  }
  allc <- unique(unlist(lapply(stk, function(s) colnames(s$Z))))
  build <- function(w) do.call(rbind, lapply(names(stk), function(P) { Z <- stk[[P]][[w]]; n <- nrow(Z)
    sh <- matrix(0, n, length(allc), dimnames = list(NULL, paste0("s_", allc))); sh[, paste0("s_", colnames(Z))] <- Z
    sp <- do.call(cbind, lapply(names(stk), function(Q) { m <- matrix(0, n, ncol(stk[[Q]]$Z), dimnames = list(NULL, paste0(Q, "_", colnames(stk[[Q]]$Z)))); if (Q == P) m[, ] <- Z; m }))
    dm <- matrix(sapply(names(stk)[-1], function(Q) rep(as.numeric(Q == P), n)), nrow = n, dimnames = list(NULL, paste0("pos_", names(stk)[-1])))
    cbind(dm, sh, sp) }))
  Xs <- build("Z"); Xt <- build("Zt")
  pf <- ifelse(grepl("^pos_", colnames(Xs)) | colnames(Xs) == "s_log_pick", 0, 1)
  q <- ladder(Xs, unlist(lapply(stk, function(s) s$tr$tier)), unlist(lapply(stk, function(s) s$tr$class)), pf, Xt, 25)
  o <- bind_rows(out); o$pool_q1 <- q[, 1]; o$pool_q2 <- q[, 2]; o$pool_q3 <- q[, 3]; o
}
# usage: Rscript ct_07_post_ladder.R [Rolling|LOCO first_year last_year]  (no args = everything; parts run in parallel)
a <- commandArgs(trailingOnly = TRUE); res <- list()
jobs <- if (length(a)) list(list(s = a[1], y = as.integer(a[2]):as.integer(a[3]))) else list(list(s = "Rolling", y = 2016:2023), list(s = "LOCO", y = 2010:2023))
for (j in jobs) for (Y in j$y) {
  trc <- if (j$s == "Rolling") function(c) c <= Y - 3 else function(c) c != Y
  res[[length(res) + 1]] <- one_fold(trc, function(c) c == Y) %>% mutate(scheme = j$s); cat(j$s, Y, "\n") }
f <- if (length(a)) sprintf("ct_post_ladder_oof_%s_%s.csv", a[1], a[2]) else "ct_post_ladder_oof.csv"
write.csv(bind_rows(res), f, row.names = FALSE); cat("done\n")
