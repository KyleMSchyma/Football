# =============================================================================
# Predictor selection test for the pre-draft models (Kyle 2026-11-30, research only)
#   "Instead of a 5-input GLM, why not more or fewer inputs depending on predictability?"
#   usage: Rscript ps_01_selection.R WR   (run from this folder; one position per run)
#
# Same pool, targets, preprocessing and folds as PreDraft_Model/pd_02_models.R
# (strict rolling origin: test class Y = 2016-2023 trained on classes <= Y - 3; and leave-one-class-out).
# EVERY selection step runs inside the training fold only, so the test classes never influence which
# inputs are kept. Candidates (each fit separately for the 3 nested targets, then forced nested as live):
#   glm5        live benchmark: logistic on 5 hand-picked inputs (WR's live model)
#   enet        live elastic net (alpha 0.5, lambda.min, class folds) (QB/RB live model)
#   lasso_min   lasso (alpha 1), lambda.min
#   lasso_1se   lasso, lambda.1se (stricter: fewest inputs within 1 SE of the best CV error)
#   relaxed     inputs picked by lasso_1se, refit as a plain (unpenalized) logistic GLM
#   fwd_aic     forward stepwise logistic from the intercept, AIC  (MASS::stepAIC, k = 2)
#   fwd_bic     forward stepwise, BIC (k = log n): stricter, fewer inputs
#   tx_lasso    lasso_1se on inputs PLUS transforms (log1p and a 3-df natural spline of each continuous input):
#               lets curved shapes compete with straight lines
#   tx_bic      forward BIC on the same transform-augmented inputs
# Outputs: ps_<POS>_oof.csv, ps_<POS>_selected.csv (inputs kept per fold x target x method)
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); POS <- if (length(args)) toupper(args[1]) else "WR"
HERE <- getwd(); setwd("../PreDraft_Model"); source("pd_common.R")
suppressMessages({ library(glmnet); library(MASS); library(splines) }); select <- dplyr::select
pool  <- readRDS("pd_pool.rds") %>% filter(position == POS); setwd(HERE)
train <- pool %>% filter(outcome_known, class %in% TRAIN_CLASSES) %>%
  mutate(y1 = as.integer(tier == 1), y2 = as.integer(tier <= 2), y3 = as.integer(tier <= 3))
vars  <- feats_for(POS)
simple_vars <- switch(POS,
  QB = c("p_aya", "p_att", "yrs_since_hs", "recruit_rating", "power5"),
  RB = c("p_scrim_share", "p_rush_yds", "yrs_since_hs", "recruit_rating", "power5"),
  c("p_dominator", "p_rec_yds", "yrs_since_hs", "recruit_rating", "power5"))
YS <- c("y1", "y2", "y3")
METHODS <- c("glm5", "enet", "lasso_min", "lasso_1se", "relaxed", "fwd_aic", "fwd_bic", "tx_lasso", "tx_bic")
cat(POS, "pool", nrow(train), "hits", sapply(YS, function(y) sum(train[[y]])), "\n")

# transform-augmented matrix: for each continuous (non 0/1) input add log1p (if >= 0) and ns(df = 3) basis
fit_tx <- function(X) {
  cont <- colnames(X)[apply(X, 2, function(v) length(unique(v)) > 5)]
  sp <- lapply(setNames(cont, cont), function(v) { b <- ns(X[, v], df = 3); attributes(b)[c("knots", "Boundary.knots")] })
  list(cont = cont, sp = sp, lg = cont[apply(X[, cont, drop = FALSE], 2, min) >= 0])
}
apply_tx <- function(t, X) {
  out <- list(X)
  for (v in t$lg) out[[length(out) + 1]] <- matrix(log1p(X[, v]), dimnames = list(NULL, paste0("log_", v)))
  for (v in t$cont) {
    b <- ns(X[, v], knots = t$sp[[v]]$knots, Boundary.knots = t$sp[[v]]$Boundary.knots)
    colnames(b) <- paste0("ns", 1:3, "_", v); out[[length(out) + 1]] <- b
  }
  do.call(cbind, out)
}
sc_fit <- function(X) list(m = colMeans(X), s = pmax(apply(X, 2, sd), 1e-8))
sc_app <- function(s, X) sweep(sweep(X, 2, s$m), 2, s$s, "/")

fwd <- function(X, y, k) {   # forward stepwise logistic from the intercept, scope = all columns
  d <- data.frame(X, .y = y); up <- as.formula(paste(".y ~", paste(colnames(X), collapse = " + ")))
  f <- suppressWarnings(stepAIC(glm(.y ~ 1, binomial, d), scope = list(lower = ~1, upper = up), direction = "forward",
                                k = k, trace = 0, steps = 25))
  f
}
safe_glm <- function(X, y, keep) {
  if (!length(keep)) return(NULL)
  suppressWarnings(glm(.y ~ ., binomial, data.frame(X[, keep, drop = FALSE], .y = y)))
}
pr_glm <- function(f, X, rate) if (is.null(f)) rep(rate, nrow(X)) else
  as.numeric(predict(f, data.frame(X), type = "response"))
