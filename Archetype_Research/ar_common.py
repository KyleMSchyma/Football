"""Shared prep for archetype steps 3-4 (same baseline as ar_07_double_count.py)."""
import numpy as np, pandas as pd
BASE = ["ppg", "games", "ppg_prev", "games_prev", "no_prev", "age", "log_pick", "undrafted"]
def load(pos):
    ps = pd.read_csv("ar_player_seasons.csv")
    ps["ppg"] = ps.fantasy_points_ppr / ps.games.replace(0, np.nan)
    nxt = ps[["player_id", "season", "ppg", "games"]].rename(columns={"ppg": "ppg_next", "games": "games_next"}); nxt["season"] -= 1
    prv = ps[["player_id", "season", "ppg", "games"]].rename(columns={"ppg": "ppg_prev", "games": "games_prev"}); prv["season"] += 1
    d = pd.read_csv(f"ar_labels_{pos}.csv")
    d = d.merge(ps[["player_id", "season", "ppg"]], on=["player_id", "season"], how="left")
    d = d.merge(prv, on=["player_id", "season"], how="left").merge(nxt, on=["player_id", "season"], how="left")
    d["no_prev"] = d.ppg_prev.isna().astype(int); d["ppg_prev"] = d.ppg_prev.fillna(0); d["games_prev"] = d.games_prev.fillna(0)
    bd = pd.to_datetime(d.birth_date)
    d["age"] = d.season + 0.67 - (bd.dt.year + bd.dt.dayofyear / 365.25)
    d["age"] = d.age.fillna(d.age.median())
    d["undrafted"] = d.draft_pick.isna().astype(int); d["log_pick"] = np.log(d.draft_pick.fillna(262))
    # next-season qualifying (still a relevant player) from the labelled table
    q = pd.read_csv(f"ar_labels_{pos}.csv")[["player_id", "season"]].assign(qual_next=1); q["season"] -= 1
    d = d.merge(q, on=["player_id", "season"], how="left"); d["qual_next"] = d.qual_next.fillna(0).astype(int)
    d["played_next"] = (d.games_next.fillna(0) >= 1).astype(int)
    return d
