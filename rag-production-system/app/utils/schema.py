from pydantic import BaseModel
from typing import List

class RAGResponse(BaseModel):
    answer: str
    citations: List[str]
    confidence_note: str