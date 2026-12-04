# Follow-up GAM variants (added after ga_01 showed curves on every input lose to straight lines). Research only.
#   key_ord       ordinal, per position: smooth curves ONLY on the inputs Kyle's question names (age, draft pick,
#                 college production share) plus recruit rating; every other input a penalized straight line.
#                 Pre: production + recruit rating (pre-draft has no age or pick; yrs_since_hs has too few values to bend).
#                 Post: + log_pick (unpenalized line, penalized bend) and age_at_draft.
#   pool_lin_ord  ordinal, ALL FOUR POSITIONS IN ONE FIT (full pooling as PR #78 hb_complete): each input standardized
#                 within position, one shared straight line per input (own penalty), position shifts unpenalized.
#   pool_gam_ord  the same pooled fit, but each shared continuous input a smooth curve. Tests whether curves pay off
#                 once the data is four times bigger.
#   usage: Rscript ga_04_extra.R pre|post   -> out/ga_<set>_extra_oof.csv
args <- commandArgs(trailingOnly = TRUE); SET <- if (length(args)) args[1] else "pre"
suppressMessages({ library(mgcv); library(parallel) })
source("../Course_Technique_Audit/tests/ct_common.R"); ROOT <- normalizePath("..")
D <- if (SET == "pre") load_pre(ROOT) else load_post(ROOT)
PROD <- list(QB = c("p_pass_share"), RB = c("p_scrim_share"), WR = c("p_dominator", "final_dominator"), TE = c("p_dominator"))
KEY <- function(P) c("recruit_rating", PROD[[P]], if (SET == "post") c("log_pick", "age_at_draft"))
sm <- function(v, nm) ifelse(v == "log_pick", sprintf("s(%s, bs = 'cr', k = 5)", nm), sprintf("s(%s, bs = 'cs', k = 5)", nm))
stdz <- function(Xtr, Xte) { keep <- apply(Xtr, 2, sd) > 0; Xtr <- Xtr[, keep, drop = FALSE]; Xte <- Xte[, keep, drop = FALSE]
  ce <- colMeans(Xtr); sc <- apply(Xtr, 2, sd); nu <- apply(Xtr, 2, function(x) length(unique(x)))
  list(Ztr = scale(Xtr, ce, sc), Zte = scale(Xte, ce, sc), cont = colnames(Xtr)[nu >= 8]) }
cum <- function(pr) sapply(1:3, function(k) rowSums(pr[, (5 - k):4, drop = FALSE]))

