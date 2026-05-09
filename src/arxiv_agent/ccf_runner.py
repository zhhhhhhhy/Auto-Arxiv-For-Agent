from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from difflib import SequenceMatcher
import logging
import re
from pathlib import Path
from typing import Any

from .ccf_config import CcfJournal
from .classifier import classify_paper
from .file_store import FileStore
from .llm_review import QwenReviewEnhancer
from .models import AppConfig, Classification, FileRecord, Paper, PaperSummary
from .openalex_client import OpenAlexClient, OpenAlexWork, normalize_doi
from .quality import QualityReviewer, extract_pdf_text
from .storage import Storage
from .summarizer import MetadataSummarizer

logger = logging.getLogger(__name__)


@dataclass
class CcfRunStats:
    fetched: int = 0
    matched_existing: int = 0
    inserted: int = 0
    updated: int = 0
    skipped: int = 0
    filtered: int = 0
    failed: int = 0
    reviewed: int = 0
    stored_files: int = 0


class CcfJournalRunner:
    def __init__(
        self,
        config: AppConfig,
        journals: list[CcfJournal],
        client: OpenAlexClient | None = None,
    ) -> None:
        self.config = config
        self.journals = journals
        self.client = client or OpenAlexClient(user_agent=config.user_agent)
        self.storage = Storage(config.index_path)
        self.file_store = FileStore(config.paper_store_path)
        self.summarizer = MetadataSummarizer()
        self.quality_reviewer = QualityReviewer()
        self.llm_review_enhancer = (
            QwenReviewEnhancer.from_env(max_input_chars=config.llm_review_max_chars)
            if config.llm_review_enabled
            else None
        )
        self.journals_by_source = {journal.openalex_source_id: journal for journal in journals}

    def run_journal_collection(
        self,
        days: int = 90,
        max_results_per_journal: int = 100,
    ) -> CcfRunStats:
        if days <= 0:
            raise ValueError("--days must be greater than 0")
        stats = CcfRunStats()
        self.storage.init_schema()
        from_date = datetime.now(UTC).date() - timedelta(days=days)
        for journal in self.journals:
            logger.info("Fetching CCF A journal %s", journal.abbr)
            works = self.client.list_works_for_source(
                journal.openalex_source_id,
                from_publication_date=from_date,
                max_results=max_results_per_journal,
            )
            for work in works:
                stats.fetched += 1
                try:
                    self._process_work(work, journal, stats, match_type="direct_ccf_source")
                except Exception:
                    stats.failed += 1
                    logger.exception("Failed to process OpenAlex work %s", work.openalex_id)
        self._refresh_direction_summaries()
        return stats

    def run_match_existing(
        self,
        lookback_years: int = 2,
        batch_size: int = 250,
    ) -> CcfRunStats:
        if lookback_years <= 0:
            raise ValueError("--lookback-years must be greater than 0")
        if batch_size <= 0:
            raise ValueError("--batch-size must be greater than 0")
        stats = CcfRunStats()
        self.storage.init_schema()
        index = self.storage.load_papers_index()
        cutoff_year = datetime.now(UTC).year - lookback_years
        candidates = _candidate_records(index, cutoff_year)[:batch_size]
        for arxiv_id, record in candidates:
            try:
                work, journal, match_type = self._find_published_work(record)
                if work is None or journal is None or match_type is None:
                    stats.skipped += 1
                    continue
                self._update_existing_record(arxiv_id, record, work, journal, match_type)
                stats.matched_existing += 1
                stats.reviewed += 1
            except Exception:
                stats.failed += 1
                logger.exception("Failed to match existing paper %s", arxiv_id)
        self._refresh_direction_summaries()
        return stats

    def _process_work(
        self,
        work: OpenAlexWork,
        journal: CcfJournal,
        stats: CcfRunStats,
        match_type: str,
    ) -> None:
        index = self.storage.load_papers_index()
        existing_id = find_matching_record(index, work)
        if existing_id:
            record = index["papers"][existing_id]
            self._update_existing_record(existing_id, record, work, journal, match_type)
            stats.matched_existing += 1
            stats.reviewed += 1
            return

        paper = work.to_paper(journal)
        classification = classify_paper(paper, self.config.topics)
        if not classification.is_agent:
            stats.filtered += 1
            return

        outcome = self.storage.upsert_paper(paper)
        if outcome == "inserted":
            stats.inserted += 1
        elif outcome == "updated":
            stats.updated += 1
        else:
            stats.skipped += 1
        self.storage.save_relations(paper)
        self.storage.save_classification(paper.arxiv_id, classification)
        self.storage.save_publication(paper.arxiv_id, work.to_publication_record(journal, _now(), match_type))

        summary = self.summarizer.summarize(paper, classification)
        self.storage.save_summary(paper.arxiv_id, summary)

        pdf_bytes = self._download_open_access_pdf(paper)
        record = self.file_store.write_paper(paper, classification, summary, pdf_bytes=pdf_bytes)
        full_text = extract_pdf_text(record.pdf_path)
        review = self.quality_reviewer.review(
            paper,
            classification,
            summary,
            full_text=full_text,
        )
        if self.llm_review_enhancer is not None:
            review = self.llm_review_enhancer.enhance(
                paper,
                classification,
                summary,
                review,
                full_text=full_text,
            )
        record = self.file_store.write_quality_review(record, paper, classification, review)
        self.storage.save_quality_review(paper.arxiv_id, review)
        self.storage.save_file_record(record)
        stats.reviewed += 1
        stats.stored_files += 1

    def _find_published_work(self, record: dict[str, Any]) -> tuple[OpenAlexWork | None, CcfJournal | None, str | None]:
        paper = record.get("paper") or {}
        doi = paper.get("doi") if isinstance(paper, dict) else None
        if doi:
            work = self.client.get_work_by_doi(str(doi))
            journal = self._journal_for_work(work) if work else None
            if work and journal:
                return work, journal, "doi"

        title = str(paper.get("title") or "") if isinstance(paper, dict) else ""
        if not title:
            return None, None, None
        for work in self.client.search_works_by_title(title, max_results=10):
            journal = self._journal_for_work(work)
            if journal and _record_matches_work(record, work):
                return work, journal, "title_author_year"
        return None, None, None

    def _journal_for_work(self, work: OpenAlexWork | None) -> CcfJournal | None:
        if work is None or work.source_id is None:
            return None
        return self.journals_by_source.get(work.source_id)

    def _update_existing_record(
        self,
        arxiv_id: str,
        record: dict[str, Any],
        work: OpenAlexWork,
        journal: CcfJournal,
        match_type: str,
    ) -> None:
        publication = work.to_publication_record(journal, _now(), match_type)
        self.storage.save_publication(arxiv_id, publication)

        refreshed_index = self.storage.load_papers_index()
        refreshed = refreshed_index["papers"].get(arxiv_id) or record
        paper = paper_from_record(arxiv_id, refreshed)
        classification = classification_from_record(refreshed)
        summary = summary_from_record(refreshed)
        full_text = _existing_pdf_text(refreshed)
        review = self.quality_reviewer.review(paper, classification, summary, full_text=full_text)
        if self.llm_review_enhancer is not None:
            review = self.llm_review_enhancer.enhance(
                paper,
                classification,
                summary,
                review,
                full_text=full_text,
            )
        self.storage.save_quality_review(arxiv_id, review)

        files = refreshed.get("files") or {}
        if isinstance(files, dict) and files.get("paper_dir"):
            file_record = file_record_from_record(arxiv_id, files)
            file_record = self.file_store.write_quality_review(file_record, paper, classification, review)
            self.storage.save_file_record(file_record)

    def _download_open_access_pdf(self, paper: Paper) -> bytes | None:
        if not self.config.download_pdfs or not paper.pdf_url:
            return None
        logger.info("Downloading open-access PDF for %s", paper.arxiv_id)
        return self.client.download_pdf(paper.pdf_url)

    def _refresh_direction_summaries(self) -> None:
        directions = [topic.storage_dir for topic in self.config.topics]
        self.file_store.write_direction_summaries(directions)


