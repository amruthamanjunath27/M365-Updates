"""Send M365 notifications to Teams."""
import logging
from main import M365UpdateMonitor
from teams_notifier import TeamsNotifier

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def send_m365_notifications():
    """Fetch M365 updates and send to Teams."""
    try:
        # Initialize components
        monitor = M365UpdateMonitor()
        notifier = TeamsNotifier()
        
        # Fetch updates from last 24 hours
        logger.info("Fetching M365 updates...")
        result = monitor.run(since_hours=24)
        
        updates = result.get("updates", [])
        
        if not updates:
            logger.info("No new updates found")
            print("No new M365 updates found in the last 24 hours")
            return
        
        # Send to Teams
        logger.info(f"Sending {len(updates)} updates to Teams...")
        success = notifier.send_update_notification(updates)
        
        if success:
            print(f"Successfully sent {len(updates)} M365 updates to Teams!")
        else:
            print("Failed to send notifications to Teams")
            
    except Exception as e:
        logger.error(f"Error sending notifications: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    send_m365_notifications()