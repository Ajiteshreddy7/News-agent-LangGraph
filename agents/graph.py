import os
import operator
from typing import TypedDict, List, Dict, Optional, Annotated, Sequence, Literal
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from sklearn.cluster import KMeans
import numpy as np
from serpapi import SerpApiClient
from langgraph.graph import StateGraph, END

# --- 1. Define the State for our Graph ---
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    topic: str
    num_articles: int
    articles: Optional[List[Dict]]
    clusters: Optional[List[Dict]]
    executive_summary: Optional[str]
    next: str

# --- 2. Define the Worker Nodes ---

def retrieve_articles_node(state: AgentState):
    """Fetches news articles using SerpApi."""
    print("--- AGENT: Retriever ---")
    topic = state["topic"]
    num_articles = state["num_articles"]

    params = {
        "engine": "google_news",
        "q": topic,
        "num": num_articles,
        "api_key": os.environ["SERPAPI_API_KEY"]
    }

    try:
        client = SerpApiClient(params)
        results = client.get_dict()
    except Exception as e:
        print(f"Error fetching articles: {e}")
        return {
            "articles": [],
            "messages": [AIMessage(content=f"Failed to retrieve articles: {e}", name="retriever")]
        }

    if "error" in results:
        print(f"SerpApi returned an error: {results['error']}")
        return {
            "articles": [],
            "messages": [AIMessage(content=f"SerpApi error: {results['error']}", name="retriever")]
        }

    articles = []
    if "news_results" in results and results["news_results"]:
        for item in results["news_results"]:
            article_text = item.get("snippet") or item.get("title", "")
            if article_text and len(article_text) > 20:
                articles.append({
                    "title": item.get("title", "Untitled"),
                    "text": article_text,
                    "source": item.get("source", "Unknown"),
                    "url": item.get("link", ""),
                    "date": item.get("date", "")
                })

    print(f"  -> Retrieved {len(articles)} articles")
    return {
        "articles": articles,
        "messages": [AIMessage(content=f"Retrieved {len(articles)} articles about {topic}", name="retriever")]
    }

