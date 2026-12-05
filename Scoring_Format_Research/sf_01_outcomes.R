# =============================================================================
# Step 1: re-derive the outcome tiers under each scoring setup and count who changes tier.
#   post = drafted QB/RB/WR/TE 2010-2023 (position model tables); pre = pre-draft pool (drafted + UDFA + never-NFL)
# Writes out/sf_outcomes_{post,pre}.csv (tier and 3-yr points per setup), out/sf_tier_changes.csv,
# out/sf_transitions.csv, out/sf_check_live.csv.   Run: Rscript sf_01_outcomes.R
# =============================================================================
SF_DIR <- getwd(); source("sf_common.R"); ROOT <- normalizePath("..")
dir.create("out", showWarnings = FALSE)
s <- season_components()

# ---- post-draft people (drafted players) and the live stored tiers ----
post <- bind_rows(lapply(POSITIONS, function(P) {
  t <- readRDS(file.path(ROOT, paste0(P, "_Model"), paste0(tolower(P), "_model_table.rds")))
  if (P == "WR") t <- t %>% left_join(read.csv(file.path(ROOT, "WR_Model/phase5_finish_targets.csv")) %>%
                                        select(draft_season, pick, finish_y1, finish_y2, finish_y3, finish_sum_3yr), by = c("draft_season", "pick")) %>%
      mutate(best_finish_3yr = ifelse(is.na(finish_sum_3yr), NA, pmin(finish_y1, finish_y2, finish_y3)))
  t %>% transmute(set = "post", pos = P, class = as.integer(draft_season), pick, gsis_id, name = pfr_player_name,
                  live_best = best_finish_3yr, nfl_linked = 1L)
})) %>% filter(class <= 2023)
pool <- readRDS(file.path(ROOT, "PreDraft_Model/pd_pool.rds")) %>% filter(outcome_known, class <= 2023)
pre <- pool %>% transmute(set = "pre", pos = position, class = as.integer(class), pick, gsis_id, name, live_tier = tier,
                          nfl_linked = as.integer(coalesce(nfl_linked, 0)), athlete_id)
people <- bind_rows(post %>% select(gsis_id, class, pos), pre %>% filter(nfl_linked == 1, !is.na(gsis_id)) %>% select(gsis_id, class, pos))

res <- list()
for (S in names(SETUPS)) {
  o <- outcomes_for(people, s, SETUPS[[S]]) %>% rename(!!paste0("best_", S) := best, !!paste0("pts_", S) := pts3) %>% select(-n_obs)
  res[[S]] <- o
}
O <- Reduce(function(a, b) full_join(a, b, by = c("gsis_id", "class", "pos")), res)
post <- post %>% left_join(O, by = c("gsis_id", "class", "pos"))
pre  <- pre %>% left_join(O, by = c("gsis_id", "class", "pos"))
for (S in names(SETUPS)) {
  b <- paste0("best_", S); p <- paste0("pts_", S)
  pre[[b]] <- ifelse(pre$nfl_linked == 1 & !is.na(pre$gsis_id), pre[[b]], 999)
  pre[[b]][is.na(pre[[b]])] <- 999                                        # linked but never ranked at the position = miss
  pre[[p]] <- ifelse(is.na(pre[[p]]), 0, pre[[p]])
  post[[paste0("tier_", S)]] <- tier_of(post[[b]], post$pos); pre[[paste0("tier_", S)]] <- tier_of(pre[[b]], pre$pos)
}
post <- post %>% filter(!is.na(tier_PPR4)); post$live_tier <- tier_of(post$live_best, post$pos)
write.csv(post, "out/sf_outcomes_post.csv", row.names = FALSE); write.csv(pre, "out/sf_outcomes_pre.csv", row.names = FALSE)

# ---- check: does the rebuilt full-PPR baseline match the live stored tiers? ----
chk <- bind_rows(post %>% filter(!is.na(live_tier)) %>% group_by(set, pos) %>% summarize(n = n(), same_tier = mean(live_tier == tier_PPR4), .groups = "drop"),
                 pre %>% group_by(set, pos) %>% summarize(n = n(), same_tier = mean(live_tier == tier_PPR4), .groups = "drop"))
print(as.data.frame(chk)); write.csv(chk, "out/sf_check_live.csv", row.names = FALSE)

# ---- tier changes vs the full-PPR 4-pt baseline ----
ch <- list(); tr <- list()
for (d in list(post, pre)) for (S in setdiff(names(SETUPS), "PPR4")) {
  a <- d$tier_PPR4; b <- d[[paste0("tier_", S)]]
  ch[[length(ch) + 1]] <- d %>% mutate(a = a, b = b) %>% group_by(set, pos) %>%
    summarize(setup = S, n = n(), hits_any_base = sum(a <= 3), hits_any_setup = sum(b <= 3), changed = sum(a != b), up = sum(b < a), down = sum(b > a),
              changed_hitters = sum(a != b & pmin(a, b) <= 3), top_in = sum(b == 1 & a != 1), top_out = sum(a == 1 & b != 1), .groups = "drop") %>%
    mutate(pct_changed = changed / n, pct_of_hitters = changed_hitters / pmax(1, sum(hits_any_base)))
  tr[[length(tr) + 1]] <- d %>% mutate(from = a, to = b) %>% count(set, pos, from, to) %>% mutate(setup = S)
}
CH <- bind_rows(ch); TR <- bind_rows(tr)
write.csv(CH, "out/sf_tier_changes.csv", row.names = FALSE); write.csv(TR, "out/sf_transitions.csv", row.names = FALSE)
options(width = 220); print(as.data.frame(CH %>% filter(set == "post") %>% select(pos, setup, n, hits_any_base, changed, up, down, top_in, top_out)))
# named movers (drafted players) for the report
mv <- post %>% select(pos, class, pick, name, starts_with("tier_")) %>%
  filter(if_any(starts_with("tier_") & !matches("PPR4"), ~ .x != tier_PPR4)) %>% arrange(pos, class, pick)
write.csv(mv, "out/sf_movers_post.csv", row.names = FALSE); cat("drafted players who change tier in at least one setup:", nrow(mv), "\n")
