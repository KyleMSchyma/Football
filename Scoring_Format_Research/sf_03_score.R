# =============================================================================
# Step 3: score keep (live full-PPR model) vs refit (trained on the setup's own tiers), both against the setup's tiers.
#   usage: Rscript sf_03_score.R    (reads out/sf_pre_oof.csv, out/sf_post_oof.csv)
# Metrics per set x scheme x position x setup:
#   BSS_mean  Brier skill over the 3 tier rungs vs the training base rate (higher = better)
#   AUC_any   AUC of P(any tier)
#   rho_pts   Spearman of the ladder score (P(top) + P(top two) + P(any)) with the setup's 3-year fantasy points
#   Aplus_hit / A_hit  share of A+ (top 5% within position and class) / A+ or A (top 15%) prospects who hit any tier
#   rho_keep_refit, grade_change  how much the two models' rankings and five-grade letters differ on the same players
# Paired bootstrap (2,000 player resamples, seed 2026) of refit - keep for mean Brier and rho_pts.
# Writes out/sf_metrics.csv, out/sf_boot.csv, out/sf_grade_changes.csv
# =============================================================================
SF_DIR <- getwd(); source("sf_common.R"); suppressMessages(library(pROC))
br <- function(p, y) mean((p - y)^2)
aucf <- function(y, p) if (length(unique(y)) < 2) NA else as.numeric(auc(roc(y, p, quiet = TRUE, direction = "<")))
grade <- function(score, g) { pct <- ave(score, g, FUN = function(x) (rank(x, ties.method = "average") - 0.5) / length(x) * 100)
  cut(pct, c(-Inf, 25, 65, 85, 95, Inf), labels = c("D", "C", "B", "A", "A+"), right = FALSE) }
met <- list(); bo <- list(); gc <- list(); set.seed(2026)
for (SET in c("post", "pre")) {
  o <- read.csv(sprintf("out/sf_%s_oof.csv", SET), stringsAsFactors = FALSE)
  for (S in names(SETUPS)) { o[[paste0("sc_", S)]] <- o[[paste0("p1_", S)]] + o[[paste0("p2_", S)]] + o[[paste0("p3_", S)]]
    o[[paste0("g_", S)]] <- grade(o[[paste0("sc_", S)]], paste(o$pos, o$class, o$scheme)) }
  for (sch in c("Rolling", "LOCO")) for (P in c(POSITIONS, "All")) for (S in names(SETUPS)) {
    d <- o %>% filter(scheme == sch, P == "All" | pos == P); tS <- d[[paste0("tier_", S)]]; yk <- sapply(1:3, function(k) as.integer(tS <= k))
    one <- function(M) { bss <- sapply(1:3, function(k) 1 - br(d[[paste0("p", k, "_", M)]], yk[, k]) / br(d[[paste0("null", k, "_", S)]], yk[, k]))
      g <- d[[paste0("g_", M)]]
      c(BSS_mean = mean(bss), AUC_any = aucf(yk[, 3], d[[paste0("p3_", M)]]), rho_pts = cor(d[[paste0("sc_", M)]], d[[paste0("pts_", S)]], method = "spearman"),
        Aplus_hit = mean(yk[g == "A+", 3]), A_hit = mean(yk[g %in% c("A+", "A"), 3]), Aplus_top = mean(yk[g == "A+", 1])) }
    k1 <- one("PPR4"); r1 <- one(S)
    met[[length(met) + 1]] <- data.frame(set = SET, scheme = sch, pos = P, setup = S, n = nrow(d), hits_any = sum(yk[, 3]),
      tiers_changed = sum(tS != d$tier_PPR4), model = c("keep", "refit"), rbind(k1, r1), row.names = NULL,
      rho_keep_refit = cor(d$sc_PPR4, d[[paste0("sc_", S)]], method = "spearman"), grade_change = mean(d$g_PPR4 != d[[paste0("g_", S)]]))
    if (S != "PPR4") {
      mb <- function(M) rowMeans(sapply(1:3, function(k) (d[[paste0("p", k, "_", M)]] - yk[, k])^2))
      dd <- mb(S) - mb("PPR4"); idx <- replicate(2000, sample.int(nrow(d), replace = TRUE))
      bs <- apply(idx, 2, function(i) mean(dd[i]))
      rh <- apply(idx, 2, function(i) cor(d[[paste0("sc_", S)]][i], d[[paste0("pts_", S)]][i], method = "spearman") -
                                     cor(d$sc_PPR4[i], d[[paste0("pts_", S)]][i], method = "spearman"))
      bo[[length(bo) + 1]] <- data.frame(set = SET, scheme = sch, pos = P, setup = S,
        metric = c("Brier (refit - keep)", "Spearman (refit - keep)"), diff = c(mean(dd), r1[["rho_pts"]] - k1[["rho_pts"]]),
        lo = c(quantile(bs, .025), quantile(rh, .025, na.rm = TRUE)), hi = c(quantile(bs, .975), quantile(rh, .975, na.rm = TRUE)),
        rel = c(mean(dd) / mean(mb("PPR4")), NA))
    }
  }
  # grade transitions keep -> refit (LOCO, every class once)
  for (S in setdiff(names(SETUPS), "PPR4")) gc[[length(gc) + 1]] <- o %>% filter(scheme == "LOCO") %>%
    count(pos, keep = .data$g_PPR4, refit = .data[[paste0("g_", S)]]) %>% mutate(set = SET, setup = S)
}
M <- bind_rows(met) %>% mutate(across(where(is.double), ~ round(.x, 4)))
B <- bind_rows(bo) %>% mutate(verdict = ifelse(metric == "Brier (refit - keep)", ifelse(hi < 0, "refit better", ifelse(lo > 0, "refit worse", "tie")),
                                               ifelse(lo > 0, "refit better", ifelse(hi < 0, "refit worse", "tie")))) %>% mutate(across(c(diff, lo, hi, rel), ~ signif(.x, 3)))
write.csv(M, "out/sf_metrics.csv", row.names = FALSE); write.csv(B, "out/sf_boot.csv", row.names = FALSE); write.csv(bind_rows(gc), "out/sf_grade_changes.csv", row.names = FALSE)
options(width = 250)
print(as.data.frame(M %>% filter(setup != "PPR4") %>% select(set, scheme, pos, setup, tiers_changed, model, BSS_mean, rho_pts, A_hit, rho_keep_refit, grade_change) %>%
  pivot_wider(names_from = model, values_from = c(BSS_mean, rho_pts, A_hit))), row.names = FALSE)
cat("\nverdicts:\n"); print(table(B$metric, B$verdict))
print(B %>% filter(verdict != "tie"), row.names = FALSE)
