# Archidekt Missing Cards

Local, read-only tooling for importing your Archidekt decks, maintaining a sanitized local cache, finding missing cards, resolving cross-deck tag conflicts, and preparing event-ready decks.

## Features

- Imports authenticated deck data without storing cookie values or raw responses.
- Builds a profile-scoped, sanitized local cache for offline analysis.
- Produces deduplicated missing-card and cross-deck conflict reports.
- Locates physical copies assigned to other decks.
- Identifies decks that are complete enough to take to an event.
- Optionally researches conservative minimum prices from LigaMagic.
- Exposes a scriptable CLI with explicit partial-failure exit codes.

## Installation

Python 3.11 or newer is required. From this repository, install the package in editable mode:

```text
python3 -m pip install -e .
```

The command is then available as `archidekt-missing-cards`. Without installation, use `PYTHONPATH=src python3 -m archidekt_missing_cards`.

## Exporting an Archidekt Cookie

Use a browser cookie-export extension while signed in to Archidekt and export the site cookies in Netscape format. Save the export locally, outside the repository if possible. The app accepts that file explicitly and does not need your Archidekt password.

## Validating a Cookie Locally

Run:

```text
python3 -m archidekt_missing_cards status --cookie-file PATH
```

The status command checks the file format and prints only the cookie count and domains. It does not contact Archidekt. Remote session validity is checked when the authenticated import command runs.

## Privacy

Cookie values are loaded into memory only. They are not written to a transformed file or printed in normal or verbose output. Keep the exported cookie file private, do not commit it, and do not paste it into chat. Runtime cookie filenames and local cache/report paths are ignored by Git.

## Importing All Decks

Run the authenticated account import with:

```text
python3 -m archidekt_missing_cards import --cookie-file PATH
```

The command imports decks returned by the authenticated profile list and reports imported decks, failures, and requests. A complete import exits `0`; a partial import exits `4` so scripts cannot mistake an incomplete result for a complete one.

Pass `--owner-username USERNAME` when you want to restrict imports and caches to a specific Archidekt profile. You can also set `ARCHIDEKT_OWNER_USERNAME` for local use without placing account information in the repository.

## Color-tag rules

Archidekt’s card `label` supplies the color. The app normalizes it and applies these rules:

| Color | Label | Meaning | Used as inventory? |
|---|---|---|---|
| `#37D67A` | Have | Original physical card is assigned here | Yes |
| `#2CCCE4` | Getting | Original is assigned in another deck | No |
| `#F47373` | Do Not Have | No known original | No |
| `#656565` | Default | Not classified yet | No |

Uncolored live entries are treated as Default. Unknown legacy text statuses are not treated as owned inventory.

Cards in categories whose Archidekt metadata has `includedInDeck: false`—such as Maybeboard—are excluded from missing-card, issue, locate, and event-ready calculations. Refresh the cache after changing category membership.

To generate the deduplicated text report:

```text
python3 -m archidekt_missing_cards missing --cookie-file PATH --output missing-cards.txt
```

Normalized deck data is cached under `~/.cache/archidekt-missing-cards/` by profile. Subsequent commands use the cache without contacting Archidekt; add `--refresh` to fetch current data. The cache contains no cookies or raw API responses.

Archidekt may omit unlisted decks from the profile list. Include a known shared/unlisted deck explicitly with `--include-deck-id 17514497` when updating the cache.

Cache and analysis operations:

```text
python3 -m archidekt_missing_cards update-cache --cookie-file PATH
python3 -m archidekt_missing_cards missing --cookie-file PATH
python3 -m archidekt_missing_cards issues --cookie-file PATH
```

`issues` reports cards that are red/missing in one deck but green/Have or cyan/Getting in another.

The missing-card report runs the issue check first. Contradictory cards are excluded from the buy list and listed at the end with their `Don't Have`, `Have`, and `Getting` source decks.

To prepare cards for an event deck, locate its cards marked Getting:

```text
python3 -m archidekt_missing_cards locate --cookie-file PATH --deck-id DECK_ID
```

The result lists each Getting card and only the other decks where a green Have copy—the original physical card—can be found.

To list decks that can be taken to an event using the green Have inventory:

```text
python3 -m archidekt_missing_cards event-ready --cookie-file PATH
```

`event-ready` lists a deck only when every required card quantity is covered by green `Have` inventory across the cached decks. It prints deck IDs and names.

## LigaMagic minimum prices

The optional `prices` command looks up the lowest eligible price for cards in the cached missing-card list and stores the result separately from the Archidekt cache. It considers only store listings in English or Portuguese and excludes HP (Heavily Played) and D (Damaged) conditions:

```text
python3 -m archidekt_missing_cards prices --max-cards 10
python3 -m archidekt_missing_cards prices --max-cards 10 --csv-output liga-prices.csv
```

Price lookups are deliberately conservative: one card at a time, a random 2–5 second delay before each new request, a maximum of 100 new cards per run, and no automatic retry after `403` or `429`. A `Retry-After` value is reported, but the command stops so the user can decide when to try again. Existing successful prices are reused; use `--refresh` only when a new lookup is explicitly wanted. The parser reads individual store listings, decodes the protected price sprite when needed, and records the store, edition, language, and condition alongside the price. The price cache contains only parsed prices and timestamps, never cookies or HTML responses.

When `--csv-output` is supplied, the file is rewritten atomically with all cards in the current missing-card list. Cards without an eligible listing remain in the CSV with `lookup_status=not_found`.

## Partial Imports

If one deck cannot be retrieved or normalized, successful decks remain available in the in-memory result and the failed deck is listed with its stage and safe error category. Account-level authentication, network, or response-shape failures stop the run. Failed card requests are never silently converted into empty decks.

## Archidekt API Compatibility

Archidekt does not provide a stable public API contract for this workflow. Endpoint assumptions are isolated in the client, requests are serialized with bounded retries, and normalized records discard raw responses. Unlisted decks may be omitted from the profile list; include a known deck explicitly with `--include-deck-id DECK_ID`. Cookies and raw authenticated responses are not persisted.

## Testing

Run the test suite without installing the package:

```text
PYTHONPATH=src python3 -m pytest -q
```

The suite covers cookie redaction, safe failures, import normalization, caching, reporting, pricing, and CLI behavior.

## Project structure

- `src/archidekt_missing_cards/`: CLI, client, normalization, cache, reports, pricing, and security helpers.
- `tests/`: unit and integration-style tests using sanitized fixtures.
- `.planning/`: implementation history, requirements, and verification records.

## Security

Never commit exported cookies, `.env` files, account identifiers, raw authenticated responses, reports containing private deck data, private keys, or credentials. The repository ignores common secret-bearing files, but every diff should still be reviewed before publication.
