"""One wide table: every dataset joined onto one row per player per game.

Base = nflverse weekly player stats (player_week, all positions, regular season).
Everything else is left-joined on player id + season + week, with each source's
columns prefixed so names never collide and you can tell where a stat came from:

  xfp_          ff_opportunity (expected fantasy points, ffopportunity)
  snap_         snap_counts (PFR ids, bridged to gsis ids)
  pfr_pass_ / pfr_rush_ / pfr_rec_ / pfr_def_   PFR advanced stats (bridged)
  ngs_pass_ / ngs_rush_ / ngs_rec_              Next Gen Stats (weekly rows only; top players only)
  inj_          injury report for that week
  game_         schedule context from the player's team's side (home/away, spread, implied total, weather)
  team_         the player's team totals that game (team_week)
  depth_now_    CURRENT depth chart spot (a snapshot, same value on every week's row)

Written by update_data.py to data/latest/csv/player_game_all.csv, which the
workflow uploads to the data-latest release with the other CSVs.
"""
from __future__ import annotations

import polars as pl

KEYS = ["player_id", "season", "week"]


def _keys(df: pl.DataFrame, id_col: str) -> pl.DataFrame:
    return df.rename({id_col: "player_id"}).with_columns(
        pl.col("player_id").cast(pl.Utf8),
        pl.col("season").cast(pl.Int32),
        pl.col("week").cast(pl.Int32),
    )


def _prefixed(df: pl.DataFrame, prefix: str, drop: list[str], keys: list[str] = KEYS) -> pl.DataFrame:
    df = df.drop([c for c in drop if c in df.columns]).unique(keys, keep="first")
    return df.rename({c: f"{prefix}{c}" for c in df.columns if c not in keys})


def _reg(df: pl.DataFrame) -> pl.DataFrame:
    for col in ("season_type", "game_type"):
        if col in df.columns:
            return df.filter(pl.col(col) == "REG")
    return df


def build(raw: dict, players: pl.DataFrame | None) -> pl.DataFrame:
    base = _keys(_reg(raw["player_week"]), "player_id")
    n = base.height
    out = base

    def join(df: pl.DataFrame | None, on: list[str] = KEYS) -> None:
        nonlocal out
        if df is not None and df.height:
            out = out.join(df, on=on, how="left")

    # expected fantasy points
    if raw.get("ff_opportunity") is not None:
        join(_prefixed(_keys(raw["ff_opportunity"], "player_id"), "xfp_",
                       ["posteam", "game_id", "full_name", "position"]))

    # PFR-keyed datasets need the pfr -> gsis bridge
    bridge = None
    if players is not None and "pfr_id" in players.columns:
        bridge = (players.select(pl.col("pfr_id").alias("pfr_player_id"), pl.col("gsis_id").cast(pl.Utf8).alias("gsis"))
                  .drop_nulls().unique("pfr_player_id"))
    pfr_drop = ["game_id", "pfr_game_id", "game_type", "team", "opponent", "player", "pfr_player_name", "position"]
    for name, prefix in [("snap_counts", "snap_"), ("pfr_pass", "pfr_pass_"), ("pfr_rush", "pfr_rush_"),
                         ("pfr_rec", "pfr_rec_"), ("pfr_def", "pfr_def_")]:
        df = raw.get(name)
        if df is None or bridge is None:
            continue
        df = _reg(df).join(bridge, on="pfr_player_id", how="inner").drop("pfr_player_id")
        join(_prefixed(_keys(df, "gsis"), prefix, pfr_drop))

    # Next Gen Stats: week 0 rows are season totals, skip them
    ngs_drop = ["season_type", "player_display_name", "player_position", "team_abbr", "player_first_name",
                "player_last_name", "player_jersey_number", "player_short_name"]
    for name, prefix in [("ngs_passing", "ngs_pass_"), ("ngs_rushing", "ngs_rush_"), ("ngs_receiving", "ngs_rec_")]:
        df = raw.get(name)
        if df is not None:
            df = _keys(_reg(df), "player_gsis_id").filter(pl.col("week") > 0)
            join(_prefixed(df, prefix, ngs_drop))

    # injury report
    if raw.get("injuries") is not None:
        join(_prefixed(_keys(_reg(raw["injuries"]), "gsis_id"), "inj_",
                       ["season_type", "game_type", "team", "position", "full_name", "first_name", "last_name"]))

    # game context from the player's team's side
    sch = raw.get("schedule")
    if sch is not None and "game_id" in out.columns:
        s = sch.select("game_id", "home_team", "away_team", "home_score", "away_score", "spread_line", "total_line",
                       "gameday", "weekday", "gametime", "div_game", "roof", "surface", "temp", "wind",
                       "home_rest", "away_rest")
        out = out.join(s, on="game_id", how="left")
        home = pl.col("team") == pl.col("home_team")
        margin = pl.when(home).then(pl.col("spread_line")).otherwise(-pl.col("spread_line"))
        out = out.with_columns(
            pl.when(home).then(pl.lit("home")).otherwise(pl.lit("away")).alias("game_home_away"),
            margin.alias("game_team_spread"),          # + = team favored by that many points
            pl.col("total_line").alias("game_total_line"),
            ((pl.col("total_line") + margin) / 2).round(2).alias("game_implied_total"),
            pl.when(home).then(pl.col("home_score")).otherwise(pl.col("away_score")).alias("game_team_score"),
            pl.when(home).then(pl.col("away_score")).otherwise(pl.col("home_score")).alias("game_opp_score"),
            pl.when(home).then(pl.col("home_rest")).otherwise(pl.col("away_rest")).alias("game_rest_days"),
            *[pl.col(c).alias(f"game_{c}") for c in ["gameday", "weekday", "gametime", "div_game", "roof", "surface", "temp", "wind"]],
        ).drop("home_team", "away_team", "home_score", "away_score", "spread_line", "total_line", "gameday", "weekday",
               "gametime", "div_game", "roof", "surface", "temp", "wind", "home_rest", "away_rest")

    # the player's team totals that game
    tw = raw.get("team_week")
    if tw is not None:
        t = _reg(tw).with_columns(pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32))
        t = t.drop([c for c in ["season_type", "game_id", "opponent_team"] if c in t.columns]).unique(["season", "week", "team"])
        t = t.rename({c: f"team_{c}" for c in t.columns if c not in ("season", "week", "team")})
        out = out.join(t, on=["season", "week", "team"], how="left")

    # current depth chart spot (best rank if listed twice)
    dc = raw.get("depth_charts")
    if dc is not None and "gsis_id" in dc.columns:
        d = (dc.filter(pl.col("gsis_id").is_not_null())
             .sort(pl.col("pos_rank").cast(pl.Int32, strict=False))
             .unique("gsis_id", keep="first")
             .select(pl.col("gsis_id").cast(pl.Utf8).alias("player_id"),
                     pl.col("pos_abb").alias("depth_now_pos"), pl.col("pos_rank").alias("depth_now_rank")))
        out = out.join(d, on="player_id", how="left")

    if out.height != n:
        raise RuntimeError(f"player_game_all: row count changed {n} -> {out.height} (duplicate join keys)")
    return out
