from __future__ import annotations

from dataclasses import replace
import re
import shutil
from pathlib import Path

from .models import Classification, FileRecord, Paper, PaperSummary, QualityReview
from .quality import render_quality_review_markdown
from .summarizer import DIRECTION_LABELS, render_summary_markdown


class FileStore:
    def __init__(self, base_path: str | Path) -> None:
        self.base_path = Path(base_path)

    def write_paper(
        self,
        paper: Paper,
        classification: Classification,
        summary: PaperSummary,
        pdf_bytes: bytes | None = None,
        existing_pdf_path: str | Path | None = None,
    ) -> FileRecord:
        storage_dir = classification.storage_dir or "needs_review"
        paper_dir = self.base_path / storage_dir / _paper_dir_name(paper)
        paper_dir.mkdir(parents=True, exist_ok=True)

        metadata_path = paper_dir / "metadata.yaml"
        summary_path = paper_dir / "summary.md"
        links_path = paper_dir / "links.md"
        pdf_path = paper_dir / "paper.pdf"

        metadata_path.write_text(_render_metadata(paper, classification), encoding="utf-8")
        links_path.write_text(_render_links(paper), encoding="utf-8")

        summary_markdown = render_summary_markdown(paper, classification, summary)
        status = _write_summary(summary_path, summary_markdown)
        if pdf_bytes:
            pdf_path.write_bytes(pdf_bytes)
            status = f"{status}_pdf_saved"
        elif pdf_path.exists() and pdf_path.stat().st_size > 0:
            status = f"{status}_pdf_exists"
        elif existing_pdf_path:
            existing_path = Path(existing_pdf_path)
            if existing_path.exists() and existing_path.stat().st_size > 0:
                if existing_path.resolve() != pdf_path.resolve():
                    shutil.copy2(existing_path, pdf_path)
                status = f"{status}_pdf_reused"
            else:
                pdf_path = None
        else:
            pdf_path = None

        return FileRecord(
            arxiv_id=paper.arxiv_id,
            paper_dir=str(paper_dir),
            metadata_path=str(metadata_path),
            summary_path=str(summary_path),
            links_path=str(links_path),
            pdf_path=str(pdf_path) if pdf_path else None,
            status=status,
        )

    def write_quality_review(
        self,
        record: FileRecord,
        paper: Paper,
        classification: Classification,
        review: QualityReview,
    ) -> FileRecord:
        review_path = Path(record.paper_dir) / "review.md"
        review_path.write_text(
            render_quality_review_markdown(paper, classification, review),
            encoding="utf-8",
        )
        return replace(record, review_path=str(review_path))

    def find_existing_pdf(
        self,
        paper: Paper,
        classification: Classification | None = None,
    ) -> Path | None:
        if classification is not None:
            storage_dir = classification.storage_dir or "needs_review"
            target_pdf = self.base_path / storage_dir / _paper_dir_name(paper) / "paper.pdf"
            if target_pdf.exists() and target_pdf.stat().st_size > 0:
                return target_pdf

        for metadata_path in self.base_path.rglob("metadata.yaml"):
            metadata = metadata_path.read_text(encoding="utf-8")
            if _extract_quoted(metadata, "arxiv_id") != paper.arxiv_id:
                continue
            candidate = metadata_path.parent / "paper.pdf"
            if candidate.exists() and candidate.stat().st_size > 0:
                return candidate
        return None

    def write_direction_summaries(self, directions: list[str]) -> list[Path]:
        written: list[Path] = []
        for direction in sorted(set(directions)):
            direction_dir = self.base_path / direction
            if not direction_dir.exists():
                continue
            papers = _collect_direction_papers(direction_dir)
            if not papers:
                continue
            summary_path = direction_dir / "summary.md"
            summary_path.write_text(
                _render_direction_summary(direction, direction_dir, papers),
                encoding="utf-8",
            )
            written.append(summary_path)
        return written


def _write_summary(path: Path, content: str) -> str:
    if not path.exists():
        path.write_text(content, encoding="utf-8")
        return "summary_created"
    current = path.read_text(encoding="utf-8")
    if current == content:
        return "summary_unchanged"
    generated = path.with_name("summary.generated.md")
    generated.write_text(content, encoding="utf-8")
    return "summary_exists_generated"


