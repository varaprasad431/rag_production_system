def build_prompt(query, context):
    return f"""
Answer ONLY from context.

Context:
{context}

Question:
{query}

Return:
- Answer
- Citations
- Confidence
"""