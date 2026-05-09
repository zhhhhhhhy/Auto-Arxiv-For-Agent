from __future__ import annotations

import re

from .models import TopicConfig


def build_search_query(topic: TopicConfig) -> str:
    """Build an arXiv API search_query for one Agent topic."""
    parts: list[str] = []
    if topic.categories:
        parts.append(_or_group([f"cat:{category}" for category in topic.categories]))
    if topic.keywords:
        parts.append(_or_group([_fielded_term("all", keyword) for keyword in topic.keywords]))

    query = " AND ".join(part for part in parts if part)
    for keyword in topic.exclude_keywords:
        query = f"{query} ANDNOT {_fielded_term('all', keyword)}"
    return query


def _or_group(items: list[str]) -> str:
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return "(" + " OR ".join(items) + ")"


def _fielded_term(field: str, value: str) -> str:
    clean = re.sub(r"\s+", " ", value.strip()).replace('"', "")
    if " " in clean or "-" in clean:
        return f'{field}:"{clean}"'
    return f"{field}:{clean}"

