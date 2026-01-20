from ingestion import supabase
import json

def check_data():
    print("Querying Supabase for latest posts...")
    response = supabase.table("posts").select("*").order("scraped_at", desc=True).limit(5).execute()
    
    posts = response.data
    print(f"Found {len(posts)} posts.")
    for p in posts:
        print(f"- [{p['post_id']}] {p['title']} (Author: {p['author']})")

if __name__ == "__main__":
    check_data()
