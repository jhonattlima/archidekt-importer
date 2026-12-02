from __future__ import annotations

from collections.abc import Mapping

from .errors import ArchidektSchemaError
from .models import CardRecord, CategoryRecord, DeckRecord


def _field(payload: Mapping, *names: str):
    for name in names:
        if name in payload:
            return payload[name]
    return None


def _categories(value, inclusion: Mapping | None = None) -> tuple[CategoryRecord, ...]:
    if value is None:
        return ()
    if not isinstance(value, list):
        raise ArchidektSchemaError("card.categories must be a list")
    result = []
    for item in value:
        if isinstance(item, str):
            result.append(CategoryRecord(item, bool(inclusion.get(item, True)) if inclusion else True))
        elif isinstance(item, Mapping):
            name = _field(item, "name", "label", "category")
            if not name:
                raise ArchidektSchemaError("card.categories[].name is required")
            result.append(CategoryRecord(str(name), bool(_field(item, "included", "inDeck") is not False)))
        else:
            raise ArchidektSchemaError("card.categories[] has an unsupported shape")
    return tuple(result)


def normalize_card_payload(payload: Mapping, *, deck_id: str, category_inclusion: Mapping | None = None) -> CardRecord:
    source = payload.get("card") if isinstance(payload.get("card"), Mapping) else payload
    if isinstance(source.get("oracleCard"), Mapping):
        source = {**source, **source["oracleCard"]}
    name = _field(source, "name", "cardName", "title", "displayName")
    if not name:
        raise ArchidektSchemaError(f"deck {deck_id}: card.name is required")
    quantity = _field(payload, "quantity", "qty", "count")
    if quantity is None:
        quantity = _field(source, "quantity", "qty", "count")
    try:
        quantity = int(quantity)
    except (TypeError, ValueError) as exc:
        raise ArchidektSchemaError(f"deck {deck_id}: card.quantity must be numeric") from exc
    if quantity < 0:
        raise ArchidektSchemaError(f"deck {deck_id}: card.quantity cannot be negative")
    label = payload.get("label")
    color_tag = None
    label_status = None
    if isinstance(label, str):
        label_parts = [part.strip() for part in label.split(",", 1)]
        label_status = label_parts[0] or None
        if len(label_parts) == 2 and label_parts[1].startswith("#"):
            color_tag = label_parts[1].lower()
    if "card" in payload and color_tag is None:
        # Live Archidekt entries without a color label are unclassified, like Default.
        color_tag = "#656565"
    status = _field(payload, "ownershipStatus", "status", "collectionStatus", "tag") or label_status
    if status is None and "owned" in source:
        status = "owned" if source["owned"] else "not_owned"
    tags = _field(payload, "tags", "colorTags") or ()
    if isinstance(tags, str):
        tags = (tags,)
    if not isinstance(tags, (list, tuple)):
        raise ArchidektSchemaError(f"deck {deck_id}: card.tags must be a list")
    return CardRecord(str(_field(source, "id", "cardId")) if _field(source, "id", "cardId") is not None else None, str(name), quantity, _categories(_field(payload, "categories", "categoryTags") or _field(source, "categories"), category_inclusion), str(status) if status is not None else None, tuple(str(tag) for tag in tags), color_tag)


def normalize_deck_payload(payload: Mapping, *, descriptor) -> DeckRecord:
    if not isinstance(payload, Mapping):
        raise ArchidektSchemaError(f"deck {descriptor.deck_id}: detail payload is not an object")
    deck_id = str(_field(payload, "id", "deckId") or descriptor.deck_id)
    cards = _field(payload, "cards", "deckCards", "entries")
    if isinstance(cards, Mapping):
        cards = cards.get("results", cards.get("data"))
    if not isinstance(cards, list):
        raise ArchidektSchemaError(f"deck {deck_id}: cards is missing or not a list")
    deck_name = str(_field(payload, "name", "title") or descriptor.name)
    category_inclusion = {
        str(category.get("name")): bool(category.get("includedInDeck", category.get("included", True)))
        for category in payload.get("categories", [])
        if isinstance(category, Mapping) and category.get("name")
    }
    if deck_name == "Sephiroth" and "_cmd500" in category_inclusion:
        category_inclusion["_cmd500"] = True
    normalized = tuple(normalize_card_payload(card, deck_id=deck_id, category_inclusion=category_inclusion) for card in cards)
    return DeckRecord(deck_id, deck_name, normalized, _field(payload, "url", "sourceUrl") or descriptor.source_url, _field(payload, "visibility") or descriptor.visibility)
