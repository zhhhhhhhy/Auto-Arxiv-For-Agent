from __future__ import annotations

from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
import logging
import random
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

from .models import TopicConfig
from .query import build_search_query


class ArxivClientError(RuntimeError):
    """Raised when the arXiv API request fails."""


logger = logging.getLogger(__name__)


@dataclass
class ArxivClient:
    rate_limit_seconds: float = 3.0
    jitter_seconds: float = 0.0
    user_agent: str = "autoResearchAgent/0.1"
    timeout_seconds: float = 30.0
    max_retries: int = 3
    api_url: str = "https://export.arxiv.org/api/query"

    def __post_init__(self) -> None:
        self._last_request_at = 0.0

    def search_topic(self, topic: TopicConfig, start: int, max_results: int) -> str:
        query = build_search_query(topic)
        return self.search(
            search_query=query,
            start=start,
            max_results=max_results,
            sort_by=topic.sort_by,
            sort_order=topic.sort_order,
        )

    def search(
        self,
        search_query: str,
        start: int = 0,
        max_results: int = 50,
        sort_by: str = "lastUpdatedDate",
        sort_order: str = "descending",
    ) -> str:
        params = {
            "search_query": search_query,
            "start": str(start),
            "max_results": str(max_results),
            "sortBy": sort_by,
            "sortOrder": sort_order,
        }
        url = f"{self.api_url}?{urllib.parse.urlencode(params)}"
        return self._request(url)

    def _request(self, url: str) -> str:
        return self._request_bytes(url).decode("utf-8")

    def download_pdf(self, pdf_url: str) -> bytes:
        return self._request_bytes(pdf_url)

    def _request_bytes(self, url: str) -> bytes:
        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            self._sleep_for_rate_limit()
            request = urllib.request.Request(url, headers={"User-Agent": self.user_agent})
            try:
                with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                    status = getattr(response, "status", 200)
                    body = response.read()
                if status != 200:
                    raise ArxivClientError(f"arXiv API returned HTTP {status}")
                self._last_request_at = time.monotonic()
                return body
            except urllib.error.HTTPError as exc:
                last_error = exc
                if attempt >= self.max_retries or not _should_retry_http_error(exc):
                    break
                delay_seconds = _http_retry_delay_seconds(
                    exc,
                    attempt=attempt,
                    rate_limit_seconds=self.rate_limit_seconds,
                )
                logger.warning(
                    "arXiv returned HTTP %s; backing off %.0f seconds before retry %s/%s",
                    exc.code,
                    delay_seconds,
                    attempt + 1,
                    self.max_retries,
                )
                time.sleep(delay_seconds)
            except (urllib.error.URLError, TimeoutError, ArxivClientError) as exc:
                last_error = exc
                if attempt >= self.max_retries:
                    break
                delay_seconds = _transient_retry_delay_seconds(
                    attempt=attempt,
                    rate_limit_seconds=self.rate_limit_seconds,
                )
                logger.warning(
                    "arXiv request failed: %s; backing off %.0f seconds before retry %s/%s",
                    exc,
                    delay_seconds,
                    attempt + 1,
                    self.max_retries,
                )
                time.sleep(delay_seconds)
        raise ArxivClientError(f"arXiv API request failed: {last_error}") from last_error

    def _sleep_for_rate_limit(self) -> None:
        elapsed = time.monotonic() - self._last_request_at
        remaining = self.rate_limit_seconds - elapsed
        if self._last_request_at > 0 and remaining > 0:
            time.sleep(remaining)
        if self.jitter_seconds > 0:
            time.sleep(random.uniform(0, self.jitter_seconds))


def _should_retry_http_error(exc: urllib.error.HTTPError) -> bool:
    return exc.code == 429 or 500 <= exc.code <= 599


def _http_retry_delay_seconds(
    exc: urllib.error.HTTPError,
    attempt: int,
    rate_limit_seconds: float,
) -> float:
    retry_after = _parse_retry_after(exc.headers.get("Retry-After") if exc.headers else None)
    if retry_after is not None:
        return max(retry_after, rate_limit_seconds)
    if exc.code == 429:
        return min(max(120.0 * attempt, rate_limit_seconds * attempt), 900.0)
    return min(max(rate_limit_seconds * attempt, 10.0), 120.0)


def _parse_retry_after(value: str | None) -> float | None:
    if not value:
        return None
    stripped = value.strip()
    if stripped.isdigit():
        return float(stripped)
    try:
        retry_at = parsedate_to_datetime(stripped)
    except (TypeError, ValueError):
        return None
    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=UTC)
    return max((retry_at - datetime.now(UTC)).total_seconds(), 0.0)


def _transient_retry_delay_seconds(attempt: int, rate_limit_seconds: float) -> float:
    return min(max(rate_limit_seconds * attempt, 30.0), 900.0)