def _paper_dir_name(paper: Paper) -> str:
    slug = _slugify(paper.title)
    if slug:
        return slug
    return re.sub(r"[^A-Za-z0-9._-]+", "_", paper.arxiv_id)


def _slugify(value: str, limit: int = 72) -> str:
    normalized = value.lower()
    normalized = re.sub(r"[^a-z0-9]+", "_", normalized)
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    return normalized[:limit].strip("_")


def _render_metadata(paper: Paper, classification: Classification) -> str:
    lines = [
        f"arxiv_id: {_yaml_quote(paper.arxiv_id)}",
        f"raw_id: {_yaml_quote(paper.raw_id)}",
        f"source: {_yaml_quote(paper.source)}",
        f"source_id: {_yaml_quote(paper.source_id or '')}",
        f"version: {_yaml_quote(paper.version or '')}",
        f"published: {_yaml_quote(paper.published or '')}",
        f"updated: {_yaml_quote(paper.updated or '')}",
        f"primary_category: {_yaml_quote(paper.primary_category or '')}",
        f"primary_direction: {_yaml_quote(classification.primary_direction or '')}",
        f"venue_name: {_yaml_quote(paper.venue_name or '')}",
        f"ccf_tier: {_yaml_quote(paper.ccf_tier or '')}",
        f"ccf_area: {_yaml_quote(paper.ccf_area or '')}",
        f"classification_score: {classification.score}",
        f"needs_review: {str(classification.needs_review).lower()}",
        f"abstract_url: {_yaml_quote(paper.abstract_url or '')}",
        f"pdf_url: {_yaml_quote(paper.pdf_url or '')}",
        f"published_version_url: {_yaml_quote(paper.published_version_url or '')}",
        f"open_access_pdf_url: {_yaml_quote(paper.open_access_pdf_url or '')}",
        f"doi: {_yaml_quote(paper.doi or '')}",
        f"journal_ref: {_yaml_quote(paper.journal_ref or '')}",
        "authors:",
        *[f"  - {_yaml_quote(author)}" for author in paper.authors],
        "categories:",
        *[f"  - {_yaml_quote(category)}" for category in paper.categories],
        "matched_directions:",
        *[f"  - {_yaml_quote(direction)}" for direction in classification.matched_directions],
        "matched_keywords:",
        *[f"  - {_yaml_quote(keyword)}" for keyword in classification.matched_keywords],
        "title: |",
        *[f"  {line}" for line in paper.title.splitlines()],
        "abstract: |",
        *[f"  {line}" for line in paper.abstract.splitlines()],
    ]
    if paper.comment:
        lines.extend(["comment: |", *[f"  {line}" for line in paper.comment.splitlines()]])
    return "\n".join(lines) + "\n"


def _render_links(paper: Paper) -> str:
    lines = [
        f"# Links for {paper.arxiv_id}",
        "",
        f"- Source: {paper.source or 'Unknown'}",
        f"- Paper page: {paper.abstract_url or paper.published_version_url or 'Unknown'}",
        f"- PDF: {paper.pdf_url or paper.open_access_pdf_url or 'Unknown'}",
        f"- DOI: {paper.doi or 'Unknown'}",
        f"- Venue: {paper.venue_name or paper.journal_ref or 'Unknown'}",
        f"- CCF Tier: {paper.ccf_tier or 'Unknown'}",
        "",
    ]
    return "\n".join(lines)


