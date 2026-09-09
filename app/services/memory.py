messages = [{"role": "system", "content": "你是一个有帮助的AI助手"}]


def add_message(role, content):

    messages.append({"role": role, "content": content})


def get_messages():

    return messages
