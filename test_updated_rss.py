"""Test the updated RSS client that fetches from Microsoft 365 roadmap."""
import logging
from datetime import datetime, timedelta
from rss_client import RSSClient

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_updated_rss_client():
    """Test the updated RSS client."""
    try:
        # Initialize the RSS client (now fetches from roadmap)
        client = RSSClient()
        
        # Test fetching updates from the last 24 hours
        since_date = datetime.utcnow() - timedelta(hours=24)
        logger.info(f"Fetching updates since: {since_date}")
        
        updates = client.get_updates(since_date)
        
        logger.info(f"Retrieved {len(updates)} updates")
        
        # Display the updates
        for i, update in enumerate(updates, 1):
            print(f"\n--- Update {i} ---")
            print(f"ID: {update.get('id', 'N/A')}")
            print(f"Title: {update.get('title', 'N/A')}")
            print(f"Product: {update.get('product', 'N/A')}")
            print(f"Category: {update.get('category', 'N/A')}")
            print(f"Published: {update.get('published', 'N/A')}")
            print(f"URL: {update.get('rawUrl', 'N/A')}")
            
            # Show description if available
            raw_data = update.get('raw', {})
            if 'description' in raw_data:
                print(f"Description: {raw_data['description']}")
        
        print(f"\n✅ Successfully fetched {len(updates)} updates from Microsoft 365 roadmap!")
        return True
        
    except Exception as e:
        logger.error(f"Error testing RSS client: {e}")
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_updated_rss_client()