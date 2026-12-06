# =============================================================================
# Sophomore preview, step 3: grade scale, hit rates by grade, grade moves, 2028 watchlist, charts
#   Model for the watchlist = the live chosen model type per position (QB enet, RB enet, WR glm,
#   TE ens) RE-TRAINED on 2010-2023 sophomore snapshots (SOPH in step 2).
#   Grade = percentile of the score among DRAFTED players at the position, 2010-2023, using their
#   out-of-class (LOCO) sophomore-stage scores; same five-grade cut points as the live boards
#   (A+ top 5%, A 85-95, B 65-85, C 25-65, D bottom 25%).
# Outputs (soph_out/): so_hist_grades.csv, so_hit_by_grade.csv, so_grade_moves.csv, so_importance.csv,
#   so_2028_board.csv (every graded true sophomore), so_2028_rs_soph.csv (redshirt sophomores, live 2027 grade),
#   so_summary_metrics.csv, plots so_plot_*.png
# =============================================================================
source("pd_common.R"); source("so_common.R")
live_env <- new.env(); sys.source("pd_model_fns.R", envir = live_env)   # live saved-model predict_all, kept apart from this study's
predict_live <- live_env$predict_all
suppressMessages(library(ggplot2))
GR_COLS <- c("A+" = "#0072B2", "A" = "#56B4E9", "B" = "#009E73", "C" = "#E69F00", "D" = "#D55E00")

snap_h <- readRDS("soph_out/so_snap_hist.rds"); snap_28 <- readRDS("soph_out/so_snap_2028.rds")
live_pool <- readRDS("pd_pool.rds")
hist_all <- list(); board <- list(); imp_all <- list(); rs_all <- list(); met_all <- list()
for (POS in POSITIONS) {
  CHOSEN <- readRDS(sprintf("pd_%s_models.rds", POS))$chosen
  oof <- read.csv(sprintf("soph_out/so_%s_oof.csv", POS), stringsAsFactors = FALSE) %>% mutate(athlete_id = as.character(athlete_id))
  met_all[[POS]] <- read.csv(sprintf("soph_out/so_%s_metrics.csv", POS)) %>% mutate(position = POS)
  lo <- oof %>% filter(scheme == "LOCO") %>%
    mutate(soph_score = .data[[paste0("SOPH_p1_", CHOSEN)]] + .data[[paste0("SOPH_p2_", CHOSEN)]] + .data[[paste0("SOPH_p3_", CHOSEN)]],
           full_score = .data[[paste0("FULL_p1_", CHOSEN)]] + .data[[paste0("FULL_p2_", CHOSEN)]] + .data[[paste0("FULL_p3_", CHOSEN)]])
  ref_s <- lo$soph_score[lo$drafted == 1 & lo$visible]; ref_f <- lo$full_score[lo$drafted == 1]
  lo <- lo %>% mutate(soph_pct = ifelse(visible, ecdf(ref_s)(soph_score), NA), full_pct = ecdf(ref_f)(full_score),
                      soph_grade = ifelse(visible, grade_from_pct(soph_pct), "not visible"), full_grade = grade_from_pct(full_pct),
                      position = POS)
  hist_all[[POS]] <- lo

  # final sophomore model on every 2010-2023 snapshot; score the 2028 true sophomores
  tr <- snap_h %>% filter(position == POS)
  M <- fit_all(tr, feats_for(POS), simple_vars_for(POS))
  b <- snap_28 %>% filter(position == POS)
  if (nrow(b)) {
    pb <- predict_all(M, b)
    b <- b %>% mutate(p_top = pb[[paste0("p1_", CHOSEN)]], p_top2 = pb[[paste0("p2_", CHOSEN)]], p_any = pb[[paste0("p3_", CHOSEN)]],
                      score = p_top + p_top2 + p_any, pctile = ecdf(ref_s)(score), grade = grade_from_pct(pctile)) %>%
      arrange(desc(score)) %>% mutate(pos_rank = row_number(), model = CHOSEN)
    board[[POS]] <- b
  }

  # permutation importance (ATPA 4.3): AUC drop for the any-tier rung when an input is shuffled, final sophomore model
  X0 <- tr; base_p <- predict_all(M, X0)[[paste0("p3_", CHOSEN)]]; base_auc <- aucf(tr$y3, base_p); set.seed(2026)
  imp_all[[POS]] <- bind_rows(lapply(feats_for(POS), function(v) {
    if (sd(as.numeric(tr[[v]]), na.rm = TRUE) %in% c(0, NA)) return(NULL)
    dr <- replicate(3, { d <- tr; d[[v]] <- sample(d[[v]]); base_auc - aucf(d$y3, predict_all(M, d)[[paste0("p3_", CHOSEN)]]) })
    data.frame(position = POS, variable = v, auc_drop = mean(dr))
  })) %>% arrange(desc(auc_drop))

  # redshirt sophomores (HS 2024, first cfbd season 2025+): already in the live 2027 pool; live model + live grade scale
  rs_ids <- read.csv("soph_out/so_rs_soph_ids.csv", colClasses = c(athlete_id = "character")) %>% filter(position == POS)
  S <- readRDS(sprintf("pd_%s_models.rds", POS))
  rsp <- live_pool %>% filter(position == POS, class == 2027, athlete_id %in% rs_ids$athlete_id)
  if (nrow(rsp)) {
    pr <- predict_live(S, rsp)
    live_ref <- read.csv(sprintf("pd_%s_oof.csv", POS)) %>% filter(scheme == "LOCO", drafted == 1)
    live_ref <- live_ref[[paste0("p1_", CHOSEN)]] + live_ref[[paste0("p2_", CHOSEN)]] + live_ref[[paste0("p3_", CHOSEN)]]
    rs_all[[POS]] <- rsp %>% transmute(position = POS, name, p_team, college_seasons, recruit_rating,
        p_top = pr[[paste0("p1_", CHOSEN)]], p_top2 = pmax(pr[[paste0("p2_", CHOSEN)]], p_top), p_any = pr[[paste0("p3_", CHOSEN)]]) %>%
      mutate(score = p_top + p_top2 + p_any, pctile = ecdf(live_ref)(score), grade = grade_from_pct(pctile)) %>% arrange(desc(score))
  }
}
H <- bind_rows(hist_all); B <- bind_rows(board); IMP <- bind_rows(imp_all); RS <- bind_rows(rs_all); MET <- bind_rows(met_all)
write.csv(H %>% select(position, class, name, p_team, drafted, round, pick, best, tier, visible, soph_score, soph_pct, soph_grade,
                       full_score, full_pct, full_grade), "soph_out/so_hist_grades.csv", row.names = FALSE)
