import numpy as np

from app.services.chunk_service import ChunkService
from app.services.embedding_service import embed_texts, embed_query

document = """
Redis 是一个高性能的内存数据库，常用于缓存、会话存储和消息队列。
在聊天系统中，可以使用 Redis 保存用户的聊天历史和 conversation_id。

FastAPI 是一个现代 Python Web 框架。
它支持异步编程、Pydantic 数据校验和自动生成 Swagger 文档，
非常适合开发 REST API 和 AI 后端服务。

OAuth2 是一种授权协议。
它允许第三方应用在不获取用户密码的情况下访问受保护资源，
常用于统一认证和单点登录系统。

Kubernetes 是一个容器编排平台。
它能够管理 Docker 容器，支持服务部署、扩缩容、故障恢复和滚动升级。
"""


# 1. 文档切块
chunk_service = ChunkService(
    chunk_size=100,
    chunk_overlap=20,
)

chunks = chunk_service.split_text(document)


print("Chunk 数量：", len(chunks))

for chunk in chunks:
    print(
        chunk["chunk_id"],
        chunk["content"],
        "\n",
    )


# 2. Chunk → Vector
chunk_texts = [chunk["content"] for chunk in chunks]

chunk_vectors = embed_texts(chunk_texts)


# 3. 用户问题 → Vector
query = "怎么管理和部署大量 Docker 容器？"

query_vector = embed_query(query)


# 4. 计算每个 Chunk 与问题的相似度
results = []

for chunk, vector in zip(chunks, chunk_vectors):

    similarity = np.dot(
        query_vector,
        vector,
    )

    results.append(
        {
            "chunk": chunk,
            "similarity": float(similarity),
        }
    )


# 5. 按相似度从高到低排序
results.sort(
    key=lambda x: x["similarity"],
    reverse=True,
)


# 6. 取 Top 3
top_k = results[:3]


print("\n用户问题：")
print(query)

print("\nTop 3 检索结果：")

for result in top_k:

    print("=" * 60)

    print(
        "similarity:",
        round(result["similarity"], 4),
    )

    print(
        "chunk_id:",
        result["chunk"]["chunk_id"],
    )

    print(
        result["chunk"]["content"],
    )
