"""Teams notification client for Microsoft 365 updates."""
import logging
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
import requests
from config import Config

logger = logging.getLogger(__name__)

class TeamsNotifier:
    """Teams webhook notification client."""
    
    def __init__(self):
        """Initialize Teams notifier."""
        self.webhook_url = Config.TEAMS_WEBHOOK_URL
        self.history_file = "update_history.json"
        self._load_history()
    
    def send_update_notification(self, updates: List[Dict[str, Any]]) -> bool:
        """Send update notification to Teams channel."""
        if not self.webhook_url or not updates:
            return False
        
        try:
            # Store current updates in history
            self._store_updates(updates)
            
            # Get historical context
            historical_updates = self._get_historical_context()
            
            card = self._build_adaptive_card(updates, historical_updates)
            
            response = requests.post(
                self.webhook_url,
                json=card,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            response.raise_for_status()
            
            logger.info(f"Successfully sent Teams notification for {len(updates)} updates")
            return True
            
        except Exception as e:
            logger.error(f"Error sending Teams notification: {e}")
            return False
    
    def _build_adaptive_card(self, updates: List[Dict[str, Any]], historical_updates: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Build adaptive card for Teams notification with specified format."""
        formatted_updates = []
        
        for update in updates:
            formatted_update = {
                "UpdateTitle": update.get('title', 'Microsoft 365 Update'),
                "Summary": update.get('summary', 'Update details available'),
                "Category": self._get_category(update),
                "ActionRequired": self._get_action_required(update),
                "DueBy": self._get_due_date(update),
                "ExpectedChange": update.get('impact', 'Changes to be determined')
            }
            formatted_updates.append(formatted_update)
        
        # Build message with formatted updates
        message_text = f"**Microsoft 365 Updates - {len(updates)} new updates**\n\n"
        
        for i, update in enumerate(formatted_updates, 1):
            clean_summary = self._clean_text(update['Summary'][:100])
            clean_action = self._clean_text(update['ActionRequired'])
            clean_change = self._clean_text(update['ExpectedChange'][:100])
            
            message_text += f"""**Update #{i}:**

UpdateTitle: {update['UpdateTitle']}
Summary: {clean_summary}...
Category: {update['Category']}
ActionRequired: {clean_action}
DueBy: {update['DueBy']}
ExpectedChange: {clean_change}...

---

"""
        
        return {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "themeColor": "0076D7",
            "summary": f"Microsoft 365 Updates - {len(updates)} new updates",
            "sections": [{
                "activityTitle": "Microsoft 365 Updates",
                "activitySubtitle": f"Report - {datetime.now().strftime('%B %d, %Y')}",
                "text": message_text,
                "markdown": True
            }]
        }
    
    def _get_category(self, update: Dict[str, Any]) -> str:
        """Get category based on update risk and type."""
        risk = update.get('risk', 'low')
        if risk == 'high':
            return 'Action Required'
        elif risk == 'medium':
            return 'Review Required'
        return 'Information Only'
    
    def _get_action_required(self, update: Dict[str, Any]) -> str:
        """Get action required from recommended actions."""
        actions = update.get('recommendedActions', [])
        if actions:
            return actions[0]  # First action
        return 'Review update details'
    
    def _get_due_date(self, update: Dict[str, Any]) -> str:
        """Get due date for action."""
        risk = update.get('risk', 'low')
        if risk == 'high':
            return 'Within 30 days'
        elif risk == 'medium':
            return 'Within 60 days'
        return 'No specific deadline'
    
    def _clean_text(self, text: str) -> str:
        """Clean text by removing unwanted characters and brackets."""
        if not text:
            return text
        # Remove brackets, quotes, and clean up text
        cleaned = text.replace('[', '').replace(']', '').replace('"', '').replace('{', '').replace('}', '')
        cleaned = cleaned.replace('\n', ' ').replace('\t', ' ')
        # Remove extra spaces
        cleaned = ' '.join(cleaned.split())
        return cleaned
    
    def _format_date(self, date_str: str) -> str:
        """Format date string to human readable format."""
        try:
            if date_str:
                dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                return dt.strftime('%B %d, %Y at %I:%M %p UTC')
        except:
            pass
        return 'Date not available'
    
    def _format_actions(self, actions: List[str]) -> str:
        """Format action list into bullet points."""
        if not actions:
            return '• No specific actions recommended'
        return '\n'.join([f'• {action}' for action in actions[:5]])
    
    def _load_history(self):
        """Load update history from file."""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    self.history = json.load(f)
            else:
                self.history = {"intune": [], "defender": [], "purview": []}
        except Exception as e:
            logger.error(f"Error loading history: {e}")
            self.history = {"intune": [], "defender": [], "purview": []}
    
    def _store_updates(self, updates: List[Dict[str, Any]]):
        """Store updates in history."""
        try:
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M")
            
            for update in updates:
                product = update.get('product', 'unknown').lower()
                if product in self.history:
                    # Add to history with timestamp
                    history_entry = {
                        "title": update.get('title', 'Unknown'),
                        "date": current_date,
                        "risk": update.get('risk', 'unknown'),
                        "id": update.get('id', '')
                    }
                    
                    # Avoid duplicates
                    existing_ids = [h.get('id') for h in self.history[product]]
                    if update.get('id') not in existing_ids:
                        self.history[product].append(history_entry)
                        
                        # Keep only last 50 entries per product
                        if len(self.history[product]) > 50:
                            self.history[product] = self.history[product][-50:]
            
            # Save to file
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error storing updates: {e}")
    
    def _get_historical_context(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get historical context for the last 30 days."""
        try:
            cutoff_date = datetime.now() - timedelta(days=30)
            filtered_history = {}
            
            for product, updates in self.history.items():
                filtered_updates = []
                for update in updates:
                    try:
                        update_date = datetime.strptime(update.get('date', ''), "%Y-%m-%d %H:%M")
                        if update_date >= cutoff_date:
                            filtered_updates.append(update)
                    except:
                        # Include updates with invalid dates
                        filtered_updates.append(update)
                
                filtered_history[product] = filtered_updates
            
            return filtered_history
            
        except Exception as e:
            logger.error(f"Error getting historical context: {e}")
            return self.history