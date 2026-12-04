# =============================================================================
# Follow-up charts for dc_03: held-out accuracy against the number of draft-capital buckets (1 to 10), per position,
# vs log(pick); paired bootstrap of each k minus log(pick); in-sample AIC by k (all 2010-2023) to show the
# training-fit vs held-out gap. Run: Rscript dc_04_k_charts.R
# =============================================================================
source("dc_common.R"); suppressMessages({ library(ggplot2); library(tidyr) })
s2 <- readLines("dc_02_metrics_charts.R")
eval(parse(text = s2[grep("^cl <- function", s2):(grep("^MET <- R", s2) - 1)]))       # ll, fauc, rps, f1_flag, calib, met1
s3 <- readLines("dc_03_k_buckets.R"); eval(parse(text = s3[grep("^src1 <-", s3):(grep("^ENCK", s3) - 1)]))
POSS <- c("QB", "RB", "WR", "TE")
R <- bind_rows(lapply(POSS, function(p) read.csv(sprintf("dck_preds_%s.csv", p)))) %>%
  mutate(y1 = as.integer(tier == 1), y2 = as.integer(tier <= 2), y3 = as.integer(tier <= 3), score = q1 + q2 + q3, pos = factor(pos, POSS),
         method = ifelse(enc == "log", "log(pick)", ifelse(substr(enc, 1, 1) == "q", "equal-count buckets", "best-split (tree) buckets")),
         k = ifelse(enc == "log", NA, as.integer(substring(enc, 2))))
CU <- bind_rows(lapply(POSS, function(p) read.csv(sprintf("dck_cuts_%s.csv", p))))
MET <- R %>% group_by(scheme, family, pos, enc, method, k) %>% group_modify(~ met1(.x)) %>% ungroup()
write.csv(MET %>% mutate(across(where(is.double), ~ round(.x, 4))), "dck_metrics.csv", row.names = FALSE)
options(width = 200)
best <- MET %>% filter(enc != "log") %>% group_by(scheme, family, pos) %>% slice_min(LL_mean, n = 1, with_ties = FALSE) %>%
  left_join(MET %>% filter(enc == "log") %>% select(scheme, family, pos, LL_log = LL_mean, Sp_log = Spearman_pts), by = c("scheme", "family", "pos")) %>%
  transmute(scheme, family, pos, best_enc = enc, LL_best = round(LL_mean, 4), LL_log = round(LL_log, 4), Sp_best = round(Spearman_pts, 3), Sp_log = round(Sp_log, 3))
cat("===== best k by held-out mean log loss vs log(pick) =====\n"); print(as.data.frame(best), row.names = FALSE)
cat("\n===== mean log loss by k (rolling) =====\n")
print(as.data.frame(MET %>% filter(scheme == "rolling", enc != "log") %>% select(family, pos, method, k, LL_mean) %>% mutate(LL_mean = round(LL_mean, 3)) %>%
  pivot_wider(names_from = k, values_from = LL_mean) %>% left_join(MET %>% filter(scheme == "rolling", enc == "log") %>% transmute(family, pos, log = round(LL_mean, 3)), by = c("family", "pos"))), row.names = FALSE)

# paired bootstrap, each k minus log(pick)
set.seed(2026); BT <- list()
for (s in c("rolling", "loco")) for (f in c("pickonly", "full")) for (p in POSS) {
  W <- R %>% filter(scheme == s, family == f, pos == p) %>% arrange(class, pick); base <- W %>% filter(enc == "log"); n <- nrow(base)
  idx <- replicate(2000, sample.int(n, replace = TRUE), simplify = FALSE)
  st <- function(d, i) { d <- d[i, ]; c(LL_mean = (ll(d$q1, d$y1) + ll(d$q2, d$y2) + ll(d$q3, d$y3)) / 3, Spearman_pts = cor(d$score, d$pts, method = "spearman")) }
  for (e in setdiff(unique(W$enc), "log")) { d <- W %>% filter(enc == e); stopifnot(all(d$pick == base$pick))
    pt <- st(d, seq_len(n)) - st(base, seq_len(n)); bd <- t(sapply(idx, function(i) st(d, i) - st(base, i)))
    BT[[length(BT) + 1]] <- data.frame(scheme = s, family = f, pos = p, enc = e, metric = names(pt), diff = pt,
                                       lo = apply(bd, 2, quantile, .025, na.rm = TRUE), hi = apply(bd, 2, quantile, .975, na.rm = TRUE)) } }
BT <- bind_rows(BT) %>% mutate(verdict = case_when(metric == "LL_mean" & hi < 0 ~ "better", metric == "LL_mean" & lo > 0 ~ "worse",
                                                   metric != "LL_mean" & lo > 0 ~ "better", metric != "LL_mean" & hi < 0 ~ "worse", TRUE ~ "tie"))
write.csv(BT %>% mutate(across(c(diff, lo, hi), ~ round(.x, 4))), "dck_bootstrap.csv", row.names = FALSE)
cat("\n===== verdict counts, k buckets vs log(pick) =====\n"); print(as.data.frame(BT %>% count(scheme, family, metric, verdict) %>% pivot_wider(names_from = verdict, values_from = n, values_fill = 0)), row.names = FALSE)
cat("\nany 'better':\n"); print(as.data.frame(BT %>% filter(verdict == "better")), row.names = FALSE)

