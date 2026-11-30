# =============================================================================
# New inputs for the pre-draft prospect models (Kyle 2026-11-30, research only)
#   "Test new inputs, starting with WR, the weakest position."
#   usage: Rscript ni_01_test.R WR   (run from this folder; one position per run)
#
# The 11-30 predictor-selection study (Predictor_Selection/, PR #68) found that no input-selection method, curve or tree
# model beats the live models: the limit is information, not tuning. This script adds NEW information and asks whether
# it improves the held-out scores. Everything is college-only (no combine, no draft slot), as the live pre-draft models.
#
# New candidate inputs (all from CollegeFootballData.com via cfbfastR, already cached; no scraping of banned sources):
#   Per-season trajectory (box scores, every class). "m" = the position's main production share:
#     WR/TE receiving-yards share of team, RB scrimmage-yards share, QB adjusted yards per attempt.
#     ni_slope        straight-line trend of m across his college seasons (2+ qualifying seasons)
#     ni_jump         m in his primary season minus the season before (did he just break out, or plateau?)
#     ni_young        best m in his first two seasons out of high school (young production)
#     ni_peak_before  best m before his primary season (was there an earlier peak?)
#   Target share / efficiency (cfbd player usage + PPA, 2013+ seasons, so classes 2014+; earlier = missing + flag):
#     ni_u            WR/TE target share = share of team pass plays he was involved in (cfbd usg_pass); RB/QB overall usage
#     ni_u_best       best season of ni_u;  ni_u_trend  primary-season ni_u minus the season before
#     ni_e1           WR/TE yards per target (yards / (target share x team pass attempts), 20+ est. targets);
#                     RB PPA per rush; QB PPA per pass
#     ni_e2           WR/TE catch rate (same estimate); RB receiving involvement (usg_pass); QB PPA per rush
#     ni_e3           WR/TE PPA per pass play (predicted points added per target, 20+ plays); RB/QB unused
#     Yards per route run needs routes, which no permitted public source has (PFF is proprietary); yards per team pass
#     attempt (p_ypta) is the standard stand-in and is already a live WR/TE input.
#   Early declare: `early` (3 or fewer years out of high school) and yrs_since_hs are ALREADY live inputs. New:
#     ni_early_x      early x main production share (young AND productive)
# Models (each fit for the 3 nested targets, forced nested as live):
#   glm5            live WR benchmark (5 hand-picked inputs);  enet  live elastic net on all live inputs
#   glm5_<x>        glm5 plus one new input (and its missing flag)
#   enet_traj / enet_usage / enet_early / enet_all   live elastic net plus that block of new inputs
# Validation (same as pd_02 / ps_01): strict rolling origin (test class Y = 2016-2023, train <= Y - 3), leave-one-class-out
#   2010-2023, and LOCO14 (train and test only on classes 2014-2023, where target share exists for everyone eligible).
#   Nothing is selected on test data: the blocks are fixed in advance, glmnet's penalty is tuned inside the training fold.
# Outputs: ni_<POS>_oof.csv, ni_<POS>_features.csv, ni_<POS>_coverage.csv
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); POS <- if (length(args)) toupper(args[1]) else "WR"
HERE <- getwd()
PD <- c("../PreDraft_Model", "../Football2_PreDraft"); PD <- PD[dir.exists(PD)][1]
setwd(PD); source("pd_common.R"); suppressMessages(library(glmnet)); select <- dplyr::select

# per-season college table, rebuilt exactly as pd_01 PART 1 (cached stats + FCS translation); writes nothing
ex <- parse("pd_01_pool_build.R")
for (e in ex) {
  txt <- paste(deparse(e), collapse = " ")
  if (grepl("saveRDS(TRANS", txt, fixed = TRUE)) next
  eval(e, envir = globalenv())
  if (grepl("FCS player-seasons translated", txt, fixed = TRUE)) break
}
cat("seasons rebuilt:", nrow(seasons), "\n")
pool <- readRDS("pd_pool.rds") %>% filter(position == POS)
col <- function(d, v) if (v %in% names(d)) as.numeric(d[[v]]) else NA_real_
ur <- readRDS(file.path(SHARED, "cfbd_usage_raw.rds")); pr <- readRDS(file.path(SHARED, "cfbd_ppa_raw.rds"))
usg <- data.frame(athlete_id = as.character(ur$athlete_id), college_year = as.integer(ur$season),
                  usg_overall = col(ur, "usg_overall"), usg_pass = col(ur, "usg_pass"), usg_rush = col(ur, "usg_rush")) %>%
  distinct(athlete_id, college_year, .keep_all = TRUE)
