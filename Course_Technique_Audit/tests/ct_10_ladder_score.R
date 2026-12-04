# Scores the pooled vs live post-draft ordinal ladders (ct_post_ladder_oof_*.csv): Brier skill per tier step, RPS,
# AUC (any tier), paired bootstrap of the mean Brier over the three steps (2,000 player resamples, seed 2026).
suppressMessages(library(dplyr))
o <- bind_rows(lapply(list.files(pattern = "^ct_post_ladder_oof_.*csv$"), read.csv)) %>% distinct(scheme, id, .keep_all = TRUE)
for (k in 1:3) o[[paste0("y", k)]] <- as.integer(o$tier <= k)
mb <- function(x, m) rowMeans(sapply(1:3, function(k) (x[[paste0(m, "_q", k)]] - x[[paste0("y", k)]])^2))
met <- list(); bo <- list(); set.seed(2026)
for (s in unique(o$scheme)) for (P in c("QB", "RB", "WR", "TE", "All")) {
  x <- filter(o, scheme == s); if (P != "All") x <- filter(x, pos == P)
  nb <- rowMeans(sapply(1:3, function(k) (mean(x[[paste0("y", k)]]) - x[[paste0("y", k)]])^2))
  for (m in c("live", "pool")) met[[length(met) + 1]] <- data.frame(scheme = s, pos = P, model = m, n = nrow(x), BSS = 1 - mean(mb(x, m)) / mean(nb),
    AUC_any = as.numeric(pROC::auc(pROC::roc(x$y3, x[[paste0(m, "_q3")]], quiet = TRUE, direction = "<"))))
  dd <- mb(x, "pool") - mb(x, "live"); bs <- replicate(2000, mean(sample(dd, replace = TRUE)))
  bo[[length(bo) + 1]] <- data.frame(scheme = s, pos = P, diff = signif(mean(dd), 3), lo = signif(quantile(bs, .025), 3), hi = signif(quantile(bs, .975), 3))
}
met <- bind_rows(met) %>% mutate(across(where(is.double), ~ round(.x, 4))); bo <- bind_rows(bo) %>% mutate(verdict = ifelse(hi < 0, "pool better", ifelse(lo > 0, "live better", "tie")))
write.csv(met, "ct_post_ladder_metrics.csv", row.names = FALSE); write.csv(bo, "ct_post_ladder_boot.csv", row.names = FALSE)
print(as.data.frame(tidyr::pivot_wider(met %>% select(scheme, pos, model, BSS), names_from = model, values_from = BSS))); print(bo, row.names = FALSE)
