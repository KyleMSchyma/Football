# =============================================================================
# Multi-state research, step 4 (R91, Kyle 2026-12-05 "How can we fix the weak spot for injured stars?")
# The health chain's Part state mixes hurt starters with part-time players, so a hurt star inherits part-timers'
# exit odds. Three fixes, each run through the same live backtest as ms_01 (health chain, kind "h"):
#   none  ms_01's health chain (control; must equal ms_h)
#   inj   Part split into PartI (injured: 3+ weeks listed Out/Doubtful on the injury report or on Reserve/PUP that season,
#         2012+) and PartR (part-time role). Seasons before 2012 have no reports: PartI if PPG when active >= 80% of the
#         season's startable line (proxy; agreement with the real label 2012+ is printed). Snapshot: 2+ such weeks so far.
#   int   no new state; Part's exit odds get their own credible-PPG slope (cppg x Part interaction in the transitions)
#   both  inj + int
# Run from a copy of the PC's Football2_Dynasty after ms_01 (reuses its functions): Rscript ms_04_part_split.R
# =============================================================================
MS_OUT <- "ms_out"; source("ms_01_backtest.R")
cat("\n\n===== ms_04 Part split =====\n")
INJ <- readRDS("cache_role/injury_week.rds") %>% filter(report_status %in% c("Out", "Doubtful")) %>% distinct(season, week, player_id)
RES <- readRDS("cache_role/roster_status_week.rds") %>% filter(status %in% c("RES", "PUP")) %>% distinct(season, week, player_id)
IW <- bind_rows(INJ, RES) %>% distinct(season, week, player_id)
inj_weeks <- function(cut = 99) IW %>% filter(week <= cut, week <= 18) %>% count(season, player_id, name = "inj_w")
IWS <- inj_weeks()
lab_part <- function(st, season, pid, ppg, rep) {
  w <- IWS$inj_w[match(paste(season, pid), paste(IWS$season, IWS$player_id))]; w[is.na(w)] <- 0
  known <- season >= 2012
  inj <- ifelse(known, w >= 3, !is.na(ppg) & ppg >= 0.8 * rep)
  ifelse(st == "Part", ifelse(inj, "PartI", "PartR"), st)
}
# Kyle's rule (2026-12-05): split by ROLE when active, not by games: a Part season is "PartI" (starter who missed time)
# if, in the games he played, he had a starter's role (offensive snap share >= 60%, or depth chart #1 in most games when
# snaps are missing; QBs: started half his games), OR scored at/above the startable line per game, OR was a Starter
# (state) the season before. Otherwise "PartR" (part-time / backup). Before 2012 (no snaps / depth): PPG or prior-season rule.
RW <- readRDS("cache_role/role_week.rds")
# split backfields (Kyle 12-05): an RB counts as a lead/co-lead if his snap share is >= 40% or he leads his team's RBs in snaps
RB_REL <- FALSE
role_tab <- function(cut = 99) RW %>% filter(week <= cut, week <= 18, played == 1) %>%
  group_by(season, week, team, pos) %>% mutate(top_snap = !is.na(off_pct) & off_pct >= max(off_pct, na.rm = TRUE) - 1e-9) %>% ungroup() %>%
  group_by(season, player_id) %>%
  summarise(snap = mean(off_pct, na.rm = TRUE), lead = mean(top_snap), d1 = mean(depth_rank == 1, na.rm = TRUE), qbs = mean(qb_start), .groups = "drop") %>%
  mutate(snap = ifelse(is.nan(snap), NA, snap), d1 = ifelse(is.nan(d1), NA, d1))
