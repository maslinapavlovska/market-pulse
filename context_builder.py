"""
Builds the context/prompt for the LLM from price and news data
"""

from datetime import datetime
from typing import Dict, List, Any

from news_fetcher import NewsItem


def build_prompt(
    prices: Dict[str, Dict[str, Any]], 
    news_by_asset: Dict[str, List[NewsItem]],
    max_news_per_asset: int = 5
) -> str:
    """
    Build a comprehensive prompt for the LLM combining price data and news.
    """
    
    today = datetime.now().strftime("%Y-%m-%d")
    
    prompt_parts = [
        "You are a financial analyst providing a daily market summary.",
        "Based on the price changes and recent news provided below, write a clear and insightful market report.",
        "",
        "Guidelines:",
        "- For each asset with significant movement (>1%), explain the likely drivers",
        "- If news clearly explains a movement, reference it",
        "- If there's no clear explanation in the news, acknowledge uncertainty",
        "- Be concise: 2-3 sentences per significant mover",
        "- Group related movements (e.g., if all crypto is down, note the correlation)",
        "- End with a brief overall market sentiment summary",
        "",
        f"TODAY'S DATE: {today}",
        "",
        "=" * 50,
        "PRICE DATA",
        "=" * 50,
    ]
    
    # Group assets by category for readability
    categories = {
        "CRYPTOCURRENCIES": ["bitcoin", "ethereum", "solana", "dogecoin"],
        "COMMODITIES": ["gold", "oil"],
        "STOCKS": ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "BRK-B", "JPM", "V"],
    }
    
    for category, asset_keys in categories.items():
        prompt_parts.append(f"\n## {category}")
        
        for key in asset_keys:
            if key not in prices:
                continue
            
            data = prices[key]
            direction = "▲" if data["change_percent"] > 0 else "▼"
            
            prompt_parts.append(
                f"{data['name']} ({data['symbol']}): "
                f"${data['current_price']:,.2f} {direction} {data['change_percent']:+.2f}% "
                f"(from ${data['previous_price']:,.2f})"
            )
    
    prompt_parts.extend([
        "",
        "=" * 50,
        "RECENT NEWS (Last 24 hours)",
        "=" * 50,
    ])
    
    # Add news for each asset that has price data
    assets_with_news = set()
    
    for key in prices.keys():
        if key in news_by_asset and news_by_asset[key]:
            assets_with_news.add(key)
            prompt_parts.append(f"\n### News related to {prices[key]['name']}:")
            
            for item in news_by_asset[key][:max_news_per_asset]:
                time_str = item.published.strftime("%H:%M UTC")
                prompt_parts.append(f"- [{time_str}] {item.title}")
                
                # Add truncated summary if available
                if item.summary:
                    short = item.summary[:250].strip()
                    if len(item.summary) > 250:
                        short += "..."
                    prompt_parts.append(f"  Summary: {short}")
    
    # Add general market news
    if "_general" in news_by_asset:
        prompt_parts.append("\n### General Market News:")
        for item in news_by_asset["_general"][:5]:
            time_str = item.published.strftime("%H:%M UTC")
            prompt_parts.append(f"- [{time_str}] {item.title}")
    
    # Note which assets have no news
    assets_without_news = set(prices.keys()) - assets_with_news
    if assets_without_news:
        names = [prices[k]["name"] for k in assets_without_news if k in prices]
        prompt_parts.append(f"\n(No specific news found for: {', '.join(names)})")
    
    prompt_parts.extend([
        "",
        "=" * 50,
        "",
        "Now write the market summary report. Start with the most significant movers.",
    ])
    
    return "\n".join(prompt_parts)


def build_system_prompt() -> str:
    """System prompt that sets the tone and format"""
    
    return """You are a professional financial analyst writing a daily market briefing.

Your style:
- Clear and direct, no fluff
- Data-driven but accessible to non-experts
- Honest about uncertainty - if you don't know why something moved, say so
- Look for connections and patterns across assets
- Brief: the whole report should be readable in 2-3 minutes

Format your response as:
1. Quick Overview (2-3 sentences on overall market sentiment)
2. Significant Movers (organized by category - crypto, commodities, stocks)
3. Key Themes (any patterns or correlations you notice)

Do not use bullet points in your explanations - write in flowing prose."""


if __name__ == "__main__":
    # Test with dummy data
    dummy_prices = {
        "bitcoin": {
            "name": "Bitcoin", "symbol": "BTC",
            "current_price": 64000, "previous_price": 66000,
            "change_percent": -3.03, "change_absolute": -2000
        },
        "gold": {
            "name": "Gold", "symbol": "XAU",
            "current_price": 2350, "previous_price": 2320,
            "change_percent": 1.29, "change_absolute": 30
        },
    }
    
    dummy_news = {
        "bitcoin": [
            NewsItem(
                title="Mt. Gox begins creditor repayments",
                summary="The defunct exchange starts distributing Bitcoin to creditors...",
                link="https://example.com",
                published=datetime.now(),
                source="coindesk",
                matched_assets=["bitcoin"]
            )
        ]
    }
    
    prompt = build_prompt(dummy_prices, dummy_news)
    print(prompt)
