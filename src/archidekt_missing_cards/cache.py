from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path

from .models import CardRecord, CategoryRecord, DeckRecord, ImportFailure, ImportResult


def default_cache_path(owner_username: str) -> Path:
    safe_name = "".join(char if char.isalnum() else "_" for char in owner_username).strip("_") or "profile"
    return Path.home() / ".cache" / "archidekt-missing-cards" / f"{safe_name}.json"


def save_cache(path: Path, result: ImportResult, owner_username: str) -> None:
    payload = {
        "schema_version": 1,
        "owner_username": owner_username,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "decks": [asdict(deck) for deck in result.decks],
        "failures": [asdict(failure) for failure in result.failures],
        "warnings": list(result.warnings),
    }
    path = Path(path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def load_cache(path: Path, owner_username: str) -> ImportResult:
    payload = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1 or payload.get("owner_username") != owner_username:
        raise ValueError("cache does not match the requested profile or schema")
    decks = []
    for deck in payload.get("decks", []):
        cards = tuple(
            CardRecord(
                card.get("card_id"), card["name"], int(card["quantity"]),
                tuple(CategoryRecord(item["name"], bool(item.get("included", True))) for item in card.get("categories", [])),
                card.get("ownership_status"), tuple(card.get("tags", [])), card.get("color_tag"),
            ) for card in deck.get("cards", [])
        )
        decks.append(DeckRecord(deck["deck_id"], deck["name"], cards, deck.get("source_url"), deck.get("visibility")))
    failures = tuple(ImportFailure(**failure) for failure in payload.get("failures", []))
    warnings = tuple(payload.get("warnings", [])) + (f"Loaded cached deck data from {Path(path).expanduser()}",)
    return ImportResult(tuple(decks), failures, 0, warnings)
