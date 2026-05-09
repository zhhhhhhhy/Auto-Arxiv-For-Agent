from __future__ import annotations

import json
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Iterable

from .models import Classification, FileRecord, Paper, PaperSummary, PublicationRecord, QualityReview


class Storage:
    """Project-local JSON index storage.

    The source of truth for paper details remains the per-paper folder under
    data/{agent_direction}/{paper_title}. These JSON files provide lightweight de-duplication, run
    history, and export lookup without requiring SQLite or another database.
    """

    def __init__(self, index_path: str | Path) -> None:
        self.index_path = Path(index_path)
        self.papers_path = self.index_path / "papers_index.json"
        self.runs_path = self.index_path / "runs_index.json"

    def close(self) -> None:
        return None

    def init_schema(self) -> None:
        self.index_path.mkdir(parents=True, exist_ok=True)
        if not self.papers_path.exists():
            _write_json(self.papers_path, {"papers": {}})
        if not self.runs_path.exists():
            _write_json(self.runs_path, {"runs": []})

    def begin_run(self, topics: Iterable[str]) -> int:
        self.init_schema()
        runs = self._load_runs()
        run_id = len(runs["runs"]) + 1
        runs["runs"].append(
            {
                "id": run_id,
                "started_at": _now(),
                "finished_at": None,
                "status": "running",
                "topics": list(topics),
                "fetched_count": 0,
                "inserted_count": 0,
                "updated_count": 0,
                "skipped_count": 0,
                "filtered_count": 0,
                "failed_count": 0,
                "error": None,
            }
        )
        self._save_runs(runs)
        return run_id

    def finish_run(
        self,
        run_id: int,
        status: str,
        fetched: int,
        inserted: int,
        updated: int,
        skipped: int,
        filtered: int,
        failed: int,
        error: str | None = None,
    ) -> None:
        runs = self._load_runs()
        for run in runs["runs"]:
            if run["id"] == run_id:
                run.update(
                    {
                        "finished_at": _now(),
                        "status": status,
                        "fetched_count": fetched,
                        "inserted_count": inserted,
                        "updated_count": updated,
                        "skipped_count": skipped,
                        "filtered_count": filtered,
                        "failed_count": failed,
                        "error": error,
                    }
                )
                break
        self._save_runs(runs)

    def upsert_paper(self, paper: Paper) -> str:
        index = self._load_papers()
        papers = index["papers"]
        now = _now()
        current = papers.get(paper.arxiv_id)
        if current is None:
            papers[paper.arxiv_id] = {
                "paper": _paper_to_dict(paper),
                "first_seen_at": now,
                "last_seen_at": now,
                "classification": None,
                "summary": None,
                "quality": None,
                "publication": None,
                "files": None,
            }
            self._save_papers(index)
            return "inserted"

        existing_updated = current.get("paper", {}).get("updated")
        current["last_seen_at"] = now
        if paper.updated and (not existing_updated or paper.updated > existing_updated):
            current["paper"] = _paper_to_dict(paper)
            self._save_papers(index)
            return "updated"

        self._save_papers(index)
        return "skipped"

    def save_relations(self, paper: Paper) -> None:
        index = self._load_papers()
        record = index["papers"].get(paper.arxiv_id)
        if record is None:
            return
        record["paper"]["authors"] = list(paper.authors)
        record["paper"]["categories"] = list(paper.categories)
        self._save_papers(index)

    def save_classification(self, arxiv_id: str, classification: Classification) -> None:
        index = self._load_papers()
        record = index["papers"].get(arxiv_id)
        if record is None:
            return
        record["classification"] = asdict(classification)
        self._save_papers(index)

    def save_summary(self, arxiv_id: str, summary: PaperSummary) -> None:
        index = self._load_papers()
        record = index["papers"].get(arxiv_id)
        if record is None:
            return
        record["summary"] = {
            **summary.as_dict(),
            "generated_at": _now(),
        }
        self._save_papers(index)

    def save_quality_review(self, arxiv_id: str, review: QualityReview) -> None:
        index = self._load_papers()
        record = index["papers"].get(arxiv_id)
        if record is None:
            return
        record["quality"] = {
            **review.as_dict(),
            "generated_at": _now(),
        }
        self._save_papers(index)

    def save_publication(self, arxiv_id: str, publication: PublicationRecord) -> None:
        index = self._load_papers()
        record = index["papers"].get(arxiv_id)
        if record is None:
            return
        record["publication"] = publication.as_dict()
        paper = record.get("paper") or {}
        if isinstance(paper, dict):
            paper["doi"] = publication.doi or paper.get("doi")
            paper["journal_ref"] = publication.journal_name or paper.get("journal_ref")
            paper["venue_name"] = publication.journal_name
            paper["ccf_tier"] = publication.ccf_tier
            paper["ccf_area"] = publication.ccf_area
            paper["published_version_url"] = publication.published_version_url
        self._save_papers(index)

    def save_file_record(self, record: FileRecord) -> None:
        index = self._load_papers()
        paper_record = index["papers"].get(record.arxiv_id)
        if paper_record is None:
            return
        paper_record["files"] = {
            **asdict(record),
            "updated_at": _now(),
        }
        self._save_papers(index)

    def has_file_record(self, arxiv_id: str) -> bool:
        index = self._load_papers()
        record = index["papers"].get(arxiv_id) or {}
        files = record.get("files") or {}
        if not isinstance(files, dict):
            return False
        return bool(files.get("paper_dir") or files.get("metadata_path") or files.get("summary_path"))

    def has_quality_review(self, arxiv_id: str) -> bool:
        index = self._load_papers()
        record = index["papers"].get(arxiv_id) or {}
        quality = record.get("quality") or {}
        if not isinstance(quality, dict):
            return False
        return bool(quality.get("tier") and quality.get("score") is not None)

    def recent_papers(self, limit: int = 30) -> list[dict[str, object]]:
        index = self._load_papers()
        records = sorted(
            index["papers"].items(),
            key=lambda item: item[1].get("last_seen_at", ""),
            reverse=True,
        )
        rows: list[dict[str, object]] = []
        for arxiv_id, record in records[:limit]:
            paper = record.get("paper") or {}
            classification = record.get("classification") or {}
            summary = record.get("summary") or {}
            quality = record.get("quality") or {}
            publication = record.get("publication") or {}
            files = record.get("files") or {}
            rows.append(
                {
                    "arxiv_id": arxiv_id,
                    "source": paper.get("source"),
                    "source_id": paper.get("source_id"),
                    "title": paper.get("title"),
                    "updated": paper.get("updated"),
                    "pdf_url": paper.get("pdf_url"),
                    "topic_name": classification.get("primary_direction"),
                    "publication": publication,
                    "problem": summary.get("problem"),
                    "short_review": summary.get("short_review"),
                    "quality_score": quality.get("score"),
                    "quality_tier": quality.get("tier"),
                    "quality_recommendation": quality.get("recommendation"),
                    "quality_reasons": quality.get("reasons"),
                    "quality_concerns": quality.get("concerns"),
                    "summary_path": files.get("summary_path"),
                    "review_path": files.get("review_path"),
                }
            )
        return rows

    def load_papers_index(self) -> dict[str, dict[str, object]]:
        return self._load_papers()

    def save_papers_index(self, payload: dict[str, object]) -> None:
        self._save_papers(payload)

    def _load_papers(self) -> dict[str, dict[str, object]]:
        self.init_schema()
        return _read_json(self.papers_path)

    def _save_papers(self, payload: dict[str, object]) -> None:
        _write_json(self.papers_path, payload)

    def _load_runs(self) -> dict[str, list[dict[str, object]]]:
        self.init_schema()
        return _read_json(self.runs_path)

    def _save_runs(self, payload: dict[str, object]) -> None:
        _write_json(self.runs_path, payload)


def _paper_to_dict(paper: Paper) -> dict[str, object]:
    return asdict(paper)


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    tmp_path.replace(path)


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")
