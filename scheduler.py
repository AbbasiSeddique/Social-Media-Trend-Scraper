import time
import random
import logging
import config
from job_runner import run_workflow

# Configure logging (using the same config as job_runner for consistency)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("Scheduler")

def start_scheduler(max_cycles=None):
    """
    Runs the workflow periodically between MIN_WORKFLOW_INTERVAL and MAX_WORKFLOW_INTERVAL.
    :param max_cycles: Optional integer to limit the number of runs (useful for testing).
    """
    logger.info("Scheduler started.")
    
    cycles_run = 0
    while True:
        if max_cycles is not None and cycles_run >= max_cycles:
            logger.info(f"Reached maximum cycles ({max_cycles}). Stopping scheduler.")
            break

        try:
            # Run the scraping workflow
            run_workflow()
            cycles_run += 1
            
            # Calculate wait time for the next run
            wait_minutes = random.uniform(config.MIN_WORKFLOW_INTERVAL, config.MAX_WORKFLOW_INTERVAL)
            wait_seconds = wait_minutes * 60
            
            logger.info(f"Cycle finished. Waiting for {wait_minutes:.2f} minutes ({wait_seconds:.0f} seconds) before next run.")
            
            # Sleep until next run
            time.sleep(wait_seconds)
            
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user.")
            break
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}")
            # Prevent infinite rapid loop in case of error
            time.sleep(60)

if __name__ == "__main__":
    start_scheduler()
