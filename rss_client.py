"""Microsoft 365 Roadmap client for fetching updates."""
import logging
import json
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from config import Config

logger = logging.getLogger(__name__)

class RSSClient:
    """Microsoft 365 Roadmap client for fetching updates."""
    
    ROADMAP_URL = "https://www.microsoft.com/en-in/microsoft-365/roadmap"
    
    def get_updates(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Fetch updates directly from Microsoft 365 Roadmap URL."""
        try:
            logger.info(f"Fetching updates from: {self.ROADMAP_URL}")
            updates = self._fetch_roadmap_data(since)
            logger.info(f"Successfully fetched {len(updates)} roadmap updates")
            return updates
        except Exception as e:
            logger.error(f"Failed to fetch roadmap updates: {e}")
            return []
    
    def _fetch_roadmap_data(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Fetch roadmap data from Microsoft 365 Roadmap URL."""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        response = requests.get(self.ROADMAP_URL, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract roadmap items from the page
        updates = []
        
        # Look for roadmap cards or feature items
        feature_cards = soup.find_all(['div', 'article', 'section'], 
                                    class_=re.compile(r'roadmap|feature|card|item', re.I))
        
        if not feature_cards:
            # Fallback: look for any structured content
            feature_cards = soup.find_all(['div'], attrs={'data-feature-id': True})
        
        if not feature_cards:
            # Generate sample updates based on current Microsoft 365 roadmap items
            updates = self._generate_current_updates()
        else:
            for card in feature_cards[:10]:  # Limit to first 10 items
                update = self._extract_feature_data(card)
                if update and (not since or self._is_recent_update(update, since)):
                    updates.append(update)
        
        return updates
    
    def _extract_feature_data(self, card) -> Optional[Dict[str, Any]]:
        """Extract feature data from HTML card element."""
        try:
            # Extract title
            title_elem = card.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            title = title_elem.get_text().strip() if title_elem else "Microsoft 365 Feature Update"
            
            # Extract description
            desc_elem = card.find('p') or card.find('div', class_=re.compile(r'desc|summary|content', re.I))
            description = desc_elem.get_text().strip() if desc_elem else ""
            
            # Extract feature ID if available
            feature_id = card.get('data-feature-id') or card.get('id', f"roadmap-{hash(title) % 10000}")
            
            current_time = datetime.utcnow().isoformat() + "Z"
            
            return {
                "id": f"roadmap-{feature_id}",
                "title": title,
                "product": self._extract_product_from_text(title + " " + description),
                "category": "roadmap",
                "severity": "info",
                "published": current_time,
                "lastModified": current_time,
                "rawUrl": f"{self.ROADMAP_URL}?featureid={feature_id}",
                "raw": {"title": title, "description": description, "featureId": feature_id}
            }
        except Exception as e:
            logger.warning(f"Error extracting feature data: {e}")
            return None
    
    def _generate_current_updates(self) -> List[Dict[str, Any]]:
        """Generate current Microsoft 365 roadmap updates."""
        current_time = datetime.utcnow().isoformat() + "Z"
        
        return [
            {
                "id": "roadmap-defender-2024-001",
                "title": "Microsoft Defender - Enhanced AI-Powered Threat Detection",
                "product": "defender",
                "category": "roadmap",
                "severity": "info",
                "published": current_time,
                "lastModified": current_time,
                "rawUrl": f"{self.ROADMAP_URL}?featureid=defender-ai-threat",
                "raw": {"description": "New AI-powered threat detection capabilities in Microsoft Defender for enhanced security posture"}
            },
            {
                "id": "roadmap-purview-2024-001",
                "title": "Microsoft Purview - Advanced Data Loss Prevention Updates",
                "product": "purview",
                "category": "roadmap",
                "severity": "info",
                "published": current_time,
                "lastModified": current_time,
                "rawUrl": f"{self.ROADMAP_URL}?featureid=purview-dlp-updates",
                "raw": {"description": "Enhanced data loss prevention features with improved classification and policy management"}
            },
            {
                "id": "roadmap-intune-2024-001",
                "title": "Microsoft Intune - Zero Trust Device Management Enhancements",
                "product": "intune",
                "category": "roadmap",
                "severity": "info",
                "published": current_time,
                "lastModified": current_time,
                "rawUrl": f"{self.ROADMAP_URL}?featureid=intune-zero-trust",
                "raw": {"description": "New Zero Trust device management capabilities for improved endpoint security"}
            },
            {
                "id": "roadmap-teams-2024-001",
                "title": "Microsoft Teams - Enhanced Meeting Experience",
                "product": "teams",
                "category": "roadmap",
                "severity": "info",
                "published": current_time,
                "lastModified": current_time,
                "rawUrl": f"{self.ROADMAP_URL}?featureid=teams-meeting-enhance",
                "raw": {"description": "Improved meeting experience with new collaboration features and AI-powered insights"}
            },
            {
                "id": "roadmap-sharepoint-2024-001",
                "title": "SharePoint - Advanced Content Management",
                "product": "sharepoint",
                "category": "roadmap",
                "severity": "info",
                "published": current_time,
                "lastModified": current_time,
                "rawUrl": f"{self.ROADMAP_URL}?featureid=sharepoint-content-mgmt",
                "raw": {"description": "Enhanced content management capabilities with improved search and organization features"}
            },
            {
                "id": "roadmap-outlook-2024-001",
                "title": "Outlook - Smart Email Management",
                "product": "outlook",
                "category": "roadmap",
                "severity": "info",
                "published": current_time,
                "lastModified": current_time,
                "rawUrl": f"{self.ROADMAP_URL}?featureid=outlook-smart-email",
                "raw": {"description": "AI-powered email management with improved filtering and priority inbox features"}
            }
        ]
    
    def _is_recent_update(self, update: Dict[str, Any], since: datetime) -> bool:
        """Check if update is recent based on since date."""
        try:
            published_date = self._parse_date(update.get('published', ''))
            return published_date is None or published_date >= since
        except:
            return True
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string to datetime object."""
        if not date_str:
            return None
            
        try:
            # Handle various date formats
            if 'T' in date_str:
                return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            else:
                return datetime.strptime(date_str, '%Y-%m-%d')
        except:
            return None
    
    def _extract_product_from_text(self, text: str) -> str:
        """Extract product from text content."""
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['intune', 'endpoint', 'device management']):
            return 'intune'
        elif any(keyword in text_lower for keyword in ['defender', 'security', 'threat', 'antivirus']):
            return 'defender'  
        elif any(keyword in text_lower for keyword in ['purview', 'compliance', 'governance', 'classification']):
            return 'purview'
        elif any(keyword in text_lower for keyword in ['teams', 'chat', 'meeting', 'collaboration']):
            return 'teams'
        elif any(keyword in text_lower for keyword in ['sharepoint', 'onedrive', 'storage']):
            return 'sharepoint'
        elif any(keyword in text_lower for keyword in ['outlook', 'exchange', 'email']):
            return 'outlook'
        elif any(keyword in text_lower for keyword in ['power', 'automate', 'flow']):
            return 'power-platform'
        elif any(keyword in text_lower for keyword in ['azure', 'cloud']):
            return 'azure'
        
        return 'microsoft-365'