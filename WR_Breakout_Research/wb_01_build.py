"""WR breakout research, step 1a: build the WR season table and the candidate signal table.

Research only (Kyle 2026-12-05). Nothing here feeds the site or the live values.
Sources (all nflverse, CC BY 4.0): stats_player_week_YYYY (2008-2026 to date), play_by_play_YYYY (2011-2026 to date),
roster_weekly_YYYY (2012-2026, week-1 rosters = who is on the team when the next season starts), players, nfldata games.csv
(starting QB and head coach per game).
Run: python3 wb_01_build.py <nflverse_dir>   ->  out/wb_seasons.csv (all WR seasons), out/wb_signals.csv (season-t signals)
"""
import os, sys, numpy as np, pandas as pd
POS = os.environ.get("POS", "WR"); SUF = "" if POS == "WR" else "_" + POS   # step 5 (12-06): RB / TE tables for pooling
D = sys.argv[1] if len(sys.argv) > 1 else "../../nfl"
FIX = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}
fix = lambda s: s.replace(FIX)
STAT_YEARS, PBP_YEARS = range(2008, 2027), range(2011, 2027)   # 2026 (weeks 1-13 so far): outcomes for 2025 rows, signals for the 2027 list

# ---------------- weekly fantasy points (full PPR, nflverse definition = live models) ----------------
w = pd.concat([pd.read_parquet(f"{D}/stats_player_week_{y}.parquet",
                               columns=["player_id", "player_display_name", "position", "season", "week", "season_type",
                                        "team", "game_id", "carries", "targets", "receptions", "receiving_yards", "receiving_tds",
                                        "fantasy_points_ppr"]) for y in STAT_YEARS])
w = w[w.season_type == "REG"].copy(); w["team"] = fix(w.team)
pl = pd.read_parquet(f"{D}/players.parquet", columns=["gsis_id", "display_name", "position", "birth_date", "draft_year",
                                                      "draft_round", "draft_pick", "draft_team", "rookie_season"])
pl = pl.rename(columns={"gsis_id": "player_id", "position": "pos_now"})
# season position = most common weekly position label
posmode = w.groupby(["player_id", "season"]).position.agg(lambda s: s.mode().iat[0]).rename("pos")
seas = w.groupby(["player_id", "season"]).agg(g=("week", "nunique"), pts=("fantasy_points_ppr", "sum"), car=("carries", "sum"),
                                              name=("player_display_name", "last")).reset_index()
seas = seas.join(posmode, on=["player_id", "season"])
# half-season splits by games played (first half of his games vs second half), used for the "make it stick" rule
w = w.sort_values(["player_id", "season", "week"])
w["gi"] = w.groupby(["player_id", "season"]).cumcount()
w["gn"] = w.groupby(["player_id", "season"]).week.transform("size")
w["half"] = np.where(w.gi < w.gn / 2, 1, 2)
h = w.groupby(["player_id", "season", "half"]).agg(hg=("week", "size"), hp=("fantasy_points_ppr", "sum")).reset_index()
h["hppg"] = h.hp / h.hg
hh = h.pivot(index=["player_id", "season"], columns="half", values=["hppg", "hg"])
hh.columns = [f"{a}{b}" for a, b in hh.columns]
seas = seas.merge(hh.reset_index(), on=["player_id", "season"], how="left")
# weekly volatility
vol = w.groupby(["player_id", "season"]).fantasy_points_ppr.agg(["mean", "std"])
seas = seas.merge((vol["std"] / vol["mean"].replace(0, np.nan)).rename("wk_cv").reset_index(), on=["player_id", "season"], how="left")
main_team = w.groupby(["player_id", "season"]).team.agg(lambda s: s.value_counts().index[0]).rename("team")
last_team = w.groupby(["player_id", "season"]).team.last().rename("team_last")
seas = seas.join(main_team, on=["player_id", "season"]).join(last_team, on=["player_id", "season"])
seas = seas.merge(pl, on="player_id", how="left")
# rushing share of his main team's carries (step 5: RB / TE pooling; WRs ~0)
tcar = w.groupby(["team", "season"]).carries.sum().rename("team_car").reset_index()
seas = seas.merge(tcar, on=["team", "season"], how="left"); seas["rush_share"] = seas.car.fillna(0) / seas.team_car.replace(0, np.nan)
seas["ppg"] = seas.pts / seas.g
seas.to_csv("out/wb_seasons.csv", index=False)
print("seasons", seas.shape)

