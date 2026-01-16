# Market Pulse 📊

Daily financial market summary with AI-powered explanations using local Ollama.

## What it does

1. **Fetches prices** for crypto (BTC, ETH, SOL, DOGE), commodities (gold, oil), and top 10 stocks
2. **Scrapes news** from financial RSS feeds (Reuters, CoinDesk, MarketWatch, etc.)
3. **Matches news to assets** using keyword matching
4. **Generates explanations** via local Ollama - synthesizing price movements with relevant news

## Architecture

```
┌─────────────┐     ┌─────────────┐
│ CoinGecko   │     │ RSS Feeds   │
│ Yahoo Fin   │     │ (Reuters,   │
│             │     │  CoinDesk)  │
└──────┬──────┘     └──────┬──────┘
       │                   │
       ▼                   ▼
┌──────────────────────────────────┐
│       Context Assembler          │
│  - Match news to assets          │
│  - Build structured prompt       │
└───────────────┬──────────────────┘
                │
                ▼
┌──────────────────────────────────┐
│         Ollama (local)           │
│  "Explain these movements"       │
└───────────────┬──────────────────┘
                │
                ▼
       Console / HTML / JSON
```

## Setup

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai) installed and running
- A model pulled (e.g., `ollama pull llama3.1:8b`)

### Install

```bash
cd market-pulse
pip install -r requirements.txt
```

### Configure

Edit `config.py` to:
- Change the Ollama model (`OLLAMA_CONFIG["model"]`)
- Add/remove tracked assets
- Add/remove RSS feeds
- Adjust keyword matching

## Usage

### Web Dashboard (Recommended)

```bash
# Start the development server with live data
python serve.py

# Custom port and refresh interval
python serve.py --port 3000 --refresh 120
```

Then open http://localhost:8000 in your browser.

### CLI Mode

```bash
# Basic run - streams analysis to console
python main.py

# Output as HTML file
python main.py --html

# Output as JSON
python main.py --json

# Use a specific model
python main.py --model mistral:7b

# Quiet mode (just the analysis)
python main.py -q
```

## Running Daily (Cron)

Add to crontab (`crontab -e`):

```bash
# Run at 8 AM every day, save HTML to a web-served directory
0 8 * * * cd /path/to/market-pulse && python main.py --html -o /var/www/html/market.html
```

Or use a systemd timer for more control.

## Extending

### Add more RSS feeds

In `config.py`:

```python
RSS_FEEDS = {
    # ... existing feeds ...
    "my_feed": "https://example.com/rss",
}
```

### Add more assets

```python
ASSETS = {
    "crypto": {
        # ... existing ...
        "cardano": {"name": "Cardano", "symbol": "ADA", "coingecko_id": "cardano"},
    },
}

# Don't forget keywords for matching
ASSET_KEYWORDS = {
    "cardano": ["cardano", "ada", "hoskinson"],
}
```

### Different LLM prompting

Edit `context_builder.py` to change how the prompt is structured. The `build_system_prompt()` function controls the AI's personality and output format.

## Files

- `index.html` - Web dashboard frontend
- `serve.py` - Development server with auto-refresh
- `main.py` - CLI entrypoint and orchestration
- `price_fetcher.py` - Gets prices from CoinGecko and Stooq
- `news_fetcher.py` - Parses RSS feeds, matches news to assets
- `context_builder.py` - Assembles the LLM prompt
- `llm.py` - Ollama client
- `config.py` - All configuration

## Notes

- CoinGecko free tier: ~30 calls/min (crypto prices)
- Stooq: free, no API key required (stocks & commodities)
- RSS feeds: some may block or rate-limit
- News matching is keyword-based (simple but works)

## Next Steps

Ideas for improvement:
- [ ] Add embeddings-based news matching (more accurate than keywords)
- [ ] Historical data storage for trend analysis
- [ ] Add charts to the web dashboard
- [ ] Telegram/Discord bot for daily delivery
- [ ] Sentiment analysis on news
