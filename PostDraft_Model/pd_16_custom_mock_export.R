# =============================================================================
# Custom Mock export (Kyle 2026-12-01): the post-draft model as a formula the website can run in the browser
#
# The Custom Mock tab (prospect-actuary custom-mock/) lets a visitor give any 2027 prospect his own draft pick, or mark
# him "College" (returns to school: no value) or "UDFA" (undrafted free agent), and see the grade, tier odds, Value,
# Proj. PPG and the 2027 rookie pick values change. The site has no backend, so this script writes what the browser needs:
#
#   Tier odds.  The post-draft model is a cumulative-logit elastic net with parallel terms (pd_09 fit_ladder), so for a
#               player whose other inputs are held fixed,  logit P(tier <= k | pick) = L_k + B x log(pick),  k = 1, 2, 3.
#               L_k = his three logits at pick 1 (every input built exactly as pd_09 builds a mocked player), B = the
#               position's log-pick slope. Read off the model by scoring each player at picks 1, e and 100 (gate: the
#               logits are exactly linear in log(pick) and B is the same for every player and step).
#   Inputs.     As pd_09: board college profile, estimated age, average-tester combine (all 2027 combines are unknown),
#               landing spot = the team from Kyle's mocks (team nearest the median pick, pd_12) for mocked players, and
#               an average landing spot (training medians) for prospects in no mock. Height / weight from the mock.
#   Grade.      As pd_09 + pd_11: calibrated score = max(a + b x (q1 + q2 + q3), 0.01) (a, b refit here from the mock file's
#               raw vs calibrated scores, which pd_09 wrote with the same map), percentile against the 2010-2023 drafted
#               players at the position (ref), five-grade scale. Mixed: pre-draft A-range fallers get pd_11's odds bump.
#   Proj. PPG.  As pd_13: the 3-year PPG elastic net is linear, so PPG(pick) = c + m x log(pick) per player
#               (pd_13's final model; mixed adds pd_13's faller bump). Display only, as on the boards.
#   UDFA.       pd_12's undrafted base rates (2010-2023 UDFAs with NFL stats), the same numbers the live mock pick range
#               uses for "undrafted" (Kyle 2026-11-18).
# Gates: logits linear in log(pick); refits reproduce the official mock odds and Proj. PPG at each player's median pick.
#
# Run AFTER pd_09 (avg mock), pd_11, pd_12 and pd_13, from this folder:   ./run.sh pd_16_custom_mock_export.R phase16_log.txt
# Writes custom_mock_model.json (copied by the weekly refresh to <site>/custom-mock/data/) and pd_custom_mock_check.csv.
# =============================================================================
suppressMessages({ library(jsonlite) })
t0 <- Sys.time()
# ---- env A: pd_09's data, fits and input builder (everything above its main loop) ------------------------------------
s9 <- readLines("pd_09_mock_2027.R")
A <- new.env()
eval(parse(text = s9[1:(grep("^pre_grades <- read.csv", s9)[1] - 1)]), envir = A)
nkey <- A$nkey; `%>%` <- dplyr::`%>%`
check <- function(label, ok, detail = "") { cat(sprintf("[%s] %s %s\n", ifelse(ok, "PASS", "FAIL"), label, detail)); invisible(ok) }
ok_all <- TRUE; gate <- function(...) { r <- check(...); ok_all <<- ok_all && isTRUE(r); r }

PRE_DIR <- A$PRE_DIR
mk <- read.csv("pd_post_2027_mock_grades.csv", stringsAsFactors = FALSE, na.strings = "")
pg <- read.csv(file.path(PRE_DIR, "pd_player_grades.csv"), stringsAsFactors = FALSE, na.strings = "")
pg <- pg[pg$class == 2027, ]
post_all <- read.csv("pd_post_player_grades.csv", stringsAsFactors = FALSE, na.strings = "")
mix <- read.csv("pd_mixed_model_fit.csv", stringsAsFactors = FALSE)
ud <- read.csv("pd_mock_range_udfa_rates.csv", stringsAsFactors = FALSE)
mk_ppg <- if (file.exists("pd_post_2027_mock_proj_ppg.csv")) read.csv("pd_post_2027_mock_proj_ppg.csv", stringsAsFactors = FALSE, na.strings = "") else NULL
need <- c("p_top_draft", "post_score_raw", "post_score_draft", "pre_grade", "age_est", "team_abbr")
if (!all(need %in% names(mk))) stop("pd_post_2027_mock_grades.csv lacks ", paste(setdiff(need, names(mk)), collapse = ", "), ": run pd_09, pd_11, pd_12 first")

