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


def aggregate_missing_cards(decks: tuple[DeckRecord, ...] | list[DeckRecord]) -> tuple[MissingCard, ...]:
    totals: dict[str, tuple[str, int, list[MissingCardContribution]]] = {}
    for deck in decks:
        for card in deck.cards:
            if not card_is_missing(card) or card.quantity <= 0:
                continue
            key = card.name.casefold().strip()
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
