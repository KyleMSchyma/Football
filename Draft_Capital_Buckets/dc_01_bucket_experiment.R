# =============================================================================
# Draft-capital buckets vs continuous log(pick), per position (Kyle 2026-12-03, research only; nothing live changes).
# Question: would grouping draft capital into position-specific buckets predict NFL tier hits better than log(pick)?
#
# Data: each position's post-draft training table and in-fold preprocessing (pd_20 loaders), drafted 2010-2023,
# tiers QB/RB 8/16/24, WR 12/24/36, TE 6/12/18 (any season in NFL years 1-3).
# Validation (both, all preprocessing and every cut point fit inside the fold, so no leakage):
#   rolling  strict rolling origin, test class Y = 2016..2023, train on classes <= Y - 3 (as pd_20 / Phase 3-4)
#   loco     leave one class out, 2010-2023 (as the live pd_21 out-of-class grades)
# Draft-capital encodings (E):
#   log      log(pick)                                    <- live
#   round    round dummies 1 / 2 / 3 / 4 / 5-7
#   fixed    football buckets: picks 1-12 / 13-32 / 33-105 (Day 2) / 106+ (Day 3)
#   tree     data-driven position buckets: regression tree of tier points (3/2/1/0) on pick, fit on the training fold,
#            pruned by the tree's own 10-fold CV (min xerror), min bucket max(8, 5% of rows)
#   log+fixed, log+tree   hybrids: smooth log(pick) plus bucket jumps
#   spline   natural cubic spline of log(pick), 3 df (knots at training-fold quantiles)
# Model families:
#   pickonly  ordinal logit (polr) on the encoding only: the pure draft-capital comparison
#   full      the post-draft elastic net (alpha 0.5, lambda.min by class-grouped CV) on college + combine + age + landing
#             spot, with log_pick replaced by the encoding; draft-capital columns unpenalized (as the live 'unpen'
#             variant; penalty factor 0.001 rather than 0 because glmnet fails to
#            converge with fully unpenalized bucket dummies); one logistic net per tier rung (P top / P top two / P any). ordinalNet is not installable in the
#             cloud container, so the full family uses per-rung nets (pd_20 'i' variant) rather than the ordinal ladder.
# Outputs: dc_preds_<POS>.csv (every test prediction), dc_cuts_<POS>.csv (tree cut points per fold).
# Run from this folder: Rscript dc_01_bucket_experiment.R [QB RB WR TE]   (one position per process runs them in parallel)
# =============================================================================
source("dc_common.R")
ENC <- c("log", "round", "fixed", "tree", "log+fixed", "log+tree", "spline")

