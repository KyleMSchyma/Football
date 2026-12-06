# =============================================================================
# Sophomore preview (research only, 2026-12-06): shared helpers
#
# Question (Kyle): can we get a glimpse of the 2028 class by rating current college sophomores?
# Approach: rebuild the live pre-draft inputs from a "sophomore snapshot" (only a player's first two
# college years after high school), backtest how well that snapshot predicted NFL tiers for the
# 2010-2023 classes, then grade the true sophomores of 2026 (HS class 2025) as an early 2028 watchlist.
#
# Run from a COPY of the PreDraft folder (Kyle's PC: E:\Claude\Football2_PreDraft_soph), because the
# raw cfbd caches, pd_01_pool_build.R (with the HS-year overrides) and pd_pool.rds live there.
# Nothing here writes to the live folder; every output goes to ./soph_out/.
# =============================================================================
dir.create("soph_out", showWarnings = FALSE)

# --- 1. Re-use the live pool builder up to (not including) the live pool step --------------
# Same raw data, same FCS translation, same recruiting links, same HS-year overrides, same
# feature_build(). Only the seasons a player is allowed to use change (below).
load_pd01_env <- function(file = "pd_01_pool_build.R") {
  ex <- parse(file)
  stop_at <- which(sapply(ex, function(e) grepl("^pool <- bind_rows\\(lapply\\(POSITIONS, feature_build", paste(deparse(e), collapse = ""))))
  if (length(stop_at) != 1) stop("could not find the live pool step in pd_01_pool_build.R")
  for (i in seq_len(stop_at - 1)) {
    txt <- paste(deparse(ex[[i]]), collapse = "")
    if (grepl("^saveRDS\\(TRANS", txt)) next            # never overwrite live outputs
    eval(ex[[i]], envir = globalenv())
  }
  invisible(TRUE)
}

# --- 2. Sophomore snapshot features ---------------------------------------------------------
# Snapshot = college seasons in the player's first two years after his high-school class
# (college_year <= hs_est + 1: true freshman + true sophomore year). feature_build() keeps seasons
# with college_year < class, so we hand it class = hs_est + 2. It also treats NFL-linked players as
# eligible and productive whatever their numbers, so we mark everyone "linked" while building, then
# restore the real class / NFL link and apply the live productivity floor (QB 100 att, RB 50 touches,
# WR 15 rec, TE 8 rec in his best snapshot season) to EVERYONE, exactly as a 2028 board must.
# Age inputs are set to the true-sophomore case: 3 years out of high school at the draft, early = 1.
SNAP_THR <- c(QB = 100, RB = 50, WR = 15, TE = 8)
snap_build <- function(pos, a) {
  a <- a %>% filter(position == pos, !is.na(hs_est)) %>%
    mutate(real_class = class, real_nfl_pos = nfl_pos, class = as.integer(hs_est + 2), nfl_pos = pos)
  if (nrow(a) == 0) return(NULL)
  f <- feature_build(pos, a, verbose = FALSE)
  f %>% mutate(class = real_class, nfl_pos = real_nfl_pos, nfl_linked = as.integer(!is.na(nfl_pos)),
               snap_max_vol = max_vol, yrs_since_hs = 3, early = 1L) %>%
    filter(snap_max_vol >= SNAP_THR[[pos]]) %>% select(-real_class, -real_nfl_pos)
}

# --- 3. Same model recipe as pd_02_models.R ---------------------------------------------------
suppressMessages({ library(glmnet); library(ranger); library(xgboost); library(pROC) })
`%||%` <- function(a, b) if (is.null(a) || length(a) == 0) b else a
YS <- c("y1", "y2", "y3"); MODELS <- c("null", "glm", "enet", "rf", "xgb", "ens")
XGB_PAR <- list(objective = "binary:logistic", eval_metric = "logloss", eta = 0.03, max_depth = 3,
                min_child_weight = 3, subsample = 0.8, colsample_bytree = 0.8, nthread = 1, seed = 2026)
