from pathlib import Path

import pytest

from videopilot.config import ConfigError, load_config


def _write_config(root: Path, database: str = "data/videopilot.sqlite3", timeout: int = 5) -> None:
    config_file = root / "config" / "default.toml"
    config_file.parent.mkdir(parents=True, exist_ok=True)
    config_file.write_text(
        f'[paths]\ndatabase = "{database}"\nlog_file = "logs/videopilot.log"\n'
        f"\n[diagnostics]\ncommand_timeout_seconds = {timeout}\n",
        encoding="utf-8",
    )


def test_load_config_resolves_project_local_paths(tmp_path: Path) -> None:
    _write_config(tmp_path)

    config = load_config(project_root=tmp_path)

    assert config.database_path == (tmp_path / "data" / "videopilot.sqlite3").resolve()
    assert config.log_file == (tmp_path / "logs" / "videopilot.log").resolve()
    assert config.command_timeout_seconds == 5


def test_load_config_rejects_path_outside_project(tmp_path: Path) -> None:
    _write_config(tmp_path, database="../outside.sqlite3")

    with pytest.raises(ConfigError, match="inside the project"):
        load_config(project_root=tmp_path)


def test_load_config_rejects_invalid_timeout(tmp_path: Path) -> None:
    _write_config(tmp_path, timeout=0)

    with pytest.raises(ConfigError, match="between 0 and 30"):
        load_config(project_root=tmp_path)


def test_load_config_reports_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="Cannot read configuration"):
        load_config(project_root=tmp_path)
