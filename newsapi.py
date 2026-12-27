import os
import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsAPIClient:
    """Client for fetching news from News API"""
    
    BASE_URL = "https://newsapi.org/v2"
    
    def __init__(self):
        self.api_key = os.getenv("NEWS_API_KEY", "")
        if not self.api_key:
            logger.warning("NEWS_API_KEY not found. Using mock data.")
            self.use_mock = True
        else:
            self.use_mock = False
            
    def get_news(
        self,
        query: Optional[str] = None,
        category: str = "general",
        language: str = "en",
        page_size: int = 10
    ) -> List[Dict]:
        """
        Fetch news articles
        
        Args:
            query: Search query
            category: News category
            language: Language code
            page_size: Number of articles to fetch
            
        Returns:
            List of news articles
        """
        if self.use_mock:
            return self._get_mock_news(query, category)
        
        try:
            # Determine endpoint based on query
            if query:
                articles = self._search_everything(query, language, page_size)
            else:
                articles = self._get_top_headlines(category, language, page_size)
                
            return self._format_articles(articles)
            
        except Exception as e:
            logger.error(f"Error fetching news: {str(e)}")
            return self._get_mock_news(query, category)
    
    def _search_everything(
        self,
        query: str,
        language: str = "en",
        page_size: int = 10
    ) -> List[Dict]:
        """Search all news articles"""
        url = f"{self.BASE_URL}/everything"
        
        # Calculate date range (last 7 days)
        to_date = datetime.now()
        from_date = to_date - timedelta(days=7)
        
        params = {
            "q": query,
            "language": language,
            "sortBy": "publishedAt",
            "pageSize": page_size,
            "from": from_date.isoformat(),
            "to": to_date.isoformat(),
            "apiKey": self.api_key
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        return data.get("articles", [])
    
    def _get_top_headlines(
        self,
        category: str = "general",
        language: str = "en",
        page_size: int = 10
    ) -> List[Dict]:
        """Get top headlines by category"""
        url = f"{self.BASE_URL}/top-headlines"
        
        params = {
            "category": category,
            "language": language,
            "pageSize": page_size,
            "apiKey": self.api_key
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        return data.get("articles", [])
    
    def _format_articles(self, articles: List[Dict]) -> List[Dict]:
        """Format articles to consistent structure"""
        formatted = []
        
        for article in articles:
            formatted.append({
                "title": article.get("title", "No title"),
                "description": article.get("description", "No description available"),
                "source": article.get("source", {}).get("name", "Unknown"),
                "author": article.get("author", "Unknown"),
                "url": article.get("url", ""),
                "published_at": self._format_date(article.get("publishedAt", "")),
                "content": article.get("content", ""),
                "image_url": article.get("urlToImage", "")
            })
            
        return formatted
    
    def _format_date(self, date_str: str) -> str:
        """Format ISO date string to readable format"""
        try:
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            return dt.strftime("%B %d, %Y at %I:%M %p")
        except:
            return date_str
    
    def _get_mock_news(self, query: Optional[str], category: str) -> List[Dict]:
        """Generate mock news data for demonstration"""
        mock_articles = {
            "technology": [
                {
                    "title": "AI Breakthrough: New Model Achieves Human-Level Performance",
                    "description": "Researchers announce a significant advancement in artificial intelligence with a new model that demonstrates human-level understanding.",
                    "source": "Tech News Daily",
                    "author": "Jane Smith",
                    "url": "https://example.com/ai-breakthrough",
                    "published_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                    "content": "A major breakthrough in AI research...",
                    "image_url": ""
                },
                {
                    "title": "Quantum Computing Reaches New Milestone",
                    "description": "Scientists successfully demonstrate quantum advantage in practical applications.",
                    "source": "Science Today",
                    "author": "Dr. John Doe",
                    "url": "https://example.com/quantum-computing",
                    "published_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                    "content": "Quantum computing has achieved...",
                    "image_url": ""
                }
            ],
            "business": [
                {
                    "title": "Global Markets Rally on Economic Data",
                    "description": "Stock markets worldwide see significant gains following positive economic indicators.",
                    "source": "Financial Times",
                    "author": "Emily Johnson",
                    "url": "https://example.com/markets-rally",
                    "published_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                    "content": "Global markets experienced...",
                    "image_url": ""
                },
                {
                    "title": "Tech Giant Announces Major Investment in Green Energy",
                    "description": "Leading technology company commits billions to renewable energy infrastructure.",
                    "source": "Business Weekly",
                    "author": "Michael Brown",
                    "url": "https://example.com/green-investment",
                    "published_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                    "content": "In a landmark announcement...",
                    "image_url": ""
                }
            ],
            "sports": [
                {
                    "title": "Championship Finals: Underdog Team Secures Victory",
                    "description": "Surprising upset as underdog team wins championship in dramatic fashion.",
                    "source": "Sports Network",
                    "author": "David Wilson",
                    "url": "https://example.com/championship-finals",
                    "published_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                    "content": "In an incredible display...",
                    "image_url": ""
                },
                {
                    "title": "Olympic Athlete Breaks World Record",
                    "description": "Record-breaking performance stuns the sports world.",
                    "source": "Olympic News",
                    "author": "Sarah Martinez",
                    "url": "https://example.com/world-record",
                    "published_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                    "content": "In a stunning achievement...",
                    "image_url": ""
                }
            ],
            "general": [
                {
                    "title": "Climate Summit Reaches Historic Agreement",
                    "description": "World leaders commit to ambitious climate action targets.",
                    "source": "Global News Network",
                    "author": "Robert Chen",
                    "url": "https://example.com/climate-summit",
                    "published_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                    "content": "At the international climate summit...",
                    "image_url": ""
                },
                {
                    "title": "Scientific Discovery Could Transform Medicine",
                    "description": "Breakthrough research opens new possibilities for treating diseases.",
                    "source": "Health Science Journal",
                    "author": "Dr. Lisa Anderson",
                    "url": "https://example.com/medical-discovery",
                    "published_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                    "content": "Researchers have made a groundbreaking discovery...",
                    "image_url": ""
                }
            ]
        }
        
        # Return category-specific or general news
        return mock_articles.get(category, mock_articles["general"])