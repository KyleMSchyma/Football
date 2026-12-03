# =============================================================================
# Post-Draft Model -- pd_22: "stat hexagon" player cards (research/graphics only)
#
# One hexagon per player: six of the post-draft model's top football inputs per position.
# Each point = the player's percentile vs every drafted player at his position, 2010-2023
# (the model's training rows), oriented so the outer edge is the "good" football direction
# (earlier pick, younger, faster, more production). Rings = the five-grade scale cut points
# (D 0-25, C 25-65, B 65-85, A 85-95, A+ 95-100).
# Under each axis: up/down arrow + share = how much that input pushes this player's post-draft
# grade up or down, as a share of the total push from all inputs (exact linear SHAP on the
# log-odds scale: beta * (x - training mean) / training SD, missing-value flag included).
# Betas come from pd_post_<pos>_coefs.csv (pd_08 refit of the live post ladder); training
# rows and preprocessing come from the same load_pos() as pd_08. No refit, no ordinalNet needed.
# Players: 2027 mock prospects (pd_post_2027_mock_inputs.csv / _grades.csv).
# Usage: Rscript pd_22_stat_hexagons.R            -> #1 post-draft prospect per position
#        Rscript pd_22_stat_hexagons.R "Arch Manning" "Carnell Tate|2026"
#        HEX_OUT=/some/dir Rscript pd_22_stat_hexagons.R --top48   -> top 48 per class 2010-2027 (all positions,
#          by post-draft percentile), <dir>/top48/<class>/NN_POS_Name.png + hex_values.csv
#        HEX_RANK=rank.csv adds an outside order (class,position,name,pick,value,rank; e.g. site-default Value from
#          Pick_Pocket_Research pp_01 + pp_02, mixed lens, v_sf) -> <dir>/top48_value/
# Outputs: hexagons/hex_<pos>_<name>.png, hexagons/hex_values.csv
# =============================================================================
suppressMessages({ library(dplyr); library(tidyr); library(ggplot2); library(pROC) })
select <- dplyr::select
OUT <- getwd()
POS_DIR <- if (dir.exists("../WR_Model")) c(QB = "../QB_Model", RB = "../RB_Model", WR = "../WR_Model", TE = "../TE_Model") else
  c(QB = "../Football2_QB", RB = "../Football2_RB", WR = "../Football2", TE = "../Football2_TE")
