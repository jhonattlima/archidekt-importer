from pathlib import Path

from archidekt_missing_cards.cookies import cookie_metadata, load_netscape_cookies


FIXTURE = Path(__file__).parent / "fixtures" / "sample-cookies.txt"


def test_loads_cookie_metadata_without_exposing_value() -> None:
    jar = load_netscape_cookies(FIXTURE)
    assert cookie_metadata(jar) == {"count": 1, "domains": [".archidekt.com"]}
    cookie = next(iter(jar))
    assert cookie.name == "session"
    assert cookie.path == "/"
