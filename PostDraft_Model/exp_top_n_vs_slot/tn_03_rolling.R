# =============================================================================
# Stricter version of tn_01 (Kyle 2026-11-29 "Do 1"): train only on what was known at each draft.
# Test classes 2016-2023. For class Y every model was trained on classes <= Y - 3 (three NFL seasons are needed
# to know a player's tier), preprocessing fit inside the fold. Per-player rolling odds come from
# ../exp_pick_penalty/pd20_oof_<POS>.csv (pd_20, FABLE finding 3):
#   slot      l*_pick : ordinal logit on log(pick)
#   post      l*_i    : ordinal elastic net with log_pick unpenalized = the LIVE post-draft model's form
#   post_old  l*_cur  : the older version (log_pick penalized), the one quoted in MODELS_TECHNICAL_REFERENCE 2.6 / guide
#   mixed     post + faller bump refit for each Y on classes <= Y - 3 (offset logistic, as pd_11), applied to fallers:
#             pre-draft A range (pre pctile >= .85) and rolling post score below the A range against that position's
#             scores in classes <= Y - 3. Base odds for the bump fit = leave-one-class-out post odds of those classes
#             (the only post odds that exist before 2016); mixed_strict (2019-2023 only) fits the bump on rolling odds.
# Pools per class (all positions, by pick): top 12 / 24 / 48 / all. Class bootstrap (8 classes) and player bootstrap.
# Run: Rscript tn_03_rolling.R   (from this folder)
# =============================================================================
set.seed(20261130)
cl <- function(p) pmin(pmax(p, 1e-4), 1 - 1e-4)
R <- do.call(rbind, lapply(c("QB", "RB", "WR", "TE"), function(p) read.csv(sprintf("../exp_pick_penalty/pd20_oof_%s.csv", p), stringsAsFactors = FALSE)))
names(R)[names(R) == "pos"] <- "position"; names(R)[names(R) == "draft_season"] <- "class"
g <- read.csv("../pd_post_player_grades.csv", stringsAsFactors = FALSE)
g <- g[!is.na(g$pick), c("position", "class", "pick", "name", "pre_pctile", "nfl_tier", "p_top_draft", "p_top2_draft", "p_any_draft", "post_score_draft")]
R <- merge(R, g, by = c("position", "class", "pick"), all.x = TRUE)
cat("rows", nrow(R), " joined to grades", sum(!is.na(R$name)), " tier agrees", mean(R$tier == R$nfl_tier, na.rm = TRUE), "\n")
lad <- function(a, b, c) { b <- pmax(b, a); c <- pmax(c, b); cbind(a, b, c) }
S <- lad(R$l1_pick, R$l2_pick, R$l3_pick); Q <- lad(R$l1_i, R$l2_i, R$l3_i); O <- lad(R$l1_cur, R$l2_cur, R$l3_cur)
R$s1 <- S[, 1]; R$s2 <- S[, 2]; R$s3 <- S[, 3]; R$q1 <- Q[, 1]; R$q2 <- Q[, 2]; R$q3 <- Q[, 3]; R$o1 <- O[, 1]; R$o2 <- O[, 2]; R$o3 <- O[, 3]
# ---- mixed: faller bump refit per test class ----
H <- g[g$class <= 2023 & !is.na(g$nfl_tier), ]
H$y1 <- H$nfl_tier <= 1; H$y2 <- H$nfl_tier <= 2; H$y3 <- H$nfl_tier <= 3
pct <- function(v, ref) sapply(v, function(x) mean(ref < x) + 0.5 * mean(ref == x))
fall_flag <- function(pre, score, ref) as.integer(!is.na(pre) & pre >= 0.85 & pct(score, ref) < 0.85)
R$faller <- 0L; R$m1 <- R$q1; R$m2 <- R$q2; R$m3 <- R$q3; R$x1 <- R$x2 <- R$x3 <- NA; BUMP <- list()
for (Y in 2016:2023) {
  h <- H[H$class <= Y - 3, ]
  h$f <- unlist(lapply(seq_len(nrow(h)), function(i) fall_flag(h$pre_pctile[i], h$post_score_draft[i], h$post_score_draft[h$position == h$position[i]])))
  te <- R$class == Y
  R$faller[te] <- unlist(lapply(which(te), function(i) fall_flag(R$pre_pctile[i], R$q1[i] + R$q2[i] + R$q3[i], h$post_score_draft[h$position == R$position[i]])))
  b <- sapply(1:3, function(k) { off <- qlogis(cl(h[[c("p_top_draft", "p_top2_draft", "p_any_draft")[k]]])); y <- as.numeric(h[[paste0("y", k)]])
    coef(glm(y ~ h$f + offset(off), family = binomial))[2] })
  BUMP[[as.character(Y)]] <- data.frame(class = Y, train_classes = paste0("2010-", Y - 3), fallers_train = sum(h$f), fallers_test = sum(R$faller[te]),
                                        odds_top = exp(b[1]), odds_top2 = exp(b[2]), odds_any = exp(b[3]))
  M <- sapply(1:3, function(k) { p <- R[[paste0("q", k)]][te]; ifelse(R$faller[te] == 1, plogis(qlogis(cl(p)) + b[k]), p) })
  M <- lad(M[, 1], M[, 2], M[, 3]); R$m1[te] <- M[, 1]; R$m2[te] <- M[, 2]; R$m3[te] <- M[, 3]
  if (Y >= 2019) {   # strict: bump fit on the rolling odds of classes 2016..Y-3
    r0 <- R[R$class <= Y - 3, ]
    b2 <- sapply(1:3, function(k) { off <- qlogis(cl(r0[[paste0("q", k)]])); y <- as.numeric(r0[[paste0("y", k)]])
      if (sum(r0$faller) < 3) return(0); coef(glm(y ~ r0$faller + offset(off), family = binomial))[2] })
    M <- sapply(1:3, function(k) { p <- R[[paste0("q", k)]][te]; ifelse(R$faller[te] == 1, plogis(qlogis(cl(p)) + b2[k]), p) })
    M <- lad(M[, 1], M[, 2], M[, 3]); R$x1[te] <- M[, 1]; R$x2[te] <- M[, 2]; R$x3[te] <- M[, 3] }
}
bump <- do.call(rbind, BUMP); write.csv(transform(bump, odds_top = round(odds_top, 2), odds_top2 = round(odds_top2, 2), odds_any = round(odds_any, 2)), "tn_rolling_bump.csv", row.names = FALSE)
print(bump, row.names = FALSE)
# ---- metrics ----
R <- R[order(R$class, R$pick), ]; R$crk <- ave(R$pick, R$class, FUN = seq_along); R$tier4 <- R$tier
POOLS <- c("Top 12" = 12, "Top 24" = 24, "Top 48" = 48, "All drafted" = 1e9)
MOD <- c(slot = "s", post = "q", mixed = "m", post_old = "o")
auc <- function(p, y) { if (length(unique(y)) < 2) return(NA); r <- rank(p); n1 <- sum(y); (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * (length(y) - n1)) }
one <- function(x, pf) { P <- sapply(1:3, function(k) cl(x[[paste0(pf, k)]])); if (is.null(dim(P))) P <- matrix(P, 1)
  pr4 <- pmax(cbind(P[, 1], P[, 2] - P[, 1], P[, 3] - P[, 2], 1 - P[, 3]), 1e-4)
  c(brier_top = mean((P[, 1] - x$y1)^2), brier_top2 = mean((P[, 2] - x$y2)^2), brier_any = mean((P[, 3] - x$y3)^2),
    logloss4 = -mean(log(pr4[cbind(seq_len(nrow(x)), x$tier4)])), auc_top = auc(P[, 1], x$y1), auc_any = auc(P[, 3], x$y3),
    pred_any = mean(P[, 3]), act_any = mean(x$y3), pred_top = mean(P[, 1]), act_top = mean(x$y1)) }
