from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from io import StringIO
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


@dataclass(frozen=True, slots=True)
class PriceBar:
    date: date
    close: float


class DataFetchError(RuntimeError):
    """Raised when market data cannot be loaded."""


def _normalize_symbol(symbol: str, suffix: str = ".us") -> str:
    cleaned = symbol.strip().lower()
    if not cleaned:
        raise DataFetchError("A stock symbol is required.")
    if "." in cleaned or not suffix:
        return cleaned
    return f"{cleaned}{suffix.lower()}"


def _parse_csv_text(csv_text: str) -> list[PriceBar]:
    reader = csv.DictReader(StringIO(csv_text))
    rows: list[PriceBar] = []
    for row in reader:
        date_value = row.get("Date") or row.get("date")
        close_value = row.get("Close") or row.get("close")
        if not date_value or not close_value:
            continue
        try:
            rows.append(PriceBar(date=date.fromisoformat(date_value), close=float(close_value)))
        except ValueError:
            continue
    if not rows:
        raise DataFetchError("No usable price rows were found in the CSV data.")
    rows.sort(key=lambda item: item.date)
    return rows


def load_prices_from_csv(path: str | Path) -> list[PriceBar]:
    file_path = Path(path)
    return _parse_csv_text(file_path.read_text(encoding="utf-8"))


def fetch_stooq_history(symbol: str, suffix: str = ".us", timeout: int = 10) -> list[PriceBar]:
    normalized_symbol = _normalize_symbol(symbol, suffix=suffix)
    url = f"https://stooq.com/q/d/l/?s={normalized_symbol}&i=d"
    try:
        with urlopen(url, timeout=timeout) as response:
            payload = response.read().decode("utf-8")
    except URLError as exc:
        raise DataFetchError(f"Unable to fetch price data for {symbol}: {exc}") from exc

    if "No data" in payload or payload.strip() == "":
        raise DataFetchError(f"No market data returned for {symbol}.")

    return _parse_csv_text(payload)
