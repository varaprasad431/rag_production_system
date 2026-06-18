from pydantic import BaseModel, field_validator
from typing import List

class RAGResponse(BaseModel):
    answer: str
    citations: List[str]
    confidence_note: str

    @field_validator("answer")
    def answer_not_empty(cls, v):
        if len(v.strip()) == 0:
            raise ValueError("Answer is empty")
        return v

    @field_validator("citations")
    def citations_present(cls, v):
        if len(v) == 0:
            raise ValueError("No citations provided")
        return v
    
def guardrail_checks(response_dict):
    
    # Length check
    if len(response_dict["answer"]) < 10:
        return False, "Answer too short"

    # Blacklist check
    if "I think" in response_dict["answer"]:
        return False, "Uncertain answer detected"

    # Citation check
    if not response_dict["citations"]:
        return False, "Missing citations"

    return True, "Valid"

def generate_with_guardrails(query, retrieved_docs):

    # Simulated response
    response = {
        "answer": "AI is the simulation of human intelligence.",
        "citations": ["doc1 chunk1"],
        "confidence_note": "Based on retrieved context"
    }

    # Step 1: Schema validation
    try:
        validated = RAGResponse(**response)
    except Exception as e:
        return f"Schema validation failed: {e}"

    # Step 2: Guardrails
    valid, reason = guardrail_checks(response)

    if not valid:
        return f"Rejected response: {reason}"

    return validated
def safe_rag(query, retrieved_docs, retries=2):

    for attempt in range(retries):
        result = generate_with_guardrails(query, retrieved_docs)

        if isinstance(result, RAGResponse):
            return result

        print(f"Retry {attempt+1}: {result}")

    return "Failed after retries"