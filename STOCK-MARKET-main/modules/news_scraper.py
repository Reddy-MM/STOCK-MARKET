import requests
from bs4 import BeautifulSoup
import time
from urllib.parse import quote_plus
import re

NEWS_SOURCES = [
    "moneycontrol.com",
    "ndtv.com/business",
    "economictimes.indiatimes.com",
    "business-standard.com",
    "livemint.com"
]

def fetch_news(stock_name):
    """
    Fetches news for a given stock name from Google News RSS.
    Includes targeted searches for bulk deals and institutional action.
    """
    
    # 1. Broad Search + Targeted Search
    queries = [
        f"{stock_name} stock news india",
        f"{stock_name} bulk deal block deal",
        f"{stock_name} shareholding pattern stake increase"
    ]
    
    combined_news = []
    seen_titles = set()
    
    print(f"[NEWS SCRAPER] Fetching multi-source news for: {stock_name}")
    
    for q in queries:
        query_encoded = quote_plus(q)
        url = f"https://news.google.com/rss/search?q={query_encoded}&hl=en-IN&gl=IN&ceid=IN:en"
        
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, features="xml")
                items = soup.find_all("item")
                
                for item in items:
                    title = item.title.text if item.title else "No title"
                    link = item.link.text if item.link else ""
                    pub_date = item.pubDate.text if item.pubDate else "Unknown date"
                    source = item.source.text if item.source else "Unknown"
                    
                    clean_title = title.split(" - ")[0]
                    if clean_title in seen_titles:
                        continue
                    seen_titles.add(clean_title)
                    
                    # Investor Action Detection
                    lower_title = clean_title.lower()
                    investor_action = None
                    if any(k in lower_title for k in ["bulk deal", "block deal"]):
                        investor_action = "Block/Bulk Deal Detected"
                    elif any(k in lower_title for k in ["buys stake", "increase stake", "stake hike"]):
                        investor_action = "Stake Increase Detected"
                    elif any(k in lower_title for k in ["sells stake", "divest", "stake cut"]):
                        investor_action = "Stake Sale Detected"
                    
                    is_preferred = any(s in link or s in source.lower() for s in NEWS_SOURCES)
                    
                    combined_news.append({
                        "title": clean_title,
                        "link": link,
                        "published": pub_date,
                        "source": source,
                        "is_preferred": is_preferred,
                        "investor_action": investor_action
                    })
                    
                    if len(combined_news) >= 15: # Total limit
                        break
        except Exception as e:
            print(f"[NEWS SCRAPER] Error fetching for query '{q}': {e}")
            continue

    # Sort: Preferred sources first, then latest
    # (Note: pubDate parsing would be better but let's keep it simple for now)
    combined_news.sort(key=lambda x: (x['is_preferred'], x['investor_action'] is not None), reverse=True)
    
    print(f"[NEWS SCRAPER] Returning {len(combined_news)} news articles")
    return combined_news[:12]

if __name__ == "__main__":
    # Test
    print(fetch_news("Reliance Industries"))
