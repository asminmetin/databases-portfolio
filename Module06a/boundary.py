
"""Compare SQLite and DuckDB for 1,000 individual writes and lookups."""

import sqlite3
import time
import duckdb

N = 1_000

# Prepare the same input rows for both engines
rows = [(i, f"k{i}", i * 1.5) for i in range(N)]


def run_sqlite():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE s(id INTEGER PRIMARY KEY, k TEXT, v REAL)")

    # Individual inserts
    t0 = time.perf_counter()
    for row in rows:
        con.execute("INSERT INTO s VALUES (?, ?, ?)", row)
    con.commit()
    insert = (time.perf_counter() - t0) * 1000

    # Individual lookups
    t0 = time.perf_counter()
    for i in range(N):
        con.execute("SELECT v FROM s WHERE id = ?", (i,)).fetchone()
    lookup = (time.perf_counter() - t0) * 1000

    con.close()
    return insert, lookup


def run_duckdb():
    con = duckdb.connect()
    con.execute("CREATE TABLE s(id INTEGER PRIMARY KEY, k TEXT, v DOUBLE)")

    # Individual inserts
    t0 = time.perf_counter()
    for row in rows:
        con.execute("INSERT INTO s VALUES (?, ?, ?)", row)
    insert = (time.perf_counter() - t0) * 1000

    # Individual lookups
    t0 = time.perf_counter()
    for i in range(N):
        con.execute("SELECT v FROM s WHERE id = ?", (i,)).fetchone()
    lookup = (time.perf_counter() - t0) * 1000

    con.close()
    return insert, lookup


def run_duckdb_batch():
    con = duckdb.connect()
    con.execute("CREATE TABLE s(id INTEGER PRIMARY KEY, k TEXT, v DOUBLE)")

    # Batch inserts using executemany
    t0 = time.perf_counter()
    con.executemany("INSERT INTO s VALUES (?, ?, ?)", rows)
    insert = (time.perf_counter() - t0) * 1000

    con.close()
    return insert


sqlite_insert, sqlite_lookup = run_sqlite()
duckdb_insert, duckdb_lookup = run_duckdb()
duckdb_batch_insert = run_duckdb_batch()

print(f"Individual inserts  SQLite: {sqlite_insert:8.1f} ms")
print(f"Individual inserts  DuckDB: {duckdb_insert:8.1f} ms")
print(f"Batch inserts       DuckDB: {duckdb_batch_insert:8.1f} ms")
print()
print(f"Individual lookups  SQLite: {sqlite_lookup:8.1f} ms")
print(f"Individual lookups  DuckDB: {duckdb_lookup:8.1f} ms")
