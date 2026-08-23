from http.cookiejar import CookieJar
from typing import Protocol


class ArchidektClient(Protocol):
    """Future authenticated Archidekt client boundary."""

    def __init__(self, cookies: CookieJar) -> None:  # pragma: no cover
        ...
