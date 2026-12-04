# =============================================================================
# Pre-draft accuracy: how big is the gap to draft capital, what is in it, and can a public input close it?
#   (Kyle 2026-12-03, research only: "We need to increase our predictive accuracy of our predraft model. There is
#    obviously something missing if the only thing driving the post-draft model is draft capital.")
#   usage: Rscript pa_01_ceiling.R WR   (run from this folder; one position per run)
#
# Part A  Decompose draft capital (drafted players, classes 2010-2023)
#   log(pick) is split, out of fold, into
#     college part   = what the pre-draft college inputs predict about log(pick) (elastic net, leave one class out)
#     combine part   = what the combine (invite, height, weight, forty, vertical, broad, speed score) and true age at the
#                      draft add to that prediction
#     private part   = the rest (medicals, interviews, film, team needs, noise)
#   Then logistic hit models among drafted players ask how much each part predicts NFL tier hits.
# Part B  Pool-level variants of the live pre-draft models (all eligible players, as live):
#     live inputs; + combine invite flag; + combine invite + measurements. Combine data are public by early March, so
#     this would be a "post-combine pre-draft" stage (A14 alternative). Ceiling rows: draft capital only (log pick,
#     undrafted = 300) and draft capital + live inputs.
# Validation as pd_02: strict rolling origin (test class Y = 2016-2023, train <= Y - 3) and leave-one-class-out
#   2010-2023. Brier skill vs base rate, AUC. Inputs fixed in advance; glmnet penalty tuned inside the training fold.
# Data: pd_pool.rds (live pool), nflverse combine (CC BY 4.0, every invitee incl. undrafted; saved here as
#   nflverse_combine_skill.csv), age at draft from the position model tables (nflverse birth dates, drafted only).
# Outputs: pa_<POS>_drafted_oof.csv, pa_<POS>_pool_oof.csv, pa_<POS>_pick_r2.csv, pa_<POS>_combine_match.csv
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); POS <- if (length(args)) toupper(args[1]) else "WR"
HERE <- getwd()
PD <- c("../PreDraft_Model", "../Football2_PreDraft"); PD <- PD[dir.exists(PD)][1]
setwd(PD); source("pd_common.R"); suppressMessages({ library(glmnet); library(ranger) }); select <- dplyr::select
pool <- readRDS("pd_pool.rds") %>% filter(position == POS)
mt_file <- file.path(POS_DIR[[POS]], sprintf("%s_model_table.rds", tolower(POS)))
mt <- readRDS(mt_file)
setwd(HERE)
cat("position:", POS, "\n")

# --- combine: match every invitee (drafted or not) to the pool by name + class (+ school when ambiguous) ----------
ht_in <- function(x) { s <- strsplit(as.character(x), "-"); sapply(s, function(v) if (length(v) == 2) as.numeric(v[1]) * 12 + as.numeric(v[2]) else NA) }
cmb <- read.csv("nflverse_combine_skill.csv", stringsAsFactors = FALSE) %>%
  transmute(class = season, nk = norm_name(player_name), sk = norm_school(school), cpos = pos,
            cmb_ht = ht_in(ht), cmb_wt = as.numeric(wt), cmb_forty = as.numeric(forty), cmb_vert = as.numeric(vertical),
            cmb_broad = as.numeric(broad_jump), cmb_draft_ovr = draft_ovr)
pool <- pool %>% mutate(nk1 = norm_name(coalesce(name, player)), nk2 = norm_name(player), sk = norm_school(p_team),
                        sk2 = norm_school(coalesce(nfl_college, "")))
m1 <- pool %>% select(athlete_id, class, nk = nk1, sk, sk2) %>% inner_join(cmb, by = c("class", "nk"), relationship = "many-to-many")
m2 <- pool %>% select(athlete_id, class, nk = nk2, sk, sk2) %>% inner_join(cmb, by = c("class", "nk"), relationship = "many-to-many")
mm <- bind_rows(m1, m2) %>% distinct(athlete_id, class, cpos, cmb_ht, cmb_wt, .keep_all = TRUE) %>%
  mutate(school_ok = (sk.y == sk.x) | (sk.y != "" & str_detect(sk2, fixed(sk.y))), pos_ok = cpos == POS | (POS == "RB" & cpos == "FB")) %>%
  group_by(athlete_id, class) %>% arrange(desc(school_ok), desc(pos_ok), .by_group = TRUE) %>% slice(1) %>% ungroup() %>%
  # a name+class match at another school and position is too risky: keep only school or position agreement
  filter(school_ok | pos_ok)
