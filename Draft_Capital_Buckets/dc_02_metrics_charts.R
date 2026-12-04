# =============================================================================
# Draft-capital buckets: metrics, paired bootstrap vs log(pick), in-sample GLM checks (AIC/BIC, LRT, GAM shape) and charts.
# Reads dc_preds_<POS>.csv / dc_cuts_<POS>.csv from dc_01. Run from this folder: Rscript dc_02_metrics_charts.R
# Metrics (all on held-out classes): log loss of P(top), P(top two), P(any) rungs (probabilities clipped to [0.001, 0.999])
# and their mean; ranked probability score (RPS) of the 4-level ladder; AUC per rung; F1 on any tier when each class flags
# as many players as the model expects (A125; ties inside a bucket broken at random, seeded); Spearman of the tier score
# (P top + P top two + P any) with 3-year fantasy points; calibration-in-the-large and slope on P(any).
# Paired bootstrap: players resampled 2000 times (seed 2026), difference encoding minus log(pick); interval excluding 0 = real.
# =============================================================================
source("dc_common.R"); suppressMessages({ library(ggplot2); library(tidyr); library(mgcv) })
POSS <- c("QB", "RB", "WR", "TE"); ENC <- c("log", "round", "fixed", "tree", "log+fixed", "log+tree", "spline")
R <- bind_rows(lapply(POSS, function(p) read.csv(sprintf("dc_preds_%s.csv", p)))) %>%
  mutate(y1 = as.integer(tier == 1), y2 = as.integer(tier <= 2), y3 = as.integer(tier <= 3), score = q1 + q2 + q3, enc = factor(enc, ENC), pos = factor(pos, POSS))
