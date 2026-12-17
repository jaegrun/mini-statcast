import csv
import sqlite3
from pathlib import Path

from app.models import PitchRow

UPSERT_GAME = """
INSERT INTO games (game_pk, game_date, home_team, away_team)
VALUES (:game_pk, :game_date, :home_team, :away_team)
ON CONFLICT (game_pk) DO UPDATE SET
    game_date = excluded.game_date,
    home_team = excluded.home_team,
    away_team = excluded.away_team
"""

# COALESCE: a batter row with no name must not erase a name we already have.
UPSERT_PLAYER = """
INSERT INTO players (player_id, full_name) VALUES (?, ?)
ON CONFLICT (player_id) DO UPDATE SET
    full_name = COALESCE(excluded.full_name, players.full_name)
"""

KEY_COLUMNS = ("game_pk", "at_bat_number", "pitch_number")
VALUE_COLUMNS = (
    "pitcher_id", "batter_id", "batter_hand", "pitcher_hand",
    "pitch_type", "pitch_name", "release_speed", "release_spin_rate",
    "result_type", "description", "events", "is_swing", "is_whiff",
)
ALL_COLUMNS = KEY_COLUMNS + VALUE_COLUMNS

# Column names are constants above, never user input. Values are always bound.
UPSERT_PITCH = f"""
INSERT INTO pitches ({", ".join(ALL_COLUMNS)})
VALUES ({", ".join(":" + c for c in ALL_COLUMNS)})
ON CONFLICT ({", ".join(KEY_COLUMNS)}) DO UPDATE SET
    {", ".join(f"{c} = excluded.{c}" for c in VALUE_COLUMNS)}
WHERE ({", ".join("pitches." + c for c in VALUE_COLUMNS)})
   IS NOT ({", ".join("excluded." + c for c in VALUE_COLUMNS)})
"""


def save_pitch(conn: sqlite3.Connection, row: PitchRow) -> None:
    # Parents first, or the foreign keys on pitches will fail.
    conn.execute(UPSERT_GAME, {
        "game_pk": row.game_pk,
        "game_date": row.game_date.isoformat(),
        "home_team": row.home_team,
        "away_team": row.away_team,
    })
    conn.execute(UPSERT_PLAYER, (row.pitcher, row.player_name))
    conn.execute(UPSERT_PLAYER, (row.batter, None))
    conn.execute(UPSERT_PITCH, {
        "game_pk": row.game_pk,
        "at_bat_number": row.at_bat_number,
        "pitch_number": row.pitch_number,
        "pitcher_id": row.pitcher,
        "batter_id": row.batter,
        "batter_hand": row.stand,
        "pitcher_hand": row.p_throws,
        "pitch_type": row.pitch_type,
        "pitch_name": row.pitch_name,
        "release_speed": row.release_speed,
        "release_spin_rate": row.release_spin_rate,
        "result_type": row.type,
        "description": row.description,
        "events": row.events,
        "is_swing": int(row.is_swing),
        "is_whiff": int(row.is_whiff),
    })


def ingest_csv(conn: sqlite3.Connection, csv_path: Path) -> int:
    """Load a CSV in one transaction. Phase 2 adds rejected-row handling."""
    count = 0
    with csv_path.open(encoding="utf-8-sig", newline="") as f, conn:
        for raw in csv.DictReader(f):
            save_pitch(conn, PitchRow.model_validate(raw))
            count += 1
    return count