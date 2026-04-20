from __future__ import annotations

import argparse
import json
from typing import Sequence

from .analysis import analyze_prices
from .config import load_config
from .data import DataFetchError, fetch_stooq_history, load_prices_from_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stock-analysis-assistant",
        description="Analyze a stock from a CSV file or public Stooq price history.",
    )
    parser.add_argument("--symbol", help="Ticker symbol to analyze, for example AAPL or MSFT.")
    parser.add_argument("--csv", help="Path to a CSV file with Date and Close columns.")
    parser.add_argument(
        "--config",
        default="config-client-dev.properties",
        help="Path to the properties file used for defaults.",
    )
    parser.add_argument("--lookback-days", type=int, help="Number of recent trading days to analyze.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    return parser


def _format_text(result: dict[str, object]) -> str:
    lines = [
        f"Symbol: {result['symbol']}",
        f"Latest close: {result['latest_close']:.2f}",
        f"Trend: {result['trend']}",
        f"Risk level: {result['risk_level']}",
        f"Points analyzed: {result['points_analyzed']}",
    ]
    if result.get('one_day_change_pct') is not None:
        lines.append(f"1-day change: {result['one_day_change_pct']:+.2f}%")
    lines.extend(
        [
            f"Period return: {result['period_return_pct']:+.2f}%",
            f"SMA 5: {result['sma_5']:.2f}" if result.get('sma_5') is not None else "SMA 5: n/a",
            f"SMA 20: {result['sma_20']:.2f}" if result.get('sma_20') is not None else "SMA 20: n/a",
            (
                f"Volatility 20: {result['volatility_20_pct']:.2f}%"
                if result.get('volatility_20_pct') is not None
                else "Volatility 20: n/a"
            ),
            f"RSI 14: {result['rsi_14']:.2f}" if result.get('rsi_14') is not None else "RSI 14: n/a",
            f"Summary: {result['summary']}",
            "Disclaimer: This tool is informational only and is not financial advice.",
        ]
    )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = load_config(args.config)
    lookback_days = args.lookback_days or config.lookback_days

    try:
        if args.csv:
            price_bars = load_prices_from_csv(args.csv)
            symbol = args.symbol or config.default_symbol
        else:
            symbol = args.symbol or config.default_symbol
            price_bars = fetch_stooq_history(symbol, suffix=config.symbol_suffix)
        result = analyze_prices(symbol=symbol, price_bars=price_bars, lookback_days=lookback_days)
    except (DataFetchError, OSError, ValueError) as exc:
        parser.exit(1, f"Error: {exc}\n")

    payload = result.to_dict()
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(_format_text(payload))
    return 0