def cluster_articles_node(state: AgentState):
    """Clusters articles using OpenAI embeddings and KMeans."""
    print("--- AGENT: Clusterer ---")
    articles = state.get("articles", [])

    if not articles:
        print("  -> No articles to cluster")
        return {
            "clusters": [],
            "messages": [AIMessage(content="No articles available to cluster", name="clusterer")]
        }

    try:
        texts = [article['text'] for article in articles]
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small").embed_documents(texts)

        num_clusters = min(10, max(2, len(articles) // 5))
        if len(articles) < 5:
            num_clusters = 1

        if num_clusters < 2:
            print(f"  -> Too few articles for clustering, creating single cluster")
            return {
                "clusters": [{"articles": articles}],
                "messages": [AIMessage(content=f"Created 1 cluster with {len(articles)} articles", name="clusterer")]
            }

        kmeans = KMeans(n_clusters=num_clusters, random_state=42, n_init='auto')
        kmeans.fit(embeddings)

        clustered_data = [[] for _ in range(num_clusters)]
        for i, label in enumerate(kmeans.labels_):
            clustered_data[label].append(articles[i])

        clusters = [{"articles": cluster} for cluster in clustered_data if cluster]
        print(f"  -> Created {len(clusters)} clusters")
        return {
            "clusters": clusters,
            "messages": [AIMessage(content=f"Created {len(clusters)} news event clusters", name="clusterer")]
        }

    except Exception as e:
        print(f"Error clustering articles: {e}")
        return {
            "clusters": [{"articles": articles}],
            "messages": [AIMessage(content=f"Clustering failed, using single cluster: {e}", name="clusterer")]
        }

def analyze_and_summarize_node(state: AgentState):
    """Analyzes each cluster to generate a title, summary, entities, and sentiment."""
    print("--- AGENT: Analyst & Summarizer ---")
    topic = state["topic"]
    clusters = state.get("clusters", [])

    if not clusters:
        print("  -> No clusters to analyze")
        return {
            "clusters": [],
            "messages": [AIMessage(content="No clusters available to analyze", name="analyst")]
        }

    class ClusterAnalysis(BaseModel):
        title: str = Field(description="A short, compelling headline for the news event (6-12 words).")
        summary: str = Field(description="A concise, neutral, single-paragraph summary of the main event.")
        sentiment: str = Field(description="Overall sentiment of the cluster (Positive, Negative, or Neutral).")
        entities: Optional[Dict[str, List[str]]] = Field(None, description="Key people, organizations, and locations mentioned.")

    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    structured_llm = llm.with_structured_output(ClusterAnalysis)

    updated_clusters = []
    for i, cluster in enumerate(clusters):
        print(f"  -> Processing Cluster {i+1}/{len(clusters)}")
        try:
            combined_text = " ".join([article['text'] for article in cluster['articles']])[:4000]

            prompt = ChatPromptTemplate.from_template(
                "You are a senior news analyst. Analyze these news snippets about '{topic}' and provide a structured analysis.\n\nSnippets:\n---\n{text}\n---"
            )
            chain = prompt | structured_llm
            analysis = chain.invoke({"topic": topic, "text": combined_text})

            cluster.update(analysis.dict())
            updated_clusters.append(cluster)
        except Exception as e:
            print(f"  -> Error analyzing cluster {i+1}: {e}")
            cluster.update({
                "title": f"News Event {i+1}",
                "summary": "Analysis unavailable for this cluster.",
                "sentiment": "Neutral",
                "entities": {"people": [], "organizations": [], "locations": []}
            })
            updated_clusters.append(cluster)

    return {
        "clusters": updated_clusters,
        "messages": [AIMessage(content=f"Analyzed {len(updated_clusters)} clusters", name="analyst")]
    }

def executive_summary_node(state: AgentState):
    """Generates a high-level executive summary of all clusters."""
    print("--- AGENT: Executive Summarizer ---")
    topic = state["topic"]
    clusters = state.get("clusters", [])

    if not clusters:
        return {
            "executive_summary": "No significant news events were identified.",
            "messages": [AIMessage(content="No clusters available for summary", name="executive_summarizer")]
        }

    try:
        summaries = [f"Event: {c['title']}\nSummary: {c['summary']}" for c in clusters]
        combined_summaries = "\n\n".join(summaries)

        prompt = f"""You are a top-tier news editor. Synthesize these event summaries about '{topic}'
into a single, high-level executive summary of the most important news and themes.

Summaries:\n---\n{combined_summaries}\n---"""

        llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
        response = llm.invoke(prompt)

        return {
            "executive_summary": response.content,
            "messages": [AIMessage(content="Generated executive summary", name="executive_summarizer")]
        }
    except Exception as e:
        print(f"Error generating executive summary: {e}")
        summary = f"Unable to generate executive summary. {len(clusters)} news events were identified."
        return {
            "executive_summary": summary,
            "messages": [AIMessage(content=summary, name="executive_summarizer")]
        }

# --- 3. Supervisor Node ---
def supervisor_node(state: AgentState) -> Dict[str, str]:
    """Supervisor that decides which agent should act next."""
    print("--- SUPERVISOR ---")
    if state.get("articles") is None:
        print("  -> Decision: Retrieve articles")
        return {"next": "retrieve"}
    if state.get("clusters") is None:
        print("  -> Decision: Cluster articles")
        return {"next": "cluster"}
    clusters = state.get("clusters", [])
    if clusters and (not clusters[0] or "summary" not in clusters[0]):
        print("  -> Decision: Analyze clusters")
        return {"next": "analyze"}
    if state.get("executive_summary") is None:
        print("  -> Decision: Generate executive summary")
        return {"next": "executive"}
    print("  -> Decision: Workflow complete")
    return {"next": "FINISH"}

# --- 4. Build the Graph ---
def build_graph():
    """Build supervisor-based multi-agent workflow"""
    workflow = StateGraph(AgentState)
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("retrieve", retrieve_articles_node)
    workflow.add_node("cluster", cluster_articles_node)
    workflow.add_node("analyze", analyze_and_summarize_node)
    workflow.add_node("executive", executive_summary_node)
    workflow.set_entry_point("supervisor")
    workflow.add_conditional_edges(
        "supervisor",
        lambda x: x["next"],
        {
            "retrieve": "retrieve",
            "cluster": "cluster",
            "analyze": "analyze",
            "executive": "executive",
            "FINISH": END
        }
    )
    workflow.add_edge("retrieve", "supervisor")
    workflow.add_edge("cluster", "supervisor")
    workflow.add_edge("analyze", "supervisor")
    workflow.add_edge("executive", "supervisor")
    return workflow.compile()