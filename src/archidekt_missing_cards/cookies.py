from __future__ import annotations

from http.cookiejar import Cookie, CookieJar
from pathlib import Path

from .errors import (
    CookieFileEmptyError,
    CookieFileMalformedError,
    CookieFileMissingError,
    CookieFileUnreadableError,
)


def _cookie_from_fields(fields: list[str], line_number: int) -> Cookie:
    if len(fields) != 7:
        raise CookieFileMalformedError(
            f"Malformed Netscape cookie row at line {line_number}; export the cookies again."
        )
    domain, include_subdomains, path, secure, expires, name, value = fields
    if not domain or not path or not name:
        raise CookieFileMalformedError(
            f"Malformed Netscape cookie row at line {line_number}; export the cookies again."
        )
    try:
        expires_value = int(expires) if expires else None
    except ValueError as exc:
        raise CookieFileMalformedError(
            f"Invalid cookie expiry at line {line_number}; export the cookies again."
        ) from exc
    return Cookie(
        version=0,
        name=name,
        value=value,
        port=None,
        port_specified=False,
        domain=domain,
        domain_specified=domain.startswith("."),
        domain_initial_dot=domain.startswith("."),
        path=path,
        path_specified=True,
        secure=secure.upper() == "TRUE",
        expires=expires_value,
        discard=expires_value is None,
        comment=None,
        comment_url=None,
        rest={"HttpOnly": None} if include_subdomains.upper() == "TRUE" else {},
        rfc2109=False,
    )


def load_netscape_cookies(path: Path) -> CookieJar:
    """Load a Netscape export into memory without writing or logging values."""
    path = Path(path)
    if not path.exists():
        raise CookieFileMissingError(f"Cookie file not found: {path}")
    if not path.is_file():
        raise CookieFileUnreadableError(f"Cookie path is not a file: {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise CookieFileUnreadableError(
            f"Cookie file cannot be read: {path}; check its permissions and encoding."
        ) from exc
    jar = CookieJar()
    parsed = 0
    for line_number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        cookie = _cookie_from_fields(line.split("\t"), line_number)
        jar.set_cookie(cookie)
        parsed += 1
    if parsed == 0:
        raise CookieFileEmptyError(
            f"Cookie file contains no cookies: {path}; export the cookies again."
        )
    return jar


def cookie_metadata(jar: CookieJar) -> dict[str, object]:
    cookies = list(jar)
    return {"count": len(cookies), "domains": sorted({cookie.domain for cookie in cookies})}
