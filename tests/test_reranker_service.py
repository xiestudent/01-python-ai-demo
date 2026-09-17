from app.services.embedding_service import (
    embed_texts,
    embed_query,
)
from app.services.faiss_vector_store import (
    add_vectors,
    clear_vectors,
    search_vectors,
)
from app.services.reranker_service import rerank

chunks = [
    "Redis 用于保存聊天历史，使用户刷新页面后仍然可以恢复之前的聊天记录。",
    "FastAPI 是一个 Python Web 框架，可以用来构建 REST API。",
    "FAISS 是一个向量检索库，可以用于相似度搜索。",
    "conversation_id 用来区分不同用户或者不同聊天会话。",
]


# 1. 初始化知识库
clear_vectors()

vectors = embed_texts(chunks)

add_vectors(
    chunks,
    vectors,
)


questions = [
    "这个项目为什么使用 Redis？",
    "FAISS 是做什么的？",
    "Spring Boot 如何配置 MySQL 数据源？",
]


for question in questions:

    print("\n================================")
    print("问题：", question)

    # 2. Question → Embedding
    query_vector = embed_query(question)

    # 3. FAISS 粗召回
    candidates = search_vectors(
        query_vector,
        top_k=4,
    )

    print("\n--- FAISS 粗召回 ---")

    for candidate in candidates:
        print(
            f'{candidate["similarity"]:.4f}',
            candidate["content"],
        )

    # 4. Reranker 精排
    results = rerank(
        question,
        candidates,
        top_k=4,
    )

    print("\n--- Reranker 精排 ---")

    for result in results:
        print()
        print(
            "Embedding Score:",
            round(result["similarity"], 4),
        )
        print(
            "Rerank Score:",
            round(result["rerank_score"], 6),
        )
        print(
            "内容:",
            result["content"],
        )
