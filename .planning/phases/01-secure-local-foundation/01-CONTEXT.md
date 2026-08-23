# Phase 1: Secure Local Foundation - Context

**Gathered:** 2026-08-23
**Status:** Ready for planning

<domain>
## Phase Boundary

Establish the secure local Python CLI foundation for supplying an Archidekt browser cookie. This phase validates and holds the cookie in memory, provides safe command behavior and errors, and prepares an interface for later authenticated requests. It does not contact Archidekt or implement deck/card parsing.

</domain>

<decisions>
## Implementation Decisions

### Cookie Input
- **D-01:** Support the common Netscape browser-export format first; keep the parser isolated so JSON/browser-specific formats can be added later — **Reversibility:** reversible — the file parser is an internal boundary and can gain format adapters without changing the importer contract.
- **D-02:** Require an explicit `--cookie-file` path for v1 rather than silently searching for a cookie — **Reversibility:** reversible — a default path can be added later without changing existing invocations.
- **D-03:** Keep cookie values in an in-memory cookie jar only; do not copy or persist them — **Reversibility:** costly — relaxing this would change the security and privacy contract across logging, configuration, and storage behavior.

### CLI Foundation
- **D-04:** Include a harmless validation/status command so the foundation is useful before network import is implemented — **Reversibility:** reversible — later commands can reuse the same loader and status output.
- **D-05:** Keep output concise by default and reserve diagnostic detail for an explicit verbose/debug mode; both modes must redact cookie values and headers.

### File Safety and Errors
- **D-06:** Warn when a cookie file is broadly readable on platforms where permissions are inspectable, but do not block execution solely because of permissions — **Reversibility:** reversible — strict enforcement can be added after observing cross-platform behavior.
- **D-07:** Use typed, actionable errors for missing, unreadable, malformed, and empty cookie files, with nonzero CLI exit codes and remediation guidance.
- **D-08:** Add Git ignore rules for runtime cookie exports, local config, caches, and generated reports; safe test fixtures may be tracked explicitly.

### the agent's Discretion
- Choose the supported Python version and packaging approach appropriate for a small local CLI.
- Choose the exact command name, module layout, test framework, and wording of safe redaction messages.
- Choose whether permission warnings are emitted only in verbose mode or always, provided they never reveal cookie contents.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project scope
- `.planning/PROJECT.md` — product context, privacy constraints, and deferred scope.
- `.planning/REQUIREMENTS.md` — Phase 1 authentication and privacy requirements AUTH-01 through AUTH-04.
- `.planning/ROADMAP.md` — Phase 1 goal and success criteria.

### Technical research
- `.planning/phases/01-secure-local-foundation/RESEARCH.md` — phase-specific cookie loading and safety recommendations.
- `.planning/research/SUMMARY.md` — project-level Archidekt API and architecture findings.

No external specs or user-referenced ADRs were provided; requirements and decisions above are authoritative.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- No application source exists yet; the repository is a greenfield standalone project.

### Established Patterns
- GSD planning artifacts and Git are the only existing project conventions.

### Integration Points
- The future Archidekt HTTP client should consume the cookie-jar boundary created in this phase.
- Future CLI import/report commands should reuse the same configuration and typed-error boundaries.

</code_context>

<specifics>
## Specific Ideas

- The user's workflow is local: export a cookie, run the app, and later retrieve all decks and missing cards.
- The user explicitly prefers the agent to choose sensible defaults when an implementation choice is not important to the outcome.

</specifics>

<deferred>
## Deferred Ideas

- JSON and other browser-specific cookie export formats — consider after the common format works.
- Deck analysis, price lookup, and purchase automation — belong to later roadmap phases/milestones.

</deferred>

---

*Phase: 1-Secure Local Foundation*
*Context gathered: 2026-08-23*
