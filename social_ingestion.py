"""
Social Media Ingestion Module
-----------------------------
Handles ingestion of X (Twitter) and Facebook posts into Supabase.
"""

from supabase import create_client, Client
import backend_config
import logging
from datetime import datetime

# Initialize Supabase Client
supabase: Client = create_client(backend_config.SUPABASE_URL, backend_config.SUPABASE_SERVICE_KEY)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def ingest_x_posts(keyword, posts):
    """
    Ingest X (Twitter) posts into Supabase.
    
    Args:
        keyword: The search keyword used
        posts: List of post dictionaries from x_scraper
    """
    if not posts:
        logger.info(f"No X posts to ingest for keyword: {keyword}")
        return
    
    logger.info(f"Ingesting {len(posts)} X posts for keyword: {keyword}")
    
    for post in posts:
        try:
            post_data = {
                "post_id": post["post_id"],
                "keyword": keyword,
                "username": post.get("username", ""),
                "display_name": post.get("display_name", ""),
                "text": post.get("text", "")[:1000],  # Truncate for safety
                "likes": post.get("likes", 0),
                "retweets": post.get("retweets", 0),
                "replies": post.get("replies", 0),
                "post_url": post.get("post_url", ""),
                "created_at": post.get("created_at", datetime.utcnow().isoformat()),
                "scraped_at": datetime.utcnow().isoformat()
            }
            
            # Upsert to handle duplicates
            supabase.table("x_posts").upsert(post_data).execute()
            
        except Exception as e:
            logger.error(f"Error ingesting X post {post.get('post_id')}: {e}")


def ingest_facebook_posts(keyword, posts):
    """
    Ingest Facebook posts into Supabase.
    
    Args:
        keyword: The search keyword used
        posts: List of post dictionaries from fb_scraper
    """
    if not posts:
        logger.info(f"No Facebook posts to ingest for keyword: {keyword}")
        return
    
    logger.info(f"Ingesting {len(posts)} Facebook posts for keyword: {keyword}")
    
    for post in posts:
        try:
            post_data = {
                "post_id": post["post_id"],
                "keyword": keyword,
                "page_name": post.get("page_name", ""),
                "text": post.get("text", "")[:1000],
                "likes": post.get("likes", 0),
                "comments_count": post.get("comments_count", 0),
                "shares": post.get("shares", 0),
                "post_url": post.get("post_url", ""),
                "created_at": post.get("created_at", datetime.utcnow().isoformat()),
                "scraped_at": datetime.utcnow().isoformat()
            }
            
            # Upsert to handle duplicates
            supabase.table("facebook_posts").upsert(post_data).execute()
            
        except Exception as e:
            logger.error(f"Error ingesting Facebook post {post.get('post_id')}: {e}")


def fetch_x_posts(keyword, limit=15):
    """
    Fetch X posts from database for a keyword.
    """
    try:
        result = supabase.table("x_posts")\
            .select("*")\
            .ilike("keyword", f"%{keyword}%")\
            .order("scraped_at", desc=True)\
            .limit(limit)\
            .execute()
        return result.data or []
    except Exception as e:
        logger.error(f"Error fetching X posts: {e}")
        return []


def fetch_facebook_posts(keyword, limit=15):
    """
    Fetch Facebook posts from database for a keyword.
    """
    try:
        result = supabase.table("facebook_posts")\
            .select("*")\
            .ilike("keyword", f"%{keyword}%")\
            .order("scraped_at", desc=True)\
            .limit(limit)\
            .execute()
        return result.data or []
    except Exception as e:
        logger.error(f"Error fetching Facebook posts: {e}")
        return []


if __name__ == "__main__":
    print("Social ingestion module ready.")
