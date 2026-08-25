from __future__ import annotations

from dataclasses import dataclass
import re

from .models import CardRecord, DeckRecord


@dataclass(frozen=True)
class MissingCardContribution:
    deck_id: str
    deck_name: str
    quantity: int


@dataclass(frozen=True)
class MissingCard:
    name: str
    quantity: int
    contributions: tuple[MissingCardContribution, ...]


@dataclass(frozen=True)
class CardIssue:
    name: str
    missing_decks: tuple[MissingCardContribution, ...]
    have_decks: tuple[MissingCardContribution, ...]
    getting_decks: tuple[MissingCardContribution, ...]


@dataclass(frozen=True)
class CardLocation:
    name: str
    needed_quantity: int
    source_decks: tuple[MissingCardContribution, ...]


def _status_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def card_is_missing(card: CardRecord) -> bool:
    if card.color_tag is not None:
        if card.color_tag.casefold() == "#656565":
            return False
        return card.color_tag.casefold() == "#f47373"
    values = []
    if card.ownership_status is not None:
        values.append(card.ownership_status)
    values.extend(card.tags)
    return any(_status_key(value) in {"don t have", "dont have", "not owned", "not own", "not have"} for value in values)


def card_state(card: CardRecord) -> str:
    color = card.color_tag.casefold() if card.color_tag else None
    if color == "#f47373":
        return "missing"
    if color == "#37d67a":
        return "have"
    if color == "#2ccce4":
        return "getting"
    if color == "#656565":
        return "default"
    return "missing" if card_is_missing(card) else "unknown"


def card_is_in_deck(card: CardRecord) -> bool:
    return not card.categories or any(category.included for category in card.categories)


def find_card_issues(decks: tuple[DeckRecord, ...] | list[DeckRecord]) -> tuple[CardIssue, ...]:
    states: dict[str, dict[str, list[MissingCardContribution]]] = {}
    display_names: dict[str, str] = {}
    for deck in decks:
        for card in deck.cards:
            if not card_is_in_deck(card):
                continue
            state = card_state(card)
            if state not in {"missing", "have", "getting"} or card.quantity <= 0:
                continue
            key = card.name.casefold().strip()
            display_names.setdefault(key, card.name)
            states.setdefault(key, {}).setdefault(state, []).append(MissingCardContribution(deck.deck_id, deck.name, card.quantity))
    issues = []
    for key, by_state in states.items():
        if "missing" in by_state and ("have" in by_state or "getting" in by_state):
            issues.append(CardIssue(display_names[key], tuple(by_state.get("missing", ())), tuple(by_state.get("have", ())), tuple(by_state.get("getting", ()))))
    return tuple(sorted(issues, key=lambda issue: issue.name.casefold()))


def locate_getting_cards(deck: DeckRecord, all_decks: tuple[DeckRecord, ...] | list[DeckRecord]) -> tuple[CardLocation, ...]:
    other_decks = [other for other in all_decks if other.deck_id != deck.deck_id]
    locations = []
    for card in deck.cards:
        if not card_is_in_deck(card):
            continue
        if card_state(card) != "getting" or card.quantity <= 0:
            continue
        key = card.name.casefold().strip()
        sources = []
        for other in other_decks:
            quantity = sum(source.quantity for source in other.cards if card_is_in_deck(source) and source.name.casefold().strip() == key and card_state(source) == "have" and source.quantity > 0)
            if quantity:
                sources.append(MissingCardContribution(other.deck_id, other.name, quantity))
        locations.append(CardLocation(card.name, card.quantity, tuple(sources)))
    return tuple(sorted(locations, key=lambda location: location.name.casefold()))


def find_event_ready_decks(decks: tuple[DeckRecord, ...] | list[DeckRecord]) -> tuple[DeckRecord, ...]:
    have_inventory: dict[str, int] = {}
    for deck in decks:
        for card in deck.cards:
            if not card_is_in_deck(card):
                continue
            if card_state(card) == "have" and card.quantity > 0:
                key = card.name.casefold().strip()
                have_inventory[key] = have_inventory.get(key, 0) + card.quantity

    ready = []
    for deck in decks:
        required: dict[str, int] = {}
        for card in deck.cards:
            if not card_is_in_deck(card):
                continue
            if card.quantity > 0:
                key = card.name.casefold().strip()
                required[key] = required.get(key, 0) + card.quantity
        if all(have_inventory.get(key, 0) >= quantity for key, quantity in required.items()):
            ready.append(deck)
    return tuple(sorted(ready, key=lambda deck: deck.name.casefold()))


def aggregate_missing_cards(decks: tuple[DeckRecord, ...] | list[DeckRecord], *, exclude_issues: bool = True) -> tuple[MissingCard, ...]:
    issue_names = {issue.name.casefold().strip() for issue in find_card_issues(decks)} if exclude_issues else set()
    totals: dict[str, tuple[str, int, list[MissingCardContribution]]] = {}
    for deck in decks:
        for card in deck.cards:
            if not card_is_in_deck(card):
                continue
            if not card_is_missing(card) or card.quantity <= 0:
                continue
            key = card.name.casefold().strip()
            if key in issue_names:
                continue
            if key not in totals:
                totals[key] = (card.name, 0, [])
            display_name, total, contributions = totals[key]
            totals[key] = (
                display_name,
                total + card.quantity,
                contributions + [MissingCardContribution(deck.deck_id, deck.name, card.quantity)],
            )
    return tuple(
        MissingCard(name, quantity, tuple(contributions))
        for name, quantity, contributions in sorted(totals.values(), key=lambda item: item[0].casefold())
        if quantity > 0
    )
