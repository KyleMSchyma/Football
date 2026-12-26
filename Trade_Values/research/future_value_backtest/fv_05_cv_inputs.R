# =============================================================================
# Cross-validated hybrid inputs, then years (Kyle 2026-12-25: "cv on the hybrid model to determine the inputs ... then
# cv again from years 0-5")          Rscript fv_05_cv_inputs.R [OUT_DIR]     (repo root, after fv_01 to fv_03)
#
# All 128 combinations of 7 input groups (this season's PPG always in), same set for the PPG and games-share models.
# Nested leave-one-season-out: on the four other snapshot seasons, (1) pick the inputs at k = 5, (2) pick k = 0..5,
# then score the held-out season. "cv_joint" picks both at once, as a check. Also calibration by k.
# =============================================================================
suppressMessages({library(dplyr); library(MASS); library(splines); library(parallel)}); select <- dplyr::select
a <- commandArgs(TRUE); OUT <- if (length(a) >= 1) a[1] else "Trade_Values/research/future_value_backtest/out"
CACHE <- file.path(dirname(OUT), "cache"); v <- 1/1.15; POS <- c("QB","RB","WR","TE")
CORES <- if (.Platform$OS.type == "windows") 1 else parallel::detectCores()
TIER <- list(QB=c(8,16,24), RB=c(8,16,24), WR=c(12,24,36), TE=c(6,12,18))
source("Trade_Values/research/future_value_backtest/fv_features.R")
R <- readRDS(file.path(OUT, "fv_hybrid_players.rds"))
stoploss <- function(mu, r, s) { z <- (mu-r)/s; s*dnorm(z) + (mu-r)*pnorm(z) }
groups <- list(games = "gsh", last_season = c("ppg_l1","gsh_l1","has_l1"), two_seasons_ago = c("ppg_l2","has_l2"),
  opportunity = "use", age = "ns(age, 3)", experience = "pmin(exp, 4)", draft = c("undrafted","lpick:early"))
G <- as.matrix(expand.grid(rep(list(c(FALSE,TRUE)), length(groups)))); colnames(G) <- names(groups)
seasons <- sort(unique(R$season))
base <- lapply(1:5, function(t) lapply(seasons, function(S) X %>% filter(season <= S-1-t, season >= 2007, g >= 3) %>%
  left_join(fut(t), by = c("player_id","season")) %>% mutate(f_g = coalesce(f_g,0L), f_len = ifelse(season+t >= 2021,17,16), f_sh = pmin(f_g/f_len,1))))
# hybrid + games piece for every player and future season under one input set
pieces <- function(j) {
  rhs <- c("ppg", unlist(groups[G[j,]], use.names = FALSE))
  fp <- reformulate(rhs, "f_ppg"); fg <- reformulate(rhs, "f_sh")
  H <- sapply(1:5, function(t) R[[paste0("pv",t)]])
  for (a in seq_along(seasons)) for (t in 1:5) for (ps in POS) {
    i <- which(R$season == seasons[a] & R$pos == ps & !is.na(R$age)); if (!length(i)) next
    tr <- base[[t]][[a]]; tr <- tr[tr$pos == ps, ]
    m <- lm(fp, data = tr[tr$f_g >= 4, ], weights = f_g); sig <- sqrt(sum(m$weights*residuals(m)^2)/sum(m$weights))
    gm <- glm(fg, data = tr, family = quasibinomial()); nd <- R[i, ]
    x <- predict(gm, newdata = nd, type = "response")*nd$slen*stoploss(predict(m, newdata = nd), nd$rep, sig)
    ok <- !is.na(x); H[i[ok], t] <- x[ok] }
  H }
P <- mclapply(seq_len(nrow(G)), pieces, mc.cores = CORES)
value <- function(j, k) { s <- R$pv0; for (t in 1:5) s <- s + v^t*(if (t <= k) P[[j]][,t] else R[[paste0("pv",t)]]); s }
full <- which(rowSums(G) == ncol(G)); stopifnot(isTRUE(all.equal(unname(value(full,5)), unname(R$hybg))))
M <- c("value","chal","hyb","hybg","hyb12","blend","naive"); x <- which(!is.na(R$actual))
idx <- split(x, R$season[x])
boards <- list(top100 = lapply(idx, function(i) i[Reduce(`|`, lapply(M, function(m) rank(-R[[m]][i]) <= 100))]),
  producing = lapply(idx, function(i) i[R$actual[i] > 0 | R$naive[i] > 0]))
