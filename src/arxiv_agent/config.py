from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any

from .models import AppConfig, TopicConfig


class ConfigError(ValueError):
    """Raised when an application config is invalid."""


def load_config(path: str | Path) -> AppConfig:
    config_path = Path(path)
    if not config_path.exists():
        raise ConfigError(f"Config file does not exist: {config_path}")

    raw = _load_raw_config(config_path)
    topics = [_parse_topic(item) for item in raw.get("topics", [])]
    if not topics:
        raise ConfigError("Config must define at least one topic.")

    page_size = int(raw.get("page_size", 50))
    if page_size <= 0:
        raise ConfigError("page_size must be greater than 0.")

    rate_limit_seconds = float(raw.get("rate_limit_seconds", 3.0))
    if rate_limit_seconds < 3.0:
        raise ConfigError("rate_limit_seconds must be at least 3.0 for arXiv API use.")

    jitter_seconds = float(raw.get("jitter_seconds", 0.0))
    if jitter_seconds < 0:
        raise ConfigError("jitter_seconds must not be negative.")

    llm_review_max_chars = int(raw.get("llm_review_max_chars", 30_000))
    if llm_review_max_chars < 0:
        raise ConfigError("llm_review_max_chars must not be negative.")

    return AppConfig(
        topics=topics,
        rate_limit_seconds=rate_limit_seconds,
        jitter_seconds=jitter_seconds,
        page_size=page_size,
        index_path=str(raw.get("index_path", "data/index")),
        paper_store_path=str(raw.get("paper_store_path", "data")),
        export_path=str(raw.get("export_path", "data/exports")),
        user_agent=str(raw.get("user_agent", "autoResearchAgent/0.1")),
        download_pdfs=_as_bool(raw.get("download_pdfs", True), "download_pdfs"),
        llm_review_enabled=_as_bool(raw.get("llm_review_enabled", False), "llm_review_enabled"),
        llm_review_max_chars=llm_review_max_chars,
    )


def _load_raw_config(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix == ".toml":
        with path.open("rb") as fh:
            return tomllib.load(fh)
    if suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    if suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ConfigError(
                "YAML config requires PyYAML. Install with `pip install -e .[yaml]` "
                "or use config/agent_topics.example.toml."
            ) from exc
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return data or {}
    raise ConfigError(f"Unsupported config format: {path.suffix}")


def _parse_topic(raw: dict[str, Any]) -> TopicConfig:
    name = _required_str(raw, "name")
    storage_dir = str(raw.get("storage_dir") or name)
    categories = _as_str_list(raw.get("categories", []), "categories")
    keywords = _as_str_list(raw.get("keywords", []), "keywords")
    exclude_keywords = _as_str_list(raw.get("exclude_keywords", []), "exclude_keywords")
    if not categories and not keywords:
        raise ConfigError(f"Topic {name!r} must define categories or keywords.")

    max_results = int(raw.get("max_results", 200))
    if max_results <= 0:
        raise ConfigError(f"Topic {name!r} max_results must be greater than 0.")

    return TopicConfig(
        name=name,
        storage_dir=storage_dir,
        categories=categories,
        keywords=keywords,
        exclude_keywords=exclude_keywords,
        sort_by=str(raw.get("sort_by", "lastUpdatedDate")),
        sort_order=str(raw.get("sort_order", "descending")),
        max_results=max_results,
        priority=int(raw.get("priority", 0)),
    )


def _required_str(raw: dict[str, Any], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"Missing required string field: {key}")
    return value.strip()


def _as_str_list(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ConfigError(f"{field_name} must be a list of strings.")
    result: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise ConfigError(f"{field_name} must contain only non-empty strings.")
        result.append(item.strip())
    return result


def _as_bool(value: Any, field_name: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on"}:
            return True
        if lowered in {"0", "false", "no", "off"}:
            return False
    raise ConfigError(f"{field_name} must be a boolean.")
