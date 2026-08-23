from __future__ import annotations

import json
import time
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone
from dataclasses import dataclass
from http.cookiejar import CookieJar
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener

import requests

from .errors import ArchidektAuthError, ArchidektNetworkError, ArchidektRateLimitError, ArchidektSchemaError


@dataclass(frozen=True)
class HttpPolicy:
    timeout: float = 20.0
    retries: int = 2
    retry_delay: float = 0.2
    request_interval: float = 0.75


class HttpTransport:
    def __init__(self, cookies: CookieJar, base_url: str = "https://archidekt.com", policy: HttpPolicy | None = None, opener=None):
        self.cookies = cookies
        self.base_url = base_url.rstrip("/") + "/"
        self.policy = policy or HttpPolicy()
        self.opener = opener
        self.session = requests.Session()
        self.session.cookies.update({cookie.name: cookie.value for cookie in cookies})
        self._last_request_at: float | None = None

    def _pace_request(self) -> None:
        if self._last_request_at is not None:
            remaining = self.policy.request_interval - (time.monotonic() - self._last_request_at)
            if remaining > 0:
                time.sleep(remaining)
        self._last_request_at = time.monotonic()

    @staticmethod
    def _retry_after_seconds(error) -> float | None:
        value = error.headers.get("Retry-After") if error.headers else None
        if not value:
            return None
        try:
            return max(0.0, float(value))
        except ValueError:
            try:
                retry_at = parsedate_to_datetime(value)
                if retry_at.tzinfo is None:
                    retry_at = retry_at.replace(tzinfo=timezone.utc)
                return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                return None

    def request_json(self, path: str, *, params: dict[str, str | int] | None = None) -> object:
        url = urljoin(self.base_url, path.lstrip("/"))
        if params:
            url += "?" + urlencode(params)
        safe_path = urlsplit(url).path
        for attempt in range(self.policy.retries + 1):
            request = Request(url, method="GET", headers={"Accept": "application/json", "User-Agent": "archidekt-missing-cards/0.1"})
            try:
                self._pace_request()
                if self.opener is not None:
                    response = self.opener.open(request, timeout=self.policy.timeout)
                    return json.loads(response.read().decode("utf-8"))
                response = self.session.get(url, timeout=self.policy.timeout, headers={"Accept": "application/json", "User-Agent": "archidekt-missing-cards/0.1"})
                if response.status_code in (401, 403):
                    raise ArchidektAuthError(f"Archidekt authentication failed for {safe_path}; export a fresh signed-in cookie.")
                if response.status_code == 429:
                    if attempt < self.policy.retries:
                        delay = self._retry_after_seconds(response)
                        time.sleep(delay if delay is not None else self.policy.retry_delay * (attempt + 1))
                        continue
                    raise ArchidektRateLimitError(f"Archidekt rate limit reached for {safe_path}; retry later.")
                if 500 <= response.status_code < 600 and attempt < self.policy.retries:
                    time.sleep(self.policy.retry_delay * (attempt + 1))
                    continue
                if response.status_code >= 400:
                    raise ArchidektNetworkError(f"Archidekt server error {response.status_code} for {safe_path}; retry later.")
                try:
                    return response.json()
                except (UnicodeError, ValueError) as exc:
                    raise ArchidektSchemaError(f"Archidekt returned invalid JSON for {safe_path}") from exc
            except HTTPError as exc:
                if exc.code in (401, 403):
                    raise ArchidektAuthError(f"Archidekt authentication failed for {safe_path}; export a fresh signed-in cookie.") from exc
                raise ArchidektNetworkError(f"Archidekt server error {exc.code} for {safe_path}; retry later.") from exc
            except (requests.Timeout, requests.ConnectionError, URLError, TimeoutError, OSError) as exc:
                if attempt < self.policy.retries:
                    time.sleep(self.policy.retry_delay * (attempt + 1))
                    continue
                raise ArchidektNetworkError(f"Archidekt network request failed for {safe_path}; check connectivity.") from exc
