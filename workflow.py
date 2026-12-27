from typing import Dict, List, Optional, Literal
from dataclasses import dataclass
from config import Config

# LangGraph imports
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from dataclasses import asdict

# Tool imports
from newsapi import NewsAPIClient
from websearch import WebSearchTool

@dataclass
class WorkflowState:
    """State object for the workflow"""
    query: str
    query_type: Literal["news", "general", "mixed"] = "general"
    category: str = "general"
    conversation_history: List[Dict] = None
    news_results: Optional[List[Dict]] = None
    web_results: Optional[List[Dict]] = None
    response: str = ""
    error: Optional[str] = None
    
    def __post_init__(self):
        if self.conversation_history is None:
            self.conversation_history = []

class NewsGenieWorkflow:
    """LangGraph-based workflow for processing queries"""
    
    def __init__(self):
        self.news_client = NewsAPIClient()
        self.web_search = WebSearchTool()
        self.llm = self._initialize_llm()
        self.graph = self._build_graph()
        
    def _initialize_llm(self):
        """Initialize the language model"""
        api_key = Config.OPENAI_API_KEY
        if not api_key:
            # Fallback to mock LLM for demonstration
            return None
        return ChatOpenAI(model=Config.LLM_MODEL, openai_api_key=api_key, temperature=0.7)
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(WorkflowState)
        
        # Add nodes
        workflow.add_node("classify_query", self.classify_query)
        workflow.add_node("fetch_news", self.fetch_news)
        workflow.add_node("web_search", self.perform_web_search)
        workflow.add_node("generate_response", self.generate_response)
        workflow.add_node("handle_error", self.handle_error)
        
        # Add edges
        workflow.set_entry_point("classify_query")
        
        workflow.add_conditional_edges(
            "classify_query",
            self.route_query,
            {
                "news": "fetch_news",
                "general": "web_search",
                "mixed": "fetch_news",
                "error": "handle_error"
            }
        )
        
        workflow.add_edge("fetch_news", "generate_response")
        workflow.add_edge("web_search", "generate_response")
        workflow.add_edge("generate_response", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile()
    
    def classify_query(self, state: WorkflowState) -> WorkflowState:
        """Classify the query type"""
        query_lower = state.query.lower()
        
        # Keywords for news queries
        news_keywords = [
            "news", "latest", "update", "headlines", "breaking",
            "current", "today", "recent", "happening", "events"
        ]
        
        # Check if query contains news keywords
        is_news_query = any(keyword in query_lower for keyword in news_keywords)
        
        # Check if query mentions specific topics
        has_specific_topic = any(word in query_lower for word in [
            "technology", "tech", "business", "finance", "sports",
            "health", "entertainment", "science", "politics"
        ])
        
        if is_news_query or (has_specific_topic and len(query_lower.split()) < 10):
            state.query_type = "news"
        elif is_news_query and not has_specific_topic:
            state.query_type = "mixed"
        else:
            state.query_type = "general"
        state_dict = asdict(state)
        return state_dict
    
    def route_query(self, state: WorkflowState) -> str:
        """Route the query based on classification"""
        if state.error:
            return "error"
        return state.query_type
    
    def fetch_news(self, state: WorkflowState) -> WorkflowState:
        """Fetch news articles"""
        try:
            # Extract search query from user input
            search_query = self._extract_news_query(state.query)
            
            news_results = self.news_client.get_news(
                query=search_query,
                category=state.category
            )
            
            state.news_results = news_results
            
            # If no news found, try web search as fallback
            if not news_results:
                state = self.perform_web_search(state)
                
        except Exception as e:
            state.error = f"News API error: {str(e)}"
            state.news_results = []
            # Fallback to web search
            state = self.perform_web_search(state)
            
        return state
    
    def perform_web_search(self, state: WorkflowState) -> WorkflowState:
        """Perform web search for additional information"""
        try:
            search_results = self.web_search.search(state.query)
            state.web_results = search_results
        except Exception as e:
            state.error = f"Web search error: {str(e)}"
            state.web_results = []
            
        return state
    
    def generate_response(self, state: WorkflowState) -> WorkflowState:
        """Generate the final response"""
        try:
            if state.news_results:
                response = self._format_news_response(state)
            elif state.web_results:
                response = self._format_web_response(state)
            else:
                response = self._generate_fallback_response(state)
                
            state.response = response
            
        except Exception as e:
            state.error = f"Response generation error: {str(e)}"
            state.response = "I apologize, but I couldn't generate a proper response."
            
        return state
    
    def handle_error(self, state: WorkflowState) -> WorkflowState:
        """Handle errors gracefully"""
        error_responses = {
            "news": "I'm having trouble fetching news right now. Please try again later or rephrase your query.",
            "general": "I encountered an issue processing your query. Could you please rephrase it?",
            "mixed": "I couldn't retrieve the information you requested. Please try a more specific query."
        }
        
        state.response = error_responses.get(
            state.query_type,
            "An unexpected error occurred. Please try again."
        )
        
        if state.error:
            state.response += f"\n\nError details: {state.error}"
            
        return state
    
    def _extract_news_query(self, query: str) -> str:
        """Extract the core search terms from news query"""
        # Remove common news-related words
        stop_words = ["latest", "news", "about", "give", "me", "get", "fetch", "show", "tell"]
        words = query.lower().split()
        filtered = [w for w in words if w not in stop_words]
        return " ".join(filtered) if filtered else query
    
    def _format_news_response(self, state: WorkflowState) -> str:
        """Format news results into a readable response"""
        if not state.news_results:
            return "No news articles found for your query."
        
        response = f"## 📰 Latest News\n\n"
        
        for i, article in enumerate(state.news_results[:5], 1):
            response += f"### {i}. {article['title']}\n"
            response += f"**Source:** {article['source']}\n"
            response += f"**Published:** {article['published_at']}\n"
            response += f"{article['description']}\n"
            if article.get('url'):
                response += f"[Read more]({article['url']})\n"
            response += "\n---\n\n"
            
        return response
    
    def _format_web_response(self, state: WorkflowState) -> str:
        """Format web search results"""
        if not state.web_results:
            return "I couldn't find relevant information for your query."
        
        response = f"##  Search Results\n\n"
        response += "Here's what I found:\n\n"
        
        for i, result in enumerate(state.web_results[:3], 1):
            response += f"**{i}. {result['title']}**\n"
            response += f"{result['snippet']}\n"
            response += f"[Source]({result['url']})\n\n"
            
        return response
    
    def _generate_fallback_response(self, state: WorkflowState) -> str:
        """Generate a fallback response when no results available"""
        return (
            "I apologize, but I couldn't find specific information for your query. "
            "This might be due to:\n"
            "- API connectivity issues\n"
            "- No recent news on this topic\n"
            "- Query needs to be more specific\n\n"
            "Please try rephrasing your question or selecting a different news category."
        )
    
    def process_query(
        self,
        query: str,
        category: str = "general",
        conversation_history: List[Dict] = None
    ) -> Dict:
        """Main entry point for processing queries"""
        # Create initial state
        initial_state = WorkflowState(
            query=query,
            category=category,
            conversation_history=conversation_history or []
        )
        initial_state_dict =  asdict(initial_state)
        # Run the workflow
        final_state = self.graph.invoke(initial_state_dict)

        return {
            "response": final_state["response"],
            "query_type": final_state["query_type"],
            "news_results": final_state["news_results"],
            "web_results": final_state["web_results"],
            "error": final_state["error"],
        }