ppa <- data.frame(athlete_id = as.character(pr$athlete_id), college_year = as.integer(pr$season),
                  ppa_pass = col(pr, "avg_PPA_pass"), tot_ppa_pass = col(pr, "total_PPA_pass"),
                  ppa_rush = col(pr, "avg_PPA_rush"), tot_ppa_rush = col(pr, "total_PPA_rush")) %>%
  distinct(athlete_id, college_year, .keep_all = TRUE)
cat("usage seasons:", paste(range(usg$college_year), collapse = "-"), " PPA seasons:", paste(range(ppa$college_year), collapse = "-"), "\n")
setwd(HERE)

# --- new features ---------------------------------------------------------------------
plays <- function(tot, avg) ifelse(!is.na(avg) & abs(avg) > 1e-6, tot / avg, NA)
s <- seasons %>% inner_join(pool %>% select(athlete_id, class, hs_est, p_year), by = "athlete_id") %>%
  filter(college_year < class) %>% left_join(usg, by = c("athlete_id", "college_year")) %>%
  left_join(ppa, by = c("athlete_id", "college_year")) %>%
  mutate(season_no = college_year - hs_est,
         yds_share = ifelse(t_rec_yds >= 600, pmax(receiving_yds, 0) / t_rec_yds, NA),
         scrim_share = ifelse(t_rush_yds + t_rec_yds >= 1500, (rushing_yds + receiving_yds) / (t_rush_yds + t_rec_yds), NA),
         aya = ifelse(passing_att >= 50, (passing_yds + 20 * passing_td - 45 * passing_int) / passing_att, NA),
         m = if (POS %in% c("WR", "TE")) yds_share else if (POS == "RB") scrim_share else aya,
         tgt = ifelse(!is.na(usg_pass) & t_att >= 150, usg_pass * t_att, NA),
         n_pass = plays(tot_ppa_pass, ppa_pass), n_rush = plays(tot_ppa_rush, ppa_rush),
         ppa_p = ifelse(!is.na(n_pass) & n_pass >= 20, ppa_pass, NA), ppa_r = ifelse(!is.na(n_rush) & n_rush >= 20, ppa_rush, NA),
         u  = if (POS %in% c("WR", "TE")) usg_pass else usg_overall,
         e1 = if (POS %in% c("WR", "TE")) ifelse(!is.na(tgt) & tgt >= 20, receiving_yds / tgt, NA) else if (POS == "RB") ppa_r else ppa_p,
         e2 = if (POS %in% c("WR", "TE")) ifelse(!is.na(tgt) & tgt >= 20, pmin(1, receiving_rec / tgt), NA) else if (POS == "RB") usg_pass else ppa_r,
         e3 = if (POS %in% c("WR", "TE")) ppa_p else NA_real_)
prev_diff <- function(x, yr, upto) { ok <- which(!is.na(x) & yr <= upto); if (length(ok) >= 2) x[ok[length(ok)]] - x[ok[length(ok) - 1]] else NA_real_ }
at_p <- function(x, yr, p) { v <- x[yr == p]; if (length(v)) v[1] else NA_real_ }
mx <- function(x) if (any(!is.na(x))) max(x, na.rm = TRUE) else NA_real_
nf <- s %>% group_by(athlete_id, class) %>% arrange(college_year, .by_group = TRUE) %>%
  summarize(
    ni_slope = { ok <- !is.na(m); if (sum(ok) >= 2) unname(coef(lm(m[ok] ~ college_year[ok]))[2]) else NA_real_ },
    ni_jump = prev_diff(m, college_year, first(p_year)),
    ni_young = mx(m[season_no <= 2]),
    ni_peak_before = mx(m[college_year < first(p_year)]),
    ni_u = at_p(u, college_year, first(p_year)), ni_u_best = mx(u),
    ni_u_trend = prev_diff(u, college_year, first(p_year)),
    ni_e1 = at_p(e1, college_year, first(p_year)), ni_e2 = at_p(e2, college_year, first(p_year)),
    ni_e3 = at_p(e3, college_year, first(p_year)), .groups = "drop")
main_share <- switch(POS, QB = "p_aya", RB = "p_scrim_share", "p_dominator")
pool <- pool %>% left_join(nf, by = c("athlete_id", "class")) %>%
  mutate(ni_early_x = early * coalesce(.data[[main_share]], 0))
TRAJ  <- c("ni_slope", "ni_jump", "ni_young", "ni_peak_before")
USAGE <- c("ni_u", "ni_u_best", "ni_u_trend", "ni_e1", "ni_e2", if (POS %in% c("WR", "TE")) "ni_e3")
EARLY <- "ni_early_x"
NEW   <- c(TRAJ, USAGE, EARLY)

train <- pool %>% filter(outcome_known, class %in% TRAIN_CLASSES) %>%
  mutate(y1 = as.integer(tier == 1), y2 = as.integer(tier <= 2), y3 = as.integer(tier <= 3))
