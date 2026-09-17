from app.services.faiss_vector_store import clear_vectors
from app.services.knowledge_service import index_text
from app.services.rag_service import retrieve_relevant_chunks

text = """
01-python-ai-demo 是一个用于学习 AI 应用开发的项目。

项目使用 Redis 保存聊天历史，使用户刷新页面后仍然能够恢复之前的聊天记录。

项目使用 FAISS 保存文档向量，并根据用户问题进行相似度检索。

RAG 检索结果经过 Reranker 精排，只把高相关资料提供给大模型。
"""


clear_vectors()


count = index_text(
    text=text,
    source="project-introduction.txt",
)

print("入库 Chunk 数量：", count)


results = retrieve_relevant_chunks(
    question="这个项目聊天记录保存在哪里？",
    retrieve_top_k=10,
    final_top_k=3,
)


for result in results:

    print("\n================")
    print("内容：")
    print(result["content"])

    print("Embedding Score:")
    print(result["similarity"])

    print("Rerank Score:")
    print(result["rerank_score"])

    print("Metadata:")
    print(result["metadata"])
