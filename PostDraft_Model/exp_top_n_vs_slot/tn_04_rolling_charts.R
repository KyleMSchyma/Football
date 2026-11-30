# Charts for tn_03 (strict rolling test): model minus slot with 95% class-bootstrap intervals
b <- read.csv("tn_rolling_bootstrap.csv"); b <- b[b$unit == "class", ]
pools <- c("Top 12", "Top 24", "Top 48", "All drafted"); cmps <- c("post - slot", "mixed - slot", "post_old - slot")
col <- c("#2a6fdb", "#e07b00", "#8a8f98"); lab <- c("post-draft (live form)", "mixed (live)", "older post-draft (guide's source)")
png("tn_rolling_gap.png", 1800, 900, res = 200); par(mfrow = c(1, 2), mar = c(4.5, 4.5, 3, 1))
for (met in c("brier_any", "auc_any")) { x <- b[b$metric == met, ]
  plot(NA, xlim = c(0.5, 4.5), ylim = range(c(x$lo, x$hi)) * 1.1, xaxt = "n", xlab = "", cex.main = .85,
       ylab = if (met == "brier_any") "Any-tier Brier, model minus slot" else "Any-tier AUC, model minus slot",
       main = if (met == "brier_any") "Calibration + accuracy (below 0 = model better)" else "Ranking (above 0 = model better)")
  axis(1, 1:4, pools, cex.axis = .8); abline(h = 0, lty = 2)
  for (i in 1:4) for (j in 1:3) { z <- x[x$pool == pools[i] & x$cmp == cmps[j], ]; xx <- i + c(-.18, 0, .18)[j]
    segments(xx, z$lo, xx, z$hi, col = col[j], lwd = 2); points(xx, z$est, pch = 19, col = col[j]) }
  legend(if (met == "brier_any") "bottomright" else "bottomleft", lab, col = col, pch = 19, bty = "n", cex = .65) }
mtext("Test classes 2016-2023, each trained only on classes 3+ years earlier; bars = 95% class bootstrap", side = 1, outer = TRUE, line = -1, cex = .6)
dev.off()
