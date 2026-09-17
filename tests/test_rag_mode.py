from app.services.ai import ask_deepseek
from app.services.knowledge_service import init_demo_knowledge

init_demo_knowledge()


question = "这个项目为什么使用 Redis？"


print("===== Hybrid RAG =====")

answer = ask_deepseek(
    conversation_id="hybrid-test",
    question=question,
    strict_rag=False,
)

print(answer)


print("\n===== Strict RAG =====")

answer = ask_deepseek(
    conversation_id="strict-test",
    question=question,
    strict_rag=True,
)

print(answer)
