import time
import random
import json
import logging
from datetime import datetime
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("JobRunner")

def load_keywords(filepath="keywords.json"):
    """Loads keywords from a JSON file."""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"Keywords file not found at {filepath}")
        return []
    except json.JSONDecodeError:
        logger.error(f"Error decoding JSON from {filepath}")
        return []

def run_scrape(keyword):
    """
    Mock function to simulate the scraping job.
    In a real scenario, this would trigger the actual scraper.
    """
    logger.info(f"Starting scrape job for keyword: '{keyword}'")
    # Simulate some work being done
    # time.sleep(1) # Optional: simulate execution time
    logger.info(f"Finished scrape job for keyword: '{keyword}'")

def run_workflow():
    """
    Executes the scraping workflow for all keywords.
    Ensures one keyword is processed at a time with random delays.
    """
    logger.info("Starting new workflow execution execution cycle.")
    
    keywords = load_keywords()
    if not keywords:
        logger.warning("No keywords found to process.")
        return

    logger.info(f"Found {len(keywords)} keywords to process: {keywords}")

    for i, keyword in enumerate(keywords):
        run_scrape(keyword)
        
        # Don't sleep after the last keyword
        if i < len(keywords) - 1:
            delay = random.uniform(config.MIN_KEYWORD_DELAY, config.MAX_KEYWORD_DELAY)
            logger.info(f"Sleeping for {delay:.2f} seconds before next keyword...")
            time.sleep(delay)

    logger.info("Workflow execution cycle completed.")

if __name__ == "__main__":
    # Test run
    run_workflow()
