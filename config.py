"""
Configuration for Market Pulse - assets to track and news sources
"""

# Assets we're tracking with their identifiers for different APIs
ASSETS = {
    # Crypto - using CoinGecko IDs
    "crypto": {
        "bitcoin": {"name": "Bitcoin", "symbol": "BTC", "coingecko_id": "bitcoin"},
        "ethereum": {"name": "Ethereum", "symbol": "ETH", "coingecko_id": "ethereum"},
        "solana": {"name": "Solana", "symbol": "SOL", "coingecko_id": "solana"},
        "dogecoin": {"name": "Dogecoin", "symbol": "DOGE", "coingecko_id": "dogecoin"},
    },
    # Commodities - using Stooq symbols (.F for futures)
    "commodities": {
        "gold": {"name": "Gold", "symbol": "GC.F", "display": "XAU"},
        "oil": {"name": "Crude Oil (WTI)", "symbol": "CL.F", "display": "WTI"},
    },
    # Top stocks - using Stooq symbols (.US suffix)
    "stocks": {
        "AAPL": {"name": "Apple", "stooq": "AAPL.US"},
        "MSFT": {"name": "Microsoft", "stooq": "MSFT.US"},
        "GOOGL": {"name": "Alphabet", "stooq": "GOOGL.US"},
        "AMZN": {"name": "Amazon", "stooq": "AMZN.US"},
        "NVDA": {"name": "NVIDIA", "stooq": "NVDA.US"},
        "META": {"name": "Meta", "stooq": "META.US"},
        "TSLA": {"name": "Tesla", "stooq": "TSLA.US"},
        "BRK-B": {"name": "Berkshire Hathaway", "stooq": "BRK-B.US"},
        "JPM": {"name": "JPMorgan Chase", "stooq": "JPM.US"},
        "V": {"name": "Visa", "stooq": "V.US"},
    },
}

# RSS feeds for financial news
RSS_FEEDS = {
    # General financial news
    "reuters_business": "https://feeds.reuters.com/reuters/businessNews",
    "reuters_markets": "https://feeds.reuters.com/reuters/marketsNews",
    
    # Crypto-focused
    "coindesk": "https://www.coindesk.com/arc/outboundfeeds/rss/",
    "cointelegraph": "https://cointelegraph.com/rss",
    
    # Market news
    "yahoo_finance": "https://finance.yahoo.com/news/rssindex",
    "marketwatch": "https://feeds.marketwatch.com/marketwatch/topstories/",
    
    # Commodities
    "oilprice": "https://oilprice.com/rss/main",
}

# Keywords for matching news to assets
ASSET_KEYWORDS = {
    "bitcoin": ["bitcoin", "btc", "crypto", "cryptocurrency", "digital currency", "satoshi"],
    "ethereum": ["ethereum", "eth", "vitalik", "smart contract", "defi"],
    "solana": ["solana", "sol"],
    "dogecoin": ["dogecoin", "doge", "meme coin"],
    "gold": ["gold", "precious metal", "bullion", "xau"],
    "oil": ["oil", "crude", "wti", "brent", "opec", "petroleum"],
    "AAPL": ["apple", "iphone", "tim cook", "aapl"],
    "MSFT": ["microsoft", "windows", "azure", "satya nadella", "msft"],
    "GOOGL": ["google", "alphabet", "android", "sundar pichai", "googl"],
    "AMZN": ["amazon", "aws", "bezos", "jassy", "amzn"],
    "NVDA": ["nvidia", "gpu", "jensen huang", "nvda", "geforce"],
    "META": ["meta", "facebook", "instagram", "zuckerberg", "whatsapp"],
    "TSLA": ["tesla", "elon musk", "tsla", "ev", "electric vehicle"],
    "BRK-B": ["berkshire", "buffett", "munger"],
    "JPM": ["jpmorgan", "jamie dimon", "jpm"],
    "V": ["visa"],
}

# Ollama configuration
OLLAMA_CONFIG = {
    "base_url": "http://localhost:11434",
    "model": "llama3.1:8b",  # adjust to whatever you have running
    "timeout": 120,
}

# How many hours back to look for news
NEWS_LOOKBACK_HOURS = 24
