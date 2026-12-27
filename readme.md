# NewsGenie - AI-Powered Information & News Assistant 📰

## Overview

NewsGenie is an intelligent assistant that combines real-time news updates with conversational AI capabilities. It helps users navigate today's fast-paced digital landscape by filtering misinformation, curating reliable news, and providing quick answers to queries—all within a unified platform.

## Features

✨ **Key Capabilities:**
- **AI-Powered Chatbot**: Natural language processing for general queries
- **Real-Time News Integration**: Live news updates from multiple categories
- **Smart Query Classification**: Automatically distinguishes between news and general queries
- **Web Search Integration**: Dynamic external information retrieval
- **LangGraph Workflow**: Efficient query processing and routing
- **Interactive UI**: User-friendly Streamlit interface
- **Session Management**: Maintains conversation context
- **Error Handling**: Robust fallback mechanisms for API failures

## Architecture

### System Components

1. **Streamlit Frontend** (`app.py`)
   - Interactive chat interface
   - News category selection
   - Session state management
   - Real-time metrics display

2. **LangGraph Workflow** (`workflow.py`)
   - Query classification
   - Intelligent routing
   - News fetching
   - Web search integration
   - Response generation

3. **News API Client** (`news_api.py`)
   - Real-time news fetching
   - Category-based filtering
   - Mock data fallback

4. **Web Search Tool** (`web_search.py`)
   - Multiple search engine support
   - DuckDuckGo integration
   - Fallback mechanisms

5. **Configuration** (`config.py`)
   - Centralized settings
   - API key management
   - Error message templates

### Workflow Diagram

```
User Query
    ↓
Query Classification
    ↓
    ├─→ News Query → Fetch News → Generate Response
    ├─→ General Query → Web Search → Generate Response
    └─→ Mixed Query → Fetch News + Web Search → Generate Response
    ↓
Display to User
```

### Query Processing Flow

1. **Input Stage**: User submits query through Streamlit interface
2. **Classification**: LangGraph workflow classifies query type (news/general/mixed)
3. **Data Retrieval**: 
   - News queries → News API
   - General queries → Web Search
   - Mixed queries → Both sources
4. **Fallback Handling**: If primary source fails, automatically tries alternative
5. **Response Generation**: Formats and presents results to user

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- API keys (News API, OpenAI)

### Install pyenv and python
```bash
brew update
brew install pyenv
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo '[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init - zsh)"' >> ~/.zshrc
source ~/.zshrc
pyenv install 3.11
```

### Setup Steps

1. **Clone or download the project files**

2. **Activate local environment**
```bash
cd langgraph_newsgenie
pyenv local 3.11
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
```bash
# Copy the example file
cp env.example .env

# Edit .env and add your API keys
NEWS_API_KEY=your_news_api_key
OPENAI_API_KEY=your_openai_api_key
```

5. **Get API Keys**:
   - **News API**: Sign up at [newsapi.org](https://newsapi.org/)
   - **OpenAI API**: Get key from [platform.openai.com](https://platform.openai.com/)

## Usage

### Starting the Application

```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

### Using NewsGenie

#### 1. Fetching News by Category
- Select a category from the sidebar (Technology, Business, Sports, etc.)
- Click "Fetch Latest News" button
- View curated news articles with sources and links

#### 2. Asking General Questions
- Type your question in the chat input
- Examples:
  - "What is machine learning?"
  - "Explain quantum computing"
  - "How does photosynthesis work?"

#### 3. Mixed Queries
- Combine news requests with specific topics
- Examples:
  - "Latest technology news about AI"
  - "Recent developments in renewable energy"
  - "Sports news about tennis"

#### 4. Managing Conversations
- View conversation history in the chat
- Clear conversation using the sidebar button
- Track metrics (total conversations, news queries, general queries)

## Configuration

### News Categories

Available categories:
- General
- Technology
- Business
- Sports
- Health
- Entertainment
- Science

### Customizing Settings

Edit `config.py` to modify:
- LLM model and parameters
- Search engine preferences
- API endpoints
- Error messages
- Conversation limits

## Error Handling

### Fallback Mechanisms

1. **News API Failure**:
   - Automatically switches to web search
   - Uses mock data if both fail
   - Notifies user of degraded service

2. **Web Search Failure**:
   - Provides mock search results
   - Suggests query reformulation

3. **LLM Unavailable**:
   - Uses template-based responses
   - Maintains core functionality

4. **Missing API Keys**:
   - Displays clear error messages
   - Operates in demo mode with mock data
   - Shows API status in sidebar

### Error Messages

