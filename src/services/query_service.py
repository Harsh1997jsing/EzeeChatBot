import time
from fastapi import HTTPException
from chromadb import PersistentClient
from .stats_service import record_chat, mark_unanswered
from src.model_config.llm_config import OpenAIService
import os
from dotenv import load_dotenv  
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


client = PersistentClient(path="chroma_db")
openai_service = OpenAIService(api_key=OPENAI_API_KEY)




openai_ef = openai_service.get_embedding_function()

SYSTEM_PROMPT = """
You are a helpful assistant.

Answer ONLY from the provided context.
If the answer is not present, reply exactly:
"I could not find the information in the knowledge base."

Do not fabricate information.
"""



async def chat(bot_id: str, user_message: str, history: list = None):

    collection_name = f"bot_{bot_id}"

    collection = client.get_collection(
        name=collection_name,
        embedding_function=openai_ef
    )

    results = collection.query(
        query_texts=[user_message],
        n_results=5
    )

    docs = results.get("documents", [[]])[0]
    context = "\n\n".join(docs)

    if not context.strip():
        await mark_unanswered(bot_id)
        return "I could not find the information in the knowledge base."

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": f"Context:\n{context}\n\nQuestion:\n{user_message}"
    })

    start = time.time()

    response = openai_service.client.chat.completions.create(
        model=openai_service.chat_model,
        messages=messages,
        temperature=0.3
    )

    answer = response.choices[0].message.content

    latency_ms = int((time.time() - start) * 1000)

    tokens = response.usage.total_tokens if response.usage else 0

    is_unanswered = "could not find the information" in answer.lower()

    record_chat(
        bot_id=bot_id,
        latency_ms=latency_ms,
        tokens=tokens,
        is_unanswered=is_unanswered
    )

    if is_unanswered:
        mark_unanswered(bot_id)

    return answer