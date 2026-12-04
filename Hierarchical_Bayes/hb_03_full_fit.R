# =============================================================================
# Hierarchical Bayesian tier models fit on ALL classes 2010-2023 (research only), for explaining the model:
#   1. how far positions really differ (posterior of the shared spread tau, version 2) and per input (version 1)
#   2. the "shrinkage" picture: each input's effect fit per position alone (no pooling) vs the hierarchical fit
#      (positions pulled toward the shared effect) vs the shared effect itself
#   3. pre-draft only: 2027 board prospects (the 92 in PR #75's ct_pre_2027_compare.csv) with posterior mean odds and
#      an 80% credible range, next to the live pre-draft odds
#   usage: Rscript hb_03_full_fit.R pre|post   Outputs: out/hb_<set>_coefs.csv, out/hb_<set>_tau.csv, out/hb_pre_2027.csv
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); SET <- args[1]
source("hb_common.R"); D <- if (SET == "pre") load_pre(ROOT) else load_post(ROOT)
test_cls <- if (SET == "pre") 2027 else 2023
if (SET == "pre") {   # add the 2027 board as the "test" rows
  old <- setwd(file.path(ROOT, "PreDraft_Model")); pool <- readRDS("pd_pool.rds"); setwd(old)
  board <- read.csv(file.path(CT, "ct_pre_2027_compare.csv"), stringsAsFactors = FALSE)
  for (P in POSITIONS) {
    nb <- pool %>% filter(position == P, class == 2027, name %in% board$name[board$position == P]) %>% distinct(name, .keep_all = TRUE)
    D[[P]]$raw <- bind_rows(D[[P]]$raw, nb %>% mutate(id = paste(athlete_id, class), tier = NA_integer_))
    D[[P]]$train <- bind_rows(D[[P]]$train, nb %>% transmute(id = paste(athlete_id, class), name, class, tier = NA_integer_))
  }
}
trc <- function(c) c <= 2023; tec <- function(c) c == test_cls
b <- build(D, trc, tec)
co <- list(); taus <- list()
for (v in c("partial1", "partial")) {
  f <- fit_hb(b, pool = 1L, one_tau = as.integer(v == "partial1")); print(diag_hb(f))
  ex <- rstan::extract(f, pars = c("mu", "beta", "tau", "tau0"))
  co[[v]] <- bind_rows(lapply(seq_along(b$blk), function(i) data.frame(model = v, pos = names(b$blk)[i], input = b$cols,
    used = b$sd$has[i, ], shared = colMeans(ex$mu), est = colMeans(ex$beta[, i, ]), lo = apply(ex$beta[, i, ], 2, quantile, .1), hi = apply(ex$beta[, i, ], 2, quantile, .9))))
  taus[[v]] <- if (v == "partial1") data.frame(model = v, input = "ALL", tau = mean(ex$tau0), lo = quantile(ex$tau0, .1), hi = quantile(ex$tau0, .9)) else
    data.frame(model = v, input = b$cols, tau = colMeans(ex$tau), lo = apply(ex$tau, 2, quantile, .1), hi = apply(ex$tau, 2, quantile, .9))
  if (v == "partial1" && SET == "pre") {
    q <- predict_hb(f, b, ndraw = 1200)
    out <- bind_rows(lapply(names(q), function(P) { dr <- q[[P]]; idx <- D[[P]]$raw$class == 2027
      data.frame(position = P, name = D[[P]]$train$name[idx], hb_top = colMeans(dr[[1]]), hb_top2 = colMeans(dr[[2]]), hb_any = colMeans(dr[[3]]),
                 hb_any_lo = apply(dr[[3]], 2, quantile, .1), hb_any_hi = apply(dr[[3]], 2, quantile, .9)) }))
    write.csv(out %>% left_join(board %>% select(position, name, live_any, live_grade, pool_any, pool_grade), by = c("position", "name")),
              "out/hb_pre_2027.csv", row.names = FALSE)
  }
}
# no pooling: each position alone (same priors), for the shrinkage picture
for (P in POSITIONS) { bp <- build(D, trc, tec, positions = P); f <- fit_hb(bp, pool = 0L); ex <- rstan::extract(f, pars = "beta")
  co[[paste0("np", P)]] <- data.frame(model = "nopool", pos = P, input = bp$cols, used = 1, shared = NA, est = colMeans(ex$beta[, 1, ]),
    lo = apply(ex$beta[, 1, ], 2, quantile, .1), hi = apply(ex$beta[, 1, ], 2, quantile, .9)) }
write.csv(bind_rows(co) %>% filter(used == 1), sprintf("out/hb_%s_coefs.csv", SET), row.names = FALSE)
write.csv(bind_rows(taus), sprintf("out/hb_%s_tau.csv", SET), row.names = FALSE)
cat("done\n")
