
"""Test what happens when two SQLite connections write at the same time."""

import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

UPDATE = """
UPDATE machine
SET parts_produced = parts_produced + 1
WHERE machine_id = 1
"""


def log(message, results):
    print(message)
    results.append(message)


def main():
    results = []

    with TemporaryDirectory() as temp_dir:
        database = Path(temp_dir) / "machine.db"

        writer_a = sqlite3.connect(database, timeout=0)
        writer_b = sqlite3.connect(database, timeout=0)

        try:
            writer_a.executescript("""
                CREATE TABLE machine (
                    machine_id INTEGER PRIMARY KEY,
                    site TEXT NOT NULL,
                    parts_produced INTEGER NOT NULL DEFAULT 0
                );

                INSERT INTO machine
                VALUES (1, 'guetersloh', 0);
            """)
            writer_a.commit()

            # Writer A starts a transaction and holds the write lock.
            writer_a.execute("BEGIN IMMEDIATE")
            writer_a.execute(UPDATE)

            log("Writer A updated machine 1 and holds the transaction.",
                results)

            # Writer B attempts to update the same record.
            try:
                writer_b.execute(UPDATE)
            except sqlite3.OperationalError as error:
                if getattr(error, "sqlite_errorcode", None) != sqlite3.SQLITE_BUSY:
                    raise

                log(f"Writer B was blocked: {error}", results)
                writer_b.rollback()
            else:
                raise RuntimeError("Expected writer B to be blocked.")

            # A commits; B can now retry its update.
            writer_a.commit()
            log("Writer A committed successfully.", results)

            writer_b.execute("BEGIN IMMEDIATE")
            writer_b.execute(UPDATE)
            writer_b.commit()

            final_value = writer_a.execute("""
                SELECT parts_produced
                FROM machine
                WHERE machine_id = 1
            """).fetchone()[0]

            log(f"Writer B retried successfully.", results)
            log(f"Final parts_produced value: {final_value}", results)

            if final_value != 2:
                raise RuntimeError("The final value should be 2.")

        finally:
            writer_a.close()
            writer_b.close()

    evidence = Path(__file__).with_name("concurrency_results.txt")
    evidence.write_text("\n".join(results) + "\n", encoding="utf-8")
    print(f"\nEvidence saved to: {evidence}")


if __name__ == "__main__":
    main()
