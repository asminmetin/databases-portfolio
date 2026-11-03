import csv
import sqlite3

DB_PATH = "Module04/edge.db"
CSV_PATH = "Module04/readings.csv"

UPSERT_SQL = """
INSERT INTO reading (sensor_id, ts, value, interval_s)
VALUES (?, ?, ?, ?)
ON CONFLICT(sensor_id, ts)
DO UPDATE SET
    value = excluded.value,
    interval_s = excluded.interval_s;
"""

with sqlite3.connect(DB_PATH) as conn:
    conn.execute("PRAGMA foreign_keys = ON")

    with open(CSV_PATH, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        rows = [
            (
                int(row["sensor_id"]),
                row["ts"],
                float(row["value"]),
                int(row["interval_s"]),
            )
            for row in reader
        ]

    conn.executemany(UPSERT_SQL, rows)

print(f"Processed {len(rows)} readings.")
