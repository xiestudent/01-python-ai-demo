import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from app.services.context_service import build_context
from app.services.memory import add_message
from app.services.rag_service import (
    build_rag_context,
    retrieve_relevant_chunks,
    build_sources,
)

load_dotenv()


def build_ai_context(
    conversation_id: str,
    question: str,
):
    # 原有聊天上下文
    context = build_context(conversation_id)

    rag_results = retrieve_relevant_chunks(
        question,
        retrieve_top_k=4,
        final_top_k=3,
    )

    rag_context = build_rag_context(rag_results)

    sources = build_sources(rag_results)

    if rag_context:
        context.insert(
            1,
            {
                "role": "system",
                "content": rag_context,
            },
        )

    return (
        context,
        rag_results,
        sources,
    )


def ask_deepseek(
    conversation_id: str,
    question: str,
    strict_rag: bool = False,
) -> tuple[str, list[dict]]:

    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="http://ai-token.anlanyun.com/v1",
    )

    add_message(conversation_id, "user", question)

    context, rag_results, sources = build_ai_context(
        conversation_id,
        question,
    )

    if strict_rag and not rag_results:

        answer = "当前知识库中没有足够资料回答该问题。"

        add_message(
            conversation_id,
            "assistant",
            answer,
            sources=[],
        )

        return answer, []

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=context,
    )

    answer = response.choices[0].message.content

    add_message(
        conversation_id,
        "assistant",
        answer,
        sources=sources,
    )

    return answer, sources


def stream_deepseek(
    conversation_id: str,
    question: str,
    strict_rag: bool = False,
):

    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="http://ai-token.anlanyun.com/v1",
    )

    add_message(conversation_id, "user", question)

    context, rag_results, sources = build_ai_context(
        conversation_id,
        question,
    )

    if strict_rag and not rag_results:

        answer = "当前知识库中没有足够资料回答该问题。"

        add_message(
            conversation_id,
            "assistant",
            answer,
            sources=[],
        )

        yield {
            "event": "content",
            "data": {
                "content": answer,
            },
        }

        yield {
            "event": "sources",
            "data": {
                "sources": [],
            },
        }

        yield {
            "event": "done",
            "data": {},
        }

        return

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
            yield {
                "event": "content",
                "data": {
                    "content": content,
                },
            }

    yield {
        "event": "sources",
        "data": {
            "sources": sources,
        },
    }

    add_message(
        conversation_id,
        "assistant",
        full_answer,
        sources=sources,
    )

    yield {
        "event": "done",
        "data": {},
    }
