import os
from typing import Dict, Any
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

NEWS_CATEGORIES = ["general", "technology", "business", "sports", "health", "entertainment", "science"]

@dataclass
class Config:
    """Configuration management for NewsGenie"""
    # load_dotenv()

    # API Keys
    NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    SEARCH_API_KEY: str = os.getenv("SEARCH_API_KEY", "")
    GOOGLE_CSE_ID: str = os.getenv("GOOGLE_CSE_ID", "")
    
    # Application Settings
    APP_TITLE: str = "NewsGenie - AI-Powered Information & News Assistant"
    APP_ICON: str = "📰"
    
    # News Categories
    NEWS_CATEGORIES: list = None
    
    # API Settings
    NEWS_API_BASE_URL: str = "https://newsapi.org/v2"
    DEFAULT_LANGUAGE: str = "en"
    DEFAULT_PAGE_SIZE: int = 10
    
    # LLM Settings
    LLM_MODEL: str = "gpt-4o-mini"
    # LLM_MODEL: str = "gpt-3.5-turbo"
    LLM_TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 1000
    
    # Search Settings
    SEARCH_ENGINE: str = os.getenv("SEARCH_ENGINE", "duckduckgo")
    MAX_SEARCH_RESULTS: int = 5
    
    # Conversation Settings
    MAX_CONVERSATION_HISTORY: int = 10
    
    # Error Messages
    ERROR_MESSAGES: Dict[str, str] = None
    
    def __post_init__(self):
        if self.NEWS_CATEGORIES is None:
            self.NEWS_CATEGORIES = NEWS_CATEGORIES
            
        if self.ERROR_MESSAGES is None:
            self.ERROR_MESSAGES = {
                "news_api_error": "Unable to fetch news. Please try again later.",
                "web_search_error": "Web search unavailable. Please check your connection.",
                "llm_error": "Unable to generate response. Please try again.",
                "general_error": "An unexpected error occurred. Please try again."
            }
    
    def validate(self) -> Dict[str, bool]:
        """Validate configuration and return status"""
        return {
            "news_api": bool(self.NEWS_API_KEY),
            "openai_api": bool(self.OPENAI_API_KEY),
            "search_api": bool(self.SEARCH_API_KEY) or self.SEARCH_ENGINE == "duckduckgo"
        }
    
    def get_missing_keys(self) -> list:
        """Get list of missing API keys"""
        missing = []
        
        if not self.NEWS_API_KEY:
            missing.append("NEWS_API_KEY")
        if not self.OPENAI_API_KEY:
            missing.append("OPENAI_API_KEY")
            
        return missing
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "news_api_configured": bool(self.NEWS_API_KEY),
            "openai_configured": bool(self.OPENAI_API_KEY),
            "search_configured": bool(self.SEARCH_API_KEY) or self.SEARCH_ENGINE == "duckduckgo",
            "categories": self.NEWS_CATEGORIES,
            "search_engine": self.SEARCH_ENGINE
        }