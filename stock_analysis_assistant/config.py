from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class AssistantConfig:
    default_symbol: str = "AAPL"
    lookback_days: int = 90
    data_source: str = "stooq"
    symbol_suffix: str = ".us"


def load_config(path: str | Path) -> AssistantConfig:
    config = AssistantConfig()
    file_path = Path(path)
    if not file_path.exists():
        return config

    for raw_line in file_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("!"):
            continue
        if "=" not in line:
            continue
        key, value = (item.strip() for item in line.split("=", 1))
        if key == "default_symbol":
            config.default_symbol = value or config.default_symbol
        elif key == "lookback_days":
            try:
                config.lookback_days = max(2, int(value))
            except ValueError:
                continue
        elif key == "data_source":
            config.data_source = value or config.data_source
        elif key == "symbol_suffix":
            config.symbol_suffix = value

    return config
