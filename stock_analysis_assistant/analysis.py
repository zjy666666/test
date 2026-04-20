from __future__ import annotations

from dataclasses import asdict, dataclass
from math import sqrt
from statistics import stdev

from .data import PriceBar


@dataclass(slots=True)
class AnalysisResult:
    symbol: str
    points_analyzed: int
    latest_close: float
    one_day_change_pct: float | None
    period_return_pct: float
    sma_5: float | None
    sma_20: float | None
    volatility_20_pct: float | None
    rsi_14: float | None
    trend: str
    risk_level: str
    summary: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _moving_average(values: list[float], window: int) -> float | None:
    if len(values) < window:
        return None
    segment = values[-window:]
    return sum(segment) / window


def _daily_returns(values: list[float]) -> list[float]:
    returns: list[float] = []
    for previous, current in zip(values, values[1:]):
        if previous == 0:
            continue
        returns.append((current - previous) / previous)
    return returns


def _rsi(values: list[float], window: int = 14) -> float | None:
    if len(values) <= window:
        return None
    deltas = [current - previous for previous, current in zip(values, values[1:])]
    recent = deltas[-window:]
    gains = [delta for delta in recent if delta > 0]
    losses = [-delta for delta in recent if delta < 0]
    average_gain = sum(gains) / window
    average_loss = sum(losses) / window
    if average_loss == 0:
        return 100.0 if average_gain > 0 else 50.0
    relative_strength = average_gain / average_loss
    return 100 - (100 / (1 + relative_strength))


def _risk_label(volatility_20_pct: float | None) -> str:
    if volatility_20_pct is None:
        return "unknown"
    if volatility_20_pct < 20:
        return "low"
    if volatility_20_pct < 35:
        return "moderate"
    return "high"


def _trend_label(latest_close: float, sma_5: float | None, sma_20: float | None, rsi_14: float | None) -> str:
    if sma_5 is None or sma_20 is None:
        return "insufficient data"
    if latest_close > sma_5 > sma_20:
        if rsi_14 is not None and rsi_14 >= 70:
            return "bullish but overbought"
        return "bullish"
    if latest_close < sma_5 < sma_20:
        if rsi_14 is not None and rsi_14 <= 30:
            return "bearish but oversold"
        return "bearish"
    return "neutral"


def analyze_prices(symbol: str, price_bars: list[PriceBar], lookback_days: int = 90) -> AnalysisResult:
    if len(price_bars) < 2:
        raise ValueError("At least two price points are required for analysis.")

    trimmed_bars = price_bars[-lookback_days:]
    closes = [bar.close for bar in trimmed_bars]
    latest_close = closes[-1]
    previous_close = closes[-2]
    one_day_change_pct = ((latest_close - previous_close) / previous_close) * 100 if previous_close else None
    period_return_pct = ((latest_close - closes[0]) / closes[0]) * 100 if closes[0] else 0.0

    sma_5 = _moving_average(closes, 5)
    sma_20 = _moving_average(closes, 20)

    recent_returns = _daily_returns(closes[-21:])
    volatility_20_pct = stdev(recent_returns) * sqrt(252) * 100 if len(recent_returns) >= 2 else None
    rsi_14 = _rsi(closes, 14)
    trend = _trend_label(latest_close, sma_5, sma_20, rsi_14)
    risk_level = _risk_label(volatility_20_pct)

    qualifiers: list[str] = [f"{symbol.upper()} looks {trend}"]
    if one_day_change_pct is not None:
        qualifiers.append(f"1-day move {one_day_change_pct:+.2f}%")
    qualifiers.append(f"period return {period_return_pct:+.2f}%")
    if volatility_20_pct is not None:
        qualifiers.append(f"20-day annualized volatility {volatility_20_pct:.2f}% ({risk_level} risk)")
    if rsi_14 is not None:
        qualifiers.append(f"RSI 14 at {rsi_14:.1f}")

    return AnalysisResult(
        symbol=symbol.upper(),
        points_analyzed=len(trimmed_bars),
        latest_close=latest_close,
        one_day_change_pct=one_day_change_pct,
        period_return_pct=period_return_pct,
        sma_5=sma_5,
        sma_20=sma_20,
        volatility_20_pct=volatility_20_pct,
        rsi_14=rsi_14,
        trend=trend,
        risk_level=risk_level,
        summary='; '.join(qualifiers),
    )