# one combine row should not serve two pool players
mm <- mm %>% group_by(class, nk, cmb_ht, cmb_wt) %>% arrange(desc(school_ok), .by_group = TRUE) %>% slice(1) %>% ungroup()
pool <- pool %>% left_join(mm %>% select(athlete_id, class, cmb_ht, cmb_wt, cmb_forty, cmb_vert, cmb_broad), by = c("athlete_id", "class")) %>%
  mutate(cmb_inv = as.integer(!is.na(cmb_ht) | !is.na(cmb_wt)),
         cmb_speed = ifelse(!is.na(cmb_forty) & !is.na(cmb_wt), cmb_wt * 200 / cmb_forty^4, NA_real_))
# true age at the draft (drafted only; nflverse birth dates via the position model tables)
age <- mt %>% filter(!is.na(athlete_id)) %>% transmute(athlete_id = as.character(athlete_id), class = as.integer(draft_season),
                                                      age_draft = as.numeric(age_at_draft), mt_forty = as.numeric(forty)) %>%
  distinct(athlete_id, class, .keep_all = TRUE)
pool <- pool %>% left_join(age, by = c("athlete_id", "class"))
cov <- pool %>% filter(class <= 2026) %>% group_by(drafted) %>%
  summarize(n = n(), invited = sum(cmb_inv), forty = sum(!is.na(cmb_forty)), age_known = sum(!is.na(age_draft)),
            forty_agree_with_model_table = sum(!is.na(cmb_forty) & !is.na(mt_forty) & abs(cmb_forty - mt_forty) < .02),
            forty_in_model_table = sum(!is.na(mt_forty)), .groups = "drop") %>% mutate(position = POS)
cat("\n== combine match coverage (pool, classes 2010-2026) ==\n"); print(as.data.frame(cov))
write.csv(cov, sprintf("pa_%s_combine_match.csv", POS), row.names = FALSE)

train <- pool %>% filter(outcome_known, class %in% TRAIN_CLASSES) %>%
  mutate(y1 = as.integer(tier == 1), y2 = as.integer(tier <= 2), y3 = as.integer(tier <= 3))
vars <- feats_for(POS)
simple_vars <- switch(POS, QB = c("p_aya", "p_att", "yrs_since_hs", "recruit_rating", "power5"),
                      RB = c("p_scrim_share", "p_rush_yds", "yrs_since_hs", "recruit_rating", "power5"),
                      c("p_dominator", "p_rec_yds", "yrs_since_hs", "recruit_rating", "power5"))
COMB <- c("cmb_inv", "cmb_ht", "cmb_wt", "cmb_forty", "cmb_vert", "cmb_broad", if (POS != "QB") "cmb_speed")
COMB_GLM <- c("cmb_inv", "cmb_wt", "cmb_forty")
YS <- c("y1", "y2", "y3")
LIVE <- c(QB = "enet", RB = "enet", WR = "glm", TE = "enet")[[POS]]   # TE live = ensemble; enet used here (no xgboost in cloud R)
cat("training pool:", nrow(train), " drafted:", sum(train$drafted), " hits:", paste(sapply(YS, function(y) sum(train[[y]])), collapse = " / "), "\n")

