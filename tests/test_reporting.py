from archidekt_missing_cards.aggregation import CardIssue, MissingCard, MissingCardContribution
from archidekt_missing_cards.reporting import format_missing_report


def test_missing_report_uses_single_space_and_single_face_separator() -> None:
    report = format_missing_report(
        (MissingCard("Sink into Stupor // Soporific Springs", 1, ()),),
        (),
    )
    assert "1 Sink into Stupor / Soporific Springs" in report
    assert "\t" not in report


def test_missing_report_includes_issue_provenance() -> None:
    issue = CardIssue(
        "Arcane Signet",
        (MissingCardContribution("1", "Missing Deck", 1),),
        (MissingCardContribution("2", "Have Deck", 1),),
        (MissingCardContribution("3", "Getting Deck", 1),),
    )
    report = format_missing_report((), (issue,))
    assert "don't have: Missing Deck (1)" in report
    assert "have: Have Deck (1)" in report
    assert "getting: Getting Deck (1)" in report
