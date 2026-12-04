# Scores the hierarchical Bayesian backtests against the live models and the PR #75 models on the SAME players.
#   Brier skill (vs the training base rate, as ct_02) per tier step and averaged over the 3 steps, AUC (any tier),
#   paired bootstrap (2,000 player resamples, seed 2026) of mean Brier vs a reference model (negative = HB better).
#   usage: Rscript hb_02_score.R pre|post
args <- commandArgs(trailingOnly = TRUE); SET <- args[1]
suppressMessages({ library(dplyr); library(tidyr); library(pROC) })
CT <- "../Course_Technique_Audit/tests"
ct <- read.csv(file.path(CT, sprintf("ct_%s_oof.csv", SET)), stringsAsFactors = FALSE)
keep_m <- c("null", "base", "pool", if (SET == "post") "pick")
o <- ct %>% select(pos, id, class, scheme, tier, y1, y2, y3, all_of(as.vector(outer(paste0("p", 1:3, "_"), keep_m, paste0))))
names(o) <- sub("_base$", "_enet_perpos", sub("_pool$", "_enet_pooled", names(o)))
if (SET == "pre") {
  chosen <- c(QB = "enet", RB = "enet", WR = "glm", TE = "ens")
  live <- bind_rows(lapply(names(chosen), function(P) { l <- read.csv(sprintf("../PreDraft_Model/pd_%s_oof.csv", P))
    data.frame(pos = P, id = paste(l$athlete_id, l$class), scheme = l$scheme, p1_live = l[[paste0("p1_", chosen[P])]],
               p2_live = l[[paste0("p2_", chosen[P])]], p3_live = l[[paste0("p3_", chosen[P])]]) }))
} else {
  live <- bind_rows(lapply(list.files(CT, pattern = "^ct_post_ladder_oof_.*csv$", full.names = TRUE), read.csv)) %>%
    distinct(scheme, id, .keep_all = TRUE) %>%
    transmute(pos, id, scheme, p1_live = live_q1, p2_live = live_q2, p3_live = live_q3, p1_ladder_pooled = pool_q1, p2_ladder_pooled = pool_q2, p3_ladder_pooled = pool_q3)
}
o <- o %>% left_join(live, by = c("pos", "id", "scheme"))
for (v in c("partial", "partial1", "complete", "nopool")) for (s in c("Rolling", "LOCO")) {
  f <- sprintf("out/hb_%s_%s_%s_oof.csv", SET, s, v); if (!file.exists(f)) next
  h <- read.csv(f, stringsAsFactors = FALSE) %>% transmute(pos, id, scheme, a1 = q1, a2 = q2, a3 = q3)
  names(h)[4:6] <- paste0("p", 1:3, "_hb_", v)
  o <- if (paste0("p1_hb_", v) %in% names(o)) rows_update(o, h, by = c("pos", "id", "scheme"), unmatched = "ignore") else left_join(o, h, by = c("pos", "id", "scheme"))
}
o <- o %>% filter(!is.na(p3_live), !is.na(p3_hb_partial1))
M <- setdiff(sub("^p1_", "", grep("^p1_", names(o), value = TRUE)), "null")
br <- function(p, y) mean((p - y)^2)
aucf <- function(y, p) if (length(unique(y)) < 2 || all(is.na(p))) NA else as.numeric(auc(roc(y, p, quiet = TRUE, direction = "<")))
met <- list(); bo <- list(); set.seed(2026)
mb <- function(d, v) rowMeans(sapply(1:3, function(k) (d[[paste0("p", k, "_", v)]] - d[[paste0("y", k)]])^2))
for (s in unique(o$scheme)) for (P in c("QB", "RB", "WR", "TE", "All")) {
  d <- filter(o, scheme == s); if (P != "All") d <- filter(d, pos == P)
  for (v in M) { if (anyNA(d[[paste0("p1_", v)]])) next
    bss <- sapply(1:3, function(k) 1 - br(d[[paste0("p", k, "_", v)]], d[[paste0("y", k)]]) / br(d[[paste0("p", k, "_null")]], d[[paste0("y", k)]]))
    met[[length(met) + 1]] <- data.frame(set = SET, scheme = s, pos = P, model = v, n = nrow(d), hits_any = sum(d$y3),
      BSS_top = bss[1], BSS_top2 = bss[2], BSS_any = bss[3], BSS_mean = mean(bss), AUC_any = aucf(d$y3, d[[paste0("p3_", v)]])) }
  idx <- replicate(2000, sample.int(nrow(d), replace = TRUE))
  for (ref in intersect(c("live", "enet_pooled", "hb_nopool", "ladder_pooled"), M)) for (v in grep("^hb_", M, value = TRUE)) {
    if (v == ref || anyNA(d[[paste0("p1_", v)]]) || anyNA(d[[paste0("p1_", ref)]])) next
    dd <- mb(d, v) - mb(d, ref); bs <- apply(idx, 2, function(i) mean(dd[i]))
    bo[[length(bo) + 1]] <- data.frame(set = SET, scheme = s, pos = P, model = v, vs = ref, diff = signif(mean(dd), 3),
      lo = signif(quantile(bs, .025), 3), hi = signif(quantile(bs, .975), 3)) }
}
met <- bind_rows(met) %>% mutate(across(where(is.double), ~ round(.x, 4)))
bo <- bind_rows(bo) %>% mutate(verdict = ifelse(hi < 0, "HB better", ifelse(lo > 0, "HB worse", "tie")))
write.csv(met, sprintf("out/hb_%s_metrics.csv", SET), row.names = FALSE); write.csv(bo, sprintf("out/hb_%s_boot.csv", SET), row.names = FALSE)
write.csv(o, sprintf("out/hb_%s_joined_oof.csv", SET), row.names = FALSE)
options(width = 250)
print(as.data.frame(met %>% select(scheme, pos, model, BSS_mean) %>% pivot_wider(names_from = model, values_from = BSS_mean)))
print(bo, row.names = FALSE)
