# Shared loader for the draft-capital bucket research: reuses pd_20's per-position tables and in-fold preprocessing,
# with folder paths for the GitHub layout (QB_Model, ...) or Kyle's PC (Football2_QB, ...).
suppressMessages({ library(dplyr); library(glmnet); library(MASS); library(pROC); library(splines); library(rpart) })
select <- dplyr::select
here <- getwd()
src <- readLines(file.path(here, "../PostDraft_Model/exp_pick_penalty/pd_20_pick_penalty_experiment.R"))
src <- sub("library(ordinalNet); ", "", src, fixed = TRUE)
eval(parse(text = src[grep("^suppressMessages", src):(grep("^# ---------- elastic-net variants", src) - 1)]))
POS_DIR <- if (dir.exists(file.path(here, "../QB_Model"))) c(QB = "../QB_Model", RB = "../RB_Model", WR = "../WR_Model", TE = "../TE_Model") else POS_DIR
POS_DIR <- setNames(file.path(here, POS_DIR), names(POS_DIR))
TIERS <- list(QB = c(8, 16, 24), RB = c(8, 16, 24), WR = c(12, 24, 36), TE = c(6, 12, 18))
