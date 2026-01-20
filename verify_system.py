import logging
import config
import scheduler
import sys

# Override config for testing purposes
config.MIN_WORKFLOW_INTERVAL = 0.1  # 6 seconds
config.MAX_WORKFLOW_INTERVAL = 0.2  # 12 seconds
config.MIN_KEYWORD_DELAY = 0.1      # 0.1 seconds
config.MAX_KEYWORD_DELAY = 0.3      # 0.3 seconds

# Configure logging to show up in stdout clearly
logging.basicConfig(level=logging.INFO, force=True)

print("Starting verification run with accelerated timing...")
print(f"Cycle Interval: {config.MIN_WORKFLOW_INTERVAL}-{config.MAX_WORKFLOW_INTERVAL} mins")
print(f"Keyword Delay: {config.MIN_KEYWORD_DELAY}-{config.MAX_KEYWORD_DELAY} secs")

try:
    # Run for 2 cycles only
    scheduler.start_scheduler(max_cycles=2)
    print("\nVerification passed: Scheduler completed 2 cycles.")
except Exception as e:
    print(f"\nVerification failed: {e}")
    sys.exit(1)
