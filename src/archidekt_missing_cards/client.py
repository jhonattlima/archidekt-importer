from __future__ import annotations

from dataclasses import dataclass
from http.cookiejar import CookieJar

from .errors import ArchidektAuthError, ArchidektSchemaError
from .http_client import HttpTransport
from .models import DeckRecord, ImportFailure, ImportResult
from .normalizer import normalize_deck_payload


@dataclass(frozen=True)
class DeckDescriptor:
    deck_id: str
    name: str
    source_url: str | None = None
    visibility: str | None = None


def _page_items(payload: object) -> tuple[list[dict], object, bool]:
    if isinstance(payload, list):
        return payload, None, True
    if not isinstance(payload, dict):
        raise ArchidektSchemaError("Archidekt deck list has an unsupported top-level shape")
    items = payload.get("results", payload.get("data", payload.get("decks")))
    if not isinstance(items, list):
        raise ArchidektSchemaError("Archidekt deck list is missing an item list")
    next_token = payload.get("next") or payload.get("nextCursor") or payload.get("next_cursor")
    complete = payload.get("hasMore") is False or payload.get("has_more") is False or (next_token is None and not payload.get("hasMore", payload.get("has_more", False)))
    return items, next_token, complete


class ArchidektClient:
    def __init__(self, cookies: CookieJar, base_url: str = "https://archidekt.com", transport: HttpTransport | None = None, max_pages: int = 100, owner_username: str | None = None, include_deck_ids: tuple[str, ...] = ()):
        self.transport = transport or HttpTransport(cookies, base_url)
        self.max_pages = max_pages
        self.owner_username = owner_username
        self.include_deck_ids = tuple(str(deck_id) for deck_id in include_deck_ids)

    def list_decks(self) -> tuple[list[DeckDescriptor], int, list[str]]:
        descriptors: list[DeckDescriptor] = []
        seen_ids: set[str] = set()
        seen_tokens: set[str] = set()
        warnings: list[str] = []
        token: object = None
        requests = 0
        for _page in range(self.max_pages):
            params = {}
            if self.owner_username:
                params["ownerUsername"] = self.owner_username
            if token is not None:
                params["cursor"] = str(token)
            payload = self.transport.request_json("/api/decks/v3/", params=params)
            requests += 1
            items, next_token, complete = _page_items(payload)
            for item in items:
                if not isinstance(item, dict) or item.get("id") is None:
                    raise ArchidektSchemaError("Archidekt deck list contains an item without id")
                deck_id = str(item["id"])
                if deck_id in seen_ids:
                    warnings.append(f"duplicate deck id skipped: {deck_id}")
                    continue
                seen_ids.add(deck_id)
                descriptors.append(DeckDescriptor(deck_id, str(item.get("name") or f"Deck {deck_id}"), item.get("url"), item.get("visibility")))
            if complete:
                for deck_id in self.include_deck_ids:
                    if deck_id not in seen_ids:
                        descriptors.append(DeckDescriptor(deck_id, f"Deck {deck_id}"))
                return descriptors, requests, warnings
            if next_token is None:
                raise ArchidektSchemaError("Archidekt deck list has no continuation token")
            token_key = str(next_token)
            if token_key in seen_tokens:
                raise ArchidektSchemaError("Archidekt deck list repeated a continuation token")
            seen_tokens.add(token_key)
            token = next_token
        raise ArchidektSchemaError(f"Archidekt deck list exceeded the {self.max_pages}-page safety limit")

    def import_account(self) -> ImportResult:
        descriptors, request_count, warnings = self.list_decks()
        imported: list[DeckRecord] = []
        failures: list[ImportFailure] = []
        for descriptor in descriptors:
            try:
                payload = self.transport.request_json(f"/api/decks/{descriptor.deck_id}/")
                request_count += 1
                imported.append(normalize_deck_payload(payload, descriptor=descriptor))
            except Exception as exc:
                if isinstance(exc, ArchidektAuthError):
                    raise
                if isinstance(exc, (ArchidektSchemaError,)):
                    category = "schema"
                else:
                    category = "request"
                failures.append(ImportFailure(descriptor.deck_id, descriptor.name, "cards", category, str(exc)))
        return ImportResult(tuple(imported), tuple(failures), request_count, tuple(warnings))
