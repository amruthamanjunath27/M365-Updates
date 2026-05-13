"""Demo script to fetch and send service announcements to Teams."""
import json
import requests
from graph_client import GraphClient
from config import Config

def send_to_teams(message):
    """Send formatted message to Teams webhook."""
    payload = {
        "type": "message",
        "attachments": [{
            "contentType": "application/vnd.microsoft.card.adaptive",
            "content": {
                "type": "AdaptiveCard",
                "version": "1.2",
                "body": [
                    {
                        "type": "TextBlock",
                        "text": message["UpdateTitle"],
                        "weight": "Bolder",
                        "size": "Medium"
                    },
                    {
                        "type": "FactSet",
                        "facts": [
                            {"title": "Category", "value": message["Category"]},
                            {"title": "Action Required", "value": message["ActionRequired"]},
                            {"title": "Due By", "value": message["DueBy"]},
                            {"title": "Expected Change", "value": message["ExpectedChange"]}
                        ]
                    },
                    {
                        "type": "TextBlock",
                        "text": message["Summary"],
                        "wrap": True
                    }
                ]
            }
        }]
    }
    
    response = requests.post(Config.TEAMS_WEBHOOK_URL, json=payload)
    return response.status_code == 200

def main():
    """Demo function."""
    try:
        client = GraphClient()
        messages = client.get_service_announcements()
        
        if messages:
            # Send first message as demo
            success = send_to_teams(messages[0])
            print(f"Demo message sent: {success}")
            print(f"Message: {json.dumps(messages[0], indent=2)}")
        else:
            print("No messages found")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()