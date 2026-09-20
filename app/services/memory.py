import json
import os

import redis
from dotenv import load_dotenv

load_dotenv()

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    password=os.getenv("REDIS_PASSWORD"),
    decode_responses=True,
)


def get_messages(conversation_id: str):
    key = f"conversation:{conversation_id}"

    data = redis_client.get(key)

    if not data:
        return []

    return json.loads(data)


def add_message(
    conversation_id: str,
    role: str,
    content: str,
    sources: list[dict] | None = None,
):
    key = f"conversation:{conversation_id}"

    messages = get_messages(conversation_id)

    message = {
        "role": role,
        "content": content,
    }

    if sources is not None:
        message["sources"] = sources

    messages.append(message)

    redis_client.set(
        key,
        json.dumps(messages, ensure_ascii=False),
    )


def get_summary(conversation_id: str):
    key = f"conversation:{conversation_id}:summary"

    return redis_client.get(key) or ""


def save_summary(conversation_id: str, summary: str):
    key = f"conversation:{conversation_id}:summary"

    redis_client.set(key, summary)


def get_summarized_count(conversation_id: str):
    key = f"conversation:{conversation_id}:summarized_count"

    value = redis_client.get(key)

    return int(value) if value else 0


def save_summarized_count(conversation_id: str, count: int):
    key = f"conversation:{conversation_id}:summarized_count"

    redis_client.set(key, count)


def get_history(conversation_id: str):
    return get_messages(conversation_id)
