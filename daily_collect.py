#!/usr/bin/env python3
"""
Daily collection script: collects yesterday's arXiv agent papers and
generates a dated summary at the project root.

Schedule via cron (10:00 AM daily):
    0 10 * * * cd /data/zhy/autoResearchAgent && /home/lhyq-4090/miniconda3/bin/python daily_collect.py >> logs/daily.log 2>&1
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

# Always run relative to this script's directory (project root)
os.chdir(Path(__file__).parent)

# ── configuration ─────────────────────────────────────────────────────────────
CONFIG = "config/agent_topics_careful.toml"
DAYS = 2               # fetch past 2 days to handle timezone edge cases
MAX_RESULTS = 30       # per topic — daily run has far fewer papers
INTER_TOPIC_PAUSE = (20, 45)  # seconds between topics
LOG_LEVEL = "INFO"
INDEX_PATH = Path("data/index/papers_index.json")
LOGS_DIR = Path("logs")

ALL_TOPICS = [
    "llm_agents",
    "workflow_orchestration_agents",
    "agentic_rl_agents",
    "self_evolving_agents",
    "planning_reasoning_agents",
    "multimodal_agents",
    "rag_memory_agents",
    "multi_agent_systems",
    "gui_computer_control_agents",
    "agent_protocol_infrastructure",
    "web_agents",
    "data_science_analytics_agents",
    "agent_security_privacy",
    "tool_use_agents",
    "software_engineering_agents",
    "embodied_robot_agents",
    "scientific_discovery_agents",
    "healthcare_medical_agents",
    "evaluation_safety_agents",
    "education_tutoring_agents",
    "finance_business_agents",
    "social_simulation_agents",
    "personal_assistant_agents",
    "game_environment_agents",
]

DIRECTION_LABELS: dict[str, str] = {
    "llm_agents": "大语言模型智能体",
    "tool_use_agents": "工具调用智能体",
    "planning_reasoning_agents": "规划与推理智能体",
    "rag_memory_agents": "检索增强与记忆智能体",
    "multi_agent_systems": "多智能体系统",
    "web_agents": "网页与 GUI 智能体",
    "software_engineering_agents": "软件工程智能体",
    "embodied_robot_agents": "具身与机器人智能体",
    "evaluation_safety_agents": "智能体评测与安全",
    "workflow_orchestration_agents": "工作流编排智能体",
    "agentic_rl_agents": "强化学习与训练智能体",
    "self_evolving_agents": "自进化智能体",
    "multimodal_agents": "多模态智能体",
    "gui_computer_control_agents": "GUI 与电脑控制智能体",
    "agent_protocol_infrastructure": "智能体协议与基础设施",
    "agent_security_privacy": "智能体安全与隐私",
    "scientific_discovery_agents": "科研发现智能体",
    "healthcare_medical_agents": "医疗健康智能体",
    "education_tutoring_agents": "教育与辅导智能体",
    "finance_business_agents": "金融与商业智能体",
    "social_simulation_agents": "社会仿真智能体",
    "personal_assistant_agents": "个人助理智能体",
    "data_science_analytics_agents": "数据科学与分析智能体",
    "game_environment_agents": "游戏环境智能体",
}

TIER_SECTIONS = [
    ("top", "今日推荐精读（S/A 级）", "优先阅读：本节展开研究问题、关键难点、核心思路、方法路径、摘要线索与评估意见。"),
    ("skim", "可以略读（B 级）", "有一定价值：本节只保留简要概览，避免日报过长。"),
    ("archive", "仅归档（C 级）", "质量或相关性信号偏弱：本节只做归档式摘要。"),
    ("unrated", "待评分", "历史数据或异常记录暂未生成质量评审：本节只做简要记录。"),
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


# ── helpers ───────────────────────────────────────────────────────────────────

def _load_index() -> dict:
    if not INDEX_PATH.exists():
        return {"papers": {}}
    return json.loads(INDEX_PATH.read_text(encoding="utf-8"))


def _get_all_arxiv_ids() -> set[str]:
    return set(_load_index()["papers"].keys())


def _run_topic(topic: str, ids_before: set[str]) -> dict:
    cmd = [
        sys.executable, "-m", "arxiv_agent",
        "--config", CONFIG,
        "--log-level", LOG_LEVEL,
        "run",
        "--topic", topic,
        "--max-results", str(MAX_RESULTS),
        "--days", str(DAYS),
    ]
    print(f"\n{'='*60}\n[TOPIC] {topic}\n{'='*60}")
    result = subprocess.run(cmd, capture_output=False, text=True)
    new_ids = _get_all_arxiv_ids() - ids_before
    return {"topic": topic, "returncode": result.returncode, "new_papers": len(new_ids)}


def _collect_yesterday_papers(yesterday_prefix: str) -> list[dict]:
    """Return index records whose updated or published date matches yesterday."""
    index = _load_index()
    papers = index.get("papers", {})
    matched: list[dict] = []
    for arxiv_id, record in papers.items():
        paper = record.get("paper") or {}
        updated = paper.get("updated") or ""
        published = paper.get("published") or ""
        if updated.startswith(yesterday_prefix) or published.startswith(yesterday_prefix):
            classification = record.get("classification") or {}
            summary = record.get("summary") or {}
            quality = record.get("quality") or {}
            files = record.get("files") or {}
            publication = record.get("publication") or {}
            matched.append({
                "arxiv_id": arxiv_id,
                "title": paper.get("title") or "暂无标题",
                "authors": paper.get("authors") or [],
                "categories": paper.get("categories") or [],
                "updated": updated,
                "published": published,
                "pdf_url": paper.get("pdf_url") or "",
                "abstract_url": paper.get("abstract_url") or "",
                "abstract": paper.get("abstract") or "",
                "direction": classification.get("primary_direction") or "unknown",
                "matched_keywords": classification.get("matched_keywords") or [],
                "problem": summary.get("problem") or "",
                "difficulty": summary.get("difficulty") or "",
                "approach": summary.get("approach") or "",
                "method": summary.get("method") or "",
                "short_review": summary.get("short_review") or "",
                "quality_score": quality.get("score"),
                "quality_tier": quality.get("tier") or "",
                "quality_recommendation": quality.get("recommendation") or "",
                "quality_reasons": quality.get("reasons") or [],
                "quality_concerns": quality.get("concerns") or [],
                "summary_path": files.get("summary_path") or "",
                "review_path": files.get("review_path") or "",
                "publication": publication,
            })
    return matched


def _generate_summary(papers: list[dict], yesterday: str, output_path: Path) -> None:
    """Write the daily summary markdown to output_path."""
    by_direction = _group_by_direction(papers)
    sorted_dirs = sorted(by_direction.items(), key=lambda x: (-len(x[1]), x[0]))
    bucketed = {
        key: [paper for paper in papers if _quality_bucket(paper) == key]
        for key, _title, _description in TIER_SECTIONS
    }
    top_count = len(bucketed["top"])

    lines: list[str] = [
        f"# 智能体论文日报 · {yesterday}",
        "",
        f"> 采集时间：{datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}  ",
        f"> 昨日新增论文总数：**{len(papers)}** 篇，覆盖 **{len(by_direction)}** 个方向  ",
        f"> 推荐精读：**{top_count}** 篇；S/A 展开具体思路与评估，其余按 B/C/待评分简要归档",
        "",
        "---",
        "",
        "## 目录",
        "",
    ]

    for key, title, _description in TIER_SECTIONS:
        lines.append(f"- {title}：{len(bucketed[key])} 篇")

    lines += ["", "## 方向概览", ""]

    for direction, dir_papers in sorted_dirs:
        label = DIRECTION_LABELS.get(direction, direction)
        top_in_direction = sum(1 for paper in dir_papers if _quality_bucket(paper) == "top")
        lines.append(f"- {label}（{len(dir_papers)} 篇，推荐精读 {top_in_direction} 篇）")

    lines += ["", "---", ""]

    for key, title, description in TIER_SECTIONS:
        section_papers = _sort_papers(bucketed[key])
        lines += [
            f"## {title}",
            "",
            description,
            "",
        ]
        if not section_papers:
            lines += ["暂无。", ""]
            continue

        for direction, dir_papers in _sorted_direction_groups(section_papers):
            label = DIRECTION_LABELS.get(direction, direction)
            lines += [
                f"### {label}",
                "",
                f"**方向标识**：`{direction}`  **本层论文数**：{len(dir_papers)} 篇",
                "",
            ]
            for paper in _sort_papers(dir_papers):
                _append_paper(lines, paper)

    output_path.write_text("\n".join(lines), encoding="utf-8")


def _group_by_direction(papers: list[dict]) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for paper in papers:
        grouped.setdefault(paper["direction"], []).append(paper)
    return grouped


def _sorted_direction_groups(papers: list[dict]) -> list[tuple[str, list[dict]]]:
    grouped = _group_by_direction(papers)
    return sorted(grouped.items(), key=lambda item: (-len(item[1]), item[0]))


def _quality_bucket(paper: dict) -> str:
    tier = str(paper.get("quality_tier") or "").upper()
    if tier in {"S", "A"}:
        return "top"
    if tier == "B":
        return "skim"
    if tier == "C":
        return "archive"
    return "unrated"


def _sort_papers(papers: list[dict]) -> list[dict]:
    return sorted(
        papers,
        key=lambda paper: (
            _quality_score(paper),
            paper.get("updated") or paper.get("published") or "",
            paper.get("title") or "",
        ),
        reverse=True,
    )


def _quality_score(paper: dict) -> float:
    value = paper.get("quality_score")
    if isinstance(value, int | float):
        return float(value)
    try:
        return float(value)
    except (TypeError, ValueError):
        return -1.0


def _append_paper(lines: list[str], paper: dict) -> None:
    authors_str = "、".join(paper["authors"][:3])
    if len(paper["authors"]) > 3:
        authors_str += f" 等 {len(paper['authors'])} 人"
    keywords_str = "、".join(paper["matched_keywords"][:5]) or "无"
    is_top = _quality_bucket(paper) == "top"
    lines += [
        f"#### {paper['title']}",
        "",
        f"- **arXiv ID**: {paper['arxiv_id']}",
        f"- **更新时间**: {paper['updated'] or paper['published']}",
        f"- **作者**: {authors_str or '未知'}",
        f"- **分类**: {', '.join(paper['categories']) or '未知'}",
        f"- **PDF**: {paper['pdf_url'] or '暂无'}",
        f"- **摘要页**: {paper['abstract_url'] or '暂无'}",
        f"- **命中关键词**: {keywords_str}",
    ]
    publication = paper.get("publication") or {}
    if publication.get("ccf_tier") == "A":
        lines += [
            f"- **CCF A 发表**: {publication.get('journal_name') or '未知'}（{publication.get('journal_abbr') or '未知'}）",
            f"- **正式发表时间**: {publication.get('publication_date') or '未知'}",
            f"- **正式发表链接**: {publication.get('published_version_url') or '暂无'}",
            f"- **发表匹配方式**: {publication.get('match_type') or '未知'}",
        ]
    if is_top:
        lines += [
            f"- **质量评级**: {_quality_display(paper)}",
            f"- **推荐动作**: {paper.get('quality_recommendation') or '待人工复核'}",
        ]
    if paper["summary_path"]:
        lines.append(f"- **本地总结**: {paper['summary_path']}")
    if is_top and paper["review_path"]:
        lines.append(f"- **质量评审**: {paper['review_path']}")
    if is_top:
        _append_detailed_reading(lines, paper)
        _append_quality_evaluation(lines, paper)
    else:
        _append_compact_reading(lines, paper)
    lines.append("")


def _quality_display(paper: dict) -> str:
    tier = str(paper.get("quality_tier") or "待评分").upper()
    score = _quality_score(paper)
    if score >= 0:
        return f"{tier}（{score:.1f}/100）"
    return tier


def _join_limited(values: list[str], limit: int) -> str:
    cleaned = [str(value).strip() for value in values if str(value).strip()]
    return "；".join(cleaned[:limit])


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


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _clip(value: str, limit: int) -> str:
    clean = _clean_text(value)
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3].rstrip() + "..."


# ── main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    now = datetime.now(UTC)
    yesterday = (now - timedelta(days=1)).date()
    yesterday_prefix = yesterday.isoformat()  # "YYYY-MM-DD"
    today_str = now.strftime("%Y%m%d")
    summary_path = Path(f"{today_str}_summary.md")

    LOGS_DIR.mkdir(exist_ok=True)

    print(f"{'='*60}")
    print(f"arXiv Daily Collect — {now.strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"Target date: {yesterday_prefix}  |  Config: {CONFIG}")
    print(f"Max results/topic: {MAX_RESULTS}  |  Days window: {DAYS}")
    print(f"{'='*60}\n")

    # ── phase 1: collect ──────────────────────────────────────────────────────
    results = []
    for i, topic in enumerate(ALL_TOPICS):
        ids_before = _get_all_arxiv_ids()
        info = _run_topic(topic, ids_before)
        results.append(info)
        print(f"  → new papers this run: {info['new_papers']}  |  rc={info['returncode']}")
        if i < len(ALL_TOPICS) - 1:
            pause = random.uniform(*INTER_TOPIC_PAUSE)
            print(f"  Pausing {pause:.0f}s…")
            time.sleep(pause)

    total_new = sum(r["new_papers"] for r in results)
    print(f"\n{'='*60}")
    print(f"COLLECTION DONE — total new papers: {total_new}")
    for r in results:
        status = "✓" if r["returncode"] == 0 else "✗"
        print(f"  {status} {r['topic']:45s}  +{r['new_papers']}")
    print(f"{'='*60}\n")

    # ── phase 2: generate summary ─────────────────────────────────────────────
    print(f"Filtering papers from {yesterday_prefix}…")
    yesterday_papers = _collect_yesterday_papers(yesterday_prefix)
    print(f"Found {len(yesterday_papers)} papers from yesterday.")

    _generate_summary(yesterday_papers, yesterday_prefix, summary_path)
    print(f"Summary written → {summary_path.resolve()}")


if __name__ == "__main__":
    main()
