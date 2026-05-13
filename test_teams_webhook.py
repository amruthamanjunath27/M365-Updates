"""Test script to send sample updates to Teams webhook."""
import json
from datetime import datetime
from teams_notifier import TeamsNotifier

def test_teams_webhook():
    """Test Teams webhook with sample data."""
    
    # Create sample updates
    sample_updates = [
        {
            "id": "test-001",
            "title": "Microsoft Defender for Endpoint - New Threat Detection Capabilities",
            "product": "defender",
            "category": "Security Enhancement",
            "severity": "High",
            "risk": "high",
            "published": datetime.now().isoformat() + "Z",
            "lastModified": datetime.now().isoformat() + "Z",
            "summary": "Enhanced threat detection capabilities now available in Microsoft Defender for Endpoint, providing improved protection against advanced persistent threats and zero-day exploits.",
            "impact": "Organizations will benefit from enhanced security posture with improved detection of sophisticated attacks. May require policy updates and staff training.",
            "recommendedActions": [
                "Review and update security policies",
                "Train security team on new capabilities",
                "Test detection rules in pilot environment",
                "Monitor for false positives during initial rollout"
            ],
            "testPlan": [
                "Deploy to test environment first",
                "Validate detection accuracy",
                "Check integration with existing SIEM tools",
                "Verify alert notifications are working"
            ],
            "complianceTags": ["SOC2", "ISO27001", "NIST"],
            "rawUrl": "https://admin.microsoft.com/test"
        },
        {
            "id": "test-002", 
            "title": "Microsoft Intune - Enhanced Device Compliance Policies",
            "product": "intune",
            "category": "Policy Update",
            "severity": "Medium",
            "risk": "medium",
            "published": datetime.now().isoformat() + "Z",
            "lastModified": datetime.now().isoformat() + "Z",
            "summary": "New compliance policy options for mobile device management, including enhanced encryption requirements and app protection policies.",
            "impact": "Improved device security compliance but may affect user experience on older devices. Some devices may require updates or replacement.",
            "recommendedActions": [
                "Audit current device inventory",
                "Update compliance policies gradually",
                "Communicate changes to end users",
                "Prepare help desk for increased support requests"
            ],
            "testPlan": [
                "Test with pilot group of devices",
                "Validate policy enforcement",
                "Check user experience impact",
                "Test exception handling processes"
            ],
            "complianceTags": ["GDPR", "HIPAA"],
            "rawUrl": "https://admin.microsoft.com/test"
        }
    ]
    
    print("Testing Teams webhook with sample updates...")
    print(f"Sample updates: {len(sample_updates)}")
    
    # Initialize Teams notifier
    notifier = TeamsNotifier()
    
    # Send notification
    success = notifier.send_update_notification(sample_updates)
    
    if success:
        print("[SUCCESS] Teams notification sent successfully!")
        print("Check your Teams channel for the notification.")
    else:
        print("[ERROR] Failed to send Teams notification.")
        print("Check webhook URL and network connectivity.")
    
    return success

if __name__ == "__main__":
    test_teams_webhook()