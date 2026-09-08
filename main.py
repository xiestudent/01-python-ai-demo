import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def ask_deepseek(question: str) -> str:
    """向 DeepSeek 发送问题并返回模型回复。"""

    api_key = os.getenv("DEEPSEEK_API_KEY")

    if not api_key:
        raise RuntimeError("请先设置环境变量 DEEPSEEK_API_KEY")

    client = OpenAI(
        api_key=api_key,
        base_url="http://ai-token.anlanyun.com/v1",
    )

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个经验丰富的程序员。",
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        temperature=0.7,
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    while True:
        question = input("请输入问题：")

        if question == "exit":
            break

        answer = ask_deepseek(question)

        print("\nAI回答：")
        print(answer)
        print("-" * 50)
