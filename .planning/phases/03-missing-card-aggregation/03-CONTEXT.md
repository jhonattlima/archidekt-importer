# Phase 3: Missing-Card Aggregation - Context

## Objective

Turn normalized Archidekt decks into a deduplicated missing-card inventory while retaining per-deck provenance.

## Decisions

- Treat explicit `Don't Have`, `dont have`, `not owned`, and equivalent normalized markers as missing.
- Treat unknown status as not missing; this avoids silently converting ambiguous inventory data into purchases.
- Aggregate by normalized card name so different printings of the same card produce one practical buy-list entry.
- Preserve each contributing deck and quantity in the result.
- Ignore zero and negative quantities.
- Keep aggregation pure and in memory; reporting belongs to Phase 4.
