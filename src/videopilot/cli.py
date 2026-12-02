"""Command-line entry point for the VideoPilot core."""

from __future__ import annotations

import argparse
from contextlib import closing
import json
import logging
from pathlib import Path
import sqlite3
import sys
from typing import Sequence

from videopilot.config import AppConfig, ConfigError, PROJECT_ROOT, load_config
from videopilot.db.connection import connect
from videopilot.db.migrations import MigrationError, apply_migrations
from videopilot.diagnostics import collect_diagnostics
from videopilot.logging_setup import configure_logging


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="videopilot")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("health", help="Check configuration and local database health.")
    subparsers.add_parser("diagnose", help="Report local tool discovery and version checks.")
    return parser


def _health(config: AppConfig, logger: logging.Logger) -> dict[str, object]:
    with closing(connect(config.database_path)) as connection:
        schema_version = apply_migrations(connection)
        migration_count = connection.execute(
            "SELECT COUNT(*) AS count FROM schema_migrations"
        ).fetchone()["count"]

    logger.info("Health check completed with schema version %s.", schema_version)
    return {
        "status": "ok",
        "configuration": "ok",
        "database": {
            "status": "ok",
            "path": str(config.database_path),
            "schema_version": schema_version,
            "migration_count": migration_count,
        },
    }


def main(
    argv: Sequence[str] | None = None,
    *,
    project_root: Path | str | None = None,
) -> int:
    arguments = _build_parser().parse_args(argv)
    root = Path(project_root or PROJECT_ROOT).resolve()
    logger = logging.getLogger("videopilot")
    logging_configured = False

    try:
        config = load_config(project_root=root)
        logger = configure_logging(config.log_file)
        logging_configured = True
        if arguments.command == "health":
            result = _health(config, logger)
        else:
            logger.info("Diagnostic check started.")
            result = {
                "status": "complete",
                "tools": collect_diagnostics(config.command_timeout_seconds, root),
            }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ConfigError, MigrationError, OSError, sqlite3.Error) as exc:
        if logging_configured:
            logger.error("Command failed: %s", exc)
        error = {
            "status": "error",
            "error": {"type": type(exc).__name__, "message": str(exc)},
        }
        print(json.dumps(error, ensure_ascii=False, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
