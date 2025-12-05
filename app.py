from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import os
import sys
from datetime import datetime
from langchain_core.messages import HumanMessage

sys.path.append(os.path.abspath(os.path.join(os.getcwd(), '.')))
from agents.graph import build_graph
from agents.formatter import create_pdf_report

st.set_page_config(page_title="Agentic News Summarizer", layout="wide")
st.title("🤖 Agentic Weekly News Summarizer")

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = "search"
if 'graph_state' not in st.session_state:
    st.session_state.graph_state = None
if 'final_report' not in st.session_state:
    st.session_state.final_report = None

# Sidebar for API keys
with st.sidebar:
    st.header("API Keys")
    st.info("Requires both SerpApi (for news) and OpenAI (for analysis) keys.")

    serpapi_key = st.text_input("SerpApi Key", type="password", value=os.environ.get("SERPAPI_API_KEY", ""))
    openai_key = st.text_input("OpenAI Key", type="password", value=os.environ.get("OPENAI_API_KEY", ""))

    if serpapi_key:
        os.environ["SERPAPI_API_KEY"] = serpapi_key
    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key

    if not (serpapi_key and openai_key):
        st.warning("⚠️ Please enter your API keys to proceed.")
    else:
        st.success("✅ API keys configured")

# Step 1: Search for articles
if st.session_state.step == "search":
    if "SERPAPI_API_KEY" in os.environ and "OPENAI_API_KEY" in os.environ:
        st.header("Step 1: Search for a Topic")
        st.write("Enter a news topic and the agent will fetch, cluster, and analyze relevant articles.")

        with st.form("search_form"):
            topic = st.text_input(
                "Enter a news topic:",
                "global semiconductor industry",
                help="Be specific for best results"
            )
            num_articles = st.slider(
                "Number of articles to fetch:",
                min_value=20,
                max_value=200,
                value=100,
                step=10
            )
            submitted = st.form_submit_button("🚀 Engage Agent")

        if submitted:
            with st.spinner("🤖 Agent at work: Fetching and clustering articles..."):
                try:
                    graph = build_graph()
                    initial_state = {
                        "messages": [HumanMessage(content=f"Analyze news about: {topic}")],
                        "topic": topic,
                        "num_articles": num_articles,
                        "articles": None,
                        "clusters": None,
                        "executive_summary": None,
                        "next": ""
                    }

                    final_state = None
                    clustering_done = False
                    for state in graph.stream(initial_state, {"recursion_limit": 20}):
                        final_state = state
                        for key, value in state.items():
                            if isinstance(value, dict) and "clusters" in value and value["clusters"] is not None:
                                clustering_done = True
                                break
                        if clustering_done:
                            break

                    if final_state:
                        last_node_output = list(final_state.values())[0]
                        full_state = {**initial_state, **last_node_output}

                        if full_state.get('clusters') and len(full_state['clusters']) > 0:
                            st.session_state.graph_state = full_state
                            st.session_state.step = "refine"
                            st.success(f"✅ Found {len(full_state['clusters'])} news event clusters!")
                            st.rerun()
                        else:
                            st.error("❌ The agent couldn't cluster articles. Try a different topic or fewer articles.")
                    else:
                        st.error("❌ No state returned from graph execution.")

                except Exception as e:
                    st.error(f"❌ Error during processing: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
    else:
        st.info("👈 Please enter your API keys in the sidebar to begin.")

# Step 2: Refine selection
elif st.session_state.step == "refine":
    st.header("Step 2: Refine Your Report")
    st.info("The agent has grouped articles into events. Select which to include in your final report.")

    clusters = st.session_state.graph_state.get('clusters', [])

    if not clusters:
        st.error("No clusters available. Please start over.")
        if st.button("🔄 Start Over"):
            st.session_state.clear()
            st.rerun()
    else:
        selections = {}
        for i, cluster in enumerate(clusters):
            articles = cluster.get('articles', [])
            temp_title = f"Cluster #{i+1} ({len(articles)} articles)"

            with st.expander(temp_title, expanded=(i < 3)):
                selections[i] = st.checkbox("Include this cluster", value=True, key=f"select_{i}")

                st.write("**Sample articles:**")
                for j, article in enumerate(articles[:5]):
                    st.write(f"**{j+1}. {article.get('title', 'Untitled')}**")
                    st.caption(f"{article.get('text', 'No summary available.')}")
                    if article.get('source'):
                        source_name = article.get('source', {}).get('name', 'Unknown')
                        st.caption(f"Source: {source_name}")
                    if j < 4:
                        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("⬅️ Back to Search"):
                st.session_state.step = "search"
                st.rerun()
        with col2:
            if st.button("📝 Generate Final Report"):
                selected_clusters = [c for i, c in enumerate(clusters) if selections[i]]
                if not selected_clusters:
                    st.warning("⚠️ Please select at least one cluster.")
                else:
                    st.session_state.graph_state['clusters'] = selected_clusters
                    st.session_state.step = "generate"
                    st.rerun()

# Step 3: Generate final report
elif st.session_state.step == "generate":
    st.header("Step 3: Your Final Report")

    with st.spinner("🤖 Agent at work: Analyzing, summarizing, and formatting..."):
        try:
            graph = build_graph()
            current_state = st.session_state.graph_state.copy()
            
            # --- FIX: Accumulate all state updates from the final run ---
            final_updates = {}
            for state_update in graph.stream(current_state, {"recursion_limit": 20}):
                key, value = list(state_update.items())[0]
                final_updates.update(value)

            if final_updates:
                full_report_data = {**current_state, **final_updates}
                full_report_data['generated_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.final_report = full_report_data
                st.success("✅ Report generated successfully!")
            else:
                st.error("Failed to generate report.")
                st.stop()

            report = st.session_state.final_report
            st.subheader("📋 Executive Summary")
            st.write(report.get('executive_summary', 'No executive summary available.'))
            st.markdown("---")

            for i, cluster_data in enumerate(report.get("clusters", [])):
                st.subheader(f"📰 {cluster_data.get('title', f'Event {i+1}')}")
                st.write(f"**Summary:** {cluster_data.get('summary', 'No summary available.')}")
                sentiment = cluster_data.get('sentiment', 'Unknown')
                if sentiment == 'Positive':
                    st.success(f"😊 Sentiment: {sentiment}")
                elif sentiment == 'Negative':
                    st.error(f"😟 Sentiment: {sentiment}")
                else:
                    st.info(f"😐 Sentiment: {sentiment}")
                st.write("**Key Entities:**")
                entities = cluster_data.get('entities', {})
                if entities and any(entities.values()):
                    st.json(entities)
                else:
                    st.write("No key entities identified.")
                st.markdown("---")

            pdf_path = create_pdf_report(report, output_path="News_Summary_Report.pdf")
            with open(pdf_path, "rb") as f:
                st.download_button(
                    "⬇️ Download PDF Report", f, f"news_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", "application/pdf"
                )

        except Exception as e:
            st.error(f"❌ Error generating report: {str(e)}")
            import traceback
            st.code(traceback.format_exc())

    if st.button("🔄 Start Over"):
        st.session_state.clear()
        st.rerun()