res <- do.call(rbind, lapply(names(POOLS), function(pn) { x <- R[R$crk <= POOLS[[pn]], ]
  do.call(rbind, lapply(names(MOD), function(mn) data.frame(pool = pn, model = mn, n = nrow(x), t(round(one(x, MOD[[mn]]), 4))))) }))
write.csv(res, "tn_rolling_metrics.csv", row.names = FALSE); print(res, row.names = FALSE)
MET <- c("brier_top", "brier_top2", "brier_any", "logloss4", "auc_any")
bootf <- function(x0, unit, B = 2000) { est <- sapply(c("post", "mixed", "post_old"), function(m) one(x0, MOD[[m]])[MET] - one(x0, "s")[MET])
  sp <- if (unit == "class") split(seq_len(nrow(x0)), x0$class) else as.list(seq_len(nrow(x0)))
  st <- replicate(B, { i <- unlist(sp[sample(length(sp), length(sp), TRUE)]); x <- x0[i, ]
    sapply(c("post", "mixed", "post_old"), function(m) one(x, MOD[[m]])[MET] - one(x, "s")[MET]) })
  do.call(rbind, lapply(1:3, function(j) data.frame(cmp = paste(c("post", "mixed", "post_old")[j], "- slot"), metric = MET, est = round(est[, j], 4),
    lo = round(apply(st[, j, ], 1, quantile, .025, na.rm = TRUE), 4), hi = round(apply(st[, j, ], 1, quantile, .975, na.rm = TRUE), 4)))) }
