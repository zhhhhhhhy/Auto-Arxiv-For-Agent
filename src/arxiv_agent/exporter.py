from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable, Mapping


def export_rows_to_markdown(rows: Iterable[Mapping[str, object]], output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# 近期智能体论文", ""]
    for row in rows:
        title = _row_get(row, "title") or "暂无标题"
        arxiv_id = _row_get(row, "arxiv_id") or "未知"
        source = _row_get(row, "source") or "arxiv"
        topic_name = _row_get(row, "topic_name") or "待复核"
        updated = _row_get(row, "updated") or "未知"
        pdf_url = _row_get(row, "pdf_url") or "未知"
        publication = _row_get(row, "publication") or {}
        problem = _row_get(row, "problem") or "暂无总结"
        summary_path = _row_get(row, "summary_path") or ""
        review_path = _row_get(row, "review_path") or ""
        quality_tier = _row_get(row, "quality_tier") or "待评分"
        quality_score = _row_get(row, "quality_score")
        quality_display = (
            f"{quality_tier}（{float(quality_score):.1f}/100）"
            if isinstance(quality_score, int | float)
            else str(quality_tier)
        )
        lines.extend(
            [
                f"## {title}",
                "",
                f"- 论文ID: {arxiv_id}",
                f"- 来源: {source}",
                f"- 方向: {topic_name}",
                f"- 更新时间: {updated}",
                f"- 质量评级: {quality_display}",
                f"- 发表信息: {_publication_display(publication)}",
                f"- PDF: {pdf_url}",
                f"- 本地总结: {summary_path}",
                f"- 质量评审: {review_path}",
                "",
                str(problem),
                "",
            ]
        )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _row_get(row: Mapping[str, object], key: str) -> Any:
    if hasattr(row, "get"):
        return row.get(key)  # type: ignore[union-attr]
    try:
        return row[key]
    except (KeyError, IndexError, TypeError):
        return None


def _publication_display(value: object) -> str:
    if not isinstance(value, dict) or not value:
        return "未知"
    tier = value.get("ccf_tier") or "未知"
    journal = value.get("journal_name") or "未知期刊"
    date = value.get("publication_date") or "未知日期"
    return f"CCF {tier} · {journal} · {date}"
