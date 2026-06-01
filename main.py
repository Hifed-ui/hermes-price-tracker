import os
from datetime import datetime
import json
import requests
from anthropic import Anthropic

# Initialize Anthropic client
client = Anthropic()

# Simulated product database (in real world, you'd scrape AliExpress)
SAMPLE_PRODUCTS = {
    "USB-C Charger": {"current_price": 3.50, "yesterday_price": 4.20, "volume": 1200},
    "Phone Case": {"current_price": 2.10, "yesterday_price": 2.10, "volume": 800},
    "Screen Protector": {"current_price": 0.85, "yesterday_price": 1.10, "volume": 2100},
    "Wireless Earbuds": {"current_price": 12.50, "yesterday_price": 15.00, "volume": 450},
    "Phone Stand": {"current_price": 1.80, "yesterday_price": 1.80, "volume": 600},
}

def calculate_price_changes():
    """Calculate what changed since yesterday"""
    changes = []
    for product, data in SAMPLE_PRODUCTS.items():
        change_percent = ((data["current_price"] - data["yesterday_price"]) / data["yesterday_price"]) * 100
        margin_potential = data["current_price"] * 2.5  # Rough retail multiplier
        
        changes.append({
            "product": product,
            "current_price": data["current_price"],
            "yesterday_price": data["yesterday_price"],
            "change_percent": round(change_percent, 2),
            "volume": data["volume"],
            "retail_potential": round(margin_potential, 2)
        })
    return changes

def format_for_claude(price_changes):
    """Format price data nicely for Claude"""
    formatted = "Daily Price Analysis:\n\n"
    for item in price_changes:
        formatted += f"📦 {item['product']}\n"
        formatted += f"   Price: ${item['current_price']} (was ${item['yesterday_price']})\n"
        formatted += f"   Change: {item['change_percent']:+.1f}%\n"
        formatted += f"   Daily Volume: {item['volume']} units\n"
        formatted += f"   Potential Retail: ${item['retail_potential']}\n\n"
    return formatted

def get_hermes_analysis(price_data):
    """Send data to Claude (Hermes agent) for analysis"""
    
    prompt = f"""You are a dropshipping expert AI agent analyzing daily price changes.

{price_data}

Based on this data, provide:
1. Top 3 products to source more of (explain why - price drops, high volume, good margins)
2. Any red flags or products to avoid right now
3. One specific action to take today

Keep it SHORT and ACTIONABLE. Give me what matters."""

    conversation_history = [
        {"role": "user", "content": prompt}
    ]
    
    response = client.messages.create(
        model="claude-opus-4-20250514",
        max_tokens=500,
        system="You are Hermes, an autonomous dropshipping agent. You analyze market data and provide clear, actionable recommendations. Be direct. No fluff.",
        messages=conversation_history
    )
    
    return response.content[0].text

def main():
    """Run the agent"""
    print("=" * 60)
    print("🤖 HERMES PRICE TRACKER AGENT")
    print("=" * 60)
    print(f"⏰ Running at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Step 1: Fetch price data
    print("📊 Gathering price data...")
    price_changes = calculate_price_changes()
    formatted_data = format_for_claude(price_changes)
    print(formatted_data)
    
    # Step 2: Send to Claude (Hermes)
    print("🧠 Analyzing with Hermes agent...")
    print("-" * 60)
    analysis = get_hermes_analysis(formatted_data)
    print(analysis)
    print("-" * 60)
    
    # Step 3: Log results
    print("\n✅ Analysis complete. (In production, this would email you)")
    
    return analysis

if __name__ == "__main__":
    main()
