# Step 5: charts for the scoring-format research. Run: Rscript sf_05_charts.R
SF_DIR <- getwd(); source("sf_common.R"); suppressMessages(library(ggplot2))
th <- theme_minimal(base_size = 12) + theme(plot.title = element_text(face = "bold"), panel.grid.minor = element_blank(), legend.position = "bottom")
LAB <- c(HALF4 = "Half PPR", STD4 = "Standard (0 PPR)", PPR6 = "6-pt pass TD", HALF6 = "Half PPR + 6-pt\n(Lampoons)", DCONF = "Confederates\n(half, 6-pt, TE+, 1st downs)")
pos_cols <- c(QB = "#0072B2", RB = "#009E73", WR = "#E69F00", TE = "#CC79A7")

# fig 0: concept - season ranks under full PPR vs half PPR (all player-seasons with a top-60 finish), 2010-2025
s <- season_components()
r <- bind_rows(lapply(c("PPR4", "HALF4", "PPR6"), function(S) score_seasons(s, SETUPS[[S]]) %>% filter(position %in% POSITIONS) %>%
  group_by(season, position) %>% mutate(rk = rank(-pts, ties.method = "min")) %>% ungroup() %>% transmute(player_id, season, position, S = S, rk)))
w <- r %>% pivot_wider(names_from = S, values_from = rk) %>% mutate(alt = ifelse(position == "QB", PPR6, HALF4)) %>% filter(PPR4 <= 48 | alt <= 48)
cut_line <- data.frame(position = POSITIONS, c1 = sapply(TIERS, `[`, 1), c3 = sapply(TIERS, `[`, 3))
rho <- w %>% group_by(position) %>% summarize(rho = cor(PPR4, alt, method = "spearman"), .groups = "drop") %>% mutate(lab = sprintf("Spearman %.3f", rho))
g0 <- ggplot(w, aes(PPR4, alt, colour = position)) + geom_abline(colour = "grey50") + geom_point(alpha = .35, size = 1.2) +
  geom_vline(data = cut_line, aes(xintercept = c3), linetype = 2, colour = "grey40") + geom_hline(data = cut_line, aes(yintercept = c3), linetype = 2, colour = "grey40") +
  geom_text(data = rho, aes(x = 5, y = 46, label = lab), hjust = 0, colour = "black", size = 3.6) +
  facet_wrap(~ factor(position, POSITIONS), nrow = 1) + scale_colour_manual(values = pos_cols, guide = "none") + coord_cartesian(xlim = c(1, 48), ylim = c(1, 48)) +
  labs(title = "Scoring changes barely reshuffle a season's position ranks", subtitle = "Every NFL season 2010-2025, rank within position. x = full PPR, 4-pt pass TD (live). y = half PPR (RB/WR/TE) or 6-pt pass TD (QB).\nDashed lines = last tier cut (QB/RB 24, WR 36, TE 18). Points off the diagonal near a dashed line are the only ones that can change tier.",
       x = "Rank, full PPR 4-pt (live)", y = "Rank, alternative scoring") + th
ggsave("sf_fig0_season_ranks.png", g0, width = 13, height = 4.6, dpi = 150)

# fig 1: drafted players whose tier changes
ch <- read.csv("out/sf_tier_changes.csv") %>% filter(set == "post")
g1 <- ggplot(ch, aes(factor(LAB[setup], LAB), changed, fill = factor(pos, POSITIONS))) + geom_col(position = position_dodge(.85), width = .8) +
  geom_text(aes(label = sprintf("%d of %d", changed, n)), position = position_dodge(.85), vjust = -.3, size = 2.7) +
  scale_fill_manual(values = pos_cols, name = NULL) +
  labs(title = "How many drafted players (2010-2023) would land in a different tier", subtitle = "Compared with the live tiers (full PPR, 4-pt pass TD). Tiers = best finish in NFL years 1-3: QB/RB 8/16/24, WR 12/24/36, TE 6/12/18.",
       x = NULL, y = "Players changing tier") + th
ggsave("sf_fig1_tier_changes.png", g1, width = 11, height = 5.2, dpi = 150)

# fig 2: transition heatmaps (post, half PPR and 6-pt)
tr <- read.csv("out/sf_transitions.csv") %>% filter(set == "post", (setup == "HALF4" & pos != "QB") | (setup == "PPR6" & pos == "QB")) %>%
  mutate(panel = paste0(pos, ifelse(pos == "QB", ": 6-pt pass TD", ": half PPR")), from = factor(from), to = factor(to))
