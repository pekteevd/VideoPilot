"""Loading and validation of VideoPilot's local TOML configuration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tomllib
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class ConfigError(ValueError):
    """Raised when configuration is missing, invalid, or escapes the project."""


@dataclass(frozen=True)
class AppConfig:
    project_root: Path
    config_path: Path
    database_path: Path
    log_file: Path
    command_timeout_seconds: float


def _resolve_inside_project(root: Path, value: Any, key: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"Configuration value '{key}' must be a non-empty path.")

    candidate = Path(value)
    if not candidate.is_absolute():
        candidate = root / candidate
    candidate = candidate.resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ConfigError(f"Configuration path '{key}' must stay inside the project.") from exc
    return candidate


def load_config(
    project_root: Path | str | None = None,
    config_path: Path | str | None = None,
) -> AppConfig:
    root = Path(project_root or PROJECT_ROOT).resolve()
    requested_config = Path(config_path) if config_path is not None else root / "config" / "default.toml"
    if not requested_config.is_absolute():
        requested_config = root / requested_config
    config_file = requested_config.resolve()
    try:
        config_file.relative_to(root)
    except ValueError as exc:
        raise ConfigError("Configuration file must stay inside the project.") from exc

    try:
        raw = tomllib.loads(config_file.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigError(f"Cannot read configuration file: {config_file}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"Invalid TOML in configuration file: {config_file}") from exc

    paths = raw.get("paths")
    diagnostics = raw.get("diagnostics")
    if not isinstance(paths, dict) or not isinstance(diagnostics, dict):
        raise ConfigError("Configuration requires [paths] and [diagnostics] tables.")

    timeout = diagnostics.get("command_timeout_seconds")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        raise ConfigError("'diagnostics.command_timeout_seconds' must be a number.")
    if not 0 < timeout <= 30:
        raise ConfigError("'diagnostics.command_timeout_seconds' must be between 0 and 30.")

    return AppConfig(
        project_root=root,
        config_path=config_file,
        database_path=_resolve_inside_project(root, paths.get("database"), "paths.database"),
        log_file=_resolve_inside_project(root, paths.get("log_file"), "paths.log_file"),
        command_timeout_seconds=float(timeout),
    )
