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

    if data:
        return json.loads(data)

    return [
        {
            "role": "system",
            "content": "你是一个有帮助的AI助手",
        }
    ]


def add_message(conversation_id: str, role: str, content: str):
    key = f"conversation:{conversation_id}"

    messages = get_messages(conversation_id)

    messages.append(
        {
            "role": role,
            "content": content,
        }
    )

    redis_client.set(
        key,
        json.dumps(messages, ensure_ascii=False),
    )


def get_history(conversation_id: str):
    messages = get_messages(conversation_id)

    return [message for message in messages if message["role"] != "system"]
