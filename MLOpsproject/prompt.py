import mlflow
import mlflow.pyfunc
import chromadb
import requests
import hashlib
from datetime import datetime

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_experiment("rag-query-tracking")

PROMPT_TEMPLATES = {
    "v1_basic": """Context: {context}\nQuestion: {question}\nAnswer:""",
    "v2_structured": """You are a helpful assistant. Use only the provided context.\nCONTEXT:\n{context}\nQUESTION: {question}\nProvide a clear, concise answer based solely on the context above:""",
    "v3_cot": """Context information:\n{context}\nGiven the context above, answer the following question step by step:\nQuestion: {question}\nLet's think through this:"""
}


# ─── FIX 1: question is logged as a TAG, not a param ─────────────────────────
# mlflow.log_params() has a 500-character limit per value.
# Long questions silently fail or raise MlflowException.
# Tags have no such limit — use them for free-text strings like questions.
# ─────────────────────────────────────────────────────────────────────────────

def simple_score(response: str, question: str) -> dict:
    """
    FIX 2: You need NUMERIC METRICS for the Compare tab to show anything useful.
    MLflow's compare view is a table of numbers — it cannot diff text files.
    
    This function produces basic numeric scores WITHOUT needing rouge or RAGAS
    so the project runs immediately with zero extra dependencies.
    
    Later you can swap in rouge_score or deepeval for proper evals.
    """
    words = response.split()
    sentences = [s.strip() for s in response.split('.') if s.strip()]
    
    # Keyword overlap: how many question words appear in the response?
    q_words = set(question.lower().split())
    r_words = set(response.lower().split())
    overlap = len(q_words & r_words) / max(len(q_words), 1)
    
    return {
        "response_word_count":    len(words),
        "response_char_count":    len(response),
        "sentence_count":         len(sentences),
        "avg_sentence_length":    round(len(words) / max(len(sentences), 1), 2),
        "question_keyword_overlap": round(overlap, 3),   # 0.0 → 1.0
    }


def retrieve_context(query: str, collection_name: str = "rag_docs", top_k: int = 3):
    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_collection(collection_name)
    resp = requests.post(
        "http://localhost:11434/api/embeddings",
        json={"model": "nomic-embed-text", "prompt": query}
    )
    query_embedding = resp.json()["embedding"]
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)
    context = "\n\n".join(results["documents"][0])
    return context, results["distances"][0]


def rag_query(
    question: str,
    prompt_version: str = "v2_structured",
    model: str = "deepseek-r1:1.5b",
    temperature: float = 0.3,
    top_k: int = 3
):
    run_name = f"{prompt_version}__{model}__temp{temperature}"

    with mlflow.start_run(run_name=run_name):

        mlflow.log_params({
            "prompt_version": prompt_version,
            "model":          model,
            "temperature":    temperature,
            "top_k":          top_k,
        })
        mlflow.set_tag("question", question[:500])
        mlflow.set_tag("question_hash", hashlib.md5(question.encode()).hexdigest())

        context, distances = retrieve_context(question, top_k=top_k)
        avg_dist = round(sum(distances) / len(distances), 4)

        template = PROMPT_TEMPLATES[prompt_version]
        full_prompt = template.format(context=context, question=question)
        mlflow.log_text(full_prompt, "full_prompt.txt")
        mlflow.log_text(context,    "retrieved_context.txt")

        start = datetime.now()
        resp = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model":   model,
                "prompt":  full_prompt,
                "stream":  False,
                "options": {"temperature": temperature}
            }
        )
        # ── FIX: capture latency into a variable BEFORE building scores ───────
        latency = round((datetime.now() - start).total_seconds(), 3)

        raw = resp.json()
        if "error" in raw:
            error_msg = raw["error"]
            print(f"\n Ollama error: {error_msg}")
            mlflow.set_tag("run_status", "FAILED")
            mlflow.set_tag("error", error_msg)
            raise RuntimeError(f"Ollama error: {error_msg}")

        if "response" not in raw:
            print(f"\n Unexpected Ollama response: {raw}")
            mlflow.set_tag("run_status", "FAILED")
            raise RuntimeError(f"Unexpected Ollama response keys: {list(raw.keys())}")

        response = raw["response"]
        mlflow.log_text(response, "response.txt")

        scores = simple_score(response, question)

        # ── FIX: add latency and dist INTO the scores dict so caller can use it
        scores["latency_seconds"]        = latency
        scores["avg_retrieval_distance"] = avg_dist
        scores["prompt_char_count"]      = len(full_prompt)
        # ─────────────────────────────────────────────────────────────────────

        mlflow.log_metrics(scores)   # now logs everything including latency

        mlflow.set_tag("run_status", "SUCCESS")
        mlflow.set_tags({
            "prompt_version": prompt_version,
            "model_family":   model.split(":")[0],
        })

        return response, scores      # scores now has latency_seconds in it
# ─────────────────────────────────────────────────────────────────────────────
# FIX 3: Run ALL versions in one script so 3 runs are created immediately.
# Then in MLflow UI: tick all 3 checkboxes → Compare button appears top-right.
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    question = "What are the key differences between Docker and Kubernetes?"

    results = {}
    for version in ["v1_basic", "v2_structured", "v3_cot"]:
        print(f"\n{'='*50}")
        print(f"Running: {version}")
        response, scores = rag_query(
            question=question,
            prompt_version=version,
            model="deepseek-r1:1.5b",   # ← your actual model name
            temperature=0.3
        )
        results[version] = scores
        print(f"Words: {scores['response_word_count']} | "
              f"Overlap: {scores['question_keyword_overlap']} | "
              f"Latency: {scores['latency_seconds']}s")   # ← works now

    print("\n\n── Summary ──")
    print(f"{'Version':<20} {'Words':>6} {'Overlap':>8} {'Latency':>8}")
    print("-" * 46)
    for v, s in results.items():
        print(f"{v:<20} {s['response_word_count']:>6} "
              f"{s['question_keyword_overlap']:>8.3f} "
              f"{s['latency_seconds']:>7.2f}s")

    print("\n→ Open http://localhost:5000")
    print("→ Click experiment 'rag-query-tracking'")
    print("→ Tick all 3 run checkboxes → Compare button appears top-right")