simple_vars_for <- function(POS) switch(POS,
  QB = c("p_aya", "p_att", "yrs_since_hs", "recruit_rating", "power5"),
  RB = c("p_scrim_share", "p_rush_yds", "yrs_since_hs", "recruit_rating", "power5"),
  c("p_dominator", "p_rec_yds", "yrs_since_hs", "recruit_rating", "power5"))

fit_one <- function(Xtr, y, classes, simple_vars) {
  m <- list(rate = mean(y), simple_vars = simple_vars)
  # yrs_since_hs is constant (3) in the snapshot data: drop constant columns from the simple logistic
  sv <- simple_vars[apply(Xtr[, simple_vars, drop = FALSE], 2, sd) > 0]; m$sv <- sv
  m$glm <- suppressWarnings(glm(y ~ ., family = binomial, data = data.frame(Xtr[, sv, drop = FALSE], y = y)))
  m$enet <- tryCatch(suppressWarnings(cv.glmnet(Xtr, y, family = "binomial", alpha = 0.5, foldid = as.integer(factor(classes)))),
                     error = function(e) NULL)
  m$rf <- ranger(x = as.data.frame(Xtr), y = factor(y, levels = 0:1), probability = TRUE, num.trees = 500,
                 min.node.size = 20, seed = 2026, num.threads = 1)
  dtr <- xgb.DMatrix(Xtr, label = y); set.seed(2026)
  cv <- xgb.cv(params = XGB_PAR, data = dtr, nrounds = 800, nfold = 5, early_stopping_rounds = 40, verbose = 0)
  nr <- max(25, cv$early_stop$best_iteration %||% which.min(cv$evaluation_log$test_logloss_mean))
  m$xgb <- xgb.train(params = XGB_PAR, data = dtr, nrounds = nr, verbose = 0)
  m
}
pred_one <- function(m, X) {
  o <- data.frame(null = rep(m$rate, nrow(X)))
  o$glm  <- as.numeric(predict(m$glm, data.frame(X[, m$sv, drop = FALSE]), type = "response"))
  o$enet <- if (is.null(m$enet)) m$rate else as.numeric(predict(m$enet, X, s = "lambda.min", type = "response"))
  o$rf   <- predict(m$rf, as.data.frame(X), num.threads = 1)$predictions[, "1"]
  o$xgb  <- predict(m$xgb, X)
  o$ens  <- (o$enet + o$rf + o$xgb) / 3
  o
}
fit_all <- function(tr, vars, simple_vars) {
  p <- fit_prep(tr, vars); Xtr <- apply_prep(p, tr)
  list(prep = p, fits = lapply(setNames(YS, YS), function(y) fit_one(Xtr, tr[[y]], tr$class, simple_vars)))
}
predict_all <- function(M, d, prefix = "") {
  X <- apply_prep(M$prep, d)
  pr <- lapply(YS, function(y) pred_one(M$fits[[y]], X))
  out <- list()
  for (m in MODELS) {   # nested: P(top tier) <= P(top two) <= P(any tier)
    p1 <- pr[[1]][[m]]; p2 <- pmax(pr[[2]][[m]], p1); p3 <- pmax(pr[[3]][[m]], p2)
    out[[paste0(prefix, "p1_", m)]] <- p1; out[[paste0(prefix, "p2_", m)]] <- p2; out[[paste0(prefix, "p3_", m)]] <- p3
  }
  as.data.frame(out)
}

# --- 4. Grades (five-grade scale, same cut points as pd_06_player_grades.R) --------------------
GRADE_CUTS <- c(0, .25, .65, .85, .95, 1.0001)
GRADES     <- c("D", "C", "B", "A", "A+")
grade_from_pct <- function(p) as.character(cut(p, GRADE_CUTS, labels = GRADES, right = FALSE))
TOPK <- c(QB = 12, RB = 20, WR = 32, TE = 15)