RT <- role_tab()
prev_start <- function(season, pid) { k <- match(paste(season - 1, pid), paste(seas_st$season, seas_st$player_id)); !is.na(k) & seas_st$st[k] == "Start" }
starter_role <- function(rt, season, pid, pos) { k <- match(paste(season, pid), paste(rt$season, rt$player_id))
  sn <- rt$snap[k]; d1 <- rt$d1[k]; q <- rt$qbs[k]; ld <- rt$lead[k]
  rb <- RB_REL & pos == "RB" & !is.na(sn)
  ifelse(is.na(k), FALSE, ifelse(pos == "QB", coalesce(q, 0) >= 0.5,
    ifelse(rb, sn >= 0.4 | coalesce(ld, 0) >= 0.5, ifelse(!is.na(sn), sn >= 0.6, coalesce(d1, 0) >= 0.5)))) }
RULE <- "inj"
lab_part0 <- lab_part
lab_part <- function(st, season, pid, ppg, rep, pos = NULL) {
  if (RULE == "inj") return(lab_part0(st, season, pid, ppg, rep))
  pos <- seasP$pos[match(paste(season, pid), paste(seasP$season, seasP$player_id))]
  star <- starter_role(RT, season, pid, pos) | (!is.na(ppg) & ppg >= rep) | prev_start(season, pid)
  ifelse(st == "Part", ifelse(star, "PartI", "PartR"), st)
}
snap_star <- function(d, Y, cut) { rt <- role_tab(cut)
  as.numeric(starter_role(rt, rep(Y, nrow(d)), d$player_id, d$pos) | d$ppg_cur >= d$rep_ppg | prev_start(rep(Y, nrow(d)), d$player_id)) * 9 }
# proxy check on 2012+ seasons
chk <- seas_st %>% filter(st == "Part", season >= 2012) %>% left_join(seasP %>% select(player_id, season, pos), by = c("player_id", "season")) %>%
  left_join(rep_season, by = c("season", "pos")) %>% mutate(real = lab_part(st, season, player_id, ppg, rep_line),
  proxy = ifelse(ppg >= 0.8 * rep_line, "PartI", "PartR"))
cat("Part seasons 2012+:", nrow(chk), " injured share:", round(mean(chk$real == "PartI"), 3), " proxy agreement:", round(mean(chk$real == chk$proxy), 3), "\n")
pc <- as.data.frame(table(real = chk$real, proxy = chk$proxy)); print(pc); write.csv(pc, file.path(OUT, "ms4_proxy_check.csv"), row.names = FALSE)

