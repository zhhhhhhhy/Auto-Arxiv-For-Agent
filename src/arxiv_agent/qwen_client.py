from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import ConfigError
from .env import load_project_env

DEFAULT_QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEFAULT_QWEN_MODEL = "qwen-plus"


@dataclass(frozen=True)
class QwenConfig:
    api_key: str
    model: str = DEFAULT_QWEN_MODEL
    base_url: str = DEFAULT_QWEN_BASE_URL
    timeout_seconds: float = 60.0
    env_path: str | None = None

    @classmethod
    def from_env(
        cls,
        env_path: str | Path | None = None,
        *,
        require_api_key: bool = True,
    ) -> "QwenConfig":
        loaded = load_project_env(env_path)
        key = _env_value("QWEN_API_KEY", loaded) or _env_value("DASHSCOPE_API_KEY", loaded)
        if require_api_key and not key:
            source = str(env_path or ".env")
            raise ConfigError(
                "Missing Qwen API key. Set QWEN_API_KEY or DASHSCOPE_API_KEY "
                f"in {source} or the process environment."
            )
        model = _env_value("QWEN_MODEL", loaded) or DEFAULT_QWEN_MODEL
        base_url = (_env_value("QWEN_BASE_URL", loaded) or DEFAULT_QWEN_BASE_URL).rstrip("/")
        timeout = float(_env_value("QWEN_TIMEOUT_SECONDS", loaded) or 60.0)
        return cls(
            api_key=key or "",
            model=model,
            base_url=base_url,
            timeout_seconds=timeout,
            env_path=_resolved_env_path(env_path),
        )


class QwenClient:
    """Minimal OpenAI-compatible DashScope client using the standard library."""

    def __init__(self, config: QwenConfig | None = None) -> None:
        self.config = config or QwenConfig.from_env()

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int = 1200,
    ) -> str:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            f"{self.config.base_url}/chat/completions",
            data=data,
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.config.timeout_seconds) as response:
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Qwen API request failed: HTTP {exc.code}: {error_body}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Qwen API request failed: {exc.reason}") from exc

        parsed = json.loads(body)
        return _extract_message_content(parsed)


def _extract_message_content(payload: dict[str, Any]) -> str:
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        raise RuntimeError("Qwen API response did not include choices.")
    message = choices[0].get("message") if isinstance(choices[0], dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str):
        raise RuntimeError("Qwen API response did not include message content.")
    return content


def _env_value(key: str, loaded: dict[str, str]) -> str:
    return os.environ.get(key) or loaded.get(key, "")


def _resolved_env_path(path: str | Path | None) -> str | None:
    if path is not None:
        return str(Path(path))
    for candidate in (Path(".env"), Path(".venv")):
        if candidate.exists() and candidate.is_file():
            return str(candidate)
    return None
