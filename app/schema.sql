CREATE TABLE IF NOT EXISTS players (
    player_id INTEGER PRIMARY KEY,          -- MLBAM id
    full_name TEXT                          -- NULL until seen as a pitcher
) STRICT;

CREATE TABLE IF NOT EXISTS games (
    game_pk   INTEGER PRIMARY KEY,
    game_date TEXT NOT NULL CHECK (game_date IS date(game_date)),
    home_team TEXT NOT NULL,
    away_team TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS pitches (
    game_pk           INTEGER NOT NULL REFERENCES games(game_pk),
    at_bat_number     INTEGER NOT NULL CHECK (at_bat_number >= 1),
    pitch_number      INTEGER NOT NULL CHECK (pitch_number >= 1),
    pitcher_id        INTEGER NOT NULL REFERENCES players(player_id),
    batter_id         INTEGER NOT NULL REFERENCES players(player_id),
    batter_hand       TEXT    NOT NULL CHECK (batter_hand IN ('L','R')),
    pitcher_hand      TEXT    NOT NULL CHECK (pitcher_hand IN ('L','R')),
    pitch_type        TEXT    NOT NULL CHECK (length(pitch_type) = 2),
    pitch_name        TEXT,
    release_speed     REAL CHECK (release_speed BETWEEN 30 AND 110),
    release_spin_rate REAL CHECK (release_spin_rate BETWEEN 0 AND 4000),
    result_type       TEXT    NOT NULL CHECK (result_type IN ('B','S','X')),
    description       TEXT    NOT NULL,
    events            TEXT,
    is_swing          INTEGER NOT NULL CHECK (is_swing IN (0,1)),
    is_whiff          INTEGER NOT NULL CHECK (is_whiff IN (0,1)),
    PRIMARY KEY (game_pk, at_bat_number, pitch_number),
    CHECK (is_whiff <= is_swing)
) STRICT;

CREATE INDEX IF NOT EXISTS ix_pitches_arsenal
    ON pitches (pitcher_id, pitch_type, batter_hand);
CREATE INDEX IF NOT EXISTS ix_pitches_game_pitcher
    ON pitches (game_pk, pitcher_id);