boot <- do.call(rbind, lapply(names(POOLS), function(pn) { x0 <- R[R$crk <= POOLS[[pn]], ]
  rbind(cbind(pool = pn, unit = "class", bootf(x0, "class")), cbind(pool = pn, unit = "player", bootf(x0, "player"))) }))
boot$sig <- ifelse(boot$lo > 0 | boot$hi < 0, "*", "")
write.csv(boot, "tn_rolling_bootstrap.csv", row.names = FALSE)
print(boot[boot$metric %in% c("brier_any", "brier_top", "auc_any"), ], row.names = FALSE)
# strict mixed, 2019-2023
x <- R[R$class >= 2019, ]
st <- do.call(rbind, lapply(names(POOLS), function(pn) { z <- x[x$crk <= POOLS[[pn]], ]
  do.call(rbind, lapply(c(slot = "s", post = "q", mixed = "m", mixed_strict = "x"), function(pf) data.frame(pool = pn, n = nrow(z), t(round(one(z, pf)[c("brier_top", "brier_any", "logloss4", "auc_any")], 4))))) |>
    transform(model = c("slot", "post", "mixed", "mixed_strict")) }))
write.csv(st, "tn_rolling_strict_mixed_2019_2023.csv", row.names = FALSE); print(st, row.names = FALSE)
pp <- do.call(rbind, lapply(c("Top 24", "Top 48", "All drafted"), function(pn) do.call(rbind, lapply(c("QB", "RB", "WR", "TE"), function(p) {
  z <- R[R$crk <= POOLS[[pn]] & R$position == p, ]
  do.call(rbind, lapply(names(MOD), function(mn) { v <- one(z, MOD[[mn]]); data.frame(pool = pn, position = p, model = mn, n = nrow(z), hits_any = sum(z$y3),
    brier_any = round(v[["brier_any"]], 4), brier_top = round(v[["brier_top"]], 4), auc_any = round(v[["auc_any"]], 3)) })) }))))
write.csv(pp, "tn_rolling_by_position.csv", row.names = FALSE); print(pp[pp$model != "post_old", ], row.names = FALSE)
write.csv(R[, c("class", "position", "name", "pick", "crk", "tier", "faller", "s1", "s2", "s3", "q1", "q2", "q3", "m1", "m2", "m3", "o1", "o2", "o3")], "tn_rolling_player_odds.csv", row.names = FALSE)
