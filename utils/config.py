"""
Lab 1: Configuration Manager
Handles environment variables and application configuration securely.
"""

import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

class Config:
    """Configuration manager for the personal assistant agent."""
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # Web Search Configuration
    SERPER_API_KEY: str = os.getenv("SERPER_API_KEY", "")
    
    # Email Configuration
    EMAIL_ADDRESS: str = os.getenv("EMAIL_ADDRESS", "")
    EMAIL_PASSWORD: str = os.getenv("EMAIL_PASSWORD", "")
    
    # Agent Configuration
    AGENT_NAME: str = os.getenv("AGENT_NAME", "Personal Assistant")
    MAX_MEMORY_SIZE: int = int(os.getenv("MAX_MEMORY_SIZE", "50"))
    DEBUG_MODE: bool = os.getenv("DEBUG_MODE", "false").lower() == "true"
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that all required configuration is present."""
        required_fields = ["OPENAI_API_KEY"]
        missing_fields = []
        
        for field in required_fields:
            if not getattr(cls, field):
                missing_fields.append(field)
        
        if missing_fields:
            raise ValueError(f"Missing required configuration: {missing_fields}")
        
        return True
