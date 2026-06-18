# app.py
import streamlit as st
import mlflow
import pandas as pd
from prompt import rag_query, PROMPT_TEMPLATES

st.set_page_config(page_title="RAG + MLflow Explorer", layout="wide")

st.title("RAG Application — with Prompt Version Tracking")

col1, col2 = st.columns([2, 1])

with col1:
    question = st.text_area("Your question", height=100)
    
    prompt_version = st.selectbox(
        "Prompt template version",
        options=list(PROMPT_TEMPLATES.keys()),
        help="Each version is tracked separately in MLflow"
    )
    
    model = st.selectbox("Ollama model", ["llama3", "mistral", "deepseek-r1:1.5b"])
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.05)
    top_k = st.slider("Retrieved chunks (top-k)", 1, 10, 3)

with col2:
    st.subheader("Prompt preview")
    st.code(PROMPT_TEMPLATES[prompt_version][:200] + "...")

if st.button("Run RAG Query", type="primary"):
    with st.spinner("Querying..."):
        response = rag_query(question, prompt_version, model, temperature, top_k)
    st.success("Done! Run logged to MLflow.")
    st.write(response)

# Show recent runs from MLflow
st.divider()
st.subheader("Recent experiment runs")

client = mlflow.MlflowClient("http://localhost:5000")
experiment = client.get_experiment_by_name("rag-query-tracking")
if experiment:
    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        order_by=["start_time DESC"],
        max_results=10
    )
    df = pd.DataFrame([{
        "Run": r.info.run_name,
        "Prompt": r.data.params.get("prompt_version"),
        "Model": r.data.params.get("model"),
        "Latency (s)": round(r.data.metrics.get("latency_seconds", 0), 2),
        "Words": r.data.metrics.get("response_length_words", 0),
    } for r in runs])
    st.dataframe(df, use_container_width=True)