# ---------------------------------------------------------------------------------------------------------------
# Part A: drafted players only
# ---------------------------------------------------------------------------------------------------------------
dr <- train %>% filter(drafted == 1, !is.na(pick)) %>% mutate(lp = log(pick))
cat("\n== Part A: drafted players", nrow(dr), " any-tier hits", sum(dr$y3), "==\n")
enet_g <- function(X, y, cls) cv.glmnet(X, y, family = "gaussian", alpha = 0.5, foldid = as.integer(factor(cls)))
pick_blocks <- list(college = vars, college_combine = c(vars, COMB), college_combine_age = c(vars, COMB, "age_draft"))
r2 <- list()
for (b in names(pick_blocks)) {
  pr <- rep(NA_real_, nrow(dr))
  for (Y in TRAIN_CLASSES) {
    tr <- dr$class != Y; te <- dr$class == Y
    p <- fit_prep(dr[tr, ], pick_blocks[[b]])
    f <- enet_g(apply_prep(p, dr[tr, ]), dr$lp[tr], dr$class[tr])
    pr[te] <- as.numeric(predict(f, apply_prep(p, dr[te, ]), s = "lambda.min"))
  }
  dr[[paste0("lp_", b)]] <- pr
  r2[[b]] <- data.frame(position = POS, block = b, n = nrow(dr), oof_r2 = 1 - sum((dr$lp - pr)^2) / sum((dr$lp - mean(dr$lp))^2),
                        spearman_pick = cor(pr, dr$lp, method = "spearman"))
}
r2 <- bind_rows(r2); print(r2, row.names = FALSE); write.csv(r2, sprintf("pa_%s_pick_r2.csv", POS), row.names = FALSE)
dr <- dr %>% mutate(part_college = lp_college, part_combine = lp_college_combine_age - lp_college,
                    part_private = lp - lp_college_combine_age, resid_college = lp - lp_college)
cat("variance of log(pick):", round(var(dr$lp), 3), " college part:", round(var(dr$part_college), 3),
    " combine+age part:", round(var(dr$part_combine), 3), " private part:", round(var(dr$part_private), 3), "\n")

# hit models among drafted players (logistic, nested targets forced as live)
HSETS <- list(college_part = "part_college", college_plus_combine = c("part_college", "part_combine"),
              all_three_parts = c("part_college", "part_combine", "part_private"), draft_capital = "lp",
              college_part_plus_private_only = c("part_college", "resid_college"))
fit_hits <- function(tr, te, xs) {
  out <- list()
  for (k in 1:3) {
    y <- tr[[YS[k]]]
    if (sum(y) < 3) { out[[k]] <- rep(mean(y), nrow(te)); next }
    g <- suppressWarnings(glm(y ~ ., family = binomial, data = data.frame(tr[, xs, drop = FALSE], y = y)))
    out[[k]] <- as.numeric(predict(g, te[, xs, drop = FALSE], type = "response"))
  }
  out[[2]] <- pmax(out[[2]], out[[1]]); out[[3]] <- pmax(out[[3]], out[[2]]); out
}
dro <- list()
for (s in c("Rolling", "LOCO")) {
  tests <- if (s == "LOCO") TRAIN_CLASSES else ROLL_TESTS
  for (Y in tests) {
    tr <- if (s == "LOCO") dr[dr$class != Y, ] else dr[dr$class <= Y - 3, ]
    te <- dr[dr$class == Y, ]
    o <- te %>% select(athlete_id, name, class, pick, tier, y1, y2, y3, lp, part_college, part_combine, part_private, resid_college,
                       age_draft, cmb_inv, cmb_ht, cmb_wt, cmb_forty, cmb_speed, yrs_since_hs, recruit_rating) %>% mutate(scheme = s)
    for (k in 1:3) o[[paste0("p", k, "_null")]] <- mean(tr[[YS[k]]])
    for (h in names(HSETS)) { pp <- fit_hits(tr, te, HSETS[[h]]); for (k in 1:3) o[[paste0("p", k, "_", h)]] <- pp[[k]] }
    dro[[length(dro) + 1]] <- o
  }
}
dro <- bind_rows(dro); write.csv(dro, sprintf("pa_%s_drafted_oof.csv", POS), row.names = FALSE)
show_scores <- function(d, models, label) {
  res <- list()
  for (s in unique(d$scheme)) for (m in models) for (k in 1:3) {
    x <- d[d$scheme == s, ]; y <- x[[YS[k]]]; p <- x[[paste0("p", k, "_", m)]]; pn <- x[[paste0("p", k, "_null")]]
    res[[length(res) + 1]] <- data.frame(position = POS, set = label, scheme = s, model = m, target = tier_labels(POS)[k],
      n = nrow(x), hits = sum(y), BSS = 1 - brier(p, y) / brier(pn, y), AUC = aucf(y, p))
  }
  r <- bind_rows(res); print(r %>% group_by(scheme, model) %>% summarize(mean_BSS = round(mean(BSS), 4), mean_AUC = round(mean(AUC, na.rm = TRUE), 3), .groups = "drop") %>% as.data.frame(), row.names = FALSE)
  r
}
cat("\n== Part A hit models (drafted only; BSS vs drafted base rate) ==\n")
sa <- show_scores(dro, names(HSETS), "drafted")
coefA <- summary(glm(y3 ~ part_college + part_combine + part_private, family = binomial, data = dr))$coefficients
cat("\nall-classes logistic, any tier ~ three parts (log-pick units; negative = earlier pick better):\n"); print(round(coefA, 3))

