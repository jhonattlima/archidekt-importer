# Roadmap: Archidekt Missing Cards

## Overview

The project moves from a secure local session setup to reliable Archidekt account import, then missing-card aggregation and a usable report. Each phase leaves a testable vertical slice and keeps future deck-analysis work outside the v1 boundary.

## Phases

- [x] **Phase 1: Secure Local Foundation** - Create the Python CLI, cookie loading, configuration, and safe error/logging foundations. (completed 2026-08-23)
- [x] **Phase 2: Archidekt Account Import** - Retrieve all authenticated decks and their card/status data with resilient parsing. (completed 2026-08-23)
- [x] **Phase 3: Missing-Card Aggregation** - Detect “Don’t Have” cards and aggregate quantities with deck provenance. (completed 2026-08-23)
- [ ] **Phase 4: Buy-List Reporting** - Deliver readable and JSON reports, documentation, and end-to-end verification.

## Phase Details

### Phase 1: Secure Local Foundation

**Goal**: A user can install and invoke the local app with a cookie path without exposing session data.
**Depends on**: Nothing (first phase)
**Requirements**: [AUTH-01, AUTH-02, AUTH-03, AUTH-04]
**Success Criteria** (what must be TRUE):

  1. User can run the CLI with an exported cookie file path.
  2. Valid and invalid cookie files produce distinct, actionable outcomes.
  3. Cookie values never appear in logs, errors, reports, or tracked files.

**Plans**: 2/2 plans complete

Plans:

- [x] 01-01-PLAN.md
- [x] 01-02-PLAN.md

**Wave 1**

- [x] 01-01: Scaffold Python package, CLI configuration, and secure cookie loader.

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 01-02: Add error model, redaction rules, fixtures, and foundation tests.

### Phase 2: Archidekt Account Import

**Goal**: The app can retrieve and normalize all decks and cards visible to the authenticated account.
**Depends on**: Phase 1
**Requirements**: [DECK-01, DECK-02, DECK-03, DECK-04]
**Success Criteria** (what must be TRUE):

  1. User can request all account decks without entering deck URLs one by one.
  2. Pagination or equivalent continuation is handled until the account result set is complete.
  3. Each imported deck exposes normalized identity, name, and card records.
  4. A failed deck is reported with its identity and reason while other decks remain inspectable.

**Plans**: 3/3 plans executed

Plans:

- [x] 02-01-PLAN.md
- [x] 02-02-PLAN.md
- [x] 02-03-PLAN.md

**Wave 1**

- [x] 02-01: Implement Archidekt HTTP client, endpoint strategy, pagination, and retries.

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 02-02: Implement response normalization with representative API fixtures and tests.

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 02-03: Add the authenticated import CLI command and partial-import reporting.

### Phase 3: Missing-Card Aggregation

**Goal**: The normalized deck data becomes an accurate deduplicated missing-card inventory.
**Depends on**: Phase 2
**Requirements**: [CARD-01, CARD-02, CARD-03, CARD-04]
**Success Criteria** (what must be TRUE):

  1. Cards marked “Don’t Have” are included and owned cards are excluded.
  2. Duplicate requirements across decks are summed correctly.
  3. Each missing card lists the decks and quantities that contribute to its total.
  4. The final collection contains only cards with a positive missing quantity.

**Plans**: 2/2 plans complete

Plans:

- [x] 03-01-PLAN.md
- [x] 03-02-PLAN.md

- [x] 03-01: Implement status interpretation and card identity/quantity aggregation.
- [x] 03-02: Add edge-case fixtures and aggregation tests for duplicates, categories, and missing fields.

### Phase 4: Buy-List Reporting

**Goal**: The user can run the app and receive a practical buy list in text or JSON.
**Depends on**: Phase 3
**Requirements**: [REPORT-01, REPORT-02, REPORT-03, REPORT-04]
**Success Criteria** (what must be TRUE):

  1. A default command prints a readable sorted missing-card list with quantities and source decks.
  2. A JSON option emits stable machine-readable data.
  3. Network, authentication, and schema failures return useful messages and nonzero exit codes.
  4. README documentation explains installation, cookie export, invocation, and safe handling.

**Plans**: 2 plans

Plans:

- [ ] 04-01: Implement text/JSON reports, CLI exit behavior, and end-to-end command flow.
- [ ] 04-02: Write setup/privacy documentation and run verification against fixtures and the supplied deck workflow.

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Secure Local Foundation | 2/2 | Complete   | 2026-08-23 |
| 2. Archidekt Account Import | 3/3 | Complete | 2026-08-23 |
| 3. Missing-Card Aggregation | 2/2 | Complete   | 2026-08-23 |
| 4. Buy-List Reporting | 0/2 | Not started | - |