write.csv(IMP %>% mutate(auc_drop = round(auc_drop, 4)), "soph_out/so_importance.csv", row.names = FALSE)
write.csv(RS %>% mutate(across(where(is.double), ~ round(.x, 3))), "soph_out/so_2028_rs_soph.csv", row.names = FALSE)
summ <- MET %>% filter(chosen, set == "common") %>% select(position, scheme, variant, target, n, hits, AUC, Brier, BSS, spearman, spearman_in_class)
write.csv(summ, "soph_out/so_summary_metrics.csv", row.names = FALSE)

# hit rates by grade, drafted players, LOCO (sophomore grade vs full-career grade)
hg <- bind_rows(
  H %>% filter(drafted == 1, visible) %>% group_by(position, grade = soph_grade) %>% summarize(n = n(), top = mean(y1), any = mean(y3), .groups = "drop") %>% mutate(stage = "Sophomore snapshot"),
  H %>% filter(drafted == 1, visible) %>% group_by(position, grade = full_grade) %>% summarize(n = n(), top = mean(y1), any = mean(y3), .groups = "drop") %>% mutate(stage = "Full career (live)"))
write.csv(hg %>% mutate(across(c(top, any), ~ round(.x, 3))), "soph_out/so_hit_by_grade.csv", row.names = FALSE)
cat("\n===== Hit rates by grade, drafted 2010-2023 visible at sophomore stage (LOCO) =====\n"); print(as.data.frame(hg), row.names = FALSE)

