# =============================================================================
# Pooling dev build, part 2: pre-draft grades -- research only, nothing live changes.
#  (a) historical: grades from leave-one-class-out scores (score = P(top) + P(top two) + P(any), percentile among drafted
#      2010-2023 at the position, five-grade cuts) for the live chosen models (pd_player_grades.csv) and the pooled
#      model (ct_pre_oof.csv LOCO); hit rates by grade.
#  (b) 2027: pooled model refit on every 2010-2023 pool row, scored on the 2027 pool; grade vs the live grade for the
#      92 listed 2027 prospects.
# Writes ct_pre_grade_hits.csv, ct_pre_2027_compare.csv
# =============================================================================
source("ct_common.R"); ROOT <- normalizePath("../..")
CUTS <- c(0, .25, .65, .85, .95, 1.0001); GR <- c("D", "C", "B", "A", "A+")
gfun <- function(p) as.character(cut(p, CUTS, labels = GR, right = FALSE))
D <- load_pre(ROOT); pool <- readRDS(file.path(ROOT, "PreDraft_Model/pd_pool.rds"))
live <- read.csv(file.path(ROOT, "PreDraft_Model/pd_player_grades.csv"), stringsAsFactors = FALSE)

# ---- (a) historical grades ----
o <- read.csv("ct_pre_oof.csv") %>% filter(scheme == "LOCO")
meta <- pool %>% filter(class %in% 2010:2023, outcome_known) %>% transmute(id = paste(athlete_id, class), name, drafted, pick)
o <- o %>% left_join(meta, by = "id") %>% filter(drafted == 1) %>% mutate(score = p1_pool + p2_pool + p3_pool)
o <- o %>% group_by(pos) %>% mutate(pctile = sapply(score, function(v) mean(score < v) + 0.5 * mean(score == v)), grade = gfun(pctile)) %>% ungroup()
hp <- o %>% group_by(pos, grade) %>% summarise(n = n(), any_rate = mean(y3), top_rate = mean(y1), .groups = "drop") %>% mutate(model = "pooled")
lv <- live %>% filter(status == "drafted", class <= 2023, !is.na(nfl_tier)) %>% mutate(y3 = as.integer(nfl_tier <= 3), y1 = as.integer(nfl_tier == 1))
hl <- lv %>% group_by(pos = position, grade) %>% summarise(n = n(), any_rate = mean(y3), top_rate = mean(y1), .groups = "drop") %>% mutate(model = "live")
hall <- bind_rows(hp, hl, o %>% group_by(grade) %>% summarise(n = n(), any_rate = mean(y3), top_rate = mean(y1), .groups = "drop") %>% mutate(pos = "All", model = "pooled"),
                  lv %>% group_by(grade) %>% summarise(n = n(), any_rate = mean(y3), top_rate = mean(y1), .groups = "drop") %>% mutate(pos = "All", model = "live")) %>%
  mutate(across(c(any_rate, top_rate), ~ round(.x, 3)))
write.csv(hall, "ct_pre_grade_hits.csv", row.names = FALSE)
write.csv(o %>% select(pos, class, pick, name, score, pctile, grade), "ct_pre_pool_loco_grades.csv", row.names = FALSE)
print(as.data.frame(hall %>% filter(pos == "All") %>% arrange(model, match(grade, rev(GR)))))

# ---- (b) final pooled fit and the 2027 board ----
cvfit <- function(X, y, cls, pf) cv.glmnet(X, y, family = "binomial", alpha = 0.5, foldid = as.integer(factor(cls)), penalty.factor = pf)
stk <- list()
for (P in POSITIONS) {
  d <- D[[P]]; tr <- d$raw; te <- as.data.frame(pool %>% filter(position == P, class == 2027))
  pp <- d$prep(tr, te); keep <- apply(pp$Xtr, 2, sd) > 0; Xtr <- pp$Xtr[, keep, drop = FALSE]; Xte <- pp$Xte[, keep, drop = FALSE]
  ce <- colMeans(Xtr); sc <- apply(Xtr, 2, sd); stk[[P]] <- list(Z = scale(Xtr, ce, sc), Zt = scale(Xte, ce, sc), tr = tr, te = te)
}
allc <- unique(unlist(lapply(stk, function(s) colnames(s$Z))))
build <- function(w) do.call(rbind, lapply(names(stk), function(P) { Z <- stk[[P]][[w]]; n <- nrow(Z)
  sh <- matrix(0, n, length(allc), dimnames = list(NULL, paste0("s_", allc))); sh[, paste0("s_", colnames(Z))] <- Z
  sp <- do.call(cbind, lapply(names(stk), function(Q) { m <- matrix(0, n, ncol(stk[[Q]]$Z), dimnames = list(NULL, paste0(Q, "_", colnames(stk[[Q]]$Z)))); if (Q == P) m[, ] <- Z; m }))
  dm <- matrix(sapply(names(stk)[-1], function(Q) rep(as.numeric(Q == P), n)), nrow = n, dimnames = list(NULL, paste0("pos_", names(stk)[-1])))
  cbind(dm, sh, sp) }))
Xs <- build("Z"); Xt <- build("Zt"); pf <- ifelse(grepl("^pos_", colnames(Xs)), 0, 1)
tiers <- unlist(lapply(stk, function(s) s$tr$tier)); cls <- unlist(lapply(stk, function(s) s$tr$class))
set.seed(2026); pr <- sapply(1:3, function(k) as.numeric(predict(cvfit(Xs, as.integer(tiers <= k), cls, pf), Xt, s = "lambda.min", type = "response")))
pr[, 2] <- pmax(pr[, 2], pr[, 1]); pr[, 3] <- pmax(pr[, 3], pr[, 2])
b27 <- bind_rows(lapply(names(stk), function(P) stk[[P]]$te %>% transmute(position = P, name, p_team))) %>%
  mutate(pool_top = pr[, 1], pool_top2 = pr[, 2], pool_any = pr[, 3], pool_score = pool_top + pool_top2 + pool_any)
ref <- o %>% select(pos, score)
b27$pool_pctile <- mapply(function(P, v) { r <- ref$score[ref$pos == P]; mean(r < v) + 0.5 * mean(r == v) }, b27$position, b27$pool_score)
b27$pool_grade <- gfun(b27$pool_pctile)
L27 <- live %>% filter(class == 2027) %>% select(position, name, live_score = score, live_pctile = pctile, live_grade = grade, live_any = p_any)
cmp <- L27 %>% left_join(b27 %>% distinct(position, name, .keep_all = TRUE), by = c("position", "name")) %>%
  mutate(move = match(pool_grade, GR) - match(live_grade, GR)) %>% arrange(position, desc(live_score))
write.csv(cmp %>% mutate(across(where(is.double), ~ round(.x, 3))), "ct_pre_2027_compare.csv", row.names = FALSE)
cat("2027 listed prospects matched:", sum(!is.na(cmp$pool_grade)), "of", nrow(cmp), "\n")
print(table(live = cmp$live_grade, pooled = cmp$pool_grade))
cat("Spearman live vs pooled score by position:\n"); print(cmp %>% group_by(position) %>% summarise(n = n(), rho = cor(live_score, pool_score, method = "spearman", use = "complete")))
print(as.data.frame(cmp %>% filter(move != 0) %>% select(position, name, live_grade, pool_grade, live_any, pool_any) %>% mutate(across(where(is.double), ~ round(.x, 2)))))
