# =============================================================================
# Homepage snapshot (UX spec M8, Kyle 2026-11-29 "Do M4 and M8 now"; RESEARCH_HANDOFF A120)
# Writes the top 5 rows of each "What changed this week" tab straight into <site>/index.html, so the homepage shows them
# at once (and without JavaScript) instead of "Loading…". The page's script still redraws the tabs from the live files for
# the visitor's league once they load; the snapshot is the site default / reference league and says so.
#   Value movers   : data/movers.csv, dynasty, biggest absolute weekly changes (reference league)
#   Breakout Watch : buy-sell/index.html, the "buys" tables in page order (2026 preseason list)
#   2027 prospects : pre-draft/data/rookie_board_values.csv (pre board, class 2027) by value_100k + pd_player_grades.csv
# Only the text between <!--SNAP:start--> and <!--SNAP:end--> (templates) and <!--SNAPLIST:start/end--> (first tab) changes.
# Run: Rscript rf_05_home_snapshot.R <site root>   (weekly refresh, after the movers and grade files are published)
# =============================================================================
a <- commandArgs(TRUE); site <- if (length(a)) a[1] else "../ProspectActuary"
esc <- function(x) { x <- gsub("&", "&amp;", x, fixed = TRUE); x <- gsub("<", "&lt;", x, fixed = TRUE); x <- gsub(">", "&gt;", x, fixed = TRUE); gsub("\"", "&quot;", x, fixed = TRUE) }
fmt <- function(x) formatC(round(x / 100) * 100, format = "d", big.mark = ",")
fk <- function(x) sprintf("%.1fK", x / 1000)
posb <- function(p) sprintf('<span class="posb" style="color:var(--%s)">%s</span>', p, p)
prof <- function(key) paste0("player/?key=", utils::URLencode(key, reserved = TRUE))
chip <- function(g) if (is.na(g) || g == "") "" else sprintf('<span class="chip %s">%s</span>',
  switch(substr(g, 1, 1), A = "gA", B = "gB", C = "gC", D = "gD", "gF"), esc(g))
li <- function(i, who, v) sprintf('<li><span class="n">%d</span><span class="who">%s</span><span class="v">%s</span></li>', i, who, v)
stamp <- format(Sys.Date(), "%B %d, %Y")
out <- list()

# ---- value movers ----
mv <- tryCatch(read.csv(file.path(site, "data/movers.csv"), stringsAsFactors = FALSE), error = function(e) NULL)
if (!is.null(mv)) mv <- mv[mv$sheet == "dynasty" & !is.na(mv$value_change) & !is.na(mv$value_now), ]
if (!is.null(mv) && nrow(mv)) {
  m <- head(mv[order(-abs(mv$value_change)), ], 5)
  rows <- vapply(seq_len(nrow(m)), function(i) { r <- m[i, ]; c <- r$value_change; up <- c > 0
    pc <- if (!is.na(r$value_before) && r$value_before > 0) sprintf(" (%d%%)", as.integer(floor(abs(100 * c / r$value_before) + 0.5))) else ""
    li(i, sprintf('<a href="%s">%s</a> %s <span class="meta">%s</span>', prof(paste0("tv:", r$name, "|", r$pos)), esc(r$name), posb(r$pos), esc(ifelse(is.na(r$team) | r$team == "", "FA", r$team))),
       sprintf('%s<small class="%s">%s %s%s %s</small>', fmt(r$value_now), if (up) "up" else "down", if (up) "&#9650;" else "&#9660;", fmt(abs(c)), pc, if (up) "increase" else "decrease")) }, "")
  cw <- sub("_week(\\d+)", " (week \\1)", m$compared_with[1])
  out$val <- sprintf('<ol>%s</ol><div class="foot">Dynasty values in the model\'s reference league (12-team superflex PPR, no flex), %s to now. Snapshot of %s. <a href="value-history/">Value history</a></div>',
                     paste(rows, collapse = ""), esc(cw), stamp)
}
# ---- Breakout Watch (buy lists on the static buy-sell page) ----
bs <- tryCatch(paste(readLines(file.path(site, "buy-sell/index.html"), encoding = "UTF-8", warn = FALSE), collapse = "\n"), error = function(e) "")
secs <- regmatches(bs, gregexpr("(?s)<section>.*?</section>", bs, perl = TRUE))[[1]]
bw <- do.call(rbind, lapply(secs, function(s) { h <- sub("(?s).*?<h2>(.*?)</h2>.*", "\\1", s, perl = TRUE); if (!grepl("buys", h, ignore.case = TRUE)) return(NULL)
  trs <- regmatches(s, gregexpr("<tr><td>.*?</tr>", s, perl = TRUE))[[1]]
  do.call(rbind, lapply(trs, function(tr) { td <- gsub("<[^>]+>", "", regmatches(tr, gregexpr("<td[^>]*>.*?</td>", tr, perl = TRUE))[[1]])
    td <- gsub("&gt;", ">", gsub("&lt;", "<", gsub("&amp;", "&", td)))
    if (length(td) < 5) NULL else data.frame(list = h, pos = td[1], name = td[2], chance = td[4], why = td[5]) })) }))
