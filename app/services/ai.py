import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from .memory import add_message, get_messages

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def ask_deepseek(question: str) -> str:

    api_key = os.getenv("DEEPSEEK_API_KEY")

    client = OpenAI(
        api_key=api_key,
        base_url="http://ai-token.anlanyun.com/v1",
    )

    add_message("user", question)

    response = client.chat.completions.create(
        model="deepseek-v4-flash", messages=get_messages()
    )

    answer = response.choices[0].message.content

    add_message("assistant", answer)

    return answer
