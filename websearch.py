import os
import requests
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSearchTool:
    """Tool for performing web searches"""
    
    def __init__(self):
        self.search_engine = os.getenv("SEARCH_ENGINE", "duckduckgo")
        self.api_key = os.getenv("SEARCH_API_KEY", "")
        
    def search(self, query: str, num_results: int = 5) -> List[Dict]:
        """
        Perform web search
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results
        """
        try:
            # Try different search methods based on availability
            if self.search_engine == "google" and self.api_key:
                return self._google_search(query, num_results)
            elif self.search_engine == "bing" and self.api_key:
                return self._bing_search(query, num_results)
            else:
                return self._duckduckgo_search(query, num_results)
                
        except Exception as e:
            logger.error(f"Web search error: {str(e)}")
            return self._get_mock_results(query)
    
    def _google_search(self, query: str, num_results: int) -> List[Dict]:
        """Search using Google Custom Search API"""
        url = "https://www.googleapis.com/customsearch/v1"
        
        params = {
            "key": self.api_key,
            "cx": os.getenv("GOOGLE_CSE_ID", ""),
            "q": query,
            "num": num_results
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        items = data.get("items", [])
        
        return [
            {
                "title": item.get("title", ""),
                "snippet": item.get("snippet", ""),
                "url": item.get("link", ""),
                "source": item.get("displayLink", "")
            }
            for item in items
        ]
    
    def _bing_search(self, query: str, num_results: int) -> List[Dict]:
        """Search using Bing Search API"""
        url = "https://api.bing.microsoft.com/v7.0/search"
        
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key
        }
        
        params = {
            "q": query,
            "count": num_results,
            "textDecorations": True,
            "textFormat": "HTML"
        }
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        web_pages = data.get("webPages", {}).get("value", [])
        
        return [
            {
                "title": page.get("name", ""),
                "snippet": page.get("snippet", ""),
                "url": page.get("url", ""),
                "source": page.get("displayUrl", "")
            }
            for page in web_pages
        ]
    
    def _duckduckgo_search(self, query: str, num_results: int) -> List[Dict]:
        """
        Search using DuckDuckGo (fallback method)
        Note: This is a simplified implementation
        """
        try:
            from duckduckgo_search import DDGS
            
            results = []
            with DDGS() as ddgs:
                search_results = ddgs.text(query, max_results=num_results)
                for result in search_results:
                    results.append({
                        "title": result.get("title", ""),
                        "snippet": result.get("body", ""),
                        "url": result.get("href", ""),
                        "source": result.get("href", "").split("/")[2] if result.get("href") else ""
                    })
            return results
            
        except ImportError:
            logger.warning("duckduckgo_search not installed. Using mock data.")
            return self._get_mock_results(query)
        except Exception as e:
            logger.error(f"DuckDuckGo search error: {str(e)}")
            return self._get_mock_results(query)
    
    def _get_mock_results(self, query: str) -> List[Dict]:
        """Generate mock search results for demonstration"""
        return [
            {
                "title": f"Comprehensive Guide to {query}",
                "snippet": f"Learn everything you need to know about {query}. This comprehensive guide covers all aspects with detailed explanations and examples.",
                "url": f"https://example.com/guide-{query.replace(' ', '-')}",
                "source": "example.com"
            },
            {
                "title": f"Latest Updates on {query}",
                "snippet": f"Stay informed with the latest developments and news about {query}. Updated daily with fresh insights and analysis.",
                "url": f"https://news-example.com/{query.replace(' ', '-')}",
                "source": "news-example.com"
            },
            {
                "title": f"{query}: Expert Analysis and Insights",
                "snippet": f"Expert perspectives and detailed analysis on {query}. Get in-depth information from industry professionals and thought leaders.",
                "url": f"https://expert-site.com/analysis-{query.replace(' ', '-')}",
                "source": "expert-site.com"
            },
            {
                "title": f"How to Understand {query}",
                "snippet": f"A beginner-friendly introduction to {query}. Clear explanations and practical examples make this topic easy to understand.",
                "url": f"https://learn-hub.com/understand-{query.replace(' ', '-')}",
                "source": "learn-hub.com"
            },
            {
                "title": f"{query} - Complete Resource Center",
                "snippet": f"Your one-stop resource for all information related to {query}. Includes tutorials, articles, videos, and community discussions.",
                "url": f"https://resource-center.com/{query.replace(' ', '-')}",
                "source": "resource-center.com"
            }
        ]