The system provides user-friendly error messages:
- API connectivity issues
- No results found
- Query needs refinement
- Service temporarily unavailable

## API Integration Details

### News API Integration

**Endpoints Used:**
- `/v2/top-headlines` - Category-based news
- `/v2/everything` - Search all news

**Parameters:**
- `category`: News category filter
- `language`: Article language (default: en)
- `pageSize`: Number of articles (default: 10)
- `sortBy`: Sort order (publishedAt)

**Rate Limits:**
- Free tier: 100 requests/day
- Developer tier: 1000 requests/day

### Web Search Integration

**Supported Search Engines:**
- DuckDuckGo (default, no API key required)
- Google Custom Search (requires API key)
- Bing Search (requires API key)

**Search Parameters:**
- `query`: Search terms
- `num_results`: Result count (default: 5)
- `language`: Result language

## LangGraph Workflow Details

### State Management

The workflow maintains state through `WorkflowState` dataclass:
- Query and query type
- Conversation history
- News and web results
- Response and error status

### Nodes

1. **classify_query**: Determines query type using keyword analysis
2. **fetch_news**: Retrieves news from News API
3. **web_search**: Performs web search for information
4. **generate_response**: Formats results into readable response
5. **handle_error**: Manages errors gracefully

### Routing Logic

```python
Query Classification:
- Contains news keywords? → News query
- Contains topic + short length? → News query
- General information? → General query
- Ambiguous? → Mixed query
```

## Sample Outputs

### Technology News Example

```
## 📰 Latest News

### 1. AI Breakthrough: New Model Achieves Human-Level Performance
**Source:** Tech News Daily
**Published:** December 18, 2025 at 02:30 PM
Researchers announce a significant advancement in artificial intelligence...
[Read more](https://example.com/ai-breakthrough)

---

### 2. Quantum Computing Reaches New Milestone
**Source:** Science Today
**Published:** December 18, 2025 at 01:15 PM
Scientists successfully demonstrate quantum advantage...
[Read more](https://example.com/quantum-computing)
```

### General Query Example

```
##  Search Results

Here's what I found:

**1. Comprehensive Guide to Machine Learning**
Machine learning is a subset of artificial intelligence that enables systems to learn...
[Source](https://example.com/ml-guide)

**2. Latest Updates on Machine Learning**
Stay informed with the latest developments in ML research and applications...
[Source](https://example.com/ml-updates)
```

## Performance Optimization

### Strategies Implemented

1. **Caching**: Session state management reduces redundant API calls
2. **Async Operations**: Non-blocking API requests
3. **Result Limiting**: Fetch only necessary data (5-10 items)
4. **Fallback Chain**: Multiple data sources ensure availability
5. **Error Recovery**: Graceful degradation maintains functionality

### Response Time Targets

- News fetching: < 2 seconds
- General queries: < 3 seconds
- Mixed queries: < 4 seconds

## Troubleshooting

### Common Issues

**Issue**: "API key not configured"
- **Solution**: Add API keys to `.env` file

**Issue**: "No news articles found"
- **Solution**: Try different category or broader search terms

**Issue**: "Rate limit exceeded"
- **Solution**: Wait before making more requests or upgrade API tier

**Issue**: "Connection timeout"
- **Solution**: Check internet connection and API service status

### Debug Mode

Enable logging by setting environment variable:
```bash
export LOG_LEVEL=DEBUG
```

## Project Structure

```
newsgenie/
├── app.py                 # Main Streamlit application
├── workflow.py            # LangGraph workflow logic
├── news_api.py           # News API client
├── web_search.py         # Web search tool
├── config.py             # Configuration management
├── requirements.txt      # Python dependencies
├── env.example          # Environment variables template
└── README.md             # Documentation
```

## Future Enhancements

### Planned Features

- [ ] User authentication and personalization
- [ ] Bookmark and save favorite articles
- [ ] Advanced filtering (date range, sources)
- [ ] Multi-language support
- [ ] Export conversation history
- [ ] Integration with more news sources
- [ ] Sentiment analysis of news
- [ ] Topic trending analysis
- [ ] Email digest subscriptions
- [ ] Mobile app version

## Contributing

Guidelines for contributing:
1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

## License

This project is for educational purposes as part of a course end project.

## Support

For issues and questions:
- Review troubleshooting section
- Check API documentation
- Verify environment configuration
- Ensure all dependencies are installed

## Acknowledgments

- **News API** for news data
- **OpenAI** for language model capabilities
- **LangChain/LangGraph** for workflow orchestration
- **Streamlit** for UI framework

---

**Built with ❤️ for the Course End Project**

*NewsGenie - Your intelligent companion for news and information*