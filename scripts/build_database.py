#!/usr/bin/env python3
"""Build the local DuckDB database from the verified source CSV files."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
TARGET = ROOT / "data" / "duckdb" / "manufacturing.duckdb"
EXPECTED_ROWS = {"response": 2638, "equipment1": 170896, "equipment2": 232144}


def quote(path: Path) -> str:
    return "'" + str(path).replace("'", "''") + "'"


def build(force: bool = False) -> None:
    if TARGET.exists() and not force:
        print(f"Database already exists: {TARGET}")
        return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    temporary = TARGET.with_suffix(".tmp.duckdb")
    temporary.unlink(missing_ok=True)

    connection = duckdb.connect(str(temporary))
    try:
        for table in EXPECTED_ROWS:
            source = RAW / f"{table}.csv"
            if not source.exists():
                raise FileNotFoundError(
                    f"Missing source file: {source}. Run scripts/fetch_data.py first."
                )
            connection.execute(f"""
                CREATE TABLE {table} AS
                SELECT *
                FROM read_csv({quote(source)}, delim = ';', header = true, auto_detect = true)
                """)

        connection.execute("CREATE INDEX response_keys ON response(lot, wafer)")
        connection.execute("CREATE INDEX equipment1_keys ON equipment1(lot, wafer)")
        connection.execute("CREATE INDEX equipment2_keys ON equipment2(lot, wafer)")

        counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in EXPECTED_ROWS
        }
        if counts != EXPECTED_ROWS:
            raise RuntimeError(
                f"Unexpected row counts: expected {EXPECTED_ROWS}, got {counts}"
            )
        connection.execute("CHECKPOINT")
    finally:
        connection.close()

    os.replace(temporary, TARGET)
    print(json.dumps({"database": str(TARGET), "rows": EXPECTED_ROWS}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force", action="store_true", help="Rebuild an existing database"
    )
    args = parser.parse_args()
    build(force=args.force)


if __name__ == "__main__":
    main()