nz <- function(cv, s) { if (is.null(cv)) return(character(0)); b <- as.matrix(coef(cv, s = s))[-1, 1]; names(b)[b != 0] }
cvg <- function(X, y, a, folds) { set.seed(2026); tryCatch(suppressWarnings(cv.glmnet(X, y, family = "binomial", alpha = a, foldid = folds)), error = function(e) NULL) }
pg <- function(cv, X, s, rate) if (is.null(cv)) rep(rate, nrow(X)) else as.numeric(predict(cv, X, s = s, type = "response"))

fit_predict <- function(tr, te, fold_id) {
  p <- fit_prep(tr, vars); Xtr <- apply_prep(p, tr); Xte <- apply_prep(p, te)
  s <- sc_fit(Xtr); Ztr <- sc_app(s, Xtr); Zte <- sc_app(s, Xte)             # standardized (stepwise / glm need no scaling, harmless)
  tx <- fit_tx(Ztr); Atr <- apply_tx(tx, Ztr); Ate <- apply_tx(tx, Zte)
  sa <- sc_fit(Atr); Atr <- sc_app(sa, Atr); Ate <- sc_app(sa, Ate)
  folds <- as.integer(factor(tr$class)); P <- list(); SEL <- list()
  for (yv in YS) {
    y <- tr[[yv]]; rate <- mean(y); o <- list(); kept <- list()
    g <- safe_glm(Ztr, y, simple_vars); o$glm5 <- pr_glm(g, Zte, rate); kept$glm5 <- simple_vars
    en <- cvg(Ztr, y, 0.5, folds); o$enet <- pg(en, Zte, "lambda.min", rate); kept$enet <- nz(en, "lambda.min")
    la <- cvg(Ztr, y, 1, folds)
    o$lasso_min <- pg(la, Zte, "lambda.min", rate); kept$lasso_min <- nz(la, "lambda.min")
    o$lasso_1se <- pg(la, Zte, "lambda.1se", rate); kept$lasso_1se <- nz(la, "lambda.1se")
    kept$relaxed <- kept$lasso_1se; o$relaxed <- pr_glm(safe_glm(Ztr, y, kept$relaxed), Zte, rate)
    fa <- fwd(Ztr, y, 2); o$fwd_aic <- pr_glm(fa, Zte, rate); kept$fwd_aic <- attr(terms(fa), "term.labels")
    fb <- fwd(Ztr, y, log(nrow(Ztr))); o$fwd_bic <- pr_glm(fb, Zte, rate); kept$fwd_bic <- attr(terms(fb), "term.labels")
    ta <- cvg(Atr, y, 1, folds); o$tx_lasso <- pg(ta, Ate, "lambda.1se", rate); kept$tx_lasso <- nz(ta, "lambda.1se")
    tb <- fwd(Atr, y, log(nrow(Atr))); o$tx_bic <- pr_glm(tb, Ate, rate); kept$tx_bic <- attr(terms(tb), "term.labels")
    o$null <- rep(rate, nrow(Zte))
    P[[yv]] <- o
    SEL[[yv]] <- bind_rows(lapply(names(kept), function(m) data.frame(fold = fold_id, target = yv, method = m,
                    n_inputs = length(kept[[m]]), input = if (length(kept[[m]])) kept[[m]] else NA_character_)))
  }
  out <- te %>% select(athlete_id, name, class, drafted, pick, tier, y1, y2, y3)
  for (m in c("null", METHODS)) {                                   # nested, as live
    p1 <- P$y1[[m]]; p2 <- pmax(P$y2[[m]], p1); p3 <- pmax(P$y3[[m]], p2)
    out[[paste0("p1_", m)]] <- p1; out[[paste0("p2_", m)]] <- p2; out[[paste0("p3_", m)]] <- p3
  }
  list(pred = out, sel = bind_rows(SEL))
}

res <- list(); sel <- list()
for (scheme in c("Rolling", "LOCO")) {
  for (Y in if (scheme == "LOCO") TRAIN_CLASSES else ROLL_TESTS) {
    tr <- if (scheme == "LOCO") filter(train, class != Y) else filter(train, class <= Y - 3)
    te <- filter(train, class == Y); t0 <- Sys.time()
    r <- fit_predict(tr, te, paste(scheme, Y))
    res[[length(res) + 1]] <- mutate(r$pred, scheme = scheme); sel[[length(sel) + 1]] <- mutate(r$sel, scheme = scheme)
    cat(POS, scheme, Y, "train", nrow(tr), "test", nrow(te), round(as.numeric(Sys.time() - t0, units = "secs")), "s\n")
  }
}
write.csv(bind_rows(res), sprintf("ps_%s_oof.csv", POS), row.names = FALSE)
write.csv(bind_rows(sel), sprintf("ps_%s_selected.csv", POS), row.names = FALSE)
cat("done", POS, "\n")
