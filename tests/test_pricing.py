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
    stock = [
        {"idEdicao": str(index + 1), "qualid": quality, "idioma": language, "sellType": 1, "precoFinal": minimum}
        for index, (code, number, minimum, average, maximum) in enumerate(prices)
        for quality, language in (("2", "2"),)
    ]
    for index, edition in enumerate(editions):
        edition["id"] = index + 1
    return f"<script>var cards_editions = {json.dumps(editions)}; var cards_stock = {json.dumps(stock)};</script>"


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


def test_fetch_card_uses_front_face_for_double_faced_card():
    session = Session(Response(text=page(("exp", "1", "10.00", "12.00", "15.00"))))
    client = LigaMagicPriceClient(session=session, policy=PricePolicy(min_delay=0, max_delay=0), sleeper=lambda _: None)

    client.fetch_card("Front Face // Back Face")

    assert "Front%20Face" in session.urls[0][0]


def test_fetch_card_excludes_hp_d_and_non_english_portuguese_listings():
    editions = [{"id": 1, "code": "nph", "num": "159"}]
    stock = [
        {"idEdicao": "1", "qualid": "6", "idioma": "2", "sellType": 1, "precoFinal": "1.00"},
        {"idEdicao": "1", "qualid": "5", "idioma": "8", "sellType": 1, "precoFinal": "2.00"},
        {"idEdicao": "1", "qualid": "2", "idioma": "3", "sellType": 1, "precoFinal": "3.00"},
        {"idEdicao": "1", "qualid": "2", "idioma": "8", "sellType": 1, "precoFinal": "4.00"},
    ]
    html = f"<script>var cards_editions = {json.dumps(editions)}; var cards_stock = {json.dumps(stock)};</script>"
    client = LigaMagicPriceClient(session=Session(Response(text=html)), policy=PricePolicy(min_delay=0, max_delay=0), sleeper=lambda _: None)

    price = client.fetch_card("Test Card")

    assert price.minimum == 4


def test_fetch_card_decodes_obfuscated_price_and_resolves_store():
    editions = [{"id": 1, "code": "nph", "num": "159"}]
    stock = [{"idEdicao": "1", "qualid": "4", "idioma": "2", "sellType": 1, "lj_id": 7,
              "precoCss": "bAjHs dVkJq jNsEw;bAjHs qVhTk dVkJq;V;qVhTk bAjHs dVkJq;bAjHs qVhTk dVkJq"}]
    stores = {"7": {"lj_name": "Loja Teste"}}
    style = ".jNsEw{background-position:-232px -65px;}.qVhTk{background-position:-320px -2px;}"
    html = f"<style>{style}</style><script>var cards_editions = {json.dumps(editions)}; var cards_stock = {json.dumps(stock)}; var cards_stores = {json.dumps(stores)};</script>"
    client = LigaMagicPriceClient(session=Session(Response(text=html)), policy=PricePolicy(min_delay=0, max_delay=0), sleeper=lambda _: None)

    price = client.fetch_card("Test Card")

    assert price.minimum == 59.99
    assert price.store_name == "Loja Teste"
    assert price.quality == "4"


def test_update_reuses_cache_and_stops_on_block():
    session = Session(Response(status_code=429, headers={"Retry-After": "60"}))
    client = LigaMagicPriceClient(session=session, policy=PricePolicy(min_delay=0, max_delay=0), sleeper=lambda _: None)
    cached = client.update(["Cached", "Blocked"], {"Cached": object()})

    assert cached.skipped == ("Cached",)
    assert cached.stopped_reason is not None
    assert "429" in cached.stopped_reason
    assert len(session.urls) == 1


def test_update_limit_counts_new_cards_after_cached_cards():
    session = Session(Response(status_code=429, headers={"Retry-After": "60"}))
    client = LigaMagicPriceClient(session=session, policy=PricePolicy(min_delay=0, max_delay=0, max_cards_per_run=1), sleeper=lambda _: None)

    result = client.update(["Cached", "New"], {"Cached": object()})

    assert result.skipped == ("Cached",)
    assert len(session.urls) == 1


def test_fetch_card_raises_on_forbidden_response():
    client = LigaMagicPriceClient(session=Session(Response(status_code=403)), policy=PricePolicy(min_delay=0, max_delay=0), sleeper=lambda _: None)
    with pytest.raises(LigaPriceBlockedError):
        client.fetch_card("Spellskite")
