"""Configuration module for loading environment variables."""
import os
from typing import List
from dotenv import load_dotenv

# Load .env file in local development
load_dotenv()

class Config:
    """Configuration class for environment variables."""
    
    # Azure OpenAI Configuration
    AZURE_OPENAI_ENDPOINT: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    AZURE_OPENAI_API_KEY: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    AZURE_OPENAI_DEPLOYMENT: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
    
    # Microsoft Graph API Configuration
    GRAPH_TENANT_ID: str = os.getenv("GRAPH_TENANT_ID", "")
    GRAPH_CLIENT_ID: str = os.getenv("GRAPH_CLIENT_ID", "")
    GRAPH_CLIENT_SECRET: str = os.getenv("GRAPH_CLIENT_SECRET", "")
    
    # Application Configuration
    ALLOWED_PRODUCTS: List[str] = os.getenv("ALLOWED_PRODUCTS", "intune,defender,purview").split(",")
    TEAMS_WEBHOOK_URL: str = os.getenv("TEAMS_WEBHOOK_URL", "")
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration values."""
        required_fields = [
            cls.AZURE_OPENAI_ENDPOINT,
            cls.AZURE_OPENAI_API_KEY,
            cls.GRAPH_TENANT_ID,
            cls.GRAPH_CLIENT_ID,
            cls.GRAPH_CLIENT_SECRET,
            cls.TEAMS_WEBHOOK_URL
        ]
        return all(field.strip() for field in required_fields)