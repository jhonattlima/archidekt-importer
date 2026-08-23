from __future__ import annotations

import re


def redact_secret(value: object) -> str:
    text = str(value)
    text = re.sub(r"(?i)(cookie\s*[:=]\s*|authorization\s*[:=]\s*)[^;\n]+", r"\1[REDACTED]", text)
    text = re.sub(r"(?i)((?:session|token|password|secret)\s*[=:]\s*)[^;\s,]+", r"\1[REDACTED]", text)
    return text


def redact_cookie_header(value: str) -> str:
    parts = []
    for part in value.split(";"):
        name, separator, _secret = part.partition("=")
        parts.append(f"{name}{separator}[REDACTED]" if separator else part)
    return ";".join(parts)
