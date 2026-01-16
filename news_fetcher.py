"""
Fetches and parses news from RSS feeds
"""

import feedparser
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any
from dataclasses import dataclass
import re
from time import mktime

from config import RSS_FEEDS, ASSET_KEYWORDS, NEWS_LOOKBACK_HOURS


@dataclass
class NewsItem:
    title: str
    summary: str
    link: str
    published: datetime
    source: str
    matched_assets: List[str]


def parse_published_date(entry: dict) -> datetime:
    """Parse the published date from an RSS entry"""
    
    if hasattr(entry, 'published_parsed') and entry.published_parsed:
        return datetime.fromtimestamp(mktime(entry.published_parsed), tz=timezone.utc)
    
    if hasattr(entry, 'updated_parsed') and entry.updated_parsed:
        return datetime.fromtimestamp(mktime(entry.updated_parsed), tz=timezone.utc)
    
    # Fallback to now if no date found
    return datetime.now(timezone.utc)


def match_assets(text: str) -> List[str]:
    """Find which assets a piece of text is relevant to"""
    
    text_lower = text.lower()
    matched = []
    
    for asset_key, keywords in ASSET_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matched.append(asset_key)
                break  # One match is enough per asset
    
    return matched


def fetch_feed(feed_name: str, feed_url: str, cutoff_time: datetime) -> List[NewsItem]:
    """Fetch and parse a single RSS feed"""
    
    items = []
    
    try:
        feed = feedparser.parse(feed_url)
        
        for entry in feed.entries:
            published = parse_published_date(entry)
            
            # Skip old articles
            if published < cutoff_time:
                continue
            
            title = entry.get('title', '')
            summary = entry.get('summary', entry.get('description', ''))
            
            # Clean HTML from summary
            summary = re.sub(r'<[^>]+>', '', summary)
            summary = summary[:500]  # Truncate long summaries
            
            # Check which assets this news relates to
            combined_text = f"{title} {summary}"
            matched_assets = match_assets(combined_text)
            
            items.append(NewsItem(
                title=title,
                summary=summary,
                link=entry.get('link', ''),
                published=published,
                source=feed_name,
                matched_assets=matched_assets,
            ))
            
    except Exception as e:
        print(f"Error fetching {feed_name}: {e}")
    
    return items


def fetch_all_news() -> Dict[str, List[NewsItem]]:
    """
    Fetch news from all RSS feeds and organize by asset.
    Returns a dict mapping asset_key -> list of relevant news items
    """
    
    cutoff = datetime.now(timezone.utc) - timedelta(hours=NEWS_LOOKBACK_HOURS)
    all_news = []
    
    for feed_name, feed_url in RSS_FEEDS.items():
        print(f"Fetching {feed_name}...")
        items = fetch_feed(feed_name, feed_url, cutoff)
        all_news.extend(items)
        print(f"  Found {len(items)} recent articles")
    
    # Organize by asset
    news_by_asset: Dict[str, List[NewsItem]] = {}
    
    for item in all_news:
        for asset in item.matched_assets:
            if asset not in news_by_asset:
                news_by_asset[asset] = []
            news_by_asset[asset].append(item)
    
    # Also keep unmatched news in a "general" category
    general_news = [item for item in all_news if not item.matched_assets]
    if general_news:
        news_by_asset["_general"] = general_news
    
    # Sort each asset's news by recency
    for asset in news_by_asset:
        news_by_asset[asset].sort(key=lambda x: x.published, reverse=True)
    
    return news_by_asset


def get_news_summary(news_by_asset: Dict[str, List[NewsItem]], max_per_asset: int = 5) -> str:
    """Format news into a string for the LLM prompt"""
    
    lines = []
    
    for asset, items in news_by_asset.items():
        if asset == "_general":
            continue
        
        lines.append(f"\n### News related to {asset.upper()}:")
        
        for item in items[:max_per_asset]:
            time_str = item.published.strftime("%Y-%m-%d %H:%M UTC")
            lines.append(f"- [{time_str}] {item.title}")
            if item.summary:
                # First 200 chars of summary
                short_summary = item.summary[:200]
                if len(item.summary) > 200:
                    short_summary += "..."
                lines.append(f"  {short_summary}")
    
    return "\n".join(lines)


if __name__ == "__main__":
    # Test the news fetching
    news = fetch_all_news()
    
    print("\n" + "="*60)
    print("NEWS BY ASSET:")
    print("="*60)
    
    for asset, items in news.items():
        print(f"\n{asset.upper()}: {len(items)} articles")
        for item in items[:3]:
            print(f"  - {item.title[:80]}")
