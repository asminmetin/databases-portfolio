
"""Export 2 million SQLite rows to CSV, then convert CSV to Parquet."""

from pathlib import Path
import sqlite3
import csv
import duckdb

BASE_DIR = Path(__file__).resolve().parent

DB_FILE = BASE_DIR / "history.db"
CSV_FILE = BASE_DIR / "history_2m.csv"
PARQUET_FILE = BASE_DIR / "history.parquet"

# 1. Export SQLite data to CSV using Python's built-in sqlite3
print("Step 1: Exporting SQLite data to CSV...")

sqlite_con = sqlite3.connect(DB_FILE)
cursor = sqlite_con.execute("SELECT * FROM report_history")

columns = [description[0] for description in cursor.description]
row_count = 0

with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(columns)

    while True:
        batch = cursor.fetchmany(10_000)
        if not batch:
            break

        writer.writerows(batch)
        row_count += len(batch)

sqlite_con.close()

print(f"CSV rows: {row_count:,}")
print(f"CSV size: {CSV_FILE.stat().st_size / (1024 * 1024):.2f} MB")

# 2. Convert CSV to Parquet using DuckDB
print("\nStep 2: Converting CSV to Parquet...")

csv_path = str(CSV_FILE).replace("'", "''")
parquet_path = str(PARQUET_FILE).replace("'", "''")

con = duckdb.connect()

if PARQUET_FILE.exists():
    PARQUET_FILE.unlink()

con.execute(f"""
    COPY (
        SELECT *
        FROM read_csv_auto('{csv_path}')
    )
    TO '{parquet_path}'
    (FORMAT PARQUET, COMPRESSION ZSTD)
""")

parquet_rows = con.execute(
    f"SELECT COUNT(*) FROM read_parquet('{parquet_path}')"
).fetchone()[0]

con.close()

# 3. Report and verify
print("\nConversion completed!")
print(f"SQLite source rows: {row_count:,}")
print(f"Parquet rows:       {parquet_rows:,}")
print(f"CSV size:           {CSV_FILE.stat().st_size / (1024 * 1024):.2f} MB")
print(f"Parquet size:       {PARQUET_FILE.stat().st_size / (1024 * 1024):.2f} MB")

if row_count == parquet_rows == 2_000_000:
    print("\nSUCCESS: All 2 million rows were exported correctly.")
else:
    print("\nWARNING: The row counts do not match the expected result.")
