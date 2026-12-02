from pathlib import Path
import subprocess
from types import SimpleNamespace

import videopilot.diagnostics as diagnostics


def test_diagnostics_version_checks_only_allowed_tools(
    monkeypatch, tmp_path: Path
) -> None:
    paths = {
        "git": r"C:\tools\git.exe",
        "ffmpeg": r"C:\tools\ffmpeg.exe",
        "ffprobe": r"C:\tools\ffprobe.exe",
        "ollama": r"C:\tools\ollama.exe",
    }
    calls = []

    monkeypatch.setattr(diagnostics.shutil, "which", lambda name: paths.get(name))
    monkeypatch.setattr(diagnostics, "_find_resolve", lambda: r"C:\tools\Resolve.exe")

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        return SimpleNamespace(returncode=0, stdout=f"{command[0]} version test\n")

    monkeypatch.setattr(diagnostics.subprocess, "run", fake_run)

    result = diagnostics.collect_diagnostics(timeout=2.5, project_root=tmp_path)

    assert [call[0][0] for call in calls] == [
        r"C:\tools\git.exe",
        r"C:\tools\ffmpeg.exe",
        r"C:\tools\ffprobe.exe",
    ]
    assert [call[0][1] for call in calls] == ["--version", "-version", "-version"]
    assert all(call[1]["timeout"] == 2.5 for call in calls)
    assert all(call[1]["shell"] is False for call in calls)
    assert result["ollama"]["execution_check"]["status"] == "not_checked_by_policy"
    assert result["davinci_resolve"]["execution_check"]["status"] == "not_checked_by_policy"


def test_diagnostics_reports_version_check_timeout(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(diagnostics.shutil, "which", lambda name: r"C:\tools\ffmpeg.exe")

    def timeout_run(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr(diagnostics.subprocess, "run", timeout_run)

    result = diagnostics._version_check(
        "ffmpeg", ["-version"], timeout=0.1, cwd=tmp_path
    )

    assert result["discovered"] is True
    assert result["execution_check"] == {"status": "timeout", "timeout_seconds": 0.1}


def test_missing_tool_is_not_launched(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(diagnostics.shutil, "which", lambda name: None)

    def unexpected_run(*args, **kwargs):
        raise AssertionError("A missing tool must not be launched.")

    monkeypatch.setattr(diagnostics.subprocess, "run", unexpected_run)

    result = diagnostics._version_check("ffprobe", ["-version"], timeout=1, cwd=tmp_path)

    assert result == {
        "discovered": False,
        "path": None,
        "version": None,
        "execution_check": {"status": "not_found"},
    }
