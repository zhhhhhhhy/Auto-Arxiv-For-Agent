#!/usr/bin/env python3
"""
Daily CCF A collection script.

Schedule via cron (11:00 AM daily):
    0 11 * * * cd /data/zhy/autoResearchAgent && /home/lhyq-4090/miniconda3/bin/python daily_ccf_collect.py >> logs/daily_ccf.log 2>&1
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

os.chdir(Path(__file__).parent)
os.environ["PYTHONPATH"] = "src" + os.pathsep + os.environ.get("PYTHONPATH", "")

CONFIG = "config/agent_topics_careful.toml"
CCF_CONFIG = "config/ccf_a_journals.toml"
INDEX_PATH = Path("data/index/papers_index.json")
LOGS_DIR = Path("logs")
JOURNAL_DAYS = 90
MATCH_LOOKBACK_YEARS = 2
MATCH_BATCH_SIZE = 250
CCF_BLOCK_START = "<!-- CCF_A_DAILY_START -->"
CCF_BLOCK_END = "<!-- CCF_A_DAILY_END -->"

TIER_SECTIONS = [
    ("top", "推荐精读（S/A 级）"),
    ("skim", "可以略读（B 级）"),
    ("archive", "仅归档（C 级）"),
    ("unrated", "待评分"),
]

ABSTRACT_INSIGHT_GROUPS = [
    (
        "核心方法",
        [
            "we propose",
            "we present",
            "we introduce",
            "we develop",
            "we design",
            "we build",
            "framework",
            "method",
            "approach",
            "system",
            "architecture",
            "algorithm",
        ],
    ),
    (
        "任务场景",
        [
            "agent",
            "task",
            "environment",
            "workflow",
            "tool",
            "planning",
            "reasoning",
            "memory",
            "retrieval",
            "web",
            "gui",
            "robot",
        ],
    ),
    (
        "实验验证",
        [
            "experiment",
            "evaluate",
            "evaluation",
            "benchmark",
            "dataset",
            "result",
            "outperform",
            "baseline",
            "ablation",
        ],
    ),
]


def main() -> None:
    now = datetime.now(UTC)
    today = now.date().isoformat()
    output_path = Path(f"{now.strftime('%Y%m%d')}_ccf_a_summary.md")
    main_summary_path = Path(f"{now.strftime('%Y%m%d')}_summary.md")
    LOGS_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print(f"CCF A Daily Collect — {now.strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"Journal window: {JOURNAL_DAYS} days | Match lookback: {MATCH_LOOKBACK_YEARS} years")
    print("=" * 60)

    _run(
        [
            sys.executable,
            "-m",
            "arxiv_agent",
            "--config",
            CONFIG,
            "ccf-journal-run",
            "--ccf-config",
            CCF_CONFIG,
            "--days",
            str(JOURNAL_DAYS),
        ]
    )
    _run(
        [
            sys.executable,
            "-m",
            "arxiv_agent",
            "--config",
            CONFIG,
            "ccf-match-run",
            "--ccf-config",
            CCF_CONFIG,
            "--lookback-years",
            str(MATCH_LOOKBACK_YEARS),
            "--batch-size",
            str(MATCH_BATCH_SIZE),
        ]
    )

    papers = _collect_today_ccf_matches(today)
    _generate_summary(papers, today, output_path)
    _merge_into_main_daily_summary(papers, today, main_summary_path)
    print(f"Found {len(papers)} CCF A new/matched Agent papers for {today}.")
    print(f"Summary written → {output_path.resolve()}")
    print(f"Main daily summary updated → {main_summary_path.resolve()}")


def _run(cmd: list[str]) -> None:
    print("\n$ " + " ".join(cmd))
    result = subprocess.run(cmd, capture_output=False, text=True)
    if result.returncode != 0:
        print(f"Command failed with rc={result.returncode}; continuing to summary generation.")


def _collect_today_ccf_matches(today_prefix: str) -> list[dict]:
    if not INDEX_PATH.exists():
        return []
    index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    matched: list[dict] = []
    for paper_id, record in (index.get("papers") or {}).items():
        publication = record.get("publication") or {}
        if publication.get("ccf_tier") != "A":
            continue
        matched_at = publication.get("matched_at") or ""
        if not matched_at.startswith(today_prefix):
            continue
        paper = record.get("paper") or {}
        classification = record.get("classification") or {}
        summary = record.get("summary") or {}
        quality = record.get("quality") or {}
        files = record.get("files") or {}
        matched.append(
            {
                "paper_id": paper_id,
                "title": paper.get("title") or "暂无标题",
                "authors": paper.get("authors") or [],
                "direction": classification.get("primary_direction") or "unknown",
                "quality_tier": quality.get("tier") or "",
                "quality_score": quality.get("score"),
                "quality_recommendation": quality.get("recommendation") or "",
                "quality_reasons": quality.get("reasons") or [],
                "quality_concerns": quality.get("concerns") or [],
                "problem": summary.get("problem") or "",
                "difficulty": summary.get("difficulty") or "",
                "approach": summary.get("approach") or "",
                "method": summary.get("method") or "",
                "short_review": summary.get("short_review") or "",
                "abstract": paper.get("abstract") or "",
                "summary_path": files.get("summary_path") or "",
                "review_path": files.get("review_path") or "",
                "publication": publication,
                "pdf_url": paper.get("pdf_url") or "",
                "paper_url": paper.get("abstract_url") or paper.get("published_version_url") or "",
            }
        )
    return matched


def _generate_summary(papers: list[dict], today: str, output_path: Path) -> None:
    bucketed = {
        key: [paper for paper in papers if _quality_bucket(paper) == key]
        for key, _title in TIER_SECTIONS
    }
    lines = [
        f"# CCF A 已发表/新匹配智能体论文日报 · {today}",
        "",
        f"> 采集时间：{datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}  ",
        f"> 今日新发表或新匹配 CCF A 论文：**{len(papers)}** 篇",
        "> S/A 展开具体思路与评估意见；B/C/待评分只做简要归档",
        "",
        "## 目录",
        "",
    ]
    for key, title in TIER_SECTIONS:
        lines.append(f"- {title}：{len(bucketed[key])} 篇")
    lines.append("")

    for key, title in TIER_SECTIONS:
        lines += [f"## {title}", ""]
        section_papers = sorted(bucketed[key], key=lambda item: _quality_score(item), reverse=True)
        if not section_papers:
            lines += ["暂无。", ""]
            continue
        for paper in section_papers:
            _append_paper(lines, paper)
    output_path.write_text("\n".join(lines), encoding="utf-8")


def _merge_into_main_daily_summary(papers: list[dict], today: str, output_path: Path) -> None:
    block = _render_main_daily_ccf_block(papers, today)
    if output_path.exists():
        current = output_path.read_text(encoding="utf-8")
    else:
        current = "\n".join(
            [
                f"# 智能体论文日报 · {today}",
                "",
                "> arXiv 日报尚未生成；本文件先记录当日检测到的 CCF A 已发表论文。",
                "",
            ]
        )
    pattern = re.compile(
        rf"\n*{re.escape(CCF_BLOCK_START)}.*?{re.escape(CCF_BLOCK_END)}",
        flags=re.DOTALL,
    )
    if pattern.search(current):
        updated = pattern.sub("\n\n" + block, current).rstrip() + "\n"
    else:
        updated = current.rstrip() + "\n\n---\n\n" + block + "\n"
    output_path.write_text(updated, encoding="utf-8")


def _render_main_daily_ccf_block(papers: list[dict], today: str) -> str:
    lines = [
        CCF_BLOCK_START,
        "",
        "## 当日新发现 CCF A 已发表论文",
        "",
        f"> 检测日期：{today}  ",
        f"> 新发表或新匹配 CCF A 论文：**{len(papers)}** 篇；条目中标记正式发表时间。",
        "",
    ]
    if not papers:
        lines += ["暂无。", "", CCF_BLOCK_END]
        return "\n".join(lines)

    for paper in sorted(papers, key=lambda item: _quality_score(item), reverse=True):
        _append_paper(lines, paper)
    lines += [CCF_BLOCK_END]
    return "\n".join(lines)


def _append_paper(lines: list[str], paper: dict) -> None:
    publication = paper.get("publication") or {}
    authors = "、".join(paper.get("authors", [])[:3]) or "未知"
    is_top = _quality_bucket(paper) == "top"
    lines += [
        f"### {paper['title']}",
        "",
        f"- **论文ID**: {paper['paper_id']}",
        f"- **方向**: `{paper['direction']}`",
        f"- **期刊**: {publication.get('journal_name') or '未知'}（{publication.get('journal_abbr') or '未知'}，CCF {publication.get('ccf_tier') or '未知'}）",
        f"- **正式发表时间**: {publication.get('publication_date') or '未知'}",
        f"- **检测时间**: {publication.get('matched_at') or '未知'}",
        f"- **匹配方式**: {publication.get('match_type') or '未知'}",
        f"- **DOI**: {publication.get('doi') or '未知'}",
        f"- **作者**: {authors}",
        f"- **论文页面**: {publication.get('published_version_url') or paper.get('paper_url') or '暂无'}",
        f"- **PDF**: {paper.get('pdf_url') or '暂无'}",
    ]
    if is_top:
        lines += [
            f"- **质量评级**: {_quality_display(paper)}",
            f"- **推荐动作**: {paper.get('quality_recommendation') or '待人工复核'}",
        ]
    if paper.get("summary_path"):
        lines.append(f"- **本地总结**: {paper['summary_path']}")
    if is_top and paper.get("review_path"):
        lines.append(f"- **质量评审**: {paper['review_path']}")
    if is_top:
        _append_detailed_reading(lines, paper)
        _append_quality_evaluation(lines, paper)
    else:
        _append_compact_reading(lines, paper)
    lines.append("")


def _quality_bucket(paper: dict) -> str:
    tier = str(paper.get("quality_tier") or "").upper()
    if tier in {"S", "A"}:
        return "top"
    if tier == "B":
        return "skim"
    if tier == "C":
        return "archive"
    return "unrated"


def _quality_score(paper: dict) -> float:
    value = paper.get("quality_score")
    if isinstance(value, int | float):
        return float(value)
    try:
        return float(value)
    except (TypeError, ValueError):
        return -1.0


def _quality_display(paper: dict) -> str:
    tier = str(paper.get("quality_tier") or "待评分").upper()
    score = _quality_score(paper)
    return f"{tier}（{score:.1f}/100）" if score >= 0 else tier


def _append_detailed_reading(lines: list[str], paper: dict) -> None:
    sections = [
        ("研究问题", paper.get("problem") or ""),
        ("关键难点", paper.get("difficulty") or ""),
        ("核心思路", paper.get("approach") or ""),
        ("方法路径", paper.get("method") or ""),
    ]
    for title, content in sections:
        cleaned = _clean_text(content)
        if cleaned:
            lines += ["", f"**{title}**", "", cleaned]

    insights = _abstract_insights(paper.get("abstract") or "")
    if insights:
        lines += ["", "**摘要线索**", ""]
        lines.extend(f"- {insight}" for insight in insights)
    elif paper.get("short_review"):
        lines += ["", "**摘要线索**", "", f"- {_clip(_clean_text(paper['short_review']), 260)}"]


def _append_quality_evaluation(lines: list[str], paper: dict) -> None:
    reasons = _join_limited(paper.get("quality_reasons") or [], limit=3) or "暂无"
    concerns = _join_limited(paper.get("quality_concerns") or [], limit=2) or "暂无"
    lines += [
        "",
        "**评估意见（仅 S/A）**",
        "",
        f"- 推荐动作：{paper.get('quality_recommendation') or '待人工复核'}",
        f"- 推荐理由：{reasons}",
        f"- 主要顾虑：{concerns}",
    ]


def _append_compact_reading(lines: list[str], paper: dict) -> None:
    overview_parts = [
        _clean_text(paper.get("problem") or ""),
        _clean_text(paper.get("approach") or ""),
    ]
    overview = " ".join(part for part in overview_parts if part)
    if not overview:
        overview = _clean_text(paper.get("short_review") or "")
    if overview:
        lines += ["", "**简要概览**", "", _clip(overview, 360)]


def _abstract_insights(abstract: str) -> list[str]:
    sentences = _split_sentences(abstract)
    insights: list[str] = []
    used: set[str] = set()
    for label, markers in ABSTRACT_INSIGHT_GROUPS:
        sentence = _find_sentence(sentences, markers, used)
        if sentence:
            used.add(sentence)
            insights.append(f"{label}：{_clip(sentence, 320)}")
    if not insights and sentences:
        insights.append(f"摘要首句：{_clip(sentences[0], 320)}")
    return insights[:3]


def _find_sentence(sentences: list[str], markers: list[str], used: set[str]) -> str | None:
    for sentence in sentences:
        if sentence in used:
            continue
        lower = sentence.lower()
        if any(marker in lower for marker in markers):
            return sentence
    return None


def _split_sentences(text: str) -> list[str]:
    clean = _clean_text(text)
    if not clean:
        return []
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?。！？])\s+", clean)
        if sentence.strip()
    ]


def _join_limited(values: list[str], limit: int) -> str:
    cleaned = [str(value).strip() for value in values if str(value).strip()]
    return "；".join(cleaned[:limit])


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _clip(value: str, limit: int) -> str:
    clean = _clean_text(value)
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3].rstrip() + "..."


if __name__ == "__main__":
    main()
