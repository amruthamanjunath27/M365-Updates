"""Send M365 monitoring output to Teams webhook."""
import json
import requests
from datetime import datetime
from config import Config

def send_to_webhook(output_data):
    """Send output data to Teams webhook."""
    webhook_url = Config.TEAMS_WEBHOOK_URL
    
    if not webhook_url:
        print("No webhook URL configured")
        return False
    
    # Create Teams message card
    card = {
        "@type": "MessageCard",
        "@context": "http://schema.org/extensions",
        "themeColor": "0076D7",
        "summary": "M365 Monitoring Report",
        "sections": [
            {
                "activityTitle": "🔍 Microsoft 365 Monitoring Report",
                "activitySubtitle": f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
                "text": f"""## Monitoring Results

**Timestamp:** {output_data.get('timestamp', 'N/A')}
**Total Updates Found:** {output_data.get('total_updates', 0)}

### Status
- Monitoring system is running successfully
- Scanned Microsoft 365 Roadmap for updates
- Filtered for relevant products: Intune, Defender, Purview

### Output Data
```json
{json.dumps(output_data, indent=2)}
```

*This is an automated report from the M365 Update Monitoring System*
""",
                "markdown": True
            }
        ]
    }
    
    try:
        response = requests.post(
            webhook_url,
            json=card,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        response.raise_for_status()
        print(f"Successfully sent output to Teams webhook")
        print(f"Response status: {response.status_code}")
        return True
        
    except Exception as e:
        print(f"Error sending to webhook: {e}")
        return False

def main():
    """Main function to run monitoring and send to webhook."""
    # Sample output data (you can replace this with actual monitoring results)
    output_data = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "total_updates": 0,
        "updates": [],
        "status": "completed",
        "message": "M365 monitoring completed successfully - no new relevant updates found"
    }
    
    print("Sending M365 monitoring output to Teams webhook...")
    success = send_to_webhook(output_data)
    
    if success:
        print("Output successfully sent to team webhook!")
    else:
        print("Failed to send output to webhook")

if __name__ == "__main__":
    main()