# ---------------- play-by-play signals ----------------
PBP = ["game_id", "season", "season_type", "week", "posteam", "play_type", "pass_attempt", "two_point_attempt", "sack",
       "receiver_player_id", "passer_player_id", "complete_pass", "air_yards", "yards_after_catch", "yards_gained",
       "yardline_100", "pass_touchdown", "cp", "xyac_mean_yardage", "qb_dropback"]
tg_all = []
for y in PBP_YEARS:
    p = pd.read_parquet(f"{D}/play_by_play_{y}.parquet", columns=PBP)
    p = p[(p.season_type == "REG") & (p.two_point_attempt != 1)].copy(); p["posteam"] = fix(p.posteam)
    tg_all.append(p[(p.pass_attempt == 1) & (p.sack != 1) & p.receiver_player_id.notna()])
T = pd.concat(tg_all, ignore_index=True)
T["air"] = T.air_yards.clip(lower=0).fillna(0)
T["rz"] = (T.yardline_100 <= 20).astype(int)
T["ez"] = (T.air_yards.notna() & (T.air_yards >= T.yardline_100)).astype(int)    # thrown into the end zone
T["rec_yds"] = np.where(T.complete_pass == 1, T.yards_gained, 0)
# expected TD per target: all targets 2011-2025, by field position x depth bucket (descriptive baseline)
T["yl_b"] = pd.cut(T.yardline_100, [0, 2, 5, 10, 20, 40, 60, 80, 100], include_lowest=True).astype(str)
T["ay_b"] = pd.cut(T.air_yards.fillna(0), [-99, 0, 9, 19, 99]).astype(str)
T["xtd"] = T.groupby(["yl_b", "ay_b"]).pass_touchdown.transform("mean")
T["cre"] = np.where(T.cp.notna(), T.complete_pass - T.cp, np.nan)
T["yacoe"] = np.where((T.complete_pass == 1) & T.xyac_mean_yardage.notna(), T.yards_after_catch - T.xyac_mean_yardage, np.nan)
# team totals per game -> shares over the games each player was targeted in (share "when active")
tgm = T.groupby(["game_id", "posteam"]).agg(tm_tgt=("play_type", "size"), tm_air=("air", "sum"), tm_rz=("rz", "sum"),
                                            tm_ez=("ez", "sum")).reset_index()
pg = T.groupby(["receiver_player_id", "season", "game_id", "posteam"]).agg(
    tgt=("play_type", "size"), air=("air", "sum"), rz=("rz", "sum"), ez=("ez", "sum"), rec=("complete_pass", "sum"),
    yds=("rec_yds", "sum"), td=("pass_touchdown", "sum"), xtd=("xtd", "sum"), cre=("cre", "sum"),
    cre_n=("cre", "count"), yacoe=("yacoe", "sum"), yacoe_n=("yacoe", "count"), week=("week", "first")).reset_index()
pg = pg.merge(tgm, on=["game_id", "posteam"]).rename(columns={"receiver_player_id": "player_id"})
# halves by targeted games (for the target-share trend)
pg = pg.sort_values(["player_id", "season", "week"])
pg["gi"] = pg.groupby(["player_id", "season"]).cumcount(); pg["gn"] = pg.groupby(["player_id", "season"]).week.transform("size")
pg["half"] = np.where(pg.gi < pg.gn / 2, 1, 2)
S = pg.groupby(["player_id", "season"]).agg(tgt=("tgt", "sum"), air=("air", "sum"), rz=("rz", "sum"), ez=("ez", "sum"),
                                            rec=("rec", "sum"), yds=("yds", "sum"), td=("td", "sum"), xtd=("xtd", "sum"),
                                            cre=("cre", "sum"), cre_n=("cre_n", "sum"), yacoe=("yacoe", "sum"),
                                            yacoe_n=("yacoe_n", "sum"), tm_tgt=("tm_tgt", "sum"), tm_air=("tm_air", "sum"),
                                            tm_rz=("tm_rz", "sum"), tm_ez=("tm_ez", "sum"), tgt_games=("game_id", "nunique")).reset_index()
