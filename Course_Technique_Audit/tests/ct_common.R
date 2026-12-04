# Shared data loaders for the course-technique tests (research only; reads the repo's model tables, changes nothing).
#   pre  = pre-draft pool (PreDraft_Model/pd_pool.rds), live inputs feats_for(pos), in-fold median + missing flags
#   post = post-draft tables (QB/RB/TE *_common.R load_table, WR wr_model_table.rds), live post inputs and in-fold prep
suppressMessages({ library(dplyr); library(glmnet); library(pROC) })
select <- dplyr::select
`%||%` <- function(a, b) if (is.null(a)) b else a
POSITIONS <- c("QB", "RB", "WR", "TE")
brier <- function(p, y) mean((p - y)^2)
aucf <- function(y, p) if (length(unique(y)) < 2 || sd(p) == 0) NA else as.numeric(auc(roc(y, p, quiet = TRUE, direction = "<")))

load_pre <- function(root) {
  old <- setwd(file.path(root, "PreDraft_Model")); on.exit(setwd(old))
  source("pd_common.R", local = TRUE)
  pool <- readRDS("pd_pool.rds")
  out <- list()
  for (P in POSITIONS) {
    vars <- feats_for(P)
    tr <- pool %>% filter(position == P, outcome_known, class %in% 2010:2023) %>% mutate(id = paste(athlete_id, class))
    fp <- fit_prep; ap <- apply_prep
    out[[P]] <- list(train = tr %>% transmute(id, name, class, tier),
                     raw = tr, prep = local({ v <- vars; function(a, b) { p <- fp(a, v); list(Xtr = ap(p, a), Xte = ap(p, b)) } }),
                     unpen = character(0))
  }
  out
}

load_post <- function(root) {
  out <- list()
  for (P in POSITIONS) {
    old <- setwd(file.path(root, paste0(P, "_Model")))
    if (P == "WR") {
      tbl <- readRDS("wr_model_table.rds") %>% mutate(final_power5 = as.integer(final_power5), combine_invited = as.integer(combine_invited)) %>%
        left_join(read.csv("phase5_finish_targets.csv") %>% select(draft_season, pick, finish_y1, finish_y2, finish_y3, finish_sum_3yr), by = c("draft_season", "pick")) %>%
        mutate(best_finish = pmin(finish_y1, finish_y2, finish_y3, na.rm = TRUE),
               tier = case_when(best_finish <= 12 ~ 1L, best_finish <= 24 ~ 2L, best_finish <= 36 ~ 3L, TRUE ~ 4L))
      drills <- c("forty", "vertical", "broad_jump", "speed_score")
      pre_num <- c("age_at_draft", "final_dominator", "best_dominator", "final_yptpa", "breakout_age_filled", "career_rec_yds", "college_seasons", "height_in", "weight_lb", "recruit_rating")
      pre_flag <- c("broke_out", "transferred", "early_declare", "final_power5", "college_matched", "combine_invited", "miss_forty", "miss_vertical", "miss_broad_jump")
      num <- c(pre_num, "log_pick", "vacated_target_share", "team_targets_prev")
      prep <- local({ num <- num; drills <- drills; pre_flag <- pre_flag; function(tr, te) {
        med <- sapply(c(num, drills), function(v) median(tr[[v]], na.rm = TRUE)); flag <- num[sapply(num, function(v) any(is.na(tr[[v]])))]
        dm <- as.matrix(tr[, drills]); for (v in drills) dm[is.na(dm[, v]), v] <- med[v]; pca <- prcomp(dm, center = TRUE, scale. = TRUE)
        ap <- function(d) { o <- data.frame(row.names = seq_len(nrow(d)))
          for (v in num) { x <- d[[v]]; if (v %in% flag) o[[paste0("na_", v)]] <- as.integer(is.na(x)); x[is.na(x)] <- med[v]; o[[v]] <- x }
          dm <- as.matrix(d[, drills]); for (v in drills) dm[is.na(dm[, v]), v] <- med[v]; pcs <- predict(pca, dm)[, 1:2, drop = FALSE]
          o$athletic_pc1 <- pcs[, 1]; o$athletic_pc2 <- pcs[, 2]
          for (v in pre_flag) o[[v]] <- as.integer(coalesce(as.numeric(d[[v]]), 0)); as.matrix(o) }
        list(Xtr = ap(tr), Xte = ap(te)) } })
      tr <- tbl %>% filter(!is.na(finish_sum_3yr), draft_season <= 2023)
    } else {
      e <- new.env(); sys.source(paste0(tolower(P), "_common.R"), envir = e)
      tr <- e$load_table() %>% filter(!is.na(finish_sum_3yr), draft_season <= 2023)
      num <- c(e$pre_num, e$post_num)
      prep <- local({ ee <- e; nn <- num; function(a, b) { p <- ee$fit_prep(a, nn); list(Xtr = ee$apply_prep(p, a), Xte = ee$apply_prep(p, b)) } })
    }
    setwd(old)
    tr <- as.data.frame(tr) %>% mutate(class = draft_season, id = paste(P, draft_season, pick))
    out[[P]] <- list(train = tr %>% transmute(id, name = coalesce(as.character(tr[["name"]] %||% NA), id), class, tier, pick), raw = tr, prep = prep, unpen = "log_pick")
  }
  out
}