if (!is.null(bw) && nrow(bw)) {
  b <- head(bw, 5)
  rows <- vapply(seq_len(nrow(b)), function(i) { r <- b[i, ]; w <- trimws(strsplit(r$why, ";")[[1]]); w <- paste(head(w[!grepl("P\\(", w)], 2), collapse = "; ")
    li(i, sprintf('<a href="%s">%s</a> %s <span class="meta">%s &middot; %s</span>', prof(paste0("tv:", r$name, "|", r$pos)), esc(r$name), posb(r$pos), esc(r$list), esc(w)),
       sprintf('%s<small class="muted">starter-season chance</small>', esc(r$chance))) }, "")
  out$use <- sprintf('<ol>%s</ol><div class="foot"><span class="status warn">2026 preseason list</span> Made from usage after the 2025 season; not updated during the season. A weekly usage model is not built yet. <a href="buy-sell/">Full Breakout Watch</a></div>', paste(rows, collapse = ""))
}
# ---- 2027 prospects ----
rb <- tryCatch(read.csv(file.path(site, "pre-draft/data/rookie_board_values.csv"), stringsAsFactors = FALSE), error = function(e) NULL)
pg <- tryCatch(read.csv(file.path(site, "pre-draft/data/pd_player_grades.csv"), stringsAsFactors = FALSE), error = function(e) NULL)
if (!is.null(rb) && !is.null(pg)) {
  rb <- rb[rb$board == "pre" & rb$class == 2027 & !is.na(rb$value_100k), ]; rb <- head(rb[order(-rb$value_100k), ], 5)
  g <- pg[pg$class == 2027, ]; m <- match(paste(rb$name, rb$position), paste(g$name, g$position))
  if (nrow(rb)) {
    rows <- vapply(seq_len(nrow(rb)), function(i) { r <- rb[i, ]; gr <- g[m[i], ]
      li(i, sprintf('<a href="%s">%s</a> %s <span class="meta">%s &middot; any-tier %d%%</span>', prof(paste0("pre:", r$name, "|", r$position, "|2027")), esc(r$name), posb(r$position),
                    esc(ifelse(is.na(r$college), "", r$college)), as.integer(floor(100 * ifelse(is.na(gr$p_any), r$p_any, gr$p_any) + 0.5))),
         sprintf('%s %s<small class="muted">grade &middot; value</small>', chip(gr$grade), fk(r$value_100k))) }, "")
    out$pro <- sprintf('<ol>%s</ol><div class="foot">2027 class on the pre-draft (college-only) model, re-graded weekly, ordered by Value in the model\'s reference league (your league once the page loads). Grade ranks within position; Value compares across positions. <a href="pre-draft/?class=2027">Full board</a></div>', paste(rows, collapse = ""))
  }
}
# ---- write into index.html ----
f <- file.path(site, "index.html"); h <- paste(readLines(f, encoding = "UTF-8", warn = FALSE), collapse = "\n")
if (!grepl("<!--SNAP:start-->", h, fixed = TRUE) || !grepl("<!--SNAPLIST:start-->", h, fixed = TRUE)) stop("index.html has no SNAP markers")
if (!length(out)) stop("no snapshot rows could be built")
tpl <- paste(vapply(names(out), function(k) sprintf('<template id="snap-%s">%s</template>', k, out[[k]]), ""), collapse = "")
first <- if (!is.null(out$val)) out$val else '<div class="empty">Loading&hellip;</div>'
rp <- function(h, tag, body) { i <- regexpr(paste0("<!--", tag, ":start-->"), h, fixed = TRUE); j <- regexpr(paste0("<!--", tag, ":end-->"), h, fixed = TRUE)
  paste0(substr(h, 1, i + attr(i, "match.length") - 1), body, substr(h, j, nchar(h))) }
h <- rp(rp(h, "SNAP", tpl), "SNAPLIST", first)
writeLines(enc2utf8(h), f, useBytes = TRUE)
cat("homepage snapshot written:", paste(names(out), collapse = ", "), "\n")