cov <- train %>% group_by(class) %>% summarize(n = n(), across(all_of(NEW), ~ round(mean(!is.na(.x)), 3)), .groups = "drop")
cat("\n===== Coverage (share of pool players with a value), by class =====\n"); print(as.data.frame(cov), row.names = FALSE)
write.csv(cov, sprintf("ni_%s_coverage.csv", POS), row.names = FALSE)
write.csv(train %>% select(athlete_id, name, class, p_team, drafted, pick, tier, y1, y2, y3, early, yrs_since_hs,
                           all_of(main_share), all_of(NEW)), sprintf("ni_%s_features.csv", POS), row.names = FALSE)
cat("\nSpearman of each new input with any-tier hit (non-missing, 2010-2023):\n")
print(round(sapply(NEW, function(v) suppressWarnings(cor(train[[v]], train$y3, method = "spearman", use = "pairwise.complete.obs"))), 3))

# --- models ---------------------------------------------------------------------------
vars <- feats_for(POS)
simple_vars <- switch(POS,
  QB = c("p_aya", "p_att", "yrs_since_hs", "recruit_rating", "power5"),
  RB = c("p_scrim_share", "p_rush_yds", "yrs_since_hs", "recruit_rating", "power5"),
  c("p_dominator", "p_rec_yds", "yrs_since_hs", "recruit_rating", "power5"))
YS <- c("y1", "y2", "y3")
ENETS <- list(enet = character(0), enet_traj = TRAJ, enet_usage = USAGE, enet_early = EARLY, enet_all = NEW)
METHODS <- c("glm5", paste0("glm5_", NEW), names(ENETS))
cat(POS, "pool", nrow(train), "hits", sapply(YS, function(y) sum(train[[y]])), "\n")

with_flag <- function(cols, Xn) c(cols, intersect(paste0("na_", cols), Xn))
glm_p <- function(Xtr, y, Xte, keep) {
  f <- suppressWarnings(glm(.y ~ ., binomial, data.frame(Xtr[, keep, drop = FALSE], .y = y)))
  suppressWarnings(as.numeric(predict(f, data.frame(Xte[, keep, drop = FALSE]), type = "response")))
}
enet_p <- function(Xtr, y, Xte, keep, folds) {
  set.seed(2026)
  cv <- tryCatch(suppressWarnings(cv.glmnet(Xtr[, keep, drop = FALSE], y, family = "binomial", alpha = 0.5, foldid = folds)),
                 error = function(e) NULL)
  if (is.null(cv)) rep(mean(y), nrow(Xte)) else as.numeric(predict(cv, Xte[, keep, drop = FALSE], s = "lambda.min", type = "response"))
}
fit_predict <- function(tr, te) {
  p <- fit_prep(tr, c(vars, NEW)); Xtr <- apply_prep(p, tr); Xte <- apply_prep(p, te); cn <- colnames(Xtr)
  live_cols <- with_flag(vars, cn); folds <- as.integer(factor(tr$class)); P <- list()
  for (yv in YS) {
    y <- tr[[yv]]; o <- list(null = rep(mean(y), nrow(te)))
    o$glm5 <- glm_p(Xtr, y, Xte, simple_vars)
    for (x in NEW) o[[paste0("glm5_", x)]] <- glm_p(Xtr, y, Xte, c(simple_vars, with_flag(x, cn)))
    for (m in names(ENETS)) o[[m]] <- enet_p(Xtr, y, Xte, unique(c(live_cols, with_flag(ENETS[[m]], cn))), folds)
    P[[yv]] <- o
  }
  out <- te %>% select(athlete_id, name, class, drafted, pick, tier, y1, y2, y3)
  for (m in c("null", METHODS)) {
    p1 <- P$y1[[m]]; p2 <- pmax(P$y2[[m]], p1); p3 <- pmax(P$y3[[m]], p2)
    out[[paste0("p1_", m)]] <- p1; out[[paste0("p2_", m)]] <- p2; out[[paste0("p3_", m)]] <- p3
  }
  out
}
res <- list()
for (scheme in c("Rolling", "LOCO", "LOCO14")) {
  tests <- switch(scheme, Rolling = ROLL_TESTS, LOCO = TRAIN_CLASSES, LOCO14 = 2014:2023)
  for (Y in tests) {
    tr <- switch(scheme, Rolling = filter(train, class <= Y - 3), LOCO = filter(train, class != Y),
                 LOCO14 = filter(train, class != Y, class >= 2014))
    te <- filter(train, class == Y); t0 <- Sys.time()
    res[[length(res) + 1]] <- mutate(fit_predict(tr, te), scheme = scheme)
    cat(POS, scheme, Y, "train", nrow(tr), "test", nrow(te), round(as.numeric(Sys.time() - t0, units = "secs")), "s\n")
  }
}
write.csv(bind_rows(res), sprintf("ni_%s_oof.csv", POS), row.names = FALSE)
cat("done", POS, "\n")
