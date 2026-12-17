import argparse
from pathlib import Path

from app.db import DB_PATH, connect
from app.ingestion import ingest_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Load a Statcast CSV into SQLite")
    parser.add_argument("csv", type=Path, nargs="?", default=Path("data/sample_pitches.csv"))
    parser.add_argument("--db", type=Path, default=DB_PATH)
    args = parser.parse_args()

    conn = connect(args.db)
    try:
        print(f"Loaded {ingest_csv(conn, args.csv)} rows into {args.db}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()