load_pos <- function(POS) {
  old <- setwd(POS_DIR[[POS]]); on.exit(setwd(old))
  e <- new.env()
  if (POS == "WR") {
    tbl <- readRDS("wr_model_table.rds") %>%
      mutate(final_power5 = as.integer(final_power5), combine_invited = as.integer(combine_invited)) %>%
      left_join(read.csv("phase5_finish_targets.csv") %>% select(draft_season, pick, finish_y1, finish_y2, finish_y3, finish_sum_3yr),
                by = c("draft_season", "pick")) %>%
      mutate(best_finish = pmin(finish_y1, finish_y2, finish_y3, na.rm = TRUE),
             tier = case_when(best_finish <= 12 ~ 1L, best_finish <= 24 ~ 2L, best_finish <= 36 ~ 3L, TRUE ~ 4L))
    train <- tbl %>% filter(!is.na(finish_sum_3yr))
    # wr_phase6_tier_ladder.R, verbatim
    drills   <- c("forty", "vertical", "broad_jump", "speed_score")
    pre_num  <- c("age_at_draft", "final_dominator", "best_dominator", "final_yptpa", "breakout_age_filled", "career_rec_yds",
                  "college_seasons", "height_in", "weight_lb", "recruit_rating")
    pre_flag <- c("broke_out", "transferred", "early_declare", "final_power5", "college_matched", "combine_invited",
                  "miss_forty", "miss_vertical", "miss_broad_jump")
    post_num <- c("log_pick", "vacated_target_share", "team_targets_prev")
    num <- c(pre_num, post_num)
    fit_prep <- function(d) {
      med  <- sapply(c(num, drills), function(v) median(d[[v]], na.rm = TRUE))
      flag <- num[sapply(num, function(v) any(is.na(d[[v]])))]
      dm <- as.matrix(d[, drills]); for (v in drills) dm[is.na(dm[, v]), v] <- med[v]
      list(num = num, med = med, flag = flag, pca = prcomp(dm, center = TRUE, scale. = TRUE))
    }
    apply_prep <- function(p, d) {
      out <- data.frame(row.names = seq_len(nrow(d)))
      for (v in p$num) { x <- d[[v]]
        if (v %in% p$flag) out[[paste0("na_", v)]] <- as.integer(is.na(x))
        x[is.na(x)] <- p$med[v]; out[[v]] <- x }
      dm <- as.matrix(d[, drills]); for (v in drills) dm[is.na(dm[, v]), v] <- p$med[v]
      pcs <- predict(p$pca, dm)[, 1:2, drop = FALSE]
      out$athletic_pc1 <- pcs[, 1]; out$athletic_pc2 <- pcs[, 2]
      for (v in pre_flag) out[[v]] <- as.integer(coalesce(as.numeric(d[[v]]), 0))
      as.matrix(out)
    }
    pp <- fit_prep(train); X <- apply_prep(pp, train)
    sc <- apply(X, 2, sd); sc[sc == 0] <- 1; nlam <- 25; pca <- pp$pca
  } else {
    sys.source(paste0(tolower(POS), "_common.R"), envir = e)
    tbl <- e$load_table()
    train <- tbl %>% filter(!is.na(finish_sum_3yr))
    num <- c(e$pre_num, e$post_num)
    pp <- e$fit_prep(train, num); X <- e$apply_prep(pp, train)
    X <- X[, apply(X, 2, sd) > 0, drop = FALSE]; sc <- apply(X, 2, sd); nlam <- 20; pca <- NULL
  }
  X_all <- if (POS == "WR") apply_prep(pp, tbl) else e$apply_prep(pp, tbl)[, colnames(X), drop = FALSE]   # pd_22: every class, incl. 2024-2026
  list(train = train, X = X, ce = colMeans(X), sc = sc, nlam = nlam, pca = pca, tbl = tbl, X_all = X_all)
}

# --- the six hexagon axes per position: variable, label, "good" direction (+1 higher is better) ---
AXES <- list(
  QB = data.frame(v = c("log_pick", "p_comp_pct", "starter_age_filled", "p_rush_yds", "career_rush_yds"),
                  lab = c("DRAFT CAPITAL", "COMPLETION %", "YOUNG STARTER", "RUSHING (BEST YEAR)", "CAREER RUSHING"),
                  good = c(-1, 1, -1, 1, 1)),
  RB = data.frame(v = c("log_pick", "p_rec", "vacated_touch_share", "speed_score", "career_ypc"),
                  lab = c("DRAFT CAPITAL", "RECEIVING", "OPEN TOUCHES", "SPEED SCORE", "YARDS PER CARRY"),
                  good = c(-1, 1, 1, 1, 1)),
  WR = data.frame(v = c("log_pick", "breakout_age_filled", "athletic_pc1", "college_seasons", "age_at_draft"),
                  lab = c("DRAFT CAPITAL", "EARLY BREAKOUT", "ATHLETICISM", "EARLY EXIT", "YOUTH"),
                  good = c(-1, -1, NA, -1, -1)),     # athletic PC1 direction set from its forty loading below
  TE = data.frame(v = c("log_pick", "recruit_rating", "vacated_tgt_share", "cone", "p_rec_share"),
                  lab = c("DRAFT CAPITAL", "RECRUIT PEDIGREE", "OPEN TARGETS", "AGILITY (3-CONE)", "CATCH SHARE"),
                  good = c(-1, 1, 1, -1, 1)))
# sixth axis "OTHER": the summed SHAP of every other model input (incl. missing flags), as a percentile of the
# same sum across the training rows; outward = the other inputs push his grade up more than most.
COMBINE <- c("speed_score", "athletic_pc1", "cone", "forty", "broad_jump", "vertical")
POS_COL <- c(QB = "#C2410C", RB = "#047857", WR = "#1D4ED8", TE = "#7C3AED")
RINGS <- c(D = .25, C = .65, B = .85, A = .95, `A+` = 1)

