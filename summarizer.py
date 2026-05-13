"""Azure OpenAI summarizer for Microsoft 365 updates."""
import logging
import json
from typing import Dict, Any, List
from openai import AzureOpenAI
from config import Config

logger = logging.getLogger(__name__)

class UpdateSummarizer:
    """Azure OpenAI-powered summarizer for Microsoft 365 updates."""
    
    def __init__(self):
        """Initialize Azure OpenAI client."""
        self.client = AzureOpenAI(
            api_key=Config.AZURE_OPENAI_API_KEY,
            api_version="2024-02-01",
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT
        )
        self.deployment = Config.AZURE_OPENAI_DEPLOYMENT
    
    def summarize_update(self, update: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize a single update using Azure OpenAI."""
        try:
            prompt = self._build_prompt(update)
            
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": "You are an expert Microsoft 365 security and compliance analyst. Always respond with valid JSON only, no additional text or formatting."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000,
                response_format={"type": "json_object"}
            )
            
            result = response.choices[0].message.content.strip()
            
            # Clean up the response to ensure it's valid JSON
            if result.startswith('```json'):
                result = result[7:]
            if result.endswith('```'):
                result = result[:-3]
            result = result.strip()
            
            try:
                summary_data = json.loads(result)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON response: {e}. Raw response: {result[:200]}")
                # Fallback to default summary
                summary_data = {
                    "summary": f"Microsoft 365 update: {update.get('title', 'No title')}",
                    "impact": "Impact assessment unavailable - JSON parsing failed",
                    "risk": "medium",
                    "recommendedActions": ["Review update details", "Test in non-production environment"],
                    "testPlan": ["Verify functionality", "Check for issues"],
                    "complianceTags": []
                }
            
            # Add summary data to update
            update.update({
                "summary": summary_data.get("summary", ""),
                "impact": summary_data.get("impact", ""),
                "risk": summary_data.get("risk", "low"),
                "recommendedActions": summary_data.get("recommendedActions", []),
                "testPlan": summary_data.get("testPlan", []),
                "complianceTags": summary_data.get("complianceTags", [])
            })
            
            return update
            
        except Exception as e:
            logger.error(f"Error summarizing update {update.get('id', 'unknown')}: {e}")
            # Return update with default summary data
            update.update({
                "summary": f"Microsoft 365 update: {update.get('title', 'No title')}",
                "impact": "Impact assessment unavailable",
                "risk": "medium",
                "recommendedActions": ["Review update details", "Test in non-production environment"],
                "testPlan": ["Verify functionality", "Check for issues"],
                "complianceTags": []
            })
            return update
    
    def _build_prompt(self, update: Dict[str, Any]) -> str:
        """Build prompt for Azure OpenAI summarization."""
        return f"""
Analyze this Microsoft 365 update and provide a JSON response with the following structure:

{{
    "summary": "Concise summary in 120 words or less",
    "impact": "Business impact assessment in 80 words or less",
    "risk": "low|medium|high",
    "recommendedActions": ["3-6 specific recommended actions"],
    "testPlan": ["3-6 specific test plan items"],
    "complianceTags": ["applicable tags from: soc2, hipaa, iso27001, pci, gdpr, nist"]
}}

Update Details:
- Title: {update.get('title', 'N/A')}
- Product: {update.get('product', 'N/A')}
- Category: {update.get('category', 'N/A')}
- Severity: {update.get('severity', 'N/A')}
- Content: {str(update.get('raw', {}))[:2000]}

Focus on security, compliance, and operational impacts. Be specific and actionable.
"""
    
    def summarize_batch(self, updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Summarize a batch of updates."""
        summarized_updates = []
        
        for update in updates:
            try:
                summarized_update = self.summarize_update(update)
                summarized_updates.append(summarized_update)
            except Exception as e:
                logger.error(f"Error in batch summarization for update {update.get('id', 'unknown')}: {e}")
                # Add update with minimal summary
                update.update({
                    "summary": f"Error summarizing: {update.get('title', 'Unknown update')}",
                    "impact": "Unable to assess impact",
                    "risk": "medium",
                    "recommendedActions": ["Manual review required"],
                    "testPlan": ["Manual testing required"],
                    "complianceTags": []
                })
                summarized_updates.append(update)
        
        return summarized_updates