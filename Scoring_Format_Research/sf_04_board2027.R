# =============================================================================
# Step 4: what would the 2027 pre-draft board look like if the model were trained on another scoring setup's tiers?
# Same recipe as sf_02 (per-rung elastic net), trained on all 2010-2023 classes once per setup, scored on the 2027 pool.
# Compares the ladder score ranks and five-grade letters within position. Writes out/sf_board2027.csv and
# out/sf_board2027_summary.csv.   Run: Rscript sf_04_board2027.R
# =============================================================================
SF_DIR <- getwd(); source("sf_common.R"); source("../Course_Technique_Audit/tests/ct_common.R"); ROOT <- normalizePath("..")
suppressMessages(library(parallel))
oc <- read.csv("out/sf_outcomes_pre.csv", stringsAsFactors = FALSE); oc$id <- paste(oc$athlete_id, oc$class)
old <- setwd(file.path(ROOT, "PreDraft_Model")); source("pd_common.R", local = TRUE); pool <- readRDS("pd_pool.rds"); setwd(old)
grade <- function(score) { pct <- (rank(score) - 0.5) / length(score) * 100; as.character(cut(pct, c(-Inf, 25, 65, 85, 95, Inf), labels = c("D", "C", "B", "A", "A+"), right = FALSE)) }
run <- function(P) {
  set.seed(2026); vars <- feats_for(P)
  tr <- pool %>% filter(position == P, outcome_known, class %in% 2010:2023) %>% mutate(id = paste(athlete_id, class)) %>%
    left_join(oc %>% filter(pos == P) %>% select(id, starts_with("tier_")), by = "id")
  te <- pool %>% filter(position == P, class == 2027)
  p <- fit_prep(tr, vars); Xtr <- apply_prep(p, tr); Xte <- apply_prep(p, te); keep <- apply(Xtr, 2, sd) > 0; Xtr <- Xtr[, keep]; Xte <- Xte[, keep]
  out <- te %>% transmute(pos = P, name, college = p_team)
  for (S in names(SETUPS)) {
    ty <- tr[[paste0("tier_", S)]]
    pr <- sapply(1:3, function(k) { y <- as.integer(ty <= k); f <- cv.glmnet(Xtr, y, family = "binomial", alpha = 0.5, foldid = as.integer(factor(tr$class)))
      as.numeric(predict(f, Xte, s = "lambda.min", type = "response")) })
    pr[, 2] <- pmax(pr[, 2], pr[, 1]); pr[, 3] <- pmax(pr[, 3], pr[, 2])
    out[[paste0("score_", S)]] <- rowSums(pr); out[[paste0("rank_", S)]] <- rank(-out[[paste0("score_", S)]], ties.method = "first")
    out[[paste0("grade_", S)]] <- grade(out[[paste0("score_", S)]])
  }
  out %>% arrange(rank_PPR4)
}
B <- bind_rows(mclapply(POSITIONS, run, mc.cores = 4)); write.csv(B %>% mutate(across(starts_with("score_"), ~ round(.x, 4))), "out/sf_board2027.csv", row.names = FALSE)
sm <- list()
for (P in POSITIONS) for (S in setdiff(names(SETUPS), "PPR4")) {
  d <- B %>% filter(pos == P); top <- d$rank_PPR4 <= 24
  sm[[length(sm) + 1]] <- data.frame(pos = P, setup = S, n = nrow(d), rho_all = cor(d$score_PPR4, d[[paste0("score_", S)]], method = "spearman"),
    rho_top24 = cor(d$rank_PPR4[top], d[[paste0("rank_", S)]][top], method = "spearman"),
    grade_changes = sum(d$grade_PPR4 != d[[paste0("grade_", S)]]), top24_grade_changes = sum(d$grade_PPR4[top] != d[[paste0("grade_", S)]][top]),
    top24_max_rank_move = max(abs(d$rank_PPR4[top] - d[[paste0("rank_", S)]][top])), top24_same_set = sum(d[[paste0("rank_", S)]][top] <= 24),
    top12_same_set = sum(d[[paste0("rank_", S)]][d$rank_PPR4 <= 12] <= 12))
}
SM <- bind_rows(sm) %>% mutate(across(where(is.double), ~ round(.x, 3))); write.csv(SM, "out/sf_board2027_summary.csv", row.names = FALSE)
options(width = 200); print(SM, row.names = FALSE)