fmt <- function(v, x) switch(v,
  log_pick = sprintf("pick %d", round(exp(x))), p_comp_pct = sprintf("%.1f%%", 100 * x),
  p_rush_yds = , career_rush_yds = sprintf("%s yds", format(round(x), big.mark = ",")),
  starter_age_filled = , age_at_draft = , breakout_age_filled = sprintf("age %.1f", x),
  p_rec = sprintf("%d catches", round(x)), vacated_touch_share = , vacated_tgt_share = sprintf("%d%% open", round(100 * x)),
  speed_score = sprintf("%.0f", x), career_ypc = sprintf("%.1f ypc", x), broad_jump = sprintf("%.0f in", x),
  athletic_pc1 = "combine PC", college_seasons = sprintf("%d seasons", round(x)), best_dominator = sprintf("%.0f%%", 100 * x),
  recruit_rating = sprintf("%.3f", x), cone = sprintf("%.2f s", x), p_rec_share = sprintf("%.0f%% of catches", 100 * x),
  forty = sprintf("%.2f s", x), sprintf("%.2f", x))

ord <- function(n) paste0(n, ifelse(n %% 100 %in% 11:13, "th", c("th", "st", "nd", "rd", rep("th", 6))[n %% 10 + 1]))
pct_of <- function(ref, v) mean(ref < v) + 0.5 * mean(ref == v)

# --- players: 2027 mock prospects by name, or drafted players 2010-2026 ("Name|class") -------------
args <- commandArgs(trailingOnly = TRUE)
mock_in <- read.csv("pd_post_2027_mock_inputs.csv", stringsAsFactors = FALSE)
mock_gr <- read.csv("pd_post_2027_mock_grades.csv", stringsAsFactors = FALSE)
drafted <- read.csv("pd_post_player_grades.csv", stringsAsFactors = FALSE)
if (!length(args)) {   # default: #1 post-draft grade per position, 2027 mock and 2026 class
  args <- c(mock_gr$name[mock_gr$post_rank_class == 1],
            with(drafted[drafted$class == 2026 & drafted$post_rank_class == 1, ], paste0(name, "|", class)))
}
TOP48 <- length(args) && args[1] == "--top48"   # batch: top 48 per class 2010-2027, all positions, by post-draft percentile
RANK_FILE <- Sys.getenv("HEX_RANK")   # optional: class,position,name,pick,value,rank (e.g. site-default-league Value order)
HEX_DIR <- if (TOP48) file.path(Sys.getenv("HEX_OUT", file.path(OUT, "hexagons")), if (nzchar(RANK_FILE)) "top48_value" else "top48") else file.path(OUT, "hexagons")
if (TOP48) {
  top <- bind_rows(
    drafted %>% mutate(src = "drafted", school = college, where = sprintf("%d draft, pick %d", class, pick),
                       grade = post_grade, pctile = post_pctile) %>% select(src, position, name, class, pick, school, where, grade, pctile),
    mock_gr %>% mutate(src = "mock", class = 2027L, where = sprintf("2027 mock pick %d (%s)", pick, team_abbr),
                       grade = post_grade, pctile = post_pctile) %>% select(src, position, name, class, pick, school, where, grade, pctile)) %>%
    group_by(class) %>% arrange(desc(pctile), pick, .by_group = TRUE) %>% mutate(rank = row_number()) %>% filter(rank <= 48) %>% ungroup()
  if (nzchar(RANK_FILE)) {   # re-rank by an outside Value order instead of the post-draft percentile
    rk <- read.csv(RANK_FILE, stringsAsFactors = FALSE)
    mk_alias <- setNames(mock_gr$name, mock_gr$board_name)
    rk$name <- ifelse(rk$class == 2027 & rk$name %in% names(mk_alias), mk_alias[rk$name], rk$name)
    all_p <- bind_rows(
      drafted %>% mutate(src = "drafted", school = college, where = sprintf("%d draft, pick %d", class, pick),
                         grade = post_grade, pctile = post_pctile) %>% select(src, position, name, class, pick, school, where, grade, pctile),
      mock_gr %>% mutate(src = "mock", class = 2027L, where = sprintf("2027 mock pick %d (%s)", pick, team_abbr),
                         grade = post_grade, pctile = post_pctile) %>% select(src, position, name, class, pick, school, where, grade, pctile))
    top <- rk %>% select(class, position, name, pick, value, rank) %>% inner_join(all_p, by = c("class", "position", "name", "pick"))
    if (nrow(top) != nrow(rk)) { miss <- anti_join(rk, top, by = c("class", "position", "name"))
      stop("rank file rows not matched: ", paste(miss$class, miss$name, collapse = "; ")) }
  }
  args <- character(0)
}
want <- if (TOP48) top else bind_rows(lapply(args, function(a) {
  if (grepl("\\|", a)) { p <- strsplit(a, "\\|")[[1]]
    d <- drafted %>% filter(name == p[1], class == as.integer(p[2]))
    if (!nrow(d)) stop("not found: ", a)
    data.frame(src = "drafted", position = d$position, name = d$name, class = d$class, pick = d$pick, school = d$college,
               where = sprintf("%d draft, pick %d", d$class, d$pick), grade = d$post_grade, pctile = d$post_pctile)
  } else { d <- mock_gr %>% filter(name == a)
    if (!nrow(d)) stop("not in the 2027 mock: ", a, " (drafted players: \"Name|class\")")
    data.frame(src = "mock", position = d$position, name = d$name, class = 2027L, pick = d$pick, school = d$school,
               where = sprintf("2027 mock pick %d (%s)", d$pick, d$team_abbr), grade = d$post_grade, pctile = d$post_pctile)
  }
})) %>% mutate(rank = NA_integer_)
if (!"value" %in% names(want)) want$value <- NA_real_
dir.create(HEX_DIR, showWarnings = FALSE, recursive = TRUE)
skipped <- character(0)

