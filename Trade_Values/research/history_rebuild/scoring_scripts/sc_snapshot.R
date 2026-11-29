# =============================================================================
# SCORING VARIANT copy (researchhistory_rebuildscoring, 2026-11-29): extra args PPR TE PTD FD; SC is set before dv_10 is sourced.
#   Rscript sc_snapshot.R S W OUT_DIR STATE_DIR PPR TE PTD FD
# History rebuild on the LIVE steadiness method (research R32, 2026-11-29): one point-in-time snapshot.
#   Rscript hv_01_snapshot_v2.R S W OUT_DIR STATE_DIR
# Run from the dynasty model folder (Football2_Dynasty), like Trade_Values/history/hv_01_snapshot.R. Same as hv_01 except:
#   * EWMA_A = 0.7, K1_MULT = 1, ANCHOR_TOP10 = TRUE (the live dv_10 since 2026-11-24)
#   * the EWMA state (cppg_state_<S>_<scoring>.csv) is read from / written to STATE_DIR (private to this run), never the
#     model folder's cppg_state/. One state file per season, so seasons can run in parallel; weeks of a season must run
#     in order (no smoothing in week 1, as live)
#   * value_100k = 100000 x value / anchor_top(value, ANCHOR_C[...]) (top-10 anchor), as the live boards
#   * extra element $lg: the per-player pieces the page (shared/engine.js, dv_13 league_values) needs to revalue under
#     any lineup: pool flag, credible PPG, expected games left, future (games, PPG) per year, per-position sd, discount
# Nothing in the model folder is written.
# =============================================================================
a <- commandArgs(trailingOnly = TRUE)
HV_S <- as.integer(a[1]); HV_W <- as.integer(a[2]); OUT <- a[3]; HV_STATE <- normalizePath(a[4], mustWork = FALSE)
# scoring variant (dv_10 SC): ppr = points per RB/WR catch, te = points per TE catch (ppr + premium), ptd = passing TD, fd = first-down bonus (all positions)
SC <- list(ppr = as.numeric(a[5]), te = as.numeric(a[6]), ptd = as.numeric(a[7])); SC$fd <- c(QB = 1, RB = 1, WR = 1, TE = 1) * as.numeric(a[8])
MODE <- "asof"
HERE <- normalizePath(dirname(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE)[1])))
source(file.path(HERE, "hv_common.R"))
# keep the EWMA state out of the model folder (same exact-once rule as HV_EDITS)
HV_EDITS <- c(HV_EDITS, list(
  list("dv_10_ros_value.R", 'STATE_F <- file.path("cppg_state", ', 'STATE_F <- file.path(HV_STATE, '),
  list("dv_10_ros_value.R", 'dir.create("cppg_state", showWarnings = FALSE)', 'dir.create(HV_STATE, showWarnings = FALSE, recursive = TRUE)')
))
HV_LEN <- hv_len(HV_S); HV_NOW <- FALSE; HV_SKIP_BT <- TRUE
HV_GEN <- file.path(tempdir(), "hv_gen"); MODEL_VERSION <- hv_generate(".", HV_GEN)
g_ <- paste(readLines(file.path(HV_GEN, "dv_10_ros_value.R")), collapse = "\n")
if (grepl('"cppg_state"', g_, fixed = TRUE)) stop("generated dv_10 still points at the model folder's cppg_state/")
NO_WRITE <- TRUE
EWMA_A <- 0.7; K1_MULT <- 1; ANCHOR_TOP10 <- TRUE
readRDS <- function(file, ...) hv_cut(base::readRDS(file, ...), HV_S, HV_W)
t0 <- Sys.time()
sink(file.path(tempdir(), "model_log.txt"))
ok <- tryCatch({ source(file.path(HV_GEN, "dv_11_dynasty_v4.R")); TRUE }, finally = sink())
ml_ <- readLines(file.path(tempdir(), "model_log.txt"))
ew_ <- grep("^EWMA: smoothed", ml_, value = TRUE)
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)

st <- function(b) status_tag(if ("cat" %in% names(b)) b$cat else rep(NA, nrow(b)), b$pos,
                             if ("depth_rank" %in% names(b)) b$depth_rank else NA, if ("snap_season" %in% names(b)) b$snap_season else NA)
