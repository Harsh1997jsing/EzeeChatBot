from fastapi import FastAPI
from src.services.indexing_service import upload_knowledge
from src.services.query_service import chat
from src.services.stats_service import get_stats
from src.schema import  ChatRequest, StatsResponse, UploadResponse

from fastapi import UploadFile, File, Form
from typing import Optional

app = FastAPI()

@app.post("/upload", response_model=UploadResponse)
async def upload(
    url: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None)
):
    bot_id = await upload_knowledge(
        url=url,
        file=file
    )

    return UploadResponse(
        bot_id=bot_id,
        status="ready"
    )

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):

    answer = await chat(
        request.bot_id,
        request.user_message,
        request.conversation_history
    )

    return {"response": answer}


@app.get("/stats/{bot_id}", response_model=StatsResponse)
def stats(bot_id: str):
    return get_stats(bot_id)