run_variant <- function(SPLIT, INT) {
  ACTS <- if (SPLIT) c("Start", "Bench", "PartI", "PartR") else c("Start", "Bench", "Part")
  STS <- c(ACTS, "Out1", "Out2", "Ret")
  ss2 <- seas_st %>% left_join(seasP %>% select(player_id, season, pos), by = c("player_id", "season")) %>% left_join(rep_season, by = c("season", "pos")) %>%
    mutate(st = if (SPLIT) lab_part(st, season, player_id, ppg, rep_line) else st)
  pan <- PAN %>% left_join(ss2 %>% transmute(player_id, season, cur2 = st), by = c("player_id", "season")) %>%
    left_join(ss2 %>% transmute(player_id, season = season - 1L, nx2 = st), by = c("player_id", "season")) %>%
    mutate(cur = factor(ifelse(yrs_out > 0, as.character(cur), cur2), levels = c(ACTS, "Out1", "Out2")), nx = ifelse(nx == "Out", "Out", nx2))
  stopifnot(!any(is.na(pan$cur)), !any(is.na(pan$nx)))
  fitM <- function(last_y) {
    d <- pan %>% filter(season <= last_y) %>% mutate(to = nx_lab(as.character(cur), nx))
    a <- d %>% filter(yrs_out == 0) %>% mutate(to = factor(to, levels = c(ACTS, "Out1")), cur = droplevels(cur), ispart = as.numeric(grepl("Part", cur)))
    o <- d %>% filter(yrs_out > 0) %>% mutate(to = factor(ifelse(to %in% c("Out2", "Ret"), "Stay", to), levels = c("Stay", ACTS)), yo = factor(yrs_out))
    act <- lapply(setNames(POSITIONS, POSITIONS), function(ps) { x <- a %>% filter(pos == ps)
      if (INT) mn(to ~ cur + cppg + cppg:ispart + age_ns(age) + factor(pmin(exp, 3)) + lpick + avail, x)
      else mn(to ~ cur + cppg + age_ns(age) + factor(pmin(exp, 3)) + lpick + avail, x) })
    out <- mn(to ~ yo + pos + cppg + age + lpick, o)
    r_s <- ss2 %>% filter(season <= last_y + 1, st != "Out") %>% group_by(pos, st) %>% summarise(rate = mean(rate), .groups = "drop")
    list(act = act, out = out, r_s = r_s)
  }
  transM <- function(M, ps, nd) {
    n <- nrow(nd); P <- array(0, c(n, length(STS), length(STS)), dimnames = list(NULL, STS, STS))
    for (s in ACTS) { x <- nd; x$cur <- factor(s, levels = ACTS); x$ispart <- as.numeric(grepl("Part", s))
      if (!is.null(nd[[paste0("avail_", s)]])) x$avail <- nd[[paste0("avail_", s)]]
      pr <- predict(M$act[[ps]], x, type = "probs"); if (is.null(dim(pr))) pr <- matrix(pr, nrow = 1, dimnames = list(NULL, names(pr)))
      for (k in c(ACTS, "Out1")) P[, s, k] <- pr[, k] }
    for (s in c("Out1", "Out2")) { x <- nd; x$yo <- factor(if (s == "Out1") 1 else 2, levels = 1:2); x$pos <- ps
      pr <- predict(M$out, x, type = "probs"); if (is.null(dim(pr))) pr <- matrix(pr, nrow = 1, dimnames = list(NULL, names(pr)))
      P[, s, ACTS] <- pr[, ACTS]; P[, s, if (s == "Out1") "Out2" else "Ret"] <- pr[, "Stay"] }
    P[, "Ret", "Ret"] <- 1; P
  }
  projM <- function(d, F, M, sd0, inj0) {
    out <- matrix(0, nrow(d), NFUT + 1); Gm <- matrix(0, nrow(d), NFUT); Pl <- matrix(0, nrow(d), NFUT)
    for (ps in POSITIONS) { i <- which(d$pos == ps); if (!length(i)) next
      f <- F[[ps]]; x <- d[i, ]; rs <- M$r_s %>% filter(pos == ps); R <- setNames(rs$rate, rs$st)
      out[i, 1] <- x$tg_left * x$cavail * stoploss(x$cppg, x$rep_ppg, sd0[ps])
      pi <- matrix(0, length(i), length(STS), dimnames = list(NULL, STS))
      part0 <- if (SPLIT) ifelse(inj0[i] >= 2, "PartI", "PartR") else "Part"
      s0 <- ifelse(x$rate_cur < 0.5, part0, ifelse(x$cppg >= x$rep_ppg, "Start", "Bench")); pi[cbind(seq_along(i), match(s0, STS))] <- 1
      cp <- x$cppg
      for (t in 1:NFUT) {
        nd <- data.frame(cppg = cp, age = x$age + t - 1, exp = x$exp + t - 1, lpick = x$lpick, avail = x$cavail)
        if (t > 1) for (s in ACTS) nd[[paste0("avail_", s)]] <- R[s]
        if (QB_DEPTH) { nd$depthf <- dep_f(rep(t == 1, nrow(x)), x$depth3); nd$ss <- pmin(coalesce(x$n_s, 0L) / pmax(x$tg_cur, 1), 1) }
        P <- transM(M, ps, nd); pi <- t(sapply(seq_along(i), function(j) pi[j, ] %*% P[j, , ])); colnames(pi) <- STS
        ppg_t <- predict(f$prod, nd); sd_t <- if (SIG_H) f$sig_h[t] else f$sig * sqrt(t)
        g <- GLEN_[t] * as.vector(pi[, ACTS, drop = FALSE] %*% R[ACTS])
        out[i, t + 1] <- g * stoploss(ppg_t, x$rep_ppg, sd_t); Gm[i, t] <- g; Pl[i, t] <- rowSums(pi[, ACTS, drop = FALSE]); cp <- ppg_t
      }
    }
    list(value = as.vector(out %*% v^(0:NFUT)), G = Gm, play = Pl)
  }
  B <- list()
  for (Y in 2016:2020) {
    F <- fix_sig(fit_future(Y - 2)); M <- fitM(Y - 2)
    d <- value_board(bt %>% filter(season == Y)) %>% filter(n_cur >= BT_MIN) %>%
      mutate(age = as.numeric(as.Date(paste0(Y, "-09-01")) - birth_date) / 365.25) %>% filter(!is.na(age))
    iw <- inj_weeks(9) %>% filter(season == Y); inj0 <- coalesce(iw$inj_w[match(d$player_id, iw$player_id)], 0L)
    if (RULE == "role") inj0 <- snap_star(d, Y, 9)
    GLEN_ <<- if (LENFIX) tg_of(Y + 1:NFUT) else rep(17, NFUT); pr <- projM(d, F, M, SD0, inj0); GLEN_ <<- rep(17, NFUT)
    b <- BT_live %>% filter(season == Y); stopifnot(identical(b$player_id, d$player_id))
    b$pred <- pr$value; b$G <- pr$G; b$play <- pr$play; b$inj0 <- inj0; B[[as.character(Y)]] <- b
  }
  # 2026 board
  Mf <- fitM(2024); F <- fix_sig(fit_future(2024))
  d26x <- d26 %>% mutate(rate_cur = pmin(n_cur / pmax(tg_cur, 1), 1))
  iw <- inj_weeks(CUT26) %>% filter(season == CUR); inj26 <- coalesce(iw$inj_w[match(d26x$player_id, iw$player_id)], 0L)
  if (RULE == "role") inj26 <- snap_star(d26x, CUR, CUT26)
  p26 <- projM(d26x, F, Mf, SD0, inj26)
  list(bt = bind_rows(B), v26 = p26$value, play26 = p26$play, inj26 = inj26)
}
V <- list()
for (cfg in list(c("none", FALSE, FALSE), c("inj", TRUE, FALSE), c("int", FALSE, TRUE), c("both", TRUE, TRUE), c("role", TRUE, FALSE), c("role_int", TRUE, TRUE), c("role_rb_int", TRUE, TRUE))) {
  RULE <- if (grepl("role", cfg[1])) "role" else "inj"; RB_REL <- cfg[1] == "role_rb_int"; RT <- role_tab()
  cat("running", cfg[1], "\n"); V[[cfg[1]]] <- run_variant(as.logical(cfg[2]), as.logical(cfg[3])) }
