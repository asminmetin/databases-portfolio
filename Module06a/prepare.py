
"""
Module 06a - Round 1: Build the history database.

Source:
    Module05/normalize.db -> report_jobpart (200,000 rows)

Output:
    Module06a/history.db
    Module06a/report_jobpart.csv

The original report is copied 10 times, with each copy
shifted forward by 91 days.
"""

import csv
import hashlib
import json
import sqlite3
from pathlib import Path

# --------------------------------------------------
# 1. Paths and settings
# --------------------------------------------------

HERE = Path(__file__).resolve().parent
SOURCE_DB = HERE.parent / "Module05" / "normalize.db"

HISTORY_DB = HERE / "history.db"
CSV_FILE = HERE / "report_jobpart.csv"

QUARTERS = 10
DAYS_PER_QUARTER = 91
EXPECTED_SOURCE_ROWS = 200_000

COLUMNS = [
    "job_id",
    "machine_id",
    "site",
    "technician",
    "part_no",
    "part_price",
    "done_on",
]


# --------------------------------------------------
# 2. Check the source database
# --------------------------------------------------

if not SOURCE_DB.exists():
    raise SystemExit(f"Source database not found: {SOURCE_DB}")

with sqlite3.connect(SOURCE_DB) as source:
    source_rows = source.execute(
        "SELECT COUNT(*) FROM report_jobpart"
    ).fetchone()[0]

if source_rows != EXPECTED_SOURCE_ROWS:
    raise SystemExit(
        f"Expected {EXPECTED_SOURCE_ROWS:,} source rows, "
        f"but found {source_rows:,}."
    )

print(f"Source rows: {source_rows:,}")


# --------------------------------------------------
# 3. Create the two-million-row history database
# --------------------------------------------------

HISTORY_DB.unlink(missing_ok=True)

with sqlite3.connect(HISTORY_DB) as conn:
    conn.execute("ATTACH DATABASE ? AS m5", (str(SOURCE_DB),))

    conn.execute("""
        CREATE TABLE report_history (
            job_id INTEGER,
            machine_id TEXT,
            site TEXT,
            technician TEXT,
            part_no TEXT,
            part_price REAL,
            done_on TEXT
        )
    """)

    conn.execute(f"""
        INSERT INTO report_history
        SELECT
            r.job_id + n.k * 1000000,
            r.machine_id,
            r.site,
            r.technician,
            r.part_no,
            r.part_price,
            date(r.done_on, '+' || (n.k * {DAYS_PER_QUARTER}) || ' days')
        FROM m5.report_jobpart AS r
        CROSS JOIN (
            WITH RECURSIVE periods(k) AS (
                SELECT 0
                UNION ALL
                SELECT k + 1
                FROM periods
                WHERE k < {QUARTERS - 1}
            )
            SELECT k FROM periods
        ) AS n
    """)

    conn.commit()

    history_rows = conn.execute(
        "SELECT COUNT(*) FROM report_history"
    ).fetchone()[0]

    date_range = conn.execute("""
        SELECT MIN(done_on), MAX(done_on)
        FROM report_history
    """).fetchone()

    print(f"History rows: {history_rows:,}")
    print(f"Date range:   {date_range[0]} to {date_range[1]}")

    if history_rows != source_rows * QUARTERS:
        raise SystemExit("ERROR: History row count does not match expectation.")

    # --------------------------------------------------
    # 4. Compare the original data with the first copy
    # --------------------------------------------------

    def checksum(query):
        digest = hashlib.sha256()

        for row in conn.execute(query):
            encoded = json.dumps(
                row,
                ensure_ascii=False,
                separators=(",", ":")
            ).encode("utf-8")

            digest.update(encoded + b"\n")

        return digest.hexdigest()

    original_checksum = checksum("""
        SELECT job_id, machine_id, site, technician,
               part_no, part_price, done_on
        FROM m5.report_jobpart
        ORDER BY job_id, part_no
    """)

    first_copy_checksum = checksum("""
        SELECT job_id, machine_id, site, technician,
               part_no, part_price, done_on
        FROM report_history
        WHERE job_id < 1000000
        ORDER BY job_id, part_no
    """)

    print("\nData integrity check:")
    print("Original checksum:   ", original_checksum)
    print("First copy checksum: ", first_copy_checksum)
    print("Checksums match:     ", original_checksum == first_copy_checksum)

    if original_checksum != first_copy_checksum:
        raise SystemExit("ERROR: Original and first copy do not match.")

# --------------------------------------------------
# 5. Export the original report to CSV
# --------------------------------------------------

with sqlite3.connect(SOURCE_DB) as source:
    with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow(COLUMNS)

        writer.writerows(
            source.execute("""
                SELECT job_id, machine_id, site, technician,
                       part_no, part_price, done_on
                FROM report_jobpart
                ORDER BY job_id, part_no
            """)
        )

# --------------------------------------------------
# 6. Final summary
# --------------------------------------------------

print("\nFiles created successfully:")
print(f"SQLite database: {HISTORY_DB.name}")
print(f"CSV export:      {CSV_FILE.name}")

print(f"\nSQLite file size: {HISTORY_DB.stat().st_size:,} bytes")
print(f"CSV file size:    {CSV_FILE.stat().st_size:,} bytes")

print("\nRound 1 completed.")
