from pydantic import BaseModel, HttpUrl
from typing import List, Optional


class UploadResponse(BaseModel):
    bot_id: str
    status: str


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    bot_id: str
    user_message: str
    conversation_history: Optional[List[Message]] = []


class StatsResponse(BaseModel):
    bot_id: str
    total_messages: int
    avg_latency_ms: float
    estimated_token_cost_usd: float
    unanswered_count: int