# grade moves: sophomore grade -> final pre-draft grade (drafted, visible)
mv <- H %>% filter(drafted == 1, visible) %>% count(position, soph_grade, full_grade) %>% group_by(position, soph_grade) %>% mutate(share = n / sum(n)) %>% ungroup()
write.csv(mv %>% mutate(share = round(share, 3)), "soph_out/so_grade_moves.csv", row.names = FALSE)
same <- H %>% filter(drafted == 1, visible) %>% group_by(position) %>%
  summarize(n = n(), same_grade = mean(soph_grade == full_grade), within_one = mean(abs(match(soph_grade, GRADES) - match(full_grade, GRADES)) <= 1),
            rank_corr = cor(soph_score, full_score, method = "spearman"), .groups = "drop")
cat("\n===== How much grades move from sophomore snapshot to final pre-draft grade =====\n"); print(as.data.frame(same), row.names = FALSE)
write.csv(same %>% mutate(across(where(is.double), ~ round(.x, 3))), "soph_out/so_grade_stability.csv", row.names = FALSE)

# 2028 watchlist
out <- B %>% transmute(position, pos_rank, name = player, team = p_team, level, hs_class = 2025, recruit_stars, recruit_rating,
                       snap_seasons = college_seasons, p_rec, p_rec_yds, p_rush_yds, p_att, p_aya, p_dominator, p_scrim_share,
                       p_top = round(p_top, 3), p_top2 = round(p_top2, 3), p_any = round(p_any, 3), score = round(score, 3),
                       pctile = round(pctile, 3), grade, model)
write.csv(out, "soph_out/so_2028_board.csv", row.names = FALSE)
cat("\n===== 2028 watchlist: top true sophomores (HS 2025) per position =====\n")
for (P in POSITIONS) { cat(P, "\n"); print(as.data.frame(out %>% filter(position == P) %>% head(TOPK[[P]]) %>%
  select(pos_rank, name, team, recruit_stars, p_top, p_any, score, grade)), row.names = FALSE) }
cat("\ngrade counts on the 2028 board:\n"); print(table(out$position, out$grade))
cat("\n===== Redshirt sophomores (live 2027 model and grade), top 8 per position =====\n")
print(as.data.frame(RS %>% group_by(position) %>% slice_head(n = 8) %>% ungroup() %>% mutate(across(where(is.double), ~ round(.x, 3)))), row.names = FALSE)

# ----------------------------------- charts -----------------------------------
theme_set(theme_minimal(base_size = 11))
VLAB <- c(FULL = "Full career (live)", LIVE2 = "Live model, 2-season inputs", SOPH = "Re-trained on 2 seasons")
pm <- summ %>% mutate(variant = factor(VLAB[variant], levels = VLAB), target = factor(target, levels = unique(target)))
g <- ggplot(pm, aes(target, BSS, fill = variant)) + geom_col(position = "dodge") + facet_grid(scheme ~ position, scales = "free_x") +
  scale_fill_manual(values = c("#0072B2", "#E69F00", "#009E73")) + geom_hline(yintercept = 0) +
  labs(x = NULL, y = "Brier skill vs base rate (higher = better)", fill = NULL,
       title = "How well do sophomore-stage grades predict NFL tiers?", subtitle = "Same players (visible after two college years), classes 2010-2023") +
  theme(legend.position = "bottom", axis.text.x = element_text(angle = 30, hjust = 1))
ggsave("soph_out/so_plot_brier_skill.png", g, width = 10, height = 6, dpi = 130)
g <- ggplot(pm %>% distinct(position, scheme, variant, spearman), aes(position, spearman, fill = variant)) + geom_col(position = "dodge") +
  facet_wrap(~ scheme) + scale_fill_manual(values = c("#0072B2", "#E69F00", "#009E73")) +
  labs(x = NULL, y = "Spearman: score vs actual tier points", fill = NULL, title = "Ranking accuracy: sophomore snapshot vs full career") +
  theme(legend.position = "bottom")
