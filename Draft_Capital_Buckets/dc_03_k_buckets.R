# =============================================================================
# Follow-up (Kyle 2026-12-03): test 1 to 10 draft-capital buckets per position against log(pick). Research only.
# Two ways to place k buckets, both fit on the training fold only:
#   qk  equal-count buckets: cut points at the k-quantiles of pick among training players
#   tk  best-split buckets: regression tree of tier points (3/2/1/0) on pick, grown with cp = 0, min bucket 8, then
#       pruned to exactly k - 1 splits (k leaves; fewer if the tree cannot split that far)
#   k = 1 is one bucket = the base rate (no draft capital at all). log = log(pick), the live input.
# Same model families, splits and metrics as dc_01 / dc_02 (pick-only ordinal logit; full post-draft net with log_pick
# swapped for the buckets, capital penalty factor 0.001; strict rolling 2016-23 and leave-one-class-out 2010-23).
# Writes dck_preds_<POS>.csv and dck_cuts_<POS>.csv.  Run: Rscript dc_03_k_buckets.R QB   (one process per position)
# =============================================================================
source("dc_common.R")
src1 <- readLines("dc_01_bucket_experiment.R")
eval(parse(text = src1[grep("^dummies <-", src1)]))
eval(parse(text = src1[grep("^pick_only <-", src1):(grep("^PRED <- list", src1) - 1)]))
KS <- 1:10
cuts_k <- function(type, k, tr) {
  if (k == 1) return(numeric(0))
  if (type == "q") return(unique(as.numeric(quantile(tr$pick, (1:(k - 1)) / k, type = 7))))
  d <- data.frame(score = 4 - tr$tier, pick = tr$pick)
  f <- rpart(score ~ pick, data = d, method = "anova", control = rpart.control(minbucket = 8, cp = 0, xval = 0, maxdepth = 10))
  ct <- f$cptable; i <- max(which(ct[, "nsplit"] <= k - 1)); f <- prune(f, cp = ct[i, "CP"] * (1 + 1e-9))
  if (is.null(f$splits)) numeric(0) else sort(unique(f$splits[, "index"]))
}
cap_k <- function(enc, tr, te) {
  if (enc == "log") return(list(tr = cbind(log_pick = log(tr$pick)), te = cbind(log_pick = log(te$pick)), cuts = numeric(0)))
  type <- substr(enc, 1, 1); k <- as.integer(substring(enc, 2)); cuts <- cuts_k(type, k, tr)
  f <- cut(c(tr$pick, te$pick), c(-Inf, cuts, Inf), labels = paste0("b", seq_len(length(cuts) + 1)))
  M <- if (nlevels(f) > 1) dummies(f) else matrix(0, length(f), 0)
  out <- list(tr = M[seq_len(nrow(tr)), , drop = FALSE], te = M[-seq_len(nrow(tr)), , drop = FALSE], cuts = cuts)
  keep <- if (ncol(out$tr)) apply(out$tr, 2, sd) > 0 else logical(0); out$tr <- out$tr[, keep, drop = FALSE]; out$te <- out$te[, keep, drop = FALSE]; out
}
ENCK <- c("log", paste0("q", KS), paste0("t", KS))
POSS <- commandArgs(trailingOnly = TRUE); if (!length(POSS)) POSS <- c("QB", "RB", "WR", "TE")
for (POS in POSS) { PRED <- list(); CUTS <- list()
  D <- load_pos(POS); train <- D$train
  for (scheme in c("rolling", "loco")) {
    for (Y in if (scheme == "rolling") 2016:2023 else 2010:2023) {
      tr <- if (scheme == "rolling") train %>% filter(draft_season <= Y - 3) else train %>% filter(draft_season != Y)
      te <- train %>% filter(draft_season == Y); if (!nrow(te)) next
      set.seed(2026); P <- D$prep(tr, te)
      base <- te %>% transmute(pos = POS, scheme, class = draft_season, pick, round, pts, tier)
      for (enc in ENCK) { cm <- cap_k(enc, tr, te)
        if (enc != "log") CUTS[[length(CUTS) + 1]] <- data.frame(pos = POS, scheme, class = Y, enc, n_buckets = length(cm$cuts) + 1, cuts = paste(round(cm$cuts, 1), collapse = " | "))
        set.seed(2026)
        PRED[[length(PRED) + 1]] <- bind_rows(cbind(base, enc = enc, family = "pickonly", pick_only(cm, tr)),
                                              cbind(base, enc = enc, family = "full", full_net(cm, P$Xtr, P$Xte, tr))) }
    }
    cat(POS, scheme, "done\n")
  }
  write.csv(bind_rows(PRED), sprintf("dck_preds_%s.csv", POS), row.names = FALSE)
  write.csv(bind_rows(CUTS), sprintf("dck_cuts_%s.csv", POS), row.names = FALSE)
}
