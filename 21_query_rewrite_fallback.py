def is_weak_query(query):
    return len(query.split()) <= 2
def rewrite_query(query):
    rewrite_map = {
        "ai": "What is Artificial Intelligence?",
        "ml": "What is machine learning?",
        "dl": "What is deep learning?"
    }

    return rewrite_map.get(query.lower(), query)
def keyword_search(query, documents):
    results = []

    for doc in documents:
        if query.lower() in doc["text"].lower():
            results.append(doc)

    return results
def retrieve_with_fallback(query, documents, vector_retrieve):

    # Step 1: Try vector search
    results = vector_retrieve(query)

    if results:
        return results, "vector"

    # Step 2: Try keyword search
    keyword_results = keyword_search(query, documents)

    if keyword_results:
        return keyword_results, "keyword"

    # Step 3: No result
    return [], "none"
def handle_query(query, documents, vector_retrieve):

    # Step 1: Detect weak query
    if is_weak_query(query):
        print("Weak query detected. Rewriting...")
        query = rewrite_query(query)

    # Step 2: Retrieve
    results, method = retrieve_with_fallback(query, documents, vector_retrieve)

    if not results:
        return "Not enough evidence to answer this question."

    return results