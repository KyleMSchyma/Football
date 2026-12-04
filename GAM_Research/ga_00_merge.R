# Merges the separately-run post-draft Rolling 2016 folds (run one position per process because the 2016 QB fold,
# 47 training QBs, crashes mgcv with a memory error) into out/ga_post_oof.csv, and the refits of pooled pre-draft folds
# that hit the 180 s time limit (rerun with GA_LIMIT=3000) into out/ga_<set>_extra_oof.csv (pre: 7 LOCO folds; post: 14 folds, GA_LIMIT=2400; the GA_JOBS outputs were renamed ga_<set>_extra_oof_LOCO_redo.csv).
suppressMessages(library(dplyr))
m <- read.csv("out/ga_post_oof_main.csv"); f <- list.files("out", "^ga_post_oof_Rolling2016[A-Z]{2}\\.csv$", full.names = TRUE)
m <- bind_rows(m %>% filter(!(scheme == "Rolling" & class == 2016)), lapply(f, read.csv)); write.csv(m, "out/ga_post_oof.csv", row.names = FALSE)
l <- bind_rows(read.csv("out/ga_post_fitlog_main.csv"), lapply(list.files("out", "^ga_post_fitlog_Rolling2016[A-Z]{2}\\.csv$", full.names = TRUE), read.csv))
write.csv(l, "out/ga_post_fitlog.csv", row.names = FALSE); cat("post oof", nrow(m), "\n")
for (S in c("pre", "post")) {
r <- list.files("out", sprintf("^ga_%s_extra_oof_(LOCO|Rolling).*\\.csv$", S), full.names = TRUE)
if (length(r)) { x <- read.csv(sprintf("out/ga_%s_extra_oof_first.csv", S)); y <- read.csv(r[1])
  x <- rows_update(x, y %>% select(pos, id, scheme, starts_with("p") & contains("pool_gam")), by = c("pos", "id", "scheme"), unmatched = "ignore")
  write.csv(x, sprintf("out/ga_%s_extra_oof.csv", S), row.names = FALSE); cat(S, "extra patched", nrow(y), "\n") }
}
