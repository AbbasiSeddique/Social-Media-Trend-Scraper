"""
Reddit JSON API Scraper
-----------------------
Uses Reddit's public JSON endpoints to fetch posts and comments.
No authentication required. No browser automation.
Enhanced with context awareness and time filtering.
"""

import requests
import time
import sys
import json
import re
from datetime import datetime, timezone

# Custom User-Agent to identify our scraper (Reddit recommends this)
HEADERS = {
    "User-Agent": "RedditTrendScraper/1.0 (Educational Project)"
}

# Rate limiting - Reddit allows ~96 requests per 600 seconds for unauthenticated
REQUEST_DELAY = 1.5  # seconds between requests

# Context keywords to help identify specific topics
CONTEXT_KEYWORDS = {
    "us mobile": ["mvno", "carrier", "phone", "wireless", "sim", "plan", "mint", "visible"],
    "apple": ["iphone", "macbook", "ios", "mac", "ipad", "airpods", "watch"],
    "samsung": ["galaxy", "phone", "android", "s24", "fold", "flip"],
    "google": ["pixel", "android", "search", "chrome", "gmail"],
    "tesla": ["ev", "electric", "car", "model", "elon", "autopilot"],
    "nvidia": ["gpu", "graphics", "rtx", "cuda", "ai", "chip"],
    "amd": ["ryzen", "radeon", "cpu", "gpu", "processor"],
}

# Subreddits that are typically relevant for certain topics
CONTEXT_SUBREDDITS = {
    "us mobile": ["USMobile", "NoContract", "mvno", "cellphones", "tmobile"],
    "mvno": ["NoContract", "USMobile", "mintmobile", "visible", "cricketwireless"],
    "phone": ["Android", "iphone", "samsung", "GooglePixel", "cellphones"],
    "carrier": ["NoContract", "tmobile", "verizon", "att", "cellphones"],
}


def build_smart_query(keyword):
    """
    Build a smarter search query with context awareness.
    For multi-word phrases, use quotes. Add context keywords if available.
    """
    keyword_lower = keyword.lower().strip()
    
    # Check if we have context keywords for this search
    context_terms = CONTEXT_KEYWORDS.get(keyword_lower, [])
    
    # For multi-word searches, use quotes for exact phrase matching
    if ' ' in keyword:
        # Use quotes for exact phrase match
        base_query = f'"{keyword}"'
    else:
        base_query = keyword
    
    # If we have context, add OR conditions to broaden relevant results
    if context_terms:
        # Add top 2 context terms to improve relevance
        context_additions = context_terms[:2]
        query = f'{base_query} ({" OR ".join(context_additions)})'
        return query
    
    return base_query


def get_relevant_subreddits(keyword):
    """
    Get list of subreddits that are relevant to the keyword.
    """
    keyword_lower = keyword.lower().strip()
    
    # Check direct match
    if keyword_lower in CONTEXT_SUBREDDITS:
        return CONTEXT_SUBREDDITS[keyword_lower]
    
    # Check partial matches
    for key, subs in CONTEXT_SUBREDDITS.items():
        if key in keyword_lower or keyword_lower in key:
            return subs
    
    return []


def calculate_relevance_score(post, keyword):
    """
    Calculate a relevance score for a post based on keyword matching.
    Higher score = more relevant.
    """
    score = 0
    keyword_lower = keyword.lower()
    keywords = keyword_lower.split()
    
    title = post.get("title", "").lower()
    subreddit = post.get("subreddit", "").lower()
    selftext = post.get("selftext", "").lower()
    
    # Exact phrase match in title (highest value)
    if keyword_lower in title:
        score += 100
    
    # All keywords present in title
    if all(k in title for k in keywords):
        score += 50
    
    # Individual keyword matches in title
    for k in keywords:
        if k in title:
            score += 10
    
    # Relevant subreddit bonus
    relevant_subs = get_relevant_subreddits(keyword)
    if subreddit in [s.lower() for s in relevant_subs]:
        score += 80
    
    # Keywords in post body
    if keyword_lower in selftext:
        score += 20
    
    # Bonus for engagement (comments indicate discussion)
    comment_count = post.get("num_comments", 0)
    if comment_count > 50:
        score += 15
    elif comment_count > 10:
        score += 5
    
    # Higher upvotes suggest quality
    post_score = post.get("score", 0)
    if post_score > 100:
        score += 10
    elif post_score > 20:
        score += 5
    
    return score


