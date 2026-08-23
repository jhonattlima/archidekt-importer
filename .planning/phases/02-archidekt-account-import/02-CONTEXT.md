# Phase 2: Archidekt Account Import - Context

**Gathered:** 2026-08-23
**Status:** Ready for planning

<domain>
## Phase Boundary

Use the Phase 1 in-memory cookie jar to retrieve every deck visible to the authenticated Archidekt account and the card/status data belonging to each deck. Normalize the changing external response shapes into stable internal deck/card records and preserve partial failures. Do not aggregate missing cards or produce the final buy list yet; those belong to Phases 3 and 4.

</domain>

<decisions>
## Implementation Decisions

### Deck Scope
- **D-01:** Import every deck visible to the authenticated account, including private and unlisted decks, rather than filtering by format, activity, folder, or Commander status — **Reversibility:** reversible — later CLI filters can narrow an already complete import.
- **D-02:** Preserve deck identity, name, visibility where available, and source URL/ID so later reports can explain where each card came from.

### API Strategy
- **D-03:** Use an API-first client with endpoint and response parsing isolated behind the existing `ArchidektClient` boundary; begin with authenticated deck-list and per-deck card endpoints suggested by current Archidekt behavior — **Reversibility:** costly — endpoint assumptions are centralized, but changing the primary transport later may require fixture and retry updates.
- **D-04:** Support a small, explicit fallback sequence for known endpoint variants or embedded page data only when the primary API route fails in a recognizable way; do not add browser automation or headless login in this phase.
- **D-05:** Follow pagination/continuation until all account-visible decks are collected, with a safety limit and duplicate-ID protection against malformed or looping responses.
- **D-06:** Use bounded timeouts, limited retries for transient network/server failures, and no retry for authentication or schema errors unless the response indicates a safe retry.

### Partial Failures
- **D-07:** Return successful normalized decks even when individual deck/card requests fail; include a structured failure record with deck ID/name, stage, category, and safe remediation detail.
- **D-08:** Treat authentication failure, account-level deck-list failure, and invalid top-level response shape as run-level failures because no trustworthy complete import can be claimed.
- **D-09:** Do not silently substitute an empty card list for a failed card request.

### Storage and Safety
- **D-10:** Keep imported and raw response data in memory for the default run; do not persist authenticated raw responses or cookies.
- **D-11:** If a cache boundary is needed for retries, make it opt-in and store only sanitized normalized deck/card data without headers, cookies, or raw account payloads. The default remains cache-disabled to avoid stale inventory data.
- **D-12:** Expose import results as a typed result object containing decks, failures, request counts, and warnings so Phase 3 can consume it without reparsing CLI text.

### the agent's Discretion
- Choose the exact endpoint order, HTTP implementation, retry/backoff values, pagination parameter names, and schema adapters based on fixtures and observed responses.
- Choose normalized field names and immutable/mutable record types while preserving deck/card identity and status/tag fields needed by Phase 3.
- Choose whether the initial import command writes a temporary debug fixture only under an explicit developer flag, provided secrets are excluded.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project and requirements
- `.planning/PROJECT.md` — product scope, privacy constraints, and read-only boundary.
- `.planning/REQUIREMENTS.md` — DECK-01 through DECK-04 acceptance requirements.
- `.planning/ROADMAP.md` — Phase 2 goal and success criteria.
- `.planning/phases/01-secure-local-foundation/01-CONTEXT.md` — locked cookie and error boundary decisions from Phase 1.

### Existing implementation and research
- `src/archidekt_missing_cards/cookies.py` — in-memory cookie loader contract.
- `src/archidekt_missing_cards/client.py` — future Archidekt client integration point.
- `.planning/research/SUMMARY.md` — Archidekt API uncertainty and architecture guidance.
- `.planning/phases/01-secure-local-foundation/RESEARCH.md` — security and HTTP boundary guidance.

No external API specification is authoritative; Archidekt routes and response shapes must be treated as observed, fixture-backed integration assumptions.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `load_netscape_cookies` returns an in-memory `CookieJar` and never persists values.
- `ArchidektClient` in `src/archidekt_missing_cards/client.py` is the intended client boundary, currently a protocol placeholder.
- `AppError` and cookie-specific errors provide the safe CLI error family.

### Established Patterns
- Standard-library-first Python package with `src/` layout.
- CLI uses typed configuration and integer exit codes.
- Tests use pytest and fixture files; secrets are represented only by local test sentinels.

### Integration Points
- Phase 2 extends the client boundary and adds normalized import/result types.
- Later phases consume typed import results rather than HTTP payloads or CLI output.
- `status` remains a local validation command; import should become a separate explicit command.

</code_context>

<specifics>
## Specific Ideas

- The user wants all decks they have, not a manually selected deck URL list.
- The user prefers sensible defaults and delegated implementation choices when tradeoffs are not central to the outcome.
- The first supplied deck URL is useful as a manual smoke-test target once authenticated import exists, but Phase 2 must operate at account scope.

</specifics>

<deferred>
## Deferred Ideas

- Deck format/activity filters — add only if all-deck import proves too broad.
- Browser automation/headless login — not needed while exported cookies work.
- Persistent sanitized cache and offline retry workflow — optional future enhancement if repeated imports are slow or unreliable.
- Missing-card aggregation and final buy-list rendering — Phases 3 and 4.

</deferred>

---

*Phase: 2-Archidekt Account Import*
*Context gathered: 2026-08-23*
