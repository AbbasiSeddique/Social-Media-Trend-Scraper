"""
X (Twitter) Scraper (Hybrid)
----------------------------
Uses 'ntscraper' (Nitter) for no-login scraping as primary method.
Falls back to 'twikit' (Async, Requires Login/Cookies) if Nitter fails.
"""

import asyncio
import sys
import json
import os
import random
from datetime import datetime, timezone

# Primary: ntscraper
try:
    from ntscraper import Nitter
    NTSCRAPER_AVAILABLE = True
except ImportError:
    NTSCRAPER_AVAILABLE = False
    print("Error: ntscraper not installed. Run: pip install ntscraper", file=sys.stderr)

# Secondary: twikit
try:
    from twikit import Client
    TWIKIT_AVAILABLE = True
except ImportError:
    TWIKIT_AVAILABLE = False
    print("Error: twikit not installed. Run: pip install twikit", file=sys.stderr)

from dotenv import load_dotenv

load_dotenv()

# Settings
X_USERNAME = os.getenv("X_USERNAME", "")
X_EMAIL = os.getenv("X_EMAIL", "")
X_PASSWORD = os.getenv("X_PASSWORD", "")
COOKIES_FILE = "x_cookies.json"

# Helper to run synchronous ntscraper in async loop
async def run_nitter_scrape(keyword, limit):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _nitter_scrape_sync, keyword, limit)

def _nitter_scrape_sync(keyword, limit):
    """Synchronous Nitter scrape function."""
    results = []
    try:
        # Use random instance to distribute load? Default usually handles it.
        scraper = Nitter(log_level=1)
        k_results = scraper.get_tweets(keyword, mode='term', number=limit)
        
        if not k_results or 'tweets' not in k_results:
            return []
            
        for tweet in k_results['tweets']:
            if len(results) >= limit: break
            
            # Extract fields
            text = tweet.get('text', '')
            if not text: continue
            
            item = {
                "post_id": str(tweet.get('date', '')) + str(len(results)), # crude ID if link missing
                "username": tweet.get('user', {}).get('username', ''),
                "display_name": tweet.get('user', {}).get('name', ''),
                "text": text,
                "likes": tweet.get('stats', {}).get('likes', 0),
                "retweets": tweet.get('stats', {}).get('retweets', 0),
                "replies": tweet.get('stats', {}).get('comments', 0),
                "post_url": tweet.get('link', ''),
                "created_at": tweet.get('date', datetime.now(timezone.utc).isoformat())
            }
            # refine post_id from link if possible
            if item['post_url']:
                parts = item['post_url'].split('/')
                if len(parts) > 0: item['post_id'] = parts[-1]
                
            results.append(item)
            
    except Exception as e:
        print(f"Nitter scrape error: {e}", file=sys.stderr)
        
    return results

# ... (Previous Twikit Code Helpers) ...
def netscape_to_json(netscape_file, json_file):
    """Convert Netscape cookie file to JSON for Twikit."""
    cookies = {}
    try:
        with open(netscape_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('#') or not line.strip():
                    continue
                parts = line.strip().split('\t')
                if len(parts) >= 7:
                    cookies[parts[5]] = parts[6]
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(cookies, f)
        return True
    except Exception as e:
        print(f"Error converting cookies: {e}", file=sys.stderr)
        return False

async def login_to_x():
    """Login to X and save cookies for reuse."""
    if not TWIKIT_AVAILABLE: return None
    
    # Use User-Agent to mimic browser
    client = Client('en-US', user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
    
    # Check for x_cookies.txt (Netscape) and convert if needed
    if os.path.exists("x_cookies.txt") and not os.path.exists(COOKIES_FILE):
        print("Found x_cookies.txt, converting to JSON...", file=sys.stderr)
        netscape_to_json("x_cookies.txt", COOKIES_FILE)
    
    # Try to load existing cookies first
    try:
        client.load_cookies(COOKIES_FILE)
        print("Loaded existing X cookies", file=sys.stderr)
        return client
    except:
        pass
    
    # If no cookies, login with credentials
    if X_USERNAME and X_EMAIL and X_PASSWORD:
        try:
            print(f"Attempting login as {X_USERNAME}...", file=sys.stderr)
            await client.login(
                auth_info_1=X_USERNAME,
                auth_info_2=X_EMAIL,
                password=X_PASSWORD
            )
            client.save_cookies(COOKIES_FILE)
            print("Logged in to X and saved cookies", file=sys.stderr)
            return client
        except Exception as e:
            print(f"X login failed: {e}", file=sys.stderr)
            return None
    else:
        print("X credentials not set.", file=sys.stderr)
        return None

async def scrape_x(keyword, limit=10):
    """
    Scrape X using hybrid approach: Nitter -> Twikit.
    """
    all_results = []
    
    # 1. Try Nitter First (No Login)
    if NTSCRAPER_AVAILABLE:
        print("Attempting to scrape via Nitter...", file=sys.stderr)
        nitter_results = await run_nitter_scrape(keyword, limit)
        if nitter_results:
            print(f"Nitter returned {len(nitter_results)} tweets.", file=sys.stderr)
            return nitter_results
        else:
            print("Nitter returned no results. Trying Twikit fallback...", file=sys.stderr)
    
    # 2. Try Twikit (Login required)
    if TWIKIT_AVAILABLE:
        client = await login_to_x()
        if not client:
            print("Twikit unavailable (login failed).", file=sys.stderr)
            return []

        print(f"Searching X (Twikit) for '{keyword}'...", file=sys.stderr)
        try:
            tweets = await client.search_tweet(keyword, product='Top', count=limit)
            for tweet in tweets:
                try:
                    item = {
                        "post_id": str(tweet.id),
                        "username": tweet.user.screen_name,
                        "display_name": tweet.user.name,
                        "text": tweet.text,
                        "likes": tweet.favorite_count,
                        "retweets": tweet.retweet_count,
                        "replies": tweet.reply_count,
                        "post_url": f"https://x.com/{tweet.user.screen_name}/status/{tweet.id}",
                        "created_at": tweet.created_at,
                    }
                    all_results.append(item)
                except Exception as e:
                    print(f"Error parsing tweet: {e}", file=sys.stderr)
                    continue

        except Exception as e:
            print(f"Error searching X (Twikit): {e}", file=sys.stderr)
            
    return all_results

if __name__ == "__main__":
    # Test run
    keyword = "technology" if len(sys.argv) < 2 else sys.argv[1]
    res = asyncio.run(scrape_x(keyword))
    print(json.dumps(res, indent=2, default=str))
