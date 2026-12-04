# =============================================================================
# Pooling dev build, part 3: the MIXED model on each system -- research only.
#   live   live pre-draft grades (pd_player_grades.csv, LOCO) + live post ladder (ct_post_ladder_oof.csv live_q*)
#   pooled pooled pre-draft grades (ct_pre_pool_loco_grades.csv) + pooled post ladder (pool_q*)
# Faller = pre-draft A-range (A+ or A) whose post-draft grade is below A (pd_11 rule); bump = logistic with the post
# odds as offset, fit NESTED (leaving the test class out, so the bump never sees the class it is scored on).
# Leave-one-class-out 2010-2023, drafted players with a pre-draft match. Writes ct_mixed_metrics.csv, ct_mixed_boot.csv
# =============================================================================
suppressMessages(library(dplyr)); ROOT <- normalizePath("../..")
CUTS <- c(0, .25, .65, .85, .95, 1.0001); GR <- c("D", "C", "B", "A", "A+"); gfun <- function(p) as.character(cut(p, CUTS, labels = GR, right = FALSE))
clip <- function(p) pmin(pmax(p, 1e-4), 1 - 1e-4)
L <- bind_rows(lapply(list.files(pattern = "^ct_post_ladder_oof_LOCO_.*csv$"), read.csv)) %>% filter(scheme == "LOCO")
pre_live <- read.csv(file.path(ROOT, "PreDraft_Model/pd_player_grades.csv")) %>% filter(status == "drafted", class <= 2023) %>% select(pos = position, class, pick, live_pre = grade)
pre_pool <- read.csv("ct_pre_pool_loco_grades.csv") %>% select(pos, class, pick, pool_pre = grade)
d <- L %>% left_join(pre_live, by = c("pos", "class", "pick")) %>% left_join(pre_pool, by = c("pos", "class", "pick")) %>% filter(!is.na(live_pre), !is.na(pool_pre))
cat("rows with both pre grades:", nrow(d), "of", nrow(L), "\n")
for (m in c("live", "pool")) {
  sc <- d[[paste0(m, "_q1")]] + d[[paste0(m, "_q2")]] + d[[paste0(m, "_q3")]]
  pct <- ave(sc, d$pos, FUN = function(s) sapply(s, function(v) mean(s < v) + 0.5 * mean(s == v)))
  d[[paste0(m, "_post_grade")]] <- gfun(pct)
  d[[paste0(m, "_faller")]] <- as.integer(d[[paste0(m, "_pre")]] %in% c("A+", "A") & !d[[paste0(m, "_post_grade")]] %in% c("A+", "A"))
  for (k in 1:3) { y <- as.integer(d$tier <= k); q <- d[[paste0(m, "_q", k)]]; fl <- d[[paste0(m, "_faller")]]; mix <- q
    for (Y in unique(d$class)) { tr <- d$class != Y
      b <- coef(glm(y[tr] ~ fl[tr] + offset(qlogis(clip(q[tr]))), family = binomial))[2]; te <- !tr
      mix[te] <- ifelse(fl[te] == 1, plogis(qlogis(clip(q[te])) + b), q[te]) }
    d[[paste0(m, "_mix_q", k)]] <- mix }
  d[[paste0(m, "_mix_q2")]] <- pmax(d[[paste0(m, "_mix_q2")]], d[[paste0(m, "_mix_q1")]]); d[[paste0(m, "_mix_q3")]] <- pmax(d[[paste0(m, "_mix_q3")]], d[[paste0(m, "_mix_q2")]])
}
for (k in 1:3) d[[paste0("y", k)]] <- as.integer(d$tier <= k)
V <- c(live_post = "live_q", pool_post = "pool_q", live_mixed = "live_mix_q", pool_mixed = "pool_mix_q")
mb <- function(x, v) rowMeans(sapply(1:3, function(k) (x[[paste0(v, k)]] - x[[paste0("y", k)]])^2))
nb <- function(x) rowMeans(sapply(1:3, function(k) (mean(x[[paste0("y", k)]]) - x[[paste0("y", k)]])^2))
met <- bind_rows(lapply(c("QB", "RB", "WR", "TE", "All"), function(P) { x <- if (P == "All") d else filter(d, pos == P)
  bind_rows(lapply(names(V), function(v) data.frame(pos = P, model = v, n = nrow(x), fallers = sum(x[[paste0(sub("_.*", "", v), "_faller")]]),
    brier_mean = mean(mb(x, V[v])), BSS = 1 - mean(mb(x, V[v])) / mean(nb(x)), AUC_any = as.numeric(pROC::auc(pROC::roc(x$y3, x[[paste0(V[v], 3)]], quiet = TRUE, direction = "<")))))) })) %>%
  mutate(across(where(is.double), ~ round(.x, 4)))
write.csv(met, "ct_mixed_metrics.csv", row.names = FALSE); print(as.data.frame(tidyr::pivot_wider(met %>% select(pos, model, BSS), names_from = model, values_from = BSS)))
set.seed(2026); bo <- list()
for (P in c("QB", "RB", "WR", "TE", "All")) { x <- if (P == "All") d else filter(d, pos == P); idx <- replicate(2000, sample.int(nrow(x), replace = TRUE))
  for (cc in list(c("pool_post", "live_post"), c("pool_mixed", "live_mixed"), c("live_mixed", "live_post"), c("pool_mixed", "pool_post"))) {
    dd <- mb(x, V[cc[1]]) - mb(x, V[cc[2]]); bs <- apply(idx, 2, function(i) mean(dd[i]))
    bo[[length(bo) + 1]] <- data.frame(pos = P, model = cc[1], vs = cc[2], diff = signif(mean(dd), 3), lo = signif(quantile(bs, .025), 3), hi = signif(quantile(bs, .975), 3)) } }
bo <- bind_rows(bo) %>% mutate(verdict = ifelse(hi < 0, "better", ifelse(lo > 0, "worse", "tie"))); write.csv(bo, "ct_mixed_boot.csv", row.names = FALSE); print(bo, row.names = FALSE)
