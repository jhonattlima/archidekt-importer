# Phase 3: Missing-Card Aggregation - Context

## Objective

Turn normalized Archidekt decks into a deduplicated missing-card inventory while retaining per-deck provenance.

## Decisions

- Treat Archidekt color tags as authoritative: `#37D67A` means Have, `#2CCCE4` means Getting (already owned elsewhere), and `#F47373` means Do Not Have.
- Exclude the gray `#656565` Default tag because it means the card has not been classified yet.
- Retain legacy text status/tag recognition when no color tag is present.
- Treat unknown status as not missing; this avoids silently converting ambiguous inventory data into purchases.
- Aggregate by normalized card name so different printings of the same card produce one practical buy-list entry.
- Preserve each contributing deck and quantity in the result.
- Ignore zero and negative quantities.
- Keep aggregation pure and in memory; reporting belongs to Phase 4.
