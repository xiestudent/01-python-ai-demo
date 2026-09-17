import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from app.services.context_service import build_context
from app.services.memory import add_message
from app.services.rag_service import build_rag_context

load_dotenv()


def build_ai_context(
    conversation_id: str,
    question: str,
):
    # 原有聊天上下文
    context = build_context(conversation_id)

    # RAG 检索上下文
    rag_context = build_rag_context(
        question,
        retrieve_top_k=10,
        final_top_k=3,
    )

    if rag_context:
        context.insert(
            1,
            {
                "role": "system",
                "content": rag_context,
            },
        )

    return context


def ask_deepseek(conversation_id: str, question: str) -> str:

    api_key = os.getenv("DEEPSEEK_API_KEY")

    client = OpenAI(
        api_key=api_key,
        base_url="http://ai-token.anlanyun.com/v1",
    )

    add_message(conversation_id, "user", question)

    context = build_ai_context(
        conversation_id,
        question,
    )

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=context,
    )

    answer = response.choices[0].message.content

    add_message(conversation_id, "assistant", answer)

    return answer


def stream_deepseek(conversation_id: str, question: str):

    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="http://ai-token.anlanyun.com/v1",
    )

    add_message(conversation_id, "user", question)

    context = build_ai_context(
        conversation_id,
        question,
    )

    stream = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=context,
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
