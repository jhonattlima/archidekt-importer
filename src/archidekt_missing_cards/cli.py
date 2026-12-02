from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .config import CliConfig
from .client import ArchidektClient
from .aggregation import aggregate_missing_cards, find_card_issues, find_event_ready_decks, locate_getting_cards
from .cache import default_cache_path, load_cache, save_cache
from .cookies import cookie_metadata, load_netscape_cookies
from .errors import AppError, UnsupportedCookieFormatError
from .models import ImportResult
from .permissions import check_cookie_file_permissions
from .reporting import format_issue, format_missing_report
from .pricing import LigaMagicPriceClient, PricePolicy, default_price_cache_path, load_price_cache, save_price_cache, save_price_csv


DEFAULT_OWNER_USERNAME = os.environ.get("ARCHIDEKT_OWNER_USERNAME", "")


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
    importer.add_argument("--owner-username", default=DEFAULT_OWNER_USERNAME, help="Archidekt profile username or email")
    importer.add_argument("--cache-file", type=Path, help="sanitized normalized-data cache path")
    importer.add_argument("--refresh", action="store_true", help="refresh the cache from Archidekt")
    importer.add_argument("--include-deck-id", action="append", default=[], help="also import an explicitly shared/unlisted deck ID")
    importer.add_argument("--verbose", action="store_true")
    missing = subparsers.add_parser("missing", help="import decks and print the deduplicated missing-card list")
    missing.add_argument("--cookie-file", required=True, type=Path, metavar="PATH")
    missing.add_argument("--format", choices=("netscape",), default="netscape", dest="cookie_format")
    missing.add_argument("--owner-username", default=DEFAULT_OWNER_USERNAME, help="Archidekt profile username or email")
    missing.add_argument("--output", type=Path, metavar="PATH", help="write the report to a local text file")
    missing.add_argument("--cache-file", type=Path, help="sanitized normalized-data cache path")
    missing.add_argument("--refresh", action="store_true", help="refresh the cache from Archidekt")
    missing.add_argument("--include-deck-id", action="append", default=[], help="also import an explicitly shared/unlisted deck ID")
    updater = subparsers.add_parser("update-cache", help="refresh the normalized local cache from Archidekt")
    updater.add_argument("--cookie-file", required=True, type=Path, metavar="PATH")
    updater.add_argument("--owner-username", default=DEFAULT_OWNER_USERNAME, help="Archidekt profile username or email")
    updater.add_argument("--cache-file", type=Path, help="sanitized normalized-data cache path")
    updater.add_argument("--include-deck-id", action="append", default=[], help="also import an explicitly shared/unlisted deck ID")
    issues = subparsers.add_parser("issues", help="show contradictory Have/Getting and missing tags")
    issues.add_argument("--cookie-file", required=True, type=Path, metavar="PATH")
    issues.add_argument("--owner-username", default=DEFAULT_OWNER_USERNAME, help="Archidekt profile username or email")
    issues.add_argument("--cache-file", type=Path, help="sanitized normalized-data cache path")
    issues.add_argument("--refresh", action="store_true", help="refresh the cache from Archidekt")
    issues.add_argument("--include-deck-id", action="append", default=[], help="also import an explicitly shared/unlisted deck ID")
    locate = subparsers.add_parser("locate", help="find other decks containing cards marked Getting in a selected deck")
    locate.add_argument("--cookie-file", required=True, type=Path, metavar="PATH")
    locate.add_argument("--deck-id", help="selected deck ID")
    locate.add_argument("--deck-name", help="selected deck name")
    locate.add_argument("--owner-username", default=DEFAULT_OWNER_USERNAME, help="Archidekt profile username or email")
    locate.add_argument("--cache-file", type=Path, help="sanitized normalized-data cache path")
    locate.add_argument("--refresh", action="store_true", help="refresh the cache from Archidekt")
    locate.add_argument("--include-deck-id", action="append", default=[], help="also import an explicitly shared/unlisted deck ID")
    ready = subparsers.add_parser("event-ready", help="list decks whose cards are all available as green Have copies")
    ready.add_argument("--cookie-file", required=True, type=Path, metavar="PATH")
    ready.add_argument("--owner-username", default=DEFAULT_OWNER_USERNAME, help="Archidekt profile username or email")
    ready.add_argument("--cache-file", type=Path, help="sanitized normalized-data cache path")
    ready.add_argument("--refresh", action="store_true", help="refresh the cache from Archidekt")
    ready.add_argument("--include-deck-id", action="append", default=[], help="also import an explicitly shared/unlisted deck ID")
    prices = subparsers.add_parser("prices", help="look up and cache minimum LigaMagic prices for missing cards")
    prices.add_argument("--owner-username", default=DEFAULT_OWNER_USERNAME, help="Archidekt profile used for the local cache")
    prices.add_argument("--cache-file", type=Path, help="sanitized Archidekt cache path")
    prices.add_argument("--price-cache-file", type=Path, help="local price cache path")
    prices.add_argument("--max-cards", type=int, default=100, help="maximum new cards to query in this run")
    prices.add_argument("--refresh", action="store_true", help="query cards again even when already in the price cache")
    prices.add_argument("--csv-output", type=Path, help="export all requested cards and cached prices to CSV")
    prices.add_argument("--extra-card", action="append", default=[], help="also price a card not currently in the Archidekt missing list")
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


