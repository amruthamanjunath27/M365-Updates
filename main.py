"""Main application for Microsoft 365 update monitoring."""
import logging
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
from config import Config
from rss_client import RSSClient
from summarizer import UpdateSummarizer
from teams_notifier import TeamsNotifier

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class M365UpdateMonitor:
    """Main application for monitoring Microsoft 365 updates."""
    
    def __init__(self):
        """Initialize the update monitor."""
        if not Config.validate():
            raise ValueError("Missing required configuration. Check environment variables.")
        
        self.rss_client = RSSClient()
        self.summarizer = UpdateSummarizer()
        self.teams_notifier = TeamsNotifier()
    
    def fetch_updates(self, since_hours: int = 24) -> List[Dict[str, Any]]:
        """Fetch updates from Microsoft 365 Roadmap."""
        since_date = datetime.utcnow() - timedelta(hours=since_hours)
        all_updates = []
        
        try:
            roadmap_updates = self.rss_client.get_updates(since_date)
            all_updates.extend(roadmap_updates)
            logger.info(f"Fetched {len(roadmap_updates)} updates from Microsoft 365 Roadmap")
        except Exception as e:
            logger.error(f"Error fetching roadmap updates: {e}")
        
        return all_updates
    
    def process_updates(self, updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process and summarize updates."""
        if not updates:
            return []
        
        logger.info(f"Processing {len(updates)} updates")
        summarized_updates = self.summarizer.summarize_batch(updates)
        
        logger.info(f"Sending all {len(summarized_updates)} updates to Teams")
        return summarized_updates
    
    def run(self, since_hours: int = 24) -> Dict[str, Any]:
        """Run the complete update monitoring process."""
        logger.info("Starting M365 update monitoring")
        
        updates = self.fetch_updates(since_hours)
        processed_updates = self.process_updates(updates)
        
        # Send Teams notification if updates found
        if processed_updates:
            try:
                notification_sent = self.teams_notifier.send_update_notification(processed_updates)
                if notification_sent:
                    logger.info("Teams notification sent successfully")
                else:
                    logger.warning("Failed to send Teams notification")
            except Exception as e:
                logger.error(f"Error sending Teams notification: {e}")
        
        result = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "total_updates": len(processed_updates),
            "updates": processed_updates
        }
        
        logger.info(f"Monitoring complete. Found {len(processed_updates)} updates")
        return result

def main():
    """Main entry point."""
    try:
        monitor = M365UpdateMonitor()
        result = monitor.run()
        
        # Output results
        print(json.dumps(result, indent=2))
        
    except Exception as e:
        logger.error(f"Application error: {e}")
        raise

if __name__ == "__main__":
    main()