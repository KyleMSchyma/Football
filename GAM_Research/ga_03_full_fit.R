# Full-data fits (classes 2010-2023) for the charts and the "which inputs bend" table. Research only.
#   1. the multi-input ordinal GAM per position (same spec as gam_ord in ga_01): each smooth's curve on the log-odds
#      scale with its 95% band, in the input's own units; edf per term (1 = straight line, ~0 = dropped, 2+ = curved).
#   2. one-input teaching fits: chance of any tier hit vs one input, GAM curve vs straight line on the logit scale,
#      with the actual hit rate in equal-count bins. Inputs: draft pick (raw pick AND log pick), age at draft,
#      college production share, recruit rating.
#   usage: Rscript ga_03_full_fit.R pre|post
args <- commandArgs(trailingOnly = TRUE); SET <- args[1]
suppressMessages({ library(mgcv); library(dplyr) })
source("../Course_Technique_Audit/tests/ct_common.R"); ROOT <- normalizePath("..")
D <- if (SET == "pre") load_pre(ROOT) else load_post(ROOT)
curves <- list(); edfs <- list(); one <- list(); bins <- list()
for (P in POSITIONS) {
  d <- D[[P]]; tr <- d$raw; pp <- d$prep(tr, tr); X <- pp$Xtr; X <- X[, apply(X, 2, sd) > 0, drop = FALSE]
  nu <- apply(X, 2, function(x) length(unique(x))); cont <- colnames(X)[nu >= 8]; flag <- colnames(X)[nu < 8]
  ce <- colMeans(X); sc <- apply(X, 2, sd); Z <- scale(X, ce, sc); nm <- make.names(cont)
  dat <- list(y = 5L - as.integer(tr$tier), FL = Z[, flag, drop = FALSE]); for (i in seq_along(cont)) dat[[nm[i]]] <- Z[, cont[i]]
  f <- as.formula(paste("y ~ FL +", paste(ifelse(cont == "log_pick", sprintf("s(%s, bs='cr', k=5)", nm), sprintf("s(%s, bs='cs', k=5)", nm)), collapse = " + ")))
  g <- gam(f, data = dat, family = ocat(R = 4), method = "REML", paraPen = list(FL = list(diag(length(flag)))))
  st <- summary(g)$s.table
  edfs[[P]] <- data.frame(pos = P, input = cont, edf = st[, "edf"], chisq = st[, "Chi.sq"], p = st[, "p-value"])
  for (i in seq_along(cont)) {
    zr <- quantile(Z[, cont[i]], c(.01, .99)); zz <- seq(zr[1], zr[2], length.out = 80)
    nd <- as.data.frame(lapply(setNames(nm, nm), function(v) rep(0, 80))); nd[[nm[i]]] <- zz
    nd$FL <- matrix(0, 80, length(flag))
    pr <- predict(g, nd, type = "terms", se.fit = TRUE); j <- grep(paste0("s(", nm[i], ")"), colnames(pr$fit), fixed = TRUE)
    curves[[length(curves) + 1]] <- data.frame(pos = P, input = cont[i], x = zz * sc[cont[i]] + ce[cont[i]], fit = pr$fit[, j], se = pr$se.fit[, j])
  }
  # one-input teaching fits (any tier)
  yb <- as.integer(tr$tier <= 3)
  cand <- list(pick = tr$pick, log_pick = log(tr$pick), age_at_draft = tr$age_at_draft,
               recruit_rating = tr$recruit_rating, yrs_since_hs = tr$yrs_since_hs,
               production = switch(P, QB = tr$p_pass_share, RB = tr$p_scrim_share, WR = tr$p_dominator %||% tr$final_dominator, TE = tr$p_dominator))
  for (v in names(cand)) { x <- cand[[v]]; if (is.null(x)) next; ok <- !is.na(x); if (sum(ok) < 50 || length(unique(x[ok])) < 4) next
    x <- x[ok]; y <- yb[ok]; kk <- min(8, length(unique(x)) - 1)
    gs <- gam(y ~ s(x, bs = "cr", k = kk), family = binomial, method = "REML"); gl <- glm(y ~ x, family = binomial)
    xs <- seq(quantile(x, .01), quantile(x, .99), length.out = 100)
    one[[length(one) + 1]] <- data.frame(pos = P, input = v, x = xs, gam = predict(gs, data.frame(x = xs), type = "response"),
                                         line = predict(gl, data.frame(x = xs), type = "response"), edf = sum(gs$edf) - 1,
                                         aic_gam = AIC(gs), aic_line = AIC(gl), n = length(x))
    br <- unique(quantile(x, seq(0, 1, length.out = 11))); b <- cut(x, br, include.lowest = TRUE)
    bins[[length(bins) + 1]] <- data.frame(pos = P, input = v, x = tapply(x, b, mean), rate = tapply(y, b, mean), n = as.numeric(table(b)))
  }
  cat(P, "edf>1.5:", paste(cont[st[, "edf"] > 1.5], collapse = ", "), "\n")
}
write.csv(bind_rows(curves), sprintf("out/ga_%s_curves.csv", SET), row.names = FALSE)
write.csv(bind_rows(edfs) %>% mutate(across(where(is.double), ~ signif(.x, 3))), sprintf("out/ga_%s_edf.csv", SET), row.names = FALSE)
write.csv(bind_rows(one), sprintf("out/ga_%s_oneinput.csv", SET), row.names = FALSE)
write.csv(bind_rows(bins), sprintf("out/ga_%s_oneinput_bins.csv", SET), row.names = FALSE)
