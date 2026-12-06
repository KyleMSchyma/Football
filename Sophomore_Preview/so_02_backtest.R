# =============================================================================
# Sophomore preview, step 2: backtest (usage: Rscript so_02_backtest.R QB   -- one position per run)
#
# Three ways to grade the same 2010-2023 players, all with the live pd_02 recipe and folds:
#   FULL   live inputs from the full college career, model trained on full careers   (= the live board)
#   LIVE2  the same full-career model, fed only the sophomore snapshot                (the coordinator's
#          "re-grade with the live model using two seasons")
#   SOPH   the same recipe RE-TRAINED on sophomore snapshots and fed sophomore snapshots
# Folds: strict rolling origin (test class Y = 2016-2023, train on classes <= Y - 3) and
# leave-one-class-out (2010-2023). Common set = players visible at the sophomore stage, so all three
# are scored on exactly the same people; FULL is also reported on its whole pool.
# Metrics: AUC, Brier, Brier skill (vs the snapshot base rate, same for all three), log loss,
# Spearman(score, actual tier points), top-K recall per class, bootstrap CIs on Brier differences.
# Outputs: soph_out/so_<pos>_oof.csv, _metrics.csv, _boot.csv, _topk.csv
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); POS <- if (length(args)) args[1] else "TE"
source("pd_common.R"); source("so_common.R")
cat("position:", POS, "\n")
vars <- feats_for(POS); sv <- simple_vars_for(POS)
CHOSEN <- readRDS(sprintf("pd_%s_models.rds", POS))$chosen
cat("live chosen model:", CHOSEN, "\n")

full <- readRDS("pd_pool.rds") %>% filter(position == POS, outcome_known, class %in% TRAIN_CLASSES) %>%
  mutate(y1 = as.integer(tier == 1), y2 = as.integer(tier <= 2), y3 = as.integer(tier <= 3))
snap <- readRDS("soph_out/so_snap_hist.rds") %>% filter(position == POS)
cat("full-career pool:", nrow(full), " visible at sophomore stage:", nrow(snap),
    " hits (top/top2/any) full:", paste(colSums(full[, YS]), collapse = "/"), " visible:", paste(colSums(snap[, YS]), collapse = "/"), "\n")

run_cv <- function(scheme) {
  tests <- if (scheme == "LOCO") TRAIN_CLASSES else ROLL_TESTS
  bind_rows(lapply(tests, function(Y) {
    trf <- if (scheme == "LOCO") filter(full, class != Y) else filter(full, class <= Y - 3)
    trs <- if (scheme == "LOCO") filter(snap, class != Y) else filter(snap, class <= Y - 3)
    tef <- filter(full, class == Y); tes <- filter(snap, class == Y)
    cat(scheme, Y, "train full", nrow(trf), "snap", nrow(trs), "| test full", nrow(tef), "snap", nrow(tes), "\n")
    Mf <- fit_all(trf, vars, sv); Ms <- fit_all(trs, vars, sv)
    a <- cbind(tef %>% select(athlete_id, name, class, p_team, drafted, round, pick, best, tier, y1, y2, y3), predict_all(Mf, tef, "FULL_"))
    b <- cbind(tes %>% select(athlete_id), predict_all(Mf, tes, "LIVE2_"), predict_all(Ms, tes, "SOPH_"))
    a %>% left_join(b, by = "athlete_id") %>% mutate(scheme = scheme, visible = athlete_id %in% tes$athlete_id)
  }))
}
t0 <- Sys.time()
oof <- bind_rows(run_cv("Rolling"), run_cv("LOCO"))
cat("CV time:", round(difftime(Sys.time(), t0, units = "mins"), 1), "min\n")
write.csv(oof, sprintf("soph_out/so_%s_oof.csv", POS), row.names = FALSE)

