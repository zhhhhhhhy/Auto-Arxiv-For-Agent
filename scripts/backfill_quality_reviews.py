#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from arxiv_agent.file_store import FileStore
from arxiv_agent.models import Classification, Paper, PaperSummary
from arxiv_agent.quality import (
    QualityReviewer,
    extract_pdf_text,
    render_quality_review_markdown,
)


def main() -> None:
    args = _parse_args()
    index_path = Path(args.index_path)
    index = _read_json(index_path)
    papers = index.get("papers", {})
    if not isinstance(papers, dict):
        raise ValueError(f"Invalid papers index: {index_path}")

    reviewer = QualityReviewer()
    now = _now()
    stats = {
        "total": len(papers),
        "reviewed": 0,
        "skipped": 0,
        "quality_records": 0,
        "review_files": 0,
        "missing_paper_dir": 0,
        "failed": 0,
    }

    items = sorted(papers.items(), key=lambda item: item[1].get("last_seen_at", ""))
    if args.limit is not None:
        items = items[: args.limit]

    for arxiv_id, record in items:
        if not isinstance(record, dict):
            stats["failed"] += 1
            continue
        try:
            if _should_skip(record, force=args.force):
                stats["skipped"] += 1
                continue

            paper = _paper_from_record(arxiv_id, record)
            classification = _classification_from_record(record)
            summary = _summary_from_record(record)
            pdf_path = _pdf_path_from_record(record)
            full_text = "" if args.no_pdf_text else extract_pdf_text(pdf_path)
            review = reviewer.review(
                paper,
                classification,
                summary,
                full_text=full_text,
            )

            record["quality"] = {
                **review.as_dict(),
                "generated_at": now,
                "backfilled": True,
            }
            stats["quality_records"] += 1

            review_path = _review_path_from_record(record)
            if review_path is None:
                stats["missing_paper_dir"] += 1
            else:
                if not args.dry_run:
                    review_path.parent.mkdir(parents=True, exist_ok=True)
                    review_path.write_text(
                        render_quality_review_markdown(paper, classification, review),
                        encoding="utf-8",
                    )
                    files = record.setdefault("files", {})
                    if isinstance(files, dict):
                        files["review_path"] = str(review_path)
                        files["updated_at"] = now
                stats["review_files"] += 1

            stats["reviewed"] += 1
            if args.progress and stats["reviewed"] % args.progress == 0:
                print(
                    f"reviewed={stats['reviewed']} "
                    f"review_files={stats['review_files']} failed={stats['failed']}",
                    flush=True,
                )
        except Exception as exc:  # pragma: no cover - diagnostic path for real data
            stats["failed"] += 1
            print(f"FAILED {arxiv_id}: {exc}", flush=True)

    if not args.dry_run:
        _write_json(index_path, index)

    refreshed = 0
    if not args.dry_run and not args.skip_direction_summaries:
        directions = _directions_from_index(papers)
        refreshed = len(FileStore(args.paper_store_path).write_direction_summaries(directions))

    print(
        "Backfill complete: "
        + ", ".join(f"{key}={value}" for key, value in stats.items())
        + f", refreshed_direction_summaries={refreshed}, dry_run={args.dry_run}"
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Backfill quality reviews for existing project-local papers.",
    )
    parser.add_argument(
        "--index-path",
        default="data/index/papers_index.json",
        help="Path to papers_index.json.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Only process the first N papers, useful for smoke checks.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate quality reviews even when they already exist.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Compute reviews without writing review.md or updating the index.",
    )
    parser.add_argument(
        "--no-pdf-text",
        action="store_true",
        help="Skip PDF text extraction and score from metadata only.",
    )
    parser.add_argument(
        "--progress",
        type=int,
        default=50,
        help="Print progress every N reviewed papers. Use 0 to disable.",
    )
    parser.add_argument(
        "--paper-store-path",
        default="data",
        help="Base data directory used when refreshing direction summaries.",
    )
    parser.add_argument(
        "--skip-direction-summaries",
        action="store_true",
        help="Do not refresh data/{direction}/summary.md after backfill.",
    )
    return parser.parse_args()


