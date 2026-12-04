# Scores the GAM backtest against the live models, the PR #75 pooled elastic net and the PR #78 Bayesian models on the
# SAME players (inner join). Brier skill vs the training base rate per tier step and averaged over the 3 steps, AUC
# (any tier), calibration (predicted / actual any-tier hits), and a paired bootstrap (2,000 player resamples, seed 2026)
# of mean Brier, GAM variant minus reference (negative = GAM better).
#   usage: Rscript ga_02_score.R pre|post
args <- commandArgs(trailingOnly = TRUE); SET <- args[1]
suppressMessages({ library(dplyr); library(tidyr); library(pROC) })
CT <- "../Course_Technique_Audit/tests"; HB <- "../Hierarchical_Bayes/out"
ct <- read.csv(file.path(CT, sprintf("ct_%s_oof.csv", SET)), stringsAsFactors = FALSE)
keep_m <- c("base", "pool", if (SET == "post") "pick")
o <- ct %>% select(pos, id, scheme, all_of(as.vector(outer(paste0("p", 1:3, "_"), keep_m, paste0))))
names(o) <- sub("_base$", "_enet_perpos", sub("_pool$", "_enet_pooled", names(o)))
if (SET == "pre") {
  chosen <- c(QB = "enet", RB = "enet", WR = "glm", TE = "ens")
  live <- bind_rows(lapply(names(chosen), function(P) { l <- read.csv(sprintf("../PreDraft_Model/pd_%s_oof.csv", P))
    data.frame(pos = P, id = paste(l$athlete_id, l$class), scheme = l$scheme, p1_live = l[[paste0("p1_", chosen[P])]],
               p2_live = l[[paste0("p2_", chosen[P])]], p3_live = l[[paste0("p3_", chosen[P])]]) }))
} else {
  live <- bind_rows(lapply(list.files(CT, pattern = "^ct_post_ladder_oof_.*csv$", full.names = TRUE), read.csv)) %>%
    distinct(scheme, id, .keep_all = TRUE) %>% transmute(pos, id, scheme, p1_live = live_q1, p2_live = live_q2, p3_live = live_q3)
}
ga <- read.csv(sprintf("out/ga_%s_oof.csv", SET), stringsAsFactors = FALSE)
names(ga) <- sub("_(lin|gam|lin_ord|gam_ord)$", "_ga_\\1", names(ga))
fx <- sprintf("out/ga_%s_extra_oof.csv", SET)
if (file.exists(fx)) ga <- ga %>% inner_join(read.csv(fx, stringsAsFactors = FALSE), by = c("pos", "id", "scheme"))
o <- ga %>% inner_join(o, by = c("pos", "id", "scheme")) %>% inner_join(live, by = c("pos", "id", "scheme"))
for (v in c("partial1", "complete")) {
  h <- bind_rows(lapply(c("Rolling", "LOCO"), function(s) read.csv(sprintf("%s/hb_%s_%s_%s_oof.csv", HB, SET, s, v)))) %>%
    transmute(pos, id, scheme, a1 = q1, a2 = q2, a3 = q3); names(h)[4:6] <- paste0("p", 1:3, "_hb_", v)
  o <- o %>% inner_join(h, by = c("pos", "id", "scheme"))
}
cat("joined rows", nrow(o), "of", nrow(ga), "\n")
M <- setdiff(sub("^p1_", "", grep("^p1_", names(o), value = TRUE)), "null")
br <- function(p, y) mean((p - y)^2)
aucf <- function(y, p) if (length(unique(y)) < 2) NA else as.numeric(auc(roc(y, p, quiet = TRUE, direction = "<")))
mb <- function(d, v) rowMeans(sapply(1:3, function(k) (d[[paste0("p", k, "_", v)]] - d[[paste0("y", k)]])^2))
met <- list(); bo <- list(); set.seed(2026)
for (s in c("Rolling", "LOCO")) for (P in c("QB", "RB", "WR", "TE", "All")) {
  d <- filter(o, scheme == s); if (P != "All") d <- filter(d, pos == P)
  for (v in M) { bss <- sapply(1:3, function(k) 1 - br(d[[paste0("p", k, "_", v)]], d[[paste0("y", k)]]) / br(d[[paste0("p", k, "_null")]], d[[paste0("y", k)]]))
    met[[length(met) + 1]] <- data.frame(set = SET, scheme = s, pos = P, model = v, n = nrow(d), hits_any = sum(d$y3),
      BSS_top = bss[1], BSS_top2 = bss[2], BSS_any = bss[3], BSS_mean = mean(bss), AUC_any = aucf(d$y3, d[[paste0("p3_", v)]]),
      calib_any = sum(d[[paste0("p3_", v)]]) / sum(d$y3)) }
  idx <- replicate(2000, sample.int(nrow(d), replace = TRUE))
  GV <- intersect(c("ga_gam", "ga_gam_ord", "ga_lin", "ga_lin_ord", "ga_key_ord", "ga_pool_lin_ord", "ga_pool_gam_ord"), M)
  eg <- as.matrix(expand.grid(GV,
                 c("live", "enet_pooled", "hb_complete", "hb_partial1", if (SET == "post") "pick"), stringsAsFactors = FALSE)); colnames(eg) <- NULL
  pairs <- rbind(c("ga_gam", "ga_lin"), c("ga_gam_ord", "ga_lin_ord"), if ("ga_key_ord" %in% M) rbind(c("ga_key_ord", "ga_lin_ord"), c("ga_pool_gam_ord", "ga_pool_lin_ord")), eg)
  for (r in seq_len(nrow(pairs))) { v <- pairs[r, 1]; ref <- pairs[r, 2]
    dd <- mb(d, v) - mb(d, ref); bs <- apply(idx, 2, function(i) mean(dd[i]))
    bo[[length(bo) + 1]] <- data.frame(set = SET, scheme = s, pos = P, model = v, vs = ref, diff = signif(mean(dd), 3),
      rel = signif(mean(dd) / mean(mb(d, ref)), 3), lo = signif(quantile(bs, .025), 3), hi = signif(quantile(bs, .975), 3)) }
}
met <- bind_rows(met) %>% mutate(across(where(is.double), ~ round(.x, 4)))
bo <- bind_rows(bo) %>% mutate(verdict = ifelse(hi < 0, "GAM better", ifelse(lo > 0, "GAM worse", "tie")))
write.csv(met, sprintf("out/ga_%s_metrics.csv", SET), row.names = FALSE); write.csv(bo, sprintf("out/ga_%s_boot.csv", SET), row.names = FALSE)
options(width = 250)
print(as.data.frame(met %>% select(scheme, pos, model, BSS_mean) %>% pivot_wider(names_from = model, values_from = BSS_mean)))
print(as.data.frame(met %>% filter(pos == "All") %>% select(scheme, model, BSS_top, AUC_any, calib_any)))
print(bo %>% filter(pos == "All" | verdict != "tie"), row.names = FALSE)
