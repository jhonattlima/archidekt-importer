from http.cookiejar import CookieJar
from http.cookiejar import Cookie
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener

import pytest

from archidekt_missing_cards.client import ArchidektClient
from archidekt_missing_cards.errors import ArchidektAuthError, ArchidektSchemaError
from archidekt_missing_cards.http_client import HttpPolicy, HttpTransport


class FakeTransport:
    def __init__(self, pages):
        self.pages = list(pages)
        self.calls = []

    def request_json(self, path, *, params=None):
        self.calls.append((path, params))
        return self.pages.pop(0)


def test_list_decks_follows_cursor_and_deduplicates() -> None:
    transport = FakeTransport([
        {"results": [{"id": 1, "name": "One"}], "nextCursor": "two", "hasMore": True},
        {"results": [{"id": 2, "name": "Two"}], "hasMore": False},
    ])
    decks, requests, warnings = ArchidektClient(CookieJar(), transport=transport).list_decks()
    assert [deck.deck_id for deck in decks] == ["1", "2"]
    assert requests == 2
    assert warnings == []
    assert transport.calls[1][1] == {"cursor": "two"}


def test_list_decks_rejects_repeated_cursor() -> None:
    transport = FakeTransport([
        {"results": [], "nextCursor": "same", "hasMore": True},
        {"results": [], "nextCursor": "same", "hasMore": True},
    ])
    with pytest.raises(ArchidektSchemaError, match="repeated"):
        ArchidektClient(CookieJar(), transport=transport).list_decks()


def test_transport_configures_cookie_processor() -> None:
    jar = CookieJar()
    jar.set_cookie(Cookie(0, "session", "SECRET_SENTINEL", None, False, "archidekt.com", False, False, "/", True, False, None, None, None, None, {}, False))
    transport = HttpTransport(jar, opener=build_opener(HTTPCookieProcessor(jar)))
    handlers = getattr(transport.opener, "handlers", [])
    processor = next(handler for handler in handlers if isinstance(handler, HTTPCookieProcessor))
    request = Request("https://archidekt.com/private")
    processor.http_request(request)
    assert request.get_header("Cookie") == "session=SECRET_SENTINEL"


def test_auth_error_is_safe() -> None:
    class Unauthorized:
        def open(self, request, timeout):
            raise HTTPError(request.full_url, 401, "unauthorized", {}, None)

    with pytest.raises(ArchidektAuthError, match="fresh signed-in cookie") as error:
        HttpTransport(CookieJar(), opener=Unauthorized(), policy=HttpPolicy(retries=0)).request_json("/private")
    assert "SECRET" not in str(error.value)


def test_transport_paces_requests(monkeypatch) -> None:
    class Successful:
        def __init__(self):
            self.calls = 0

        def open(self, request, timeout):
            self.calls += 1
            class Response:
                def read(self):
                    return b"{}"
            return Response()

    clock = iter([10.0, 10.1, 10.1])
    sleeps = []
    monkeypatch.setattr("archidekt_missing_cards.http_client.time.monotonic", lambda: next(clock))
    monkeypatch.setattr("archidekt_missing_cards.http_client.time.sleep", sleeps.append)
    transport = HttpTransport(CookieJar(), opener=Successful(), policy=HttpPolicy(request_interval=0.75))
    transport.request_json("/one")
    transport.request_json("/two")
    assert sleeps == pytest.approx([0.65])
