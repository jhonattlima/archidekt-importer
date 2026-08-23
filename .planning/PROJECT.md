# Archidekt Missing Cards

## What This Is

A standalone local tool for importing all of the user's Archidekt decks and finding cards marked as not owned. It uses an exported Archidekt browser cookie for account access, then produces a deduplicated list of missing cards with the decks and quantities that require them.

## Core Value

The user can run one command and get an accurate buy list from their Archidekt decks.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] The app accepts a locally stored exported Archidekt cookie without storing a password.
- [ ] The app retrieves all decks owned by the authenticated user, including private or unlisted decks available to that account.
- [ ] The app identifies cards whose Archidekt collection/status tag indicates “Don’t Have.”
- [ ] The app deduplicates missing cards across decks while preserving total quantities and source-deck details.
- [ ] The app returns a readable buy list and actionable errors for authentication, network, and API-shape failures.
- [ ] Credentials and session data are excluded from version control and ordinary output.

### Out of Scope

- Deck strategy analysis — explicitly deferred until the inventory workflow proves useful.
- Price lookup, shopping links, or purchase automation — not needed for the first buy-list milestone.
- Editing Archidekt decks or collection tags — the first version is read-only.
- A hosted web service — local execution keeps the exported cookie and account data private.

## Context

- The user wants to pick up their existing decks and see which cards still need to be bought.
- No separate inventory file exists; Archidekt’s own card status/tag is the source of truth.
- The initial supplied deck URL was not directly retrievable through the browsing environment, so the tool must make authenticated requests from the user’s local machine.
- Archidekt’s API is undocumented and subject to change; the importer should isolate endpoint and response-shape assumptions behind a small client layer.
- The likely first interface is a CLI, with an MCP adapter so an AI assistant can invoke the importer later.

## Constraints

- **Privacy**: Use an exported cookie file; never require or persist the Archidekt password.
- **Security**: Cookie files must be ignored by Git, permissions should be checked where practical, and secrets must not appear in logs.
- **Compatibility**: Run locally with a supported Python version and standard HTTP tooling; avoid dependence on the browsing connector.
- **Reliability**: Treat Archidekt API details as unstable and provide clear diagnostics when the service changes.
- **Scope**: Keep v1 read-only and focused on the missing-card report.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Standalone local project | Keeps account/session data under the user's control | — Pending |
| Cookie-based authentication | User can export a session without storing a password | — Pending |
| Archidekt status tags as inventory source | No separate collection exists | — Pending |
| CLI-first with an MCP-compatible interface | Easy to test manually and useful to an AI assistant | — Pending |
| Read-only v1 | Minimizes risk while validating the buy-list workflow | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `$gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. “What This Is” still accurate? → Update if drifted

**After each milestone** (via `$gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-08-23 after initial questioning*
