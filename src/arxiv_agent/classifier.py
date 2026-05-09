from __future__ import annotations

import re

from .models import Classification, Paper, TopicConfig


AGENT_GUARD_KEYWORDS = [
    "agent",
    "agents",
    "agentic",
    "multi-agent",
    "multi agent",
    "tool use",
    "function calling",
    "web navigation",
    "computer use",
    "gui",
    "ui agent",
    "mcp",
    "model context protocol",
    "compound ai system",
    "embodied",
]

BROAD_AGENT_KEYWORDS = {
    "agent",
    "agents",
    "agentic",
    "ai agent",
    "autonomous agent",
    "llm agent",
    "large language model agent",
    "language agent",
    "generalist agent",
    "general purpose agent",
}


def classify_paper(paper: Paper, topics: list[TopicConfig]) -> Classification:
    text = _paper_text(paper)
    global_excluded = sorted(
        {
            keyword
            for topic in topics
            for keyword in topic.exclude_keywords
            if _contains(text, keyword)
        }
    )
    if global_excluded and not _has_agent_guard(text):
        return Classification(
            is_agent=False,
            primary_direction=None,
            storage_dir=None,
            excluded_keywords=global_excluded,
            needs_review=True,
        )

    scored: list[tuple[float, int, TopicConfig, list[str]]] = []
    for topic in topics:
        if any(_contains(text, keyword) for keyword in topic.exclude_keywords):
            continue
        matched_keywords = [keyword for keyword in topic.keywords if _contains(text, keyword)]
        category_hits = len(set(paper.categories) & set(topic.categories))
        score = _score_topic(paper, matched_keywords, category_hits)
        if matched_keywords:
            scored.append((score, topic.priority, topic, matched_keywords))

    if not scored:
        return Classification(
            is_agent=False,
            primary_direction=None,
            storage_dir=None,
            excluded_keywords=global_excluded,
            needs_review=True,
        )

    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    top_score, _priority, top_topic, top_keywords = scored[0]
    matched_directions = [item[2].name for item in scored]
    matched_keywords = sorted({keyword for item in scored for keyword in item[3]})

    return Classification(
        is_agent=_has_agent_guard(text) or bool(matched_keywords),
        primary_direction=top_topic.name,
        storage_dir=top_topic.storage_dir,
        matched_directions=matched_directions,
        matched_keywords=matched_keywords or top_keywords,
        excluded_keywords=global_excluded,
        score=top_score,
        needs_review=top_score < 2.0,
    )


def _score_topic(paper: Paper, matched_keywords: list[str], category_hits: int) -> float:
    title = paper.title.lower()
    abstract = paper.abstract.lower()
    score = category_hits * 0.25
    for keyword in matched_keywords:
        normalized = keyword.lower()
        title_weight = 1.0 if normalized in BROAD_AGENT_KEYWORDS else 3.0
        abstract_weight = 0.5 if normalized in BROAD_AGENT_KEYWORDS else 1.5
        fallback_weight = 0.25 if normalized in BROAD_AGENT_KEYWORDS else 1.0
        if normalized in title:
            score += title_weight
        elif normalized in abstract:
            score += abstract_weight
        else:
            score += fallback_weight
    return score


def _paper_text(paper: Paper) -> str:
    fields = [
        paper.title,
        paper.abstract,
        paper.comment or "",
        " ".join(paper.categories),
        paper.primary_category or "",
    ]
    return _normalize(" ".join(fields))


def _has_agent_guard(text: str) -> bool:
    return any(_contains(text, keyword) for keyword in AGENT_GUARD_KEYWORDS)


def _contains(text: str, keyword: str) -> bool:
    clean_keyword = _normalize(keyword)
    if not clean_keyword:
        return False
    if " " in clean_keyword:
        if clean_keyword.endswith(" agent"):
            plural_keyword = clean_keyword + "s"
            return clean_keyword in text or plural_keyword in text
        return clean_keyword in text
    return re.search(rf"\b{re.escape(clean_keyword)}\b", text) is not None


def _normalize(value: str) -> str:
    value = re.sub(r"[-_/]+", " ", value.lower())
    return re.sub(r"\s+", " ", value).strip()
