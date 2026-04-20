from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

from stock_analysis_assistant.analysis import analyze_prices
from stock_analysis_assistant.cli import main
from stock_analysis_assistant.config import load_config
from stock_analysis_assistant.data import PriceBar, load_prices_from_csv


def build_price_series() -> list[PriceBar]:
    prices = [
        100.0, 101.5, 103.0, 104.2, 105.1,
        105.8, 106.4, 107.0, 108.2, 109.1,
        110.3, 111.8, 113.2, 112.4, 114.5,
        115.1, 116.4, 117.0, 118.5, 119.2,
        120.8, 121.4, 122.1, 123.6, 124.2,
    ]
    return [PriceBar(date=date(2024, 1, index + 1), close=price) for index, price in enumerate(prices)]


class StockAnalysisAssistantTests(unittest.TestCase):
    def test_load_config_overrides_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / 'assistant.properties'
            config_path.write_text(
                'default_symbol = MSFT\n'
                'lookback_days = 45\n'
                'data_source = csv\n'
                'symbol_suffix = .us\n',
                encoding='utf-8',
            )
            config = load_config(config_path)

        self.assertEqual(config.default_symbol, 'MSFT')
        self.assertEqual(config.lookback_days, 45)
        self.assertEqual(config.data_source, 'csv')
        self.assertEqual(config.symbol_suffix, '.us')

    def test_load_prices_from_csv_and_analyze(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / 'prices.csv'
            csv_path.write_text(
                'Date,Close\n'
                '2024-01-01,100\n'
                '2024-01-02,102\n'
                '2024-01-03,101\n'
                '2024-01-04,105\n'
                '2024-01-05,108\n',
                encoding='utf-8',
            )
            prices = load_prices_from_csv(csv_path)

        result = analyze_prices('demo', prices, lookback_days=5)
        self.assertEqual(result.points_analyzed, 5)
        self.assertAlmostEqual(result.latest_close, 108.0)
        self.assertAlmostEqual(result.period_return_pct, 8.0)
        self.assertIsNotNone(result.sma_5)

    def test_analyze_prices_classifies_bullish_trend(self) -> None:
        result = analyze_prices('AAPL', build_price_series(), lookback_days=25)

        self.assertEqual(result.trend, 'bullish but overbought')
        self.assertEqual(result.risk_level, 'low')
        self.assertIn('AAPL looks bullish but overbought', result.summary)

    def test_cli_outputs_json_for_csv_input(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / 'prices.csv'
            csv_path.write_text(
                'Date,Close\n'
                '2024-01-01,100\n'
                '2024-01-02,101\n'
                '2024-01-03,102\n'
                '2024-01-04,103\n'
                '2024-01-05,104\n',
                encoding='utf-8',
            )
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                exit_code = main(['--csv', str(csv_path), '--symbol', 'demo', '--lookback-days', '5', '--json'])

        payload = json.loads(buffer.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload['symbol'], 'DEMO')
        self.assertEqual(payload['points_analyzed'], 5)


if __name__ == '__main__':
    unittest.main()
