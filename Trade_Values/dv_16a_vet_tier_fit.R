# =============================================================================
# Veteran next-season tier odds, step 1 of 2: FIT (UX spec M7 -> M4, Kyle approved 2026-11-29; RESEARCH_HANDOFF A117, R63)
#
# Elite / Starter / Flex / Bench = next season's finish at the position by total full-PPR points:
#   Elite top QB8 / RB8 / WR12 / TE6, Starter to 16 / 16 / 24 / 12, Flex to 24 / 24 / 36 / 18, Bench = anything else (incl. not playing).
# Method (tested in research/vet_tier_odds/, held-out log loss 0.390 vs 0.405 engine alone and 0.406 last finish alone):
#   odds = 0.5 x recalibrated engine simulation + 0.5 x last-finish table
#   engine simulation: points = games x PPG; PPG ~ Normal(ppg_next, sd[pos]); games share drawn from how players with the same
#     position, games-this-season band and age band played the next season; compared with the median 8th / 16th / 24th ... finisher.
#   recalibration: per cumulative event (Elite, Starter or better, Flex or better), logit(obs) = a + b logit(sim), fit on the
#     simulation's held-out (rolling) predictions.
#   last finish: P(tier next year | finish band this year), add-one smoothed.
# Fit once a year, after the season ends (the past seasons do not change in-season). The weekly step is dv_16_vet_tier_odds.R.
#
# Inputs : history/values/values_S.csv (point-in-time end-of-season snapshots, dynasty rows), the site's data/production.json and
#          data/players.json (actual season totals, nflverse fantasy_points_ppr).
# Output : vt_model.json (next to this script) + a held-out check printed to the console.
# Run    : Rscript dv_16a_vet_tier_fit.R <site root> [history values dir = history/values]
# =============================================================================
suppressMessages(library(jsonlite))
a <- commandArgs(TRUE)
site <- if (length(a) >= 1) a[1] else "../ProspectActuary"
vdir <- if (length(a) >= 2) a[2] else "history/values"
TI <- list(QB = c(8, 16, 24), RB = c(8, 16, 24), WR = c(12, 24, 36), TE = c(6, 12, 18)); POS <- names(TI)
glen <- function(s) ifelse(s < 2021, 16, 17)
set.seed(20261130)

# ---- actual season totals and finishes, by gsis id ----
pj <- fromJSON(file.path(site, "data/players.json"), simplifyVector = FALSE)$players
gs <- vapply(pj, function(p) if (is.null(p$gsis)) NA_character_ else p$gsis, ""); names(gs) <- vapply(pj, `[[`, "", "id")
po <- vapply(pj, `[[`, "", "pos"); names(po) <- names(gs)
pr <- fromJSON(file.path(site, "data/production.json"), simplifyVector = FALSE)
ci <- match(c("season", "games", "ppr_pts"), unlist(pr$cols))
LAST <- pr$last
act <- do.call(rbind, lapply(names(pr$players), function(id) { s <- pr$players[[id]]$s
  data.frame(id = id, gsis = unname(gs[id]), pos = unname(po[id]), season = vapply(s, function(r) as.numeric(r[[ci[1]]]), 0),
             games = vapply(s, function(r) as.numeric(r[[ci[2]]]), 0), pts = vapply(s, function(r) as.numeric(r[[ci[3]]]), 0)) }))
act <- act[act$pos %in% POS, ]
act <- act[order(act$season, act$pos, -act$pts), ]
act$rk <- ave(act$pts, act$season, act$pos, FUN = seq_along)
lineN <- do.call(rbind, lapply(split(act, list(act$season, act$pos), drop = TRUE), function(d)
  data.frame(season = d$season[1], pos = d$pos[1], l1 = d$pts[TI[[d$pos[1]]][1]], l2 = d$pts[TI[[d$pos[1]]][2]], l3 = d$pts[TI[[d$pos[1]]][3]])))
ak <- paste(act$gsis, act$season)

