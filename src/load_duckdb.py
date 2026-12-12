"""Lataa uusin raakadata DuckDB:n raw-tauluun."""
from pathlib import Path
import duckdb

RAW_DIR = Path("data/raw")
DB_PATH = "projekti.duckdb"


def main():
    files = sorted(RAW_DIR.glob("tyokay_115d_*.csv"))
    if not files:
        raise FileNotFoundError("Ajoa ensin: python3 src/ingest_tyokay.py")
    latest = files[-1]

    con = duckdb.connect(DB_PATH)
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_tyokay_115d AS
        SELECT
            *,
            '{latest.name}'       AS source_file,
            current_timestamp     AS loaded_at
        FROM read_csv('{latest}', header=true, all_varchar=true)
    """)

    n = con.execute("SELECT count(*) FROM raw_tyokay_115d").fetchone()[0]
    print(f"Ladattu {n} riviä tiedostosta {latest.name}")
    con.close()


if __name__ == "__main__":
    main()