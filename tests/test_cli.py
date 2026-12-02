import json
from pathlib import Path

import videopilot.cli as cli


def _write_config(root: Path) -> None:
    config_file = root / "config" / "default.toml"
    config_file.parent.mkdir(parents=True, exist_ok=True)
    config_file.write_text(
        '[paths]\ndatabase = "data/videopilot.sqlite3"\n'
        'log_file = "logs/videopilot.log"\n\n'
        '[diagnostics]\ncommand_timeout_seconds = 5\n',
        encoding="utf-8",
    )


def test_health_command_initializes_database_and_logs(
    tmp_path: Path, capsys
) -> None:
    _write_config(tmp_path)

    exit_code = cli.main(["health"], project_root=tmp_path)
    output = json.loads(capsys.readouterr().out)

    assert exit_code == 0
    assert output["status"] == "ok"
    assert output["database"]["schema_version"] == 1
    assert (tmp_path / "data" / "videopilot.sqlite3").is_file()
    assert (tmp_path / "logs" / "videopilot.log").is_file()


def test_diagnose_command_returns_json(monkeypatch, tmp_path: Path, capsys) -> None:
    _write_config(tmp_path)
    monkeypatch.setattr(
        cli,
        "collect_diagnostics",
        lambda timeout, root: {"python": {"version": "test"}, "ollama": {}},
    )

    exit_code = cli.main(["diagnose"], project_root=tmp_path)
    output = json.loads(capsys.readouterr().out)

    assert exit_code == 0
    assert output == {
        "status": "complete",
        "tools": {"python": {"version": "test"}, "ollama": {}},
    }


def test_cli_reports_configuration_error(capsys, tmp_path: Path) -> None:
    exit_code = cli.main(["health"], project_root=tmp_path)
    captured = capsys.readouterr()

    assert exit_code == 2
    assert json.loads(captured.err)["status"] == "error"