g2 <- ggplot(tr, aes(from, to, fill = n)) + geom_tile(colour = "white") + geom_text(aes(label = n, colour = from != to), size = 3.6) +
  scale_colour_manual(values = c(`FALSE` = "grey20", `TRUE` = "#D55E00"), guide = "none") + scale_fill_gradient(low = "#F2F2F2", high = "#56B4E9", trans = "sqrt", guide = "none") +
  facet_wrap(~ factor(panel, unique(panel[order(match(pos, POSITIONS))])), nrow = 1) + scale_y_discrete(limits = rev) +
  labs(title = "Tier moves are one step, and only near a cut line", subtitle = "Drafted players 2010-2023. Tier 1 = top, 4 = miss. Orange numbers = players who move.",
       x = "Live tier (full PPR, 4-pt)", y = "Tier under the other scoring") + th
ggsave("sf_fig2_transitions.png", g2, width = 12, height = 3.9, dpi = 150)

# fig 3: refit vs keep, Brier bootstrap
b <- read.csv("out/sf_boot.csv") %>% filter(setup != "STD4") %>% mutate(setlab = ifelse(set == "pre", "Pre-draft", "Post-draft"), lab = LAB[setup])
g3 <- ggplot(b %>% filter(metric == "Brier (refit - keep)", pos != "All"), aes(diff, factor(pos, rev(POSITIONS)), colour = verdict, shape = scheme)) +
  geom_vline(xintercept = 0, colour = "grey40") + geom_pointrange(aes(xmin = lo, xmax = hi), position = position_dodge(.6), size = .3) +
  facet_grid(setlab ~ factor(lab, LAB)) + scale_colour_manual(values = c(tie = "grey45", `refit better` = "#009E73", `refit worse` = "#D55E00"), name = NULL) +
  labs(title = "A separate model per scoring setup does not predict that setup's tiers better", subtitle = "Mean Brier score over the 3 tier rungs, refit on the setup's own tiers minus the live model, both scored on the setup's tiers.\nLeft of 0 = separate model better. 95% bootstrap intervals; rolling = test 2016-23 on classes 3+ years older, LOCO = leave one class out.",
       x = "Brier difference (refit - keep)", y = NULL, shape = NULL) + th + theme(axis.text.x = element_text(size = 8))
ggsave("sf_fig3_brier_refit_vs_keep.png", g3, width = 13, height = 6, dpi = 150)

# fig 4: Spearman with the setup's 3-year points
m <- read.csv("out/sf_metrics.csv") %>% filter(pos != "All", setup != "STD4") %>% mutate(setlab = ifelse(set == "pre", "Pre-draft", "Post-draft"), lab = LAB[setup])
g4 <- ggplot(m %>% filter(scheme == "LOCO"), aes(rho_pts, factor(pos, rev(POSITIONS)), colour = model)) + geom_point(size = 2.4, alpha = .85) +
  facet_grid(setlab ~ factor(lab, LAB)) + scale_colour_manual(values = c(keep = "#0072B2", refit = "#E69F00"), labels = c(keep = "Live model (full PPR)", refit = "Separate model for this scoring"), name = NULL) +
  labs(title = "Ranking accuracy is the same either way", subtitle = "Spearman correlation of each model's tier score with 3-year fantasy points under that scoring (leave-one-class-out, 2010-2023).",
       x = "Spearman with 3-year points", y = NULL) + th
ggsave("sf_fig4_spearman.png", g4, width = 13, height = 5.5, dpi = 150)

# fig 5: 2027 board ranks, live-scoring model vs separate model
bd <- read.csv("out/sf_board2027.csv") %>% mutate(alt = ifelse(pos == "QB", rank_PPR6, rank_HALF4)) %>% filter(rank_PPR4 <= 36)
g5 <- ggplot(bd, aes(rank_PPR4, alt, colour = pos)) + geom_abline(colour = "grey50") + geom_point(size = 1.8, alpha = .8) +
  facet_wrap(~ factor(pos, POSITIONS), nrow = 1) + scale_colour_manual(values = pos_cols, guide = "none") +
  labs(title = "2027 pre-draft board: a separate scoring model would move a few prospects a few spots", subtitle = "Top 36 per position by the full-PPR model (elastic-net stand-in for the live recipe). y = rank if trained on half PPR (RB/WR/TE) or 6-pt pass TD (QB).",
       x = "Rank, full-PPR model", y = "Rank, separate model") + th
ggsave("sf_fig5_board2027.png", g5, width = 13, height = 4.4, dpi = 150)
cat("charts written\n")
