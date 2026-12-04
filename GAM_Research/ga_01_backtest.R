# =============================================================================
# GAM (generalized additive model) backtest for the prospect tier models (Kyle 2026-12-04, item 4 of his learning
# order; RESEARCH ONLY, nothing live changes).
#   usage: Rscript ga_01_backtest.R pre|post        (run from GAM_Research/)
# Same players, same inputs, same in-fold prep and same folds as PR #75 / PR #78 (Course_Technique_Audit/tests/ct_common.R).
# Every input column is standardized on the training rows. Then, per position:
#   lin      penalized GLM fit by the same engine (mgcv, REML): every continuous input a straight line with its OWN
#            ridge penalty (REML picks how far to shrink each one), the 0/1 flags share one ridge penalty.
#            This is the control: it differs from `gam` ONLY in allowing curves.
#   gam      the GAM: every continuous input (8+ distinct values) gets a smooth curve s(x) (cubic regression spline,
#            5 knots, "cs" shrinkage basis: REML can bend it, straighten it, or shrink it to zero); flags as in lin.
#            Post-draft: log_pick gets a "cr" smooth whose straight-line part is NOT penalized (the live models leave
#            log_pick unpenalized, A8); only its bend is penalized.
#   Both are fit as three yes/no models (top tier, top two, any tier) and made nested afterwards, as ct_01 does,
#   and also as ONE ordinal model (mgcv ocat, tiers 1-4): lin_ord and gam_ord.
# Validation: strict rolling origin (test Y = 2016-2023, train <= Y - 3) and leave-one-class-out (2010-2023).
# Out: out/ga_<set>_oof.csv (player x scheme), out/ga_<set>_fitlog.csv (edf per term, failures).
# Knots (5), basis (cs), REML and the 8-distinct-values rule were fixed before any result was seen.
# =============================================================================
args <- commandArgs(trailingOnly = TRUE); SET <- if (length(args)) args[1] else "pre"
suppressMessages({ library(mgcv); library(parallel) })
source("../Course_Technique_Audit/tests/ct_common.R"); ROOT <- normalizePath("..")
D <- if (SET == "pre") load_pre(ROOT) else load_post(ROOT)
cat("set", SET, sapply(D, function(d) nrow(d$train)), "\n")

design <- function(Xtr, Xte) {
  keep <- apply(Xtr, 2, sd) > 0; Xtr <- Xtr[, keep, drop = FALSE]; Xte <- Xte[, keep, drop = FALSE]
  ce <- colMeans(Xtr); sc <- apply(Xtr, 2, sd); Ztr <- scale(Xtr, ce, sc); Zte <- scale(Xte, ce, sc)
  nu <- apply(Xtr, 2, function(x) length(unique(x)))
  list(Ztr = Ztr, Zte = Zte, cont = colnames(Ztr)[nu >= 8], flag = colnames(Ztr)[nu < 8])
}
# builds the mgcv formula + data. smooth = TRUE -> s() terms, FALSE -> straight lines each with own penalty
mk <- function(ds, Z, y, smooth) {
  dat <- list(y = y); pp <- list(); rhs <- character(0)
  if (length(ds$flag)) { dat$FL <- Z[, ds$flag, drop = FALSE]; pp$FL <- list(diag(length(ds$flag))); rhs <- c(rhs, "FL") }
  cont <- ds$cont; nm <- make.names(cont)
  for (i in seq_along(cont)) dat[[nm[i]]] <- Z[, cont[i]]
  if (smooth) {
    rhs <- c(rhs, ifelse(cont == "log_pick", sprintf("s(%s, bs = 'cr', k = 5)", nm), sprintf("s(%s, bs = 'cs', k = 5)", nm)))
    if ("log_pick" %in% cont) rhs <- c(rhs, "lp_lin")   # unpenalized straight line for log_pick (cr's line is unpenalized anyway)
  } else if (length(cont)) {
    dat$CL <- Z[, cont, drop = FALSE]
    pen <- lapply(seq_along(cont), function(j) { m <- matrix(0, length(cont), length(cont)); if (cont[j] != "log_pick") m[j, j] <- 1; m })
    pen <- pen[cont != "log_pick"]; if (length(pen)) pp$CL <- pen; rhs <- c(rhs, "CL")
  }
  list(dat = dat, pp = pp, f = as.formula(paste("y ~", paste(rhs, collapse = " + "))))
}
fitp <- function(ds, ytr, fam, smooth) {
  m <- mk(ds, ds$Ztr, ytr, smooth)
  if (smooth && "log_pick" %in% ds$cont) { m$f <- update(m$f, . ~ . - lp_lin) }   # cr basis already holds the line
  g <- tryCatch({ setTimeLimit(elapsed = as.numeric(Sys.getenv("GA_LIMIT", "180")), transient = TRUE); on.exit(setTimeLimit(elapsed = Inf), add = TRUE); suppressWarnings(gam(m$f, data = m$dat, family = fam, method = "REML", paraPen = if (length(m$pp)) m$pp else NULL)) },
                error = function(e) NULL)
  if (is.null(g)) return(NULL)
  nd <- mk(ds, ds$Zte, rep(0, nrow(ds$Zte)), smooth)$dat
  list(g = g, pred = predict(g, nd, type = "response"))
}
edf_tab <- function(g, tag) {
  if (is.null(g)) return(NULL); s <- summary(g)$s.table; if (is.null(s)) return(NULL)
  data.frame(tag, term = sub("^s\\((.*)\\)$", "\\1", rownames(s)), edf = s[, "edf"], p = s[, "p-value"])
}

