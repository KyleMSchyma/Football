# =============================================================================
# Step 2: does a model trained on each scoring setup's tiers beat the live (full PPR, 4-pt) model scored on that
# setup's tiers?  usage: Rscript sf_02_backtest.R pre|post
#   keep   = live recipe trained on full-PPR 4-pt tiers (what the site shows today), scored against setup S outcomes
#   refit  = the same recipe trained on setup S tiers, scored against setup S outcomes
# Recipe = Course_Technique_Audit "base": per-position elastic-net logistic per nested tier rung (top / top two / any),
# alpha 0.5, lambda.min by class-grouped CV, live in-fold preprocessing; post-draft keeps log_pick unpenalized.
# (ordinalNet can't be installed in the cloud container, so the post-draft ladder is the per-rung stand-in used in
#  PR #74 / #75.) Folds: strict rolling (test 2016-2023, train <= Y - 3) and leave-one-class-out 2010-2023.
# A setup whose training tiers equal an earlier setup's at a position reuses that fit (identical by construction).
# Writes out/sf_<set>_oof.csv: one row per player x scheme, with y and p for every setup.
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); SET <- if (length(args)) args[1] else "pre"
SF_DIR <- getwd(); source("sf_common.R")
source("../Course_Technique_Audit/tests/ct_common.R"); ROOT <- normalizePath("..")
suppressMessages(library(parallel))
D <- if (SET == "pre") load_pre(ROOT) else load_post(ROOT)
oc <- read.csv(sprintf("out/sf_outcomes_%s.csv", SET), stringsAsFactors = FALSE)
oc$id <- if (SET == "pre") paste(oc$athlete_id, oc$class) else paste(oc$pos, oc$class, oc$pick)
S_ALL <- names(SETUPS)
cvfit <- function(X, y, cls, pf) tryCatch(suppressWarnings(cv.glmnet(X, y, family = "binomial", alpha = 0.5, foldid = as.integer(factor(cls)), penalty.factor = pf)), error = function(e) NULL)
prd <- function(f, X, y) if (is.null(f)) rep(mean(y), nrow(X)) else as.numeric(predict(f, X, s = "lambda.min", type = "response"))

run_pos <- function(P) {
  set.seed(2026)
  d <- D[[P]]; raw <- d$raw; raw$id <- d$train$id
  m <- oc %>% filter(pos == P) %>% select(id, starts_with("tier_"), starts_with("pts_"))
  raw <- raw %>% left_join(m, by = "id"); stopifnot(mean(!is.na(raw$tier_PPR4)) > 0.99, all(raw$tier_PPR4 == raw$tier, na.rm = TRUE))
  raw <- raw %>% filter(!is.na(tier_PPR4))
  fold <- function(trc, tec, scheme, Y) {
    tr <- raw[trc(raw$class), ]; te <- raw[tec(raw$class), ]; if (!nrow(te)) return(NULL)
    pp <- d$prep(tr, te); keep <- apply(pp$Xtr, 2, sd) > 0; Xtr <- pp$Xtr[, keep, drop = FALSE]; Xte <- pp$Xte[, keep, drop = FALSE]
    pf <- as.numeric(!colnames(Xtr) %in% d$unpen)
    o <- data.frame(pos = P, id = te$id, name = te$name %||% NA, class = te$class, pick = te$pick %||% NA, scheme = scheme)
    fitted <- list()
    for (S in S_ALL) {
      ty <- tr[[paste0("tier_", S)]]; key <- paste(ty, collapse = "")
      o[[paste0("tier_", S)]] <- te[[paste0("tier_", S)]]; o[[paste0("pts_", S)]] <- te[[paste0("pts_", S)]]
      if (!is.null(fitted[[key]])) { pr <- fitted[[key]] } else {
        pr <- sapply(1:3, function(k) { y <- as.integer(ty <= k); prd(cvfit(Xtr, y, tr$class, pf), Xte, y) })
        if (is.null(dim(pr))) pr <- matrix(pr, nrow = 1)
        pr[, 2] <- pmax(pr[, 2], pr[, 1]); pr[, 3] <- pmax(pr[, 3], pr[, 2]); fitted[[key]] <- pr }
      for (k in 1:3) o[[paste0("p", k, "_", S)]] <- pr[, k]
      for (k in 1:3) o[[paste0("null", k, "_", S)]] <- mean(ty <= k)
    }
    o$distinct_fits <- length(fitted); o
  }
  res <- list()
  for (Y in 2016:2023) res[[length(res) + 1]] <- fold(function(c) c <= Y - 3, function(c) c == Y, "Rolling", Y)
  for (Y in 2010:2023) res[[length(res) + 1]] <- fold(function(c) c != Y, function(c) c == Y, "LOCO", Y)
  cat(P, "done\n"); bind_rows(res)
}
oof <- bind_rows(mclapply(POSITIONS, run_pos, mc.cores = 4))
write.csv(oof, sprintf("out/sf_%s_oof.csv", SET), row.names = FALSE); cat("rows", nrow(oof), "\n")
