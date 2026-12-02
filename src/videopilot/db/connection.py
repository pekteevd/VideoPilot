"""SQLite connection setup."""

from __future__ import annotations

from pathlib import Path
import sqlite3


def connect(database_path: Path, timeout: float = 5.0) -> sqlite3.Connection:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path, timeout=timeout)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection
