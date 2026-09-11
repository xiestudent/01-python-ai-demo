import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from .memory import add_message, get_messages

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def ask_deepseek(conversation_id: str, question: str) -> str:

    api_key = os.getenv("DEEPSEEK_API_KEY")

    client = OpenAI(
        api_key=api_key,
        base_url="http://ai-token.anlanyun.com/v1",
    )

    add_message(conversation_id, "user", question)

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=get_messages(conversation_id),
    )

    answer = response.choices[0].message.content

    add_message(conversation_id, "assistant", answer)

    return answer

def stream_deepseek(conversation_id: str, question: str):
    api_key = os.getenv("DEEPSEEK_API_KEY")

    client = OpenAI(
        api_key=api_key,
        base_url="http://ai-token.anlanyun.com/v1",
    )

    add_message(conversation_id, "user", question)

    stream = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=get_messages(conversation_id),
        stream=True,
    )

    full_answer = ""

    for chunk in stream:
        if not chunk.choices:
            continue

        content = chunk.choices[0].delta.content

        if content:
            full_answer += content
            yield content

    add_message(conversation_id, "assistant", full_answer)    
