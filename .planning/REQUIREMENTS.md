# Requirements: Archidekt Missing Cards

**Defined:** 2026-08-23
**Core Value:** The user can run one command and get an accurate buy list from their Archidekt decks.

## v1 Requirements

### Authentication and Privacy

- [x] **AUTH-01**: User can provide an exported Archidekt cookie file to the local app.
- [x] **AUTH-02**: App does not require or persist the user's Archidekt password.
- [x] **AUTH-03**: App rejects missing, unreadable, or expired sessions with a useful remediation message.
- [x] **AUTH-04**: Cookie files and cookie values are excluded from Git, logs, and normal report output.

### Deck Import

- [x] **DECK-01**: App retrieves all decks visible to the authenticated user.
- [x] **DECK-02**: App handles pagination or equivalent multi-request deck retrieval.
- [x] **DECK-03**: App retrieves the card/status data for each imported deck.
- [x] **DECK-04**: App reports partial failures with the affected deck and reason instead of silently dropping it.

### Missing-Card Detection

- [x] **CARD-01**: App recognizes Archidekt’s “Don’t Have” status/tag as not owned.
- [x] **CARD-02**: App aggregates the required quantity of each missing card across all decks.
- [x] **CARD-03**: App retains the decks and per-deck quantities contributing to each aggregate.
- [x] **CARD-04**: App distinguishes cards with zero missing quantity from the final buy list.

### Reporting and Operation

- [ ] **REPORT-01**: App outputs a readable buy list containing card name and total quantity.
- [ ] **REPORT-02**: App can emit machine-readable JSON for future integrations.
- [ ] **REPORT-03**: App provides actionable errors for network failures, authentication failures, and unexpected Archidekt responses.
- [ ] **REPORT-04**: App documents local setup, cookie export, invocation, and privacy precautions.

## v2 Requirements

### Analysis

- **ANAL-01**: User can analyze deck composition, curve, colors, and strategic roles.
- **ANAL-02**: User can compare decks and identify overlapping missing cards.

### Purchasing

- **BUY-01**: Report includes price estimates and purchase links.
- **BUY-02**: User can export the buy list to a shopping-list format.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Hosted service | Cookie and account data should remain local in v1 |
| Password login | User will provide an exported session cookie |
| Archidekt writes | The first version is read-only |
| Deck analysis | Deferred until the missing-card workflow is validated |
| Price/purchase automation | Not required to produce the initial buy list |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| AUTH-01 | Phase 1 | Complete |
| AUTH-02 | Phase 1 | Complete |
| AUTH-03 | Phase 1 | Complete |
| AUTH-04 | Phase 1 | Complete |
| DECK-01 | Phase 2 | Complete |
| DECK-02 | Phase 2 | Complete |
| DECK-03 | Phase 2 | Complete |
| DECK-04 | Phase 2 | Complete |
| CARD-01 | Phase 3 | Complete |
| CARD-02 | Phase 3 | Complete |
| CARD-03 | Phase 3 | Complete |
| CARD-04 | Phase 3 | Complete |
| REPORT-01 | Phase 4 | Pending |
| REPORT-02 | Phase 4 | Pending |
| REPORT-03 | Phase 4 | Pending |
| REPORT-04 | Phase 4 | Pending |

**Coverage:**

- v1 requirements: 16 total
- Mapped to phases: 16
- Unmapped: 0 ✓

---
*Requirements defined: 2026-08-23*
*Last updated: 2026-08-23 after initial project definition*
