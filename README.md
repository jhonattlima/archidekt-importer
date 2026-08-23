# Archidekt Missing Cards

Local, read-only tooling for finding cards marked as not owned across your Archidekt decks.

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

## Known Limitation

The importer currently retrieves and normalizes deck/card data for the missing-card aggregation phase; it does not yet print the final consolidated buy list.

## Importing All Decks

Run the authenticated account import with:

```text
python3 -m archidekt_missing_cards import --cookie-file PATH
```

The command requests every deck visible to the signed-in account, including private or unlisted decks available through that session. It reports the number of imported decks, failures, and requests. A complete import exits `0`; a partial import exits `4` so scripts cannot mistake an incomplete result for a complete one.

The default profile filter is `jhonattlima@gmail.com`. Override it with `--owner-username` when using another Archidekt profile.

For missing-card detection, the importer uses Archidekt color tags: `#37D67A` means Have, `#2CCCE4` means Getting (already owned elsewhere), `#F47373` means Do Not Have, and the gray `#656565` Default tag means not yet classified and is excluded.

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

To prepare cards for an event deck, locate its cards marked Getting:

```text
python3 -m archidekt_missing_cards locate --cookie-file PATH --deck-id DECK_ID
```

The result lists each Getting card and only the other decks where a green Have copy—the original physical card—can be found.

To list decks that can be taken to an event using the green Have inventory:

```text
python3 -m archidekt_missing_cards event-ready --cookie-file PATH
```

## Partial Imports

If one deck cannot be retrieved or normalized, successful decks remain available in the in-memory result and the failed deck is listed with its stage and safe error category. Account-level authentication, network, or response-shape failures stop the run. Failed card requests are never silently converted into empty decks.

## Archidekt API Compatibility

Archidekt does not provide a stable public API contract for this workflow. Endpoint assumptions are isolated in the client, bounded retries protect against transient failures, and normalized records discard raw responses. Private/unlisted access depends on the exported signed-in session. Cookies and raw authenticated responses are not persisted.
