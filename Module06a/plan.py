
"""Display DuckDB's physical query plan and execution timings."""

from pathlib import Path
import duckdb

here = Path(__file__).parent
pq = here / "report_history.parquet"

if not pq.exists():
    raise FileNotFoundError(f"Parquet file not found: {pq}")

con = duckdb.connect()

print("DuckDB EXPLAIN ANALYZE")
print("Dashboard query:\n")

parquet_path = str(pq).replace("'", "''")

plan = con.execute(f"""
    EXPLAIN ANALYZE
    SELECT
        machine_id,
        site,
        technician,
        SUM(part_price) AS cost
    FROM read_parquet('{parquet_path}')
    GROUP BY machine_id, site, technician
""").fetchone()[1]

print(plan)

con.close()
