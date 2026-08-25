class AppError(Exception):
    """A safe, user-facing application error."""

    exit_code = 3


class CookieFileError(AppError):
    """The cookie file cannot be read or parsed."""


class CookieFileMissingError(CookieFileError):
    pass


class CookieFileUnreadableError(CookieFileError):
    pass


class CookieFileMalformedError(CookieFileError):
    pass


class CookieFileEmptyError(CookieFileError):
    pass


class UnsupportedCookieFormatError(AppError):
    pass


class ArchidektError(AppError):
    """Safe base error for remote Archidekt operations."""


class ArchidektAuthError(ArchidektError):
    pass


class ArchidektNetworkError(ArchidektError):
    pass


class ArchidektRateLimitError(ArchidektNetworkError):
    pass


class ArchidektSchemaError(ArchidektError):
    pass


class LigaPriceError(AppError):
    """Safe base error for LigaMagic price lookups."""


class LigaPriceBlockedError(LigaPriceError):
    pass


class LigaPriceNetworkError(LigaPriceError):
    pass


class LigaPriceSchemaError(LigaPriceError):
    pass
