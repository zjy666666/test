# Stock Analysis Assistant

A lightweight Python CLI that analyzes a stock from either a local CSV file or recent daily pricing fetched from the public Stooq endpoint.

## Features

- Reads defaults from `config-client-dev.properties`
- Loads daily prices from a CSV with `Date` and `Close` columns
- Optionally fetches price history for a symbol such as `AAPL` or `MSFT`
- Calculates practical indicators:
  - 1-day percentage move
  - period return across the selected lookback window
  - 5-day and 20-day simple moving averages
  - 20-day annualized volatility
  - 14-day RSI
- Produces a concise text summary or JSON output
- Includes a clear informational-only disclaimer

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
stock-analysis-assistant --symbol AAPL
```

## Usage

### Analyze a public symbol

```bash
stock-analysis-assistant --symbol AAPL
```

### Analyze prices from a CSV

```bash
stock-analysis-assistant --csv ./prices.csv --symbol NVDA --lookback-days 60
```

### Get JSON output

```bash
stock-analysis-assistant --symbol MSFT --json
```

## CSV format

Use a CSV file that includes at least these columns:

```csv
Date,Close
2024-01-02,185.64
2024-01-03,184.25
```

## Configuration

Defaults are loaded from `config-client-dev.properties`.

Supported properties:

- `default_symbol`
- `lookback_days`
- `data_source`
- `symbol_suffix`

## Tests

```bash
python3 -m unittest discover -s tests
```

## Notes

- Stooq data availability depends on the symbol and exchange suffix.
- This assistant is for informational purposes only and is not financial advice.
