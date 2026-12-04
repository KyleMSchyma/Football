# Shared helpers for the hierarchical Bayesian tier models (research only; nothing live changes).
# Reuses the PR #75 loaders (Course_Technique_Audit/tests/ct_common.R): same players, same in-fold preprocessing.
suppressMessages({ library(rstan); library(dplyr) })
rstan_options(auto_write = TRUE)
CT <- normalizePath("../Course_Technique_Audit/tests")
local({ old <- setwd(CT); on.exit(setwd(old)); source("ct_common.R", local = FALSE) })
ROOT <- normalizePath("..")
HB_MODEL <- stan_model("hb_ordinal.stan")
ITER <- as.integer(Sys.getenv("HB_ITER", "1000")); CHAINS <- as.integer(Sys.getenv("HB_CHAINS", "4"))

# Build the stacked design: each position's inputs standardized on its own training rows (as PR #75), union of columns,
# zero where a position does not use an input. Returns data for Stan plus the test matrices.
build <- function(D, trc, tec, positions = POSITIONS) {
  blk <- list()
  for (P in positions) {
    d <- D[[P]]; tr <- d$raw[trc(d$raw$class), ]; te <- d$raw[tec(d$raw$class), ]
    pp <- d$prep(tr, te); keep <- apply(pp$Xtr, 2, sd) > 0
    Xtr <- pp$Xtr[, keep, drop = FALSE]; Xte <- pp$Xte[, keep, drop = FALSE]
    ce <- colMeans(Xtr); sc <- apply(Xtr, 2, sd)
    blk[[P]] <- list(Ztr = scale(Xtr, ce, sc), Zte = scale(Xte, ce, sc), tr = tr, te = te,
                     id_te = d$train$id[tec(d$raw$class)], unpen = d$unpen)
  }
  allc <- unique(unlist(lapply(blk, function(b) colnames(b$Ztr))))
  pad <- function(Z) { m <- matrix(0, nrow(Z), length(allc), dimnames = list(NULL, allc)); m[, colnames(Z)] <- Z; m }
  X <- do.call(rbind, lapply(blk, function(b) pad(b$Ztr)))
  len <- sapply(blk, function(b) nrow(b$Ztr)); start <- cumsum(c(1, len))[seq_along(len)]
  has <- t(sapply(blk, function(b) as.numeric(allc %in% colnames(b$Ztr)))); if (length(blk) == 1) has <- matrix(has, nrow = 1)
  free <- as.numeric(allc %in% unique(unlist(lapply(blk, `[[`, "unpen"))))
  y <- unlist(lapply(blk, function(b) 5L - as.integer(b$tr$tier)))
  list(sd = list(N = nrow(X), K = ncol(X), P = length(blk), X = X, y = y, start = as.array(start), len = as.array(len),
                 has = has, free = as.array(free), pool = 1L, one_tau = 0L), blk = blk, cols = allc)
}

fit_hb <- function(b, pool = 1L, one_tau = 0L, seed = 2026) {
  sd <- b$sd; sd$pool <- as.integer(pool); sd$one_tau <- as.integer(one_tau)
  suppressWarnings(sampling(HB_MODEL, data = sd, chains = CHAINS, iter = ITER, warmup = ITER / 2, seed = seed, refresh = 0,
                            cores = CHAINS, control = list(adapt_delta = 0.9, max_treedepth = 10)))
}

# Posterior draws of P(tier <= k), k = 1..3, for each test player: list of draws x players matrices per position.
predict_hb <- function(fit, b, ndraw = 400) {
  ex <- rstan::extract(fit, pars = c("beta", "cut")); S <- dim(ex$beta)[1]; s <- round(seq(1, S, length.out = min(ndraw, S)))
  out <- list()
  for (i in seq_along(b$blk)) {
    Zt <- b$blk[[i]]$Zte; m <- matrix(0, nrow(Zt), length(b$cols), dimnames = list(NULL, b$cols)); m[, colnames(Zt)] <- Zt
    eta <- ex$beta[s, i, ] %*% t(m)                                  # draws x players
    out[[names(b$blk)[i]]] <- lapply(1:3, function(k) plogis(eta - ex$cut[s, i, 4 - k]))
  }
  out
}
diag_hb <- function(fit) { sm <- summary(fit)$summary; nd <- sum(rstan::get_divergent_iterations(fit))
  c(max_rhat = max(sm[, "Rhat"], na.rm = TRUE), min_ess = min(sm[, "n_eff"], na.rm = TRUE), divergent = nd) }
