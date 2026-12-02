"""Read-only discovery and bounded version checks for local tools."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any


RESOLVE_EXECUTABLE = Path(
    r"C:\Program Files\Blackmagic Design\DaVinci Resolve\Resolve.exe"
)


def _find_resolve() -> str | None:
    if RESOLVE_EXECUTABLE.is_file():
        return str(RESOLVE_EXECUTABLE)
    return None


def _version_check(name: str, arguments: list[str], timeout: float, cwd: Path) -> dict[str, Any]:
    executable = shutil.which(name)
    if executable is None:
        return {
            "discovered": False,
            "path": None,
            "version": None,
            "execution_check": {"status": "not_found"},
        }

    try:
        result = subprocess.run(
            [executable, *arguments],
            cwd=cwd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
            shell=False,
        )
    except FileNotFoundError:
        return {
            "discovered": True,
            "path": executable,
            "version": None,
            "execution_check": {"status": "disappeared"},
        }
    except subprocess.TimeoutExpired:
        return {
            "discovered": True,
            "path": executable,
            "version": None,
            "execution_check": {"status": "timeout", "timeout_seconds": timeout},
        }
    except OSError as exc:
        return {
            "discovered": True,
            "path": executable,
            "version": None,
            "execution_check": {"status": "error", "message": str(exc)},
        }

    output = result.stdout or ""
    version = next((line.strip() for line in output.splitlines() if line.strip()), None)
    return {
        "discovered": True,
        "path": executable,
        "version": version,
        "execution_check": {
            "status": "passed" if result.returncode == 0 else "failed",
            "returncode": result.returncode,
        },
    }


def _not_launched(path: str | None) -> dict[str, Any]:
    return {
        "discovered": path is not None,
        "path": path,
        "version": None,
        "execution_check": {"status": "not_checked_by_policy"},
    }


def collect_diagnostics(timeout: float, project_root: Path) -> dict[str, Any]:
    resolve_path = _find_resolve()
    return {
        "operating_system": sys.platform,
        "python": {
            "discovered": True,
            "path": sys.executable,
            "version": sys.version.split()[0],
            "execution_check": {"status": "current_interpreter"},
            "virtual_environment": sys.prefix != sys.base_prefix,
        },
        "git": _version_check("git", ["--version"], timeout, project_root),
        "ffmpeg": _version_check("ffmpeg", ["-version"], timeout, project_root),
        "ffprobe": _version_check("ffprobe", ["-version"], timeout, project_root),
        "ollama": _not_launched(shutil.which("ollama")),
        "davinci_resolve": _not_launched(resolve_path),
    }