RB_REL <- FALSE; RT <- role_tab(); RULE <- "role"; rr <- seas_st %>% filter(st == "Part") %>% left_join(seasP %>% select(player_id, season, pos), by = c("player_id", "season")) %>%
  left_join(rep_season, by = c("season", "pos")) %>% mutate(lab = lab_part(st, season, player_id, ppg, rep_line))
cat("role rule: share of Part seasons labelled star (2012+ / before):", round(mean(rr$lab[rr$season >= 2012] == "PartI"), 3), round(mean(rr$lab[rr$season < 2012] == "PartI"), 3), "\n")
# what happens next season to each Part type (all positions): the point of the split
nxt <- rr %>% left_join(seas_st %>% transmute(player_id, season = season - 1L, nx = st), by = c("player_id", "season")) %>% mutate(nx = coalesce(nx, "Out")) %>%
  filter(season <= 2024) %>% count(lab, nx) %>% group_by(lab) %>% mutate(share = round(n / sum(n), 3))
RULE <- "inj"; ri <- rr %>% mutate(lab = lab_part(st, season, player_id, ppg, rep_line)) %>% left_join(seas_st %>% transmute(player_id, season = season - 1L, nx = st), by = c("player_id", "season")) %>%
  mutate(nx = coalesce(nx, "Out")) %>% filter(season <= 2024) %>% count(lab, nx) %>% group_by(lab) %>% mutate(share = round(n / sum(n), 3))
