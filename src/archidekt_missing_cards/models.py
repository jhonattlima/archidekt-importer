from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CategoryRecord:
    name: str
    included: bool = True


@dataclass(frozen=True)
class CardRecord:
    card_id: str | None
    name: str
    quantity: int
    categories: tuple[CategoryRecord, ...] = ()
    ownership_status: str | None = None
    tags: tuple[str, ...] = ()
    color_tag: str | None = None


@dataclass(frozen=True)
class DeckRecord:
    deck_id: str
    name: str
    cards: tuple[CardRecord, ...]
    source_url: str | None = None
    visibility: str | None = None


@dataclass(frozen=True)
class ImportFailure:
    deck_id: str
    deck_name: str
    stage: str
    category: str
    message: str


@dataclass(frozen=True)
class ImportResult:
    decks: tuple[DeckRecord, ...] = ()
    failures: tuple[ImportFailure, ...] = ()
    request_count: int = 0
    warnings: tuple[str, ...] = ()

    @property
    def complete(self) -> bool:
        return not self.failures