def _get_import_result(config: CliConfig, cache_file: Path | None, refresh: bool, include_deck_ids=(), client_factory=ArchidektClient) -> ImportResult:
    cache_file = cache_file or default_cache_path(config.owner_username)
    if cache_file.exists() and not refresh:
        try:
            return load_cache(cache_file, config.owner_username)
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
            pass
    cookies = load_netscape_cookies(config.cookie_file)
    result = client_factory(cookies, base_url=config.base_url, owner_username=config.owner_username, include_deck_ids=tuple(include_deck_ids)).import_account()
    if result.complete:
        save_cache(cache_file, result, config.owner_username)
    return result


def run_import(config: CliConfig, cache_file: Path | None = None, refresh: bool = False, include_deck_ids=(), client_factory=ArchidektClient) -> int:
    if config.cookie_format != "netscape":
        raise UnsupportedCookieFormatError(f"Unsupported cookie format: {config.cookie_format}")
    warning = check_cookie_file_permissions(config.cookie_file)
    if warning:
        print(warning, file=sys.stderr)
    result = _get_import_result(config, cache_file, refresh, include_deck_ids, client_factory)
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


def run_missing(config: CliConfig, output: Path | None = None, cache_file: Path | None = None, refresh: bool = False, include_deck_ids=(), client_factory=ArchidektClient) -> int:
    if config.cookie_format != "netscape":
        raise UnsupportedCookieFormatError(f"Unsupported cookie format: {config.cookie_format}")
    result = _get_import_result(config, cache_file, refresh, include_deck_ids, client_factory)
    issues = find_card_issues(result.decks)
    cards = aggregate_missing_cards(result.decks)
    report = format_missing_report(cards, issues)
    if output is None:
        print(report, end="")
    else:
        output.write_text(report, encoding="utf-8")
        print(f"Report written: {output}")
    return 0 if result.complete else 4


def run_update_cache(config: CliConfig, cache_file: Path | None = None, include_deck_ids=(), client_factory=ArchidektClient) -> int:
    result = _get_import_result(config, cache_file, True, include_deck_ids, client_factory)
    print(f"Cache updated: {len(result.decks)} decks")
    return 0 if result.complete else 4


def run_issues(config: CliConfig, cache_file: Path | None = None, refresh: bool = False, include_deck_ids=(), client_factory=ArchidektClient) -> int:
    result = _get_import_result(config, cache_file, refresh, include_deck_ids, client_factory)
    issues = find_card_issues(result.decks)
    print(f"Issues: {len(issues)} cards")
    for issue in issues:
        print("\n".join(format_issue(issue)))
    return 0 if result.complete else 4


