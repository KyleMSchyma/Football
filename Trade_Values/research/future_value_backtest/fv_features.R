# Shared season table + inputs for fv_02 (challenger) and fv_03 (hybrid). Needs CACHE, POS, TIER defined by the caller.
# ---------- season table 2006-2026 ----------
get <- function(f, url) { p <- file.path(CACHE, f); if (!file.exists(p)) download.file(url, p, quiet = TRUE); p }
cols <- c("player_id", "position", "season", "week", "season_type", "team", "attempts", "carries", "targets", "fantasy_points_ppr")
wk <- bind_rows(lapply(2006:2026, function(y) read.csv(get(sprintf("stats_player_week_%d.csv", y),
  sprintf("https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_%d.csv", y)))[, cols])) %>%
  filter(season_type == "REG") %>% mutate(across(c(attempts, carries, targets, fantasy_points_ppr), ~ coalesce(as.numeric(.x), 0)))
tm <- wk %>% group_by(season, week, team) %>% summarise(t_att = sum(attempts), t_opp = sum(targets + carries), .groups = "drop")
wk <- wk %>% left_join(tm, by = c("season", "week", "team"))
LAST <- max(wk$season)
pl <- read.csv(get("players.csv", "https://github.com/nflverse/nflverse-data/releases/download/players/players.csv")) %>%
  transmute(player_id = gsis_id, birth = as.Date(birth_date), rookie = rookie_season, pick = draft_pick, ppos = position)
st <- wk %>% group_by(player_id, season) %>%
  summarise(pos = names(which.max(table(position))), g = n_distinct(week), pts = sum(fantasy_points_ppr),
            opp = sum(targets + carries) / pmax(sum(t_opp), 1), atts = sum(attempts) / pmax(sum(t_att), 1), .groups = "drop") %>%
  mutate(ppg = pts / g, len = ifelse(season >= 2021, 17, 16), gsh = pmin(g / len, 1))
# tier finish each season (by total points at the position, every player who played)
st <- st %>% filter(pos %in% POS) %>% group_by(season, pos) %>% mutate(rk = rank(-pts, ties.method = "first")) %>% ungroup() %>%
  mutate(tier = mapply(function(r, p) sum(r > TIER[[p]]), rk, pos))         # 0 Elite .. 3 Bench
lag_of <- function(k) st %>% transmute(player_id, season = season + k, !!paste0("ppg_l", k) := ppg, !!paste0("gsh_l", k) := gsh)
X <- st %>% left_join(lag_of(1), by = c("player_id", "season")) %>% left_join(lag_of(2), by = c("player_id", "season")) %>%
  left_join(pl, by = "player_id") %>%
  mutate(age = as.numeric(as.Date(paste0(season, "-09-01")) - birth) / 365.25,
         exp = pmax(season - coalesce(rookie, season), 0), undrafted = as.integer(is.na(pick)), lpick = log(coalesce(pick, 260)),
         has_l1 = as.integer(!is.na(ppg_l1)), ppg_l1 = coalesce(ppg_l1, 0), gsh_l1 = coalesce(gsh_l1, 0),
         has_l2 = as.integer(!is.na(ppg_l2)), ppg_l2 = coalesce(ppg_l2, 0), use = ifelse(pos == "QB", atts, opp), early = as.integer(exp <= 2)) %>%
  filter(!is.na(age))
# outcome for season Y + t
fut <- function(t) st %>% transmute(player_id, season = season - t, f_g = g, f_ppg = ppg, f_tier = tier)

form <- f_tier ~ ppg + gsh + ppg_l1 + gsh_l1 + has_l1 + ppg_l2 + has_l2 + use + ns(age, 3) + pmin(exp, 4) + lpick + undrafted + lpick:early
fit_one <- function(tr) { tr$f_tier <- factor(tr$f_tier, levels = 0:3, ordered = TRUE)
  m <- tryCatch(polr(form, data = tr, Hess = FALSE, method = "logistic"), error = function(e) NULL)
  if (is.null(m)) m <- tryCatch(polr(update(form, . ~ . - ns(age, 3) + age + I(age^2)), data = tr, Hess = FALSE), error = function(e) NULL); m }

