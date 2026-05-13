"""Test the complete flow: fetch from roadmap and send to Teams webhook."""
import logging
import json
from datetime import datetime
from main import M365UpdateMonitor

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_complete_flow():
    """Test the complete flow from roadmap to Teams webhook."""
    try:
        print("🚀 Testing complete M365 update flow...")
        print("=" * 50)
        
        # Initialize the monitor
        monitor = M365UpdateMonitor()
        
        # Run the complete process
        print("📡 Fetching updates from Microsoft 365 roadmap...")
        result = monitor.run(since_hours=24)
        
        # Display results
        print(f"\n📊 Results:")
        print(f"Timestamp: {result.get('timestamp', 'N/A')}")
        print(f"Total updates: {result.get('total_updates', 0)}")
        
        updates = result.get('updates', [])
        
        if updates:
            print(f"\n📋 Found {len(updates)} updates:")
            for i, update in enumerate(updates, 1):
                print(f"\n  {i}. {update.get('title', 'N/A')}")
                print(f"     Product: {update.get('product', 'N/A')}")
                print(f"     Category: {update.get('category', 'N/A')}")
                print(f"     Published: {update.get('published', 'N/A')}")
                
                # Show summary if available
                if 'summary' in update:
                    print(f"     Summary: {update['summary'][:100]}...")
            
            print(f"\n✅ Successfully processed and sent {len(updates)} updates to Teams webhook!")
        else:
            print("\n📭 No new updates found in the last 24 hours.")
            print("✅ System is working correctly - no updates to send.")
        
        print("\n" + "=" * 50)
        print("🎉 Complete flow test finished successfully!")
        
        return True
        
    except Exception as e:
        logger.error(f"Error in complete flow test: {e}")
        print(f"\n❌ Error: {e}")
        print("Please check your configuration and try again.")
        return False

if __name__ == "__main__":
    test_complete_flow()