def run_locate(config: CliConfig, deck_id: str | None, deck_name: str | None, cache_file: Path | None = None, refresh: bool = False, include_deck_ids=(), client_factory=ArchidektClient) -> int:
    result = _get_import_result(config, cache_file, refresh, include_deck_ids, client_factory)
    selected = [deck for deck in result.decks if (deck_id and deck.deck_id == deck_id) or (deck_name and deck.name == deck_name)]
    if len(selected) != 1:
        print("Select one deck with --deck-id or --deck-name:", file=sys.stderr)
        for deck in result.decks:
            print(f"  {deck.deck_id}\t{deck.name}", file=sys.stderr)
        return 2
    locations = locate_getting_cards(selected[0], result.decks)
    print(f"Deck: {selected[0].name}")
    print(f"Getting cards: {len(locations)}")
    for location in locations:
        print(f"{location.name} ({location.needed_quantity})")
        if location.source_decks:
            print("  source decks: " + ", ".join(f"{source.deck_name} ({source.quantity})" for source in location.source_decks))
        else:
            print("  source decks: not found")
    return 0 if result.complete else 4


def run_event_ready(config: CliConfig, cache_file: Path | None = None, refresh: bool = False, include_deck_ids=(), client_factory=ArchidektClient) -> int:
    result = _get_import_result(config, cache_file, refresh, include_deck_ids, client_factory)
    ready = find_event_ready_decks(result.decks)
    print(f"Event-ready decks: {len(ready)}")
    for deck in ready:
        print(f"{deck.deck_id}\t{deck.name}")
    return 0 if result.complete else 4


def run_prices(owner_username: str, cache_file: Path | None, price_cache_file: Path | None, max_cards: int, refresh: bool, csv_output: Path | None = None, extra_cards=()) -> int:
    result = load_cache(cache_file or default_cache_path(owner_username), owner_username)
    issues = find_card_issues(result.decks)
    cards = aggregate_missing_cards(result.decks)
    issue_names = {issue.name for issue in issues}
    names = list(dict.fromkeys([card.name for card in cards if card.name not in issue_names] + list(extra_cards)))
    price_path = price_cache_file or default_price_cache_path(owner_username)
    cached = {} if refresh or not price_path.exists() else load_price_cache(price_path)
    policy = PricePolicy(max_cards_per_run=max_cards)
    update = LigaMagicPriceClient(policy=policy).update(names, cached)
    save_price_cache(price_path, update.prices)
    by_name = {price.card_name: price for price in update.prices}
    if csv_output:
        save_price_csv(csv_output, by_name, names)
    for name in names:
        price = by_name.get(name)
        if price:
            edition = f" [{price.edition}]" if price.edition else ""
            store = f" — {price.store_name}" if price.store_name else ""
            print(f"{price.minimum:.2f}\t{name}{edition}{store}")
    if update.stopped_reason:
        print(f"Price update stopped: {update.stopped_reason}", file=sys.stderr)
        return 4
    print(f"Price cache updated: {len(update.prices)} cards", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "status":
            return run_status(CliConfig(args.cookie_file, args.cookie_format, args.verbose))
        if args.command == "import":
            return run_import(CliConfig(args.cookie_file, args.cookie_format, args.verbose, args.base_url, args.owner_username), args.cache_file, args.refresh, args.include_deck_id)
        if args.command == "missing":
            return run_missing(CliConfig(args.cookie_file, args.cookie_format, args.verbose, "https://archidekt.com", args.owner_username), args.output, args.cache_file, args.refresh, args.include_deck_id)
        if args.command == "update-cache":
            return run_update_cache(CliConfig(args.cookie_file, "netscape", False, "https://archidekt.com", args.owner_username), args.cache_file, args.include_deck_id)
        if args.command == "issues":
            return run_issues(CliConfig(args.cookie_file, "netscape", False, "https://archidekt.com", args.owner_username), args.cache_file, args.refresh, args.include_deck_id)
        if args.command == "locate":
            return run_locate(CliConfig(args.cookie_file, "netscape", False, "https://archidekt.com", args.owner_username), args.deck_id, args.deck_name, args.cache_file, args.refresh, args.include_deck_id)
        if args.command == "event-ready":
            return run_event_ready(CliConfig(args.cookie_file, "netscape", False, "https://archidekt.com", args.owner_username), args.cache_file, args.refresh, args.include_deck_id)
        if args.command == "prices":
            return run_prices(args.owner_username, args.cache_file, args.price_cache_file, args.max_cards, args.refresh, args.csv_output, args.extra_card)
        parser.error("a command is required")
    except AppError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return exc.exit_code
    return 2
