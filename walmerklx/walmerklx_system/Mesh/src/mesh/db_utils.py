"""
Walmerklx High-Concurrency SQLite Persistence Engine.
======================================================
Provides thread-safe, process-resilient SQLite connection management,
Write-Ahead Logging (WAL) configuration, exponential backoff retries,
and strict resource cleanup to prevent database lock contention and connection leaks.
"""

from __future__ import annotations

import contextlib
import logging
import random
import sqlite3
import time
from typing import Any, Callable, Generator, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


def configure_sqlite_connection(conn: sqlite3.Connection, wal_mode: bool = True) -> sqlite3.Connection:
    """
    Applies production concurrency pragmas to an open SQLite connection:
      - WAL mode: enables concurrent readers alongside a concurrent writer.
      - busy_timeout: waits up to 30 seconds for locks to clear before raising OperationalError.
      - synchronous: NORMAL provides full ACID durability in WAL mode with minimal I/O stalls.
      - foreign_keys: ON ensures relational integrity.
    """
    conn.execute("PRAGMA busy_timeout = 30000;")
    if wal_mode:
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db_connection(
    db_path: str,
    timeout: float = 30.0,
    wal_mode: bool = True,
) -> sqlite3.Connection:
    """
    Creates and configures an optimized SQLite connection with a high busy timeout.
    """
    conn = sqlite3.connect(db_path, timeout=timeout)
    return configure_sqlite_connection(conn, wal_mode=wal_mode)


def execute_with_retry(
    operation: Callable[[], T],
    max_retries: int = 5,
    initial_backoff: float = 0.05,
    max_backoff: float = 1.0,
    operation_name: str = "database_operation",
) -> T:
    """
    Executes a callable with exponential backoff and jitter if a database lock/busy error occurs.
    """
    backoff = initial_backoff
    last_err: Exception | None = None

    for attempt in range(1, max_retries + 1):
        try:
            return operation()
        except sqlite3.OperationalError as e:
            err_msg = str(e).lower()
            if "locked" in err_msg or "busy" in err_msg:
                last_err = e
                jitter = random.uniform(0.5, 1.5)
                sleep_time = min(max_backoff, backoff * jitter)
                logger.warning(
                    f"[SQLiteConcurrency] {operation_name} hit lock contention (attempt {attempt}/{max_retries}). "
                    f"Retrying in {sleep_time:.3f}s: {e}"
                )
                time.sleep(sleep_time)
                backoff *= 2.0
            else:
                raise

    logger.error(f"[SQLiteConcurrency] {operation_name} exhausted {max_retries} retries: {last_err}")
    if last_err is not None:
        raise last_err
    raise sqlite3.OperationalError(f"{operation_name} failed due to lock contention.")


@contextlib.contextmanager
def managed_connection(
    db_path: str,
    timeout: float = 30.0,
    commit: bool = True,
    wal_mode: bool = True,
) -> Generator[sqlite3.Connection, None, None]:
    """
    Context manager providing a managed SQLite connection with:
      - Automatic concurrency pragma configuration (WAL, busy_timeout).
      - Automatic transaction commit on success (if commit=True).
      - Automatic rollback on exception.
      - Guaranteed connection closure in a finally block to eliminate connection leaks.
    """
    conn = get_db_connection(db_path, timeout=timeout, wal_mode=wal_mode)
    try:
        yield conn
        if commit:
            conn.commit()
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass
