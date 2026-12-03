# Extra comparisons on the rolling test: Bayesian horseshoe (ct_bayes_<set>_oof.csv) vs the elastic-net base, and
# (post) pooled vs pick-only. Paired bootstrap of mean Brier over the 3 tiers, 2,000 player resamples, seed 2026.
#   usage: Rscript ct_05_extra_score.R pre|post
args <- commandArgs(trailingOnly = TRUE); SET <- if (length(args)) args[1] else "post"
suppressMessages(library(dplyr))
o <- read.csv(sprintf("ct_%s_oof.csv", SET)) %>% filter(scheme == "Rolling")
b <- read.csv(sprintf("ct_bayes_%s_oof.csv", SET)) %>% select(pos, id, p1_bayes, p2_bayes, p3_bayes)
o <- o %>% inner_join(b, by = c("pos", "id")); cat("rows", nrow(o), "\n")
mb <- function(d, v) rowMeans(sapply(1:3, function(k) (d[[paste0("p", k, "_", v)]] - d[[paste0("y", k)]])^2))
bss <- function(d, v) mean(sapply(1:3, function(k) 1 - mean((d[[paste0("p", k, "_", v)]] - d[[paste0("y", k)]])^2) / mean((d[[paste0("p", k, "_null")]] - d[[paste0("y", k)]])^2)))
cmp <- list(c("bayes", "base"), c("pool", "bayes"))
if (SET == "post") cmp <- c(cmp, list(c("pool", "pick"), c("pool_w8", "pick"), c("base", "pick")))
set.seed(2026); res <- list()
for (P in c("QB", "RB", "WR", "TE", "All")) { d <- if (P == "All") o else filter(o, pos == P); n <- nrow(d); idx <- replicate(2000, sample.int(n, replace = TRUE))
  for (cc in cmp) { dd <- mb(d, cc[1]) - mb(d, cc[2]); bs <- apply(idx, 2, function(i) mean(dd[i]))
    res[[length(res) + 1]] <- data.frame(set = SET, pos = P, model = cc[1], vs = cc[2], BSS_model = round(bss(d, cc[1]), 4), BSS_vs = round(bss(d, cc[2]), 4),
      diff = signif(mean(dd), 3), lo = signif(quantile(bs, .025), 3), hi = signif(quantile(bs, .975), 3)) } }
res <- bind_rows(res) %>% mutate(verdict = ifelse(hi < 0, "better", ifelse(lo > 0, "worse", "tie")))
write.csv(res, sprintf("ct_extra_%s.csv", SET), row.names = FALSE); print(res, row.names = FALSE)
