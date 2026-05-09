from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .models import AppConfig, RunStats, TopicConfig
from .runner import AgentRunner


@dataclass(frozen=True)
class BatchRunResult:
    status: str
    topic: str | None
    state_path: str
    message: str
    stats: RunStats | None = None
    error: str | None = None
    cooldown_until: str | None = None


def run_slow_batch(
    config: AppConfig,
    *,
    topic_names: list[str] | None = None,
    batch_size: int = 2,
    days: int = 365,
    rate_limit_seconds: float = 300.0,
    page_size: int | None = None,
    cooldown_seconds: int = 21600,
    success_cooldown_seconds: int = 300,
    state_path: str | Path | None = None,
) -> BatchRunResult:
    if batch_size <= 0:
        raise ValueError("batch_size must be greater than 0")
    if rate_limit_seconds < 3.0:
        raise ValueError("rate_limit_seconds must be at least 3")
    if cooldown_seconds < 0:
        raise ValueError("cooldown_seconds must not be negative")
    if success_cooldown_seconds < 0:
        raise ValueError("success_cooldown_seconds must not be negative")

    selected_topics = _select_topic_pool(config.topics, topic_names)
    path = Path(state_path) if state_path else Path(config.index_path) / "slow_batch_state.json"
    state = _load_state(path)
    now = datetime.now(UTC)
    cooldown_until = _parse_datetime(state.get("cooldown_until"))
    if cooldown_until and now < cooldown_until:
        return BatchRunResult(
            status="cooldown",
            topic=None,
            state_path=str(path),
            message=f"Cooling down until {cooldown_until.isoformat()}",
            cooldown_until=cooldown_until.isoformat(),
        )

    pool_signature = ",".join(topic.name for topic in selected_topics)
    if state.get("topic_pool") != pool_signature:
        state["topic_pool"] = pool_signature
        state["next_topic_index"] = 0

    topic_index = int(state.get("next_topic_index", 0)) % len(selected_topics)
    topic = selected_topics[topic_index]
    run_config = _with_slow_settings(
        config,
        rate_limit_seconds=rate_limit_seconds,
        page_size=page_size or batch_size,
    )

    try:
        stats = AgentRunner(run_config).run(
            topic_names=[topic.name],
            max_results=batch_size,
            days=days,
        )
    except Exception as exc:
        cooldown_until = now + timedelta(seconds=cooldown_seconds)
        state["cooldown_until"] = cooldown_until.isoformat()
        _append_history(
            state,
            {
                "status": "failed",
                "topic": topic.name,
                "at": now.isoformat(),
                "error": str(exc),
                "cooldown_until": cooldown_until.isoformat(),
            },
        )
        _save_state(path, state)
        return BatchRunResult(
            status="failed",
            topic=topic.name,
            state_path=str(path),
            message=f"Batch failed; cooling down until {cooldown_until.isoformat()}",
            error=str(exc),
            cooldown_until=cooldown_until.isoformat(),
        )

    success_cooldown_until = None
    if success_cooldown_seconds:
        success_cooldown_until = datetime.now(UTC) + timedelta(seconds=success_cooldown_seconds)
    state["cooldown_until"] = (
        success_cooldown_until.isoformat() if success_cooldown_until is not None else None
    )
    state["next_topic_index"] = (topic_index + 1) % len(selected_topics)
    _append_history(
        state,
        {
            "status": "success",
            "topic": topic.name,
            "at": now.isoformat(),
            "stats": asdict(stats),
            "cooldown_until": state["cooldown_until"],
        },
    )
    _save_state(path, state)
    return BatchRunResult(
        status="success",
        topic=topic.name,
        state_path=str(path),
        message=(
            f"Batch complete; cooling down until {success_cooldown_until.isoformat()}"
            if success_cooldown_until is not None
            else "Batch complete"
        ),
        stats=stats,
        cooldown_until=success_cooldown_until.isoformat()
        if success_cooldown_until is not None
        else None,
    )


def _select_topic_pool(
    topics: list[TopicConfig],
    topic_names: list[str] | None,
) -> list[TopicConfig]:
    if not topic_names:
        return topics
    wanted = set(topic_names)
    selected = [topic for topic in topics if topic.name in wanted]
    missing = sorted(wanted - {topic.name for topic in selected})
    if missing:
        raise ValueError(f"Unknown topic(s): {', '.join(missing)}")
    return selected


def _with_slow_settings(
    config: AppConfig,
    *,
    rate_limit_seconds: float,
    page_size: int,
) -> AppConfig:
    return AppConfig(
        topics=config.topics,
        rate_limit_seconds=rate_limit_seconds,
        jitter_seconds=config.jitter_seconds,
        page_size=page_size,
        index_path=config.index_path,
        paper_store_path=config.paper_store_path,
        export_path=config.export_path,
        user_agent=config.user_agent,
        download_pdfs=config.download_pdfs,
    )


def _load_state(path: Path) -> dict[str, object]:
    if not path.exists():
        return {"next_topic_index": 0, "cooldown_until": None, "history": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _save_state(path: Path, state: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(
        json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    tmp_path.replace(path)


def _append_history(state: dict[str, object], entry: dict[str, object]) -> None:
    history = state.setdefault("history", [])
    if not isinstance(history, list):
        history = []
        state["history"] = history
    history.append(entry)
    del history[:-50]


def _parse_datetime(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)
