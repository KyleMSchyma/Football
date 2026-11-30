# Charts for tn_01 (run after it)
r <- read.csv("tn_metrics.csv"); b <- read.csv("tn_bootstrap.csv")
pools <- c("Top 12", "Top 24", "Top 48", "All drafted"); col <- c(slot = "#8a8f98", post = "#2a6fdb", mixed = "#e07b00")
png("tn_brier_gap.png", 1600, 900, res = 200); par(mfrow = c(1, 2), mar = c(4.5, 4.5, 3, 1))
for (met in c("brier_any", "brier_top")) {
  x <- b[b$metric == met, ]; sl <- r$brier_any; ttl <- if (met == "brier_any") "Any tier (QB24 / RB24 / WR36 / TE18)" else "Top tier (QB8 / RB8 / WR12 / TE6)"
  plot(NA, xlim = c(0.5, 4.5), ylim = range(c(x$lo, x$hi)) * 1.1, xaxt = "n", xlab = "", ylab = "Brier, model minus draft slot", main = ttl, cex.main = .9)
  axis(1, 1:4, pools, cex.axis = .8); abline(h = 0, lty = 2)
  for (i in 1:4) for (j in 1:2) { cm <- c("post - slot", "mixed - slot")[j]; z <- x[x$pool == pools[i] & x$cmp == cm, ]; xx <- i + c(-.12, .12)[j]
    segments(xx, z$lo, xx, z$hi, col = col[j + 1], lwd = 2); points(xx, z$est, pch = 19, col = col[j + 1]) }
  legend("bottomright", c("post-draft", "mixed (live)"), col = col[2:3], pch = 19, bty = "n", cex = .8)
  mtext("below 0 = model beats draft slot; bars = 95% class bootstrap", 1, 3.2, cex = .65) }
dev.off()
png("tn_calibration.png", 1600, 800, res = 200); par(mfrow = c(1, 2), mar = c(4.5, 4.5, 3, 1))
for (st in c("any", "top")) { a <- r[[paste0("act_", st)]][r$model == "slot"]
  M <- sapply(names(col), function(m) r[[paste0("pred_", st)]][r$model == m])
  barplot(t(cbind(actual = a, M)), beside = TRUE, names.arg = pools, col = c("black", col), ylim = c(0, max(M, a) * 1.15), cex.names = .8,
          main = paste0("Average odds vs actual rate: ", if (st == "any") "any tier" else "top tier"), cex.main = .9, ylab = "share of players")
  legend("topright", c("actual", "slot", "post-draft", "mixed"), fill = c("black", col), bty = "n", cex = .75) }
dev.off()
