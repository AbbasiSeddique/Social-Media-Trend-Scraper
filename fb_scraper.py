"""
Facebook Scraper (Robust)
--------------------------
Uses DuckDuckGo to find Facebook posts, then scrapes them.
This bypasses Facebook's internal search restrictions.
"""

import sys
import json
import time
import random
from datetime import datetime, timezone
import re

try:
    from facebook_scraper import get_posts, set_cookies
    FB_SCRAPER_AVAILABLE = True
except ImportError:
    FB_SCRAPER_AVAILABLE = False
    print("Error: facebook-scraper not installed.", file=sys.stderr)

try:
    from duckduckgo_search import DDGS
    DDG_AVAILABLE = True
except ImportError:
    DDG_AVAILABLE = False
    print("Error: duckduckgo-search not installed.", file=sys.stderr)

FB_COOKIES_FILE = "fb_cookies.txt"


def search_facebook_via_ddg(keyword, limit=20):
    """
    Search for Facebook posts using DuckDuckGo.
    """
    links = []
    if not DDG_AVAILABLE:
        return links
    
    print(f"Searching DuckDuckGo for Facebook posts about '{keyword}'...", file=sys.stderr)
    try:
        # Search for posts - simplified query
        query = f"site:facebook.com {keyword}"
        
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=limit*2)
            
        for r in results:
            url = r.get('href', '')
            # Filter for relevant Facebook URLs
            if 'facebook.com' in url and not 'login' in url:
                links.append(url)
                
    except Exception as e:
        print(f"DDG Search Error: {e}", file=sys.stderr)
    
    return list(set(links))[:limit]


def scrape_facebook(keyword, limit=10):
    """
    Robust Facebook scraper using Search Engine discovery + Direct Scraping.
    """
    results = []
    
    if not FB_SCRAPER_AVAILABLE:
        return results

    # Load cookies if available
    try:
        set_cookies(FB_COOKIES_FILE)
        print("Loaded Facebook cookies", file=sys.stderr)
    except:
        pass

    # 1. Discovery Phase
    post_urls = search_facebook_via_ddg(keyword, limit=limit)
    print(f"Found {len(post_urls)} potential Facebook links via Search Engine", file=sys.stderr)
    
    # 2. Scraping Phase
    # We can use get_posts with post_urls argument
    if post_urls:
        try:
            print(f"Scraping {len(post_urls)} specific posts...", file=sys.stderr)
            for post in get_posts(post_urls=post_urls, options={"allow_extra_requests": False}, timeout=15):
                try:
                    text = post.get("text", "") or post.get("post_text", "")
                    if not text:
                        continue
                        
                    post_id = post.get("post_id", f"fb_{int(time.time())}_{random.randint(1000,9999)}")
                    
                    item = {
                        "post_id": str(post_id),
                        "page_name": post.get("username", "Unknown"),
                        "text": text[:1000],
                        "likes": post.get("likes", 0) or 0,
                        "comments_count": post.get("comments", 0) or 0,
                        "shares": post.get("shares", 0) or 0,
                        "post_url": post.get("post_url", ""),
                        "created_at": str(post.get("time")) if post.get("time") else datetime.now(timezone.utc).isoformat(),
                    }
                    
                    results.append(item)
                    print(f"  ✓ Found post: {text[:40]}...", file=sys.stderr)
                    
                    if len(results) >= limit:
                        break
                        
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"Error scraping specific URLs: {e}", file=sys.stderr)

    # 3. Fallback: Page Scraping (from previous implementation)
    # Only if we found too few results
    if len(results) < 3:
        print("Falling back to page scraping...", file=sys.stderr)
        # Simplified list of tech pages + keyword page
        pages = ["TechCrunch", "TheVerge", keyword.replace(" ", "")]
        for page in pages:
            if len(results) >= limit:
                break
            try:
                for post in get_posts(page, pages=1):
                    text = post.get("text", "")
                    if keyword.lower() in text.lower():
                        results.append({
                            "post_id": str(post.get("post_id")),
                            "page_name": page,
                            "text": text[:1000],
                            "likes": post.get("likes", 0),
                            "comments_count": post.get("comments", 0),
                            "shares": post.get("shares", 0),
                            "post_url": post.get("post_url"),
                            "created_at": str(post.get("time"))
                        })
                        if len(results) >= limit: break
            except:
                pass
    
    print(f"Scraped {len(results)} Facebook posts.", file=sys.stderr)
    return results

if __name__ == "__main__":
    import sys
    keyword = "technology" if len(sys.argv) < 2 else sys.argv[1]
    res = scrape_facebook(keyword)
    print(json.dumps(res, indent=2, default=str))
