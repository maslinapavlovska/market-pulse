"""
Fetches price data for all tracked assets
- Crypto: CoinGecko (free, no API key)
- Stocks/Commodities: Stooq (free, no API key)
"""

import requests
from datetime import datetime, timedelta
from typing import Dict, Any
import io
import csv

from config import ASSETS


def fetch_stooq_price(symbol: str) -> Dict[str, Any]:
    """Fetch a single price from Stooq"""
    url = f"https://stooq.com/q/l/?s={symbol}&f=sd2t2ohlcv&h&e=csv"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        reader = csv.DictReader(io.StringIO(response.text))
        row = next(reader, None)
        if row and row.get("Close") and row["Close"] != "N/D":
            return {
                "open": float(row["Open"]) if row.get("Open") and row["Open"] != "N/D" else None,
                "high": float(row["High"]) if row.get("High") and row["High"] != "N/D" else None,
                "low": float(row["Low"]) if row.get("Low") and row["Low"] != "N/D" else None,
                "close": float(row["Close"]),
                "date": row.get("Date", ""),
            }
    except Exception as e:
        print(f"  Error fetching {symbol}: {e}")
    return None


def fetch_crypto_prices() -> Dict[str, Dict[str, Any]]:
    """Fetch crypto prices from CoinGecko"""
    
    ids = [asset["coingecko_id"] for asset in ASSETS["crypto"].values()]
    ids_param = ",".join(ids)
    
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": ids_param,
        "vs_currencies": "usd",
        "include_24hr_change": "true",
        "include_last_updated_at": "true",
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        print(f"Error fetching crypto prices: {e}")
        return {}
    
    results = {}
    for key, asset in ASSETS["crypto"].items():
        cg_id = asset["coingecko_id"]
        if cg_id in data:
            price_data = data[cg_id]
            current_price = price_data.get("usd", 0)
            change_24h = price_data.get("usd_24h_change", 0)
            
            # Calculate previous price from change percentage
            if change_24h != 0:
                previous_price = current_price / (1 + change_24h / 100)
            else:
                previous_price = current_price
            
            results[key] = {
                "name": asset["name"],
                "symbol": asset["symbol"],
                "current_price": current_price,
                "previous_price": previous_price,
                "change_percent": change_24h,
                "change_absolute": current_price - previous_price,
            }
    
    return results


def fetch_stock_prices() -> Dict[str, Dict[str, Any]]:
    """Fetch stock prices from Stooq"""

    results = {}

    for symbol, stock in ASSETS["stocks"].items():
        stooq_symbol = stock.get("stooq", f"{symbol}.US")
        data = fetch_stooq_price(stooq_symbol)

        if data and data.get("close") and data.get("open"):
            current_price = data["close"]
            previous_price = data["open"]  # Use open as previous (intraday change)
            change = current_price - previous_price
            change_percent = (change / previous_price) * 100 if previous_price else 0

            results[symbol] = {
                "name": stock["name"],
                "symbol": symbol,
                "current_price": current_price,
                "previous_price": previous_price,
                "change_percent": change_percent,
                "change_absolute": change,
            }

    return results


def fetch_commodity_prices() -> Dict[str, Dict[str, Any]]:
    """Fetch commodity prices from Stooq"""

    results = {}

    for key, commodity in ASSETS["commodities"].items():
        stooq_symbol = commodity["symbol"]
        data = fetch_stooq_price(stooq_symbol)

        if data and data.get("close") and data.get("open"):
            current_price = data["close"]
            previous_price = data["open"]
            change = current_price - previous_price
            change_percent = (change / previous_price) * 100 if previous_price else 0

            results[key] = {
                "name": commodity["name"],
                "symbol": commodity.get("display", commodity["symbol"]),
                "current_price": current_price,
                "previous_price": previous_price,
                "change_percent": change_percent,
                "change_absolute": change,
            }

    return results


def fetch_all_prices() -> Dict[str, Dict[str, Any]]:
    """Fetch all prices and combine into one dict"""
    
    all_prices = {}
    
    print("Fetching crypto prices...")
    all_prices.update(fetch_crypto_prices())
    
    print("Fetching stock prices...")
    all_prices.update(fetch_stock_prices())
    
    print("Fetching commodity prices...")
    all_prices.update(fetch_commodity_prices())
    
    return all_prices


if __name__ == "__main__":
    # Test the price fetching
    prices = fetch_all_prices()
    
    for asset, data in prices.items():
        direction = "📈" if data["change_percent"] > 0 else "📉"
        print(f"{direction} {data['name']} ({data['symbol']}): "
              f"${data['current_price']:.2f} ({data['change_percent']:+.2f}%)")
