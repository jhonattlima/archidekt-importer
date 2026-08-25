from __future__ import annotations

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


@dataclass(frozen=True)
class PriceUpdate:
    prices: tuple[CardPrice, ...]
    skipped: tuple[str, ...] = ()
    stopped_reason: str | None = None


class LigaMagicPriceClient:
    """Conservative, sequential reader for public LigaMagic card pages."""

    _cards_pattern = re.compile(r"var\s+cards_editions\s*=\s*(\[.*?\]);", re.S)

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
        url = f"https://www.ligamagic.com.br/?view=cards/card&card={quote(card_name)}"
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
        match = self._cards_pattern.search(response.text)
        if not match:
            raise LigaPriceSchemaError(f"LigaMagic page for {card_name!r} did not contain card price data.")
        try:
            editions = json.loads(match.group(1))
        except json.JSONDecodeError as exc:
            raise LigaPriceSchemaError(f"LigaMagic returned invalid card price data for {card_name!r}.") from exc
        candidates = []
        for edition in editions:
            price_data = edition.get("price")
            normal = price_data[0] if isinstance(price_data, list) and price_data else None
            if isinstance(price_data, dict):
                normal = price_data.get("0") or price_data.get(0)
            if not isinstance(normal, dict) or not normal.get("p"):
                continue
            try:
                values = tuple(float(str(normal.get(key, "0")).replace(",", ".")) for key in ("p", "m", "g"))
            except (TypeError, ValueError):
                continue
            if values[0] > 0:
                candidates.append((values, edition))
        if not candidates:
            raise LigaPriceSchemaError(f"No price was found for {card_name!r}.")
        values, edition = min(candidates, key=lambda item: item[0][0])
        return CardPrice(
            card_name=card_name,
            minimum=values[0], average=values[1], maximum=values[2],
            edition=edition.get("code"), collector_number=edition.get("num"),
            fetched_at=datetime.now(timezone.utc).isoformat(),
        )

    def update(self, card_names: list[str], cached: dict[str, CardPrice] | None = None) -> PriceUpdate:
        cached = cached or {}
        unique = list(dict.fromkeys(card_names))
        if len(unique) > self.policy.max_cards_per_run:
            unique = unique[:self.policy.max_cards_per_run]
        prices = dict(cached)
        skipped = []
        for name in unique:
            if name in prices:
                skipped.append(name)
                continue
            try:
                prices[name] = self.fetch_card(name)
            except LigaPriceBlockedError as exc:
                return PriceUpdate(tuple(prices.values()), tuple(skipped), str(exc))
            except LigaPriceNetworkError as exc:
                return PriceUpdate(tuple(prices.values()), tuple(skipped), str(exc))
            except LigaPriceSchemaError as exc:
                skipped.append(name)
                return PriceUpdate(tuple(prices.values()), tuple(skipped), str(exc))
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
