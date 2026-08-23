from pathlib import Path

from archidekt_missing_cards.cli import main


def test_missing_file_returns_cookie_error(capsys) -> None:
    assert main(["status", "--cookie-file", "missing.cookies.txt"]) == 3
    assert "not found" in capsys.readouterr().err


def test_empty_file_returns_cookie_error(tmp_path: Path, capsys) -> None:
    path = tmp_path / "empty.cookies.txt"
    path.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    assert main(["status", "--cookie-file", str(path)]) == 3
    assert "no cookies" in capsys.readouterr().err


def test_malformed_file_returns_cookie_error(tmp_path: Path, capsys) -> None:
    path = tmp_path / "bad.cookies.txt"
    path.write_text("bad row\n", encoding="utf-8")
    assert main(["status", "--cookie-file", str(path)]) == 3
    assert "Malformed" in capsys.readouterr().err
