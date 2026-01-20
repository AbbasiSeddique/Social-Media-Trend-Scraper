from supabase import create_client, Client
import backend_config
import logging
from datetime import datetime

# Initialize Supabase Client
supabase: Client = create_client(backend_config.SUPABASE_URL, backend_config.SUPABASE_SERVICE_KEY)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ingest_data(keywords_data):
    """
    Ingests scraped data into Supabase.
    keywords_data is a dictionary where key is the keyword strings, 
    and value is a list of result objects.
    
    Structure of result object expected:
    {
        "post_id": "...",
        "title": "...",
        "subreddit": "...",
        "author": "...",
        "url": "...",
        "score": 123,
        "comment_count": 45,
        "created_utc": "ISO string",
        "comments": [ ... ] (optional)
    }
    """
    
    for keyword, posts in keywords_data.items():
        logger.info(f"Ingesting {len(posts)} posts for keyword: {keyword}")
        
        for post in posts:
            try:
                # 1. Upsert Post
                post_data = {
                    "post_id": post["post_id"],
                    "keyword": keyword,
                    "title": post.get("title"),
                    "subreddit": post.get("subreddit"),
                    "author": post.get("author", "N/A"),
                    "post_url": post.get("url"),
                    "score": post.get("score", 0),
                    "comment_count": post.get("comment_count", 0),
                    "created_utc": post.get("created_utc", datetime.utcnow().isoformat()),
                    "scraped_at": datetime.utcnow().isoformat()
                }
                
                # Using upsert to handle duplicates
                data = supabase.table("posts").upsert(post_data).execute()
                
                # 2. Ingest Comments if available
                comments = post.get("comments", [])
                if comments:
                    comment_records = []
                    for c in comments:
                        comment_records.append({
                            "comment_id": c["comment_id"],
                            "post_id": post["post_id"],
                            "author": c.get("author", "N/A"),
                            "text": c.get("text", "")[:500], # Truncate for safety
                            "score": c.get("score", 0),
                            "created_utc": c.get("created_utc", datetime.utcnow().isoformat())
                        })
                    
                    if comment_records:
                        supabase.table("comments").upsert(comment_records).execute()
                        
            except Exception as e:
                logger.error(f"Error ingesting post {post['post_id']}: {e}")

if __name__ == "__main__":
    print("Ingestion module ready.")
