from archidekt_missing_cards.redaction import redact_cookie_header, redact_secret


def test_cookie_header_redacts_every_value() -> None:
    output = redact_cookie_header("session=SECRET_SENTINEL; other=value")
    assert "SECRET_SENTINEL" not in output
    assert "value" not in output
    assert "[REDACTED]" in output


def test_secret_redaction_handles_sensitive_labels() -> None:
    output = redact_secret("Authorization: Bearer SECRET_SENTINEL")
    assert "SECRET_SENTINEL" not in output
    assert "[REDACTED]" in output
