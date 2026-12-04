# =============================================================================
# Hierarchical Bayesian tier models: backtest (research only; nothing live changes)
#   usage: Rscript hb_01_backtest.R pre|post Rolling|LOCO partial|partial1|complete|nopool
# One ordinal (cumulative logit) Bayesian model per fold, fit with Stan (hb_ordinal.stan), 4 chains x HB_ITER.
#   partial  = all positions in one fit; each input's effect = shared effect + position deviation, the size of the
#              deviations (tau) learned from the data   <- the hierarchical model
#   partial1 = version 2 of partial: ONE learned spread for all inputs (added after version 1 overfit post-draft
#              rolling; fixed before any pre-draft or LOCO result was seen)
#   complete = all positions in one fit, one effect per input for everyone (only base rates differ by position)
#   nopool   = each position fit alone with the same priors (what the live models do, but Bayesian)
# Same players, same in-fold preprocessing and same folds as PR #75 (ct_01): strict rolling origin (test Y = 2016-2023,
# train <= Y - 3) and leave-one-class-out (2010-2023). Post-draft log_pick gets a wide prior (live: unpenalized).
# Output: hb_<set>_<scheme>_<variant>_oof.csv: posterior mean P(tier <= k) (q1..q3) plus 10th/90th percentiles,
#         hb_<set>_<scheme>_<variant>_classpi.csv: 80% predictive range for each class x position hit count,
#         hb_<set>_<scheme>_<variant>_diag.csv: R-hat, effective sample size, divergences per fit.
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); SET <- args[1]; SCHEME <- args[2]; VAR <- args[3]
source("hb_common.R"); D <- if (SET == "pre") load_pre(ROOT) else load_post(ROOT)
years <- if (SCHEME == "Rolling") 2016:2023 else 2010:2023
trc_f <- function(Y) if (SCHEME == "Rolling") function(c) c <= Y - 3 else function(c) c != Y
oof <- list(); pis <- list(); dg <- list()
for (Y in years) {
  groups <- if (VAR == "nopool") as.list(POSITIONS) else list(POSITIONS)
  for (g in groups) {
    b <- build(D, trc_f(Y), function(c) c == Y, positions = g)
    if (all(sapply(b$blk, function(x) nrow(x$Zte)) == 0)) next
    f <- fit_hb(b, pool = as.integer(VAR %in% c("partial", "partial1")), one_tau = as.integer(VAR == "partial1"), seed = 2026 + Y)
    dg[[length(dg) + 1]] <- data.frame(set = SET, scheme = SCHEME, variant = VAR, class = Y, group = paste(g, collapse = "+"), t(diag_hb(f)))
    q <- predict_hb(f, b)
    for (P in names(q)) {
      bl <- b$blk[[P]]; if (!nrow(bl$Zte)) next
      o <- data.frame(pos = P, id = bl$id_te, class = Y, tier = bl$te$tier, scheme = SCHEME)
      for (k in 1:3) { dr <- q[[P]][[k]]; o[[paste0("q", k)]] <- colMeans(dr)
        o[[paste0("lo", k)]] <- apply(dr, 2, quantile, .1); o[[paste0("hi", k)]] <- apply(dr, 2, quantile, .9)
        set.seed(Y * 10 + k); sims <- rowSums(matrix(rbinom(length(dr), 1, dr), nrow = nrow(dr)))
        pis[[length(pis) + 1]] <- data.frame(pos = P, class = Y, tier = k, actual = sum(bl$te$tier <= k), expected = sum(colMeans(dr)),
                                             pi_lo = unname(quantile(sims, .1)), pi_hi = unname(quantile(sims, .9))) }
      oof[[length(oof) + 1]] <- o
    }
  }
  cat(SET, SCHEME, VAR, Y, format(Sys.time(), "%H:%M"), "\n")
}
tag <- sprintf("hb_%s_%s_%s", SET, SCHEME, VAR)
write.csv(bind_rows(oof), paste0("out/", tag, "_oof.csv"), row.names = FALSE)
write.csv(bind_rows(pis) %>% mutate(inside = actual >= pi_lo & actual <= pi_hi), paste0("out/", tag, "_classpi.csv"), row.names = FALSE)
write.csv(bind_rows(dg), paste0("out/", tag, "_diag.csv"), row.names = FALSE)
cat("done", tag, "\n")
