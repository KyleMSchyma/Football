# =============================================================================
# Course-technique tests 1, 2 and 5 (Kyle 2026-12-03 "all of them"; research only, nothing live changes)
#   usage: Rscript ct_01_pool_weights.R pre|post    (run from Course_Technique_Audit/tests)
# Every variant is an elastic-net logistic per nested tier target (y1 top, y2 top two, y3 any), made nested afterwards,
# with the same in-fold preprocessing as the live scripts; post-draft keeps log_pick unpenalized as live (A8).
#   base     per-position enet, alpha 0.5, lambda.min by class-grouped CV (the live enet recipe)
#   alpha    PA 4.4: alpha chosen with lambda from {0.1, 0.3, 0.5, 0.7, 0.9, 1} by the same inner CV  (test 5)
#   w8       PA 4.2 prior weights: class weight 0.5^((newest training class - class) / 8)            (test 2)
#   pool     ATPA 3.3 partial pooling: all four positions in one fit. Each input (standardized within position on the
#            training rows) enters twice: a SHARED column (same effect for every position that has it) and a
#            position-specific column (that position's deviation). The penalty shrinks deviations toward the shared
#            effect, so thin positions borrow strength (credibility for coefficients). Position intercepts unpenalized;
#            post-draft shared log_pick unpenalized, its position deviations penalized.                (test 1)
#   pool_w8  pool + w8
#   pick     (post only) pick-only logistic, the benchmark the post model is compared to
#   H = 8 and the alpha grid were fixed before any result was seen.
# Validation: strict rolling origin (test Y = 2016-2023, train <= Y - 3) and leave-one-class-out (2010-2023).
# Outputs: ct_<set>_oof.csv (one row per player x scheme), then ct_02_score.R scores them.
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); SET <- if (length(args)) args[1] else "pre"
source("ct_common.R"); ROOT <- normalizePath("../..")
D <- if (SET == "pre") load_pre(ROOT) else load_post(ROOT)
ALPHAS <- c(0.1, 0.3, 0.5, 0.7, 0.9, 1); H <- 8
cat("set", SET, sapply(D, function(d) nrow(d$train)), "\n")

cvfit <- function(X, y, cls, alpha = 0.5, w = NULL, pf = NULL) {
  pf <- pf %||% rep(1, ncol(X))
  tryCatch(suppressWarnings(cv.glmnet(X, y, family = "binomial", alpha = alpha, foldid = as.integer(factor(cls)),
                                      weights = w, penalty.factor = pf)), error = function(e) NULL)
}
prd <- function(f, X, y) if (is.null(f)) rep(mean(y), nrow(X)) else as.numeric(predict(f, X, s = "lambda.min", type = "response"))
wts <- function(cls) 0.5^((max(cls) - cls) / H)

