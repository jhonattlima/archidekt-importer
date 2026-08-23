# Phase 1 Context: Secure Local Foundation

## User Outcome

The user can run a local command and provide an exported Archidekt cookie file without handing over a password or accidentally exposing the session.

## Locked Decisions

- Use a standalone Python CLI.
- Accept a browser-exported cookie file; do not implement username/password login.
- Keep the cookie path configurable at invocation time and never print cookie values.
- Make the importer read-only.
- Build the HTTP client behind an interface so later Archidekt endpoint changes stay localized.

## Phase Boundary

This phase does not contact Archidekt or implement deck/card parsing. It establishes the secure input and command foundation that later phases will use.

## Verification Preferences

- Use fixture-based tests for valid, malformed, empty, and expired-looking cookie files.
- Test redaction and Git exclusion explicitly.
- Keep the first command usable before account import is implemented, with a clear “import not yet configured” or equivalent foundation behavior.
