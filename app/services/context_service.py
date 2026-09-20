from app.services.memory import (
    get_messages,
    get_summary,
    get_summarized_count,
)

from app.services.summary_service import summarize_if_needed

SYSTEM_PROMPT = "你是一个有帮助的AI助手。"


def build_context(conversation_id: str):

    # 首先判断是否需要压缩历史
    summarize_if_needed(conversation_id)

    messages = get_messages(conversation_id)

    summary = get_summary(conversation_id)

    summarized_count = get_summarized_count(conversation_id)

    context = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]

    # 如果已经存在历史摘要
    if summary:
        context.append(
            {
                "role": "system",
                "content": f"""
以下是之前聊天内容的摘要：

{summary}

请结合这些历史信息继续回答用户。
""",
            }
        )

    # 加入尚未被摘要的最近消息
    recent_messages = messages[summarized_count:]

    for message in recent_messages:
        context.append(
            {
                "role": message["role"],
                "content": message["content"],
            }
        )

    return context
