"""Microsoft Graph API client for fetching service announcements."""
import logging
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
import requests
import msal
from config import Config

logger = logging.getLogger(__name__)

class GraphClient:
    """Microsoft Graph API client for service announcements."""
    
    def __init__(self):
        """Initialize Graph client with MSAL authentication."""
        self.tenant_id = Config.GRAPH_TENANT_ID
        self.client_id = Config.GRAPH_CLIENT_ID
        self.client_secret = Config.GRAPH_CLIENT_SECRET
        self.authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        self.scope = ["https://graph.microsoft.com/.default"]
        self.base_url = "https://graph.microsoft.com/v1.0"
        
        self.app = msal.ConfidentialClientApplication(
            self.client_id,
            authority=self.authority,
            client_credential=self.client_secret
        )
    
    def _get_access_token(self) -> str:
        """Get access token using client credentials flow."""
        result = self.app.acquire_token_silent(self.scope, account=None)
        
        if not result:
            result = self.app.acquire_token_for_client(scopes=self.scope)
        
        if "access_token" not in result:
            raise Exception(f"Failed to acquire token: {result.get('error_description', 'Unknown error')}")
        
        return result["access_token"]
    
    def _make_request(self, url: str, max_retries: int = 3) -> Dict[str, Any]:
        """Make authenticated request to Graph API with retry logic."""
        token = self._get_access_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        for attempt in range(max_retries):
            try:
                response = requests.get(url, headers=headers, timeout=30)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    raise
                time.sleep(2 ** attempt)  # Exponential backoff
    
    def get_service_announcements(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Fetch service announcements from Graph API."""
        try:
            # Try without filter first to test basic access
            url = f"{self.base_url}/admin/serviceAnnouncement/messages"
            
            logger.info(f"Fetching service announcements from: {url}")
            
            all_messages = []
            data = self._make_request(url)
            messages = data.get("value", [])
            all_messages.extend(messages)
            
            # Filter by date in code if since parameter provided
            if since and all_messages:
                filtered_messages = []
                for msg in all_messages:
                    last_modified = msg.get("lastModifiedDateTime")
                    if last_modified:
                        try:
                            # Handle different datetime formats
                            if last_modified.endswith('Z'):
                                msg_date = datetime.fromisoformat(last_modified.replace('Z', '+00:00'))
                            else:
                                msg_date = datetime.fromisoformat(last_modified)
                            
                            # Make since datetime timezone-aware if it isn't already
                            if since.tzinfo is None:
                                from datetime import timezone
                                since = since.replace(tzinfo=timezone.utc)
                            
                            # Ensure both datetimes have timezone info for comparison
                            if msg_date.tzinfo is None:
                                from datetime import timezone
                                msg_date = msg_date.replace(tzinfo=timezone.utc)
                            
                            if msg_date >= since:
                                filtered_messages.append(msg)
                        except Exception as e:
                            logger.warning(f"Date parsing error for message {msg.get('id', 'unknown')}: {e}")
                            # Include message if date parsing fails
                            filtered_messages.append(msg)
                all_messages = filtered_messages
            
            logger.info(f"Retrieved {len(all_messages)} service announcements")
            normalized = self._normalize_messages(all_messages)
            return [self.format_for_teams(msg) for msg in normalized]
            
        except Exception as e:
            logger.error(f"Error fetching service announcements: {e}")
            raise
    
    def _normalize_messages(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalize Graph API messages to standard schema."""
        normalized = []
        
        for msg in messages:
            try:
                normalized_msg = {
                    "id": msg.get("id", ""),
                    "title": msg.get("title", ""),
                    "product": self._extract_product(msg),
                    "category": msg.get("category", ""),
                    "severity": msg.get("severity", ""),
                    "published": msg.get("startDateTime", ""),
                    "lastModified": msg.get("lastModifiedDateTime", ""),
                    "rawUrl": f"https://admin.microsoft.com/Adminportal/Home#/MessageCenter/:/messages/{msg.get('id', '')}",
                    "raw": msg
                }
                normalized.append(normalized_msg)
            except Exception as e:
                logger.warning(f"Error normalizing message {msg.get('id', 'unknown')}: {e}")
                continue
        
        return normalized
    
    def _extract_product(self, message: Dict[str, Any]) -> str:
        """Extract product name from message."""
        services = message.get("services", [])
        if services:
            service_name = services[0].lower()
            # Map service names to allowed products
            if "intune" in service_name or "endpoint" in service_name:
                return "intune"
            elif "defender" in service_name or "security" in service_name:
                return "defender"
            elif "purview" in service_name or "compliance" in service_name:
                return "purview"
        
        # Fallback to category or title analysis
        title_lower = message.get("title", "").lower()
        if any(product in title_lower for product in ["intune", "endpoint"]):
            return "intune"
        elif any(product in title_lower for product in ["defender", "security"]):
            return "defender"
        elif any(product in title_lower for product in ["purview", "compliance"]):
            return "purview"
        
        return "unknown"
    
    def format_for_teams(self, message: Dict[str, Any]) -> Dict[str, str]:
        """Format message for Teams webhook."""
        raw = message.get("raw", {})
        
        # Determine category based on actionType
        action_type = raw.get("actionType", "")
        category = "Action Required" if action_type in ["planForChange", "preventOrFixIssue"] else "Information Only"
        
        # Extract due date
        due_by = ""
        if raw.get("endDateTime"):
            try:
                due_date = datetime.fromisoformat(raw["endDateTime"].replace('Z', '+00:00'))
                due_by = due_date.strftime("%Y-%m-%d")
            except:
                due_by = raw.get("endDateTime", "")
        
        return {
            "UpdateTitle": message.get("title", "")[:100],
            "Summary": (raw.get("body", {}).get("content", "") or "")[:200],
            "Category": category,
            "ActionRequired": raw.get("actionType", "").replace("planForChange", "Plan for change").replace("preventOrFixIssue", "Prevent or fix issue"),
            "DueBy": due_by,
            "ExpectedChange": (raw.get("details", [{}])[0].get("name", "") if raw.get("details") else "")[:100]
        }
    
    def get_sample_output(self) -> Dict[str, str]:
        """Generate sample Teams webhook output for testing."""
        return {
            "UpdateTitle": "Sample M365 Service Update",
            "Summary": "This is a test message to verify Teams webhook formatting",
            "Category": "Information Only",
            "ActionRequired": "",
            "DueBy": "",
            "ExpectedChange": "No changes expected"
        }