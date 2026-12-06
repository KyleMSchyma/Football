# =============================================================================
# Sophomore preview, step 3b (PC sensitivity check, added 2026-12-06): 2028 board WITHOUT `transferred`
#
# Why: in the 2010-2023 sophomore snapshots almost nobody had transferred by year 2 (QB 1 = Justin Fields,
# RB 1 = Chase Brown, WR 6, TE 0), and the QB/RB ones were hits. The re-trained sophomore model therefore
# reads `transferred = 1` as a near-certain hit, and in the portal era many 2028 true sophomores have
# transferred (RB 14: all 14 grade A+ in so_03). This script repeats so_03's 2028 board with `transferred`
# removed from the inputs, everything else the same: same chosen model per position, same recipe, grade
# scale rebuilt from this model's own LOCO scores on drafted 2010-2023 players visible at the sophomore stage.
# Outputs: soph_out/so_2028_board_no_transfer.csv, so_03b_metrics.csv; log printed.
# =============================================================================
source("pd_common.R"); source("so_common.R")
snap_h <- readRDS("soph_out/so_snap_hist.rds"); snap_28 <- readRDS("soph_out/so_snap_2028.rds")
old <- read.csv("soph_out/so_2028_board.csv", stringsAsFactors = FALSE)
board <- list(); met <- list()
for (POS in POSITIONS) {
  CHOSEN <- readRDS(sprintf("pd_%s_models.rds", POS))$chosen
  vars <- setdiff(feats_for(POS), "transferred"); sv <- simple_vars_for(POS)
  tr <- snap_h %>% filter(position == POS)
  sc <- function(p) p[[paste0("p1_", CHOSEN)]] + p[[paste0("p2_", CHOSEN)]] + p[[paste0("p3_", CHOSEN)]]
  lo <- bind_rows(lapply(TRAIN_CLASSES, function(Y) {
    te <- filter(tr, class == Y); if (!nrow(te)) return(NULL)
    M <- fit_all(filter(tr, class != Y), vars, sv); p <- predict_all(M, te)
    te %>% select(athlete_id, class, drafted, y1, y2, y3) %>% mutate(score = sc(p), p3 = p[[paste0("p3_", CHOSEN)]])
  }))
  met[[POS]] <- data.frame(position = POS, model = CHOSEN, n = nrow(lo), AUC_any = aucf(lo$y3, lo$p3),
                           BSS_any = 1 - brier(lo$p3, lo$y3) / brier(rep(mean(lo$y3), nrow(lo)), lo$y3),
                           spearman = cor(lo$score, lo$y1 + lo$y2 + lo$y3, method = "spearman"))
  ref <- lo$score[lo$drafted == 1]
  M <- fit_all(tr, vars, sv); b <- snap_28 %>% filter(position == POS)
  p <- predict_all(M, b)
  board[[POS]] <- b %>% transmute(position = POS, name = player, team = p_team, recruit_stars, transferred,
      p_top = round(p[[paste0("p1_", CHOSEN)]], 3), p_any = round(p[[paste0("p3_", CHOSEN)]], 3), score = round(sc(p), 3),
      pctile = round(ecdf(ref)(sc(p)), 3), grade = grade_from_pct(ecdf(ref)(sc(p))), model = CHOSEN) %>%
    arrange(desc(score)) %>% mutate(pos_rank = row_number()) %>%
    left_join(old %>% filter(position == POS) %>% select(name, team, rank_with_transfer = pos_rank, grade_with_transfer = grade),
              by = c("name", "team"))
}
B <- bind_rows(board); write.csv(B, "soph_out/so_2028_board_no_transfer.csv", row.names = FALSE)
MET <- bind_rows(met) %>% mutate(across(where(is.double), ~ round(.x, 4))); write.csv(MET, "soph_out/so_03b_metrics.csv", row.names = FALSE)
cat("\n===== LOCO check, sophomore model without `transferred` (any-tier rung) =====\n"); print(MET, row.names = FALSE)
cat("\ngrade counts, 2028 board without `transferred`:\n"); print(table(B$position, B$grade))
cat("\n===== 2028 watchlist without `transferred`: top K per position =====\n")
for (P in POSITIONS) { cat(P, "\n"); print(as.data.frame(B %>% filter(position == P) %>% head(TOPK[[P]]) %>%
  select(pos_rank, name, team, recruit_stars, transferred, p_top, p_any, score, grade, rank_with_transfer, grade_with_transfer)), row.names = FALSE) }
