from __future__ import annotations

from collections.abc import Iterable

from .aggregation import CardIssue, MissingCard


def display_card_name(name: str) -> str:
    """Return the stable, human-readable name used in text reports."""
    return name.replace(" // ", " / ")


def _deck_sources(label: str, sources: Iterable) -> list[str]:
    source_list = list(sources)
    if not source_list:
        return []
    return [f"  {label}: " + ", ".join(f"{source.deck_name} ({source.quantity})" for source in source_list)]


def format_issue(issue: CardIssue) -> list[str]:
    lines = [display_card_name(issue.name)]
    lines.extend(_deck_sources("don't have", issue.missing_decks))
    lines.extend(_deck_sources("have", issue.have_decks))
    lines.extend(_deck_sources("getting", issue.getting_decks))
    return lines


def format_missing_report(cards: Iterable[MissingCard], issues: Iterable[CardIssue]) -> str:
    cards = tuple(cards)
    issues = tuple(issues)
    lines = [f"Missing cards: {len(cards)} unique / {sum(card.quantity for card in cards)} copies", ""]
    lines.extend(f"{card.quantity} {display_card_name(card.name)}" for card in cards)
    if issues:
        lines.extend(["", "Excluded due to cross-deck issues:"])
        for issue in issues:
            lines.extend(format_issue(issue))
    return "\n".join(lines) + "\n"
