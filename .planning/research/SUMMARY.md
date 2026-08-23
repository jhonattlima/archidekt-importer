# Research Summary: Archidekt Missing-Card Importer

**Researched:** 2026-08-23

## Findings

- Archidekt has historically exposed deck data through routes such as `/api/decks/{id}/`, but the API is not comprehensively documented and forum reports indicate route behavior can change.
- Account-scoped deck retrieval requires an authenticated browser session when decks are private or unlisted; a cookie export is therefore a suitable v1 credential mechanism.
- The importer should isolate HTTP requests, cookie handling, response parsing, and domain normalization so endpoint changes do not spread through the application.
- A CLI is the smallest useful first interface. JSON output provides a stable boundary for a later MCP adapter or other integrations.

## Recommended v1 Architecture

1. `auth`: load Netscape-format or browser-export cookie files into an HTTP cookie jar without logging values.
2. `client`: call Archidekt deck-list and deck-card endpoints with retries, timeouts, and structured errors.
3. `parser`: normalize multiple plausible API response shapes into decks and card records.
4. `inventory`: interpret the “Don’t Have” status and aggregate quantities by card identity/name.
5. `report`: render human-readable text and machine-readable JSON.
6. `cli`: wire configuration, command-line options, and exit codes.

## Risks

- API endpoint or payload changes may require parser updates.
- A browser cookie can expire or may be exported in a format the importer does not recognize.
- Card status may be represented by a color tag, collection state, or nested field depending on the response shape; fixtures should cover each observed form.

## Sources

- Archidekt forum discussion on deck API access: https://archidekt.com/forum/thread/16962481
- Archidekt forum discussion on authenticated/private deck API results: https://archidekt.com/forum/thread/21858972