def find_matching_record(index: dict[str, Any], work: OpenAlexWork) -> str | None:
    papers = index.get("papers") or {}
    doi = normalize_doi(work.doi)
    if doi:
        for arxiv_id, record in papers.items():
            paper = (record or {}).get("paper") or {}
            if normalize_doi(paper.get("doi")) == doi:
                return str(arxiv_id)
    for arxiv_id, record in papers.items():
        if _record_matches_work(record, work):
            return str(arxiv_id)
    return None


def paper_from_record(arxiv_id: str, record: dict[str, Any]) -> Paper:
    payload = record.get("paper") or {}
    publication = record.get("publication") or {}
    if not isinstance(payload, dict):
        payload = {}
    if not isinstance(publication, dict):
        publication = {}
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
        doi=_optional_str(publication.get("doi") or payload.get("doi")),
        journal_ref=_optional_str(publication.get("journal_name") or payload.get("journal_ref")),
        comment=_optional_str(payload.get("comment")),
        source=str(payload.get("source") or "arxiv"),
        source_id=_optional_str(payload.get("source_id")),
        venue_name=_optional_str(publication.get("journal_name") or payload.get("venue_name")),
        ccf_tier=_optional_str(publication.get("ccf_tier") or payload.get("ccf_tier")),
        ccf_area=_optional_str(publication.get("ccf_area") or payload.get("ccf_area")),
        published_version_url=_optional_str(publication.get("published_version_url") or payload.get("published_version_url")),
        open_access_pdf_url=_optional_str(payload.get("open_access_pdf_url")),
    )