POS4 <- c("QB", "RB", "WR", "TE")
players <- list(); posinfo <- list(); chk <- list(); inputs_pick1 <- list()
for (POS in POS4) {
  cat("\n=====", POS, "=====\n")
  L <- A$load_pos(POS); F <- A$fit_ladder(L)
  board <- read.csv(file.path(PRE_DIR, sprintf("pd_%s_board.csv", POS)), stringsAsFactors = FALSE) %>%
    dplyr::mutate(athlete_id = as.character(athlete_id), key = nkey(name))
  # age / breakout-age fits, exactly as pd_09
  tb <- L$tbl %>% dplyr::mutate(athlete_id = as.character(athlete_id)) %>% dplyr::filter(draft_season >= 2024, !is.na(athlete_id))
  jj <- tb %>% dplyr::select(athlete_id, draft_season, pick, draft_team, age_at_draft, dplyr::any_of(c("breakout_age_filled", "starter_age_filled"))) %>%
    dplyr::inner_join(board %>% dplyr::filter(class >= 2024) %>% dplyr::select(-pick), by = c("athlete_id", "draft_season" = "class"))
  brk_col <- if (POS == "QB") "starter_age_filled" else "breakout_age_filled"
  AM <- list(age = lm(age_at_draft ~ yrs_since_hs, data = jj),
             brk = lm(as.formula(paste(brk_col, "~ yrs_since_hs + breakout_yrs + ever_breakout")), data = jj))

  # the 2027 pool: every mocked prospect + every prospect on the published 2027 pre-draft list
  b27 <- board %>% dplyr::filter(class == 2027) %>% dplyr::select(-pick, -round)
  m <- mk[mk$position == POS, ]
  pool <- data.frame(name = m$board_name, school = m$board_school, team_abbr = m$team_abbr, mpick = m$pick,
                     height_in = m$height_in, weight_lb = m$weight_lb, pre_grade = m$pre_grade, mocked = 1L, stringsAsFactors = FALSE)
  p <- pg[pg$position == POS & !(nkey(pg$name) %in% nkey(m$board_name)), ]
  if (nrow(p)) pool <- rbind(pool, data.frame(name = p$name, school = p$college, team_abbr = NA_character_, mpick = NA_real_,
                                               height_in = NA_real_, weight_lb = NA_real_, pre_grade = p$grade, mocked = 0L, stringsAsFactors = FALSE))
  pool$key <- nkey(pool$name)
  # one board row per pool player: same name, same school first
  bm <- lapply(seq_len(nrow(pool)), function(i) { c <- b27[b27$key == pool$key[i], ]
    if (nrow(c) > 1) c <- c[order(-(nkey(c$p_team) == nkey(pool$school[i]))), ]; if (nrow(c)) c[1, ] else NULL })
  miss <- sapply(bm, is.null)
  if (any(miss)) cat("not on the 2027 board (left out):", paste(pool$name[miss], collapse = ", "), "\n")
  pool <- pool[!miss, ]; bb <- do.call(rbind, bm[!miss])
  bb$team_abbr <- pool$team_abbr; bb$height_in <- pool$height_in; bb$weight_lb <- pool$weight_lb; bb$class <- 2027L
  land <- A$LAND %>% dplyr::filter(next_season == 2027) %>% dplyr::select(-next_season)
  at <- function(pk) { d <- bb; d$pick <- pk; d <- A$build(POS, d, L, AM, land); list(d = d, s = A$score(F, L, d)) }
  r1 <- at(1); rE <- at(exp(1)); r100 <- at(100)
  ql <- function(s) qlogis(pmin(pmax(as.matrix(s[, c("q1", "q2", "q3")]), 1e-9), 1 - 1e-9))
  L1 <- ql(r1$s); B <- ql(rE$s) - L1
  inner <- function(s) { q <- as.matrix(s[, c("q1", "q2", "q3")]); q > 1e-7 & q < 1 - 1e-7 }
  ok <- inner(r1$s) & inner(rE$s)                      # slopes only where neither probability is at the clip
  Bpos <- median(B[ok])
  gate(paste(POS, "log-pick slope is the same for every player and step"), max(abs(B[ok] - Bpos)) < 1e-5,
       sprintf("(slope %.4f per log pick, max dev %.1e over %d of %d)", Bpos, max(abs(B[ok] - Bpos)), sum(ok), length(ok)))
  pred100 <- plogis(L1 + Bpos * log(100))
  gate(paste(POS, "odds exactly linear in log(pick) (pick 100 check)"), max(abs(pred100 - as.matrix(r100$s[, c("q1", "q2", "q3")]))) < 1e-5)
  # reproduce the official draft-only odds at the median pick
  mi <- which(pool$mocked == 1)
  if (length(mi)) {
    q <- plogis(L1[mi, , drop = FALSE] + Bpos * log(pool$mpick[mi])); q[, 2] <- pmax(q[, 2], q[, 1]); q[, 3] <- pmax(q[, 3], q[, 2])
    o <- m[match(pool$name[mi], m$board_name), ]
    dif <- abs(cbind(q[, 1] - o$p_top_draft, q[, 2] - o$p_top2_draft, q[, 3] - o$p_any_draft))
    gate(paste(POS, "official mock odds reproduced at the median pick"), max(dif) <= 0.0015, sprintf("(n=%d, max abs diff %.4f)", length(mi), max(dif)))
    rawd <- abs(rowSums(q) - o$post_score_raw)
    chk[[POS]] <- data.frame(position = POS, name = pool$name[mi], pick = pool$mpick[mi], p_top_official = o$p_top_draft, p_top_export = round(q[, 1], 4),
                             p_any_official = o$p_any_draft, p_any_export = round(q[, 3], 4), max_abs_diff = round(apply(dif, 1, max), 4),
                             raw_score_diff = round(rawd, 4))
  }
  # calibration map (pd_09): refit from the mock file's raw vs calibrated draft-only scores
  cc <- m[!is.na(m$post_score_raw) & m$post_score_draft > 0.011, ]
  cal <- if (nrow(cc) >= 3) unname(coef(lm(post_score_draft ~ post_score_raw, data = cc))) else c(0, 1)
  calr <- if (nrow(cc) >= 3) max(abs(cal[1] + cal[2] * cc$post_score_raw - cc$post_score_draft)) else NA
  gate(paste(POS, "calibration map recovered"), is.na(calr) || calr < 0.002, sprintf("(a=%+.4f b=%.4f, max resid %.4f)", cal[1], cal[2], calr))
  ref <- sort(round(post_all$post_score_draft[post_all$position == POS & post_all$class <= 2023 & !is.na(post_all$post_score_draft)], 3))
  u <- ud[ud$position == POS, ]
  posinfo[[POS]] <- list(B = round(Bpos, 6), cal = round(cal, 6), ref = ref, udfa = round(c(u$udfa_top, u$udfa_top2, u$udfa_any), 4))
  # inputs at pick 1 (for the PPG model in env B), named as pd_09's inputs file
  X1 <- L$prep(r1$d)
  inputs_pick1[[POS]] <- list(name = pool$name, X = X1)
  players[[POS]] <- data.frame(n = pool$name, p = POS, sc = pool$school, tm = pool$team_abbr, mp = pool$mpick, mk = pool$mocked,
                               pre = pool$pre_grade, age = round(r1$d$age_at_draft, 1),
                               l1 = round(L1[, 1], 5), l2 = round(L1[, 2], 5), l3 = round(L1[, 3], 5), stringsAsFactors = FALSE)
  cat(sprintf("%s: %d prospects (%d mocked, %d pre-draft list only)\n", POS, nrow(pool), sum(pool$mocked), sum(!pool$mocked)))
}