def scrape_reddit(keyword, limit=10, fetch_comments=True, comments_per_post=5, time_filter="hour"):
    """
    Scrape Reddit posts for a given keyword using JSON API.
    Enhanced with context awareness and time filtering.
    
    Args:
        keyword: Search term
        limit: Maximum number of posts to return
        fetch_comments: Whether to fetch top comments for each post
        comments_per_post: Number of comments to fetch per post
        time_filter: Time filter - hour, day, week, month, year, all
    
    Returns:
        List of post dictionaries with optional comments
    """
    all_posts = []
    seen_ids = set()
    
    print(f"Searching Reddit for '{keyword}' (time: {time_filter})...", file=sys.stderr)
    
    # Build smart query with context awareness
    smart_query = build_smart_query(keyword)
    print(f"Smart query: {smart_query}", file=sys.stderr)
    
    # Search URL - using old.reddit.com with .json suffix
    search_url = "https://old.reddit.com/search.json"
    
    # First search: Relevance sorted (best matches)
    params_relevance = {
        "q": smart_query,
        "sort": "relevance",
        "limit": min(limit * 3, 100),  # Fetch extra for filtering
        "t": time_filter,
        "type": "link"
    }
    
    # Second search: New sorted (recent posts)
    params_new = {
        "q": smart_query,
        "sort": "new",
        "limit": min(limit * 2, 50),
        "t": time_filter,
        "type": "link"
    }
    
    # Collect posts from multiple searches
    for params in [params_relevance, params_new]:
        try:
            response = requests.get(search_url, headers=HEADERS, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            posts = data.get("data", {}).get("children", [])
            print(f"Found {len(posts)} posts (sort: {params['sort']})", file=sys.stderr)
            
            for post_data in posts:
                post = post_data.get("data", {})
                post_id = post.get("id")
                
                if not post_id or post_id in seen_ids:
                    continue
                
                # Skip promoted/ads
                if post.get("promoted"):
                    continue
                
                seen_ids.add(post_id)
                
                # Calculate relevance score
                relevance = calculate_relevance_score(post, keyword)
                post["_relevance_score"] = relevance
                
                all_posts.append(post)
            
            time.sleep(REQUEST_DELAY)
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching search results: {e}", file=sys.stderr)
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {e}", file=sys.stderr)
    
    # Also search relevant subreddits if available
    relevant_subs = get_relevant_subreddits(keyword)
    if relevant_subs:
        print(f"Also checking subreddits: {relevant_subs[:3]}", file=sys.stderr)
        for sub in relevant_subs[:2]:  # Limit to 2 subreddits to avoid rate limiting
            try:
                sub_url = f"https://old.reddit.com/r/{sub}/search.json"
                sub_params = {
                    "q": keyword,
                    "restrict_sr": "on",  # Restrict to subreddit
                    "sort": "new",
                    "limit": 10,
                    "t": time_filter
                }
                
                response = requests.get(sub_url, headers=HEADERS, params=sub_params, timeout=15)
                if response.status_code == 200:
                    data = response.json()
                    posts = data.get("data", {}).get("children", [])
                    print(f"  r/{sub}: {len(posts)} posts", file=sys.stderr)
                    
                    for post_data in posts:
                        post = post_data.get("data", {})
                        post_id = post.get("id")
                        
                        if not post_id or post_id in seen_ids:
                            continue
                        
                        seen_ids.add(post_id)
                        relevance = calculate_relevance_score(post, keyword)
                        post["_relevance_score"] = relevance + 30  # Bonus for being in relevant subreddit
                        all_posts.append(post)
                
                time.sleep(REQUEST_DELAY)
                
            except Exception as e:
                print(f"Error searching r/{sub}: {e}", file=sys.stderr)
    
    # Sort by relevance score (highest first)
    all_posts.sort(key=lambda x: x.get("_relevance_score", 0), reverse=True)
    
    # Convert to output format
    results = []
    for post in all_posts[:limit]:
        subreddit = post.get("subreddit", "reddit")
        permalink = post.get("permalink", "")
        full_url = f"https://www.reddit.com{permalink}" if permalink else ""
        
        # Convert Unix timestamp to ISO format
        created_utc = post.get("created_utc", 0)
        created_iso = datetime.fromtimestamp(created_utc, tz=timezone.utc).isoformat() if created_utc else datetime.now(timezone.utc).isoformat()
        
        item = {
            "post_id": post.get("id"),
            "title": post.get("title", "Untitled"),
            "url": full_url,
            "subreddit": subreddit,
            "author": post.get("author", "deleted"),
            "score": post.get("score", 0),
            "comment_count": post.get("num_comments", 0),
            "created_utc": created_iso,
            "selftext": post.get("selftext", "")[:500],
            "relevance_score": post.get("_relevance_score", 0),
            "comments": []
        }
        
        # Fetch comments if requested
        if fetch_comments and item["comment_count"] > 0:
            time.sleep(REQUEST_DELAY)
            comments = fetch_post_comments(subreddit, item["post_id"], comments_per_post)
            item["comments"] = comments
        
        results.append(item)
        print(f"  ✓ [{item['relevance_score']}] {item['title'][:50]}...", file=sys.stderr)
    
    print(f"Scraped {len(results)} relevant posts successfully.", file=sys.stderr)
    return results


def fetch_post_comments(subreddit, post_id, limit=5):
    """
    Fetch top comments for a specific post.
    """
    comments = []
    
    comments_url = f"https://old.reddit.com/r/{subreddit}/comments/{post_id}.json"
    params = {
        "limit": limit,
        "sort": "top",
        "depth": 1
    }
    
    try:
        response = requests.get(comments_url, headers=HEADERS, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        if len(data) >= 2:
            comments_listing = data[1].get("data", {}).get("children", [])
            
            for comment_data in comments_listing[:limit]:
                if comment_data.get("kind") != "t1":
                    continue
                    
                comment = comment_data.get("data", {})
                body = comment.get("body", "")
                
                if body in ["[deleted]", "[removed]", ""] or not body:
                    continue
                
                comment_id = comment.get("id", "")
                if not comment_id:
                    continue
                
                created_utc = comment.get("created_utc", 0)
                created_iso = datetime.fromtimestamp(created_utc, tz=timezone.utc).isoformat() if created_utc else datetime.now(timezone.utc).isoformat()
                
                comments.append({
                    "comment_id": comment_id,
                    "author": comment.get("author", "deleted"),
                    "text": body[:500],
                    "score": comment.get("score", 0),
                    "created_utc": created_iso
                })
                
    except requests.exceptions.RequestException as e:
        print(f"Error fetching comments for {post_id}: {e}", file=sys.stderr)
    except (json.JSONDecodeError, IndexError) as e:
        print(f"Error parsing comments for {post_id}: {e}", file=sys.stderr)
    
    return comments


def scrape_subreddit(subreddit, sort="hot", limit=10):
    """
    Scrape posts from a specific subreddit.
    """
    results = []
    
    url = f"https://old.reddit.com/r/{subreddit}/{sort}.json"
    params = {"limit": limit}
    
    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        posts = data.get("data", {}).get("children", [])
        
        for post_data in posts:
            post = post_data.get("data", {})
            post_id = post.get("id")
            
            if not post_id:
                continue
            
            permalink = post.get("permalink", "")
            full_url = f"https://www.reddit.com{permalink}" if permalink else ""
            
            created_utc = post.get("created_utc", 0)
            created_iso = datetime.fromtimestamp(created_utc, tz=timezone.utc).isoformat() if created_utc else datetime.now(timezone.utc).isoformat()
            
            results.append({
                "post_id": post_id,
                "title": post.get("title", "Untitled"),
                "url": full_url,
                "subreddit": post.get("subreddit", subreddit),
                "author": post.get("author", "deleted"),
                "score": post.get("score", 0),
                "comment_count": post.get("num_comments", 0),
                "created_utc": created_iso,
                "comments": []
            })
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching subreddit {subreddit}: {e}", file=sys.stderr)
    
    return results


if __name__ == "__main__":
    # Test the scraper
    keyword = "us mobile"
    if len(sys.argv) > 1:
        keyword = " ".join(sys.argv[1:])
    
    print(f"\n{'='*50}", file=sys.stderr)
    print(f"Testing Reddit JSON Scraper for: '{keyword}'", file=sys.stderr)
    print(f"Time filter: hour (last hour only)", file=sys.stderr)
    print(f"{'='*50}\n", file=sys.stderr)
    
    data = scrape_reddit(keyword, limit=10, fetch_comments=True, comments_per_post=3, time_filter="hour")
    
    # Output as JSON for pipeline
    print(json.dumps(data, indent=2))
