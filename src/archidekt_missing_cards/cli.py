from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import CliConfig
from .client import ArchidektClient
from .aggregation import aggregate_missing_cards
from .cookies import cookie_metadata, load_netscape_cookies
from .errors import AppError, UnsupportedCookieFormatError
from .models import ImportResult
from .permissions import check_cookie_file_permissions


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="archidekt-missing-cards")
    subparsers = parser.add_subparsers(dest="command", required=True)
    status = subparsers.add_parser("status", help="validate a cookie export locally")
    status.add_argument("--cookie-file", required=True, type=Path, metavar="PATH")
    status.add_argument("--format", choices=("netscape",), default="netscape", dest="cookie_format")
    status.add_argument("--verbose", action="store_true")
    importer = subparsers.add_parser("import", help="import all account-visible decks")
    importer.add_argument("--cookie-file", required=True, type=Path, metavar="PATH")
    importer.add_argument("--format", choices=("netscape",), default="netscape", dest="cookie_format")
    importer.add_argument("--base-url", default="https://archidekt.com", help=argparse.SUPPRESS)
    importer.add_argument("--owner-username", default="jhonattlima@gmail.com", help="Archidekt profile username or email")
    importer.add_argument("--verbose", action="store_true")
    missing = subparsers.add_parser("missing", help="import decks and print the deduplicated missing-card list")
    missing.add_argument("--cookie-file", required=True, type=Path, metavar="PATH")
    missing.add_argument("--format", choices=("netscape",), default="netscape", dest="cookie_format")
    missing.add_argument("--owner-username", default="jhonattlima@gmail.com", help="Archidekt profile username or email")
    missing.add_argument("--output", type=Path, metavar="PATH", help="write the report to a local text file")
    missing.add_argument("--verbose", action="store_true")
    return parser


def run_status(config: CliConfig) -> int:
    if config.cookie_format != "netscape":
        raise UnsupportedCookieFormatError(f"Unsupported cookie format: {config.cookie_format}")
    warning = check_cookie_file_permissions(config.cookie_file)
    if warning:
        print(warning, file=sys.stderr)
    jar = load_netscape_cookies(config.cookie_file)
    metadata = cookie_metadata(jar)
    print(f"Cookie format: {config.cookie_format}")
    print(f"Cookies loaded: {metadata['count']}")
    print("Domains: " + ", ".join(metadata["domains"]))
    print("Remote session validity is checked when the authenticated import command runs.")
    if config.verbose:
        print(f"Cookie file: {config.cookie_file}")
    return 0


def run_import(config: CliConfig, client_factory=ArchidektClient) -> int:
    if config.cookie_format != "netscape":
        raise UnsupportedCookieFormatError(f"Unsupported cookie format: {config.cookie_format}")
    warning = check_cookie_file_permissions(config.cookie_file)
    if warning:
        print(warning, file=sys.stderr)
    cookies = load_netscape_cookies(config.cookie_file)
    result: ImportResult = client_factory(cookies, base_url=config.base_url, owner_username=config.owner_username).import_account()
    print(f"Decks imported: {len(result.decks)}")
    print(f"Deck failures: {len(result.failures)}")
    print(f"Requests made: {result.request_count}")
    for failure in result.failures:
        print(f"Failure [{failure.stage}/{failure.category}] {failure.deck_id} {failure.deck_name}: {failure.message}", file=sys.stderr)
    for warning in result.warnings:
        print(f"Warning: {warning}", file=sys.stderr)
    if config.verbose:
        print(f"Import complete: {result.complete}")
    return 0 if result.complete else 4


def run_missing(config: CliConfig, output: Path | None = None, client_factory=ArchidektClient) -> int:
    if config.cookie_format != "netscape":
        raise UnsupportedCookieFormatError(f"Unsupported cookie format: {config.cookie_format}")
    cookies = load_netscape_cookies(config.cookie_file)
    result: ImportResult = client_factory(cookies, base_url=config.base_url, owner_username=config.owner_username).import_account()
    cards = aggregate_missing_cards(result.decks)
    lines = [f"Missing cards: {len(cards)} unique / {sum(card.quantity for card in cards)} copies", "", "Quantity\tCard"]
    lines.extend(f"{card.quantity}\t{card.name}" for card in cards)
    report = "\n".join(lines) + "\n"
    if output is None:
        print(report, end="")
    else:
        output.write_text(report, encoding="utf-8")
        print(f"Report written: {output}")
    return 0 if result.complete else 4


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "status":
            return run_status(CliConfig(args.cookie_file, args.cookie_format, args.verbose))
        if args.command == "import":
            return run_import(CliConfig(args.cookie_file, args.cookie_format, args.verbose, args.base_url, args.owner_username))
        if args.command == "missing":
            return run_missing(CliConfig(args.cookie_file, args.cookie_format, args.verbose, "https://archidekt.com", args.owner_username), args.output)
        parser.error("a command is required")
    except AppError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return exc.exit_code
    return 2
