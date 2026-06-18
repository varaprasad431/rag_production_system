def is_weak_query(query):
    return len(query.split()) <= 2

def rewrite_query(query):
    mapping = {
        "ai": "What is Artificial Intelligence?",
        "ml": "What is machine learning?"
    }
    return mapping.get(query.lower(), query)

def fallback_keyword(query, docs):
    results = []
    for d in docs:
        if query.lower() in d.page_content.lower():
            results.append(d)
    return results