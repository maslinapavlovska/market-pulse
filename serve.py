#!/usr/bin/env python3
"""
Simple development server for Market Pulse frontend.
Serves static files and refreshes data.json periodically.
"""

import http.server
import socketserver
import threading
import time
import json
import argparse
from pathlib import Path

from price_fetcher import fetch_all_prices
from news_fetcher import fetch_all_news
from datetime import datetime


def generate_data():
    """Generate fresh market data and save to data.json"""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Refreshing market data...")

    try:
        prices = fetch_all_prices()
        news_by_asset = fetch_all_news()

        data = {
            "generated_at": datetime.now().isoformat(),
            "prices": prices,
            "news_count": {k: len(v) for k, v in news_by_asset.items()},
            "analysis": "",  # Ollama disabled
        }

        Path("data.json").write_text(json.dumps(data, indent=2, default=str))
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Data refreshed - {len(prices)} assets")
    except Exception as e:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Error refreshing data: {e}")


def data_refresh_loop(interval):
    """Background thread that refreshes data periodically"""
    while True:
        generate_data()
        time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(description="Market Pulse development server")
    parser.add_argument("--port", "-p", type=int, default=8000, help="Port to serve on")
    parser.add_argument("--refresh", "-r", type=int, default=60, help="Data refresh interval in seconds")
    args = parser.parse_args()

    # Generate initial data
    generate_data()

    # Start background refresh thread
    refresh_thread = threading.Thread(target=data_refresh_loop, args=(args.refresh,), daemon=True)
    refresh_thread.start()

    # Start HTTP server
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", args.port), handler) as httpd:
        print(f"\n{'='*50}")
        print(f"  Market Pulse running at http://localhost:{args.port}")
        print(f"  Data refreshes every {args.refresh} seconds")
        print(f"  Press Ctrl+C to stop")
        print(f"{'='*50}\n")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down...")


if __name__ == "__main__":
    main()