hexpt <- function(r, k) data.frame(x = r * sin(2 * pi * (k - 1) / 6), y = r * cos(2 * pi * (k - 1) / 6))
all_rows <- list()
for (POS in intersect(c("QB", "RB", "WR", "TE"), want$position)) {
  L <- load_pos(POS)
  cf <- read.csv(sprintf("pd_post_%s_coefs.csv", POS), stringsAsFactors = FALSE)
  stopifnot(setequal(cf$column, colnames(L$X)))
  b <- setNames(cf$beta, cf$column)[colnames(L$X)]
  # sanity: the saved SDs are the same training SDs we rebuilt (same rows, same prep)
  sd_gap <- max(abs(signif(L$sc, 4) - setNames(cf$sd, cf$column)[colnames(L$X)]) / L$sc)
  cat(sprintf("[%s] %s training SDs match the pd_08 coefficient file (max rel. gap %.1e)\n", ifelse(sd_gap < 1e-3, "PASS", "FAIL"), POS, sd_gap))
  stopifnot(sd_gap < 1e-3)
  ax <- AXES[[POS]]
  if (POS == "WR") ax$good[ax$v == "athletic_pc1"] <- -sign(L$pca$rotation["forty", 1])   # outward = faster forty
  base_v <- sub("^na_", "", colnames(L$X))
  shap_of <- function(X) { S <- sweep(sweep(X, 2, L$ce), 2, L$sc, "/") %*% diag(b)
    sapply(unique(base_v), function(u) rowSums(S[, base_v == u, drop = FALSE])) }
  sh_train <- shap_of(L$X)
  other_v <- setdiff(colnames(sh_train), ax$v)
  other_train <- rowSums(sh_train[, other_v, drop = FALSE])
  for (i in which(want$position == POS)) {
    P <- want[i, ]
    if (P$src == "mock") {
      xi <- mock_in %>% filter(position == POS, name == P$name, pick == P$pick)
      x <- setNames(xi$value, xi$input)[colnames(L$X)]
    } else {
      j <- which(L$tbl$pfr_player_name == P$name & L$tbl$draft_season == P$class & L$tbl$pick == P$pick)
      if (length(j) != 1) { skipped <- c(skipped, sprintf("%s %s %d (%d matches in the model table)", POS, P$name, P$class, length(j))); next }
      x <- L$X_all[j, ]
    }
    if (anyNA(x) || length(x) != ncol(L$X)) { skipped <- c(skipped, sprintf("%s %s %d (missing inputs)", POS, P$name, P$class)); next }
    sh <- shap_of(matrix(x, 1, dimnames = list(NULL, colnames(L$X))))
    if (is.matrix(sh)) sh <- setNames(as.numeric(sh), colnames(sh))   # one row: sapply already returns a named vector
    tot <- sum(abs(sh))
    rows <- bind_rows(lapply(seq_len(nrow(ax)), function(k) {
      v <- ax$v[k]
      miss <- paste0("na_", v) %in% names(x) && x[[paste0("na_", v)]] == 1
      pending <- P$src == "mock" && v %in% COMBINE          # 2027 combine not run: model uses the position median
      ref <- L$X[, v]; if (paste0("na_", v) %in% colnames(L$X)) ref <- ref[L$X[, paste0("na_", v)] == 0]
      pr <- pct_of(ref, x[[v]])
      pct <- if (miss || pending) NA else if (ax$good[k] > 0) pr else 1 - pr
      data.frame(k = k, variable = v, axis = ax$lab[k], value = x[[v]], pctile = pct, shap = unname(sh[v]),
                 shown = if (pending) "combine pending" else if (miss) "no data" else fmt(v, x[[v]]))
    }))
    o <- sum(sh[other_v])
    rows <- bind_rows(rows, data.frame(k = 6, variable = "other", axis = "OTHER", value = o, pctile = pct_of(other_train, o),
                                       shap = o, shown = sprintf("%d other inputs", length(other_v))))
    rows$share <- abs(rows$shap) / tot
    # clockwise from the top: named inputs by this player's grade push, largest first; OTHER always last (Kyle 12-02)
    rows <- bind_rows(rows %>% filter(variable != "other") %>% arrange(desc(share)), rows %>% filter(variable == "other")) %>%
      mutate(k = row_number(),
             cat_grade = case_when(is.na(pctile) ~ "\u2013", pctile >= .95 ~ "A+", pctile >= .85 ~ "A", pctile >= .65 ~ "B",
                                   pctile >= .25 ~ "C", TRUE ~ "D"))
    all_rows[[length(all_rows) + 1]] <- rows %>% mutate(class_rank = P$rank, rookie_value = P$value, position = POS, name = P$name, class = P$class, grade = P$grade,
                                                        grade_pctile = P$pctile, .before = 1)

    # --- draw ---------------------------------------------------------------------------
    col <- POS_COL[[POS]]
    rings <- bind_rows(lapply(names(RINGS), function(g) bind_rows(lapply(1:7, function(k) hexpt(RINGS[[g]], k))) %>% mutate(g = g)))
    spokes <- bind_rows(lapply(1:6, function(k) rbind(hexpt(0, k), hexpt(1, k)) %>% mutate(k = k)))
    r <- ifelse(is.na(rows$pctile), .5, pmax(rows$pctile, .03))
    poly <- bind_rows(lapply(1:6, function(k) hexpt(r[k], k)))
    pts <- poly %>% mutate(miss = is.na(rows$pctile))
    band_mid <- c(D = .125, C = .45, B = .75, A = .90, `A+` = .975)
    bl <- bind_rows(lapply(names(band_mid), function(g) { p <- hexpt(band_mid[[g]], 1.5) * cos(pi / 6); p$g <- g; p }))
    pl <- ifelse(is.na(rows$pctile), "n/a", ord(round(100 * pmin(rows$pctile, .99))))
    lab_pos <- bind_rows(lapply(1:6, function(k) hexpt(1.1, k))) %>%
      mutate(gtxt = paste0(rows$cat_grade, "\n \n \n "),
             txt = sprintf(" \n%s\n%s \u00B7 %s\n%s %d%% of grade push", rows$axis, rows$shown, pl,
                           ifelse(rows$shap >= 0, "\u25B2", "\u25BC"), round(100 * rows$share)),
             hj = ifelse(abs(x) < .1, .5, ifelse(x > 0, 0, 1)), vj = ifelse(abs(x) < .1, ifelse(y > 0, 0, 1), .5))
    g <- ggplot() +
      geom_polygon(data = rings %>% filter(g == "A+"), aes(x, y), fill = "#F8FAFC", colour = "#0F172A", linewidth = .9) +
      geom_path(data = rings %>% filter(g != "A+"), aes(x, y, group = g), colour = "#94A3B8", linewidth = .35) +
      geom_line(data = spokes, aes(x, y, group = k), colour = "#CBD5E1", linewidth = .35) +
      geom_polygon(data = poly, aes(x, y), fill = col, alpha = .35, colour = col, linewidth = 1.3) +
      geom_point(data = pts, aes(x, y, shape = miss), colour = col, fill = "white", size = 3.2, stroke = 1.4, show.legend = FALSE) +
      scale_shape_manual(values = c(`FALSE` = 19, `TRUE` = 21)) +
      geom_text(data = bl, aes(x, y, label = g), colour = "#64748B", size = 3.2, fontface = "bold", family = "Inter") +
      geom_text(data = lab_pos, aes(x, y, label = txt, hjust = hj, vjust = vj), size = 3.5, lineheight = 1.05, family = "Inter", colour = "#0F172A") +
      geom_text(data = lab_pos, aes(x, y, label = gtxt, hjust = hj, vjust = vj), size = 3.5, lineheight = 1.05, family = "Inter",
                fontface = "bold", colour = col) +   # category grade on the first line, above the axis name
      coord_equal(xlim = c(-1.95, 1.95), ylim = c(-1.45, 1.45), clip = "off") + theme_void(base_family = "Inter") +
      labs(title = sprintf("%s  \u00B7  %s", P$name, POS),
           subtitle = paste0(sprintf("%s \u00B7 %s\nPost-draft grade %s \u00B7 %s percentile vs drafted %ss, 2010-2023",
                                     P$school, P$where, P$grade, ord(round(100 * min(P$pctile, .99))), POS),
                             if (!is.na(P$value)) sprintf("\nRookie Value %s (site default league) \u00B7 #%d in the %d class",
                                                          format(round(P$value), big.mark = ","), P$rank, P$class) else ""),
           caption = paste0(sprintf("Each point: percentile vs every %s drafted 2010-2023 (outer edge = better). Rings = grade cut points D / C / B / A / A+.\n", POS),
                            "OTHER = the combined effect of every remaining model input, ranked the same way.\n",
                            "\u25B2/\u25BC: how much that input pushes his grade up or down, as a share of the total push from all inputs.\nAxes run clockwise from the top by push, largest first; OTHER always last.\n",
                            "Letter above each axis: that input's percentile on the grade scale (A+ 95+, A 85-95, B 65-85, C 25-65, D under 25).\n",
                            "Post-draft model (ordinal elastic net), Prospect Actuary.",
                            if (P$src == "mock") "\nDraft pick from Kyle's 2027 mock; hollow point = combine not run yet (model uses the position average)." else "",
                            if (P$class <= 2023) "\nHeader grade: out-of-class model (never saw his class). Axes: final model, so they can differ slightly." else "")) +
      theme(plot.title = element_text(face = "bold", size = 20, colour = col, margin = margin(b = 4)),
            plot.subtitle = element_text(size = 11.5, colour = "#334155", lineheight = 1.1, margin = margin(b = 10)),
            plot.caption = element_text(size = 8.5, colour = "#64748B", hjust = 0, lineheight = 1.1, margin = margin(t = 12)),
            plot.background = element_rect(fill = "white", colour = NA), plot.margin = margin(18, 24, 14, 24))
    fn <- if (TOP48) { dir.create(file.path(HEX_DIR, P$class), showWarnings = FALSE)
      file.path(HEX_DIR, P$class, sprintf("%02d_%s_%s.png", P$rank, POS, gsub("[^A-Za-z]+", "_", P$name))) } else
      file.path(HEX_DIR, sprintf("hex_%s_%d_%s.png", POS, P$class, gsub("[^A-Za-z]+", "_", P$name)))
    ggsave(fn, g, width = 8, height = 8, dpi = 150, bg = "white", device = ragg::agg_png)
    cat("wrote", fn, "\n"); if (!TOP48) print(rows %>% select(axis, cat_grade, shown, pctile, shap, share) %>% mutate(across(where(is.double), ~ round(.x, 3))), row.names = FALSE)
  }
}
out <- bind_rows(all_rows) %>% mutate(across(where(is.double), ~ signif(.x, 4)))
if (TOP48) out <- out %>% arrange(class, class_rank, k)
write.csv(out, file.path(HEX_DIR, "hex_values.csv"), row.names = FALSE)
cat(sprintf("cards drawn: %d players; skipped: %d\n", length(all_rows), length(skipped))); if (length(skipped)) cat(skipped, sep = "\n")
