from datetime import datetime
from typing import List

from pydantic import BaseModel


class ChatMessage(BaseModel):
    message: str
    session_id: str


class ChatResponse(BaseModel):
    response: str
    sources: List[str] = []
    session_id: str
    timestamp: datetime


class DocumentInfo(BaseModel):
    filename: str
    doc_id: str
    processed_at: datetime
    chunk_count: int
