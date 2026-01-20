"""
Social Media Scraper API Server
--------------------------------
FastAPI server that provides endpoints to scrape Reddit, X, and Facebook on-demand.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

# Import scrapers
from json_scraper import scrape_reddit
from ingestion import ingest_data

# X and Facebook scrapers (with graceful handling if not available)
try:
    from x_scraper import scrape_x
    X_AVAILABLE = True
except Exception as e:
    X_AVAILABLE = False
    scrape_x = None
    print(f"Warning: X scraper not available: {e}")

try:
    from fb_scraper import scrape_facebook
    FB_AVAILABLE = True
except Exception as e:
    FB_AVAILABLE = False
    scrape_facebook = None
    print(f"Warning: Facebook scraper not available: {e}")

try:
    from social_ingestion import ingest_x_posts, ingest_facebook_posts
    SOCIAL_INGESTION_AVAILABLE = True
except Exception as e:
    SOCIAL_INGESTION_AVAILABLE = False
    ingest_x_posts = None
    ingest_facebook_posts = None
    print(f"Warning: Social ingestion not available: {e}")

app = FastAPI(title="Social Media Scraper API", version="2.0.0")

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== Models ==============

class ScrapeRequest(BaseModel):
    keyword: str
    limit: Optional[int] = 10
    fetch_comments: Optional[bool] = True
    time_filter: Optional[str] = "day"  # hour, day, week

class ScrapeResponse(BaseModel):
    success: bool
    keyword: str
    posts_scraped: int
    message: str
    platform: str = "reddit"
    time_filter: Optional[str] = "day"

class MultiPlatformResponse(BaseModel):
    success: bool
    keyword: str
    reddit_posts: int = 0
    x_posts: int = 0
    facebook_posts: int = 0
    message: str


# ============== Endpoints ==============

@app.get("/")
def root():
    platforms = ["reddit"]
    if X_AVAILABLE:
        platforms.append("x")
    if FB_AVAILABLE:
        platforms.append("facebook")
    return {
        "status": "ok",
        "message": "Social Media Scraper API",
        "platforms": platforms
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "reddit": True,
        "x": X_AVAILABLE,
        "facebook": FB_AVAILABLE
    }


# ============== Reddit ==============

@app.post("/scrape", response_model=ScrapeResponse)
@app.post("/scrape/reddit", response_model=ScrapeResponse)
def scrape_reddit_endpoint(request: ScrapeRequest):
    """Scrape Reddit for a keyword."""
    try:
        keyword = request.keyword.strip()
        if not keyword:
            raise HTTPException(status_code=400, detail="Keyword cannot be empty")
        
        time_filter = request.time_filter or "day"
        print(f"API: Scraping Reddit for '{keyword}' (time: {time_filter})...")
        
        posts = scrape_reddit(
            keyword, 
            limit=request.limit, 
            fetch_comments=request.fetch_comments,
            comments_per_post=5,
            time_filter=time_filter
        )
        
        if not posts:
            return ScrapeResponse(
                success=True,
                keyword=keyword,
                posts_scraped=0,
                message=f"No Reddit posts found for '{keyword}'",
                platform="reddit",
                time_filter=time_filter
            )
        
        data_map = {keyword: posts}
        ingest_data(data_map)
        
        return ScrapeResponse(
            success=True,
            keyword=keyword,
            posts_scraped=len(posts),
            message=f"Scraped {len(posts)} Reddit posts",
            platform="reddit",
            time_filter=time_filter
        )
        
    except Exception as e:
        print(f"Reddit API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== X (Twitter) ==============

@app.post("/scrape/x", response_model=ScrapeResponse)
async def scrape_x_endpoint(request: ScrapeRequest):
    """Scrape X (Twitter) for a keyword."""
    if not X_AVAILABLE:
        return ScrapeResponse(
            success=False,
            keyword=request.keyword,
            posts_scraped=0,
            message="X scraper not available. Install ntscraper: pip install ntscraper",
            platform="x"
        )
    
    try:
        keyword = request.keyword.strip()
        if not keyword:
            raise HTTPException(status_code=400, detail="Keyword cannot be empty")
        
        print(f"API: Scraping X for '{keyword}'...")
        
        # Await the async scraper
        posts = await scrape_x(keyword, limit=request.limit)
        
        if not posts:
            return ScrapeResponse(
                success=True,
                keyword=keyword,
                posts_scraped=0,
                message=f"No X posts found for '{keyword}'",
                platform="x"
            )
        
        if SOCIAL_INGESTION_AVAILABLE:
            ingest_x_posts(keyword, posts)
        
        return ScrapeResponse(
            success=True,
            keyword=keyword,
            posts_scraped=len(posts),
            message=f"Scraped {len(posts)} X posts",
            platform="x"
        )
        
    except Exception as e:
        print(f"X API Error: {e}")
        return ScrapeResponse(
            success=False,
            keyword=request.keyword,
            posts_scraped=0,
            message=f"X scraper error: {str(e)}",
            platform="x"
        )


# ============== Facebook ==============

@app.post("/scrape/facebook", response_model=ScrapeResponse)
def scrape_facebook_endpoint(request: ScrapeRequest):
    """Scrape Facebook for a keyword."""
    if not FB_AVAILABLE:
        return ScrapeResponse(
            success=False,
            keyword=request.keyword,
            posts_scraped=0,
            message="Facebook scraper not available. Install playwright: pip install playwright && playwright install chromium",
            platform="facebook"
        )
    
    try:
        keyword = request.keyword.strip()
        if not keyword:
            raise HTTPException(status_code=400, detail="Keyword cannot be empty")
        
        print(f"API: Scraping Facebook for '{keyword}'...")
        
        posts = scrape_facebook(keyword, limit=request.limit)
        
        if not posts:
            return ScrapeResponse(
                success=True,
                keyword=keyword,
                posts_scraped=0,
                message=f"No Facebook posts found for '{keyword}' (login may be required)",
                platform="facebook"
            )
        
        if SOCIAL_INGESTION_AVAILABLE:
            ingest_facebook_posts(keyword, posts)
        
        return ScrapeResponse(
            success=True,
            keyword=keyword,
            posts_scraped=len(posts),
            message=f"Scraped {len(posts)} Facebook posts",
            platform="facebook"
        )
        
    except Exception as e:
        print(f"Facebook API Error: {e}")
        return ScrapeResponse(
            success=False,
            keyword=request.keyword,
            posts_scraped=0,
            message=f"Facebook scraper error: {str(e)}",
            platform="facebook"
        )


# ============== Multi-Platform ==============

@app.post("/scrape/all", response_model=MultiPlatformResponse)
async def scrape_all_platforms(request: ScrapeRequest):
    """Scrape all available platforms for a keyword."""
    keyword = request.keyword.strip()
    if not keyword:
        raise HTTPException(status_code=400, detail="Keyword cannot be empty")
    
    print(f"API: Scraping ALL platforms for '{keyword}'...")
    
    reddit_count = 0
    x_count = 0
    fb_count = 0
    messages = []
    
    # Reddit
    try:
        reddit_result = scrape_reddit_endpoint(request)
        reddit_count = reddit_result.posts_scraped
        messages.append(f"Reddit: {reddit_count}")
    except Exception as e:
        messages.append(f"Reddit: Error - {e}")
    
    # X
    if X_AVAILABLE:
        try:
            # Await the endpoint directly
            x_result = await scrape_x_endpoint(request)
            x_count = x_result.posts_scraped
            messages.append(f"X: {x_count}")
        except Exception as e:
            messages.append(f"X: Error - {e}")
    
    # Facebook
    if FB_AVAILABLE:
        try:
            fb_result = scrape_facebook_endpoint(request)
            fb_count = fb_result.posts_scraped
            messages.append(f"Facebook: {fb_count}")
        except Exception as e:
            messages.append(f"Facebook: Error - {e}")
    
    total = reddit_count + x_count + fb_count
    
    return MultiPlatformResponse(
        success=True,
        keyword=keyword,
        reddit_posts=reddit_count,
        x_posts=x_count,
        facebook_posts=fb_count,
        message=f"Total: {total} posts | " + " | ".join(messages)
    )


# ============== Quick Test Endpoints ==============

@app.get("/scrape/{keyword}")
def scrape_keyword_get(keyword: str, limit: int = 10):
    """Quick GET endpoint for Reddit scraping."""
    return scrape_reddit_endpoint(ScrapeRequest(keyword=keyword, limit=limit))

@app.get("/scrape/x/{keyword}")
def scrape_x_get(keyword: str, limit: int = 10):
    """Quick GET endpoint for X scraping."""
    return scrape_x_endpoint(ScrapeRequest(keyword=keyword, limit=limit))


if __name__ == "__main__":
    print("="*60)
    print("Starting Social Media Scraper API on http://localhost:8000")
    print(f"  Reddit: ✓ Available")
    print(f"  X (Twitter): {'✓ Available' if X_AVAILABLE else '✗ Not installed'}")
    print(f"  Facebook: {'✓ Available' if FB_AVAILABLE else '✗ Not installed'}")
    print("="*60)
    uvicorn.run(app, host="0.0.0.0", port=8000)
