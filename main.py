#!/usr/bin/env python3
"""
Market Pulse - Daily financial market summary with AI-powered explanations

Usage:
    python main.py              # Run full pipeline, output to console
    python main.py --json       # Output as JSON
    python main.py --html       # Output as HTML file
    python main.py --model X    # Use specific Ollama model
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

from price_fetcher import fetch_all_prices
from news_fetcher import fetch_all_news
from context_builder import build_prompt, build_system_prompt
from llm import check_ollama_running, list_models, generate
from config import OLLAMA_CONFIG


def run_pipeline(model: str = None, verbose: bool = True) -> dict:
    """
    Run the full market pulse pipeline.
    
    Returns:
        dict with prices, news summary, and AI analysis
    """
    
    result = {
        "generated_at": datetime.now().isoformat(),
        "prices": {},
        "news_count": {},
        "analysis": "",
        "error": None,
    }
    
    # Step 1: Fetch prices
    if verbose:
        print("\n" + "="*60)
        print("📊 FETCHING PRICE DATA")
        print("="*60 + "\n")
    
    prices = fetch_all_prices()
    result["prices"] = prices
    
    if verbose:
        print(f"\nFetched prices for {len(prices)} assets")
    
    # Step 2: Fetch news
    if verbose:
        print("\n" + "="*60)
        print("📰 FETCHING NEWS")
        print("="*60 + "\n")
    
    news_by_asset = fetch_all_news()
    result["news_count"] = {k: len(v) for k, v in news_by_asset.items()}
    
    if verbose:
        total_news = sum(len(v) for v in news_by_asset.values())
        print(f"\nFetched {total_news} news items across {len(news_by_asset)} categories")
    
    # Step 3: Check Ollama (TEMPORARILY DISABLED)
    # if not check_ollama_running():
    #     result["error"] = "Ollama is not running. Start it with: ollama serve"
    #     print(f"\n❌ {result['error']}")
    #     return result
    #
    # available_models = list_models()
    # if not available_models:
    #     result["error"] = "No models available in Ollama"
    #     print(f"\n❌ {result['error']}")
    #     return result
    #
    # # Use specified model or default
    # model = model or OLLAMA_CONFIG["model"]
    # if model not in available_models:
    #     print(f"⚠ Model '{model}' not found, using '{available_models[0]}'")
    #     model = available_models[0]
    #
    # # Step 4: Build prompt and generate analysis
    # if verbose:
    #     print("\n" + "="*60)
    #     print(f"🤖 GENERATING ANALYSIS (using {model})")
    #     print("="*60 + "\n")
    #
    # prompt = build_prompt(prices, news_by_asset)
    # system_prompt = build_system_prompt()
    #
    # if verbose:
    #     print("Prompt length:", len(prompt), "characters")
    #     print("\nGenerating...\n")
    #     print("-" * 40)
    #
    # analysis = generate(prompt, system_prompt=system_prompt, model=model, stream=verbose)
    # result["analysis"] = analysis
    #
    # if verbose:
    #     print("-" * 40)

    # TEMPORARY: Skip Ollama, just show collected data
    if verbose:
        print("\n" + "="*60)
        print("🤖 OLLAMA STEP SKIPPED (temporarily disabled)")
        print("="*60)
    result["analysis"] = "(Ollama analysis disabled)"
    
    return result


def output_json(result: dict, filepath: str = None):
    """Output result as JSON"""
    
    output = json.dumps(result, indent=2, default=str)
    
    if filepath:
        Path(filepath).write_text(output)
        print(f"Written to {filepath}")
    else:
        print(output)


def output_html(result: dict, filepath: str = "market_pulse.html"):
    """Output result as a simple HTML page"""
    
    # Format prices into HTML
    price_rows = []
    for key, data in result["prices"].items():
        change_class = "positive" if data["change_percent"] > 0 else "negative"
        arrow = "▲" if data["change_percent"] > 0 else "▼"
        price_rows.append(f"""
            <tr class="{change_class}">
                <td>{data['name']}</td>
                <td>{data['symbol']}</td>
                <td>${data['current_price']:,.2f}</td>
                <td>{arrow} {data['change_percent']:+.2f}%</td>
            </tr>
        """)
    
    # Convert analysis markdown-ish to HTML (very basic)
    analysis_html = result["analysis"].replace("\n\n", "</p><p>").replace("\n", "<br>")
    analysis_html = f"<p>{analysis_html}</p>"
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Market Pulse - {result['generated_at'][:10]}</title>
    <style>
        * {{ box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem;
            background: #0f0f0f;
            color: #e0e0e0;
            line-height: 1.6;
        }}
        h1 {{ color: #fff; border-bottom: 2px solid #333; padding-bottom: 0.5rem; }}
        h2 {{ color: #aaa; margin-top: 2rem; }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 1rem 0;
        }}
        th, td {{
            padding: 0.75rem;
            text-align: left;
            border-bottom: 1px solid #333;
        }}
        th {{ color: #888; font-weight: 500; }}
        .positive {{ color: #4ade80; }}
        .negative {{ color: #f87171; }}
        .analysis {{
            background: #1a1a1a;
            padding: 1.5rem;
            border-radius: 8px;
            margin-top: 2rem;
        }}
        .timestamp {{
            color: #666;
            font-size: 0.875rem;
        }}
    </style>
</head>
<body>
    <h1>📊 Market Pulse</h1>
    <p class="timestamp">Generated: {result['generated_at']}</p>
    
    <h2>Price Summary</h2>
    <table>
        <thead>
            <tr>
                <th>Asset</th>
                <th>Symbol</th>
                <th>Price</th>
                <th>24h Change</th>
            </tr>
        </thead>
        <tbody>
            {''.join(price_rows)}
        </tbody>
    </table>
    
    <h2>AI Analysis</h2>
    <div class="analysis">
        {analysis_html}
    </div>
</body>
</html>
"""
    
    Path(filepath).write_text(html)
    print(f"Written to {filepath}")


def main():
    parser = argparse.ArgumentParser(description="Market Pulse - Daily financial summary")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--html", action="store_true", help="Output as HTML file")
    parser.add_argument("--output", "-o", type=str, help="Output file path")
    parser.add_argument("--model", "-m", type=str, help="Ollama model to use")
    parser.add_argument("--quiet", "-q", action="store_true", help="Minimal output")
    args = parser.parse_args()
    
    verbose = not args.quiet and not args.json
    result = run_pipeline(model=args.model, verbose=verbose)
    
    if args.json:
        output_json(result, args.output)
    elif args.html:
        filepath = args.output or "market_pulse.html"
        output_html(result, filepath)
    elif not verbose:
        print(result["analysis"])


if __name__ == "__main__":
    main()
