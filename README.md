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
- [yatr](https://github.com/cargopete/yatr) task runner (`cargo install yatr`)
- Optional: [Ollama](https://ollama.ai) for AI analysis

### Quick Start

```bash
cd market-pulse
yatr start
```

That's it! Opens at http://localhost:8000

### Available Commands

```bash
yatr start    # Start the dashboard (installs deps automatically)
yatr dev      # Start with faster refresh (30s)
yatr fetch    # Fetch data once, no server
yatr cli      # Run CLI mode with console output
yatr list     # Show all available tasks
```

### Configure

Edit `config.py` to:
- Change the Ollama model (`OLLAMA_CONFIG["model"]`)
- Add/remove tracked assets
- Add/remove RSS feeds
- Adjust keyword matching

## Manual Usage

If you prefer not to use yatr:

```bash
# Install dependencies
pip install -r requirements.txt

# Start dashboard
python serve.py

# Or run CLI mode
python main.py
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

- `yatr.toml` - Task runner configuration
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
