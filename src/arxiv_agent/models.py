from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TopicConfig:
    name: str
    storage_dir: str
    categories: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    exclude_keywords: list[str] = field(default_factory=list)
    sort_by: str = "lastUpdatedDate"
    sort_order: str = "descending"
    max_results: int = 200
    priority: int = 0


@dataclass(frozen=True)
class AppConfig:
    topics: list[TopicConfig]
    rate_limit_seconds: float = 3.0
    jitter_seconds: float = 0.0
    page_size: int = 50
    index_path: str = "data/index"
    paper_store_path: str = "data"
    export_path: str = "data/exports"
    user_agent: str = "autoResearchAgent/0.1"
    download_pdfs: bool = True
    llm_review_enabled: bool = False
    llm_review_max_chars: int = 30_000


@dataclass(frozen=True)
class Paper:
    arxiv_id: str
    raw_id: str
    version: str | None
    title: str
    abstract: str
    authors: list[str]
    categories: list[str]
    primary_category: str | None
    published: str | None
    updated: str | None
    abstract_url: str | None
    pdf_url: str | None
    doi: str | None = None
    journal_ref: str | None = None
    comment: str | None = None
    source: str = "arxiv"
    source_id: str | None = None
    venue_name: str | None = None
    ccf_tier: str | None = None
    ccf_area: str | None = None
    published_version_url: str | None = None
    open_access_pdf_url: str | None = None


@dataclass(frozen=True)
class FeedResult:
    papers: list[Paper]
    total_results: int | None = None


@dataclass(frozen=True)
class Classification:
    is_agent: bool
    primary_direction: str | None
    storage_dir: str | None
    matched_directions: list[str] = field(default_factory=list)
    matched_keywords: list[str] = field(default_factory=list)
    excluded_keywords: list[str] = field(default_factory=list)
    score: float = 0.0
    needs_review: bool = False


@dataclass(frozen=True)
class PaperSummary:
    problem: str
    difficulty: str
    approach: str
    method: str
    short_review: str
    source: str = "metadata"

    def as_dict(self) -> dict[str, Any]:
        return {
            "problem": self.problem,
            "difficulty": self.difficulty,
            "approach": self.approach,
            "method": self.method,
            "short_review": self.short_review,
            "source": self.source,
        }


@dataclass(frozen=True)
class QualityReview:
    score: float
    tier: str
    recommendation: str
    reasons: list[str] = field(default_factory=list)
    concerns: list[str] = field(default_factory=list)
    evidence_source: str = "metadata"
    dimension_scores: dict[str, float] = field(default_factory=dict)
    llm_review: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "score": self.score,
            "tier": self.tier,
            "recommendation": self.recommendation,
            "reasons": list(self.reasons),
            "concerns": list(self.concerns),
            "evidence_source": self.evidence_source,
            "dimension_scores": dict(self.dimension_scores),
            "llm_review": dict(self.llm_review),
        }


@dataclass(frozen=True)
class PublicationRecord:
    status: str
    ccf_tier: str
    ccf_area: str
    journal_name: str
    journal_abbr: str
    doi: str | None
    publication_date: str | None
    openalex_id: str | None
    published_version_url: str | None
    matched_at: str
    match_type: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "ccf_tier": self.ccf_tier,
            "ccf_area": self.ccf_area,
            "journal_name": self.journal_name,
            "journal_abbr": self.journal_abbr,
            "doi": self.doi,
            "publication_date": self.publication_date,
            "openalex_id": self.openalex_id,
            "published_version_url": self.published_version_url,
            "matched_at": self.matched_at,
            "match_type": self.match_type,
        }


@dataclass(frozen=True)
class FileRecord:
    arxiv_id: str
    paper_dir: str
    metadata_path: str
    summary_path: str
    links_path: str
    pdf_path: str | None
    review_path: str | None = None
    status: str = "ok"
    error: str | None = None


@dataclass
class RunStats:
    fetched: int = 0
    inserted: int = 0
    updated: int = 0
    skipped: int = 0
    filtered: int = 0
    failed: int = 0
    summarized: int = 0
    stored_files: int = 0
