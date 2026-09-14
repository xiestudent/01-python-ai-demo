from app.services.chunk_service import ChunkService

text = """
# FastAPI

FastAPI 是一个现代、高性能的 Python Web 框架，
主要用于构建 REST API。
它基于 Python 类型提示，并且能够自动生成 OpenAPI 文档。

FastAPI 使用 Pydantic 进行数据校验。
开发人员可以通过定义模型描述请求参数和响应结构，
这一点与 Java Spring Boot 中 DTO 的概念比较相似。

# Redis

Redis 是一个高性能的内存数据库。
常用于缓存、会话存储、分布式锁和排行榜等场景。

在 AI Chat 应用中，可以使用 Redis 保存 conversation_id
对应的聊天历史，从而实现多轮会话以及服务重启后的历史恢复。

# OAuth2

OAuth2 是一种授权框架。
授权码模式通常包括用户访问业务系统、
跳转认证中心、用户完成登录以及返回 authorization code。

业务系统获取 authorization code 后，
会使用 code、client_id、client_secret 和 redirect_uri
向认证中心交换 access_token。

# Kubernetes

Kubernetes 是一个容器编排系统。
它可以负责应用部署、服务发现、滚动升级、
自动扩缩容以及故障恢复。

对于 AI 应用来说，
FastAPI 服务、Redis、向量数据库等组件
都可以部署到 Kubernetes 集群中统一管理。
"""


chunk_service = ChunkService(
    chunk_size=100,
    chunk_overlap=20,
)

chunks = chunk_service.split_text(text)


print(f"总 Chunk 数量：{len(chunks)}")

for chunk in chunks:

    print("\n" + "=" * 80)

    print(f"Chunk {chunk['chunk_id']} " f"| token={chunk['token_count']}")

    print("-" * 80)

    print(chunk["content"])
