from ingestion import ingest_data
from datetime import datetime
import uuid

def seed_database():
    print("Seeding database with mock 'apple' data...")
    
    keyword = "apple"
    
    mock_posts = [
        {
            "post_id": "mock_1",
            "title": "Apple announces revolutionary new AI features for iOS 18",
            "url": "https://www.reddit.com/r/apple/comments/mock1/ai_features/",
            "subreddit": "apple",
            "author": "tim_cook_fan",
            "score": 15420,
            "comment_count": 3400,
            "created_utc": datetime.utcnow().isoformat(),
            "comments": [
                {
                    "comment_id": "c1",
                    "author": "tech_guru",
                    "text": "This is exactly what we were waiting for! The integration looks seamless.",
                    "score": 500,
                    "created_utc": datetime.utcnow().isoformat()
                },
                {
                    "comment_id": "c2",
                    "author": "android_user",
                    "text": "Takes them long enough, Android had this years ago.",
                    "score": -50,
                    "created_utc": datetime.utcnow().isoformat()
                }
            ]
        },
        {
            "post_id": "mock_2",
            "title": "MacBook Air M3 Review: Pure Performance",
            "url": "https://www.reddit.com/r/macbook/comments/mock2/m3_review/",
            "subreddit": "macbook",
            "author": "reviewer_steve",
            "score": 8900,
            "comment_count": 450,
            "created_utc": datetime.utcnow().isoformat(),
            "comments": []
        },
        {
            "post_id": "mock_3",
            "title": "Why I'm switching from iPhone to Pixel (and back again)",
            "url": "https://www.reddit.com/r/technology/comments/mock3/switching_phones/",
            "subreddit": "technology",
            "author": "phone_hopper",
            "score": 3200,
            "comment_count": 890,
            "created_utc": datetime.utcnow().isoformat(),
            "comments": [
                 {
                    "comment_id": "c3",
                    "author": "apple_sheep",
                    "text": "The ecosystem is just too sticky. I tried checking out but Siri pulled me back in... wait, Siri sucks.",
                    "score": 1200,
                    "created_utc": datetime.utcnow().isoformat()
                }
            ]
        }
    ]
    
    data_map = {keyword: mock_posts}
    ingest_data(data_map)
    print("Database seeded successfully!")

if __name__ == "__main__":
    seed_database()
