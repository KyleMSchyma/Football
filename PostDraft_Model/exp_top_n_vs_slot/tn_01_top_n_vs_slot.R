# =============================================================================
# Draft slot vs the post-draft and mixed models, on each class's TOP prospects (Kyle 2026-11-29)
# Question: the all-player comparison (slot as good or better at WR/RB/TE) is dominated by late picks the
# model and slot both call near-zero. Does the comparison change for the players we would actually target?
# Pools per class (all four positions together, ranked by NFL draft pick): top 12, top 24, top 48, all.
# Odds compared (all held out, leave one class out, classes 2010-2023, outcomes complete):
#   slot   : logit P(step k) = a + b log(pick), per position and ladder step, fit without the test class
#   post   : post-draft elastic net (p_*_draft columns of pd_post_player_grades.csv, LOCO)
#   mixed  : live mixed model = post + faller bump (p_* columns). Bump fit on all 2010-2023 (3 numbers), so
#            mixed is slightly optimistic in this test.
# Steps: top = top tier (QB8/RB8/WR12/TE6), top2 = (16/16/24/12), any = (24/24/36/18). Brier per step, 4-outcome
# log loss, AUC within the pool, and a class bootstrap (2,000 resamples of classes) for model - slot.
# Run: Rscript tn_01_top_n_vs_slot.R   (from this folder)
# =============================================================================
set.seed(20261129)
d <- read.csv("../pd_post_player_grades.csv", stringsAsFactors = FALSE)
d <- d[d$outcome_complete %in% TRUE & d$class <= 2023 & !is.na(d$pick) & !is.na(d$nfl_tier), ]
d$y1 <- as.numeric(d$nfl_tier <= 1); d$y2 <- as.numeric(d$nfl_tier <= 2); d$y3 <- as.numeric(d$nfl_tier <= 3)
d$lp <- log(d$pick)
# ---- slot-only LOCO ----
d$s1 <- d$s2 <- d$s3 <- NA
for (cl in unique(d$class)) for (p in unique(d$position)) {
  tr <- d$class != cl & d$position == p; te <- d$class == cl & d$position == p; if (!any(te)) next
  for (k in 1:3) { y <- d[[paste0("y", k)]]
    m <- suppressWarnings(glm(y[tr] ~ lp, data = d[tr, ], family = binomial))
    d[[paste0("s", k)]][te] <- predict(m, newdata = d[te, ], type = "response") } }
# enforce ladder order like the models
d$s2 <- pmax(d$s2, d$s1); d$s3 <- pmax(d$s3, d$s2)
d$m1 <- d$p_top; d$m2 <- pmax(d$p_top2, d$m1); d$m3 <- pmax(d$p_any, d$m2)
d$q1 <- d$p_top_draft; d$q2 <- pmax(d$p_top2_draft, d$q1); d$q3 <- pmax(d$p_any_draft, d$q2)
# ---- pools ----
d <- d[order(d$class, d$pick), ]; d$crk <- ave(d$pick, d$class, FUN = seq_along)
POOLS <- c("Top 12" = 12, "Top 24" = 24, "Top 48" = 48, "All drafted" = 1e9)
MOD <- c(slot = "s", post = "q", mixed = "m")
cl <- function(p) pmin(pmax(p, 1e-4), 1 - 1e-4)
auc <- function(p, y) { if (length(unique(y)) < 2) return(NA); r <- rank(p); n1 <- sum(y); (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * (length(y) - n1)) }
metr <- function(x) { out <- list()
  for (mn in names(MOD)) { pf <- MOD[[mn]]; P <- sapply(1:3, function(k) cl(x[[paste0(pf, k)]]))
    if (is.null(dim(P))) P <- matrix(P, 1)
    pr4 <- pmax(cbind(P[, 1], P[, 2] - P[, 1], P[, 3] - P[, 2], 1 - P[, 3]), 1e-4)
    out[[mn]] <- c(brier_top = mean((P[, 1] - x$y1)^2), brier_top2 = mean((P[, 2] - x$y2)^2), brier_any = mean((P[, 3] - x$y3)^2),
                   logloss4 = -mean(log(pr4[cbind(seq_len(nrow(x)), x$nfl_tier)])),
                   auc_top = auc(P[, 1], x$y1), auc_top2 = auc(P[, 2], x$y2), auc_any = auc(P[, 3], x$y3),
                   pred_any = mean(P[, 3]), act_any = mean(x$y3), pred_top = mean(P[, 1]), act_top = mean(x$y1)) }
  out }
res <- do.call(rbind, lapply(names(POOLS), function(pn) { x <- d[d$crk <= POOLS[[pn]], ]; M <- metr(x)
  do.call(rbind, lapply(names(M), function(mn) data.frame(pool = pn, model = mn, n = nrow(x), t(round(M[[mn]], 4))))) }))
write.csv(res, "tn_metrics.csv", row.names = FALSE)
print(res, row.names = FALSE)
# ---- class bootstrap of differences (model - slot; negative = model better for Brier/log loss) ----
classes <- unique(d$class); B <- 2000
boot <- do.call(rbind, lapply(names(POOLS), function(pn) { x0 <- d[d$crk <= POOLS[[pn]], ]; sp <- split(x0, x0$class)
  st <- t(replicate(B, { x <- do.call(rbind, sp[sample(names(sp), length(sp), TRUE)]); M <- metr(x)
    c(M$post[c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")] - M$slot[c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")],
      M$mixed[c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")] - M$slot[c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")]) }))
  M <- metr(x0); est <- c(M$post[c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")] - M$slot[c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")],
                         M$mixed[c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")] - M$slot[c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")])
  data.frame(pool = pn, cmp = rep(c("post - slot", "mixed - slot"), each = 5), metric = rep(c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any"), 2),
             est = round(est, 4), lo = round(apply(st, 2, quantile, .025, na.rm = TRUE), 4), hi = round(apply(st, 2, quantile, .975, na.rm = TRUE), 4)) }))
boot$sig <- ifelse(boot$lo > 0 | boot$hi < 0, "*", "")
write.csv(boot, "tn_bootstrap.csv", row.names = FALSE)
print(boot, row.names = FALSE)
# ---- per position inside the top 48 (counts get small) ----
pp <- do.call(rbind, lapply(c("Top 24", "Top 48", "All drafted"), function(pn) do.call(rbind, lapply(c("QB", "RB", "WR", "TE"), function(p) {
  x <- d[d$crk <= POOLS[[pn]] & d$position == p, ]; M <- metr(x)
  do.call(rbind, lapply(names(M), function(mn) data.frame(pool = pn, position = p, model = mn, n = nrow(x), hits_any = sum(x$y3),
     brier_any = round(M[[mn]][["brier_any"]], 4), brier_top = round(M[[mn]][["brier_top"]], 4), logloss4 = round(M[[mn]][["logloss4"]], 4), auc_any = round(M[[mn]][["auc_any"]], 3)))) }))))
write.csv(pp, "tn_by_position.csv", row.names = FALSE)
print(pp, row.names = FALSE)
# ---- calibration by pool: predicted vs actual any-tier, deciles of slot odds don't fit small pools, so 3 bins ----
write.csv(d[, c("class", "position", "name", "pick", "crk", "nfl_tier", "s1", "s2", "s3", "q1", "q2", "q3", "m1", "m2", "m3", "mixed_faller")], "tn_player_odds.csv", row.names = FALSE)
