from archidekt_missing_cards.aggregation import aggregate_missing_cards, card_is_missing, find_card_issues, find_event_ready_decks, locate_getting_cards
from archidekt_missing_cards.models import CardRecord, CategoryRecord, DeckRecord


def card(name, quantity, status=None, tags=()):
    return CardRecord(None, name, quantity, ownership_status=status, tags=tags)


def test_aggregates_missing_cards_with_deck_provenance() -> None:
    decks = (
        DeckRecord("1", "First", (card("Sol Ring", 2, "Don't Have"), card("Island", 5, "owned"))),
        DeckRecord("2", "Second", (card("sol ring", 1, "not_owned"), card("Island", 1, tags=("Don't Have",)))),
    )
    result = aggregate_missing_cards(decks)
    assert [(item.name, item.quantity) for item in result] == [("Island", 1), ("Sol Ring", 3)]
    assert [(item.deck_id, item.quantity) for item in result[1].contributions] == [("1", 2), ("2", 1)]


def test_missing_status_variants_are_explicit_and_owned_is_excluded() -> None:
    assert card_is_missing(card("A", 1, "Don't Have"))
    assert card_is_missing(card("B", 1, "not_owned"))
    assert card_is_missing(card("C", 1, tags=("dont have",)))
    assert not card_is_missing(card("D", 1, "owned"))
    assert not card_is_missing(card("E", 1, "unknown"))


def test_color_tag_is_authoritative_for_have_getting_and_missing() -> None:
    assert not card_is_missing(CardRecord(None, "Have", 1, color_tag="#37D67A"))
    assert not card_is_missing(CardRecord(None, "Getting", 1, color_tag="#2CCCE4"))
    assert not card_is_missing(CardRecord(None, "Untaged", 1, color_tag="#656565"))
    assert not card_is_missing(CardRecord(None, "Uncolored", 1, ownership_status="not_owned", color_tag="#656565"))
    assert card_is_missing(CardRecord(None, "Missing", 1, color_tag="#F47373"))


def test_zero_and_negative_quantities_do_not_enter_buy_list() -> None:
    decks = (DeckRecord("1", "First", (card("Zero", 0, "not_owned"), card("Negative", -1, "not_owned"))),)
    assert aggregate_missing_cards(decks) == ()


def test_finds_cross_deck_missing_status_issues() -> None:
    decks = (
        DeckRecord("1", "Missing Deck", (CardRecord(None, "Sol Ring", 1, color_tag="#F47373"),)),
        DeckRecord("2", "Have Deck", (CardRecord(None, "Sol Ring", 1, color_tag="#37D67A"),)),
        DeckRecord("3", "Getting Deck", (CardRecord(None, "Sol Ring", 1, color_tag="#2CCCE4"),)),
    )
    issues = find_card_issues(decks)
    assert len(issues) == 1
    assert issues[0].name == "Sol Ring"
    assert issues[0].missing_decks[0].deck_name == "Missing Deck"
    assert issues[0].have_decks[0].deck_name == "Have Deck"
    assert issues[0].getting_decks[0].deck_name == "Getting Deck"
    assert aggregate_missing_cards(decks) == ()
    assert aggregate_missing_cards(decks, exclude_issues=False)[0].name == "Sol Ring"


def test_locates_getting_cards_in_other_decks() -> None:
    selected = DeckRecord("1", "Event Deck", (CardRecord(None, "Sol Ring", 1, color_tag="#2CCCE4"), CardRecord(None, "Island", 1, color_tag="#2CCCE4")))
    source = DeckRecord("2", "Original Deck", (CardRecord(None, "Sol Ring", 1, color_tag="#37D67A"),))
    getting_source = DeckRecord("3", "Another Getting Deck", (CardRecord(None, "Sol Ring", 1, color_tag="#2CCCE4"),))
    locations = locate_getting_cards(selected, (selected, source, getting_source))
    assert locations[0].name == "Island"
    assert locations[0].source_decks == ()
    assert locations[1].name == "Sol Ring"
    assert locations[1].source_decks[0].deck_name == "Original Deck"


def test_finds_event_ready_decks_from_green_inventory() -> None:
    ready = DeckRecord("1", "Ready", (CardRecord(None, "Sol Ring", 1, color_tag="#2CCCE4"),))
    source = DeckRecord("2", "Source", (CardRecord(None, "Sol Ring", 1, color_tag="#37D67A"),))
    blocked = DeckRecord("3", "Blocked", (CardRecord(None, "Island", 1, color_tag="#F47373"),))
    assert [deck.name for deck in find_event_ready_decks((ready, source, blocked))] == ["Ready", "Source"]


def test_ignores_cards_in_excluded_categories() -> None:
    deck = DeckRecord("1", "Deck", (CardRecord(None, "Maybe", 1, categories=(CategoryRecord("Maybeboard", False),), color_tag="#F47373"),))
    assert aggregate_missing_cards((deck,)) == ()