# in-sample AIC by k (pick-only ordinal logit on all 2010-2023), the training-fit side of the picture
ALL <- bind_rows(lapply(POSS, function(p) load_pos(p)$train %>% transmute(pos = p, draft_season, pick, round, tier)))
IS <- list()
for (p in POSS) { d <- ALL %>% filter(pos == p); y <- factor(d$tier, levels = 1:4, ordered = TRUE)
  for (e in c("log", paste0("q", 1:10), paste0("t", 1:10))) { cm <- cap_k(e, d, d[1, ])
    f <- if (ncol(cm$tr)) polr(y ~ ., data = data.frame(y = y, cm$tr)) else polr(y ~ 1)
    IS[[length(IS) + 1]] <- data.frame(pos = p, enc = e, nll = -as.numeric(logLik(f)), AIC = AIC(f), BIC = BIC(f), cuts = paste(round(cm$cuts, 1), collapse = " | ")) } }
IS <- bind_rows(IS) %>% group_by(pos) %>% mutate(dNLL = nll - nll[enc == "log"], dAIC = AIC - AIC[enc == "log"], dBIC = BIC - BIC[enc == "log"]) %>% ungroup()
write.csv(IS %>% mutate(across(where(is.double), ~ round(.x, 1))), "dck_insample_aic.csv", row.names = FALSE)
cat("\n===== in-sample AIC / BIC minus log(pick), all 2010-2023 =====\n"); print(as.data.frame(IS %>% mutate(across(where(is.double), ~ round(.x, 1)))), row.names = FALSE)

# charts
lab_f <- c(pickonly = "pick only", full = "full post-draft net")
for (s in c("rolling", "loco")) {
  M <- MET %>% filter(scheme == s) %>% mutate(family = factor(lab_f[family], lab_f))
  g <- ggplot(M %>% filter(enc != "log"), aes(k, LL_mean, colour = method)) + geom_line() + geom_point(size = 1.4) +
    geom_hline(data = M %>% filter(enc == "log"), aes(yintercept = LL_mean), colour = "#1b5e9e", linewidth = .8, linetype = 2) +
    facet_grid(family ~ pos, scales = "free_y") + scale_x_continuous(breaks = 1:10) +
    scale_colour_manual(values = c("equal-count buckets" = "#e08a1e", "best-split (tree) buckets" = "#7a4fb5"), name = NULL) +
    labs(x = "number of draft-capital buckets (1 = no draft capital)", y = "held-out mean log loss (lower is better)",
         title = sprintf("1 to 10 buckets vs log(pick) (dashed blue), %s", if (s == "rolling") "strict rolling 2016-2023" else "leave-one-class-out 2010-2023")) +
    theme_minimal(base_size = 10) + theme(legend.position = "bottom")
  ggsave(sprintf("dck_fig1_logloss_by_k_%s.png", s), g, width = 12, height = 6.5, dpi = 130)
  g <- ggplot(M %>% filter(enc != "log"), aes(k, Spearman_pts, colour = method)) + geom_line() + geom_point(size = 1.4) +
    geom_hline(data = M %>% filter(enc == "log"), aes(yintercept = Spearman_pts), colour = "#1b5e9e", linewidth = .8, linetype = 2) +
    facet_grid(family ~ pos) + scale_x_continuous(breaks = 1:10) +
    scale_colour_manual(values = c("equal-count buckets" = "#e08a1e", "best-split (tree) buckets" = "#7a4fb5"), name = NULL) +
    labs(x = "number of draft-capital buckets", y = "Spearman with 3-year points (higher is better)",
         title = sprintf("Ranking: 1 to 10 buckets vs log(pick) (dashed blue), %s", if (s == "rolling") "strict rolling 2016-2023" else "leave-one-class-out 2010-2023")) +
    theme_minimal(base_size = 10) + theme(legend.position = "bottom")
  ggsave(sprintf("dck_fig2_spearman_by_k_%s.png", s), g, width = 12, height = 6.5, dpi = 130) }
ISp <- IS %>% filter(enc != "log") %>% mutate(method = ifelse(substr(enc, 1, 1) == "q", "equal-count buckets", "best-split (tree) buckets"), k = as.integer(substring(enc, 2)), pos = factor(pos, POSS))
ptier <- function(q1, q2, q3, t) { p <- cbind(q1, q2 - q1, q3 - q2, 1 - q3); pmax(p[cbind(seq_along(t), t)], .001) }
HO <- R %>% filter(scheme == "loco", family == "pickonly") %>% mutate(nll = -log(ptier(q1, q2, q3, tier))) %>% group_by(pos, enc, method, k) %>%
  summarize(nll = sum(nll), .groups = "drop") %>% group_by(pos) %>% mutate(d = nll - nll[enc == "log"]) %>% ungroup() %>% filter(enc != "log")
g <- ggplot() + geom_hline(yintercept = 0, colour = "#1b5e9e", linetype = 2) +
  geom_line(data = ISp, aes(k, dNLL, colour = method, linetype = "in-sample (fit on all 2010-2023)")) +
  geom_line(data = HO, aes(k, d, colour = method, linetype = "held-out (leave-one-class-out)")) +
  facet_wrap(~pos, nrow = 1, scales = "free_y") + scale_x_continuous(breaks = 1:10) +
  scale_colour_manual(values = c("equal-count buckets" = "#e08a1e", "best-split (tree) buckets" = "#7a4fb5"), name = NULL) + scale_linetype_manual(values = c(2, 1), name = NULL) +
  labs(x = "number of buckets", y = "miss score vs log(pick)\n(neg. log-lik.; below 0 = buckets better)",
       title = "Training fit vs held-out: more buckets always fit the past better, but not new classes (pick-only ordinal logit)") +
  theme_minimal(base_size = 10) + theme(legend.position = "bottom", legend.box = "vertical")
ggsave("dck_fig3_insample_vs_heldout.png", g, width = 12, height = 4.8, dpi = 130)
cat("\ncharts written\n")
