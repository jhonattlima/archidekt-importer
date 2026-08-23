from pathlib import Path

from archidekt_missing_cards.cli import main


FIXTURE = Path(__file__).parent / "fixtures" / "sample-cookies.txt"


def test_status_reports_safe_metadata(capsys) -> None:
    assert main(["status", "--cookie-file", str(FIXTURE)]) == 0
    output = capsys.readouterr().out
    assert "Cookies loaded: 1" in output
    assert ".archidekt.com" in output
    assert "SECRET_SENTINEL" not in output
