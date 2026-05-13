"""Scheduler to run main.py every 3 hours."""
import schedule
import time
import subprocess
import logging
import os
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_main():
    """Execute main.py and log the results."""
    try:
        logger.info("Starting scheduled execution of main.py")
        
        # Get the directory of this script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        main_py_path = os.path.join(script_dir, "main.py")
        
        # Run main.py
        result = subprocess.run(
            ["python", main_py_path],
            cwd=script_dir,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode == 0:
            logger.info("main.py executed successfully")
            if result.stdout:
                logger.info(f"Output: {result.stdout}")
        else:
            logger.error(f"main.py failed with return code {result.returncode}")
            if result.stderr:
                logger.error(f"Error: {result.stderr}")
                
    except subprocess.TimeoutExpired:
        logger.error("main.py execution timed out after 5 minutes")
    except Exception as e:
        logger.error(f"Error running main.py: {e}")

def main():
    """Main scheduler loop."""
    logger.info("Starting M365 Update Monitor Scheduler")
    logger.info("Will run main.py every 3 hours")
    
    # Schedule the job every 3 hours
    schedule.every(3).hours.do(run_main)
    
    # Run once immediately
    logger.info("Running initial execution")
    run_main()
    
    # Keep the scheduler running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

if __name__ == "__main__":
    main()