# ---- env B: pd_13's Proj. PPG model (everything above its output step) -------------------------------------------------
s13 <- readLines("pd_13_proj_ppg.R")
Bv <- new.env()
eval(parse(text = s13[1:(grep("^A <- A %>% left_join\\(bump", s13)[1] - 1)]), envir = Bv)
bump <- Bv$bump
for (POS in POS4) {
  Lp <- Bv$load_pos(POS)
  tr0 <- Lp$train %>% dplyr::filter(draft_season <= 2023, !is.na(games_3yr), games_3yr > 0) %>% dplyr::mutate(ppg = pts / games_3yr)
  P <- Lp$prep(tr0, Lp$full %>% dplyr::filter(draft_season >= 2024))
  X1 <- inputs_pick1[[POS]]$X
  Xm <- matrix(0, nrow(X1), ncol(P$Xtr), dimnames = list(NULL, colnames(P$Xtr)))
  for (cc in intersect(colnames(P$Xtr), colnames(X1))) Xm[, cc] <- as.numeric(X1[, cc])
  ms <- setdiff(colnames(P$Xtr), colnames(X1)); if (length(ms)) cat(POS, "PPG inputs missing (set to 0, as pd_13):", paste(ms, collapse = ", "), "\n")
  XmE <- Xm; XmE[, "log_pick"] <- 1
  pr <- Bv$enet(P$Xtr, tr0$ppg, pmin(tr0$games_3yr, 51), tr0$draft_season, rbind(Xm, XmE))
  n <- nrow(Xm); c0 <- pr[1:n]; m1 <- pr[n + 1:n] - c0
  players[[POS]]$pc <- round(c0, 4); players[[POS]]$pm <- round(m1, 4)
  bp <- bump$bump[bump$position == POS]; posinfo[[POS]]$ppg_bump <- round(if (length(bp)) bp else 0, 4)
  if (!is.null(mk_ppg)) {
    pl <- players[[POS]]; o <- mk_ppg[mk_ppg$position == POS, ]; j <- match(pl$n, o$board_name); k <- which(!is.na(j) & pl$mk == 1)
    est <- round(pmax(pl$pc[k] + pl$pm[k] * log(pl$mp[k]), 0), 1)
    gate(paste(POS, "official mock Proj. PPG reproduced at the median pick"), max(abs(est - o$proj_ppg3_post[j[k]])) <= 0.11,
         sprintf("(n=%d, max abs diff %.2f)", length(k), max(abs(est - o$proj_ppg3_post[j[k]]))))
  }
}

