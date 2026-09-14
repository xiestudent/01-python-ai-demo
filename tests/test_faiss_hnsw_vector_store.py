from app.services.chunk_service import ChunkService
from app.services.embedding_service import (
    embed_texts,
    embed_query,
)
from app.services.faiss_hnsw_vector_store import (
    add_vectors,
    search_vectors,
    clear_vectors,
)

document = """
Redis 是一个高性能的内存数据库，常用于缓存和会话存储。
在聊天系统中，可以使用 Redis 保存聊天历史。

FastAPI 是一个现代 Python Web 框架。
它非常适合开发 REST API 和 AI 后端服务。

OAuth2 是一种授权协议。
常用于统一认证和第三方应用授权。

Kubernetes 是一个容器编排平台。
它可以管理 Docker 容器，并支持应用部署和扩缩容。
"""


clear_vectors()


# 1. Chunk
chunk_service = ChunkService(
    chunk_size=50,
    chunk_overlap=10,
)

chunks = chunk_service.split_text(document)

chunk_texts = [chunk["content"] for chunk in chunks]


# 2. Embedding
vectors = embed_texts(chunk_texts)


# 3. 加入 FAISS
add_vectors(
    chunk_texts,
    vectors,
)


# 4. Query
query = "怎么部署和管理 Docker 容器？"

query_vector = embed_query(query)


# 5. FAISS TopK
results = search_vectors(
    query_vector,
    top_k=3,
)


print("问题：", query)

print("\nFAISS 检索结果：")

for result in results:

    print("=" * 60)

    print(
        "similarity:",
        round(result["similarity"], 4),
    )

    print(
        result["content"],
    )
