# Grade check (pre-draft, leave-one-class-out 2010-2023): turn each model's any-tier odds into the five-grade scale
# (A+ top 5%, A 85-95th, B 65-85th, C 25-65th, D bottom 25%; percentile within position over all LOCO players) and
# compare the share of players in each grade who actually reached a tier. Same method for every model, so it compares
# how well each model SORTS players, not the live grade cutoffs.
suppressMessages({ library(dplyr); library(tidyr) })
o <- read.csv("out/hb_pre_joined_oof.csv") %>% filter(scheme == "LOCO")
M <- c(live = "live", enet_pooled = "enet_pooled", hb_nopool = "hb_nopool", hb_partial1 = "hb_partial1", hb_complete = "hb_complete")
g <- bind_rows(lapply(names(M), function(m) o %>% group_by(pos) %>% mutate(pct = percent_rank(.data[[paste0("p3_", m)]])) %>% ungroup() %>%
  mutate(grade = cut(pct, c(-1, .25, .65, .85, .95, 2), labels = c("D", "C", "B", "A", "A+")), model = m) %>% select(model, pos, grade, y3)))
res <- g %>% group_by(model, grade) %>% summarise(n = n(), hits = sum(y3), hit_rate = round(mean(y3), 3), .groups = "drop")
write.csv(res, "out/hb_pre_grade_hits.csv", row.names = FALSE)
print(as.data.frame(res %>% select(model, grade, hit_rate) %>% pivot_wider(names_from = grade, values_from = hit_rate)))