one_fold <- function(trc, tec) {   # trc/tec: functions picking training / test classes
  per <- list(); stk <- list()
  for (P in POSITIONS) {
    d <- D[[P]]; tr <- d$raw[trc(d$raw$class), ]; te <- d$raw[tec(d$raw$class), ]
    if (!nrow(te)) next
    pp <- d$prep(tr, te); keep <- apply(pp$Xtr, 2, sd) > 0
    Xtr <- pp$Xtr[, keep, drop = FALSE]; Xte <- pp$Xte[, keep, drop = FALSE]
    pf <- as.numeric(!colnames(Xtr) %in% d$unpen)
    o <- data.frame(pos = P, id = d$train$id[tec(d$raw$class)], class = te$class, tier = te$tier)
    for (k in 1:3) {
      y <- as.integer(tr$tier <= k); o[[paste0("y", k)]] <- as.integer(te$tier <= k)
      o[[paste0("p", k, "_null")]] <- mean(y)
      f <- cvfit(Xtr, y, tr$class, pf = pf); o[[paste0("p", k, "_base")]] <- prd(f, Xte, y)
      fa <- lapply(ALPHAS, function(a) cvfit(Xtr, y, tr$class, alpha = a, pf = pf))
      cv <- sapply(fa, function(z) if (is.null(z)) Inf else min(z$cvm)); o[[paste0("p", k, "_alpha")]] <- prd(fa[[which.min(cv)]], Xte, y)
      o[[paste0("a", k)]] <- ALPHAS[which.min(cv)]
      o[[paste0("p", k, "_w8")]] <- prd(cvfit(Xtr, y, tr$class, w = wts(tr$class), pf = pf), Xte, y)
      if (SET == "post") o[[paste0("p", k, "_pick")]] <- as.numeric(predict(glm(y ~ log_pick, binomial, data = data.frame(y = y, log_pick = tr$log_pick)),
                                                                           data.frame(log_pick = te$log_pick), type = "response"))
    }
    ce <- colMeans(Xtr); sc <- apply(Xtr, 2, sd)
    stk[[P]] <- list(Ztr = scale(Xtr, ce, sc), Zte = scale(Xte, ce, sc), tr = tr, o = o)
    per[[P]] <- o
  }
  # ---- pooled fit over the positions present ----
  allc <- unique(unlist(lapply(stk, function(s) colnames(s$Ztr))))
  build <- function(which) {
    do.call(rbind, lapply(names(stk), function(P) {
      Z <- stk[[P]][[which]]; n <- nrow(Z)
      sh <- matrix(0, n, length(allc), dimnames = list(NULL, paste0("s_", allc))); sh[, paste0("s_", colnames(Z))] <- Z
      sp <- do.call(cbind, lapply(names(stk), function(Q) { m <- matrix(0, n, ncol(stk[[Q]]$Ztr), dimnames = list(NULL, paste0(Q, "_", colnames(stk[[Q]]$Ztr))))
        if (Q == P) m[, ] <- Z; m }))
      dm <- sapply(names(stk)[-1], function(Q) rep(as.numeric(Q == P), n)); if (is.null(dim(dm))) dm <- matrix(dm, nrow = n)
      colnames(dm) <- paste0("pos_", names(stk)[-1]); cbind(dm, sh, sp) }))
  }
  Xs <- build("Ztr"); Xt <- build("Zte")
  cls <- unlist(lapply(stk, function(s) s$tr$class)); tiers <- unlist(lapply(stk, function(s) s$tr$tier))
  pf <- ifelse(grepl("^pos_", colnames(Xs)) | colnames(Xs) %in% paste0("s_", unique(unlist(lapply(D, `[[`, "unpen")))), 0, 1)
  for (k in 1:3) {
    y <- as.integer(tiers <= k)
    p0 <- prd(cvfit(Xs, y, cls, pf = pf), Xt, y); p1 <- prd(cvfit(Xs, y, cls, w = wts(cls), pf = pf), Xt, y)
    st <- 0; for (P in names(stk)) { n <- nrow(stk[[P]]$Zte); per[[P]][[paste0("p", k, "_pool")]] <- p0[st + 1:n]
      per[[P]][[paste0("p", k, "_pool_w8")]] <- p1[st + 1:n]; st <- st + n }
  }
  bind_rows(per)
}
nest <- function(o) { for (m in sub("^p1_", "", grep("^p1_", names(o), value = TRUE))) {
  o[[paste0("p2_", m)]] <- pmax(o[[paste0("p2_", m)]], o[[paste0("p1_", m)]]); o[[paste0("p3_", m)]] <- pmax(o[[paste0("p3_", m)]], o[[paste0("p2_", m)]]) }; o }

res <- list()
for (Y in 2016:2023) { res[[length(res) + 1]] <- nest(one_fold(function(c) c <= Y - 3, function(c) c == Y)) %>% mutate(scheme = "Rolling"); cat("Rolling", Y, "\n") }
for (Y in 2010:2023) { res[[length(res) + 1]] <- nest(one_fold(function(c) c != Y, function(c) c == Y)) %>% mutate(scheme = "LOCO"); cat("LOCO", Y, "\n") }
oof <- bind_rows(res); write.csv(oof, sprintf("ct_%s_oof.csv", SET), row.names = FALSE)
cat("done", nrow(oof), "\n")
