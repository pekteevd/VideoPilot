# VideoPilot

VideoPilot is a local-first assistant for cataloguing and searching travel video.
This first phase contains only the Python core, local configuration, SQLite health
checks, diagnostics, and tests. Media processing, AI models, transcription, and
DaVinci Resolve integration are not implemented in this phase.

## Environment

Use the project-local virtual environment, created with Python 3.11.9. Verify
compatibility before changing the environment's base interpreter.

```powershell
.\.venv\Scripts\videopilot.exe health
.\.venv\Scripts\videopilot.exe diagnose
.\.venv\Scripts\python.exe -m pytest -q
```

Runtime database and logs are stored under this project directory. Diagnostics
may run only `--version`/`-version` checks for Git, FFmpeg, and ffprobe. Ollama
and DaVinci Resolve are detected without launching them.
