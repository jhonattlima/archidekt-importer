import json
from pathlib import Path

import pytest

from archidekt_missing_cards.client import DeckDescriptor
from archidekt_missing_cards.errors import ArchidektSchemaError
from archidekt_missing_cards.models import DeckRecord
from archidekt_missing_cards.normalizer import normalize_deck_payload


FIXTURE = Path(__file__).parent / "fixtures" / "deck-cards.json"


def test_normalizes_card_identity_quantity_categories_and_status() -> None:
    payload = json.loads(FIXTURE.read_text())
    deck = normalize_deck_payload(payload, descriptor=DeckDescriptor("101", "Fallback"))
    assert isinstance(deck, DeckRecord)
    assert deck.cards[0].name == "Counterspell"
    assert deck.cards[0].quantity == 2
    assert deck.cards[0].categories[0].name == "Mainboard"
    assert deck.cards[0].ownership_status == "Don't Have"


def test_normalizes_alternate_card_nesting() -> None:
    payload = {"deckId": "7", "title": "Alt", "entries": {"data": [{"name": "Sol Ring", "qty": 1, "categoryTags": ["Ramp"]}]}}
    deck = normalize_deck_payload(payload, descriptor=DeckDescriptor("7", "Fallback"))
    assert deck.cards[0].name == "Sol Ring"
    assert deck.cards[0].categories[0].name == "Ramp"


def test_normalizes_live_archidekt_card_shape() -> None:
    payload = {"id": 9, "name": "Live", "cards": [{"card": {"displayName": "Live Card", "owned": False}, "quantity": 1, "categories": ["Main"], "label": "Do not have,#F47373"}]}
    deck = normalize_deck_payload(payload, descriptor=DeckDescriptor("9", "Live"))
    assert deck.cards[0].name == "Live Card"
    assert deck.cards[0].ownership_status == "Do not have"
    assert deck.cards[0].categories[0].name == "Main"
    assert deck.cards[0].color_tag == "#f47373"


def test_preserves_category_in_deck_flag() -> None:
    payload = {
        "id": 10,
        "name": "Categories",
        "categories": [{"name": "Mainboard", "includedInDeck": True}, {"name": "Maybeboard", "includedInDeck": False}],
        "cards": [{"name": "Main Card", "quantity": 1, "categories": ["Mainboard"]}, {"name": "Maybe Card", "quantity": 1, "categories": ["Maybeboard"]}],
    }
    deck = normalize_deck_payload(payload, descriptor=DeckDescriptor("10", "Categories"))
    assert deck.cards[0].categories[0].included
    assert not deck.cards[1].categories[0].included


def test_rejects_missing_quantity() -> None:
    payload = {"id": 7, "name": "Bad", "cards": [{"name": "Sol Ring"}]}
    with pytest.raises(ArchidektSchemaError, match="quantity"):
        normalize_deck_payload(payload, descriptor=DeckDescriptor("7", "Bad"))


def test_import_account_preserves_success_and_records_card_failure() -> None:
    class Transport:
        def __init__(self):
            self.responses = [
                {"results": [{"id": 1, "name": "Good"}, {"id": 2, "name": "Broken"}], "hasMore": False},
                {"id": 1, "name": "Good", "cards": [{"name": "Sol Ring", "quantity": 1}]},
                {"unexpected": True},
            ]

        def request_json(self, path, *, params=None):
            return self.responses.pop(0)

    from archidekt_missing_cards.client import ArchidektClient

    result = ArchidektClient(None, transport=Transport()).import_account()
    assert [deck.deck_id for deck in result.decks] == ["1"]
    assert result.failures[0].deck_id == "2"
    assert result.failures[0].category == "schema"
    assert not result.complete
