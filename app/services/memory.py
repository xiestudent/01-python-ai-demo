conversations = {}


def get_messages(conversation_id: str):
    if conversation_id not in conversations:
        conversations[conversation_id] = [
            {
                "role": "system",
                "content": "你是一个有帮助的AI助手",
            }
        ]

    return conversations[conversation_id]


def add_message(conversation_id: str, role: str, content: str):
    messages = get_messages(conversation_id)

    messages.append(
        {
            "role": role,
            "content": content,
        }
    )
