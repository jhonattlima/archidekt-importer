# Phase 2 Research: Archidekt Account Import

**Researched:** 2026-08-23

## Findings

- Archidekt forum guidance has referenced `/api/decks/v3/` for deck-list queries and `/api/decks/:id` for deck details, but also reports that client/API routing can change and that some routes have returned “Client Unavailable” errors.
- Private/unlisted visibility is account-sensitive; the exported browser cookie must be attached to every authenticated request.
- Archidekt can throttle API usage, so the importer should use bounded concurrency or sequential requests, timeouts, and limited retries rather than aggressive fan-out.
- Deck list responses may be capped or paginated, so the importer must follow explicit continuation fields and protect against duplicate IDs or infinite cursors.
- Decks contain categories that may be included/excluded from the actual list. Phase 2 should preserve category membership and inclusion metadata; Phase 3 decides which categories contribute to the buy list.

## Recommended Architecture

1. `http_client`: authenticated request helper using the Phase 1 `CookieJar`, timeout, retry policy, and safe error classification.
2. `archidekt_api`: endpoint strategy for account deck listing and per-deck details/cards, isolated from domain models.
3. `models`: normalized `DeckRecord`, `CardRecord`, `ImportFailure`, and `ImportResult` types.
4. `normalizer`: tolerant adapters for known response shapes, preserving unknown fields only when safe and useful.
5. `importer`: orchestration of pagination, per-deck retrieval, partial-failure accumulation, and request statistics.
6. CLI command: explicit `import` command that can report a summary without printing cookies or raw payloads.

## Risks and Mitigations

- **Undocumented API drift:** fixture-backed adapters and schema errors with endpoint/field context.
- **Rate limiting:** sequential/bounded requests, short retry budget, and no retry for 401/403/schema errors.
- **Incomplete import:** account-level failures are fatal; per-deck failures remain visible in a structured result.
- **Category semantics:** preserve category inclusion flags now; defer missing-card inclusion decisions to Phase 3.

## Sources

- Archidekt API querying forum discussion: https://archidekt.com/forum/thread/16962481
- Archidekt API count/pagination limitations discussion: https://archidekt.com/forum/thread/15498179
- Archidekt request throttling discussion: https://archidekt.com/forum/thread/9724958
- Archidekt collection/deck category semantics discussion: https://archidekt.com/forum/thread/2349823