red <- b26 %>% transmute(player_id, name, pos, team, age, status = st(b26), games = n_cur, ppg = round(ppg_cur, 2),
                         credible_ppg = round(cppg, 2), rep_ppg = round(rep_ppg, 2), team_games_left = tg_left,
                         exp_games_left = round(exp_games, 2),
                         value_100k = round(100000 * pmax(value, 0) / anchor_top(value, ANCHOR_C["redraft"])),
                         value = round(value, 2))
if (max(b26$value) <= 0) red <- red[0, ]
red <- red %>% arrange(desc(value)) %>% mutate(rank = row_number()) %>% group_by(pos) %>% mutate(rank_pos = row_number()) %>% ungroup()
dyn <- d26 %>% transmute(player_id, name, pos, team, age = round(age, 1), exp, draft_pick, games = n_cur, ppg = round(ppg_cur, 2),
                         credible_ppg = round(cppg, 2), ppg_next = round(pr$ppg[, 2], 2), S_y4 = round(pr$S[, 5], 3),
                         value_ros = round(pr$seasons[, 1], 2), value = pr$value) %>%
  left_join(red %>% select(player_id, status), by = "player_id") %>% mutate(status = coalesce(status, st(d26))) %>%
  arrange(desc(value)) %>% mutate(rank = row_number(), value_100k = round(100000 * value / anchor_top(value, ANCHOR_C["dynasty"])),
                                  value = round(value, 2)) %>%
  group_by(pos) %>% mutate(rank_pos = row_number()) %>% ungroup()
# league pieces, same as dv_13 (pl, dy, sdk) for the default scoring
mi <- match(b26$player_id, d26$player_id)
lgp <- b26 %>% transmute(player_id, pos, pool = as.integer(n_cur >= MIN_G_REP), cppg, G0 = tg_left * cavail)
dyG <- pr$G[mi, 2:(NFUT + 1), drop = FALSE]; dyP <- pr$ppg[mi, 2:(NFUT + 1), drop = FALSE]
colnames(dyG) <- paste0("G", 1:NFUT); colnames(dyP) <- paste0("P", 1:NFUT)
lgp <- bind_cols(lgp, as.data.frame(dyG), as.data.frame(dyP))
sdk <- lapply(setNames(POSITIONS, POSITIONS), function(ps) c(sd0 = unname(setNames(m1$rmse_credibility, m1$pos)[ps]), sig = F[[ps]]$sig,
                                                               if (!is.null(F[[ps]]$sig_h)) setNames(F[[ps]]$sig_h, paste0("sd", 1:NFUT))))
sched <- base::readRDS("cache_role/schedules.rds")
last_game <- max(as.Date(sched$gameday[sched$season == HV_S & sched$week == HV_W & sched$game_type == "REG"]))
tuesday <- last_game + ((2 - as.integer(format(last_game, "%u"))) %% 7)
if (tuesday == last_game) tuesday <- tuesday + 7
meta <- list(season = HV_S, week = HV_W, date = format(tuesday), mode = MODE, model_version = MODEL_VERSION,
             credibility_k = K, min_games_replacement = MIN_G_REP, bt_years = range(BT_YEARS), season_games = HV_LEN,
             rep_ppg = b26 %>% distinct(pos, rep_ppg), n_redraft = nrow(red), n_dynasty = nrow(dyn),
             ewma_a = EWMA_A, k1_mult = K1_MULT, anchor_c = ANCHOR_C, ewma_log = ew_,
             top10_raw = c(dynasty = mean(sort(pr$value, decreasing = TRUE)[1:10]), redraft = mean(sort(b26$value, decreasing = TRUE)[1:10])),
             run_seconds = round(as.numeric(difftime(Sys.time(), t0, units = "secs"))))
saveRDS(list(meta = meta, redraft = red, dynasty = dyn, lg = list(pl = lgp, sdk = sdk, v = v, nf = NFUT)),
        file.path(OUT, sprintf("hv_%d_w%02d.rds", HV_S, HV_W)))
cat(sprintf("%d week %2d (%s): %d redraft, %d dynasty rows, %ss  %s  top: %s\n", HV_S, HV_W, meta$date, nrow(red), nrow(dyn),
            meta$run_seconds, if (length(ew_)) ew_[1] else "EWMA: none", paste(head(dyn$name, 3), collapse = ", ")))