P <- do.call(rbind, players)
fit <- mix$coef[match(c("p_top", "p_top2", "p_any"), mix$prob_col)]
out <- list(
  made = format(Sys.time(), "%Y-%m-%d"),
  note = "Post-draft model (2010-2023 fit) as tier-odds logits at pick 1 plus a per-position log-pick slope. Inputs held at the published 2027 values: average-tester combine, estimated age, landing spot from our mocks (average landing spot if unmocked).",
  grade_cuts = c(0, .25, .65, .85, .95), grades = c("D", "C", "B", "A", "A+"), a_range = c("A+", "A"),
  faller = round(fit, 6), pos = posinfo,
  fields = c("n", "p", "sc", "tm", "mp", "mk", "pre", "age", "l1", "l2", "l3", "pc", "pm"),
  players = unname(lapply(seq_len(nrow(P)), function(i) unname(as.list(P[i, c("n", "p", "sc", "tm", "mp", "mk", "pre", "age", "l1", "l2", "l3", "pc", "pm")])))))
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, na = "null", null = "null"), "custom_mock_model.json", useBytes = TRUE)
if (length(chk)) write.csv(do.call(rbind, chk), "pd_custom_mock_check.csv", row.names = FALSE)
cat(sprintf("\nwrote custom_mock_model.json: %d prospects (%s); faller odds bump %s\n", nrow(P),
            paste(sapply(POS4, function(x) sum(P$p == x)), POS4, collapse = ", "), paste(round(exp(fit), 2), collapse = " / ")))
gate("all gates passed", ok_all)
cat("time", round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1), "min\ndone\n")
