"""Test script for Microsoft 365 Roadmap client."""
import logging
from datetime import datetime, timedelta
from roadmap_client import RoadmapClient

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_roadmap_client():
    """Test the roadmap client functionality."""
    try:
        logger.info("Testing Microsoft 365 Roadmap client...")
        
        client = RoadmapClient()
        
        # Test fetching updates from the last 24 hours
        since_date = datetime.utcnow() - timedelta(hours=24)
        updates = client.get_updates(since_date)
        
        logger.info(f"Successfully fetched {len(updates)} updates")
        
        # Display the updates
        for i, update in enumerate(updates, 1):
            print(f"\n--- Update {i} ---")
            print(f"ID: {update.get('id', 'N/A')}")
            print(f"Title: {update.get('title', 'N/A')}")
            print(f"Product: {update.get('product', 'N/A')}")
            print(f"Category: {update.get('category', 'N/A')}")
            print(f"Published: {update.get('published', 'N/A')}")
            print(f"URL: {update.get('rawUrl', 'N/A')}")
            
            raw_data = update.get('raw', {})
            if isinstance(raw_data, dict) and 'description' in raw_data:
                print(f"Description: {raw_data['description']}")
        
        return True
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_roadmap_client()
    if success:
        print("\n✅ Roadmap client test completed successfully!")
    else:
        print("\n❌ Roadmap client test failed!")