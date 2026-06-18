from app.ingestion.loader import load_and_split
from app.retrieval.retriever import build_retriever
from app.utils.query_handler import *
from app.utils.schema import RAGResponse
from app.guardrails.validator import validate_response

docs = load_and_split()
retriever = build_retriever(docs)

def run(query):

    # rewrite
    if is_weak_query(query):
        query = rewrite_query(query)

    # retrieve
    results = retriever.invoke(query)

    # fallback
    if not results:
        results = fallback_keyword(query, docs)

    if not results:
        return "Not enough evidence"

    context = "\n".join([r.page_content for r in results])

    response = {
        "answer": context,
        "citations": [r.metadata.get("source", "unknown") for r in results],
        "confidence_note": "Based on retrieved context"
    }

    if not validate_response(response):
        return "Rejected response"

    return RAGResponse(**response)

# CLI
while True:
    q = input("\nAsk: ")
    if q == "exit":
        break
    print(run(q))