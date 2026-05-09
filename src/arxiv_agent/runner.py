from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .arxiv_client import ArxivClient
from .classifier import classify_paper
from .exporter import export_rows_to_markdown
from .file_store import FileStore
from .llm_review import QwenReviewEnhancer
from .models import AppConfig, Paper, RunStats, TopicConfig
from .parser import parse_feed
from .quality import QualityReviewer, extract_pdf_text
from .storage import Storage
from .summarizer import MetadataSummarizer

logger = logging.getLogger(__name__)


class AgentRunner:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.client = ArxivClient(
            rate_limit_seconds=config.rate_limit_seconds,
            jitter_seconds=config.jitter_seconds,
            user_agent=config.user_agent,
        )
        self.summarizer = MetadataSummarizer()
        self.quality_reviewer = QualityReviewer()
        self.file_store = FileStore(config.paper_store_path)
        self.llm_review_enhancer = (
            QwenReviewEnhancer.from_env(max_input_chars=config.llm_review_max_chars)
            if config.llm_review_enabled
            else None
        )

    def run(
        self,
        topic_names: list[str] | None = None,
        max_results: int | None = None,
        days: int | None = None,
    ) -> RunStats:
        topics = _select_topics(self.config.topics, topic_names)
        cutoff = _cutoff_for_days(days)
        stats = RunStats()
        storage = Storage(self.config.index_path)
        storage.init_schema()
        run_id = storage.begin_run(topic.name for topic in topics)
        status = "success"
        error = None
        try:
            for topic in topics:
                logger.info("Fetching topic %s", topic.name)
                self._run_topic(topic, storage, stats, max_results=max_results, cutoff=cutoff)
            self._write_direction_summaries()
            self._export_recent(storage)
        except Exception as exc:
            status = "failed"
            error = str(exc)
            logger.exception("Run failed")
            raise
        finally:
            storage.finish_run(
                run_id=run_id,
                status=status,
                fetched=stats.fetched,
                inserted=stats.inserted,
                updated=stats.updated,
                skipped=stats.skipped,
                filtered=stats.filtered,
                failed=stats.failed,
                error=error,
            )
            storage.close()
        return stats

    def _run_topic(
        self,
        topic: TopicConfig,
        storage: Storage,
        stats: RunStats,
        max_results: int | None,
        cutoff: datetime | None,
    ) -> None:
        requested = min(topic.max_results, max_results) if max_results else topic.max_results
        start = 0
        while start < requested:
            page_size = min(self.config.page_size, requested - start)
            xml_text = self.client.search_topic(topic, start=start, max_results=page_size)
            feed = parse_feed(xml_text)
            if not feed.papers:
                break
            recent_in_page = 0
            for paper in feed.papers:
                stats.fetched += 1
                if cutoff is not None and not _is_recent(paper, cutoff):
                    stats.filtered += 1
                    continue
                recent_in_page += 1
                self._process_paper(paper, storage, stats)
            start += len(feed.papers)
            if len(feed.papers) < page_size:
                break
            if cutoff is not None and recent_in_page == 0 and _topic_sorted_newest_first(topic):
                logger.info("Stopping topic %s because this page is older than cutoff", topic.name)
                break

    def _process_paper(self, paper: Paper, storage: Storage, stats: RunStats) -> None:
        try:
            classification = classify_paper(paper, self.config.topics)
            if not classification.is_agent:
                stats.filtered += 1
                return

            outcome = storage.upsert_paper(paper)
            if outcome == "inserted":
                stats.inserted += 1
            elif outcome == "updated":
                stats.updated += 1
            else:
                stats.skipped += 1

            if outcome != "inserted" and storage.has_file_record(paper.arxiv_id):
                logger.info("Skipping existing local paper files for %s", paper.arxiv_id)
                return

            storage.save_relations(paper)
            storage.save_classification(paper.arxiv_id, classification)

            summary = self.summarizer.summarize(paper, classification)
            storage.save_summary(paper.arxiv_id, summary)
            stats.summarized += 1

            existing_pdf_path = self.file_store.find_existing_pdf(paper, classification)
            pdf_bytes = None
            if existing_pdf_path is not None:
                logger.info("Reusing existing PDF for %s from %s", paper.arxiv_id, existing_pdf_path)
            else:
                pdf_bytes = self._download_pdf(paper)
            record = self.file_store.write_paper(
                paper,
                classification,
                summary,
                pdf_bytes=pdf_bytes,
                existing_pdf_path=existing_pdf_path,
            )
            full_text = extract_pdf_text(record.pdf_path)
            quality_review = self.quality_reviewer.review(
                paper,
                classification,
                summary,
                full_text=full_text,
            )
            if self.llm_review_enhancer is not None:
                quality_review = self.llm_review_enhancer.enhance(
                    paper,
                    classification,
                    summary,
                    quality_review,
                    full_text=full_text,
                )
            record = self.file_store.write_quality_review(
                record,
                paper,
                classification,
                quality_review,
            )
            storage.save_quality_review(paper.arxiv_id, quality_review)
            storage.save_file_record(record)
            stats.stored_files += 1
        except Exception:
            stats.failed += 1
            logger.exception("Failed to process paper %s", paper.arxiv_id)

    def _download_pdf(self, paper: Paper) -> bytes | None:
        if not self.config.download_pdfs or not paper.pdf_url:
            return None
        logger.info("Downloading PDF for %s", paper.arxiv_id)
        return self.client.download_pdf(paper.pdf_url)

    def _export_recent(self, storage: Storage) -> None:
        timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
        output_path = Path(self.config.export_path) / f"recent_agent_papers_{timestamp}.md"
        export_rows_to_markdown(storage.recent_papers(limit=50), output_path)
        logger.info("Exported recent paper report to %s", output_path)

    def _write_direction_summaries(self) -> None:
        directions = [topic.storage_dir for topic in self.config.topics]
        written = self.file_store.write_direction_summaries(directions)
        for path in written:
            logger.info("Wrote direction summary to %s", path)


def _select_topics(topics: list[TopicConfig], names: list[str] | None) -> list[TopicConfig]:
    if not names:
        return topics
    wanted = set(names)
    selected = [topic for topic in topics if topic.name in wanted]
    missing = sorted(wanted - {topic.name for topic in selected})
    if missing:
        raise ValueError(f"Unknown topic(s): {', '.join(missing)}")
    return selected


def _cutoff_for_days(days: int | None) -> datetime | None:
    if days is None:
        return None
    if days <= 0:
        raise ValueError("--days must be greater than 0")
    return datetime.now(UTC) - timedelta(days=days)


def _is_recent(paper: Paper, cutoff: datetime) -> bool:
    timestamps = [_parse_arxiv_datetime(paper.updated), _parse_arxiv_datetime(paper.published)]
    return any(value is not None and value >= cutoff for value in timestamps)


def _parse_arxiv_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def _topic_sorted_newest_first(topic: TopicConfig) -> bool:
    return topic.sort_by == "lastUpdatedDate" and topic.sort_order == "descending"