ggsave("soph_out/so_plot_spearman.png", g, width = 9, height = 4.8, dpi = 130)
g <- ggplot(hg %>% mutate(grade = factor(grade, levels = rev(GRADES))), aes(grade, any, fill = stage)) + geom_col(position = "dodge") +
  geom_text(aes(label = n), position = position_dodge(.9), vjust = -.3, size = 2.6) + facet_wrap(~ position, nrow = 1) +
  scale_y_continuous(labels = scales::percent) + scale_fill_manual(values = c("#0072B2", "#009E73")) +
  labs(x = "Grade", y = "Any-tier NFL season in years 1-3", fill = NULL, title = "Hit rate by grade: sophomore snapshot vs final pre-draft grade",
       subtitle = "Drafted players 2010-2023, out-of-class (LOCO); bar labels = players") + theme(legend.position = "bottom")
ggsave("soph_out/so_plot_hit_by_grade.png", g, width = 11, height = 4.8, dpi = 130)
g <- ggplot(mv %>% mutate(soph_grade = factor(soph_grade, levels = GRADES), full_grade = factor(full_grade, levels = GRADES)),
            aes(full_grade, soph_grade, fill = share)) + geom_tile(color = "white") + geom_text(aes(label = n), size = 3) +
  facet_wrap(~ position, nrow = 1) + scale_fill_gradient(low = "#F2F2F2", high = "#0072B2", labels = scales::percent) +
  labs(x = "Final pre-draft grade (full career)", y = "Sophomore grade", fill = "Row share", title = "Where sophomore grades end up",
       subtitle = "Drafted players 2010-2023; cell = players, shading = share of the sophomore-grade row")
ggsave("soph_out/so_plot_grade_moves.png", g, width = 12, height = 3.8, dpi = 130)
tkall <- bind_rows(lapply(POSITIONS, function(P) read.csv(sprintf("soph_out/so_%s_topk.csv", P)) %>% mutate(position = P))) %>% filter(scheme == "LOCO")
tks <- tkall %>% group_by(position) %>% summarize(K = first(K), any_hits = sum(any_hits), Full = sum(full_any) / sum(any_hits),
                                                   Sophomore = sum(soph_any) / sum(any_hits), `Live model, 2 seasons` = sum(live2_any) / sum(any_hits), .groups = "drop")
write.csv(tks %>% mutate(across(where(is.double), ~ round(.x, 3))), "soph_out/so_topk_summary.csv", row.names = FALSE)
g <- ggplot(tks %>% pivot_longer(c(Full, Sophomore, `Live model, 2 seasons`)), aes(position, value, fill = name)) + geom_col(position = "dodge") +
  scale_y_continuous(labels = scales::percent) + scale_fill_manual(values = c("#0072B2", "#E69F00", "#009E73")) +
  labs(x = NULL, y = "Share of each class's any-tier hits in its top K", fill = NULL,
       title = "Top-K boards: how many future hits they hold", subtitle = "K = QB 12, RB 20, WR 32, TE 15 per class; LOCO 2010-2023") + theme(legend.position = "bottom")
ggsave("soph_out/so_plot_topk.png", g, width = 8, height = 4.8, dpi = 130)
g <- ggplot(IMP %>% group_by(position) %>% slice_head(n = 8) %>% ungroup(), aes(reorder(paste(position, variable), auc_drop), auc_drop)) +
  geom_col(fill = "#0072B2") + coord_flip() + facet_wrap(~ position, scales = "free", nrow = 1) +
  labs(x = NULL, y = "AUC drop when shuffled", title = "What the sophomore model leans on (permutation importance, any tier)")
ggsave("soph_out/so_plot_importance.png", g, width = 13, height = 3.8, dpi = 130)
top <- B %>% group_by(position) %>% slice_head(n = 10) %>% ungroup()
g <- ggplot(top, aes(reorder(paste0(player, " (", p_team, ")"), score), score, fill = grade)) + geom_col() + coord_flip() +
  facet_wrap(~ position, scales = "free_y", nrow = 1) + scale_fill_manual(values = GR_COLS) +
  labs(x = NULL, y = "Score (expected tier points, 0-3)", fill = "Grade", title = "Early 2028 watchlist: top 10 true sophomores per position",
       subtitle = "Two college seasons only (2026 pro-rated to 12 games); a watchlist, not rankings")
ggsave("soph_out/so_plot_2028_top10.png", g, width = 14, height = 4.2, dpi = 130)
cat("\ncharts written\n")
