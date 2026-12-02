"""Transactional SQLite schema migrations."""

from __future__ import annotations

from pathlib import Path
import sqlite3


MIGRATIONS_DIR = Path(__file__).parent / "migrations"


class MigrationError(RuntimeError):
    """Raised when a schema migration cannot be applied safely."""


def current_schema_version(connection: sqlite3.Connection) -> int:
    table = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'schema_migrations'"
    ).fetchone()
    if table is None:
        return 0

    row = connection.execute(
        "SELECT COALESCE(MAX(version), 0) AS version FROM schema_migrations"
    ).fetchone()
    return int(row["version"])


def apply_migration(
    connection: sqlite3.Connection,
    version: int,
    migration_sql: str,
) -> int:
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise MigrationError("Migration version must be a positive integer.")
    if connection.in_transaction:
        raise MigrationError("Cannot apply a migration inside an existing transaction.")

    current_version = current_schema_version(connection)
    if version <= current_version:
        return current_version
    if version != current_version + 1:
        raise MigrationError(
            f"Migration sequence gap: current={current_version}, requested={version}."
        )

    script = (
        "BEGIN IMMEDIATE;\n"
        + migration_sql
        + f"\nINSERT INTO schema_migrations (version, applied_at) "
        + f"VALUES ({version}, CURRENT_TIMESTAMP);\nCOMMIT;"
    )
    try:
        connection.executescript(script)
    except sqlite3.Error:
        if connection.in_transaction:
            connection.rollback()
        raise
    return version


def apply_migrations(connection: sqlite3.Connection) -> int:
    migration_files = sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql"))
    for migration_file in migration_files:
        version = int(migration_file.name.split("_", maxsplit=1)[0])
        migration_sql = migration_file.read_text(encoding="utf-8")
        apply_migration(connection, version, migration_sql)

    return current_schema_version(connection)
