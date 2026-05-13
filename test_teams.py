"""Test Teams notification functionality."""
import json
from teams_notifier import TeamsNotifier
from config import Config

def test_teams_notification():
    """Test sending a Teams notification."""
    print(f"Teams webhook URL: {Config.TEAMS_WEBHOOK_URL}")
    
    # Sample update data
    test_updates = [
        {
            "id": "test-001",
            "title": "Test Microsoft Defender Update",
            "product": "defender",
            "risk": "high",
            "summary": "This is a test notification"
        }
    ]
    
    notifier = TeamsNotifier()
    
    if not Config.TEAMS_WEBHOOK_URL:
        print("[ERROR] No Teams webhook URL configured")
        return False
    
    if "teams.microsoft.com/l/channel" in Config.TEAMS_WEBHOOK_URL:
        print("[ERROR] Invalid webhook URL - this is a channel link, not a webhook URL")
        print("You need to create an Incoming Webhook connector in your Teams channel")
        return False
    
    try:
        result = notifier.send_update_notification(test_updates)
        if result:
            print("[SUCCESS] Teams notification sent successfully!")
        else:
            print("[ERROR] Failed to send Teams notification")
        return result
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return False

if __name__ == "__main__":
    test_teams_notification()