key_fit <- function(z, ytr) {
  ks <- intersect(KEY_P, z$cont); lin <- setdiff(colnames(z$Ztr), ks)
  mkd <- function(Z) { d <- list(L = Z[, lin, drop = FALSE]); for (v in ks) d[[make.names(v)]] <- Z[, v]; d }
  pen <- lapply(seq_along(lin), function(j) { m <- matrix(0, length(lin), length(lin)); m[j, j] <- 1; m })[lin != "log_pick"]
  f <- as.formula(paste("y ~ L", if (length(ks)) paste("+", paste(sm(ks, make.names(ks)), collapse = " + ")) else ""))
  dt <- mkd(z$Ztr); dt$y <- ytr
  g <- tryCatch({ setTimeLimit(elapsed = as.numeric(Sys.getenv("GA_LIMIT", "180")), transient = TRUE); on.exit(setTimeLimit(elapsed = Inf), add = TRUE); suppressWarnings(gam(f, data = dt, family = ocat(R = 4), method = "REML", paraPen = list(L = pen))) }, error = function(e) NULL)
  if (is.null(g)) NULL else cum(predict(g, mkd(z$Zte), type = "response"))
}
one_fold <- function(trc, tec, scheme) {
  per <- list(); st <- list()
  for (P in POSITIONS) {
    d <- D[[P]]; tr <- d$raw[trc(d$raw$class), ]; te <- d$raw[tec(d$raw$class), ]; if (!nrow(te)) next
    pp <- d$prep(tr, te); z <- stdz(pp$Xtr, pp$Xte); KEY_P <<- KEY(P)
    o <- data.frame(pos = P, id = d$train$id[tec(d$raw$class)], scheme = scheme)
    q <- key_fit(z, 5L - as.integer(tr$tier)); for (k in 1:3) o[[paste0("p", k, "_ga_key_ord")]] <- if (is.null(q)) mean(tr$tier <= k) else q[, k]
    per[[P]] <- o; st[[P]] <- list(z = z, y = 5L - as.integer(tr$tier))
  }
  # pooled design: shared column per input (0 where a position lacks it) + has_<input> indicator for smooths
  allc <- unique(unlist(lapply(st, function(s) colnames(s$z$Ztr)))); contc <- unique(unlist(lapply(st, function(s) s$z$cont)))
  build <- function(which) { do.call(rbind, lapply(names(st), function(P) { Z <- st[[P]]$z[[which]]; n <- nrow(Z)
    m <- matrix(0, n, length(allc), dimnames = list(NULL, allc)); m[, colnames(Z)] <- Z
    h <- matrix(0, n, length(allc), dimnames = list(NULL, paste0("h_", allc))); h[, paste0("h_", colnames(Z))] <- 1
    ps <- sapply(names(st)[-1], function(Q) rep(as.numeric(Q == P), n)); if (is.null(dim(ps))) ps <- matrix(ps, nrow = n)
    cbind(ps, m, h) })) }
  Xs <- build("Ztr"); Xt <- build("Zte"); y <- unlist(lapply(st, `[[`, "y")); npos <- length(st) - 1
  flag <- setdiff(allc, contc)
  for (v in c("pool_lin_ord", "pool_gam_ord")) {
    mkd <- function(X) { d <- list(PS = X[, seq_len(npos), drop = FALSE], FL = X[, flag, drop = FALSE])
      if (v == "pool_lin_ord") d$CL <- X[, contc, drop = FALSE] else for (c in contc) { d[[make.names(c)]] <- X[, c]; d[[paste0("h_", make.names(c))]] <- X[, paste0("h_", c)] }
      d }
    pp <- list(FL = list(diag(length(flag))))
    if (v == "pool_lin_ord") { pen <- lapply(seq_along(contc), function(j) { m <- matrix(0, length(contc), length(contc)); m[j, j] <- 1; m })[contc != "log_pick"]
      pp$CL <- pen; f <- y ~ PS + FL + CL
    } else f <- as.formula(paste("y ~ PS + FL +", paste(sprintf("s(%s, by = h_%s, bs = '%s', k = 5)", make.names(contc), make.names(contc), ifelse(contc == "log_pick", "cr", "cs")), collapse = " + ")))
    dt <- mkd(Xs); dt$y <- y
    g <- tryCatch({ setTimeLimit(elapsed = as.numeric(Sys.getenv("GA_LIMIT", "180")), transient = TRUE); on.exit(setTimeLimit(elapsed = Inf), add = TRUE); suppressWarnings(gam(f, data = dt, family = ocat(R = 4), method = "REML", paraPen = pp)) }, error = function(e) { message(v, " ", conditionMessage(e)); NULL })
    q <- if (is.null(g)) NULL else cum(predict(g, mkd(Xt), type = "response"))
    s0 <- 0; for (P in names(st)) { n <- nrow(per[[P]]); for (k in 1:3) per[[P]][[paste0("p", k, "_ga_", v)]] <- if (is.null(q)) mean(st[[P]]$y >= 5 - k) else q[s0 + 1:n, k]; s0 <- s0 + n }
  }
  do.call(rbind, per)
}
jobs <- c(lapply(2016:2023, function(Y) list("Rolling", Y)), lapply(2010:2023, function(Y) list("LOCO", Y)))
if (nzchar(Sys.getenv("GA_ONE"))) jobs <- jobs[1]
if (nzchar(Sys.getenv("GA_JOBS"))) jobs <- jobs[sapply(jobs, function(j) paste0(j[[1]], j[[2]]) %in% strsplit(Sys.getenv("GA_JOBS"), ",")[[1]])]
res <- mclapply(jobs, function(j) { t0 <- Sys.time()
  r <- if (j[[1]] == "Rolling") one_fold(function(c) c <= j[[2]] - 3, function(c) c == j[[2]], "Rolling") else one_fold(function(c) c != j[[2]], function(c) c == j[[2]], "LOCO")
  message(j[[1]], " ", j[[2]], " ", round(difftime(Sys.time(), t0, units = "mins"), 1), " min"); r }, mc.cores = as.integer(Sys.getenv("GA_CORES", "4")), mc.preschedule = FALSE)
bad <- sapply(res, inherits, "try-error"); if (any(bad)) print(res[bad])
write.csv(dplyr::bind_rows(res[!bad]), sprintf("out/ga_%s_extra_oof%s.csv", SET, if (nzchar(Sys.getenv("GA_ONE"))) "_test" else if (nzchar(Sys.getenv("GA_JOBS"))) paste0("_", Sys.getenv("GA_JOBS")) else ""), row.names = FALSE)
cat("done\n")
