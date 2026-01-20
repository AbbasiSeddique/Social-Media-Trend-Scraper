from json_scraper import scrape_reddit
from ingestion import ingest_data
import sys

def run_pipeline(keyword):
    print(f"--- Starting Pipeline for '{keyword}' ---")
    
    # 1. Scrape
    print("Scraping...")
    results = scrape_reddit(keyword)
    print(f"Scraped {len(results)} posts.")
    
    if not results:
        print("No results found. Exiting.")
        return

    # 2. Ingest
    print("Ingesting to Supabase...")
    data_map = {keyword: results}
    ingest_data(data_map)
    print("Ingestion complete.")

if __name__ == "__main__":
    keyword = "apple"
    if len(sys.argv) > 1:
        keyword = sys.argv[1]
    run_pipeline(keyword)