# ---- end-of-season snapshots ----
snap <- do.call(rbind, lapply(2016:(LAST - 2), function(S) { d <- read.csv(file.path(vdir, sprintf("values_%d.csv", S)), stringsAsFactors = FALSE)
  d <- d[d$format == "dynasty" & d$week == max(d$week) & d$pos %in% POS & !is.na(d$ppg_next), ]
  d$S <- S; d[, c("S", "player_id", "name", "pos", "age", "games", "ppg_next", "value_100k")] }))
m1 <- match(paste(snap$player_id, snap$S + 1), ak); m0 <- match(paste(snap$player_id, snap$S), ak)
tier_of <- function(rk, pos) ifelse(is.na(rk), 3, ifelse(rk <= sapply(pos, function(p) TI[[p]][1]), 0, ifelse(rk <= sapply(pos, function(p) TI[[p]][2]), 1,
                                     ifelse(rk <= sapply(pos, function(p) TI[[p]][3]), 2, 3))))
snap$y <- tier_of(act$rk[m1], snap$pos)
snap$g_next <- ifelse(is.na(m1), 0, act$games[m1]); snap$pts_next <- ifelse(is.na(m1), 0, act$pts[m1])
snap$ppg_act <- ifelse(snap$g_next > 0, snap$pts_next / pmax(1, snap$g_next), NA)
gband <- function(g) ifelse(g <= 5, "0-5", ifelse(g <= 11, "6-11", "12+"))
aband <- function(a) ifelse(!is.na(a) & a >= 30, "30+", ifelse(!is.na(a) & a >= 26, "26-29", "<26"))
fband <- function(rk, pos) { n3 <- sapply(pos, function(p) TI[[p]][3])
  ifelse(is.na(rk), "none", c("E", "S", "F", "x")[tier_of(rk, pos) + 1]) |> (\(b) ifelse(b == "x", ifelse(rk <= n3 * 1.5, "near", "deep"), b))() }
snap$gband <- gband(snap$games); snap$aband <- aband(snap$age); snap$fb <- fband(act$rk[m0], snap$pos)
snap$share <- snap$g_next / glen(snap$S + 1)

# ---- model pieces from a training set ----
fit_parts <- function(tr, last_target) {
  sd <- sapply(POS, function(p) { x <- tr[tr$pos == p & tr$g_next >= 6, ]; r <- x$ppg_act - x$ppg_next; r <- r[!is.na(r)]
    if (length(r) > 20) sqrt(mean(r^2)) else 5 })
  ln <- lapply(POS, function(p) { L <- lineN[lineN$pos == p & lineN$season >= 2017 & lineN$season < last_target, c("l1", "l2", "l3")]
    as.numeric(apply(L, 2, median)) }); names(ln) <- POS
  k3 <- paste(tr$pos, tr$gband, tr$aband, sep = "|"); k2 <- paste(tr$pos, tr$gband, sep = "|")
  pools <- c(split(tr$share, k3), split(tr$share, k2), split(tr$share, tr$pos))
  tab <- lapply(split(tr$y, paste(tr$pos, tr$fb, sep = "|")), function(y) tabulate(y + 1, 4) + 1)
  base <- lapply(split(tr$y, tr$pos), function(y) tabulate(y + 1, 4) + 1)
  list(sd = sd, lines = ln, pools = pools, tab = tab, base = base)
}
sim <- function(M, pos, gb, ab, ppg, target, N = 4000) t(vapply(seq_along(pos), function(i) {
  pp <- M$pools[[paste(pos[i], gb[i], ab[i], sep = "|")]]
  if (length(pp) < 30) pp <- M$pools[[paste(pos[i], gb[i], sep = "|")]]
  if (!length(pp)) pp <- M$pools[[pos[i]]]
  g <- round(sample(pp, N, TRUE) * glen(target)); pts <- g * pmax(0, rnorm(N, ppg[i], M$sd[[pos[i]]])); L <- M$lines[[pos[i]]]
  c(mean(pts >= L[1]), mean(pts >= L[2]), mean(pts >= L[3])) }, numeric(3)))
