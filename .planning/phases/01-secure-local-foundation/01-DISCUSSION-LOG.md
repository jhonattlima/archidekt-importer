# Phase 1: Secure Local Foundation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in `01-CONTEXT.md` — this log preserves the alternatives considered.

**Date:** 2026-08-23
**Phase:** 1-secure-local-foundation
**Areas discussed:** Cookie formats, CLI configuration, unsafe files, foundation behavior

## Cookie formats

| Option | Description | Selected |
|--------|-------------|----------|
| Netscape only | Implement the common browser-export format first | ✓ |
| Netscape plus JSON | Support multiple export formats in v1 | |
| Agent decides | Choose based on implementation effort | |

**User's choice:** “just do what you find better. Lets see what happens”
**Notes:** Agent selected the conservative common-format-first approach and isolated the parser for future adapters.

## CLI configuration

| Option | Description | Selected |
|--------|-------------|----------|
| Explicit `--cookie-file` | User supplies the session path each run | ✓ |
| Default local path | App searches a conventional path automatically | |
| Agent decides | Choose based on privacy and usability | |

**User's choice:** Agent discretion.
**Notes:** Explicit input avoids silently using the wrong session or discovering credentials from unrelated files.

## Unsafe files

| Option | Description | Selected |
|--------|-------------|----------|
| Warn | Tell the user when permissions appear broad, but continue | ✓ |
| Reject | Stop unless the file is owner-only | |
| Agent decides | Choose based on cross-platform behavior | |

**User's choice:** Agent discretion.
**Notes:** A warning preserves usability across platforms while still surfacing a privacy risk.

## Foundation behavior

| Option | Description | Selected |
|--------|-------------|----------|
| Validation/status command | Validate the cookie locally before network import exists | ✓ |
| No-op scaffold | Only provide the package and future interfaces | |
| Agent decides | Choose the smallest useful behavior | |

**User's choice:** Agent discretion.
**Notes:** A safe status command makes Phase 1 directly testable without contacting Archidekt.

## the agent's Discretion

- Python version, packaging layout, command name, test framework, and exact redaction wording.

## Deferred Ideas

- Additional cookie export formats.
- Deck analysis, pricing, and purchase automation.
