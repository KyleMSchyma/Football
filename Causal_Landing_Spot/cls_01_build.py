"""
Causal landing-spot study, step 1: build the data (Kyle's learning item 7, 2026-12-04).

Research only. Builds two tables:

  cls_players.csv  one row per drafted QB/RB/WR/TE 2010-2026 (the post-draft grade file):
                   talent proxies (pre-draft college score, log pick, age), landing-spot measures
                   known at draft time (vacated opportunity at the position, best returning
                   incumbent, prior-year team offense, prior-year team QB scoring), and outcomes
                   (rookie snap share, rookie opportunity share, rookie PPR points per team game,
                   years 1-3 PPG, ever hit a tier).
  cls_all_picks.csv every drafted player 2010-2025 at every position with round, pick, side,
                   rookie and year-2 snap share (2013+), seasons as primary starter (PFR), age.
                   Used for the regression discontinuity at round boundaries.
  cls_player_seasons.csv  QB/RB/WR/TE drafted 2010-2025, one row per player-season (years 1-4):
                   player's opportunity share and PPG plus how much of the position's opportunity
                   the team lost going into that season (excluding the player himself). Used for
                   difference-in-differences.

Set NFLVERSE_DIR to a folder holding draft_picks.csv, player_stats.csv.gz (1999-2024),
stats_player_week_2025.csv, stats_player_week_2026.csv, roster_2009.csv ... roster_2026.csv and
snap_2013.csv ... snap_2026.csv (nflverse-data releases: draft_picks, player_stats, stats_player,
rosters, snap_counts).
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
NV = os.environ.get("NFLVERSE_DIR", os.path.join(HERE, "nflverse"))
TEAM = {"ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA", "STL": "LA", "LAR": "LA",
        "OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "GNB": "GB", "KAN": "KC", "NOR": "NO",
        "NWE": "NE", "SFO": "SF", "TAM": "TB"}
fix = lambda s: s.replace(TEAM)
SKILL = ["QB", "RB", "WR", "TE"]

# ---- weekly stats ------------------------------------------------------------------------
old = pd.read_csv(os.path.join(NV, "player_stats.csv.gz"), low_memory=False).rename(columns={"recent_team": "team"})
new = pd.concat([pd.read_csv(os.path.join(NV, f"stats_player_week_{y}.csv"), low_memory=False) for y in (2025, 2026)])
cols = ["player_id", "position", "team", "season", "week", "season_type", "attempts", "carries", "targets",
        "fantasy_points_ppr"]
w = pd.concat([old[cols], new[cols]])
w = w[(w.season_type == "REG") & (w.season >= 2008)].copy()
for c in ["attempts", "carries", "targets", "fantasy_points_ppr"]:
    w[c] = w[c].fillna(0.0)
w["team"] = fix(w["team"])
# opportunity unit by position: QB pass attempts, RB carries + targets, WR/TE targets
w["opp"] = np.select([w.position == "QB", w.position == "RB"], [w.attempts, w.carries + w.targets], w.targets)
team_games = w.groupby(["season", "team"]).week.nunique().rename("team_games").reset_index()

# player-season-team totals (a traded player has one row per team)
pst = (w[w.position.isin(SKILL)].groupby(["player_id", "position", "season", "team"])
       .agg(opp=("opp", "sum"), pts=("fantasy_points_ppr", "sum"), gp=("week", "nunique")).reset_index())
pos_tot = pst.groupby(["season", "team", "position"]).opp.sum().rename("pos_opp").reset_index()

# ---- season rosters (who is on the team in season Y; approximates 'going into season Y') ---------------------------
ros = []
for y in range(2009, 2027):
    r = pd.read_csv(os.path.join(NV, f"roster_{y}.csv"), low_memory=False)
    # season-level file: one row per player, team = his (last) team that season
    r = r[["season", "team", "gsis_id"]].dropna()
    ros.append(r)
ros = pd.concat(ros)
ros["team"] = fix(ros["team"])
# also count anyone who recorded a stat for the team that season (covers mid-season trades)
ros = pd.concat([ros, w[["season", "team", "player_id"]].rename(columns={"player_id": "gsis_id"})])
ros = ros.drop_duplicates()


def vacated(season, exclude=None):
    """For each team and position: share of season-1 position opportunity whose owner is NOT on the
    team's season roster in `season`, plus the best returning player's season-1 PPG.
    `exclude` (player_id) is left out of both numerator and denominator (for DiD)."""
    prev = pst[pst.season == season - 1]
    on = ros[ros.season == season][["team", "gsis_id"]].assign(ret=1)
    prev = prev.merge(on, left_on=["team", "player_id"], right_on=["team", "gsis_id"], how="left")
    prev["ret"] = prev["ret"].fillna(0)
    return prev


rows = []
for y in range(2010, 2027):
    prev = vacated(y)
    prev["ret_opp"] = prev.opp * prev.ret
    prev["ppg"] = prev.pts / prev.gp.clip(lower=1)
    g = prev.groupby(["team", "position"])
    out = g.agg(prev_opp=("opp", "sum"), ret_opp=("ret_opp", "sum")).reset_index()
    best = (prev[(prev.ret == 1) & (prev.gp >= 4)].groupby(["team", "position"]).ppg.max()
            .rename("incumbent_ppg").reset_index())
    out = out.merge(best, on=["team", "position"], how="left")
    out["incumbent_ppg"] = out["incumbent_ppg"].fillna(0.0)
    out["vacated_share"] = 1 - out.ret_opp / out.prev_opp.replace(0, np.nan)
    out["class"] = y
    rows.append(out)
vac = pd.concat(rows)

# ---- snaps (2013+) -------------------------------------------------------------------------
sn = pd.concat([pd.read_csv(os.path.join(NV, f"snap_{y}.csv")) for y in range(2013, 2027)
                if os.path.getsize(os.path.join(NV, f"snap_{y}.csv")) > 1000])
sn = sn[sn.game_type == "REG"].copy()
sn["team"] = fix(sn["team"])
snap_tg = sn.groupby(["season", "team"]).game_id.nunique().rename("tg").reset_index()
snap_ps = sn.groupby(["pfr_player_id", "season"]).agg(off=("offense_pct", "sum"), dfn=("defense_pct", "sum"),
                                                        gp=("game_id", "nunique")).reset_index()

# ---- draft picks ---------------------------------------------------------------------------
dp = pd.read_csv(os.path.join(NV, "draft_picks.csv"))
dp = dp[dp.season >= 2010].copy()
dp["team"] = fix(dp["team"])
dp = dp.rename(columns={"season": "class"})


def snap_share(df, yr_off):
    """mean snap share over the drafting team's regular-season games in year class+yr_off
    (games missed count as zero; uses the team the player was drafted by for the denominator
    only when the season is complete enough)."""
    s = df[["pfr_player_id", "class", "side", "team"]].copy()
    s["season"] = s["class"] + yr_off
    s = s.merge(snap_ps, on=["pfr_player_id", "season"], how="left")
    s = s.merge(snap_tg.groupby("season").tg.median().rename("lg_games").reset_index(), on="season", how="left")
    share = np.where(s.side == "D", s.dfn, s.off).astype(float)
    share = np.nan_to_num(share, nan=0.0) / s.lg_games.to_numpy()
    share[(s.season < 2013) | (s.season > 2025)] = np.nan
    return np.asarray(share, dtype=float)


allp = dp[["class", "round", "pick", "team", "gsis_id", "pfr_player_id", "pfr_player_name", "position",
           "category", "side", "age", "seasons_started", "games", "w_av"]].copy()
allp["snap_y1"] = snap_share(allp, 0)
allp["snap_y2"] = snap_share(allp, 1)
allp = allp[allp["class"] <= 2025]
allp.to_csv(os.path.join(HERE, "cls_all_picks.csv"), index=False)
print("all picks:", len(allp), " with rookie snaps:", allp.snap_y1.notna().sum())

# ---- skill-position player table ------------------------------------------------------
lso = pd.read_csv(os.path.join(HERE, "..", "Landing_Spot_Offense", "lso_players.csv"))
keep = ["position", "class", "name", "college", "round", "pick", "team", "gsis_id", "pre_score", "pre_pctile",
        "post_score", "pre_grade", "post_grade", "prev_ppg_z", "prev_ppg_QB_z", "rookie_ppg", "y13_ppg",
        "rookie_complete", "y13_complete", "hit_any", "hit_top2", "nfl_tier"]
p = lso[keep].copy()
p["team"] = fix(p["team"])
p = p.merge(vac, on=["class", "team", "position"], how="left")
p["vacated_share"] = p["vacated_share"].fillna(1.0)   # team had no prior-year opportunity at the position
# vacated share at every position (wide), for the placebo test (another position's vacancy)
vw = vac.pivot_table(index=["class", "team"], columns="position", values="vacated_share").add_prefix("vac_").reset_index()
p = p.merge(vw, on=["class", "team"], how="left")
p = p.merge(dp[["class", "pick", "pfr_player_id", "age", "side"]], on=["class", "pick"], how="left")
p["log_pick"] = np.log(p["pick"])
p["snap_y1"] = snap_share(p, 0)
p["snap_y2"] = snap_share(p, 1)

# rookie opportunity share: player's position-type opportunities / team's total of that type
tt = (w.groupby(["season", "team"]).agg(att=("attempts", "sum"), car=("carries", "sum"), tgt=("targets", "sum"))
      .reset_index())
po = (w.groupby(["player_id", "season"]).agg(att=("attempts", "sum"), car=("carries", "sum"),
                                              tgt=("targets", "sum")).reset_index())
r1 = p[["gsis_id", "class", "team", "position"]].merge(po, left_on=["gsis_id", "class"],
                                                        right_on=["player_id", "season"], how="left")
r1 = r1.merge(tt.rename(columns={"att": "t_att", "car": "t_car", "tgt": "t_tgt", "season": "class"}),
              on=["class", "team"], how="left")
for c in ["att", "car", "tgt"]:
    r1[c] = r1[c].fillna(0.0)
p["opp_share_y1"] = np.select([r1.position == "QB", r1.position == "RB"],
                              [r1.att / r1.t_att, (r1.car + r1.tgt) / (r1.t_car + r1.t_tgt)],
                              r1.tgt / r1.t_tgt)
p.loc[p["class"] > 2025, "opp_share_y1"] = np.nan
p.to_csv(os.path.join(HERE, "cls_players.csv"), index=False)
print("skill players:", len(p), " with pre score:", p.pre_score.notna().sum(),
      " vacated non-missing:", p.vacated_share.notna().sum())

# ---- player-seasons for DiD ------------------------------------------------------------
# for each skill player drafted 2010-2025, seasons class..class+3, with his share of the team's
# position opportunity and how much OTHER position opportunity his team lost going into that season
ps = []
base = p[p["class"] <= 2025][["gsis_id", "name", "position", "class", "pick", "pre_score"]].dropna(subset=["gsis_id"])
pst_main = pst.sort_values("opp").groupby(["player_id", "season"]).tail(1)   # main team that season
for k in range(4):
    b = base.copy()
    b["season"] = b["class"] + k
    b["yr"] = k + 1
    b = b[b.season <= 2025]
    b = b.merge(pst_main[["player_id", "season", "team", "opp", "pts", "gp"]],
                left_on=["gsis_id", "season"], right_on=["player_id", "season"], how="left")
    ps.append(b)
ps = pd.concat(ps)
ps = ps.merge(pos_tot, on=["season", "team", "position"], how="left")
ps["share"] = (ps.opp / ps.pos_opp).clip(upper=1.0)   # >1 only when stats list him at another position
ps["ppg"] = ps.pts / ps.gp
# vacated going into season s, excluding the player himself
vrows = []
for y in range(2011, 2026):
    prev = vacated(y)
    prev["season"] = y
    vrows.append(prev[["season", "team", "position", "player_id", "opp", "ret"]])
vr = pd.concat(vrows)
tot = vr.groupby(["season", "team", "position"]).agg(T=("opp", "sum")).reset_index()
lost = vr[vr.ret == 0].groupby(["season", "team", "position"]).agg(L=("opp", "sum")).reset_index()
tl = tot.merge(lost, how="left").fillna({"L": 0})
ps = ps.merge(tl, on=["season", "team", "position"], how="left")
own = vr[["season", "team", "position", "player_id", "opp", "ret"]].rename(columns={"opp": "own_prev", "ret": "own_ret"})
ps = ps.merge(own, on=["season", "team", "position", "player_id"], how="left")
ps["own_prev"] = ps["own_prev"].fillna(0)
ps["vac_other"] = ps.L / (ps["T"] - ps.own_prev).replace(0, np.nan)
ps.drop(columns=["player_id"]).to_csv(os.path.join(HERE, "cls_player_seasons.csv"), index=False)
print("player-seasons:", len(ps), " with team:", ps.team.notna().sum())
