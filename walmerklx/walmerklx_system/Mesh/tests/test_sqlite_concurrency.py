"""
High-Concurrency & Transaction Resilience Tests for Walmerklx SQLite Persistence.

Validates that:
1. Concurrent multi-threaded writers across multiple threads do not crash with
   'database is locked' errors thanks to WAL mode, busy_timeout, and execute_with_retry.
2. Transactions rollback cleanly on failures without leaking lock state.
3. Database integrity checks pass following high-throughput concurrent insertions.
"""

import os
import sys
import time
import sqlite3
import threading
import pytest

# Ensure Mesh src is on import path
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "src")))

from mesh.db_utils import (
    configure_sqlite_connection,
    get_db_connection,
    managed_connection,
    execute_with_retry,
)


@pytest.fixture
def temp_db(tmp_path):
    db_file = str(tmp_path / "test_concurrency.db")
    with managed_connection(db_file) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS stress_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                thread_id INTEGER,
                iteration INTEGER,
                payload TEXT,
                created_at REAL
            )
        """)
        conn.commit()
    return db_file


def test_concurrent_multithreaded_writes(temp_db):
    """
    Spawns multiple concurrent threads rapidly writing to the database.
    Asserts zero unhandled lock errors and 100% record persistence.
    """
    num_threads = 8
    iterations_per_thread = 25
    errors = []

    def worker(t_id):
        try:
            for i in range(iterations_per_thread):
                def insert_op():
                    with managed_connection(temp_db) as conn:
                        cursor = conn.cursor()
                        cursor.execute(
                            "INSERT INTO stress_log (thread_id, iteration, payload, created_at) VALUES (?, ?, ?, ?)",
                            (t_id, i, f"Payload from thread {t_id} iteration {i}", time.time()),
                        )
                        conn.commit()
                execute_with_retry(insert_op, max_retries=10, initial_backoff=0.01)
        except Exception as e:
            errors.append((t_id, str(e)))

    threads = [threading.Thread(target=worker, args=(t,)) for t in range(num_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Assert no thread failed with database locked
    assert len(errors) == 0, f"Encountered concurrency errors: {errors}"

    # Verify all records persisted
    with managed_connection(temp_db) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM stress_log")
        total = cursor.fetchone()[0]
        assert total == num_threads * iterations_per_thread

        # PRAGMA integrity check
        cursor.execute("PRAGMA integrity_check")
        integrity = cursor.fetchone()[0]
        assert integrity == "ok"


def test_transaction_rollback_and_lock_release(temp_db):
    """
    Validates that failed operations roll back cleanly and subsequent writes
    succeed immediately without encountering stale locks.
    """
    # Intentional failure inside a transaction
    with pytest.raises(ValueError):
        with managed_connection(temp_db) as conn:
            conn.execute("INSERT INTO stress_log (thread_id, iteration, payload, created_at) VALUES (?, ?, ?, ?)",
                         (999, 1, "Should rollback", time.time()))
            raise ValueError("Forced error to trigger rollback")

    # Verify that the rolled-back record is NOT present
    with managed_connection(temp_db) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM stress_log WHERE thread_id = 999")
        assert cursor.fetchone()[0] == 0

    # Verify subsequent write succeeds without stale locks
    with managed_connection(temp_db) as conn:
        conn.execute("INSERT INTO stress_log (thread_id, iteration, payload, created_at) VALUES (?, ?, ?, ?)",
                     (1000, 1, "Success after rollback", time.time()))
        conn.commit()

    with managed_connection(temp_db) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM stress_log WHERE thread_id = 1000")
        assert cursor.fetchone()[0] == 1
