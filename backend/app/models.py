from pydantic import BaseModel, Field
from typing import List

class AskRequest(BaseModel):
    doc_id: str = Field(..., description="Document ID from /upload")
    question: str = Field(..., min_length=1)
    top_k: int = Field(4, ge=1, le=10)

class AskResponse(BaseModel):
    doc_id: str
    question: str
    top_k: int
    answer: str
    references: List[str]

class UploadResponse(BaseModel):
    doc_id: str