def _yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _collect_direction_papers(direction_dir: Path) -> list[dict[str, str]]:
    papers: list[dict[str, str]] = []
    for paper_dir in sorted(path for path in direction_dir.iterdir() if path.is_dir()):
        metadata_path = paper_dir / "metadata.yaml"
        summary_path = paper_dir / "summary.md"
        if not metadata_path.exists() or not summary_path.exists():
            continue
        metadata = metadata_path.read_text(encoding="utf-8")
        summary = summary_path.read_text(encoding="utf-8")
        papers.append(
            {
                "title": _extract_block(metadata, "title") or paper_dir.name,
                "arxiv_id": _extract_quoted(metadata, "arxiv_id") or "",
                "updated": _extract_quoted(metadata, "updated") or "",
                "pdf_url": _extract_quoted(metadata, "pdf_url") or "",
                "paper_pdf": _relative_link(direction_dir, paper_dir / "paper.pdf"),
                "paper_summary": _relative_link(direction_dir, summary_path),
                "paper_review": _relative_link(direction_dir, paper_dir / "review.md"),
                "quality_tier": _extract_review_value(paper_dir / "review.md", "质量等级"),
                "quality_score": _extract_review_value(paper_dir / "review.md", "质量分"),
                "problem": _extract_section(summary, "论文想解决的问题"),
                "difficulty": _extract_section(summary, "论文的难点"),
                "approach": _extract_section(summary, "论文解决思路"),
                "method": _extract_section(summary, "论文的解决方式"),
                "review": _extract_section(summary, "简短评价"),
            }
        )
    papers.sort(key=lambda item: (item["updated"], item["title"]), reverse=True)
    return papers


def _render_direction_summary(
    direction: str,
    direction_dir: Path,
    papers: list[dict[str, str]],
) -> str:
    direction_label = DIRECTION_LABELS.get(direction, direction)
    lines = [
        f"# {direction_label}论文汇总",
        "",
        f"- 方向目录: `{direction}`",
        f"- 论文数量: {len(papers)}",
        "- 说明: 本文件汇总该方向下每一篇论文的单篇 `summary.md` 内容。",
        "",
    ]
    for index, paper in enumerate(papers, start=1):
        lines.extend(
            [
                f"## {index}. {paper['title']}",
                "",
                f"- 论文ID: {paper['arxiv_id'] or '未知'}",
                f"- 更新时间: {paper['updated'] or '未知'}",
                f"- 质量评级: {_format_quality(paper)}",
                f"- 本地 PDF: [{paper['paper_pdf']}]({paper['paper_pdf']})",
                f"- 单篇总结: [{paper['paper_summary']}]({paper['paper_summary']})",
                f"- 质量评审: [{paper['paper_review']}]({paper['paper_review']})",
                f"- 论文 PDF: {paper['pdf_url'] or '未知'}",
                "",
                "### 论文想解决的问题",
                "",
                paper["problem"] or "暂无总结。",
                "",
                "### 论文的难点",
                "",
                paper["difficulty"] or "暂无总结。",
                "",
                "### 论文解决思路",
                "",
                paper["approach"] or "暂无总结。",
                "",
                "### 论文的解决方式",
                "",
                paper["method"] or "暂无总结。",
                "",
                "### 简短评价",
                "",
                paper["review"] or "暂无总结。",
                "",
            ]
        )
    return "\n".join(lines)


def _extract_quoted(text: str, key: str) -> str:
    match = re.search(rf"^{re.escape(key)}:\s*\"([^\"]*)\"", text, flags=re.M)
    return match.group(1) if match else ""


def _extract_block(text: str, key: str) -> str:
    match = re.search(rf"^{re.escape(key)}: \|\n((?:  .*\n?)*)", text, flags=re.M)
    if not match:
        return ""
    return "\n".join(
        line[2:] if line.startswith("  ") else line
        for line in match.group(1).splitlines()
    ).strip()


def _extract_section(markdown: str, heading: str) -> str:
    pattern = rf"^## {re.escape(heading)}\n\n(.*?)(?=\n## |\Z)"
    match = re.search(pattern, markdown, flags=re.M | re.S)
    return match.group(1).strip() if match else ""


def _extract_review_value(path: Path, key: str) -> str:
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8")
    match = re.search(rf"^- {re.escape(key)}:\s*(.+)$", text, flags=re.M)
    return match.group(1).strip() if match else ""


def _format_quality(paper: dict[str, str]) -> str:
    tier = paper.get("quality_tier") or "待评分"
    score = paper.get("quality_score") or ""
    return f"{tier}（{score}）" if score else tier


def _relative_link(base_dir: Path, target: Path) -> str:
    try:
        return target.relative_to(base_dir).as_posix()
    except ValueError:
        return target.as_posix()