nxt <- bind_rows(nxt %>% mutate(rule = "role"), ri %>% mutate(rule = "injury report")); print(as.data.frame(nxt)); write.csv(nxt, file.path(OUT, "ms4_part_next_state.csv"), row.names = FALSE)
# RB split-backfield check: part-season RBs, next season by label, fixed 60% vs team-relative rule
rbx <- bind_rows(lapply(c(FALSE, TRUE), function(rel) { RB_REL <<- rel; RT <<- role_tab(); RULE <<- "role"
  rr %>% filter(pos == "RB") %>% mutate(lab = lab_part(st, season, player_id, ppg, rep_line)) %>%
    left_join(seas_st %>% transmute(player_id, season = season - 1L, nx = st), by = c("player_id", "season")) %>% mutate(nx = coalesce(nx, "Out")) %>%
    filter(season <= 2024, season >= 2012) %>% group_by(lab) %>% summarise(n = n(), start_next = round(mean(nx == "Start"), 3), out_next = round(mean(nx == "Out"), 3), .groups = "drop") %>%
    mutate(rule = if (rel) "RB team-relative (40% or lead back)" else "fixed 60% snaps") }))
RB_REL <- FALSE; RT <- role_tab(); RULE <- "inj"; print(rbx); write.csv(rbx, file.path(OUT, "ms4_rb_split_backfield.csv"), row.names = FALSE)
stopifnot(isTRUE(all.equal(V$none$bt$pred, runs$ms_h$pred)))   # control reproduces ms_01's health chain

sm3 <- function(b) b %>% summarise(n = n(), spearman = cor(pred, actual, method = "spearman"), pred_over_actual = sum(pred) / sum(actual), rmse = sqrt(mean((pred - actual)^2)), .groups = "drop")
tab <- bind_rows(lapply(c(list(live = list(bt = BT_live)), V) %>% names(), function(nm) { b <- if (nm == "live") BT_live else V[[nm]]$bt
  bind_rows(b %>% mutate(group = "all") %>% group_by(group) %>% sm3(), b %>% group_by(group = pos) %>% sm3(),
            b %>% filter(cppg >= rep_ppg) %>% mutate(group = "cppg above line") %>% group_by(group) %>% sm3()) %>% mutate(variant = nm) })) %>%
  mutate(across(where(is.double), ~ round(.x, 3)))
# hurt-star group: under half the team's games by week 9, 2+ injury weeks, credible PPG at or above the line
hs <- BT_live$n_cur <= 4 & V$inj$bt$inj0 >= 2 & BT_live$cppg >= BT_live$rep_ppg
cat("hurt-star backtest players:", sum(hs), "\n")
hst <- bind_rows(lapply(c("live", names(V)), function(nm) { b <- if (nm == "live") BT_live else V[[nm]]$bt
  b[hs, ] %>% summarise(n = n(), pred_over_actual = sum(pred) / sum(actual), mean_pred = mean(pred), mean_actual = mean(actual)) %>% mutate(variant = nm) }))
# still playing next 1-5 seasons for hurt stars: predicted vs actual
hsp <- bind_rows(lapply(1:5, function(t) data.frame(t = t, actual = mean(BT_live$AG[hs, t] > 0), live = mean(BT_live$S[hs, t]),
  none = mean(V$none$bt$play[hs, t]), inj = mean(V$inj$bt$play[hs, t]), int = mean(V$int$bt$play[hs, t]), both = mean(V$both$bt$play[hs, t]),
  role = mean(V$role$bt$play[hs, t]), role_int = mean(V$role_int$bt$play[hs, t]), role_rb_int = mean(V$role_rb_int$bt$play[hs, t]))))
