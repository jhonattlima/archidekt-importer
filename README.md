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

The status command checks the file format and prints only the cookie count and domains. It does not contact Archidekt yet. Remote session validity will be checked in Phase 2.

## Privacy

Cookie values are loaded into memory only. They are not written to a transformed file or printed in normal or verbose output. Keep the exported cookie file private, do not commit it, and do not paste it into chat. Runtime cookie filenames and local cache/report paths are ignored by Git.

## Known Limitation

Phase 1 can confirm that a Netscape export is readable and contains cookies, but it cannot tell whether the session has expired. The authenticated Archidekt request in Phase 2 will provide that confirmation.
