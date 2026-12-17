import sqlite3

ARSENAL = """
SELECT pitch_type,
       MAX(pitch_name) AS pitch_name,
       COUNT(*)        AS pitches,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS mix_pct
FROM pitches
WHERE pitcher_id = :player_id
GROUP BY pitch_type
ORDER BY pitches DESC, pitch_type
"""


def get_player(conn: sqlite3.Connection, player_id: int) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT player_id, full_name FROM players WHERE player_id = ?", (player_id,)
    ).fetchone()


def get_arsenal(conn: sqlite3.Connection, player_id: int) -> list[dict]:
    rows = conn.execute(ARSENAL, {"player_id": player_id})
    return [dict(r) for r in rows]