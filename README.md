# Agentic News Summarizer

An intelligent, multi-agent AI system that automatically retrieves, clusters, and analyzes news articles using LangGraph and OpenAI. The system provides comprehensive summaries, sentiment analysis, and generates professional PDF reports.

![Agent Workflow](graph_visualization.png)

## ✨ Features

- **🔍 Intelligent News Retrieval**: Fetches real-time news articles using SerpAPI
- **🧠 Smart Clustering**: Groups related articles using K-Means clustering with OpenAI embeddings
- **📊 Comprehensive Analysis**: Extracts key insights, entities, and sentiment from news clusters
- **📝 Executive Summaries**: Generates concise, high-level overviews of news trends
- **📄 PDF Report Generation**: Creates professional, downloadable analysis reports
- **🎯 Multi-Agent Architecture**: Orchestrates specialized agents for different tasks using LangGraph

## 🏗️ Architecture

The system uses a **LangGraph StateGraph** to orchestrate multiple specialized agents:

1. **Retriever Agent**: Fetches news articles from Google News via SerpAPI
2. **Clusterer Agent**: Groups related articles using ML-based clustering
3. **Analyst Agent**: Analyzes each cluster for sentiment, entities, and key themes
4. **Summarizer Agent**: Generates comprehensive executive summaries

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- OpenAI API Key
- SerpAPI Key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Ajiteshreddy7/News-agent-LangGraph.git
   cd News-agent-LangGraph
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   
   Create a `.env` file in the project root:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   SERPAPI_API_KEY=your_serpapi_api_key_here
   ```

### Running the Application

```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

## 📖 Usage

1. **Enter API Keys**: Add your OpenAI and SerpAPI keys in the sidebar (or use `.env` file)
2. **Enter Topic**: Type a news topic you want to analyze (e.g., "Artificial Intelligence")
3. **Set Article Count**: Choose how many articles to retrieve (default: 20)
4. **Run Analysis**: Click "Search & Analyze" to start the agent workflow
5. **Review Results**: View clustered news events with summaries and insights
6. **Download Report**: Generate and download a professional PDF report

## 🛠️ Technology Stack

- **AI/ML Framework**: LangChain, LangGraph, OpenAI GPT-4
- **Machine Learning**: scikit-learn (K-Means clustering)
- **Embeddings**: OpenAI text-embedding-3-small
- **Web Framework**: Streamlit
- **API Integration**: SerpAPI (Google News)
- **PDF Generation**: ReportLab
- **Environment Management**: python-dotenv

## 📁 Project Structure

```
news-agent/
├── agents/
│   ├── __init__.py
│   ├── graph.py          # LangGraph state machine and agent nodes
│   └── formatter.py      # PDF report generation
├── app.py                # Streamlit web application
├── visualize_graph.py    # Graph visualization utility
├── requirements.txt      # Project dependencies
├── .env                  # Environment variables (not in repo)
├── .gitignore           # Git ignore rules
└── README.md            # Project documentation
```

## 🔑 API Keys

### Getting API Keys

- **OpenAI API**: Sign up at [platform.openai.com](https://platform.openai.com/)
- **SerpAPI**: Get your key at [serpapi.com](https://serpapi.com/)

Both services offer free tiers suitable for testing.

## 🎨 Key Features Explained

### Multi-Agent Workflow
The system uses LangGraph to create a sophisticated state machine where each agent has a specific role, ensuring clean separation of concerns and maintainable code.

### Intelligent Clustering
Articles are converted to vector embeddings and clustered using K-Means algorithm, automatically identifying related news stories and emerging trends.

### Structured Output
Uses Pydantic models with LangChain's structured output to ensure consistent, validated responses from the LLM.

### PDF Reports
Professional reports include:
- Executive summary
- Detailed analysis of each news cluster
- Sentiment analysis
- Key entities (people, organizations, locations)
- Source attribution

## 🐛 Troubleshooting

**Issue**: `ModuleNotFoundError`
- **Solution**: Ensure all dependencies are installed: `pip install -r requirements.txt`

**Issue**: API errors
- **Solution**: Verify your API keys are correct and have sufficient credits

**Issue**: No articles found
- **Solution**: Try different search terms or check your SerpAPI quota

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

## 👤 Author

**Ajitesh Reddy**
- GitHub: [@Ajiteshreddy7](https://github.com/Ajiteshreddy7)

## 🙏 Acknowledgments

- LangChain team for the excellent agent framework
- OpenAI for GPT-4 and embeddings API
- SerpAPI for news retrieval capabilities

---

⭐ If you find this project useful, please consider giving it a star!
