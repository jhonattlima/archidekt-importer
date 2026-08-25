from __future__ import annotations

import csv
import json
import random
import re
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import quote

import requests

from .errors import LigaPriceBlockedError, LigaPriceNetworkError, LigaPriceSchemaError


@dataclass(frozen=True)
class PricePolicy:
    min_delay: float = 2.0
    max_delay: float = 5.0
    timeout: float = 30.0
    max_cards_per_run: int = 100


@dataclass(frozen=True)
class CardPrice:
    card_name: str
    minimum: float
    average: float
    maximum: float
    edition: str | None = None
    collector_number: str | None = None
    fetched_at: str = ""
    store_name: str | None = None
    language: str | None = None
    quality: str | None = None


@dataclass(frozen=True)
class PriceUpdate:
    prices: tuple[CardPrice, ...]
    skipped: tuple[str, ...] = ()
    stopped_reason: str | None = None


class LigaMagicPriceClient:
    """Conservative, sequential reader for public LigaMagic card pages."""

    _cards_pattern = re.compile(r"var\s+cards_editions\s*=\s*(\[.*?\]);", re.S)
    _stock_pattern = re.compile(r"var\s+cards_stock\s*=\s*(\[.*?\]);", re.S)
    _stores_pattern = re.compile(r"var\s+cards_stores\s*=\s*(\{.*?\});", re.S)
    _style_pattern = re.compile(r"<style>(.*?)</style>", re.S)
    allowed_languages = frozenset({"2", "8"})  # English and Portuguese
    excluded_qualities = frozenset({"5", "6"})  # Heavily Played and Damaged
    # The LigaMagic price sprite's stable coordinates for digits. The CSS class
    # names and image URL rotate, but the sprite layout uses these coordinates.
    _sprite_digits = {
        (232, 65): "5", (272, 65): "7", (344, 23): "0", (496, 2): "5",
        (512, 23): "6", (160, 2): "1", (320, 2): "9", (480, 44): "2",
        (8, 65): "8", (216, 44): "4", (72, 44): "6", (96, 2): "5",
        (480, 2): "0", (160, 65): "8", (448, 65): "6", (104, 2): "7",
        (304, 44): "3", (48, 44): "4", (192, 44): "1",
    }

    def __init__(self, policy: PricePolicy | None = None, *, session=None, sleeper=time.sleep, randomizer=random.uniform):
        self.policy = policy or PricePolicy()
        self.session = session or requests.Session()
        self.sleeper = sleeper
        self.randomizer = randomizer
        self.session.headers.update({
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9",
            "User-Agent": "archidekt-missing-cards/0.1 (price refresh; contact local user)",
        })

    def fetch_card(self, card_name: str) -> CardPrice:
        self.sleeper(self.randomizer(self.policy.min_delay, self.policy.max_delay))
        # LigaMagic indexes double-faced cards by their front face, while
        # Archidekt keeps both faces in the display name.
        lookup_name = card_name.split(" // ", 1)[0]
        url = f"https://www.ligamagic.com.br/?view=cards/card&card={quote(lookup_name)}"
        try:
            response = self.session.get(url, timeout=self.policy.timeout)
        except requests.RequestException as exc:
            raise LigaPriceNetworkError("LigaMagic price request failed; try again later.") from exc
        if response.status_code in (403, 429):
            retry_after = self._retry_after(response.headers.get("Retry-After"))
            detail = f" retry after {retry_after:.0f}s" if retry_after is not None else ""
            raise LigaPriceBlockedError(f"LigaMagic returned HTTP {response.status_code}; price update stopped.{detail}")
        if response.status_code >= 400:
            raise LigaPriceNetworkError(f"LigaMagic returned HTTP {response.status_code}; price update stopped.")
        editions_match = self._cards_pattern.search(response.text)
        stock_match = self._stock_pattern.search(response.text)
        if not editions_match or not stock_match:
            raise LigaPriceSchemaError(f"LigaMagic page for {card_name!r} did not contain filtered card price data.")
        try:
            editions = json.loads(editions_match.group(1))
            stock = json.loads(stock_match.group(1))
            stores = json.loads(self._stores_pattern.search(response.text).group(1)) if self._stores_pattern.search(response.text) else {}
        except json.JSONDecodeError as exc:
            raise LigaPriceSchemaError(f"LigaMagic returned invalid card price data for {card_name!r}.") from exc
        editions_by_id = {str(edition.get("id")): edition for edition in editions}
        eligible = []
        for listing in stock:
            # sellType 1 is a store listing; the aggregate extension price also
            # represents store offers, not auctions or marketplace lots.
            if str(listing.get("sellType")) != "1":
                continue
            try:
                language = str(listing["idioma"])
                quality = str(listing["qualid"])
                value = listing.get("precoFinal") or listing.get("preco")
                if value is None and listing.get("precoCss"):
                    value = self._decode_price_css(listing["precoCss"], response.text)
                price = float(str(value).replace(",", "."))
            except (TypeError, ValueError):
                continue
            if language in self.allowed_languages and quality not in self.excluded_qualities and price > 0:
                eligible.append((price, listing, editions_by_id.get(str(listing.get("idEdicao")))))
        if not eligible:
            raise LigaPriceSchemaError(f"No eligible Portuguese/English non-HP/D price was found for {card_name!r}.")
        values = [item[0] for item in eligible]
        minimum, listing, edition = min(eligible, key=lambda item: item[0])
        store = stores.get(str(listing.get("lj_id")), {})
        return CardPrice(
            card_name=card_name, minimum=minimum,
            average=sum(values) / len(values), maximum=max(values),
            edition=edition.get("code") if edition else None,
            collector_number=(edition or {}).get("num"),
            fetched_at=datetime.now(timezone.utc).isoformat(),
            store_name=store.get("lj_name"), language=listing.get("idioma"), quality=listing.get("qualid"),
        )

    @classmethod
    def _decode_price_css(cls, css: str, html: str) -> str:
        styles = " ".join(cls._style_pattern.findall(html))
        positions = {
            match.group(1): (abs(int(match.group(2))), abs(int(match.group(3))))
            for match in re.finditer(r"\.([A-Za-z0-9]+)\{background-position:([-0-9]+)px ([-0-9]+)px;", styles)
        }
        decoded = []
        for group in css.split(";"):
            if group == "V":
                decoded.append(".")
                continue
            digit = next((cls._sprite_digits.get(positions.get(token)) for token in group.split() if cls._sprite_digits.get(positions.get(token))), None)
            if digit is None:
                raise ValueError("LigaMagic price sprite digit is unknown")
            decoded.append(digit)
        return "".join(decoded)

    def update(self, card_names: list[str], cached: dict[str, CardPrice] | None = None) -> PriceUpdate:
        cached = cached or {}
        unique = list(dict.fromkeys(card_names))
        prices = dict(cached)
        skipped = []
        fetched = 0
        for name in unique:
            if name in prices:
                skipped.append(name)
                continue
            if fetched >= self.policy.max_cards_per_run:
                break
            try:
                prices[name] = self.fetch_card(name)
                fetched += 1
            except LigaPriceBlockedError as exc:
                return PriceUpdate(tuple(prices.values()), tuple(skipped), str(exc))
            except LigaPriceNetworkError as exc:
                return PriceUpdate(tuple(prices.values()), tuple(skipped), str(exc))
            except LigaPriceSchemaError as exc:
                skipped.append(name)
                continue
        return PriceUpdate(tuple(prices.values()), tuple(skipped))

    @staticmethod
    def _retry_after(value: str | None) -> float | None:
        if not value:
            return None
        try:
            return max(0.0, float(value))
        except ValueError:
            try:
                retry_at = parsedate_to_datetime(value)
                return max(0.0, (retry_at - datetime.now(retry_at.tzinfo)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                return None


def default_price_cache_path(owner_username: str) -> Path:
    safe_name = "".join(char if char.isalnum() else "_" for char in owner_username).strip("_") or "profile"
    return Path.home() / ".cache" / "archidekt-missing-cards" / f"{safe_name}-prices.json"


def load_price_cache(path: Path) -> dict[str, CardPrice]:
    payload = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    return {name: CardPrice(**value) for name, value in payload.get("prices", {}).items()}


def save_price_cache(path: Path, prices: tuple[CardPrice, ...]) -> None:
    path = Path(path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"schema_version": 1, "updated_at": datetime.now(timezone.utc).isoformat(), "prices": {price.card_name: asdict(price) for price in prices}}
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def save_price_csv(path: Path, prices: dict[str, CardPrice], card_names: list[str]) -> None:
    """Export requested cards, including rows whose price was unavailable."""
    path = Path(path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    fields = ["card_name", "minimum_brl", "average_brl", "maximum_brl", "edition", "collector_number", "store_name", "language", "quality", "fetched_at", "lookup_status"]
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for name in card_names:
            price = prices.get(name)
            writer.writerow({
                "card_name": name,
                "minimum_brl": f"{price.minimum:.2f}" if price else "",
                "average_brl": f"{price.average:.2f}" if price else "",
                "maximum_brl": f"{price.maximum:.2f}" if price else "",
                "edition": price.edition if price else "",
                "collector_number": price.collector_number if price else "",
                "store_name": price.store_name if price else "",
                "language": price.language if price else "",
                "quality": price.quality if price else "",
                "fetched_at": price.fetched_at if price else "",
                "lookup_status": "found" if price else "pending",
            })
    temporary.replace(path)
