from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request

from .ccf_config import CcfJournal
from .models import Paper, PublicationRecord

logger = logging.getLogger(__name__)


class OpenAlexClientError(RuntimeError):
    """Raised when the OpenAlex API request fails."""


@dataclass(frozen=True)
class OpenAlexWork:
    openalex_id: str
    doi: str | None
    title: str
    abstract: str
    authors: list[str]
    publication_date: str | None
    updated_date: str | None
    source_id: str | None
    source_name: str | None
    landing_page_url: str | None
    pdf_url: str | None
    is_retracted: bool = False
    raw: dict[str, object] = field(default_factory=dict)

    def internal_id(self) -> str:
        normalized_doi = normalize_doi(self.doi)
        if normalized_doi:
            return f"doi:{normalized_doi}"
        return f"openalex:{self.openalex_id.rsplit('/', 1)[-1]}"

    def to_paper(self, journal: CcfJournal) -> Paper:
        internal_id = self.internal_id()
        return Paper(
            arxiv_id=internal_id,
            raw_id=self.openalex_id,
            version=None,
            title=self.title,
            abstract=self.abstract,
            authors=self.authors,
            categories=["ccf_a_journal", journal.area],
            primary_category=journal.area,
            published=self.publication_date,
            updated=self.updated_date or self.publication_date,
            abstract_url=self.landing_page_url or self.openalex_id,
            pdf_url=self.pdf_url,
            doi=normalize_doi(self.doi),
            journal_ref=journal.full_name,
            comment="CCF A journal article collected from OpenAlex.",
            source="openalex",
            source_id=self.openalex_id,
            venue_name=journal.full_name,
            ccf_tier=journal.tier,
            ccf_area=journal.area,
            published_version_url=self.landing_page_url,
            open_access_pdf_url=self.pdf_url,
        )

    def to_publication_record(self, journal: CcfJournal, matched_at: str, match_type: str) -> PublicationRecord:
        return PublicationRecord(
            status="published",
            ccf_tier=journal.tier,
            ccf_area=journal.area,
            journal_name=journal.full_name,
            journal_abbr=journal.abbr,
            doi=normalize_doi(self.doi),
            publication_date=self.publication_date,
            openalex_id=self.openalex_id,
            published_version_url=self.landing_page_url,
            matched_at=matched_at,
            match_type=match_type,
        )


@dataclass
class OpenAlexClient:
    rate_limit_seconds: float = 1.0
    user_agent: str = "autoResearchAgent/0.1"
    timeout_seconds: float = 30.0
    api_url: str = "https://api.openalex.org"
    mailto: str | None = None

    def __post_init__(self) -> None:
        self._last_request_at = 0.0

    def list_works_for_source(
        self,
        source_id: str,
        from_publication_date: date,
        to_publication_date: date | None = None,
        max_results: int = 200,
        per_page: int = 50,
    ) -> list[OpenAlexWork]:
        filters = [
            f"primary_location.source.id:{source_id}",
            f"from_publication_date:{from_publication_date.isoformat()}",
            "type:article",
            "is_retracted:false",
        ]
        if to_publication_date is not None:
            filters.append(f"to_publication_date:{to_publication_date.isoformat()}")
        cursor = "*"
        works: list[OpenAlexWork] = []
        while len(works) < max_results:
            params = {
                "filter": ",".join(filters),
                "sort": "publication_date:desc",
                "per-page": str(min(per_page, max_results - len(works))),
                "cursor": cursor,
            }
            payload = self._get_json("/works", params)
            results = payload.get("results") or []
            works.extend(parse_work(item) for item in results if isinstance(item, dict))
            next_cursor = (payload.get("meta") or {}).get("next_cursor")
            if not results or not next_cursor:
                break
            cursor = str(next_cursor)
        return works[:max_results]

    def get_work_by_doi(self, doi: str) -> OpenAlexWork | None:
        normalized = normalize_doi(doi)
        if not normalized:
            return None
        payload = self._get_json(f"/works/doi:{normalized}", {})
        return parse_work(payload) if payload else None

    def search_works_by_title(self, title: str, max_results: int = 10) -> list[OpenAlexWork]:
        payload = self._get_json(
            "/works",
            {
                "search": title,
                "filter": "type:article,is_retracted:false",
                "per-page": str(max_results),
            },
        )
        return [parse_work(item) for item in payload.get("results", []) if isinstance(item, dict)]

    def download_pdf(self, pdf_url: str) -> bytes:
        return self._request_bytes(pdf_url)

    def _get_json(self, path: str, params: dict[str, str]) -> dict[str, object]:
        if self.mailto:
            params = {**params, "mailto": self.mailto}
        url = f"{self.api_url}{path}"
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
        body = self._request_bytes(url)
        return json.loads(body.decode("utf-8"))

    def _request_bytes(self, url: str) -> bytes:
        self._sleep_for_rate_limit()
        request = urllib.request.Request(url, headers={"User-Agent": self.user_agent})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                status = getattr(response, "status", 200)
                body = response.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return b"{}"
            raise OpenAlexClientError(f"OpenAlex request failed: HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise OpenAlexClientError(f"OpenAlex request failed: {exc}") from exc
        if status != 200:
            raise OpenAlexClientError(f"OpenAlex returned HTTP {status}")
        self._last_request_at = time.monotonic()
        return body

    def _sleep_for_rate_limit(self) -> None:
        elapsed = time.monotonic() - self._last_request_at
        remaining = self.rate_limit_seconds - elapsed
        if self._last_request_at > 0 and remaining > 0:
            time.sleep(remaining)


def parse_work(payload: dict[str, object]) -> OpenAlexWork:
    primary_location = _as_dict(payload.get("primary_location"))
    best_oa_location = _as_dict(payload.get("best_oa_location"))
    source = _as_dict(primary_location.get("source"))
    return OpenAlexWork(
        openalex_id=str(payload.get("id") or ""),
        doi=normalize_doi(payload.get("doi")),
        title=str(payload.get("display_name") or ""),
        abstract=_abstract_from_inverted_index(payload.get("abstract_inverted_index")),
        authors=_authors_from_payload(payload),
        publication_date=_optional_str(payload.get("publication_date")),
        updated_date=_optional_str(payload.get("updated_date")),
        source_id=_optional_str(source.get("id")),
        source_name=_optional_str(source.get("display_name")),
        landing_page_url=_optional_str(primary_location.get("landing_page_url")) or _optional_str(payload.get("doi")),
        pdf_url=_optional_str(best_oa_location.get("pdf_url")),
        is_retracted=bool(payload.get("is_retracted")),
        raw=payload,
    )


def normalize_doi(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    text = text.removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    text = text.removeprefix("doi:")
    return text.lower()


def _abstract_from_inverted_index(value: object) -> str:
    if not isinstance(value, dict):
        return ""
    words: list[tuple[int, str]] = []
    for word, positions in value.items():
        if not isinstance(word, str) or not isinstance(positions, list):
            continue
        for position in positions:
            if isinstance(position, int):
                words.append((position, word))
    return " ".join(word for _position, word in sorted(words))


def _authors_from_payload(payload: dict[str, object]) -> list[str]:
    authors: list[str] = []
    for authorship in payload.get("authorships") or []:
        if not isinstance(authorship, dict):
            continue
        author = _as_dict(authorship.get("author"))
        name = author.get("display_name")
        if isinstance(name, str) and name.strip():
            authors.append(name.strip())
    return authors


def _as_dict(value: object) -> dict[str, object]:
    return value if isinstance(value, dict) else {}


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None