S["tgt_share"] = S.tgt / S.tm_tgt
S["air_share"] = S.air / S.tm_air.replace(0, np.nan)
S["wopr"] = 1.5 * S.tgt_share + 0.7 * S.air_share
S["rz_share"] = S.rz / S.tm_rz.replace(0, np.nan)
S["ez_share"] = S.ez / S.tm_ez.replace(0, np.nan)
S["rz_tgt_pg"] = S.rz / S.tgt_games; S["ez_tgt_pg"] = S.ez / S.tgt_games
S["adot"] = S.air / S.tgt
S["ypt"] = S.yds / S.tgt
S["catch_oe"] = S.cre / S.cre_n.replace(0, np.nan)            # catch rate over expected (nflverse cp model)
S["yac_oe"] = S.yacoe / S.yacoe_n.replace(0, np.nan)          # YAC per catch over expected (nflverse xYAC model)
S["td_oe"] = S.td - S.xtd                                     # touchdowns over expected (count)
S["td_oe_rate"] = S.td_oe / S.tgt
hs = pg.groupby(["player_id", "season", "half"]).agg(t=("tgt", "sum"), tt=("tm_tgt", "sum")).reset_index()
hs["sh"] = hs.t / hs.tt
hs = hs.pivot(index=["player_id", "season"], columns="half", values="sh").rename(columns={1: "tgt_share_h1", 2: "tgt_share_h2"}).reset_index()
S = S.merge(hs, on=["player_id", "season"], how="left")
S["tgt_share_trend"] = S.tgt_share_h2 - S.tgt_share_h1

# team context per season
team = T.groupby(["posteam", "season"]).agg(team_tgt=("play_type", "size"), team_games=("game_id", "nunique")).reset_index()
team["team_tgt_pg"] = team.team_tgt / team.team_games
team = team.rename(columns={"posteam": "team"})
# each player's season targets by team (for vacated targets)
pt = T.groupby(["receiver_player_id", "posteam", "season"]).size().rename("t").reset_index().rename(
    columns={"receiver_player_id": "player_id", "posteam": "team"})

# ---------------- offseason change signals (known when season t+1 starts) ----------------
ro = []
for y in range(2012, 2027):
    r = pd.read_parquet(f"{D}/roster_weekly_{y}.parquet", columns=["season", "team", "gsis_id", "week", "game_type", "status"])
    r = r[r.game_type == "REG"]; r = r[r.week == r.week.min()]
    ro.append(r)
R1 = pd.concat(ro); R1["team"] = fix(R1.team)
R1 = R1.dropna(subset=["gsis_id"]).drop_duplicates(["gsis_id", "season"])[["gsis_id", "season", "team"]].rename(
    columns={"gsis_id": "player_id", "team": "team_wk1"})
g = pd.read_csv(f"{D}/games.csv"); g = g[g.game_type == "REG"]
gl = pd.concat([g[["season", "week", "home_team", "home_qb_id", "home_coach"]].set_axis(["season", "week", "team", "qb", "coach"], axis=1),
                g[["season", "week", "away_team", "away_qb_id", "away_coach"]].set_axis(["season", "week", "team", "qb", "coach"], axis=1)])
gl["team"] = fix(gl.team)
qb_main = gl.groupby(["team", "season"]).qb.agg(lambda s: s.value_counts().index[0]).rename("qb_main")
first = gl.sort_values("week").groupby(["team", "season"]).first()
last = gl.sort_values("week").groupby(["team", "season"]).last()
# vacated targets: share of team's season-t targets from players NOT on its week-1 roster in t+1
pt2 = pt.copy(); pt2["season_n"] = pt2.season + 1
pt2 = pt2.merge(R1.rename(columns={"season": "season_n"}), on=["player_id", "season_n"], how="left")
pt2["left"] = np.where(pt2.season_n > R1.season.max(), np.nan, (pt2.team_wk1 != pt2.team).astype(float))   # next season not started: unknown
vac = pt2.groupby(["team", "season"]).apply(lambda d: pd.Series({"vac_tgt": (d.t * d.left).sum(min_count=1), "tm_t": d.t.sum()}),
                                           include_groups=False).reset_index()