for (nm in names(boards)) {
  b <- boards[[nm]]
  A <- array(NA, c(length(b), nrow(G), 6))   # season x input set x cutoff
  for (j in seq_len(nrow(G))) for (k in 0:5) { p <- value(j,k); A[,j,k+1] <- sapply(b, function(i) cor(p[i], R$actual[i], method = "spearman")) }
  lab <- function(j) paste(names(groups)[G[j,]], collapse = ", ")
  choose <- function(train) {
    j <- which.max(colMeans(A[train,,6, drop = FALSE])); k <- which.max(colMeans(A[train,j,, drop = FALSE]))   # step 1 inputs (all 5 yrs), step 2 years
    jj <- which(colMeans(A[train,,, drop = FALSE]) == max(colMeans(A[train,,, drop = FALSE])), arr.ind = TRUE)  # both at once (check)
    if (is.null(dim(jj))) jj <- arrayInd(jj, c(nrow(G), 6))
    list(j = j, k = k-1, jj = jj[1,1], jk = jj[1,2]-1) }
  cat("\n=====", nm, "\n")
  tab <- bind_rows(lapply(seq_along(b), function(s) { c <- choose(-s)
    tibble(season = names(b)[s], years = c$k, inputs = lab(c$j), live = A[s,1,1], all_inputs_k2 = A[s,full,3],
      cv_two_step = A[s,c$j,c$k+1], cv_joint = A[s,c$jj,c$jk+1], joint_years = c$jk) }))
  print(as.data.frame(tab %>% mutate(across(where(is.double), ~round(.x,4)))), row.names = FALSE)
  cat("averages:", paste(c("live","all_inputs_k2","cv_two_step","cv_joint"), round(colMeans(tab[,c("live","all_inputs_k2","cv_two_step","cv_joint")]),4), collapse = " | "), "\n")
  write.csv(tab %>% mutate(across(where(is.double), ~ round(.x, 3))), file.path(OUT, paste0("cv4_inputs_folds_", nm, ".csv")), row.names = FALSE)
  f <- choose(seq_along(b)); cat("FINAL (all seasons): inputs =", lab(f$j), "; years =", f$k, "\n")
  cat("final model by season x years 0-5:\n"); Z <- A[,f$j,]; dimnames(Z) <- list(names(b), 0:5); print(round(rbind(Z, mean = colMeans(Z)),3))
  write.csv(data.frame(season = c(names(b), "mean"), round(rbind(Z, colMeans(Z)),3), check.names = FALSE), file.path(OUT, paste0("cv5_new_inputs_by_years_", nm, ".csv")), row.names = FALSE)
  cat("how often each input is in the 10 best sets:\n"); top <- order(-colMeans(A[,,6]))[1:10]; print(colSums(G[top,]))
}

cat("\n===== CALIBRATION\n")
new <- which(apply(G, 1, function(g) all(g == (names(groups) != "two_seasons_ago"))))
rk <- ave(-R$value[x], R$season[x], FUN = rank)
tier <- cut(rk, c(0,12,24,48,100,200,Inf), c("1-12","13-24","25-48","49-100","101-200","201+"))
act <- R$actual[x]
for (set in c("new", "old")) { j <- if (set == "new") new else full
  tab <- t(sapply(0:5, function(k) { p <- value(j,k)[x]
    c(years = k, total = sum(p)/sum(act), tapply(p, tier, sum)/tapply(act, tier, sum), rmse = sqrt(mean((p-act)^2)),
      sapply(split(p/1, R$season[x]), sum)/sapply(split(act, R$season[x]), sum)) }))
  cat("\ninput set:", paste(names(groups)[G[j,]], collapse=", "), "\n"); print(round(tab,3))
  write.csv(round(tab,3), file.path(OUT, paste0("cv6_calibration_", set, "_inputs.csv")), row.names = FALSE) }
