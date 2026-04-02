#!/usr/bin/env python3
"""Simple crypto scanner using CoinGecko public API.

Usage:
  python scanner.py --config config.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import requests

COINGECKO_MARKETS_URL = "https://api.coingecko.com/api/v3/coins/markets"


def load_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def fetch_market_data(vs_currency: str, per_page: int = 100) -> list[dict[str, Any]]:
    params = {
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": per_page,
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "24h",
    }
    response = requests.get(COINGECKO_MARKETS_URL, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


def scan(data: list[dict[str, Any]], min_change_24h: float, max_rank: int) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for coin in data:
        rank = coin.get("market_cap_rank") or 999999
        change = coin.get("price_change_percentage_24h")
        if change is None:
            continue
        if rank <= max_rank and change >= min_change_24h:
            results.append(coin)
    return results


def format_row(coin: dict[str, Any], currency: str) -> str:
    symbol = str(coin.get("symbol", "")).upper()
    name = coin.get("name", "")
    price = coin.get("current_price", 0)
    change = coin.get("price_change_percentage_24h", 0)
    rank = coin.get("market_cap_rank", "-")
    return f"#{rank:<4} {symbol:<8} {name:<18} {price:>12.4f} {currency.upper()}   {change:>7.2f}%"


def main() -> int:
    parser = argparse.ArgumentParser(description="Crypto scanner")
    parser.add_argument("--config", default="config.json", help="Path to config JSON")
    args = parser.parse_args()

    config = load_config(Path(args.config))
    currency = config.get("vs_currency", "usd")
    min_change = float(config.get("min_change_24h", 5.0))
    max_rank = int(config.get("max_market_cap_rank", 100))
    per_page = int(config.get("per_page", 100))

    try:
        data = fetch_market_data(currency, per_page=per_page)
        matches = scan(data, min_change_24h=min_change, max_rank=max_rank)
    except requests.RequestException as exc:
        print(f"Network/API error: {exc}", file=sys.stderr)
        return 1

    print("=" * 78)
    print(f"Crypto Scanner | currency={currency.upper()} | min_change_24h={min_change}% | max_rank={max_rank}")
    print("=" * 78)

    if not matches:
        print("No assets matched the configured filters.")
        return 0

    for coin in matches:
        print(format_row(coin, currency))

    print("-" * 78)
    print(f"Matches: {len(matches)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