vac["vacated_share"] = vac.vac_tgt / vac.tm_t
# team target leader (any position) and whether he left
lead = pt.sort_values("t").groupby(["team", "season"]).tail(1)[["team", "season", "player_id", "t"]].rename(
    columns={"player_id": "leader_id", "t": "leader_t"})
lead = lead.merge(pt2[["player_id", "team", "season", "left"]].rename(columns={"player_id": "leader_id", "left": "leader_left"}),
                  on=["leader_id", "team", "season"], how="left")

# ---------------- assemble WR signal table, season t = 2012..2025 ----------------
wr = seas[(seas.pos == POS) & seas.season.between(2012, 2026)].copy()   # 2026 rows: partial season, no t+1 yet
wr = wr.merge(S, on=["player_id", "season"], how="left")
wr = wr.merge(team[["team", "season", "team_tgt_pg"]], on=["team", "season"], how="left")
# next-season team (week-1 roster; fallback = no roster row -> NaN)
nxt = R1.rename(columns={"season": "season_n"}); wr["season_n"] = wr.season + 1
wr = wr.merge(nxt, on=["player_id", "season_n"], how="left")
wr["team_change"] = np.where(wr.team_wk1.isna(), np.nan, (wr.team_wk1 != wr.team_last).astype(float))
wr["team_next"] = wr.team_wk1.fillna(wr.team_last)
# opportunity on the team he plays for next season (vacated targets / leader of that team in season t)
wr = wr.merge(vac[["team", "season", "vacated_share"]].rename(columns={"team": "team_next"}), on=["team_next", "season"], how="left")
wr = wr.merge(lead.rename(columns={"team": "team_next"}), on=["team_next", "season"], how="left")
wr["is_leader"] = (wr.leader_id == wr.player_id).astype(int)
wr["leader_left"] = np.where(wr.is_leader == 1, 0, wr.leader_left)   # his own departure is not an opening
# QB / head-coach change between his season-t team (last team) and his week-1 team in t+1
qm = qb_main.reset_index()
wr = wr.merge(qm.rename(columns={"team": "team_last", "qb_main": "qb_t"}), on=["team_last", "season"], how="left")
f1 = first.reset_index()[["team", "season", "qb", "coach"]].rename(columns={"team": "team_next", "season": "season_n", "qb": "qb_next_wk1", "coach": "hc_next"})
l1 = last.reset_index()[["team", "season", "coach"]].rename(columns={"team": "team_last", "coach": "hc_t"})
wr = wr.merge(f1, on=["team_next", "season_n"], how="left").merge(l1, on=["team_last", "season"], how="left")
wr["qb_change"] = np.where(wr.qb_next_wk1.isna(), np.nan, (wr.qb_next_wk1 != wr.qb_t).astype(float))
wr["hc_change"] = np.where(wr.hc_next.isna(), np.nan, (wr.hc_next != wr.hc_t).astype(float))
# team drafted a WR in rounds 1-2 of the t+1 draft (new competition)
dr = pl[(pl.pos_now == POS) & pl.draft_round.isin([1, 2])].copy(); dr["draft_team"] = fix(dr.draft_team)
drc = dr.groupby(["draft_team", "draft_year"]).size().rename("early_wr_drafted").reset_index().rename(
    columns={"draft_team": "team_next", "draft_year": "season_n"})
wr = wr.merge(drc, on=["team_next", "season_n"], how="left"); wr["early_wr_drafted"] = wr.early_wr_drafted.fillna(0).clip(upper=1)
for c in ["tgt", "rz", "ez"]: wr[c] = wr[c].fillna(0)
wr.drop(columns=["season_n"]).to_csv(f"out/wb_signals{SUF}.csv", index=False)
print("WR signal rows", wr.shape, wr.groupby("season").size().to_dict())
print("coverage:", wr[["tgt_share", "catch_oe", "yac_oe", "vacated_share", "qb_change", "hc_change", "team_change"]].notna().mean().round(3).to_dict())
