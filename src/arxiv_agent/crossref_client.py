from __future__ import annotations

from dataclasses import dataclass
import json
import time
import urllib.error
import urllib.parse
import urllib.request


class CrossrefClientError(RuntimeError):
    """Raised when the Crossref API request fails."""


@dataclass
class CrossrefClient:
    rate_limit_seconds: float = 1.0
    user_agent: str = "autoResearchAgent/0.1"
    timeout_seconds: float = 30.0
    api_url: str = "https://api.crossref.org"
    mailto: str | None = None

    def __post_init__(self) -> None:
        self._last_request_at = 0.0

    def get_work(self, doi: str) -> dict[str, object] | None:
        normalized = doi.strip().removeprefix("https://doi.org/").removeprefix("doi:")
        if not normalized:
            return None
        path = "/works/" + urllib.parse.quote(normalized, safe="")
        params = {"mailto": self.mailto} if self.mailto else {}
        payload = self._get_json(path, params)
        message = payload.get("message")
        return message if isinstance(message, dict) else None

    def _get_json(self, path: str, params: dict[str, str]) -> dict[str, object]:
        url = f"{self.api_url}{path}"
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
        self._sleep_for_rate_limit()
        request = urllib.request.Request(url, headers={"User-Agent": self.user_agent})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return {}
            raise CrossrefClientError(f"Crossref request failed: HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise CrossrefClientError(f"Crossref request failed: {exc}") from exc
        self._last_request_at = time.monotonic()
        return json.loads(body.decode("utf-8"))

    def _sleep_for_rate_limit(self) -> None:
        elapsed = time.monotonic() - self._last_request_at
        remaining = self.rate_limit_seconds - elapsed
        if self._last_request_at > 0 and remaining > 0:
            time.sleep(remaining)