lastfin <- function(M, pos, fb) t(vapply(seq_along(pos), function(i) { v <- M$tab[[paste(pos[i], fb[i], sep = "|")]]
  if (is.null(v)) v <- M$base[[pos[i]]]; cumsum(v / sum(v))[1:3] }, numeric(3)))
lg <- function(p) { p <- pmin(pmax(p, 1e-4), 1 - 1e-4); log(p / (1 - p)) }
recal <- function(cum, co) { r <- sapply(1:3, function(j) plogis(co[[j]][1] + co[[j]][2] * lg(cum[, j]))); if (is.null(dim(r))) r <- matrix(r, 1)
  t(apply(r, 1, cummax)) }
fitco <- function(cum, Y) lapply(1:3, function(j) unname(coef(suppressWarnings(glm(Y[, j] ~ lg(cum[, j]), family = binomial)))))
to4 <- function(c) pmax(cbind(c[, 1], c[, 2] - c[, 1], c[, 3] - c[, 2], 1 - c[, 3]), 1e-6)

# ---- rolling held-out simulation (targets 2019..LAST-1), as in the research ----
oos <- list()
for (t in 2019:(LAST - 1)) { tr <- snap[snap$S + 1 < t, ]; te <- snap[snap$S + 1 == t, ]; if (!nrow(te)) next
  M <- fit_parts(tr, t)
  oos[[as.character(t)]] <- data.frame(te[, c("S", "pos", "name", "y", "value_100k")], A = I(sim(M, te$pos, te$gband, te$aband, te$ppg_next, t)),
                                       B = I(lastfin(M, te$pos, te$fb))) }
O <- do.call(rbind, oos); O$t <- O$S + 1
Y <- sapply(0:2, function(j) as.numeric(O$y <= j))
# held-out check of the blend, targets 2021..: recalibration fit on earlier targets only
chk <- do.call(rbind, lapply(2021:(LAST - 1), function(t) { tr <- O$t < t; te <- O$t == t
  co <- fitco(O$A[tr, , drop = FALSE], Y[tr, , drop = FALSE]); D <- 0.5 * recal(O$A[te, , drop = FALSE], co) + 0.5 * O$B[te, , drop = FALSE]
  ll <- function(c) -mean(log(to4(c)[cbind(seq_len(sum(te)), O$y[te] + 1)]))
  data.frame(target = t, n = sum(te), engine = ll(O$A[te, , drop = FALSE]), last_finish = ll(O$B[te, , drop = FALSE]), blend = ll(D)) }))
cat("Held-out 4-outcome log loss (lower is better):\n"); print(transform(chk, engine = round(engine, 4), last_finish = round(last_finish, 4), blend = round(blend, 4)), row.names = FALSE)
w <- chk$n / sum(chk$n)
cat(sprintf("All %d-%d: engine %.4f  last finish %.4f  blend %.4f  (research: 0.405 / 0.406 / 0.390)\n", 2021, LAST - 1,
            sum(w * chk$engine), sum(w * chk$last_finish), sum(w * chk$blend)))

# ---- final model: every complete season ----
M <- fit_parts(snap, LAST)
co <- fitco(O$A, Y)
out <- list(fit_date = format(Sys.Date()), seasons = sprintf("snapshots 2016-%d, outcomes 2017-%d", LAST - 2, LAST - 1),
            tiers = TI, blend_weight = 0.5, n_rows = nrow(snap), sd = as.list(round(M$sd, 3)), lines = lapply(M$lines, round, 1),
            recal = lapply(co, round, 4), pools = lapply(M$pools, function(x) round(x, 4)),
            last_finish = lapply(M$tab, as.integer), base = lapply(M$base, as.integer))
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA), "vt_model.json")
cat("wrote vt_model.json:", nrow(snap), "snapshot rows; recalibration", paste(sapply(co, function(x) sprintf("a=%.2f b=%.2f", x[1], x[2])), collapse = " | "), "\n")
