import streamlit as st
import os
from datetime import datetime
from typing import Dict

# Import workflow components
from workflow import NewsGenieWorkflow
from config import Config, NEWS_CATEGORIES

class NewsGenieApp:
    """Main application class for NewsGenie"""
    
    def __init__(self):
        self.workflow = NewsGenieWorkflow()
        self.config = Config()
        
    def initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        if 'conversation_history' not in st.session_state:
            st.session_state.conversation_history = []
        if 'selected_category' not in st.session_state:
            st.session_state.selected_category = "general"
            
    def render_header(self):
        """Render the application header"""
        st.set_page_config(
            page_title="NewsGenie - AI News Assistant",
            page_icon="📰",
            layout="wide"
        )
        
        st.title("📰 NewsGenie - AI-Powered Information & News Assistant")
        st.markdown("""
        Welcome to NewsGenie! Get real-time news updates and answers to your questions.
        """)
        
    def render_sidebar(self):
        """Render the sidebar with news categories and settings"""
        with st.sidebar:
            st.header("⚙️ Settings")
            
            # News category selection
            st.subheader("News Categories")
            category = st.selectbox(
                "Select a news category:",
                NEWS_CATEGORIES,
                index=0
            )
            st.session_state.selected_category = category
            
            # Fetch news button
            if st.button("Fetch Latest News", use_container_width=True):
                self.fetch_category_news(category)
            
            st.divider()
            
            # API Status
            st.subheader("🔌 API Status")
            news_api_key = os.getenv("NEWS_API_KEY", "")
            openai_api_key = os.getenv("OPENAI_API_KEY", "")
            
            st.write("News API:", "✅ Connected" if news_api_key else "❌ Not configured")
            st.write("OpenAI API:", "✅ Connected" if openai_api_key else "❌ Not configured")
            
            st.divider()
            
            # Clear conversation
            if st.button("🗑️ Clear Conversation", use_container_width=True):
                st.session_state.messages = []
                st.session_state.conversation_history = []
                st.rerun()
                
            # Instructions
            st.subheader("💡 How to Use")
            st.markdown("""
            - **Ask Questions**: Type any general query
            - **Get News**: Select a category and click 'Fetch Latest News'
            - **Mixed Queries**: Ask about specific news topics
            """)
            
    def fetch_category_news(self, category: str):
        """Fetch news for a specific category"""
        with st.spinner(f"Fetching {category} news..."):
            try:
                result = self.workflow.process_query(
                    f"Get me the latest {category} news",
                    category=category
                )
                
                # Add to conversation
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["response"],
                    "type": "news",
                    "timestamp": datetime.now().isoformat()
                })
                st.rerun()
                
            except Exception as e:
                st.error(f"Error fetching news: {str(e)}")
                
    def render_chat_message(self, message: Dict):
        """Render a single chat message"""
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show timestamp for assistant messages
            if message["role"] == "assistant" and "timestamp" in message:
                st.caption(f"_Sent at {message['timestamp']}_")
                
    def render_chat_interface(self):
        """Render the main chat interface"""
        st.header("💬 Chat with NewsGenie")
        
        # Display chat history
        for message in st.session_state.messages:
            self.render_chat_message(message)
            
        # Chat input
        if prompt := st.chat_input("Ask me anything or request news updates..."):
            # Add user message
            st.session_state.messages.append({
                "role": "user",
                "content": prompt,
                "timestamp": datetime.now().isoformat()
            })
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
                
            # Process query and get response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        result = self.workflow.process_query(
                            prompt,
                            category=st.session_state.selected_category,
                            conversation_history=st.session_state.conversation_history
                        )
                        
                        response = result["response"]
                        st.markdown(response)
                        
                        # Add to conversation history
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response,
                            "type": result.get("query_type", "general"),
                            "timestamp": datetime.now().isoformat()
                        })
                        
                        st.session_state.conversation_history.append({
                            "user": prompt,
                            "assistant": response
                        })
                        
                    except Exception as e:
                        error_msg = f"I apologize, but I encountered an error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": error_msg,
                            "timestamp": datetime.now().isoformat()
                        })
                        
    def render_metrics(self):
        """Render application metrics"""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Conversations", len(st.session_state.messages) // 2)
        with col2:
            news_count = sum(1 for m in st.session_state.messages 
                           if m.get("type") == "news")
            st.metric("News Queries", news_count)
        with col3:
            general_count = sum(1 for m in st.session_state.messages 
                              if m.get("type") == "general")
            st.metric("General Queries", general_count)
            
    def run(self):
        """Main application entry point"""
        self.initialize_session_state()
        self.render_header()
        self.render_sidebar()
        self.render_chat_interface()
        
        # Show metrics at the bottom
        st.divider()
        self.render_metrics()

if __name__ == "__main__":
    app = NewsGenieApp()
    app.run()