def _should_skip(record: dict[str, Any], force: bool) -> bool:
    if force:
        return False
    quality = record.get("quality") or {}
    files = record.get("files") or {}
    review_path = files.get("review_path") if isinstance(files, dict) else None
    return bool(
        isinstance(quality, dict)
        and quality.get("tier")
        and quality.get("score") is not None
        and (not review_path or Path(review_path).exists())
    )


def _paper_from_record(arxiv_id: str, record: dict[str, Any]) -> Paper:
    payload = record.get("paper") or {}
    if not isinstance(payload, dict):
        payload = {}
    return Paper(
        arxiv_id=str(payload.get("arxiv_id") or arxiv_id),
        raw_id=str(payload.get("raw_id") or arxiv_id),
        version=_optional_str(payload.get("version")),
        title=str(payload.get("title") or "Untitled"),
        abstract=str(payload.get("abstract") or ""),
        authors=list(payload.get("authors") or []),
        categories=list(payload.get("categories") or []),
        primary_category=_optional_str(payload.get("primary_category")),
        published=_optional_str(payload.get("published")),
        updated=_optional_str(payload.get("updated")),
        abstract_url=_optional_str(payload.get("abstract_url")),
        pdf_url=_optional_str(payload.get("pdf_url")),
        doi=_optional_str(payload.get("doi")),
        journal_ref=_optional_str(payload.get("journal_ref")),
        comment=_optional_str(payload.get("comment")),
    )


def _classification_from_record(record: dict[str, Any]) -> Classification:
    payload = record.get("classification") or {}
    if not isinstance(payload, dict):
        payload = {}
    return Classification(
        is_agent=bool(payload.get("is_agent", True)),
        primary_direction=_optional_str(payload.get("primary_direction")),
        storage_dir=_optional_str(payload.get("storage_dir")),
        matched_directions=list(payload.get("matched_directions") or []),
        matched_keywords=list(payload.get("matched_keywords") or []),
        excluded_keywords=list(payload.get("excluded_keywords") or []),
        score=float(payload.get("score") or 0.0),
        needs_review=bool(payload.get("needs_review", False)),
    )


def _summary_from_record(record: dict[str, Any]) -> PaperSummary:
    payload = record.get("summary") or {}
    if not isinstance(payload, dict):
        payload = {}
    return PaperSummary(
        problem=str(payload.get("problem") or ""),
        difficulty=str(payload.get("difficulty") or ""),
        approach=str(payload.get("approach") or ""),
        method=str(payload.get("method") or ""),
        short_review=str(payload.get("short_review") or ""),
        source=str(payload.get("source") or "metadata"),
    )


def _pdf_path_from_record(record: dict[str, Any]) -> Path | None:
    files = record.get("files") or {}
    if not isinstance(files, dict):
        return None
    pdf_path = files.get("pdf_path")
    if pdf_path and Path(pdf_path).exists():
        return Path(pdf_path)
    paper_dir = files.get("paper_dir")
    if paper_dir:
        candidate = Path(paper_dir) / "paper.pdf"
        if candidate.exists():
            return candidate
    return None


def _review_path_from_record(record: dict[str, Any]) -> Path | None:
    files = record.get("files") or {}
    if not isinstance(files, dict):
        return None
    paper_dir = files.get("paper_dir")
    if not paper_dir:
        return None
    return Path(paper_dir) / "review.md"


def _directions_from_index(papers: dict[str, Any]) -> list[str]:
    directions: set[str] = set()
    for record in papers.values():
        if not isinstance(record, dict):
            continue
        classification = record.get("classification") or {}
        if isinstance(classification, dict):
            storage_dir = classification.get("storage_dir")
            if storage_dir:
                directions.add(str(storage_dir))
                continue
        files = record.get("files") or {}
        if isinstance(files, dict) and files.get("paper_dir"):
            parent = Path(str(files["paper_dir"])).parent.name
            if parent:
                directions.add(parent)
    return sorted(directions)


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    text = str(value)
    return text if text else None


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    tmp_path.replace(path)


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


if __name__ == "__main__":
    main()
