import os

from dotenv import load_dotenv
from openai import OpenAI

from app.services.memory import (
    get_messages,
    get_summary,
    get_summarized_count,
    save_summary,
    save_summarized_count,
)

load_dotenv()


KEEP_RECENT_MESSAGES = 5


def summarize_if_needed(conversation_id: str):
    messages = get_messages(conversation_id)

    # 没超过5条，不需要摘要
    if len(messages) <= KEEP_RECENT_MESSAGES:
        return

    summarized_count = get_summarized_count(conversation_id)

    # 除最近5条以外，都应该进入摘要
    target_count = len(messages) - KEEP_RECENT_MESSAGES

    # 这些消息已经摘要过
    if target_count <= summarized_count:
        return

    # 只取“之前没有摘要过”的消息
    new_messages = messages[summarized_count:target_count]

    old_summary = get_summary(conversation_id)

    text = "\n".join(
        f"{message['role']}: {message['content']}" for message in new_messages
    )

    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="http://ai-token.anlanyun.com/v1",
    )

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": (
                    "你负责压缩聊天历史。"
                    "请保留重要事实、用户需求、结论、上下文和未完成事项，"
                    "删除无意义重复内容。"
                ),
            },
            {
                "role": "user",
                "content": f"""
已有摘要：

{old_summary}

新增历史消息：

{text}

请生成新的完整历史摘要。
""",
            },
        ],
        temperature=0.2,
    )

    new_summary = response.choices[0].message.content or ""

    save_summary(
        conversation_id,
        new_summary,
    )

    save_summarized_count(
        conversation_id,
        target_count,
    )