VARIANTS <- c("FULL", "LIVE2", "SOPH")
score_of <- function(d, v, m) d[[paste0(v, "_p1_", m)]] + d[[paste0(v, "_p2_", m)]] + d[[paste0(v, "_p3_", m)]]
met <- list()
for (s in c("Rolling", "LOCO")) for (set in c("common", "all")) for (v in VARIANTS) for (m in MODELS) {
  if (set == "all" && v != "FULL") next
  d <- filter(oof, scheme == s, set == "all" | visible)
  ref <- if (set == "common") "SOPH" else "FULL"
  act_pts <- 4 - d$tier; sc <- score_of(d, v, m)
  for (k in 1:3) {
    y <- d[[YS[k]]]; p <- d[[paste0(v, "_p", k, "_", m)]]; pn <- d[[paste0(ref, "_p", k, "_null")]]
    met[[length(met) + 1]] <- data.frame(scheme = s, set = set, variant = v, model = m, target = tier_labels(POS)[k],
      n = nrow(d), hits = sum(y), mean_p = mean(p), AUC = aucf(y, p), Brier = brier(p, y), BSS = 1 - brier(p, y) / brier(pn, y),
      LogLoss = logloss(p, y),
      spearman = suppressWarnings(cor(sc, act_pts, method = "spearman")),
      spearman_in_class = mean(sapply(split(seq_len(nrow(d)), d$class), function(i) suppressWarnings(cor(sc[i], act_pts[i], method = "spearman"))), na.rm = TRUE))
  }
}
metrics <- bind_rows(met) %>% mutate(across(where(is.double), ~ round(.x, 4)), chosen = model == CHOSEN)
write.csv(metrics, sprintf("soph_out/so_%s_metrics.csv", POS), row.names = FALSE)
cat("\n===== Chosen model (", CHOSEN, "), common set =====\n")
print(as.data.frame(metrics %>% filter(chosen, set == "common") %>% select(scheme, variant, target, n, hits, mean_p, AUC, Brier, BSS, spearman)), row.names = FALSE)
cat("\n===== Best SOPH model by rolling Brier skill (mean of three tiers) =====\n")
print(as.data.frame(metrics %>% filter(set == "common", variant == "SOPH", model != "null") %>% group_by(scheme, model) %>%
  summarize(mean_BSS = mean(BSS), mean_AUC = mean(AUC, na.rm = TRUE), .groups = "drop") %>% arrange(scheme, desc(mean_BSS))), row.names = FALSE)

# bootstrap CIs (players resampled) on Brier differences, chosen model, common set
bt <- list()
for (s in c("Rolling", "LOCO")) {
  d <- filter(oof, scheme == s, visible); n <- nrow(d)
  for (k in 1:3) for (cmp in list(c("SOPH", "FULL"), c("SOPH", "LIVE2"), c("LIVE2", "FULL"), c("SOPH", "null"))) {
    p_a <- d[[paste0(cmp[1], "_p", k, "_", CHOSEN)]]
    p_b <- if (cmp[2] == "null") d[[paste0("SOPH_p", k, "_null")]] else d[[paste0(cmp[2], "_p", k, "_", CHOSEN)]]
    y <- d[[YS[k]]]
    ci <- boot_ci(function(i) brier(p_a[i], y[i]) - brier(p_b[i], y[i]), n)
    bt[[length(bt) + 1]] <- data.frame(scheme = s, target = tier_labels(POS)[k], compare = paste(cmp, collapse = " - "),
                                       diff = ci[1], lo = ci[2], hi = ci[3])
  }
}
boot <- bind_rows(bt) %>% mutate(across(where(is.double), ~ signif(.x, 4)), verdict = ifelse(hi < 0, "first better", ifelse(lo > 0, "second better", "tie")))
write.csv(boot, sprintf("soph_out/so_%s_boot.csv", POS), row.names = FALSE)
cat("\n===== Bootstrap Brier differences (negative = first better) =====\n"); print(as.data.frame(boot), row.names = FALSE)

# top-K recall per class: of the class's tier hits (visible or not), how many sit in each board's top K?
K <- TOPK[[POS]]
tk <- bind_rows(lapply(c("Rolling", "LOCO"), function(s) bind_rows(lapply(split(filter(oof, scheme == s), filter(oof, scheme == s)$class), function(d) {
  top_of <- function(sc) rank(-sc, ties.method = "first", na.last = "keep") <= K
  f <- top_of(score_of(d, "FULL", CHOSEN)); so <- top_of(ifelse(d$visible, score_of(d, "SOPH", CHOSEN), NA))
  l2 <- top_of(ifelse(d$visible, score_of(d, "LIVE2", CHOSEN), NA))
  data.frame(scheme = s, class = d$class[1], K = K, top_hits = sum(d$y1), any_hits = sum(d$y3),
             full_top = sum(d$y1[f]), full_any = sum(d$y3[f]),
             soph_top = sum(d$y1[so %in% TRUE]), soph_any = sum(d$y3[so %in% TRUE]),
             live2_top = sum(d$y1[l2 %in% TRUE]), live2_any = sum(d$y3[l2 %in% TRUE]),
             overlap_full_soph = sum(f & so %in% TRUE))
}))))   # PC fix: one ")" too many here
write.csv(tk, sprintf("soph_out/so_%s_topk.csv", POS), row.names = FALSE)
cat("\n===== Top", K, "per class: tier hits captured =====\n"); print(as.data.frame(tk), row.names = FALSE)