one_fold <- function(trc, tec, scheme, Y) {
  out <- list(); logs <- list()
  for (P in if (nzchar(Sys.getenv("GA_POS"))) Sys.getenv("GA_POS") else POSITIONS) {
    d <- D[[P]]; tr <- d$raw[trc(d$raw$class), ]; te <- d$raw[tec(d$raw$class), ]; if (!nrow(te)) next
    pp <- d$prep(tr, te); ds <- design(pp$Xtr, pp$Xte)
    o <- data.frame(pos = P, id = d$train$id[tec(d$raw$class)], class = te$class, tier = te$tier, scheme = scheme)
    for (k in 1:3) { y <- as.integer(tr$tier <= k); o[[paste0("y", k)]] <- as.integer(te$tier <= k); o[[paste0("p", k, "_null")]] <- mean(y)
      for (v in c("lin", "gam")) { f <- fitp(ds, y, binomial(), v == "gam")
        o[[paste0("p", k, "_", v)]] <- if (is.null(f)) mean(y) else as.numeric(f$pred)
        logs[[length(logs) + 1]] <- data.frame(scheme, Y, pos = P, model = v, target = k, ok = !is.null(f))
        if (v == "gam" && !is.null(f)) logs[[length(logs) + 1]] <- cbind(data.frame(scheme, Y, pos = P, model = v, target = k, ok = TRUE), edf_tab(f$g, "x")[, -1]) } }
    for (v in c("lin", "gam")) {   # ordinal: tier 4 (none) .. 1 (top) as categories 1..4 so a higher score = better
      yo <- 5L - as.integer(tr$tier); f <- fitp(ds, yo, ocat(R = 4), v == "gam"); nm <- paste0(v, "_ord")
      if (is.null(f)) { for (k in 1:3) o[[paste0("p", k, "_", nm)]] <- o[[paste0("p", k, "_null")]] } else {
        pr <- f$pred; for (k in 1:3) o[[paste0("p", k, "_", nm)]] <- rowSums(pr[, (5 - k):4, drop = FALSE]) }
      logs[[length(logs) + 1]] <- data.frame(scheme, Y, pos = P, model = nm, target = 0, ok = !is.null(f))
    }
    out[[P]] <- o
  }
  o <- do.call(rbind, out)
  for (m in c("lin", "gam")) { o[[paste0("p2_", m)]] <- pmax(o[[paste0("p2_", m)]], o[[paste0("p1_", m)]]); o[[paste0("p3_", m)]] <- pmax(o[[paste0("p3_", m)]], o[[paste0("p2_", m)]]) }
  list(o = o, log = do.call(dplyr::bind_rows, logs))
}
jobs <- c(lapply(2016:2023, function(Y) list("Rolling", Y)), lapply(2010:2023, function(Y) list("LOCO", Y)))
if (nzchar(Sys.getenv("GA_ONE"))) jobs <- jobs[1]
if (nzchar(Sys.getenv("GA_JOBS"))) jobs <- jobs[sapply(jobs, function(j) paste0(j[[1]], j[[2]]) %in% strsplit(Sys.getenv("GA_JOBS"), ",")[[1]])]
res <- mclapply(jobs, function(j) { t0 <- Sys.time()
  r <- if (j[[1]] == "Rolling") one_fold(function(c) c <= j[[2]] - 3, function(c) c == j[[2]], "Rolling", j[[2]]) else one_fold(function(c) c != j[[2]], function(c) c == j[[2]], "LOCO", j[[2]])
  message(j[[1]], " ", j[[2]], " ", round(difftime(Sys.time(), t0, units = "mins"), 1), " min"); r }, mc.cores = 4, mc.preschedule = FALSE)
bad <- sapply(res, inherits, "try-error"); if (any(bad)) print(res[bad])
oof <- dplyr::bind_rows(lapply(res[!bad], `[[`, "o")); lg <- dplyr::bind_rows(lapply(res[!bad], `[[`, "log"))
write.csv(oof, sprintf("out/ga_%s_oof%s.csv", SET, if (nzchar(Sys.getenv("GA_ONE"))) "_test" else if (nzchar(Sys.getenv("GA_JOBS"))) paste0("_", Sys.getenv("GA_JOBS"), Sys.getenv("GA_POS")) else ""), row.names = FALSE)
write.csv(lg, sprintf("out/ga_%s_fitlog%s.csv", SET, if (nzchar(Sys.getenv("GA_ONE"))) "_test" else if (nzchar(Sys.getenv("GA_JOBS"))) paste0("_", Sys.getenv("GA_JOBS"), Sys.getenv("GA_POS")) else ""), row.names = FALSE)
cat("done", nrow(oof), "fails", sum(!lg$ok[!duplicated(lg[, c("scheme", "Y", "pos", "model", "target")])]), "\n")
