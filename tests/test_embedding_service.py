import numpy as np

from app.services.embedding_service import (
    embed_query,
    embed_texts,
)

texts = [
    "Redis 可以用于保存聊天会话历史，并支持数据持久化。",
    "FastAPI 是一个用于开发 Python Web API 的框架。",
    "OAuth2 是一种授权协议，可以实现第三方应用授权。",
    "Kubernetes 可以用于容器编排和应用部署。",
]


query = "Python 怎么开发 Web 接口？"


# Chunk → Vector
vectors = embed_texts(texts)

# Question → Vector
query_vector = embed_query(query)

print("问题向量：", query_vector)

print("Chunk 数量：", len(vectors))

print("单个向量维度：", len(vectors[0]))


print("\n用户问题：")
print(query)


print("\n相似度：")

for text, vector in zip(texts, vectors):

    similarity = np.dot(
        query_vector,
        vector,
    )

    print(
        round(float(similarity), 4),
        text,
    )
