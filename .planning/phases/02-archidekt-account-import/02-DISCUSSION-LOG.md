# Phase 2: Archidekt Account Import - Discussion Log

> **Audit trail only.** Decisions are captured in `02-CONTEXT.md`.

**Date:** 2026-08-23
**Phase:** 2-archidekt-account-import
**Areas discussed:** Deck scope, API strategy, partial failures, storage

## Deck scope

| Option | Description | Selected |
|---|---|---|
| All visible decks | Include private/unlisted decks available to the account | ✓ |
| Active/Commander only | Filter before import | |
| Agent decides | Choose based on observed account/API behavior | |

**User's choice:** “do all as you suggest”
**Notes:** Select the complete account-visible import so later filtering does not hide cards from the buy list.

## API strategy

| Option | Description | Selected |
|---|---|---|
| API-first with isolated fallbacks | Use authenticated API routes and support limited known variants | ✓ |
| Browser automation | Drive the Archidekt UI/headless browser | |
| Single endpoint only | Keep implementation minimal but brittle | |

**User's choice:** Agent discretion.
**Notes:** Browser automation is deferred; endpoint assumptions remain isolated and fixture-backed.

## Partial failures

| Option | Description | Selected |
|---|---|---|
| Preserve successes plus failure report | Continue safely and make omissions explicit | ✓ |
| Fail the whole run | Require every deck to succeed | |
| Silently skip failures | Produce a shorter result without explanation | |

**User's choice:** Agent discretion.
**Notes:** Account-level/auth/schema failures remain fatal; individual deck/card failures are structured and visible.

## Storage

| Option | Description | Selected |
|---|---|---|
| In-memory default | Avoid stale or sensitive persistent data | ✓ |
| Opt-in sanitized cache | Permit future retry/offline behavior without raw responses | |
| Persist raw responses | Easier debugging but higher privacy risk | |

**User's choice:** Agent discretion.
**Notes:** Default is cache-disabled; a future cache must store only sanitized normalized records.

## the agent's Discretion

- Endpoint order, adapters, retries, timeouts, pagination mechanics, record types, and exact CLI wording.

## Deferred Ideas

- Filters, browser automation, persistent cache, missing-card aggregation, and report rendering remain in later phases.
