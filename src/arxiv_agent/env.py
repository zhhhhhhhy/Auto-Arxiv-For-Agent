from __future__ import annotations

import os
from pathlib import Path


def load_project_env(path: str | Path | None = None, *, override: bool = False) -> dict[str, str]:
    """Load local environment variables without requiring python-dotenv."""
    candidates = [Path(path)] if path is not None else [Path(".env"), Path(".venv")]
    loaded: dict[str, str] = {}
    for candidate in candidates:
        if not candidate.exists() or not candidate.is_file():
            continue
        loaded.update(load_env_file(candidate, override=override))
        break
    return loaded


def load_env_file(path: str | Path, *, override: bool = False) -> dict[str, str]:
    env_path = Path(path)
    values: dict[str, str] = {}
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        key, value = _parse_env_line(raw_line)
        if key is None:
            continue
        values[key] = value
        if override or key not in os.environ:
            os.environ[key] = value
    return values


def _parse_env_line(raw_line: str) -> tuple[str | None, str]:
    line = raw_line.strip()
    if not line or line.startswith("#"):
        return None, ""
    if line.startswith("export "):
        line = line[len("export ") :].strip()
    if "=" not in line:
        return None, ""
    key, value = line.split("=", 1)
    key = key.strip()
    if not key or not key.replace("_", "").isalnum() or key[0].isdigit():
        return None, ""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        value = value[1:-1]
    return key, value
