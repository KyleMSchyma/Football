# Scores ct_<set>_oof.csv: Brier skill (vs training base rate) per tier, mean over the 3 tiers, AUC, and a paired
# bootstrap (2,000 player resamples, seed 2026) of each variant's mean Brier minus base. Pre-draft also scores the LIVE
# chosen model's own out-of-fold odds (pd_<POS>_oof.csv: QB/RB enet, WR 5-input GLM, TE ensemble) on the same players.
# Adoption reading (A127 style): "better" only if the rolling 95% interval is below 0 AND LOCO is lower too.
#   usage: Rscript ct_02_score.R pre|post
args <- commandArgs(trailingOnly = TRUE); SET <- if (length(args)) args[1] else "pre"
suppressMessages({ library(dplyr); library(tidyr); library(pROC) })
o <- read.csv(sprintf("ct_%s_oof.csv", SET), stringsAsFactors = FALSE)
if (SET == "pre") {
  chosen <- c(QB = "enet", RB = "enet", WR = "glm", TE = "ens")
  live <- bind_rows(lapply(names(chosen), function(P) { l <- read.csv(sprintf("../../PreDraft_Model/pd_%s_oof.csv", P))
    data.frame(pos = P, id = paste(l$athlete_id, l$class), scheme = l$scheme, p1_live = l[[paste0("p1_", chosen[P])]],
               p2_live = l[[paste0("p2_", chosen[P])]], p3_live = l[[paste0("p3_", chosen[P])]]) }))
  o <- o %>% left_join(live, by = c("pos", "id", "scheme"))
  cat("live odds matched:", round(mean(!is.na(o$p3_live)), 3), "\n"); o <- o %>% filter(!is.na(p3_live))
}
V <- setdiff(sub("^p1_", "", grep("^p1_", names(o), value = TRUE)), "null")
br <- function(p, y) mean((p - y)^2)
aucf <- function(y, p) if (length(unique(y)) < 2) NA else as.numeric(auc(roc(y, p, quiet = TRUE, direction = "<")))
met <- list()
for (s in unique(o$scheme)) for (P in c("QB", "RB", "WR", "TE", "All")) {
  d <- if (P == "All") filter(o, scheme == s) else filter(o, scheme == s, pos == P)
  for (v in V) { bss <- sapply(1:3, function(k) 1 - br(d[[paste0("p", k, "_", v)]], d[[paste0("y", k)]]) / br(d[[paste0("p", k, "_null")]], d[[paste0("y", k)]]))
    met[[length(met) + 1]] <- data.frame(set = SET, scheme = s, pos = P, variant = v, n = nrow(d), hits_any = sum(d$y3),
      BSS_top = bss[1], BSS_top2 = bss[2], BSS_any = bss[3], BSS_mean = mean(bss), AUC_any = aucf(d$y3, d[[paste0("p3_", v)]])) } }
met <- bind_rows(met) %>% mutate(across(where(is.double), ~ round(.x, 4)))
write.csv(met, sprintf("ct_%s_metrics.csv", SET), row.names = FALSE)
options(width = 220)
print(as.data.frame(met %>% select(scheme, pos, variant, BSS_mean) %>% pivot_wider(names_from = variant, values_from = BSS_mean)))
# bootstrap: mean Brier over the 3 tiers, variant - base (negative = variant better)
mb <- function(d, v) rowMeans(sapply(1:3, function(k) (d[[paste0("p", k, "_", v)]] - d[[paste0("y", k)]])^2))
set.seed(2026); bo <- list()
for (s in unique(o$scheme)) for (P in c("QB", "RB", "WR", "TE", "All")) {
  d <- if (P == "All") filter(o, scheme == s) else filter(o, scheme == s, pos == P); n <- nrow(d)
  idx <- replicate(2000, sample.int(n, replace = TRUE))
  b0 <- mb(d, "base")
  for (v in setdiff(V, "base")) { dd <- mb(d, v) - b0; bs <- apply(idx, 2, function(i) mean(dd[i]))
    bo[[length(bo) + 1]] <- data.frame(set = SET, scheme = s, pos = P, variant = v, diff = mean(dd), lo = quantile(bs, .025), hi = quantile(bs, .975),
                                       rel = mean(dd) / mean(b0)) } }
bo <- bind_rows(bo) %>% mutate(verdict = ifelse(hi < 0, "better", ifelse(lo > 0, "worse", "tie"))) %>% mutate(across(c(diff, lo, hi, rel), ~ signif(.x, 3)))
write.csv(bo, sprintf("ct_%s_boot.csv", SET), row.names = FALSE); print(bo, row.names = FALSE)
