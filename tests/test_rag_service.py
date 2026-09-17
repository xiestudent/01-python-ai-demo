from app.services.embedding_service import embed_texts
from app.services.faiss_vector_store import (
    add_vectors,
    clear_vectors,
)
from app.services.rag_service import build_rag_context

chunks = [
    "Redis 用于保存聊天历史，使用户刷新页面后仍然可以恢复之前的聊天记录。",
    "FastAPI 是一个 Python Web 框架，可以用来构建 REST API。",
    "FAISS 是一个向量检索库，可以用于相似度搜索。",
    "conversation_id 用来区分不同用户或者不同聊天会话。",
]


clear_vectors()

vectors = embed_texts(chunks)

add_vectors(
    chunks,
    vectors,
)


question = "Spring Boot 如何配置 MySQL 数据源？"

context = build_rag_context(
    question,
    retrieve_top_k=4,
    final_top_k=3,
)

print(context)
