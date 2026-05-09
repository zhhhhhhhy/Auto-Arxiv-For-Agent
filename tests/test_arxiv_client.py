import unittest
import urllib.error

from arxiv_agent.arxiv_client import (
    _http_retry_delay_seconds,
    _parse_retry_after,
    _should_retry_http_error,
    _transient_retry_delay_seconds,
)


def make_http_error(code: int, headers: dict[str, str] | None = None) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        url="https://export.arxiv.org/api/query",
        code=code,
        msg="error",
        hdrs=headers or {},
        fp=None,
    )


class ArxivClientBackoffTest(unittest.TestCase):
    def test_retries_rate_limit_and_server_errors_only(self):
        self.assertTrue(_should_retry_http_error(make_http_error(429)))
        self.assertTrue(_should_retry_http_error(make_http_error(503)))
        self.assertFalse(_should_retry_http_error(make_http_error(404)))

    def test_retry_after_header_controls_delay(self):
        error = make_http_error(429, {"Retry-After": "180"})

        self.assertEqual(
            _http_retry_delay_seconds(error, attempt=1, rate_limit_seconds=30.0),
            180.0,
        )

    def test_429_without_header_uses_long_backoff(self):
        error = make_http_error(429)

        self.assertEqual(
            _http_retry_delay_seconds(error, attempt=2, rate_limit_seconds=30.0),
            240.0,
        )

    def test_parse_retry_after_ignores_invalid_header(self):
        self.assertIsNone(_parse_retry_after("not a date"))

    def test_transient_retry_uses_slow_rate_limit(self):
        self.assertEqual(
            _transient_retry_delay_seconds(attempt=2, rate_limit_seconds=300.0),
            600.0,
        )


if __name__ == "__main__":
    unittest.main()
