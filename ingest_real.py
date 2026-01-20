import json
from ingestion import ingest_data

def ingest_real_data():
    print("Ingesting real data from JSON...")
    
    with open("real_data.json", "r", encoding="utf-8") as f:
        posts = json.load(f)
        
    # Transform structure to match scraper output if needed
    # The JSON is already in good format, but lets ensure keys match ingestion expectation
    # Ingestion expects: { "keyword": [list of items] }
    
    # Add dummy post_id extraction if url exists
    for p in posts:
        if "post_id" not in p and "url" in p:
             parts = p["url"].split("/comments/")
             if len(parts) > 1:
                 p["post_id"] = parts[1].split("/")[0]
             else:
                 p["post_id"] = "unknown_" + p["title"][:5]
    
    keyword = "apple"
    data_map = {keyword: posts}
    
    ingest_data(data_map)
    print("Real data ingestion complete.")

if __name__ == "__main__":
    ingest_real_data()
