import json

import pytest

from archidekt_missing_cards.errors import LigaPriceBlockedError
from archidekt_missing_cards.pricing import LigaMagicPriceClient, PricePolicy


class Response:
    def __init__(self, status_code=200, text="", headers=None):
        self.status_code = status_code
        self.text = text
        self.headers = headers or {}


class Session:
    def __init__(self, response):
        self.response = response
        self.headers = {}
        self.urls = []

    def get(self, url, timeout):
        self.urls.append((url, timeout))
        return self.response


def page(*prices):
    editions = [{"code": code, "num": number, "price": {"0": {"p": minimum, "m": average, "g": maximum}}} for code, number, minimum, average, maximum in prices]
    return f"<script>var cards_editions = {json.dumps(editions)};</script>"


def test_fetch_card_returns_lowest_normal_price_without_parallel_requests():
    session = Session(Response(text=page(("exp", "1", "10.00", "12.00", "15.00"), ("cheap", "2", "3.50", "4.00", "5.00"))))
    sleeps = []
    client = LigaMagicPriceClient(session=session, policy=PricePolicy(min_delay=2, max_delay=2), sleeper=sleeps.append, randomizer=lambda *_: 2)

    price = client.fetch_card("Spellskite")

    assert price.minimum == 3.5
    assert price.edition == "cheap"
    assert session.urls[0][1] == 30
    assert sleeps == [2]
    assert "Spellskite" in session.urls[0][0]


def test_update_reuses_cache_and_stops_on_block():
    session = Session(Response(status_code=429, headers={"Retry-After": "60"}))
    client = LigaMagicPriceClient(session=session, policy=PricePolicy(min_delay=0, max_delay=0), sleeper=lambda _: None)
    cached = client.update(["Cached", "Blocked"], {"Cached": object()})

    assert cached.skipped == ("Cached",)
    assert cached.stopped_reason is not None
    assert "429" in cached.stopped_reason
    assert len(session.urls) == 1


def test_fetch_card_raises_on_forbidden_response():
    client = LigaMagicPriceClient(session=Session(Response(status_code=403)), policy=PricePolicy(min_delay=0, max_delay=0), sleeper=lambda _: None)
    with pytest.raises(LigaPriceBlockedError):
        client.fetch_card("Spellskite")