CU <- bind_rows(lapply(POSS, function(p) read.csv(sprintf("dc_cuts_%s.csv", p))))
cl <- function(p) pmin(pmax(p, .001), .999); ll <- function(p, y) -mean(y * log(cl(p)) + (1 - y) * log(1 - cl(p)))
fauc <- function(y, p) { n1 <- sum(y); n0 <- length(y) - n1; if (!n1 || !n0) return(NA); (sum(rank(p)[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0) }
rps <- function(d) mean(((d$q1 - d$y1)^2 + (d$q2 - d$y2)^2 + (d$q3 - d$y3)^2) / 3)
f1_flag <- function(d) { set.seed(2026)
  fl <- d %>% group_by(class) %>% mutate(k = round(sum(q3)), r = rank(-q3 + runif(n()) * 1e-9, ties.method = "random"), flag = as.integer(r <= k)) %>% ungroup()
  tp <- sum(fl$flag & fl$y3); pr <- tp / max(1, sum(fl$flag)); se <- tp / max(1, sum(fl$y3)); ifelse(pr + se > 0, 2 * pr * se / (pr + se), 0) }
calib <- function(d) { g <- tryCatch(glm(d$y3 ~ qlogis(cl(d$q3)), family = binomial), error = function(e) NULL)
  c(citl = mean(d$q3) - mean(d$y3), slope = if (is.null(g)) NA else unname(coef(g)[2])) }
met1 <- function(d) { cb <- calib(d)
  data.frame(n = nrow(d), LL_top = ll(d$q1, d$y1), LL_top2 = ll(d$q2, d$y2), LL_any = ll(d$q3, d$y3),
             LL_mean = (ll(d$q1, d$y1) + ll(d$q2, d$y2) + ll(d$q3, d$y3)) / 3, Brier_any = mean((d$q3 - d$y3)^2), RPS = rps(d),
             AUC_top = fauc(d$y1, d$q1), AUC_top2 = fauc(d$y2, d$q2), AUC_any = fauc(d$y3, d$q3), F1_any = f1_flag(d),
             Spearman_pts = cor(d$score, d$pts, method = "spearman"), calib_in_large = cb[["citl"]], calib_slope = cb[["slope"]]) }
MET <- R %>% group_by(scheme, family, pos, enc) %>% group_modify(~ met1(.x)) %>% ungroup()
write.csv(MET %>% mutate(across(where(is.double), ~ round(.x, 4))), "dc_metrics.csv", row.names = FALSE)
options(width = 220)
for (s in c("rolling", "loco")) for (f in c("pickonly", "full")) {
  cat("\n=====", s, "/", f, "=====\n"); print(as.data.frame(MET %>% filter(scheme == s, family == f) %>% select(-scheme, -family) %>% mutate(across(where(is.double), ~ round(.x, 3)))), row.names = FALSE) }

# --- paired bootstrap vs log(pick) -------------------------------------------------------------
set.seed(2026); BT <- list()
for (s in c("rolling", "loco")) for (f in c("pickonly", "full")) for (p in POSS) {
  W <- R %>% filter(scheme == s, family == f, pos == p) %>% arrange(class, pick, enc)
  base <- W %>% filter(enc == "log"); n <- nrow(base); idx <- replicate(2000, sample.int(n, replace = TRUE), simplify = FALSE)
  st <- function(d, i) { d <- d[i, ]; c(LL_mean = (ll(d$q1, d$y1) + ll(d$q2, d$y2) + ll(d$q3, d$y3)) / 3, RPS = rps(d), AUC_any = fauc(d$y3, d$q3),
                                         Spearman_pts = cor(d$score, d$pts, method = "spearman")) }
  for (e in setdiff(ENC, "log")) { d <- W %>% filter(enc == e); stopifnot(all(d$pick == base$pick))
    pt <- st(d, seq_len(n)) - st(base, seq_len(n)); bd <- t(sapply(idx, function(i) st(d, i) - st(base, i)))
    BT[[length(BT) + 1]] <- data.frame(scheme = s, family = f, pos = p, enc = e, metric = names(pt), diff = pt,
                                       lo = apply(bd, 2, quantile, .025, na.rm = TRUE), hi = apply(bd, 2, quantile, .975, na.rm = TRUE)) } }
BT <- bind_rows(BT) %>% mutate(better_if = ifelse(metric %in% c("LL_mean", "RPS"), "lower", "higher"),
  verdict = case_when(better_if == "lower" & hi < 0 ~ "better", better_if == "lower" & lo > 0 ~ "worse",
                      better_if == "higher" & lo > 0 ~ "better", better_if == "higher" & hi < 0 ~ "worse", TRUE ~ "tie"))
write.csv(BT %>% mutate(across(c(diff, lo, hi), ~ round(.x, 4))), "dc_bootstrap.csv", row.names = FALSE)
cat("\n===== verdict counts vs log(pick) (bootstrap 95%) =====\n")
print(as.data.frame(BT %>% count(scheme, family, enc, verdict) %>% pivot_wider(names_from = verdict, values_from = n, values_fill = 0)), row.names = FALSE)
cat("\n===== rolling, mean log loss diff vs log(pick) (negative = encoding better) =====\n")
print(as.data.frame(BT %>% filter(metric == "LL_mean") %>% mutate(txt = sprintf("%+.4f [%+.4f,%+.4f] %s", diff, lo, hi, verdict)) %>%
  select(scheme, family, pos, enc, txt) %>% pivot_wider(names_from = pos, values_from = txt)), row.names = FALSE)

# --- in-sample course checks on all 2010-2023 drafted players (pick-only ordinal logit) -------------------------------
ALL <- bind_rows(lapply(POSS, function(p) load_pos(p)$train %>% transmute(pos = p, class = draft_season, pick, round, tier)))
src1 <- readLines("dc_01_bucket_experiment.R"); eval(parse(text = src1[grep("^tree_cuts", src1):(grep("^pick_only", src1) - 1)]))
IS <- list(); CURV <- list(); grid <- data.frame(pick = 1:260, round = pmin(7, 1 + (1:260 - 1) %/% 32), tier = 1L)
for (p in POSS) { d <- ALL %>% filter(pos == p); y <- factor(d$tier, levels = 1:4, ordered = TRUE)
  fits <- list()
  for (e in ENC) { cm <- cap_mats(e, d, grid); f <- polr(y ~ ., data = data.frame(y = y, cm$tr), Hess = TRUE); fits[[e]] <- f
    pr <- matrix(predict(f, data.frame(cm$te), type = "probs"), ncol = 4)
    CURV[[length(CURV) + 1]] <- data.frame(pos = p, enc = e, pick = grid$pick, p_top = pr[, 1], p_any = pr[, 1] + pr[, 2] + pr[, 3])
    IS[[length(IS) + 1]] <- data.frame(pos = p, enc = e, n_par = length(coef(f)) + 3, logLik = as.numeric(logLik(f)), AIC = AIC(f), BIC = BIC(f),
                                       cuts = paste(cm$cuts, collapse = " | ")) }
  lrt <- function(a, b) anova(fits[[a]], fits[[b]])$`Pr(Chi)`[2]
  IS[[length(IS)]]$note <- NA
  cat(sprintf("\n%s LRT p-values: log -> log+fixed %.3f | log -> log+tree %.3f | log -> spline %.3f\n", p, lrt("log", "log+fixed"), lrt("log", "log+tree"), lrt("log", "spline")))
  for (k in c(1, 3)) { g <- gam(as.integer(d$tier <= k) ~ s(log(pick), k = 6), family = binomial, data = d, method = "REML")
    CURV[[length(CURV) + 1]] <- data.frame(pos = p, enc = "GAM smooth", pick = grid$pick, p_top = NA, p_any = NA) %>%
      { .[[if (k == 1) "p_top" else "p_any"]] <- as.numeric(predict(g, grid, type = "response")); . }
    cat(sprintf("%s GAM edf for log(pick), %s: %.2f (1 = straight line on the logit scale)\n", p, if (k == 1) "top tier" else "any tier", sum(g$edf[-1]))) } }
IS <- bind_rows(IS) %>% group_by(pos) %>% mutate(dAIC = AIC - AIC[enc == "log"], dBIC = BIC - BIC[enc == "log"]) %>% ungroup()
write.csv(IS %>% select(-note) %>% mutate(across(where(is.double), ~ round(.x, 2))), "dc_insample_aic.csv", row.names = FALSE)
cat("\n===== In-sample AIC/BIC, pick-only ordinal logit, 2010-2023 (d = vs log(pick); negative = better) =====\n")
print(as.data.frame(IS %>% select(pos, enc, n_par, logLik, AIC, dAIC, BIC, dBIC, cuts) %>% mutate(across(where(is.double), ~ round(.x, 1)))), row.names = FALSE)
CURV <- bind_rows(CURV); CURV <- CURV %>% group_by(pos, enc, pick) %>% summarize(p_top = max(p_top, na.rm = TRUE), p_any = max(p_any, na.rm = TRUE), .groups = "drop")

# --- charts -------------------------------------------------------------------------------------
cols <- c(log = "#1b5e9e", round = "#e08a1e", fixed = "#c23b3b", tree = "#7a4fb5", "log+fixed" = "#d16ba5", "log+tree" = "#8c6d31", spline = "#2a9d8f", "GAM smooth" = "black")
obs <- ALL %>% mutate(bin = cut(pick, c(0, 12, 32, 64, 100, 140, 180, 220, 262))) %>% group_by(pos, bin) %>%
  summarize(pick = mean(pick), n = n(), p_any = mean(tier <= 3), p_top = mean(tier == 1), .groups = "drop") %>% mutate(pos = factor(pos, POSS))
cl2 <- CURV %>% mutate(pos = factor(pos, POSS)) %>% pivot_longer(c(p_top, p_any), names_to = "rung") %>% filter(is.finite(value)) %>%
  mutate(rung = factor(ifelse(rung == "p_top", "P(top tier)", "P(any tier)"), c("P(any tier)", "P(top tier)")))
ob2 <- obs %>% pivot_longer(c(p_top, p_any), names_to = "rung") %>% mutate(rung = factor(ifelse(rung == "p_top", "P(top tier)", "P(any tier)"), c("P(any tier)", "P(top tier)")))
g1 <- ggplot(cl2, aes(pick, value, colour = enc)) + geom_line(aes(linetype = enc == "GAM smooth"), linewidth = .7) +
  geom_point(data = ob2, aes(pick, value, size = n), inherit.aes = FALSE, colour = "grey35", alpha = .6) +
  facet_grid(rung ~ pos, scales = "free_y") + scale_colour_manual(values = cols, name = "draft-capital encoding") + scale_linetype_manual(values = c(1, 2), guide = "none") +
  scale_size_area(max_size = 4, name = "players in pick bin") + labs(x = "draft pick", y = "probability", title = "How each draft-capital encoding draws the pick-to-hit curve (pick-only ordinal logit, all 2010-2023)",
  subtitle = "Grey dots = actual hit rate in pick bins 1-12, 13-32, 33-64, 65-100, 101-140, ...; dashed black = GAM smooth (no shape imposed)") + theme_minimal(base_size = 10) + theme(legend.position = "bottom")
ggsave("dc_fig1_pick_curves.png", g1, width = 13, height = 7, dpi = 130)

lab <- c(LL_mean = "mean log loss (lower better)", RPS = "RPS (lower better)", AUC_any = "AUC any tier (higher better)", Spearman_pts = "Spearman vs 3-yr points (higher better)")
for (s in c("rolling", "loco")) {
  g2 <- ggplot(BT %>% filter(scheme == s) %>% mutate(enc = factor(enc, rev(ENC[-1])), metric = factor(lab[metric], lab), pos = factor(pos, POSS),
                                                     family = ifelse(family == "pickonly", "pick only", "full post-draft net")),
               aes(diff, enc, colour = verdict, shape = family)) + geom_vline(xintercept = 0, colour = "grey50") +
    geom_pointrange(aes(xmin = lo, xmax = hi), position = position_dodge(width = .6), size = .25) + facet_grid(pos ~ metric, scales = "free_x") +
    scale_colour_manual(values = c(better = "#2a9d8f", tie = "grey45", worse = "#c23b3b")) +
    labs(x = "encoding minus log(pick), 95% paired bootstrap interval", y = NULL,
         title = sprintf("Draft-capital encodings vs log(pick), %s validation", if (s == "rolling") "strict rolling (2016-2023, train <= Y-3)" else "leave-one-class-out (2010-2023)")) +
    theme_minimal(base_size = 9) + theme(legend.position = "bottom")
  ggsave(sprintf("dc_fig2_vs_log_%s.png", s), g2, width = 13, height = 8, dpi = 130) }

cal <- R %>% filter(scheme == "loco", enc %in% c("log", "round", "tree", "spline")) %>% group_by(family, pos, enc) %>%
  mutate(bin = ntile(q3, 5)) %>% group_by(family, pos, enc, bin) %>% summarize(pred = mean(q3), obs = mean(y3), n = n(), .groups = "drop")
g3 <- ggplot(cal, aes(pred, obs, colour = enc)) + geom_abline(linetype = 2, colour = "grey60") + geom_line() + geom_point(size = 1.2) +
  facet_grid(ifelse(family == "pickonly", "pick only", "full post-draft net") ~ pos) + scale_colour_manual(values = cols, name = NULL) +
  coord_equal(xlim = c(0, 1), ylim = c(0, 1)) + labs(x = "predicted P(any tier), quintile mean", y = "actual any-tier rate", title = "Calibration of P(any tier), leave-one-class-out 2010-2023") +
  theme_minimal(base_size = 10) + theme(legend.position = "bottom")
ggsave("dc_fig3_calibration.png", g3, width = 12, height = 6.5, dpi = 130)

cu <- CU %>% mutate(c = strsplit(as.character(cuts), " \\| ")) %>% tidyr::unnest_longer(c) %>% mutate(c = as.numeric(c)) %>% mutate(pos = factor(pos, POSS))
g4 <- ggplot(cu %>% filter(!is.na(c)), aes(c, factor(class), colour = scheme)) + geom_point(size = 2, alpha = .8) + facet_wrap(~pos, nrow = 1) +
  geom_vline(xintercept = c(12, 32, 105), linetype = 3, colour = "grey50") + scale_colour_manual(values = c(loco = "#1b5e9e", rolling = "#e08a1e")) +
  labs(x = "pick where the tree put a bucket boundary (dotted = 12 / 32 / 105)", y = "held-out class (each fold refits the cuts)", title = "Data-driven bucket cut points chosen inside each training fold") +
  theme_minimal(base_size = 10) + theme(legend.position = "bottom")
ggsave("dc_fig4_tree_cuts.png", g4, width = 12, height = 5, dpi = 130)

g5 <- ggplot(MET %>% filter(scheme == "rolling") %>% mutate(family = ifelse(family == "pickonly", "pick only", "full post-draft net")),
             aes(enc, LL_mean, fill = enc == "log")) + geom_col() + facet_grid(family ~ pos) + coord_cartesian(ylim = c(.2, NA)) +
  scale_fill_manual(values = c("grey65", "#1b5e9e"), guide = "none") + labs(x = NULL, y = "mean log loss over the 3 tier rungs", title = "Held-out log loss by encoding, strict rolling 2016-2023 (blue = live log(pick))") +
  theme_minimal(base_size = 10) + theme(axis.text.x = element_text(angle = 45, hjust = 1))
ggsave("dc_fig5_logloss.png", g5, width = 12, height = 6, dpi = 130)
cat("\ncharts written\n")
