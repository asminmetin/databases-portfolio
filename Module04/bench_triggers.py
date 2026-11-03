import sqlite3
import time

N = 10_000

def benchmark(with_trigger):
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")

    conn.executescript("""
        CREATE TABLE sensor (
            sensor_id INTEGER PRIMARY KEY,
            metric TEXT NOT NULL
        ) STRICT;

        CREATE TABLE reading (
            reading_id INTEGER PRIMARY KEY,
            sensor_id INTEGER NOT NULL REFERENCES sensor(sensor_id),
            ts TEXT NOT NULL,
            value REAL NOT NULL
        ) STRICT;

        CREATE TABLE alarm (
            alarm_id INTEGER PRIMARY KEY,
            sensor_id INTEGER NOT NULL,
            ts TEXT NOT NULL,
            value REAL NOT NULL
        ) STRICT;

        INSERT INTO sensor VALUES (1, 'vib_rms');
    """)

    if with_trigger:
        conn.executescript("""
            CREATE TRIGGER trg_benchmark_alarm
            AFTER INSERT ON reading
            FOR EACH ROW
            WHEN NEW.value > 2.0
            AND (SELECT metric FROM sensor
                 WHERE sensor_id = NEW.sensor_id) = 'vib_rms'
            BEGIN
                INSERT INTO alarm(sensor_id, ts, value)
                VALUES (NEW.sensor_id, NEW.ts, NEW.value);
            END;
        """)

    rows = [
        (1, f"2026-03-01 09:{i // 60:02d}:{i % 60:02d}", 2.7)
        for i in range(N)
    ]

    start = time.perf_counter()

    conn.executemany(
        "INSERT INTO reading(sensor_id, ts, value) VALUES (?, ?, ?)",
        rows
    )

    elapsed = time.perf_counter() - start

    alarm_count = conn.execute(
        "SELECT COUNT(*) FROM alarm"
    ).fetchone()[0]

    conn.close()
    return elapsed, alarm_count


without_trigger, alarms_off = benchmark(False)
with_trigger, alarms_on = benchmark(True)

print(f"Rows inserted: {N}")
print(f"Without trigger: {without_trigger:.4f} seconds")
print(f"With trigger:    {with_trigger:.4f} seconds")
print(f"Alarms without trigger: {alarms_off}")
print(f"Alarms with trigger:    {alarms_on}")
print(f"Additional time: {with_trigger - without_trigger:.4f} seconds")
