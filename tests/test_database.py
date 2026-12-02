import sqlite3
from pathlib import Path

import pytest

from videopilot.db.connection import connect
from videopilot.db.migrations import (
    MigrationError,
    apply_migration,
    apply_migrations,
    current_schema_version,
)


def test_database_supports_real_write_and_read(tmp_path: Path) -> None:
    database_path = tmp_path / "data" / "videopilot.sqlite3"
    connection = connect(database_path)
    try:
        assert apply_migrations(connection) == 1
        connection.execute(
            "CREATE TABLE test_records (id INTEGER PRIMARY KEY, value TEXT NOT NULL)"
        )
        connection.execute("INSERT INTO test_records (value) VALUES (?)", ("persisted",))
        connection.commit()

        row = connection.execute("SELECT value FROM test_records WHERE id = 1").fetchone()
        assert row["value"] == "persisted"
        assert current_schema_version(connection) == 1
    finally:
        connection.close()

    assert database_path.is_file()


def test_migration_is_idempotent(tmp_path: Path) -> None:
    connection = connect(tmp_path / "videopilot.sqlite3")
    try:
        assert apply_migrations(connection) == 1
        assert apply_migrations(connection) == 1
        rows = connection.execute("SELECT version FROM schema_migrations").fetchall()
        assert [row["version"] for row in rows] == [1]
    finally:
        connection.close()


def test_failed_migration_rolls_back_schema_changes(tmp_path: Path) -> None:
    connection = connect(tmp_path / "rollback.sqlite3")
    invalid_sql = (
        "CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);"
        "CREATE TABLE partial_table (id INTEGER PRIMARY KEY);"
        "THIS IS NOT VALID SQL;"
    )
    try:
        with pytest.raises(sqlite3.OperationalError):
            apply_migration(connection, 1, invalid_sql)

        tables = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
        assert tables == []
        assert connection.in_transaction is False
    finally:
        connection.close()


def test_migration_rejects_version_gaps(tmp_path: Path) -> None:
    connection = connect(tmp_path / "gap.sqlite3")
    try:
        with pytest.raises(MigrationError, match="sequence gap"):
            apply_migration(connection, 2, "SELECT 1;")
    finally:
        connection.close()