# ---------------------------------------------------------------------------------------------------------------
# Part B: pool-level variants (the live pre-draft setting)
# ---------------------------------------------------------------------------------------------------------------
train <- train %>% mutate(lp_all = log(ifelse(drafted == 1 & !is.na(pick), pick, 300)))
VARS <- list(enet = vars, enet_inv = c(vars, "cmb_inv"), enet_comb = c(vars, COMB))
GLMV <- list(glm = simple_vars, glm_inv = c(simple_vars, "cmb_inv"), glm_comb = c(simple_vars, COMB_GLM),
             cap_only = "lp_all", cap_plus_glm = c(simple_vars, "lp_all"))
fit_pool <- function(tr, te) {
  o <- list()
  for (k in 1:3) {
    y <- tr[[YS[k]]]; ok <- list(null = rep(mean(y), nrow(te)))
    for (v in names(VARS)) {
      p <- fit_prep(tr, VARS[[v]]); Xtr <- apply_prep(p, tr); Xte <- apply_prep(p, te)
      f <- tryCatch(suppressWarnings(cv.glmnet(Xtr, y, family = "binomial", alpha = 0.5, foldid = as.integer(factor(tr$class)))), error = function(e) NULL)
      ok[[v]] <- if (is.null(f)) rep(mean(y), nrow(te)) else as.numeric(predict(f, Xte, s = "lambda.min", type = "response"))
    }
    for (v in names(GLMV)) {
      p <- fit_prep(tr, GLMV[[v]]); Xtr <- apply_prep(p, tr)[, GLMV[[v]], drop = FALSE]; Xte <- apply_prep(p, te)[, GLMV[[v]], drop = FALSE]
      g <- suppressWarnings(glm(y ~ ., family = binomial, data = data.frame(Xtr, y = y)))
      ok[[v]] <- as.numeric(predict(g, data.frame(Xte), type = "response"))
    }
    o[[k]] <- ok
  }
  out <- data.frame(row.names = seq_len(nrow(te)))
  for (m in names(o[[1]])) {
    p1 <- o[[1]][[m]]; p2 <- pmax(o[[2]][[m]], p1); p3 <- pmax(o[[3]][[m]], p2)
    out[[paste0("p1_", m)]] <- p1; out[[paste0("p2_", m)]] <- p2; out[[paste0("p3_", m)]] <- p3
  }
  out
}
po <- list()
for (s in c("Rolling", "LOCO")) {
  tests <- if (s == "LOCO") TRAIN_CLASSES else ROLL_TESTS
  for (Y in tests) {
    tr <- if (s == "LOCO") filter(train, class != Y) else filter(train, class <= Y - 3)
    te <- filter(train, class == Y)
    cat(s, Y, "\n")
    po[[length(po) + 1]] <- cbind(te %>% select(athlete_id, name, class, drafted, pick, tier, y1, y2, y3, cmb_inv), scheme = s, fit_pool(tr, te))
  }
}
po <- bind_rows(po); write.csv(po, sprintf("pa_%s_pool_oof.csv", POS), row.names = FALSE)
cat("\n== Part B pool-level (BSS vs base rate; live model here =", LIVE, ") ==\n")
sb <- show_scores(po, c(names(VARS), names(GLMV)), "pool")
write.csv(bind_rows(sa, sb), sprintf("pa_%s_scores.csv", POS), row.names = FALSE)

# sanity: our re-fit live model vs the published pd_02 OOF (same folds and inputs; should match closely)
pub <- read.csv(file.path(PD, sprintf("pd_%s_metrics.csv", POS)))
cat("\npublished pd_02 rolling mean BSS (", LIVE, "):", round(mean(pub$BSS[pub$scheme == "Rolling" & pub$model == LIVE]), 4),
    "  this run:", round(mean(sb$BSS[sb$scheme == "Rolling" & sb$model == LIVE]), 4), "\n")