tree_cuts <- function(tr) {
  set.seed(2026); d <- data.frame(score = 4 - tr$tier, pick = tr$pick)
  f <- rpart(score ~ pick, data = d, method = "anova", control = rpart.control(minbucket = max(8, round(.05 * nrow(d))), cp = 0.001, xval = 10))
  cp <- f$cptable; best <- cp[which.min(cp[, "xerror"]), "CP"]; f <- prune(f, cp = best)
  if (is.null(f$splits)) numeric(0) else sort(unique(f$splits[, "index"]))
}
dummies <- function(f) { m <- model.matrix(~ f)[, -1, drop = FALSE]; colnames(m) <- paste0("b_", make.names(levels(f)[-1])); m }
cap_mats <- function(enc, tr, te) {
  lt <- log(tr$pick); le <- log(te$pick)
  rnd <- function(r) factor(pmin(r, 5), levels = 1:5, labels = c("R1", "R2", "R3", "R4", "R5_7"))
  fix <- function(p) cut(p, c(0, 12, 32, 105, Inf), labels = c("p1_12", "p13_32", "p33_105", "p106plus"))
  cuts <- if (grepl("tree", enc)) tree_cuts(tr) else numeric(0)
  trf <- function(p) cut(p, c(0, cuts, Inf), labels = paste0("t", seq_len(length(cuts) + 1)))
  bothd <- function(fn, a, b) { f <- fn(c(a, b)); M <- if (nlevels(f) > 1) dummies(f) else matrix(0, length(f), 0)
    list(tr = M[seq_along(a), , drop = FALSE], te = M[-seq_along(a), , drop = FALSE]) }
  L <- list(tr = cbind(log_pick = lt), te = cbind(log_pick = le))
  out <- switch(enc,
    log = L,
    round = bothd(rnd, tr$round, te$round),
    fixed = bothd(fix, tr$pick, te$pick),
    tree = bothd(trf, tr$pick, te$pick),
    "log+fixed" = { b <- bothd(fix, tr$pick, te$pick); list(tr = cbind(L$tr, b$tr), te = cbind(L$te, b$te)) },
    "log+tree"  = { b <- bothd(trf, tr$pick, te$pick); list(tr = cbind(L$tr, b$tr), te = cbind(L$te, b$te)) },
    spline = { b <- ns(lt, df = 3); s1 <- unclass(b)[, 1:3, drop = FALSE]; s2 <- predict(b, le)
      colnames(s1) <- colnames(s2) <- paste0("ns", 1:3); list(tr = s1, te = s2) })
  # drop bucket columns that are constant in training (e.g. a bucket nobody in an early fold fell into)
  keep <- apply(out$tr, 2, sd) > 0; out$tr <- out$tr[, keep, drop = FALSE]; out$te <- out$te[, keep, drop = FALSE]
  out$cuts <- cuts; out
}
pick_only <- function(cm, tr) {
  y <- factor(tr$tier, levels = 1:4, ordered = TRUE)
  if (!ncol(cm$tr)) { p <- as.numeric(table(y)) / length(y); P <- matrix(p, nrow(cm$te), 4, byrow = TRUE) } else {
    d <- data.frame(y = y, cm$tr); f <- tryCatch(suppressWarnings(polr(y ~ ., data = d, Hess = FALSE)), error = function(e) NULL)
    if (!is.null(f)) {
    P <- tryCatch(matrix(predict(f, data.frame(cm$te), type = "probs"), ncol = 4), error = function(e) NULL)
    if (!is.null(P)) return(data.frame(q1 = P[, 1], q2 = P[, 1] + P[, 2], q3 = P[, 1] + P[, 2] + P[, 3])) }
    { cat("   polr failed, using logistic rungs\n")
      P <- sapply(1:3, function(k) predict(glm(as.integer(tr$tier <= k) ~ ., data = data.frame(cm$tr), family = binomial), data.frame(cm$te), type = "response"))
      return(data.frame(q1 = P[, 1], q2 = pmax(P[, 2], P[, 1]), q3 = pmax(P[, 3], P[, 2], P[, 1]))) }
    }
  data.frame(q1 = P[, 1], q2 = P[, 1] + P[, 2], q3 = P[, 1] + P[, 2] + P[, 3])
}
full_net <- function(cm, Ptr, Pte, tr) {
  nl <- colnames(Ptr) != "log_pick"; Xtr <- cbind(Ptr[, nl, drop = FALSE], cm$tr); Xte <- cbind(Pte[, nl, drop = FALSE], cm$te)
  keep <- apply(Xtr, 2, sd) > 0; Xtr <- Xtr[, keep, drop = FALSE]; Xte <- Xte[, keep, drop = FALSE]
  pf <- ifelse(colnames(Xtr) %in% colnames(cm$tr), 0.001, 1); foldid <- as.integer(factor(tr$draft_season))
  q <- sapply(1:3, function(k) { y <- as.integer(tr$tier <= k)
    f <- if (sum(y) >= 3) tryCatch(cv.glmnet(Xtr, y, family = "binomial", alpha = 0.5, foldid = foldid, penalty.factor = pf), error = function(e) NULL) else NULL
    if (is.null(f)) { cat("   glmnet failed: rung", k, "\n"); rep(mean(y), nrow(Xte)) } else as.numeric(predict(f, Xte, s = "lambda.min", type = "response")) })
  q <- matrix(q, ncol = 3); data.frame(q1 = q[, 1], q2 = pmax(q[, 2], q[, 1]), q3 = pmax(q[, 3], q[, 2], q[, 1]))
}

PRED <- list(); CUTS <- list()
POSS <- commandArgs(trailingOnly = TRUE); if (!length(POSS)) POSS <- c("QB", "RB", "WR", "TE")
for (POS in POSS) { PRED <- list(); CUTS <- list()
  D <- load_pos(POS); train <- D$train
  for (scheme in c("rolling", "loco")) {
    Ys <- if (scheme == "rolling") 2016:2023 else 2010:2023
    for (Y in Ys) {
      tr <- if (scheme == "rolling") train %>% filter(draft_season <= Y - 3) else train %>% filter(draft_season != Y)
      te <- train %>% filter(draft_season == Y); if (!nrow(te)) next
      set.seed(2026); P <- D$prep(tr, te)
      base <- te %>% transmute(pos = POS, scheme, class = draft_season, pick, round, pts, tier)
      for (enc in ENC) {
        cm <- cap_mats(enc, tr, te)
        if (enc == "tree") CUTS[[length(CUTS) + 1]] <- data.frame(pos = POS, scheme, class = Y, n_train = nrow(tr), cuts = paste(cm$cuts, collapse = " | "))
        set.seed(2026)
        PRED[[length(PRED) + 1]] <- bind_rows(cbind(base, enc = enc, family = "pickonly", pick_only(cm, tr)),
                                              cbind(base, enc = enc, family = "full", full_net(cm, P$Xtr, P$Xte, tr)))
      }
    }
    cat(POS, scheme, "done\n")
  }
  write.csv(bind_rows(PRED), sprintf("dc_preds_%s.csv", POS), row.names = FALSE)
  write.csv(bind_rows(CUTS), sprintf("dc_cuts_%s.csv", POS), row.names = FALSE)
}
cat("done\n")