def classification_from_record(record: dict[str, Any]) -> Classification:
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


def summary_from_record(record: dict[str, Any]) -> PaperSummary:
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


def file_record_from_record(arxiv_id: str, files: dict[str, Any]) -> FileRecord:
    return FileRecord(
        arxiv_id=arxiv_id,
        paper_dir=str(files.get("paper_dir") or ""),
        metadata_path=str(files.get("metadata_path") or ""),
        summary_path=str(files.get("summary_path") or ""),
        links_path=str(files.get("links_path") or ""),
        pdf_path=_optional_str(files.get("pdf_path")),
        review_path=_optional_str(files.get("review_path")),
        status=str(files.get("status") or "ok"),
        error=_optional_str(files.get("error")),
    )


def _candidate_records(index: dict[str, Any], cutoff_year: int) -> list[tuple[str, dict[str, Any]]]:
    candidates: list[tuple[str, dict[str, Any]]] = []
    for arxiv_id, record in (index.get("papers") or {}).items():
        if not isinstance(record, dict):
            continue
        publication = record.get("publication") or {}
        if isinstance(publication, dict) and publication.get("ccf_tier") == "A":
            continue
        paper = record.get("paper") or {}
        if not isinstance(paper, dict):
            continue
        year = _year_from_date(paper.get("updated")) or _year_from_date(paper.get("published")) or 0
        if year >= cutoff_year:
            candidates.append((str(arxiv_id), record))
    return candidates


def _record_matches_work(record: dict[str, Any], work: OpenAlexWork) -> bool:
    paper = record.get("paper") or {}
    if not isinstance(paper, dict):
        return False
    title = str(paper.get("title") or "")
    if _title_similarity(title, work.title) < 0.92:
        return False
    if abs((_year_from_date(paper.get("published")) or 0) - (_year_from_date(work.publication_date) or 0)) > 2:
        return False
    return _first_author(paper.get("authors")) == _first_author(work.authors)


def _title_similarity(left: str, right: str) -> float:
    return SequenceMatcher(None, _normalize_text(left), _normalize_text(right)).ratio()


def _first_author(value: object) -> str:
    if isinstance(value, list) and value:
        return _normalize_text(str(value[0]))
    return ""


def _year_from_date(value: object) -> int | None:
    if not value:
        return None
    match = re.match(r"^(\d{4})", str(value))
    return int(match.group(1)) if match else None


def _existing_pdf_text(record: dict[str, Any]) -> str:
    files = record.get("files") or {}
    if isinstance(files, dict):
        return extract_pdf_text(files.get("pdf_path"))
    return ""


def _normalize_text(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")
