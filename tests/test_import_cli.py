from pathlib import Path

from archidekt_missing_cards.cli import run_import
from archidekt_missing_cards.config import CliConfig
from archidekt_missing_cards.models import DeckRecord, ImportFailure, ImportResult


FIXTURE = Path(__file__).parent / "fixtures" / "sample-cookies.txt"


class FakeClient:
    def __init__(self, cookies, base_url, owner_username, include_deck_ids):
        self.cookies = cookies
        self.base_url = base_url
        self.owner_username = owner_username
        self.include_deck_ids = include_deck_ids

    def import_account(self):
        return ImportResult(
            decks=(DeckRecord("1", "Good", ()),),
            failures=(ImportFailure("2", "Broken", "cards", "network", "temporary failure"),),
            request_count=3,
        )


def test_import_reports_partial_result_without_cookie_value(capsys, tmp_path) -> None:
    result = run_import(CliConfig(FIXTURE), cache_file=tmp_path / "cache.json", refresh=True, client_factory=FakeClient)
    captured = capsys.readouterr()
    assert result == 4
    assert "Decks imported: 1" in captured.out
    assert "Deck failures: 1" in captured.out
    assert "Failure [cards/network] 2 Broken" in captured.err
    assert "SECRET_SENTINEL" not in captured.out + captured.err