options(width = 200); print(as.data.frame(tab)); print(hst); print(round(hsp, 3))
write.csv(tab, file.path(OUT, "ms4_backtest.csv"), row.names = FALSE); write.csv(hst, file.path(OUT, "ms4_hurt_stars_value.csv"), row.names = FALSE)
write.csv(round(hsp, 3), file.path(OUT, "ms4_hurt_stars_play.csv"), row.names = FALSE)
set.seed(2026); a <- BT_live; idx <- split(seq_len(nrow(a)), a$player_id); bo <- list()
for (nm in c("inj", "int", "both", "role", "role_int", "role_rb_int")) { b <- V[[nm]]$bt; c0 <- V$none$bt
  st <- function(r) c(vs_live_spearman = cor(b$pred[r], b$actual[r], method = "spearman") - cor(a$pred[r], a$actual[r], method = "spearman"),
                      vs_live_rmse = sqrt(mean((b$pred[r] - b$actual[r])^2)) - sqrt(mean((a$pred[r] - a$actual[r])^2)),
                      vs_chain_rmse = sqrt(mean((b$pred[r] - b$actual[r])^2)) - sqrt(mean((c0$pred[r] - c0$actual[r])^2)))
  pt <- st(seq_len(nrow(a))); bd <- t(replicate(1000, st(unlist(idx[sample(names(idx), replace = TRUE)], use.names = FALSE))))
  bo[[nm]] <- data.frame(variant = nm, metric = names(pt), diff = round(pt, 4), lo = round(apply(bd, 2, quantile, .025), 4), hi = round(apply(bd, 2, quantile, .975), 4)) }
bo <- bind_rows(bo); print(bo); write.csv(bo, file.path(OUT, "ms4_boot.csv"), row.names = FALSE)
# 2026 board: live vs each variant, 100k scale
k <- function(x) round(100000 * pmax(x, 0) / anchor_top(x, ANCHOR_C["dynasty"]))
prl <- project(d26 %>% mutate(rate_cur = pmin(n_cur / pmax(tg_cur, 1), 1)), F <- fix_sig(fit_future(2024)), SD0)
b26 <- data.frame(name = d26$name, pos = d26$pos, team = d26$team, age = round(d26$age, 1), n_cur = d26$n_cur, inj_weeks = V$inj$inj26,
                  k_live = k(prl$value), k_chain = k(V$none$v26), k_inj = k(V$inj$v26), k_int = k(V$int$v26), k_both = k(V$both$v26), k_role = k(V$role$v26), k_role_int = k(V$role_int$v26), k_role_rb_int = k(V$role_rb_int$v26),
                  play27_live = round(prl$S[, 2], 3), play27_chain = round(V$none$play26[, 1], 3), play27_inj = round(V$inj$play26[, 1], 3), play27_int = round(V$int$play26[, 1], 3), play27_role = round(V$role$play26[, 1], 3)) %>%
  arrange(desc(k_live)) %>% mutate(rank_live = row_number())
write.csv(b26, file.path(OUT, "ms4_2026_board.csv"), row.names = FALSE)
print(b26 %>% filter(name %in% c("De'Von Achane", "Davante Adams", "Christian McCaffrey", "Daniel Jones", "Kirk Cousins")))
print(b26 %>% filter(rank_live <= 150, inj_weeks >= 2, n_cur / 11 < 0.5) %>% head(20))
bm <- b26 %>% filter(rank_live <= 150) %>% summarise(across(starts_with("k_"), ~ median(.x / k_live - 1) * 100)); print(round(bm, 2))
cat("done\n")
