import json
from datetime import datetime
import os

STATS_FILE = "stats.json"

if not os.path.exists(STATS_FILE):
    with open(STATS_FILE, "w") as f:
        json.dump({}, f)

def load_stats():
    with open(STATS_FILE) as f:
        return json.load(f)

def save_stats(data):
    with open(STATS_FILE, "w") as f:
        json.dump(data, f, indent=2)

def update_bot_metadata(bot_id: str, total_chunks: int):
    """Called after upload — stores total chunks (useful for future stats)."""
    data = load_stats()
    if bot_id not in data:
        data[bot_id] = {
            "messages": 0,
            "total_latency": 0,
            "total_tokens": 0,
            "unanswered": 0,
            "total_chunks": 0
        }
    data[bot_id]["total_chunks"] = total_chunks
    save_stats(data)        

def record_chat(bot_id: str, latency_ms: int, tokens: int, is_unanswered: bool):
    data = load_stats()
    if bot_id not in data:
        data[bot_id] = {"messages": 0, "total_latency": 0, "total_tokens": 0, "unanswered": 0}
    
    data[bot_id]["messages"] += 1
    data[bot_id]["total_latency"] += latency_ms
    data[bot_id]["total_tokens"] += tokens
    if is_unanswered:
        data[bot_id]["unanswered"] += 1
    save_stats(data)

def mark_unanswered(bot_id: str):
    """Called when NO relevant chunks are found (early fallback)."""
    data = load_stats()
    if bot_id not in data:
        data[bot_id] = {"messages": 0, "total_latency": 0, "total_tokens": 0, "unanswered": 0}
    
    data[bot_id]["unanswered"] += 1
    data[bot_id]["messages"] += 1  
    save_stats(data)    

def get_stats(bot_id: str):
    data = load_stats()
    bot = data.get(bot_id, {"messages": 0, "total_latency": 0, "total_tokens": 0, "unanswered": 0})
    avg_latency = bot["total_latency"] / bot["messages"] if bot["messages"] else 0
    cost_usd = round(bot["total_tokens"] * 0.00015 / 1000, 4)
    return {
        "total_messages": bot["messages"],
        "avg_latency_ms": round(avg_latency, 2),
        "estimated_cost_usd": cost_usd,
        "unanswered_questions": bot["unanswered"]
    }